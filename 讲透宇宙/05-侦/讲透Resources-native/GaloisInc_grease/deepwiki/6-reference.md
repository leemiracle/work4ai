<!-- source: DeepWiki mcp.deepwiki.com · repo GaloisInc/grease · page 6 Reference · fetched 2026-11-16 -->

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

