<!-- source: DeepWiki mcp.deepwiki.com · repo GaloisInc/grease · page 2 Getting Started · fetched 2026-11-16 -->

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

