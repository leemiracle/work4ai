<!-- source: DeepWiki mcp.deepwiki.com · repo GaloisInc/grease · page 1 Overview · fetched 2026-11-16 -->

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

