<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/rellic · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/diff_tests.yml](.github/workflows/diff_tests.yml)
- [README.md](README.md)
- [include/rellic/BC/Util.h](include/rellic/BC/Util.h)
- [lib/AST/StructGenerator.cpp](lib/AST/StructGenerator.cpp)
- [lib/BC/Util.cpp](lib/BC/Util.cpp)
- [lib/Decompiler.cpp](lib/Decompiler.cpp)
- [scripts/build.sh](scripts/build.sh)
- [tools/decomp/Decomp.cpp](tools/decomp/Decomp.cpp)
- [tools/repl/Repl.cpp](tools/repl/Repl.cpp)
- [tools/xref/Xref.cpp](tools/xref/Xref.cpp)

</details>



Rellic is a decompiler that transforms LLVM bitcode into readable C source code. It implements the pattern-independent structuring algorithm to produce goto-free C output from LLVM bitcode.

Sources: [README.md:1-3]()

## Goals and Design Philosophy

Rellic is designed to:

- **Produce high-quality decompiled code**: Through a multi-stage pipeline of AST refinement passes
- **Maintain semantic correctness**: Preserve the behavior of the original program
- **Provide goto-free output**: Use structured control flow constructs (if, while, for) instead of goto statements
- **Offer great interoperability**: Easy integration with other LLVM and Remill projects
- **Be easily hackable**: Provide a relatively small and maintainable codebase

Sources: [README.md:1-5]()

## Key Features

| Feature | Description |
|---------|-------------|
| **Pattern-Independent Structuring** | Recovers structured control flow without relying on pattern matching |
| **Z3-Based Simplification** | Uses symbolic reasoning to simplify complex conditions |
| **Debug Information Recovery** | Extracts types, names, and structures from DWARF debug info |
| **Interactive Tools** | Provides web interface (rellic-xref) and REPL for exploration |
| **Comprehensive Testing** | AnghaBench integration with 4000+ test cases |
| **Multiple Interfaces** | CLI, web UI, REPL, IDA plugin, and header generator |

Sources: [README.md:1-167](), [tools/xref/Xref.cpp:1-878](), [tools/repl/Repl.cpp:1-538]()

## High-Level Architecture

```mermaid
graph TB
    subgraph Input["Input Sources"]
        BIN["Binary Files"]
        BC["LLVM Bitcode<br>.bc files"]
        LL["LLVM IR<br>.ll files"]
    end
    
    subgraph Core["Core Decompilation Engine"]
        DECOMP["Decompiler.cpp<br>Main Orchestration"]
        
        subgraph IRProc["IR Processing"]
            BCUTIL["BC/Util.cpp<br>Preprocessing"]
            GENAST["GenerateAST<br>IR → AST"]
        end
        
        subgraph ASTBuild["AST Construction"]
            ASTBUILD["ASTBuilder"]
            STRUCTGEN["StructGenerator<br>DWARF Types"]
            DECCTX["DecompilationContext"]
        end
        
        subgraph ASTRef["AST Refinement"]
            Z3SIMP["Z3CondSimplify"]
            EXCOMB["ExprCombine"]
            LOOPREF["LoopRefine"]
            CONDREF["CondBasedRefine"]
        end
    end
    
    subgraph Tools["Frontend Tools"]
        CLI["rellic-decomp<br>CLI Tool"]
        WEB["rellic-xref<br>Web UI"]
        REPL["rellic-repl<br>Interactive"]
        HEADER["rellic-headergen<br>Headers"]
        IDA["IDA Plugin"]
    end
    
    subgraph Output["Output"]
        CSRC["C Source Code"]
        CHEADER["C Headers"]
        PROV["Provenance Maps<br>IR↔AST"]
    end
    
    subgraph BuildCI["Build & CI"]
        CMAKE["CMake"]
        VCPKG["VCPKG"]
        GHA["GitHub Actions"]
        TESTS["Test Suites"]
    end
    
    BIN --> BCUTIL
    BC --> BCUTIL
    LL --> BCUTIL
    
    BCUTIL --> DECOMP
    DECOMP --> GENAST
    GENAST --> ASTBUILD
    STRUCTGEN --> ASTBUILD
    ASTBUILD --> DECCTX
    DECCTX --> Z3SIMP
    Z3SIMP --> EXCOMB
    EXCOMB --> LOOPREF
    LOOPREF --> CONDREF
    
    DECOMP --> CLI
    DECOMP --> WEB
    DECOMP --> REPL
    DECOMP --> HEADER
    DECOMP --> IDA
    
    CLI --> CSRC
    WEB --> CSRC
    REPL --> CSRC
    HEADER --> CHEADER
    
    DECOMP --> PROV
    
    CMAKE --> VCPKG
    GHA --> CMAKE
    GHA --> TESTS
```

**Figure 1: Rellic System Architecture**

Sources: [lib/Decompiler.cpp:1-177](), [lib/BC/Util.cpp:1-448](), [tools/decomp/Decomp.cpp:1-138](), [tools/xref/Xref.cpp:1-878](), [.github/workflows/ci.yml:1-262]()

## Core Subsystems

### IR Processing

The IR Processing subsystem handles input bitcode and prepares it for decompilation:

- **Bitcode Loading**: Parses LLVM bitcode files (`.bc`) and LLVM IR text files (`.ll`)
- **Optional Transformations**: 
  - `RemovePHINodes`: Converts PHI nodes to stack allocations
  - `LowerSwitches`: Transforms switch statements to conditional branches
- **Required Transformations**:
  - `ConvertArrayArguments`: Wraps array arguments in structs for C compatibility
  - `RemoveInsertValues`: Converts insertvalue instructions to alloca/store/load sequences

Sources: [lib/BC/Util.cpp:83-140](), [lib/BC/Util.cpp:202-305](), [lib/Decompiler.cpp:66-75]()

### AST Construction

The AST Construction subsystem builds the initial Clang AST from LLVM IR:

- **GenerateAST**: Main component that converts LLVM IR to Clang AST
  - Performs control flow analysis using DominatorTree, RegionInfo, and LoopInfo
  - Models branch conditions symbolically with Z3
  - Recursively structures regions (switches, loops, conditionals)
- **StructGenerator**: Reconstructs C struct and union definitions from DWARF debug information
- **DecompilationContext**: Manages state and provenance mappings between LLVM IR and AST nodes

Sources: [lib/AST/GenerateAST.cpp](), [lib/AST/StructGenerator.cpp:1-635](), [lib/Decompiler.cpp:78-97]()

### AST Refinement

The AST Refinement subsystem applies iterative optimization passes to improve code quality:

| Pass | Purpose | Iterations |
|------|---------|-----------|
| `Z3CondSimplify` | Simplifies conditions using Z3 theorem prover | Fixpoint |
| `NestedCondProp` | Propagates conditions through nested structures | Fixpoint |
| `CondBasedRefine` | Refines control flow based on conditional logic | Fixpoint |
| `ReachBasedRefine` | Refines control flow based on reachability | Fixpoint |
| `LoopRefine` | Improves loop structure recovery | Fixpoint |
| `NestedScopeCombine` | Combines nested scopes where possible | Fixpoint |
| `MaterializeConds` | Materializes condition variables | Single |
| `ExprCombine` | Combines and simplifies expressions | Single |

The refinement process runs multiple passes to a fixpoint, ensuring maximum code quality.

Sources: [lib/Decompiler.cpp:101-155](), [lib/AST/Z3CondSimplify.cpp](), [lib/AST/CondBasedRefine.cpp](), [lib/AST/LoopRefine.cpp](), [lib/AST/ExprCombine.cpp]()

## User-Facing Tools

Rellic provides multiple interfaces to accommodate different workflows:

### Command-Line Tools

```mermaid
graph LR
    subgraph CLI["Command-Line Interface"]
        DECOMP["rellic-decomp"]
        HEADER["rellic-headergen"]
    end
    
    subgraph Interactive["Interactive Tools"]
        REPL["rellic-repl"]
        XREF["rellic-xref"]
    end
    
    subgraph Integration["IDE Integration"]
        IDA["ida-rellic.py"]
    end
    
    DECOMP -->|"--input file.bc<br>--output file.c"| OUT["C Source"]
    HEADER -->|"--input file.bc"| HDR["C Headers"]
    REPL -->|"load/apply/run"| INT["Interactive<br>Exploration"]
    XREF -->|"HTTP Server<br>Vue.js UI"| WEB["Web Interface"]
    IDA -->|"Ctrl+Y"| IDA_OUT["IDA Window"]
```

**Figure 2: Tool Ecosystem**

| Tool | Description | Use Case |
|------|-------------|----------|
| `rellic-decomp` | Batch decompilation CLI | Automated decompilation of bitcode files |
| `rellic-xref` | Web interface with cross-referencing | Interactive exploration with IR↔AST highlighting |
| `rellic-repl` | Interactive command-line shell | Step-by-step decompilation with diff support |
| `rellic-headergen` | Header file generator | Extract C/C++ header definitions from bitcode |
| `ida-rellic.py` | IDA Pro plugin | In-context decompilation within IDA Pro |

Sources: [tools/decomp/Decomp.cpp:26-137](), [tools/xref/Xref.cpp:69-878](), [tools/repl/Repl.cpp:59-538](), [scripts/ida-rellic.py]()

### rellic-decomp: Batch CLI Tool

The primary command-line interface for decompilation:

```bash
rellic-decomp --input input.bc --output output.c
```

Supports options:
- `--disable_z3`: Disable Z3-based AST transformations
- `--remove_phi_nodes`: Remove PHI nodes before decompilation
- `--lower_switch`: Lower switch instructions to branches

Sources: [tools/decomp/Decomp.cpp:26-137]()

### rellic-xref: Interactive Web Interface

A web-based tool that provides:
- **File Upload**: Upload `.bc` or `.ll` files for decompilation
- **AnghaBench Browser**: Browse and decompile test cases from AnghaBench
- **Pass Manager**: Selectively apply individual refinement passes
- **Split-Pane View**: View AST, LLVM Module, and pass list simultaneously
- **Cross-Reference Highlighting**: Click on AST nodes to highlight corresponding IR

Runs an HTTP server using `cpp-httplib` with a Vue.js frontend.

Sources: [tools/xref/Xref.cpp:69-878]()

### rellic-repl: Interactive Shell

An interactive REPL with commands:

| Command | Description |
|---------|-------------|
| `load <path>` | Load an LLVM module |
| `apply <pass>` | Apply a preprocessing pass |
| `decompile` | Perform initial AST generation |
| `run <passes>` | Apply a sequence of refinement passes |
| `fixpoint <passes>` | Run passes until fixpoint is reached |
| `print module/ast` | Display LLVM module or C AST |
| `diff on/off` | Enable/disable diff output |

Sources: [tools/repl/Repl.cpp:96-538]()

## Dependencies

Rellic relies on several key external dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| LLVM | 16 | Core IR infrastructure, bitcode parsing |
| Clang | 16 | AST construction, C code generation |
| Z3 | ≥4.8 | Symbolic reasoning for condition simplification |
| CMake | ≥3.21 | Build system |
| gflags | Latest | Command-line flag parsing |
| glog | Latest | Logging infrastructure |
| cpp-httplib | Latest | HTTP server for rellic-xref |
| doctest | Latest | Unit testing framework |

Most dependencies are provided via the [cxx-common](https://github.com/lifting-bits/cxx-common) repository, with pre-built binaries available for Ubuntu 22.04 on amd64 and arm64 architectures.

Sources: [README.md:184-196](), [scripts/build.sh:1-432](), [.github/workflows/ci.yml:30-32]()

## Build and CI Infrastructure

Rellic uses a sophisticated build and continuous integration system:

- **Build System**: CMake with preset configurations (debug/release/asan × x64/arm64)
- **Package Manager**: VCPKG for dependency management
- **CI Platform**: GitHub Actions with multi-platform builds
- **Artifacts**: DEB, RPM, and TGZ packages for Linux; TGZ for macOS
- **Docker Support**: Pre-built images on Docker Hub and GitHub Container Registry

The CI system runs:
1. Unit tests with `doctest`
2. Roundtrip tests (C → BC → C → compile → verify behavior)
3. Decompilation tests on individual bitcode files
4. AnghaBench 1K suite (4000 test cases across 4 architectures)

Sources: [.github/workflows/ci.yml:1-262](), [scripts/build.sh:1-432](), [CMakePresets.json]()

## Testing and Validation

Rellic includes a robust testing framework to ensure decompilation quality:

1. **Roundtrip Testing**: Tests the entire decompilation pipeline by:
   - Compiling original C code to LLVM bitcode
   - Decompiling bitcode to C with Rellic
   - Recompiling the decompiled C code
   - Comparing behavior of original and recompiled binaries

2. **Decompilation Testing**: Verifies that bitcode files can be successfully decompiled to C code.

3. **Unit Testing**: Tests individual components and passes.

Sources: [scripts/roundtrip.py](), [scripts/decompile.py](), [CMakeLists.txt:110-146]()

## Summary

Rellic provides a powerful, multi-stage decompilation framework for transforming LLVM bitcode into readable C code. Through a carefully designed pipeline of bitcode preprocessing, IR to AST translation, and AST refinement passes, it produces high-quality decompiled output that maintains the functionality of the original code. The system offers multiple interfaces to accommodate different use cases, from batch processing to interactive exploration.

For more detailed information about specific aspects of Rellic, see:
- [Core Decompilation Engine](#2.1) - Details on the decompilation process
- [AST Refinement Passes](#2.2) - Information about the different AST refinement techniques
- [User-Facing Tools](#2.3) - More about the tools provided by Rellic
- [Build System](#3) - How to build and use Rellic

---

