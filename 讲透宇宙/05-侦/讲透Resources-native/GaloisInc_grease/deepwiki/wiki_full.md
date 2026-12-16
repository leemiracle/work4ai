# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [cabal.project](cabal.project)
- [doc/comparison.md](doc/comparison.md)
- [doc/dev/dev.md](doc/dev/dev.md)
- [doc/dev/formatting.md](doc/dev/formatting.md)
- [doc/diagrams/grease-diagrams.cabal](doc/diagrams/grease-diagrams.cabal)
- [doc/logo.png](doc/logo.png)
- [doc/overview.md](doc/overview.md)
- [fourmolu.yaml](fourmolu.yaml)
- [grease-aarch32/grease-aarch32.cabal](grease-aarch32/grease-aarch32.cabal)
- [grease-cli/grease-cli.cabal](grease-cli/grease-cli.cabal)
- [grease-cli/src/Grease/Cli.hs](grease-cli/src/Grease/Cli.hs)
- [grease-cli/src/Grease/Main.hs](grease-cli/src/Grease/Main.hs)
- [grease-ppc/grease-ppc.cabal](grease-ppc/grease-ppc.cabal)
- [grease-x86/grease-x86.cabal](grease-x86/grease-x86.cabal)
- [grease/grease.cabal](grease/grease.cabal)
- [grease/src/Grease/Options.hs](grease/src/Grease/Options.hs)
- [grease/src/Grease/Refine.hs](grease/src/Grease/Refine.hs)
- [grease/src/Grease/Shape/NoTag.hs](grease/src/Grease/Shape/NoTag.hs)

</details>



This document provides a high-level introduction to GREASE's architecture, core components, and capabilities. GREASE is a binary analysis and symbolic execution tool that automatically discovers sufficient preconditions for program execution through iterative refinement.

For detailed installation and usage instructions, see [Getting Started](#2). For in-depth technical details about the core algorithms, see [Architecture](#4).

## What is GREASE

GREASE is a command-line tool, Ghidra plugin, and Haskell library that checks properties about binaries using under-constrained symbolic execution. The tool supports analysis of ELF executables containing AArch32, PowerPC, or x86-64 code, as well as LLVM bitcode programs.

GREASE's key innovation is its ability to automatically discover sufficient preconditions for symbolic execution through an iterative refinement process. When symbolic execution encounters memory errors (out-of-bounds reads, uninitialized memory access, etc.), GREASE applies heuristics to refine the initial memory layout and retry execution until either all errors are resolved or genuine bugs are found.

**Sources:** [README.md:1-20](), [doc/overview.md:1-10](), [grease/grease.cabal:9-13]()

## System Architecture Overview

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["grease-cli<br/>Command Line Tool"]
        GHIDRA["Ghidra Plugin<br/>grease.py"]
        DOCKER["Docker Container<br/>ghcr.io/galoisinc/grease"]
    end
    
    subgraph "GREASE Core Engine"
        MAIN["Grease.Main<br/>Analysis Orchestration"]
        REFINE["Grease.Refine<br/>Refinement Loop"]
        SHAPES["Shape System<br/>Memory Layout Modeling"]
        SETUP["Grease.Setup<br/>Symbolic State Creation"]
    end
    
    subgraph "Binary Analysis Foundation"
        MACAW["Macaw Integration<br/>Binary Disassembly & CFG"]
        LOAD["Grease.Macaw.Load<br/>ELF Processing"]
        MEMORY["Memory Model<br/>Address Translation"]
    end
    
    subgraph "Symbolic Execution"
        CRUCIBLE["Crucible Framework<br/>Symbolic Simulator"]
        WHAT4["What4<br/>SMT Solver Interface"]
        LLVM["LLVM Support<br/>Bitcode Analysis"]
    end
    
    subgraph "Architecture Support"
        X86["grease-x86<br/>x86-64 Support"]
        ARM["grease-aarch32<br/>AArch32 Support"]
        PPC["grease-ppc<br/>PowerPC Support"]
    end
    
    CLI --> MAIN
    GHIDRA --> CLI
    DOCKER --> CLI
    
    MAIN --> REFINE
    MAIN --> MACAW
    MAIN --> LLVM
    
    REFINE --> SHAPES
    REFINE --> SETUP
    
    MACAW --> LOAD
    MACAW --> MEMORY
    MACAW --> CRUCIBLE
    
    CRUCIBLE --> WHAT4
    LLVM --> CRUCIBLE
    
    MAIN --> X86
    MAIN --> ARM
    MAIN --> PPC
```

GREASE's architecture consists of multiple layers that work together to provide automated binary analysis capabilities. The system accepts input through various user interfaces and processes both binary formats (via Macaw) and LLVM bitcode (via Crucible-LLVM) through a unified symbolic execution framework.

**Sources:** [grease-cli/src/Grease/Main.hs:1-50](), [grease/src/Grease/Refine.hs:1-30](), [grease-cli/grease-cli.cabal:137-144]()

## Core Analysis Pipeline

```mermaid
flowchart TD
    INPUT["Binary Input<br/>ELF/LLVM Bitcode"] --> DETECTION{"Format Detection"}
    
    DETECTION -->|ELF| MACAW_FLOW["Macaw Pipeline"]
    DETECTION -->|LLVM| LLVM_FLOW["LLVM Pipeline"]
    
    subgraph MACAW_FLOW["Macaw Binary Analysis"]
        LOAD_ELF["Grease.Macaw.Load<br/>loadElfProgram"] --> DISCOVER["Code Discovery<br/>discoverFunction"]
        DISCOVER --> MACAW_CFG["Macaw CFGs"]
        MACAW_CFG --> MACAW_SYM["macaw-symbolic<br/>CFG Translation"]
        MACAW_SYM --> CRUCIBLE_CFG["Crucible CFGs"]
    end
    
    subgraph LLVM_FLOW["LLVM Analysis"]
        LLVM_PARSE["Parse LLVM<br/>Grease.LLVM"] --> LLVM_CFG["LLVM CFGs"]
        LLVM_CFG --> CRUCIBLE_CFG
    end
    
    CRUCIBLE_CFG --> INIT_STATE["Grease.Setup<br/>Initialize Symbolic State"]
    
    subgraph REFINEMENT_LOOP["Iterative Refinement"]
        INIT_STATE --> SHAPES["ArgShapes<br/>Initial Preconditions"]
        SHAPES --> SIM["Crucible Simulator<br/>execAndRefine"]
        SIM --> ERRORS{"Memory Errors?"}
        ERRORS -->|Yes| HEURISTICS["Grease.Heuristic<br/>Apply Heuristics"]
        HEURISTICS --> REFINE_SHAPES["Refine Shapes<br/>Grow/Initialize Memory"]
        REFINE_SHAPES --> SHAPES
        ERRORS -->|No| SUCCESS["Analysis Complete"]
    end
    
    SUCCESS --> RESULTS["Results & Diagnostics"]
    RESULTS --> OUTPUT["User Output<br/>Bug Reports/Proofs"]
```

The analysis pipeline demonstrates GREASE's dual-input capability and the central role of the refinement loop. The `refinementLoop` function in `Grease.Refine` coordinates the iterative process, while `execAndRefine` handles the actual symbolic execution and error processing.

**Sources:** [grease-cli/src/Grease/Main.hs:832-903](), [grease/src/Grease/Refine.hs:554-601](), [grease/src/Grease/Setup.hs:1-50]()

## Key Components

### Main Analysis Engine

The `Grease.Main` module serves as the primary orchestrator, providing architecture-specific simulation functions like `simulateX86`, `simulateARM`, and `simulateLlvm`. The main entry point coordinates between binary loading, CFG generation, and the refinement process.

### Refinement System

The refinement system, implemented in `Grease.Refine`, contains the core innovation of GREASE. The `ProveRefineResult` data type captures different outcomes:

- `ProveSuccess` - All goals succeeded
- `ProveBug` - Heuristic reports a possible bug  
- `ProveRefine` - Goals failed but refinement was identified
- `ProveCantRefine` - Cannot continue refining

### Shape System

GREASE's memory modeling is built around the Shape system (`Grease.Shape.*` modules). The `ArgShapes` type represents function argument preconditions, while `PtrShape` and `MemShape` model pointer layouts and memory contents. The shape system supports multiple input formats including JSON files, DWARF debug information, and simple CLI specifications.

### Architecture Support

GREASE provides modular architecture support through separate packages:
- `grease-x86` - x86-64 binary support
- `grease-aarch32` - AArch32 binary support  
- `grease-ppc` - PowerPC (32-bit and 64-bit) support

Each architecture package provides an `ArchContext` that encapsulates architecture-specific details like register layouts, calling conventions, and symbolic semantics.

**Sources:** [grease-cli/src/Grease/Main.hs:13-28](), [grease/src/Grease/Refine.hs:197-208](), [grease/src/Grease/Shape.hs:1-50](), [grease-x86/grease-x86.cabal:1-20]()

## Supported Input Formats

### Binary Formats
GREASE supports ELF executables and shared objects for multiple architectures:
- **x86-64**: Via `macaw-x86` and `grease-x86` 
- **AArch32**: Via `macaw-aarch32` and `grease-aarch32`
- **PowerPC**: Via `macaw-ppc` and `grease-ppc` (both 32-bit and 64-bit)

### LLVM Bitcode
GREASE can analyze LLVM bitcode directly through the `Grease.LLVM` module, which provides integration with the Crucible-LLVM symbolic execution engine.

### Entrypoint Specification
The `Grease.Entrypoint` module supports multiple ways to specify analysis targets:
- Symbol names (`EntrypointSymbolName`)
- Absolute addresses (`EntrypointAddress`) 
- Core dump files (`EntrypointCoreDump`)
- Startup override combinations

**Sources:** [grease/src/Grease/Entrypoint.hs:1-50](), [grease-cli/src/Grease/Cli.hs:65-113](), [doc/overview.md:5-6]()

## Configuration and Options

```mermaid
graph TD
    subgraph "Configuration Options"
        OPTS["Grease.Options<br/>SimOpts"]
        BOUNDS["BoundsOpts<br/>Timeouts & Limits"]
        PRECOND["InitialPreconditionOpts<br/>Shape Configuration"]
        SOLVER["Solver Selection<br/>Yices/Z3/CVC4/CVC5"]
    end
    
    subgraph "Input Sources"
        CLI_ARGS["Command Line<br/>Grease.Cli"]
        JSON_SHAPES["JSON Shape Files<br/>Shape DSL"]
        DWARF_INFO["DWARF Debug Info<br/>Type Information"]
        YAML_OV["YAML Overrides<br/>Function Models"]
    end
    
    CLI_ARGS --> OPTS
    JSON_SHAPES --> PRECOND
    DWARF_INFO --> PRECOND
    YAML_OV --> OPTS
    
    OPTS --> BOUNDS
    OPTS --> PRECOND
    OPTS --> SOLVER
```

GREASE provides extensive configuration options through the `SimOpts` data type. Users can specify solver preferences, timeout values, path exploration strategies (`PathStrategy`), and initial precondition sources. The system supports both simple command-line shape specifications and complex JSON-based shape definitions.

**Sources:** [grease/src/Grease/Options.hs:163-213](), [grease-cli/src/Grease/Cli.hs:210-374](), [grease/src/Grease/Shape/Simple.hs:1-50]()

## Integration Points

GREASE integrates with several external tools and frameworks:

- **Ghidra Plugin**: Provides interactive analysis within the Ghidra reverse engineering platform
- **Docker Container**: Offers a containerized deployment option via `ghcr.io/galoisinc/grease`  
- **SMT Solvers**: Supports multiple backend solvers including Yices, Z3, CVC4, and CVC5
- **Debug Information**: Can extract type information from DWARF debug data to inform initial preconditions

The modular design allows GREASE to be used as a standalone command-line tool, integrated into larger analysis workflows, or embedded as a library component in other Haskell applications.

**Sources:** [Dockerfile:1-105](), [grease/src/Grease/Solver.hs:1-50](), [grease/src/Grease/Macaw/Dwarf.hs:1-50]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [Dockerfile](Dockerfile)
- [cabal.project](cabal.project)
- [doc/dev/dev.md](doc/dev/dev.md)
- [doc/diagrams/grease-diagrams.cabal](doc/diagrams/grease-diagrams.cabal)
- [doc/usage.md](doc/usage.md)
- [grease-aarch32/grease-aarch32.cabal](grease-aarch32/grease-aarch32.cabal)
- [grease-cli/grease-cli.cabal](grease-cli/grease-cli.cabal)
- [grease-cli/tests/llvm/uninit-stack-conditional.llvm.cbl](grease-cli/tests/llvm/uninit-stack-conditional.llvm.cbl)
- [grease-ppc/grease-ppc.cabal](grease-ppc/grease-ppc.cabal)
- [grease-x86/grease-x86.cabal](grease-x86/grease-x86.cabal)
- [grease/grease.cabal](grease/grease.cabal)
- [grease/src/Grease/MustFail.hs](grease/src/Grease/MustFail.hs)
- [grease/src/Grease/Refine/Diagnostic.hs](grease/src/Grease/Refine/Diagnostic.hs)
- [grease/src/Grease/Shape/NoTag.hs](grease/src/Grease/Shape/NoTag.hs)

</details>



This page provides a practical introduction to installing and using GREASE for binary analysis. It covers the essential steps to get GREASE running and demonstrates basic usage patterns with simple examples.

For detailed command-line options and advanced features, see [Command Line Interface](#3.1). For comprehensive development setup, see [Development Environment Setup](#5.1).

## What is GREASE?

GREASE is a binary analysis tool that uses under-constrained symbolic execution to automatically discover potential bugs and verify properties in compiled programs. It can analyze ELF binaries across multiple architectures (x86-64, AArch32, PowerPC) as well as LLVM bitcode.

```mermaid
graph TB
    subgraph "Input Formats"
        ELF["ELF Binaries<br/>(.elf files)"]
        LLVM["LLVM Bitcode<br/>(.bc files)"]
        CRUCIBLE["Crucible CFGs<br/>(.cbl files)"]
    end
    
    subgraph "GREASE Core"
        CLI["grease CLI<br/>(executable)"]
        MAIN["Grease.Main<br/>(main analysis)"]
        REFINE["Grease.Refine<br/>(refinement loop)"]
    end
    
    subgraph "Architecture Support"
        X86["grease-x86<br/>(x86-64 binaries)"]
        ARM["grease-aarch32<br/>(ARM binaries)"]
        PPC["grease-ppc<br/>(PowerPC binaries)"]
    end
    
    subgraph "Output"
        BUGS["Bug Reports"]
        PROOFS["Safety Proofs"]
        DIAGNOSTICS["Analysis Diagnostics"]
    end
    
    ELF --> CLI
    LLVM --> CLI
    CRUCIBLE --> CLI
    
    CLI --> MAIN
    MAIN --> REFINE
    
    MAIN --> X86
    MAIN --> ARM
    MAIN --> PPC
    
    REFINE --> BUGS
    REFINE --> PROOFS
    REFINE --> DIAGNOSTICS
```

**GREASE Analysis Pipeline Overview**

Sources: [grease/grease.cabal:9-13](), [grease-cli/grease-cli.cabal:9-13](), [grease-cli/src/Grease/Main.hs](), [grease/src/Grease/Main](), [grease/src/Grease/Refine.hs]()

## Quick Start with Docker

The fastest way to try GREASE is using the pre-built Docker image:

```bash
# Pull the latest GREASE Docker image
docker pull ghcr.io/galoisinc/grease:nightly

# Analyze a binary (replace 'my-binary' with your ELF file)
docker run --rm -v "$PWD:$PWD" -w "$PWD" \
  ghcr.io/galoisinc/grease:nightly my-binary

# Run with specific function entry point
docker run --rm -v "$PWD:$PWD" -w "$PWD" \
  ghcr.io/galoisinc/grease:nightly --symbol main my-binary

# Run the test suite to verify installation
docker run --entrypoint grease-tests ghcr.io/galoisinc/grease:nightly
```

### Docker Build Process

```mermaid
flowchart TD
    subgraph "Build Stage"
        UBUNTU["ubuntu:22.04"]
        DEPS["Install Dependencies<br/>ghcup, GHC, cabal"]
        SOURCE["Copy Source Code"]
        BUILD["cabal build pkg:grease-cli"]
        TEST["cabal test pkg:grease-cli"]
        EXTRACT["Extract Binaries<br/>grease, grease-tests"]
    end
    
    subgraph "Runtime Stage" 
        RUNTIME["ubuntu:22.04<br/>(minimal)"]
        SOLVERS["SMT Solvers<br/>cvc4, cvc5, yices, z3"]
        FINAL["Final Image<br/>ghcr.io/galoisinc/grease"]
    end
    
    UBUNTU --> DEPS
    DEPS --> SOURCE
    SOURCE --> BUILD
    BUILD --> TEST
    TEST --> EXTRACT
    
    EXTRACT --> RUNTIME
    RUNTIME --> SOLVERS
    SOLVERS --> FINAL
```

**Docker Multi-Stage Build Process**

Sources: [Dockerfile:1-104](), [.github/workflows/ci.yaml:95-103]()

## Installation from Source

To build GREASE from source, you'll need GHC 9.6, 9.8, or 9.10 and `cabal-install` 3.6 or later.

### Prerequisites

```bash
# Install GHC and cabal (follow instructions at haskell.org/downloads)
# Or use ghcup (recommended):
curl --proto '=https' --tlsv1.2 -sSf https://get-ghcup.haskell.org | sh
ghcup install ghc 9.10.2
ghcup install cabal 3.14.2.0
```

### Build Steps

```bash
# Clone repository and submodules
git clone https://github.com/GaloisInc/grease
cd grease
git submodule update --init

# Configure and build
cabal configure --enable-tests
cabal build exe:grease

# Install SMT solvers (required for analysis)
# Download from: https://github.com/GaloisInc/what4-solvers/releases
# Extract solvers to your PATH

# Run tests to verify build
cabal test pkg:grease-cli
```

### Package Structure

```mermaid
graph TB
    subgraph "GREASE Packages"
        CORE["grease<br/>(core library)"]
        CLI["grease-cli<br/>(command-line tool)"]
        X86_PKG["grease-x86<br/>(x86-64 support)"]
        ARM_PKG["grease-aarch32<br/>(ARM support)"]
        PPC_PKG["grease-ppc<br/>(PowerPC support)"]
    end
    
    subgraph "External Dependencies"
        CRUCIBLE["crucible<br/>(symbolic execution)"]
        MACAW["macaw-*<br/>(binary analysis)"]
        WHAT4["what4<br/>(SMT interface)"]
        ELF["elf-edit<br/>(ELF parsing)"]
    end
    
    CLI --> CORE
    CLI --> X86_PKG
    CLI --> ARM_PKG  
    CLI --> PPC_PKG
    
    CORE --> CRUCIBLE
    CORE --> WHAT4
    X86_PKG --> MACAW
    ARM_PKG --> MACAW
    PPC_PKG --> MACAW
    CORE --> ELF
```

**GREASE Package Dependencies**

Sources: [grease/grease.cabal:137-187](), [grease-cli/grease-cli.cabal:137-196](), [cabal.project:6-13](), [doc/dev/dev.md:147-158]()

## Basic Usage Examples

### Analyzing a Simple Binary

```bash
# Analyze all functions in a binary
grease my-program.elf

# Analyze a specific function by symbol
grease --symbol main my-program.elf

# Analyze a function at a specific address
grease --address 0x401000 my-program.elf
```

### Supported File Formats

| Extension | Description | Architecture |
|-----------|-------------|--------------|
| `.elf` | ELF executable (auto-detected) | x86-64, AArch32, PowerPC |
| `.x64.elf` | x86-64 ELF executable | x86-64 |
| `.armv7l.elf` | 32-bit ARM ELF executable | AArch32 |
| `.ppc32.elf` | 32-bit PowerPC ELF executable | PowerPC |
| `.ppc64.elf` | 64-bit PowerPC ELF executable | PowerPC |
| `.bc` | LLVM bitcode | LLVM |

### Path Strategies

```bash
# Static symbolic execution (default) - merges paths at joins
grease --path-strategy sse my-program.elf

# Depth-first search - explores paths individually  
grease --path-strategy dfs my-program.elf
```

### Example Analysis Output

When GREASE finds issues, it reports them with location information:

```bash
$ grease --symbol vulnerable_function my-program.elf

Goal failed:
    Memory safety violation: Invalid pointer dereference
    at 0x401234 in vulnerable_function
    
Analysis found potential undefined behavior:
  - Uninitialized memory read at offset 0x8
  - Buffer overflow at pointer arithmetic
```

Sources: [doc/usage.md:26-83](), [grease-cli/src/Grease/Main.hs](), [grease/src/Grease/Options.hs]()

## Understanding GREASE Analysis

GREASE performs symbolic execution with automatic refinement of preconditions. When it encounters memory errors, it applies heuristics to refine the initial state and retry analysis.

```mermaid
stateDiagram-v2
    [*] --> LoadBinary
    LoadBinary --> SetupSymbolic : "Parse ELF/LLVM"
    SetupSymbolic --> InitialShapes : "Create argument shapes"
    InitialShapes --> SymbolicExecution
    
    SymbolicExecution --> CheckGoals : "Run symbolic execution"
    CheckGoals --> Success : "All goals pass"
    CheckGoals --> ApplyHeuristics : "Goals fail"
    
    ApplyHeuristics --> RefineShapes : "Memory error heuristics"
    RefineShapes --> SymbolicExecution : "Retry with refined state"
    ApplyHeuristics --> ReportBugs : "Real bugs found"
    
    Success --> [*]
    ReportBugs --> [*]
```

**GREASE Refinement Loop**

The refinement process is implemented in the `Grease.Refine` module and uses heuristics from `Grease.Heuristic` to automatically discover sufficient preconditions for successful analysis.

Sources: [grease/src/Grease/Refine.hs](), [grease/src/Grease/Heuristic.hs](), [grease/src/Grease/Refine/Diagnostic.hs:33-91]()

## Next Steps

After getting GREASE running, explore these topics for more advanced usage:

- **[Basic Usage](#2.2)** - Learn common command-line patterns and options
- **[Function Overrides](#3.2)** - Customize analysis by modeling library functions  
- **[Preconditions and Refinement](#3.4)** - Understand how GREASE discovers preconditions
- **[Ghidra Integration](#3.5)** - Use GREASE interactively within Ghidra

For troubleshooting build issues or contributing to development:

- **[Development Environment Setup](#5.1)** - Complete development setup guide
- **[Testing Infrastructure](#5.2)** - Understanding and running the test suite

Sources: [doc/usage.md:1-84](), [doc/dev/dev.md:1-222]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [Dockerfile](Dockerfile)
- [cabal.project](cabal.project)
- [doc/dev/dev.md](doc/dev/dev.md)
- [doc/dev/ghidra-script-dev.md](doc/dev/ghidra-script-dev.md)
- [doc/diagrams/grease-diagrams.cabal](doc/diagrams/grease-diagrams.cabal)
- [ghidra_scripts/grease.py](ghidra_scripts/grease.py)
- [grease-aarch32/grease-aarch32.cabal](grease-aarch32/grease-aarch32.cabal)
- [grease-cli/grease-cli.cabal](grease-cli/grease-cli.cabal)
- [grease-ppc/grease-ppc.cabal](grease-ppc/grease-ppc.cabal)
- [grease-x86/grease-x86.cabal](grease-x86/grease-x86.cabal)
- [grease/grease.cabal](grease/grease.cabal)
- [grease/src/Grease/Shape/NoTag.hs](grease/src/Grease/Shape/NoTag.hs)
- [scripts/lint/stale-todo.py](scripts/lint/stale-todo.py)
- [scripts/lint/whitespace.py](scripts/lint/whitespace.py)

</details>



This page provides detailed instructions for installing GREASE and setting up your environment for binary analysis. It covers installation via Docker (recommended for most users), building from source (for developers and advanced users), and setting up a development environment.

For basic usage after installation, see [Basic Usage](#2.2). For development-specific setup including testing and code contributions, see [Development Environment Setup](#5.1).

## Installation Methods Overview

GREASE can be installed through multiple methods depending on your use case:

```mermaid
flowchart TD
    Start["Choose Installation Method"] --> Docker{"Using Docker?"}
    Docker -->|Yes| DockerPull["Pull Docker Image"]
    Docker -->|No| Source{"Building from Source?"}
    
    DockerPull --> DockerRun["Run with Docker"]
    DockerRun --> Verify["Verify Installation"]
    
    Source -->|Yes| Prerequisites["Install Prerequisites"]
    Source -->|No| Binary["Use Pre-built Binary"]
    
    Prerequisites --> Clone["Clone Repository"]
    Clone --> Submodules["Initialize Submodules"]
    Submodules --> Build["Build with Cabal"]
    Build --> Verify
    
    Binary --> Download["Download Release"]
    Download --> Verify
    
    Verify --> Success["Installation Complete"]
```

**Installation Method Comparison**

| Method | Best For | Pros | Cons |
|--------|----------|------|------|
| Docker | End users, CI/CD | No dependencies, consistent environment | Larger download, container overhead |
| Source Build | Developers, customization | Full control, latest features | Complex dependencies, longer setup |
| Pre-built Binary | Quick testing | Fast setup | Limited availability, may lack latest features |

Sources: [Dockerfile:1-104](), [doc/dev/dev.md:1-223]()

## Docker Installation (Recommended)

Docker provides the simplest installation method with all dependencies pre-installed.

### Prerequisites

- Docker Engine 20.10 or later
- Available architectures: `amd64`, `arm64`

### Installation Steps

1. **Pull the Docker image:**
   ```bash
   docker pull ghcr.io/galoisinc/grease:nightly
   ```

2. **Verify the installation:**
   ```bash
   docker run ghcr.io/galoisinc/grease:nightly --help
   ```

3. **Run GREASE on a binary:**
   ```bash
   docker run -v /path/to/your/binary:/input ghcr.io/galoisinc/grease:nightly /input/binary --address 0x401000
   ```

### Docker Image Architecture

```mermaid
graph TB
    subgraph "Docker Image Structure"
        Base["ubuntu:22.04 base"]
        Solvers["SMT Solvers<br/>cvc4, cvc5, yices, z3"]
        Grease["grease executable<br/>/usr/local/bin/grease"]
        Tests["grease-tests<br/>/usr/local/bin/grease-tests"]
        TestData["Test Data<br/>/tests"]
    end
    
    Base --> Solvers
    Base --> Grease
    Base --> Tests
    Base --> TestData
    
    subgraph "Build Process"
        BuildStage["Multi-stage build"]
        GHCUp["ghcup installation"]
        CabalBuild["cabal build"]
        SolverInstall["what4-solvers installation"]
    end
    
    BuildStage --> GHCUp
    GHCUp --> CabalBuild
    CabalBuild --> SolverInstall
    SolverInstall --> Grease
```

Sources: [Dockerfile:1-104](), [.github/workflows/ci.yaml:95-119]()

## Building from Source

Building from source provides access to the latest features and allows for customization.

### Prerequisites

#### Required Software

- **GHC**: 9.6.7, 9.8.4, or 9.10.2 (see [Haskell installation guide](https://www.haskell.org/downloads/))
- **Cabal**: 3.6 or later
- **Git**: For cloning repositories
- **System libraries**: `pkg-config`, `zlib1g-dev`

#### SMT Solvers

GREASE requires SMT solvers for symbolic execution. Install from [what4-solvers releases](https://github.com/GaloisInc/what4-solvers/releases):

```bash
# Example for Linux x86_64
wget https://github.com/GaloisInc/what4-solvers/releases/download/snapshot-20241119/ubuntu-22.04-X64-bin.zip
unzip ubuntu-22.04-X64-bin.zip
chmod +x cvc4 cvc5 yices z3
sudo mv cvc4 cvc5 yices z3 /usr/local/bin/
```

### Build Process

```mermaid
flowchart TD
    Clone["git clone https://github.com/GaloisInc/grease"] --> Submodules["git submodule update --init"]
    Submodules --> Configure["cabal configure --enable-tests"]
    Configure --> BuildCLI["cabal build exe:grease"]
    BuildCLI --> InstallSolvers["Install SMT Solvers"]
    InstallSolvers --> Test["cabal test pkg:grease-cli"]
    Test --> Install["cabal install exe:grease"]
    Install --> Complete["Build Complete"]
    
    subgraph "Package Structure"
        CoreLib["grease (core library)"]
        CLI["grease-cli (executable)"]
        ArchPkgs["Architecture packages<br/>grease-x86<br/>grease-aarch32<br/>grease-ppc"]
    end
    
    BuildCLI --> CoreLib
    BuildCLI --> CLI
    BuildCLI --> ArchPkgs
```

### Step-by-Step Instructions

1. **Clone the repository and submodules:**
   ```bash
   git clone https://github.com/GaloisInc/grease
   cd grease
   git submodule update --init
   ```

2. **Configure the build:**
   ```bash
   cabal configure --enable-tests --semaphore
   ```

3. **Build GREASE:**
   ```bash
   cabal build exe:grease
   ```

4. **Install SMT solvers** (required for operation):
   ```bash
   # Download and install what4-solvers as shown in prerequisites
   ```

5. **Run tests to verify:**
   ```bash
   cabal test pkg:grease-cli
   ```

6. **Install locally (optional):**
   ```bash
   cabal install exe:grease
   ```

Sources: [doc/dev/dev.md:4-28](), [.github/workflows/ci.yaml:87-107](), [cabal.project:1-67]()

## Package Dependencies

GREASE consists of multiple interconnected packages with complex dependencies:

```mermaid
graph TB
    subgraph "GREASE Packages"
        GreaseCLI["grease-cli<br/>Command-line interface"]
        GreaseCore["grease<br/>Core library"]
        GreaseX86["grease-x86<br/>x86-64 support"]
        GreaseAArch32["grease-aarch32<br/>AArch32 support"]
        GreasePPC["grease-ppc<br/>PowerPC support"]
    end
    
    subgraph "Core Dependencies"
        Crucible["crucible<br/>Symbolic execution"]
        Macaw["macaw-*<br/>Binary analysis"]
        What4["what4<br/>SMT interface"]
        LLVM["llvm-pretty<br/>LLVM support"]
    end
    
    subgraph "External Tools"
        Solvers["SMT Solvers<br/>z3, yices, cvc4, cvc5"]
        ELF["elf-edit<br/>ELF parsing"]
    end
    
    GreaseCLI --> GreaseCore
    GreaseCLI --> GreaseX86
    GreaseCLI --> GreaseAArch32
    GreaseCLI --> GreasePPC
    
    GreaseCore --> Crucible
    GreaseCore --> Macaw
    GreaseCore --> What4
    GreaseCore --> LLVM
    GreaseCore --> ELF
    
    What4 --> Solvers
```

Sources: [grease-cli/grease-cli.cabal:140-196](), [grease/grease.cabal:140-187]()

## Verification and Testing

### Basic Functionality Test

After installation, verify GREASE works correctly:

1. **Check version and help:**
   ```bash
   grease --help
   grease --version
   ```

2. **Run test suite:**
   ```bash
   # For source builds
   cabal test pkg:grease-cli
   
   # For Docker
   docker run --entrypoint grease-tests ghcr.io/galoisinc/grease:nightly
   ```

3. **Test with sample binary:**
   ```bash
   # Create a simple test program
   echo 'int main() { return 0; }' > test.c
   gcc -o test test.c
   
   # Analyze with GREASE
   grease test --address $(nm test | grep ' main' | cut -d' ' -f1)
   ```

### Common Installation Issues

| Issue | Solution |
|-------|----------|
| SMT solver not found | Ensure solvers are in PATH and executable |
| Cabal build fails | Update cabal package list: `cabal update` |
| Submodule errors | Re-initialize: `git submodule update --init --recursive` |
| Memory issues during build | Increase available RAM or use `cabal build -j1` |

Sources: [.github/workflows/ci.yaml:105-134]()

## Development Environment Setup

For developers planning to contribute to GREASE:

### Additional Requirements

- **Documentation tools**: `mdbook` for building documentation
- **Linting tools**: `fourmolu`, `hlint`, `ruff`
- **IDE setup**: VSCode with Haskell extensions recommended

### Development Workflow Setup

1. **Install development tools:**
   ```bash
   cabal install fourmolu-0.18.0.0
   cargo install mdbook
   pip install ruff
   ```

2. **Configure git hooks** (optional but recommended):
   ```bash
   # Setup pre-commit formatting
   cat <<'EOF' > .git/hooks/pre-commit
   #!/usr/bin/env bash
   set -eu
   files=$(git diff --name-only --cached -- '*.hs')
   if [[ -n "${files}" ]]; then
       fourmolu --mode inplace ${files[@]}
       git add ${files[@]}
   fi
   EOF
   chmod +x .git/hooks/pre-commit
   ```

3. **Build documentation:**
   ```bash
   cd doc
   mdbook build
   ```

### Ghidra Integration Setup

For using GREASE as a Ghidra plugin, see [Ghidra Integration](#3.5). The basic setup involves:

1. Installing Ghidra
2. Adding the GREASE script directory to Ghidra's script manager
3. Configuring the GREASE binary path

Sources: [doc/dev/dev.md:68-144](), [ghidra_scripts/grease.py:15-22]()

## Next Steps

After successful installation:

- Read [Basic Usage](#2.2) for your first analysis
- Explore [Command Line Interface](#3.1) for detailed options
- Set up [Function Overrides](#3.2) for advanced analysis
- Learn about [Preconditions and Refinement](#3.4) for complex binaries

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/usage.md](doc/usage.md)
- [grease-cli/src/Grease/Cli.hs](grease-cli/src/Grease/Cli.hs)
- [grease-cli/src/Grease/Main.hs](grease-cli/src/Grease/Main.hs)
- [grease-cli/tests/llvm/uninit-stack-conditional.llvm.cbl](grease-cli/tests/llvm/uninit-stack-conditional.llvm.cbl)
- [grease/src/Grease/MustFail.hs](grease/src/Grease/MustFail.hs)
- [grease/src/Grease/Options.hs](grease/src/Grease/Options.hs)
- [grease/src/Grease/Refine.hs](grease/src/Grease/Refine.hs)
- [grease/src/Grease/Refine/Diagnostic.hs](grease/src/Grease/Refine/Diagnostic.hs)

</details>



This page provides an introduction to using GREASE's command-line interface for analyzing binaries and LLVM bitcode. It covers basic invocation patterns, common flags, and simple analysis examples. For detailed installation instructions, see [Installation and Setup](#2.1). For comprehensive coverage of all CLI options, see [Command Line Interface](#3.1).

## Command Structure

GREASE analysis follows a simple command structure:

```bash
grease [OPTIONS] <filename>
```

The core entry point is implemented in [`Grease.Main.main`](grease-cli/src/Grease/Main.hs:13-28)(), which orchestrates the entire analysis pipeline. The command-line options are parsed using [`Grease.Cli.optsFromArgs`](grease-cli/src/Grease/Cli.hs:462-463)() into a [`SimOpts`](grease/src/Grease/Options.hs:163-213)() structure that configures all aspects of the analysis.

### Basic CLI Option Flow

```mermaid
flowchart TD
    CLI["Command Line Arguments"] --> PARSE["optsFromArgs()"]
    PARSE --> SIMOPTS["SimOpts Structure"]
    SIMOPTS --> MAIN["Grease.Main.main"]
    
    SIMOPTS --> ENTRYPOINTS["simEntryPoints"]
    SIMOPTS --> PATHSTRAT["simPathStrategy"]
    SIMOPTS --> SOLVER["simSolver"]
    SIMOPTS --> BOUNDS["simBoundsOpts"]
    
    MAIN --> DETECT["Format Detection"]
    DETECT --> ELF["ELF Analysis"]
    DETECT --> LLVM["LLVM Analysis"]
    DETECT --> SYNTAX["S-Expression Syntax"]
    
    ELF --> MACAW["Macaw Pipeline"]
    LLVM --> CRUCIBLE["Crucible-LLVM Pipeline"]
    SYNTAX --> CRUCIBLE
    
    MACAW --> REFINE["Refinement Loop"]
    CRUCIBLE --> REFINE
```

Sources: [grease-cli/src/Grease/Cli.hs:462-463](), [grease/src/Grease/Options.hs:163-213](), [grease-cli/src/Grease/Main.hs:13-28]()

## Specifying Entrypoints

GREASE supports multiple ways to specify which functions to analyze, defined by the [`Entrypoint`](grease-cli/src/Grease/Cli.hs:65-112)() type and parsed by [`entrypointParser`](grease-cli/src/Grease/Cli.hs:65-112)():

| Flag | Description | Example |
|------|-------------|---------|
| `--symbol SYMBOL` | Analyze function by symbol name | `--symbol main` |
| `--address ADDR` | Analyze function at specific address | `--address 0x401000` |
| `--core-dump PATH` | Analyze from core dump context | `--core-dump core.dump` |
| `--symbol-startup-override SYMBOL:FILE` | Symbol with startup override | `--symbol-startup-override main:setup.cbl` |
| `--address-startup-override ADDR:FILE` | Address with startup override | `--address-startup-override 0x401000:setup.cbl` |

If no entrypoint is specified, GREASE analyzes all known functions in the program.

### Entrypoint Resolution Pipeline

```mermaid
flowchart TD
    INPUT["Entrypoint Specification"] --> PARSE["entrypointParser"]
    
    PARSE --> SYMBOL["EntrypointSymbolName"]
    PARSE --> ADDR["EntrypointAddress"]
    PARSE --> CORE["EntrypointCoreDump"]
    PARSE --> SYMBOLOV["EntrypointSymbolStartupOv"]
    PARSE --> ADDROV["EntrypointAddressStartupOv"]
    
    SYMBOL --> RESOLVE["Symbol Resolution"]
    ADDR --> DIRECT["Direct Address"]
    CORE --> COREDUMP["Core Dump Analysis"]
    
    RESOLVE --> DISCOVER["discoverFunction"]
    DIRECT --> DISCOVER
    COREDUMP --> DISCOVER
    
    SYMBOLOV --> OVERRIDES["Startup Override Processing"]
    ADDROV --> OVERRIDES
    
    DISCOVER --> SIMULATE["simulateMacawCfg/simulateLlvm"]
    OVERRIDES --> SIMULATE
```

Sources: [grease-cli/src/Grease/Cli.hs:65-112](), [grease/src/Grease/Entrypoint.hs]()

## Input Format Detection

GREASE automatically detects input formats based on file extensions and content, as implemented in [`simulateFile`](grease-cli/src/Grease/Main.hs:25)():

| Extension | Format | Architecture | Handler |
|-----------|--------|--------------|---------|
| `.elf` or auto-detect | ELF Binary | Auto-detected from headers | [`simulateARM`](grease-cli/src/Grease/Main.hs:15)()/[`simulateX86`](grease-cli/src/Grease/Main.hs:21)()/[`simulatePPC32`](grease-cli/src/Grease/Main.hs:17)() |
| `.armv7l.elf` | AArch32 ELF | ARM 32-bit | [`simulateARM`](grease-cli/src/Grease/Main.hs:15)() |
| `.ppc32.elf` | PowerPC ELF | PPC 32-bit | [`simulatePPC32`](grease-cli/src/Grease/Main.hs:17)() |
| `.ppc64.elf` | PowerPC ELF | PPC 64-bit | [`simulatePPC64`](grease-cli/src/Grease/Main.hs:19)() |
| `.x64.elf` | x86-64 ELF | x86-64 | [`simulateX86`](grease-cli/src/Grease/Main.hs:21)() |
| `.bc` | LLVM Bitcode | Architecture-independent | [`simulateLlvm`](grease-cli/src/Grease/Main.hs:23)() |
| `.cbl` | Crucible S-Expression | Various | [`simulateARMSyntax`](grease-cli/src/Grease/Main.hs:16)()/[`simulateX86Syntax`](grease-cli/src/Grease/Main.hs:22)()/etc. |

Sources: [grease-cli/src/Grease/Main.hs:15-28](), [doc/usage.md:43-63]()

## Common Analysis Options

### Bounds and Timeouts

The [`BoundsOpts`](grease/src/Grease/Options.hs:133-145)() structure controls analysis limits:

```bash
# Set maximum loop iterations
grease --loop-bound 64 program.elf

# Set analysis timeout (30 seconds)
grease --timeout 30000 program.elf

# Limit refinement iterations
grease --iters 10 program.elf
```

### Solver Configuration

GREASE supports multiple SMT solvers via the [`Solver`](grease/src/Grease/Solver.hs)() type:

```bash
# Use Z3 solver (default is Yices)
grease --solver Z3 program.elf

# Set solver timeout
grease --solver-timeout 10 program.elf
```

### Memory Model Options

```bash
# Enable Rust-specific memory model settings
grease --rust program.elf

# Configure global variable initialization
grease --globals Symbolic program.elf
```

Sources: [grease/src/Grease/Options.hs:133-145](), [grease-cli/src/Grease/Cli.hs:114-154](), [grease-cli/src/Grease/Cli.hs:210-374]()

## Path Exploration Strategies

GREASE supports two path exploration strategies via [`PathStrategy`](grease/src/Grease/Options.hs:42-51)():

| Strategy | Description | Use Case |
|----------|-------------|----------|
| `sse` (default) | Static Symbolic Execution - always merge paths at join points | Efficient for most analyses |
| `dfs` | Depth-First Search - never merge paths, explore depth-first | Detailed path-specific analysis |

```bash
# Use depth-first search
grease --path-strategy dfs program.elf

# Use static symbolic execution (default)
grease --path-strategy sse program.elf
```

The strategy affects how [`execCfg`](grease/src/Grease/Refine.hs:348-390)() processes the symbolic execution tree.

Sources: [grease/src/Grease/Options.hs:42-51](), [grease/src/Grease/Refine.hs:374-389](), [doc/usage.md:74-83]()

## Simple Examples

### Basic Binary Analysis

```bash
# Analyze all functions in an ELF binary
grease my_program.elf

# Analyze specific function by name
grease --symbol main my_program.elf

# Analyze function at specific address
grease --address 0x401000 my_program.elf
```

### LLVM Bitcode Analysis

```bash
# Analyze LLVM bitcode
grease program.bc

# Analyze specific function in bitcode
grease --symbol test_function program.bc
```

### Raw Binary Analysis

For firmware or non-ELF executables:

```bash
# Load raw binary at offset 0x10000
grease --raw-binary --load-base 0x10000 --address 0x10040 firmware.bin
```

### Analysis with Timeouts and Bounds

```bash
# Set 60-second timeout with 128 loop bound
grease --timeout 60000 --loop-bound 128 --symbol main program.elf

# Use DFS strategy with iteration limit
grease --path-strategy dfs --iters 5 --symbol vulnerable_func program.elf
```

### Debugging and Verbose Output

```bash
# Enable debug output
grease --debug --symbol main program.elf

# Increase verbosity
grease -vvv --symbol main program.elf

# Output results in JSON format
grease --json --symbol main program.elf
```

Sources: [doc/usage.md:28-83](), [grease-cli/tests/llvm/uninit-stack-conditional.llvm.cbl:16-24]()

## Next Steps

For more advanced usage including function overrides, symbolic filesystem configuration, and precondition specification, see the [User Guide](#3). For complete CLI reference, see [Command Line Interface](#3.1).

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/builtins.md](doc/builtins.md)
- [doc/io.md](doc/io.md)
- [doc/overrides.md](doc/overrides.md)
- [doc/scripts/get-overrides.sh](doc/scripts/get-overrides.sh)
- [doc/usage.md](doc/usage.md)
- [grease-cli/tests/llvm/uninit-stack-conditional.llvm.cbl](grease-cli/tests/llvm/uninit-stack-conditional.llvm.cbl)
- [grease/src/Grease/MustFail.hs](grease/src/Grease/MustFail.hs)
- [grease/src/Grease/Refine/Diagnostic.hs](grease/src/Grease/Refine/Diagnostic.hs)

</details>



This page provides a comprehensive guide for using GREASE effectively, covering all major features and use cases. It explains the core concepts, typical workflows, and how different components work together to perform automated binary analysis and symbolic execution.

For basic installation and quick start instructions, see [Getting Started](#2). For detailed technical architecture information, see [Architecture](#4). For development and contribution guidelines, see [Development](#5).

## Purpose and Scope

This guide covers the complete user experience of GREASE, from input specification through analysis results. It explains how to:

- Configure and run analysis on binaries and LLVM programs
- Specify function entrypoints and analysis parameters  
- Provide custom function models through overrides
- Work with symbolic I/O and filesystem modeling
- Understand and influence the refinement process
- Use GREASE through different interfaces (CLI, Ghidra)

## Core User Workflow

GREASE follows a general analysis workflow that applies regardless of input format or interface used:

### GREASE Analysis Pipeline

```mermaid
flowchart TD
    Input["Input Program<br/>(Binary/LLVM)"]
    Config["Analysis Configuration<br/>• Entrypoints<br/>• Path Strategy<br/>• Overrides"]
    Engine["GREASE Analysis Engine<br/>grease-cli"]
    
    subgraph "Analysis Process"
        Parse["Program Parsing<br/>• ELF/LLVM Detection<br/>• CFG Generation"]
        Setup["Initial Setup<br/>• Argument Shapes<br/>• Memory Layout"]
        Execute["Symbolic Execution<br/>• Crucible Simulator<br/>• Path Exploration"]
        Refine["Refinement Loop<br/>• Error Analysis<br/>• Heuristic Application"]
    end
    
    Results["Analysis Results<br/>• Bug Reports<br/>• Verification Results<br/>• Diagnostics"]
    
    Input --> Engine
    Config --> Engine
    Engine --> Parse
    Parse --> Setup
    Setup --> Execute
    Execute --> Refine
    Refine --> Execute
    Refine --> Results
    
    Execute --> Results
```

Sources: [doc/usage.md:1-85](), [grease/src/Grease/Refine/Diagnostic.hs:1-184]()

### Input Types and Detection

GREASE automatically detects input formats and architectures based on file extensions and headers:

| File Type | Extension | Architecture | Processing Method |
|-----------|-----------|--------------|-------------------|
| ELF Binary | `.elf` | Auto-detected | Macaw disassembly |
| LLVM Bitcode | `.bc` | LLVM | LLVM analysis |
| ARM Binary | `.armv7l.elf` | AArch32 | Macaw ARM |
| PowerPC Binary | `.ppc32.elf`, `.ppc64.elf` | PPC32/64 | Macaw PPC |
| x86 Binary | `.x64.elf` | x86_64 | Macaw x86 |
| Crucible CFG | `.*.cbl` | Various | Direct simulation |

Sources: [doc/usage.md:43-64]()

## Analysis Configuration

### Entrypoint Specification

Users must specify which functions to analyze using these CLI options:

```mermaid
graph TB
    EntryOptions["Entrypoint Options"]
    
    Symbol["--symbol<br/>Function by name"]
    Address["--address<br/>Function by address"] 
    CoreDump["--core-dump<br/>From crash location"]
    Startup["--*-startup-override<br/>With custom setup"]
    
    EntryOptions --> Symbol
    EntryOptions --> Address  
    EntryOptions --> CoreDump
    EntryOptions --> Startup
    
    Symbol --> SymExample["--symbol main"]
    Address --> AddrExample["--address 0x401000"]
    CoreDump --> CoreExample["--core-dump crash.core"]
    Startup --> StartupExample["--symbol-startup-override<br/>main:setup.cbl"]
```

Sources: [doc/usage.md:32-42](), [doc/overrides.md:213-286]()

### Path Exploration Strategies

GREASE supports different approaches to handling control flow branching:

- **SSE (Static Symbolic Execution)**: Merges paths at join points (default)
- **DFS (Depth-First Search)**: Explores each path independently

The strategy is controlled via `--path-strategy` and affects memory usage and analysis completeness.

Sources: [doc/usage.md:74-82](), [grease-cli/tests/llvm/uninit-stack-conditional.llvm.cbl:16-24]()

## Function Override System

### Override Architecture

```mermaid
graph TB
    subgraph "Override Sources"
        BuiltIn["Built-in Overrides<br/>• libc functions<br/>• LLVM intrinsics"]
        UserSExp["User S-Expression<br/>• Custom models<br/>• *.cbl files"]
        YAMLAddr["YAML Address<br/>• Address-based<br/>• Stripped binaries"]
    end
    
    subgraph "Override Resolution"
        Lookup["Function Lookup<br/>• Symbol resolution<br/>• Address matching"]
        Precedence["Precedence Rules<br/>1. YAML address<br/>2. User S-expr<br/>3. Built-in"]
        Dispatch["Override Dispatch<br/>• Crucible execution<br/>• State updates"]
    end
    
    subgraph "Execution Context"
        Simulator["Crucible Simulator"]
        Memory["Memory Model"]
        Registers["Register State"]
    end
    
    BuiltIn --> Lookup
    UserSExp --> Lookup
    YAMLAddr --> Lookup
    
    Lookup --> Precedence
    Precedence --> Dispatch
    
    Dispatch --> Simulator
    Simulator --> Memory
    Simulator --> Registers
```

Sources: [doc/overrides.md:1-287](), [doc/builtins.md:1-268]()

### Built-in Override Categories

GREASE provides extensive built-in function models:

| Category | Examples | Purpose |
|----------|----------|---------|
| Memory Management | `malloc`, `free`, `calloc` | Heap operations |
| String Operations | `strlen`, `memcpy`, `memset` | Buffer manipulation |
| I/O Operations | `printf`, `read`, `write` | Input/output |
| Math Functions | `sin`, `cos`, `sqrt`, `pow` | Mathematical operations |
| LLVM Intrinsics | `llvm.memcpy.*`, `llvm.lifetime.*` | Compiler intrinsics |

Sources: [doc/builtins.md:19-202]()

## Refinement Process

### Refinement Loop Architecture

```mermaid
flowchart TD
    Start["Initial Analysis<br/>• Default preconditions<br/>• Minimal shapes"]
    
    subgraph "Refinement Cycle"
        Exec["Symbolic Execution<br/>• Path exploration<br/>• Goal collection"]
        Check["Goal Analysis<br/>• Safety predicates<br/>• Memory errors"]
        
        Success{"All Goals<br/>Passed?"}
        
        HeuristicMatch["Heuristic Matching<br/>• Error classification<br/>• Shape updates"]
        ShapeRefine["Shape Refinement<br/>• Grow allocations<br/>• Initialize memory"]
        
        MaxIter{"Max Iterations<br/>Exceeded?"}
    end
    
    Complete["Analysis Complete<br/>• Final results<br/>• Bug reports"]
    Timeout["Analysis Timeout<br/>• Partial results<br/>• Diagnostics"]
    
    Start --> Exec
    Exec --> Check
    Check --> Success
    
    Success -->|Yes| Complete
    Success -->|No| HeuristicMatch
    
    HeuristicMatch --> ShapeRefine
    ShapeRefine --> MaxIter
    
    MaxIter -->|No| Exec
    MaxIter -->|Yes| Timeout
```

Sources: [grease/src/Grease/Refine/Diagnostic.hs:33-92](), [doc/usage.md:1-85]()

### Diagnostic Information

The refinement process provides detailed diagnostic information through the `Grease.Refine.Diagnostic` module:

| Diagnostic Type | Purpose | Severity |
|-----------------|---------|----------|
| `RefinementUsingPrecondition` | Shows current analysis setup | Debug |
| `SolverGoalFailed` | Reports safety violations | Debug |
| `RefinementLoopRetrying` | Indicates refinement progress | Debug |
| `RefinementFinalPrecondition` | Shows discovered preconditions | Debug |
| `RefinementLoopMaximumIterationsExceeded` | Timeout notification | Info |

Sources: [grease/src/Grease/Refine/Diagnostic.hs:33-184]()

## Memory and Shape Modeling

### Shape System Overview

GREASE uses a sophisticated shape system to model memory layouts and pointer relationships:

```mermaid
graph TB
    subgraph "Shape Input Sources"
        JSON["JSON Shape Files<br/>• User-defined layouts"]
        DWARF["DWARF Debug Info<br/>• Type information"]  
        CLI["CLI Simple Shapes<br/>• Basic allocations"]
        Default["Default Minimal<br/>• Refinement-driven"]
    end
    
    subgraph "Core Shape Types"
        Shape["Shape ext tag t<br/>• Core abstraction"]
        PtrShape["PtrShape<br/>• Pointer layouts"]
        MemShape["MemShape<br/>• Memory segments"]
        ArgShapes["ArgShapes<br/>• Function arguments"]
    end
    
    subgraph "Shape Operations"
        Parse["Shape Parsing<br/>• JSON → Objects"]
        Setup["Memory Setup<br/>• Symbolic state"]
        Concretize["Concretization<br/>• Values → Memory"]
        Refine["Shape Refinement<br/>• Growth/initialization"]
    end
    
    JSON --> Parse
    DWARF --> Parse
    CLI --> Shape
    Default --> Shape
    
    Parse --> Shape
    Shape --> PtrShape
    Shape --> MemShape
    Shape --> ArgShapes
    
    Shape --> Setup
    Shape --> Concretize
    ArgShapes --> Refine
```

Sources: [grease/src/Grease/Refine/Diagnostic.hs:52-78]()

## User Interfaces

### Command Line Interface

The primary interface is the `grease` CLI tool with comprehensive options:

```bash
# Basic analysis
grease binary.elf

# Specific entrypoint with overrides
grease --symbol main --overrides custom.llvm.cbl program.bc

# Raw binary analysis
grease --raw-binary --load-base 0x10000 --address 0x10100 firmware.bin

# Symbolic I/O with filesystem
grease --fs-root /path/to/symbolic/fs --sym-stdin 100 program.elf
```

Sources: [doc/usage.md:27-85]()

### Integration Points

GREASE provides multiple integration options:

| Interface | Use Case | Input Method |
|-----------|----------|--------------|
| Docker Container | Isolated execution | `docker run grease:latest` |
| Ghidra Plugin | Interactive analysis | GUI integration |
| CLI Tool | Automated workflows | Command line |
| Batch Processing | Large-scale analysis | Scripted execution |

Sources: [doc/usage.md:6-24](), [doc/SUMMARY.md:10-11]()

## Symbolic I/O and External Modeling

### I/O Override System

GREASE models external interactions through built-in I/O overrides:

```mermaid
graph LR
    subgraph "Standard Streams"
        stdin["stdin (fd 0)<br/>• Symbolic bytes<br/>• --sym-stdin N"]
        stdout["stdout (fd 1)<br/>• Output capture"]
        stderr["stderr (fd 2)<br/>• Error output"]
    end
    
    subgraph "File Operations" 
        open["open()<br/>• File descriptors"]
        read["read()<br/>• Symbolic content"]
        write["write()<br/>• Output tracking"]
        close["close()<br/>• Resource cleanup"]
    end
    
    subgraph "Filesystem Model"
        SymFS["Symbolic Filesystem<br/>• --fs-root path<br/>• Crucible SymIO"]
    end
    
    stdin --> read
    open --> read
    read --> SymFS
    write --> stdout
    write --> stderr
    write --> SymFS
```

Sources: [doc/io.md:1-33](), [doc/builtins.md:242-245]()

This user guide provides the foundation for understanding GREASE's capabilities. For detailed information on specific topics, refer to the specialized subsection pages linked at the beginning of this document.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/usage.md](doc/usage.md)
- [grease-cli/src/Grease/Cli.hs](grease-cli/src/Grease/Cli.hs)
- [grease-cli/src/Grease/Main.hs](grease-cli/src/Grease/Main.hs)
- [grease-cli/tests/llvm/uninit-stack-conditional.llvm.cbl](grease-cli/tests/llvm/uninit-stack-conditional.llvm.cbl)
- [grease/src/Grease/MustFail.hs](grease/src/Grease/MustFail.hs)
- [grease/src/Grease/Options.hs](grease/src/Grease/Options.hs)
- [grease/src/Grease/Refine.hs](grease/src/Grease/Refine.hs)
- [grease/src/Grease/Refine/Diagnostic.hs](grease/src/Grease/Refine/Diagnostic.hs)

</details>



The GREASE command line interface provides comprehensive control over binary analysis and symbolic execution. This page documents all CLI options, input formats, and configuration parameters. For information about using function overrides, see [Function Overrides](#3.2). For details about the refinement process and preconditions, see [Preconditions and Refinement](#3.4).

## CLI Architecture and Parsing

The GREASE CLI is built using the `optparse-applicative` library and follows a hierarchical option structure. The main entry point processes arguments and routes execution to appropriate analysis engines based on input format and architecture.

```mermaid
flowchart TD
    CLI["grease CLI"] --> Parse["optsFromArgs"]
    Parse --> Opts["Opts Structure"]
    Opts --> SimOpts["SimOpts"]
    Opts --> JSON["--json flag"]
    Opts --> Verbosity["--verbose flags"]
    
    SimOpts --> Entrypoint["Entrypoint Options"]
    SimOpts --> Bounds["BoundsOpts"]
    SimOpts --> InitPrecond["InitialPreconditionOpts"]
    SimOpts --> PathStrat["PathStrategy"]
    SimOpts --> Override["Override Paths"]
    SimOpts --> Debug["Debug Options"]
    
    Entrypoint --> Address["--address"]
    Entrypoint --> Symbol["--symbol"]
    Entrypoint --> CoreDump["--core-dump"]
    Entrypoint --> StartupOv["Startup Overrides"]
    
    Bounds --> LoopBound["--loop-bound"]
    Bounds --> MaxIters["--iters"]
    Bounds --> Timeout["--timeout"]
    Bounds --> SolverTimeout["--solver-timeout"]
```

Sources: [grease-cli/src/Grease/Cli.hs:10-463](), [grease/src/Grease/Options.hs:215-221]()

## Input Formats and File Detection

GREASE automatically detects input format based on file extensions and ELF headers, routing to appropriate analysis engines for different architectures and input types.

```mermaid
flowchart TD
    Input["Input File"] --> Detection["Format Detection"]
    Detection --> ELF["ELF Binary"]
    Detection --> LLVM["LLVM Bitcode (.bc)"]
    Detection --> Syntax["Crucible Syntax (.cbl)"]
    Detection --> RawBinary["Raw Binary (--raw-binary)"]
    
    ELF --> ArchDetect["Architecture Detection"]
    ArchDetect --> X86["x86_64 (.x64.elf)"]
    ArchDetect --> ARM["AArch32 (.armv7l.elf)"]
    ArchDetect --> PPC32["PowerPC32 (.ppc32.elf)"]
    ArchDetect --> PPC64["PowerPC64 (.ppc64.elf)"]
    
    X86 --> SimulateX86["simulateX86"]
    ARM --> SimulateARM["simulateARM"] 
    PPC32 --> SimulatePPC32["simulatePPC32"]
    PPC64 --> SimulatePPC64["simulatePPC64"]
    
    LLVM --> SimulateLlvm["simulateLlvm"]
    Syntax --> MacawSyntax["simulateX86Syntax/ARMSyntax/etc"]
    RawBinary --> LoadBase["--load-base offset"]
```

Sources: [grease-cli/src/Grease/Main.hs:204-228](), [doc/usage.md:43-64]()

## Entrypoint Specification

GREASE supports multiple methods for specifying analysis entrypoints, from symbol names to core dump analysis.

| Option | Format | Description | Example |
|--------|--------|-------------|---------|
| `--symbol` | `SYMBOL` | Function symbol name | `--symbol main` |
| `--address` | `ADDR` | Hexadecimal address | `--address 0x401000` |
| `--core-dump` | `PATH` | Core dump file path | `--core-dump core.dump` |
| `--symbol-startup-override` | `SYMBOL:FILE` | Symbol with startup override | `--symbol-startup-override main:setup.cbl` |
| `--address-startup-override` | `ADDR:FILE` | Address with startup override | `--address-startup-override 0x401000:setup.cbl` |

The entrypoint parsers are defined in `entrypointParser` which combines different sub-parsers using applicative alternatives.

Sources: [grease-cli/src/Grease/Cli.hs:65-112](), [grease/src/Grease/Entrypoint.hs]()

## Path Strategies and Execution Control

GREASE supports two primary path exploration strategies that control how symbolic execution handles branching and path merging.

```mermaid
flowchart LR
    PathStrat["--path-strategy"] --> SSE["sse (Static Symbolic Execution)"]
    PathStrat --> DFS["dfs (Depth-First Search)"]
    
    SSE --> Merge["Always merge paths at join points"]
    SSE --> Default["Default strategy"]
    
    DFS --> NoMerge["Never merge paths"]
    DFS --> DepthFirst["Explore paths depth-first"]
    
    Merge --> SinglePath["Single execution path"]
    NoMerge --> MultiplePaths["Multiple execution paths"]
    
    MultiplePaths --> RefinementLoop["Refinement applied to each path"]
```

The path strategy affects how the refinement loop processes different execution paths and combines results using the `combiner` function.

Sources: [grease/src/Grease/Options.hs:42-58](), [grease/src/Grease/Refine.hs:374-389](), [doc/usage.md:74-83]()

## Initial Precondition Configuration

The CLI provides multiple mechanisms for specifying initial preconditions that guide the symbolic execution setup.

```mermaid
flowchart TD
    InitPrecond["Initial Precondition Options"] --> DebugInfo["--use-debug-info-types"]
    InitPrecond --> PrecondFile["--initial-precondition FILE"]
    InitPrecond --> SimpleShapes["Simple Shape Flags"]
    InitPrecond --> TypeBound["--type-unrolling-bound"]
    
    DebugInfo --> DWARF["Extract from DWARF debug info"]
    PrecondFile --> JSON["JSON shape files"]
    PrecondFile --> DSL["Shape DSL files"]
    
    SimpleShapes --> BufUninit["--arg-buf-uninit ARG:N"]
    SimpleShapes --> BufInit["--arg-buf-init ARG:N"]
    SimpleShapes --> ArgU32["--arg-u32 ARG:N"]
    SimpleShapes --> ArgU64["--arg-u64 ARG:N"]
    
    DWARF --> TypeUnroll["TypeUnrollingBound"]
    TypeUnroll --> RecursivePtr["Bounds recursive pointer visits"]
```

The precedence order is: Simple shapes override precondition file, which overrides debug info, which overrides minimal shapes.

Sources: [grease-cli/src/Grease/Cli.hs:156-208](), [grease/src/Grease/Options.hs:147-160](), [grease-cli/src/Grease/Main.hs:547-599]()

## Bounds, Limits, and Timeouts

GREASE provides comprehensive control over execution bounds to prevent infinite loops and manage resource usage.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--loop-bound` | `N` | 32 | Maximum loop iterations |
| `--iters` | `N` | unlimited | Refinement loop iterations |
| `--timeout` | `MILLIS` | 30000 | Overall timeout (milliseconds) |
| `--solver-timeout` | `SECS` | 5 | SMT solver timeout (seconds) |

```mermaid
flowchart LR
    BoundsOpts["BoundsOpts"] --> LoopBound["LoopBound"]
    BoundsOpts --> MaxIters["simMaxIters"]
    BoundsOpts --> Timeout["simTimeout"] 
    BoundsOpts --> SolverTimeout["simSolverTimeout"]
    
    LoopBound --> BoundedExec["boundedExecFeature"]
    LoopBound --> BoundedRec["boundedRecursionFeature"]
    
    Timeout --> SystemTimeout["System.Timeout.timeout"]
    SolverTimeout --> W4Timeout["What4 solver timeout"]
```

The bounds are enforced through Crucible execution features and What4 solver configurations.

Sources: [grease-cli/src/Grease/Cli.hs:114-154](), [grease/src/Grease/Options.hs:132-145](), [grease/src/Grease/Refine.hs:467-473]()

## Function Overrides and Memory Configuration

The CLI supports multiple override mechanisms for customizing function behavior during symbolic execution.

| Option | Format | Description |
|--------|--------|-------------|
| `--overrides` | `FILE` | S-expression override files |
| `--overrides-yaml` | `FILE` | YAML override configuration |
| `--plt-stub` | `ADDR:NAME` | Manual PLT stub specification |
| `--globals` | `(Initialized\|Symbolic\|Uninitialized)` | Global variable initialization |

```mermaid
flowchart TD
    Overrides["Override Configuration"] --> SExp["--overrides (S-expression)"]
    Overrides --> YAML["--overrides-yaml"]
    Overrides --> PLT["--plt-stub"]
    Overrides --> Builtin["Built-in Overrides"]
    
    SExp --> MacawSExpOverride["MacawSExpOverride"]
    YAML --> AddrOverrides["Address-based overrides"]
    PLT --> PltStubs["PLT stub map"]
    Builtin --> LibcOverrides["libc functions"]
    Builtin --> LLVMIntrinsics["LLVM intrinsics"]
    
    MacawSExpOverride --> MemConfig["MemModelConfig"]
    AddrOverrides --> MemConfig
    PltStubs --> MemConfig
    LibcOverrides --> MemConfig
```

Sources: [grease-cli/src/Grease/Cli.hs:235-266](), [grease/src/Grease/Options.hs:181-184](), [grease-cli/src/Grease/Main.hs:712-736]()

## Output and Debugging Options

GREASE provides various output formats and debugging capabilities for analysis results and intermediate states.

| Option | Description |
|--------|-------------|
| `--json` | Output results in JSON format |
| `--debug` | Enable interactive debugger |
| `-v` | Increase verbosity (stackable) |
| `--profile-to DIR` | Write profiling data to directory |

```mermaid
flowchart LR
    Output["Output Options"] --> JSON["--json flag"]
    Output --> Debug["--debug flag"]
    Output --> Verbose["--verbose (-v)"]
    Output --> Profile["--profile-to"]
    
    JSON --> JSONOutput["JSON serialized results"]
    Debug --> Debugger["Crucible debugger"]
    Debug --> InfiniteTimeout["Timeout disabled"]
    Verbose --> Severity["Diagnostic severity levels"]
    Profile --> HTMLReport["profile.html report"]
```

The verbosity system uses stacked `-v` flags to control diagnostic output severity levels.

Sources: [grease-cli/src/Grease/Cli.hs:427-437](), [grease/src/Grease/Options.hs:216-220]()

## Architecture-Specific Options and Raw Binaries

GREASE supports analysis of raw binary images and provides architecture-specific configuration options.

| Option | Description |
|--------|-------------|
| `--raw-binary` | Load as raw binary (non-ELF) |
| `--load-base NUM` | Base address for raw binary loading |
| `--stack-argument-slots NUM` | Extra stack slots for arguments |
| `--solver (Yices\|Z3\|CVC4\|etc)` | SMT solver selection |

```mermaid
flowchart TD
    RawBinary["Raw Binary Support"] --> LoadBase["--load-base"]
    RawBinary --> AddressOnly["Address entrypoints only"]
    RawBinary --> NoSymbols["No symbol table"]
    
    ArchOptions["Architecture Options"] --> StackSlots["--stack-argument-slots"]
    ArchOptions --> Solver["--solver"]
    ArchOptions --> Rust["--rust mode"]
    
    Rust --> LaxLoads["laxLoadsAndStores = True"]
    Rust --> UninitReads["Symbolic uninitialized reads"]
```

Raw binary mode is useful for firmware analysis where ELF headers are not available.

Sources: [grease-cli/src/Grease/Cli.hs:296-318](), [grease-cli/src/Grease/Cli.hs:349-353](), [doc/usage.md:67-73](), [grease-cli/src/Grease/Main.hs:257-277]()

---

# Page: Function Overrides

# Function Overrides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/builtins.md](doc/builtins.md)
- [doc/io.md](doc/io.md)
- [doc/overrides.md](doc/overrides.md)
- [doc/scripts/get-overrides.sh](doc/scripts/get-overrides.sh)
- [doc/sexp-progs.md](doc/sexp-progs.md)
- [doc/sexp.md](doc/sexp.md)
- [grease-cli/tests/llvm/extra/recv.llvm.cbl](grease-cli/tests/llvm/extra/recv.llvm.cbl)
- [grease-cli/tests/llvm/recv-fresh-bytes.llvm.cbl](grease-cli/tests/llvm/recv-fresh-bytes.llvm.cbl)
- [grease-cli/tests/ux/cfg-bad-sig.x64.cbl](grease-cli/tests/ux/cfg-bad-sig.x64.cbl)
- [grease-cli/tests/x86/extra/recv.x64.cbl](grease-cli/tests/x86/extra/recv.x64.cbl)
- [grease-cli/tests/x86/recv-fresh-bytes.x64.cbl](grease-cli/tests/x86/recv-fresh-bytes.x64.cbl)
- [grease/src/Grease/LLVM/Overrides/Builtin.hs](grease/src/Grease/LLVM/Overrides/Builtin.hs)
- [grease/src/Grease/LLVM/Overrides/Defs.hs](grease/src/Grease/LLVM/Overrides/Defs.hs)
- [grease/src/Grease/LLVM/Overrides/SExp.hs](grease/src/Grease/LLVM/Overrides/SExp.hs)
- [grease/src/Grease/Macaw/Overrides/Builtin.hs](grease/src/Grease/Macaw/Overrides/Builtin.hs)
- [grease/src/Grease/Macaw/Overrides/Defs.hs](grease/src/Grease/Macaw/Overrides/Defs.hs)
- [grease/src/Grease/Macaw/Overrides/SExp.hs](grease/src/Grease/Macaw/Overrides/SExp.hs)
- [grease/src/Grease/Syntax/Overrides.hs](grease/src/Grease/Syntax/Overrides.hs)

</details>



Function overrides are models of functions that replace or supplement actual function implementations during symbolic execution. They enable GREASE to handle external library functions, simplify complex functions, and provide custom behavior for specific analysis scenarios. This page covers the complete override system including built-in overrides, user-defined overrides, and the various mechanisms for specifying them.

For information about the S-expression language used to write custom overrides, see [S-Expression Language](#6.2). For details about GREASE's symbolic execution engine that uses these overrides, see [Symbolic Execution Engine](#4.2).

## Override System Architecture

The override system in GREASE operates at multiple levels, with different mechanisms for LLVM and binary analysis paths:

```mermaid
graph TB
    subgraph "User Interface"
        CLI_FLAGS["CLI Flags<br/>--overrides<br/>--overrides-yaml<br/>--symbol-startup-override"]
        SEXP_FILES["S-Expression Files<br/>*.llvm.cbl<br/>*.x64.cbl, etc."]
        YAML_CONFIG["YAML Configuration<br/>Address-based Overrides"]
    end
    
    subgraph "Override Processing"
        LLVM_LOADER["Grease.LLVM.Overrides.SExp<br/>loadOverrides"]
        MACAW_LOADER["Grease.Macaw.Overrides.SExp<br/>loadOverrides"] 
        YAML_PARSER["YAML Parser<br/>Address → Name Mapping"]
    end
    
    subgraph "Built-in Override Sources"
        LIBC_OVERRIDES["libc Overrides<br/>Grease.LLVM.Overrides.Builtin<br/>libcOverrides"]
        LLVM_INTRINSICS["LLVM Intrinsics<br/>basicLLVMOverrides"]
        MACAW_CUSTOM["Macaw Custom<br/>Grease.Macaw.Overrides.Defs<br/>customStubsOverrides"]
        SEXP_ONLY["S-Expression Only<br/>@fresh-bytes"]
    end
    
    subgraph "Runtime Resolution"
        PRECEDENCE["Override Precedence<br/>User > Built-in"]
        NAME_LOOKUP["Function Name Lookup"]
        ADDR_LOOKUP["Address-based Lookup"]
        FWD_RESOLUTION["Forward Declaration<br/>Resolution"]
    end
    
    CLI_FLAGS --> LLVM_LOADER
    CLI_FLAGS --> MACAW_LOADER
    CLI_FLAGS --> YAML_PARSER
    SEXP_FILES --> LLVM_LOADER
    SEXP_FILES --> MACAW_LOADER
    YAML_CONFIG --> YAML_PARSER
    
    LIBC_OVERRIDES --> PRECEDENCE
    LLVM_INTRINSICS --> PRECEDENCE
    MACAW_CUSTOM --> PRECEDENCE
    SEXP_ONLY --> PRECEDENCE
    
    LLVM_LOADER --> PRECEDENCE
    MACAW_LOADER --> PRECEDENCE
    YAML_PARSER --> ADDR_LOOKUP
    
    PRECEDENCE --> NAME_LOOKUP
    NAME_LOOKUP --> FWD_RESOLUTION
    ADDR_LOOKUP --> FWD_RESOLUTION
```

Sources: [doc/overrides.md:1-288](), [grease/src/Grease/LLVM/Overrides/SExp.hs:1-138](), [grease/src/Grease/Macaw/Overrides/SExp.hs:1-65]()

## Built-in Overrides

GREASE provides extensive built-in overrides that are automatically available during analysis:

### Libc Function Overrides

```mermaid
graph LR
    subgraph "Memory Management"
        MALLOC["malloc"]
        CALLOC["calloc"] 
        REALLOC["realloc"]
        FREE["free"]
        POSIX_MEMALIGN["posix_memalign"]
    end
    
    subgraph "String Operations"
        STRLEN["strlen"]
        MEMCPY["memcpy"]
        MEMMOVE["memmove"]
        MEMSET["memset"]
    end
    
    subgraph "I/O Operations"
        PRINTF["printf"]
        PUTS["puts"]
        PUTCHAR["putchar"]
        OPEN["open"]
        CLOSE["close"]
        READ["read"]
        WRITE["write"]
    end
    
    subgraph "Math Functions"
        SQRT["sqrt/sqrtf"]
        SIN["sin/sinf"]
        COS["cos/cosf"]
        POW["pow/powf"]
        CEIL["ceil/ceilf"]
        FLOOR["floor/floorf"]
    end
    
    subgraph "System Functions"
        ABORT["abort"]
        EXIT["exit"]
        GETENV["getenv"]
        ASSERT_FAIL["__assert_fail"]
        STACK_CHK_FAIL["__stack_chk_fail"]
    end
```

The complete list includes over 100 functions covering memory management, string operations, mathematical functions, I/O operations, and system utilities. These are implemented in [grease/src/Grease/LLVM/Overrides/Builtin.hs:50-75]() for LLVM and [grease/src/Grease/Macaw/Overrides/Builtin.hs:44-99]() for binary analysis.

### LLVM Intrinsic Overrides

For LLVM programs, additional intrinsic overrides are available:

| Category | Examples |
|----------|----------|
| Memory Operations | `llvm.memcpy.*`, `llvm.memmove.*`, `llvm.memset.*` |
| Stack Management | `llvm.stacksave`, `llvm.stackrestore` |
| Lifetime Markers | `llvm.lifetime.start`, `llvm.lifetime.end` |
| Math Operations | `llvm.sin.*`, `llvm.cos.*`, `llvm.sqrt.*` |
| Object Size | `llvm.objectsize.*` |
| Assumptions | `llvm.assume`, `llvm.trap` |

Sources: [doc/builtins.md:1-268](), [grease/src/Grease/LLVM/Overrides/Builtin.hs:23-95]()

## User-Defined Overrides

Users can provide custom overrides written in the Crucible S-expression language to model functions not covered by built-ins:

### Override File Naming Convention

Override files must follow specific naming conventions based on the target architecture:

| Architecture | File Extension | Example |
|--------------|----------------|---------|
| LLVM | `*.llvm.cbl` | `custom_func.llvm.cbl` |
| x86_64 | `*.x64.cbl` | `custom_func.x64.cbl` |
| AArch32 | `*.armv7l.cbl` | `custom_func.armv7l.cbl` |
| PowerPC 32-bit | `*.ppc32.cbl` | `custom_func.ppc32.cbl` |
| PowerPC 64-bit | `*.ppc64.cbl` | `custom_func.ppc64.cbl` |

Each file must define a public function whose name matches the file's base name, plus optional auxiliary functions that are private to the file.

### Override Structure

```mermaid
graph TB
    subgraph "Override File Structure"
        PUBLIC_FUNC["Public Function<br/>@function_name<br/>(matches filename)"]
        AUX_FUNCS["Auxiliary Functions<br/>@helper1, @helper2<br/>(private to file)"]
        FWD_DECLS["Forward Declarations<br/>(declare @external_func ...)"]
    end
    
    subgraph "Loading Process"
        PARSE["Parse S-Expression<br/>parseProgram"]
        VALIDATE["Validate Public Function<br/>isPublicCblFun"]
        CONVERT["Convert to Override<br/>acfgToSomeLLVMOverride"]
    end
    
    subgraph "Runtime Binding"
        OVERRIDE_MAP["Override Map<br/>Function Name → Override"]
        FWD_RESOLUTION["Forward Declaration<br/>Resolution"]
        TYPE_CHECK["Type Compatibility<br/>Check"]
    end
    
    PUBLIC_FUNC --> PARSE
    AUX_FUNCS --> PARSE
    FWD_DECLS --> PARSE
    
    PARSE --> VALIDATE
    VALIDATE --> CONVERT
    CONVERT --> OVERRIDE_MAP
    
    OVERRIDE_MAP --> FWD_RESOLUTION
    FWD_RESOLUTION --> TYPE_CHECK
```

Sources: [grease/src/Grease/LLVM/Overrides/SExp.hs:48-138](), [grease/src/Grease/Macaw/Overrides/SExp.hs:24-65](), [doc/overrides.md:91-153]()

### S-Expression-Specific Overrides

Special overrides are available only within S-expression files:

**`@fresh-bytes`**: Creates symbolic byte arrays for modeling I/O operations
```
(declare @fresh-bytes ((name (String Unicode)) (num (Bitvector w))) (Vector (Bitvector 8)))
```

**LLVM-specific**: Additional utility functions for LLVM S-expressions
- `@read-bytes`: Read byte vector from memory
- `@read-c-string`: Read null-terminated string 
- `@write-bytes`: Write byte vector to memory
- `@write-c-string`: Write string to memory

Sources: [grease/src/Grease/Syntax/Overrides.hs:53-120](), [doc/sexp.md:25-118]()

## Override Resolution and Precedence

The override resolution system follows a clear precedence hierarchy:

```mermaid
graph TD
    FUNCTION_CALL["Function Call Site"]
    
    subgraph "Resolution Order"
        USER_NAME["1. User Override by Name<br/>--overrides file.cbl"]
        YAML_ADDR["2. Address Override<br/>--overrides-yaml config.yaml"]
        BUILT_IN["3. Built-in Override<br/>libc, LLVM intrinsics"]
        ORIGINAL["4. Original Function<br/>(if available)"]
        ERROR["5. Resolution Error"]
    end
    
    FUNCTION_CALL --> USER_NAME
    USER_NAME -->|"Not Found"| YAML_ADDR
    YAML_ADDR -->|"Not Found"| BUILT_IN
    BUILT_IN -->|"Not Found"| ORIGINAL
    ORIGINAL -->|"Not Available"| ERROR
    
    USER_NAME -->|"Found"| EXECUTE["Execute Override"]
    YAML_ADDR -->|"Found"| EXECUTE
    BUILT_IN -->|"Found"| EXECUTE
    ORIGINAL -->|"Found"| EXECUTE_ORIG["Execute Original"]
```

Key precedence rules:
1. **User-defined overrides** take highest precedence
2. **Address-based overrides** (via YAML) override name-based lookups
3. **Built-in overrides** provide fallback for common functions
4. **Forward declarations** must resolve to available overrides or an error occurs

Sources: [doc/overrides.md:121-125](), [doc/overrides.md:207-210]()

## Address-Based Override Configuration

For scenarios where function names are unavailable (e.g., stripped binaries) or custom behavior is needed for built-in functions, YAML configuration files enable address-based override specification:

### YAML Schema
```yaml
function address overrides:
  0x1234: "custom_malloc"
  0x5678: "debug_printf"
  0x9abc: "patched_function"
```

### Use Cases

| Scenario | Description | Example |
|----------|-------------|---------|
| Stripped Binaries | No function symbols available | Map `0x1000` to `malloc` override |
| Custom Built-ins | Replace default behavior | Map malloc address to logging version |
| Patch Points | Override specific function instances | Replace vulnerable function version |

The address-based system allows fine-grained control over which function instances are overridden, even when multiple functions share the same name.

Sources: [doc/overrides.md:154-211]()

## Startup Overrides

Startup overrides provide control over initial argument setup before entrypoint execution:

```mermaid
flowchart LR
    subgraph "Default Flow"
        DEFAULT_ARGS["Default Argument<br/>Generation"]
        ENTRYPOINT_CALL["Call Entrypoint<br/>Function"]
    end
    
    subgraph "Startup Override Flow"
        STARTUP_OVERRIDE["Startup Override<br/>@startup function"]
        CUSTOM_ARGS["Custom Argument<br/>Setup"]
        ENTRYPOINT_CALL2["Call Entrypoint<br/>Function"]
    end
    
    DEFAULT_ARGS --> ENTRYPOINT_CALL
    DEFAULT_ARGS --> STARTUP_OVERRIDE
    STARTUP_OVERRIDE --> CUSTOM_ARGS
    CUSTOM_ARGS --> ENTRYPOINT_CALL2
```

### Startup Override Requirements

**Function Name**: Must be named `startup`

**Type Signatures**:
- **Binary/Macaw S-expression**: Takes and returns register struct (e.g., `X86Regs`)
- **LLVM**: Takes same args as entrypoint, returns struct of those arg types

**Command Line Usage**:
- `--symbol-startup-override SYMBOL:FILE`
- `--address-startup-override ADDR:FILE`

Startup overrides are particularly useful for:
- Setting up large memory allocations that would take too long for heuristics to discover
- Establishing relationships between arguments (e.g., buffer size matching buffer allocation)
- Providing precise initial conditions for complex analysis scenarios

Sources: [doc/overrides.md:213-286]()

## Implementation Architecture

The override system spans multiple modules with architecture-specific implementations:

### Core Components

| Component | LLVM Path | Macaw Path | Purpose |
|-----------|-----------|------------|---------|
| Loading | `Grease.LLVM.Overrides.SExp` | `Grease.Macaw.Overrides.SExp` | Parse S-expression overrides |
| Built-ins | `Grease.LLVM.Overrides.Builtin` | `Grease.Macaw.Overrides.Builtin` | Provide default overrides |
| Custom | `Grease.LLVM.Overrides.Defs` | `Grease.Macaw.Overrides.Defs` | Architecture-specific overrides |
| Syntax | `Grease.Syntax.Overrides` | `Grease.Syntax.Overrides` | Common override utilities |

### Type System Integration

The override system integrates with GREASE's type system through:
- **Type compatibility checking** via `checkTypedOverrideHandleCompat`
- **Dynamic binding** through `tryBindTypedOverride`
- **Cross-architecture type mapping** for bitvectors to pointers

Sources: [grease/src/Grease/LLVM/Overrides/SExp.hs:1-138](), [grease/src/Grease/Macaw/Overrides/SExp.hs:1-65](), [grease/src/Grease/Syntax/Overrides.hs:1-120]()

---

# Page: Symbolic I/O and Filesystem

# Symbolic I/O and Filesystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/builtins.md](doc/builtins.md)
- [doc/io.md](doc/io.md)
- [doc/overrides.md](doc/overrides.md)
- [doc/scripts/get-overrides.sh](doc/scripts/get-overrides.sh)
- [grease-cli/tests/llvm/conc-fs.llvm.cbl](grease-cli/tests/llvm/conc-fs.llvm.cbl)
- [grease-cli/tests/llvm/extra/fs/system-manifest.json](grease-cli/tests/llvm/extra/fs/system-manifest.json)
- [grease-cli/tests/llvm/io-overrides-fs.llvm.cbl](grease-cli/tests/llvm/io-overrides-fs.llvm.cbl)

</details>



This page covers GREASE's symbolic I/O capabilities, including how to model filesystem operations, configure symbolic filesystems, and work with file descriptors during symbolic execution. For information about function overrides in general, see [Function Overrides](#3.2). For details about configuring analysis preconditions, see [Preconditions and Refinement](#3.4).

## Overview

GREASE provides symbolic modeling of file I/O operations through integration with Crucible's experimental symbolic I/O framework. This allows symbolic execution to reason about programs that interact with files, standard streams, and other I/O resources without requiring concrete file contents to be known at analysis time.

The symbolic I/O system models file operations at the system call level, providing built-in overrides for common POSIX I/O functions while maintaining symbolic reasoning about file contents and filesystem state.

Sources: [doc/io.md:1-33](), [doc/builtins.md:242-245]()

## Symbolic Filesystem Architecture

```mermaid
graph TB
    subgraph "User Configuration"
        FS_ROOT["--fs-root flag<br/>Filesystem Root Path"]
        MANIFEST["system-manifest.json<br/>Symbolic File Configuration"]
        STDIN_FLAG["--sym-stdin N<br/>Symbolic Input Size"]
    end
    
    subgraph "GREASE I/O System"
        IO_OVERRIDES["Built-in I/O Overrides<br/>open, close, read, write"]
        FD_MGR["File Descriptor Manager<br/>POSIX FD Mapping"]
        SYMIO["Crucible SymIO<br/>Symbolic I/O Framework"]
    end
    
    subgraph "Symbolic Filesystem State"
        STD_STREAMS["Standard Streams<br/>stdin(0), stdout(1), stderr(2)"]
        SYMBOLIC_FILES["Symbolic Files<br/>Configured Content"]
        FD_TABLE["File Descriptor Table<br/>Open File Tracking"]
    end
    
    subgraph "Analysis Integration"
        SETUP["Symbolic Setup<br/>Initial State Creation"]
        EXECUTION["Symbolic Execution<br/>I/O Operation Modeling"]
        CONCRETIZATION["Result Concretization<br/>File Content Resolution"]
    end
    
    FS_ROOT --> MANIFEST
    MANIFEST --> SYMBOLIC_FILES
    STDIN_FLAG --> STD_STREAMS
    
    IO_OVERRIDES --> FD_MGR
    FD_MGR --> SYMIO
    SYMIO --> FD_TABLE
    
    SYMBOLIC_FILES --> SETUP
    STD_STREAMS --> SETUP
    SETUP --> EXECUTION
    
    EXECUTION --> IO_OVERRIDES
    EXECUTION --> CONCRETIZATION
    
    style IO_OVERRIDES fill:#e1f5fe
    style SYMIO fill:#f3e5f5
    style SYMBOLIC_FILES fill:#e8f5e8
```

The symbolic filesystem provides an abstraction layer that allows programs to perform file operations on symbolic content. The system maintains POSIX-compatible semantics while enabling symbolic reasoning about file contents and I/O operation outcomes.

Sources: [doc/io.md:8-14](), [grease-cli/tests/llvm/extra/fs/system-manifest.json:1-6]()

## Built-in I/O Overrides

GREASE provides several built-in overrides for fundamental I/O operations that integrate with the symbolic filesystem:

| Function | Signature | Purpose |
|----------|-----------|---------|
| `open` | `i32 @open(i8*, i32)` | Open files and return file descriptors |
| `close` | `i32 @close(i32)` | Close file descriptors |
| `read` | `ssize_t @read(i32, i8*, size_t)` | Read data from file descriptors |
| `write` | `ssize_t @write(i32, i8*, size_t)` | Write data to file descriptors |

```mermaid
flowchart TD
    PROGRAM["Program Code<br/>I/O System Calls"] --> OVERRIDE_DISPATCH["Override Dispatch<br/>Function Resolution"]
    
    OVERRIDE_DISPATCH --> OPEN_OVERRIDE["@open Override<br/>File Opening Logic"]
    OVERRIDE_DISPATCH --> CLOSE_OVERRIDE["@close Override<br/>File Closing Logic"]
    OVERRIDE_DISPATCH --> READ_OVERRIDE["@read Override<br/>Data Reading Logic"]
    OVERRIDE_DISPATCH --> WRITE_OVERRIDE["@write Override<br/>Data Writing Logic"]
    
    OPEN_OVERRIDE --> FS_LOOKUP["Filesystem Lookup<br/>Path Resolution"]
    CLOSE_OVERRIDE --> FD_CLEANUP["File Descriptor Cleanup<br/>Resource Management"]
    READ_OVERRIDE --> CONTENT_READ["Content Reading<br/>Symbolic Data Access"]
    WRITE_OVERRIDE --> CONTENT_WRITE["Content Writing<br/>Symbolic Data Storage"]
    
    FS_LOOKUP --> FD_ALLOC["File Descriptor Allocation<br/>New FD Assignment"]
    FD_CLEANUP --> FD_FREE["File Descriptor Release<br/>FD Deallocation"]
    CONTENT_READ --> SYM_BYTES["Symbolic Bytes<br/>Content Modeling"]
    CONTENT_WRITE --> STATE_UPDATE["Filesystem State Update<br/>Modified Content"]
    
    FD_ALLOC --> CRUCIBLE_SIM["Crucible Simulator<br/>Symbolic Execution Context"]
    FD_FREE --> CRUCIBLE_SIM
    SYM_BYTES --> CRUCIBLE_SIM
    STATE_UPDATE --> CRUCIBLE_SIM
    
    style OVERRIDE_DISPATCH fill:#e1f5fe
    style CRUCIBLE_SIM fill:#f3e5f5
```

These overrides leverage Crucible's symbolic I/O capabilities to maintain symbolic filesystem state while providing standard POSIX semantics for file operations.

Sources: [doc/builtins.md:113-116](), [grease-cli/tests/llvm/io-overrides-fs.llvm.cbl:11-18]()

## Standard Streams and File Descriptors

GREASE provides a POSIX-compatible environment with standard file descriptor mappings:

- **File Descriptor 0** (`stdin`): Standard input stream, empty by default
- **File Descriptor 1** (`stdout`): Standard output stream, not created by default
- **File Descriptor 2** (`stderr`): Standard error stream, not created by default

### Standard Stream Configuration

The `--sym-stdin N` flag populates stdin with `N` symbolic bytes, enabling analysis of programs that read from standard input. Standard output and error streams can be configured through the filesystem manifest.

```mermaid
graph LR
    subgraph "Standard Streams"
        STDIN["stdin (FD 0)<br/>--sym-stdin N bytes"]
        STDOUT["stdout (FD 1)<br/>Optional via manifest"]
        STDERR["stderr (FD 2)<br/>Optional via manifest"]
    end
    
    subgraph "File Descriptor Management"
        FD_TABLE["File Descriptor Table<br/>Open File Tracking"]
        FD_ALLOC["Dynamic FD Allocation<br/>open() return values"]
        FD_REUSE["FD Reuse Logic<br/>Available FD Selection"]
    end
    
    subgraph "Symbolic Content"
        SYM_INPUT["Symbolic Input Bytes<br/>stdin content"]
        SYM_OUTPUT["Symbolic Output State<br/>stdout/stderr writes"]
        FILE_CONTENT["Symbolic File Content<br/>Regular file data"]
    end
    
    STDIN --> FD_TABLE
    STDOUT --> FD_TABLE
    STDERR --> FD_TABLE
    
    FD_TABLE --> FD_ALLOC
    FD_ALLOC --> FD_REUSE
    
    SYM_INPUT --> STDIN
    SYM_OUTPUT --> STDOUT
    SYM_OUTPUT --> STDERR
    FILE_CONTENT --> FD_TABLE
    
    style FD_TABLE fill:#e1f5fe
    style SYM_INPUT fill:#e8f5e8
```

When standard streams are not configured via the filesystem manifest, their file descriptors may be reused by subsequent `open()` calls.

Sources: [doc/io.md:16-25](), [grease-cli/tests/llvm/extra/fs/system-manifest.json:3-4]()

## Filesystem Configuration

### Filesystem Root Setup

The `--fs-root <path>` flag specifies the root directory for the symbolic filesystem. This directory should contain:

1. **system-manifest.json**: Configuration file defining symbolic files and streams
2. **Actual files**: Concrete files that can be opened and read during analysis
3. **Directory structure**: Filesystem hierarchy for path resolution

### Symbolic File Manifest

The `system-manifest.json` file configures symbolic filesystem components:

```json
{
  "symbolicFiles": [["/symb", {"symbolicContentSize": 1}]],
  "useStdout": true,
  "useStderr": true
}
```

| Field | Purpose |
|-------|---------|
| `symbolicFiles` | Array of `[path, config]` pairs defining symbolic files |
| `useStdout` | Enable stdout as file descriptor 1 |
| `useStderr` | Enable stderr as file descriptor 2 |

The `symbolicContentSize` property specifies the number of symbolic bytes for the file content.

Sources: [grease-cli/tests/llvm/extra/fs/system-manifest.json:1-6](), [doc/io.md:9-12]()

## Usage Examples

### Basic File Operations

```crucible
; Open a symbolic file
(let p (alloca none (bv 64 6)))
(funcall @write-c-string p "/symb")
(let zero (ptr 32 0 (bv 32 0)))
(let fd (funcall @open p zero))

; Verify successful open (fd != -1)
(let off (ptr-offset 32 fd))
(assert! (not (equal? off (bv 32 0xffffffff))) "open() returned -1!")

; Read from the file
(let buf (alloca none (bv 64 1)))
(let one (ptr 64 0 (bv 64 1)))
(let bytes_read (funcall @read fd buf one))

; Close the file descriptor
(let result (funcall @close fd))
```

This example demonstrates opening a symbolic file `/symb`, reading its content, and properly closing the file descriptor.

### Error Handling Patterns

```crucible
; Attempt to close an already-closed descriptor
(let closed1 (funcall @close fd))
(let closed1-off (ptr-offset 32 closed1))
(assert! (not (equal? closed1-off (bv 32 0xffffffff))) "close() returned -1!")

; Second close should fail
(let closed2 (funcall @close fd))
(let closed2-off (ptr-offset 32 closed2))
(assert! (equal? closed2-off (bv 32 0xffffffff)) "close() didn't return -1!")
```

This pattern shows how to verify proper error handling for invalid file descriptor operations.

Sources: [grease-cli/tests/llvm/io-overrides-fs.llvm.cbl:20-44](), [grease-cli/tests/llvm/conc-fs.llvm.cbl:17-43]()

## Integration with Symbolic Execution

### File Content Concretization

During analysis, GREASE can concretize symbolic file content based on execution paths and constraints. The concretization process produces concrete byte sequences that satisfy the symbolic constraints encountered during execution.

```
Concretized filesystem:
  /symb
    00
```

This output shows the concrete content discovered for a symbolic file during analysis.

### S-Expression Override Integration

Programs can use specialized S-expression overrides for symbolic filesystem operations:

- `@read-bytes`: Read symbolic bytes from memory pointers
- `@read-c-string`: Read null-terminated strings from memory
- `@write-bytes`: Write byte arrays to memory locations  
- `@write-c-string`: Write strings to memory with null termination

These overrides provide higher-level abstractions for working with symbolic file content within S-expression programs.

Sources: [grease-cli/tests/llvm/conc-fs.llvm.cbl:45-49](), [doc/builtins.md:216-220]()

---

# Page: Preconditions and Refinement

# Preconditions and Refinement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/refinement.md](doc/refinement.md)
- [grease-cli/tests/llvm-bc/arg-di-types.c](grease-cli/tests/llvm-bc/arg-di-types.c)
- [grease-cli/tests/llvm/simple-shapes.llvm.cbl](grease-cli/tests/llvm/simple-shapes.llvm.cbl)
- [grease-cli/tests/llvm/types.llvm.cbl](grease-cli/tests/llvm/types.llvm.cbl)
- [grease-cli/tests/sanity/pass/dwarf-shape-recursive-tree/test.c](grease-cli/tests/sanity/pass/dwarf-shape-recursive-tree/test.c)
- [grease-cli/tests/sanity/pass/dwarf-shape-recursive/test.c](grease-cli/tests/sanity/pass/dwarf-shape-recursive/test.c)
- [grease-cli/tests/x86/json-shapes.x64.cbl](grease-cli/tests/x86/json-shapes.x64.cbl)
- [grease/src/Grease/Macaw/Dwarf.hs](grease/src/Grease/Macaw/Dwarf.hs)
- [grease/src/Grease/Shape/Simple.hs](grease/src/Grease/Shape/Simple.hs)

</details>



This page explains GREASE's iterative refinement process for automatically discovering sufficient preconditions for successful symbolic execution. It covers how to specify initial preconditions through various methods (CLI flags, JSON files, debug information) and how the refinement loop works to handle memory errors by progressively refining these preconditions.

For information about the underlying shape system and memory modeling, see [Shape System and Memory Modeling](#4.4). For details about the symbolic execution engine that uses these preconditions, see [Symbolic Execution Engine](#4.2).

## Understanding Preconditions

Preconditions in GREASE specify the initial state of memory and registers before symbolic execution begins. They are represented as a mapping from registers to **pointer shapes**, which describe the memory layout that each register is expected to point to.

### Pointer Shape Structure

```mermaid
graph TD
    PC["Preconditions<br/>(ArgShapes)"] --> RS["Register Shapes<br/>(Map Register → PtrShape)"]
    RS --> PS["PtrShape"]
    PS --> PST["PtrShape Types"]
    
    PST --> BV["ShapePtrBV<br/>(Raw bitvector)"]
    PST --> BVL["ShapePtrBVLit<br/>(Literal value)"]
    PST --> PTR["ShapePtr<br/>(Pointer to memory)"]
    
    PTR --> OFF["Offset"]
    PTR --> TGT["PtrTarget<br/>(Memory contents)"]
    
    TGT --> MS["MemShape Sequence"]
    MS --> MST["MemShape Types"]
    
    MST --> UNINIT["Uninitialized<br/>(raw bytes)"]
    MST --> INIT["Initialized<br/>(concrete bytes)"]
    MST --> EXACT["Exactly<br/>(tagged bytes)"]
    MST --> NESTED["Pointer<br/>(recursive shape)"]
```

Sources: [grease/src/Grease/Shape/Pointer.hs](), [doc/refinement.md:25-36]()

A pointer shape consists of:
- **Empty shapes**: Treated as raw bitvectors (no memory allocation)
- **Non-empty shapes**: Point to allocations with specific memory layouts
- **Pointee shapes**: Sequences describing memory contents:
  - `Uninitialized` - uninitialized bytes
  - `Initialized` - initialized bytes with concrete values
  - `Pointer` - nested pointer shapes (recursive structures)

## The Refinement Loop

GREASE uses an iterative refinement algorithm to automatically discover sufficient preconditions for successful symbolic execution.

### Refinement Algorithm Flow

```mermaid
flowchart TD
    START["Start with Minimal Preconditions"] --> SETUP["Setup Symbolic State<br/>(Grease.Setup)"]
    SETUP --> SIM["Symbolic Simulation<br/>(Crucible)"]
    SIM --> CHECK{{"Memory Error?"}}
    
    CHECK -->|No| SUCCESS["Analysis Complete<br/>(Sufficient Preconditions)"]
    CHECK -->|Yes| HEUR["Apply Heuristics<br/>(Grease.Heuristic)"]
    
    HEUR --> GROW["Heuristic Actions"]
    GROW --> EXPAND["Expand Allocations<br/>(Add bytes)"]
    GROW --> INITIALIZE["Initialize Memory<br/>(Uninit → Init)"]  
    GROW --> POINTERIZE["Create Pointers<br/>(Data → Pointer)"]
    
    EXPAND --> UPDATE["Update ArgShapes<br/>(Grease.Refine)"]
    INITIALIZE --> UPDATE
    POINTERIZE --> UPDATE
    
    UPDATE --> SETUP
    
    SUCCESS --> RESULT["Results & Diagnostics"]
    
    style CHECK fill:#f9f9f9
    style HEUR fill:#e8f4fd
    style SUCCESS fill:#e8f5e8
```

Sources: [doc/refinement.md:74-87](), [grease/src/Grease/Refine.hs]()

### Memory Error Types

The refinement loop handles several types of memory errors:
- **Out-of-bounds reads/writes**: Expand allocation sizes
- **Uninitialized reads**: Convert uninitialized memory to initialized
- **Type mismatches**: Replace data with pointer shapes
- **Null pointer dereferences**: Create valid allocations

## Specifying Initial Preconditions

GREASE provides multiple methods for specifying initial preconditions, with later methods overriding earlier ones:

### Method Priority (highest to lowest)

1. **Startup overrides** - Custom initialization functions
2. **CLI simple shapes** - Direct register value specification
3. **JSON shape files** - Complex shape specifications  
4. **Debug information** - DWARF/LLVM debug info extraction
5. **Minimal shapes** - Empty preconditions (default)

### Simple Shapes via CLI

```mermaid
graph LR
    CLI["CLI Flags"] --> SIMPLE["SimpleShape Types"]
    
    SIMPLE --> BUF_UNINIT["--arg-buf-uninit<br/>BufUninit"]
    SIMPLE --> BUF_INIT["--arg-buf-init<br/>BufInit"] 
    SIMPLE --> ARG_U32["--arg-u32<br/>ArgU32"]
    SIMPLE --> ARG_U64["--arg-u64<br/>ArgU64"]
    
    BUF_UNINIT --> PARSE["parseBufUninit"]
    BUF_INIT --> PARSE2["parseBufInit"]
    ARG_U32 --> PARSE3["parseArgU32"]
    ARG_U64 --> PARSE4["parseArgU64"]
    
    PARSE --> CONVERT["toShape"]
    PARSE2 --> CONVERT
    PARSE3 --> CONVERT
    PARSE4 --> CONVERT
    
    CONVERT --> SHAPE["Shape Objects"]
```

Sources: [grease/src/Grease/Shape/Simple.hs:43-53](), [grease-cli/tests/llvm/simple-shapes.llvm.cbl:9-14]()

| CLI Flag | Purpose | Example | Generated Shape |
|----------|---------|---------|-----------------|
| `--arg-buf-uninit` | Uninitialized buffer | `%0:4` | Pointer to 4 uninitialized bytes |
| `--arg-buf-init` | Initialized buffer | `%1:8` | Pointer to 8 initialized bytes |
| `--arg-u32` | 32-bit integer | `%2:42` | 32-bit bitvector with value 42 |
| `--arg-u64` | 64-bit integer | `%3:0x2a` | 64-bit bitvector with value 0x2a |

### JSON Shape Specification

JSON files provide a more expressive way to specify complex memory layouts:

```json
{
  "rax": {"type": "bytes", "size": 8},
  "rcx": {"type": "literal", "width": 64, "value": 42},
  "rdx": {
    "type": "pointer",
    "offset": 0,
    "target": [
      {"type": "uninitialized", "size": 4},
      {"type": "initialized", "size": 4}
    ]
  }
}
```

Sources: [grease-cli/tests/x86/json-shapes.x64.cbl:5](), [grease-cli/tests/x86/extra/json-shapes.json]()

### Debug Information Integration

GREASE can automatically extract type information from DWARF debug data to generate appropriate preconditions.

```mermaid
graph TB
    ELF["ELF Binary<br/>(with DWARF)"] --> EXTRACT["dwarfInfoFromElf<br/>(Data.Macaw.Dwarf)"]
    EXTRACT --> CU["CompileUnit[]<br/>(DWARF data)"]
    
    TARGET["Target Address"] --> LOOKUP["Address Resolution<br/>(addressToELFAddress)"]
    LOOKUP --> FIND["Find Subprogram<br/>(fromDwarfInfo)"]
    
    CU --> FIND
    FIND --> SUBPROG["Subprogram<br/>(Function prototype)"]
    
    SUBPROG --> PARAMS["Parameter Types<br/>(subParamMap)"]
    PARAMS --> CONVERT["Type Conversion<br/>(shapeFromDwarf)"]
    
    CONVERT --> SHAPES["Generated Shapes"]
    SHAPES --> MERGE["Shape Replacement<br/>(replaceShapes)"]
    
    INIT["Initial ArgShapes"] --> MERGE
    MERGE --> FINAL["Final ArgShapes"]
    
    style EXTRACT fill:#e8f4fd
    style CONVERT fill:#f0f8ff
    style FINAL fill:#e8f5e8
```

Sources: [grease/src/Grease/Macaw/Dwarf.hs:76-107](), [grease-cli/tests/llvm-bc/arg-di-types.c:5-6]()

#### DWARF Type Mapping

| DWARF Type | Generated Shape | Notes |
|------------|-----------------|-------|
| Integer types | `ShapePtrBV` | Raw bitvector values |
| Pointer types | `ShapePtr` | Points to target allocation |
| Struct types | `MemShape` sequence | Members with padding |
| Array types | Not supported | Requires bounds analysis |
| Recursive types | Bounded unrolling | Controlled by `--type-unrolling-bound` |

#### Recursive Type Handling

```c
struct llnode {
  int x;
  struct llnode *next;
};
```

With `--type-unrolling-bound 2`, this generates:
```
000002: [int][padding][ptr] -> 000003: [int][padding][ptr] -> 000004: [null]
```

Sources: [grease-cli/tests/sanity/pass/dwarf-shape-recursive/test.c:8-11](), [grease/src/Grease/Macaw/Dwarf.hs:183-193]()

## Refinement Heuristics

When memory errors occur, GREASE applies heuristics to refine preconditions:

### Heuristic Types

```mermaid
graph TD
    ERROR["Memory Error"] --> CLASSIFY["Error Classification"]
    
    CLASSIFY --> OOB["Out-of-Bounds<br/>Access"]
    CLASSIFY --> UNINIT["Uninitialized<br/>Read"]
    CLASSIFY --> TYPE["Type<br/>Mismatch"]
    
    OOB --> GROW["Grow Allocation<br/>(Add bytes)"]
    UNINIT --> INIT["Initialize Memory<br/>(Uninit → Init)"]
    TYPE --> POINT["Pointerize<br/>(Data → Pointer)"]
    
    GROW --> UPDATE["Update ArgShapes"]
    INIT --> UPDATE
    POINT --> UPDATE
    
    UPDATE --> RETRY["Retry Simulation"]
```

Sources: [doc/refinement.md:80-85]()

### Disabling Heuristics

Use `--no-heuristics` to disable automatic refinement:
- Forces explicit precondition specification
- Useful for testing specific memory layouts
- Required when using debug information for exact type checking

Sources: [doc/refinement.md:86](), [grease-cli/tests/sanity/pass/dwarf-shape-recursive/test.c:25]()

## Example: Complete Refinement Flow

This example shows how GREASE refines preconditions for a simple linked list function:

```c
struct llnode {
  int x;
  struct llnode *next;
};

int sum_list(struct llnode *in);
```

### Initial State (Minimal Preconditions)
```
%0: (empty) - treated as raw bitvector
```

### After First Error (Out-of-bounds read)
```
%0: 000000+0000000000000000
000000: (empty allocation)
```

### After Refinement (Structure access)
```
%0: 000000+0000000000000000  
000000: XX XX XX XX ## ## ## ## 000001+0000000000000000
000001: XX XX XX XX ## ## ## ## 00 00 00 00 00 00 00 00
```

### With Debug Information
```bash
grease --symbol sum_list --use-debug-info-types --no-heuristics
```

Directly generates the complete structure without iteration.

Sources: [grease-cli/tests/sanity/pass/dwarf-shape-recursive/test.c:13-21](), [grease-cli/tests/sanity/pass/dwarf-shape-recursive/test.c:25-27]()

---

# Page: Ghidra Integration

# Ghidra Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [doc/dev/ghidra-script-dev.md](doc/dev/ghidra-script-dev.md)
- [doc/dev/glossary.md](doc/dev/glossary.md)
- [doc/dev/haskell-idioms.md](doc/dev/haskell-idioms.md)
- [doc/dev/on-boarding.md](doc/dev/on-boarding.md)
- [doc/ghidra-plugin.md](doc/ghidra-plugin.md)
- [ghidra_scripts/grease.py](ghidra_scripts/grease.py)
- [scripts/lint/stale-todo.py](scripts/lint/stale-todo.py)
- [scripts/lint/whitespace.py](scripts/lint/whitespace.py)

</details>



This page explains how to use GREASE as a Ghidra plugin for interactive binary analysis and visualization of results within Ghidra's graphical interface. The plugin enables users to run GREASE analysis directly from Ghidra and view findings integrated into the reverse engineering workflow.

For command-line usage of GREASE, see [Command Line Interface](#3.1). For information about function overrides that can be used with the Ghidra plugin, see [Function Overrides](#3.2).

## Plugin Architecture

The GREASE Ghidra integration consists of a Python script that bridges Ghidra's analysis capabilities with GREASE's symbolic execution engine. The plugin leverages Ghidra's program analysis features to enhance GREASE's initial setup and presents results using Ghidra's visualization tools.

```mermaid
graph TB
    subgraph "Ghidra Environment"
        GHIDRA_UI["Ghidra CodeBrowser"]
        SCRIPT_MGR["Script Manager"]
        GREASE_PY["grease.py Script"]
        PROGRAM_DB["Program Database"]
        UI_ELEMENTS["UI Elements<br/>(Comments, Bookmarks, Colors)"]
    end
    
    subgraph "GREASE Integration Layer"
        ENV_CONFIG["Environment Configuration<br/>GHIDRA_GREASE_BIN<br/>GHIDRA_GREASE_OVERRIDES"]
        ADDR_CONVERT["Address Conversion<br/>ghidraAddressToGreaseOffset<br/>greaseOffsetToGhidraAddress"]
        PRECOND_GEN["Precondition Generation<br/>getGhidraInitialPrecondition"]
        RESULT_PARSE["Result Parsing<br/>parseGreaseResults"]
    end
    
    subgraph "GREASE Engine"
        GREASE_BIN["grease Binary"]
        JSON_OUTPUT["JSON Results"]
    end
    
    GHIDRA_UI --> SCRIPT_MGR
    SCRIPT_MGR --> GREASE_PY
    GREASE_PY --> ENV_CONFIG
    GREASE_PY --> PROGRAM_DB
    GREASE_PY --> ADDR_CONVERT
    GREASE_PY --> PRECOND_GEN
    
    GREASE_PY --> GREASE_BIN
    GREASE_BIN --> JSON_OUTPUT
    JSON_OUTPUT --> RESULT_PARSE
    RESULT_PARSE --> UI_ELEMENTS
    UI_ELEMENTS --> GHIDRA_UI
    
    PROGRAM_DB --> PRECOND_GEN
    ADDR_CONVERT --> GREASE_BIN
```

Sources: [ghidra_scripts/grease.py:1-917](), [doc/ghidra-plugin.md:1-54]()

## Installation and Setup

### Prerequisites

The Ghidra plugin requires:
- Ghidra version 11.0 or later (for Rust binary support)
- A standalone `grease` binary installation
- Optional: Override files for customizing function behavior

### Environment Configuration

The plugin uses two environment variables for configuration:

| Variable | Purpose | Default Behavior |
|----------|---------|------------------|
| `GHIDRA_GREASE_BIN` | Path to grease binary | Prompts user for path |
| `GHIDRA_GREASE_OVERRIDES` | Directory containing override files | Prompts user for directory |

Sources: [ghidra_scripts/grease.py:870-888](), [doc/ghidra-plugin.md:19-26]()

### Plugin Installation

The installation process involves configuring Ghidra's script directories and enabling the plugin:

```mermaid
flowchart TD
    START["Start Installation"] --> CLONE["Clone GREASE Repository"]
    CLONE --> GHIDRA_OPEN["Open Ghidra CodeBrowser"]
    GHIDRA_OPEN --> SCRIPT_DIR["Script Manager → Manage Script Directories"]
    SCRIPT_DIR --> ADD_PATH["Add ghidra_scripts/ path"]
    ADD_PATH --> FIND_SCRIPT["Find grease.py in Script Manager"]
    FIND_SCRIPT --> CHECK_TOOL["Check 'In Tool' checkbox"]
    CHECK_TOOL --> MENU_ITEM["GREASE Analysis added to Tools menu"]
    MENU_ITEM --> COMPLETE["Installation Complete"]
```

Sources: [doc/ghidra-plugin.md:27-38]()

## Usage Workflow

### Function Selection and Analysis

The plugin provides an interactive workflow for selecting and analyzing functions:

```mermaid
flowchart TD
    START["Tools → GREASE Analysis"] --> ENV_CHECK{"Environment Variables Set?"}
    ENV_CHECK -->|No| PROMPT_CONFIG["Prompt for Binary/Override Paths"]
    ENV_CHECK -->|Yes| FUNCTION_SELECT["Function Selection"]
    PROMPT_CONFIG --> FUNCTION_SELECT
    
    FUNCTION_SELECT --> CURRENT_FUNC{"Current Function Available?"}
    CURRENT_FUNC -->|Yes| SINGLE_CHOICE["Offer Current Function or List"]
    CURRENT_FUNC -->|No| FUNCTION_LIST["Show Function List"]
    SINGLE_CHOICE -->|Current| ANALYZE_SINGLE["Analyze Selected Function"]
    SINGLE_CHOICE -->|List| FUNCTION_LIST
    
    FUNCTION_LIST --> FILTER_FUNCS["Filter Out Thunks/External"]
    FILTER_FUNCS --> PAGINATED_SELECT["Paginated Selection (30 per page)"]
    PAGINATED_SELECT --> ANALYZE_MULTIPLE["Analyze Selected Functions"]
    
    ANALYZE_SINGLE --> GREASE_EXEC["Execute GREASE Analysis"]
    ANALYZE_MULTIPLE --> GREASE_EXEC
    GREASE_EXEC --> DISPLAY_RESULTS["Display Results in Ghidra"]
```

Sources: [ghidra_scripts/grease.py:805-866](), [ghidra_scripts/grease.py:902-914]()

### Precondition Generation

The plugin automatically generates initial preconditions based on Ghidra's type analysis:

```mermaid
graph TB
    subgraph "Type Analysis"
        FUNC_PARAMS["Function Parameters"]
        DATATYPE_INFO["Parameter Data Types"]
        PTR_ANALYSIS["Pointer Analysis"]
        SIZE_CALC["Size Calculation"]
    end
    
    subgraph "Precondition Generation"
        INDIRECTION["Indirection Level Detection"]
        SIZE_FILTER["Filter Large Types (>8 bytes)"]
        SHAPE_FILE["Generate Shapes JSON"]
        TEMP_FILE["Create Temporary File"]
    end
    
    subgraph "Generated Content"
        REG_BLOCK["Register Block<br/>(reg: blockId+offset)"]
        MEM_CONDITIONS["Memory Conditions<br/>(blockId: data layout)"]
        UNINIT_BYTES["Uninitialized Bytes (##)"]
    end
    
    FUNC_PARAMS --> DATATYPE_INFO
    DATATYPE_INFO --> PTR_ANALYSIS
    PTR_ANALYSIS --> SIZE_CALC
    SIZE_CALC --> INDIRECTION
    INDIRECTION --> SIZE_FILTER
    SIZE_FILTER --> SHAPE_FILE
    SHAPE_FILE --> REG_BLOCK
    SHAPE_FILE --> MEM_CONDITIONS
    MEM_CONDITIONS --> UNINIT_BYTES
    UNINIT_BYTES --> TEMP_FILE
```

Sources: [ghidra_scripts/grease.py:638-731]()

## Result Visualization

### Result Type Hierarchy

The plugin uses a class hierarchy to represent different types of analysis results:

```mermaid
classDiagram
    class GreaseResult {
        +tag: string
        +location: Address
        +msg: string
        +details: List[string]
        +printToConsole()
        +renderInGhidra()*
    }
    
    class GreaseCompleteFunction {
        +renderInGhidra()
        "Light blue background"
        "Analysis Completed bookmark"
    }
    
    class GreaseIncompleteFunction {
        +renderInGhidra()
        "Light gray background"
        "Analysis Incomplete bookmark"
    }
    
    class GreaseInstructionResult {
        +renderInGhidra()
        "Yellow background"
        "Pre-comment with details"
    }
    
    class GreaseFunctionConcreteState {
        +interestingState: List[string]
        +renderInGhidra()
        "Orange background"
        "Concrete state information"
    }
    
    GreaseResult <|-- GreaseCompleteFunction
    GreaseResult <|-- GreaseIncompleteFunction
    GreaseResult <|-- GreaseInstructionResult
    GreaseResult <|-- GreaseFunctionConcreteState
```

Sources: [ghidra_scripts/grease.py:185-341]()

### Visual Result Mapping

The plugin maps GREASE analysis results to Ghidra's visualization features:

| Result Type | Background Color | Comment Type | Bookmark Category |
|-------------|------------------|--------------|-------------------|
| Complete Analysis | Light Blue | Plate Comment | "Analysis Complete" |
| Bug Found | Yellow | Pre Comment | Bug type (e.g., "SafetyCondition") |
| Incomplete Analysis | Light Gray | Plate Comment | "Analysis Incomplete" |
| Concrete State | Orange | Plate Comment | "GREASE initial state" |

Sources: [ghidra_scripts/grease.py:246-289]()

## Technical Integration Details

### Address Space Conversion

The plugin handles address space differences between Ghidra and GREASE through conversion functions:

```mermaid
graph LR
    subgraph "Ghidra Address Space"
        GHIDRA_ADDR["Ghidra Address<br/>(with ImageBase)"]
        GHIDRA_BASE["currentProgram.getImageBase()"]
    end
    
    subgraph "ELF Address Space"
        ELF_BASE["ElfLoader.getElfOriginalImageBase()"]
        ELF_OFFSET["ELF File Offset"]
    end
    
    subgraph "GREASE Address Space"
        GREASE_OFFSET["GREASE Command Line Address"]
        GREASE_LOAD["GREASE Load Offset"]
        GREASE_OUTPUT["GREASE Output Address"]
    end
    
    GHIDRA_ADDR -->|"ghidraAddressToGreaseOffset"| GREASE_OFFSET
    GREASE_OUTPUT -->|"greaseOffsetToGhidraAddress"| GHIDRA_ADDR
    GHIDRA_BASE --> GREASE_OFFSET
    ELF_BASE --> GREASE_OFFSET
    GREASE_LOAD --> GHIDRA_ADDR
```

Sources: [ghidra_scripts/grease.py:112-154]()

### JSON Result Processing

The plugin processes GREASE's JSON output through a parsing pipeline:

```mermaid
flowchart TD
    JSON_OUT["GREASE JSON Output"] --> BATCH_STATUS["Extract batchStatus"]
    JSON_OUT --> LOAD_OFFSET["Extract batchLoadOffset"]
    
    BATCH_STATUS --> PARSE_SWITCH{"Parse by tag"}
    PARSE_SWITCH -->|"BatchBug"| PARSE_BUG["parseBatchBug"]
    PARSE_SWITCH -->|"BatchCouldNotInfer"| PARSE_INFER["parseBatchCouldNotInfer"]
    PARSE_SWITCH -->|"BatchChecks"| PARSE_CHECKS["parseBatchChecks"]
    PARSE_SWITCH -->|"BatchCantRefine"| PARSE_REFINE["parseBatchCantRefine"]
    PARSE_SWITCH -->|"BatchTimeout"| PARSE_TIMEOUT["parseBatchTimeout"]
    
    PARSE_BUG --> RESULT_OBJECTS["GreaseResult Objects"]
    PARSE_INFER --> RESULT_OBJECTS
    PARSE_CHECKS --> RESULT_OBJECTS
    PARSE_REFINE --> RESULT_OBJECTS
    PARSE_TIMEOUT --> RESULT_OBJECTS
    
    RESULT_OBJECTS --> RENDER["Render in Ghidra UI"]
```

Sources: [ghidra_scripts/grease.py:583-614](), [ghidra_scripts/grease.py:796-799]()

### GREASE Command Execution

The plugin constructs and executes GREASE commands with appropriate parameters:

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `--address` | `getGreaseFunctionStart(fn)` | Function entry point |
| `--json` | Always included | Enable JSON output |
| `--iters` | `MAX_ITERS` constant | Iteration limit |
| `--loop-bound` | `LOOP_BOUND` constant | Loop bound limit |
| `--timeout` | `TIMEOUT_MS` constant | Analysis timeout |
| `--req` | User selection | Optional requirements |
| `--overrides` | Override directory | Function overrides |
| `--rust` | `isRustProgram()` | Rust binary detection |
| `--initial-precondition` | Generated file | Type-based preconditions |

Sources: [ghidra_scripts/grease.py:734-772](), [ghidra_scripts/grease.py:73-75]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/dev/glossary.md](doc/dev/glossary.md)
- [doc/dev/haskell-idioms.md](doc/dev/haskell-idioms.md)
- [doc/dev/on-boarding.md](doc/dev/on-boarding.md)
- [doc/ghidra-plugin.md](doc/ghidra-plugin.md)
- [grease-cli/src/Grease/Cli.hs](grease-cli/src/Grease/Cli.hs)
- [grease-cli/src/Grease/Main.hs](grease-cli/src/Grease/Main.hs)
- [grease/src/Grease/Macaw.hs](grease/src/Grease/Macaw.hs)
- [grease/src/Grease/Macaw/Overrides.hs](grease/src/Grease/Macaw/Overrides.hs)
- [grease/src/Grease/Macaw/ResolveCall.hs](grease/src/Grease/Macaw/ResolveCall.hs)
- [grease/src/Grease/Macaw/SetupHook.hs](grease/src/Grease/Macaw/SetupHook.hs)
- [grease/src/Grease/Options.hs](grease/src/Grease/Options.hs)
- [grease/src/Grease/Refine.hs](grease/src/Grease/Refine.hs)

</details>



This document provides a technical deep-dive into GREASE's internal architecture, covering the symbolic execution engine, binary analysis pipeline, and key algorithms. For basic usage information, see [Getting Started](#2). For development environment setup, see [Development](#5).

## High-Level Architecture Overview

GREASE is built as a layered architecture that orchestrates multiple external frameworks to perform under-constrained symbolic execution on binaries and LLVM bitcode.

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["grease-cli<br/>Grease.Main"]
        GHIDRA["Ghidra Plugin<br/>grease.py"]
    end
    
    subgraph "Core Orchestration Layer" 
        MAIN["Main Analysis Engine<br/>simulateFile"]
        REFINE["Refinement Loop<br/>refinementLoop"]
        SETUP["Symbolic Setup<br/>Grease.Setup"]
    end
    
    subgraph "Binary Analysis Layer"
        MACAW_LOAD["Binary Loading<br/>Grease.Macaw.Load"]
        MACAW_DISC["Code Discovery<br/>discoverFunction"]
        MACAW_CFG["Macaw CFGs<br/>MC.ParsedBlock"]
    end
    
    subgraph "Symbolic Execution Layer"
        CRUCIBLE["Crucible Simulator<br/>C.executeCrucible"]
        WHAT4["What4 SMT Interface<br/>W4.ExprBuilder"]
        SOLVER["SMT Solvers<br/>Yices/Z3/CVC4"]
    end
    
    subgraph "Memory Modeling Layer"
        SHAPES["Shape System<br/>ArgShapes"]
        MEMORY["Memory Model<br/>Mem.MemImpl"]
        OVERRIDES["Function Overrides<br/>MacawSExpOverride"]
    end
    
    CLI --> MAIN
    GHIDRA --> CLI
    MAIN --> REFINE
    MAIN --> MACAW_LOAD
    REFINE --> SETUP
    REFINE --> CRUCIBLE
    MACAW_LOAD --> MACAW_DISC
    MACAW_DISC --> MACAW_CFG
    MACAW_CFG --> CRUCIBLE
    CRUCIBLE --> WHAT4
    WHAT4 --> SOLVER
    SETUP --> SHAPES
    SETUP --> MEMORY
    CRUCIBLE --> OVERRIDES
```

**Sources:** [grease-cli/src/Grease/Main.hs:13-28](), [grease/src/Grease/Refine.hs:67-75]()

## Core Data Flow Pipeline

The following diagram shows how data flows through GREASE's core analysis pipeline, from binary input to final results.

```mermaid
flowchart TD
    INPUT["Binary/LLVM Input<br/>FilePath"]
    
    subgraph "Format Detection"
        DETECT{"File Format<br/>Detection"}
    end
    
    subgraph "Macaw Pipeline"
        ELF_LOAD["ELF Loading<br/>Grease.Macaw.Load.load"]
        CODE_DISC["Code Discovery<br/>Discovery.analyzeFunction"]
        MACAW_TO_CRUC["macaw-symbolic<br/>Symbolic.mkCrucCFG"]
    end
    
    subgraph "LLVM Pipeline" 
        LLVM_PARSE["LLVM Parsing<br/>parseBitCodeFromFile"]
        LLVM_TO_CRUC["crucible-llvm<br/>Trans.translateModule"]
    end
    
    subgraph "Shared Execution"
        INIT_SHAPES["Initial Shapes<br/>minimalArgShapes"]
        REFINE_LOOP["Refinement Loop<br/>execAndRefine"]
        SYMBOLIC_EXEC["Symbolic Execution<br/>C.executeCrucible"]
        HEURISTICS["Heuristic Application<br/>macawHeuristics"]
    end
    
    RESULTS["Analysis Results<br/>BatchStatus"]
    
    INPUT --> DETECT
    DETECT -->|"ELF Binary"| ELF_LOAD
    DETECT -->|"LLVM Bitcode"| LLVM_PARSE
    
    ELF_LOAD --> CODE_DISC
    CODE_DISC --> MACAW_TO_CRUC
    
    LLVM_PARSE --> LLVM_TO_CRUC
    
    MACAW_TO_CRUC --> INIT_SHAPES
    LLVM_TO_CRUC --> INIT_SHAPES
    
    INIT_SHAPES --> REFINE_LOOP
    REFINE_LOOP --> SYMBOLIC_EXEC
    SYMBOLIC_EXEC -->|"Memory Errors"| HEURISTICS
    HEURISTICS --> REFINE_LOOP
    SYMBOLIC_EXEC -->|"Success"| RESULTS
```

**Sources:** [grease-cli/src/Grease/Main.hs:1023-1070](), [grease/src/Grease/Refine.hs:554-600]()

## Core Components Integration

GREASE integrates several major frameworks and components. The following table shows the key relationships:

| Component | Purpose | Key Types | Integration Point |
|-----------|---------|-----------|-------------------|
| **Macaw** | Binary disassembly and CFG recovery | `MC.ParsedBlock`, `MC.ArchSegmentOff` | [grease/src/Grease/Macaw.hs:11-19]() |
| **Crucible** | Symbolic execution engine | `C.CFG`, `C.ExecState` | [grease-cli/src/Grease/Main.hs:157-181]() |
| **What4** | SMT term representation | `W4.ExprBuilder`, `W4.SymExpr` | [grease-cli/src/Grease/Main.hs:191-195]() |
| **macaw-symbolic** | Macaw-to-Crucible translation | `Symbolic.MacawExt`, `Symbolic.MemModelConfig` | [grease/src/Grease/Macaw.hs:35-38]() |
| **crucible-llvm** | LLVM-to-Crucible translation | `Mem.MemImpl`, `Trans.ModuleTranslation` | [grease-cli/src/Grease/Main.hs:165-175]() |

## Architecture-Specific Components

GREASE supports multiple CPU architectures through a common interface defined in `ArchContext`:

```mermaid
graph LR
    subgraph "Architecture Abstraction"
        ARCH_CTX["ArchContext arch<br/>archVals, archInfo"]
    end
    
    subgraph "Supported Architectures"
        X86["x86-64<br/>Grease.Macaw.Arch.X86<br/>x86Ctx"]
        ARM["AArch32<br/>Grease.Macaw.Arch.AArch32<br/>armCtx"] 
        PPC32["PowerPC 32<br/>Grease.Macaw.Arch.PPC32<br/>ppc32Ctx"]
        PPC64["PowerPC 64<br/>Grease.Macaw.Arch.PPC64<br/>ppc64Ctx"]
    end
    
    subgraph "Architecture Services"
        REG_NAMES["Register Names<br/>RegNames"]
        STACK_PTR["Stack Pointer Shape<br/>archStackPtrShape"]
        INT_ARGS["Integer Arguments<br/>archIntegerArguments"]
        RELOCS["Relocation Support<br/>archRelocSupported"]
    end
    
    ARCH_CTX --> X86
    ARCH_CTX --> ARM
    ARCH_CTX --> PPC32
    ARCH_CTX --> PPC64
    
    X86 --> REG_NAMES
    ARM --> REG_NAMES
    X86 --> STACK_PTR
    ARM --> STACK_PTR
    X86 --> INT_ARGS
    ARM --> INT_ARGS
    X86 --> RELOCS
    ARM --> RELOCS
```

**Sources:** [grease-cli/src/Grease/Main.hs:122-125](), [grease/src/Grease/Macaw/Arch.hs:1-20]()

## Function Override System

GREASE provides a sophisticated function override system that supports multiple sources and types of function implementations:

```mermaid
graph TB
    subgraph "Override Sources"
        BUILTIN["Built-in Overrides<br/>builtinStubsOverrides"]
        USER_SEXP["S-Expression Overrides<br/>loadOverrides"]
        YAML_ADDR["YAML Address Overrides<br/>resolveOverridesYaml"]
    end
    
    subgraph "Override Processing"
        SEXP_PARSE["S-Expression Parser<br/>parseProgram"]
        OVERRIDE_MAP["Override Map Builder<br/>mkMacawOverrideMapWithBuiltins"]
        MACAW_OVERRIDE["Macaw Override Wrapper<br/>MacawSExpOverride"]
    end
    
    subgraph "Runtime Resolution"
        LOOKUP_FN["Function Lookup<br/>lookupFunctionHandle"]
        RESOLVE_CALL["Call Resolution<br/>lookupFunctionHandleResult"]
        PLT_STUBS["PLT Stub Resolution<br/>pltStubs"]
    end
    
    subgraph "Execution Integration"
        FN_BINDING["Function Binding<br/>C.bindFnHandle"]
        OVERRIDE_SIM["Override Simulation<br/>C.UseOverride"]
        CRUCIBLE_CALL["Crucible Call<br/>C.callOverride"]
    end
    
    BUILTIN --> OVERRIDE_MAP
    USER_SEXP --> SEXP_PARSE
    SEXP_PARSE --> OVERRIDE_MAP
    YAML_ADDR --> RESOLVE_CALL
    
    OVERRIDE_MAP --> MACAW_OVERRIDE
    MACAW_OVERRIDE --> LOOKUP_FN
    LOOKUP_FN --> RESOLVE_CALL
    RESOLVE_CALL --> PLT_STUBS
    
    PLT_STUBS --> FN_BINDING
    FN_BINDING --> OVERRIDE_SIM
    OVERRIDE_SIM --> CRUCIBLE_CALL
```

**Sources:** [grease/src/Grease/Macaw/Overrides.hs:11-21](), [grease/src/Grease/Macaw/ResolveCall.hs:11-25]()

## Memory Model Architecture

GREASE uses a layered memory model that combines Macaw's memory layout with Crucible-LLVM's symbolic memory:

```mermaid
graph TB
    subgraph "Binary Memory Layout"
        ELF_MEM["ELF Memory<br/>EL.Memory"]
        SEGMENTS["Memory Segments<br/>MM.MemSegment"]
        RELOCS["Relocations<br/>MM.Relocation"]
    end
    
    subgraph "Macaw Memory Model"
        MACAW_MEM["Macaw Memory<br/>emptyMacawMem"]
        PTR_TABLE["Pointer Table<br/>Symbolic.MemPtrTable"]
        GLOBAL_HOOKS["Global Memory Hooks<br/>globalMemoryHooks"]
    end
    
    subgraph "Crucible Memory Model"
        LLVM_MEM["LLVM Memory<br/>Mem.MemImpl"]
        MEM_CONFIG["Memory Config<br/>Symbolic.MemModelConfig"]
        MEM_OPS["Memory Operations<br/>Mem.doLoad, Mem.doStore"]
    end
    
    subgraph "GREASE Shape System"
        INITIAL_MEM["Initial Memory<br/>InitialMem"]
        SETUP_MEM["Setup Memory<br/>SetupMem"]
        ANNOTATIONS["Memory Annotations<br/>Anns.Annotations"]
    end
    
    ELF_MEM --> MACAW_MEM
    SEGMENTS --> PTR_TABLE
    RELOCS --> GLOBAL_HOOKS
    
    MACAW_MEM --> LLVM_MEM
    PTR_TABLE --> MEM_CONFIG
    GLOBAL_HOOKS --> MEM_CONFIG
    
    LLVM_MEM --> INITIAL_MEM
    MEM_CONFIG --> MEM_OPS
    
    INITIAL_MEM --> SETUP_MEM
    SETUP_MEM --> ANNOTATIONS
```

**Sources:** [grease/src/Grease/Macaw.hs:85-103](), [grease/src/Grease/Setup.hs:1-20]()

## Control Flow and State Management

The following diagram shows how GREASE manages execution state and control flow during symbolic execution:

```mermaid
stateDiagram-v2
    [*] --> ParseInput: "Binary/LLVM Input"
    
    ParseInput --> SetupInitial: "Format Detection"
    SetupInitial --> MinimalShapes: "Create ArchContext"
    MinimalShapes --> RefinementLoop: "Initial ArgShapes"
    
    state RefinementLoop {
        [*] --> SetupMemory: "Current ArgShapes"
        SetupMemory --> SymbolicExec: "InitialMem + Annotations"
        SymbolicExec --> CheckResults: "ExecResult + ProofObligations"
        
        CheckResults --> Success: "All goals proved"
        CheckResults --> ApplyHeuristics: "Memory errors found"
        CheckResults --> NoHeuristic: "Errors but no applicable heuristics"
        
        ApplyHeuristics --> RefineShapes: "Heuristic suggests refinement"
        ApplyHeuristics --> ReportBug: "Heuristic identifies bug"
        
        RefineShapes --> SetupMemory: "Updated ArgShapes"
        
        Success --> [*]: "RefinementSuccess"
        NoHeuristic --> [*]: "RefinementNoHeuristic" 
        ReportBug --> [*]: "RefinementBug"
    }
    
    RefinementLoop --> OutputResults: "RefinementSummary"
    OutputResults --> [*]: "BatchStatus"
```

**Sources:** [grease/src/Grease/Refine.hs:546-600](), [grease-cli/src/Grease/Main.hs:860-890]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [Dockerfile](Dockerfile)
- [cabal.project](cabal.project)
- [doc/dev/dev.md](doc/dev/dev.md)
- [doc/dev/glossary.md](doc/dev/glossary.md)
- [doc/dev/haskell-idioms.md](doc/dev/haskell-idioms.md)
- [doc/dev/on-boarding.md](doc/dev/on-boarding.md)
- [doc/diagrams/grease-diagrams.cabal](doc/diagrams/grease-diagrams.cabal)
- [doc/ghidra-plugin.md](doc/ghidra-plugin.md)
- [grease-aarch32/grease-aarch32.cabal](grease-aarch32/grease-aarch32.cabal)
- [grease-cli/grease-cli.cabal](grease-cli/grease-cli.cabal)
- [grease-cli/src/Grease/Cli.hs](grease-cli/src/Grease/Cli.hs)
- [grease-cli/src/Grease/Main.hs](grease-cli/src/Grease/Main.hs)
- [grease-ppc/grease-ppc.cabal](grease-ppc/grease-ppc.cabal)
- [grease-x86/grease-x86.cabal](grease-x86/grease-x86.cabal)
- [grease/grease.cabal](grease/grease.cabal)
- [grease/src/Grease/Options.hs](grease/src/Grease/Options.hs)
- [grease/src/Grease/Refine.hs](grease/src/Grease/Refine.hs)
- [grease/src/Grease/Shape/NoTag.hs](grease/src/Grease/Shape/NoTag.hs)

</details>



This section provides an overview of GREASE's modular architecture, covering the main packages, core libraries, architecture-specific extensions, and integration with external frameworks. For detailed information about the symbolic execution engine, see [Symbolic Execution Engine](#4.2). For binary analysis pipeline details, see [Binary Analysis Pipeline](#4.3).

GREASE is structured as a collection of coordinated Haskell packages that provide different capabilities. The architecture supports multiple CPU architectures through pluggable extensions and integrates with established frameworks like Crucible, Macaw, and What4 for symbolic execution and binary analysis.

## Package Structure

GREASE is organized into several packages that form a layered architecture:

```mermaid
graph TB
    subgraph "Command Line Interface"
        CLI["grease-cli<br/>Main executable and CLI"]
    end
    
    subgraph "Core Library"
        CORE["grease<br/>Core analysis engine"]
    end
    
    subgraph "Architecture Extensions"
        X86["grease-x86<br/>x86-64 support"]
        ARM["grease-aarch32<br/>AArch32 support"]
        PPC["grease-ppc<br/>PowerPC support"]
    end
    
    subgraph "External Frameworks"
        CRUCIBLE["crucible<br/>Symbolic execution"]
        MACAW["macaw-*<br/>Binary analysis"]
        WHAT4["what4<br/>SMT interface"]
    end
    
    CLI --> CORE
    CLI --> X86
    CLI --> ARM
    CLI --> PPC
    
    X86 --> CORE
    ARM --> CORE
    PPC --> CORE
    
    CORE --> CRUCIBLE
    CORE --> MACAW
    CORE --> WHAT4
```

**Package Dependencies and Responsibilities**

| Package | Primary Module | Key Responsibilities |
|---------|---------------|---------------------|
| `grease-cli` | `Grease.Main` | CLI parsing, architecture dispatch, main analysis orchestration |
| `grease` | `Grease.*` | Core analysis engine, shape system, refinement loop, setup |
| `grease-x86` | `Grease.Macaw.Arch.X86` | x86-64 architecture context and register mappings |
| `grease-aarch32` | `Grease.Macaw.Arch.AArch32` | AArch32 architecture context and register mappings |
| `grease-ppc` | `Grease.Macaw.Arch.PPC32/64` | PowerPC architecture context and register mappings |

Sources: [grease/grease.cabal:1-276](), [grease-cli/grease-cli.cabal:1-244](), [grease-x86/grease-x86.cabal:1-159](), [grease-aarch32/grease-aarch32.cabal:1-156](), [grease-ppc/grease-ppc.cabal:1-158](), [cabal.project:6-13]()

## Core Analysis Engine

The heart of GREASE is implemented in the `grease` package, which provides the main analysis algorithms and data structures:

```mermaid
graph TB
    subgraph "Entry Points"
        MAIN["Grease.Main<br/>simulateX86, simulateARM<br/>simulatePPC*, simulateLlvm"]
        CLI_OPTS["Grease.Cli<br/>optsFromArgs"]
    end
    
    subgraph "Core Analysis Loop"
        REFINE["Grease.Refine<br/>refinementLoop<br/>execAndRefine"]
        SETUP["Grease.Setup<br/>setup"]
        HEURISTIC["Grease.Heuristic<br/>RefineHeuristic"]
    end
    
    subgraph "Memory Modeling"
        SHAPES["Grease.Shape<br/>ArgShapes, Shape"]
        CONCRETIZE["Grease.Concretize<br/>ConcretizedData"]
        POINTER["Grease.Shape.Pointer<br/>PtrShape"]
    end
    
    subgraph "Binary Integration"
        MACAW_LOAD["Grease.Macaw.Load<br/>LoadedProgram"]
        MACAW_ARCH["Grease.Macaw.Arch<br/>ArchContext"]
        LLVM_MOD["Grease.LLVM<br/>LLVM module handling"]
    end
    
    CLI_OPTS --> MAIN
    MAIN --> REFINE
    REFINE --> SETUP
    REFINE --> HEURISTIC
    SETUP --> SHAPES
    HEURISTIC --> SHAPES
    SHAPES --> POINTER
    SETUP --> CONCRETIZE
    MAIN --> MACAW_LOAD
    MAIN --> MACAW_ARCH
    MAIN --> LLVM_MOD
```

**Core Analysis Functions**

The main analysis functions in [grease-cli/src/Grease/Main.hs:13-28]() provide entry points for different input formats:

- `simulateX86` / `simulateX86Syntax`: x86-64 binary and S-expression analysis
- `simulateARM` / `simulateARMSyntax`: AArch32 binary and S-expression analysis  
- `simulatePPC32` / `simulatePPC64`: PowerPC binary analysis
- `simulateLlvm` / `simulateLlvmSyntax`: LLVM bitcode and S-expression analysis
- `simulateFile`: Top-level dispatcher based on file format detection

Sources: [grease-cli/src/Grease/Main.hs:13-28](), [grease/src/Grease/Refine.hs:67-75](), [grease/grease.cabal:188-267]()

## Architecture Extension System

GREASE supports multiple CPU architectures through a pluggable extension system. Each architecture package provides an `ArchContext` that encapsulates architecture-specific details:

```mermaid
graph LR
    subgraph "Architecture Contexts"
        X86_CTX["x86Ctx<br/>Grease.Macaw.Arch.X86"]
        ARM_CTX["armCtx<br/>Grease.Macaw.Arch.AArch32"]
        PPC32_CTX["ppc32Ctx<br/>Grease.Macaw.Arch.PPC32"]
        PPC64_CTX["ppc64Ctx<br/>Grease.Macaw.Arch.PPC64"]
    end
    
    subgraph "Common Interface"
        ARCH_CONTEXT["ArchContext<br/>archVals, archInfo<br/>archRegOverrides"]
        REG_NAMES["RegNames<br/>Register mappings"]
        ARCH_RELOC["ArchReloc<br/>Relocation types"]
    end
    
    X86_CTX --> ARCH_CONTEXT
    ARM_CTX --> ARCH_CONTEXT
    PPC32_CTX --> ARCH_CONTEXT
    PPC64_CTX --> ARCH_CONTEXT
    
    ARCH_CONTEXT --> REG_NAMES
    ARCH_CONTEXT --> ARCH_RELOC
```

**Architecture Context Components**

Each `ArchContext` provides:
- Register name mappings via `RegNames` from [grease/src/Grease/Macaw/RegName.hs]()
- Architecture-specific information through Macaw's architecture interfaces
- Register override capabilities for initial symbolic state setup
- Relocation type definitions for binary loading

The architecture dispatch happens in [grease-cli/src/Grease/Main.hs:122-125]() where the appropriate context is selected:
- `x86Ctx` for x86-64
- `armCtx` for AArch32  
- `ppc32Ctx` / `ppc64Ctx` for PowerPC variants

Sources: [grease-cli/src/Grease/Main.hs:122-125](), [grease/src/Grease/Macaw/RegName.hs](), [grease-x86/src/Grease/Macaw/Arch/X86.hs](), [grease-aarch32/src/Grease/Macaw/Arch/AArch32.hs]()

## Framework Integration Layer

GREASE integrates with several external frameworks to provide its analysis capabilities:

```mermaid
graph TB
    subgraph "GREASE Integration"
        GREASE_MAIN["Grease.Main<br/>simulateMacawCfg"]
        MACAW_SETUP["Grease.Macaw.*<br/>Binary loading & CFG"]
        LLVM_SETUP["Grease.LLVM.*<br/>LLVM module handling"]
    end
    
    subgraph "Macaw Framework"
        MACAW_DISCOVERY["Data.Macaw.Discovery<br/>Code discovery"]
        MACAW_SYMBOLIC["Data.Macaw.Symbolic<br/>CFG translation"]
        MACAW_MEMORY["Data.Macaw.Memory<br/>Memory layout"]
    end
    
    subgraph "Crucible Framework"
        CRUCIBLE_CFG["Lang.Crucible.CFG<br/>Control flow graphs"]
        CRUCIBLE_SIM["Lang.Crucible.Simulator<br/>Symbolic execution"]
        CRUCIBLE_LLVM["Lang.Crucible.LLVM<br/>LLVM memory model"]
    end
    
    subgraph "What4 Framework"
        WHAT4_INTERFACE["What4.Interface<br/>Symbolic terms"]
        WHAT4_SOLVER["What4.Solver<br/>SMT solver backends"]
        WHAT4_EXPR["What4.Expr<br/>Expression builder"]
    end
    
    GREASE_MAIN --> MACAW_SETUP
    GREASE_MAIN --> LLVM_SETUP
    
    MACAW_SETUP --> MACAW_DISCOVERY
    MACAW_SETUP --> MACAW_SYMBOLIC
    MACAW_SETUP --> MACAW_MEMORY
    
    MACAW_SYMBOLIC --> CRUCIBLE_CFG
    LLVM_SETUP --> CRUCIBLE_LLVM
    CRUCIBLE_CFG --> CRUCIBLE_SIM
    CRUCIBLE_LLVM --> CRUCIBLE_SIM
    
    CRUCIBLE_SIM --> WHAT4_INTERFACE
    WHAT4_INTERFACE --> WHAT4_SOLVER
    WHAT4_INTERFACE --> WHAT4_EXPR
```

**Integration Points**

| Framework | GREASE Integration Module | Key Functions |
|-----------|--------------------------|---------------|
| Macaw | `Grease.Macaw.Load` | `load`, `LoadedProgram` |
| Macaw | `Grease.Macaw.Discovery` | `discoverFunction` |
| Crucible | `Grease.Setup` | `setup`, `initState` |
| Crucible | `Grease.Refine` | `execAndRefine`, `proveAndRefine` |
| What4 | `Grease.Solver` | `withSolverOnlineBackend` |

The integration flow starts in [grease-cli/src/Grease/Main.hs:803-831]() with `simulateMacawCfg`, which orchestrates the entire analysis pipeline from binary loading through symbolic execution to result reporting.

Sources: [grease-cli/src/Grease/Main.hs:803-831](), [grease/src/Grease/Macaw/Load.hs](), [grease/src/Grease/Setup.hs](), [grease/src/Grease/Solver.hs]()

## User Interface Components

GREASE provides multiple user interfaces built on top of the core analysis engine:

**Command Line Interface**

The CLI is implemented in [grease-cli/src/Grease/Cli.hs]() and provides:
- Option parsing via `optparse-applicative` in `optsFromArgs`
- Entrypoint specification (address, symbol, core dump)
- Analysis configuration (timeouts, bounds, path strategies)
- Override specification (S-expression files, YAML configs)

**Docker Integration**

The [Dockerfile:1-105]() provides a containerized deployment that:
- Includes SMT solvers (CVC4, CVC5, Yices, Z3)
- Builds GREASE from source in the container
- Provides both `grease` and `grease-tests` executables
- Supports multi-architecture builds (amd64, arm64)

**Ghidra Plugin**

The Ghidra integration (referenced in [doc/ghidra-plugin.md]()) allows:
- Interactive function selection within Ghidra's interface
- Graphical display of analysis results
- Integration with existing reverse engineering workflows

Sources: [grease-cli/src/Grease/Cli.hs:9-463](), [Dockerfile:1-105](), [doc/ghidra-plugin.md:1-54]()

## Configuration and Options System

GREASE uses a hierarchical options system defined in [grease/src/Grease/Options.hs]:

```mermaid
graph TB
    subgraph "Top-Level Options"
        OPTS["Opts<br/>optsJSON, optsVerbosity<br/>optsSimOpts"]
    end
    
    subgraph "Simulation Options"
        SIM_OPTS["SimOpts<br/>simProgPath, simEntryPoints<br/>simSolver, simPathStrategy"]
        BOUNDS_OPTS["BoundsOpts<br/>simLoopBound, simTimeout<br/>simSolverTimeout"]
        PRECOND_OPTS["InitialPreconditionOpts<br/>initPrecondPath<br/>initPrecondUseDebugInfo"]
    end
    
    subgraph "Analysis Configuration"
        PATH_STRAT["PathStrategy<br/>Dfs, Sse"]
        SOLVER_TYPE["Solver<br/>Yices, Z3, CVC4, CVC5"]
        MUTABLE_GLOBALS["MutableGlobalState<br/>Initialized, Symbolic<br/>Uninitialized"]
    end
    
    OPTS --> SIM_OPTS
    SIM_OPTS --> BOUNDS_OPTS
    SIM_OPTS --> PRECOND_OPTS
    
    SIM_OPTS --> PATH_STRAT
    SIM_OPTS --> SOLVER_TYPE
    SIM_OPTS --> MUTABLE_GLOBALS
```

The options system supports:
- **Path Strategies**: DFS vs SSE exploration modes
- **Solver Selection**: Multiple SMT solver backends
- **Timeout Configuration**: Analysis and solver-specific timeouts  
- **Initial Conditions**: Precondition files, debug info usage, simple shapes
- **Override Configuration**: S-expression and YAML override files

Sources: [grease/src/Grease/Options.hs:1-222](), [grease-cli/src/Grease/Cli.hs:114-155]()

---

# Page: Symbolic Execution Engine

# Symbolic Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grease-cli/src/Grease/Cli.hs](grease-cli/src/Grease/Cli.hs)
- [grease-cli/src/Grease/Main.hs](grease-cli/src/Grease/Main.hs)
- [grease/src/Grease/Concretize.hs](grease/src/Grease/Concretize.hs)
- [grease/src/Grease/Concretize/ToConcretize.hs](grease/src/Grease/Concretize/ToConcretize.hs)
- [grease/src/Grease/LLVM.hs](grease/src/Grease/LLVM.hs)
- [grease/src/Grease/LLVM/Overrides.hs](grease/src/Grease/LLVM/Overrides.hs)
- [grease/src/Grease/Macaw/SimulatorState.hs](grease/src/Grease/Macaw/SimulatorState.hs)
- [grease/src/Grease/Options.hs](grease/src/Grease/Options.hs)
- [grease/src/Grease/Refine.hs](grease/src/Grease/Refine.hs)

</details>



This document covers how GREASE orchestrates symbolic execution using the Crucible symbolic execution framework, What4 SMT solver interface, and GREASE's iterative refinement loop. For details about the refinement loop's heuristics and error analysis, see [Refinement Loop and Heuristics](#4.5). For information about the shape system that provides memory preconditions, see [Shape System and Memory Modeling](#4.4).

## Core Execution Orchestration

GREASE's symbolic execution engine coordinates multiple components to achieve under-constrained symbolic execution with automatic precondition discovery. The main orchestration happens in `Grease.Main`, which provides different entry points for various input formats and architectures.

```mermaid
graph TB
    subgraph "Entry Points"
        simulateFile["simulateFile"]
        simulateX86["simulateX86"]
        simulateARM["simulateARM"] 
        simulatePPC32["simulatePPC32"]
        simulateLlvm["simulateLlvm"]
    end
    
    subgraph "Core Orchestration"
        simulateMacawCfg["simulateMacawCfg"]
        simulateLlvmCfg["simulateLlvmCfg"]
        refinementLoop["refinementLoop"]
        execAndRefine["execAndRefine"]
    end
    
    subgraph "Execution Backends"
        crucibleSim["Crucible Simulator"]
        macawExt["MacawExt"]
        llvmExt["LLVM Extension"]
    end
    
    subgraph "External Frameworks"
        what4["What4 SMT Interface"]
        solver["SMT Solver (Yices/Z3/etc)"]
    end
    
    simulateFile --> simulateX86
    simulateFile --> simulateARM
    simulateFile --> simulatePPC32
    simulateFile --> simulateLlvm
    
    simulateX86 --> simulateMacawCfg
    simulateARM --> simulateMacawCfg
    simulatePPC32 --> simulateMacawCfg
    simulateLlvm --> simulateLlvmCfg
    
    simulateMacawCfg --> refinementLoop
    simulateLlvmCfg --> refinementLoop
    
    refinementLoop --> execAndRefine
    execAndRefine --> crucibleSim
    
    crucibleSim --> macawExt
    crucibleSim --> llvmExt
    crucibleSim --> what4
    what4 --> solver
```

**Main Entry Points and Architecture Dispatch**

The `simulateFile` function in `Grease.Main` serves as the primary dispatcher, determining the appropriate execution path based on input file format and target architecture. Binary files are handled through architecture-specific functions like `simulateX86`, `simulateARM`, and `simulatePPC32`, while LLVM bitcode files use `simulateLlvm`.

Sources: [grease-cli/src/Grease/Main.hs:25-27](), [grease-cli/src/Grease/Main.hs:1053-1088]()

## Refinement Loop Architecture

The heart of GREASE's symbolic execution engine is the refinement loop, which iteratively refines preconditions until symbolic execution succeeds or determines that refinement is impossible.

```mermaid
graph TB
    subgraph "Refinement Loop States"
        initArgs["Initial ArgShapes"]
        setupMem["Setup Memory & Registers"]
        symExec["Symbolic Execution"]
        proveGoals["Prove Goals"]
        result["ProveRefineResult"]
    end
    
    subgraph "ProveRefineResult Types"
        success["ProveSuccess"]
        bug["ProveBug"]
        noHeuristic["ProveNoHeuristic"] 
        cantRefine["ProveCantRefine"]
        refine["ProveRefine"]
    end
    
    subgraph "Refinement Decision"
        heuristics["Apply Heuristics"]
        updateShapes["Update ArgShapes"]
    end
    
    initArgs --> setupMem
    setupMem --> symExec
    symExec --> proveGoals
    proveGoals --> result
    
    result --> success
    result --> bug
    result --> noHeuristic
    result --> cantRefine
    result --> refine
    
    refine --> heuristics
    heuristics --> updateShapes
    updateShapes --> setupMem
    
    success --> End1["Analysis Complete"]
    bug --> End2["Bug Found"]
    noHeuristic --> End3["Possible Bug"]
    cantRefine --> End4["Cannot Refine"]
```

**Refinement Loop Implementation**

The `refinementLoop` function in `Grease.Refine` implements the core iterative logic. It takes initial `ArgShapes` and repeatedly calls a provided function (typically `execAndRefine`) until one of several terminal conditions is reached:

- `ProveSuccess`: All goals were proven successfully
- `ProveBug`: A definite bug was found
- `ProveNoHeuristic`: Goals failed but no refinement was identified
- `ProveCantRefine`: Refinement cannot continue for explicit reasons
- `ProveRefine`: A refined precondition was generated

Sources: [grease/src/Grease/Refine.hs:554-601](), [grease/src/Grease/Refine.hs:197-208]()

## Symbolic Execution Backends

GREASE supports two primary symbolic execution backends, each tailored to different input formats and use cases.

```mermaid
graph TB
    subgraph "Input Processing"
        elfBinary["ELF Binary"]
        llvmBitcode["LLVM Bitcode"]
        sexpProg["S-Expression Program"]
    end
    
    subgraph "Backend Selection"
        macawPath["Macaw Backend"]
        llvmPath["LLVM Backend"]
    end
    
    subgraph "Crucible Extensions"
        macawExt["MacawExt arch"]
        llvmExt["LLVM Extension"]
    end
    
    subgraph "Memory Models"
        macawMem["MacawLazySimulatorState"]
        llvmMem["LLVM Memory Model"]
    end
    
    subgraph "Execution Context"
        macawCfgConfig["MacawCfgConfig"]
        llvmContext["LLVMContext"]
        execFeats["Execution Features"]
    end
    
    elfBinary --> macawPath
    llvmBitcode --> llvmPath
    sexpProg --> llvmPath
    
    macawPath --> macawExt
    llvmPath --> llvmExt
    
    macawExt --> macawMem
    llvmExt --> llvmMem
    
    macawPath --> macawCfgConfig
    llvmPath --> llvmContext
    macawCfgConfig --> execFeats
    llvmContext --> execFeats
```

**Macaw Backend for Binary Analysis**

The Macaw backend handles ELF binaries through the `simulateMacawCfg` function. It uses `MacawCfgConfig` to encapsulate binary-specific information like data layout, symbol maps, PLT stubs, and memory layout. The `MacawExt` provides architecture-specific symbolic execution semantics.

**LLVM Backend for Bitcode and S-Expressions**

The LLVM backend processes LLVM bitcode and S-expression programs through `simulateLlvmCfg`. It relies on Crucible-LLVM's translation infrastructure and uses the standard LLVM extension for symbolic execution semantics.

Sources: [grease-cli/src/Grease/Main.hs:424-445](), [grease-cli/src/Grease/Main.hs:803-832](), [grease/src/Grease/LLVM.hs:38-71]()

## Execution Strategies and Path Management

GREASE provides two execution strategies for managing symbolic execution paths, configurable through the `PathStrategy` option.

| Strategy | Description | Path Merging | Exploration Order |
|----------|-------------|--------------|------------------|
| `Dfs` | Depth-first search | Never merge paths | Depth-first traversal |
| `Sse` | Static symbolic execution | Always merge at join points | Single path with merging |

```mermaid
graph TB
    subgraph "Execution Configuration"
        pathStrat["PathStrategy"]
        execFeats["Execution Features"]
        boundsOpts["BoundsOpts"]
    end
    
    subgraph "Path Strategy Types"
        dfs["Dfs - Depth First"]
        sse["Sse - Static Symbolic"]
    end
    
    subgraph "Execution Features"
        boundExec["boundedExecFeature"]
        boundRec["boundedRecursionFeature"]
        pathSat["pathSatisfiabilityFeature"]
        profiler["greaseProfilerFeature"]
        debugger["debugger"]
        branchTracer["greaseBranchTracerFeature"]
    end
    
    subgraph "Bounds and Limits"
        loopBound["LoopBound"]
        maxIters["simMaxIters"]
        timeout["simTimeout"]
        solverTimeout["simSolverTimeout"]
    end
    
    pathStrat --> dfs
    pathStrat --> sse
    
    execFeats --> boundExec
    execFeats --> boundRec
    execFeats --> pathSat
    execFeats --> profiler
    execFeats --> debugger
    execFeats --> branchTracer
    
    boundsOpts --> loopBound
    boundsOpts --> maxIters
    boundsOpts --> timeout
    boundsOpts --> solverTimeout
```

**Execution Features**

GREASE integrates several Crucible execution features to enhance symbolic execution:

- `boundedExecFeature` and `boundedRecursionFeature`: Enforce loop and recursion bounds
- `pathSatisfiabilityFeature`: Check path satisfiability during execution
- `greaseProfilerFeature`: Collect performance profiling data
- `greaseBranchTracerFeature`: Track branch coverage information

Sources: [grease/src/Grease/Options.hs:42-58](), [grease/src/Grease/Refine.hs:467-473](), [grease-cli/src/Grease/Main.hs:636-671]()

## Integration with External Frameworks

GREASE's symbolic execution engine is built on top of several external frameworks, each serving specific roles in the execution pipeline.

```mermaid
graph TB
    subgraph "GREASE Core"
        refineLoop["refinementLoop"]
        execAndRefine["execAndRefine"]
        proveAndRefine["proveAndRefine"]
    end
    
    subgraph "Crucible Framework"
        crucibleSim["C.executeCrucible"]
        crucibleDFS["C.executeCrucibleDFSPaths"]
        proveGoals["C.proveGoals"]
        proofObligation["C.ProofObligation"]
    end
    
    subgraph "What4 SMT Interface"
        exprBuilder["W4.ExprBuilder"]
        onlineBackend["C.OnlineBackend"]
        groundEvalFn["W4.GroundEvalFn"]
        solverAdapter["solverAdapter"]
    end
    
    subgraph "Solver Backends"
        yices["Yices"]
        z3["Z3"]
        cvc4["CVC4"]
        abc["ABC"]
    end
    
    subgraph "Error Handling"
        errorCallbacks["ErrorCallbacks"]
        llvmErr["llvmErrCallback"]
        macawAssert["macawAssertionCallback"]
        errorMap["errorMap"]
    end
    
    refineLoop --> execAndRefine
    execAndRefine --> crucibleSim
    execAndRefine --> crucibleDFS
    execAndRefine --> proveAndRefine
    
    proveAndRefine --> proveGoals
    proveGoals --> proofObligation
    
    crucibleSim --> exprBuilder
    crucibleSim --> onlineBackend
    proveAndRefine --> groundEvalFn
    proveAndRefine --> solverAdapter
    
    solverAdapter --> yices
    solverAdapter --> z3
    solverAdapter --> cvc4
    solverAdapter --> abc
    
    execAndRefine --> errorCallbacks
    errorCallbacks --> llvmErr
    errorCallbacks --> macawAssert
    errorCallbacks --> errorMap
```

**Crucible Integration**

The engine delegates symbolic execution to Crucible through `C.executeCrucible` (for SSE strategy) or `C.executeCrucibleDFSPaths` (for DFS strategy). Goals generated during execution are proven using `C.proveGoals` with custom proof combiners and consumers.

**What4 SMT Integration**

What4 provides the SMT solver interface through `W4.ExprBuilder` for symbolic expression construction and `C.OnlineBackend` for maintaining solver state. The `solverAdapter` function maps GREASE's `Solver` enum to What4's solver interfaces.

**Error Tracking**

The `ErrorCallbacks` structure integrates error reporting from both Crucible-LLVM and Macaw. The `llvmErrCallback` handles LLVM memory model errors, while `macawAssertionCallback` processes Macaw-specific assertions. All errors are tracked in an `errorMap` for later analysis by heuristics.

Sources: [grease/src/Grease/Refine.hs:235-265](), [grease/src/Grease/Refine.hs:368-390](), [grease/src/Grease/Refine.hs:418-431](), [grease/src/Grease/Solver.hs]()

---

# Page: Binary Analysis Pipeline

# Binary Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/diagrams/app/Main.hs](doc/diagrams/app/Main.hs)
- [grease-aarch32/src/Grease/Macaw/Arch/AArch32.hs](grease-aarch32/src/Grease/Macaw/Arch/AArch32.hs)
- [grease-ppc/src/Grease/Macaw/Arch/PPC32.hs](grease-ppc/src/Grease/Macaw/Arch/PPC32.hs)
- [grease-ppc/src/Grease/Macaw/Arch/PPC64.hs](grease-ppc/src/Grease/Macaw/Arch/PPC64.hs)
- [grease-x86/src/Grease/Macaw/Arch/X86.hs](grease-x86/src/Grease/Macaw/Arch/X86.hs)
- [grease/src/Grease/AssertProperty.hs](grease/src/Grease/AssertProperty.hs)
- [grease/src/Grease/BranchTracer.hs](grease/src/Grease/BranchTracer.hs)
- [grease/src/Grease/Macaw.hs](grease/src/Grease/Macaw.hs)
- [grease/src/Grease/Macaw/Arch.hs](grease/src/Grease/Macaw/Arch.hs)
- [grease/src/Grease/Macaw/Load.hs](grease/src/Grease/Macaw/Load.hs)
- [grease/src/Grease/Macaw/Load/Relocation.hs](grease/src/Grease/Macaw/Load/Relocation.hs)
- [grease/src/Grease/Macaw/Memory.hs](grease/src/Grease/Macaw/Memory.hs)
- [grease/src/Grease/Macaw/Overrides.hs](grease/src/Grease/Macaw/Overrides.hs)
- [grease/src/Grease/Macaw/ResolveCall.hs](grease/src/Grease/Macaw/ResolveCall.hs)
- [grease/src/Grease/Macaw/SetupHook.hs](grease/src/Grease/Macaw/SetupHook.hs)
- [grease/src/Grease/Macaw/SimulatorHooks.hs](grease/src/Grease/Macaw/SimulatorHooks.hs)

</details>



This document describes GREASE's binary analysis pipeline, which transforms ELF binaries into symbolic execution-ready representations. The pipeline handles binary loading, code discovery, memory model setup, and function resolution to prepare binaries for analysis with the Crucible symbolic execution framework.

For information about the symbolic execution engine that operates on the pipeline's output, see [Symbolic Execution Engine](#4.2). For details about the Shape System that models memory layouts, see [Shape System and Memory Modeling](#4.4).

## Pipeline Overview

The binary analysis pipeline transforms raw ELF binaries through several stages to produce executable Crucible CFGs. The process integrates Macaw for disassembly with GREASE's memory modeling and function resolution systems.

```mermaid
flowchart TD
    ELF["ELF Binary Input"] --> LOAD["Binary Loading<br/>Grease.Macaw.Load"]
    LOAD --> LOADED["LoadedProgram<br/>• Memory segments<br/>• Symbol table<br/>• Entrypoints"]
    
    LOADED --> MEM_SETUP["Memory Setup<br/>Grease.Macaw.emptyMacawMem"]
    MEM_SETUP --> MEM_MODEL["Memory Model<br/>• Initial memory<br/>• Pointer table<br/>• Relocation handling"]
    
    LOADED --> DISCOVERY["Code Discovery<br/>Macaw Discovery"]
    DISCOVERY --> CFG_GEN["CFG Generation<br/>macaw-symbolic"]
    CFG_GEN --> CRUCIBLE_CFG["Crucible CFGs"]
    
    MEM_MODEL --> RESOLVE["Function Resolution<br/>Grease.Macaw.ResolveCall"]
    CRUCIBLE_CFG --> RESOLVE
    RESOLVE --> EXECUTABLE["Executable Analysis<br/>Ready for Crucible"]
    
    ARCH_CTX["Architecture Context<br/>Grease.Macaw.Arch"] --> MEM_SETUP
    ARCH_CTX --> RESOLVE
    ARCH_CTX --> CFG_GEN
```

Sources: [grease/src/Grease/Macaw/Load.hs:91-179](), [grease/src/Grease/Macaw.hs:85-118](), [grease/src/Grease/Macaw/ResolveCall.hs:570-596]()

## Binary Loading Process

The loading process handles ELF binary parsing, symbol resolution, and entrypoint discovery through the `Grease.Macaw.Load` module.

### LoadedProgram Structure

```mermaid
classDiagram
    class LoadedProgram {
        +LoadedBinary progLoadedBinary
        +LoadOptions progLoadOptions  
        +Map progSymMap
        +Map progDynFunMap
        +Map progEntrypointAddrs
    }
    
    class LoadOptions {
        +Maybe loadOffset
        +Bool isPIE
    }
    
    class EntrypointResolution {
        +EntrypointSymbolName
        +EntrypointAddress
        +EntrypointCoreDump
    }
    
    LoadedProgram --> LoadOptions
    LoadedProgram --> EntrypointResolution
```

The `load` function creates a `LoadedProgram` by:

1. **Load Options Configuration**: Determines PIE vs non-PIE loading strategy
2. **Symbol Table Processing**: Extracts function symbols and dynamic symbols  
3. **Entrypoint Resolution**: Resolves user-specified entrypoints to addresses
4. **Dynamic Function Mapping**: Creates symbol name to address mappings

| Load Strategy | PIE Binary | Non-PIE Binary |
|---------------|------------|----------------|
| Base Address | `0x10000000` offset | Original addresses |
| Null Pointer | Protected by offset | At risk |
| Use Case | Position-independent | Fixed addressing |

Sources: [grease/src/Grease/Macaw/Load.hs:82-89](), [grease/src/Grease/Macaw/Load.hs:91-179]()

### Relocation Handling

The pipeline processes ELF relocations to ensure proper address resolution:

```mermaid
graph LR
    RELA[".rela.dyn Section"] --> DECODE["Decode Relocations<br/>elfRelocationMap"]
    REL[".rel.dyn Section"] --> DECODE
    DECODE --> MAP["Relocation Map<br/>Address → Type"]
    MAP --> HOOKS["Global Memory Hooks<br/>populateRelocation"]
    
    HOOKS --> REL_TYPE{"Relocation Type"}
    REL_TYPE -->|"RelativeReloc"| REL_HOOK["relativeRelocHook"]
    REL_TYPE -->|"SymbolReloc"| SYM_HOOK["symbolRelocHook"] 
    REL_TYPE -->|"Unsupported"| SYMBOLIC["Symbolic Bytes"]
```

Sources: [grease/src/Grease/Macaw/Load/Relocation.hs:44-68](), [grease/src/Grease/Macaw.hs:120-154]()

## Memory Model Setup

GREASE configures a specialized memory model that bridges Macaw's binary representation with Crucible's symbolic execution requirements.

### Memory Initialization Pipeline

```mermaid
sequenceDiagram
    participant Load as "Binary Loading"
    participant Empty as "emptyMacawMem"  
    participant Hooks as "GlobalMemoryHooks"
    participant Config as "MemModelConfig"
    participant Crucible as "Crucible Memory"
    
    Load->>Empty: ELF Memory + Relocations
    Empty->>Hooks: Create memory hooks
    Hooks->>Empty: Populated memory
    Empty->>Config: Initial MemModelConfig
    Config->>Config: Add function/syscall lookup
    Config->>Crucible: Ready for symbolic execution
```

The `emptyMacawMem` function creates the initial memory state with:

- **Global Memory Hooks**: Handle relocation population during memory reads
- **Mutable Global Strategy**: Configurable initialization (symbolic/concrete/uninitialized)  
- **Pointer Table**: Maps memory regions to LLVM pointers
- **Relocation Assertions**: Validates supported relocation types on access

### Memory Model Configuration

The `MemModelConfig` is built in two phases to break dependency cycles:

1. **Initial Configuration** (`memConfigInitial`): Basic memory operations without function lookup
2. **Enhanced Configuration** (`memConfigWithHandles`): Adds function and syscall resolution

```mermaid
graph TB
    INITIAL["memConfigInitial<br/>• Basic memory ops<br/>• Relocation checking<br/>• Pointer resolution"] 
    
    HANDLES["memConfigWithHandles<br/>• Function lookup<br/>• Syscall lookup<br/>• Override dispatch"]
    
    OVERRIDES["Override Map<br/>mkMacawOverrideMap"] 
    
    INITIAL --> HANDLES
    OVERRIDES --> HANDLES
    HANDLES --> CRUCIBLE["Crucible Execution"]
```

Sources: [grease/src/Grease/Macaw.hs:345-382](), [grease/src/Grease/Macaw.hs:401-446]()

## Code Discovery and CFG Generation

The pipeline uses Macaw for incremental code discovery, converting machine code to Crucible CFGs on demand.

### Incremental Discovery Process

```mermaid
stateDiagram-v2
    [*] --> FunctionCall
    FunctionCall --> AddressResolution
    AddressResolution --> CacheCheck
    
    CacheCheck --> CachedCFG : Found in cache
    CacheCheck --> Discovery : Not found
    
    Discovery --> MacawDiscovery
    MacawDiscovery --> CFGGeneration  
    CFGGeneration --> SSAConversion
    SSAConversion --> CacheStore
    CacheStore --> ExecuteCFG
    
    CachedCFG --> ExecuteCFG
    ExecuteCFG --> [*]
```

The `discoverFuncAddr` function implements incremental discovery:

1. **Address Validation**: Ensures the target address is in an executable segment
2. **Macaw Discovery**: Uses `discoverFunction` to generate register-based CFG
3. **SSA Conversion**: Converts to static single assignment form
4. **Handle Registration**: Caches the CFG handle for future calls

### Function Resolution Pipeline

The `lookupFunctionHandle` function implements a sophisticated resolution strategy:

```mermaid
flowchart TD
    CALL["Function Call"] --> RESOLVE["resolveSymBV<br/>Concretize Address"]
    RESOLVE --> CONCRETE{"Concrete Address?"}
    
    CONCRETE -->|No| SYMBOLIC["Skip or Error<br/>Based on flags"]
    CONCRETE -->|Yes| VALID{"Valid Address?"}
    
    VALID -->|No| INVALID["Skip or Error<br/>Based on flags"]
    VALID -->|Yes| LOOKUP["Address Lookup"]
    
    LOOKUP --> CACHED{"In CFG Cache?"}
    CACHED -->|Yes| USE_CACHED["Use Cached CFG"]
    
    CACHED -->|No| PLT_CHECK{"PLT Stub?"}
    PLT_CHECK -->|Yes| PLT_RESOLVE["Resolve PLT Target"]
    PLT_CHECK -->|No| EXECUTABLE{"Executable Segment?"}
    
    EXECUTABLE -->|Yes| DISCOVER["Incremental Discovery"]
    EXECUTABLE -->|No| SKIP["Skip Function"]
    
    PLT_RESOLVE --> PLT_TARGET{"Has Override?"}
    PLT_TARGET -->|Yes| USE_OVERRIDE["Use Override"]
    PLT_TARGET -->|No| SKIP
    
    DISCOVER --> USE_DISCOVERED["Use Discovered CFG"]
```

Sources: [grease/src/Grease/Macaw/ResolveCall.hs:264-385](), [grease/src/Grease/Macaw/ResolveCall.hs:570-596]()

## Architecture Integration

GREASE supports multiple architectures through the `ArchContext` abstraction, which provides architecture-specific operations and configurations.

### Architecture Context Structure

```mermaid
classDiagram
    class ArchContext {
        +ArchitectureInfo archInfo
        +getIP() archGetIP
        +ArchReg archPcReg  
        +GenArchVals archVals
        +relocSupported() archRelocSupported
        +integerArguments() archIntegerArguments
        +integerReturnRegisters() archIntegerReturnRegisters
        +functionReturnAddr() archFunctionReturnAddr
        +syscallMappings archSyscallCodeMapping
        +PtrShape archStackPtrShape
        +initGlobals() archInitGlobals
        +Map archRegOverrides
        +offsetStackPointer() archOffsetStackPointerPostCall
    }
    
    class X86Context {
        +x86_64_linux_info
        +handleSegmentRegisters()
        +x64FixupStackPointer()
    }
    
    class AArch32Context {
        +arm_linux_info  
        +handleTLS()
    }
    
    class PPCContext {
        +ppc32_linux_info
        +ppc64_linux_info
        +handleTableOfContents()
    }
    
    ArchContext <|-- X86Context
    ArchContext <|-- AArch32Context  
    ArchContext <|-- PPCContext
```

### Supported Architectures

| Architecture | Module | Key Features |
|--------------|--------|--------------|
| x86-64 | `grease-x86` | Segment register handling, stack pointer fixup |
| AArch32 | `grease-aarch32` | TLS support, link register override |  
| PowerPC 32/64 | `grease-ppc` | Table of contents, position-independent loading |

Each architecture provides:

- **Register Handling**: Extract arguments and return values from ABI registers
- **Syscall Interface**: Map syscall numbers to names and handle calling conventions
- **Stack Management**: Architecture-specific stack pointer shapes and post-call fixups
- **Relocation Support**: Define which ELF relocation types are supported

Sources: [grease/src/Grease/Macaw/Arch.hs:92-256](), [grease-x86/src/Grease/Macaw/Arch/X86.hs:47-93](), [grease-aarch32/src/Grease/Macaw/Arch/AArch32.hs:42-86]()

## Pipeline Data Flow

The complete binary analysis pipeline coordinates multiple components to transform ELF binaries into symbolic execution-ready representations.

### End-to-End Data Flow

```mermaid
graph TD
    subgraph "Input Processing"
        ELF["ELF Binary"]
        ENTRYPTS["Entrypoints"]
        OPTS["Load Options"]
    end
    
    subgraph "Loading Phase"
        LOAD_FUNC["load()"]
        LOADED_PROG["LoadedProgram"]
        SYM_MAP["Symbol Maps"]
    end
    
    subgraph "Memory Setup Phase"  
        EMPTY_MEM["emptyMacawMem()"]
        INIT_MEM["InitialMem"]
        PTR_TABLE["MemPtrTable"]
        MEM_CFG["MemModelConfig"]
    end
    
    subgraph "Execution Phase"
        RESOLVE_CALLS["ResolveCall system"]
        DISCOVER["Incremental Discovery"]
        CFG_CACHE["CFG Cache"]
        CRUCIBLE_EXEC["Crucible Execution"]
    end
    
    ELF --> LOAD_FUNC
    ENTRYPTS --> LOAD_FUNC  
    OPTS --> LOAD_FUNC
    LOAD_FUNC --> LOADED_PROG
    LOADED_PROG --> SYM_MAP
    
    LOADED_PROG --> EMPTY_MEM
    EMPTY_MEM --> INIT_MEM
    EMPTY_MEM --> PTR_TABLE
    INIT_MEM --> MEM_CFG
    PTR_TABLE --> MEM_CFG
    
    MEM_CFG --> RESOLVE_CALLS
    SYM_MAP --> RESOLVE_CALLS
    RESOLVE_CALLS --> DISCOVER
    DISCOVER --> CFG_CACHE
    CFG_CACHE --> CRUCIBLE_EXEC
```

### Key Pipeline Outputs

The pipeline produces several key data structures for symbolic execution:

- **`InitialMem`**: Crucible memory state with proper relocation handling
- **`MemPtrTable`**: Mapping between memory regions and LLVM pointers  
- **`MemModelConfig`**: Configured memory model with function/syscall lookup
- **CFG Cache**: Incrementally discovered function CFGs in SSA form
- **Override Maps**: Function and syscall overrides for external calls

Sources: [grease/src/Grease/Macaw.hs:488-569](), [grease/src/Grease/Macaw/ResolveCall.hs:387-413]()

---

# Page: Shape System and Memory Modeling

# Shape System and Memory Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grease-cli/tests/Shape.hs](grease-cli/tests/Shape.hs)
- [grease-cli/tests/x86/aliased-pointer-shape.x64.cbl](grease-cli/tests/x86/aliased-pointer-shape.x64.cbl)
- [grease-cli/tests/x86/extra/aliased-shape.txt](grease-cli/tests/x86/extra/aliased-shape.txt)
- [grease-cli/tests/x86/extra/memshape-ptr-offset-init-precond.txt](grease-cli/tests/x86/extra/memshape-ptr-offset-init-precond.txt)
- [grease-cli/tests/x86/memshape-ptr-offset.x64.cbl](grease-cli/tests/x86/memshape-ptr-offset.x64.cbl)
- [grease/src/Grease/Heuristic.hs](grease/src/Grease/Heuristic.hs)
- [grease/src/Grease/Setup.hs](grease/src/Grease/Setup.hs)
- [grease/src/Grease/Shape.hs](grease/src/Grease/Shape.hs)
- [grease/src/Grease/Shape/Concretize.hs](grease/src/Grease/Shape/Concretize.hs)
- [grease/src/Grease/Shape/Parse.hs](grease/src/Grease/Shape/Parse.hs)
- [grease/src/Grease/Shape/Pointer.hs](grease/src/Grease/Shape/Pointer.hs)
- [grease/src/Grease/Shape/Print.hs](grease/src/Grease/Shape/Print.hs)

</details>



The Shape System is GREASE's sophisticated memory layout modeling framework that enables precise specification of memory contents and pointer relationships during symbolic execution. This system provides the foundation for GREASE's refinement-based approach to discovering sufficient preconditions for analysis.

For information about how shapes are used in the refinement process, see [Refinement Loop and Heuristics](#4.5). For details on the symbolic execution engine that consumes these shapes, see [Symbolic Execution Engine](#4.2).

## Core Shape Abstraction

The shape system is built around the `Shape` type, which represents the layout of symbolic values in memory. Shapes are parameterized by syntax extension, tag type, and Crucible type to support different analysis contexts.

```mermaid
graph TB
    subgraph "Core Shape Types"
        Shape["Shape ext tag t<br/>Core Abstraction"]
        ShapeBool["ShapeBool<br/>Boolean Values"]
        ShapeFloat["ShapeFloat<br/>Floating Point"]
        ShapeStruct["ShapeStruct<br/>Structured Data"]
        ShapeUnit["ShapeUnit<br/>Unit Type"]
        ShapeExt["ShapeExt<br/>Extension Point"]
    end
    
    subgraph "Pointer Extensions"
        PtrShape["PtrShape ext w tag t<br/>Pointer Shapes"]
        ShapePtrBV["ShapePtrBV<br/>Symbolic Bitvector"]
        ShapePtrBVLit["ShapePtrBVLit<br/>Concrete Bitvector"]
        ShapePtr["ShapePtr<br/>Memory Pointer"]
    end
    
    subgraph "Memory Content"
        MemShape["MemShape wptr tag<br/>Memory Contents"]
        Uninitialized["Uninitialized<br/>Raw Bytes"]
        Initialized["Initialized<br/>Symbolic Bytes"]
        Exactly["Exactly<br/>Concrete Bytes"]
        Pointer["Pointer<br/>Nested Pointer"]
    end
    
    subgraph "Pointer Targets"
        PtrTarget["PtrTarget wptr tag<br/>Allocation Target"]
        BlockId["BlockId<br/>Block Identifier"]
        Offset["Offset<br/>Byte Offset"]
    end
    
    Shape --> ShapeBool
    Shape --> ShapeFloat
    Shape --> ShapeStruct
    Shape --> ShapeUnit
    Shape --> ShapeExt
    
    ShapeExt --> PtrShape
    PtrShape --> ShapePtrBV
    PtrShape --> ShapePtrBVLit
    PtrShape --> ShapePtr
    
    ShapePtr --> PtrTarget
    PtrTarget --> MemShape
    PtrTarget --> BlockId
    ShapePtr --> Offset
    
    MemShape --> Uninitialized
    MemShape --> Initialized
    MemShape --> Exactly
    MemShape --> Pointer
    
    Pointer --> PtrTarget
```

**Shape Type Hierarchy and Memory Content Types**

The `Shape` type family supports both basic types (booleans, floats, structs) and extension points for domain-specific types. For pointer-based analyses, the `PtrShape` extension provides three pointer representations: symbolic bitvectors, concrete bitvectors, and structured pointers with explicit targets.

Sources: [grease/src/Grease/Shape.hs:107-122](), [grease/src/Grease/Shape/Pointer.hs:437-455](), [grease/src/Grease/Shape/Pointer.hs:127-142]()

## Memory Shape System

The memory modeling system uses a hierarchical approach where pointers reference `PtrTarget` structures containing sequences of `MemShape` entries. This design supports complex memory layouts with nested pointers and mixed content types.

| Memory Shape Type | Purpose | Content |
|-------------------|---------|---------|
| `Uninitialized` | Raw memory bytes | Byte count only |
| `Initialized` | Symbolic content | Tag + byte count |
| `Exactly` | Known concrete bytes | List of tagged bytes |
| `Pointer` | Nested pointer | Tag + offset + target |

```mermaid
graph TD
    subgraph "Memory Layout Example"
        Arg["Argument Shape<br/>ShapePtr"]
        Target["PtrTarget<br/>Block 0x1000"]
        
        Mem1["MemShape 1<br/>Initialized 4 bytes"]
        Mem2["MemShape 2<br/>Pointer + 8"]
        Mem3["MemShape 3<br/>Exactly [0xde, 0xad]"]
        
        Nested["Nested PtrTarget<br/>Block 0x2000"]
        Nested1["Uninitialized 16 bytes"]
        Nested2["Initialized 8 bytes"]
    end
    
    Arg --> Target
    Target --> Mem1
    Target --> Mem2
    Target --> Mem3
    
    Mem2 --> Nested
    Nested --> Nested1
    Nested --> Nested2
```

**Hierarchical Memory Structure with Nested Pointers**

The `PtrTarget` type represents the contents of a memory allocation as a sequence of `MemShape` entries. The smart constructor `ptrTarget` automatically merges compatible adjacent shapes to maintain canonical form.

Sources: [grease/src/Grease/Shape/Pointer.hs:258-284](), [grease/src/Grease/Shape/Pointer.hs:312-327]()

## Block-Based Memory Model

GREASE uses a block-based memory model where each allocation is identified by a `BlockId`. This enables precise modeling of pointer aliasing and shared memory structures during analysis.

```mermaid
graph LR
    subgraph "Block Allocation System"
        Parser["Shape Parser"]
        Blocks["Block Registry<br/>Map BlockId -> PtrTarget"]
        Setup["Setup Process"]
        Runtime["Runtime Memory<br/>Crucible MemImpl"]
    end
    
    subgraph "Block Sharing Example"
        Ptr1["Pointer 1<br/>Block 0x100 + 0"]
        Ptr2["Pointer 2<br/>Block 0x100 + 8"]
        SharedBlock["Shared Block 0x100<br/>[Init 8, Init 4, Exact [0xff]]"]
    end
    
    Parser --> Blocks
    Blocks --> Setup
    Setup --> Runtime
    
    Ptr1 --> SharedBlock
    Ptr2 --> SharedBlock
```

**Block-Based Memory Sharing and Allocation**

The block system supports aliasing through shared `BlockId` values. During parsing, blocks are defined once and referenced multiple times. During setup, each unique `BlockId` maps to exactly one runtime allocation, enabling proper pointer aliasing semantics.

Sources: [grease/src/Grease/Shape/Pointer.hs:244-256](), [grease/src/Grease/Setup.hs:143-176]()

## Shape Parsing and Serialization

GREASE provides a domain-specific language for specifying memory shapes in text format. The parsing system converts textual shape descriptions into the internal shape representation, supporting both simple and complex memory layouts.

```mermaid
graph TB
    subgraph "Shape DSL Processing"
        Input["Text Input<br/>Shape DSL"]
        AST["ShapesAst<br/>Intermediate Form"]
        Shapes["ParsedShapes<br/>Final Shapes"]
    end
    
    subgraph "DSL Components"
        Named["Named Shapes<br/>%arg1: ptr 0x1000+0"]
        Allocs["Allocations<br/>0x1000: XX XX ## ##"]
        MemDesc["Memory Descriptors<br/>XX=symbolic ##=uninit"]
        RLE["Run-Length Encoding<br/>XX*16 = 16 symbolic bytes"]
    end
    
    Input --> AST
    AST --> Shapes
    
    Input --> Named
    Input --> Allocs
    Input --> MemDesc
    Input --> RLE
```

**Shape DSL Processing Pipeline**

The parsing system handles allocation definitions, pointer references, and memory content descriptions. Run-length encoding optimizes representation of large uniform memory regions.

Sources: [grease/src/Grease/Shape/Parse.hs:200-233](), [grease/src/Grease/Shape/Parse.hs:271-295](), [grease/src/Grease/Shape/Print.hs:259-269]()

## Shape Setup and Runtime Integration

The setup process converts abstract shapes into concrete runtime values for symbolic execution. This involves allocating memory, creating symbolic variables, and establishing pointer relationships in the Crucible memory model.

```mermaid
graph TD
    subgraph "Setup Process Flow"
        ArgShapes["ArgShapes<br/>Function Arguments"]
        SetupState["SetupState<br/>Memory + Annotations"]
        RegValues["RegValue Shapes<br/>Runtime Values"]
    end
    
    subgraph "Setup Operations"
        Malloc["Memory Allocation<br/>doMalloc"]
        Symbolic["Symbolic Creation<br/>freshConstant"]
        Store["Memory Writes<br/>storeRaw"]
        Annotate["Pointer Annotation<br/>annotatePtr"]
    end
    
    subgraph "Memoization"
        BlockMap["Block Memoization<br/>Map BlockId -> SetupRes"]
        SetupRes["SetupRes<br/>Ptr + Target"]
    end
    
    ArgShapes --> SetupState
    SetupState --> RegValues
    
    SetupState --> Malloc
    SetupState --> Symbolic
    SetupState --> Store
    SetupState --> Annotate
    
    SetupState --> BlockMap
    BlockMap --> SetupRes
```

**Setup Process and Memory State Management**

The setup process maintains a `SetupState` that tracks memory allocations and pointer annotations. Block memoization ensures that multiple references to the same `BlockId` result in identical runtime allocations.

Sources: [grease/src/Grease/Setup.hs:103-112](), [grease/src/Grease/Setup.hs:146-176](), [grease/src/Grease/Setup.hs:179-217]()

## Shape Refinement Integration

The shape system integrates with GREASE's refinement loop to automatically adjust memory layouts based on execution errors. Heuristics can grow allocations, initialize memory, or convert bytes to pointers as needed.

```mermaid
graph TB
    subgraph "Refinement Operations"
        MemError["Memory Error<br/>Analysis Failure"]
        Heuristic["Heuristic Selection<br/>Error Classification"]
        Modification["Shape Modification<br/>Grow/Initialize"]
        NewShapes["Updated ArgShapes<br/>Refined Preconditions"]
    end
    
    subgraph "Modification Types"
        GrowTarget["growPtrTarget<br/>Add uninitialized bytes"]
        InitTarget["initializePtrTarget<br/>Make bytes symbolic"]
        BytesToPtr["bytesToPointers<br/>Convert to pointer"]
        ModifyPath["modifyPtrTarget<br/>Apply to path"]
    end
    
    MemError --> Heuristic
    Heuristic --> Modification
    Modification --> NewShapes
    
    Modification --> GrowTarget
    Modification --> InitTarget
    Modification --> BytesToPtr
    Modification --> ModifyPath
```

**Shape Refinement and Heuristic Integration**

The refinement system uses path-based addressing to precisely modify specific memory locations within complex nested structures. Operations can target individual fields or memory regions using cursor-based navigation.

Sources: [grease/src/Grease/Heuristic.hs:133-147](), [grease/src/Grease/Shape/Pointer.hs:337-393](), [grease/src/Grease/Shape/Pointer.hs:789-819]()

## Shape Type System Integration

The shape system integrates with Crucible's type system through parameterized types and type-safe operations. The `ExtShape` type family provides extension points for different analysis domains while maintaining type safety.

```mermaid
graph LR
    subgraph "Type System Integration"
        CrucibleType["Crucible TypeRepr<br/>Runtime Types"]
        ShapeType["Shape Types<br/>Memory Layout"]
        ExtShape["ExtShape Family<br/>Domain Extensions"]
    end
    
    subgraph "Domain Instances"
        LLVM["LLVM Extension<br/>PtrShape LLVM 64"]
        Macaw["Macaw Extension<br/>PtrShape MacawExt ArchWidth"]
    end
    
    subgraph "Type Operations"
        Traverse["traverseShapeWithType<br/>Type-aware traversal"]
        Convert["shapeType<br/>Extract Crucible type"]
        Replace["replaceShapes<br/>Type-safe replacement"]
    end
    
    CrucibleType --> ShapeType
    ShapeType --> ExtShape
    
    ExtShape --> LLVM
    ExtShape --> Macaw
    
    ShapeType --> Traverse
    ShapeType --> Convert
    ShapeType --> Replace
```

**Type System Integration and Domain Extensions**

The type system ensures that shape operations maintain consistency with Crucible's type requirements. Domain-specific extensions provide specialized pointer representations for LLVM and Macaw analyses.

Sources: [grease/src/Grease/Shape.hs:241-243](), [grease/src/Grease/Shape.hs:215-232](), [grease/src/Grease/Shape.hs:382-413]()

## Example: Complex Memory Layout

The following example demonstrates a complex memory layout with nested pointers and mixed content types, showing how the shape system represents realistic data structures.

```
rdi: 000000+0000000000000000
rsi: 000000+0000000000000008

000000: 000001+0000000000000000 000001+0000000000000003
000001: de ad be ef
```

This shape description creates two argument pointers (`rdi` and `rsi`) that reference different offsets within the same memory block (`000000`). The block contains two pointers to another block (`000001`) at different offsets, demonstrating aliasing. The target block contains concrete byte values.

Sources: [grease-cli/tests/x86/extra/aliased-shape.txt:1-5](), [grease-cli/tests/x86/aliased-pointer-shape.x64.cbl:9-22](), [grease-cli/tests/x86/extra/memshape-ptr-offset-init-precond.txt:1-5]()

---

# Page: Refinement Loop and Heuristics

# Refinement Loop and Heuristics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grease-cli/src/Grease/Cli.hs](grease-cli/src/Grease/Cli.hs)
- [grease-cli/src/Grease/Main.hs](grease-cli/src/Grease/Main.hs)
- [grease/src/Grease/Heuristic.hs](grease/src/Grease/Heuristic.hs)
- [grease/src/Grease/Options.hs](grease/src/Grease/Options.hs)
- [grease/src/Grease/Refine.hs](grease/src/Grease/Refine.hs)
- [grease/src/Grease/Setup.hs](grease/src/Grease/Setup.hs)
- [grease/src/Grease/Shape.hs](grease/src/Grease/Shape.hs)
- [grease/src/Grease/Shape/Pointer.hs](grease/src/Grease/Shape/Pointer.hs)

</details>



This document describes GREASE's iterative refinement system that automatically discovers sufficient preconditions for successful symbolic execution. The refinement loop analyzes memory errors from failed executions and applies heuristics to incrementally refine function argument layouts (shapes) until execution succeeds or refinement is no longer possible.

For information about the shape system and memory modeling, see [Shape System and Memory Modeling](#4.4). For details about the symbolic execution engine, see [Symbolic Execution Engine](#4.2).

## Architecture Overview

The refinement system consists of several key components that work together to automatically discover preconditions:

### Refinement Loop Architecture

```mermaid
graph TB
    subgraph "Refinement Loop Core"
        RL[refinementLoop] --> EXEC[execAndRefine]
        EXEC --> PAR[proveAndRefine]
        PAR --> CONSUMER[consumer]
        CONSUMER --> HEURISTICS[Heuristic Application]
    end
    
    subgraph "Input/Output"
        INIT_SHAPES[Initial ArgShapes] --> RL
        RL --> SUMMARY[RefinementSummary]
        BOUNDS[BoundsOpts] --> RL
        ARG_NAMES[Argument Names] --> RL
    end
    
    subgraph "Execution Pipeline"
        EXEC --> EXEC_CFG[execCfg]
        EXEC_CFG --> PROOF_GOALS[Proof Obligations]
        PROOF_GOALS --> SOLVER[SMT Solver]
        SOLVER --> RESULTS[Prove Results]
    end
    
    subgraph "Error Processing"
        ERRORS[Memory Errors] --> ERR_MAP[buildErrMaps]
        ERR_MAP --> ERROR_DESC[ErrorDescription]
        ERROR_DESC --> HEURISTICS
    end
    
    subgraph "Shape Refinement"
        HEURISTICS --> NEW_SHAPES[Refined ArgShapes]
        NEW_SHAPES --> RL
        SHAPE_MOD[Shape Modifications]
        HEURISTICS --> SHAPE_MOD
    end
    
    RESULTS --> CONSUMER
    CONSUMER --> NEW_SHAPES
```

**Sources:** [grease/src/Grease/Refine.hs:554-601](), [grease/src/Grease/Refine.hs:432-518]()

### Heuristic System Architecture

```mermaid
graph TB
    subgraph "Heuristic Types"
        PTR_H[MemoryErrorHeuristic<br/>Pointer Width]
        BYTE_H[MemoryErrorHeuristic<br/>8-bit Width]
        MUST_FAIL[mustFailHeuristic]
        LLVM_H[llvmHeuristics]
        MACAW_H[macawHeuristics]
    end
    
    subgraph "Error Sources"
        LLVM_ERR[LLVM Memory Errors] --> ANY_ERR[AnyMemError]
        MACAW_ERR[Macaw Memory Errors] --> ANY_ERR
        UB_ERR[Undefined Behavior] --> ANY_ERR
    end
    
    subgraph "Heuristic Operations"
        GROW[growPtrTarget] --> PTR_OPS[Pointer Operations]
        INIT[initializePtrTarget] --> PTR_OPS
        BYTES_TO_PTR[bytesToPointers] --> PTR_OPS
        PTR_OPS --> REFINED[Refined Shapes]
    end
    
    subgraph "Heuristic Results"
        SUCCESS[ProveSuccess]
        BUG[ProveBug]
        NO_HEUR[ProveNoHeuristic]
        CANT_REFINE[ProveCantRefine]
        REFINE[ProveRefine]
    end
    
    ANY_ERR --> PTR_H
    ANY_ERR --> BYTE_H
    PTR_H --> PTR_OPS
    BYTE_H --> PTR_OPS
    MUST_FAIL --> BUG
    
    PTR_OPS --> SUCCESS
    PTR_OPS --> REFINE
    PTR_OPS --> CANT_REFINE
    PTR_OPS --> NO_HEUR
```

**Sources:** [grease/src/Grease/Heuristic.hs:93-102](), [grease/src/Grease/Heuristic.hs:85-91](), [grease/src/Grease/Heuristic.hs:197-209]()

## Core Data Structures

### ProveRefineResult

The `ProveRefineResult` type represents the outcome of attempting to prove goals and potentially refine preconditions:

```haskell
data ProveRefineResult sym ext tys
  = ProveSuccess                                    -- All goals succeeded
  | ProveBug Bug.BugInstance (ConcretizedData sym ext tys)  -- Possible bug found
  | ProveNoHeuristic (NE.NonEmpty (NoHeuristic sym ext tys)) -- No applicable heuristic
  | ProveCantRefine CantRefine                      -- Explicit refinement blocker
  | ProveRefine (ArgShapes ext NoTag tys)          -- Refined precondition
```

**Sources:** [grease/src/Grease/Refine.hs:197-207]()

### HeuristicResult

Heuristics return one of several possible outcomes when analyzing errors:

```haskell
data HeuristicResult ext argTys
  = RefinedPrecondition (ArgShapes ext NoTag argTys)  -- Successfully refined
  | PossibleBug Bug.BugInstance                       -- Detected likely bug
  | CantRefine CantRefine                            -- Cannot refine further
  | Unknown                                          -- Heuristic not applicable
```

**Sources:** [grease/src/Grease/Heuristic/Result.hs]() (referenced in imports)

### ErrorDescription

Captures information about memory errors for heuristic analysis:

```haskell
data ErrorDescription sym
  = CrucibleLLVMError (Mem.BadBehavior sym) (Mem.CallStack)
  | MacawMemError (MSM.MacawError sym)
```

**Sources:** [grease/src/Grease/Heuristic.hs:85-91](), [grease/src/Grease/ErrorDescription.hs]() (referenced)

## Refinement Process Flow

### Main Refinement Loop

```mermaid
flowchart TD
    START[Start with Initial ArgShapes] --> CHECK_ITERS{Check Iteration Limit}
    CHECK_ITERS -->|Exceeded| ITERS_EXCEEDED[RefinementItersExceeded]
    CHECK_ITERS -->|OK| LOG_PRECOND[Log Current Precondition]
    
    LOG_PRECOND --> EXECUTE[Execute with Current Shapes]
    EXECUTE --> ANALYZE{Analyze Results}
    
    ANALYZE -->|ProveSuccess| SUCCESS[RefinementSuccess]
    ANALYZE -->|ProveBug| BUG[RefinementBug]
    ANALYZE -->|ProveCantRefine| CANT_REFINE[RefinementCantRefine]
    ANALYZE -->|ProveNoHeuristic| NO_HEUR[RefinementNoHeuristic]
    ANALYZE -->|ProveRefine| NEW_SHAPES[Update ArgShapes]
    
    NEW_SHAPES --> INCREMENT[Increment Iteration]
    INCREMENT --> CHECK_ITERS
    
    SUCCESS --> END[Return Summary]
    BUG --> END
    CANT_REFINE --> END
    NO_HEUR --> END
    ITERS_EXCEEDED --> END
```

**Sources:** [grease/src/Grease/Refine.hs:571-596]()

### Execution and Proving Pipeline

```mermaid
sequenceDiagram
    participant RL as refinementLoop
    participant EA as execAndRefine
    participant EC as execCfg
    participant PR as proveAndRefine
    participant C as consumer
    participant H as Heuristics
    
    RL->>EA: ArgShapes
    EA->>EC: Execute with shapes
    EC->>EA: ExecResult + ProofObligations
    EA->>PR: Results + Goals
    PR->>C: Apply consumer to each goal
    
    loop For each failed goal
        C->>H: Apply heuristics
        H->>C: HeuristicResult
    end
    
    C->>PR: Combined results
    PR->>EA: ProveRefineResult
    EA->>RL: Final result
```

**Sources:** [grease/src/Grease/Refine.hs:432-518](), [grease/src/Grease/Refine.hs:267-345]()

## Heuristic System

### Memory Error Heuristics

GREASE includes several categories of heuristics for handling different types of memory errors:

#### Pointer Heuristics
- **Growth**: Expand allocations when out-of-bounds access occurs
- **Initialization**: Convert uninitialized memory to symbolic bytes
- **Pointer Creation**: Convert raw bitvectors to actual pointers

#### LLVM vs Macaw Heuristics

```mermaid
graph LR
    subgraph "LLVM Heuristics"
        LLVM_PTR[Pointer Memory Errors] --> LLVM_GROW[Grow/Initialize]
        LLVM_BYTE[Byte-level Errors] --> LLVM_CONVERT[Convert to Pointers]
    end
    
    subgraph "Macaw Heuristics"
        MACAW_PTR[Pointer Memory Errors] --> MACAW_STACK{Stack Pointer?}
        MACAW_STACK -->|Yes| STACK_BUG[Report Stack Bug]
        MACAW_STACK -->|No| MACAW_GROW[Grow/Initialize]
        MACAW_BYTE[Byte-level Errors] --> MACAW_CONVERT[Convert to Pointers]
    end
    
    subgraph "Must-Fail Heuristic"
        ANY_ERROR[Any Error] --> CHECK_MUST_FAIL{Must all paths fail?}
        CHECK_MUST_FAIL -->|Yes| REPORT_BUG[Report Bug]
        CHECK_MUST_FAIL -->|No| UNKNOWN[Return Unknown]
    end
```

**Sources:** [grease/src/Grease/Heuristic.hs:551-566](), [grease/src/Grease/Heuristic.hs:570-625](), [grease/src/Grease/Heuristic.hs:407-447]()

### Heuristic Application Process

```mermaid
flowchart TD
    ERROR[Memory Error] --> FIND_ANN{Find Annotations}
    FIND_ANN -->|Found| GET_SEL[Extract Selector]
    FIND_ANN -->|Not Found| CHECK_GLOBAL{Global Pointer?}
    
    GET_SEL --> APPLY_HEUR[Apply Memory Heuristic]
    APPLY_HEUR --> MODIFY{Modification Type}
    
    MODIFY -->|Grow| GROW_OP[growPtrTarget]
    MODIFY -->|Initialize| INIT_OP[initializePtrTarget]
    MODIFY -->|Convert| CONVERT_OP[bytesToPointers]
    
    GROW_OP --> UPDATE[Update ArgShapes]
    INIT_OP --> UPDATE
    CONVERT_OP --> UPDATE
    UPDATE --> REFINED[RefinedPrecondition]
    
    CHECK_GLOBAL -->|Mutable Global| CANT_REF[CantRefine MutableGlobal]
    CHECK_GLOBAL -->|Function Pointer| CANT_REF2[CantRefine MissingFunc]
    CHECK_GLOBAL -->|Other| UNKNOWN[Unknown]
```

**Sources:** [grease/src/Grease/Heuristic.hs:335-401](), [grease/src/Grease/Heuristic.hs:168-200]()

## Shape Modification Operations

The heuristics modify `ArgShapes` through several key operations implemented in the pointer shape system:

### Core Modification Functions

```mermaid
graph TB
    subgraph "Pointer Target Operations"
        GROW_BY[growPtrTargetBy] --> ADD_UNINIT[Add Uninitialized Bytes]
        GROW_UP_TO[growPtrTargetUpTo] --> ADD_UNINIT
        GROW[growPtrTarget] --> ADD_UNINIT
        
        INIT_TARGET[initializePtrTarget] --> CONV_UNINIT[Convert Uninitialized to Symbolic]
        INIT_OR_GROW[initializeOrGrowPtrTarget] --> CHECK_INIT{Fully Initialized?}
        CHECK_INIT -->|Yes| GROW
        CHECK_INIT -->|No| INIT_TARGET
    end
    
    subgraph "Byte to Pointer Conversion"
        BYTES_TO_PTR[bytesToPointers] --> REPLACE_BYTES[Replace with Pointer Shapes]
        REPLACE_BYTES --> NEW_PTR_TARGET[Create PtrTarget]
    end
    
    subgraph "Memory Shape Types"
        UNINIT[Uninitialized Bytes]
        INIT[Initialized Symbolic Bytes]
        PTR[Pointer + Offset + Target]
        EXACT[Exactly Known Bytes]
    end
    
    ADD_UNINIT --> UNINIT
    CONV_UNINIT --> INIT
    NEW_PTR_TARGET --> PTR
```

**Sources:** [grease/src/Grease/Shape/Pointer.hs:337-393](), [grease/src/Grease/Shape/Pointer.hs:757-789]()

## Error Mapping and Annotation System

### Error Tracking Architecture

```mermaid
graph TB
    subgraph "Error Mapping Setup"
        BUILD_MAPS[buildErrMaps] --> LLVM_CB[LLVM Error Callback]
        BUILD_MAPS --> MACAW_CB[Macaw Error Callback]
        BUILD_MAPS --> ERROR_MAP[IORef ErrorMap]
    end
    
    subgraph "Annotation Creation"
        SETUP[Setup Phase] --> ANNOTATE[annotateTerm]
        ANNOTATE --> STORE_ANN[Store Annotations]
        STORE_ANN --> SELECTOR_MAP[Selector Mapping]
    end
    
    subgraph "Error Resolution"
        FAILED_PRED[Failed Predicate] --> FIND_ANN[findPredAnnotations]
        FIND_ANN --> LOOKUP[Lookup in ErrorMap]
        LOOKUP --> ERROR_DESC[ErrorDescription]
        ERROR_DESC --> HEURISTICS[Apply Heuristics]
    end
    
    LLVM_CB --> ERROR_MAP
    MACAW_CB --> ERROR_MAP
    SELECTOR_MAP --> FIND_ANN
```

**Sources:** [grease/src/Grease/Refine.hs:242-265](), [grease/src/Grease/Refine.hs:159-187]()

## Configuration and Bounds

### Refinement Loop Configuration

The refinement system is controlled by several configuration options:

| Option | Type | Purpose |
|--------|------|---------|
| `simMaxIters` | `Maybe Int` | Maximum refinement iterations |
| `simTimeout` | `Milliseconds` | Overall timeout for refinement |
| `simSolverTimeout` | `Timeout` | Per-goal solver timeout |
| `simLoopBound` | `LoopBound` | Maximum loop iterations in programs |

**Sources:** [grease/src/Grease/Options.hs:133-144](), [grease/src/Grease/Refine.hs:575-599]()

### Path Exploration Strategies

GREASE supports different path exploration strategies that affect how the refinement loop processes multiple execution paths:

- **DFS**: Depth-first search, processes one path at a time
- **SSE**: Static symbolic execution, merges paths at join points

**Sources:** [grease/src/Grease/Options.hs:42-51](), [grease/src/Grease/Refine.hs:374-389]()

## Integration with Main Analysis

The refinement loop is invoked from the main analysis pipeline through several key functions:

### Main Pipeline Integration

```mermaid
sequenceDiagram
    participant M as simulateMacawCfg
    participant RL as refinementLoop
    participant EA as execAndRefine
    participant S as setup
    participant SE as Symbolic Execution
    
    M->>RL: Initial ArgShapes + bounds
    
    loop Refinement Iterations
        RL->>S: Current ArgShapes
        S->>SE: Setup memory + registers
        RL->>EA: Execute with setup
        EA->>SE: Run symbolic execution
        SE->>EA: Results + proof obligations
        EA->>RL: ProveRefineResult
        
        alt Success
            RL->>M: RefinementSuccess
        else Need Refinement
            RL->>RL: Update ArgShapes
        else Error
            RL->>M: RefinementError
        end
    end
```

**Sources:** [grease-cli/src/Grease/Main.hs:862-892](), [grease/src/Grease/Refine.hs:554-601]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [doc/dev/ghidra-script-dev.md](doc/dev/ghidra-script-dev.md)
- [ghidra_scripts/grease.py](ghidra_scripts/grease.py)
- [grease-cli/src/Grease/Profiler/EmbeddedData.hs](grease-cli/src/Grease/Profiler/EmbeddedData.hs)
- [grease-cli/tests/Main.hs](grease-cli/tests/Main.hs)
- [grease-cli/tests/llvm/branch-fresh-bytes.llvm.cbl](grease-cli/tests/llvm/branch-fresh-bytes.llvm.cbl)
- [grease-cli/tests/refine/neg/libpng-cve-2018-13785/test.c](grease-cli/tests/refine/neg/libpng-cve-2018-13785/test.c)
- [grease-cli/tests/refine/pos/user_override/shouldnt_loop.aux.cbl](grease-cli/tests/refine/pos/user_override/shouldnt_loop.aux.cbl)
- [grease-cli/tests/refine/pos/user_override/test.c](grease-cli/tests/refine/pos/user_override/test.c)
- [grease-cli/tests/test.lua](grease-cli/tests/test.lua)
- [scripts/lint/stale-todo.py](scripts/lint/stale-todo.py)
- [scripts/lint/whitespace.py](scripts/lint/whitespace.py)

</details>



This page provides a comprehensive guide for developers who want to contribute to GREASE. It covers the development environment, testing infrastructure, coding conventions, and key architectural patterns that contributors need to understand.

For specific setup instructions, see [Development Environment Setup](#5.1). For detailed information about the testing system, see [Testing Infrastructure](#5.2). For coding standards and Haskell idioms, see [Code Style and Haskell Idioms](#5.3).

## Development Workflow Overview

GREASE follows a structured development workflow with comprehensive automated testing and code quality checks. The development process emphasizes correctness, maintainability, and cross-architecture compatibility.

```mermaid
flowchart TD
    DEV["Developer"] --> BRANCH["Create Feature Branch"]
    BRANCH --> CODE["Write Code"]
    CODE --> LOCAL_TEST["Run Local Tests"]
    LOCAL_TEST --> COMMIT["Commit Changes"]
    COMMIT --> PR["Create Pull Request"]
    
    PR --> CI_CHECKS["CI Pipeline"]
    
    subgraph CI_CHECKS ["Continuous Integration"]
        LINT["Lint Checks"]
        FORMAT["Format Checks"]
        BUILD["Build Tests"]
        UNIT_TESTS["Unit Tests"]
        INTEGRATION["Integration Tests"]
    end
    
    subgraph LINT ["Linting Pipeline"]
        FOURMOLU["fourmolu (Haskell)"]
        HLINT["hlint"]
        RUFF_PYTHON["ruff (Python)"]
        SCALA_LINT["Scala Lint"]
        WHITESPACE["Whitespace Check"]
        TYPOS["Spell Check"]
        STALE_TODO["Stale TODO Check"]
    end
    
    CI_CHECKS --> REVIEW["Code Review"]
    REVIEW --> MERGE["Merge to Main"]
    
    LOCAL_TEST -->|"Failures"| CODE
    CI_CHECKS -->|"Failures"| CODE
    REVIEW -->|"Changes Requested"| CODE
```

**Development Workflow Architecture**

Sources: [.github/workflows/lint.yml:1-83](), [grease-cli/tests/Main.hs:250-265]()

## Test Infrastructure Architecture

GREASE uses a sophisticated multi-layered testing system that supports multiple architectures and input formats. The test system is designed around the `Oughta` framework for specification-based testing.

```mermaid
graph TB
    subgraph "Test Discovery"
        MAIN["Main.hs"]
        DISCOVER["discoverTests"]
        FILE_TEST["fileTest"]
    end
    
    subgraph "Test Categories"
        ARM_TESTS["arm/"]
        LLVM_TESTS["llvm/"]
        LLVM_BC_TESTS["llvm-bc/"]
        PPC32_TESTS["ppc32/"]
        PROP_TESTS["prop/"]
        REFINE_TESTS["refine/"]
        SANITY_TESTS["sanity/"]
        UX_TESTS["ux/"]
        X86_TESTS["x86/"]
    end
    
    subgraph "Test Types by Extension"
        ELF_TEST["oughtaBin (.elf)"]
        BC_TEST["oughtaBc (.bc)"]
        SEXP_TEST["oughtaSexp (.cbl)"]
    end
    
    subgraph "Test Execution"
        LUA_PRELUDE["test.lua prelude"]
        GREASE_GO["go() function"]
        CAPTURE_LOGS["withCapturedLogs"]
        SIMULATION["simulateFile"]
    end
    
    subgraph "Architecture Support"
        ARMV7["Armv7"]
        PPC32_ARCH["PPC32"] 
        X64_ARCH["X64"]
        ARCH_PARSE["parseArch"]
    end
    
    MAIN --> DISCOVER
    DISCOVER --> FILE_TEST
    
    FILE_TEST --> ELF_TEST
    FILE_TEST --> BC_TEST
    FILE_TEST --> SEXP_TEST
    
    ELF_TEST --> ARCH_PARSE
    ARCH_PARSE --> ARMV7
    ARCH_PARSE --> PPC32_ARCH
    ARCH_PARSE --> X64_ARCH
    
    BC_TEST --> LUA_PRELUDE
    SEXP_TEST --> LUA_PRELUDE
    ELF_TEST --> LUA_PRELUDE
    
    LUA_PRELUDE --> GREASE_GO
    GREASE_GO --> CAPTURE_LOGS
    CAPTURE_LOGS --> SIMULATION
    
    DISCOVER --> ARM_TESTS
    DISCOVER --> LLVM_TESTS
    DISCOVER --> LLVM_BC_TESTS
    DISCOVER --> PPC32_TESTS
    DISCOVER --> PROP_TESTS
    DISCOVER --> REFINE_TESTS
    DISCOVER --> SANITY_TESTS
    DISCOVER --> UX_TESTS
    DISCOVER --> X86_TESTS
```

**Test Infrastructure Components**

Sources: [grease-cli/tests/Main.hs:232-265](), [grease-cli/tests/Main.hs:46-68](), [grease-cli/tests/Main.hs:173-231]()

## Test File Patterns and Conventions

GREASE tests follow specific naming and annotation conventions to support multi-architecture testing and specification-driven validation.

### Architecture-Specific Test Annotations

Test files use embedded comments to specify architecture-specific behaviors and expected outcomes:

| Pattern | Purpose | Example |
|---------|---------|---------|
| `// arm: <lua_code>` | ARM-specific test expectation | `// arm: could_not_infer()` |
| `// x64: <lua_code>` | x86-64 specific expectation | `// x64: ok()` |
| `// ppc32: <lua_code>` | PowerPC 32-bit expectation | `// ppc32: must_fail()` |
| `// all: <lua_code>` | Cross-architecture expectation | `// all: flags {"--symbol", "test"}` |
| `;; <lua_code>` | S-expression test directive | `;; go(prog)` |
| `/// <lua_code>` | LLVM bitcode test directive | `/// check "Expected output"` |

### Test Specification Language

The Lua test prelude provides a domain-specific language for specifying expected GREASE behaviors:

```lua
function ok() check 'All goals passed' end
function could_not_infer() check 'Possible bug(s)' end  
function must_fail() check 'Likely bug: unavoidable error' end
function req_failed() check 'One or more assertions failed' end
function uninit_stack() check 'Likely bug: uninitialized stack read' end
```

Sources: [grease-cli/tests/test.lua:1-17](), [grease-cli/tests/Main.hs:188-192]()

## Code Quality and Linting Pipeline

GREASE maintains high code quality through a comprehensive linting pipeline that checks multiple languages and aspects of the codebase.

```mermaid
flowchart LR
    subgraph "Haskell Quality"
        FOURMOLU["fourmolu<br/>Code Formatting"]
        HLINT["hlint<br/>Static Analysis"]
    end
    
    subgraph "Python Quality"  
        RUFF_CHECK["ruff check<br/>Linting"]
        RUFF_FORMAT["ruff format<br/>Formatting"]
    end
    
    subgraph "Scala Quality"
        SPOTLESS["spotlessCheck<br/>Ghidra Plugin"]
    end
    
    subgraph "General Quality"
        WHITESPACE["whitespace.py<br/>Trailing Whitespace"]
        TYPOS["typos<br/>Spell Check"]
        STALE_TODO["stale-todo.py<br/>Issue Tracking"]
    end
    
    subgraph "Target Files"
        HASKELL_SRC["grease*/**/*.hs"]
        PYTHON_SCRIPTS["scripts/lint/<br/>ghidra_scripts"]
        SCALA_PLUGIN["ghidra-plugin"]
        DOCS["doc/**/*.md"]
    end
    
    FOURMOLU --> HASKELL_SRC
    HLINT --> HASKELL_SRC
    RUFF_CHECK --> PYTHON_SCRIPTS
    RUFF_FORMAT --> PYTHON_SCRIPTS
    SPOTLESS --> SCALA_PLUGIN
    WHITESPACE --> HASKELL_SRC
    WHITESPACE --> DOCS
    TYPOS --> DOCS
    STALE_TODO --> HASKELL_SRC
```

**Code Quality Pipeline**

Sources: [.github/workflows/lint.yml:23-82](), [scripts/lint/whitespace.py:1-36](), [scripts/lint/stale-todo.py:1-56]()

## Ghidra Integration Development

GREASE includes a sophisticated Ghidra plugin that requires special development considerations for Python scripting within the Ghidra environment.

### Development Environment for Ghidra Scripts

The Ghidra script development supports type checking and autocomplete through Python stubs:

```python
# Type checking setup for Ghidra environment
try:
    import typing
except ImportError:
    # Handle Jython environment where typing may not be available
    class FakeObj:
        TYPE_CHECKING = False
    typing = FakeObj()

if typing.TYPE_CHECKING:
    from ghidra.ghidra_builtins import *  # type: ignore
```

### Ghidra Script Architecture

The GREASE Ghidra plugin follows a structured architecture for binary analysis integration:

```mermaid
graph TB
    subgraph "User Interface"
        FUNCTION_SELECT["userSelectedFunctions()"]
        CONFIG_DIALOG["Configuration Dialogs"]
        PROGRESS_DISPLAY["Progress Display"]
    end
    
    subgraph "GREASE Integration"
        EXECUTE_GREASE["executeGrease()"]
        RUN_GREASE["runGrease()"] 
        GREASE_BIN["GREASE Binary"]
    end
    
    subgraph "Address Translation"
        GHIDRA_TO_GREASE["ghidraAddressToGreaseOffset()"]
        GREASE_TO_GHIDRA["greaseOffsetToGhidraAddress()"]
        PARSE_LOCATION["parseGreaseLocation()"]
    end
    
    subgraph "Result Processing"
        PARSE_RESULTS["parseGreaseResults()"]
        RESULT_CLASSES["GreaseResult Classes"]
        RENDER_GHIDRA["renderInGhidra()"]
    end
    
    subgraph "Ghidra Integration"
        BOOKMARKS["addBookmark()"]
        COMMENTS["addPlateComment()<br/>addPreComment()"]
        COLORS["setBackgroundColor()"]
    end
    
    FUNCTION_SELECT --> RUN_GREASE
    CONFIG_DIALOG --> EXECUTE_GREASE
    RUN_GREASE --> GHIDRA_TO_GREASE
    RUN_GREASE --> EXECUTE_GREASE
    EXECUTE_GREASE --> GREASE_BIN
    
    GREASE_BIN --> PARSE_RESULTS
    PARSE_RESULTS --> GREASE_TO_GHIDRA
    GREASE_TO_GHIDRA --> PARSE_LOCATION
    
    PARSE_RESULTS --> RESULT_CLASSES
    RESULT_CLASSES --> RENDER_GHIDRA
    RENDER_GHIDRA --> BOOKMARKS
    RENDER_GHIDRA --> COMMENTS  
    RENDER_GHIDRA --> COLORS
```

**Ghidra Integration Architecture**

Sources: [ghidra_scripts/grease.py:805-917](), [ghidra_scripts/grease.py:112-155](), [ghidra_scripts/grease.py:583-614]()

## Development File Organization

Understanding GREASE's file organization is crucial for effective development. The codebase follows a modular structure with clear separation of concerns.

### Template Haskell and Embedded Resources

GREASE uses Template Haskell to embed static resources at compile time, particularly for the profiler UI:

```haskell
-- Embedded profiler data files
profilerDataFiles :: [(FilePath, ByteString)]
profilerDataFiles =
  let cssFiles = map (first ("css" </>)) ($(makeRelativeToProject (profilerDir </> "css") >>= embedDir))
      jsFiles = map (first ("js" </>)) ($(makeRelativeToProject (profilerDir </> "js") >>= embedDir))
      -- ...
```

This pattern allows GREASE to bundle web assets for the profiler interface directly into the binary, avoiding runtime file dependencies.

### Test Auxiliary Files

Tests often require auxiliary files for overrides and configuration:

| File Pattern | Purpose | Example |
|--------------|---------|---------|
| `*.aux.cbl` | S-expression overrides | `shouldnt_loop.aux.cbl` |
| `*.aux.yaml` | YAML configuration | Override configurations |
| `extra/` | Supporting test data | Binary files, inputs |

Sources: [grease-cli/src/Grease/Profiler/EmbeddedData.hs:19-26](), [grease-cli/tests/refine/pos/user_override/shouldnt_loop.aux.cbl:1-6](), [grease-cli/tests/Main.hs:238-240]()

## Common Development Patterns

### Test-Driven Development

GREASE development follows test-driven patterns where new features are accompanied by comprehensive tests across supported architectures:

1. **Multi-Architecture Testing**: Each feature must work across ARM, x86-64, and PowerPC architectures
2. **Specification-Based Testing**: Tests specify expected behaviors using Lua predicates
3. **Regression Testing**: Bug fixes include reproduction test cases
4. **Override Testing**: Function override mechanisms are thoroughly tested

### Error Handling and Diagnostics

GREASE emphasizes comprehensive error reporting and diagnostics:

```haskell
-- Diagnostic capture pattern
withCapturedLogs :: (GreaseLogAction -> IO ()) -> IO Text.Text
withCapturedLogs withLogAction = do
  logRef <- IORef.newIORef []
  withLogAction (capture logRef)
  logs <- List.reverse <$> IORef.readIORef logRef
  let logTxt = Text.unlines (map (Text.pack . show . PP.pretty) logs)
  pure logTxt
```

### Integration Testing

Complex integration tests verify end-to-end functionality:

- **Binary Analysis**: Real-world binaries with known vulnerabilities
- **Override Systems**: Custom function models and their interactions  
- **Refinement Loops**: Iterative precondition discovery
- **Architecture-Specific Semantics**: Platform-dependent behaviors

Sources: [grease-cli/tests/Main.hs:77-86](), [grease-cli/tests/refine/neg/libpng-cve-2018-13785/test.c:1-201](), [grease-cli/tests/refine/pos/user_override/test.c:1-15]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [Dockerfile](Dockerfile)
- [cabal.project](cabal.project)
- [doc/dev/dev.md](doc/dev/dev.md)
- [doc/dev/ghidra-script-dev.md](doc/dev/ghidra-script-dev.md)
- [doc/diagrams/grease-diagrams.cabal](doc/diagrams/grease-diagrams.cabal)
- [ghidra_scripts/grease.py](ghidra_scripts/grease.py)
- [grease-aarch32/grease-aarch32.cabal](grease-aarch32/grease-aarch32.cabal)
- [grease-cli/grease-cli.cabal](grease-cli/grease-cli.cabal)
- [grease-ppc/grease-ppc.cabal](grease-ppc/grease-ppc.cabal)
- [grease-x86/grease-x86.cabal](grease-x86/grease-x86.cabal)
- [grease/grease.cabal](grease/grease.cabal)
- [grease/src/Grease/Shape/NoTag.hs](grease/src/Grease/Shape/NoTag.hs)
- [scripts/lint/stale-todo.py](scripts/lint/stale-todo.py)
- [scripts/lint/whitespace.py](scripts/lint/whitespace.py)

</details>



This page covers setting up a complete development environment for contributing to GREASE, including all necessary dependencies, build tools, linting, and IDE configuration. For basic installation and usage instructions, see [Installation and Setup](#2.1). For information about the testing infrastructure, see [Testing Infrastructure](#5.2).

## Prerequisites and Dependencies

GREASE is a Haskell project that requires specific toolchain components and external dependencies for development.

### Core Haskell Toolchain

The following Haskell tools are required:

- **GHC**: Versions 9.6, 9.8, or 9.10 (see [supported versions][grease/grease.cabal:27]())
- **cabal-install**: Version 3.6 or later
- **Base library**: Version 4.17 or higher ([grease/grease.cabal:27]())

Follow the [Haskell installation guide](https://www.haskell.org/downloads/) to install these components.

### System Dependencies

Install the following system-level dependencies:

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y \
  build-essential \
  pkg-config \
  zlib1g-dev \
  libgmp-dev \
  libffi-dev \
  libncurses-dev
```

### SMT Solvers

GREASE requires SMT solvers for symbolic execution. The project uses the `what4-solvers` package for solver binaries:

- **Z3**: Primary SMT solver
- **CVC4/CVC5**: Alternative SMT solvers  
- **Yices**: Additional solver support

The CI system automatically downloads solvers from the [`what4-solvers` releases](https://github.com/GaloisInc/what4-solvers/releases/).

**Development Environment Components**

```mermaid
graph TB
    subgraph "Haskell Toolchain"
        GHC["GHC 9.6/9.8/9.10"]
        CABAL["cabal-install 3.6+"]
        HADDOCK["Haddock Documentation"]
    end
    
    subgraph "External Dependencies"
        SOLVERS["SMT Solvers<br/>Z3, CVC4/5, Yices"]
        SYSTEM["System Libraries<br/>zlib, gmp, ffi"]
        GHIDRA["Ghidra (for plugin dev)"]
    end
    
    subgraph "Development Tools"
        FOURMOLU["Fourmolu Formatter"]
        HLINT["HLint Linter"]
        RUFF["Ruff (Python linting)"]
        TYPOS["Typos (spell check)"]
        MDBOOK["mdBook (documentation)"]
    end
    
    subgraph "Build System"
        CABAL_PROJECT["cabal.project"]
        CABAL_FILES["*.cabal files"]
        SUBMODULES["Git Submodules<br/>deps/ directory"]
    end
    
    GHC --> CABAL_PROJECT
    CABAL --> CABAL_PROJECT
    CABAL_FILES --> CABAL_PROJECT
    SUBMODULES --> CABAL_PROJECT
    SOLVERS --> CABAL_PROJECT
    SYSTEM --> GHC
```

Sources: [doc/dev/dev.md:5-11](), [.github/workflows/ci.yaml:95-104](), [Dockerfile:1-48]()

## Repository Setup

GREASE uses a multi-package Cabal project with extensive Git submodule dependencies.

### Cloning and Submodule Initialization

```bash
git clone https://github.com/GaloisInc/grease
cd grease
git submodule update --init
```

The submodule initialization is crucial as GREASE depends on many Galois-developed libraries that are pinned as specific versions in the `deps/` directory.

### Project Structure

The repository contains multiple Cabal packages organized as follows:

| Package | Purpose | Location |
|---------|---------|----------|
| `grease` | Core library | [grease/grease.cabal]() |
| `grease-cli` | Command-line interface | [grease-cli/grease-cli.cabal]() |
| `grease-aarch32` | AArch32 architecture support | [grease-aarch32/grease-aarch32.cabal]() |
| `grease-ppc` | PowerPC architecture support | [grease-ppc/grease-ppc.cabal]() |
| `grease-x86` | x86-64 architecture support | [grease-x86/grease-x86.cabal]() |
| `grease-diagrams` | Documentation diagrams | [doc/diagrams/grease-diagrams.cabal]() |

**GREASE Package Dependencies**

```mermaid
graph TB
    subgraph "GREASE Packages"
        CLI["grease-cli<br/>Main executable"]
        CORE["grease<br/>Core library"]
        X86["grease-x86<br/>x86-64 support"]
        ARM["grease-aarch32<br/>AArch32 support"]
        PPC["grease-ppc<br/>PowerPC support"]
        DIAGRAMS["grease-diagrams<br/>Documentation"]
    end
    
    subgraph "Submodule Dependencies"
        CRUCIBLE["crucible<br/>Symbolic execution"]
        MACAW["macaw-*<br/>Binary analysis"]
        WHAT4["what4<br/>SMT interface"]
        LLVM["llvm-pretty<br/>LLVM support"]
        ELF["elf-edit<br/>ELF parsing"]
        STUBS["stubs-*<br/>Function stubs"]
    end
    
    CLI --> CORE
    CLI --> X86
    CLI --> ARM  
    CLI --> PPC
    
    CORE --> CRUCIBLE
    CORE --> MACAW
    CORE --> WHAT4
    CORE --> LLVM
    CORE --> ELF
    
    X86 --> STUBS
    ARM --> STUBS
    PPC --> STUBS
    
    X86 --> CORE
    ARM --> CORE
    PPC --> CORE
```

Sources: [cabal.project:6-66](), [grease-cli/grease-cli.cabal:141-195](), [grease/grease.cabal:165-186]()

## Build Configuration

### Initial Build

Build the main executable to verify the development environment:

```bash
cabal configure --enable-tests --semaphore
cabal build pkg:grease-cli
```

The `--semaphore` flag helps with parallel builds, and `--enable-tests` ensures test dependencies are available.

### GHC Compiler Options

GREASE uses extensive warning configuration to maintain code quality. The shared configuration includes:

- **Error promotion**: Many warnings are treated as errors ([grease/grease.cabal:51-109]())
- **GHC version compatibility**: Conditional flags for different GHC versions ([grease/grease.cabal:111-135]())
- **Code quality enforcement**: Missing signatures, unused imports, etc. are errors

### Architecture-Specific Builds

Each architecture package can be built independently:

```bash
# Build specific architecture support
cabal build pkg:grease-x86
cabal build pkg:grease-aarch32
cabal build pkg:grease-ppc
```

### Dependency Management

GREASE pins specific versions of its submodule dependencies in [cabal.project]() rather than using version bounds, ensuring reproducible builds across the development team.

Sources: [doc/dev/dev.md:22-27](), [grease/grease.cabal:25-135](), [.github/workflows/ci.yaml:87-93]()

## Development Tools Setup

### Code Formatting with Fourmolu

Install and configure Fourmolu for consistent code formatting:

```bash
cabal install fourmolu-0.18.0.0
```

Format all Haskell files:
```bash
fourmolu --mode inplace $(git ls-files '*.hs')
```

Set up a pre-commit hook for automatic formatting:
```bash
cat <<'EOF' > .git/hooks/pre-commit
#!/usr/bin/env bash
set -eu
files=$(git diff --name-only --cached -- '*.hs')
if [[ -n "${files}" ]]; then
    fourmolu --mode inplace ${files[@]}
    git add ${files[@]}
fi
EOF
chmod +x .git/hooks/pre-commit
```

Configure Git to ignore formatting commits in blame:
```bash
git config blame.ignorerevsfile .git-blame-ignore-revs
```

### Linting with HLint

Install HLint and run on the codebase:

```bash
# Run HLint on all source directories
hlint grease{,-aarch32,-ppc,-x86}/src grease-cli/{main,src,tests}
```

### Python Tool Setup

For Python scripts and the Ghidra plugin, install Ruff:

```bash
# Format Python code
ruff format scripts/lint ghidra_scripts

# Lint Python code  
ruff check scripts/lint ghidra_scripts
```

### Documentation Tools

Install mdBook for building documentation:

```bash
cargo install mdbook
cd doc
mdbook build
```

**Development Tool Workflow**

```mermaid
flowchart LR
    subgraph "Code Editing"
        EDIT["Edit Haskell Code"]
        PYTHON["Edit Python Scripts"]
        DOCS["Edit Documentation"]
    end
    
    subgraph "Automated Checks"
        FOURMOLU["fourmolu --mode inplace"]
        HLINT["hlint source dirs"]
        RUFF_FMT["ruff format"]
        RUFF_CHECK["ruff check"]
        TYPOS["typos doc/"]
    end
    
    subgraph "Build & Test"
        CABAL_BUILD["cabal build"]
        CABAL_TEST["cabal test"]
        HADDOCK["cabal haddock"]
    end
    
    EDIT --> FOURMOLU
    EDIT --> HLINT
    PYTHON --> RUFF_FMT
    PYTHON --> RUFF_CHECK
    DOCS --> TYPOS
    
    FOURMOLU --> CABAL_BUILD
    HLINT --> CABAL_BUILD
    CABAL_BUILD --> CABAL_TEST
    CABAL_BUILD --> HADDOCK
```

Sources: [doc/dev/dev.md:76-84](), [.github/workflows/lint.yml:23-82](), [doc/dev/dev.md:115-143]()

## IDE Configuration

### Haskell Language Server

For optimal development experience, configure Haskell Language Server (HLS) with your editor. The project's extensive warning configuration will be respected by HLS.

Create a `hie.yaml` file in the project root if needed:

```yaml
cradle:
  cabal:
    - path: "grease/src"
      component: "lib:grease"
    - path: "grease-cli/src"
      component: "lib:grease-cli"
    - path: "grease-cli/main"
      component: "exe:grease"
    - path: "grease-x86/src"
      component: "lib:grease-x86"
    - path: "grease-aarch32/src"
      component: "lib:grease-aarch32"
    - path: "grease-ppc/src"
      component: "lib:grease-ppc"
```

### Ghidra Plugin Development

For developing the Ghidra plugin, set up Python type stubs:

```bash
# Create virtual environment for Ghidra development
python -m venv ghidra-dev
source ghidra-dev/bin/activate
pip install ghidra-stubs
```

Configure your editor to use this virtual environment for the `ghidra_scripts/grease.py` file to enable autocomplete and type checking.

### Editor-Specific Configuration

Configure your editor to:
- Run Fourmolu on save for Haskell files
- Use the project's GHC version for type checking
- Enable HLint integration
- Set up Ruff for Python files

Sources: [doc/dev/ghidra-script-dev.md:1-18](), [doc/dev/dev.md:86-105]()

## Validation and Testing

### Build Verification

Verify your development environment with a complete build:

```bash
# Build all packages
cabal build all

# Run tests
cabal test all

# Build documentation
cabal haddock --disable-documentation pkg:grease pkg:grease-cli
```

### Linting Validation

Run the complete linting suite locally:

```bash
# Haskell formatting
fourmolu --mode check $(git ls-files '*.hs')

# Haskell linting  
hlint grease{,-aarch32,-ppc,-x86}/src grease-cli/{main,src,tests}

# Python linting
ruff format --check scripts/lint ghidra_scripts
ruff check scripts/lint ghidra_scripts

# Documentation spell check
typos doc/

# Check for stale TODOs
python3 scripts/lint/stale-todo.py grease*
```

### Docker Development Environment

As an alternative to local setup, use the Docker development environment:

```bash
# Build in Docker
docker build -t grease-dev .

# Run tests in Docker  
docker run --entrypoint grease-tests grease-dev
```

The Dockerfile provides a complete reference implementation of the development environment setup.

Sources: [.github/workflows/ci.yaml:91-134](), [.github/workflows/lint.yml:36-82](), [Dockerfile:69-78]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grease-cli/src/Grease/Profiler/EmbeddedData.hs](grease-cli/src/Grease/Profiler/EmbeddedData.hs)
- [grease-cli/tests/Main.hs](grease-cli/tests/Main.hs)
- [grease-cli/tests/Makefile](grease-cli/tests/Makefile)
- [grease-cli/tests/extract-cflags.py](grease-cli/tests/extract-cflags.py)
- [grease-cli/tests/llvm-bc/arg-di-types.bc](grease-cli/tests/llvm-bc/arg-di-types.bc)
- [grease-cli/tests/llvm/branch-fresh-bytes.llvm.cbl](grease-cli/tests/llvm/branch-fresh-bytes.llvm.cbl)
- [grease-cli/tests/refine/neg/libpng-cve-2018-13785/test.c](grease-cli/tests/refine/neg/libpng-cve-2018-13785/test.c)
- [grease-cli/tests/refine/pos/user_override/shouldnt_loop.aux.cbl](grease-cli/tests/refine/pos/user_override/shouldnt_loop.aux.cbl)
- [grease-cli/tests/refine/pos/user_override/test.c](grease-cli/tests/refine/pos/user_override/test.c)
- [grease-cli/tests/sanity/pass/dwarf-shapes/test.c](grease-cli/tests/sanity/pass/dwarf-shapes/test.c)
- [grease-cli/tests/test.lua](grease-cli/tests/test.lua)
- [grease/src/Grease/LLVM/DebugInfo.hs](grease/src/Grease/LLVM/DebugInfo.hs)

</details>



This document covers GREASE's comprehensive test suite, including test organization, execution framework, and procedures for adding new tests. The testing infrastructure supports multiple architectures (ARM, x86-64, PowerPC) and various input formats (ELF binaries, LLVM bitcode, S-expressions).

For information about development environment setup, see [Development Environment Setup](#5.1). For code style guidelines when writing tests, see [Code Style and Haskell Idioms](#5.3).

## Test Organization

GREASE's test suite is organized into categorical directories under `grease-cli/tests/`, each containing architecture-specific test cases that validate different aspects of the analysis engine.

### Test Directory Structure

```mermaid
graph TB
    subgraph "Test Categories"
        ARM["arm/<br/>AArch32 Tests"]
        LLVM["llvm/<br/>LLVM S-Expression Tests"]
        LLVM_BC["llvm-bc/<br/>LLVM Bitcode Tests"]
        PPC32["ppc32/<br/>PowerPC Tests"]
        PROP["prop/<br/>Property Tests"]
        REFINE["refine/<br/>Refinement Tests"]
        SANITY["sanity/<br/>Basic Functionality"]
        UX["ux/<br/>User Experience Tests"]
        X86["x86/<br/>x86-64 Tests"]
    end
    
    subgraph "Test Files per Category"
        C_FILE["test.c<br/>Source Code"]
        ELF_ARM["test.armv7l.elf<br/>ARM Binary"]
        ELF_X64["test.x64.elf<br/>x64 Binary"]
        ELF_PPC["test.ppc32.elf<br/>PPC Binary"]
        BC_FILE["test.bc<br/>LLVM Bitcode"]
        CBL_FILE["test.cbl<br/>S-Expression"]
    end
    
    subgraph "Test Expectations"
        LUA_COMMENTS["// arm: ok()<br/>Architecture-specific"]
        GENERIC_COMMENTS["// all: flags {...}<br/>Generic directives"]
        SEXP_COMMENTS[";; check 'pattern'<br/>S-expression tests"]
    end
    
    ARM --> C_FILE
    C_FILE --> ELF_ARM
    C_FILE --> LUA_COMMENTS
    LLVM_BC --> BC_FILE
    LLVM --> CBL_FILE
    CBL_FILE --> SEXP_COMMENTS
```

**Test Categories:**
- `arm/` - AArch32-specific functionality and edge cases
- `llvm/` - LLVM S-expression programs for direct symbolic execution
- `llvm-bc/` - LLVM bitcode tests compiled from C sources
- `ppc32/` - PowerPC-specific tests and instruction handling
- `prop/` - Property-based tests for specific behaviors
- `refine/` - Tests for the iterative refinement process
- `sanity/` - Basic functionality and regression tests
- `ux/` - User experience and CLI interface tests
- `x86/` - x86-64 specific functionality

Sources: [grease-cli/tests/Main.hs:252-264]()

### Test Discovery and Execution

```mermaid
graph TB
    subgraph "Test Discovery Process"
        DISCOVER["discoverTests<br/>Recursive Directory Walk"]
        FILTER["Filter Support Files<br/>Skip .aux, extra/"]
        CLASSIFY["fileTest<br/>Classify by Extension"]
    end
    
    subgraph "Test Type Classification"
        ELF_TEST["oughtaBin<br/>.elf files"]
        BC_TEST["oughtaBc<br/>.bc files"] 
        CBL_TEST["oughtaSexp<br/>.cbl files"]
    end
    
    subgraph "Test Execution"
        TASTY["Tasty Framework<br/>Test Runner"]
        OUGHTA["Oughta Library<br/>Expectation Processing"]
        LUA_ENGINE["Lua Engine<br/>Assertion Evaluation"]
        GREASE_SIM["simulateFile<br/>GREASE Analysis"]
    end
    
    DISCOVER --> FILTER
    FILTER --> CLASSIFY
    
    CLASSIFY --> ELF_TEST
    CLASSIFY --> BC_TEST
    CLASSIFY --> CBL_TEST
    
    ELF_TEST --> TASTY
    BC_TEST --> TASTY
    CBL_TEST --> TASTY
    
    TASTY --> OUGHTA
    OUGHTA --> LUA_ENGINE
    LUA_ENGINE --> GREASE_SIM
```

The `discoverTests` function recursively walks test directories, filtering out support files and classifying tests by file extension. Each test type uses the Oughta framework to extract embedded expectations and execute GREASE analysis.

Sources: [grease-cli/tests/Main.hs:233-248](), [grease-cli/tests/Main.hs:224-230]()

## Test Execution Framework

GREASE uses a multi-layered testing framework combining Haskell's Tasty, the Oughta expectation library, and Lua for test assertions.

### Framework Integration

```mermaid
graph TB
    subgraph "Test File Processing"
        C_SOURCE["test.c<br/>C Source with Comments"]
        OUGHTA_PARSE["Oughta.fromLines<br/>Extract Lua Directives"]
        LUA_PROG["LuaProgram<br/>Test Expectations"]
    end
    
    subgraph "Lua Runtime Environment"
        PRELUDE["test.lua<br/>Helper Functions"]
        GREASE_BRIDGE["go() Function<br/>GREASE Execution Bridge"]
        FLAGS_FUNC["flags() Function<br/>CLI Option Injection"]
        ASSERTIONS["ok(), must_fail()<br/>Assertion Functions"]
    end
    
    subgraph "GREASE Execution"
        OPTS_PARSE["optsFromList<br/>CLI Option Parsing"]
        SIM_FILE["simulateFile<br/>Symbolic Execution"]
        LOG_CAPTURE["withCapturedLogs<br/>Output Capture"]
        RESULT_CHECK["Oughta.check<br/>Expectation Validation"]
    end
    
    C_SOURCE --> OUGHTA_PARSE
    OUGHTA_PARSE --> LUA_PROG
    
    LUA_PROG --> PRELUDE
    PRELUDE --> GREASE_BRIDGE
    PRELUDE --> FLAGS_FUNC
    PRELUDE --> ASSERTIONS
    
    GREASE_BRIDGE --> OPTS_PARSE
    OPTS_PARSE --> SIM_FILE
    SIM_FILE --> LOG_CAPTURE
    LOG_CAPTURE --> RESULT_CHECK
```

The framework extracts Lua test directives from comments in C source files, executes them in a Lua environment with GREASE helper functions, and validates the results against expected patterns.

Sources: [grease-cli/tests/Main.hs:161-171](), [grease-cli/tests/Main.hs:88-112](), [grease-cli/tests/test.lua:1-17]()

### Test Assertion Functions

| Function | Purpose | Usage Pattern |
|----------|---------|---------------|
| `ok()` | Test expects successful analysis | `// all: ok()` |
| `could_not_infer()` | Expects inference failure | `// arm: could_not_infer()` |
| `must_fail()` | Expects analysis failure | `// x64: must_fail()` |
| `next_line_must_fail()` | Expects failure at specific line | `// all: next_line_must_fail()` |
| `req_failed()` | Expects assertion failure | `// all: req_failed()` |
| `uninit_stack()` | Expects uninitialized stack read | `// arm: uninit_stack()` |
| `no_heuristic()` | Expects no applicable heuristic | `// all: no_heuristic()` |

Sources: [grease-cli/tests/test.lua:1-17]()

## Test Binary Building

The Makefile system builds test binaries for multiple architectures with carefully configured compiler flags to produce minimal, analyzable binaries.

### Compiler Configuration

```mermaid
graph TB
    subgraph "Compiler Toolchains"
        ARMCC["armv7l-linux-musleabi-gcc<br/>ARM Cross-compiler"]
        X64CC["clang-14<br/>x86-64 Compiler"] 
        PPC32CC["powerpc-linux-musl-gcc<br/>PowerPC Cross-compiler"]
    end
    
    subgraph "Compilation Flags"
        COMMON["CFLAGS_COMMON<br/>-fno-stack-protector<br/>-nostartfiles<br/>-Wl,--unresolved-symbols=ignore-all"]
        NO_LIBS["CFLAGS_NO_LIBS<br/>-nodefaultlibs<br/>-nolibc -nostdlib"]
        STATIC["CFLAGS_STATIC<br/>-static -no-pie"]
    end
    
    subgraph "Binary Categories"
        STATIC_BINS["Static Binaries<br/>Self-contained"]
        DYNAMIC_BINS["Dynamic Binaries<br/>libc Dependencies"]
        STRIPPED_BINS["Stripped Binaries<br/>No Debug Info"]
        SHARED_LIBS["Shared Libraries<br/>.so Files"]
    end
    
    ARMCC --> COMMON
    X64CC --> COMMON
    PPC32CC --> COMMON
    
    COMMON --> NO_LIBS
    COMMON --> STATIC
    
    STATIC --> STATIC_BINS
    COMMON --> DYNAMIC_BINS
    STATIC --> STRIPPED_BINS
    COMMON --> SHARED_LIBS
```

The build system uses architecture-specific toolchains with standardized flags to create minimal test binaries. Most tests use static linking with no standard libraries to reduce binary size and eliminate external dependencies.

Sources: [grease-cli/tests/Makefile:15-32](), [grease-cli/tests/Makefile:3-6]()

### Binary Type Classification

| Binary Type | Compiler Flags | Use Case | Example Directories |
|-------------|----------------|----------|-------------------|
| Static | `CFLAGS` (all flags) | Standard test cases | Most `prop/`, `sanity/` tests |
| Dynamic | `CFLAGS_COMMON` only | libc integration tests | `refine/pos/malloc` |
| PIE | `CFLAGS_COMMON -fpic` | Position-independent tests | `refine/pos/pie` |
| Stripped | `CFLAGS + strip` | No debug info tests | `refine/pos/stripped` |
| With Libraries | `CFLAGS_COMMON CFLAGS_STATIC` | System call tests | `sanity/pass/syscall` |
| Stack Protected | `-fstack-protector-all` | Stack protection tests | `refine/pos/stack_protector` |

Sources: [grease-cli/tests/Makefile:114-129](), [grease-cli/tests/Makefile:40-84]()

## Writing New Tests

### Test File Structure

New tests follow a standardized structure with embedded Lua directives in C comments:

```c
/* Copyright (c) Galois, Inc. 2024 */

// Test description and purpose

// all: flags {"--symbol", "function_name"}
// all: flags {"--additional", "options"}
// arm: go(prog)
// x64: go(prog)

void function_name(void) {
    // Test implementation
}

// all: ok()
// arm: could_not_infer()
```

Sources: [grease-cli/tests/refine/pos/user_override/test.c:1-15]()

### Architecture-Specific Directives

Tests can specify different expectations and behaviors per architecture using prefixed comments:

| Prefix | Architecture | Usage |
|--------|-------------|--------|
| `all:` | All architectures | Generic directives |
| `arm:` | AArch32 | ARM-specific behavior |
| `x64:` | x86-64 | x64-specific behavior |
| `ppc32:` | PowerPC | PPC-specific behavior |

The test system parses these prefixes using `archComment` mappings and executes architecture-appropriate test logic.

Sources: [grease-cli/tests/Main.hs:63-68](), [grease-cli/tests/Main.hs:188-192]()

### LLVM Bitcode and S-Expression Tests

For LLVM bitcode tests, compiler flags are embedded using `// CFLAGS:` comments:

```c
// CFLAGS: -emit-llvm -frecord-command-line -g
```

S-expression tests use semicolon comments for Lua directives:

```lisp
;; flags {"--symbol", "test"}
;; go(prog)

(defun @test ((p (Ptr 64))) Unit
  ;; implementation
  )

;; check "Expected pattern"
```

The `extract-cflags.py` script processes CFLAGS comments and expands flag groups like `$LLVM`.

Sources: [grease-cli/tests/extract-cflags.py:11-14](), [grease-cli/tests/llvm/branch-fresh-bytes.llvm.cbl:6-24]()

### Debug Information Tests

Tests can utilize DWARF debug information for shape inference:

```c
struct bar {
  int x;
};

int foo(int x, int *y, struct bar *z) { 
  return x + *y + z->x; 
}

// all: flags {"--symbol", "foo", "--use-debug-info-types", "--no-heuristics"}
```

These tests validate that GREASE can automatically infer correct memory preconditions from debug information without requiring manual heuristics.

Sources: [grease-cli/tests/sanity/pass/dwarf-shapes/test.c:10-14]()

---

# Page: Code Style and Haskell Idioms

# Code Style and Haskell Idioms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [doc/dev/ghidra-script-dev.md](doc/dev/ghidra-script-dev.md)
- [doc/dev/glossary.md](doc/dev/glossary.md)
- [doc/dev/haskell-idioms.md](doc/dev/haskell-idioms.md)
- [doc/dev/on-boarding.md](doc/dev/on-boarding.md)
- [doc/ghidra-plugin.md](doc/ghidra-plugin.md)
- [ghidra_scripts/grease.py](ghidra_scripts/grease.py)
- [scripts/lint/stale-todo.py](scripts/lint/stale-todo.py)
- [scripts/lint/whitespace.py](scripts/lint/whitespace.py)

</details>



This document covers the coding conventions, formatting standards, and advanced Haskell idioms used throughout the GREASE codebase. It serves as a guide for developers contributing to GREASE, ensuring consistency and explaining the sophisticated dependently-typed Haskell patterns employed in the project.

For information about setting up the development environment, see [Development Environment Setup](#5.1). For details about the testing infrastructure, see [Testing Infrastructure](#5.2).

## Code Formatting and Linting Pipeline

GREASE employs a comprehensive set of automated tools to maintain code quality and consistency across multiple languages.

```mermaid
flowchart TD
    PR["Pull Request"] --> GHA["GitHub Actions"]
    
    subgraph "Haskell Quality Checks"
        FOURMOLU["fourmolu v0.18.0.0<br/>Code Formatting"]
        HLINT["hlint v3.8<br/>Style Linting"]
        WHITESPACE["whitespace.py<br/>Trailing Whitespace Check"]
    end
    
    subgraph "Python Quality Checks"
        RUFF_LINT["ruff check<br/>Python Linting"]
        RUFF_FORMAT["ruff format<br/>Python Formatting"]
        SCALA_LINT["spotlessCheck<br/>Scala Formatting"]
    end
    
    subgraph "Documentation Checks"
        TYPOS["typos v1.32.0<br/>Spell Checking"]
        STALE_TODO["stale-todo.py<br/>GitHub Issue Tracking"]
    end
    
    GHA --> FOURMOLU
    GHA --> HLINT
    GHA --> WHITESPACE
    GHA --> RUFF_LINT
    GHA --> RUFF_FORMAT
    GHA --> SCALA_LINT
    GHA --> TYPOS
    GHA --> STALE_TODO
    
    FOURMOLU --> PASS["All Checks Pass"]
    HLINT --> PASS
    WHITESPACE --> PASS
    RUFF_LINT --> PASS
    RUFF_FORMAT --> PASS
    SCALA_LINT --> PASS
    TYPOS --> PASS
    STALE_TODO --> PASS
```

**Sources:** [.github/workflows/lint.yml:1-83]()

## Haskell Code Style Conventions

### Formatting Standards

GREASE uses `fourmolu` version 0.18.0.0 for consistent Haskell code formatting. The formatter enforces:

- Consistent indentation and alignment
- Standardized import organization
- Uniform spacing around operators and punctuation

The formatting is automatically checked in CI and must pass before code can be merged.

### Linting Rules

The codebase is linted using `hlint` version 3.8, which checks for:

- Redundant code patterns
- Suggested simplifications
- Best practice violations
- Common Haskell idioms

### File Organization

Haskell source files are organized across architecture-specific packages:
- `grease/src` - Core GREASE library
- `grease-aarch32/src` - AArch32 architecture support
- `grease-ppc/src` - PowerPC architecture support  
- `grease-x86/src` - x86-64 architecture support
- `grease-cli/{main,src,tests}` - Command-line interface

**Sources:** [.github/workflows/lint.yml:23-27](), [.github/workflows/lint.yml:59-70]()

## Advanced Haskell Idioms

GREASE extensively uses sophisticated Haskell patterns for dependently-typed programming. These idioms may be unfamiliar to developers new to advanced Haskell.

### Existential Types with `Some`

```mermaid
graph TB
    subgraph "Existential Type Pattern"
        SOME_DEF["data Some f where<br/>Some :: f x -> Some f"]
        USAGE["someLength :: Some [] -> Int<br/>someLength (Some l) = length l"]
        VARIANTS["SomeShape, SomeMemPtr<br/>Custom Some variants"]
    end
    
    subgraph "GREASE Usage Examples"
        SHAPE_SYS["Shape System<br/>grease/src/Grease/Types/Shape.hs"]
        MEM_PTR["Memory Pointers<br/>grease/src/Grease/Memory.hs"]
        CFG_NODES["CFG Handling<br/>Crucible integration"]
    end
    
    SOME_DEF --> SHAPE_SYS
    SOME_DEF --> MEM_PTR
    SOME_DEF --> CFG_NODES
    
    USAGE --> VARIANTS
```

Types beginning with `Some` indicate existential quantification over type parameters. This pattern is used throughout GREASE for handling values where the exact type parameter is unknown at compile time but can be recovered through pattern matching.

**Sources:** [doc/dev/haskell-idioms.md:7-23]()

### Faux Let-Bindings in Type Signatures

When complex types appear multiple times in a signature, GREASE uses equality constraints to create readable type aliases:

```haskell
-- Instead of repeating long types
analyze ::
  ( t ~ AnalysisState arch solver scope
  , MonadAnalysis t
  , HasSolver t solver
  ) =>
  t -> CrucibleCFG -> IO AnalysisResult
```

This pattern appears frequently in GREASE's analysis modules where complex parameterized types are common.

**Sources:** [doc/dev/haskell-idioms.md:25-59]()

### Pattern Matching on Pure Values in Do-Blocks

```mermaid
flowchart LR
    subgraph "Traditional Pattern Matching"
        CASE["case someValue of<br/>Some x -> action x"]
    end
    
    subgraph "Do-Block Pattern Matching"
        DO_PURE["do<br/>Some x <- pure someValue<br/>action x"]
    end
    
    subgraph "Why This Works"
        DESUGAR["Desugars to:<br/>pure someValue >>= \\(Some x) -> action x"]
    end
    
    CASE --> DO_PURE
    DO_PURE --> DESUGAR
```

This idiom avoids deep nesting when pattern matching on multiple existential types or constraint-capturing constructors sequentially.

**Sources:** [doc/dev/haskell-idioms.md:60-126]()

### Constraint-Capturing GADT Constructors

GREASE uses GADTs extensively to capture type constraints and equality relationships:

```haskell
data ArchConstraints arch where
  X86Constraints :: ArchConstraints X86_64
  ArmConstraints :: ArchConstraints AArch32
  
-- Pattern matching brings architecture-specific constraints into scope
analyzeWithArch :: ArchConstraints arch -> BinaryFormat arch -> Analysis
analyzeWithArch archConstraints binary = do
  constraints <- pure archConstraints  -- Brings arch constraints into scope
  -- Now can use arch-specific operations
```

This pattern enables GREASE's architecture-agnostic core with architecture-specific implementations.

**Sources:** [doc/dev/haskell-idioms.md:129-196]()

## Python Code Style

### Ruff Configuration

Python scripts in GREASE use `ruff` for both linting and formatting with specific configuration:

```mermaid
graph TB
    subgraph "Python Files"
        GHIDRA["ghidra_scripts/grease.py<br/>Ghidra Integration"]
        LINT_SCRIPTS["scripts/lint/*.py<br/>Custom Linters"]
        EXTRACT["grease-cli/tests/extract-cflags.py<br/>Test Utilities"]
    end
    
    subgraph "Ruff Checks"
        LINT_CHECK["ruff check<br/>Style & Error Detection"]
        FORMAT_CHECK["ruff format --check<br/>Formatting Verification"]
        SPECIAL_RULES["# ruff: noqa: F821 F405 F403<br/>Ghidra-specific Exceptions"]
    end
    
    GHIDRA --> LINT_CHECK
    GHIDRA --> FORMAT_CHECK
    GHIDRA --> SPECIAL_RULES
    
    LINT_SCRIPTS --> LINT_CHECK
    LINT_SCRIPTS --> FORMAT_CHECK
    
    EXTRACT --> LINT_CHECK
    EXTRACT --> FORMAT_CHECK
```

### Ghidra Script Conventions

The Ghidra integration script includes specific style exceptions due to Ghidra's runtime environment:

- `F821` - Undefined name exceptions for Ghidra-provided globals
- `F405` - Star import exceptions for Ghidra built-ins  
- `F403` - Unable to detect undefined names from star imports
- `E741` - Ambiguous variable name exceptions

**Sources:** [.github/workflows/lint.yml:39-58](), [ghidra_scripts/grease.py:25-31]()

## Documentation and Maintenance Standards

### TODO Tracking

GREASE enforces that all TODO comments reference open GitHub issues:

```python
# Pattern: TODO(#123) - description
# Checked by: scripts/lint/stale-todo.py
```

The linter automatically verifies that referenced issues remain open, preventing stale TODOs from accumulating.

### Spell Checking

Documentation files undergo automated spell checking using `typos` v1.32.0, ensuring consistency in technical documentation.

### Whitespace Standards

All source files are checked for trailing whitespace using a custom Python linter, maintaining clean diffs and consistent formatting.

**Sources:** [.github/workflows/lint.yml:72-82](), [scripts/lint/stale-todo.py:1-57](), [scripts/lint/whitespace.py:1-37]()

## Dependency Management Patterns

GREASE's sophisticated type system requires careful management of dependently-typed libraries:

```mermaid
graph TB
    subgraph "Core Dependencies"
        PARAM_UTILS["parameterized-utils<br/>Dependent Types Foundation"]
        WHAT4["what4<br/>Symbolic Terms & SMT"]
        CRUCIBLE["crucible<br/>Symbolic Execution Engine"]
        MACAW["macaw<br/>Binary Analysis Framework"]
    end
    
    subgraph "Type System Patterns"
        SINGLETONS["Singleton Types<br/>Type-level Programming"]
        GADTS["GADTs<br/>Constraint Capture"]
        TYPE_FAMILIES["Type Families<br/>Dependent Computation"]
        EXISTENTIALS["Existential Types<br/>Some Pattern"]
    end
    
    subgraph "Architecture Support"
        ARCH_SPECIFIC["Architecture Packages<br/>grease-{x86,aarch32,ppc}"]
        MACAW_ARCH["macaw-{x86,arm,ppc}<br/>Architecture Backends"]
    end
    
    PARAM_UTILS --> SINGLETONS
    PARAM_UTILS --> GADTS
    PARAM_UTILS --> EXISTENTIALS
    
    WHAT4 --> TYPE_FAMILIES
    CRUCIBLE --> GADTS
    MACAW --> ARCH_SPECIFIC
    
    ARCH_SPECIFIC --> MACAW_ARCH
```

The dependency structure reflects GREASE's layered architecture, where each level builds upon increasingly sophisticated type system features to ensure correctness and expressiveness.

**Sources:** [doc/dev/haskell-idioms.md:1-196](), [doc/dev/on-boarding.md:53-83]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [Dockerfile](Dockerfile)
- [cabal.project](cabal.project)
- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/builtins.md](doc/builtins.md)
- [doc/dev/dev.md](doc/dev/dev.md)
- [doc/diagrams/grease-diagrams.cabal](doc/diagrams/grease-diagrams.cabal)
- [doc/io.md](doc/io.md)
- [doc/overrides.md](doc/overrides.md)
- [doc/scripts/get-overrides.sh](doc/scripts/get-overrides.sh)
- [grease-aarch32/grease-aarch32.cabal](grease-aarch32/grease-aarch32.cabal)
- [grease-cli/grease-cli.cabal](grease-cli/grease-cli.cabal)
- [grease-ppc/grease-ppc.cabal](grease-ppc/grease-ppc.cabal)
- [grease-x86/grease-x86.cabal](grease-x86/grease-x86.cabal)
- [grease/grease.cabal](grease/grease.cabal)
- [grease/src/Grease/Shape/NoTag.hs](grease/src/Grease/Shape/NoTag.hs)

</details>



This page provides comprehensive reference documentation for GREASE components, APIs, configuration options, and data formats. It serves as a technical index to the key interfaces and structures that developers and advanced users need when working with GREASE.

For getting started with basic usage, see [Getting Started](#2). For architectural details about how these components work internally, see [Architecture](#4). For development setup and contribution guidelines, see [Development](#5).

## Package Structure Overview

GREASE is organized as a multi-package Haskell project with architecture-specific extensions and a unified command-line interface.

### Core Package Hierarchy

```mermaid
graph TB
    subgraph "User Interface"
        CLI["grease-cli<br/>Command Line Interface"]
        DOCKER["Docker Container<br/>ghcr.io/galoisinc/grease"]
    end
    
    subgraph "Core Library"
        GREASE["grease<br/>Core Analysis Engine"]
    end
    
    subgraph "Architecture Extensions"
        AARCH32["grease-aarch32<br/>AArch32 Support"]
        PPC["grease-ppc<br/>PowerPC Support"]
        X86["grease-x86<br/>x86-64 Support"]
    end
    
    subgraph "External Dependencies"
        CRUCIBLE["crucible<br/>Symbolic Execution"]
        MACAW["macaw-*<br/>Binary Analysis"]
        WHAT4["what4<br/>SMT Interface"]
    end
    
    CLI --> GREASE
    CLI --> AARCH32
    CLI --> PPC
    CLI --> X86
    DOCKER --> CLI
    
    GREASE --> CRUCIBLE
    GREASE --> WHAT4
    AARCH32 --> MACAW
    PPC --> MACAW  
    X86 --> MACAW
```

Sources: [grease/grease.cabal:1-276](), [grease-cli/grease-cli.cabal:1-244](), [grease-aarch32/grease-aarch32.cabal:1-158](), [grease-ppc/grease-ppc.cabal:1-158](), [grease-x86/grease-x86.cabal:1-159](), [cabal.project:1-67]()

### Package Dependencies and Build Configuration

| Package | Purpose | Key Dependencies |
|---------|---------|------------------|
| `grease` | Core analysis engine and shape system | `crucible`, `crucible-llvm`, `macaw-base`, `what4` |
| `grease-cli` | Command-line interface and main executable | `grease`, architecture packages, `optparse-applicative` |
| `grease-aarch32` | AArch32 binary analysis support | `grease`, `macaw-aarch32`, `macaw-aarch32-symbolic` |
| `grease-ppc` | PowerPC binary analysis support | `grease`, `macaw-ppc`, `macaw-ppc-symbolic` |  
| `grease-x86` | x86-64 binary analysis support | `grease`, `macaw-x86`, `macaw-x86-symbolic` |

Sources: [grease/grease.cabal:140-187](), [grease-cli/grease-cli.cabal:140-196]()

## Core API Components

The GREASE API is organized around several key subsystems that can be accessed programmatically or through configuration.

### Main Analysis Interface

```mermaid
graph LR
    subgraph "Entry Points"
        MAIN["Grease.Main<br/>Primary Analysis"]
        CLI_MOD["Grease.Cli<br/>CLI Interface"]
    end
    
    subgraph "Core Analysis Components"
        REFINE["Grease.Refine<br/>Refinement Loop"]
        SETUP["Grease.Setup<br/>Symbolic State Setup"]
        SHAPES["Grease.Shape<br/>Memory Layout Modeling"]
        HEURISTIC["Grease.Heuristic<br/>Error-driven Refinement"]
    end
    
    subgraph "Binary Processing"
        MACAW_MOD["Grease.Macaw<br/>Binary Analysis"]
        LLVM_MOD["Grease.LLVM<br/>LLVM Processing"]
        LOAD["Grease.Macaw.Load<br/>ELF Loading"]
    end
    
    MAIN --> REFINE
    CLI_MOD --> MAIN
    REFINE --> SETUP
    REFINE --> SHAPES
    REFINE --> HEURISTIC
    SETUP --> SHAPES
    MAIN --> MACAW_MOD
    MAIN --> LLVM_MOD
    MACAW_MOD --> LOAD
```

Sources: [grease/grease.cabal:188-268](), [grease-cli/grease-cli.cabal:197-200]()

### Shape System API

The shape system provides the core memory modeling capabilities through a hierarchy of types and operations.

```mermaid
graph TB
    subgraph "Shape Core Types"
        SHAPE["Shape ext tag t<br/>Primary Abstraction"]
        PTR_SHAPE["Grease.Shape.Pointer<br/>PtrShape, PtrTarget"]
        MEM_SHAPE["Grease.Shape<br/>MemShape"]
        NOTAG["Grease.Shape.NoTag<br/>NoTag"]
    end
    
    subgraph "Shape Operations"
        PARSE["Grease.Shape.Parse<br/>JSON → Shape"]
        PRINT["Grease.Shape.Print<br/>Shape → Text"]
        CONCRETIZE["Grease.Shape.Concretize<br/>Symbolic → Concrete"]
        SELECTOR["Grease.Shape.Selector<br/>Path Selection"]
    end
    
    subgraph "Input Sources"
        JSON["JSON Files<br/>User Specifications"]
        SIMPLE["Grease.Shape.Simple<br/>CLI Flags"]
        DWARF["DWARF Debug Info<br/>Type Information"]
    end
    
    JSON --> PARSE
    SIMPLE --> SHAPE
    DWARF --> PARSE
    PARSE --> SHAPE
    SHAPE --> PTR_SHAPE
    SHAPE --> MEM_SHAPE
    SHAPE --> NOTAG
    SHAPE --> PRINT
    SHAPE --> CONCRETIZE
    SHAPE --> SELECTOR
```

Sources: [grease/grease.cabal:251-259](), [grease/src/Grease/Shape/NoTag.hs:1-41]()

### Override System API

GREASE provides multiple mechanisms for function modeling and override specification.

```mermaid
graph TB
    subgraph "Override Types"
        BUILTIN["Built-in Overrides<br/>Grease.*.Overrides.Builtin"]
        SEXP["S-Expression Overrides<br/>Grease.*.Overrides.SExp"]
        YAML_OVER["YAML Address Overrides<br/>--overrides-yaml"]
    end
    
    subgraph "Architecture-Specific"
        LLVM_OVER["Grease.LLVM.Overrides<br/>LLVM Function Models"]
        MACAW_OVER["Grease.Macaw.Overrides<br/>Binary Function Models"]
    end
    
    subgraph "Runtime Resolution"
        RESOLVE["Grease.Macaw.ResolveCall<br/>Call Resolution"]
        SYSCALL["Grease.Syscall<br/>System Call Handling"]
        SKIP["Grease.Skip<br/>Function Skipping"]
    end
    
    BUILTIN --> LLVM_OVER
    BUILTIN --> MACAW_OVER
    SEXP --> LLVM_OVER
    SEXP --> MACAW_OVER
    YAML_OVER --> RESOLVE
    LLVM_OVER --> RESOLVE
    MACAW_OVER --> RESOLVE
    RESOLVE --> SYSCALL
    RESOLVE --> SKIP
```

Sources: [grease/grease.cabal:210-214](), [grease/grease.cabal:227-230](), [doc/builtins.md:1-268](), [doc/overrides.md:154-210]()

## Configuration Reference

GREASE accepts configuration through command-line options, YAML files, and JSON specifications.

### Command-Line Options Structure

| Option Category | Key Flags | Configuration Module |
|----------------|-----------|---------------------|
| Input/Output | `--symbol`, `--address`, `--output` | `Grease.Options` |
| Shape Specification | `--shapes`, `--simple-shapes` | `Grease.Shape.Parse` |
| Override Control | `--overrides`, `--overrides-yaml` | `Grease.Syntax.Overrides` |
| Solver Configuration | `--solver`, `--timeout` | `Grease.Solver` |
| I/O and Filesystem | `--fs-root`, `--sym-stdin` | Crucible SymIO |

Sources: [grease/grease.cabal:241]()

### Configuration File Formats

```mermaid
graph LR
    subgraph "Input Configurations"
        JSON_SHAPES["JSON Shape Files<br/>.json"]
        YAML_OVERRIDES["YAML Override Files<br/>.yaml"]
        SEXP_OVERRIDES["S-Expression Files<br/>*.{arch}.cbl"]
    end
    
    subgraph "File Naming Conventions"
        ARCH_NAMING["Architecture Extensions<br/>.armv7l.cbl, .llvm.cbl<br/>.ppc32.cbl, .ppc64.cbl<br/>.x64.cbl"]
    end
    
    subgraph "Processing Modules"
        SHAPE_PARSE["Grease.Shape.Parse<br/>JSON Processing"]
        OVERRIDE_YAML["YAML Override Loading"]
        SEXP_PARSE["Grease.*.Overrides.SExp<br/>S-Expression Parsing"]
    end
    
    JSON_SHAPES --> SHAPE_PARSE
    YAML_OVERRIDES --> OVERRIDE_YAML
    SEXP_OVERRIDES --> ARCH_NAMING
    ARCH_NAMING --> SEXP_PARSE
```

Sources: [doc/overrides.md:91-106](), [doc/overrides.md:154-210]()

### Built-in Override Categories

GREASE includes several categories of built-in function models:

| Category | Function Count | Examples | Module Location |
|----------|---------------|----------|-----------------|
| libc Functions | ~60 | `malloc`, `memcpy`, `printf` | `Grease.*.Overrides.Builtin` |
| LLVM Intrinsics | ~50 | `llvm.memset.*`, `llvm.sqrt.*` | LLVM-specific overrides |
| Mathematical Functions | ~40 | `sin`, `cos`, `sqrt`, `pow` | Built into libc overrides |
| I/O Operations | ~5 | `open`, `close`, `read`, `write` | SymIO integration |
| Binary-specific | ~3 | `__stack_chk_fail` | Binary analysis overrides |

Sources: [doc/builtins.md:14-268]()

## Diagnostic and Error Handling

GREASE provides comprehensive diagnostic information through a structured system.

### Diagnostic System Architecture

```mermaid
graph TB
    subgraph "Diagnostic Types"
        MAIN_DIAG["Grease.Main.Diagnostic<br/>Top-level Diagnostics"]
        REFINE_DIAG["Grease.Refine.Diagnostic<br/>Refinement Messages"]
        LOAD_DIAG["Grease.Macaw.Load.Diagnostic<br/>Binary Loading Issues"]
        OVERRIDE_DIAG["Grease.*.Overrides.Diagnostic<br/>Override Problems"]
    end
    
    subgraph "Error Categories"
        BUG["Grease.Bug<br/>Detected Issues"]
        UB["Grease.Bug.UndefinedBehavior<br/>UB Detection"]
        REQUIREMENT["Grease.Requirement<br/>Analysis Requirements"]
    end
    
    subgraph "Output Formatting"
        OUTPUT["Grease.Output<br/>Result Formatting"]
        PRETTY["Grease.Pretty<br/>Pretty Printing"]
        DIAGNOSTIC["Grease.Diagnostic<br/>Diagnostic Framework"]
    end
    
    MAIN_DIAG --> DIAGNOSTIC
    REFINE_DIAG --> DIAGNOSTIC
    LOAD_DIAG --> DIAGNOSTIC
    OVERRIDE_DIAG --> DIAGNOSTIC
    BUG --> OUTPUT
    UB --> BUG
    REQUIREMENT --> OUTPUT
    OUTPUT --> PRETTY
```

Sources: [grease/grease.cabal:189](), [grease/grease.cabal:193-195](), [grease/grease.cabal:201-203](), [grease/grease.cabal:242-244]()

## Testing and Validation Infrastructure

The reference implementation includes comprehensive testing capabilities.

### Test Organization

| Test Category | Location | Purpose |
|---------------|----------|---------|
| Unit Tests | `grease-cli/tests/` | Core functionality validation |
| Integration Tests | Docker-based CI | End-to-end analysis testing |
| Shape System Tests | `grease-cli/tests/Shape.hs` | Memory modeling validation |
| Override Tests | Test suite programs | Function model verification |

Sources: [grease-cli/grease-cli.cabal:212-244](), [.github/workflows/ci.yaml:105-108]()

### CI/CD Configuration

```mermaid
graph LR
    subgraph "Build Matrix"
        GHC_VERSIONS["GHC Versions<br/>9.6.7, 9.8.4, 9.10.2"]
        PLATFORMS["Platforms<br/>ubuntu-22.04"]
        CABAL_VERSION["Cabal 3.14.2.0"]
    end
    
    subgraph "Test Stages"
        BUILD["cabal build<br/>pkg:grease-cli"]
        TEST_CLI["cabal test<br/>pkg:grease-cli"]
        TEST_GHIDRA["Ghidra Plugin Tests<br/>./gradlew test"]
        HADDOCK["Documentation Build<br/>cabal haddock"]
    end
    
    subgraph "External Dependencies"
        SOLVERS["SMT Solvers<br/>snapshot-20241119"]
        GHIDRA["Ghidra Installation<br/>Plugin Testing"]
    end
    
    GHC_VERSIONS --> BUILD
    PLATFORMS --> BUILD
    CABAL_VERSION --> BUILD
    BUILD --> TEST_CLI
    TEST_CLI --> TEST_GHIDRA
    SOLVERS --> TEST_CLI
    GHIDRA --> TEST_GHIDRA
    TEST_GHIDRA --> HADDOCK
```

Sources: [.github/workflows/ci.yaml:18-155](), [Dockerfile:29-32]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [Dockerfile](Dockerfile)
- [cabal.project](cabal.project)
- [doc/dev/dev.md](doc/dev/dev.md)
- [doc/diagrams/grease-diagrams.cabal](doc/diagrams/grease-diagrams.cabal)
- [grease-aarch32/grease-aarch32.cabal](grease-aarch32/grease-aarch32.cabal)
- [grease-cli/grease-cli.cabal](grease-cli/grease-cli.cabal)
- [grease-ppc/grease-ppc.cabal](grease-ppc/grease-ppc.cabal)
- [grease-x86/grease-x86.cabal](grease-x86/grease-x86.cabal)
- [grease/grease.cabal](grease/grease.cabal)
- [grease/src/Grease/Shape/NoTag.hs](grease/src/Grease/Shape/NoTag.hs)

</details>



This document provides a detailed breakdown of GREASE's package organization, module hierarchy, and dependency structure. It covers how the codebase is organized into multiple Cabal packages and how they interact with each other and external dependencies.

For information about the development environment setup and build procedures, see [Development Environment Setup](#5.1). For details about the core architectural components, see [Core Components](#4.1).

## Package Overview

GREASE is organized as a multi-package Cabal project with a clear separation of concerns between core functionality, architecture-specific extensions, and user interfaces.

**GREASE Package Hierarchy**

```mermaid
graph TB
    subgraph "User Interface Packages"
        CLI["grease-cli<br/>Command Line Interface"]
        DIAGRAMS["grease-diagrams<br/>Documentation Diagrams"]
    end
    
    subgraph "Core Package"
        CORE["grease<br/>Core Library"]
    end
    
    subgraph "Architecture Packages"
        X86["grease-x86<br/>x86-64 Support"]
        ARM32["grease-aarch32<br/>AArch32 Support"]
        PPC["grease-ppc<br/>PowerPC Support"]
    end
    
    subgraph "Utility Packages"
        ELF["elf-edit-core-dump<br/>ELF Core Dump Support"]
    end
    
    CLI --> CORE
    CLI --> X86
    CLI --> ARM32
    CLI --> PPC
    
    X86 --> CORE
    ARM32 --> CORE
    PPC --> CORE
    
    DIAGRAMS -.-> CORE
    ELF -.-> CORE
```

Sources: [cabal.project:6-13](), [grease-cli/grease-cli.cabal:141-144](), [doc/dev/dev.md:147-158]()

| Package | Purpose | Entry Point | Key Dependencies |
|---------|---------|-------------|------------------|
| `grease` | Core symbolic execution engine | `Grease.Main` | crucible, macaw-base, what4 |
| `grease-cli` | Command-line interface | `Main.hs` | grease, all arch packages |
| `grease-x86` | x86-64 binary analysis | `Grease.Macaw.Arch.X86` | grease, macaw-x86 |
| `grease-aarch32` | AArch32 binary analysis | `Grease.Macaw.Arch.AArch32` | grease, macaw-aarch32 |
| `grease-ppc` | PowerPC binary analysis | `Grease.Macaw.Arch.PPC32/64` | grease, macaw-ppc |
| `grease-diagrams` | Documentation generation | `Main.hs` | diagrams libraries |
| `elf-edit-core-dump` | ELF core dump handling | - | elf-edit |

Sources: [grease/grease.cabal:1-10](), [grease-cli/grease-cli.cabal:1-10](), [grease-x86/grease-x86.cabal:9-13]()

## Core Package Structure

The `grease` package contains the fundamental symbolic execution engine and is organized into several major subsystems.

**Core Module Organization**

```mermaid
graph TB
    subgraph "Main Analysis Engine"
        MAIN["Grease.Main"]
        DIAG["Grease.Main.Diagnostic"]
        REFINE["Grease.Refine"]
        SETUP["Grease.Setup"]
    end
    
    subgraph "Shape System"
        SHAPE["Grease.Shape"]
        SHAPE_PTR["Grease.Shape.Pointer"]
        SHAPE_PARSE["Grease.Shape.Parse"]
        SHAPE_PRINT["Grease.Shape.Print"]
        SHAPE_SIMPLE["Grease.Shape.Simple"]
        SHAPE_SEL["Grease.Shape.Selector"]
        SHAPE_CONC["Grease.Shape.Concretize"]
        SHAPE_NOTAG["Grease.Shape.NoTag"]
    end
    
    subgraph "Binary Analysis"
        MACAW["Grease.Macaw"]
        MACAW_LOAD["Grease.Macaw.Load"]
        MACAW_DISC["Grease.Macaw.Discovery"]
        MACAW_MEM["Grease.Macaw.Memory"]
        MACAW_ARCH["Grease.Macaw.Arch"]
        MACAW_OVER["Grease.Macaw.Overrides"]
    end
    
    subgraph "LLVM Support"
        LLVM["Grease.LLVM"]
        LLVM_DEBUG["Grease.LLVM.DebugInfo"]
        LLVM_OVER["Grease.LLVM.Overrides"]
        LLVM_HOOK["Grease.LLVM.SetupHook"]
    end
    
    subgraph "Utilities"
        OPTIONS["Grease.Options"]
        OUTPUT["Grease.Output"]
        SOLVER["Grease.Solver"]
        PRETTY["Grease.Pretty"]
        VERSION["Grease.Version"]
    end
    
    MAIN --> REFINE
    MAIN --> SETUP
    MAIN --> MACAW
    MAIN --> LLVM
    
    REFINE --> SHAPE
    SETUP --> SHAPE
    
    SHAPE --> SHAPE_PTR
    SHAPE --> SHAPE_PARSE
    SHAPE --> SHAPE_PRINT
```

Sources: [grease/grease.cabal:188-268]()

### Major Subsystems

**Main Analysis Engine**
- `Grease.Main`: Primary entry point and analysis orchestration
- `Grease.Refine`: Iterative refinement loop implementation
- `Grease.Setup`: Symbolic state initialization

**Shape System** 
- `Grease.Shape`: Core memory layout modeling abstractions
- `Grease.Shape.Pointer`: Pointer shape definitions and operations
- `Grease.Shape.Parse`: JSON shape file parsing
- `Grease.Shape.Print`: Shape serialization and pretty-printing

**Binary Analysis Framework**
- `Grease.Macaw`: Macaw framework integration
- `Grease.Macaw.Load`: ELF binary loading and processing
- `Grease.Macaw.Discovery`: Code discovery and CFG generation
- `Grease.Macaw.Overrides`: Function override system for binaries

**LLVM Integration**
- `Grease.LLVM`: LLVM bitcode analysis support
- `Grease.LLVM.DebugInfo`: DWARF debug information extraction
- `Grease.LLVM.Overrides`: LLVM function override system

Sources: [grease/grease.cabal:188-268]()

## Architecture Packages

Each architecture-specific package extends the core GREASE functionality with support for a particular CPU architecture.

**Architecture Package Structure**

```mermaid
graph LR
    subgraph "grease-x86"
        X86_ARCH["Grease.Macaw.Arch.X86"]
        X86_REG["Grease.Macaw.Arch.X86.Reg"]
    end
    
    subgraph "grease-aarch32"
        ARM_ARCH["Grease.Macaw.Arch.AArch32"]
    end
    
    subgraph "grease-ppc"
        PPC32_ARCH["Grease.Macaw.Arch.PPC32"]
        PPC64_ARCH["Grease.Macaw.Arch.PPC64"]
    end
    
    X86_ARCH --> "macaw-x86-symbolic"
    ARM_ARCH --> "macaw-aarch32-symbolic"
    PPC32_ARCH --> "macaw-ppc-symbolic"
    PPC64_ARCH --> "macaw-ppc-symbolic"
```

Sources: [grease-x86/grease-x86.cabal:156-159](), [grease-aarch32/grease-aarch32.cabal:154-155](), [grease-ppc/grease-ppc.cabal:155-158]()

### Architecture-Specific Dependencies

| Architecture | Package | Key Macaw Dependencies | Stub Libraries |
|--------------|---------|------------------------|----------------|
| x86-64 | `grease-x86` | `macaw-x86`, `macaw-x86-symbolic` | `stubs-common-x86` |
| AArch32 | `grease-aarch32` | `macaw-aarch32`, `macaw-aarch32-symbolic` | `stubs-common-aarch32` |
| PowerPC | `grease-ppc` | `macaw-ppc`, `macaw-ppc-symbolic` | `stubs-common-ppc` |

Each architecture package provides:
- Architecture-specific register definitions
- Instruction semantics integration
- Architecture-specific function stubs
- Platform-specific binary loading support

Sources: [grease-x86/grease-x86.cabal:138-155](), [grease-aarch32/grease-aarch32.cabal:138-153](), [grease-ppc/grease-ppc.cabal:138-154]()

## Dependency Structure

GREASE has a complex dependency structure involving both Hackage packages and Git submodules for Galois-developed libraries.

**External Framework Dependencies**

```mermaid
graph TB
    subgraph "Symbolic Execution Stack"
        WHAT4["what4<br/>SMT Interface"]
        CRUCIBLE["crucible<br/>Symbolic Simulator"]
        CRUCIBLE_LLVM["crucible-llvm<br/>LLVM Support"]
        CRUCIBLE_SYMIO["crucible-symio<br/>Symbolic I/O"]
    end
    
    subgraph "Binary Analysis Stack"
        MACAW_BASE["macaw-base<br/>Core Framework"]
        MACAW_SYMBOLIC["macaw-symbolic<br/>Symbolic Integration"]
        MACAW_LOADER["macaw-loader<br/>Binary Loading"]
        ELF_EDIT["elf-edit<br/>ELF Processing"]
    end
    
    subgraph "Architecture Support"
        MACAW_X86["macaw-x86<br/>x86-64 Semantics"]
        MACAW_ARM["macaw-aarch32<br/>ARM32 Semantics"]
        MACAW_PPC["macaw-ppc<br/>PowerPC Semantics"]
    end
    
    CRUCIBLE --> WHAT4
    CRUCIBLE_LLVM --> CRUCIBLE
    CRUCIBLE_SYMIO --> CRUCIBLE
    
    MACAW_SYMBOLIC --> MACAW_BASE
    MACAW_SYMBOLIC --> CRUCIBLE
    MACAW_LOADER --> MACAW_BASE
    MACAW_LOADER --> ELF_EDIT
    
    MACAW_X86 --> MACAW_BASE
    MACAW_ARM --> MACAW_BASE
    MACAW_PPC --> MACAW_BASE
```

Sources: [grease/grease.cabal:165-187](), [cabal.project:15-66]()

### Hackage Dependencies

Core Haskell ecosystem packages used by GREASE:

| Category | Packages | Purpose |
|----------|----------|---------|
| JSON/YAML | `aeson`, `yaml` | Configuration and shape file parsing |
| Parsing | `megaparsec` | S-expression and configuration parsing |
| Containers | `containers`, `vector` | Data structures |
| Text Processing | `text`, `bytestring` | String manipulation |
| Pretty Printing | `prettyprinter` | Output formatting |
| Concurrency | `async` | Parallel analysis |
| Error Handling | `safe-exceptions`, `panic` | Exception management |

Sources: [grease/grease.cabal:140-163]()

### Git Submodule Dependencies

GREASE depends on several Galois-developed libraries maintained as Git submodules:

**Framework Submodules**
- `deps/crucible/`: Symbolic execution framework
- `deps/what4/`: SMT solver interface  
- `deps/macaw/`: Binary analysis framework
- `deps/llvm-pretty/`: LLVM IR parsing and pretty-printing

**Architecture Support Submodules**
- `deps/semmc/`: Semantic modeling for machine code
- `deps/dismantle/`: Instruction disassembly
- `deps/asl-translator/`: ARM ASL translation
- `deps/flexdis86/`: x86 disassembly

**Utility Submodules**
- `deps/elf-edit/`: ELF file manipulation
- `deps/dwarf/`: DWARF debug information
- `deps/stubs/`: Function stub libraries

Sources: [cabal.project:15-66]()

## Build System Organization

The build system is configured through several key files that coordinate the multi-package structure.

**Build Configuration Files**

```mermaid
graph TB
    PROJECT["cabal.project<br/>Main Project File"]
    
    subgraph "Package Definitions"
        GREASE_CAB["grease.cabal<br/>Core Library"]
        CLI_CAB["grease-cli.cabal<br/>CLI Package"]
        X86_CAB["grease-x86.cabal<br/>x86 Support"]
        ARM_CAB["grease-aarch32.cabal<br/>ARM32 Support"]
        PPC_CAB["grease-ppc.cabal<br/>PPC Support"]
        DIAG_CAB["grease-diagrams.cabal<br/>Documentation"]
    end
    
    subgraph "CI Configuration"
        CI_YAML[".github/workflows/ci.yaml<br/>GitHub Actions"]
        DOCKER["Dockerfile<br/>Container Build"]
    end
    
    PROJECT --> GREASE_CAB
    PROJECT --> CLI_CAB
    PROJECT --> X86_CAB
    PROJECT --> ARM_CAB
    PROJECT --> PPC_CAB
    PROJECT --> DIAG_CAB
    
    CI_YAML --> PROJECT
    DOCKER --> PROJECT
```

Sources: [cabal.project:6-13](), [.github/workflows/ci.yaml:91-93](), [Dockerfile:72-74]()

### Shared Build Configuration

All packages use a common `shared` stanza that defines:
- GHC language extensions (`GHC2021`)
- Comprehensive warning configuration
- Error handling for different GHC versions
- Consistent build flags across packages

The warning configuration is particularly extensive, treating many warnings as errors to maintain code quality.

Sources: [grease/grease.cabal:25-135]()

### Testing Infrastructure

The test suite is organized within the `grease-cli` package:
- Main test runner: [grease-cli/grease-cli.cabal:212-244]()
- Test modules in `grease-cli/tests/`
- Integration with CI through GitHub Actions
- Docker-based testing for reproducibility

Sources: [.github/workflows/ci.yaml:105-107](), [grease-cli/grease-cli.cabal:212-244]()

---

# Page: S-Expression Language

# S-Expression Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/builtins.md](doc/builtins.md)
- [doc/io.md](doc/io.md)
- [doc/overrides.md](doc/overrides.md)
- [doc/scripts/get-overrides.sh](doc/scripts/get-overrides.sh)
- [doc/sexp-progs.md](doc/sexp-progs.md)
- [doc/sexp.md](doc/sexp.md)
- [grease-cli/tests/llvm/extra/recv.llvm.cbl](grease-cli/tests/llvm/extra/recv.llvm.cbl)
- [grease-cli/tests/llvm/recv-fresh-bytes.llvm.cbl](grease-cli/tests/llvm/recv-fresh-bytes.llvm.cbl)
- [grease-cli/tests/ux/cfg-bad-sig.x64.cbl](grease-cli/tests/ux/cfg-bad-sig.x64.cbl)
- [grease-cli/tests/x86/extra/recv.x64.cbl](grease-cli/tests/x86/extra/recv.x64.cbl)
- [grease-cli/tests/x86/recv-fresh-bytes.x64.cbl](grease-cli/tests/x86/recv-fresh-bytes.x64.cbl)

</details>



This document provides a comprehensive reference for the S-expression language used in GREASE. The S-expression language is a Lisp-like syntax used for writing function overrides and test programs that integrate with GREASE's symbolic execution engine. For information about using overrides in practice, see [Function Overrides](#3.2). For examples of S-expression test programs, see [Test Case Examples](#6.4).

## Language Purpose and Architecture

GREASE extends the base [Crucible S-expression language](https://github.com/GaloisInc/crucible/tree/master/crucible-syntax) with architecture-specific and domain-specific features. The language serves two primary purposes within GREASE:

1. **Function Overrides**: User-defined models that replace or supplement function implementations during symbolic execution
2. **Test Programs**: Standalone programs written directly in S-expression syntax for testing GREASE capabilities

### Architecture-Specific Language Extensions

```mermaid
graph TB
    subgraph "Base Language"
        CRUCIBLE["crucible-syntax<br/>Base S-expression Language"]
    end
    
    subgraph "Binary Analysis Extensions"
        MACAW_SYM["macaw-symbolic-syntax<br/>Binary CFG Support"]
        AARCH32["macaw-aarch32-syntax<br/>AArch32 Registers & Ops"]
        PPC["macaw-ppc-syntax<br/>PowerPC Registers & Ops"]
        X86["macaw-x86-syntax<br/>x86_64 Registers & Ops"]
    end
    
    subgraph "LLVM Extensions"
        LLVM_SYN["crucible-llvm-syntax<br/>LLVM IR Support"]
    end
    
    subgraph "GREASE File Types"
        AARCH32_FILES["*.armv7l.cbl<br/>AArch32 Programs/Overrides"]
        PPC32_FILES["*.ppc32.cbl<br/>PPC32 Programs/Overrides"]
        PPC64_FILES["*.ppc64.cbl<br/>PPC64 Programs/Overrides"]
        X64_FILES["*.x64.cbl<br/>x86_64 Programs/Overrides"]
        LLVM_FILES["*.llvm.cbl<br/>LLVM Programs/Overrides"]
    end
    
    CRUCIBLE --> MACAW_SYM
    CRUCIBLE --> LLVM_SYN
    
    MACAW_SYM --> AARCH32
    MACAW_SYM --> PPC
    MACAW_SYM --> X86
    
    AARCH32 --> AARCH32_FILES
    PPC --> PPC32_FILES
    PPC --> PPC64_FILES
    X86 --> X64_FILES
    LLVM_SYN --> LLVM_FILES
```

Sources: [doc/sexp.md:9-23](), [doc/sexp-progs.md:13-17](), [doc/overrides.md:98-102]()

## File Naming Conventions and Structure

S-expression files in GREASE must follow strict naming conventions that determine which language extensions are available:

| File Extension | Architecture | Register Types | Use Cases |
|----------------|--------------|----------------|-----------|
| `*.armv7l.cbl` | AArch32 | `AArch32Regs` | ARM binary analysis |
| `*.ppc32.cbl` | PowerPC 32-bit | `PPC32Regs` | PowerPC binary analysis |
| `*.ppc64.cbl` | PowerPC 64-bit | `PPC64Regs` | PowerPC binary analysis |
| `*.x64.cbl` | x86_64 | `X86Regs` | x86 binary analysis |
| `*.llvm.cbl` | LLVM IR | LLVM types | LLVM bitcode analysis |

### Override File Structure

Each override file must define a **public function** with the same name as the file's base name. For example, `id_ptr.llvm.cbl` must define `@id_ptr`. Additional **auxiliary functions** can be defined but are private to the file.

```mermaid
graph TB
    subgraph "Override File: malloc_wrapper.llvm.cbl"
        PUBLIC["@malloc_wrapper<br/>(Public Function)<br/>Exposed as Override"]
        AUX1["@helper_function<br/>(Auxiliary Function)<br/>Private to File"]
        AUX2["@error_handler<br/>(Auxiliary Function)<br/>Private to File"]
    end
    
    subgraph "GREASE Override Resolution"
        LOOKUP["Function Lookup<br/>grease.exe --overrides"]
        DISPATCH["Override Dispatch<br/>Call Resolution"]
    end
    
    subgraph "Built-in Overrides"
        BUILTIN_MALLOC["@malloc<br/>Built-in Implementation"]
        OTHER_BUILTINS["@memcpy, @free, etc.<br/>Other Built-ins"]
    end
    
    PUBLIC --> LOOKUP
    LOOKUP --> DISPATCH
    DISPATCH --> PUBLIC
    
    PUBLIC -.-> BUILTIN_MALLOC
    AUX1 -.-> AUX2
    
    style PUBLIC fill:#e1f5fe
    style BUILTIN_MALLOC fill:#f3e5f5
```

Sources: [doc/overrides.md:107-112](), [doc/overrides.md:91-106]()

## S-Expression Specific Overrides

GREASE provides special overrides that are only available within S-expression files, extending the base language with symbolic execution capabilities.

### Universal S-Expression Overrides

The `@fresh-bytes` override is available in all S-expression contexts and creates symbolic byte vectors that are automatically concretized when bugs are found:

```lisp
(declare @fresh-bytes ((name (String Unicode)) (num (Bitvector w))) (Vector (Bitvector 8)))
```

### LLVM-Specific Overrides

For LLVM S-expression files, additional string and memory manipulation overrides are available:

```lisp
(declare @read-bytes ((x (Ptr 64))) (Vector (Bitvector 8)))
(declare @read-c-string ((x (Ptr 64))) (String Unicode))
(declare @write-bytes ((dest (Ptr 64)) (src (Vector (Bitvector 8)))) Unit)
(declare @write-c-string ((dst (Ptr 64)) (src (String Unicode))) Unit)
```

### Override Integration Workflow

```mermaid
flowchart TD
    SEXP_FILE["S-Expression Override File<br/>*.{arch}.cbl"]
    
    subgraph "Override Processing Pipeline"
        PARSE["S-Expression Parser<br/>crucible-syntax"]
        VALIDATE["Function Validation<br/>Public Function Check"]
        REGISTER["Override Registration<br/>Function Name → Implementation"]
    end
    
    subgraph "Runtime Resolution"
        CALL_SITE["Function Call Site<br/>Target Program"]
        PRECEDENCE["Precedence Resolution<br/>User > Built-in > Program"]
        EXECUTION["Override Execution<br/>Crucible Simulator"]
    end
    
    subgraph "Special Features"
        FRESH_BYTES["@fresh-bytes<br/>Symbolic Data Generation"]
        CONCRETIZE["Value Concretization<br/>Bug Report Output"]
        LLVM_HELPERS["LLVM String Helpers<br/>@read-c-string, etc."]
    end
    
    SEXP_FILE --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> REGISTER
    
    CALL_SITE --> PRECEDENCE
    PRECEDENCE --> EXECUTION
    REGISTER --> PRECEDENCE
    
    EXECUTION --> FRESH_BYTES
    FRESH_BYTES --> CONCRETIZE
    EXECUTION --> LLVM_HELPERS
    
    style FRESH_BYTES fill:#e1f5fe
    style PRECEDENCE fill:#f3e5f5
```

Sources: [doc/sexp.md:25-35](), [doc/sexp.md:107-117](), [doc/builtins.md:209-220]()

## Language Syntax and Examples

### Binary Analysis S-Expression Programs

Non-LLVM S-expression programs must use architecture-specific register struct types for their entrypoints:

```lisp
; Example AArch32 program that swaps R0 and R1
(defun @test ((regs0 AArch32Regs)) AArch32Regs
  (start start:
    (let init-r0 (get-reg r0 regs0))
    (let init-r1 (get-reg r1 regs0))
    (let regs1 (set-reg r0 init-r1 regs0))
    (let regs2 (set-reg r1 init-r0 regs1))
    (return regs2)))
```

### LLVM S-Expression Overrides

LLVM overrides work with standard LLVM pointer types and operations:

```lisp
; LLVM identity function override
(defun @id_ptr ((p (Ptr 64))) (Ptr 64)
  (start start:
    (return p)))
```

### Register Naming Conventions

| Architecture | General Purpose | Floating Point | Special |
|--------------|-----------------|----------------|---------|
| AArch32 | `r0`-`r10`, `fp`, `ip`, `sp`, `lr` | `v0`-`v31` | - |
| PowerPC | `r0`-`r31` | `f0`-`f31` | `ip`, `lnk`, `ctr`, `xer`, `cr` |
| x86_64 | `rax`, `rbx`, `rcx`, `rdx`, `rsp`, `rbp`, `rsi`, `rdi`, `r8`-`r15` | - | `rip` |

Sources: [doc/sexp-progs.md:28-38](), [doc/sexp-progs.md:44-63](), [doc/overrides.md:68-73]()

## Advanced Features and Integration

### Symbolic I/O with fresh-bytes

The `@fresh-bytes` override enables modeling of I/O operations by creating symbolic data that gets concretized in bug reports:

```lisp
; recv override using fresh-bytes (x86_64)
(defun @recv ((socket (Ptr 64)) (buffer (Ptr 64)) (length (Ptr 64)) (flags (Ptr 64))) (Ptr 64)
  (registers
    ($ctr (Bitvector 64))
    ($idx Nat)
    ($ptr (Ptr 64)))
  (start start:
    (let length-bv (pointer-to-bits length))
    (let bytes (funcall @fresh-bytes "recv" length-bv))
    ; ... implementation details
    (return length)))
```

### Forward Declarations and Override Composition

S-expression overrides can declare dependencies on other functions, enabling modular override design:

```lisp
; Forward declaration to built-in or other override
(declare @malloc ((size (Bitvector 64))) (Ptr 64))

; Wrapper override that calls the declared function
(defun @chatty_malloc ((size (Bitvector 64))) (Ptr 64)
  (start start:
    (println "Calling malloc!")
    (let ptr (funcall @malloc size))
    (return ptr)))
```

Sources: [doc/sexp.md:36-105](), [grease-cli/tests/x86/extra/recv.x64.cbl:1-36](), [doc/overrides.md:128-152]()

## Type System and Crucible Integration

### Crucible Type Mapping

S-expression types map to Crucible's type system according to specific rules:

| S-Expression Type | Crucible Type | Usage |
|-------------------|---------------|-------|
| `(Ptr N)` | `(Ptr N)` | N-bit pointers |
| `(Bitvector N)` | `(Bitvector N)` | N-bit integers |
| `(Vector T)` | `(Vector T)` | Arrays of type T |
| `(String Unicode)` | `(String Unicode)` | Unicode strings |
| `Unit` | `Unit` | Void/no return value |

### Architecture-Specific Register Types

Each architecture provides specialized register struct types that encapsulate the complete processor state:

- **AArch32Regs**: ARM 32-bit register state
- **PPC32Regs**, **PPC64Regs**: PowerPC register states  
- **X86Regs**: x86_64 register state

These types support `get-reg` and `set-reg` operations for register manipulation.

Sources: [doc/builtins.md:247-267](), [doc/sexp-progs.md:23-42]()

---

# Page: Built-in Overrides Reference

# Built-in Overrides Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/SUMMARY.md](doc/SUMMARY.md)
- [doc/builtins.md](doc/builtins.md)
- [doc/io.md](doc/io.md)
- [doc/overrides.md](doc/overrides.md)
- [doc/scripts/get-overrides.sh](doc/scripts/get-overrides.sh)
- [grease/src/Grease/LLVM/Overrides/Builtin.hs](grease/src/Grease/LLVM/Overrides/Builtin.hs)
- [grease/src/Grease/LLVM/Overrides/Defs.hs](grease/src/Grease/LLVM/Overrides/Defs.hs)
- [grease/src/Grease/LLVM/Overrides/SExp.hs](grease/src/Grease/LLVM/Overrides/SExp.hs)
- [grease/src/Grease/Macaw/Overrides/Builtin.hs](grease/src/Grease/Macaw/Overrides/Builtin.hs)
- [grease/src/Grease/Macaw/Overrides/Defs.hs](grease/src/Grease/Macaw/Overrides/Defs.hs)
- [grease/src/Grease/Macaw/Overrides/SExp.hs](grease/src/Grease/Macaw/Overrides/SExp.hs)
- [grease/src/Grease/Syntax/Overrides.hs](grease/src/Grease/Syntax/Overrides.hs)

</details>



This document provides a comprehensive reference for all built-in function overrides available in GREASE. Built-in overrides are function models that GREASE provides automatically without requiring user configuration, covering common library functions like libc routines, LLVM intrinsics, and platform-specific functions.

For information about user-defined overrides and override configuration, see [Function Overrides](#3.2). For details about the S-expression language used to write custom overrides, see [S-Expression Language](#6.2).

## Overview

GREASE provides built-in overrides organized into several categories based on the analysis context and target platform. These overrides are automatically enabled and take lower precedence than user-defined overrides, allowing users to customize behavior when needed.

### Override Categories

```mermaid
graph TB
    subgraph "Built-in Override Categories"
        LIBC["libc Overrides<br/>Memory, I/O, Math Functions"]
        LLVM["LLVM Intrinsics<br/>Compiler-generated Functions"]
        BINARY["Binary-specific<br/>Runtime Protection"]
        SEXP["S-expression<br/>Analysis Primitives"]
    end
    
    subgraph "Analysis Contexts"
        LLVM_PROG["LLVM Programs<br/>Bitcode Analysis"]
        BINARY_PROG["Binary Programs<br/>Machine Code Analysis"]
        SEXP_PROG["S-expression Programs<br/>Test Cases"]
    end
    
    LLVM_PROG --> LIBC
    LLVM_PROG --> LLVM
    LLVM_PROG --> SEXP
    
    BINARY_PROG --> LIBC
    BINARY_PROG --> BINARY
    
    SEXP_PROG --> SEXP
    
    style LIBC fill:#f9f9f9
    style LLVM fill:#f9f9f9
    style BINARY fill:#f9f9f9
    style SEXP fill:#f9f9f9
```

Sources: [doc/builtins.md:1-117](), [grease/src/Grease/LLVM/Overrides/Builtin.hs:23-46](), [grease/src/Grease/Macaw/Overrides/Builtin.hs:44-79]()

### Override Implementation Architecture

```mermaid
graph TB
    subgraph "LLVM Override Pipeline"
        LLVM_BUILTIN["libcOverrides<br/>basicLLVMOverrides"]
        LLVM_CUSTOM["customLLVMOverrides"]
        LLVM_INTRINSICS["LLVM.basic_llvm_overrides<br/>LLVM.poly1_llvm_overrides"]
    end
    
    subgraph "Macaw Override Pipeline"
        MACAW_BUILTIN["builtinStubsOverrides"]
        MACAW_CUSTOM["customStubsOverrides"]
        MACAW_CONVERSION["llvmToStubsOverride"]
    end
    
    subgraph "Core Override Sources"
        CRUCIBLE_LIBC["Libc.libc_overrides"]
        CRUCIBLE_LLVM["LLVM.basic_llvm_overrides"]
        SYMIO["SymIO file operations"]
        CUSTOM_IMPL["Custom implementations"]
    end
    
    CRUCIBLE_LIBC --> LLVM_BUILTIN
    CRUCIBLE_LLVM --> LLVM_INTRINSICS
    SYMIO --> LLVM_BUILTIN
    CUSTOM_IMPL --> LLVM_CUSTOM
    CUSTOM_IMPL --> MACAW_CUSTOM
    
    LLVM_BUILTIN --> MACAW_CONVERSION
    MACAW_CONVERSION --> MACAW_BUILTIN
    
    style LLVM_BUILTIN fill:#e1f5fe
    style MACAW_BUILTIN fill:#f3e5f5
    style CRUCIBLE_LIBC fill:#e8f5e8
```

Sources: [grease/src/Grease/LLVM/Overrides/Builtin.hs:47-75](), [grease/src/Grease/Macaw/Overrides/Builtin.hs:115-175](), [grease/src/Grease/Macaw/Overrides/Builtin.hs:58-79]()

## libc Function Overrides

The largest category of built-in overrides covers standard C library functions. These overrides are available for both LLVM and binary analysis contexts.

### Memory Management Functions

| Function | Signature | Description |
|----------|-----------|-------------|
| `malloc` | `i8* @malloc( size_t )` | Allocate fresh memory pointer |
| `calloc` | `i8* @calloc( size_t, size_t )` | Allocate zero-initialized memory |
| `realloc` | `i8* @realloc( i8*, size_t )` | Resize memory allocation |
| `free` | `void @free( i8* )` | Deallocate memory pointer |
| `posix_memalign` | `i32 @posix_memalign( i8**, size_t, size_t )` | Aligned memory allocation |

### Memory Operations

| Function | Signature | Description |
|----------|-----------|-------------|
| `memcpy` | `i8* @memcpy( i8*, i8*, size_t )` | Copy memory regions |
| `memmove` | `i8* @memmove( i8*, i8*, size_t )` | Copy overlapping memory |
| `memset` | `i8* @memset( i8*, i32, size_t )` | Fill memory with value |
| `__memcpy_chk` | `i8* @__memcpy_chk ( i8*, i8*, size_t, size_t )` | Bounds-checked memcpy |
| `__memset_chk` | `i8* @__memset_chk( i8*, i32, size_t, size_t )` | Bounds-checked memset |

### String Functions

| Function | Signature | Description |
|----------|-----------|-------------|
| `strlen` | `size_t @strlen( i8* )` | Calculate string length |

### I/O Functions

| Function | Signature | Description |
|----------|-----------|-------------|
| `printf` | `i32 @printf( i8*, ... )` | Formatted output printing |
| `__printf_chk` | `i32 @__printf_chk( i32, i8*, ... )` | Bounds-checked printf |
| `puts` | `i32 @puts( i8* )` | Print string with newline |
| `putchar` | `i32 @putchar( i32 )` | Print single character |
| `open` | `i32 @open( i8*, i32 )` | Open file descriptor |
| `close` | `i32 @close( i32 )` | Close file descriptor |
| `read` | `ssize_t @read( i32, i8*, size_t )` | Read from file descriptor |
| `write` | `ssize_t @write( i32, i8*, size_t )` | Write to file descriptor |

Sources: [doc/builtins.md:21-117](), [grease/src/Grease/LLVM/Overrides/Builtin.hs:61-74]()

### Math Functions

GREASE provides overrides for standard math library functions covering floating-point operations:

| Category | Functions |
|----------|-----------|
| **Rounding** | `ceil`, `ceilf`, `floor`, `floorf` |
| **Trigonometric** | `sin`, `sinf`, `cos`, `cosf`, `tan`, `tanf` |
| **Inverse Trig** | `asin`, `asinf`, `acos`, `acosf`, `atan`, `atanf` |
| **Hyperbolic** | `sinh`, `sinhf`, `cosh`, `coshf`, `tanh`, `tanhf` |
| **Inverse Hyperbolic** | `asinh`, `asinhf`, `acosh`, `acoshf`, `atanh`, `atanhf` |
| **Exponential** | `exp`, `expf`, `log`, `logf`, `pow`, `powf` |
| **Classification** | `isinf`, `__isinf`, `isnan`, `__isnan` |

Sources: [doc/builtins.md:36-98]()

## LLVM Intrinsic Overrides

LLVM intrinsics are compiler-generated functions that provide low-level operations. These overrides are only available when analyzing LLVM bitcode.

### Memory Intrinsics

```mermaid
graph LR
    subgraph "LLVM Memory Intrinsics"
        MEMCPY["llvm.memcpy.*"]
        MEMMOVE["llvm.memmove.*"]
        MEMSET["llvm.memset.*"]
        LIFETIME["llvm.lifetime.*"]
    end
    
    subgraph "Variant Types"
        PTR_VARIANTS["p0i8.p0i8.i32<br/>p0i8.p0i8.i64<br/>p0.p0.i32<br/>p0.p0.i64"]
        ALIGN_VARIANTS["With/without<br/>alignment parameter"]
    end
    
    MEMCPY --> PTR_VARIANTS
    MEMMOVE --> PTR_VARIANTS
    MEMSET --> PTR_VARIANTS
    
    PTR_VARIANTS --> ALIGN_VARIANTS
```

Sources: [doc/builtins.md:132-149]()

### Utility Intrinsics

| Function | Purpose |
|----------|---------|
| `llvm.assume` | Provide optimization hints |
| `llvm.trap` | Trigger program trap |
| `llvm.ubsantrap` | UBSan trap with code |
| `llvm.stacksave` | Save stack pointer |
| `llvm.stackrestore` | Restore stack pointer |
| `llvm.objectsize.*` | Query object size |
| `llvm.prefetch.*` | Memory prefetch hints |

### Math Intrinsics

LLVM provides intrinsic versions of math functions with precise semantics:

| Category | Intrinsics |
|----------|------------|
| **Basic** | `llvm.fabs.*`, `llvm.copysign.*` |
| **Rounding** | `llvm.ceil.*`, `llvm.floor.*` |
| **Roots** | `llvm.sqrt.*` |
| **Trigonometric** | `llvm.sin.*`, `llvm.cos.*` |
| **Exponential** | `llvm.exp.*`, `llvm.log.*`, `llvm.pow.*` |
| **FMA** | `llvm.fma.*`, `llvm.fmuladd.*` |

Sources: [doc/builtins.md:161-192]()

## Binary-Specific Overrides

These overrides handle functions that appear in compiled binaries but not in LLVM bitcode.

### Stack Protection

| Function | Purpose |
|----------|---------|
| `__stack_chk_fail` | Handle stack smashing detection |
| `__stack_chk_fail_local` | Local variant of stack check failure |

These functions are called when stack canary values are corrupted, indicating potential buffer overflow attacks.

Sources: [doc/builtins.md:201-203](), [grease/src/Grease/Macaw/Overrides/Defs.hs:370-398]()

### Custom Binary Overrides

GREASE provides custom implementations for functions that require special handling in the binary analysis context:

```mermaid
graph TB
    subgraph "Custom Binary Override Implementation"
        ASSERT_FAIL["buildAssertFailOverride<br/>__assert_fail"]
        ASSERT_RTN["buildAssertRtnOverride<br/>__assert_rtn"]
        PRINTF["buildPrintfOverride<br/>printf"]
        PRINTF_CHK["buildPrintfChkOverride<br/>__printf_chk"]
        PUTS["buildPutsOverride<br/>puts"]
    end
    
    subgraph "Memory Model Integration"
        LOAD_STRING["loadConcreteString"]
        MACAW_MEM["macaw-symbolic<br/>memory model"]
    end
    
    ASSERT_FAIL --> LOAD_STRING
    ASSERT_RTN --> LOAD_STRING
    PRINTF --> LOAD_STRING
    PRINTF_CHK --> LOAD_STRING
    PUTS --> LOAD_STRING
    
    LOAD_STRING --> MACAW_MEM
    
    style LOAD_STRING fill:#e1f5fe
    style MACAW_MEM fill:#f3e5f5
```

Sources: [grease/src/Grease/Macaw/Overrides/Defs.hs:48-60](), [grease/src/Grease/Macaw/Overrides/Defs.hs:68-151]()

## S-Expression Overrides

S-expression overrides provide analysis primitives for writing test cases and custom program models.

### Core Primitives

| Override | Signature | Purpose |
|----------|-----------|---------|
| `@fresh-bytes` | `((name String) (num Bitvector)) -> Vector Bitvector` | Generate symbolic byte array |

### LLVM S-Expression Overrides

For LLVM S-expression programs, additional memory access primitives are available:

| Override | Purpose |
|----------|---------|
| `@read-bytes` | Read byte vector from pointer |
| `@read-c-string` | Read null-terminated string |
| `@write-bytes` | Write byte vector to pointer |
| `@write-c-string` | Write string to pointer |

Sources: [doc/builtins.md:209-221](), [grease/src/Grease/Syntax/Overrides.hs:53-119]()

## Override Precedence and Resolution

GREASE resolves function calls using a precedence hierarchy:

1. **User-defined overrides** (highest precedence)
2. **Address-based YAML overrides**
3. **Built-in overrides**
4. **Program-defined functions** (lowest precedence)

### Type System Integration

Built-in overrides integrate with GREASE's type system using Crucible type representations:

| C Type | Crucible Type |
|--------|---------------|
| `double` | `(FP Double)` |
| `float` | `(FP Float)` |
| `i<N>` | `(Ptr <N>)` |
| `ptr` | `(Ptr <word-size>)` |
| `void` | `Unit` |

Word sizes vary by architecture: 32-bit for AArch32/PPC32, 64-bit for x86_64/LLVM/PPC64.

Sources: [doc/builtins.md:246-268](), [doc/overrides.md:121-127]()

## Implementation Details

### LLVM Override Integration

The LLVM override system integrates multiple sources through the `builtinLLVMOverrides` function:

```mermaid
graph TB
    subgraph "LLVM Override Assembly"
        BASIC["basicLLVMOverrides"]
        POLY["polymorphic1_llvm_override"]
        TEMPLATE["OverrideTemplate"]
    end
    
    subgraph "Source Components"
        LIBC_OV["libcOverrides"]
        LLVM_OV["basic_llvm_overrides"]
        SYMIO_OV["SymIO overrides"]
        CUSTOM_OV["customLLVMOverrides"]
    end
    
    LIBC_OV --> BASIC
    LLVM_OV --> BASIC
    SYMIO_OV --> BASIC
    CUSTOM_OV --> BASIC
    
    BASIC --> TEMPLATE
    POLY --> TEMPLATE
```

Sources: [grease/src/Grease/LLVM/Overrides/Builtin.hs:81-94]()

### Binary Override Conversion

Binary overrides convert LLVM overrides to work with the Macaw symbolic execution framework:

```mermaid
graph TB
    subgraph "Override Conversion Pipeline"
        LLVM_OV["LLVMOverride"]
        CONVERT["llvmToStubsOverride"]
        STUBS_OV["SomeFunctionOverride"]
    end
    
    subgraph "Type Conversion"
        BV_TO_PTR["bvToPointer"]
        CAST_ARGS["Cast.castLLVMArgs"]
        CAST_RET["Cast.castLLVMRet"]
    end
    
    LLVM_OV --> CONVERT
    CONVERT --> BV_TO_PTR
    BV_TO_PTR --> CAST_ARGS
    CAST_ARGS --> CAST_RET
    CAST_RET --> STUBS_OV
    
    style CONVERT fill:#e1f5fe
    style STUBS_OV fill:#f3e5f5
```

Sources: [grease/src/Grease/Macaw/Overrides/Builtin.hs:130-175]()

---

# Page: Test Case Examples

# Test Case Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [grease-cli/tests/llvm/T247-cex-print-wrong-order.llvm.cbl](grease-cli/tests/llvm/T247-cex-print-wrong-order.llvm.cbl)
- [grease-cli/tests/llvm/extra/T247-cex-print-wrong-order.txt](grease-cli/tests/llvm/extra/T247-cex-print-wrong-order.txt)
- [grease-cli/tests/refine/bug/T307_abs_addr/test.armv7l.elf](grease-cli/tests/refine/bug/T307_abs_addr/test.armv7l.elf)
- [grease-cli/tests/refine/bug/T307_abs_addr/test.c](grease-cli/tests/refine/bug/T307_abs_addr/test.c)
- [grease-cli/tests/refine/bug/T307_abs_addr/test.ppc32.elf](grease-cli/tests/refine/bug/T307_abs_addr/test.ppc32.elf)
- [grease-cli/tests/refine/bug/T307_abs_addr/test.x64.elf](grease-cli/tests/refine/bug/T307_abs_addr/test.x64.elf)
- [grease-cli/tests/x86/T247-cex-print-wrong-order.x64.cbl](grease-cli/tests/x86/T247-cex-print-wrong-order.x64.cbl)
- [grease-cli/tests/x86/T279-must-fail-false-pos.x64.cbl](grease-cli/tests/x86/T279-must-fail-false-pos.x64.cbl)
- [grease-cli/tests/x86/extra/T247-cex-print-wrong-order.txt](grease-cli/tests/x86/extra/T247-cex-print-wrong-order.txt)
- [grease-cli/tests/x86/extra/make-rax-point-to-deadbeef.txt](grease-cli/tests/x86/extra/make-rax-point-to-deadbeef.txt)
- [grease-cli/tests/x86/write-to-fixed-address-in-memory.x64.cbl](grease-cli/tests/x86/write-to-fixed-address-in-memory.x64.cbl)
- [grease-cli/tests/x86/write-to-fixed-address-in-rax.x64.cbl](grease-cli/tests/x86/write-to-fixed-address-in-rax.x64.cbl)

</details>



This page provides annotated examples of GREASE test cases that demonstrate various features, edge cases, and regression tests. These examples illustrate how to structure test cases, use test directives, and verify expected behaviors across different scenarios.

For general information about GREASE's testing infrastructure, see [Testing Infrastructure](#5.2). For details about the S-expression language used in many tests, see [S-Expression Language](#6.2).

## Test Case Structure and Organization

GREASE test cases are organized hierarchically by architecture and test type, using a standardized format with embedded directives that control test execution and validation.

### Test File Naming Conventions

Test files follow specific naming patterns that indicate their purpose and target architecture:

| Pattern | Purpose | Example |
|---------|---------|---------|
| `Txxx-description.arch.cbl` | Regression test for issue #xxx | `T279-must-fail-false-pos.x64.cbl` |
| `feature-description.arch.cbl` | Feature demonstration | `write-to-fixed-address-in-rax.x64.cbl` |
| `test.arch.elf` | Binary test inputs | `test.x64.elf` |

**Sources:** [grease-cli/tests/x86/T279-must-fail-false-pos.x64.cbl:1-18](), [grease-cli/tests/x86/T247-cex-print-wrong-order.x64.cbl:1-32](), [grease-cli/tests/refine/bug/T307_abs_addr/test.c:1-13]()

### Test Directive System

Test cases use embedded comment directives to control execution and validation:

```
;; flags {"--symbol", "test", "--arg-u64", "rax:0x0bad1deadeadbeef"}
;; go(prog)
;; must_fail()
;; check [[
;; expected output pattern
;; ]]
```

The primary directives include:

- **`flags`**: CLI arguments passed to GREASE
- **`go(prog)`**: Execute the test
- **`must_fail()`**: Assert that execution should fail
- **`check`**: Verify output contains specific patterns
- **`ok()`**: Assert that execution should succeed

**Sources:** [grease-cli/tests/x86/T279-must-fail-false-pos.x64.cbl:6-17](), [grease-cli/tests/x86/write-to-fixed-address-in-rax.x64.cbl:5-15]()

## Regression Test Examples

### Memory Access False Positive (T279)

This test demonstrates a regression fix for false positives in the must-fail heuristic when performing simple memory loads:

```mermaid
flowchart TD
    subgraph "T279 Test Flow"
        START["Function Entry"] --> PTR0["get-reg rdi regs"]
        PTR0 --> OFFSET["Add offset 4 bytes"]
        OFFSET --> PTR1["pointer-add ptr0 offset"]
        PTR1 --> READ["pointer-read 8-bit value"]
        READ --> RETURN["return regs"]
    end
    
    subgraph "Expected Behavior"
        READ --> SUCCESS["Should succeed"]
        SUCCESS --> NO_FALSE_POS["No false positive from must-fail heuristic"]
    end
```

The test verifies that simple pointer arithmetic and memory reads don't trigger incorrect must-fail detection:

```crucible
(defun @test ((regs X86Regs)) X86Regs
  (start start:
    (let ptr0 (get-reg rdi regs))
    (let offset (bv 64 4))
    (let ptr1 (pointer-add ptr0 offset))
    (let _ (pointer-read (Bitvector 8) le ptr1))
    (return regs)))
```

**Sources:** [grease-cli/tests/x86/T279-must-fail-false-pos.x64.cbl:3-18]()

### Counterexample Output Ordering (T247)

This test addresses incorrect ordering in counterexample output when using initial preconditions:

```mermaid
flowchart LR
    subgraph "Input Precondition"
        PRECOND["rdi: 00+00<br/>00: ##*ff 2a"]
    end
    
    subgraph "Memory Access"
        PTR["Get buffer pointer"] --> OFFSET["Add offset 0xff"]
        OFFSET --> READ["Read byte at offset"]
        READ --> COMPARE["Compare with 42"]
    end
    
    subgraph "Output Issue"
        COMPARE --> EXPECTED["Expected: ## 2a"]
        COMPARE --> ACTUAL["Actual: 2a ##"]
        ACTUAL --> BUG["Issue #247: Wrong order"]
    end
```

The test demonstrates the ordering issue with two execution modes:

1. **Without initial precondition**: Outputs `00 2a` (correct order)
2. **With initial precondition**: Outputs `2a 00` (incorrect reverse order)

**Sources:** [grease-cli/tests/x86/T247-cex-print-wrong-order.x64.cbl:1-32](), [grease-cli/tests/llvm/T247-cex-print-wrong-order.llvm.cbl:1-45](), [grease-cli/tests/x86/extra/T247-cex-print-wrong-order.txt:1-4]()

## Fixed Address Handling Tests

### Direct Register Address

This test verifies that GREASE correctly identifies unmappable addresses passed directly in registers:

```mermaid
flowchart TD
    subgraph "Fixed Address Test"
        INPUT["rax: 0x0bad1deadeadbeef"] --> WRITE["pointer-write to rax"]
        WRITE --> UNMAPPED["Unmapped address"]
        UNMAPPED --> FAIL["must_fail()"]
    end
    
    subgraph "Refinement Decision"
        UNMAPPED --> NO_REFINE["Don't attempt refinement"]
        NO_REFINE --> CORRECT_FAIL["Correctly fails analysis"]
    end
```

**Sources:** [grease-cli/tests/x86/write-to-fixed-address-in-rax.x64.cbl:1-15]()

### Indirect Memory Address

This test covers the case where a fixed unmappable address is loaded from memory:

```mermaid
flowchart TD
    subgraph "Indirect Address Test"
        PRECOND["Initial precondition<br/>rax points to deadbeef"] --> READ["Read target from rax"]
        READ --> TGT_PTR["Get target pointer"]
        TGT_PTR --> WRITE["Write to target"]
        WRITE --> FAIL["must_fail()"]
    end
```

**Sources:** [grease-cli/tests/x86/write-to-fixed-address-in-memory.x64.cbl:1-17](), [grease-cli/tests/x86/extra/make-rax-point-to-deadbeef.txt:1-3]()

## Multi-Architecture Test Suite (T307)

### Test Structure

The T307 test suite demonstrates GREASE's cross-architecture support with identical source code compiled for multiple targets:

```mermaid
graph TB
    subgraph "Source Code"
        SOURCE["test.c"]
    end
    
    subgraph "Architecture Binaries"
        X64["test.x64.elf"]
        ARM["test.armv7l.elf"]
        PPC["test.ppc32.elf"]
    end
    
    subgraph "Test Behavior"
        DEREF["deref(0xdeadbeef)"] --> ABS_ADDR["Absolute address"]
        ABS_ADDR --> SHOULD_FAIL["Should fail (TODO #307)"]
    end
    
    SOURCE --> X64
    SOURCE --> ARM
    SOURCE --> PPC
    
    X64 --> DEREF
    ARM --> DEREF
    PPC --> DEREF
```

### Source Code Pattern

The test uses a simple C function that dereferences a fixed absolute address:

```c
int __attribute__((noinline)) deref(int *p) { return *p; }
int test(void) { return deref((int *)(void *)0xdeadbeef); }
```

This pattern tests GREASE's handling of:
- Cross-architecture binary analysis
- Absolute address dereferencing
- Function call analysis
- Unmappable memory access detection

**Sources:** [grease-cli/tests/refine/bug/T307_abs_addr/test.c:1-13](), [grease-cli/tests/refine/bug/T307_abs_addr/test.x64.elf:1](), [grease-cli/tests/refine/bug/T307_abs_addr/test.armv7l.elf:1](), [grease-cli/tests/refine/bug/T307_abs_addr/test.ppc32.elf:1]()

## Initial Precondition Examples

### Memory Layout Specification

Initial preconditions define starting memory states using a structured format:

```
register: base+offset

address: byte_pattern
```

Example precondition file:
```
rdi: 00+00

00: ##*ff 2a
```

This specification:
- Sets `rdi` register to point to address `00` with no offset
- Initializes memory at address `00` with pattern `##*ff 2a`
- Uses `##` for uninitialized bytes and `*ff` for 255 uninitialized bytes

**Sources:** [grease-cli/tests/x86/extra/T247-cex-print-wrong-order.txt:1-4](), [grease-cli/tests/llvm/extra/T247-cex-print-wrong-order.txt:1-4]()

### Complex Address Patterns

More complex preconditions can specify multi-byte values and pointer relationships:

```
rax: 000000+0000000000000000

000000: 0b ad 1d ea de ad be ef
```

This creates:
- A pointer in `rax` to address `000000`
- 8 bytes of data representing the address `0xdeadbeef` in little-endian format

**Sources:** [grease-cli/tests/x86/extra/make-rax-point-to-deadbeef.txt:1-3]()

## Test Execution Patterns

### Success vs Failure Expectations

GREASE tests specify expected outcomes through directives:

| Directive | Purpose | When to Use |
|-----------|---------|-------------|
| `ok()` | Expect successful analysis | Valid memory access patterns |
| `must_fail()` | Expect analysis failure | Invalid/unmappable addresses |
| `check [[pattern]]` | Verify specific output | Counterexample validation |

### Architecture-Specific Considerations

Different architectures may require specific flags or exhibit different behaviors:

```mermaid
flowchart LR
    subgraph "Test Adaptation"
        COMMON["Common test logic"] --> X86["x86-64 specific"]
        COMMON --> LLVM["LLVM bitcode"]
        COMMON --> ARM["ARM32"]
        COMMON --> PPC["PowerPC"]
    end
    
    subgraph "Architecture Differences"
        X86 --> X86_REGS["X86Regs type"]
        LLVM --> LLVM_PTR["Ptr 64 type"]
        ARM --> ARM_CALLING["ARM calling convention"]
        PPC --> PPC_ENDIAN["Big-endian considerations"]
    end
```

**Sources:** [grease-cli/tests/x86/T247-cex-print-wrong-order.x64.cbl:8-32](), [grease-cli/tests/llvm/T247-cex-print-wrong-order.llvm.cbl:24-45]()