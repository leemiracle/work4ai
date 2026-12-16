# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/diff_tests.yml](.github/workflows/diff_tests.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [scripts/build.sh](scripts/build.sh)
- [scripts/decompile.py](scripts/decompile.py)
- [scripts/docker-decomp-entrypoint.sh](scripts/docker-decomp-entrypoint.sh)
- [scripts/roundtrip.py](scripts/roundtrip.py)
- [tools/decomp/Decomp.cpp](tools/decomp/Decomp.cpp)
- [tools/repl/Repl.cpp](tools/repl/Repl.cpp)
- [tools/xref/Xref.cpp](tools/xref/Xref.cpp)

</details>



This page provides an overview of how to quickly install and begin using Rellic for decompiling LLVM bitcode to C source code. It covers the essential prerequisites, installation options, and a basic decompilation workflow to help you verify your installation and understand the fundamental usage patterns.

For detailed installation instructions, see [Installation](#2.1). For comprehensive usage examples and workflows, see [Basic Usage](#2.2).

## Prerequisites

Before installing Rellic, ensure your system meets the following requirements:

| Requirement | Minimum Version | Notes |
|-------------|----------------|-------|
| Operating System | Ubuntu 22.04 or macOS 13+ | Other Linux distributions may work with Ubuntu 22.04 binaries |
| LLVM/Clang | 16 | Must match the version Rellic is built against |
| CMake | 3.21+ | Only required for building from source |
| Python | 3.x | Required for testing and build scripts |
| Disk Space | ~2 GB | For dependencies and installation |

**Sources:** [README.md:179-196](), [CMakeLists.txt:9]()

## Installation Options Overview

Rellic can be installed through three primary methods, each suited for different use cases:

```mermaid
graph TB
    START["Choose Installation Method"]
    
    DOCKER["Docker Image"]
    PACKAGE["Pre-built Package"]
    SOURCE["Build from Source"]
    
    DOCKER_USE["Pull image from<br/>Docker Hub or GHCR"]
    PACKAGE_USE["Download DEB/RPM/TGZ<br/>from GitHub Releases"]
    SOURCE_USE["Clone repo and run<br/>scripts/build.sh"]
    
    QUICK["Quick Start<br/>No local install"]
    PROD["Production Deployment<br/>System integration"]
    DEV["Development<br/>Customization"]
    
    START --> DOCKER
    START --> PACKAGE
    START --> SOURCE
    
    DOCKER --> DOCKER_USE
    PACKAGE --> PACKAGE_USE
    SOURCE --> SOURCE_USE
    
    DOCKER_USE --> QUICK
    PACKAGE_USE --> PROD
    SOURCE_USE --> DEV
```

**Sources:** [README.md:197-295](), [.github/workflows/ci.yml:80-122](), [Dockerfile:1-50]()

### Docker (Fastest)

Docker provides the quickest way to start using Rellic without configuring dependencies:

```bash
# Pull the pre-built image
docker pull lifting-bits/rellic:llvm16-ubuntu22.04

# Run decompilation
docker run --rm -v $(pwd):/work -w /work \
  lifting-bits/rellic:llvm16-ubuntu22.04 \
  --input input.bc --output output.c
```

**Sources:** [README.md:270-295](), [Dockerfile:43-49](), [scripts/docker-decomp-entrypoint.sh:1-5]()

### Pre-built Packages (Recommended for Production)

Pre-built DEB, RPM, and TGZ packages are available from GitHub Releases for Ubuntu 22.04 and macOS:

```bash
# Ubuntu/Debian
sudo dpkg -i rellic_*.deb

# Verify installation
rellic-decomp --version
```

**Sources:** [README.md:235-242](), [.github/workflows/ci.yml:89-95]()

### Building from Source (Development)

For development or customization, build Rellic from source using the provided build script:

```bash
git clone --recurse-submodules https://github.com/lifting-bits/rellic.git
cd rellic
./scripts/build.sh --llvm-version 16
```

See [Installation](#2.1) for detailed instructions and [Building from Source](#5.1) for advanced build configurations.

**Sources:** [README.md:203-242](), [scripts/build.sh:1-431]()

## Basic Decompilation Workflow

The following diagram illustrates the fundamental workflow for decompiling LLVM bitcode to C source code:

```mermaid
graph LR
    subgraph "Input Preparation"
        SRC["C/C++ Source"]
        CLANG["clang -emit-llvm -c"]
        BC["LLVM Bitcode<br/>.bc or .ll file"]
    end
    
    subgraph "Decompilation"
        RELLIC["rellic-decomp"]
        OPTS["Options:<br/>--input<br/>--output<br/>--remove_phi_nodes<br/>--lower_switch"]
    end
    
    subgraph "Output"
        CSRC["C Source Code<br/>.c file"]
        VERIFY["Verify:<br/>clang compile<br/>compare behavior"]
    end
    
    SRC --> CLANG
    CLANG --> BC
    BC --> RELLIC
    OPTS -.-> RELLIC
    RELLIC --> CSRC
    CSRC --> VERIFY
```

**Sources:** [tools/decomp/Decomp.cpp:1-137](), [README.md:244-251]()

### First Decompilation Example

Here is a complete example demonstrating the basic usage pattern:

```bash
# Step 1: Create or obtain LLVM bitcode
# Example: Compile a C file to bitcode
clang-16 -emit-llvm -c example.c -o example.bc

# Step 2: Decompile to C source
rellic-decomp --input example.bc --output example_decompiled.c

# Step 3: Verify the output
# The decompiled code should compile successfully
clang-16 example_decompiled.c -o example_decompiled
```

**Example input (example.c):**
```c
int main() {
  int sum = 0;
  for(int i = 0; i < 10; i++) {
    sum += i;
  }
  return sum;
}
```

**Sources:** [README.md:246-251](), [tools/decomp/Decomp.cpp:83-111]()

## Command-Line Interface

The primary tool, `rellic-decomp`, accepts the following essential flags:

| Flag | Required | Description |
|------|----------|-------------|
| `--input` | Yes | Path to input LLVM bitcode file (.bc or .ll) |
| `--output` | Yes | Path to output C source file |
| `--disable_z3` | No | Disable Z3-based symbolic reasoning optimizations |
| `--remove_phi_nodes` | No | Convert PHI nodes to alloca/store/load sequences before decompilation |
| `--lower_switch` | No | Convert switch statements to if-else chains before decompilation |
| `--version` | No | Display version information and exit |

**Sources:** [tools/decomp/Decomp.cpp:26-34]()

### Command-Line Example with Options

```bash
# Basic decompilation
rellic-decomp --input program.bc --output program.c

# Decompilation with preprocessing
rellic-decomp \
  --input optimized.bc \
  --output optimized.c \
  --remove_phi_nodes \
  --lower_switch

# Check version
rellic-decomp --version
```

**Sources:** [tools/decomp/Decomp.cpp:102-131](), [README.md:246-251]()

## Tool Ecosystem

Rellic provides multiple tools for different workflows:

```mermaid
graph TB
    subgraph "Batch Processing"
        DECOMP["rellic-decomp<br/>CLI tool"]
        HEADER["rellic-headergen<br/>Header extraction"]
    end
    
    subgraph "Interactive Tools"
        XREF["rellic-xref<br/>Web interface"]
        REPL["rellic-repl<br/>Interactive shell"]
    end
    
    subgraph "Integration"
        IDA["ida-rellic.py<br/>IDA Pro plugin"]
    end
    
    BC["LLVM Bitcode"]
    
    BC --> DECOMP
    BC --> HEADER
    BC --> XREF
    BC --> REPL
    BC --> IDA
    
    DECOMP --> C_OUT["C source files"]
    HEADER --> H_OUT["C header files"]
    XREF --> WEB["Browser UI"]
    REPL --> TERM["Terminal session"]
    IDA --> IDA_UI["IDA interface"]
```

**Sources:** [tools/decomp/Decomp.cpp:1-137](), [tools/xref/Xref.cpp:1-878](), [tools/repl/Repl.cpp:1-538]()

### Tool Selection Guide

| Use Case | Recommended Tool | See Section |
|----------|-----------------|-------------|
| Automated batch decompilation | `rellic-decomp` | [rellic-decomp](#4.1) |
| Exploring decompilation with cross-references | `rellic-xref` | [rellic-xref](#4.2) |
| Experimenting with refinement passes | `rellic-repl` | [rellic-repl](#4.3) |
| Extracting type definitions | `rellic-headergen` | [rellic-headergen](#4.4) |
| Reverse engineering in IDA Pro | `ida-rellic.py` | [IDA Pro Plugin](#4.5) |

**Sources:** [README.md:163-167]()

## Verification and Testing

After installation, verify that Rellic is working correctly:

```bash
# Create a simple test file
cat > test.c << 'EOF'
#include <stdio.h>
int main() {
    printf("Hello, Rellic!\n");
    return 0;
}
EOF

# Compile to bitcode
clang-16 -emit-llvm -c test.c -o test.bc

# Decompile
rellic-decomp --input test.bc --output test_decompiled.c

# Verify the decompiled code compiles
clang-16 test_decompiled.c -o test_decompiled

# Run both versions
./test_decompiled
```

If the decompiled version compiles and produces the same output as the original, your installation is working correctly.

**Sources:** [README.md:315-320](), [scripts/roundtrip.py:67-98]()

## Testing Framework

Rellic includes comprehensive testing infrastructure to validate decompilation quality:

```mermaid
graph TB
    subgraph "Test Types"
        UNIT["Unit Tests<br/>doctest framework"]
        ROUND["Roundtrip Tests<br/>C→BC→C→compile"]
        DECOMP["Decompilation Tests<br/>BC→C translation"]
        ANGHA["AnghaBench 1K<br/>4000 test cases"]
    end
    
    CTEST["CMake CTest"]
    SCRIPTS["Python test scripts"]
    
    UNIT --> CTEST
    ROUND --> SCRIPTS
    DECOMP --> SCRIPTS
    ANGHA --> SCRIPTS
    
    SCRIPTS --> CTEST
    
    CTEST --> CI["GitHub Actions CI"]
```

**Sources:** [CMakeLists.txt:107-146](), [scripts/roundtrip.py:1-139](), [scripts/decompile.py:1-80]()

### Running Tests Locally

```bash
# Build with tests enabled
cd rellic-build

# Run all tests
ctest --output-on-failure

# Run specific test categories
ctest -R test_roundtrip_rebuild
ctest -R test_decompile
```

**Sources:** [CMakeLists.txt:124-145](), [README.md:311-326]()

## Next Steps

After completing the basic setup, explore the following topics based on your goals:

1. **Installation Details**: For troubleshooting or platform-specific instructions, see [Installation](#2.1)

2. **Usage Patterns**: For comprehensive examples and workflows, see [Basic Usage](#2.2)

3. **Tool Selection**: 
   - For batch processing: [rellic-decomp](#4.1)
   - For interactive exploration: [rellic-xref](#4.2) or [rellic-repl](#4.3)
   - For header generation: [rellic-headergen](#4.4)
   - For IDA integration: [IDA Pro Plugin](#4.5)

4. **Architecture Understanding**: To understand how Rellic works internally, see [Architecture](#3) and [Decompilation Pipeline](#3.1)

5. **Development**: For building from source with custom configurations, see [Building from Source](#5.1) and [CMake Presets](#5.2)

6. **Advanced Topics**: For deep dives into internal mechanisms, explore [Advanced Topics](#7)

**Sources:** [README.md:1-340]()

## Common Issues

### LLVM Version Mismatch

Rellic requires that the LLVM version used to create bitcode matches the LLVM version Rellic was built against (LLVM 16):

```bash
# Ensure you're using the correct clang version
clang-16 -emit-llvm -c input.c -o input.bc
rellic-decomp --input input.bc --output output.c
```

**Sources:** [README.md:193-195](), [tools/decomp/Decomp.cpp:22-24]()

### Docker Permissions

When using Docker, ensure the output directory is writable:

```bash
# Run with current user permissions
docker run --rm \
  -v $(pwd):/work -w /work \
  -u $(id -u):$(id -g) \
  lifting-bits/rellic:llvm16-ubuntu22.04 \
  --input input.bc --output output.c
```

**Sources:** [README.md:297-309]()

### Missing Dependencies

If building from source fails, ensure all dependencies are installed:

```bash
# Ubuntu 22.04
sudo apt update
sudo apt install git python3 wget cmake build-essential \
  ninja-build pixz xz-utils zlib1g-dev libomp-dev doctest-dev
```

**Sources:** [README.md:206-224](), [.github/workflows/ci.yml:50-55]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/diff_tests.yml](.github/workflows/diff_tests.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [scripts/build.sh](scripts/build.sh)
- [scripts/decompile.py](scripts/decompile.py)
- [scripts/docker-decomp-entrypoint.sh](scripts/docker-decomp-entrypoint.sh)
- [scripts/roundtrip.py](scripts/roundtrip.py)

</details>



This document explains how to install Rellic on your system. Rellic supports installation via pre-built packages, Docker images, or building from source. For information about configuring and customizing the build system, see [CMake Presets](#5.2). For details about the build scripts and CI pipeline, see [CI/CD Pipeline](#6.1).

## Installation Methods Overview

Rellic provides three primary installation methods, each suited for different use cases:

| Installation Method | Best For | Supported Platforms | LLVM Version |
|-------------------|----------|-------------------|--------------|
| **Pre-built Packages** | Production use, quick setup | Ubuntu 22.04, macOS 12 | LLVM 16 |
| **Docker Images** | Containerized environments, CI/CD | Linux (any distribution) | LLVM 16 |
| **Source Build** | Development, custom configurations | Ubuntu 22.04+, macOS 13+ | LLVM 16 |

**Diagram: Installation Method Decision Flow**

```mermaid
graph TD
    START["Need to install Rellic"]
    
    Q1{"Using<br/>containers?"}
    Q2{"Need custom<br/>build?"}
    Q3{"Ubuntu 22.04<br/>or macOS 12?"}
    
    DOCKER["Use Docker Image<br/>docker.pkg.github.com/lifting-bits/rellic"]
    PACKAGES["Use Pre-built Packages<br/>.deb/.rpm/.tar.gz"]
    SOURCE["Build from Source<br/>scripts/build.sh"]
    
    START --> Q1
    Q1 -->|"Yes"| DOCKER
    Q1 -->|"No"| Q2
    Q2 -->|"Yes"| SOURCE
    Q2 -->|"No"| Q3
    Q3 -->|"Yes"| PACKAGES
    Q3 -->|"No"| SOURCE
```

Sources: [README.md:197-296]()

## System Requirements

### Minimum Requirements

| Component | Version | Notes |
|-----------|---------|-------|
| Operating System | Ubuntu 22.04 or macOS 13+ | Other Linux distributions may work with Ubuntu 22.04 packages |
| CMake | 3.21+ | Required for source builds |
| Python | 3.x | Required for build scripts |
| Disk Space | ~5 GB | For dependencies and build artifacts |
| Memory | 8 GB RAM | Recommended for compilation |

### Core Dependencies

Rellic depends on several external libraries that must be available during installation:

| Dependency | Version | Purpose |
|-----------|---------|---------|
| LLVM | 16 | Core IR manipulation |
| Clang | 16 | AST generation and manipulation |
| Z3 | ≥4.8 | Symbolic constraint solving |
| gflags | Latest | Command-line flag parsing |
| glog | Latest | Logging infrastructure |
| doctest | Latest | Unit testing framework |

Sources: [README.md:184-196](), [CMakeLists.txt:49-56]()

## Method 1: Pre-built Packages

Pre-built packages are generated by the CI system and published to GitHub Releases. These packages include all necessary dependencies except for system libraries.

**Diagram: Package Distribution Pipeline**

```mermaid
graph LR
    subgraph "CI Build System"
        WORKFLOW["ci.yml workflow"]
        BUILD_LINUX["build_linux job<br/>Ubuntu 22.04"]
        BUILD_MAC["build_mac job<br/>macOS 12"]
    end
    
    subgraph "Build Outputs"
        DEB["rellic-*.deb<br/>Debian package"]
        RPM["rellic-*.rpm<br/>RedHat package"]
        TGZ["rellic-*.tar.gz<br/>Portable archive"]
    end
    
    subgraph "Distribution"
        RELEASE["GitHub Releases<br/>release_packages job"]
        ARTIFACTS["GitHub Artifacts"]
    end
    
    WORKFLOW --> BUILD_LINUX
    WORKFLOW --> BUILD_MAC
    
    BUILD_LINUX --> DEB
    BUILD_LINUX --> RPM
    BUILD_LINUX --> TGZ
    BUILD_MAC --> TGZ
    
    DEB --> ARTIFACTS
    RPM --> ARTIFACTS
    TGZ --> ARTIFACTS
    
    ARTIFACTS --> RELEASE
```

Sources: [.github/workflows/ci.yml:24-123](), [.github/workflows/ci.yml:173-243]()

### Installing DEB Package (Ubuntu/Debian)

Download the appropriate package from GitHub Releases and install:

```bash
# Download the latest release package
wget https://github.com/lifting-bits/rellic/releases/download/vX.Y.Z/rellic_ubuntu-22.04_packages.zip
unzip rellic_ubuntu-22.04_packages.zip

# Install the DEB package
sudo dpkg -i ubuntu-22.04_llvm16_deb_package/rellic-*.deb

# Verify installation
rellic-decomp --version
```

The CI system validates DEB package installation at [.github/workflows/ci.yml:89-95]().

### Installing RPM Package (RedHat/Fedora)

```bash
# Download and extract
wget https://github.com/lifting-bits/rellic/releases/download/vX.Y.Z/rellic_ubuntu-22.04_packages.zip
unzip rellic_ubuntu-22.04_packages.zip

# Install the RPM package
sudo rpm -i ubuntu-22.04_llvm16_rpm_package/rellic-*.rpm
```

### Installing TGZ Archive (Portable)

For systems where package managers are not available or for macOS:

```bash
# Download the archive
wget https://github.com/lifting-bits/rellic/releases/download/vX.Y.Z/rellic_macos-12_packages.zip
unzip rellic_macos-12_packages.zip

# Extract to desired location
cd macos-12_llvm16_tgz_package
tar -xzf rellic-*.tar.gz -C /usr/local
```

Sources: [.github/workflows/ci.yml:106-122](), [.github/workflows/ci.yml:159-170](), [README.md:238-242]()

## Method 2: Docker Images

Docker images provide a complete, self-contained environment with all dependencies pre-installed. Images are available on Docker Hub and GitHub Container Registry.

**Diagram: Docker Image Architecture**

```mermaid
graph TB
    subgraph "Base Images"
        UBUNTU["ubuntu:22.04<br/>BUILD_BASE"]
        BUILDER["ghcr.io/lifting-bits/cxx-common/<br/>vcpkg-builder-ubuntu-v2:22.04"]
    end
    
    subgraph "Multi-Stage Build"
        STAGE_BASE["Stage: base<br/>Runtime dependencies"]
        STAGE_DEPS["Stage: deps<br/>Build tools + BUILDER"]
        STAGE_BUILD["Stage: build<br/>scripts/build.sh execution"]
        STAGE_INSTALL["Stage: install<br/>Final image"]
    end
    
    subgraph "Build Process"
        SOURCES["COPY ./ ./"]
        BUILD_SH["./scripts/build.sh<br/>--llvm-version 16<br/>--prefix /opt/trailofbits"]
        BINARIES["/opt/trailofbits/bin/rellic-decomp"]
    end
    
    subgraph "Entry Point"
        ENTRYPOINT["docker-decomp-entrypoint.sh"]
    end
    
    UBUNTU --> STAGE_BASE
    BUILDER --> STAGE_DEPS
    STAGE_BASE --> STAGE_DEPS
    STAGE_DEPS --> STAGE_BUILD
    
    SOURCES --> STAGE_BUILD
    BUILD_SH --> STAGE_BUILD
    STAGE_BUILD --> BINARIES
    
    BINARIES --> STAGE_INSTALL
    STAGE_BASE --> STAGE_INSTALL
    ENTRYPOINT --> STAGE_INSTALL
```

Sources: [Dockerfile:1-50](), [scripts/docker-decomp-entrypoint.sh:1-6]()

### Pulling Pre-built Images

```bash
# Pull from Docker Hub
docker pull lifting-bits/rellic:llvm16-ubuntu22.04

# Or pull from GitHub Container Registry
docker pull ghcr.io/lifting-bits/rellic/rellic-llvm16-ubuntu22.04-amd64:latest
```

### Building Docker Image Locally

The Dockerfile accepts build arguments to customize the image:

```bash
# Build with default settings (Ubuntu 22.04, LLVM 16)
docker build . \
  -t rellic:llvm16-ubuntu22.04 \
  -f Dockerfile \
  --build-arg UBUNTU_VERSION=22.04 \
  --build-arg LLVM_VERSION=16 \
  --build-arg ARCH=amd64
```

The CI system builds Docker images at [.github/workflows/ci.yml:245-261]().

### Using Docker Image

The Docker image's entrypoint is configured to execute `rellic-decomp`:

```bash
# Prepare test input
clang-16 -emit-llvm -c ./tests/tools/decomp/issue_4.c -o ./issue_4.bc

# Run decompilation
docker run --rm -t -i \
  -v $(pwd):/test \
  -w /test \
  -u $(id -u):$(id -g) \
  rellic:llvm16-ubuntu22.04 \
  --input ./issue_4.bc \
  --output /dev/stdout
```

The `-v` flag mounts the current directory, `-w` sets the working directory, and `-u` ensures correct file permissions. The image executes [scripts/docker-decomp-entrypoint.sh:5]() which invokes `/opt/trailofbits/bin/rellic-decomp`.

Sources: [README.md:270-295](), [Dockerfile:42-50]()

## Method 3: Building from Source

Building from source provides the most flexibility and is required for development work or custom configurations.

### Linux (Ubuntu 22.04+)

**Diagram: Source Build Process Flow**

```mermaid
graph TB
    subgraph "Prerequisites"
        PKGS["apt install git python3 wget cmake<br/>build-essential ninja-build"]
        CLONE["git clone --recurse-submodules<br/>github.com/lifting-bits/rellic"]
    end
    
    subgraph "scripts/build.sh Execution"
        DETECT["GetOSVersion()<br/>GetArchVersion()"]
        DOWNLOAD["DownloadLibraries()<br/>cxx-common release"]
        VCPKG["vcpkg_ubuntu-22.04_llvm-16_amd64"]
    end
    
    subgraph "CMake Configuration"
        CONFIG["Configure()<br/>cmake -G Ninja"]
        TOOLCHAIN["CMAKE_TOOLCHAIN_FILE<br/>vcpkg.cmake"]
        TRIPLET["VCPKG_TARGET_TRIPLET<br/>x64-linux-rel"]
    end
    
    subgraph "Build & Package"
        BUILD["Build()<br/>cmake --build"]
        PACKAGE["Package()<br/>cpack"]
        OUTPUT["rellic-build/*.deb<br/>rellic-build/*.rpm<br/>rellic-build/*.tar.gz"]
    end
    
    PKGS --> CLONE
    CLONE --> DETECT
    DETECT --> DOWNLOAD
    DOWNLOAD --> VCPKG
    VCPKG --> CONFIG
    CONFIG --> TOOLCHAIN
    CONFIG --> TRIPLET
    TOOLCHAIN --> BUILD
    TRIPLET --> BUILD
    BUILD --> PACKAGE
    PACKAGE --> OUTPUT
```

Sources: [scripts/build.sh:79-317](), [README.md:203-242]()

#### Step 1: Install System Dependencies

```bash
sudo apt update
sudo apt upgrade

sudo apt install \
     git \
     python3 \
     wget \
     unzip \
     pixz \
     xz-utils \
     cmake \
     curl \
     build-essential \
     lsb-release \
     zlib1g-dev \
     libomp-dev \
     doctest-dev
```

For Ubuntu distributions without CMake 3.21+, install from Kitware's repository: <https://apt.kitware.com/>.

Sources: [README.md:207-225]()

#### Step 2: Clone Repository

```bash
git clone --recurse-submodules https://github.com/lifting-bits/rellic.git
cd rellic
```

The `--recurse-submodules` flag ensures all Git submodules are initialized.

Sources: [README.md:229-233]()

#### Step 3: Run Build Script

The `scripts/build.sh` script automates dependency download, configuration, building, and packaging:

```bash
./scripts/build.sh --llvm-version 16
```

**Build Script Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--llvm-version <ver>` | LLVM version to use (16 supported) | 16 |
| `--prefix <path>` | Installation prefix | `/usr/local` |
| `--build-dir <path>` | Build directory | `rellic-build` |
| `--download-dir <path>` | Dependency download directory | `../lifting-bits-downloads` |
| `--debug` | Enable debug build | Release build |
| `--install` | Install only, skip packaging | Package enabled |
| `--extra-cmake-args <args>` | Additional CMake arguments | None |

The script performs these operations defined in [scripts/build.sh:215-299]():

1. **GetOSVersion()** [scripts/build.sh:116-146]() - Detects Ubuntu version
2. **GetArchVersion()** [scripts/build.sh:54-77]() - Detects CPU architecture (amd64/arm64)
3. **DownloadLibraries()** [scripts/build.sh:150-213]() - Downloads pre-built dependencies from cxx-common
4. **Configure()** [scripts/build.sh:216-233]() - Runs CMake with vcpkg toolchain
5. **Build()** [scripts/build.sh:236-250]() - Compiles with Ninja
6. **Package()** [scripts/build.sh:267-299]() - Creates DEB, RPM, and TGZ packages

#### Step 4: Install Package

```bash
# Install the generated DEB package
sudo dpkg -i rellic-build/*.deb

# Or install directly without packaging
./scripts/build.sh --llvm-version 16 --install
```

Sources: [README.md:236-242](), [scripts/build.sh:252-264]()

#### Step 5: Verify Installation

```bash
# Test with sample bitcode
clang-16 -emit-llvm -c ./tests/tools/decomp/issue_4.c -o ./issue_4.bc
rellic-decomp --input ./issue_4.bc --output /dev/stdout
```

The CI system validates installation at [.github/workflows/ci.yml:63-68]().

Sources: [README.md:244-251]()

### macOS (macOS 13+)

macOS builds require manual CMake configuration due to platform-specific requirements.

#### Step 1: Install Dependencies

```bash
# Install Homebrew if not present
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Ninja build system
brew install ninja
```

Sources: [.github/workflows/ci.yml:145-146]()

#### Step 2: Download cxx-common Release

Download the latest cxx-common release for macOS from:
```
https://github.com/lifting-bits/cxx-common/releases
```

Look for packages matching the pattern: `vcpkg_macos-13_llvm-16_xcode-15.0_arm64.tar.xz`

The build script determines the appropriate package name at [scripts/build.sh:163-201]().

#### Step 3: Configure and Build

```bash
# Set vcpkg path
export VCPKG_ROOT="/path/to/vcpkg_macos-13_llvm-16_xcode-15.0_arm64"

# Configure
cmake \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo \
  -DCMAKE_TOOLCHAIN_FILE=${VCPKG_ROOT}/scripts/buildsystems/vcpkg.cmake \
  -DVCPKG_TARGET_TRIPLET=x64-osx-rel \
  -DRELLIC_ENABLE_TESTING=OFF \
  -DCMAKE_C_COMPILER=$(which clang) \
  -DCMAKE_CXX_COMPILER=$(which clang++) \
  -S . \
  -B build

# Build
cmake --build build -j8
```

The CI macOS build process is defined at [.github/workflows/ci.yml:124-170]().

Sources: [README.md:253-268](), [scripts/build.sh:153-172]()

## Dependency Management

Rellic uses vcpkg for dependency management, with pre-built packages provided by the cxx-common project.

**Diagram: Dependency Resolution Chain**

```mermaid
graph LR
    subgraph "Dependency Sources"
        CXX_COMMON["cxx-common releases<br/>github.com/lifting-bits/cxx-common"]
        VCPKG_PKG["vcpkg_OS_llvm-VER_ARCH.tar.xz"]
    end
    
    subgraph "vcpkg Installation"
        VCPKG_ROOT["vcpkg root directory"]
        TOOLCHAIN["scripts/buildsystems/vcpkg.cmake"]
        INSTALLED["installed/TRIPLET/"]
    end
    
    subgraph "CMake Integration"
        CMAKE_CONFIG["CMAKE_TOOLCHAIN_FILE"]
        TRIPLET_VAR["VCPKG_TARGET_TRIPLET"]
        FIND_PKG["find_package() calls"]
    end
    
    subgraph "Rellic Dependencies"
        LLVM["LLVM 16<br/>llvm-config"]
        CLANG["Clang 16<br/>libclang"]
        Z3["Z3 ≥4.8<br/>libz3"]
        GFLAGS["gflags"]
        GLOG["glog"]
    end
    
    CXX_COMMON --> VCPKG_PKG
    VCPKG_PKG --> VCPKG_ROOT
    VCPKG_ROOT --> TOOLCHAIN
    VCPKG_ROOT --> INSTALLED
    
    TOOLCHAIN --> CMAKE_CONFIG
    INSTALLED --> TRIPLET_VAR
    CMAKE_CONFIG --> FIND_PKG
    TRIPLET_VAR --> FIND_PKG
    
    FIND_PKG --> LLVM
    FIND_PKG --> CLANG
    FIND_PKG --> Z3
    FIND_PKG --> GFLAGS
    FIND_PKG --> GLOG
```

Sources: [scripts/build.sh:79-113](), [scripts/build.sh:188-201](), [CMakeLists.txt:49-56]()

### vcpkg Triplets

vcpkg uses "triplets" to specify target platform and build configuration:

| Triplet | Platform | Configuration | Use Case |
|---------|----------|---------------|----------|
| `x64-linux-rel` | Linux x86_64 | Release | Production builds |
| `arm64-linux-rel` | Linux ARM64 | Release | ARM production builds |
| `x64-osx-rel` | macOS x86_64 | Release | Intel Mac builds |
| `arm64-osx-rel` | macOS ARM64 | Release | Apple Silicon builds |

The triplet is set at [scripts/build.sh:188-201]() based on detected OS and architecture.

### Pre-built Dependency Structure

The downloaded cxx-common package contains:

```
vcpkg_ubuntu-22.04_llvm-16_amd64/
├── scripts/
│   └── buildsystems/
│       └── vcpkg.cmake              # CMake toolchain file
├── installed/
│   └── x64-linux-rel/
│       ├── include/                 # Header files
│       ├── lib/                     # Libraries
│       └── tools/
│           └── llvm/                # LLVM binaries
└── vcpkg                            # vcpkg executable
```

The build script downloads and extracts this at [scripts/build.sh:79-113]().

Sources: [scripts/build.sh:79-113](), [.github/workflows/ci.yml:56-61]()

## Post-Installation Verification

After installation, verify that Rellic is correctly installed and functional:

### Check Installed Tools

```bash
# Verify rellic-decomp is available
which rellic-decomp
rellic-decomp --version

# Verify other tools (if installed)
which rellic-xref
which rellic-repl
which rellic-headergen
```

### Run Test Decompilation

```bash
# Create a test C file
cat > test.c << 'EOF'
int main() {
  int x = 0;
  for(int i = 0; i < 10; i++) {
    x += i;
  }
  return x;
}
EOF

# Compile to bitcode
clang-16 -emit-llvm -c test.c -o test.bc

# Decompile
rellic-decomp --input test.bc --output test_out.c

# Verify output exists and contains C code
cat test_out.c
```

The roundtrip test infrastructure at [scripts/roundtrip.py:36-99]() performs more extensive validation.

### Run Test Suite (Source Builds Only)

If built from source with `-DRELLIC_ENABLE_TESTING=ON`:

```bash
cd rellic-build
ctest --output-on-failure
```

This runs the test suites defined in [CMakeLists.txt:107-146]():
- **test_roundtrip_rebuild** - Full roundtrip compilation tests
- **test_roundtrip_translate_only** - Translation-only tests
- **test_decompile** - Basic decompilation tests
- **test_headergen** - Header generation tests

Sources: [CMakeLists.txt:125-145](), [scripts/roundtrip.py:67-99](), [scripts/decompile.py:36-48]()

## Troubleshooting Common Issues

### CMake Version Too Old

**Symptom:** `CMake 3.21 or higher is required`

**Solution:**
```bash
# Ubuntu: Add Kitware repository
wget -O - https://apt.kitware.com/keys/kitware-archive-latest.asc | sudo apt-key add -
sudo apt-add-repository 'deb https://apt.kitware.com/ubuntu/ focal main'
sudo apt update
sudo apt install cmake
```

### vcpkg Download Fails

**Symptom:** Build script fails during `DownloadVcpkgLibraries()`

**Solution:** Manually download from cxx-common releases:
```bash
mkdir -p lifting-bits-downloads
cd lifting-bits-downloads
wget https://github.com/lifting-bits/cxx-common/releases/download/v0.6.4/vcpkg_ubuntu-22.04_llvm-16_amd64.tar.xz
tar -xJf vcpkg_ubuntu-22.04_llvm-16_amd64.tar.xz
```

The download logic is at [scripts/build.sh:79-113]().

### Z3 Version Mismatch

**Symptom:** `Z3 4.8 or higher is required`

**Solution:** The cxx-common packages include the correct Z3 version. Ensure you're not using a system-installed Z3 by checking:
```bash
echo $CMAKE_PREFIX_PATH
```

CMake requires Z3 ≥4.8 at [CMakeLists.txt:51]().

### Docker Permission Denied

**Symptom:** `permission denied while trying to connect to the Docker daemon`

**Solution:**
```bash
# Add user to docker group
sudo usermod -aG docker $USER
# Log out and back in, or:
newgrp docker
```

Sources: [scripts/build.sh:79-213](), [CMakeLists.txt:9-56]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [scripts/decompile.py](scripts/decompile.py)
- [scripts/roundtrip.py](scripts/roundtrip.py)
- [tools/decomp/Decomp.cpp](tools/decomp/Decomp.cpp)
- [tools/repl/Repl.cpp](tools/repl/Repl.cpp)
- [tools/xref/Xref.cpp](tools/xref/Xref.cpp)

</details>



This page demonstrates basic decompilation workflows using Rellic's command-line tools. It covers the primary batch decompilation tool (`rellic-decomp`), input/output formats, command-line options, and typical usage patterns.

For installation instructions, see [Installation](#2.1). For detailed documentation of specific tools, see [rellic-decomp](#4.1), [rellic-xref](#4.2), [rellic-repl](#4.3), [rellic-headergen](#4.4), and [IDA Pro Plugin](#4.5).

---

## Typical Decompilation Workflow

The standard workflow transforms LLVM bitcode into C source code through a multi-stage pipeline:

```mermaid
graph LR
    SOURCE["C/C++ Source<br/>.c, .cpp"]
    BC["LLVM Bitcode<br/>.bc"]
    LL["LLVM IR Text<br/>.ll"]
    DECOMP["rellic-decomp"]
    OUTPUT["C Source<br/>.c"]
    RECOMPILE["clang"]
    BINARY["Executable"]
    
    SOURCE -->|"clang -c -emit-llvm"| BC
    SOURCE -->|"clang -S -emit-llvm"| LL
    BC --> DECOMP
    LL --> DECOMP
    DECOMP -->|"--input --output"| OUTPUT
    OUTPUT --> RECOMPILE
    RECOMPILE --> BINARY
```

**Sources:** [tools/decomp/Decomp.cpp:26-32](), [scripts/roundtrip.py:68-99]()

---

## Basic Command-Line Usage

The `rellic-decomp` tool accepts LLVM bitcode or IR files and produces C source code:

```bash
rellic-decomp --input INPUT_BC_FILE --output OUTPUT_C_FILE
```

### Required Flags

| Flag | Description | Example |
|------|-------------|---------|
| `--input` | Path to input LLVM bitcode (`.bc`) or IR (`.ll`) file | `--input program.bc` |
| `--output` | Path to output C source file | `--output decompiled.c` |

### Optional Flags

| Flag | Default | Description |
|------|---------|-------------|
| `--disable_z3` | `false` | Disable Z3-based symbolic simplification of conditions |
| `--remove_phi_nodes` | `false` | Convert PHI nodes to stack allocations before decompilation |
| `--lower_switch` | `false` | Convert switch statements to if-else chains |
| `--version` | N/A | Display version information and exit |

**Sources:** [tools/decomp/Decomp.cpp:26-32](), [tools/decomp/Decomp.cpp:83-111]()

---

## Input Formats

Rellic accepts two primary input formats:

```mermaid
graph TB
    subgraph "Supported Input Formats"
        BC["LLVM Bitcode (.bc)<br/>Binary format"]
        LL["LLVM IR Text (.ll)<br/>Human-readable format"]
    end
    
    subgraph "Generation Methods"
        CLANG_BC["clang -c -emit-llvm source.c -o source.bc"]
        CLANG_LL["clang -S -emit-llvm source.c -o source.ll"]
        OPT["opt -O2 input.bc -o optimized.bc"]
    end
    
    subgraph "Loading in Rellic"
        LOAD["rellic::LoadModuleFromFile"]
        MEMORY["rellic::LoadModuleFromMemory"]
    end
    
    CLANG_BC --> BC
    CLANG_LL --> LL
    OPT --> BC
    
    BC --> LOAD
    LL --> LOAD
    BC --> MEMORY
    LL --> MEMORY
    
    LOAD --> MODULE["llvm::Module"]
    MEMORY --> MODULE
```

**Sources:** [rellic/BC/Util.h](), [tools/decomp/Decomp.cpp:113-115](), [tools/xref/Xref.cpp:242-248]()

---

## Preprocessing Options

The decompilation pipeline includes optional preprocessing transformations that modify the input LLVM IR before AST generation:

```mermaid
graph LR
    INPUT["Input Module"]
    
    subgraph "Optional Preprocessing"
        PHI["RemovePHINodes<br/>--remove_phi_nodes"]
        SWITCH["LowerSwitches<br/>--lower_switch"]
    end
    
    subgraph "Mandatory Preprocessing"
        ARRAY["ConvertArrayArguments"]
        INSERT["RemoveInsertValues"]
    end
    
    DECOMPILE["Decompile Pipeline"]
    
    INPUT --> PHI
    PHI --> SWITCH
    SWITCH --> ARRAY
    ARRAY --> INSERT
    INSERT --> DECOMPILE
    
    INPUT -.->|"skip optional"| ARRAY
```

### When to Use Preprocessing Options

| Option | Use Case | Effect |
|--------|----------|--------|
| `--remove_phi_nodes` | Complex control flow with many PHI nodes | Converts SSA form to memory operations, may improve readability at the cost of efficiency |
| `--lower_switch` | Switch statements causing analysis issues | Replaces multi-way branches with binary decision trees |

**Note:** The mandatory preprocessing passes (`ConvertArrayArguments` and `RemoveInsertValues`) always run automatically.

**Sources:** [tools/decomp/Decomp.cpp:121-125](), [lib/Decompiler.cpp](), [Diagram 3]()

---

## Complete Example

### Step 1: Generate LLVM Bitcode

```bash
# Compile C source to optimized bitcode
clang -c -emit-llvm -O2 example.c -o example.bc

# Or generate human-readable IR
clang -S -emit-llvm example.c -o example.ll
```

### Step 2: Decompile to C

```bash
# Basic decompilation
rellic-decomp --input example.bc --output decompiled.c

# Decompilation with preprocessing
rellic-decomp \
  --input example.bc \
  --output decompiled.c \
  --remove_phi_nodes \
  --lower_switch

# Decompilation without Z3 simplification (faster, less optimized)
rellic-decomp \
  --input example.bc \
  --output decompiled.c \
  --disable_z3
```

### Step 3: Verify Output

```bash
# Recompile the decompiled output
clang decompiled.c -o recompiled

# Compare behavior (if original source is available)
./original_binary
./recompiled
```

**Sources:** [scripts/roundtrip.py:68-99](), [scripts/decompile.py:36-48]()

---

## Roundtrip Testing Workflow

The test suite validates semantic preservation through roundtrip compilation:

```mermaid
graph TB
    SOURCE["example.c"]
    
    BC["example.bc"]
    DECOMP_C["decompiled.c"]
    
    BIN1["original binary"]
    BIN2["recompiled binary"]
    
    EXEC1["Execute<br/>capture stdout/stderr/exitcode"]
    EXEC2["Execute<br/>capture stdout/stderr/exitcode"]
    
    COMPARE["Compare Outputs"]
    
    SOURCE -->|"clang -emit-llvm"| BC
    SOURCE -->|"clang"| BIN1
    
    BC -->|"rellic-decomp"| DECOMP_C
    DECOMP_C -->|"clang -Wno-everything"| BIN2
    
    BIN1 --> EXEC1
    BIN2 --> EXEC2
    
    EXEC1 --> COMPARE
    EXEC2 --> COMPARE
    
    COMPARE -->|"stdout match<br/>stderr match<br/>returncode match"| PASS["Test Pass"]
    COMPARE -->|"mismatch"| FAIL["Test Fail"]
```

This workflow is automated by the test infrastructure:

```bash
# Run roundtrip tests
python3 scripts/roundtrip.py \
  path/to/rellic-decomp \
  tests/tools/decomp/ \
  path/to/clang \
  --timeout 30

# Run decompilation-only tests (no recompilation)
python3 scripts/roundtrip.py \
  --translate-only \
  path/to/rellic-decomp \
  tests/tools/decomp/ \
  path/to/clang \
  --timeout 30
```

**Sources:** [scripts/roundtrip.py:67-99](), [CMakeLists.txt:124-134]()

---

## Decompilation Result Structure

The decompilation process produces multiple artifacts:

```mermaid
graph TB
    DECOMP["rellic::Decompile"]
    
    subgraph "DecompilationResult"
        AST["ast<br/>clang::ASTUnit<br/>Complete Clang AST"]
        MODULE["module<br/>llvm::Module<br/>Transformed IR"]
        PROV["Provenance Maps"]
    end
    
    subgraph "Provenance Mappings"
        STMT["stmt_provenance<br/>Stmt* → llvm::Value*"]
        DECL["value_decls<br/>llvm::Value* → Decl*"]
        TYPE["type_decls<br/>llvm::Type* → TypeDecl*"]
    end
    
    DECOMP --> AST
    DECOMP --> MODULE
    DECOMP --> PROV
    
    PROV --> STMT
    PROV --> DECL
    PROV --> TYPE
```

The command-line tool prints only the AST to the output file:

```cpp
// From tools/decomp/Decomp.cpp:126-131
auto result{rellic::Decompile(std::move(module), std::move(opts))};
if (result.Succeeded()) {
  auto value{result.TakeValue()};
  value.ast->getASTContext().getTranslationUnitDecl()->print(output);
}
```

**Note:** Provenance maps are available programmatically but not included in the text output. For interactive exploration with cross-referencing, use [rellic-xref](#4.2).

**Sources:** [tools/decomp/Decomp.cpp:121-131](), [rellic/Decompiler.h]()

---

## Common Usage Patterns

### Pattern 1: Decompiling Optimized Code

```bash
# Generate heavily optimized bitcode
clang -c -emit-llvm -O3 source.c -o optimized.bc

# Decompile with all features enabled
rellic-decomp --input optimized.bc --output decompiled.c
```

Optimized code benefits from Z3-based condition simplification but may take longer to process.

### Pattern 2: Quick Decompilation (No Optimization)

```bash
# Disable expensive Z3 reasoning
rellic-decomp \
  --input program.bc \
  --output output.c \
  --disable_z3
```

Useful for large modules or when symbolic reasoning is not required.

### Pattern 3: Handling Complex Control Flow

```bash
# Simplify control flow before decompilation
rellic-decomp \
  --input complex.bc \
  --output simplified.c \
  --remove_phi_nodes \
  --lower_switch
```

This pattern is useful when the input has deeply nested control flow or many PHI nodes that complicate analysis.

**Sources:** [tools/decomp/Decomp.cpp:121-125]()

---

## Testing Your Decompilation

The test harness runs decompilation at multiple optimization levels:

```bash
# From CMakeLists.txt test configuration
python3 scripts/roundtrip.py \
  $RELLIC_DECOMP \
  tests/tools/decomp/ \
  $CLANG_PATH \
  --timeout 30
```

This automatically tests with:
- No optimization
- `-O1` optimization
- `-O2` optimization  
- `-O3` optimization
- Debug information (`-g3`)

Each variant verifies that the decompiled output produces identical runtime behavior.

**Sources:** [scripts/roundtrip.py:121-126](), [CMakeLists.txt:124-146]()

---

## Interactive Tools

For exploration and experimentation beyond batch processing:

### rellic-xref (Web Interface)

Provides visual cross-referencing between LLVM IR and generated C code:

```bash
rellic-xref --address 0.0.0.0 --port 8080 --home ./www
```

See [rellic-xref](#4.2) for detailed documentation.

### rellic-repl (Interactive Shell)

Allows step-by-step decompilation with pass selection:

```bash
rellic-repl
rellic> load example.bc
rellic> decompile
rellic> run zcs ec cbr
rellic> print ast
```

See [rellic-repl](#4.3) for command reference.

**Sources:** [tools/xref/Xref.cpp:69-72](), [tools/repl/Repl.cpp:178-206]()

---

## Error Handling

Common error scenarios and their resolutions:

| Error Message | Cause | Solution |
|---------------|-------|----------|
| `"Must specify the path to an input LLVM bitcode file"` | Missing `--input` flag | Provide `--input` argument |
| `"Must specify the path to an output C file"` | Missing `--output` flag | Provide `--output` argument |
| `"Couldn't load LLVM module"` | Invalid or corrupted bitcode | Verify bitcode with `opt -verify input.bc` |
| Decompilation fails with Z3 | Z3 version mismatch or unsupported constraint | Try `--disable_z3` |

The tool logs errors via `glog`. Set `GLOG_logtostderr=1` for verbose output:

```bash
GLOG_logtostderr=1 rellic-decomp --input test.bc --output test.c
```

**Sources:** [tools/decomp/Decomp.cpp:102-111](), [tools/decomp/Decomp.cpp:125-131]()

---

## Performance Considerations

| Factor | Impact | Recommendation |
|--------|--------|----------------|
| Module size | O(n) in functions/instructions | Process large binaries per-function if possible |
| Z3 simplification | Slowest phase (symbolic reasoning) | Disable with `--disable_z3` for faster processing |
| PHI node removal | Moderate overhead | Only use `--remove_phi_nodes` when necessary |
| Optimization level | More optimized IR → more complex conditions | Expect longer processing for `-O3` vs `-O0` |

Typical decompilation times (approximate):
- Small functions (<100 instructions): < 1 second
- Medium functions (100-1000 instructions): 1-10 seconds
- Large functions (>1000 instructions): 10+ seconds

**Note:** Z3-based condition simplification can dominate runtime for functions with complex branching logic.

**Sources:** [CMakeLists.txt:119-122](), [scripts/roundtrip.py:19-33]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/angha_1k_test_settings.json](ci/angha_1k_test_settings.json)
- [include/rellic/AST/ASTBuilder.h](include/rellic/AST/ASTBuilder.h)
- [include/rellic/AST/GenerateAST.h](include/rellic/AST/GenerateAST.h)
- [include/rellic/AST/IRToASTVisitor.h](include/rellic/AST/IRToASTVisitor.h)
- [include/rellic/BC/Util.h](include/rellic/BC/Util.h)
- [lib/AST/ASTBuilder.cpp](lib/AST/ASTBuilder.cpp)
- [lib/AST/GenerateAST.cpp](lib/AST/GenerateAST.cpp)
- [lib/AST/IRToASTVisitor.cpp](lib/AST/IRToASTVisitor.cpp)
- [lib/AST/StructGenerator.cpp](lib/AST/StructGenerator.cpp)
- [lib/BC/Util.cpp](lib/BC/Util.cpp)
- [lib/Decompiler.cpp](lib/Decompiler.cpp)

</details>



This document provides an overview of Rellic's high-level architecture, its core components, and how they interact to transform LLVM bitcode into C code. It explains the decompilation pipeline and the various subsystems involved. For detailed information about specific components, please refer to the dedicated pages for the [Core Decompilation Engine](#2.1), [AST Refinement Passes](#2.2), and [User-Facing Tools](#2.3).

## High-Level Architecture Overview

Rellic follows a modular architecture that transforms LLVM bitcode into readable C code through well-defined processing stages. The system centers around `Decompiler.cpp` which orchestrates the entire pipeline.

**System Architecture**

```mermaid
graph TB
    subgraph Input["Input Sources"]
        BIN["Binary Files"]
        BC["LLVM Bitcode<br/>.bc files"]
        LL["LLVM IR<br/>.ll files"]
    end
    
    subgraph Core["Core Decompilation Engine"]
        DECOMP["rellic::Decompile()<br/>lib/Decompiler.cpp"]
        
        subgraph IRProc["IR Processing"]
            BCUTIL["BC/Util.cpp<br/>RemovePHINodes()<br/>LowerSwitches()<br/>ConvertArrayArguments()<br/>RemoveInsertValues()"]
            GENAST["GenerateAST::run()<br/>lib/AST/GenerateAST.cpp"]
        end
        
        subgraph ASTBuild["AST Construction"]
            IRTAST["IRToASTVisitor<br/>ExprGen, StmtGen"]
            ASTB["ASTBuilder<br/>Clang AST creation"]
            STRUCT["StructGenerator<br/>Type reconstruction"]
            DECCTX["DecompilationContext<br/>State & mappings"]
        end
        
        subgraph ASTRef["AST Refinement"]
            PASS1["CompositeASTPass 1<br/>DeadStmtElim<br/>LocalDeclRenamer<br/>StructFieldRenamer"]
            PASS2["CompositeASTPass 2<br/>Z3CondSimplify<br/>NestedCondProp<br/>CondBasedRefine<br/>ReachBasedRefine"]
            PASS3["CompositeASTPass 3<br/>LoopRefine<br/>NestedScopeCombine"]
            PASS4["CompositeASTPass 4<br/>MaterializeConds<br/>ExprCombine"]
        end
    end
    
    subgraph Tools["Frontend Tools"]
        CLI["rellic-decomp"]
        WEB["rellic-xref"]
        REPL["rellic-repl"]
        HEADER["rellic-headergen"]
        IDA["ida-rellic.py"]
    end
    
    subgraph Output["Output"]
        CSRC["C Source Code"]
        CHEADER["C Headers"]
        PROV["Provenance Maps<br/>IR↔AST mappings"]
    end
    
    BIN --> BCUTIL
    BC --> BCUTIL
    LL --> BCUTIL
    
    BCUTIL --> DECOMP
    DECOMP --> GENAST
    GENAST --> IRTAST
    IRTAST --> ASTB
    STRUCT --> ASTB
    ASTB --> DECCTX
    
    DECCTX --> PASS1
    PASS1 --> PASS2
    PASS2 --> PASS3
    PASS3 --> PASS4
    
    DECOMP --> CLI
    DECOMP --> WEB
    DECOMP --> REPL
    DECOMP --> HEADER
    DECOMP --> IDA
    
    PASS4 --> CSRC
    PASS4 --> CHEADER
    PASS4 --> PROV
```

Sources: [lib/Decompiler.cpp:63-175](), [lib/BC/Util.cpp:1-448](), [lib/AST/GenerateAST.cpp:1-644](), [lib/AST/IRToASTVisitor.cpp:1-1448](), [lib/AST/ASTBuilder.cpp:1-553]()

## Decompilation Pipeline

The decompilation process follows a multi-stage pipeline implemented in `rellic::Decompile()`:

**Complete Pipeline Data Flow**

```mermaid
graph TB
    subgraph Stage1["Stage 1: Input Processing"]
        INPUT["llvm::Module*"]
        OPT1["RemovePHINodes()<br/>Optional: --remove-phi-nodes"]
        OPT2["LowerSwitches()<br/>Optional: --lower-switches"]
        REQ1["ConvertArrayArguments()<br/>Required"]
        REQ2["RemoveInsertValues()<br/>Required"]
    end
    
    subgraph Stage2["Stage 2: Debug Info Extraction"]
        DIC["DebugInfoCollector::visit()<br/>Extract DWARF types"]
        DITYPES["DITypes → struct definitions"]
        DISUBPROG["DISubprograms → function signatures"]
    end
    
    subgraph Stage3["Stage 3: AST Context Initialization"]
        ASTUNIT["clang::tooling::buildASTFromCodeWithArgs()"]
        DECCTX["DecompilationContext creation"]
        TYPEPROV["TypeProvider initialization"]
    end
    
    subgraph Stage4["Stage 4: Initial AST Generation"]
        GENAST["GenerateAST::run()"]
        
        subgraph CFG["Control Flow Analysis"]
            DOMTREE["DominatorTree"]
            REGIONS["RegionInfo"]
            LOOPS["LoopInfo"]
        end
        
        subgraph Z3["Z3 Symbolic Modeling"]
            EDGECOND["Edge Conditions<br/>GetOrCreateEdgeCond()"]
            REACHCOND["Reaching Conditions<br/>CreateReachingCond()"]
            BRVAR["Branch Variables"]
            SWVAR["Switch Variables"]
        end
        
        STRUCTREG["StructureRegion()<br/>Recursive region structuring"]
        BBSTMTS["CreateBasicBlockStmts()<br/>IRToASTVisitor"]
    end
    
    subgraph Stage5["Stage 5: AST Refinement"]
        INIT["Initial Pass:<br/>DeadStmtElim<br/>LocalDeclRenamer<br/>StructFieldRenamer"]
        
        CBR["Conditional Refinement Loop:<br/>Z3CondSimplify<br/>NestedCondProp<br/>NestedScopeCombine<br/>CondBasedRefine<br/>ReachBasedRefine"]
        
        LOOP["Loop Refinement Loop:<br/>LoopRefine<br/>NestedCondProp<br/>NestedScopeCombine"]
        
        SCOPE["Scope Refinement Loop:<br/>Z3CondSimplify<br/>NestedCondProp<br/>NestedScopeCombine"]
        
        EXPR["Expression Combination:<br/>MaterializeConds<br/>ExprCombine"]
    end
    
    subgraph Stage6["Stage 6: Output"]
        AST["clang::ASTUnit"]
        MODULE["Transformed llvm::Module"]
        PROV["Provenance Maps:<br/>stmt_provenance<br/>value_to_decl<br/>type_to_decl<br/>expr_use_map"]
    end
    
    INPUT --> OPT1
    OPT1 --> OPT2
    OPT2 --> REQ1
    REQ1 --> REQ2
    
    REQ2 --> DIC
    DIC --> DITYPES
    DIC --> DISUBPROG
    
    DITYPES --> ASTUNIT
    DISUBPROG --> ASTUNIT
    ASTUNIT --> DECCTX
    DECCTX --> TYPEPROV
    
    TYPEPROV --> GENAST
    GENAST --> CFG
    CFG --> Z3
    Z3 --> STRUCTREG
    STRUCTREG --> BBSTMTS
    
    BBSTMTS --> INIT
    INIT --> CBR
    CBR --> LOOP
    LOOP --> SCOPE
    SCOPE --> EXPR
    
    EXPR --> AST
    EXPR --> MODULE
    EXPR --> PROV
```

Sources: [lib/Decompiler.cpp:63-175](), [lib/BC/Util.cpp:202-446](), [lib/AST/GenerateAST.cpp:400-616](), [lib/AST/IRToASTVisitor.cpp:28-1068]()

## Core Components

### DecompilationContext

The `DecompilationContext` class (defined in `include/rellic/AST/Util.h`) serves as the central state container throughout decompilation. It maintains bidirectional mappings between LLVM IR and Clang AST elements, enabling provenance tracking.

**DecompilationContext Structure**

```mermaid
classDiagram
    class DecompilationContext {
        +clang::ASTUnit& ast_unit
        +clang::ASTContext& ast_ctx
        +ASTBuilder ast
        +TypeProvider* type_provider
        +clang::Expr* marker_expr
        +z3::context z3_ctx
        +std::vector~z3::expr~ z3_exprs
        
        +stmt_provenance: map~llvm::Value*, clang::Stmt*~
        +value_decls: map~llvm::Value*, clang::ValueDecl*~
        +type_decls: map~llvm::Type*, clang::TypeDecl*~
        +use_provenance: map~clang::Expr*, llvm::Use*~
        +temp_decls: map~llvm::Argument*, clang::VarDecl*~
        
        +conds: map~clang::IfStmt*, unsigned~
        +reaching_conds: map~llvm::BasicBlock*, unsigned~
        +z3_br_edges: map~pair~llvm::BranchInst*, bool~, unsigned~
        +z3_br_edges_inv: map~unsigned, pair~llvm::BranchInst*, bool~~
        +z3_sw_vars: map~llvm::SwitchInst*, unsigned~
        +z3_sw_vars_inv: map~unsigned, llvm::SwitchInst*~
        +z3_sw_edges: map~pair~llvm::SwitchInst*, llvm::ConstantInt*~, unsigned~
        
        +InsertZExpr(z3::expr) unsigned
        +GetQualType(llvm::Type*) clang::QualType
    }
```

The `DecompilationContext` maintains several critical data structures:

| Mapping | Purpose |
|---------|---------|
| `stmt_provenance` | Maps LLVM `Value*` to generated `clang::Stmt*` |
| `value_decls` | Maps LLVM `Value*` (globals, functions, args) to `clang::ValueDecl*` |
| `type_decls` | Maps LLVM `Type*` to `clang::TypeDecl*` (structs, unions) |
| `use_provenance` | Maps `clang::Expr*` to originating `llvm::Use*` |
| `conds` | Maps `clang::IfStmt*` to Z3 condition expression index |
| `reaching_conds` | Maps `llvm::BasicBlock*` to Z3 reaching condition index |
| `z3_br_edges` | Maps branch instructions to Z3 edge condition indices |
| `z3_sw_vars` | Maps switch instructions to Z3 integer variable indices |

Sources: [lib/Decompiler.cpp:91-166](), [include/rellic/AST/Util.h](), [lib/AST/GenerateAST.cpp:140-312]()

### IR to AST Translation

The IR to AST translation is handled by `IRToASTVisitor` and two helper visitor classes: `ExprGen` and `StmtGen`. These classes use LLVM's `InstVisitor` pattern to dispatch to specialized handlers for each instruction type.

**IR to AST Visitor Architecture**

```mermaid
classDiagram
    class IRToASTVisitor {
        -DecompilationContext& dec_ctx
        -ASTBuilder& ast
        +VisitGlobalVar(llvm::GlobalVariable&)
        +VisitFunctionDecl(llvm::Function&)
        +VisitBasicBlock(llvm::BasicBlock&, vector~clang::Stmt*~&)
        +ConvertExpr(z3::expr) clang::Expr*
        +CreateOperandExpr(llvm::Use&) clang::Expr*
        +CreateConstantExpr(llvm::Constant*) clang::Expr*
    }
    
    class ExprGen {
        -DecompilationContext& dec_ctx
        -ASTBuilder& ast
        -clang::ASTContext& ast_ctx
        -size_t num_literal_structs
        -size_t num_declared_structs
        
        +VisitGlobalVar(llvm::GlobalVariable&)
        +CreateConstantExpr(llvm::Constant*) clang::Expr*
        +CreateLiteralExpr(llvm::Constant*) clang::Expr*
        +CreateOperandExpr(llvm::Use&) clang::Expr*
        
        +visitMemCpyInst(llvm::MemCpyInst&) clang::Expr*
        +visitIntrinsicInst(llvm::IntrinsicInst&) clang::Expr*
        +visitCallInst(llvm::CallInst&) clang::Expr*
        +visitGetElementPtrInst(llvm::GetElementPtrInst&) clang::Expr*
        +visitExtractValueInst(llvm::ExtractValueInst&) clang::Expr*
        +visitLoadInst(llvm::LoadInst&) clang::Expr*
        +visitBinaryOperator(llvm::BinaryOperator&) clang::Expr*
        +visitCmpInst(llvm::CmpInst&) clang::Expr*
        +visitCastInst(llvm::CastInst&) clang::Expr*
        +visitSelectInst(llvm::SelectInst&) clang::Expr*
        +visitFreezeInst(llvm::FreezeInst&) clang::Expr*
        +visitUnaryOperator(llvm::UnaryOperator&) clang::Expr*
    }
    
    class StmtGen {
        -ExprGen& expr_gen
        -DecompilationContext& dec_ctx
        -ASTBuilder& ast
        -clang::ASTContext& ast_ctx
        
        +visitStoreInst(llvm::StoreInst&) clang::Stmt*
        +visitCallInst(llvm::CallInst&) clang::Stmt*
        +visitReturnInst(llvm::ReturnInst&) clang::Stmt*
        +visitAllocaInst(llvm::AllocaInst&) clang::Stmt*
        +visitBranchInst(llvm::BranchInst&) clang::Stmt*
        +visitSwitchInst(llvm::SwitchInst&) clang::Stmt*
        +visitUnreachableInst(llvm::UnreachableInst&) clang::Stmt*
        +visitPHINode(llvm::PHINode&) clang::Stmt*
        +visitInstruction(llvm::Instruction&) clang::Stmt*
    }
    
    IRToASTVisitor --> ExprGen : creates and uses
    IRToASTVisitor --> StmtGen : creates and uses
    StmtGen --> ExprGen : delegates expression creation
```

**Translation Process**

The translation process works as follows:

1. **Global Variable Translation** (`IRToASTVisitor::VisitGlobalVar`): Creates `clang::VarDecl` for global variables, handling string literals specially using `IsGVarAString()` [lib/AST/IRToASTVisitor.cpp:192-220]()

2. **Function Translation** (`IRToASTVisitor::VisitFunctionDecl`): Creates function declarations with parameters, handling special cases like `byval` attributes [lib/AST/IRToASTVisitor.cpp:1077-1243]()

3. **Basic Block Translation** (`IRToASTVisitor::VisitBasicBlock`): Iterates through instructions, using `StmtGen` to create statements [lib/AST/IRToASTVisitor.cpp:1245-1256]()

4. **Expression Generation** (`ExprGen`): Handles all LLVM instructions that produce values, creating appropriate Clang expressions [lib/AST/IRToASTVisitor.cpp:28-944]()

5. **Statement Generation** (`StmtGen`): Handles side-effecting instructions like stores, calls, and returns [lib/AST/IRToASTVisitor.cpp:956-1067]()

6. **Z3 Expression Conversion** (`IRToASTVisitor::ConvertExpr`): Converts Z3 symbolic expressions back to Clang AST for conditions [lib/AST/IRToASTVisitor.cpp:64-154]()

Sources: [lib/AST/IRToASTVisitor.cpp:28-1448](), [include/rellic/AST/IRToASTVisitor.h:28-47]()

### ASTBuilder

The `ASTBuilder` class provides a clean interface for creating Clang AST nodes, wrapping Clang's `Sema` and handling operator precedence automatically.

**ASTBuilder Methods by Category**

| Category | Methods | Description |
|----------|---------|-------------|
| **Literals** | `CreateIntLit()`, `CreateCharLit()`, `CreateStrLit()`, `CreateFPLit()`, `CreateNull()`, `CreateUndefInteger()`, `CreateUndefPointer()` | Create literal values [lib/AST/ASTBuilder.cpp:136-217]() |
| **Declarations** | `CreateVarDecl()`, `CreateFunctionDecl()`, `CreateParamDecl()`, `CreateStructDecl()`, `CreateUnionDecl()`, `CreateEnumDecl()`, `CreateFieldDecl()`, `CreateEnumConstantDecl()`, `CreateTypedefDecl()` | Create declaration nodes [lib/AST/ASTBuilder.cpp:227-528]() |
| **Expressions** | `CreateDeclRef()`, `CreateCStyleCast()`, `CreateUnaryOp()`, `CreateBinaryOp()`, `CreateConditional()`, `CreateArraySub()`, `CreateCall()`, `CreateBuiltinCall()`, `CreateFieldAcc()` | Create expression nodes [lib/AST/ASTBuilder.cpp:315-430]() |
| **Statements** | `CreateDeclStmt()`, `CreateCompoundStmt()`, `CreateIf()`, `CreateWhile()`, `CreateDo()`, `CreateBreak()`, `CreateReturn()`, `CreateSwitchStmt()`, `CreateCaseStmt()`, `CreateDefaultStmt()`, `CreateNullStmt()` | Create statement nodes [lib/AST/ASTBuilder.cpp:309-551]() |
| **Type Helpers** | `GetLeastIntTypeForBitWidth()`, `GetLeastRealTypeForBitWidth()` | Infer appropriate C types for given bit widths [lib/AST/ASTBuilder.cpp:93-134]() |

**Automatic Parenthesization**

`ASTBuilder` automatically inserts `clang::ParenExpr` nodes when necessary to preserve operator precedence. The precedence system is defined in [lib/AST/ASTBuilder.cpp:26-86]():

```
Value (0) < SpecialOp < UnaryOp < BinaryOp < CondOp
```

This ensures that expressions like `(a + b) * c` are correctly parenthesized when `a + b` is used in a multiplication context.

Sources: [include/rellic/AST/ASTBuilder.h:22-318](), [lib/AST/ASTBuilder.cpp:24-553]()

### Bitcode Preprocessing

Before decompilation, Rellic applies several preprocessing transformations to the LLVM module to simplify subsequent translation. These are implemented in `lib/BC/Util.cpp`:

**Preprocessing Transformations**

| Transformation | Function | When Applied | Description |
|----------------|----------|--------------|-------------|
| **PHI Node Removal** | `RemovePHINodes()` | Optional (flag: `--remove-phi-nodes`) | Converts `llvm::PHINode` to stack allocations using `DemotePHIToStack()`. Preserves metadata. [lib/BC/Util.cpp:202-217]() |
| **Switch Lowering** | `LowerSwitches()` | Optional (flag: `--lower-switches`) | Converts `llvm::SwitchInst` to nested if-else branches using LLVM's `LowerSwitchPass`. [lib/BC/Util.cpp:219-245]() |
| **Array Argument Conversion** | `ConvertArrayArguments()` | **Required** | Wraps array arguments and return types in structs. ARM backends often use by-value array arguments which have no direct C equivalent. [lib/BC/Util.cpp:306-446]() |
| **InsertValue Removal** | `RemoveInsertValues()` | **Required** | Converts `llvm::InsertValueInst` to alloca/store/load sequences, as C has no direct equivalent. [lib/BC/Util.cpp:247-304]() |

**Example: Array Argument Conversion**

For a function like:
```llvm
define [4 x i32] @foo([4 x i32] %arg)
```

The transformation creates:
```llvm
%struct.aggr2struct = type { [4 x i32] }
define %struct.aggr2struct @foo(%struct.aggr2struct %arg)
```

This preserves semantics while enabling proper C translation.

Sources: [lib/BC/Util.cpp:202-446](), [include/rellic/BC/Util.h:42-69]()

## AST Refinement Passes

After initial AST generation, Rellic applies multiple refinement passes organized into four `CompositeASTPass` phases. Each phase runs to fixpoint, with some passes executing in iterative loops.

**AST Pass Hierarchy**

```mermaid
classDiagram
    class ASTPass {
        <<abstract>>
        #DecompilationContext& dec_ctx
        +Run() bool
        #RunImpl() bool
        +Stopped() bool
        +Stop()
    }
    
    class CompositeASTPass {
        -vector~unique_ptr~ASTPass~~ passes
        +GetPasses() vector&
        +Run() bool
    }
    
    class TransformVisitor~T~ {
        <<abstract>>
        -substitutions: map~T*, T*~
        #RunImpl() bool
        #VisitStmt(Stmt*) Stmt*
        #TraverseDecl(Decl*) bool
    }
    
    class RewritingVisitor~T~ {
        <<abstract>>
        #changed: bool
        #GetSubstitution(T*) T*
    }
    
    ASTPass <|-- CompositeASTPass
    ASTPass <|-- TransformVisitor
    TransformVisitor <|-- RewritingVisitor
    
    ASTPass <|-- DeadStmtElim
    ASTPass <|-- LocalDeclRenamer
    ASTPass <|-- StructFieldRenamer
    ASTPass <|-- Z3CondSimplify
    ASTPass <|-- MaterializeConds
    ASTPass <|-- ExprCombine
    
    RewritingVisitor <|-- NestedCondProp
    RewritingVisitor <|-- NestedScopeCombine
    RewritingVisitor <|-- CondBasedRefine
    RewritingVisitor <|-- ReachBasedRefine
    RewritingVisitor <|-- LoopRefine
```

**Refinement Phase Sequence**

The refinement process in `lib/Decompiler.cpp` follows this exact sequence:

**Phase 1: Initial Cleanup** (single run at [lib/Decompiler.cpp:101-109]())
```
pass_ast:
  - DeadStmtElim: Remove unreachable statements
  - LocalDeclRenamer: Rename variables using debug info (DILocalVariable)
  - StructFieldRenamer: Rename struct fields using debug info (DIDerivedType)
```

**Phase 2: Conditional Refinement** (loop to fixpoint at [lib/Decompiler.cpp:111-124]())
```
pass_cbr (while changed):
  - Z3CondSimplify: Simplify conditions using Z3 SMT solver
  - NestedCondProp: Propagate conditions into nested scopes
  - NestedScopeCombine: Merge redundant nested compound statements
  - CondBasedRefine: Refine control flow based on condition analysis
  - ReachBasedRefine: Refine based on reachability constraints
```

**Phase 3: Loop Refinement** (loop to fixpoint at [lib/Decompiler.cpp:126-136]())
```
pass_loop (while changed):
  - LoopRefine: Convert while(true) loops to do-while or while loops
  - NestedCondProp: Propagate conditions
  - NestedScopeCombine: Merge nested scopes
```

**Phase 4: Scope Cleanup** (loop to fixpoint at [lib/Decompiler.cpp:138-148]())
```
pass_scope (while changed):
  - Z3CondSimplify: Final condition simplification
  - NestedCondProp: Final condition propagation
  - NestedScopeCombine: Final scope merging
```

**Phase 5: Expression Combination** (single run at [lib/Decompiler.cpp:150-155]())
```
pass_ec:
  - MaterializeConds: Convert marker expressions to actual conditions
  - ExprCombine: Combine statements into expressions (e.g., `x = y; return x;` → `return y;`)
```

**Key Pass Descriptions**

| Pass | Purpose | Key Technique |
|------|---------|---------------|
| `Z3CondSimplify` | Simplify boolean conditions | Uses Z3 SMT solver to prove logical equivalences and simplify |
| `CondBasedRefine` | Simplify control flow | Identifies and eliminates redundant if statements based on reaching conditions |
| `ReachBasedRefine` | Remove unreachable code | Uses Z3 to prove certain branches are never taken |
| `LoopRefine` | Recover natural loops | Converts `while(1) { if(c) break; }` to `while(!c)` or `do-while` |
| `NestedCondProp` | Propagate conditions | Moves conditions from outer to inner scopes when safe |
| `NestedScopeCombine` | Flatten nested scopes | Merges `{ { stmt; } }` to `{ stmt; }` |
| `ExprCombine` | Combine statements | Converts statement sequences to expressions (e.g., assignments into return) |

Sources: [lib/Decompiler.cpp:101-155](), [include/rellic/AST/ASTPass.h](), [lib/AST/Z3CondSimplify.cpp](), [lib/AST/CondBasedRefine.cpp](), [lib/AST/LoopRefine.cpp]()

## User-Facing Tools

Rellic provides several tools for users to interact with its decompilation capabilities:

```mermaid
graph TD
    subgraph "Command-Line Tools"
        Decomp["rellic-decomp
        Batch decompilation"]
        HeaderGen["rellic-headergen
        C header generation"]
    end
    
    subgraph "Interactive Interfaces"
        Xref["rellic-xref
        Web interface for 
        interactive exploration"]
        Repl["rellic-repl
        Interactive command line"]
    end
    
    subgraph "Core Library"
        RelicLib["librellic"]
    end
    
    Decomp --> RelicLib
    HeaderGen --> RelicLib
    Xref --> RelicLib
    Repl --> RelicLib
    
    Xref --> Web["Browser UI"]
```

### rellic-decomp

A command-line tool for batch decompilation of LLVM bitcode files. It provides options for controlling the decompilation process, such as disabling Z3-based transformations, removing PHI nodes, or lowering switch statements.

Sources: [tools/decomp/Decomp.cpp:82-137]()

### rellic-xref

A web-based interface that allows users to interactively explore and refine decompiled code. It provides a REST API for operations like loading modules, decompiling, and applying specific refinement passes.

Sources: [tools/xref/Xref.cpp:119-776]()

### rellic-repl

An interactive command-line interface that allows users to gradually decompile and refine code through a series of commands. It supports operations like loading bitcode, applying preprocessing passes, decompiling, and running refinement passes.

Sources: [tools/repl/Repl.cpp:61-538]()

## Example Decompilation Flow

The typical decompilation process in Rellic follows this sequence:

1. Load LLVM bitcode file
2. Apply bitcode preprocessing (remove PHI nodes, lower switches)
3. Create a Clang AST context
4. Translate LLVM IR to initial Clang AST
5. Apply AST refinement passes in multiple phases
6. Output the resulting C code

This modular design allows users to customize the decompilation process for their specific needs, whether through batch processing, interactive refinement, or integration into other tools.

Sources: [lib/Decompiler.cpp:63-175](), [tools/decomp/Decomp.cpp:113-131]()

---

# Page: Decompilation Pipeline

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rellic/AST/ASTBuilder.h](include/rellic/AST/ASTBuilder.h)
- [include/rellic/BC/Util.h](include/rellic/BC/Util.h)
- [lib/AST/ASTBuilder.cpp](lib/AST/ASTBuilder.cpp)
- [lib/AST/IRToASTVisitor.cpp](lib/AST/IRToASTVisitor.cpp)
- [lib/AST/StructGenerator.cpp](lib/AST/StructGenerator.cpp)
- [lib/BC/Util.cpp](lib/BC/Util.cpp)
- [lib/Decompiler.cpp](lib/Decompiler.cpp)

</details>



## Purpose and Scope

This page documents the complete decompilation pipeline that transforms LLVM bitcode into C source code. The pipeline consists of preprocessing LLVM modules, extracting debug information, generating an initial Clang AST, and applying iterative refinement passes to improve output quality.

For information about specific AST refinement passes, see [AST Refinement Passes](#3.3). For details on type recovery from DWARF, see [Type Recovery](#3.4). For IR to AST translation mechanics, see [IR to AST Translation](#3.2).

## Pipeline Overview

The decompilation pipeline is orchestrated by the `Decompile` function in [lib/Decompiler.cpp:63-175]() and consists of five major phases executed sequentially:

```mermaid
graph TD
    Input["LLVM Module Input"]
    Phase1["Phase 1: Preprocessing<br/>RemovePHINodes, LowerSwitches<br/>ConvertArrayArguments, RemoveInsertValues"]
    Phase2["Phase 2: Debug Info Collection<br/>DebugInfoCollector"]
    Phase3["Phase 3: AST Generation<br/>GenerateAST::run"]
    Phase4["Phase 4: AST Refinement<br/>Multiple pass loops"]
    Phase5["Phase 5: Output Generation<br/>DecompilationResult"]
    
    Input --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase4 --> Phase5
```

**Sources:** [lib/Decompiler.cpp:63-175]()

## Phase 1: LLVM Module Preprocessing

The preprocessing phase transforms the input LLVM module into a form more suitable for decompilation. It consists of both optional and required transformations.

### Optional Preprocessing

Two optional transformations can be enabled via `DecompilationOptions`:

| Pass | Condition | Function | Purpose |
|------|-----------|----------|---------|
| PHI Removal | `options.remove_phi_nodes` | `RemovePHINodes` | Converts PHI nodes to stack-allocated variables |
| Switch Lowering | `options.lower_switches` | `LowerSwitches` | Converts switch statements to if-else chains |

**Implementation:**

```mermaid
graph LR
    Module["llvm::Module"]
    CheckPHI{"remove_phi_nodes?"}
    CheckSwitch{"lower_switches?"}
    PHIPass["RemovePHINodes"]
    SwitchPass["LowerSwitches"]
    Required["Required Passes"]
    
    Module --> CheckPHI
    CheckPHI -->|yes| PHIPass
    CheckPHI -->|no| CheckSwitch
    PHIPass --> CheckSwitch
    CheckSwitch -->|yes| SwitchPass
    CheckSwitch -->|no| Required
    SwitchPass --> Required
```

The `RemovePHINodes` function [lib/BC/Util.cpp:202-217]() uses LLVM's `DemotePHIToStack` to replace each PHI node with an alloca, stores, and loads. This simplifies control flow analysis at the cost of losing some optimization information.

The `LowerSwitches` function [lib/BC/Util.cpp:219-245]() uses LLVM's pass infrastructure to convert switch statements into nested if-else branches, which are easier to structure during AST generation.

**Sources:** [lib/Decompiler.cpp:66-72](), [lib/BC/Util.cpp:202-245]()

### Required Preprocessing

Two transformations are always applied:

```mermaid
graph LR
    Input["Preprocessed Module"]
    ArrayArgs["ConvertArrayArguments"]
    InsertVals["RemoveInsertValues"]
    Output["Ready for AST Generation"]
    
    Input --> ArrayArgs
    ArrayArgs --> InsertVals
    InsertVals --> Output
```

#### Array Argument Conversion

The `ConvertArrayArguments` function [lib/BC/Util.cpp:306-446]() handles by-value array arguments, which have no direct C equivalent. It wraps array arguments and return values in structs:

1. Creates struct types containing the array as the sole member
2. Rewrites function signatures to use struct types
3. Inserts `extractvalue` and `insertvalue` operations at call sites
4. Clones function bodies with new argument mappings

This transformation is critical for ARM and other backends that generate array-passing code.

#### InsertValue Elimination

The `RemoveInsertValues` function [lib/BC/Util.cpp:286-304]() converts `insertvalue` instructions into memory operations:

```mermaid
graph TD
    IV["insertvalue instruction"]
    Alloca["Create alloca for aggregate"]
    Store1["Store aggregate operand"]
    GEP["GetElementPtrInst to field"]
    Store2["Store inserted value"]
    Load["Load complete aggregate"]
    Replace["Replace uses with load"]
    
    IV --> Alloca
    Alloca --> Store1
    Store1 --> GEP
    GEP --> Store2
    Store2 --> Load
    Load --> Replace
```

Each `insertvalue` is replaced with an alloca, optional initial store, GEP to the target field, store of the new value, and a load of the complete aggregate.

**Sources:** [lib/Decompiler.cpp:74-75](), [lib/BC/Util.cpp:286-446]()

## Phase 2: Debug Information Collection

The `DebugInfoCollector` [lib/Decompiler.cpp:78-79]() traverses the LLVM module to extract DWARF debug information:

```mermaid
graph TD
    Module["llvm::Module"]
    Collector["DebugInfoCollector::visit"]
    Types["DITypes Map<br/>llvm::DIType → struct definitions"]
    Subprograms["DISubprograms<br/>Function signatures"]
    Names["IR to Name Map<br/>llvm::Value → string"]
    
    Module --> Collector
    Collector --> Types
    Collector --> Subprograms
    Collector --> Names
```

The collector builds three key mappings:
- **Type Map**: Maps LLVM types to their corresponding `llvm::DIType` debug metadata
- **Name Map**: Maps LLVM values to their original source-level names
- **Subprogram Map**: Maps LLVM functions to their debug information

These mappings are later used by `StructGenerator` for type reconstruction and by `LocalDeclRenamer` for variable naming.

**Sources:** [lib/Decompiler.cpp:78-79]()

## Phase 3: AST Generation

The AST generation phase is the core of the decompilation pipeline. It transforms LLVM IR into a Clang AST using the `GenerateAST::run` static method.

### Initialization

```mermaid
graph TD
    Start["GenerateAST::run"]
    ASTUnit["Create clang::ASTUnit<br/>buildASTFromCodeWithArgs"]
    Context["Create DecompilationContext"]
    TypeProvider["Initialize TypeProvider"]
    Providers["Add additional providers"]
    Generate["Generate AST"]
    
    Start --> ASTUnit
    ASTUnit --> Context
    Context --> TypeProvider
    TypeProvider --> Providers
    Providers --> Generate
```

The initialization [lib/Decompiler.cpp:81-95]() creates:
1. A `clang::ASTUnit` with target-specific compiler arguments
2. A `DecompilationContext` to manage state during decompilation
3. A `TypeProvider` chain for type resolution

**Sources:** [lib/Decompiler.cpp:81-97]()

### Control Flow Analysis

For each function, the AST generator performs control flow analysis using LLVM's analysis infrastructure:

| Analysis | Purpose | Used For |
|----------|---------|----------|
| `DominatorTree` | Computes dominance relationships | Control flow structuring |
| `RegionInfo` | Identifies single-entry single-exit regions | Loop and conditional detection |
| `LoopInfo` | Detects natural loops | Loop statement generation |

These analyses enable the structuring algorithm to reconstruct high-level control flow from CFG representations.

**Sources:** Diagram 3 from high-level architecture

### Z3 Symbolic Modeling

The generator creates symbolic models of control flow conditions using the Z3 solver:

```mermaid
graph TD
    CFG["Control Flow Graph"]
    Edges["Edge Conditions<br/>z3_br_edges"]
    Reach["Reaching Conditions<br/>z3_reach_conds"]
    BranchVars["Branch Variables<br/>z3_br_vars"]
    SwitchVars["Switch Variables<br/>z3_sw_vars"]
    
    CFG --> Edges
    Edges --> Reach
    Reach --> BranchVars
    Reach --> SwitchVars
```

The symbolic model maps:
- **Edge Conditions**: Each CFG edge to a Z3 expression representing when it's taken
- **Reaching Conditions**: Each basic block to a Z3 expression for its execution condition
- **Branch/Switch Variables**: Branch and switch instructions to symbolic variables

These symbolic conditions are later converted back to Clang AST expressions by `IRToASTVisitor::ConvertExpr` [lib/AST/IRToASTVisitor.cpp:64-154]().

**Sources:** [lib/AST/IRToASTVisitor.cpp:64-154]()

### Region Structuring

The `StructureRegion` algorithm recursively processes regions to generate structured statements:

```mermaid
graph TD
    Region["Region"]
    CheckLoop{"Is Loop?"}
    CheckSwitch{"Is Switch?"}
    CheckCond{"Is Conditional?"}
    LoopStmt["Generate Loop Statement"]
    SwitchStmt["Generate Switch Statement"]
    CondStmt["Generate If Statement"]
    SeqStmt["Generate Sequence"]
    BasicBlock["Process Basic Block"]
    
    Region --> CheckLoop
    CheckLoop -->|yes| LoopStmt
    CheckLoop -->|no| CheckSwitch
    CheckSwitch -->|yes| SwitchStmt
    CheckSwitch -->|no| CheckCond
    CheckCond -->|yes| CondStmt
    CheckCond -->|no| SeqStmt
    SeqStmt --> BasicBlock
```

For each region type:
- **Loops**: Create `clang::WhileStmt` or `clang::DoStmt` with body recursively structured
- **Switches**: Create `clang::SwitchStmt` with case statements for each successor
- **Conditionals**: Create `clang::IfStmt` with then/else branches
- **Sequences**: Recursively structure sub-regions
- **Basic Blocks**: Convert instructions to statements via `StmtGen`

**Sources:** Diagram 3 from high-level architecture

### Statement Generation

The `StmtGen` visitor [lib/AST/IRToASTVisitor.cpp:956-1067]() converts side-effecting LLVM instructions into Clang statements:

| LLVM Instruction | Clang Statement | Handler |
|------------------|-----------------|---------|
| `StoreInst` | Assignment or memcpy/memset | `visitStoreInst` [lib/AST/IRToASTVisitor.cpp:981-1017]() |
| `CallInst` | Call expression or assignment | `visitCallInst` [lib/AST/IRToASTVisitor.cpp:1019-1026]() |
| `ReturnInst` | Return statement | `visitReturnInst` [lib/AST/IRToASTVisitor.cpp:1028-1035]() |
| `AllocaInst` | Declaration statement | Pre-generated, returns null [lib/AST/IRToASTVisitor.cpp:1037-1041]() |
| Others | Assignment to temporary | `visitInstruction` [lib/AST/IRToASTVisitor.cpp:1060-1067]() |

The `ExprGen` visitor [lib/AST/IRToASTVisitor.cpp:28-944]() handles pure expressions for use within statements.

**Sources:** [lib/AST/IRToASTVisitor.cpp:956-1067](), [lib/AST/IRToASTVisitor.cpp:28-944]()

### Expression Generation

`ExprGen` converts LLVM instructions and values into Clang expressions:

```mermaid
graph TD
    Value["llvm::Value"]
    CheckConst{"Constant?"}
    CheckAlloca{"AllocaInst?"}
    CheckArg{"Argument?"}
    CheckInst{"Instruction?"}
    Const["CreateConstantExpr"]
    Alloca["CreateAddrOf(DeclRef)"]
    Arg["CreateDeclRef"]
    Inst["visit(instruction)"]
    
    Value --> CheckConst
    CheckConst -->|yes| Const
    CheckConst -->|no| CheckAlloca
    CheckAlloca -->|yes| Alloca
    CheckAlloca -->|no| CheckArg
    CheckArg -->|yes| Arg
    CheckArg -->|no| CheckInst
    CheckInst -->|yes| Inst
```

Key expression generation methods:

| LLVM Construct | Method | Clang Output |
|----------------|--------|--------------|
| Constants | `CreateConstantExpr` [lib/AST/IRToASTVisitor.cpp:222-245]() | Literals, string literals, global references |
| Binary ops | `visitBinaryOperator` [lib/AST/IRToASTVisitor.cpp:672-752]() | Binary operators with sign casting |
| Comparisons | `visitCmpInst` [lib/AST/IRToASTVisitor.cpp:754-864]() | Comparison operators or builtin calls |
| Casts | `visitCastInst` [lib/AST/IRToASTVisitor.cpp:866-918]() | C-style casts |
| GEP | `visitGetElementPtrInst` [lib/AST/IRToASTVisitor.cpp:520-615]() | Array subscripts and field access |
| Calls | `visitCallInst` [lib/AST/IRToASTVisitor.cpp:475-518]() | Function calls |
| Loads | `visitLoadInst` [lib/AST/IRToASTVisitor.cpp:664-670]() | Pointer dereferences |

**Sources:** [lib/AST/IRToASTVisitor.cpp:222-944]()

## Phase 4: AST Refinement

After initial AST generation, the decompilation pipeline applies multiple refinement passes in three iterative loops. The `CompositeASTPass` class manages collections of passes that run until a fixpoint is reached.

### Initial Cleanup Pass

The first pass runs once (not in a loop) to perform basic cleanup:

```mermaid
graph LR
    AST["Generated AST"]
    DeadStmt["DeadStmtElim"]
    Rename["LocalDeclRenamer"]
    Fields["StructFieldRenamer"]
    Output["Cleaned AST"]
    
    AST --> DeadStmt
    DeadStmt --> Rename
    Rename --> Fields
    Fields --> Output
```

1. **DeadStmtElim**: Removes unreachable statements
2. **LocalDeclRenamer**: Restores original variable names from debug info
3. **StructFieldRenamer**: Restores original struct field names from DWARF types

**Sources:** [lib/Decompiler.cpp:101-109]()

### Conditional Refinement Loop

The conditional refinement loop [lib/Decompiler.cpp:111-124]() iterates until no changes occur:

```mermaid
graph TD
    Start["Conditional Refinement Loop"]
    Z3["Z3CondSimplify<br/>Simplify conditions with Z3"]
    Nested["NestedCondProp<br/>Propagate nested conditionals"]
    Scope["NestedScopeCombine<br/>Merge nested scopes"]
    Cond["CondBasedRefine<br/>Refine based on conditions"]
    Reach["ReachBasedRefine<br/>Refine based on reachability"]
    Changed{"Changes made?"}
    Output["Refined AST"]
    
    Start --> Z3
    Z3 --> Nested
    Nested --> Scope
    Scope --> Cond
    Cond --> Reach
    Reach --> Changed
    Changed -->|yes| Z3
    Changed -->|no| Output
```

This loop focuses on improving conditional statements and removing redundant branches. The passes work synergistically:
- **Z3CondSimplify** uses symbolic reasoning to simplify boolean expressions
- **NestedCondProp** eliminates redundant nested conditionals
- **NestedScopeCombine** merges adjacent compound statements
- **CondBasedRefine** restructures control flow based on condition analysis
- **ReachBasedRefine** removes unreachable code paths

**Sources:** [lib/Decompiler.cpp:111-124]()

### Loop Refinement Loop

The loop refinement pass [lib/Decompiler.cpp:126-136]() focuses on recovering loop structures:

```mermaid
graph TD
    Start["Loop Refinement Loop"]
    Loop["LoopRefine<br/>Identify and structure loops"]
    Nested["NestedCondProp<br/>Simplify loop conditions"]
    Scope["NestedScopeCombine<br/>Clean up loop bodies"]
    Changed{"Changes made?"}
    Output["Loop-Refined AST"]
    
    Start --> Loop
    Loop --> Nested
    Nested --> Scope
    Scope --> Changed
    Changed -->|yes| Loop
    Changed -->|no| Output
```

The `LoopRefine` pass identifies while and do-while loops, extracts loop conditions, and structures loop bodies. The supporting passes clean up the resulting structure.

**Sources:** [lib/Decompiler.cpp:126-136]()

### Final Scope Cleanup Loop

The final cleanup loop [lib/Decompiler.cpp:138-148]() performs one more round of condition simplification and scope merging:

```mermaid
graph TD
    Start["Scope Cleanup Loop"]
    Z3["Z3CondSimplify"]
    Nested["NestedCondProp"]
    Scope["NestedScopeCombine"]
    Changed{"Changes made?"}
    Output["Cleaned AST"]
    
    Start --> Z3
    Z3 --> Nested
    Nested --> Scope
    Scope --> Changed
    Changed -->|yes| Z3
    Changed -->|no| Output
```

This ensures all simplifications discovered during loop refinement are fully applied.

**Sources:** [lib/Decompiler.cpp:138-148]()

### Expression Combination Pass

The final pass runs once to combine expressions:

```mermaid
graph LR
    AST["Refined AST"]
    Materialize["MaterializeConds<br/>Convert condition variables to expressions"]
    Combine["ExprCombine<br/>Merge assignments into expressions"]
    Output["Final AST"]
    
    AST --> Materialize
    Materialize --> Combine
    Combine --> Output
```

1. **MaterializeConds**: Converts condition variables back into inline expressions
2. **ExprCombine**: Merges assignments into compound expressions where legal

This produces more idiomatic C code by reducing the number of temporary variables.

**Sources:** [lib/Decompiler.cpp:150-155]()

## Phase 5: Output Generation

The final phase packages the results into a `DecompilationResult`:

```mermaid
graph TD
    Context["DecompilationContext"]
    Result["DecompilationResult"]
    AST["ast: unique_ptr<ASTUnit>"]
    Module["module: unique_ptr<Module>"]
    StmtProv["stmt_provenance_map<br/>llvm::Value → clang::Stmt"]
    ValueDecl["value_to_decl_map<br/>llvm::Value → clang::Decl"]
    TypeDecl["type_to_decl_map<br/>llvm::Type → clang::Decl"]
    UseExpr["expr_use_map<br/>clang::Expr → llvm::Use"]
    
    Context --> Result
    Result --> AST
    Result --> Module
    Result --> StmtProv
    Result --> ValueDecl
    Result --> TypeDecl
    Result --> UseExpr
```

The result contains:
- **ast**: The complete Clang AST ready for code generation
- **module**: The transformed LLVM module
- **Provenance maps**: Bidirectional mappings between IR and AST for analysis

These mappings enable tools to correlate source locations in generated C code back to the original bitcode, supporting features like cross-referencing in `rellic-xref`.

**Sources:** [lib/Decompiler.cpp:157-167]()

## Error Handling

The decompilation pipeline uses exception-based error handling:

```mermaid
graph TD
    Try["try { Decompile }"]
    Success["Return Result<DecompilationResult>"]
    Catch["catch(Exception& ex)"]
    Error["Return Result<DecompilationError>"]
    
    Try -->|success| Success
    Try -->|exception| Catch
    Catch --> Error
```

When an error occurs, the pipeline catches `rellic::Exception` and returns a `DecompilationError` containing:
- **message**: Error description from exception
- **module**: The LLVM module at the point of failure (for debugging)

This allows callers to handle errors gracefully without losing context about what was being decompiled.

**Sources:** [lib/Decompiler.cpp:169-174]()

## ASTBuilder Utilities

Throughout the pipeline, the `ASTBuilder` class [include/rellic/AST/ASTBuilder.h:22-318]() provides factory methods for creating Clang AST nodes:

| Category | Key Methods | Purpose |
|----------|-------------|---------|
| Literals | `CreateIntLit`, `CreateFPLit`, `CreateStrLit` | Create constant expressions |
| Declarations | `CreateVarDecl`, `CreateFunctionDecl`, `CreateFieldDecl` | Create declaration nodes |
| Expressions | `CreateBinaryOp`, `CreateUnaryOp`, `CreateCall` | Create expression nodes |
| Statements | `CreateIf`, `CreateWhile`, `CreateReturn` | Create statement nodes |
| Types | `GetLeastIntTypeForBitWidth`, `GetLeastRealTypeForBitWidth` | Type inference |

The `ASTBuilder` uses Clang's `Sema` class to ensure all created nodes are semantically valid and properly type-checked.

**Sources:** [include/rellic/AST/ASTBuilder.h:22-318](), [lib/AST/ASTBuilder.cpp:90-552]()

## DecompilationContext

The `DecompilationContext` maintains state throughout decompilation:

```mermaid
graph TD
    Context["DecompilationContext"]
    AST["ast: ASTBuilder"]
    TypeProv["type_provider: TypeProvider"]
    ValueDecls["value_decls<br/>llvm::Value → clang::ValueDecl"]
    TypeDecls["type_decls<br/>llvm::Type → clang::Decl"]
    Z3Maps["Z3 mapping tables"]
    Provenance["Provenance maps"]
    
    Context --> AST
    Context --> TypeProv
    Context --> ValueDecls
    Context --> TypeDecls
    Context --> Z3Maps
    Context --> Provenance
```

Key state maintained:
- **value_decls**: Maps LLVM values (variables, functions) to their Clang declarations
- **type_decls**: Maps LLVM types to Clang type declarations (structs, enums)
- **Z3 tables**: Maps control flow constructs to symbolic variables
- **stmt_provenance**: Maps LLVM instructions to generated statements
- **use_provenance**: Maps Clang expressions to LLVM uses

This centralized context enables passes to query and update mappings consistently.

**Sources:** Files reference context passing throughout

## Summary

The decompilation pipeline transforms LLVM bitcode to C source through five phases:

1. **Preprocessing**: Normalizes LLVM IR (PHI removal, array conversion)
2. **Debug Collection**: Extracts type and naming information
3. **AST Generation**: Converts IR to initial Clang AST using control flow analysis and Z3 modeling
4. **Refinement**: Applies iterative passes to improve code quality
5. **Output**: Packages results with provenance information

The pipeline maintains bidirectional mappings between LLVM IR and Clang AST throughout, enabling precise provenance tracking for tools and debugging.

---

# Page: IR to AST Translation

# IR to AST Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/angha_1k_test_settings.json](ci/angha_1k_test_settings.json)
- [include/rellic/AST/ASTBuilder.h](include/rellic/AST/ASTBuilder.h)
- [include/rellic/AST/GenerateAST.h](include/rellic/AST/GenerateAST.h)
- [include/rellic/AST/IRToASTVisitor.h](include/rellic/AST/IRToASTVisitor.h)
- [lib/AST/ASTBuilder.cpp](lib/AST/ASTBuilder.cpp)
- [lib/AST/GenerateAST.cpp](lib/AST/GenerateAST.cpp)
- [lib/AST/IRToASTVisitor.cpp](lib/AST/IRToASTVisitor.cpp)

</details>



## Purpose and Scope

The IR to AST Translation subsystem converts LLVM IR (Intermediate Representation) into a Clang Abstract Syntax Tree (AST) representation. This phase transforms low-level, register-based IR instructions into high-level C language constructs including expressions, statements, control flow structures (if, while, switch), and compound statements. The translation performs control flow analysis to recover structured programming constructs from the control flow graph.

For information about the overall decompilation pipeline, see [Decompilation Pipeline](#3.1). For details on subsequent optimization of the generated AST, see [AST Refinement Passes](#3.3).

## Architecture Overview

The IR to AST translation consists of three primary components that work together to transform LLVM IR into structured C code:

```mermaid
graph TB
    subgraph "LLVM IR Input"
        MODULE[llvm::Module]
        FUNC[llvm::Function]
        BB[llvm::BasicBlock]
        INST[llvm::Instruction]
    end
    
    subgraph "Translation Orchestration"
        GENAST[GenerateAST<br/>lib/AST/GenerateAST.cpp]
        IRVISITOR[IRToASTVisitor<br/>lib/AST/IRToASTVisitor.cpp]
    end
    
    subgraph "Visitor Components"
        EXPRGEN[ExprGen<br/>Expression Translation]
        STMTGEN[StmtGen<br/>Statement Translation]
    end
    
    subgraph "AST Construction"
        ASTBUILDER[ASTBuilder<br/>lib/AST/ASTBuilder.cpp]
        CLANGAST[clang::Stmt<br/>clang::Expr<br/>clang::Decl]
    end
    
    subgraph "Analysis Infrastructure"
        DOMTREE[llvm::DominatorTree]
        REGIONS[llvm::RegionInfo]
        LOOPS[llvm::LoopInfo]
        Z3CTX[z3::context<br/>Condition Modeling]
    end
    
    MODULE --> GENAST
    FUNC --> GENAST
    GENAST --> IRVISITOR
    GENAST --> DOMTREE
    GENAST --> REGIONS
    GENAST --> LOOPS
    GENAST --> Z3CTX
    
    IRVISITOR --> EXPRGEN
    IRVISITOR --> STMTGEN
    
    BB --> STMTGEN
    INST --> EXPRGEN
    
    EXPRGEN --> ASTBUILDER
    STMTGEN --> ASTBUILDER
    ASTBUILDER --> CLANGAST
    
    Z3CTX --> GENAST
```

**Figure 1: IR to AST Translation Architecture**

The translation process operates in two phases:
1. **Module-level processing**: Creates global variable and function declarations
2. **Function-level processing**: Analyzes control flow, computes reaching conditions, and recursively structures regions into AST nodes

Sources: [lib/AST/GenerateAST.cpp:542-663](), [lib/AST/IRToASTVisitor.cpp:1-62]()

## Core Components

### GenerateAST Pass

The `GenerateAST` class serves as the main orchestrator for the translation process. It implements both module-level and function-level LLVM analysis passes.

| Component | Responsibility | Key Data Structures |
|-----------|---------------|---------------------|
| `GenerateAST` | Coordinates translation, manages region structuring | `region_stmts`, `block_stmts`, `rpo_walk` |
| Control Flow Analysis | Computes dominance, regions, loops | `domtree`, `regions`, `loops` |
| Z3 Condition Modeling | Creates symbolic expressions for branch/switch conditions | `z3_br_edges`, `z3_sw_vars`, `z3_edges` |
| Reaching Conditions | Computes conditions under which each block executes | `reaching_conds` |

**Module-Level Processing** [lib/AST/GenerateAST.cpp:542-553]():
- Visits all functions to create `clang::FunctionDecl` declarations
- Visits all global variables to create `clang::VarDecl` declarations

**Function-Level Processing** [lib/AST/GenerateAST.cpp:555-644]():
- Computes control flow analyses (dominator tree, regions, loops)
- Iteratively computes reaching conditions for all basic blocks
- Recursively structures regions into compound statements
- Creates function definition with parameters and body

Sources: [lib/AST/GenerateAST.cpp:539-665](), [include/rellic/AST/GenerateAST.h:25-88]()

### IRToASTVisitor

The `IRToASTVisitor` class coordinates the translation of individual IR constructs into AST nodes. It delegates to specialized visitor classes for expressions and statements.

```mermaid
graph LR
    IRVISITOR[IRToASTVisitor]
    EXPRGEN[ExprGen]
    STMTGEN[StmtGen]
    
    IRVISITOR --> EXPRGEN
    IRVISITOR --> STMTGEN
    
    EXPRGEN --> VISITGEP["visitGetElementPtrInst"]
    EXPRGEN --> VISITCALL["visitCallInst"]
    EXPRGEN --> VISITLOAD["visitLoadInst"]
    EXPRGEN --> VISITBINOP["visitBinaryOperator"]
    EXPRGEN --> VISITCMP["visitCmpInst"]
    EXPRGEN --> VISITCAST["visitCastInst"]
    
    STMTGEN --> VISITSTORE["visitStoreInst"]
    STMTGEN --> VISITCALLSTMT["visitCallInst"]
    STMTGEN --> VISITRET["visitReturnInst"]
    STMTGEN --> VISITALLOCA["visitAllocaInst"]
```

**Figure 2: IRToASTVisitor Component Structure**

The visitor provides these key public methods [include/rellic/AST/IRToASTVisitor.h:28-46]():
- `VisitGlobalVar()` - Creates global variable declarations
- `VisitFunctionDecl()` - Creates function declarations and local variable declarations
- `VisitBasicBlock()` - Converts instructions in a basic block to statements
- `CreateOperandExpr()` - Converts LLVM operands to Clang expressions
- `ConvertExpr()` - Converts Z3 symbolic expressions to Clang expressions

Sources: [lib/AST/IRToASTVisitor.cpp:1069-1070](), [include/rellic/AST/IRToASTVisitor.h:28-48]()

### ExprGen Visitor

The `ExprGen` class inherits from `llvm::InstVisitor` and translates LLVM instructions into Clang expressions. It handles instructions that produce values without side effects.

**Key Translation Methods**:

| LLVM Instruction | Clang Expression | Method |
|------------------|------------------|--------|
| `GetElementPtrInst` | Array subscript, field access | `visitGetElementPtrInst` |
| `LoadInst` | Dereference expression | `visitLoadInst` |
| `BinaryOperator` | Binary operator (add, sub, etc.) | `visitBinaryOperator` |
| `CmpInst` | Comparison operator | `visitCmpInst` |
| `CastInst` | C-style cast | `visitCastInst` |
| `CallInst` | Function call expression | `visitCallInst` |
| `SelectInst` | Conditional operator `?:` | `visitSelectInst` |
| `ExtractValueInst` | Structure/array element access | `visitExtractValueInst` |

Example translation [lib/AST/IRToASTVisitor.cpp:520-615]():
- `GetElementPtrInst` with array index → `ast.CreateArraySub(base, idx)`
- `GetElementPtrInst` with struct field → `ast.CreateDot(base, field)`
- Multiple GEP indices processed iteratively to build nested accesses

Sources: [lib/AST/IRToASTVisitor.cpp:28-944]()

### StmtGen Visitor

The `StmtGen` class translates LLVM instructions that have side effects into Clang statements. It works closely with `ExprGen` to convert operands into expressions.

```mermaid
graph TD
    STORE[llvm::StoreInst] --> ASSIGN["ast.CreateAssign<br/>or memcpy/memset"]
    CALL[llvm::CallInst] --> CALLSTMT["Optional assignment<br/>if result is used"]
    RET[llvm::ReturnInst] --> RETURN["ast.CreateReturn"]
    ALLOCA[llvm::AllocaInst] --> NULL["nullptr<br/>already declared"]
    BR[llvm::BranchInst] --> NULLBR["nullptr<br/>control flow handled"]
    SW[llvm::SwitchInst] --> NULLSW["nullptr<br/>control flow handled"]
```

**Figure 3: Statement Generation Logic**

The `visitStoreInst` method [lib/AST/IRToASTVisitor.cpp:981-1017]() handles special cases:
- Scalar stores become assignments: `*ptr = value`
- Array stores become `__builtin_memcpy` or `__builtin_memset` calls
- Pointer type casting applied to ensure type correctness

Sources: [lib/AST/IRToASTVisitor.cpp:956-1067]()

### ASTBuilder

The `ASTBuilder` class provides a high-level interface for constructing Clang AST nodes. It wraps the Clang Sema API to ensure type-correct AST construction.

**Construction Categories**:

| Category | Methods | Examples |
|----------|---------|----------|
| Literals | `CreateIntLit`, `CreateFPLit`, `CreateStrLit` | Integer, floating-point, string literals |
| Declarations | `CreateVarDecl`, `CreateFunctionDecl`, `CreateFieldDecl` | Variables, functions, struct fields |
| Expressions | `CreateBinaryOp`, `CreateUnaryOp`, `CreateCall` | Operators, function calls |
| Statements | `CreateIf`, `CreateWhile`, `CreateCompoundStmt` | Control flow statements |
| Type Helpers | `GetLeastIntTypeForBitWidth`, `GetLeastRealTypeForBitWidth` | Type inference |

The builder automatically handles operator precedence and inserts parentheses when necessary [lib/AST/ASTBuilder.cpp:332-365]().

Sources: [lib/AST/ASTBuilder.cpp:90-553](), [include/rellic/AST/ASTBuilder.h:22-318]()

## Control Flow Analysis

The translation relies on LLVM's control flow analysis infrastructure to understand program structure before generating AST nodes.

```mermaid
graph TB
    subgraph "LLVM Analysis Passes"
        DT[DominatorTreeAnalysis]
        RI[RegionInfoAnalysis]
        LA[LoopAnalysis]
    end
    
    subgraph "Analysis Results"
        DOMTREE[llvm::DominatorTree<br/>Block dominance relations]
        REGIONS[llvm::RegionInfo<br/>Single-entry single-exit regions]
        LOOPS[llvm::LoopInfo<br/>Natural loop identification]
    end
    
    subgraph "Rellic Usage"
        EDGECOND[Edge Conditions<br/>GetOrCreateEdgeCond]
        REACHCOND[Reaching Conditions<br/>CreateReachingCond]
        STRUCTURE[Region Structuring<br/>StructureRegion]
    end
    
    DT --> DOMTREE
    RI --> REGIONS
    LA --> LOOPS
    
    DOMTREE --> REACHCOND
    REGIONS --> STRUCTURE
    LOOPS --> STRUCTURE
    
    EDGECOND --> REACHCOND
    REACHCOND --> STRUCTURE
```

**Figure 4: Control Flow Analysis Dependencies**

### Dominator Tree

The dominator tree (`llvm::DominatorTree`) identifies which blocks must execute before others. Used in:
- Reaching condition computation [lib/AST/GenerateAST.cpp:282-312]()
- Loop successor refinement [lib/AST/GenerateAST.cpp:352-398]()

### Region Analysis

Region analysis (`llvm::RegionInfo`) identifies single-entry single-exit (SESE) regions in the control flow graph. Each region is recursively structured:

```mermaid
graph TD
    FUNC[Function Entry] --> TOP[Top-Level Region]
    TOP --> SUB1[Subregion 1<br/>Acyclic]
    TOP --> SUB2[Subregion 2<br/>Cyclic Loop]
    TOP --> SUB3[Subregion 3<br/>Switch]
    SUB2 --> NESTED[Nested Subregion]
```

**Figure 5: Hierarchical Region Structure**

The `StructureRegion` method [lib/AST/GenerateAST.cpp:515-535]() dispatches to specialized handlers:
- **Switch regions**: Direct `SwitchInst` at entry → `StructureSwitchRegion`
- **Cyclic regions**: Loop header at entry → `StructureCyclicRegion`
- **Acyclic regions**: No loops → `StructureAcyclicRegion`

Sources: [lib/AST/GenerateAST.cpp:515-535]()

### Loop Analysis

Loop analysis (`llvm::LoopInfo`) identifies natural loops. The `RefineLoopSuccessors` method [lib/AST/GenerateAST.cpp:352-398]() refines loop membership:

1. Start with initial loop blocks from `llvm::Loop`
2. Start with exit blocks as initial successors
3. Iteratively add blocks to loop if all predecessors are members
4. Continue until a single successor remains (the loop exit)

This refinement handles cases where LLVM's loop analysis is conservative and misses some loop members.

Sources: [lib/AST/GenerateAST.cpp:352-398]()

## Z3 Symbolic Condition Modeling

The translation uses Z3 to model branch and switch conditions symbolically. This enables precise tracking of execution conditions throughout the function.

### Branch Condition Modeling

For conditional branches, Z3 boolean variables represent when the branch is taken [lib/AST/GenerateAST.cpp:147-174]():

```
if (constant condition):
    edge_expr = z3.bool_val(constant == desired_direction)
else if (taking branch):
    edge_expr = z3.bool_const("h" + hash(inst))  // new variable
else (not taking branch):
    edge_expr = !(edge_expr_for_taking)
```

The mapping is stored in `dec_ctx.z3_br_edges` keyed by `{BranchInst*, bool}`.

### Switch Condition Modeling

Switch instructions use integer variables for better simplification [lib/AST/GenerateAST.cpp:176-215]():

```
switch_var = z3.int_const("h" + hash(inst))

for each case with value V at index I:
    case_expr = (switch_var == I)
    
default case:
    default_expr = AND(!(case_expr) for all cases)
```

The `IRToASTVisitor::ConvertExpr` method [lib/AST/IRToASTVisitor.cpp:64-154]() converts Z3 expressions back to Clang expressions by:
1. Recognizing switch equality patterns `(VAR == CONST)`
2. Looking up the `SwitchInst` via `dec_ctx.z3_sw_vars_inv`
3. Finding the corresponding case and generating `ast.CreateEQ(operand, case_value)`

Sources: [lib/AST/GenerateAST.cpp:140-272](), [lib/AST/IRToASTVisitor.cpp:64-154]()

### Edge Conditions

The `GetOrCreateEdgeCond` method [lib/AST/GenerateAST.cpp:217-272]() creates conditions for CFG edges:

| Terminator Type | Edge Condition |
|-----------------|----------------|
| Unconditional branch | `true` |
| Conditional branch | Branch variable or its negation |
| Switch to case | OR of all case expressions leading to that successor |
| Switch to default | AND of negations of all other cases |

### Reaching Conditions

Reaching conditions represent the constraints under which a basic block executes [lib/AST/GenerateAST.cpp:274-312]():

```
reaching_cond[block] = OR(
    reaching_cond[pred] AND edge_cond(pred, block)
    for each predecessor pred
)
```

Computed iteratively until fixpoint because of cyclic dependencies [lib/AST/GenerateAST.cpp:601-606]():
```cpp
do {
    reaching_conds_changed = false;
    for (auto block : rpo_walk) {
        CreateReachingCond(block);
    }
} while (reaching_conds_changed);
```

Sources: [lib/AST/GenerateAST.cpp:274-312](), [lib/AST/GenerateAST.cpp:601-606]()

## Region Structuring

After computing reaching conditions, regions are recursively structured into compound statements. The process operates in post-order on the region tree.

```mermaid
graph TB
    STRUCTURE[StructureRegion<br/>lib/AST/GenerateAST.cpp:515-535]
    
    SWITCH{Is switch<br/>at entry?}
    CYCLIC{Is entry a<br/>loop header?}
    
    SWITCHREG[StructureSwitchRegion<br/>469-513]
    CYCLICREG[StructureCyclicRegion<br/>406-467]
    ACYCLICREG[StructureAcyclicRegion<br/>400-404]
    
    STRUCTURE --> SWITCH
    SWITCH -->|Yes| SWITCHREG
    SWITCH -->|No| CYCLIC
    CYCLIC -->|Yes| CYCLICREG
    CYCLIC -->|No| ACYCLICREG
```

**Figure 6: Region Structuring Decision Flow**

### Acyclic Region Structuring

The simplest case [lib/AST/GenerateAST.cpp:400-404]():

1. Generate statements for each block/subregion via `CreateRegionStmts`
2. Wrap each statement in `if (marker_expr)` gated by reaching condition
3. Return compound statement containing all gated blocks

The marker expression is a placeholder replaced during refinement passes.

### Cyclic Region Structuring

Loop regions require more complex handling [lib/AST/GenerateAST.cpp:406-467]():

1. Identify the loop using `region->outermostLoopInRegion(loops, entry)`
2. Refine loop members and successors via `RefineLoopSuccessors`
3. Separate region statements into loop body and epilogue
4. Identify exit edges from loop members to successors
5. Insert `break` statements for each exit edge:
   ```cpp
   if (reaching_cond[from] && edge_cond(from, to)) { break; }
   ```
6. Wrap loop body in `while (true) { ... }`
7. Append epilogue statements after the loop

### Switch Region Structuring

Optimized handling for switch instructions [lib/AST/GenerateAST.cpp:469-513]():

1. Generate statements for switch entry block
2. Create `clang::SwitchStmt` with switch operand as condition
3. For each case value:
   - Generate statements for case successor block
   - Create `clang::CaseStmt` with case value
   - Add `break` statement
4. Generate default case if not exiting region
5. Return compound with entry statements and switch

This produces cleaner code than gating with reaching conditions.

Sources: [lib/AST/GenerateAST.cpp:400-535]()

## Expression Translation

The `ExprGen` visitor handles translation of LLVM values into Clang expressions.

### Operand Translation

The `CreateOperandExpr` method [lib/AST/IRToASTVisitor.cpp:331-399]() handles different operand types:

```mermaid
graph TD
    OPERAND[llvm::Use]
    
    CONSTANT{Is Constant?}
    ALLOCA{Is AllocaInst?}
    ARG{Is Argument?}
    INST{Is Instruction?}
    
    CONSTEXPR[CreateConstantExpr<br/>Handle globals, literals]
    ADDROF["CreateRef + CreateAddrOf<br/>Take address of variable"]
    BYVAL{Has byval<br/>attribute?}
    DECLREF[CreateRef<br/>Variable reference]
    TEMPPTR[Create temp pointer<br/>for byval semantics]
    HASDECL{Has associated<br/>VarDecl?}
    VISIT[visit instruction<br/>Generate inline expr]
    
    OPERAND --> CONSTANT
    CONSTANT -->|Yes| CONSTEXPR
    CONSTANT -->|No| ALLOCA
    ALLOCA -->|Yes| ADDROF
    ALLOCA -->|No| ARG
    ARG -->|Yes| BYVAL
    BYVAL -->|Yes| TEMPPTR
    BYVAL -->|No| DECLREF
    ARG -->|No| INST
    INST -->|Yes| HASDECL
    HASDECL -->|Yes| DECLREF
    HASDECL -->|No| VISIT
```

**Figure 7: Operand Expression Generation**

### Constant Translation

Constants are translated recursively [lib/AST/IRToASTVisitor.cpp:222-244]():

| Constant Type | Translation |
|---------------|-------------|
| `GlobalVariable` (string) | `ast.CreateStrLit(string_data)` |
| `GlobalVariable` (other) | Create declaration, return `&variable` |
| `ConstantExpr` | Convert to instruction, visit, delete instruction |
| `GlobalAlias` | Recursively translate aliasee |
| `ConstantInt` | `ast.CreateIntLit(value)` |
| `ConstantFP` | `ast.CreateFPLit(value)` |
| `ConstantPointerNull` | `ast.CreateNull()` |
| `ConstantDataArray` | `ast.CreateStrLit(data)` or `ast.CreateInitList(elements)` |
| `ConstantStruct` | `ast.CreateInitList(fields)` |

Sources: [lib/AST/IRToASTVisitor.cpp:222-324]()

### GetElementPtr Translation

`GetElementPtrInst` requires iterative processing of indices [lib/AST/IRToASTVisitor.cpp:520-615]():

1. Start with base pointer operand
2. Cast to correct pointer type
3. For each index:
   - **Pointer type**: `base = base[idx]`
   - **Array type**: `base = base[idx]`
   - **Struct type**: `base = base.field_N` (constant index required)
   - **Vector type**: Cast to element pointer, then subscript
4. Return `&base` (address of final indexed element)

Special case for string literals [lib/AST/IRToASTVisitor.cpp:526-555]():
- Pattern: `gep @string, 0, 0`
- Returns string literal directly instead of address computation

### Call Translation

Function calls require handling of parameter attributes [lib/AST/IRToASTVisitor.cpp:475-518]():

```cpp
// For each argument
for (i = 0; i < arg_size; ++i) {
    auto opnd = CreateOperandExpr(inst.getArgOperandUse(i));
    
    // Handle byval parameters: dereference the pointer
    if (inst.getParamAttr(i, llvm::Attribute::ByVal)) {
        auto ptr_type = getPointerType(inst.getParamByValType(i));
        opnd = CreateDeref(CreateCStyleCast(ptr_type, opnd));
    }
    
    args.push_back(opnd);
}
```

Callee handling:
- **Function pointer**: Direct call via `ast.CreateCall(fdecl, args)`
- **Type mismatch**: Cast function pointer to call signature type
- **Inline asm**: Treat as function call to inline asm declaration

Sources: [lib/AST/IRToASTVisitor.cpp:475-518]()

### Binary Operator Translation

Binary operators require sign-awareness [lib/AST/IRToASTVisitor.cpp:672-752]():

| LLVM Operator | Clang Operator | Sign Handling |
|---------------|----------------|---------------|
| `LShr` | `>>` | Cast to unsigned |
| `AShr` | `>>` | Cast to signed |
| `UDiv`, `URem` | `/`, `%` | Cast to unsigned |
| `SDiv`, `SRem` | `/`, `%` | Cast to signed |
| `And` (i1) | `&&` | Logical |
| `And` (other) | `&` | Bitwise |
| `Or` (i1) | `\|\|` | Logical |
| `Or` (other) | `\|` | Bitwise |

Sources: [lib/AST/IRToASTVisitor.cpp:672-752]()

### Comparison Translation

Comparison instructions map to operators or builtin functions [lib/AST/IRToASTVisitor.cpp:754-864]():

**Ordered comparisons** → Standard operators:
- `ICMP_SGT`, `ICMP_UGT`, `FCMP_OGT` → `>`
- `ICMP_SLT`, `ICMP_ULT`, `FCMP_OLT` → `<`
- `ICMP_EQ`, `FCMP_OEQ` → `==`

**Unordered comparisons** → Builtin functions:
- `FCMP_UGT` → `__builtin_isgreater(lhs, rhs)`
- `FCMP_ULT` → `__builtin_isless(lhs, rhs)`
- `FCMP_UNE` → `__builtin_islessgreater(lhs, rhs)`
- `FCMP_UNO` → `__builtin_isunordered(lhs, rhs)`

Sources: [lib/AST/IRToASTVisitor.cpp:754-864]()

## Statement Translation

The `StmtGen` visitor converts side-effecting instructions into statements.

### Store Instruction Translation

Store instructions become assignments or memory operations [lib/AST/IRToASTVisitor.cpp:981-1017]():

```cpp
if (value_type->isArrayTy()) {
    // Cannot assign arrays, use memcpy/memset
    if (value is zero) {
        return __builtin_memset(ptr, 0, size);
    } else {
        return __builtin_memcpy(ptr, value, size);
    }
} else {
    // Scalar assignment
    return *ptr = value;
}
```

The pointer operand is cast to ensure correct type before dereferencing.

### Call Instruction Translation

Call instructions may or may not require assignments [lib/AST/IRToASTVisitor.cpp:1019-1026]():

```cpp
if (inst has associated VarDecl) {
    // Result is used: create assignment
    return var = call_expr;
} else {
    // Result unused: return call as statement
    return call_expr;
}
```

The decision is made during `VisitFunctionDecl` when analyzing which instruction results require local variables.

Sources: [lib/AST/IRToASTVisitor.cpp:981-1067]()

## Function Declaration Processing

The `VisitFunctionDecl` method [lib/AST/IRToASTVisitor.cpp:1078-1224]() performs several critical tasks:

### Local Variable Declaration

Analyzes which values require local variable declarations:

1. **Alloca instructions**: Always become local variables [lib/AST/IRToASTVisitor.cpp:1104-1119]()
2. **Used call results**: If result is used by other instructions [lib/AST/IRToASTVisitor.cpp:1125-1149]()
3. **Used non-alloca instructions**: If result is used multiple times [lib/AST/IRToASTVisitor.cpp:1151-1173]()

Variables are added to the function's declaration context and will be declared at function entry.

### Parameter Declaration

Function parameters are created as `clang::ParmVarDecl` [lib/AST/IRToASTVisitor.cpp:1081-1102]():
- Name derived from LLVM argument name or auto-generated
- Type obtained from `TypeProvider` to handle struct-by-value
- Parameters attached to function declaration via `setParams()`

### Inline Assembly Handling

Inline assembly blocks are treated as function declarations [lib/AST/IRToASTVisitor.cpp:1192-1224]():
```cpp
// Create function type matching inline asm signature
auto asm_type = getFunctionType(return_type, param_types);

// Create function declaration
auto asm_decl = CreateFunctionDecl(
    tudecl, asm_type,
    "asm_" + hash(inline_asm)
);
```

This allows inline asm to be called like a normal function in the generated AST.

Sources: [lib/AST/IRToASTVisitor.cpp:1078-1224]()

## Global Variable Processing

The `VisitGlobalVar` method [lib/AST/IRToASTVisitor.cpp:156-190]() creates global variable declarations:

1. Skip metadata-only globals [lib/AST/IRToASTVisitor.cpp:165-168]()
2. Get type from `TypeProvider`
3. Generate name (use LLVM name or auto-generate `gvarN`)
4. Create `clang::VarDecl` and add to translation unit
5. If global has initializer:
   - Create initializer expression via `CreateConstantExpr`
   - Set as variable initializer

String global variables receive special handling in `CreateConstantExpr` [lib/AST/IRToASTVisitor.cpp:192-220]():
- Detect pattern: `i8` array with null terminator
- Return string literal instead of array initializer

Sources: [lib/AST/IRToASTVisitor.cpp:156-190]()

## Integration with Decompilation Context

The translation maintains state in `DecompilationContext`:

| Field | Purpose |
|-------|---------|
| `value_decls` | Maps `llvm::Value*` to `clang::ValueDecl*` |
| `type_decls` | Maps `llvm::Type*` to `clang::TypeDecl*` |
| `temp_decls` | Maps `llvm::Argument*` to temporary pointer variables (byval) |
| `z3_ctx` | Z3 context for symbolic expressions |
| `z3_exprs` | Vector of Z3 expressions indexed by unsigned ID |
| `z3_br_edges` | Maps branch edges to Z3 expression indices |
| `z3_sw_vars` | Maps switch instructions to Z3 variable indices |
| `z3_edges` | Maps CFG edges to Z3 condition indices |
| `reaching_conds` | Maps basic blocks to reaching condition indices |
| `conds` | Maps `clang::IfStmt*` to Z3 condition indices (for later refinement) |
| `use_provenance` | Maps `clang::Expr*` to `llvm::Use*` (provenance tracking) |
| `marker_expr` | Placeholder condition for `if` statements (replaced in refinement) |

The `marker_expr` is a special boolean literal that serves as a placeholder. AST refinement passes use `dec_ctx.conds` to replace marker expressions with actual conditions derived from Z3 simplification.

Sources: [include/rellic/AST/Util.h]() (referenced but not provided), [lib/AST/IRToASTVisitor.cpp:64-154]()

## Summary

The IR to AST Translation subsystem performs a sophisticated multi-phase transformation:

1. **Analysis**: Compute control flow information (dominators, regions, loops)
2. **Condition Modeling**: Create Z3 symbolic expressions for branch/switch conditions
3. **Reaching Conditions**: Iteratively compute execution conditions for each block
4. **Region Structuring**: Recursively structure regions into control flow constructs
5. **Value Translation**: Convert LLVM instructions to Clang expressions/statements
6. **AST Construction**: Build type-correct Clang AST using ASTBuilder

The result is a complete Clang AST with placeholder conditions that will be refined by subsequent passes to produce readable C code.

Sources: [lib/AST/GenerateAST.cpp:539-665](), [lib/AST/IRToASTVisitor.cpp:1-1224](), [lib/AST/ASTBuilder.cpp:90-553]()

---

# Page: AST Refinement Passes

# AST Refinement Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rellic/AST/Util.h](include/rellic/AST/Util.h)
- [lib/AST/ExprCombine.cpp](lib/AST/ExprCombine.cpp)
- [lib/AST/Util.cpp](lib/AST/Util.cpp)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/xref/README.md](tools/xref/README.md)
- [tools/xref/www/index.html](tools/xref/www/index.html)

</details>



## Overview

AST Refinement Passes form a critical component in Rellic's decompilation pipeline, transforming the initially generated C Abstract Syntax Tree (AST) into a more readable and maintainable form. These passes apply various transformations that aim to recover higher-level programming constructs, simplify conditions, eliminate dead code, and optimize control flow structures.

For information about how LLVM IR is initially translated to C AST before these refinement passes are applied, see [Core Decompilation Engine](#2.1).

## Pass Hierarchy

Rellic organizes AST refinement passes into a class hierarchy with two primary categories: direct `ASTPass` implementations and `TransformVisitor`-based passes.

```mermaid
classDiagram
    class ASTPass {
        <<abstract>>
        +Run()
        #RunImpl()
    }
    
    class TransformVisitor {
        <<abstract>>
        -substitutions
        +RunImpl()
        +VisitStmt()
    }
    
    ASTPass <|-- TransformVisitor
    ASTPass <|-- Z3CondSimplify
    ASTPass <|-- DeadStmtElim
    
    TransformVisitor <|-- CondBasedRefine
    TransformVisitor <|-- ReachBasedRefine
    TransformVisitor <|-- LoopRefine
    TransformVisitor <|-- NestedCondProp
    
    class CondBasedRefine {
        +VisitCompoundStmt()
    }
    
    class ReachBasedRefine {
        +VisitCompoundStmt()
    }
    
    class LoopRefine {
        +VisitWhileStmt()
    }
    
    class NestedCondProp {
        +VisitIfStmt()
        +VisitCompoundStmt()
    }
    
    class Z3CondSimplify {
        +RunImpl()
    }
    
    class DeadStmtElim {
        +VisitIfStmt()
        +VisitCompoundStmt()
    }
```

Sources: [lib/AST/LoopRefine.cpp](), [lib/AST/NestedCondProp.cpp](), [lib/AST/CondBasedRefine.cpp](), [lib/AST/ReachBasedRefine.cpp](), [lib/AST/Z3CondSimplify.cpp](), [lib/AST/DeadStmtElim.cpp]()

## Refinement Pipeline

The AST refinement passes are applied sequentially to improve the quality of the decompiled code. Each pass addresses specific aspects of the AST structure.

```mermaid
flowchart LR
    Initial["Initial C AST"] --> Dead["DeadStmtElim
    - Remove empty if bodies
    - Remove expressions with no side effects"]
    
    Dead --> CondBased["CondBasedRefine
    - Transform consecutive if/else with same/inverse conditions
    - Create proper if-else structures"]
    
    CondBased --> ReachBased["ReachBasedRefine
    - Create if-else-if chains
    - Join disjoint conditions"]
    
    ReachBased --> LoopRef["LoopRefine
    - Transform infinite loops with breaks
    - Create while, do-while structures"]
    
    LoopRef --> Z3Cond["Z3CondSimplify
    - Simplify complex conditions
    - Remove redundant terms"]
    
    Z3Cond --> NestedCond["NestedCondProp
    - Propagate conditions to nested statements
    - Simplify redundant checks"]
    
    NestedCond --> Refined["Refined C AST"]
```

Sources: [lib/AST/DeadStmtElim.cpp](), [lib/AST/CondBasedRefine.cpp](), [lib/AST/ReachBasedRefine.cpp](), [lib/AST/LoopRefine.cpp](), [lib/AST/Z3CondSimplify.cpp](), [lib/AST/NestedCondProp.cpp]()

## Individual Passes

### DeadStmtElim

The `DeadStmtElim` pass eliminates dead code from the AST:

- Removes if statements with empty bodies
- Removes if statements with provably false conditions 
- Eliminates expressions with no side effects
- Removes null statements

```mermaid
flowchart TB
    subgraph "Before"
        B1["if(0) { foo(); }"]
        B2["{ x + 2; // No side effect
        bar(); }"]
    end
    
    subgraph "After"
        A1["// Removed completely"]
        A2["{ bar(); }"]
    end
    
    B1 --> A1
    B2 --> A2
```

Sources: [lib/AST/DeadStmtElim.cpp:15-63]()

### CondBasedRefine

The `CondBasedRefine` pass restructures consecutive if statements based on their conditions:

1. For consecutive if statements with identical conditions:
   ```
   if(a) { X1; } else { Y1; }
   if(a) { X2; } else { Y2; }
   ```
   becomes
   ```
   if(a) { X1; X2; } else { Y1; Y2; }
   ```

2. For consecutive if statements with opposite conditions:
   ```
   if(a) { X1; } else { Y1; }
   if(!a) { X2; } else { Y2; }
   ```
   becomes
   ```
   if(a) { X1; Y2; } else { Y1; X2; }
   ```

Sources: [lib/AST/CondBasedRefine.cpp:18-121]()

### ReachBasedRefine

The `ReachBasedRefine` pass restructures sequences of mutually exclusive if statements into if-else-if chains:

```
if(cond1 && !cond2 && !cond3) {
  body1;
}
if(cond2 && !cond1 && !cond3) {
  body2;
}
if(cond3 && !cond1 && !cond2) {
  body3;
}
```

transforms into:

```
if(cond1) {
  body1;
} else if(cond2) {
  body2;
} else if(cond3) {
  body3;
}
```

The pass analyzes the conditions to ensure they are mutually exclusive and to check if they collectively cover all possibilities.

Sources: [lib/AST/ReachBasedRefine.cpp:18-140](), [include/rellic/AST/ReachBasedRefine.h:14-49]()

### LoopRefine

The `LoopRefine` pass applies rule-based transformations to improve loop structures, particularly focusing on converting `while(1)` loops with conditional breaks into more idiomatic loop constructs.

| Rule | Transformation |
|------|----------------|
| WhileRule | `while(1) { if(cond) { break; } ... }` → `while(!cond) { ... }` |
| DoWhileRule | `while(1) { ... if(cond) { break; } }` → `do { ... } while(!cond)` |
| ElseWhileRule | `while(1) { if(cond) { ... } else { break; } ... }` → `while(cond) { ... }` |
| ElseDoWhileRule | `while(1) { ... if(cond) { ... } else { break; } }` → `do { ... } while(cond)` |
| LoopToSeq | Transforms loops with early exit conditions into sequential code |

The pass implements multiple specialized inference rules to handle various loop patterns commonly found in decompiled code.

```mermaid
flowchart LR
    subgraph "Inference Rules"
        CondToSeqRule
        CondToSeqNegRule
        NestedDoWhileRule
        LoopToSeq
        WhileRule
        DoWhileRule
        ElseWhileRule
        ElseDoWhileRule
    end
    
    subgraph "LoopRefine Pass"
        VisitWhileStmt --> ApplyFirstMatchingRule
        ApplyFirstMatchingRule --> Rules["Inference Rules"]
    end
    
    Rules --> "Transformed Loops"
```

Sources: [lib/AST/LoopRefine.cpp:23-427]()

### Z3CondSimplify

The `Z3CondSimplify` pass leverages the Z3 theorem prover to simplify condition expressions in the AST. It:

- Simplifies complex boolean expressions
- Removes redundant terms
- Identifies tautologies and contradictions
- Reduces the complexity of control flow conditions

The pass processes each Z3 expression in the decompilation context using Z3's simplification algorithms.

Sources: [lib/AST/Z3CondSimplify.cpp:18-29](), [include/rellic/AST/Z3CondSimplify.h:17-30]()

### NestedCondProp

The `NestedCondProp` pass propagates conditions through nested statements to simplify redundant condition checks:

1. Propagating conditions to nested statements:
   ```
   if(a) {
     if(a && b) {
       foo();
     }
   }
   ```
   becomes
   ```
   if(a) {
     if(b) {
       foo();
     }
   }
   ```

2. Propagating loop conditions to subsequent statements:
   ```
   while(a) {
     foo();
   }
   if(a) {
     bar();
   }
   ```
   becomes
   ```
   while(a) {
     foo();
   }
   if(true) {
     bar();
   }
   ```

The pass maintains a set of known expression values (`KnownExprs`) as it traverses the AST, applying these known values to simplify conditions in nested code regions.

Sources: [lib/AST/NestedCondProp.cpp:21-205](), [include/rellic/AST/NestedCondProp.h:15-60]()

## Pass Interaction and Integration

AST Refinement Passes interact closely with each other and are applied in a specific sequence to maximize their effectiveness in improving code readability.

```mermaid
graph TD
    subgraph "Core Decompilation Engine"
        IR_to_AST["IR to AST Translation"] --> Initial_AST["Initial C AST"]
    end
    
    subgraph "AST Refinement System"
        Initial_AST --> Pass_Manager["AST Pass Execution"]
        
        Pass_Manager --> DeadStmtElim["DeadStmtElim"]
        DeadStmtElim --> CondBasedRefine["CondBasedRefine"]
        CondBasedRefine --> ReachBasedRefine["ReachBasedRefine"]
        ReachBasedRefine --> LoopRefine["LoopRefine"]
        LoopRefine --> Z3CondSimplify["Z3CondSimplify"]
        Z3CondSimplify --> NestedCondProp["NestedCondProp"]
        
        Z3_Solver["Z3 Theorem Prover"] -.- Z3CondSimplify
        Z3_Solver -.- CondBasedRefine
        Z3_Solver -.- ReachBasedRefine
    end
    
    NestedCondProp --> Refined_AST["Refined C AST"]
    
    subgraph "DecompilationContext"
        AST_Context["AST Context"]
        Z3_Expressions["Z3 Expressions"]
        Condition_Mapping["Condition Mapping"]
    end
    
    AST_Context <--> Pass_Manager
    Z3_Expressions <--> Pass_Manager
    Condition_Mapping <--> Pass_Manager
```

Sources: [lib/AST/LoopRefine.cpp](), [lib/AST/NestedCondProp.cpp](), [lib/AST/CondBasedRefine.cpp](), [lib/AST/ReachBasedRefine.cpp](), [lib/AST/Z3CondSimplify.cpp](), [lib/AST/DeadStmtElim.cpp]()

## Key Components

### TransformVisitor

The `TransformVisitor` class is a fundamental building block for many AST passes. It:

- Provides a mechanism to collect substitutions while traversing the AST
- Applies collected substitutions after traversal is complete
- Serves as the base class for complex transformation passes

Most transformation-oriented passes inherit from this class to leverage its substitution mechanism.

### InferenceRule (in LoopRefine)

The `InferenceRule` pattern in `LoopRefine` provides a flexible mechanism for defining transformations:

- Each rule defines a pattern to match in the AST
- Rules specify how to transform matched patterns
- Rules are tried in sequence until one matches
- The `ApplyFirstMatchingRule` function orchestrates this process

This approach allows for declarative definition of complex transformations.

### DecompilationContext

All passes operate on a shared `DecompilationContext` that contains:

- AST context from Clang
- Z3 expressions corresponding to conditions
- Mappings between AST nodes and their conditions
- AST builder for creating new nodes

This context enables passes to share information and coordinate their transformations.

## Conclusion

AST Refinement Passes are a critical part of Rellic's decompilation pipeline, transforming raw AST structures into more readable and maintainable C code. Each pass addresses specific aspects of code structure, working together to recover high-level programming constructs from the lower-level representation. The passes make extensive use of pattern matching, symbolic reasoning (via Z3), and targeted transformations to achieve their goals.

---

# Page: Type Recovery

# Type Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rellic/BC/Util.h](include/rellic/BC/Util.h)
- [lib/AST/StructGenerator.cpp](lib/AST/StructGenerator.cpp)
- [lib/BC/Util.cpp](lib/BC/Util.cpp)
- [lib/Decompiler.cpp](lib/Decompiler.cpp)
- [tools/headergen/HeaderGen.cpp](tools/headergen/HeaderGen.cpp)

</details>



Type Recovery is the subsystem responsible for reconstructing C/C++ type declarations from DWARF debug information embedded in LLVM bitcode. This process converts LLVM's debug metadata (`DIType` hierarchy) into Clang AST type nodes (`QualType` and `Decl` objects), enabling accurate type representations in decompiled C source code.

This page covers the type reconstruction pipeline, struct/union layout calculation, and type mapping. For information about AST construction after types are recovered, see [IR to AST Translation](#3.2). For generating standalone header files from recovered types, see [rellic-headergen](#4.4).

## Type Recovery Architecture

The type recovery system is centered around the `StructGenerator` class, which performs depth-first traversal of DWARF type hierarchies to build corresponding Clang AST type declarations.

```mermaid
graph TB
    subgraph "Input: LLVM Module with Debug Info"
        MODULE["llvm::Module"]
        DITYPES["DIType Hierarchy"]
        DICOMP["DICompositeType<br/>(structs, unions, enums, arrays)"]
        DIDER["DIDerivedType<br/>(pointers, typedefs, const/volatile)"]
        DIBASIC["DIBasicType<br/>(int, float, char, etc)"]
        DISUB["DISubroutineType<br/>(function types)"]
    end
    
    subgraph "Debug Info Collection"
        DIC["DebugInfoCollector"]
        DICVISIT["visit(Module)"]
        TYPELIST["GetTypes()"]
        SUBPROGLIST["GetSubprograms()"]
    end
    
    subgraph "Type Construction: StructGenerator"
        STRUCTGEN["StructGenerator"]
        
        BUILDTYPE["BuildType(DIType*)"]
        BUILDCOMP["BuildComposite(DICompositeType*)"]
        BUILDDER["BuildDerived(DIDerivedType*)"]
        BUILDBASIC["BuildBasic(DIBasicType*)"]
        BUILDSUB["BuildSubroutine(DISubroutineType*)"]
        
        VISITTYPE["VisitType(DIType*)"]
        GETRECORDDECL["GetRecordDecl(DICompositeType*)"]
        GETENUMDECL["GetEnumDecl(DICompositeType*)"]
    end
    
    subgraph "Struct/Union Layout"
        GETFIELDS["GetFields(DICompositeType*)"]
        VISITFIELDS["VisitFields(RecordDecl*, DICompositeType*)"]
        CHECKOFFSETS["CheckOffsets()"]
        CREATEPADDING["CreatePadding()"]
        DEFINESTRUCT["DefineStruct(DICompositeType*)"]
        DEFINEUNION["DefineUnion(DICompositeType*)"]
    end
    
    subgraph "Output: Clang AST Types"
        QTYPE["clang::QualType"]
        RECORDDECL["clang::RecordDecl<br/>(struct/union/class)"]
        ENUMDECL["clang::EnumDecl"]
        TYPEDEFDECL["clang::TypedefDecl"]
        FIELDDECL["clang::FieldDecl[]"]
    end
    
    MODULE --> DIC
    DITYPES --> DIC
    DIC --> DICVISIT
    DICVISIT --> TYPELIST
    DICVISIT --> SUBPROGLIST
    
    TYPELIST --> VISITTYPE
    VISITTYPE --> BUILDTYPE
    
    BUILDTYPE --> BUILDCOMP
    BUILDTYPE --> BUILDDER
    BUILDTYPE --> BUILDBASIC
    BUILDTYPE --> BUILDSUB
    
    DICOMP --> BUILDCOMP
    DIDER --> BUILDDER
    DIBASIC --> BUILDBASIC
    DISUB --> BUILDSUB
    
    BUILDCOMP --> GETRECORDDECL
    BUILDCOMP --> GETENUMDECL
    GETRECORDDECL --> DEFINESTRUCT
    GETRECORDDECL --> DEFINEUNION
    
    DEFINESTRUCT --> GETFIELDS
    DEFINEUNION --> GETFIELDS
    GETFIELDS --> VISITFIELDS
    VISITFIELDS --> CHECKOFFSETS
    VISITFIELDS --> CREATEPADDING
    
    BUILDTYPE --> QTYPE
    DEFINESTRUCT --> RECORDDECL
    DEFINEUNION --> RECORDDECL
    GETENUMDECL --> ENUMDECL
    BUILDDER --> TYPEDEFDECL
    VISITFIELDS --> FIELDDECL
    
    RECORDDECL --> QTYPE
    ENUMDECL --> QTYPE
    TYPEDEFDECL --> QTYPE
    
    style STRUCTGEN fill:#f9f9f9,stroke:#333,stroke-width:3px
    style BUILDTYPE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [lib/AST/StructGenerator.cpp:30-50](), [lib/AST/DebugInfoCollector.h](), [lib/Decompiler.cpp:78-79]()

## DWARF Debug Information Processing

DWARF debug information is extracted from the LLVM module using the `DebugInfoCollector` class, which visits all debug metadata nodes and categorizes them by type.

### Debug Info Collection Workflow

```mermaid
graph LR
    subgraph "DebugInfoCollector::visit"
        VISIT_START["visit(llvm::Module&)"]
        VISIT_GLOBALS["Visit Global Variables"]
        VISIT_FUNCS["Visit Functions"]
        VISIT_ALLOCS["Visit Allocas"]
        VISIT_CALLS["Visit llvm.dbg.* calls"]
    end
    
    subgraph "Collected Metadata"
        IR2NAME["IRToNameMap<br/>(llvm::Value* → string)"]
        IR2TYPE["IRTypeToDITypeMap<br/>(llvm::Type* → DIType*)"]
        TYPES["std::vector<DIType*>"]
        SUBPROGS["std::vector<DISubprogram*>"]
    end
    
    VISIT_START --> VISIT_GLOBALS
    VISIT_START --> VISIT_FUNCS
    VISIT_FUNCS --> VISIT_ALLOCS
    VISIT_FUNCS --> VISIT_CALLS
    
    VISIT_GLOBALS --> IR2NAME
    VISIT_GLOBALS --> TYPES
    VISIT_FUNCS --> SUBPROGS
    VISIT_ALLOCS --> IR2NAME
    VISIT_ALLOCS --> IR2TYPE
    VISIT_CALLS --> IR2NAME
    
    style VISIT_START fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [lib/Decompiler.cpp:78-79](), [lib/Decompiler.cpp:105-108]()

The collected metadata is used in two ways:
1. **Type declarations**: The `DIType*` vector is passed to `StructGenerator::GenerateDecls()` to create forward declarations and definitions
2. **Variable/field naming**: The `IRToNameMap` and `IRTypeToDITypeMap` are used by refinement passes (`LocalDeclRenamer`, `StructFieldRenamer`) to assign meaningful names

## Type Construction Pipeline

Type construction follows a recursive traversal pattern where complex types reference simpler base types. The `BuildType()` method serves as the main dispatcher.

### Type Hierarchy Dispatch

| DWARF Type Class | Handler Method | Output Clang Type |
|------------------|----------------|-------------------|
| `DICompositeType` | `BuildComposite()` | `RecordType`, `EnumType`, `ConstantArrayType` |
| `DIDerivedType` | `BuildDerived()` | `PointerType`, `TypedefType`, qualified types |
| `DIBasicType` | `BuildBasic()` | `IntType`, `FloatType`, `CharType` |
| `DISubroutineType` | `BuildSubroutine()` | `FunctionProtoType` |

**Sources:** [lib/AST/StructGenerator.cpp:30-50]()

### Basic Type Construction

The `BuildBasic()` method handles primitive types by mapping DWARF encodings to Clang builtin types:

```mermaid
graph TD
    BUILDBASIC["BuildBasic(DIBasicType*, sizeHint)"]
    
    CHECK_UNSPEC{"Tag == DW_TAG_unspecified_type?"}
    CHECK_SIZE{"sizeHint > 0?"}
    VOID_PTR["Return VoidPtrTy"]
    INT_SIZE["Return IntTypeForBitwidth(sizeHint)"]
    
    CHECK_ENCODING{"Encoding"}
    FLOAT["DW_ATE_float"]
    INTEGER["DW_ATE_signed/unsigned"]
    
    GET_SIZE["b_size = getSizeInBits()<br/>or sizeHint or CharSize"]
    GET_REAL["getRealTypeForBitwidth(b_size)"]
    CHECK_CHAR{"size == CharSize &&<br/>signed == CharSigned?"}
    RET_CHAR["Return CharTy"]
    RET_INT["Return IntTypeForBitwidth(b_size, signed)"]
    
    BUILDBASIC --> CHECK_UNSPEC
    CHECK_UNSPEC -->|Yes| CHECK_SIZE
    CHECK_SIZE -->|No| VOID_PTR
    CHECK_SIZE -->|Yes| INT_SIZE
    
    CHECK_UNSPEC -->|No| CHECK_ENCODING
    CHECK_ENCODING --> FLOAT
    CHECK_ENCODING --> INTEGER
    
    FLOAT --> GET_SIZE
    GET_SIZE --> GET_REAL
    
    INTEGER --> GET_SIZE
    GET_SIZE --> CHECK_CHAR
    CHECK_CHAR -->|Yes| RET_CHAR
    CHECK_CHAR -->|No| RET_INT
    
    style BUILDBASIC fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [lib/AST/StructGenerator.cpp:376-414]()

### Derived Type Construction

The `BuildDerived()` method handles type qualifiers, pointers, and typedefs:

```mermaid
graph TB
    BUILDDER["BuildDerived(DIDerivedType*, sizeHint)"]
    
    DISPATCH{"Tag"}
    
    CONST["DW_TAG_const_type"]
    VOLATILE["DW_TAG_volatile_type"]
    RESTRICT["DW_TAG_restrict_type"]
    ATOMIC["DW_TAG_atomic_type"]
    POINTER["DW_TAG_pointer_type<br/>DW_TAG_reference_type<br/>DW_TAG_rvalue_reference_type<br/>DW_TAG_ptr_to_member_type"]
    TYPEDEF["DW_TAG_typedef"]
    
    GET_CONST["getConstType(BuildType(baseType))"]
    GET_VOLATILE["getVolatileType(BuildType(baseType))"]
    GET_RESTRICT["getRestrictType(BuildType(baseType))"]
    GET_ATOMIC["getAtomicType(BuildType(baseType))"]
    GET_POINTER["getPointerType(BuildType(baseType))"]
    
    CREATE_TYPEDEF["CreateTypedefDecl()<br/>with unique name"]
    CACHE_TYPEDEF["Cache in typedef_decls map"]
    GET_TYPEDEF["getTypedefType(TypedefDecl)"]
    
    BUILDDER --> DISPATCH
    
    DISPATCH --> CONST
    DISPATCH --> VOLATILE
    DISPATCH --> RESTRICT
    DISPATCH --> ATOMIC
    DISPATCH --> POINTER
    DISPATCH --> TYPEDEF
    
    CONST --> GET_CONST
    VOLATILE --> GET_VOLATILE
    RESTRICT --> GET_RESTRICT
    ATOMIC --> GET_ATOMIC
    POINTER --> GET_POINTER
    
    TYPEDEF --> CREATE_TYPEDEF
    CREATE_TYPEDEF --> CACHE_TYPEDEF
    CACHE_TYPEDEF --> GET_TYPEDEF
    
    style BUILDDER fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [lib/AST/StructGenerator.cpp:342-374]()

Note that typedefs are cached in the `typedef_decls` map to ensure each typedef is created only once, even if referenced multiple times.

## Struct and Union Layout

The most complex aspect of type recovery is reconstructing aggregate type layouts with correct field offsets and padding. Rellic handles both packed and non-packed structs, as well as bitfields.

### Layout Strategy Overview

```mermaid
graph TB
    START["DefineStruct/DefineUnion(DICompositeType*)"]
    
    GET_FIELDS["GetFields() - Extract fields with offsets"]
    CREATE_TEST["Create test_decl with non-packed layout"]
    CHECK_LAYOUT{"CheckOffsets(fields, test_layout)<br/>&&<br/>layout_size == expected_size?"}
    
    DEFINE_NONPACKED["DefineNonPackedStruct()"]
    COMPLETE_NP["completeDefinition()"]
    
    ADD_PACKED_ATTR["addAttr(PackedAttr)"]
    ITERATE_FIELDS["For each field"]
    CHECK_PADDING{"current_offset < field_offset?"}
    ADD_PADDING["CreatePadding()<br/>Add padding FieldDecl"]
    ADD_FIELD["Add field FieldDecl<br/>(with optional BitWidth)"]
    CHECK_FINAL_PADDING{"current_size < expected_size?"}
    ADD_FINAL_PADDING["CreatePadding()<br/>Add final padding"]
    COMPLETE_P["completeDefinition()"]
    
    VERIFY_LAYOUT["Verify field offsets<br/>Verify total size"]
    
    START --> GET_FIELDS
    GET_FIELDS --> CREATE_TEST
    CREATE_TEST --> CHECK_LAYOUT
    
    CHECK_LAYOUT -->|Yes| DEFINE_NONPACKED
    DEFINE_NONPACKED --> COMPLETE_NP
    
    CHECK_LAYOUT -->|No| ADD_PACKED_ATTR
    ADD_PACKED_ATTR --> ITERATE_FIELDS
    ITERATE_FIELDS --> CHECK_PADDING
    CHECK_PADDING -->|Yes| ADD_PADDING
    CHECK_PADDING -->|No| ADD_FIELD
    ADD_PADDING --> ADD_FIELD
    ADD_FIELD --> ITERATE_FIELDS
    ITERATE_FIELDS --> CHECK_FINAL_PADDING
    CHECK_FINAL_PADDING -->|Yes| ADD_FINAL_PADDING
    CHECK_FINAL_PADDING -->|No| COMPLETE_P
    ADD_FINAL_PADDING --> COMPLETE_P
    
    COMPLETE_NP --> VERIFY_LAYOUT
    COMPLETE_P --> VERIFY_LAYOUT
    
    style START fill:#f9f9f9,stroke:#333,stroke-width:2px
    style VERIFY_LAYOUT fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [lib/AST/StructGenerator.cpp:271-303](), [lib/AST/StructGenerator.cpp:162-268]()

### Field Extraction and Inheritance

The `GetFields()` function extracts all member fields from a `DICompositeType`, handling inheritance by recursively flattening base class fields:

**Field Extraction Logic:**
1. Iterate through `composite->getElements()`
2. Filter for `DIDerivedType` nodes with tag `DW_TAG_member` or `DW_TAG_inheritance`
3. Skip static members (check `FlagStaticMember`)
4. For inheritance nodes, recursively call `GetFields(GetBaseType(base))` and adjust offsets
5. Sort all fields by offset in bits

**Sources:** [lib/AST/StructGenerator.cpp:71-103]()

### Packed vs Non-Packed Determination

Rellic attempts to create non-packed structs when possible for better readability. The algorithm:

1. Create a test struct with natural (non-packed) layout
2. Complete the definition to allow Clang to compute field offsets
3. Compare computed offsets with DWARF-specified offsets
4. Compare computed size with DWARF-specified size
5. If all match → use non-packed layout
6. Otherwise → add `PackedAttr` and manually insert padding

**Sources:** [lib/AST/StructGenerator.cpp:179-214]()

### Padding Insertion

When a packed struct requires explicit padding, the `CreatePadding()` function generates synthetic padding fields:

| Padding Requirement | Field Type | Notes |
|---------------------|------------|-------|
| Multiple of 8 bits | `char[N]` array | N = bits / 8 |
| Not multiple of 8 | `long long` bitfield | Bitfield with exact bit width |

**Sources:** [lib/AST/StructGenerator.cpp:111-125]()

Example padding scenarios:

```mermaid
graph LR
    subgraph "Example: 24-bit gap"
        GAP24["24 bits needed"]
        RESULT24["char padding_0[3]"]
        GAP24 --> RESULT24
    end
    
    subgraph "Example: 13-bit gap"
        GAP13["13 bits needed"]
        RESULT13["long long padding_1 : 13"]
        GAP13 --> RESULT13
    end
    
    subgraph "Example: final padding"
        GAPFINAL["struct ends at 96 bits<br/>DWARF expects 128 bits"]
        RESULTFINAL["char padding_2[4]"]
        GAPFINAL --> RESULTFINAL
    end
```

**Sources:** [lib/AST/StructGenerator.cpp:111-125]()

### Bitfield Handling

Bitfields are detected via the `FlagBitField` flag in `DIDerivedType`. When present, the field's `getSizeInBits()` is used as the bitfield width in the `FieldDecl`:

```mermaid
graph LR
    FIELD["DIDerivedType field"]
    CHECK{"Flags & FlagBitField?"}
    NORMAL["CreateFieldDecl(decl, type, name)"]
    BITFIELD["CreateFieldDecl(decl, type, name, getSizeInBits())"]
    
    FIELD --> CHECK
    CHECK -->|No| NORMAL
    CHECK -->|Yes| BITFIELD
```

**Sources:** [lib/AST/StructGenerator.cpp:244-247]()

## Type Mapping and Caching

The `StructGenerator` maintains several caches to ensure type identity and prevent duplicate definitions:

### Internal Type Caches

| Cache Map | Key | Value | Purpose |
|-----------|-----|-------|---------|
| `fwd_decl_records` | `DICompositeType*` | `RecordDecl*` | Maps composite types to their forward/complete declarations |
| `typedef_decls` | `DIDerivedType*` | `TypedefDecl*` | Caches typedef declarations |
| `enum_types` | `DICompositeType*` | `QualType` | Caches enum types |
| `visible_structs` | N/A | `std::unordered_set<string>` | Tracks used struct names |
| `visible_unions` | N/A | `std::unordered_set<string>` | Tracks used union names |
| `visible_enums` | N/A | `std::unordered_set<string>` | Tracks used enum names |
| `visible_tdefs` | N/A | `std::unordered_set<string>` | Tracks used typedef names |
| `visible_values` | N/A | `std::unordered_set<string>` | Tracks used enum constant names |

**Sources:** [lib/AST/StructGenerator.cpp:441-461](), [lib/AST/StructGenerator.cpp:463-505](), [lib/AST/StructGenerator.cpp:359-369]()

### Name Uniqueness

The `GetUniqueName()` method ensures all type names are unique within their namespace by appending numeric suffixes when conflicts occur:

```
"Point" → "Point"          (first occurrence)
"Point" → "Point_2"        (second occurrence)
"Point" → "Point_3"        (third occurrence)
"" → "anon"                (anonymous types)
"" → "anon_2"              (second anonymous type)
```

**Sources:** [lib/AST/StructGenerator.cpp:526-534]()

## Composite Type Processing

### Struct and Class Types

Both `DW_TAG_structure_type` and `DW_TAG_class_type` are treated as structs (classes lose their access specifiers):

```mermaid
graph TB
    COMPOSITE["BuildComposite(DICompositeType*)"]
    CHECK_TAG{"Tag"}
    
    STRUCT["DW_TAG_structure_type"]
    CLASS["DW_TAG_class_type"]
    UNION["DW_TAG_union_type"]
    ARRAY["DW_TAG_array_type"]
    ENUM["DW_TAG_enumeration_type"]
    
    GET_RECORD["GetRecordDecl()<br/>Create/retrieve forward decl"]
    RET_RECORD["Return RecordType"]
    
    BUILD_ARRAY["BuildArray()<br/>Create ConstantArrayType"]
    GET_ENUM["GetEnumDecl()<br/>Create EnumDecl or typedef"]
    
    COMPOSITE --> CHECK_TAG
    CHECK_TAG --> STRUCT
    CHECK_TAG --> CLASS
    CHECK_TAG --> UNION
    CHECK_TAG --> ARRAY
    CHECK_TAG --> ENUM
    
    STRUCT --> GET_RECORD
    CLASS --> GET_RECORD
    UNION --> GET_RECORD
    GET_RECORD --> RET_RECORD
    
    ARRAY --> BUILD_ARRAY
    ENUM --> GET_ENUM
    
    style COMPOSITE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [lib/AST/StructGenerator.cpp:507-524]()

### Array Types

Arrays are constructed by extracting the base type and subrange count from the `DICompositeType`:

1. Get base type via `getBaseType()`
2. Extract `DISubrange` from `getElements()[0]`
3. Get count from `subrange->getCount().get<ConstantInt*>()`
4. Return `getConstantArrayType(baseType, count, ...)`

**Sources:** [lib/AST/StructGenerator.cpp:332-340]()

### Enumeration Types

Enum handling depends on whether the underlying type is a standard integer type:

```mermaid
graph TB
    GET_ENUM["GetEnumDecl(DICompositeType*)"]
    BUILD_BASE["baseType = BuildType(getBaseType())"]
    CHECK_INT{"baseType == IntTy ||<br/>baseType == UnsignedIntTy?"}
    
    CREATE_ENUM["Create EnumDecl"]
    ADD_ENUMERATORS["For each DIEnumerator:<br/>CreateEnumConstantDecl()"]
    COMPLETE_ENUM["completeDefinition()"]
    RET_ENUM["Return EnumType"]
    
    CREATE_TYPEDEF["Create TypedefDecl<br/>for baseType"]
    CREATE_VARS["For each DIEnumerator:<br/>CreateVarDecl(static const)"]
    RET_TYPEDEF["Return TypedefType"]
    
    GET_ENUM --> BUILD_BASE
    BUILD_BASE --> CHECK_INT
    
    CHECK_INT -->|Yes| CREATE_ENUM
    CREATE_ENUM --> ADD_ENUMERATORS
    ADD_ENUMERATORS --> COMPLETE_ENUM
    COMPLETE_ENUM --> RET_ENUM
    
    CHECK_INT -->|No| CREATE_TYPEDEF
    CREATE_TYPEDEF --> CREATE_VARS
    CREATE_VARS --> RET_TYPEDEF
    
    style GET_ENUM fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [lib/AST/StructGenerator.cpp:463-505]()

Non-integer enums (e.g., `enum : uint64_t`) are represented as typedefs with static constant variables, since C doesn't support explicit enum base types.

## Integration with Decompilation Pipeline

Type recovery occurs early in the decompilation pipeline, immediately after LLVM module preprocessing:

```mermaid
graph TB
    subgraph "Decompilation Pipeline"
        LOAD["LoadModuleFromFile/Memory"]
        PREPROC["Preprocessing:<br/>RemovePHINodes (optional)<br/>LowerSwitches (optional)<br/>ConvertArrayArguments<br/>RemoveInsertValues"]
        
        DIC["DebugInfoCollector::visit(module)"]
        
        BUILD_AST_UNIT["buildASTFromCodeWithArgs()<br/>Initialize Clang ASTUnit"]
        
        CREATE_CTX["DecompilationContext(ast_unit)"]
        ADD_PROVIDERS["Add type_provider plugins"]
        
        GEN_AST["GenerateAST::run(module, ctx)"]
        
        RENAME_PASS["LocalDeclRenamer(IRToNameMap)<br/>StructFieldRenamer(IRTypeToDITypeMap)"]
        REFINE_PASS["AST Refinement Passes"]
    end
    
    LOAD --> PREPROC
    PREPROC --> DIC
    PREPROC --> BUILD_AST_UNIT
    
    BUILD_AST_UNIT --> CREATE_CTX
    CREATE_CTX --> ADD_PROVIDERS
    
    DIC --> RENAME_PASS
    
    ADD_PROVIDERS --> GEN_AST
    GEN_AST --> RENAME_PASS
    RENAME_PASS --> REFINE_PASS
    
    style DIC fill:#f9f9f9,stroke:#333,stroke-width:2px
    style GEN_AST fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [lib/Decompiler.cpp:63-109]()

### Type Provider System

The `DecompilationContext` maintains a `type_provider` that can be extended with additional type resolution strategies via the `additional_providers` option:

```mermaid
graph LR
    subgraph "Type Resolution"
        CTX["DecompilationContext"]
        PROVIDER["type_provider"]
        
        DEFAULT["Default DWARF Provider"]
        CUSTOM1["Custom Provider 1"]
        CUSTOM2["Custom Provider 2"]
    end
    
    CTX --> PROVIDER
    PROVIDER --> DEFAULT
    PROVIDER --> CUSTOM1
    PROVIDER --> CUSTOM2
```

**Sources:** [lib/Decompiler.cpp:93-95]()

This extensibility allows users to inject custom type resolution logic for binaries with incomplete or non-standard debug information.

### Type Information Flow

```mermaid
graph TB
    subgraph "Debug Info Sources"
        MODULE_META["llvm::Module<br/>Debug Metadata"]
        FUNC_META["Function DISubprograms"]
        VAR_META["Variable DILocalVariables"]
        TYPE_META["DIType Hierarchy"]
    end
    
    subgraph "Collection Phase"
        DIC["DebugInfoCollector"]
        IR2NAME["IRToNameMap"]
        IR2TYPE["IRTypeToDITypeMap"]
        TYPES["vector<DIType*>"]
    end
    
    subgraph "Type Recovery Phase"
        STRUCTGEN["StructGenerator"]
        VISIT["VisitType() recursion"]
        BUILD["BuildType() dispatch"]
        FWD_DECLS["Forward Declarations"]
        DEFINITIONS["Complete Definitions"]
    end
    
    subgraph "Usage in AST Generation"
        IRTOAST["IRToASTVisitor"]
        DECLGEN["Declaration Generation"]
        TYPECONV["Type Conversions"]
    end
    
    subgraph "Usage in Refinement"
        LOCALRENAMER["LocalDeclRenamer"]
        FIELDRENAMER["StructFieldRenamer"]
    end
    
    MODULE_META --> DIC
    FUNC_META --> DIC
    VAR_META --> DIC
    TYPE_META --> DIC
    
    DIC --> IR2NAME
    DIC --> IR2TYPE
    DIC --> TYPES
    
    TYPES --> STRUCTGEN
    STRUCTGEN --> VISIT
    VISIT --> BUILD
    BUILD --> FWD_DECLS
    FWD_DECLS --> DEFINITIONS
    
    DEFINITIONS --> IRTOAST
    IRTOAST --> DECLGEN
    IRTOAST --> TYPECONV
    
    IR2NAME --> LOCALRENAMER
    IR2TYPE --> FIELDRENAMER
    
    style STRUCTGEN fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DIC fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [lib/Decompiler.cpp:78-109](), [lib/AST/StructGenerator.cpp:536-594]()

## Header Generation Use Case

The type recovery system can be used standalone to generate C/C++ header files from bitcode, implemented in the `rellic-headergen` tool:

```mermaid
graph TB
    INPUT["Input: LLVM Bitcode"]
    LOAD["LoadModuleFromFile()"]
    
    DIC["DebugInfoCollector"]
    VISIT["dic->visit(module)"]
    
    GET_TYPES["dic->GetTypes()"]
    GET_SUBPROGS["dic->GetSubprograms()"]
    
    BUILD_AST["buildASTFromCodeWithArgs()"]
    
    STRUCTGEN["StructGenerator(ast_unit)"]
    SUBGEN["SubprogramGenerator(ast_unit, strctgen)"]
    
    GEN_DECLS["strctgen.GenerateDecls(types)"]
    GEN_FUNCS["For each subprogram:<br/>subgen.VisitSubprogram()"]
    
    PRINT["TranslationUnitDecl->print(output)"]
    OUTPUT["Output: C Header File"]
    
    INPUT --> LOAD
    LOAD --> DIC
    DIC --> VISIT
    VISIT --> GET_TYPES
    VISIT --> GET_SUBPROGS
    
    LOAD --> BUILD_AST
    BUILD_AST --> STRUCTGEN
    BUILD_AST --> SUBGEN
    
    GET_TYPES --> GEN_DECLS
    GET_SUBPROGS --> GEN_FUNCS
    
    STRUCTGEN --> GEN_DECLS
    STRUCTGEN --> SUBGEN
    
    GEN_DECLS --> PRINT
    GEN_FUNCS --> PRINT
    PRINT --> OUTPUT
    
    style STRUCTGEN fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DIC fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [tools/headergen/HeaderGen.cpp:62-121]()

The header generation workflow demonstrates that type recovery is a self-contained subsystem that can operate independently of the full decompilation pipeline, requiring only the `DebugInfoCollector` and `StructGenerator` components.

## Handling Edge Cases

### Forward Declarations

When a struct is marked with `FlagFwdDecl`, Rellic creates a minimal definition with padding to match the expected size:

**Sources:** [lib/AST/StructGenerator.cpp:278-283]()

### Anonymous Types

Types without names are assigned the name `"anon"` with numeric suffixes for uniqueness:

**Sources:** [lib/AST/StructGenerator.cpp:528]()

### Size Hint Propagation

Some DWARF types (like `DW_TAG_unspecified_type`) may lack size information. The `sizeHint` parameter is threaded through the type construction call chain to provide context-specific sizing:

**Sources:** [lib/AST/StructGenerator.cpp:30](), [lib/AST/StructGenerator.cpp:376-389]()

### Struct Accessor Generation

The `GetAccessor()` method enables field access by bit offset, supporting complex scenarios like unions and nested structs:

**Sources:** [lib/AST/StructGenerator.cpp:600-629]()

This is particularly useful when translating LLVM `extractvalue` instructions that operate on aggregate types by index.

---

# Page: Tools

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/decomp/Decomp.cpp](tools/decomp/Decomp.cpp)
- [tools/repl/Repl.cpp](tools/repl/Repl.cpp)
- [tools/xref/README.md](tools/xref/README.md)
- [tools/xref/Xref.cpp](tools/xref/Xref.cpp)
- [tools/xref/www/index.html](tools/xref/www/index.html)

</details>



Rellic provides multiple user-facing tools that expose the core decompilation engine through different interfaces. These tools range from batch command-line utilities to interactive exploration environments, each optimized for specific workflows. This page provides an overview of the tool ecosystem; detailed documentation for each tool is available in the subsections.

## Tool Architecture

All Rellic tools share a common architecture: they link against the core `rellic` library and provide different interfaces for accessing the decompilation functionality.

**Tool Architecture Diagram**

```mermaid
graph TB
    subgraph "Batch Tools"
        DECOMP["rellic-decomp<br/>CLI decompiler"]
        HEADERGEN["rellic-headergen<br/>Header extractor"]
        DEC2HEX["rellic-dec2hex<br/>Hex converter"]
    end
    
    subgraph "Interactive Tools"
        XREF["rellic-xref<br/>Web interface<br/>(httplib server)"]
        REPL["rellic-repl<br/>Command shell<br/>(linenoise)"]
    end
    
    subgraph "Integration"
        IDA["ida-rellic.py<br/>IDA Pro plugin"]
    end
    
    subgraph "Core Library"
        LIBRELLIC["librellic<br/>Decompiler.cpp<br/>GenerateAST<br/>ASTPass framework"]
    end
    
    DECOMP --> LIBRELLIC
    HEADERGEN --> LIBRELLIC
    DEC2HEX --> LIBRELLIC
    XREF --> LIBRELLIC
    REPL --> LIBRELLIC
    IDA --> DECOMP
    
    subgraph "Dependencies"
        GFLAGS["gflags<br/>CLI parsing"]
        GLOG["glog<br/>Logging"]
        HTTPLIB["cpp-httplib<br/>HTTP server"]
        LINENOISE["linenoise<br/>REPL interface"]
    end
    
    DECOMP --> GFLAGS
    DECOMP --> GLOG
    HEADERGEN --> GFLAGS
    HEADERGEN --> GLOG
    DEC2HEX --> GFLAGS
    DEC2HEX --> GLOG
    XREF --> GFLAGS
    XREF --> GLOG
    XREF --> HTTPLIB
    REPL --> GFLAGS
    REPL --> GLOG
    REPL --> LINENOISE
```

Sources: [tools/CMakeLists.txt:9-157](), [tools/decomp/Decomp.cpp:1-137](), [tools/xref/Xref.cpp:1-878](), [tools/repl/Repl.cpp:1-538](), [tools/headergen/HeaderGen.cpp:1-121]()

## Tool Comparison

The following table summarizes the key characteristics of each tool:

| Tool | Interface | Use Case | Pass Control | Output Format |
|------|-----------|----------|--------------|---------------|
| `rellic-decomp` | CLI (batch) | Automated decompilation pipelines | Limited (flags) | C source file |
| `rellic-xref` | Web UI | Interactive exploration, visual cross-referencing | Full (selective application) | HTML with bidirectional highlighting |
| `rellic-repl` | Command shell | Incremental experimentation, debugging passes | Full (selective application) | Terminal output with diff support |
| `rellic-headergen` | CLI (batch) | Extract C headers from bitcode | N/A (fixed pipeline) | C header file |
| `ida-rellic.py` | IDA plugin | In-context decompilation within IDA Pro | Limited (uses default chain) | IDA output window |
| `rellic-dec2hex` | CLI (utility) | Decimal to hex conversion | N/A | Hex output |

Sources: [tools/decomp/Decomp.cpp:26-33](), [tools/xref/Xref.cpp:69-72](), [tools/repl/Repl.cpp:178-205](), [tools/headergen/HeaderGen.cpp:27-30]()

## Batch Processing Tools

### rellic-decomp

The primary batch decompilation tool for automated workflows. It implements a complete decompilation pipeline from bitcode to C source in a single invocation.

**Key Features:**
- Command-line interface optimized for scripting and CI/CD integration
- Configurable preprocessing passes (PHI removal, switch lowering)
- Optional Z3-based optimizations via `--disable_z3` flag
- Integrated with test infrastructure for validation

**Basic Usage Pattern:**
```bash
rellic-decomp --input input.bc --output output.c
```

The tool executes the following pipeline internally:
1. Load LLVM module via `rellic::LoadModuleFromFile` [tools/decomp/Decomp.cpp:114-115]()
2. Apply preprocessing based on flags [tools/decomp/Decomp.cpp:121-123]()
3. Invoke `rellic::Decompile` with options [tools/decomp/Decomp.cpp:125]()
4. Print resulting AST to output file [tools/decomp/Decomp.cpp:128]()

See page [4.1]() for detailed documentation.

Sources: [tools/decomp/Decomp.cpp:26-137](), [tools/CMakeLists.txt:13-26]()

### rellic-headergen

Extracts C/C++ header files from LLVM bitcode, focusing on type declarations and function prototypes rather than complete implementations.

**Key Features:**
- Generates header files with structure definitions and function signatures
- Leverages DWARF debug information when available
- Useful for creating API interfaces from compiled libraries
- Configurable prototype generation via `--generate_prototypes` flag

See page [4.4]() for detailed documentation.

Sources: [tools/headergen/HeaderGen.cpp:1-121](), [tools/CMakeLists.txt:32-45]()

### rellic-dec2hex

A utility tool for converting decimal values to hexadecimal representation. This is a helper utility rather than a core decompilation tool.

Sources: [tools/dec2hex/dec2hex.cpp:1-67](), [tools/CMakeLists.txt:110-123]()

## Interactive Tools

### rellic-xref

A web-based interface that provides visual exploration of the decompilation process with bidirectional cross-referencing between LLVM IR and generated C code.

**Architecture:**

```mermaid
graph TB
    subgraph "Client Side"
        BROWSER["Web Browser"]
        VUE["Vue.js Application"]
        SPLITPANE["Splitpanes UI"]
    end
    
    subgraph "Server Side (rellic-xref)"
        SERVER["httplib::Server<br/>HTTP endpoints"]
        SESSION["Session<br/>per-client state"]
        CONTEXT["llvm::LLVMContext<br/>llvm::Module<br/>clang::ASTUnit<br/>DecompilationContext"]
    end
    
    subgraph "HTTP API"
        POST_MODULE["/action/module POST<br/>LoadModule()"]
        POST_DECOMP["/action/decompile POST<br/>Decompile()"]
        POST_RUN["/action/run POST<br/>Run()"]
        POST_FIX["/action/fixpoint POST<br/>Fixpoint()"]
        GET_MODULE["/action/module GET<br/>PrintModule()"]
        GET_AST["/action/ast GET<br/>PrintAST()"]
        GET_PROV["/action/provenance GET<br/>PrintProvenance()"]
    end
    
    BROWSER --> VUE
    VUE --> SPLITPANE
    VUE --> SERVER
    
    SERVER --> POST_MODULE
    SERVER --> POST_DECOMP
    SERVER --> POST_RUN
    SERVER --> POST_FIX
    SERVER --> GET_MODULE
    SERVER --> GET_AST
    SERVER --> GET_PROV
    
    POST_MODULE --> SESSION
    POST_DECOMP --> SESSION
    POST_RUN --> SESSION
    POST_FIX --> SESSION
    GET_MODULE --> SESSION
    GET_AST --> SESSION
    GET_PROV --> SESSION
    
    SESSION --> CONTEXT
```

**Key Features:**
- Session-based architecture with 30-minute persistence [tools/xref/Xref.cpp:76]()
- Real-time AST/IR cross-referencing via `provenance` maps [tools/xref/Xref.cpp:778-831]()
- Selective pass application through REST API [tools/xref/Xref.cpp:386-436]()
- AnghaBench integration for benchmark browsing [tools/xref/Xref.cpp:744-776]()
- Three-pane split view: pass selection, AST output, IR view [tools/xref/www/index.html:80-95]()

**Session Management:**

Each client receives a unique session ID stored in cookies [tools/xref/Xref.cpp:174-204](). Sessions maintain:
- `llvm::LLVMContext` - LLVM context for the module
- `llvm::Module` - loaded bitcode module
- `clang::ASTUnit` - generated Clang AST
- `DecompilationContext` - provenance tracking state
- `ASTPass` - currently executing pass (for cancellation)

Thread safety is ensured via `LoadMutex` and `MutationMutex` [tools/xref/Xref.cpp:107-117]().

See page [4.2]() for detailed documentation including API reference and UI usage.

Sources: [tools/xref/Xref.cpp:69-878](), [tools/xref/www/index.html:1-102](), [tools/xref/README.md:1-44](), [tools/CMakeLists.txt:51-70]()

### rellic-repl

An interactive command-line shell for incremental decompilation and pass experimentation. Built on the `linenoise` library for readline-like functionality.

**Architecture:**

```mermaid
graph LR
    subgraph "REPL Session State"
        CTX["llvm::LLVMContext llvm_ctx<br/>(global)"]
        MOD["std::unique_ptr&lt;llvm::Module&gt; module<br/>(global)"]
        AST["std::unique_ptr&lt;clang::ASTUnit&gt; ast_unit<br/>(global)"]
        DECCTX["std::unique_ptr&lt;DecompilationContext&gt; dec_ctx<br/>(global)"]
        PASS["std::unique_ptr&lt;CompositeASTPass&gt; global_pass<br/>(global)"]
    end
    
    subgraph "Command Handlers"
        DO_LOAD["do_load()<br/>LoadModuleFromFile"]
        DO_APPLY["do_apply()<br/>RemovePHINodes<br/>LowerSwitches"]
        DO_DECOMP["do_decompile()<br/>GenerateAST<br/>LocalDeclRenamer"]
        DO_RUN["do_run()<br/>CreatePass<br/>CompositeASTPass::Run"]
        DO_FIX["do_fixpoint()<br/>CompositeASTPass::Fixpoint"]
        DO_PRINT["do_print()<br/>print module/ast"]
    end
    
    subgraph "User Interface"
        LINENOISE["linenoise()<br/>REPL prompt"]
        COMPLETE["completion()<br/>Tab completion"]
        HISTORY["linenoiseHistoryAdd()<br/>Command history"]
    end
    
    LINENOISE --> DO_LOAD
    LINENOISE --> DO_APPLY
    LINENOISE --> DO_DECOMP
    LINENOISE --> DO_RUN
    LINENOISE --> DO_FIX
    LINENOISE --> DO_PRINT
    
    DO_LOAD --> MOD
    DO_APPLY --> MOD
    DO_DECOMP --> AST
    DO_DECOMP --> DECCTX
    DO_RUN --> PASS
    DO_FIX --> PASS
    
    COMPLETE --> LINENOISE
    HISTORY --> LINENOISE
```

**Key Features:**
- Global state management for module, AST, and decompilation context [tools/repl/Repl.cpp:61-65]()
- Command completion for passes and commands [tools/repl/Repl.cpp:402-476]()
- Optional diff mode using `fork()`/`execl()` to invoke system `diff` [tools/repl/Repl.cpp:112-146]()
- Signal handling for pass interruption via `SIGTSTP` [tools/repl/Repl.cpp:172-176]()
- Pass factory function `CreatePass()` mapping short IDs to pass instances [tools/repl/Repl.cpp:148-170]()

**Command Categories:**

| Category | Commands | Implementation |
|----------|----------|----------------|
| Module loading | `load` | `do_load()` calls `rellic::LoadModuleFromFile` |
| Preprocessing | `apply remove-phi-nodes`, `apply lower-switches` | `do_apply()` uses `llvm::DemotePHIToStack`, `llvm::LowerSwitchPass` |
| Decompilation | `decompile` | `do_decompile()` runs `GenerateAST::run` + renamers |
| Refinement | `run [passes]`, `fixpoint [passes]` | `do_run()`, `do_fixpoint()` create `CompositeASTPass` |
| Inspection | `print module`, `print ast` | `do_print()` prints to stdout |
| Utilities | `diff on/off`, `clear`, `help`, `quit` | Various helper functions |

**Pass Abbreviations:**

The REPL uses short identifiers for passes (defined in `available_passes` array [tools/repl/Repl.cpp:96-97]()):

```
cbr  -> CondBasedRefine
dse  -> DeadStmtElim
ec   -> ExprCombine
lr   -> LoopRefine
mc   -> MaterializeConds
ncp  -> NestedCondProp
nsc  -> NestedScopeCombine
rbr  -> ReachBasedRefine
zcs  -> Z3CondSimplify
```

See page [4.3]() for detailed command reference and usage examples.

Sources: [tools/repl/Repl.cpp:1-538](), [tools/CMakeLists.txt:76-105]()

## External Integrations

### IDA Pro Plugin (ida-rellic.py)

Integrates Rellic into the IDA Pro disassembler, providing in-context decompilation alongside IDA's native analysis.

**Integration Architecture:**

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        IDA_UI["IDA UI<br/>Disassembly view"]
        IDA_FUNC["ida_funcs<br/>Function context"]
        IDA_ACTION["RellicDecompile<br/>IDAPython action"]
    end
    
    subgraph "Anvill Pipeline"
        SPEC["Anvill specification<br/>JSON format"]
        ANVILL_BIN["anvill-decompile-json<br/>Binary lifter"]
        BITCODE["LLVM bitcode<br/>.bc file"]
    end
    
    subgraph "LLVM Preprocessing"
        OPT["opt -reg2mem<br/>PHI elimination"]
        BC_OPT["Optimized bitcode"]
    end
    
    subgraph "Rellic"
        DECOMP["rellic-decomp<br/>--input --output"]
        C_OUTPUT["Decompiled C code"]
    end
    
    IDA_UI --> IDA_ACTION
    IDA_ACTION --> IDA_FUNC
    IDA_FUNC --> SPEC
    SPEC --> ANVILL_BIN
    ANVILL_BIN --> BITCODE
    BITCODE --> OPT
    OPT --> BC_OPT
    BC_OPT --> DECOMP
    DECOMP --> C_OUTPUT
    C_OUTPUT --> IDA_UI
```

**Workflow:**
1. User selects function in IDA and invokes plugin (Ctrl+Y or right-click menu)
2. Plugin generates Anvill specification from IDA's function metadata
3. `anvill-decompile-json` lifts binary to LLVM bitcode
4. `opt -reg2mem` removes PHI nodes for cleaner output
5. `rellic-decomp` decompiles to C code
6. Result displayed in IDA's output window

The plugin is installed to `share/rellic/ida-rellic.py` [tools/CMakeLists.txt:152-155]().

See page [4.5]() for installation instructions and configuration details.

Sources: [tools/plugins/ida-rellic.py:1-100](), [tools/CMakeLists.txt:152-155]()

## Tool Selection Guide

Choosing the appropriate tool depends on your use case:

**Use rellic-decomp when:**
- Automating decompilation in build scripts or CI/CD pipelines
- Processing many files in batch
- Integrating with other command-line tools
- Requiring reproducible, scriptable workflows

**Use rellic-xref when:**
- Exploring the relationship between IR and generated C code
- Debugging decompilation issues visually
- Experimenting with different pass orderings
- Needing to share decompilation sessions with colleagues (via shared server)
- Working with AnghaBench test cases

**Use rellic-repl when:**
- Developing or debugging AST refinement passes
- Learning how individual passes transform the AST
- Needing quick iteration without full recompilation
- Comparing pass behavior with diff mode
- Working locally without network dependencies

**Use rellic-headergen when:**
- Extracting API interfaces from compiled libraries
- Generating headers for reverse-engineered code
- Creating minimal header files for interoperability

**Use ida-rellic.py when:**
- Working within IDA Pro's analysis workflow
- Needing decompilation integrated with disassembly view
- Leveraging IDA's existing function identification and analysis

## Common Features Across Tools

All the command-line tools share common features:

1. Version reporting with detailed build information
2. Logging via glog
3. Command-line argument parsing via gflags
4. Error handling with appropriate exit codes

Sources: [tools/decomp/Decomp.cpp:54-81](), [tools/repl/Repl.cpp:67-94](), [tools/headergen/HeaderGen.cpp:33-60](), [tools/xref/Xref.cpp:78-105]()

---

# Page: rellic-decomp

# rellic-decomp

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [scripts/decompile.py](scripts/decompile.py)
- [scripts/roundtrip.py](scripts/roundtrip.py)
- [tools/decomp/Decomp.cpp](tools/decomp/Decomp.cpp)
- [tools/repl/Repl.cpp](tools/repl/Repl.cpp)
- [tools/xref/Xref.cpp](tools/xref/Xref.cpp)

</details>



**Purpose**: This page documents `rellic-decomp`, the batch decompilation command-line tool that converts LLVM bitcode files to C source code. For interactive decompilation workflows, see [rellic-xref](#4.2) and [rellic-repl](#4.3). For header file generation, see [rellic-headergen](#4.4).

## Overview

`rellic-decomp` is a command-line tool that provides batch decompilation of LLVM bitcode (`.bc` or `.ll` files) to C source code. It serves as the primary non-interactive interface to Rellic's decompilation engine and is designed for automation workflows, continuous integration testing, and large-scale decompilation tasks.

The tool orchestrates the complete decompilation pipeline described in [Decompilation Pipeline](#3.1), accepting LLVM modules as input and producing syntactically valid C code as output. Unlike interactive tools, `rellic-decomp` performs all refinement passes in a single invocation without user intervention.

**Sources**: [tools/decomp/Decomp.cpp:1-137]()

## Command-Line Interface

### Basic Invocation

```bash
rellic-decomp --input <input.bc> --output <output.c>
```

### Command-Line Flags

| Flag | Type | Required | Description |
|------|------|----------|-------------|
| `--input` | string | Yes | Path to input LLVM bitcode file (`.bc` or `.ll`) |
| `--output` | string | Yes | Path to output C source file |
| `--disable_z3` | bool | No | Disable Z3-based AST transformations (default: false) |
| `--remove_phi_nodes` | bool | No | Remove PHI nodes from bitcode before decompilation (default: false) |
| `--lower_switch` | bool | No | Lower switch instructions to branch instructions (default: false) |
| `--version` | bool | No | Print version information and exit |

**Sources**: [tools/decomp/Decomp.cpp:26-34]()

### Preprocessing Options

The tool provides two optional LLVM preprocessing passes that can be applied before AST generation:

- **PHI Node Removal** (`--remove_phi_nodes`): Converts SSA form PHI nodes to stack-allocated variables using `DemotePHIToStack`. This can sometimes produce more readable output at the cost of losing SSA optimizations. See [IR to AST Translation](#3.2) for details on how PHI nodes are normally handled.

- **Switch Lowering** (`--lower_switch`): Converts LLVM `SwitchInst` instructions into sequences of conditional branches. This is useful when the original code used switch statements that can be more naturally represented as if-else chains.

**Sources**: [tools/decomp/Decomp.cpp:29-32](), [lib/BC/Util.cpp]()

## Architecture

### Tool Structure

```mermaid
graph TB
    CLI["main()<br/>tools/decomp/Decomp.cpp"]
    PARSE["Command-Line Parsing<br/>gflags"]
    LOAD["LoadModuleFromFile()<br/>rellic::BC::Util"]
    OPTS["DecompilationOptions<br/>struct"]
    DECOMP["Decompile()<br/>lib/Decompiler.cpp"]
    RESULT["DecompilationResult"]
    OUTPUT["Print AST<br/>to output file"]
    
    CLI --> PARSE
    PARSE --> LOAD
    PARSE --> OPTS
    LOAD --> DECOMP
    OPTS --> DECOMP
    DECOMP --> RESULT
    RESULT --> OUTPUT
    
    subgraph "Input Processing"
        LOAD
    end
    
    subgraph "Decompilation Engine"
        DECOMP
    end
    
    subgraph "Output Generation"
        RESULT
        OUTPUT
    end
```

**Sources**: [tools/decomp/Decomp.cpp:83-137]()

### Data Flow

The tool implements a linear data flow pipeline:

```mermaid
graph LR
    INPUT["LLVM Bitcode<br/>.bc or .ll file"]
    LLVM_CTX["llvm::LLVMContext"]
    MODULE["llvm::Module"]
    OPTS["DecompilationOptions"]
    ENGINE["Decompilation Engine"]
    AST["clang::ASTUnit"]
    FILE["C Source Code<br/>.c file"]
    
    INPUT --> LLVM_CTX
    LLVM_CTX --> MODULE
    MODULE --> ENGINE
    OPTS --> ENGINE
    ENGINE --> AST
    AST --> FILE
    
    style ENGINE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources**: [tools/decomp/Decomp.cpp:113-131]()

## Implementation Details

### Main Function Workflow

The `main()` function in [tools/decomp/Decomp.cpp:83-137]() implements the following workflow:

1. **Initialization** (lines 83-100):
   - Initialize Google logging (`google::InitGoogleLogging`)
   - Install signal handlers (`google::InstallFailureSignalHandler`)
   - Set version information via `SetVersion()`
   - Parse command-line flags

2. **Validation** (lines 102-111):
   - Verify `--input` flag is provided
   - Verify `--output` flag is provided
   - Exit with usage message if validation fails

3. **Module Loading** (lines 113-115):
   - Create `llvm::LLVMContext`
   - Load LLVM module using `rellic::LoadModuleFromFile()`

4. **Output Setup** (lines 117-119):
   - Create output file stream using `llvm::raw_fd_ostream`
   - Verify file creation succeeded

5. **Decompilation** (lines 121-131):
   - Populate `rellic::DecompilationOptions` structure
   - Call `rellic::Decompile()` with module and options
   - Check result status
   - Print AST to output file on success
   - Log fatal error on failure

6. **Cleanup** (lines 133-134):
   - Shutdown Google flags and logging

**Sources**: [tools/decomp/Decomp.cpp:83-137]()

### DecompilationOptions Structure

The tool constructs a `DecompilationOptions` structure to configure the decompilation process:

```cpp
rellic::DecompilationOptions opts{};
opts.lower_switches = FLAGS_lower_switch;
opts.remove_phi_nodes = FLAGS_remove_phi_nodes;
```

This structure is passed to the core decompilation engine and controls which preprocessing transformations are applied. The Z3 configuration is currently not exposed through command-line flags but is controlled by the `FLAGS_disable_z3` flag internally.

**Sources**: [tools/decomp/Decomp.cpp:121-125](), [include/rellic/Decompiler.h]()

### Error Handling

The tool employs several error handling mechanisms:

- **LOG_IF(ERROR, ...)**: Logs errors for missing required flags
- **CHECK(!ec)**: Fatal error on file I/O failures
- **LOG(FATAL)**: Fatal error on decompilation failures
- **Return codes**: Returns `EXIT_SUCCESS` on success, `EXIT_FAILURE` on validation errors

**Sources**: [tools/decomp/Decomp.cpp:102-131]()

## Usage Patterns

### Basic Decompilation

Decompile a bitcode file with default settings:

```bash
rellic-decomp --input program.bc --output program.c
```

### With Preprocessing

Apply PHI node removal and switch lowering:

```bash
rellic-decomp \
  --input program.bc \
  --output program.c \
  --remove_phi_nodes \
  --lower_switch
```

### Optimized Bitcode

Decompile bitcode compiled with optimizations:

```bash
# Generate optimized bitcode
clang -O2 -c -emit-llvm source.c -o optimized.bc

# Decompile with PHI removal (optimizations introduce PHI nodes)
rellic-decomp --input optimized.bc --output decompiled.c --remove_phi_nodes
```

### Batch Processing

Process multiple files in a script:

```bash
for bc_file in *.bc; do
    output_file="${bc_file%.bc}.c"
    rellic-decomp --input "$bc_file" --output "$output_file"
done
```

**Sources**: [scripts/roundtrip.py:67-98](), [CMakeLists.txt:125-145]()

## Testing Framework

### Test Types

The tool is validated through three categories of automated tests defined in [CMakeLists.txt:107-146]():

| Test Name | Purpose | Script | Timeout |
|-----------|---------|--------|---------|
| `test_roundtrip_rebuild` | Full roundtrip: C → BC → C → compile → verify | `scripts/roundtrip.py` | 30s |
| `test_roundtrip_translate_only` | Translation only: C → BC → C (no recompile) | `scripts/roundtrip.py --translate-only` | 30s |
| `test_decompile` | Basic decompilation: BC → C | `scripts/decompile.py` | 30s |

**Sources**: [CMakeLists.txt:124-140]()

### Roundtrip Testing

The roundtrip test framework in [scripts/roundtrip.py:1-139]() validates semantic preservation:

```mermaid
graph TB
    SRC["C Source Code<br/>tests/tools/decomp/*.c"]
    BC["Bitcode Generation<br/>clang -c -emit-llvm"]
    DECOMP["rellic-decomp<br/>BC → C"]
    RECOMP["Recompilation<br/>clang"]
    BIN1["Original Binary<br/>out1"]
    BIN2["Roundtrip Binary<br/>out2"]
    EXEC1["Execute out1<br/>capture output"]
    EXEC2["Execute out2<br/>capture output"]
    COMPARE["Compare<br/>stdout, stderr, returncode"]
    
    SRC --> BC
    SRC --> BIN1
    BC --> DECOMP
    DECOMP --> RECOMP
    RECOMP --> BIN2
    BIN1 --> EXEC1
    BIN2 --> EXEC2
    EXEC1 --> COMPARE
    EXEC2 --> COMPARE
```

The test validates that:
1. Decompilation produces valid C code (no compiler errors)
2. Recompiled code exhibits identical behavior (stdout, stderr, return code match)
3. Process works at multiple optimization levels (`-O1`, `-O2`, `-O3`, `-g3`)

**Sources**: [scripts/roundtrip.py:67-99](), [scripts/roundtrip.py:119-126]()

### Test Invocation

The roundtrip function signature:

```python
def roundtrip(self, rellic, filename, clang, timeout, 
              translate_only, general_flags, 
              binary_compile_flags, bitcode_compile_flags, 
              recompile_flags)
```

Each test file is tested with multiple optimization levels:
- No optimization
- `-O1` bitcode generation
- `-O2` bitcode generation
- `-O3` bitcode generation
- `-g3` debug info generation

**Sources**: [scripts/roundtrip.py:67-99](), [scripts/roundtrip.py:119-126]()

### Test Organization

Test files are organized in the repository:

```
tests/tools/decomp/          # Tests that should fully roundtrip
tests/tools/decomp/failing-rebuild/  # Tests that translate but may not recompile
```

The distinction allows for incremental improvements: code that decompiles successfully but doesn't yet recompile identically is tracked in the `failing-rebuild` directory.

**Sources**: [CMakeLists.txt:125-134]()

## Integration with Other Tools

### Build System Integration

`rellic-decomp` is built as a CMake target:

```cmake
add_subdirectory(tools)  # Line 100
```

The executable is referenced via the CMake variable `${RELLIC_DECOMP}` in test definitions.

**Sources**: [CMakeLists.txt:100](), [CMakeLists.txt:126]()

### CI/CD Pipeline

The tool is invoked extensively in GitHub Actions workflows:
- Main CI workflow builds and tests the tool across platforms
- Differential testing compares outputs between branches
- AnghaBench testing uses the tool to decompile thousands of test cases

For details on CI integration, see [CI/CD Pipeline](#6.1).

**Sources**: [.github/workflows/ci.yml](), [.github/workflows/diff_tests.yml]()

### Comparison with Other Tools

| Tool | Interactive | Use Case |
|------|-------------|----------|
| `rellic-decomp` | No | Batch processing, automation, CI/CD |
| `rellic-xref` | Yes | Visual exploration, debugging passes |
| `rellic-repl` | Yes | Experimentation, incremental refinement |
| `rellic-headergen` | No | Header file extraction |

**Sources**: [tools/decomp/Decomp.cpp](), [tools/xref/Xref.cpp](), [tools/repl/Repl.cpp]()

## Version Information

The tool includes comprehensive version reporting via the `SetVersion()` function at [tools/decomp/Decomp.cpp:54-81]():

```bash
rellic-decomp --version
```

Output includes:
- Rellic version string
- Git commit hash and date
- Commit author information
- Commit subject line
- Uncommitted changes status
- LLVM version in use

**Sources**: [tools/decomp/Decomp.cpp:54-81]()

---

# Page: rellic-xref

# rellic-xref

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/decomp/Decomp.cpp](tools/decomp/Decomp.cpp)
- [tools/repl/Repl.cpp](tools/repl/Repl.cpp)
- [tools/xref/README.md](tools/xref/README.md)
- [tools/xref/Xref.cpp](tools/xref/Xref.cpp)
- [tools/xref/www/index.html](tools/xref/www/index.html)

</details>



## Overview

`rellic-xref` is an interactive web-based interface for exploring Rellic's decompilation process. Unlike the batch-oriented `rellic-decomp` tool (see [rellic-decomp](#4.1)), `rellic-xref` provides an exploratory environment where users can selectively apply preprocessing passes and AST refinement passes, view real-time cross-references between LLVM IR and generated C code, and browse AnghaBench test files. The tool is designed for researchers and developers who need to understand and debug the decompilation pipeline.

This document covers the web server implementation, HTTP API, frontend architecture, and cross-reference visualization system. For information about the underlying decompilation pipeline, see [Decompilation Pipeline](#3.1). For the AST refinement passes available through the interface, see [AST Refinement Passes](#3.3).

Sources: [tools/xref/README.md:1-44](), [tools/xref/Xref.cpp:1-878]()

## Architecture Overview

The system consists of a C++ HTTP server backend using `cpp-httplib` and a Vue.js frontend with split-pane visualization. The backend manages multiple concurrent sessions, each maintaining independent LLVM modules, Clang AST units, and decompilation contexts.

```mermaid
graph TB
    subgraph "Frontend (Browser)"
        HTML["index.html<br/>Vue.js Application"]
        ListComp["list-component<br/>Pass Manager UI"]
        TreeView["tree-view<br/>AnghaBench Browser"]
        Splitpanes["splitpanes<br/>Three-Pane Layout"]
        
        HTML --> ListComp
        HTML --> TreeView
        HTML --> Splitpanes
    end
    
    subgraph "Backend (rellic-xref)"
        HTTPServer["httplib::Server<br/>HTTP Request Handler"]
        
        subgraph "Session Management"
            Sessions["sessions map<br/>unordered_map<size_t, Session>"]
            SessionMutex["sessions_mutex<br/>Global Lock"]
            GetSession["GetSession()<br/>Cookie-based Routing"]
        end
        
        subgraph "Session State"
            LLVMCtx["LLVMContext<br/>LLVM Module Context"]
            Module["llvm::Module<br/>Loaded Bitcode"]
            ASTUnit["clang::ASTUnit<br/>Clang AST"]
            DecompCtx["DecompilationContext<br/>Provenance Maps"]
            PassInstance["ASTPass<br/>Running Pass"]
            LoadMutex["LoadMutex<br/>Protects Module Loading"]
            MutationMutex["MutationMutex<br/>Protects AST Mutation"]
        end
        
        subgraph "Request Handlers"
            LoadModule["/action/module POST<br/>LoadModule()"]
            Decompile["/action/decompile POST<br/>Decompile()"]
            Run["/action/run POST<br/>Run()"]
            Fixpoint["/action/fixpoint POST<br/>Fixpoint()"]
            Stop["/action/stop POST<br/>Stop()"]
            PrintModule["/action/module GET<br/>PrintModule()"]
            PrintAST["/action/ast GET<br/>PrintAST()"]
            PrintProv["/action/provenance GET<br/>PrintProvenance()"]
        end
        
        subgraph "Core Libraries"
            RellicBC["rellic::BC::Util<br/>Bitcode Preprocessing"]
            GenerateAST["rellic::GenerateAST<br/>IR to AST"]
            ASTPass["rellic::ASTPass<br/>Refinement Passes"]
            DecompResult["DecompilationContext<br/>Provenance Tracking"]
        end
        
        HTTPServer --> GetSession
        GetSession --> SessionMutex
        SessionMutex --> Sessions
        
        Sessions --> LLVMCtx
        Sessions --> Module
        Sessions --> ASTUnit
        Sessions --> DecompCtx
        Sessions --> PassInstance
        Sessions --> LoadMutex
        Sessions --> MutationMutex
        
        HTTPServer --> LoadModule
        HTTPServer --> Decompile
        HTTPServer --> Run
        HTTPServer --> Fixpoint
        HTTPServer --> Stop
        HTTPServer --> PrintModule
        HTTPServer --> PrintAST
        HTTPServer --> PrintProv
        
        LoadModule --> RellicBC
        Decompile --> GenerateAST
        Run --> ASTPass
        Fixpoint --> ASTPass
        PrintModule --> Module
        PrintAST --> ASTUnit
        PrintProv --> DecompResult
    end
    
    HTML -- "HTTP POST/GET<br/>JSON Payloads" --> HTTPServer
    PrintModule -- "HTML with<br/>ID Annotations" --> Splitpanes
    PrintAST -- "HTML with<br/>ID Annotations" --> Splitpanes
    PrintProv -- "JSON Provenance<br/>Maps" --> HTML
```

**Diagram: rellic-xref System Architecture**

The server uses session cookies to maintain state across requests. Each session is protected by read-write locks (`LoadMutex` and `MutationMutex`) to prevent race conditions when multiple requests arrive concurrently.

Sources: [tools/xref/Xref.cpp:107-228](), [tools/xref/www/index.html:1-103](), [tools/CMakeLists.txt:48-70]()

## Session Management

Sessions are identified by a random 64-bit integer stored in a browser cookie named `sessionId`. Sessions persist for 30 minutes after the last access and are automatically cleaned up by `RemoveOldSessions()`.

```mermaid
graph LR
    subgraph "Session Structure"
        SessStruct["struct Session"]
        Id["size_t Id"]
        LastAccess["time_point LastAccess"]
        Context["unique_ptr<LLVMContext>"]
        Module["unique_ptr<llvm::Module>"]
        Unit["unique_ptr<clang::ASTUnit>"]
        Pass["unique_ptr<ASTPass>"]
        DecompContext["unique_ptr<DecompilationContext>"]
        LoadMutex["shared_mutex LoadMutex"]
        MutationMutex["shared_mutex MutationMutex"]
        
        SessStruct --> Id
        SessStruct --> LastAccess
        SessStruct --> Context
        SessStruct --> Module
        SessStruct --> Unit
        SessStruct --> Pass
        SessStruct --> DecompContext
        SessStruct --> LoadMutex
        SessStruct --> MutationMutex
    end
    
    subgraph "Lifecycle"
        NewReq["New Request<br/>No Cookie"]
        ExistingReq["Request with<br/>sessionId Cookie"]
        GenId["Generate Random<br/>64-bit ID"]
        FindSession["Lookup Session<br/>in Map"]
        CreateCtx["Create New<br/>LLVMContext"]
        UpdateAccess["Update<br/>LastAccess Time"]
        Cleanup["RemoveOldSessions()<br/>Delete Expired"]
        
        NewReq --> GenId
        GenId --> CreateCtx
        CreateCtx --> UpdateAccess
        ExistingReq --> FindSession
        FindSession --> UpdateAccess
        UpdateAccess --> Cleanup
    end
```

**Diagram: Session Lifecycle and Structure**

The `GetSession()` function implements the session management logic:

| Step | Action | Code Reference |
|------|--------|----------------|
| 1. Extract cookies | Parse `Cookie` headers from HTTP request | [tools/xref/Xref.cpp:140-156]() |
| 2. Check for `sessionId` | Look for existing session cookie | [tools/xref/Xref.cpp:174-192]() |
| 3. Generate new ID if needed | Use `std::uniform_int_distribution` for random ID | [tools/xref/Xref.cpp:194-200]() |
| 4. Initialize session | Create `LLVMContext`, set timestamp | [tools/xref/Xref.cpp:186-188]() |
| 5. Clean expired sessions | Remove sessions older than 30 minutes | [tools/xref/Xref.cpp:158-172]() |
| 6. Set cookie in response | `PreRoutingHandler` sets `Set-Cookie` header | [tools/xref/Xref.cpp:220-228]() |

The session timeout is defined at compile time:

```cpp
static constexpr auto SessionPersistenceTime{30min};
```

Sources: [tools/xref/Xref.cpp:76-204](), [tools/xref/Xref.cpp:220-228]()

## HTTP API Endpoints

The server exposes a RESTful API with POST endpoints for mutations and GET endpoints for retrieving state. All responses are JSON objects or HTML fragments.

### POST Endpoints (Mutations)

| Endpoint | Handler Function | Purpose | Request Body |
|----------|-----------------|---------|--------------|
| `/action/module` | `LoadModule()` | Upload LLVM bitcode or IR | Raw `.bc` or `.ll` file |
| `/action/decompile` | `Decompile()` | Perform initial AST generation | None |
| `/action/remove-phi-nodes` | `RemovePhi()` | Apply PHI node removal preprocessing | None |
| `/action/lower-switches` | `LowerSwitches()` | Lower switch instructions to branches | None |
| `/action/remove-array-arguments` | `RemoveArrayArguments()` | Convert array arguments | None |
| `/action/remove-insertvalue` | `RemoveInsertValue()` | Remove insertvalue instructions | None |
| `/action/run` | `Run()` | Execute sequence of AST passes | JSON array of pass descriptors |
| `/action/fixpoint` | `Fixpoint()` | Find fixpoint for pass sequence | JSON array of pass descriptors |
| `/action/stop` | `Stop()` | Stop currently running pass | None |
| `/action/loadAngha` | `LoadAngha()` | Load file from AnghaBench directory | JSON string with file path |

### GET Endpoints (Queries)

| Endpoint | Handler Function | Response Format | Purpose |
|----------|-----------------|-----------------|---------|
| `/action/module` | `PrintModule()` | HTML with `<span>` annotations | Retrieve annotated LLVM IR |
| `/action/ast` | `PrintAST()` | HTML with `<span>` annotations | Retrieve annotated C AST |
| `/action/angha` | `ListAngha()` | JSON tree structure | List AnghaBench directory contents |
| `/action/provenance` | `PrintProvenance()` | JSON arrays | Get all provenance mappings |

### Pass Descriptor Format

Pass descriptors are JSON objects or arrays used in `/action/run` and `/action/fixpoint`:

```json
// Single pass
{"id": "zcs"}

// Fixpoint (nested array)
[
  {"id": "zcs"},
  {"id": "ncp"},
  {"id": "cbr"}
]
```

Supported pass IDs:

| ID | Class | Description |
|----|-------|-------------|
| `cbr` | `CondBasedRefine` | Condition-based refinement |
| `dse` | `DeadStmtElim` | Dead statement elimination |
| `ec` | `ExprCombine` | Expression combination |
| `lr` | `LoopRefine` | Loop refinement |
| `mc` | `MaterializeConds` | Condition materialization |
| `ncp` | `NestedCondProp` | Nested condition propagation |
| `nsc` | `NestedScopeCombine` | Nested scope combination |
| `rbr` | `ReachBasedRefine` | Reachability-based refinement |
| `zcs` | `Z3CondSimplify` | Z3-based condition simplification |

Sources: [tools/xref/Xref.cpp:230-831](), [tools/xref/Xref.cpp:386-436]()

## Thread Safety and Locking

Each session maintains two shared mutexes to protect concurrent access:

```mermaid
graph TB
    subgraph "Lock Hierarchy"
        LoadMutex["LoadMutex<br/>shared_mutex"]
        MutationMutex["MutationMutex<br/>shared_mutex"]
        
        LoadMutex --> |"Must acquire first"| MutationMutex
    end
    
    subgraph "Operations"
        LoadOp["Load Module<br/>LoadModule()"]
        LoadAnghaOp["Load AnghaBench<br/>LoadAngha()"]
        DecompOp["Decompile<br/>Decompile()"]
        PreprocessOp["Preprocessing<br/>RemovePhi(), etc."]
        RunOp["Run Passes<br/>Run()"]
        FixpointOp["Fixpoint<br/>Fixpoint()"]
        StopOp["Stop Pass<br/>Stop()"]
        PrintModOp["Print Module<br/>PrintModule()"]
        PrintASTOp["Print AST<br/>PrintAST()"]
        PrintProvOp["Print Provenance<br/>PrintProvenance()"]
    end
    
    subgraph "Lock Patterns"
        WriteWrite["write_lock(LoadMutex)<br/>write_lock(MutationMutex)"]
        ReadWrite["read_lock(LoadMutex)<br/>write_lock(MutationMutex)"]
        ReadRead["read_lock(LoadMutex)<br/>read_lock(MutationMutex)"]
        ReadOnly["read_lock(LoadMutex)"]
    end
    
    LoadOp --> WriteWrite
    LoadAnghaOp --> WriteWrite
    DecompOp --> ReadWrite
    PreprocessOp --> ReadWrite
    RunOp --> ReadWrite
    FixpointOp --> ReadWrite
    StopOp --> ReadOnly
    PrintModOp --> ReadRead
    PrintASTOp --> ReadRead
    PrintProvOp --> ReadRead
```

**Diagram: Lock Acquisition Patterns by Operation**

The locking protocol prevents deadlocks by enforcing acquisition order:
1. Always acquire `LoadMutex` before `MutationMutex`
2. Release all locks at the same time (via RAII scope guards)

Loading a new module requires exclusive access (write lock) on `LoadMutex`, preventing any other operations. All other operations take a read lock on `LoadMutex` (allowing concurrent access) and either read or write lock on `MutationMutex` depending on whether they modify the AST.

Sources: [tools/xref/Xref.cpp:107-117](), [tools/xref/Xref.cpp:137-138](), [tools/xref/Xref.cpp:230-612]()

## Frontend Components

The web interface is built with Vue.js 2.6.14 and uses the `splitpanes` library for the three-pane layout.

### Vue Components

```mermaid
graph TB
    subgraph "Root Application"
        App["#app<br/>Main Vue Instance"]
        
        AppData["data:<br/>- file<br/>- module<br/>- ast<br/>- commands[]<br/>- available_commands[]<br/>- astView<br/>- moduleView<br/>- status<br/>- running"]
        
        AppMethods["methods:<br/>- selectFile()<br/>- upload()<br/>- decompile()<br/>- runAction()<br/>- run()<br/>- fixpoint()<br/>- stop()<br/>- openAngha()"]
        
        App --> AppData
        App --> AppMethods
    end
    
    subgraph "list-component"
        ListComp["List Component<br/>Pass Manager"]
        
        ListProps["props:<br/>- items<br/>- availableCommands<br/>- title<br/>- showDelete"]
        
        ListMethods["methods:<br/>- addCommand()<br/>- addFixpoint()<br/>- deleteCommand()"]
        
        ListComp --> ListProps
        ListComp --> ListMethods
    end
    
    subgraph "tree-view"
        TreeComp["Tree View<br/>File Browser"]
        
        TreeProps["props:<br/>- name<br/>- entries"]
        
        TreeComputed["computed:<br/>- sortedEntries"]
        
        TreeComp --> TreeProps
        TreeComp --> TreeComputed
    end
    
    App --> ListComp
    App --> TreeComp
```

**Diagram: Vue.js Component Hierarchy**

### Pass Management Interface

The `list-component` template provides recursive pass list management, supporting nested fixpoint definitions:

| UI Element | Functionality | Implementation |
|------------|--------------|----------------|
| Pass dropdown | Select from available passes | `<select v-model="selected">` with `availableCommands` |
| "Add" button | Add selected pass to list | `addCommand()` pushes to `items` |
| "Add fixpoint" button | Create nested fixpoint group | `addFixpoint()` pushes empty array to `items` |
| "x" delete button | Remove pass from list | `deleteCommand(i)` splices from `items` |
| Nested fixpoint display | Show fixpoint as nested `<ol>` | Recursive `<list-comp>` rendering |

The component's data structure represents passes as a mixed array:
- Pass objects: `{id: "zcs", label: "Z3-based condition simplification"}`
- Fixpoint arrays: `[{id: "zcs"}, {id: "ncp"}, {id: "cbr"}]`

Sources: [tools/xref/www/index.html:19-46]()

### AnghaBench Browser

The AnghaBench integration allows browsing and loading test files without manual upload:

```mermaid
graph LR
    subgraph "Backend"
        AnghaDir["FLAGS_angha<br/>Directory Path"]
        ListAngha["ListAngha()<br/>Enumerate Files"]
        LoadAngha["LoadAngha()<br/>Load Selected File"]
        EnumerateEntries["EnumerateEntries()<br/>Recursive Directory Walker"]
    end
    
    subgraph "Frontend"
        OpenBtn["'Open AnghaBench file'<br/>Button"]
        Dialog["<dialog><br/>Modal Dialog"]
        TreeView["<tree-view><br/>Recursive File Tree"]
        FileBtn["<button class='file-entry'><br/>File Selection"]
    end
    
    OpenBtn --> Dialog
    Dialog --> ListAngha
    ListAngha --> EnumerateEntries
    EnumerateEntries --> TreeView
    TreeView --> FileBtn
    FileBtn --> LoadAngha
    LoadAngha --> AnghaDir
```

**Diagram: AnghaBench File Browser Flow**

The `EnumerateEntries()` function recursively traverses the directory specified by `FLAGS_angha`, generating a JSON tree structure:

```json
[
  {
    "name": "directory1",
    "entries": [
      {"name": "file1.bc", "path": "/path/to/anghabench/directory1/file1.bc"},
      {"name": "file2.bc", "path": "/path/to/anghabench/directory1/file2.bc"}
    ]
  }
]
```

Sources: [tools/xref/Xref.cpp:69-72](), [tools/xref/Xref.cpp:722-749](), [tools/xref/Xref.cpp:751-776](), [tools/xref/www/index.html:48-68]()

## Decompilation Workflow

The typical user workflow involves several sequential steps:

```mermaid
stateDiagram-v2
    [*] --> NoModule: Server Start
    
    NoModule --> ModuleLoaded: POST /action/module<br/>or<br/>POST /action/loadAngha
    
    ModuleLoaded --> Preprocessed: POST /action/remove-phi-nodes<br/>POST /action/lower-switches<br/>POST /action/remove-array-arguments<br/>POST /action/remove-insertvalue
    
    Preprocessed --> Preprocessed: Additional<br/>Preprocessing
    
    ModuleLoaded --> ASTGenerated: POST /action/decompile
    Preprocessed --> ASTGenerated: POST /action/decompile
    
    ASTGenerated --> ASTRefined: POST /action/run<br/>or<br/>POST /action/fixpoint
    
    ASTRefined --> ASTRefined: Additional<br/>Refinement Passes
    
    NoModule --> NoModule: GET /action/module<br/>GET /action/ast<br/>(Returns Error)
    
    ModuleLoaded --> ModuleLoaded: GET /action/module<br/>(Returns LLVM IR)
    
    ASTGenerated --> ASTGenerated: GET /action/ast<br/>GET /action/provenance<br/>(Returns C Code)
    
    ASTRefined --> ASTRefined: GET /action/ast<br/>GET /action/provenance<br/>(Returns Refined C)
    
    ModuleLoaded --> NoModule: POST /action/module<br/>(Reload)
    ASTGenerated --> NoModule: POST /action/module<br/>(Reload)
    ASTRefined --> NoModule: POST /action/module<br/>(Reload)
```

**Diagram: Session State Machine**

### Initial Decompilation

The `Decompile()` handler performs the initial IR-to-AST translation:

1. **Initialize Clang AST**: Create `clang::ASTUnit` with target triple from module
2. **Create DecompilationContext**: Allocate context for provenance tracking
3. **Collect Debug Info**: Run `DebugInfoCollector` to extract DWARF information
4. **Generate AST**: Execute `GenerateAST::run()` to translate LLVM IR to Clang AST
5. **Rename Declarations**: Apply `LocalDeclRenamer` and `StructFieldRenamer` using debug info

```cpp
// From Decompile() handler
std::vector<std::string> args{"-Wno-pointer-to-int-cast",
                              "-Wno-pointer-sign", "-target",
                              session.Module->getTargetTriple()};
session.Unit = clang::tooling::buildASTFromCodeWithArgs("", args, "out.c");
session.DecompContext =
    std::make_unique<rellic::DecompilationContext>(*session.Unit);
rellic::DebugInfoCollector dic;
dic.visit(*session.Module);
rellic::GenerateAST::run(*session.Module, *session.DecompContext);
```

Sources: [tools/xref/Xref.cpp:255-292]()

### Pass Execution

The `Run()` and `Fixpoint()` handlers execute user-defined pass sequences:

| Handler | Execution Strategy | Stopping Condition |
|---------|-------------------|-------------------|
| `Run()` | Sequential single iteration | All passes complete or `Stop()` called |
| `Fixpoint()` | Iterative until fixpoint | No changes reported or `Stop()` called |

Both handlers construct a `CompositeASTPass` from the JSON pass descriptor array:

```cpp
// From Run() handler
auto composite{
    std::make_unique<rellic::CompositeASTPass>(*session.DecompContext)};
for (auto& obj : *json->getAsArray()) {
  auto pass{CreatePass(session, obj)};
  if (!pass) {
    // Error handling
  }
  composite->GetPasses().push_back(std::move(pass));
}
session.Pass = std::move(composite);
session.Pass->Run();
```

The `CreatePass()` function maps pass IDs to concrete pass classes and supports recursive fixpoint definitions through the `FixpointPass` wrapper class.

Sources: [tools/xref/Xref.cpp:370-436](), [tools/xref/Xref.cpp:468-535](), [tools/xref/Xref.cpp:537-613]()

## Cross-Reference System

The cross-reference feature enables bidirectional highlighting between LLVM IR and C AST. This is implemented through three mechanisms: HTML ID annotations, provenance maps, and JavaScript event handlers.

### HTML Annotation

The backend injects HTML `<span>` tags with unique IDs based on pointer addresses:

```mermaid
graph TB
    subgraph "LLVM Module Printing"
        ModulePrint["session.Module->print(os, &aaw)"]
        AAW["class AAW : AssemblyAnnotationWriter"]
        FuncAnnot["emitFunctionAnnot()<br/>Injects ID for Function*"]
        InstAnnot["emitInstructionAnnot()<br/>Injects ID for Instruction*"]
        BBAnnot["emitBasicBlockStartAnnot()<br/>Wrapper spans"]
        
        ModulePrint --> AAW
        AAW --> FuncAnnot
        AAW --> InstAnnot
        AAW --> BBAnnot
    end
    
    subgraph "AST Printing"
        ASTDump["TranslationUnitDecl->print()"]
        PrintDecl["PrintDecl()<br/>Custom Clang Printer"]
        StmtPrinter["Custom StmtPrinter"]
        TypePrinter["Custom TypePrinter"]
        
        ASTDump --> PrintDecl
        PrintDecl --> StmtPrinter
        PrintDecl --> TypePrinter
    end
    
    subgraph "Output Format"
        IROutput["<span class='llvm' id='0x12345678'>...</span>"]
        ASTOutput["<span class='ast' id='0xabcdef00'>...</span>"]
    end
    
    FuncAnnot --> IROutput
    InstAnnot --> IROutput
    StmtPrinter --> ASTOutput
    TypePrinter --> ASTOutput
```

**Diagram: HTML ID Injection Pipeline**

The `AAW` (AssemblyAnnotationWriter) class injects spans around LLVM instructions:

```cpp
class AAW : public llvm::AssemblyAnnotationWriter {
  void emitInstructionAnnot(const llvm::Instruction* I,
                            llvm::formatted_raw_ostream& OS) override {
    OS << "</span><span class=\"llvm\" id=\"";
    OS.write_hex((unsigned long long)I);
    OS << "\">";
  }
};
```

The custom Clang printers (`DeclPrinter.cpp`, `StmtPrinter.cpp`, `TypePrinter.cpp`) similarly inject IDs based on AST node pointers. These files are not fully provided but are referenced in the build system.

Sources: [tools/xref/Xref.cpp:615-645](), [tools/xref/Xref.cpp:647-666](), [tools/xref/Xref.cpp:680-720](), [tools/CMakeLists.txt:54-57]()

### Provenance Maps

The `/action/provenance` endpoint returns JSON arrays encoding the bidirectional mappings maintained in `DecompilationContext`:

```cpp
llvm::json::Array stmt_provenance;
for (auto elem : session.DecompContext->stmt_provenance) {
  stmt_provenance.push_back(llvm::json::Array(
      {(unsigned long long)elem.first, (unsigned long long)elem.second}));
}
```

The response contains five provenance map types:

| Map Name | Type | Purpose |
|----------|------|---------|
| `stmt_provenance` | `clang::Stmt* → llvm::Value*` | AST statement to originating IR value |
| `type_decls` | `llvm::Type* → clang::TypeDecl*` | LLVM type to generated type declaration |
| `value_decls` | `llvm::Value* → clang::ValueDecl*` | LLVM value to variable declaration |
| `temp_decls` | `llvm::Instruction* → clang::VarDecl*` | LLVM instruction to temporary variable |
| `use_provenance` | `clang::DeclRefExpr* → llvm::Value*` | Variable reference to LLVM value |

These maps enable the frontend to highlight corresponding elements when the user hovers over IR or AST code.

Sources: [tools/xref/Xref.cpp:778-831]()

## Usage and Deployment

### Command-Line Options

The `rellic-xref` executable accepts the following flags:

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--address` | string | `"0.0.0.0"` | Bind address for HTTP server |
| `--port` | int32 | `80` | TCP port for HTTP server |
| `--home` | string | `"./www"` | Path to frontend assets directory |
| `--angha` | string | `"./anghabench"` | Path to AnghaBench test files |

Additionally, all `gflags` and `glog` options are available (e.g., `--logtostderr`, `--help`, `--version`).

Sources: [tools/xref/Xref.cpp:68-72](), [tools/xref/README.md:16-21]()

### Example Launch

```bash
$ rellic-xref --port=8080 --home=/path/to/rellic/tools/xref/www --angha=/path/to/anghabench
```

This starts the server listening on `http://0.0.0.0:8080`. Navigate to this address in a web browser to access the interface.

Sources: [tools/xref/README.md:10-13]()

### Systemd Service Configuration

For production deployment, configure `rellic-xref` as a systemd service:

```systemd
[Unit]
Description=rellic-xref daemon
After=network-online.target

[Service]
Type=simple
ExecStart=/path/to/rellic-xref --address=0.0.0.0 --port=80 --home=/path/to/www --logtostderr=1 --angha=/path/to/angha/bitcode
Restart=on-failure
StandardError=journal

[Install]
WantedBy=multi-user.target
```

**Security Note**: This tool is designed for trusted, internal use only. The server has no authentication, authorization, or sandboxing. Never expose `rellic-xref` to untrusted networks or users.

Sources: [tools/xref/README.md:24-43]()

### Installation

The build system installs the executable and frontend assets:

```cmake
install(
  TARGETS ${RELLIC_XREF}
  RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
)

install(
  FILES
    "xref/www/index.html"
    "xref/www/main.js"
    "xref/www/style.css"
  DESTINATION "var/www/html"
)
```

After installation, the assets are located at `$PREFIX/var/www/html/`, and the executable is in `$PREFIX/bin/rellic-xref`.

Sources: [tools/CMakeLists.txt:140-147]()

## Implementation Details

### Pass Factory

The `CreatePass()` function serves as a factory for instantiating pass objects from JSON descriptors:

```cpp
static std::unique_ptr<rellic::ASTPass> CreatePass(
    Session& session, const llvm::json::Value& val) {
  if (auto obj = val.getAsObject()) {
    auto name{obj->getString("id")};
    // ... map id to concrete pass class
  } else if (auto arr = val.getAsArray()) {
    auto fix{std::make_unique<FixpointPass>(*session.DecompContext)};
    for (auto& pass : *arr) {
      auto p{CreatePass(session, pass)};  // Recursive
      fix->GetPasses().push_back(std::move(p));
    }
    return fix;
  }
}
```

The factory supports recursive instantiation for nested fixpoint arrays, enabling complex pass pipelines like:

```json
[
  {"id": "zcs"},
  [
    {"id": "ncp"},
    {"id": "cbr"}
  ],
  {"id": "ec"}
]
```

This represents: run `zcs`, find fixpoint of `[ncp, cbr]`, then run `ec`.

Sources: [tools/xref/Xref.cpp:386-436]()

### Fixpoint Pass Wrapper

The `FixpointPass` class wraps a `CompositeASTPass` and delegates to its `Fixpoint()` method:

```cpp
class FixpointPass : public rellic::ASTPass {
  rellic::CompositeASTPass comp;

 protected:
  void StopImpl() override { comp.Stop(); }
  void RunImpl() override { comp.Fixpoint(); }

 public:
  FixpointPass(rellic::DecompilationContext& dec_ctx)
      : ASTPass(dec_ctx), comp(dec_ctx) {}
  std::vector<std::unique_ptr<ASTPass>>& GetPasses() {
    return comp.GetPasses();
  }
};
```

This design allows fixpoint passes to be composed with regular passes in the same pass pipeline.

Sources: [tools/xref/Xref.cpp:370-384]()

### Error Handling

All API endpoints return consistent JSON error responses with HTTP status codes:

| Status Code | Condition | Example Response |
|-------------|-----------|------------------|
| 200 | Success | `{"message": "Ok."}` |
| 400 | Client error (bad request, invalid state) | `{"message": "No module loaded."}` |
| 409 | Conflict (operation in progress) | `{"message": "Server busy."}` |

When exceptions occur during pass execution, they are caught and converted to 400 responses:

```cpp
try {
  session.Pass->Run();
  // ... success response
} catch (rellic::Exception& e) {
  llvm::json::Object msg{{"message", e.what()}};
  SendJSON(res, msg);
  res.status = 400;
  session.Pass = nullptr;
}
```

Sources: [tools/xref/Xref.cpp:286-292](), [tools/xref/Xref.cpp:529-534]()

---

# Page: rellic-repl

# rellic-repl

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/decomp/Decomp.cpp](tools/decomp/Decomp.cpp)
- [tools/repl/Repl.cpp](tools/repl/Repl.cpp)
- [tools/xref/README.md](tools/xref/README.md)
- [tools/xref/Xref.cpp](tools/xref/Xref.cpp)
- [tools/xref/www/index.html](tools/xref/www/index.html)

</details>



## Purpose and Scope

`rellic-repl` is an interactive command-line shell (Read-Eval-Print Loop) that provides an exploratory interface to the Rellic decompilation engine. It allows developers and researchers to experiment with individual decompilation passes, observe their effects incrementally, and find fixpoints iteratively. Unlike `rellic-decomp` which performs batch decompilation (see [rellic-decomp](#4.1)), and `rellic-xref` which provides a web-based interface (see [rellic-xref](#4.2)), `rellic-repl` offers a terminal-based interactive environment optimized for rapid experimentation and debugging.

**Sources:** [tools/repl/Repl.cpp:1-538](), [tools/xref/README.md:1-44]()

---

## Architecture Overview

The REPL maintains global state for the decompilation session and provides a command-driven interface for manipulating LLVM modules and their corresponding AST representations.

### Component Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        LINENOISE["linenoise<br/>(readline library)"]
        COMPLETION["completion()<br/>Tab Completion"]
        PROMPT["Interactive Prompt<br/>'rellic> '"]
    end
    
    subgraph "Command Processing"
        PARSER["Command Parser<br/>std::istringstream"]
        DISPATCHER["Command Dispatcher<br/>if-else chain"]
    end
    
    subgraph "Command Handlers"
        DO_LOAD["do_load()"]
        DO_PRINT["do_print()"]
        DO_APPLY["do_apply()"]
        DO_DECOMPILE["do_decompile()"]
        DO_RUN["do_run()"]
        DO_FIXPOINT["do_fixpoint()"]
        DO_DIFF["do_diff()"]
        DO_HELP["do_help()"]
    end
    
    subgraph "Global State"
        LLVM_CTX["llvm::LLVMContext<br/>llvm_ctx"]
        MODULE["std::unique_ptr&lt;llvm::Module&gt;<br/>module"]
        AST_UNIT["std::unique_ptr&lt;clang::ASTUnit&gt;<br/>ast_unit"]
        DEC_CTX["std::unique_ptr&lt;DecompilationContext&gt;<br/>dec_ctx"]
        GLOBAL_PASS["std::unique_ptr&lt;CompositeASTPass&gt;<br/>global_pass"]
        DIFF_FLAG["bool diff"]
    end
    
    subgraph "Core Libraries"
        CREATE_PASS["CreatePass()"]
        GEN_AST["GenerateAST::run()"]
        PASS_EXEC["ASTPass::Run()<br/>ASTPass::Fixpoint()"]
    end
    
    PROMPT --> LINENOISE
    LINENOISE --> COMPLETION
    LINENOISE --> PARSER
    PARSER --> DISPATCHER
    
    DISPATCHER --> DO_LOAD
    DISPATCHER --> DO_PRINT
    DISPATCHER --> DO_APPLY
    DISPATCHER --> DO_DECOMPILE
    DISPATCHER --> DO_RUN
    DISPATCHER --> DO_FIXPOINT
    DISPATCHER --> DO_DIFF
    DISPATCHER --> DO_HELP
    
    DO_LOAD --> MODULE
    DO_LOAD --> AST_UNIT
    DO_DECOMPILE --> DEC_CTX
    DO_DECOMPILE --> GEN_AST
    DO_RUN --> CREATE_PASS
    DO_RUN --> GLOBAL_PASS
    DO_FIXPOINT --> CREATE_PASS
    DO_FIXPOINT --> GLOBAL_PASS
    
    CREATE_PASS --> PASS_EXEC
    GLOBAL_PASS --> PASS_EXEC
    
    PASS_EXEC --> DEC_CTX
    DEC_CTX --> AST_UNIT
    MODULE --> LLVM_CTX
```

**Sources:** [tools/repl/Repl.cpp:61-66](), [tools/repl/Repl.cpp:402-476](), [tools/repl/Repl.cpp:478-538]()

---

## Global State Variables

The REPL maintains session state through global variables that persist across commands:

| Variable | Type | Purpose |
|----------|------|---------|
| `llvm_ctx` | `llvm::LLVMContext` | LLVM context for IR operations |
| `module` | `std::unique_ptr<llvm::Module>` | Currently loaded LLVM module |
| `ast_unit` | `std::unique_ptr<clang::ASTUnit>` | Clang AST translation unit |
| `dec_ctx` | `std::unique_ptr<DecompilationContext>` | Decompilation context with provenance maps |
| `global_pass` | `std::unique_ptr<CompositeASTPass>` | Currently executing pass composite |
| `diff` | `bool` | Flag to enable diff mode |

**Sources:** [tools/repl/Repl.cpp:61-66](), [tools/repl/Repl.cpp:99]()

---

## Command Reference

### Session Management Commands

#### `load [path]`

Loads an LLVM module from a bitcode (`.bc`) or LLVM IR (`.ll`) file and initializes the AST unit.

```mermaid
sequenceDiagram
    participant User
    participant do_load
    participant LoadModuleFromFile
    participant buildASTFromCodeWithArgs
    participant GlobalState
    
    User->>do_load: load path/to/file.bc
    do_load->>LoadModuleFromFile: file path
    LoadModuleFromFile-->>do_load: llvm::Module*
    do_load->>buildASTFromCodeWithArgs: target triple
    buildASTFromCodeWithArgs-->>do_load: clang::ASTUnit
    do_load->>GlobalState: Update module, ast_unit
    do_load-->>User: "ok."
```

**Implementation:** [tools/repl/Repl.cpp:208-224]()

**Sources:** [tools/repl/Repl.cpp:208-224]()

---

#### `quit`

Exits the REPL session.

**Implementation:** [tools/repl/Repl.cpp:524-527]()

**Sources:** [tools/repl/Repl.cpp:524-527]()

---

### Inspection Commands

#### `print module`

Prints the current LLVM IR module to stdout.

**Implementation:** [tools/repl/Repl.cpp:226-245]()

**Sources:** [tools/repl/Repl.cpp:236-238]()

---

#### `print ast`

Prints the Clang AST representation to stdout.

**Implementation:** [tools/repl/Repl.cpp:239-241]()

**Sources:** [tools/repl/Repl.cpp:239-241]()

---

### Diff Mode

#### `diff [on|off]`

Toggles diff mode. When enabled, the REPL will automatically show a unified diff between the state before and after each command that modifies the module or AST.

```mermaid
graph LR
    subgraph "Diff Mechanism"
        BEFORE["Capture Before State<br/>mkstemp /tmp/rellic.before.XXXXXX"]
        EXEC["Execute Command"]
        AFTER["Capture After State<br/>mkstemp /tmp/rellic.after.XXXXXX"]
        INVOKE["invoke diff --color -u"]
        CLEANUP["unlink temp files"]
    end
    
    BEFORE --> EXEC
    EXEC --> AFTER
    AFTER --> INVOKE
    INVOKE --> CLEANUP
```

The diff mechanism is implemented using the `Diff<Print>` RAII template class that captures state before a command executes and shows the diff in its destructor.

**Implementation:** [tools/repl/Repl.cpp:112-146](), [tools/repl/Repl.cpp:388-400]()

**Sources:** [tools/repl/Repl.cpp:99](), [tools/repl/Repl.cpp:112-146](), [tools/repl/Repl.cpp:388-400]()

---

### Preprocessing Commands

#### `apply remove-phi-nodes`

Demotes PHI nodes in the LLVM module to stack allocations using `llvm::DemotePHIToStack`.

**Implementation:** [tools/repl/Repl.cpp:250-265]()

**Sources:** [tools/repl/Repl.cpp:250-265]()

---

#### `apply lower-switches`

Lowers switch instructions to branch instructions using LLVM's `LowerSwitchPass`.

**Implementation:** [tools/repl/Repl.cpp:266-292]()

**Sources:** [tools/repl/Repl.cpp:266-292]()

---

### Decompilation Commands

#### `decompile`

Performs initial decompilation by invoking `GenerateAST::run()` and applying initial renaming passes.

```mermaid
sequenceDiagram
    participant User
    participant do_decompile
    participant DebugInfoCollector
    participant GenerateAST
    participant LocalDeclRenamer
    participant StructFieldRenamer
    participant dec_ctx
    
    User->>do_decompile: decompile
    do_decompile->>DebugInfoCollector: visit(*module)
    DebugInfoCollector-->>do_decompile: IR-to-name maps
    do_decompile->>GenerateAST: run(*module, *dec_ctx)
    GenerateAST-->>do_decompile: AST generated
    do_decompile->>LocalDeclRenamer: Rename declarations
    do_decompile->>StructFieldRenamer: Rename struct fields
    do_decompile-->>User: "ok."
```

**Implementation:** [tools/repl/Repl.cpp:299-313]()

**Sources:** [tools/repl/Repl.cpp:299-313]()

---

#### `run [pass1] [pass2] ...`

Executes a sequence of refinement passes once. Each pass is applied in order.

**Available Refinement Passes:**

| Pass ID | Class | Description |
|---------|-------|-------------|
| `cbr` | `CondBasedRefine` | Condition-based refinement |
| `dse` | `DeadStmtElim` | Dead statement elimination |
| `ec` | `ExprCombine` | Expression combination |
| `lr` | `LoopRefine` | Loop refinement |
| `mc` | `MaterializeConds` | Condition materialization |
| `ncp` | `NestedCondProp` | Nested condition propagation |
| `nsc` | `NestedScopeCombine` | Nested scope combination |
| `rbr` | `ReachBasedRefine` | Reach-based refinement |
| `zcs` | `Z3CondSimplify` | Z3-based condition simplification |

**Implementation:** [tools/repl/Repl.cpp:315-350]()

**Sources:** [tools/repl/Repl.cpp:96-97](), [tools/repl/Repl.cpp:148-170](), [tools/repl/Repl.cpp:315-350]()

---

#### `fixpoint [pass1] [pass2] ...`

Repeatedly applies the specified sequence of passes until a fixpoint is reached (no changes occur) or the user interrupts with Ctrl-Z.

**Implementation:** [tools/repl/Repl.cpp:352-386]()

**Sources:** [tools/repl/Repl.cpp:352-386]()

---

### Utility Commands

#### `help`

Displays command reference and available passes.

**Implementation:** [tools/repl/Repl.cpp:178-206]()

**Sources:** [tools/repl/Repl.cpp:178-206]()

---

#### `clear`

Clears the terminal screen using `linenoiseClearScreen()`.

**Implementation:** [tools/repl/Repl.cpp:514-515]()

**Sources:** [tools/repl/Repl.cpp:514-515]()

---

## Pass Creation and Execution Flow

```mermaid
graph TB
    subgraph "User Input"
        CMD["run cbr ec zcs"]
    end
    
    subgraph "Pass Parsing"
        SPLIT["Parse pass names"]
        CREATE["CreatePass(name)"]
    end
    
    subgraph "Pass Objects"
        CBR["CondBasedRefine(*dec_ctx)"]
        EC["ExprCombine(*dec_ctx)"]
        ZCS["Z3CondSimplify(*dec_ctx)"]
    end
    
    subgraph "Composite Pass"
        COMP["CompositeASTPass(*dec_ctx)"]
        PASSES["GetPasses() vector"]
    end
    
    subgraph "Execution"
        RUN_METHOD["Run() or Fixpoint()"]
        STOPPED["Check Stopped()"]
    end
    
    subgraph "State Modification"
        AST_MOD["Modify ast_unit"]
        DEC_MOD["Update dec_ctx"]
    end
    
    CMD --> SPLIT
    SPLIT --> CREATE
    CREATE --> CBR
    CREATE --> EC
    CREATE --> ZCS
    
    CBR --> PASSES
    EC --> PASSES
    ZCS --> PASSES
    PASSES --> COMP
    
    COMP --> RUN_METHOD
    RUN_METHOD --> STOPPED
    RUN_METHOD --> AST_MOD
    RUN_METHOD --> DEC_MOD
```

**Sources:** [tools/repl/Repl.cpp:148-170](), [tools/repl/Repl.cpp:315-350](), [tools/repl/Repl.cpp:352-386]()

---

## Signal Handling

The REPL installs a custom handler for `SIGTSTP` (Ctrl-Z) that stops long-running pass executions gracefully.

```mermaid
sequenceDiagram
    participant User
    participant Signal
    participant handle_stop
    participant global_pass
    participant ASTPass
    
    User->>Signal: Press Ctrl-Z
    Signal->>handle_stop: SIGTSTP
    handle_stop->>global_pass: Check if running
    alt Pass is running
        handle_stop->>global_pass: Stop()
        global_pass->>ASTPass: Set stopped flag
    end
```

**Implementation:** [tools/repl/Repl.cpp:172-176](), [tools/repl/Repl.cpp:479-485]()

**Sources:** [tools/repl/Repl.cpp:172-176](), [tools/repl/Repl.cpp:479-485]()

---

## Tab Completion System

The REPL provides intelligent tab completion for commands and pass names through the `completion()` callback function.

**Completion Capabilities:**

- Command names (`help`, `load`, `print`, `quit`, etc.)
- Print targets (`module`, `ast`)
- Apply options (`remove-phi-nodes`, `lower-switches`)
- Refinement pass names (`cbr`, `dse`, `ec`, etc.)
- Diff options (`on`, `off`)

**Implementation:** [tools/repl/Repl.cpp:402-476](), [tools/repl/Repl.cpp:500]()

**Sources:** [tools/repl/Repl.cpp:402-476]()

---

## Build Configuration

The REPL is built using CMake and depends on the linenoise library, which is fetched automatically via CMake's FetchContent.

```mermaid
graph LR
    subgraph "CMake Configuration"
        FC["FetchContent_Declare<br/>linenoise"]
        LN_LIB["linenoise static library<br/>linenoise.c"]
        REPL_EXE["rellic-repl executable<br/>Repl.cpp"]
    end
    
    subgraph "Dependencies"
        RELLIC["rellic library"]
        GFLAGS["gflags"]
        LN["linenoise"]
    end
    
    FC --> LN_LIB
    LN_LIB --> LN
    
    REPL_EXE --> RELLIC
    REPL_EXE --> GFLAGS
    REPL_EXE --> LN
```

**Sources:** [tools/CMakeLists.txt:72-105]()

---

## Typical Workflow Example

A typical interactive session follows this pattern:

```mermaid
stateDiagram-v2
    [*] --> Launched: Start rellic-repl
    
    Launched --> ModuleLoaded: load test.bc
    
    ModuleLoaded --> Preprocessed: apply remove-phi-nodes
    Preprocessed --> Preprocessed: apply lower-switches
    
    Preprocessed --> InitialAST: decompile
    
    InitialAST --> Refined: run zcs cbr ec
    Refined --> Refined: run lr nsc
    Refined --> FixpointSearch: fixpoint zcs cbr ec
    
    FixpointSearch --> Converged: No more changes
    
    Converged --> Inspect: print ast
    Inspect --> Inspect: print module
    
    Inspect --> [*]: quit
    
    note right of FixpointSearch
        Can be interrupted
        with Ctrl-Z
    end note
```

**Sources:** [tools/repl/Repl.cpp:178-206]()

---

## Comparison with Other Tools

| Feature | rellic-repl | rellic-decomp | rellic-xref |
|---------|-------------|---------------|-------------|
| **Interface** | Terminal REPL | CLI batch | Web browser |
| **Use Case** | Experimentation | Automation | Visualization |
| **Interactivity** | Command-by-command | Single invocation | Interactive GUI |
| **Diff Mode** | Terminal diff | N/A | Visual highlighting |
| **Pass Control** | Manual selection | Automatic pipeline | GUI selection |
| **State Persistence** | In-memory session | None | HTTP session |
| **Signal Handling** | Ctrl-Z stops passes | N/A | HTTP stop endpoint |

**Sources:** [tools/decomp/Decomp.cpp:1-138](), [tools/xref/Xref.cpp:1-878](), [tools/xref/README.md:1-44]()

---

## Implementation Details

### Linenoise Integration

The REPL uses the [linenoise](https://github.com/antirez/linenoise) library (commit `97d2850`) for readline functionality, providing:

- Line editing with emacs-style key bindings
- Command history (`linenoiseHistoryAdd`)
- Tab completion callback (`linenoiseSetCompletionCallback`)
- Screen clearing (`linenoiseClearScreen`)

**Sources:** [tools/CMakeLists.txt:76-81](), [tools/repl/Repl.cpp:500-531]()

---

### Error Handling

The REPL uses try-catch blocks to handle `rellic::Exception` during decompilation and pass execution, displaying error messages without crashing.

**Sources:** [tools/repl/Repl.cpp:299-313](), [tools/repl/Repl.cpp:336-348](), [tools/repl/Repl.cpp:374-384]()

---

### Memory Management

All major data structures use `std::unique_ptr` for automatic memory management. The global state is reset appropriately when loading new modules.

**Sources:** [tools/repl/Repl.cpp:61-66]()

---

# Page: rellic-headergen

# rellic-headergen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/headergen/HeaderGen.cpp](tools/headergen/HeaderGen.cpp)
- [tools/xref/README.md](tools/xref/README.md)
- [tools/xref/www/index.html](tools/xref/www/index.html)

</details>



## Purpose and Scope

`rellic-headergen` is a specialized tool for extracting C/C++ header files from LLVM bitcode or IR files. Unlike the full decompilation tool [rellic-decomp](#4.1), which generates complete C source code including function implementations, `rellic-headergen` focuses exclusively on generating header declarations: structure definitions, type declarations, and optionally function prototypes. This tool is useful for reconstructing API interfaces from compiled binaries without needing full decompilation.

For interactive exploration of decompilation with cross-referencing capabilities, see [rellic-xref](#4.2). For batch decompilation of complete programs, see [rellic-decomp](#4.1).

**Sources:** [tools/headergen/HeaderGen.cpp:1-122](), [tools/CMakeLists.txt:29-45]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Input"
        BC["LLVM Bitcode (.bc)"]
        LL["LLVM IR (.ll)"]
    end
    
    subgraph "rellic-headergen Process"
        MAIN["main()<br/>HeaderGen.cpp"]
        LOAD["rellic::LoadModuleFromFile()"]
        MODULE["llvm::Module"]
        
        subgraph "Debug Info Extraction"
            DIC["DebugInfoCollector"]
            DITYPES["DITypes<br/>(struct/union/typedef)"]
            DISUB["DISubprograms<br/>(function signatures)"]
        end
        
        subgraph "Clang AST Construction"
            ASTUNIT["clang::ASTUnit"]
            STRCTGEN["StructGenerator"]
            SUBGEN["SubprogramGenerator"]
        end
        
        subgraph "AST Emission"
            TUDECL["TranslationUnitDecl"]
            PRINT["print(raw_ostream)"]
        end
    end
    
    subgraph "Output"
        HEADER["C/C++ Header File"]
    end
    
    BC --> LOAD
    LL --> LOAD
    LOAD --> MODULE
    
    MODULE --> DIC
    DIC --> DITYPES
    DIC --> DISUB
    
    MODULE --> ASTUNIT
    ASTUNIT --> STRCTGEN
    STRCTGEN --> SUBGEN
    
    DITYPES --> STRCTGEN
    DISUB --> SUBGEN
    
    STRCTGEN --> TUDECL
    SUBGEN --> TUDECL
    TUDECL --> PRINT
    PRINT --> HEADER
```

**Figure 1: rellic-headergen Data Flow**

The tool operates in a linear pipeline without the iterative refinement passes used in full decompilation. It directly converts DWARF debug information into Clang AST declarations.

**Sources:** [tools/headergen/HeaderGen.cpp:62-121]()

---

## Command-Line Interface

```mermaid
graph LR
    subgraph "Required Flags"
        INPUT["--input<br/>Path to .bc or .ll file"]
        OUTPUT["--output<br/>Path to output header"]
    end
    
    subgraph "Optional Flags"
        PROTO["--generate_prototypes<br/>default: true<br/>Generate function signatures"]
        VERSION["--version<br/>Print version info"]
    end
    
    subgraph "Execution"
        HDRGEN["rellic-headergen"]
    end
    
    INPUT --> HDRGEN
    OUTPUT --> HDRGEN
    PROTO --> HDRGEN
    VERSION --> HDRGEN
```

**Figure 2: Command-Line Options**

**Sources:** [tools/headergen/HeaderGen.cpp:27-31]()

### Flag Specifications

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--input` | string | (required) | Path to LLVM bitcode (.bc) or IR (.ll) input file |
| `--output` | string | (required) | Path where generated header file will be written |
| `--generate_prototypes` | bool | `true` | When enabled, generates function prototypes from debug info; when disabled, only type/struct declarations are generated |
| `--version` | bool | `false` | Print version information and exit |

**Sources:** [tools/headergen/HeaderGen.cpp:27-31]()

### Usage Example

```bash
# Generate header with function prototypes
rellic-headergen --input=/path/to/module.bc --output=/path/to/output.h

# Generate only type declarations (no function prototypes)
rellic-headergen \
  --input=/path/to/module.bc \
  --output=/path/to/types.h \
  --generate_prototypes=false
```

**Sources:** [tools/headergen/HeaderGen.cpp:63-73]()

---

## Processing Pipeline

### Phase 1: Module Loading and Debug Info Collection

```mermaid
graph TB
    INPUT["Input File"]
    LLVMCTX["llvm::LLVMContext"]
    LOAD["rellic::LoadModuleFromFile()"]
    MODULE["llvm::Module"]
    
    DIC["DebugInfoCollector::visit()"]
    
    GETTYPES["GetTypes()<br/>Returns DITypes"]
    GETSUBS["GetSubprograms()<br/>Returns DISubprograms"]
    
    INPUT --> LOAD
    LLVMCTX --> LOAD
    LOAD --> MODULE
    MODULE --> DIC
    
    DIC --> GETTYPES
    DIC --> GETSUBS
```

**Figure 3: Debug Information Extraction Phase**

The `DebugInfoCollector` visits the LLVM module and extracts:
- **DITypes**: Structure definitions, unions, typedefs, and other type information from DWARF metadata
- **DISubprograms**: Function signatures including parameter types and return types

**Sources:** [tools/headergen/HeaderGen.cpp:92-96](), [tools/headergen/HeaderGen.cpp:101-108]()

### Phase 2: Clang AST Construction

```mermaid
graph LR
    subgraph "AST Unit Creation"
        ARGS["Compiler Args<br/>-Wno-pointer-to-int-cast<br/>-Wno-pointer-sign<br/>-target triple"]
        BUILD["clang::tooling::buildASTFromCodeWithArgs()"]
        ASTUNIT["clang::ASTUnit"]
    end
    
    subgraph "Generator Classes"
        STRCTGEN["StructGenerator<br/>Converts DITypes to RecordDecls"]
        SUBGEN["SubprogramGenerator<br/>Converts DISubprograms to FunctionDecls"]
    end
    
    subgraph "AST Declarations"
        TYPES["Type Declarations"]
        FUNCS["Function Prototypes"]
    end
    
    ARGS --> BUILD
    BUILD --> ASTUNIT
    ASTUNIT --> STRCTGEN
    ASTUNIT --> SUBGEN
    
    STRCTGEN --> TYPES
    SUBGEN --> FUNCS
```

**Figure 4: AST Generation Components**

The AST construction phase uses two generator classes:
- **`StructGenerator`**: Converts DWARF type information (DITypes) into Clang `RecordDecl` nodes (structs/unions)
- **`SubprogramGenerator`**: Converts DWARF function metadata (DISubprograms) into Clang `FunctionDecl` nodes

**Sources:** [tools/headergen/HeaderGen.cpp:96-108]()

### Phase 3: Output Generation

The final phase prints the constructed AST to the output file. The `TranslationUnitDecl::print()` method emits all declarations in valid C syntax.

**Sources:** [tools/headergen/HeaderGen.cpp:110-115]()

---

## Implementation Details

### Core Components

```mermaid
graph TB
    subgraph "rellic Core Library"
        DIC_H["DebugInfoCollector<br/>rellic/AST/DebugInfoCollector.h"]
        STRUCT_H["StructGenerator<br/>rellic/AST/StructGenerator.h"]
        SUB_H["SubprogramGenerator<br/>rellic/AST/SubprogramGenerator.h"]
        UTIL_H["BC/Util.h<br/>LoadModuleFromFile()"]
    end
    
    subgraph "External Dependencies"
        CLANG_AST["clang::AST"]
        CLANG_TOOL["clang::Tooling"]
        LLVM_IR["llvm::IR"]
        GFLAGS["gflags"]
        GLOG["glog"]
    end
    
    subgraph "HeaderGen.cpp"
        MAIN["main()"]
    end
    
    UTIL_H --> MAIN
    DIC_H --> MAIN
    STRUCT_H --> MAIN
    SUB_H --> MAIN
    
    CLANG_AST --> STRUCT_H
    CLANG_AST --> SUB_H
    CLANG_TOOL --> MAIN
    LLVM_IR --> UTIL_H
    GFLAGS --> MAIN
    GLOG --> MAIN
```

**Figure 5: Component Dependencies**

**Sources:** [tools/headergen/HeaderGen.cpp:8-21](), [tools/CMakeLists.txt:38-43]()

### Build Configuration

The tool is built as a standalone executable linked against the core Rellic library:

| Build Property | Value |
|----------------|-------|
| Target Name | `${PROJECT_NAME}-headergen` (evaluates to `rellic-headergen`) |
| Source Files | `tools/headergen/HeaderGen.cpp` |
| Libraries | `rellic`, `gflags::gflags`, `rellic_cxx_settings` |
| Install Location | `${CMAKE_INSTALL_BINDIR}` |

**Sources:** [tools/CMakeLists.txt:32-45](), [tools/CMakeLists.txt:127-138]()

### Compiler Arguments

When constructing the Clang AST unit, the tool passes specific compiler arguments to handle common patterns in decompiled code:

```cpp
std::vector<std::string> args{
  "-Wno-pointer-to-int-cast",  // Suppress pointer-to-int warnings
  "-Wno-pointer-sign",          // Suppress signed/unsigned pointer warnings
  "-target", module->getTargetTriple()  // Match original target architecture
};
```

These flags are necessary because debug information may contain type patterns that would normally generate warnings.

**Sources:** [tools/headergen/HeaderGen.cpp:96-98]()

---

## Use Cases

### 1. API Reconstruction

Extract header files from compiled libraries when source code is unavailable:
- Generate struct definitions for binary file formats
- Recover API interfaces from shared libraries
- Document undocumented binary protocols

### 2. Compatibility Layer Development

Create header files for interfacing with legacy binaries:
- Build compatibility shims for old libraries
- Create bindings for language interoperability
- Reverse engineer binary interfaces

### 3. Type Information Extraction

Extract only type declarations without function implementations:
```bash
rellic-headergen \
  --input=library.bc \
  --output=types.h \
  --generate_prototypes=false
```

This produces a minimal header with just structure and type definitions.

**Sources:** [tools/headergen/HeaderGen.cpp:29](), [tools/headergen/HeaderGen.cpp:104-108]()

---

## Limitations

| Limitation | Description | Reason |
|------------|-------------|--------|
| Requires Debug Info | Only generates declarations from DWARF metadata | No type recovery algorithms implemented |
| No Inline Functions | Cannot extract inline function definitions | Only processes declarations, not implementations |
| DWARF-Only | Cannot infer types from IR patterns | Relies entirely on debug metadata |
| Basic Formatting | Output may not match original formatting | Uses Clang's default AST printer |

To extract code from binaries without debug information, the full decompilation pipeline in [rellic-decomp](#4.1) must be used, though type recovery will be limited.

**Sources:** [tools/headergen/HeaderGen.cpp:94-108]()

---

## Comparison with Other Tools

| Tool | Purpose | Output | Debug Info Required |
|------|---------|--------|---------------------|
| `rellic-headergen` | Extract header declarations | Type definitions + prototypes | Yes |
| [rellic-decomp](#4.1) | Full decompilation | Complete C source code | Optional (improves quality) |
| [rellic-xref](#4.2) | Interactive exploration | Web-based AST visualization | Optional |

**Sources:** [tools/CMakeLists.txt:10-45]()

---

## Version Information

The tool includes comprehensive version reporting accessible via `--version`:

```cpp
Commit Hash: <hash>
Commit Date: <date>
Last commit by: <author> [<email>]
Commit Subject: [<subject>]
Using LLVM <version>
```

This information is generated at build time and compiled into the binary using the Rellic version system.

**Sources:** [tools/headergen/HeaderGen.cpp:33-60]()

---

# Page: IDA Pro Plugin

# IDA Pro Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/requirements.txt](scripts/requirements.txt)
- [scripts/run-on-anghabench.sh](scripts/run-on-anghabench.sh)
- [scripts/test-angha-1k.sh](scripts/test-angha-1k.sh)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/plugins/ida-rellic.py](tools/plugins/ida-rellic.py)
- [tools/xref/README.md](tools/xref/README.md)
- [tools/xref/www/index.html](tools/xref/www/index.html)

</details>



The IDA Pro plugin provides seamless integration of Rellic decompilation capabilities directly into the IDA Pro reverse engineering environment. This plugin allows users to decompile individual functions from within IDA using the Anvill lifting framework to bridge from binary code to LLVM bitcode, which is then processed by Rellic.

This document covers the plugin's architecture, installation, and usage. For information about the core decompilation engine that the plugin invokes, see [Decompilation Pipeline](#3.1). For other user-facing tools, see [Tools](#4).

## Overview

The IDA plugin is implemented as a single Python script that registers as an IDA action handler. It provides a right-click menu option and keyboard shortcut (Ctrl+Y) to decompile the function currently under the cursor. The plugin orchestrates a multi-stage pipeline involving Anvill for binary lifting, LLVM opt for preprocessing, and Rellic for final decompilation.

**Key Features:**
- Single-function decompilation triggered from IDA's disassembly view
- Integration with Anvill for specification-based binary lifting
- Automatic detection of required external tools
- Temporary working directory for debugging pipeline stages
- Output displayed in IDA's built-in custom viewer window

Sources: [tools/plugins/ida-rellic.py:1-187]()

## Installation

The plugin file is installed to `share/rellic/ida-rellic.py` as part of the standard Rellic installation when `RELLIC_ENABLE_INSTALL` is enabled. Users must manually load the plugin into IDA Pro.

### Prerequisites

The plugin requires the following external tools to be available in the system PATH:

| Tool | Purpose | Required Version |
|------|---------|------------------|
| `anvill-decompile-json` | Generate LLVM bitcode from Anvill specifications | LLVM 14 |
| `opt` | Apply LLVM optimization passes (specifically `-reg2mem`) | Any compatible version |
| `rellic-decomp` | Decompile LLVM bitcode to C source | Any compatible version |
| Remill semantics | Required by Anvill for instruction lifting | LLVM 14 |

The plugin expects Remill semantics to be located at `/usr/local/share/remill/14/semantics`.

Sources: [tools/CMakeLists.txt:149-155](), [tools/plugins/ida-rellic.py:38-64]()

## Architecture and Workflow

The following diagram illustrates the complete decompilation pipeline orchestrated by the IDA plugin:

```mermaid
graph TB
    IDA_CURSOR["IDA Cursor Position<br/>screen_ea"]
    GET_FUNC["ida_funcs.get_func_name()<br/>Identify function"]
    
    subgraph "Anvill Specification Generation"
        ANVILL_PROG["anvill.get_program()"]
        ADD_FUNC["add_function_definition(ea)"]
        PROTO["proto() → JSON spec"]
        SPEC_FILE["spec.json<br/>Temporary file"]
    end
    
    subgraph "External Tool Pipeline"
        ANVILL_BC["anvill-decompile-json<br/>-spec spec.json<br/>-bc_out out.bc<br/>-ir_out out.ir"]
        OPT_PASS["opt -reg2mem<br/>out.bc<br/>-o reg2mem.bc"]
        RELLIC_DECOMP["rellic-decomp<br/>--input reg2mem.bc<br/>--output out.c"]
    end
    
    subgraph "Output Display"
        READ_C["Read out.c"]
        VIEWER["simplecustviewer_t"]
        ADDLINE["AddLine() per line"]
        SHOW["Show() window"]
    end
    
    WORKDIR["Temporary Working Directory<br/>tempfile.mkdtemp()"]
    
    IDA_CURSOR --> GET_FUNC
    GET_FUNC --> ANVILL_PROG
    ANVILL_PROG --> ADD_FUNC
    ADD_FUNC --> PROTO
    PROTO --> SPEC_FILE
    
    SPEC_FILE --> WORKDIR
    WORKDIR --> ANVILL_BC
    ANVILL_BC --> OPT_PASS
    OPT_PASS --> RELLIC_DECOMP
    
    RELLIC_DECOMP --> READ_C
    READ_C --> VIEWER
    VIEWER --> ADDLINE
    ADDLINE --> SHOW
    
    style ANVILL_BC fill:#f9f9f9,stroke:#333,stroke-width:2px
    style OPT_PASS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RELLIC_DECOMP fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Decompilation Pipeline Flow**

Sources: [tools/plugins/ida-rellic.py:82-160]()

## Class Structure

The plugin implements a single action handler class that manages the entire decompilation workflow:

```mermaid
classDiagram
    class rellic_decompile_function_t {
        -_anvill_decompile_json_path: str
        -_rellic_decomp_path: str
        -_opt_path: str
        +__init__()
        +locate_external_programs() bool
        +display_output(window_name, decompiled_function)
        +activate(ctx)
        +update(ctx) int
    }
    
    class ida_kernwin_action_handler_t {
        <<interface>>
        +activate(ctx)*
        +update(ctx)*
    }
    
    class popup_hooks_t {
        +finish_populating_widget_popup(w, popup)
    }
    
    class ida_kernwin_UI_Hooks {
        <<interface>>
        +finish_populating_widget_popup(w, popup)*
    }
    
    rellic_decompile_function_t --|> ida_kernwin_action_handler_t
    popup_hooks_t --|> ida_kernwin_UI_Hooks
    
    note for rellic_decompile_function_t "Main decompilation action handler\nRegistered with action name:\n'decompile-with-rellic'\nShortcut: Ctrl+Y"
    
    note for popup_hooks_t "Hooks IDA right-click menu\nto attach decompilation action"
```

**Plugin Class Hierarchy**

Sources: [tools/plugins/ida-rellic.py:21-186]()

## Integration with Anvill

The plugin uses the Anvill library to bridge from binary code to LLVM bitcode. Anvill generates a specification that describes the function's calling convention, arguments, and basic blocks, which is then consumed by `anvill-decompile-json` to produce LLVM bitcode.

### Specification Generation Process

```mermaid
sequenceDiagram
    participant Plugin as rellic_decompile_function_t
    participant Anvill as anvill Python API
    participant Spec as spec.json
    participant AnvillTool as anvill-decompile-json
    participant BC as out.bc
    
    Plugin->>Plugin: Get cursor address (screen_ea)
    Plugin->>Anvill: anvill.get_program()
    Anvill-->>Plugin: Program object
    
    Plugin->>Anvill: program.add_function_definition(ea)
    Note over Anvill: Analyzes function at address<br/>Identifies calling convention<br/>Extracts control flow
    
    Plugin->>Anvill: program.proto()
    Anvill-->>Plugin: JSON specification dict
    
    Plugin->>Spec: json.dumps(proto, indent=2)
    Note over Spec: Specification includes:<br/>- Function signature<br/>- Register mappings<br/>- Basic blocks<br/>- Memory references
    
    Plugin->>AnvillTool: anvill-decompile-json<br/>-spec spec.json<br/>-bc_out out.bc
    AnvillTool->>Spec: Read specification
    AnvillTool->>BC: Generate LLVM bitcode
```

**Anvill Specification Workflow**

The specification file contains JSON-encoded data structures describing:
- Function entry point and name
- Calling convention details
- Register assignments
- Memory operands and stack variables
- Control flow graph structure

Sources: [tools/plugins/ida-rellic.py:90-115]()

## Tool Location and Validation

The plugin implements a robust tool location mechanism that searches for compatible versions of required executables:

```mermaid
graph TB
    INIT["__init__()"]
    LOCATE["locate_external_programs()"]
    
    subgraph "Tool Discovery"
        WHICH_OPT["which('opt')"]
        
        subgraph "Version Loop"
            CHECK_14["Check LLVM 14"]
            WHICH_ANVILL["which('anvill-decompile-json-14')"]
            WHICH_RELLIC["which('rellic-decomp')"]
            CHECK_SEMANTICS["Check /usr/local/share/remill/14/semantics"]
        end
    end
    
    SUCCESS["Store tool paths<br/>_opt_path<br/>_anvill_decompile_json_path<br/>_rellic_decomp_path"]
    FAIL["Raise RuntimeError"]
    
    INIT --> LOCATE
    LOCATE --> WHICH_OPT
    WHICH_OPT -->|None| FAIL
    WHICH_OPT -->|Found| CHECK_14
    
    CHECK_14 --> WHICH_ANVILL
    WHICH_ANVILL --> WHICH_RELLIC
    WHICH_RELLIC --> CHECK_SEMANTICS
    
    CHECK_SEMANTICS -->|Not found| FAIL
    CHECK_SEMANTICS -->|Found| SUCCESS
    
    SUCCESS --> INIT
```

**Tool Discovery Process**

The current implementation checks only LLVM 14, though the code structure (`llvm_version_list`) supports checking multiple versions. The plugin validates that all three tools are present and that Remill semantics are available before completing initialization.

Sources: [tools/plugins/ida-rellic.py:38-64]()

## Usage

### Loading the Plugin

1. Locate the plugin file: `<install_prefix>/share/rellic/ida-rellic.py`
2. In IDA Pro, use **File → Script file...** or press **Alt+F7**
3. Navigate to and execute `ida-rellic.py`
4. The plugin prints status messages to the IDA output window confirming tool locations

### Decompiling Functions

**Method 1: Keyboard Shortcut**
1. Position cursor anywhere within a function in the disassembly view
2. Press **Ctrl+Y**
3. Wait for decompilation to complete (progress shown in output window)
4. View results in the newly opened window titled with the function name

**Method 2: Context Menu**
1. Right-click within a function in the disassembly view
2. Select **"Decompile with rellic"** from the popup menu
3. View results as above

### Output Window

The decompiled C source code is displayed in IDA's `simplecustviewer_t` custom viewer, which provides:
- Syntax-highlighted text display
- Scrollable view with standard IDA navigation
- Window titled with the decompiled function's name
- Read-only view of the generated C code

Sources: [tools/plugins/ida-rellic.py:66-77](), [tools/plugins/ida-rellic.py:169-186]()

## Implementation Details

### Working Directory Management

The plugin creates a temporary directory for each decompilation operation using `tempfile.mkdtemp()`. This directory is **intentionally not deleted** to allow debugging of intermediate artifacts:

| File | Description |
|------|-------------|
| `spec.json` | Anvill specification in JSON format |
| `out.bc` | Initial LLVM bitcode from Anvill |
| `out.ir` | Human-readable LLVM IR (text format) |
| `reg2mem.bc` | Bitcode after applying `-reg2mem` pass |
| `out.c` | Final decompiled C source code |

The working directory path is printed to IDA's output window for reference.

Sources: [tools/plugins/ida-rellic.py:105-115]()

### reg2mem Preprocessing

Before invoking Rellic, the plugin runs LLVM's `opt` tool with the `-reg2mem` pass on the Anvill-generated bitcode:

```bash
opt -reg2mem out.bc -o=reg2mem.bc
```

This transformation converts SSA form registers back to memory operations (stack-based variables), which simplifies the decompilation process by reducing the number of temporary variables in the AST. This preprocessing aligns with Rellic's expectation for more memory-centric IR.

Sources: [tools/plugins/ida-rellic.py:131-142]()

### Error Handling

The plugin implements comprehensive error handling at each pipeline stage:

```mermaid
graph LR
    subgraph "Error Detection Points"
        E1["Function not found<br/>at cursor"]
        E2["Anvill function<br/>processing error"]
        E3["anvill-decompile-json<br/>subprocess failure"]
        E4["opt subprocess<br/>failure"]
        E5["rellic-decomp<br/>subprocess failure"]
    end
    
    subgraph "Error Reporting"
        PRINT["Print error message<br/>to IDA output window"]
        RETURN["Early return<br/>No output window created"]
    end
    
    E1 --> PRINT
    E2 --> PRINT
    E3 --> PRINT
    E4 --> PRINT
    E5 --> PRINT
    
    PRINT --> RETURN
```

**Error Handling Flow**

All subprocess calls use `subprocess.check_output()` with exception handling to capture stderr. Error messages include the full subprocess output for debugging.

Sources: [tools/plugins/ida-rellic.py:82-160]()

## Action Registration

The plugin registers its action handler with IDA's action system using a global registration call at module load time:

```python
ACTION_NAME = "decompile-with-rellic"

ida_kernwin.register_action(
    ida_kernwin.action_desc_t(
        ACTION_NAME,
        "Decompile with rellic",
        rellic_decompile_function_t(),
        "Ctrl+Y"))
```

The `popup_hooks_t` class extends `ida_kernwin.UI_Hooks` to dynamically attach the action to the disassembly view's context menu when it is populated. The hook filters for `BWN_DISASM` widget type to ensure the action only appears in the disassembly view.

Sources: [tools/plugins/ida-rellic.py:169-186]()

## Troubleshooting

### Common Issues

**Plugin fails to load with "Failed to locate rellic/anvill/remill/opt"**

- Verify all required tools are in system PATH: `which opt`, `which anvill-decompile-json-14`, `which rellic-decomp`
- Ensure Remill semantics are installed at `/usr/local/share/remill/14/semantics`
- Check that tools are built for compatible LLVM version (14)

**"The cursor is not located inside a function"**

- Ensure cursor is positioned within a recognized function body
- Use IDA's function analysis (press **P**) to define the function if needed
- Check that the address is not in the middle of data or undefined code

**Subprocess failures during decompilation**

- Examine the working directory (path printed to output window) to identify which stage failed
- Review `out.ir` to verify Anvill successfully lifted the function
- Check if `reg2mem.bc` was created to verify opt succeeded
- Manually run the failing tool with the intermediate files for detailed error messages

**Empty or incomplete decompilation output**

- Check IDA output window for warnings from Anvill about unsupported instructions
- Verify function has complete control flow (no indirect jumps to external code)
- Ensure function contains actual code (not just stub or external reference)

### Debug Workflow

For debugging pipeline issues, manually replay the decompilation using the preserved working directory:

```bash
# Assuming working directory is /tmp/tmp_xyz123/

# 1. Verify spec file is valid JSON
python3 -m json.tool /tmp/tmp_xyz123/spec.json

# 2. Manually run Anvill
anvill-decompile-json-14 -spec /tmp/tmp_xyz123/spec.json \
    -bc_out test.bc -ir_out test.ir

# 3. Apply reg2mem pass
opt -reg2mem test.bc -o=test_reg2mem.bc

# 4. Decompile with Rellic
rellic-decomp --input test_reg2mem.bc --output test.c
```

Sources: [tools/plugins/ida-rellic.py:105-115]()

## Limitations

- **Single-function scope**: The plugin decompiles one function at a time with no cross-function type inference or context
- **LLVM 14 only**: Current implementation hardcoded to LLVM 14 tools (though code structure supports multiple versions)
- **No provenance mapping**: Unlike rellic-xref, the IDA plugin does not provide bidirectional mappings between assembly and decompiled C source
- **Memory persistence**: Working directories accumulate in `/tmp` and are not automatically cleaned up
- **Synchronous operation**: IDA's UI blocks while decompilation runs; no progress indicator for long-running operations
- **Path assumptions**: Hardcoded Remill semantics path may not match all installation configurations

Sources: [tools/plugins/ida-rellic.py:38-64]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/diff_tests.yml](.github/workflows/diff_tests.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [README.md](README.md)
- [scripts/build-preset.sh](scripts/build-preset.sh)
- [scripts/build.sh](scripts/build.sh)
- [scripts/decompile.py](scripts/decompile.py)
- [scripts/roundtrip.py](scripts/roundtrip.py)

</details>



This document provides an overview of Rellic's build system, explaining how to build the project from source, the main components of the build configuration, and the various build options available. For information about Continuous Integration and Deployment, see [CI/CD Pipeline](#4.1). For testing details, see [Testing Framework](#4.2).

## Overview

Rellic uses CMake as its build system. The project is organized into a main library (`librellic`) and several executable tools that leverage this library. The build system manages dependencies, compilation settings, and testing integration.

### Build System Architecture

```mermaid
graph TD
    subgraph "Main Configuration"
        CMakeLists["CMakeLists.txt<br>Main project config"]
        Options["cmake/options.cmake<br>Build options"]
        Settings["cmake/settings.cmake<br>Build settings"]
    end

    subgraph "Component Definitions"
        LibCMake["lib/CMakeLists.txt<br>Library definition"]
        ToolsCMake["tools/CMakeLists.txt<br>Executables definition"]
        UnitTestCMake["unittests/<br>Unit tests"]
    end

    subgraph "Testing Scripts"
        RoundTrip["scripts/roundtrip.py<br>Roundtrip testing"]
        Decompile["scripts/decompile.py<br>Decompilation testing"]
        HeaderGenTest["scripts/test-headergen.py<br>Header generation testing"]
    end

    CMakeLists --> Options
    CMakeLists --> Settings
    CMakeLists --> LibCMake
    CMakeLists --> ToolsCMake
    CMakeLists --> UnitTestCMake
    CMakeLists --> RoundTrip
    CMakeLists --> Decompile
    CMakeLists --> HeaderGenTest
```

Sources: [CMakeLists.txt:9-146](), [lib/CMakeLists.txt:1-161](), [tools/CMakeLists.txt:1-158](), [scripts/roundtrip.py:1-139](), [scripts/decompile.py:1-80]()

## Dependencies

Rellic depends on several external libraries that are required for building:

| Dependency | Purpose | Minimum Version |
|------------|---------|----------------|
| gflags | Command-line flag parsing | - |
| glog | Logging framework | - |
| Z3 | Theorem prover | 4.8 |
| doctest | Unit testing framework | - |
| LLVM | Core libraries | - |
| Clang | C/C++ compiler infrastructure | - |

The dependencies are discovered using CMake's `find_package` mechanism:

```mermaid
graph TD
    subgraph "External Dependencies"
        GFLAGS["gflags"]
        GLOG["glog"]
        Z3["Z3 Theorem Prover"]
        DOCTEST["doctest"]
        LLVM["LLVM"]
        CLANG["Clang"]
    end

    subgraph "Rellic Components"
        LIBRELLIC["librellic"]
        TOOLS["Tools<br>rellic-decomp<br>rellic-headergen<br>rellic-xref<br>rellic-repl<br>rellic-dec2hex"]
    end

    GFLAGS --> TOOLS
    GLOG --> LIBRELLIC
    Z3 --> LIBRELLIC
    DOCTEST --> TESTS
    LLVM --> LIBRELLIC
    CLANG --> LIBRELLIC
```

Sources: [CMakeLists.txt:49-56](), [lib/CMakeLists.txt:112-122]()

## Build Configuration

### CMake Options

Rellic's build is controlled by several CMake options:

| Option | Description | Default |
|--------|-------------|---------|
| RELLIC_ENABLE_INSTALL | Enable installation targets | ON |
| RELLIC_ENABLE_TESTING | Enable testing | OFF |

These options can be specified when configuring the project with CMake:

```
cmake -DRELLIC_ENABLE_TESTING=ON ..
```

### C++ Settings

Rellic requires C++17 and sets up compiler flags for warnings and other settings:

```mermaid
graph TD
    CXX_SETTINGS["rellic_cxx_settings<br>Interface library"]
    COMPILER_FEATURES["C++17"]
    WARNING_FLAGS["Compiler warnings<br>-Werror<br>-pedantic"]

    CXX_SETTINGS --> COMPILER_FEATURES
    CXX_SETTINGS --> WARNING_FLAGS
    CXX_SETTINGS --> COMPONENTS["All Rellic components"]
```

Sources: [CMakeLists.txt:28-43]()

## Building from Source

### Basic Build Process

To build Rellic from source, follow these steps:

1. Clone the repository
2. Create a build directory
3. Configure with CMake
4. Build
5. Optionally install

```
git clone https://github.com/lifting-bits/rellic.git
cd rellic
mkdir build && cd build
cmake ..
make
```

### Build Outputs

The build generates the following artifacts:

| Component | Type | Description |
|-----------|------|-------------|
| librellic | Static Library | Core decompilation functionality |
| rellic-decomp | Executable | Batch decompilation tool |
| rellic-headergen | Executable | C header generation tool |
| rellic-xref | Executable | Web interface for interactive exploration |
| rellic-repl | Executable | Interactive command line |
| rellic-dec2hex | Executable | Utility for decimal to hex conversion |

```mermaid
graph TD
    subgraph "Output Artifacts"
        STATIC_LIB["librellic.a<br>Static Library"]
        EXECUTABLES["Executables"]
    end

    subgraph "Executables"
        DECOMP["rellic-decomp"]
        HEADERGEN["rellic-headergen"]
        XREF["rellic-xref"]
        REPL["rellic-repl"]
        DEC2HEX["rellic-dec2hex"]
    end

    STATIC_LIB --> DECOMP
    STATIC_LIB --> HEADERGEN
    STATIC_LIB --> XREF
    STATIC_LIB --> REPL
    STATIC_LIB --> DEC2HEX
```

Sources: [lib/CMakeLists.txt:92-102](), [tools/CMakeLists.txt:13-26](), [tools/CMakeLists.txt:32-45](), [tools/CMakeLists.txt:51-70](), [tools/CMakeLists.txt:76-105](), [tools/CMakeLists.txt:110-123]()

## Testing Integration

The build system integrates with several types of tests:

### Unit Tests

C++ unit tests using the doctest framework:

```
cmake -DRELLIC_ENABLE_TESTING=ON ..
make
ctest -V
```

### Roundtrip Tests

Tests that verify complete decompilation and recompilation:

```mermaid
flowchart LR
    subgraph "Roundtrip Test Flow"
        direction LR
        SOURCE["C Source"] --> COMPILE["Compile to LLVM IR"]
        COMPILE --> DECOMPILE["Decompile with Rellic"]
        DECOMPILE --> RECOMPILE["Recompile C Output"]
        RECOMPILE --> VERIFY["Verify Behavior"]
    end
```

Sources: [CMakeLists.txt:125-128](), [scripts/roundtrip.py:67-99]()

### Translation Tests

Tests that verify decompilation produces valid C code:

```mermaid
flowchart LR
    subgraph "Translation Test Flow"
        direction LR
        SOURCE["C Source"] --> COMPILE["Compile to LLVM IR"]
        COMPILE --> DECOMPILE["Decompile with Rellic"]
        DECOMPILE --> VERIFY["Verify C Output Exists"]
    end
```

Sources: [CMakeLists.txt:131-134](), [scripts/roundtrip.py:67-99]()

### Decompilation Tests

Tests that verify files can be decompiled:

```mermaid
flowchart LR
    subgraph "Decompile Test Flow"
        direction LR
        BC["LLVM Bitcode"] --> DECOMPILE["Decompile with Rellic"]
        DECOMPILE --> VERIFY["Verify Successful Decompilation"]
    end
```

Sources: [CMakeLists.txt:137-140](), [scripts/decompile.py:36-48]()

## Installation

If `RELLIC_ENABLE_INSTALL` is enabled, the build system generates installation targets:

```
cmake -DRELLIC_ENABLE_INSTALL=ON ..
make install
```

The installation includes:
- Library files
- Header files
- Executables
- Web assets for rellic-xref
- IDA plugin

Sources: [CMakeLists.txt:62-88](), [lib/CMakeLists.txt:136-160](), [tools/CMakeLists.txt:126-157]()

## Docker Support

While not directly visible in the provided source files, Docker support is available for Rellic. The Docker container provides a consistent environment for building and running Rellic. For more information about Docker support, see [Docker Support](#3.2).

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/diff_tests.yml](.github/workflows/diff_tests.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [scripts/build.sh](scripts/build.sh)
- [scripts/decompile.py](scripts/decompile.py)
- [scripts/roundtrip.py](scripts/roundtrip.py)

</details>



This guide provides step-by-step instructions for building Rellic from source code. Rellic supports building on Linux (Ubuntu 22.04+) and macOS (13+) with LLVM 16. The recommended approach uses the `scripts/build.sh` script, which automatically downloads pre-built dependencies and configures the build system.

## Prerequisites

### System Requirements

Rellic requires the following system packages to be installed before building:

**Linux (Ubuntu/Debian):**
```shell
sudo apt update
sudo apt install \
    git \
    python3 \
    wget \
    unzip \
    pixz \
    xz-utils \
    cmake \
    curl \
    build-essential \
    lsb-release \
    zlib1g-dev \
    libomp-dev \
    doctest-dev
```

**macOS:**
```shell
brew install ninja cmake
```

Sources: [README.md:207-224](), [.github/workflows/ci.yml:50-55]()

### Minimum Versions

| Requirement | Version |
|------------|---------|
| CMake | 3.21 or later |
| C++ Compiler | C++17 support required |
| Python | 3.x |
| Git | Latest |

If your distribution doesn't include CMake 3.21 or later, install it from the official source at <https://apt.kitware.com/> for Ubuntu systems.

Sources: [CMakeLists.txt:9](), [README.md:226-227]()

### Build Dependencies

The following dependencies are automatically downloaded by the build script from the [cxx-common](https://github.com/lifting-bits/cxx-common) repository:

| Dependency | Version | Purpose |
|-----------|---------|---------|
| LLVM | 16 | Compiler infrastructure, IR manipulation |
| Clang | 16 | C/C++ frontend, AST generation |
| Z3 | 4.8+ | SMT solver for condition simplification |
| gflags | Latest | Command-line flag parsing |
| glog | Latest | Logging framework |

Sources: [README.md:184-196](), [CMakeLists.txt:49-55]()

## Obtaining the Source Code

Clone the Rellic repository with its submodules:

```shell
git clone --recurse-submodules https://github.com/lifting-bits/rellic.git
cd rellic
```

The `--recurse-submodules` flag is essential as Rellic depends on external repositories included as Git submodules.

Sources: [README.md:229-232]()

## Building with build.sh (Recommended)

The `scripts/build.sh` script is the recommended way to build Rellic. It handles downloading pre-built dependencies, configuring CMake, and packaging the build artifacts.

### Build Process Overview

```mermaid
flowchart LR
    subgraph "DownloadLibraries"
        DetectOS["Detect OS and Architecture"]
        DownloadCXX["Download cxx-common from GitHub"]
        ExtractDeps["Extract vcpkg dependencies"]
    end
    
    subgraph "Configure"
        SetupCMake["cmake -G Ninja"]
        VCPKGToolchain["Set vcpkg toolchain"]
        SetPrefix["Set install prefix"]
    end
    
    subgraph "Build"
        NinjaBuild["ninja build"]
        RunTests["Run CTest"]
    end
    
    subgraph "Package"
        CreateDESTDIR["Create install directory"]
        CMakeInstall["cmake --target install"]
        CPack["cpack - create deb/rpm/tgz"]
    end
    
    DetectOS --> DownloadCXX
    DownloadCXX --> ExtractDeps
    ExtractDeps --> SetupCMake
    SetupCMake --> VCPKGToolchain
    VCPKGToolchain --> SetPrefix
    SetPrefix --> NinjaBuild
    NinjaBuild --> RunTests
    RunTests --> CreateDESTDIR
    CreateDESTDIR --> CMakeInstall
    CMakeInstall --> CPack
```

Sources: [scripts/build.sh:215-299]()

### Basic Build Command

```shell
./scripts/build.sh --llvm-version 16
```

This command:
1. Creates a `rellic-build` directory in the current working directory
2. Downloads pre-built LLVM and dependencies to `../lifting-bits-downloads`
3. Configures CMake with the vcpkg toolchain
4. Builds Rellic using Ninja
5. Creates installable packages (`.deb`, `.rpm`, `.tar.gz`)

Sources: [scripts/build.sh:234-299](), [README.md:235-241]()

### Build Script Options

The build script accepts several command-line options:

| Option | Description | Example |
|--------|-------------|---------|
| `--llvm-version` | Specify LLVM version (default: 16) | `--llvm-version 16` |
| `--prefix` | Change installation prefix (default: `/usr/local`) | `--prefix /opt/rellic` |
| `--build-dir` | Specify build directory | `--build-dir ./my-build` |
| `--download-dir` | Specify download directory for dependencies | `--download-dir /tmp/deps` |
| `--debug` | Build with debug symbols | `--debug` |
| `--install` | Install only, skip packaging | `--install` |
| `--extra-cmake-args` | Pass additional CMake arguments | `--extra-cmake-args "-DSOME_FLAG=ON"` |

Sources: [scripts/build.sh:319-406]()

### Build Output Structure

After building, the following structure is created:

```
rellic-build/
├── tools/
│   ├── rellic-decomp          # Main decompiler executable
│   ├── rellic-headergen        # Header generator
│   ├── rellic-xref             # Interactive web interface
│   └── rellic-repl             # REPL interface
├── lib/
│   └── librellic.a             # Rellic library
├── *.deb                        # Debian package
├── *.rpm                        # RPM package
└── *.tar.gz                     # Tarball package
```

Sources: [.github/workflows/ci.yml:80-122]()

## Installing the Build

After building, install the Debian package (on Ubuntu/Debian systems):

```shell
sudo dpkg -i rellic-build/*.deb
```

Or use the install-only mode of the build script:

```shell
./scripts/build.sh --llvm-version 16 --install
```

This installs Rellic to the prefix directory (default: `/usr/local`).

Sources: [README.md:240-241](), [scripts/build.sh:252-264]()

## Verifying the Build

Test the installation by running the decompiler:

```shell
# If installed via package
rellic-decomp --version

# If built but not installed
./rellic-build/tools/rellic-decomp --version
```

Run a simple decompilation test:

```shell
# Generate test bitcode
clang-16 -emit-llvm -c ./tests/tools/decomp/issue_4.c -o /tmp/test.bc

# Decompile
./rellic-build/tools/rellic-decomp --input /tmp/test.bc --output /dev/stdout
```

Sources: [README.md:244-250](), [.github/workflows/ci.yml:94-95]()

## Building on macOS

macOS builds require the pre-built cxx-common dependencies for LLVM 16. After obtaining these dependencies, configure and build manually:

```shell
cmake \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo \
  -DCMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake \
  -DVCPKG_TARGET_TRIPLET=x64-osx-rel \
  -DRELLIC_ENABLE_TESTING=OFF \
  -DCMAKE_C_COMPILER=`which clang` \
  -DCMAKE_CXX_COMPILER=`which clang++` \
  /path/to/rellic

make -j8
```

The build script also supports macOS:

```shell
./scripts/build.sh --llvm-version 16
```

Sources: [README.md:253-267](), [scripts/build.sh:152-172]()

## Alternative Build Methods

### Using CMake Presets

Rellic provides CMake presets for common configurations. This requires setting environment variables:

```shell
export CMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake
export INSTALL_DIR=/path/to/install

./scripts/build-preset.sh debug
```

Available presets:
- `debug` - Debug build with symbols
- `release` - Optimized release build
- `asan` - Debug build with AddressSanitizer

For more details on CMake presets, see [CMake Presets](5.2).

Sources: [.github/workflows/ci.yml:70-78](), [scripts/build-preset.sh:1-161]()

### Manual CMake Configuration

For advanced users who want full control:

```shell
mkdir build && cd build

cmake -G Ninja \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo \
  -DCMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake \
  -DVCPKG_TARGET_TRIPLET=x64-linux-rel \
  -DRELLIC_ENABLE_TESTING=ON \
  ..

ninja
```

Key CMake options:

| Option | Default | Description |
|--------|---------|-------------|
| `RELLIC_ENABLE_TESTING` | ON | Enable test suite |
| `RELLIC_ENABLE_INSTALL` | ON | Enable installation targets |
| `CMAKE_INSTALL_PREFIX` | `/usr/local` | Installation directory |

Sources: [CMakeLists.txt:9-89](), [.github/workflows/ci.yml:222-228]()

## Building with Docker

Docker provides an isolated build environment with all dependencies pre-installed. Build the Docker image:

```shell
docker build . \
  -t rellic:llvm16-ubuntu22.04 \
  -f Dockerfile \
  --build-arg UBUNTU_VERSION=22.04 \
  --build-arg LLVM_VERSION=16 \
  --build-arg ARCH=amd64
```

The Docker build process:
1. Uses `ghcr.io/lifting-bits/cxx-common/vcpkg-builder` base image
2. Clones Rellic repository
3. Runs `scripts/build.sh`
4. Creates a minimal runtime image with only the executables

Run decompilation using the Docker image:

```shell
docker run --rm -t -i \
  -v $(pwd):/test -w /test \
  -u $(id -u):$(id -g) \
  rellic:llvm16-ubuntu22.04 \
  --input /test/input.bc --output /dev/stdout
```

Pre-built Docker images are available on Docker Hub at `lifting-bits/rellic` and GitHub Container Registry.

Sources: [README.md:270-309](), [.github/workflows/ci.yml:245-261](), [Dockerfile]()

## Running Tests

Rellic includes comprehensive test suites to validate the build. Run tests after building:

```shell
cd rellic-build
CTEST_OUTPUT_ON_FAILURE=1 cmake --build . --verbose --target test
```

### Test Suites

```mermaid
flowchart TD
    subgraph "Test Infrastructure"
        CTest["CMake CTest runner"]
    end
    
    subgraph "Unit Tests"
        Doctest["C++ unit tests (doctest)"]
    end
    
    subgraph "Integration Tests"
        Roundtrip["roundtrip.py"]
        Decompile["decompile.py"]
        Headergen["test-headergen.py"]
    end
    
    subgraph "Test Validation"
        CompileC["Compile C source"]
        GenBC["Generate bitcode"]
        DecompBC["Decompile bitcode"]
        RecompileC["Recompile output"]
        CompareExec["Compare execution"]
    end
    
    CTest --> Doctest
    CTest --> Roundtrip
    CTest --> Decompile
    CTest --> Headergen
    
    Roundtrip --> CompileC
    CompileC --> GenBC
    GenBC --> DecompBC
    DecompBC --> RecompileC
    RecompileC --> CompareExec
```

| Test Suite | Script | Description |
|------------|--------|-------------|
| Unit Tests | Built-in | C++ tests using doctest framework |
| Roundtrip | `roundtrip.py` | Compile → Decompile → Recompile → Verify behavior matches |
| Translation | `decompile.py` | Verify bitcode can be decompiled to C |
| Header Generation | `test-headergen.py` | Verify header file generation from bitcode |

The roundtrip tests are particularly thorough, testing with multiple optimization levels (`-O1`, `-O2`, `-O3`, `-g3`) to ensure correctness across different compiler optimizations.

Sources: [CMakeLists.txt:107-145](), [scripts/roundtrip.py:67-99](), [README.md:311-319](), [.github/workflows/ci.yml:63-68]()

## Installation

When `RELLIC_ENABLE_INSTALL` is enabled, Rellic configures installation targets that install:
- Executables
- Libraries
- Headers
- CMake package configuration files

The install location is determined by `CMAKE_INSTALL_PREFIX`, which defaults to `/usr/local` on Unix-like systems and `C:/` on Windows.

Sources: [CMakeLists.txt:20-22](), [CMakeLists.txt:62-88](), [cmake/settings.cmake:14-21]()

## Packaging

Rellic includes configuration for generating distributable packages:

| Package Type | Platform |
|--------------|----------|
| DEB | Debian-based Linux |
| RPM | RedHat-based Linux |
| ZIP | Cross-platform |

Package metadata is defined in `packaging.cmake`.

Sources: [cmake/packaging.cmake:1-36]()

---

# Page: CMake Presets

# CMake Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [scripts/build-preset.sh](scripts/build-preset.sh)
- [scripts/decompile.py](scripts/decompile.py)
- [scripts/roundtrip.py](scripts/roundtrip.py)

</details>



## Purpose and Scope

This document describes the CMake preset system used to configure and build Rellic with various build types and target architectures. The preset system, defined in [CMakePresets.json](), provides standardized build configurations for debug, release, and address sanitizer (ASAN) builds across x64 and arm64 architectures using vcpkg dependency management.

For information about the overall build process and dependencies, see [Building from Source](#5.1). For Docker-based builds, see [Docker Support](#5.3).

Sources: [CMakePresets.json]()

## Preset System Overview

Rellic provides six primary build configurations through CMake presets, organized as a matrix of build types and architectures:

| Build Type | x64 Preset | arm64 Preset |
|------------|------------|--------------|
| Debug | `vcpkg-x64-dbg` | `vcpkg-arm64-dbg` |
| Release | `vcpkg-x64-rel` | `vcpkg-arm64-rel` |
| ASAN (Debug) | `vcpkg-x64-asan` | `vcpkg-arm64-asan` |

Each configuration requires specific environment variables and produces builds optimized for different use cases: development debugging, production deployment, or memory error detection.

Sources: [CMakePresets.json:8-118]()

### Preset Inheritance Hierarchy

```mermaid
graph TB
    subgraph "Hidden Base Presets"
        debug_flags["debug-flags<br/>CMAKE_BUILD_TYPE=Debug<br/>-O0 -gfull"]
        release_flags["release-flags<br/>CMAKE_BUILD_TYPE=Release"]
        asan_flags["asan-flags<br/>-O1 -fsanitize=address"]
        
        x86_64["x86_64<br/>VCPKG_ARCH=x64"]
        arm64["arm64<br/>VCPKG_ARCH=arm64"]
        
        vcpkg_common["vcpkg-common<br/>Ninja generator<br/>VCPKG_TARGET_TRIPLET<br/>CMAKE_TOOLCHAIN_FILE"]
        
        vcpkg_debug["vcpkg-debug"]
        vcpkg_release["vcpkg-release"]
        vcpkg_asan["vcpkg-asan"]
    end
    
    subgraph "Concrete Configure Presets"
        x64_dbg["vcpkg-x64-dbg"]
        x64_rel["vcpkg-x64-rel"]
        x64_asan["vcpkg-x64-asan"]
        arm64_dbg["vcpkg-arm64-dbg"]
        arm64_rel["vcpkg-arm64-rel"]
        arm64_asan["vcpkg-arm64-asan"]
    end
    
    debug_flags --> vcpkg_debug
    release_flags --> vcpkg_release
    asan_flags --> vcpkg_asan
    
    vcpkg_common --> vcpkg_debug
    vcpkg_common --> vcpkg_release
    vcpkg_common --> vcpkg_asan
    
    vcpkg_debug --> x64_dbg
    vcpkg_debug --> arm64_dbg
    
    vcpkg_release --> x64_rel
    vcpkg_release --> arm64_rel
    
    vcpkg_asan --> x64_asan
    vcpkg_asan --> arm64_asan
    
    x86_64 --> x64_dbg
    x86_64 --> x64_rel
    x86_64 --> x64_asan
    
    arm64 --> arm64_dbg
    arm64 --> arm64_rel
    arm64 --> arm64_asan
```

The preset system uses CMake's inheritance mechanism to compose configurations from reusable base presets. Hidden presets (marked with `"hidden": true`) provide common settings that are combined by concrete presets.

Sources: [CMakePresets.json:10-118]()

## Configure Presets

### Base Configuration Presets

#### debug-flags
Configures debug builds with maximum debugging information and no optimization:

```
CMAKE_BUILD_TYPE: Debug
CMAKE_C_FLAGS: -fno-omit-frame-pointer -fno-optimize-sibling-calls -gfull -O0
CMAKE_CXX_FLAGS: -fno-omit-frame-pointer -fno-optimize-sibling-calls -gfull -O0
```

Sources: [CMakePresets.json:10-16]()

#### asan-flags
Configures address sanitizer builds with minimal optimization to preserve stack traces:

```
CMAKE_C_FLAGS: -fno-omit-frame-pointer -fno-optimize-sibling-calls -gfull -O1 
               -fsanitize=address -ffunction-sections -fdata-sections
CMAKE_CXX_FLAGS: (same as C_FLAGS)
```

Inherits from `debug-flags` and overrides optimization level to `-O1` for better ASAN performance.

Sources: [CMakePresets.json:19-26]()

#### release-flags
Configures release builds with compiler default optimizations:

```
CMAKE_BUILD_TYPE: Release
```

Sources: [CMakePresets.json:28-33]()

#### vcpkg-common
Provides common vcpkg integration settings:

```
binaryDir: $env{INSTALL_DIR}/build/rellic
generator: Ninja
CMAKE_TOOLCHAIN_FILE: $env{CMAKE_TOOLCHAIN_FILE}
CMAKE_INSTALL_PREFIX: $env{INSTALL_DIR}/install
VCPKG_TARGET_TRIPLET: $env{VCPKG_TARGET_TRIPLET}
RELLIC_ENABLE_TESTING: ON
```

Sources: [CMakePresets.json:57-67]()

### Architecture Presets

#### x86_64
Sets architecture to x64:

```
VCPKG_ARCH: x64
architecture.value: x64
architecture.strategy: external
```

Sources: [CMakePresets.json:46-55]()

#### arm64
Sets architecture to arm64:

```
VCPKG_ARCH: arm64
architecture.value: arm64
architecture.strategy: external
```

Sources: [CMakePresets.json:35-44]()

### Concrete Configure Presets

Each concrete preset combines build type and architecture settings:

| Preset Name | Inherits From | Description |
|-------------|---------------|-------------|
| `vcpkg-x64-dbg` | `vcpkg-debug`, `x86_64` | Debug build for x64 |
| `vcpkg-x64-rel` | `vcpkg-release`, `x86_64` | Release build for x64 |
| `vcpkg-x64-asan` | `vcpkg-asan`, `x86_64` | ASAN build for x64 |
| `vcpkg-arm64-dbg` | `vcpkg-debug`, `arm64` | Debug build for arm64 |
| `vcpkg-arm64-rel` | `vcpkg-release`, `arm64` | Release build for arm64 |
| `vcpkg-arm64-asan` | `vcpkg-asan`, `arm64` | ASAN build for arm64 |

Sources: [CMakePresets.json:84-118]()

## Build Presets

Build presets specify how to invoke the build tool after configuration:

```mermaid
graph LR
    subgraph "Hidden Build Base Presets"
        build_base_debug["build-base-debug<br/>configuration: Debug"]
        build_base_release["build-base-release<br/>configuration: Release"]
        build_base_asan["build-base-asan<br/>configuration: Debug"]
    end
    
    subgraph "Concrete Build Presets"
        x64_dbg_build["x64-dbg<br/>configurePreset: vcpkg-x64-dbg"]
        x64_rel_build["x64-rel<br/>configurePreset: vcpkg-x64-rel"]
        x64_asan_build["x64-asan<br/>configurePreset: vcpkg-x64-asan"]
        arm64_dbg_build["arm64-dbg<br/>configurePreset: vcpkg-arm64-dbg"]
        arm64_rel_build["arm64-rel<br/>configurePreset: vcpkg-arm64-rel"]
        arm64_asan_build["arm64-asan<br/>configurePreset: vcpkg-arm64-asan"]
    end
    
    build_base_debug --> x64_dbg_build
    build_base_debug --> arm64_dbg_build
    
    build_base_release --> x64_rel_build
    build_base_release --> arm64_rel_build
    
    build_base_asan --> x64_asan_build
    build_base_asan --> arm64_asan_build
```

Each build preset references its corresponding configure preset and specifies the build configuration to use.

Sources: [CMakePresets.json:120-175]()

## Required Environment Variables

The preset system requires three environment variables to be set before use:

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `CMAKE_TOOLCHAIN_FILE` | Path to vcpkg CMake toolchain | `/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake` |
| `INSTALL_DIR` | Root installation directory | `/opt/rellic` |
| `VCPKG_TARGET_TRIPLET` | Target platform triplet | `x64-linux-rel`, `arm64-osx-rel` |

The `VCPKG_TARGET_TRIPLET` follows the format `{arch}-{os}-{suffix}` where:
- `arch`: `x64` or `arm64`
- `os`: `linux` or `osx`
- `suffix`: empty string for debug vcpkg, `-rel` for release vcpkg, `-asan` for ASAN vcpkg

Sources: [CMakePresets.json:59-65](), [scripts/build-preset.sh:13-27]()

## Build Type Configurations

### Debug Build Configuration

Debug builds prioritize debuggability over performance:

```
CMAKE_BUILD_TYPE: Debug
Optimization: -O0
Frame Pointer: -fno-omit-frame-pointer (always preserved)
Sibling Calls: -fno-optimize-sibling-calls (disabled)
Debug Info: -gfull (maximum debug information)
Testing: RELLIC_ENABLE_TESTING=ON
```

Typical use cases:
- Development and debugging
- Running under GDB/LLDB
- Analyzing crash dumps

Sources: [CMakePresets.json:10-16]()

### Release Build Configuration

Release builds optimize for performance and binary size:

```
CMAKE_BUILD_TYPE: Release
Optimization: (compiler default, typically -O3)
Testing: RELLIC_ENABLE_TESTING=ON
```

Typical use cases:
- Production deployments
- Performance benchmarking
- Distribution packages

Sources: [CMakePresets.json:28-33]()

### ASAN Build Configuration

Address sanitizer builds enable runtime memory error detection:

```
CMAKE_BUILD_TYPE: Debug (for symbol information)
Optimization: -O1 (minimal optimization for better error traces)
Sanitizer: -fsanitize=address
Frame Pointer: -fno-omit-frame-pointer (required for ASAN)
Sections: -ffunction-sections -fdata-sections
Testing: RELLIC_ENABLE_TESTING=ON
```

Typical use cases:
- Detecting memory leaks, buffer overflows, use-after-free
- Running test suites with memory error detection
- Pre-release validation

Sources: [CMakePresets.json:19-26]()

## Using Presets via build-preset.sh

The [scripts/build-preset.sh]() script provides a high-level interface to the preset system, automating architecture detection and environment setup.

### Build Workflow with build-preset.sh

```mermaid
graph TB
    start["build-preset.sh debug|release|asan"]
    
    sanity["Sanity Check:<br/>CMAKE_TOOLCHAIN_FILE set?<br/>INSTALL_DIR set?"]
    
    detect_arch["Detect Architecture:<br/>uname -m → x64 or arm64"]
    
    detect_os["Detect OS:<br/>uname -s → linux or osx"]
    
    set_triplet["Set VCPKG_TARGET_TRIPLET:<br/>{arch}-{os}{suffix}"]
    
    configure["cmake --preset vcpkg-{arch}-{type}"]
    
    build["cmake --build --preset {arch}-{type}"]
    
    install["cmake --build --preset {arch}-{type}<br/>--target install"]
    
    success["Build and Install Complete"]
    
    start --> sanity
    sanity -->|OK| detect_arch
    sanity -->|FAIL| error_env["Exit: Set environment variables"]
    
    detect_arch --> detect_os
    detect_os --> set_triplet
    set_triplet --> configure
    
    configure -->|Success| build
    configure -->|Fail| error_config["Exit: See {project}-configure.log"]
    
    build -->|Success| install
    build -->|Fail| error_build["Exit: See {project}-build.log"]
    
    install -->|Success| success
    install -->|Fail| error_install["Exit: See {project}-build.log"]
```

Sources: [scripts/build-preset.sh:1-162]()

### Architecture and OS Detection

The script automatically determines the target platform:

```bash
# Architecture detection (lines 44-57)
uname -m:
  aarch64, arm64 → "arm64"
  x86_64 → "x64"

# OS detection (lines 59-72)
uname -s:
  Darwin → "osx"
  Linux → "linux"
```

Sources: [scripts/build-preset.sh:44-72]()

### VCPKG Target Triplet Construction

The script constructs the vcpkg triplet based on build type and platform:

| Build Type | Suffix | Example Triplet |
|------------|--------|-----------------|
| `debug` | `` (empty) | `x64-linux` |
| `release` | `-rel` | `x64-linux-rel` |
| `asan` | `-asan` | `arm64-osx-asan` |

```bash
# Triplet construction (line 125)
VCPKG_TARGET_TRIPLET=${ARCH}-${OS}${VCPKG_SUFFIX}
```

Sources: [scripts/build-preset.sh:8-126]()

### Usage Examples

#### Debug Build
```bash
export CMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake
export INSTALL_DIR=/opt/rellic
./scripts/build-preset.sh debug
```

This executes:
1. `cmake --preset vcpkg-{arch}-dbg`
2. `cmake --build --preset {arch}-dbg --parallel`
3. `cmake --build --preset {arch}-dbg --target install --parallel`

Sources: [scripts/build-preset.sh:133-161]()

#### Release Build with Custom CMake Flags
```bash
export CMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake
export INSTALL_DIR=/opt/rellic
./scripts/build-preset.sh release -- -DCMAKE_CXX_COMPILER=clang++
```

Arguments after `--` are passed directly to the configure step.

Sources: [scripts/build-preset.sh:110-131]()

#### ASAN Build Against Debug vcpkg
```bash
export CMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake
export INSTALL_DIR=/opt/rellic
./scripts/build-preset.sh --debug-vcpkg asan
```

The `--debug-vcpkg` flag uses debug vcpkg libraries instead of release libraries for ASAN builds.

Sources: [scripts/build-preset.sh:93-109]()

## Integration with CI/CD

The preset system is used extensively in GitHub Actions workflows for continuous integration:

```mermaid
graph TB
    subgraph "GitHub Actions CI"
        ci_linux["Linux CI Job"]
        ci_macos["macOS CI Job"]
    end
    
    subgraph "Build Matrix"
        linux_dbg["vcpkg-x64-dbg"]
        linux_rel["vcpkg-x64-rel"]
        macos_dbg["vcpkg-arm64-dbg"]
        macos_rel["vcpkg-arm64-rel"]
    end
    
    subgraph "Test Execution"
        ctest["ctest"]
        roundtrip["scripts/roundtrip.py"]
        decompile["scripts/decompile.py"]
    end
    
    ci_linux --> linux_dbg
    ci_linux --> linux_rel
    ci_macos --> macos_dbg
    ci_macos --> macos_rel
    
    linux_dbg --> ctest
    linux_rel --> ctest
    macos_dbg --> ctest
    macos_rel --> ctest
    
    ctest --> roundtrip
    ctest --> decompile
```

The CI workflows use the same preset configurations to ensure consistent builds across development and automated testing environments.

Sources: [CMakeLists.txt:107-146](), [scripts/roundtrip.py](), [scripts/decompile.py]()

## Test Integration

When `RELLIC_ENABLE_TESTING` is enabled (default in all presets), CMake registers several test targets:

| Test Name | Script | Purpose |
|-----------|--------|---------|
| `test_roundtrip_rebuild` | [scripts/roundtrip.py]() | Full C→BC→C→compile→execute validation |
| `test_roundtrip_translate_only` | [scripts/roundtrip.py]() | Decompilation without recompilation |
| `test_decompile` | [scripts/decompile.py]() | Basic decompilation tests |
| `test_headergen` | [scripts/test-headergen.py]() | Header generation tests |

Tests are invoked via `ctest` after building:

```bash
cmake --preset vcpkg-x64-dbg
cmake --build --preset x64-dbg
cd $INSTALL_DIR/build/rellic
ctest
```

Sources: [CMakeLists.txt:107-146](), [scripts/roundtrip.py:1-139](), [scripts/decompile.py:1-80]()

## Directory Structure

The preset system creates the following directory structure:

```
$INSTALL_DIR/
├── build/
│   └── rellic/              # Binary directory (CMAKE_BINARY_DIR)
│       ├── bin/
│       ├── lib/
│       └── ...
└── install/                 # Install prefix (CMAKE_INSTALL_PREFIX)
    ├── bin/
    │   ├── rellic-decomp
    │   ├── rellic-xref
    │   └── ...
    ├── lib/
    └── include/
```

All presets share the same binary directory structure but write to different subdirectories based on architecture and build type. The install directory is shared across all builds unless overridden.

Sources: [CMakePresets.json:59-65]()

---

# Page: Docker Support

# Docker Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/diff_tests.yml](.github/workflows/diff_tests.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [scripts/build.sh](scripts/build.sh)
- [scripts/docker-decomp-entrypoint.sh](scripts/docker-decomp-entrypoint.sh)

</details>



This page documents how to use Docker with the Rellic decompiler. Docker provides a containerized environment that includes all necessary dependencies, making it easier to run Rellic without setting up a complex development environment.

For information about building Rellic from source without Docker, see [Build System](#3).

## Pre-Built Docker Images

Pre-built Docker images are available from multiple registries:

| Registry | Image Path |
|----------|------------|
| Docker Hub | `lifting-bits/rellic` |
| GitHub Container Registry | `ghcr.io/lifting-bits/rellic/rellic-llvm16-ubuntu22.04-amd64` |
| GitHub Packages (legacy) | `docker.pkg.github.com/lifting-bits/rellic/rellic-llvm*-ubuntu*-amd64` |

Sources: [README.md:197-199](), [.github/workflows/ci.yml:258]()

## Docker Container Architecture

Rellic uses a multi-stage Docker build process defined in [Dockerfile]() to create efficient container images while minimizing final image size.

**Diagram: Multi-Stage Docker Build Process**

```mermaid
graph TB
    subgraph "Stage 1: base"
        BaseImage["FROM ubuntu:${UBUNTU_VERSION}"]
    end
    
    subgraph "Stage 2: deps"
        VcpkgBuilder["FROM ghcr.io/lifting-bits/cxx-common/vcpkg-builder-ubuntu-v2:${UBUNTU_VERSION}"]
        AptInstall["apt-get install:<br/>python3, ninja-build, pixz,<br/>gcc-multilib, ccache"]
    end
    
    subgraph "Stage 3: build"
        EnvVars["ENV TRAILOFBITS_LIBRARIES=/opt/trailofbits<br/>ENV CC=clang<br/>ENV CXX=clang++"]
        CopySource["COPY ./ ./"]
        BuildScript["RUN ./scripts/build.sh<br/>--llvm-version ${LLVM_VERSION}<br/>--prefix /opt/trailofbits<br/>--install"]
    end
    
    subgraph "Stage 4: install"
        CopyBinaries["COPY --from=build /opt/trailofbits"]
        CopyEntrypoint["COPY scripts/docker-decomp-entrypoint.sh"]
        SetEntrypoint["ENTRYPOINT [/opt/trailofbits/docker-decomp-entrypoint.sh]"]
    end
    
    BaseImage --> VcpkgBuilder
    VcpkgBuilder --> AptInstall
    AptInstall --> EnvVars
    EnvVars --> CopySource
    CopySource --> BuildScript
    BuildScript --> CopyBinaries
    CopyBinaries --> CopyEntrypoint
    CopyEntrypoint --> SetEntrypoint
```

Sources: [Dockerfile:1-50]()

### Build Stages

1. **base** ([Dockerfile:10]()): Minimal Ubuntu runtime image
2. **deps** ([Dockerfile:15-23]()): Extends `vcpkg-builder-ubuntu-v2` with build tools (ninja-build, pixz, gcc-multilib, ccache)
3. **build** ([Dockerfile:26-40]()): Compiles Rellic using [scripts/build.sh]() with clang/clang++ compilers
4. **install** ([Dockerfile:43-49]()): Final minimal image containing only `/opt/trailofbits` binaries and entrypoint script

## Building the Docker Image

To build the Rellic Docker image locally, use the `docker build` command:

```bash
UBUNTU=22.04
LLVM=16
docker build . \
  -t rellic:llvm${LLVM}-ubuntu${UBUNTU} \
  -f Dockerfile \
  --build-arg UBUNTU_VERSION=${UBUNTU} \
  --build-arg LLVM_VERSION=${LLVM}
```

Sources: [README.md:277-282]()

### Build Arguments

The [Dockerfile]() accepts the following build arguments:

| Argument | Description | Default | Used In |
|----------|-------------|---------|---------|
| `LLVM_VERSION` | LLVM version (16 is supported) | `16` | [Dockerfile:2]() |
| `UBUNTU_VERSION` | Ubuntu base image version | `22.04` | [Dockerfile:3]() |
| `ARCH` | Target architecture (amd64/arm64) | (none) | [.github/workflows/ci.yml:258]() |
| `DISTRO_BASE` | Computed: `ubuntu${UBUNTU_VERSION}` | `ubuntu22.04` | [Dockerfile:4]() |
| `BUILD_BASE` | Base image reference | `ubuntu:${UBUNTU_VERSION}` | [Dockerfile:5]() |
| `LIBRARIES` | Installation directory | `/opt/trailofbits` | [Dockerfile:6]() |

Sources: [Dockerfile:1-6]()

### CI/CD Docker Builds

The GitHub Actions workflow [.github/workflows/ci.yml]() automatically builds Docker images on push to master:

**Diagram: CI Docker Build Process**

```mermaid
graph LR
    Trigger["Push to master<br/>or Pull Request"]
    
    subgraph "Docker_Linux Job"
        Matrix["Matrix:<br/>llvm: 16<br/>ubuntu: 22.04"]
        DockerBuild["docker build<br/>-t docker.pkg.github.com/.../rellic-llvm16-ubuntu22.04-amd64<br/>--build-arg UBUNTU_VERSION=22.04<br/>--build-arg ARCH=amd64<br/>--build-arg LLVM_VERSION=16"]
        DockerTest["docker run --rm ...latest --version"]
    end
    
    Trigger --> Matrix
    Matrix --> DockerBuild
    DockerBuild --> DockerTest
```

Sources: [.github/workflows/ci.yml:245-262]()

The workflow:
1. Checks out the repository with submodules ([.github/workflows/ci.yml:252-255]())
2. Builds the image with matrix parameters ([.github/workflows/ci.yml:256-258]())
3. Tests the image by running `--version` ([.github/workflows/ci.yml:259-261]())

## Running the Docker Container

The container's entrypoint is configured to execute `rellic-decomp` via [scripts/docker-decomp-entrypoint.sh](), which forwards all command-line arguments.

**Diagram: Docker Container Execution Flow**

```mermaid
graph LR
    subgraph "Host System"
        InputBC["Input .bc file"]
        OutputC["Output .c file"]
    end
    
    subgraph "Docker Container"
        Entrypoint["/opt/trailofbits/docker-decomp-entrypoint.sh"]
        RellicDecomp["/opt/trailofbits/bin/rellic-decomp"]
        
        Entrypoint -->|"Exec with $@"| RellicDecomp
    end
    
    InputBC -->|"Volume mount -v"| Entrypoint
    RellicDecomp -->|"Volume mount -v"| OutputC
```

Sources: [scripts/docker-decomp-entrypoint.sh:1-6](), [Dockerfile:49]()

The entrypoint script at [scripts/docker-decomp-entrypoint.sh:5]() simply executes:
```sh
/opt/trailofbits/bin/rellic-decomp "$@"
```

### Basic Usage

Example from [README.md]():

```bash
# Generate bitcode
clang-16 -emit-llvm -c ./tests/tools/decomp/issue_4.c -o ./tests/tools/decomp/issue_4.bc

# Decompile using Docker
docker run --rm -t -i \
  -v $(pwd):/test -w /test \
  -u $(id -u):$(id -g) \
  rellic:llvm16-ubuntu22.04 --input ./tests/tools/decomp/issue_4.bc --output /dev/stdout
```

Sources: [README.md:287-294]()

This command:
- `--rm`: Removes container after execution
- `-t -i`: Allocates pseudo-TTY and keeps STDIN open
- `-v $(pwd):/test`: Mounts current directory to `/test` in container
- `-w /test`: Sets working directory to `/test`
- `-u $(id -u):$(id -g)`: Runs as current user to avoid permission issues
- Remaining arguments are passed to `rellic-decomp`

Sources: [README.md:297-309]()

## Using Other Rellic Tools

While the default entrypoint runs `rellic-decomp`, you can override it to access other tools in `/opt/trailofbits/bin/`:

**Available Tools in Docker Image**

| Tool | Path in Container | Purpose |
|------|-------------------|---------|
| `rellic-decomp` | `/opt/trailofbits/bin/rellic-decomp` | Batch decompilation CLI (default) |
| `rellic-headergen` | `/opt/trailofbits/bin/rellic-headergen` | C/C++ header generation |
| `rellic-xref` | `/opt/trailofbits/bin/rellic-xref` | Web interface server |
| `rellic-repl` | `/opt/trailofbits/bin/rellic-repl` | Interactive REPL shell |

### Override Entrypoint for Other Tools

```bash
# Use rellic-headergen
docker run --rm -v $(pwd):/work -w /work \
  --entrypoint /opt/trailofbits/bin/rellic-headergen \
  rellic:llvm16-ubuntu22.04 [options]

# Use rellic-xref web interface
docker run --rm -p 8080:8080 -v $(pwd):/work -w /work \
  --entrypoint /opt/trailofbits/bin/rellic-xref \
  rellic:llvm16-ubuntu22.04 --port 8080

# Use rellic-repl
docker run --rm -it -v $(pwd):/work -w /work \
  --entrypoint /opt/trailofbits/bin/rellic-repl \
  rellic:llvm16-ubuntu22.04
```

## Volume Mapping Considerations

To process files, you need to map volumes between your host system and the Docker container:

```bash
docker run --rm -v /host/path:/container/path rellic [options]
```

Common volume mapping patterns:

| Use Case | Volume Mapping |
|----------|----------------|
| Current directory | `-v $(pwd):/work -w /work` |
| Specific file | `-v /path/to/file.bc:/work/file.bc -w /work` |
| Output directory | `-v /output/dir:/output -w /work` |

## Example Use Cases

### Decompiling a Single File

```bash
docker run --rm -v $(pwd):/work -w /work rellic input.bc -o output.c
```

### Batch Processing Multiple Files

```bash
for BC_FILE in *.bc; do
  OUTPUT_FILE="${BC_FILE%.bc}.c"
  docker run --rm -v $(pwd):/work -w /work rellic "$BC_FILE" -o "$OUTPUT_FILE"
done
```

### Interactive Shell Access

```bash
docker run --rm -it -v $(pwd):/work -w /work --entrypoint /bin/bash rellic
```

Then inside the container:

```bash
/opt/trailofbits/bin/rellic-decomp input.bc -o output.c
```

## Docker Environment Variables

The Docker container respects the following environment variables:

| Variable | Description |
|----------|-------------|
| `LLVM_VERSION` | LLVM version used in the container (set during build) |

You can inspect the current LLVM version inside the container:

```bash
docker run --rm rellic bash -c 'echo $LLVM_VERSION'
```

Sources: [Dockerfile:48]()

## Advanced Configuration

### Modifying the Entrypoint

The Docker image uses [scripts/docker-decomp-entrypoint.sh]() as its entrypoint, which simply executes `rellic-decomp` with all provided arguments. You can override this behavior as needed:

```bash
docker run --rm --entrypoint /bin/sh rellic -c 'ls -la /opt/trailofbits/bin'
```

### Resource Allocation

For large decompilation tasks, you may need to allocate additional resources:

```bash
docker run --rm --memory=4g --cpus=2 -v $(pwd):/work -w /work rellic large_input.bc -o output.c
```

## Troubleshooting

Common issues when using the Docker container:

1. **Permission Issues**: Files created by the container may be owned by root. Use the Docker user mapping feature (`--user $(id -u):$(id -g)`) to match your host user.

2. **Resource Limitations**: If Rellic runs out of memory, increase the memory limit for the Docker container.

3. **Missing Input Files**: Ensure your volume mappings are correct and that the working directory is set properly.

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/diff_tests.yml](.github/workflows/diff_tests.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [scripts/build.sh](scripts/build.sh)
- [scripts/decompile.py](scripts/decompile.py)
- [scripts/roundtrip.py](scripts/roundtrip.py)

</details>



This page provides guidance for developers contributing to Rellic, including development workflow, code organization, build system overview, and integration with CI/CD infrastructure. For detailed information about specific subsystems, see [CI/CD Pipeline](#6.1), [Testing Framework](#6.2), and [AnghaBench Benchmarking](#6.3).

## Purpose and Scope

This document covers the development practices, tooling, and workflows used when contributing to Rellic. It explains the repository structure, development environment setup, build configuration, and how changes are validated through automated testing. For end-user installation and usage, see [Getting Started](#2). For building from source, see [Building from Source](#5.1).

## Repository Structure

The Rellic repository is organized to separate core libraries, user-facing tools, build configuration, and testing infrastructure:

```mermaid
graph TB
    subgraph "Source Code"
        LIB["lib/<br/>Core Libraries"]
        TOOLS["tools/<br/>Executables"]
        INCLUDE["include/rellic/<br/>Public Headers"]
        UNITTESTS["unittests/<br/>Unit Tests"]
    end
    
    subgraph "Build System"
        CMAKE["CMakeLists.txt<br/>Root Build Config"]
        CMAKE_DIR["cmake/<br/>Build Modules"]
        PRESETS["CMakePresets.json<br/>Build Presets"]
        PACKAGING["packaging/<br/>CPack Config"]
    end
    
    subgraph "Testing Infrastructure"
        TESTS["tests/<br/>Integration Tests"]
        SCRIPTS["scripts/<br/>Test Scripts"]
        CI_DIR[".github/workflows/<br/>CI Definitions"]
        EXTERNAL["external/<br/>Submodules"]
    end
    
    subgraph "Development Tools"
        BUILD_SH["scripts/build.sh"]
        ROUNDTRIP["scripts/roundtrip.py"]
        DECOMPILE["scripts/decompile.py"]
        ANGHA_SCRIPTS["scripts/test-angha-1k.sh"]
    end
    
    LIB --> CMAKE
    TOOLS --> CMAKE
    INCLUDE --> CMAKE
    UNITTESTS --> CMAKE
    
    CMAKE_DIR --> CMAKE
    PRESETS --> CMAKE
    PACKAGING --> CMAKE
    
    TESTS --> SCRIPTS
    SCRIPTS --> CI_DIR
    EXTERNAL --> CI_DIR
    
    BUILD_SH --> CMAKE
    ROUNDTRIP --> TESTS
    DECOMPILE --> TESTS
    ANGHA_SCRIPTS --> TESTS
    
    style CMAKE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CI_DIR fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Directory Overview:**

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `lib/` | Core decompilation libraries | `Decompiler.cpp`, `BC/`, `AST/` |
| `tools/` | Command-line executables | `rellic-decomp`, `rellic-xref`, `rellic-repl` |
| `include/rellic/` | Public API headers | Library interface definitions |
| `tests/` | Integration test cases | `.c`, `.bc`, `.ll` test files |
| `scripts/` | Build and test automation | `build.sh`, `roundtrip.py`, `decompile.py` |
| `.github/workflows/` | CI/CD pipeline definitions | `ci.yml`, `diff_tests.yml` |
| `cmake/` | CMake configuration modules | `options.cmake`, `settings.cmake` |
| `unittests/` | Unit test suites | C++ unit tests using doctest |

**Sources:** [CMakeLists.txt:1-147](), [scripts/build.sh:1-432](), [README.md:1-340]()

## Development Workflow

```mermaid
graph LR
    subgraph "Local Development"
        CLONE["git clone<br/>--recurse-submodules"]
        BRANCH["git checkout -b<br/>feature-branch"]
        EDIT["Edit Code"]
        BUILD_LOCAL["scripts/build.sh<br/>--llvm-version 16"]
        TEST_LOCAL["cmake --build<br/>--target test"]
    end
    
    subgraph "Pull Request Process"
        PUSH["git push origin<br/>feature-branch"]
        PR["Create Pull Request"]
        CI_BUILD["CI Builds<br/>Linux + macOS"]
        CI_TEST["CI Tests<br/>Unit + Integration"]
        DIFF_TEST["Differential Testing<br/>diff_tests.yml"]
        REVIEW["Code Review"]
        MERGE["Merge to master"]
    end
    
    subgraph "Automated Validation"
        UBUNTU_BUILD["Ubuntu 22.04<br/>LLVM 16"]
        MACOS_BUILD["macOS 12<br/>LLVM 16"]
        DOCKER_BUILD["Docker Images"]
        ROUNDTRIP_TEST["Roundtrip Tests"]
        ANGHA_TEST["AnghaBench 1K"]
    end
    
    CLONE --> BRANCH
    BRANCH --> EDIT
    EDIT --> BUILD_LOCAL
    BUILD_LOCAL --> TEST_LOCAL
    TEST_LOCAL --> PUSH
    
    PUSH --> PR
    PR --> CI_BUILD
    CI_BUILD --> UBUNTU_BUILD
    CI_BUILD --> MACOS_BUILD
    CI_BUILD --> DOCKER_BUILD
    
    UBUNTU_BUILD --> CI_TEST
    CI_TEST --> ROUNDTRIP_TEST
    CI_TEST --> ANGHA_TEST
    
    PR --> DIFF_TEST
    DIFF_TEST --> REVIEW
    CI_TEST --> REVIEW
    REVIEW --> MERGE
    
    style PR fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CI_BUILD fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Git Workflow

1. **Clone Repository:** Use `--recurse-submodules` to fetch the `external/lifting-tools-ci` submodule
2. **Create Feature Branch:** Branch from `master` for all changes
3. **Local Testing:** Run builds and tests locally before pushing
4. **Pull Request:** Submit PR against `master` branch
5. **Automated Checks:** CI runs builds, tests, and differential analysis
6. **Code Review:** Address reviewer feedback
7. **Merge:** Maintainer merges after approval and passing CI

**Sources:** [.github/workflows/ci.yml:1-262](), [.github/workflows/diff_tests.yml:1-113]()

## Development Environment Setup

### Prerequisites

| Dependency | Version | Purpose |
|------------|---------|---------|
| CMake | ≥3.21 | Build system |
| Ninja | Latest | Build tool |
| Python3 | ≥3.8 | Test scripts |
| LLVM | 16 | Core dependency |
| Clang | 16 | C/C++ compiler |
| Z3 | ≥4.8 | SMT solver |

### Local Build Configuration

The [scripts/build.sh]() script automates dependency management and build configuration:

```mermaid
graph TB
    INPUT["Command Line Args"]
    
    subgraph "Dependency Resolution"
        DETECT_OS["GetOSVersion<br/>Detect OS/Version"]
        DETECT_ARCH["GetArchVersion<br/>Detect Architecture"]
        DL_VCPKG["DownloadVcpkgLibraries<br/>Fetch pre-built deps"]
    end
    
    subgraph "Build Configuration"
        CMAKE_CONFIG["Configure<br/>cmake -G Ninja"]
        TOOLCHAIN["CMAKE_TOOLCHAIN_FILE<br/>vcpkg.cmake"]
        TRIPLET["VCPKG_TARGET_TRIPLET<br/>x64-linux-rel/x64-osx-rel"]
    end
    
    subgraph "Build Execution"
        NINJA_BUILD["Build<br/>cmake --build"]
        INSTALL["Install<br/>--target install"]
        PACKAGE["Package<br/>cpack DEB/RPM/TGZ"]
    end
    
    INPUT --> DETECT_OS
    INPUT --> DETECT_ARCH
    DETECT_OS --> DL_VCPKG
    DETECT_ARCH --> DL_VCPKG
    
    DL_VCPKG --> CMAKE_CONFIG
    CMAKE_CONFIG --> TOOLCHAIN
    CMAKE_CONFIG --> TRIPLET
    TOOLCHAIN --> NINJA_BUILD
    TRIPLET --> NINJA_BUILD
    
    NINJA_BUILD --> INSTALL
    INSTALL --> PACKAGE
    
    style CMAKE_CONFIG fill:#f9f9f9,stroke:#333,stroke-width:2px
    style NINJA_BUILD fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Build Script Options:**

```bash
./scripts/build.sh [OPTIONS]
  --llvm-version <ver>    LLVM version (default: 16)
  --prefix <path>         Installation prefix (default: /usr/local)
  --build-dir <path>      Build directory (default: ./rellic-build)
  --download-dir <path>   Dependency cache directory
  --debug                 Build with debug symbols
  --install               Install only, skip packaging
  --extra-cmake-args      Additional CMake arguments
```

**Sources:** [scripts/build.sh:15-432](), [README.md:201-242]()

### CMake Preset System

The [CMakePresets.json]() file defines six build configurations for different scenarios:

| Preset | Build Type | Architecture | Use Case |
|--------|-----------|--------------|----------|
| `debug` | Debug | Host | Development with symbols |
| `release` | RelWithDebInfo | Host | Production builds |
| `asan` | Debug + ASan | Host | Memory error detection |
| `debug-arm64` | Debug | ARM64 | Cross-compilation |
| `release-arm64` | RelWithDebInfo | ARM64 | Production ARM64 |
| `asan-arm64` | Debug + ASan | ARM64 | ARM64 testing |

**Usage:**

```bash
export CMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake
export INSTALL_DIR=/path/to/install
scripts/build-preset.sh debug
```

**Sources:** [.github/workflows/ci.yml:70-79](), [scripts/build.sh:1-432]()

## Build System Architecture

```mermaid
graph TB
    subgraph "Root Configuration"
        ROOT_CMAKE["CMakeLists.txt"]
        OPTIONS["cmake/options.cmake"]
        SETTINGS["cmake/settings.cmake"]
        PACKAGING["cmake/packaging.cmake"]
    end
    
    subgraph "Library Targets"
        LIB_CMAKE["lib/CMakeLists.txt"]
        BC_LIB["rellic_bc"]
        AST_LIB["rellic_ast"]
        DECOMP_LIB["rellic_decomp"]
    end
    
    subgraph "Tool Targets"
        TOOLS_CMAKE["tools/CMakeLists.txt"]
        RELLIC_DECOMP["rellic-decomp"]
        RELLIC_XREF["rellic-xref"]
        RELLIC_REPL["rellic-repl"]
        RELLIC_HEADERGEN["rellic-headergen"]
    end
    
    subgraph "Test Targets"
        UNITTEST_CMAKE["unittests/CMakeLists.txt"]
        UNIT_TESTS["Unit Tests<br/>doctest"]
        ROUNDTRIP["test_roundtrip_rebuild"]
        TRANSLATE["test_roundtrip_translate_only"]
        DECOMPILE["test_decompile"]
        HEADERGEN["test_headergen"]
    end
    
    subgraph "External Dependencies"
        LLVM_PKG["find_package(LLVM)"]
        CLANG_PKG["find_package(Clang)"]
        Z3_PKG["find_package(Z3)"]
        GFLAGS["find_package(gflags)"]
        GLOG["find_package(glog)"]
        DOCTEST["find_package(doctest)"]
    end
    
    ROOT_CMAKE --> OPTIONS
    ROOT_CMAKE --> SETTINGS
    ROOT_CMAKE --> PACKAGING
    ROOT_CMAKE --> LIB_CMAKE
    ROOT_CMAKE --> TOOLS_CMAKE
    ROOT_CMAKE --> UNITTEST_CMAKE
    
    LIB_CMAKE --> BC_LIB
    LIB_CMAKE --> AST_LIB
    LIB_CMAKE --> DECOMP_LIB
    
    TOOLS_CMAKE --> RELLIC_DECOMP
    TOOLS_CMAKE --> RELLIC_XREF
    TOOLS_CMAKE --> RELLIC_REPL
    TOOLS_CMAKE --> RELLIC_HEADERGEN
    
    UNITTEST_CMAKE --> UNIT_TESTS
    ROOT_CMAKE --> ROUNDTRIP
    ROOT_CMAKE --> TRANSLATE
    ROOT_CMAKE --> DECOMPILE
    ROOT_CMAKE --> HEADERGEN
    
    ROOT_CMAKE --> LLVM_PKG
    ROOT_CMAKE --> CLANG_PKG
    ROOT_CMAKE --> Z3_PKG
    ROOT_CMAKE --> GFLAGS
    ROOT_CMAKE --> GLOG
    ROOT_CMAKE --> DOCTEST
    
    LLVM_PKG --> BC_LIB
    CLANG_PKG --> AST_LIB
    Z3_PKG --> AST_LIB
    
    BC_LIB --> DECOMP_LIB
    AST_LIB --> DECOMP_LIB
    DECOMP_LIB --> RELLIC_DECOMP
    DECOMP_LIB --> RELLIC_XREF
    DECOMP_LIB --> RELLIC_REPL
    DECOMP_LIB --> RELLIC_HEADERGEN
    
    style ROOT_CMAKE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DECOMP_LIB fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Build Targets:**

- **Libraries:** Core decompilation functionality built as static libraries
- **Tools:** User-facing executables linked against core libraries
- **Tests:** CTest-managed test suites with Python test runners
- **Install:** CPack generates DEB, RPM, and TGZ packages

**Sources:** [CMakeLists.txt:1-147]()

## Code Quality Standards

The build system enforces strict compiler warnings and coding standards:

```mermaid
graph LR
    subgraph "Compiler Settings"
        CXX_SETTINGS["rellic_cxx_settings<br/>Interface Library"]
        STD["cxx_std_17"]
        WERROR["-Werror<br/>Warnings as Errors"]
        PEDANTIC["-pedantic<br/>ISO C++ Compliance"]
    end
    
    subgraph "Build Types"
        DEBUG["Debug<br/>-g -O0"]
        RELEASE["RelWithDebInfo<br/>-O2 -g"]
        ASAN["ASan<br/>Address Sanitizer"]
    end
    
    subgraph "Code Validation"
        COMPILE_CHECK["Compile-Time Checks"]
        UNIT_TEST["Unit Tests<br/>doctest"]
        INTEGRATION["Integration Tests<br/>roundtrip.py"]
        DIFFERENTIAL["Differential Tests<br/>diff_tests.yml"]
    end
    
    CXX_SETTINGS --> STD
    CXX_SETTINGS --> WERROR
    CXX_SETTINGS --> PEDANTIC
    
    CXX_SETTINGS --> DEBUG
    CXX_SETTINGS --> RELEASE
    CXX_SETTINGS --> ASAN
    
    DEBUG --> COMPILE_CHECK
    RELEASE --> COMPILE_CHECK
    ASAN --> COMPILE_CHECK
    
    COMPILE_CHECK --> UNIT_TEST
    UNIT_TEST --> INTEGRATION
    INTEGRATION --> DIFFERENTIAL
    
    style CXX_SETTINGS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style COMPILE_CHECK fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Compiler Flags:**

[CMakeLists.txt:28-43]() defines the `rellic_cxx_settings` interface library that enforces:

- **C++17 Standard:** Required language features
- **`-Werror`:** All warnings treated as errors
- **`-pedantic`:** Strict ISO C++ compliance
- **`-Wno-unreachable-code-return`:** Allow unreachable returns after noreturn functions

**Sources:** [CMakeLists.txt:28-43]()

## Testing Infrastructure Overview

Rellic employs a multi-layered testing strategy to ensure correctness and prevent regressions:

```mermaid
graph TB
    subgraph "Test Layers"
        UNIT["Unit Tests<br/>doctest framework<br/>unittests/"]
        ROUNDTRIP["Roundtrip Tests<br/>C→BC→C→compile<br/>scripts/roundtrip.py"]
        DECOMPILE["Decompilation Tests<br/>BC→C translation<br/>scripts/decompile.py"]
        HEADERGEN["Header Tests<br/>BC→.h generation<br/>scripts/test-headergen.py"]
        ANGHA["AnghaBench 1K<br/>4000 test cases<br/>scripts/test-angha-1k.sh"]
    end
    
    subgraph "Test Execution"
        CTEST["CTest<br/>Unit + Integration"]
        LOCAL["Local Development<br/>make test"]
        CI["GitHub Actions<br/>Automated CI"]
        CRON["Scheduled Jobs<br/>Benchmark Tracking"]
    end
    
    subgraph "Validation Methods"
        SYNTAX["Syntax Validation<br/>Clang compile check"]
        SEMANTIC["Semantic Validation<br/>Execution comparison"]
        COVERAGE["Output Coverage<br/>Success rate tracking"]
    end
    
    UNIT --> CTEST
    ROUNDTRIP --> CTEST
    DECOMPILE --> CTEST
    HEADERGEN --> CTEST
    ANGHA --> CI
    
    CTEST --> LOCAL
    CTEST --> CI
    ANGHA --> CRON
    
    ROUNDTRIP --> SYNTAX
    ROUNDTRIP --> SEMANTIC
    DECOMPILE --> SYNTAX
    ANGHA --> COVERAGE
    
    style ROUNDTRIP fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CI fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Test Suite Characteristics:**

| Test Type | Location | Validation Method | Execution Time |
|-----------|----------|-------------------|----------------|
| Unit Tests | `unittests/` | Code-level assertions | Seconds |
| Roundtrip | `tests/tools/decomp/` | Behavioral equivalence | Minutes |
| Decompilation | `tests/tools/decomp/` | Translation success | Minutes |
| Header Gen | `tests/tools/headergen/` | Type extraction | Seconds |
| AnghaBench | External | Large-scale coverage | Hours |

**Roundtrip Testing Process:**

[scripts/roundtrip.py:67-99]() implements a comprehensive validation pipeline:

1. **Compile Original:** `clang -o out1 source.c`
2. **Execute Original:** Capture stdout, stderr, return code
3. **Generate Bitcode:** `clang -emit-llvm -c source.c -o source.bc`
4. **Decompile:** `rellic-decomp --input source.bc --output decompiled.c`
5. **Recompile Output:** `clang -o out2 decompiled.c`
6. **Execute Decompiled:** Capture stdout, stderr, return code
7. **Compare Results:** Verify identical behavior

The test runs with multiple optimization levels: `-O0`, `-O1`, `-O2`, `-O3`, `-g3`.

**Sources:** [CMakeLists.txt:107-146](), [scripts/roundtrip.py:1-139](), [scripts/decompile.py:1-80]()

## Continuous Integration Pipeline

The CI/CD system validates all changes through multiple platforms and configurations. See [CI/CD Pipeline](#6.1) for detailed information.

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push to master"]
        TAG["Tag Creation"]
        PR["Pull Request"]
        SCHEDULE["Scheduled/Cron"]
    end
    
    subgraph "Build Matrix"
        LINUX["Ubuntu 22.04<br/>LLVM 16<br/>gha-ubuntu-32"]
        MACOS["macOS 12<br/>LLVM 16"]
        DOCKER["Docker Images<br/>Multi-config"]
    end
    
    subgraph "Test Execution"
        UNIT_CI["Unit Tests<br/>CTest"]
        ROUND_CI["Roundtrip Tests<br/>Multiple -O levels"]
        DECOMP_CI["Decompilation Tests"]
        ANGHA_CI["AnghaBench 1K<br/>LLVM 14 only"]
    end
    
    subgraph "Artifact Production"
        DEB["*.deb packages"]
        RPM["*.rpm packages"]
        TGZ["*.tar.gz packages"]
        DOCKER_IMG["Docker images"]
    end
    
    subgraph "Release Process"
        CHANGELOG["Generate Changelog"]
        DRAFT["Draft Release"]
        UPLOAD["Upload Artifacts"]
        PUBLISH["Publish Release"]
    end
    
    PUSH --> LINUX
    PUSH --> MACOS
    PUSH --> DOCKER
    PR --> LINUX
    TAG --> LINUX
    TAG --> MACOS
    
    LINUX --> UNIT_CI
    LINUX --> ROUND_CI
    LINUX --> DECOMP_CI
    LINUX --> ANGHA_CI
    MACOS --> UNIT_CI
    MACOS --> ROUND_CI
    
    LINUX --> DEB
    LINUX --> RPM
    LINUX --> TGZ
    MACOS --> TGZ
    DOCKER --> DOCKER_IMG
    
    TAG --> CHANGELOG
    CHANGELOG --> DRAFT
    DEB --> UPLOAD
    RPM --> UPLOAD
    TGZ --> UPLOAD
    UPLOAD --> PUBLISH
    
    style LINUX fill:#f9f9f9,stroke:#333,stroke-width:2px
    style UNIT_CI fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**CI Workflow:** [.github/workflows/ci.yml]()

- **Build Job:** `build_linux` on `gha-ubuntu-32` runner using `ghcr.io/lifting-bits/cxx-common/vcpkg-builder-ubuntu-v2:22.04`
- **Test Job:** Runs CTest suite with `CTEST_OUTPUT_ON_FAILURE=1`
- **Package Job:** CPack generates DEB, RPM, TGZ formats
- **Integration Test:** AnghaBench 1K runs on LLVM 14 with Ubuntu 20.04
- **Release Job:** Triggered on tags, uploads artifacts to GitHub Releases

**Differential Testing:** [.github/workflows/diff_tests.yml]()

- Builds both base branch and PR branch
- Runs tests on both versions
- Compares outputs using `diff_outputs.mk`
- Posts comparison as PR comment

**Sources:** [.github/workflows/ci.yml:1-262](), [.github/workflows/diff_tests.yml:1-113]()

## Docker Development Environment

Docker images provide reproducible development and testing environments:

```mermaid
graph TB
    subgraph "Docker Build Process"
        DOCKERFILE["Dockerfile"]
        UBUNTU_ARG["--build-arg UBUNTU_VERSION"]
        LLVM_ARG["--build-arg LLVM_VERSION"]
        ARCH_ARG["--build-arg ARCH"]
    end
    
    subgraph "Base Images"
        VCPKG_BUILDER["ghcr.io/lifting-bits/<br/>cxx-common/vcpkg-builder"]
        UBUNTU_BASE["Ubuntu 22.04"]
    end
    
    subgraph "Build Stages"
        DEPS["Install Dependencies"]
        CLONE["Clone Rellic"]
        BUILD["Build with build.sh"]
        INSTALL["Install to /usr/local"]
    end
    
    subgraph "Docker Images"
        LINUX_IMAGE["docker.pkg.github.com/<br/>lifting-bits/rellic/<br/>rellic-llvm16-ubuntu22.04-amd64"]
        HUB_IMAGE["lifting-bits/rellic<br/>Docker Hub"]
        GHCR_IMAGE["ghcr.io/lifting-bits/rellic<br/>GitHub Container Registry"]
    end
    
    DOCKERFILE --> UBUNTU_ARG
    DOCKERFILE --> LLVM_ARG
    DOCKERFILE --> ARCH_ARG
    
    VCPKG_BUILDER --> DEPS
    UBUNTU_BASE --> DEPS
    UBUNTU_ARG --> DEPS
    LLVM_ARG --> DEPS
    ARCH_ARG --> DEPS
    
    DEPS --> CLONE
    CLONE --> BUILD
    BUILD --> INSTALL
    
    INSTALL --> LINUX_IMAGE
    INSTALL --> HUB_IMAGE
    INSTALL --> GHCR_IMAGE
    
    style DOCKERFILE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style INSTALL fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Building Docker Image:**

```bash
UBUNTU=22.04
LLVM=16
docker build . \
  -t rellic:llvm${LLVM}-ubuntu${UBUNTU} \
  -f Dockerfile \
  --build-arg UBUNTU_VERSION=${UBUNTU} \
  --build-arg LLVM_VERSION=${LLVM} \
  --build-arg ARCH=amd64
```

**Using Docker Image:**

```bash
docker run --rm -t -i \
  -v $(pwd):/test -w /test \
  -u $(id -u):$(id -g) \
  rellic:llvm16-ubuntu22.04 \
  --input ./test.bc --output /dev/stdout
```

**Sources:** [.github/workflows/ci.yml:245-262](), [README.md:270-296]()

## Dependency Management

Rellic uses vcpkg through the cxx-common project for dependency management:

```mermaid
graph TB
    subgraph "Dependency Sources"
        CXX_COMMON["cxx-common Releases<br/>github.com/lifting-bits/cxx-common"]
        VCPKG_REPO["vcpkg Repository"]
    end
    
    subgraph "Pre-built Packages"
        LINUX_PKG["vcpkg_ubuntu-22.04_llvm-16_amd64.tar.xz"]
        MACOS_PKG["vcpkg_macos-13_llvm-16_xcode-15.0_arm64.tar.xz"]
    end
    
    subgraph "Core Dependencies"
        LLVM_DEP["LLVM 16<br/>Core, IRReader, BitReader, BitWriter, Support"]
        CLANG_DEP["Clang 16<br/>AST, Sema, Tooling"]
        Z3_DEP["Z3 ≥4.8<br/>SMT Solver"]
        GFLAGS_DEP["gflags<br/>CLI Parsing"]
        GLOG_DEP["glog<br/>Logging"]
    end
    
    subgraph "Build Integration"
        TOOLCHAIN["CMAKE_TOOLCHAIN_FILE<br/>vcpkg.cmake"]
        TRIPLET["VCPKG_TARGET_TRIPLET<br/>x64-linux-rel/x64-osx-rel"]
        FIND_PKG["find_package() calls"]
    end
    
    CXX_COMMON --> LINUX_PKG
    CXX_COMMON --> MACOS_PKG
    VCPKG_REPO --> CXX_COMMON
    
    LINUX_PKG --> LLVM_DEP
    LINUX_PKG --> CLANG_DEP
    LINUX_PKG --> Z3_DEP
    LINUX_PKG --> GFLAGS_DEP
    LINUX_PKG --> GLOG_DEP
    
    MACOS_PKG --> LLVM_DEP
    MACOS_PKG --> CLANG_DEP
    MACOS_PKG --> Z3_DEP
    
    LLVM_DEP --> FIND_PKG
    CLANG_DEP --> FIND_PKG
    Z3_DEP --> FIND_PKG
    GFLAGS_DEP --> FIND_PKG
    GLOG_DEP --> FIND_PKG
    
    LINUX_PKG --> TOOLCHAIN
    MACOS_PKG --> TOOLCHAIN
    TOOLCHAIN --> TRIPLET
    TRIPLET --> FIND_PKG
    
    style CXX_COMMON fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TOOLCHAIN fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Dependency Download:**

[scripts/build.sh:79-113]() implements `DownloadVcpkgLibraries()`:

1. Detects OS version: `GetOSVersion()` identifies Ubuntu, Arch, Kali, Debian, or macOS
2. Detects architecture: `GetArchVersion()` determines `amd64` or `arm64`
3. Constructs library version string: `vcpkg_${OS_VERSION}_${LLVM_VERSION}_${ARCH_VERSION}`
4. Downloads from cxx-common releases: `https://github.com/lifting-bits/cxx-common/releases/download/${CXX_COMMON_VERSION}/${LIBRARY_VERSION}.tar.xz`
5. Extracts to download directory
6. Sets `CMAKE_TOOLCHAIN_FILE` to `vcpkg.cmake` within extracted package

**Supported Platforms:**

| Platform | OS Version | LLVM | Architecture |
|----------|-----------|------|--------------|
| Linux | Ubuntu 22.04 | 16 | amd64, arm64 |
| macOS | macOS 13 | 16 | arm64 (Apple Silicon) |

**Sources:** [scripts/build.sh:79-213](), [CMakeLists.txt:49-56]()

## Contributing Guidelines

When contributing to Rellic:

1. **Fork and Branch:** Create a feature branch from `master`
2. **Code Standards:** Follow existing code style, ensure `-Werror` compliance
3. **Test Coverage:** Add tests for new functionality in `tests/` or `unittests/`
4. **Build Verification:** Run `scripts/build.sh` locally before pushing
5. **Test Execution:** Run `cmake --build rellic-build --target test` to verify tests pass
6. **Documentation:** Update relevant wiki pages for user-visible changes
7. **Commit Messages:** Write clear, descriptive commit messages
8. **Pull Request:** Submit PR with description of changes and testing performed

The CI system will automatically:
- Build on Linux and macOS
- Run unit and integration tests
- Perform differential testing against base branch
- Post test comparison in PR comments

**Sources:** [.github/workflows/ci.yml:1-262](), [.github/workflows/diff_tests.yml:1-113](), [README.md:1-340]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/anghabench-after-build.yml](.github/workflows/anghabench-after-build.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/diff_tests.yml](.github/workflows/diff_tests.yml)
- [README.md](README.md)
- [scripts/build.sh](scripts/build.sh)

</details>



## Purpose and Scope

This document describes Rellic's continuous integration and continuous deployment (CI/CD) infrastructure implemented through GitHub Actions. The CI/CD system automates building, testing, packaging, and releasing Rellic across multiple platforms and LLVM versions. 

For information about the testing infrastructure itself (test suites, roundtrip tests, etc.), see [Testing Framework](#6.2). For details on AnghaBench integration and benchmarking methodology, see [AnghaBench Benchmarking](#6.3). For information about building manually, see [Building from Source](#5.1).

**Sources:** [.github/workflows/ci.yml:1-262](), [README.md:169-174]()

---

## Workflow Architecture Overview

Rellic implements three primary GitHub Actions workflows that handle different aspects of the CI/CD pipeline:

| Workflow | File | Trigger | Purpose |
|----------|------|---------|---------|
| VCPKG Continuous Integration | `ci.yml` | Push to master, tags, PRs | Main build, test, package, and release workflow |
| Diff test outputs | `diff_tests.yml` | Pull requests | Compare decompilation output between PR and base branch |
| Run AnghaBench CI After Build | `anghabench-after-build.yml` | After successful CI completion | Run large-scale AnghaBench validation |

The workflows are designed to run in sequence: the main CI workflow builds and tests the code, the diff workflow runs in parallel on PRs to detect regressions, and the AnghaBench workflow triggers after successful builds to perform extensive benchmarking.

**Sources:** [.github/workflows/ci.yml:3-18](), [.github/workflows/diff_tests.yml:3-6](), [.github/workflows/anghabench-after-build.yml:3-8]()

---

## Workflow Dependency Graph

```mermaid
graph TB
    subgraph "Triggered Events"
        PUSH["Push to master"]
        TAG["Tag push (release)"]
        PR["Pull Request"]
    end
    
    subgraph "Primary Workflows"
        CI["VCPKG Continuous Integration<br/>(ci.yml)"]
        DIFF["Diff test outputs<br/>(diff_tests.yml)"]
        ANGHA["Run AnghaBench CI After Build<br/>(anghabench-after-build.yml)"]
    end
    
    subgraph "CI Jobs"
        BUILD_LINUX["build_linux<br/>Ubuntu 22.04, LLVM 16"]
        BUILD_MAC["build_mac<br/>macOS 12, LLVM 16"]
        DOCKER["Docker_Linux<br/>Build Docker images"]
        RELEASE["release_packages<br/>Create GitHub release"]
    end
    
    subgraph "Diff Jobs"
        DIFF_JOB["do-the-job<br/>Build old & new,<br/>compare outputs"]
    end
    
    subgraph "AnghaBench Jobs"
        ANGHA_JOB["do-the-job<br/>Run 1K benchmarks"]
    end
    
    PUSH --> CI
    TAG --> CI
    PR --> CI
    PR --> DIFF
    
    CI --> BUILD_LINUX
    CI --> BUILD_MAC
    CI --> DOCKER
    
    BUILD_LINUX --> RELEASE
    BUILD_MAC --> RELEASE
    
    CI -->|on completion| ANGHA
    ANGHA --> ANGHA_JOB
    
    DIFF --> DIFF_JOB
    
    TAG -->|triggers| RELEASE
    
    style CI fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RELEASE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [.github/workflows/ci.yml:3-18](), [.github/workflows/diff_tests.yml:3-6](), [.github/workflows/anghabench-after-build.yml:3-8]()

---

## Main CI Workflow (ci.yml)

### Workflow Configuration

The main CI workflow is named "VCPKG Continuous Integration" and triggers on:
- Scheduled runs (currently commented out): every 6 hours against master
- Push events to the `master` branch
- Push events for any tags (triggers releases)
- Pull requests to any branch

The workflow sets global environment variables for the C and C++ compilers:

```
CC: clang
CXX: clang++
```

**Sources:** [.github/workflows/ci.yml:1-21]()

---

### Build Matrix

```mermaid
graph LR
    subgraph "build_linux Job"
        UBUNTU["Ubuntu 22.04<br/>LLVM 16<br/>gha-ubuntu-32"]
        
        CONTAINER["Container:<br/>ghcr.io/lifting-bits/cxx-common/<br/>vcpkg-builder-ubuntu-v2:22.04"]
        
        UBUNTU --> CONTAINER
    end
    
    subgraph "build_mac Job"
        MACOS["macOS 12<br/>LLVM 16<br/>macos-12"]
    end
    
    subgraph "Output Artifacts"
        DEB[".deb package"]
        RPM[".rpm package"]
        TGZ_LINUX[".tar.gz (Linux)"]
        TGZ_MAC[".tar.gz (macOS)"]
    end
    
    CONTAINER --> DEB
    CONTAINER --> RPM
    CONTAINER --> TGZ_LINUX
    MACOS --> TGZ_MAC
    
    style CONTAINER fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The build matrix defines platform and LLVM version combinations:

| Platform | Image | LLVM Version | Runner |
|----------|-------|--------------|--------|
| Linux | Ubuntu 22.04 | 16 | `gha-ubuntu-32` |
| macOS | macOS 12 | 16 | `macos-12` |

**Sources:** [.github/workflows/ci.yml:24-133]()

---

### Linux Build Pipeline

The `build_linux` job runs in a Docker container (`ghcr.io/lifting-bits/cxx-common/vcpkg-builder-ubuntu-v2:22.04`) and executes the following steps:

#### Step 1: Repository Setup

```yaml
- name: Adding github workspace as safe directory
  run: git config --global --add safe.directory $GITHUB_WORKSPACE

- uses: actions/checkout@v2
  with:
    fetch-depth: 0
    submodules: true
```

This addresses GitHub Actions issue #760 and ensures all submodules are checked out.

**Sources:** [.github/workflows/ci.yml:43-49]()

#### Step 2: Install Build Dependencies

The workflow installs system packages required for building and packaging:

```bash
apt-get update
apt-get install -y ninja-build pixz xz-utils make rpm python3
```

**Sources:** [.github/workflows/ci.yml:50-56]()

#### Step 3: Build with Build Script

The main build uses `scripts/build.sh`:

```bash
./scripts/build.sh --download-dir "$(pwd)/../pre-built-llvm-${{ matrix.llvm }}" --llvm-version ${{ matrix.llvm }}
cmake --build rellic-build --target install
```

The build script:
1. Downloads pre-built LLVM and dependencies from cxx-common releases
2. Configures CMake with vcpkg toolchain
3. Builds the project using Ninja
4. Installs to the specified directory

**Sources:** [.github/workflows/ci.yml:57-61](), [scripts/build.sh:1-431]()

#### Step 4: Run Tests

Tests are executed using CMake's CTest:

```bash
cd rellic-build
env CTEST_OUTPUT_ON_FAILURE=1 cmake --build . --target test
```

The `CTEST_OUTPUT_ON_FAILURE=1` environment variable ensures test output is visible when failures occur.

**Sources:** [.github/workflows/ci.yml:63-68]()

#### Step 5: Build with CMake Presets

An additional build validates the CMake preset system:

```bash
export CMAKE_TOOLCHAIN_FILE=${GITHUB_WORKSPACE}/${VCPKG_ROOT_PART}/scripts/buildsystems/vcpkg.cmake
export INSTALL_DIR=${GITHUB_WORKSPACE}/${INSTALL_DIR_PART}
scripts/build-preset.sh debug
```

This ensures the preset-based build configuration (documented in [CMake Presets](#5.2)) works correctly.

**Sources:** [.github/workflows/ci.yml:70-78]()

#### Step 6: Package and Test Installation

```mermaid
graph LR
    LOCATE["Locate packages<br/>(*.deb, *.rpm, *.tar.gz)"]
    INSTALL["Install DEB package<br/>(dpkg -i)"]
    TEST["Test installation<br/>(rellic-decomp --version)"]
    UPLOAD["Upload artifacts<br/>(DEB, RPM, TGZ)"]
    
    LOCATE --> INSTALL
    INSTALL --> TEST
    TEST --> UPLOAD
    
    style LOCATE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The workflow identifies package files, installs the DEB package, verifies the installation works, and uploads all three package formats as artifacts.

**Sources:** [.github/workflows/ci.yml:80-122]()

#### Step 7: Integration Tests (Conditional)

For LLVM 14 on Ubuntu 20.04 (currently not in the matrix), the workflow runs AnghaBench 1K tests:

```bash
apt-get install -y clang-${{ matrix.llvm }}
python3 -m pip install -r external/lifting-tools-ci/requirements.txt
scripts/test-angha-1k.sh --rellic-cmd "rellic-decomp"
```

**Note:** This step is currently disabled as the matrix only includes LLVM 16 on Ubuntu 22.04.

**Sources:** [.github/workflows/ci.yml:97-104]()

---

### macOS Build Pipeline

The `build_mac` job runs natively on macOS runners with a similar but simplified pipeline:

| Step | Command |
|------|---------|
| Install Ninja | `brew install ninja` |
| Build | `./scripts/build.sh --download-dir "$(pwd)/../pre-built-llvm-16" --llvm-version 16` |
| Install | `cmake --build rellic-build --target install` |
| Test | `env CTEST_OUTPUT_ON_FAILURE=1 cmake --build rellic-build --target test` |
| Upload | Upload `.tar.gz` package only |

The macOS build produces only `.tar.gz` packages, as DEB and RPM formats are Linux-specific.

**Sources:** [.github/workflows/ci.yml:124-170]()

---

### Release Process

```mermaid
graph TB
    NEEDS["Requires:<br/>build_linux success<br/>build_mac success"]
    TRIGGER["Trigger:<br/>Push to tag<br/>(refs/tags/*)"]
    
    CHECKOUT["Checkout repository"]
    CHANGELOG["Generate changelog<br/>(scripts/generate_changelog.sh)"]
    DOWNLOAD["Download all build artifacts"]
    
    CREATE["Create draft release<br/>(actions/create-release@v1)"]
    
    GROUP_UBUNTU["Group Ubuntu packages<br/>(zip -r9)"]
    GROUP_MACOS["Group macOS packages<br/>(zip -r9)"]
    
    UPLOAD_UBUNTU["Upload Ubuntu ZIP<br/>(rellic_ubuntu-22.04_packages.zip)"]
    UPLOAD_MACOS["Upload macOS ZIP<br/>(rellic_macos-12_packages.zip)"]
    
    NEEDS --> TRIGGER
    TRIGGER --> CHECKOUT
    CHECKOUT --> CHANGELOG
    CHANGELOG --> DOWNLOAD
    DOWNLOAD --> CREATE
    CREATE --> GROUP_UBUNTU
    CREATE --> GROUP_MACOS
    GROUP_UBUNTU --> UPLOAD_UBUNTU
    GROUP_MACOS --> UPLOAD_MACOS
    
    style CREATE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The `release_packages` job only runs when:
1. All build jobs succeed
2. A tag is pushed (detected by `startsWith(github.event.ref, 'refs/tags')`)

The job performs the following:

1. **Generate Changelog**: Runs `scripts/generate_changelog.sh` to create a `changelog.md` file
2. **Download Artifacts**: Downloads all artifacts from `build_linux` and `build_mac` jobs
3. **Create Release**: Uses `actions/create-release@v1` to create a draft prerelease on GitHub
4. **Package by Platform**: Groups artifacts into platform-specific ZIP files:
   - `rellic_ubuntu-22.04_packages.zip`: Contains DEB, RPM, and TGZ for Ubuntu
   - `rellic_macos-12_packages.zip`: Contains TGZ for macOS
5. **Upload Assets**: Attaches ZIP files to the GitHub release

**Sources:** [.github/workflows/ci.yml:173-243]()

---

### Docker Build Pipeline

```mermaid
graph TB
    CHECKOUT["Checkout repository<br/>(fetch-depth: 0,<br/>submodules: true)"]
    
    BUILD["Docker build<br/>-f Dockerfile<br/>--build-arg UBUNTU_VERSION=22.04<br/>--build-arg ARCH=amd64<br/>--build-arg LLVM_VERSION=16"]
    
    TAG["Tag:<br/>docker.pkg.github.com/lifting-bits/rellic/<br/>rellic-llvm16-ubuntu22.04-amd64:latest"]
    
    TEST["Test Docker image<br/>(docker run --rm ... --version)"]
    
    CHECKOUT --> BUILD
    BUILD --> TAG
    TAG --> TEST
    
    style BUILD fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The `Docker_Linux` job builds Docker images for each LLVM/Ubuntu combination:

| Parameter | Value |
|-----------|-------|
| `UBUNTU_VERSION` | 22.04 |
| `LLVM_VERSION` | 16 |
| `ARCH` | amd64 |

The image is tagged as:
```
docker.pkg.github.com/lifting-bits/rellic/rellic-llvm16-ubuntu22.04-amd64:latest
```

After building, the workflow tests the image by running `rellic-decomp --version` inside the container.

**Sources:** [.github/workflows/ci.yml:245-262]()

---

## Differential Testing Workflow (diff_tests.yml)

The differential testing workflow detects regressions by comparing decompilation outputs between a pull request and its base branch.

### Workflow Trigger and Configuration

```yaml
on:
  pull_request:
    branches:
      - '*'
```

The workflow runs on all pull requests and uses the same container image as the main CI:

```
ghcr.io/lifting-bits/cxx-common/vcpkg-builder-ubuntu-v2:20.04
```

**Note:** This workflow uses Ubuntu 20.04 while the main CI uses 22.04.

**Sources:** [.github/workflows/diff_tests.yml:1-28]()

---

### Differential Testing Pipeline

```mermaid
graph TB
    FETCH_NEW["Fetch PR branch<br/>(actions/checkout@v3)"]
    FETCH_OLD["Fetch base branch<br/>(actions/checkout@v3<br/>path: old)"]
    
    INSTALL["Install dependencies<br/>(clang-16, ninja-build, etc.)"]
    DOWNLOAD["Download cxx-common<br/>(from releases)"]
    
    BUILD_OLD["Build old rellic<br/>(cmake -S old -B rellic-build-old)"]
    BUILD_NEW["Build new rellic<br/>(cmake -S . -B rellic-build)"]
    
    RUN_DIFF["Run diff_outputs.mk<br/>(OLD_RELLIC, NEW_RELLIC)"]
    
    SUMMARY["Generate job summary<br/>(GITHUB_STEP_SUMMARY)"]
    COMMENT["Post PR comment<br/>(github.rest.issues.createComment)"]
    
    FETCH_NEW --> INSTALL
    FETCH_OLD --> INSTALL
    INSTALL --> DOWNLOAD
    DOWNLOAD --> BUILD_OLD
    DOWNLOAD --> BUILD_NEW
    BUILD_OLD --> RUN_DIFF
    BUILD_NEW --> RUN_DIFF
    RUN_DIFF --> SUMMARY
    RUN_DIFF --> COMMENT
    
    style RUN_DIFF fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The workflow performs the following steps:

1. **Fetch Both Versions**: Checks out the PR branch and base branch (`github.base_ref`) separately
2. **Install Dependencies**: Adds LLVM APT repository and installs build tools and `clang-16`
3. **Download Pre-built Dependencies**: Downloads cxx-common from releases (v0.4.1)
4. **Build Both Versions**: Builds both old and new rellic with identical CMake configuration
5. **Run Comparison**: Executes `tests/tools/decomp/diff_outputs.mk` with both binaries
6. **Report Results**: 
   - Writes diff summary to `GITHUB_STEP_SUMMARY` (visible in Actions UI)
   - Posts detailed diff as a PR comment using GitHub API

The `diff_outputs.mk` makefile decompiles test cases with both versions and generates a markdown diff report.

**Sources:** [.github/workflows/diff_tests.yml:30-113]()

---

### Diff Output Format

The workflow generates markdown output showing differences between old and new decompilation results. The output is posted in two places:

1. **GitHub Actions Job Summary**: Available at the workflow run URL
2. **PR Comment**: Posted directly to the pull request with format:

```markdown
See the diff generated by this PR for the tests here: https://github.com/lifting-bits/rellic/actions/runs/${{ github.run_id }}
<details>

[Diff content from diff_outputs.mk]

</details>
```

**Sources:** [.github/workflows/diff_tests.yml:94-112]()

---

## AnghaBench Post-Build Workflow (anghabench-after-build.yml)

This workflow runs comprehensive AnghaBench benchmarks after the main CI completes successfully.

### Workflow Trigger

```yaml
on:
  workflow_run:
    workflows: ["VCPKG Continuous Integration"]
    types: [completed]
```

This ensures AnghaBench tests only run after successful builds, preventing wasted compute on broken builds.

**Sources:** [.github/workflows/anghabench-after-build.yml:3-8]()

---

### AnghaBench Pipeline

```mermaid
graph TB
    EXTRACT["Extract branch name<br/>(from GITHUB_REF)"]
    CHECKOUT["Checkout PR branch<br/>(workflow_run.head_branch)"]
    SETUP["Setup Python 3.8"]
    
    INSTALL["Install prerequisites<br/>(i386 libs, cmake, build tools)"]
    BUILD["Build rellic<br/>(scripts/build.sh --install)"]
    
    FETCH["Fetch AnghaBench data<br/>(datasets/fetch_anghabench.sh<br/>--run-size 1k)"]
    EXTRACT_DATA["Extract bitcode archives<br/>(tar -xJf)"]
    
    RUN_DECOMP["Run decompilation<br/>(tool_run_scripts/rellic.py<br/>--slack-notify)"]
    RUN_RECOMP["Run recompilation<br/>(tool_run_scripts/recompile.py<br/>--slack-notify)"]
    
    UPLOAD["Upload to DigitalOcean Spaces<br/>(s3cmd put)"]
    NOTIFY["Send Slack notification<br/>(with download URLs)"]
    
    EXTRACT --> CHECKOUT
    CHECKOUT --> SETUP
    SETUP --> INSTALL
    INSTALL --> BUILD
    BUILD --> FETCH
    FETCH --> EXTRACT_DATA
    EXTRACT_DATA --> RUN_DECOMP
    RUN_DECOMP --> RUN_RECOMP
    RUN_RECOMP --> UPLOAD
    UPLOAD --> NOTIFY
    
    style RUN_DECOMP fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RUN_RECOMP fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [.github/workflows/anghabench-after-build.yml:10-142]()

---

### AnghaBench Execution Steps

#### 1. Prerequisites Installation

```bash
sudo dpkg --add-architecture i386
sudo apt-get update && sudo apt-get -qqy upgrade
sudo apt-get install -qqy \
  git curl wget unzip xz-utils pixz jq s3cmd ninja-build pkg-config \
  liblzma-dev zlib1g-dev libtinfo-dev build-essential \
  libc6-dev:i386 libstdc++-*-dev:i386 g++-multilib
```

Installs i386 cross-compilation support for multi-architecture testing.

**Sources:** [.github/workflows/anghabench-after-build.yml:43-51]()

#### 2. Build Rellic

```bash
./scripts/build.sh \
    --install \
    --extra-cmake-args "-DCMAKE_BUILD_TYPE=Release" \
    --download-dir "$(pwd)/../pre-built-llvm-16" \
    --llvm-version 16
```

Builds rellic in Release mode with installation.

**Sources:** [.github/workflows/anghabench-after-build.yml:52-58]()

#### 3. Fetch AnghaBench Dataset

```bash
pushd external/lifting-tools-ci
python3 -m pip install -r requirements.txt
mkdir -p decompiled recompiled
datasets/fetch_anghabench.sh --clang 16 --bitcode --run-size 1k
```

The `1k` run size means 1000 programs × 4 architectures = 4000 test cases.

**Sources:** [.github/workflows/anghabench-after-build.yml:59-79]()

#### 4. Run Decompilation Benchmark

```bash
tool_run_scripts/rellic.py \
    --run-name "[Rellic After Build CI Run] [size: 1k] [rellic: ${BRANCH}]" \
    --rellic rellic-decomp \
    --input-dir $(pwd)/bitcode \
    --output-dir $(pwd)/decompiled \
    --slack-notify
```

Decompiles all bitcode files and reports results to Slack.

**Sources:** [.github/workflows/anghabench-after-build.yml:81-91]()

#### 5. Run Recompilation Validation

```bash
tool_run_scripts/recompile.py \
    --run-name "[Rellic After Build CI Run] [size: 1k] [recompile]" \
    --clang clang-16 \
    --input-dir $(pwd)/decompiled \
    --output-dir $(pwd)/recompiled \
    --slack-notify
```

Attempts to recompile all decompiled C code, validating syntactic correctness.

**Sources:** [.github/workflows/anghabench-after-build.yml:93-99]()

#### 6. Upload Results to Cloud Storage

```bash
datenow=$(date +'%F-%H-%M')
tar -Ipixz -cf rellic-ci-${datenow}.tar.xz decompiled
tar -Ipixz -cf recompile-ci-${datenow}.tar.xz recompiled

s3cmd -c /dev/null \
  '--host-bucket=%(bucket)s.nyc3.digitaloceanspaces.com' \
  --acl-public \
  put \
  rellic-ci-${datenow}.tar.xz \
  s3://tob-amp-ci-results/rellic/
```

Archives are uploaded to DigitalOcean Spaces at:
- `https://tob-amp-ci-results.nyc3.digitaloceanspaces.com/rellic/rellic-ci-{timestamp}.tar.xz`
- `https://tob-amp-ci-results.nyc3.digitaloceanspaces.com/recompile/recompile-ci-{timestamp}.tar.xz`

**Sources:** [.github/workflows/anghabench-after-build.yml:108-141]()

---

### AnghaBench Configuration

| Environment Variable | Value | Purpose |
|---------------------|-------|---------|
| `RUN_SIZE` | `1k` | Number of programs per architecture (1000) |
| `LLVM_VERSION` | `16` | LLVM version for clang |
| `SLACK_HOOK` | Secret | Webhook URL for Slack notifications |
| `DO_TOKEN` | Secret | DigitalOcean API token |
| `AWS_ACCESS_KEY_ID` | Secret | DigitalOcean Spaces access key |
| `AWS_SECRET_ACCESS_KEY` | Secret | DigitalOcean Spaces secret key |

**Sources:** [.github/workflows/anghabench-after-build.yml:100-106](), [.github/workflows/anghabench-after-build.yml:138-141]()

---

## Build Infrastructure

### Container Images

```mermaid
graph LR
    BASE["ghcr.io/lifting-bits/cxx-common/<br/>vcpkg-builder-{os}-v2:{version}"]
    
    UBUNTU2204["vcpkg-builder-ubuntu-v2:22.04"]
    UBUNTU2004["vcpkg-builder-ubuntu-v2:20.04"]
    
    CONTAINS["Contains:<br/>- vcpkg package manager<br/>- Build tools (cmake, ninja)<br/>- Compiler toolchains<br/>- Pre-configured environment"]
    
    BASE --> UBUNTU2204
    BASE --> UBUNTU2004
    UBUNTU2204 --> CONTAINS
    UBUNTU2004 --> CONTAINS
    
    style BASE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The CI uses pre-built container images from the `cxx-common` project that include:
- vcpkg package manager
- Build tools (CMake, Ninja)
- Compiler toolchains (Clang, GCC)
- System libraries and headers
- Pre-configured build environment

These images significantly reduce CI build times by avoiding repeated dependency compilation.

**Sources:** [.github/workflows/ci.yml:36-40](), [.github/workflows/diff_tests.yml:24-28]()

---

### Dependency Management

The CI relies on pre-built dependencies from the `cxx-common` project:

| Dependency | Version | Source |
|------------|---------|--------|
| LLVM | 16 | cxx-common releases |
| Clang | 16 | cxx-common releases |
| Z3 | ≥4.8 | vcpkg |
| gflags | Latest | vcpkg |
| glog | Latest | vcpkg |
| doctest | Latest | System packages |

The `scripts/build.sh` script downloads pre-built packages from GitHub releases:

```
https://github.com/lifting-bits/cxx-common/releases/download/{version}/vcpkg_{os}_{llvm}_{arch}.tar.xz
```

For example:
```
https://github.com/lifting-bits/cxx-common/releases/download/v0.6.4/vcpkg_ubuntu-22.04_llvm-16_amd64.tar.xz
```

**Sources:** [scripts/build.sh:79-113](), [scripts/build.sh:22-23](), [README.md:183-196]()

---

### Build Script Integration

The `scripts/build.sh` script is the primary build automation tool used by CI. It implements the following logic:

```mermaid
graph TB
    DETECT["Detect OS and architecture<br/>(GetOSVersion, GetArchVersion)"]
    
    COMPUTE["Compute library version<br/>(vcpkg_{os}_{llvm}_{arch})"]
    
    CHECK["Check if libraries exist<br/>(DOWNLOAD_DIR/LIBRARY_VERSION)"]
    
    DOWNLOAD["Download if missing<br/>(DownloadVcpkgLibraries)"]
    
    CONFIGURE["Configure CMake<br/>(Configure function)"]
    
    BUILD["Build with Ninja<br/>(Build function)"]
    
    PACKAGE["Create packages<br/>(Package function)"]
    
    DETECT --> COMPUTE
    COMPUTE --> CHECK
    CHECK -->|Missing| DOWNLOAD
    CHECK -->|Exists| CONFIGURE
    DOWNLOAD --> CONFIGURE
    CONFIGURE --> BUILD
    BUILD --> PACKAGE
    
    style DOWNLOAD fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CONFIGURE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Key functions in `scripts/build.sh`:

| Function | Purpose | Lines |
|----------|---------|-------|
| `GetOSVersion` | Detect Linux distribution | 116-146 |
| `GetArchVersion` | Detect CPU architecture | 54-77 |
| `DownloadLibraries` | Download cxx-common packages | 150-213 |
| `Configure` | Run CMake configuration | 216-233 |
| `Build` | Compile with Ninja | 236-250 |
| `Package` | Create DEB/RPM/TGZ packages | 267-299 |

**Sources:** [scripts/build.sh:1-431]()

---

## Artifacts and Distribution

### Artifact Types

```mermaid
graph TB
    subgraph "Linux Artifacts"
        DEB["Debian Package<br/>(.deb)<br/>For Ubuntu/Debian systems"]
        RPM["RPM Package<br/>(.rpm)<br/>For RedHat/Fedora systems"]
        TGZ_L["Tarball<br/>(.tar.gz)<br/>Generic Linux"]
    end
    
    subgraph "macOS Artifacts"
        TGZ_M["Tarball<br/>(.tar.gz)<br/>Generic macOS"]
    end
    
    subgraph "Docker Artifacts"
        DOCKER["Docker Image<br/>(docker.pkg.github.com)"]
    end
    
    subgraph "Distribution Channels"
        GH_ARTIFACTS["GitHub Actions Artifacts<br/>(Per-build storage)"]
        GH_RELEASES["GitHub Releases<br/>(Tagged releases)"]
        GH_PACKAGES["GitHub Packages<br/>(Docker registry)"]
    end
    
    DEB --> GH_ARTIFACTS
    RPM --> GH_ARTIFACTS
    TGZ_L --> GH_ARTIFACTS
    TGZ_M --> GH_ARTIFACTS
    
    DEB --> GH_RELEASES
    RPM --> GH_RELEASES
    TGZ_L --> GH_RELEASES
    TGZ_M --> GH_RELEASES
    
    DOCKER --> GH_PACKAGES
    
    style GH_RELEASES fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [.github/workflows/ci.yml:80-122](), [.github/workflows/ci.yml:159-170]()

---

### Package Contents

All packages (DEB, RPM, TGZ) include:

| Component | Path | Description |
|-----------|------|-------------|
| `rellic-decomp` | `/usr/local/bin/` | Main decompilation CLI |
| `rellic-headergen` | `/usr/local/bin/` | Header generation tool |
| `rellic-xref` | `/usr/local/bin/` | Web interface server |
| `rellic-repl` | `/usr/local/bin/` | Interactive REPL |
| Libraries | `/usr/local/lib/` | Rellic shared/static libraries |
| Headers | `/usr/local/include/rellic/` | C++ header files |
| CMake configs | `/usr/local/lib/cmake/rellic/` | CMake package files |

**Sources:** [scripts/build.sh:267-299]()

---

### Package Naming Convention

Packages follow this naming scheme:

```
rellic-{version}.{commit}-{os}-{arch}.{extension}
```

Where:
- `{version}`: Git tag (e.g., `0.4.0`)
- `{commit}`: Short commit hash (first 7 characters)
- `{os}`: Operating system identifier
- `{arch}`: Architecture (amd64, arm64)
- `{extension}`: Package format (deb, rpm, tar.gz)

Example:
```
rellic-0.4.0.a1b2c3d-ubuntu-22.04-amd64.deb
```

The version is computed in the build script:

```bash
rellic_tag=$(cd "${SRC_DIR}" && git describe --tags --always --abbrev=0)
rellic_commit=$(cd "${SRC_DIR}" && git rev-parse HEAD | cut -c1-7)
rellic_version="${rellic_tag:1}.${rellic_commit}"
```

**Sources:** [scripts/build.sh:269-278]()

---

### GitHub Releases

When a tag is pushed, the `release_packages` job creates a GitHub release with:

1. **Release Notes**: Generated from `scripts/generate_changelog.sh`
2. **Platform Bundles**:
   - `rellic_ubuntu-22.04_packages.zip`: All Linux packages
   - `rellic_macos-12_packages.zip`: All macOS packages
3. **Release Type**: Draft prerelease (requires manual review before publishing)

The release creation uses:

```yaml
- uses: actions/create-release@v1
  with:
    tag_name: ${{ github.ref }}
    release_name: Version ${{ github.ref }}
    body_path: rellic/changelog.md
    draft: true
    prerelease: true
```

**Sources:** [.github/workflows/ci.yml:199-211]()

---

### Docker Image Distribution

Docker images are tagged and distributed through GitHub Packages:

```
docker.pkg.github.com/lifting-bits/rellic/rellic-llvm{version}-ubuntu{version}-{arch}:latest
```

Example:
```
docker.pkg.github.com/lifting-bits/rellic/rellic-llvm16-ubuntu22.04-amd64:latest
```

The images are also available on Docker Hub (as mentioned in README.md) but the CI workflow currently only builds for GitHub Packages.

**Sources:** [.github/workflows/ci.yml:256-261](), [README.md:197-199]()

---

## CI Performance and Optimization

### Build Time Optimization Strategies

| Strategy | Implementation | Benefit |
|----------|----------------|---------|
| Pre-built dependencies | cxx-common releases with vcpkg | Eliminates ~1 hour of LLVM compilation |
| Container caching | Pre-configured Docker images | Reduces setup time by ~10 minutes |
| Parallel jobs | `build_linux`, `build_mac`, `Docker_Linux` run concurrently | Total CI time < individual job times |
| Ninja build system | `-G Ninja` in CMake | Faster incremental builds |
| Artifact reuse | `release_packages` downloads artifacts instead of rebuilding | No duplicate builds for releases |

**Sources:** [scripts/build.sh:79-113](), [.github/workflows/ci.yml:222-230](), [.github/workflows/ci.yml:173-177]()

---

### Resource Allocation

| Job | Runner Type | Typical Duration | Resource Usage |
|-----|-------------|------------------|----------------|
| `build_linux` | `gha-ubuntu-32` | ~15-20 minutes | 32 GB RAM, 8 cores |
| `build_mac` | `macos-12` | ~20-25 minutes | Standard macOS runner |
| `Docker_Linux` | `ubuntu-latest` | ~10-15 minutes | Standard Linux runner |
| `release_packages` | `ubuntu-22.04` | ~2-5 minutes | Minimal (artifact processing) |
| AnghaBench | `gha-ubuntu-32` | ~60-90 minutes | 32 GB RAM (1K run size) |

The `gha-ubuntu-32` runner provides 32 GB of RAM, which is necessary for building LLVM-based projects and running large test suites.

**Sources:** [.github/workflows/ci.yml:35](), [.github/workflows/anghabench-after-build.yml:19]()

---

## Secrets and Environment Variables

### Required Secrets

The CI workflows require the following GitHub Secrets:

| Secret | Usage | Workflow |
|--------|-------|----------|
| `GITHUB_TOKEN` | Automatic (provided by GitHub) | All workflows |
| `ACCESS_TOKEN` | Git authentication for submodules | AnghaBench |
| `SLACK_HOOK` | Slack webhook URL for notifications | AnghaBench |
| `DO_TOKEN` | DigitalOcean API token | AnghaBench |
| `DO_SPACES_KEY_ID` | DigitalOcean Spaces access key | AnghaBench |
| `DO_SPACES_SECRET` | DigitalOcean Spaces secret key | AnghaBench |

**Sources:** [.github/workflows/ci.yml:204](), [.github/workflows/anghabench-after-build.yml:37-38](), [.github/workflows/anghabench-after-build.yml:104-106](), [.github/workflows/anghabench-after-build.yml:139-141]()

---

### Environment Variables in Workflows

| Variable | Value | Purpose |
|----------|-------|---------|
| `CC` | `clang` | C compiler for builds |
| `CXX` | `clang++` | C++ compiler for builds |
| `CTEST_OUTPUT_ON_FAILURE` | `1` | Show test output on failure |
| `CMAKE_TOOLCHAIN_FILE` | vcpkg path | CMake vcpkg integration |
| `VCPKG_TARGET_TRIPLET` | `x64-linux-rel` / `x64-osx-rel` | vcpkg target specification |
| `GITHUB_WORKSPACE` | Automatic | Workspace directory path |
| `GITHUB_OUTPUT` | Automatic | Output variable file |
| `GITHUB_STEP_SUMMARY` | Automatic | Job summary markdown file |

**Sources:** [.github/workflows/ci.yml:19-21](), [.github/workflows/ci.yml:68](), [.github/workflows/ci.yml:73-78](), [.github/workflows/diff_tests.yml:77]()

---

## Future Improvements and Maintenance

### Commented-Out Features

The workflow contains several commented-out or conditional features:

1. **Scheduled Runs**: Lines 5-6 in `ci.yml` have a commented cron schedule for running every 6 hours
2. **AnghaBench in Main CI**: Lines 97-104 in `ci.yml` conditionally run AnghaBench 1K for LLVM 14, but the matrix only includes LLVM 16

### Version Management

The workflows are configured for:
- **Current**: LLVM 16, Ubuntu 22.04, macOS 12
- **Legacy** (in diff tests): Ubuntu 20.04
- **cxx-common**: v0.6.4 (main CI), v0.4.1 (diff tests)

To update LLVM versions, modify the matrix in:
- [.github/workflows/ci.yml:30-32]()
- [.github/workflows/ci.yml:131-133]()
- [.github/workflows/diff_tests.yml:15]()
- [.github/workflows/anghabench-after-build.yml:15]()

**Sources:** [.github/workflows/ci.yml:5-6](), [.github/workflows/ci.yml:97-104](), [.github/workflows/ci.yml:30-32](), [.github/workflows/diff_tests.yml:15-16]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/diff_tests.yml](.github/workflows/diff_tests.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [scripts/build.sh](scripts/build.sh)
- [scripts/decompile.py](scripts/decompile.py)
- [scripts/roundtrip.py](scripts/roundtrip.py)

</details>



The Rellic testing framework provides comprehensive validation of the decompiler's functionality through unit tests and functional testing. This document describes the different testing approaches employed in the codebase, how they're organized, and how they can be executed.

The testing framework focuses on validating both individual components through unit tests and the end-to-end decompilation process through functional tests. For information about benchmarking with AnghaBench, see [Benchmarking with AnghaBench](#4.3).

## Testing Architecture

Rellic employs multiple testing strategies to ensure correctness and robustness:

1. **Unit Tests**: Component-level tests that verify the correctness of specific classes and functions
2. **Roundtrip Tests**: Functional tests that validate the complete decompilation pipeline by decompiling a program and then recompiling it
3. **Translation-Only Tests**: Tests that verify only the decompilation capability without recompilation
4. **Header Generation Tests**: Tests for validating the header generation functionality

### Testing Architecture Diagram

```mermaid
flowchart TD
    subgraph "Test Framework"
        UnitTests["Unit Tests
        (doctest-based)"]
        RoundtripTests["Roundtrip Tests
        Full decompile-recompile cycle"]
        TranslationTests["Translation-Only Tests
        Decompile without recompile"]
        DecompileTests["Decompile Tests
        Basic decompilation functionality"]
        HeaderGenTests["Header Generation Tests"]
    end

    subgraph "Code Under Test"
        Core["Core Decompilation Engine"]
        ASTPasses["AST Refinement Passes"]
        Tools["User-Facing Tools"]
    end

    UnitTests --> Core
    UnitTests --> ASTPasses
    RoundtripTests --> Tools
    RoundtripTests --> Core
    TranslationTests --> Core
    DecompileTests --> Core
    HeaderGenTests --> Tools
```

Sources: [CMakeLists.txt:107-146](), [unittests/CMakeLists.txt:1-27]()

## Unit Testing

Rellic uses the doctest framework for unit testing. Unit tests focus on individual components of the decompiler, such as the AST builders, Z3 integration, and utility functions.

### Unit Test Structure

```mermaid
classDiagram
    class TestAST {
        ASTBuilder.cpp
        StructGenerator.cpp
        Util.cpp
        Z3ConvVisitor.cpp
    }
    
    class UnitTest {
        "UnitTest.cpp"
        "Main test entry point"
    }
    
    UnitTest --> TestAST
```

Unit tests are organized in the `unittests` directory and are compiled into a single executable. The tests use doctest's TEST_SUITE and SCENARIO macros to define test cases.

Example test pattern from Z3ConvVisitor.cpp:

```
TEST_SUITE("Z3ConvVisitor::VisitFunctionDecl") {
  SCENARIO("Create a z3::func_decl for a given clang::FunctionDecl") {
    GIVEN("Function `int f(int a, char b);`") {
      // Test setup
      THEN("return an uninterpreted function `f(bv32 bv8 bv32)`") {
        // Assertions
      }
    }
  }
}
```

Sources: [unittests/CMakeLists.txt:1-27](), [unittests/AST/Z3ConvVisitor.cpp:15-62]()

## Functional Testing

Functional tests validate the end-to-end behavior of the decompiler through different approaches:

### Roundtrip Testing

Roundtrip testing is the most comprehensive validation approach. It tests the complete decompilation pipeline by:

1. Compiling a source file to generate LLVM bitcode
2. Decompiling the bitcode to C code using Rellic
3. Recompiling the generated C code
4. Comparing the behavior of the original and recompiled programs

The comparison includes:
- Standard output
- Standard error
- Return code

This ensures that the decompiled code maintains functional equivalence with the original program.

#### Roundtrip Testing Workflow

```mermaid
sequenceDiagram
    participant SourceC as "C Source Code (.c)"
    participant Bitcode as "LLVM Bitcode (.bc)"
    participant DecompiledC as "Decompiled C (.c)"
    participant Binary1 as "Original Binary"
    participant Binary2 as "Recompiled Binary"
    participant TestResults as "Test Results"
    
    SourceC->>Bitcode: Compile with Clang
    Bitcode->>DecompiledC: Decompile with rellic-decomp
    SourceC->>Binary1: Compile with Clang
    DecompiledC->>Binary2: Compile with Clang
    Binary1->>TestResults: Run and capture output
    Binary2->>TestResults: Run and capture output
    TestResults->>TestResults: Compare outputs
```

Sources: [scripts/roundtrip.py:1-139](), [CMakeLists.txt:125-128]()

#### Translation-Only Testing

For code that may not yet successfully roundtrip (due to limitations in the decompiler), translation-only testing verifies that Rellic can at least produce a valid C output without testing recompilation and execution.

Sources: [scripts/roundtrip.py:1-139](), [CMakeLists.txt:131-134]()

### Decompile Testing

The simplest form of functional testing, decompile testing simply verifies that Rellic can decompile a given LLVM bitcode or LLVM IR file without errors.

Sources: [scripts/decompile.py:1-80](), [CMakeLists.txt:137-140]()

### Header Generation Testing

Tests the functionality of the rellic-headergen tool, which generates C header files from LLVM bitcode.

Sources: [CMakeLists.txt:142-145]()

## Test Organization

The tests are organized as follows:

| Test Type | Location | Test Runner | Files Tested |
|-----------|----------|-------------|--------------|
| Unit Tests | `unittests/` | CMake CTest | Internal components |
| Roundtrip Tests | `tests/tools/decomp/` | Python script | Complete C programs |
| Translation-Only Tests | `tests/tools/decomp/failing-rebuild/` | Python script | Programs that decompile but don't recompile |
| Decompile Tests | `tests/tools/decomp/` | Python script | LLVM bitcode and IR files |
| Header Generation Tests | `tests/tools/headergen/` | Python script | LLVM bitcode files |

Sources: [CMakeLists.txt:107-146](), [scripts/roundtrip.py:129-136](), [scripts/decompile.py:70-77]()

## Running Tests

The testing framework is integrated with CMake, which allows easy execution of all tests. The following diagram shows how tests are executed:

```mermaid
flowchart TD
    BuildSystem["CMake Build System"] --> EnableTesting["enable_testing()"]
    EnableTesting --> Configurations["Test Configurations"]
    
    Configurations --> UnitTest["test_rellic-unittest
    (doctest-based unit tests)"]
    Configurations --> RoundtripTest["test_roundtrip_rebuild
    (Full roundtrip tests)"]
    Configurations --> TranslateTest["test_roundtrip_translate_only
    (Decompile without rebuild)"]
    Configurations --> DecompileTest["test_decompile
    (Decompilation tests)"]
    Configurations --> HeaderGenTest["test_headergen
    (Header generation tests)"]
    
    UnitTest --> TestExecution["Test Execution (CTest)"]
    RoundtripTest --> TestExecution
    TranslateTest --> TestExecution
    DecompileTest --> TestExecution
    HeaderGenTest --> TestExecution
    
    TestExecution --> Results["Test Results"]
```

### Running all tests

To run all tests, build the project with testing enabled and then run CTest:

```
cmake -B build -S . -DRELLIC_ENABLE_TESTING=ON
cmake --build build
cd build && ctest
```

### Test Configuration Options

Several options are available when configuring tests:

- `RELLIC_ENABLE_TESTING` (CMake option): Enable or disable testing (default: OFF)
- `--translate-only` (roundtrip.py option): Test only decompilation without recompilation
- `--timeout` (script option): Set timeout for test execution
- `--cflags` (roundtrip.py option): Pass additional flags to the compiler

Sources: [CMakeLists.txt:107-146](), [scripts/roundtrip.py:105-117](), [scripts/decompile.py:54-58]()

## Test Implementation Details

### Test Script Execution

The Python test scripts are executed by CTest with the built rellic tools. For example, the roundtrip test is set up in the CMakeLists.txt:

```cmake
add_test(NAME test_roundtrip_rebuild
  COMMAND "${Python3_EXECUTABLE}" scripts/roundtrip.py $<TARGET_FILE:${RELLIC_DECOMP}> tests/tools/decomp/ "${CLANG_PATH}" --timeout 30 ${RELLIC_TEST_ARGS}
  WORKING_DIRECTORY ${CMAKE_SOURCE_DIR}
)
```

This finds the Python interpreter, runs the roundtrip.py script with the path to the rellic-decomp executable, the test directory, and the clang compiler path.

### Test Result Validation

For roundtrip tests, the validation compares:

1. The standard output of the original and recompiled programs
2. The standard error of both programs
3. The return codes of both programs

For unit tests, validation is done through doctest assertions within the test case definitions.

Sources: [scripts/roundtrip.py:93-98](), [unittests/AST/Z3ConvVisitor.cpp:25-30]()

## Continuous Integration Testing

All tests are executed in the continuous integration (CI) pipeline to ensure that changes don't break existing functionality. For more information about the CI/CD pipeline, see [CI/CD Pipeline](#4.1).

---

# Page: AnghaBench Benchmarking

# AnghaBench Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/anghabench-after-build.yml](.github/workflows/anghabench-after-build.yml)
- [scripts/requirements.txt](scripts/requirements.txt)
- [scripts/run-on-anghabench.sh](scripts/run-on-anghabench.sh)
- [scripts/test-angha-1k.sh](scripts/test-angha-1k.sh)
- [tools/plugins/ida-rellic.py](tools/plugins/ida-rellic.py)

</details>



## Purpose and Scope

This document describes Rellic's integration with the AnghaBench dataset for large-scale validation and benchmarking. AnghaBench provides thousands of real-world C programs compiled to LLVM bitcode across multiple architectures, enabling comprehensive decompilation quality assessment. The benchmarking system measures both decompilation success rates and recompilation correctness of the generated C code.

For information about other testing approaches, see [Testing Framework](#6.2). For details on the CI/CD pipeline that orchestrates these benchmarks, see [CI/CD Pipeline](#6.1).

---

## AnghaBench Dataset Overview

AnghaBench is a curated collection of C programs extracted from real-world open source projects. The dataset is organized by architecture and compiled with specific LLVM versions to produce consistent bitcode for decompilation testing.

### Dataset Structure

The dataset is organized hierarchically:

```
bitcode/
├── amd64/
├── arm32/
├── arm64/
└── x86/
```

Each architecture directory contains thousands of bitcode files extracted from various source projects. The "1K" run size refers to approximately 1000 test cases per architecture, totaling around 4000 test cases across all four architectures.

**Sources:** [scripts/test-angha-1k.sh:88-94](), [.github/workflows/anghabench-after-build.yml:67-76]()

---

## Benchmark Workflow

The AnghaBench benchmarking process involves three main phases: dataset acquisition, decompilation, and recompilation validation.

```mermaid
graph TB
    subgraph "Phase 1: Dataset Acquisition"
        FETCH["fetch_anghabench.sh"]
        DOWNLOAD["Download from<br/>lifting-tools-ci"]
        EXTRACT["Extract .tar.xz<br/>archives"]
        BC_DIR["bitcode/<br/>├── amd64/<br/>├── arm32/<br/>├── arm64/<br/>└── x86/"]
    end
    
    subgraph "Phase 2: Decompilation"
        RELLIC_PY["tool_run_scripts/rellic.py"]
        DECOMP_CMD["rellic-decomp"]
        SETTINGS["ci/angha_1k_test_settings.json<br/>Test configuration"]
        DECOMP_DIR["decompiled/<br/>├── amd64/<br/>├── arm32/<br/>├── arm64/<br/>└── x86/"]
        STATS1["stats.json<br/>Decompilation results"]
    end
    
    subgraph "Phase 3: Recompilation"
        RECOMP_PY["tool_run_scripts/recompile.py"]
        CLANG["clang-{version}"]
        RECOMP_DIR["recompiled/<br/>├── amd64/<br/>├── arm32/<br/>├── arm64/<br/>└── x86/"]
        STATS2["stats.json<br/>Recompilation results"]
    end
    
    subgraph "Phase 4: Results"
        CHECK["check_test()<br/>Count failures"]
        ARCHIVE["tar -Ipixz<br/>Create archives"]
        UPLOAD["s3cmd put<br/>Upload to DigitalOcean"]
        NOTIFY["tool_run_scripts/slack.py<br/>Notifications"]
    end
    
    FETCH --> DOWNLOAD
    DOWNLOAD --> EXTRACT
    EXTRACT --> BC_DIR
    
    BC_DIR --> RELLIC_PY
    SETTINGS --> RELLIC_PY
    RELLIC_PY --> DECOMP_CMD
    DECOMP_CMD --> DECOMP_DIR
    DECOMP_DIR --> STATS1
    
    DECOMP_DIR --> RECOMP_PY
    RECOMP_PY --> CLANG
    CLANG --> RECOMP_DIR
    RECOMP_DIR --> STATS2
    
    STATS1 --> CHECK
    STATS2 --> CHECK
    DECOMP_DIR --> ARCHIVE
    RECOMP_DIR --> ARCHIVE
    ARCHIVE --> UPLOAD
    CHECK --> NOTIFY
    UPLOAD --> NOTIFY
```

**Sources:** [.github/workflows/anghabench-after-build.yml:59-141](), [scripts/test-angha-1k.sh:88-122](), [scripts/run-on-anghabench.sh:59-110]()

---

## Execution Modes

AnghaBench benchmarking can be executed in three distinct modes, each serving different purposes in the development workflow.

### GitHub Actions After-Build Workflow

The primary automated benchmarking runs after successful CI builds via the `anghabench-after-build.yml` workflow.

| Configuration | Value |
|---------------|-------|
| Trigger | `workflow_run` on "VCPKG Continuous Integration" completion |
| Runner | `gha-ubuntu-32` (32-core Ubuntu runner) |
| LLVM Version | 16 |
| Run Size | 1k (4000 test cases) |
| Python Version | 3.8 |

**Key Steps:**

1. **Build Rellic** - Compiles from the branch that triggered the original CI
2. **Fetch Dataset** - Downloads bitcode from `external/lifting-tools-ci`
3. **Decompile** - Runs `tool_run_scripts/rellic.py` with `--slack-notify`
4. **Recompile** - Runs `tool_run_scripts/recompile.py` with validation
5. **Archive** - Creates compressed `.tar.xz` archives
6. **Upload** - Pushes results to DigitalOcean Spaces at `tob-amp-ci-results.nyc3.digitaloceanspaces.com`
7. **Notify** - Sends Slack messages with download URLs

```mermaid
graph LR
    subgraph "GitHub Actions"
        MAIN_CI["VCPKG CI<br/>Workflow"]
        ANGHA_WF["anghabench-after-build.yml"]
        BUILD["scripts/build.sh<br/>--llvm-version 16<br/>--extra-cmake-args Release"]
        TEST["Run benchmarks"]
        UPLOAD["Upload to<br/>DO Spaces"]
    end
    
    MAIN_CI -->|"workflow_run<br/>on completed"| ANGHA_WF
    ANGHA_WF --> BUILD
    BUILD --> TEST
    TEST --> UPLOAD
```

**Sources:** [.github/workflows/anghabench-after-build.yml:1-142]()

### Local Development Testing

The `test-angha-1k.sh` script enables developers to run AnghaBench tests locally before committing changes.

**Usage:**

```bash
./scripts/test-angha-1k.sh --rellic-cmd rellic-decomp-14.0
```

**Command-Line Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--rellic-cmd <cmd>` | Path to rellic-decomp executable | `rellic-decomp-14.0` |
| `-h, --help` | Display help message | N/A |

The script creates a working directory `rellic-angha-test-1k/` and performs these operations:

1. Fetches the 1K dataset for LLVM 14
2. Tests each architecture independently
3. Validates results using the `check_test()` function
4. Reports failures per architecture
5. Runs recompilation (informational only)

**Failure Detection:**

The `check_test()` function parses `stats.json` to count failures:

```bash
fail_msg=$(\
    PYTHONPATH=${SRC_DIR}/external/lifting-tools-ci/tool_run_scripts \
    python3 -c "import stats,sys; s=stats.Stats(); s.load_json(sys.stdin); print(s.get_fail_count())" \
    < ${input_json})
```

**Sources:** [scripts/test-angha-1k.sh:1-132]()

### Standalone Benchmarking Script

The `run-on-anghabench.sh` script provides a self-contained benchmarking environment, typically used for manual testing or custom CI setups.

**Environment Variables:**

| Variable | Description | Default |
|----------|-------------|---------|
| `RELLIC_BRANCH` | Rellic branch to test | `__RELLIC_BRANCH__` (CI-injected) |
| `RUN_SIZE` | Dataset size (1k, full, etc.) | `__RUN_SIZE__` (CI-injected) |
| `LLVM_VERSION` | LLVM toolchain version | 13 |
| `CI_BRANCH` | lifting-tools-ci branch | CI-defined |

This script performs a complete setup from scratch:

1. Installs system dependencies (`s3cmd`, `pixz`, `cmake`, `ninja-build`, `clang`)
2. Installs Python requirements
3. Clones both `rellic` and `lifting-tools-ci` repositories
4. Builds rellic from source
5. Runs the complete benchmark workflow
6. Uploads results to DigitalOcean Spaces

All output is logged to `build.log`.

**Sources:** [scripts/run-on-anghabench.sh:1-116]()

---

## Test Execution Details

### rellic.py Decompilation Script

The `tool_run_scripts/rellic.py` script from the `external/lifting-tools-ci` repository orchestrates batch decompilation.

**Invocation Example:**

```bash
tool_run_scripts/rellic.py \
    --run-name "[${RUN_NAME}] [size: ${RUN_SIZE}] [rellic: ${RELLIC_BRANCH}]" \
    --rellic rellic-decomp \
    --input-dir $(pwd)/bitcode \
    --output-dir $(pwd)/decompiled \
    --test-options "${SRC_DIR}/ci/angha_1k_test_settings.json" \
    --slack-notify \
    --dump-stats
```

**Key Arguments:**

| Argument | Purpose |
|----------|---------|
| `--run-name` | Descriptive name for the benchmark run |
| `--rellic` | Path to `rellic-decomp` executable |
| `--input-dir` | Directory containing bitcode files |
| `--output-dir` | Directory for decompiled C files |
| `--test-options` | JSON configuration for test behavior |
| `--slack-notify` | Enable Slack notifications (requires `SLACK_HOOK` env var) |
| `--dump-stats` | Write statistics to `stats.json` |

**Sources:** [.github/workflows/anghabench-after-build.yml:86-91](), [scripts/test-angha-1k.sh:100-106]()

### recompile.py Validation Script

The `tool_run_scripts/recompile.py` script validates that decompiled C code can be successfully recompiled.

**Invocation Example:**

```bash
tool_run_scripts/recompile.py \
    --run-name "[${RUN_NAME}] [size: ${RUN_SIZE}] [recompile]" \
    --clang clang-${LLVM_VERSION} \
    --input-dir $(pwd)/decompiled \
    --output-dir $(pwd)/recompiled \
    --slack-notify \
    --dump-stats
```

**Key Arguments:**

| Argument | Purpose |
|----------|---------|
| `--clang` | Clang compiler to use for recompilation |
| `--input-dir` | Directory containing decompiled C files |
| `--output-dir` | Directory for compiled binaries |
| `--dump-stats` | Write recompilation statistics to `stats.json` |

**Sources:** [.github/workflows/anghabench-after-build.yml:94-99](), [scripts/test-angha-1k.sh:116-121]()

---

## Configuration and Settings

### Test Settings JSON

The `ci/angha_1k_test_settings.json` file configures test behavior, including which tests to skip or ignore.

**Purpose:** Provides fine-grained control over:
- Tests to exclude from runs
- Architecture-specific overrides
- Timeout values
- Compiler flags

**Usage in Scripts:**

```bash
--test-options "${SRC_DIR}/ci/angha_1k_test_settings.json"
```

**Sources:** [scripts/test-angha-1k.sh:105]()

### Environment Configuration

The benchmarking system relies on several environment variables for proper operation:

| Variable | Purpose | Example |
|----------|---------|---------|
| `LLVM_VERSION` | LLVM toolchain version | `16` |
| `RUN_SIZE` | Dataset size identifier | `1k` |
| `RELLIC_BRANCH` | Branch being tested | `master` |
| `RUN_NAME` | Descriptive run identifier | `"Rellic After Build CI Run"` |
| `SLACK_HOOK` | Slack webhook URL for notifications | (secret) |
| `DO_TOKEN` | DigitalOcean API token | (secret) |
| `AWS_ACCESS_KEY_ID` | DigitalOcean Spaces key | (secret) |
| `AWS_SECRET_ACCESS_KEY` | DigitalOcean Spaces secret | (secret) |

**Sources:** [.github/workflows/anghabench-after-build.yml:100-106](), [scripts/run-on-anghabench.sh:3-8]()

---

## Results and Statistics

### Statistics JSON Format

Each decompilation and recompilation run produces a `stats.json` file containing detailed results.

**Python Interface:**

The `stats.py` module from `external/lifting-tools-ci` provides programmatic access:

```python
import stats

s = stats.Stats()
s.load_json(input_stream)
fail_count = s.get_fail_count()
s.print_fails()
```

**Failure Checking:**

```bash
PYTHONPATH=${SRC_DIR}/external/lifting-tools-ci/tool_run_scripts \
python3 -c "import stats,sys; s=stats.Stats(); s.load_json(sys.stdin); print(s.get_fail_count())" \
< ${input_json}
```

**Sources:** [scripts/test-angha-1k.sh:26-40]()

### Result Archival

Successful benchmark runs create compressed archives and upload them to cloud storage.

```mermaid
graph LR
    subgraph "Archival Process"
        DECOMP["decompiled/<br/>directory"]
        RECOMP["recompiled/<br/>directory"]
        TAR1["tar -Ipixz<br/>rellic-ci-{date}.tar.xz"]
        TAR2["tar -Ipixz<br/>recompile-ci-{date}.tar.xz"]
        S3CMD["s3cmd put<br/>--acl-public"]
        DO["tob-amp-ci-results<br/>DigitalOcean Space"]
        SLACK["Slack notification<br/>with download URL"]
    end
    
    DECOMP --> TAR1
    RECOMP --> TAR2
    TAR1 --> S3CMD
    TAR2 --> S3CMD
    S3CMD --> DO
    DO --> SLACK
```

**Archive Naming:**

```bash
datenow=$(date +'%F-%H-%M')
rellic-ci-${datenow}.tar.xz      # Decompiled C files
recompile-ci-${datenow}.tar.xz   # Recompiled binaries
```

**Upload Locations:**

- Decompilation results: `s3://tob-amp-ci-results/rellic/`
- Recompilation results: `s3://tob-amp-ci-results/recompile/`

**Public URLs:**

```
https://tob-amp-ci-results.nyc3.digitaloceanspaces.com/rellic/rellic-ci-{date}.tar.xz
https://tob-amp-ci-results.nyc3.digitaloceanspaces.com/recompile/recompile-ci-{date}.tar.xz
```

**Sources:** [.github/workflows/anghabench-after-build.yml:108-141](), [scripts/run-on-anghabench.sh:82-110]()

---

## Integration with Notification Systems

### Slack Notifications

The benchmarking system sends notifications to Slack at key milestones:

1. **Decompilation completion** - Success/failure summary with statistics
2. **Recompilation completion** - Validation results
3. **Upload completion** - URLs to archived results

**Implementation:**

```bash
tool_run_scripts/slack.py \
    --msg "Uploaded rellic decompilation results to ${url_base}/rellic/rellic-ci-${datenow}.tar.xz"
```

**Required Environment Variable:**

```bash
export SLACK_HOOK="https://hooks.slack.com/services/..."
```

**Sources:** [.github/workflows/anghabench-after-build.yml:125-136](), [scripts/run-on-anghabench.sh:97-109]()

---

## Dependencies and Prerequisites

### System Requirements

| Component | Purpose | Installation |
|-----------|---------|--------------|
| `s3cmd` | Upload to DigitalOcean Spaces | `apt-get install s3cmd` |
| `pixz` | Parallel XZ compression | `apt-get install pixz` |
| `cmake` | Build system (≥3.22) | Download from Kitware releases |
| `ninja-build` | Build tool | `apt-get install ninja-build` |
| `clang-{version}` | Recompilation | `apt-get install clang-{version}` |
| `libc6-dev:i386` | 32-bit libraries | `apt-get install libc6-dev:i386` |
| `g++-multilib` | Multi-architecture support | `apt-get install g++-multilib` |

### Python Requirements

The `scripts/requirements.txt` file specifies Python dependencies:

```
tqdm
requests
```

**Installation:**

```bash
python3 -m pip install -r scripts/requirements.txt
python3 -m pip install -r external/lifting-tools-ci/requirements.txt
```

**Sources:** [scripts/requirements.txt:1-4](), [.github/workflows/anghabench-after-build.yml:42-51]()

---

## Architecture-Specific Testing

The benchmarking system tests each architecture independently to isolate platform-specific issues.

### Architecture Iteration

```bash
for arch in $(ls -1 bitcode/)
do
    echo "[+] Testing architecture ${arch}"
    tool_run_scripts/rellic.py \
        --input-dir "$(pwd)/bitcode/${arch}" \
        --output-dir "$(pwd)/decompile/${arch}" \
        --run-name "rellic-live-ci-${arch}"
    
    # Check for failures
    check_test "$(pwd)/decompile/${arch}/stats.json"
done
```

**Supported Architectures:**

- `amd64` - x86-64 (64-bit Intel/AMD)
- `arm32` - ARM 32-bit
- `arm64` - AArch64 (64-bit ARM)
- `x86` - x86 (32-bit Intel/AMD)

**Sources:** [scripts/test-angha-1k.sh:97-122]()

---

## Summary

The AnghaBench benchmarking system provides comprehensive validation of Rellic's decompilation capabilities across multiple architectures and thousands of real-world test cases. The system supports both automated CI workflows and local development testing, with integrated result archival and notification systems. Key metrics tracked include decompilation success rates, recompilation correctness, and architecture-specific failure patterns.

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rellic/AST/Util.h](include/rellic/AST/Util.h)
- [lib/AST/ExprCombine.cpp](lib/AST/ExprCombine.cpp)
- [lib/AST/Util.cpp](lib/AST/Util.cpp)
- [tests/tools/decomp/bool.c](tests/tools/decomp/bool.c)

</details>



This section covers advanced implementation details and internal subsystems within Rellic that are essential for developers working on the codebase or extending its capabilities. These topics build upon the foundational architecture described in Section 3 and provide deep technical insights into three key subsystems:

- **AST Utilities (7.1)**: Low-level utilities for manipulating, comparing, and cloning Clang AST nodes
- **Z3 Integration (7.2)**: Symbolic reasoning infrastructure for condition simplification and constraint solving
- **Provenance Tracking (7.3)**: Bidirectional mapping system between LLVM IR and Clang AST nodes

These subsystems work together to enable Rellic's sophisticated decompilation capabilities, particularly in recovering high-level control flow and simplifying complex expressions.

## Core Components and Architecture

Rellic's internal architecture follows a staged approach to decompilation, with several key components working together to transform LLVM bitcode into C code.

### Decompilation Pipeline Overview

```mermaid
flowchart LR
    subgraph "Input"
        LLVM_IR["LLVM Bitcode"]
    end
    
    subgraph "Core Engine"
        DecompilationContext["DecompilationContext"]
        IRToASTVisitor["IRToASTVisitor"]
        ASTBuilder["ASTBuilder"]
        ExprGen["ExprGen"]
        StmtGen["StmtGen"]
        TypeProvider["TypeProvider"]
    end
    
    subgraph "Refinement Passes"
        ASTPasses["AST Passes"]
        ExprCombine["ExprCombine"]
        Z3CondSimplify["Z3CondSimplify"]
        LoopRefine["LoopRefine"]
        DeadStmtElim["DeadStmtElim"]
    end
    
    subgraph "Output"
        C_Code["C Code"]
    end
    
    LLVM_IR --> DecompilationContext
    DecompilationContext --> IRToASTVisitor
    IRToASTVisitor --> ExprGen
    IRToASTVisitor --> StmtGen
    DecompilationContext --> TypeProvider
    DecompilationContext --> ASTBuilder
    IRToASTVisitor --> ASTPasses
    ASTPasses --> ExprCombine
    ASTPasses --> Z3CondSimplify
    ASTPasses --> LoopRefine
    ASTPasses --> DeadStmtElim
    ASTPasses --> C_Code
```

Sources: [lib/AST/IRToASTVisitor.cpp](), [lib/AST/ASTBuilder.cpp]()

### DecompilationContext

The `DecompilationContext` class is the central hub that maintains the state of the decompilation process. It stores mappings between LLVM and Clang entities, as well as other decompilation state.

```mermaid
classDiagram
    class DecompilationContext {
        +clang::ASTUnit& ast_unit
        +clang::ASTContext& ast_ctx
        +ASTBuilder ast
        +std::unique_ptr<TypeProvider> type_provider
        +std::vector<z3::expr> z3_exprs
        +ExprToUseMap use_provenance
        +StmtToStmtMap stmt_provenance
        +TypeDeclMap type_decls
        +ValueDeclMap value_decls
        +ValueDeclMap temp_decls
        +Z3SwitchVarsMap z3_sw_vars
        +Z3SwitchVarsInvMap z3_sw_vars_inv
        +Z3BrEdgesMap z3_br_edges
        +Z3BrEdgesInvMap z3_br_edges_inv
        +size_t num_literal_structs
        +size_t num_declared_structs
        +InsertZExpr(z3::expr) unsigned
        +GetQualType(llvm::Type*) clang::QualType
    }
```

The context maintains several important mappings:

- `value_decls`: Maps LLVM values to their corresponding Clang declarations
- `type_decls`: Maps LLVM types to their corresponding Clang type declarations
- `use_provenance`: Tracks the origin of each Clang expression in terms of the LLVM value it came from
- `z3_exprs`, `z3_sw_vars`, `z3_br_edges`: Maps for Z3 integration with switch statements and branch conditions

Sources: [include/rellic/AST/Util.h:11-66](), [lib/AST/Util.cpp:399-535]()

## IR to AST Translation

The translation from LLVM IR to Clang AST is handled by the `IRToASTVisitor` class, which implements a visitor pattern to traverse the LLVM IR module and generate corresponding Clang AST nodes.

### Expression and Statement Generation

```mermaid
flowchart TD
    IRToASTVisitor["IRToASTVisitor"] --> ExprGen["ExprGen"]
    IRToASTVisitor --> StmtGen["StmtGen"]
    
    subgraph "ExprGen Methods"
        CreateConstantExpr["CreateConstantExpr"]
        CreateLiteralExpr["CreateLiteralExpr"]
        CreateOperandExpr["CreateOperandExpr"]
        VisitBinaryOperator["visitBinaryOperator"]
        VisitCmpInst["visitCmpInst"]
        VisitCallInst["visitCallInst"]
        VisitGetElementPtrInst["visitGetElementPtrInst"]
        VisitCastInst["visitCastInst"]
    end
    
    subgraph "StmtGen Methods"
        VisitStoreInst["visitStoreInst"]
        VisitReturnInst["visitReturnInst"]
        VisitAllocaInst["visitAllocaInst"]
        VisitBranchInst["visitBranchInst"]
        VisitSwitchInst["visitSwitchInst"]
    end
    
    ExprGen --> CreateConstantExpr
    ExprGen --> CreateLiteralExpr
    ExprGen --> CreateOperandExpr
    ExprGen --> VisitBinaryOperator
    ExprGen --> VisitCmpInst
    ExprGen --> VisitCallInst
    ExprGen --> VisitGetElementPtrInst
    ExprGen --> VisitCastInst
    
    StmtGen --> VisitStoreInst
    StmtGen --> VisitReturnInst
    StmtGen --> VisitAllocaInst
    StmtGen --> VisitBranchInst
    StmtGen --> VisitSwitchInst
```

The translation process uses two key components:

1. **ExprGen**: Handles expression generation for LLVM instructions and values
2. **StmtGen**: Handles statement generation for LLVM instructions that produce side effects

The process follows these general steps:

1. The `IRToASTVisitor` traverses the LLVM module, visiting global variables and functions
2. For each function, it creates corresponding function declaration and body 
3. Function bodies are populated by translating basic blocks into structured C code
4. LLVM instructions are mapped to Clang expressions and statements using appropriate visitor methods

Sources: [lib/AST/IRToASTVisitor.cpp:27-1067]()

### Example: Translating Binary Operations

Binary operations in LLVM IR are translated to corresponding Clang binary operations, with adjustments for type differences and operator semantics:

```
LLVM:  %result = add i32 %a, %b
Clang: result = a + b;
```

The `visitBinaryOperator` method handles this translation:

```cpp
clang::Expr *ExprGen::visitBinaryOperator(llvm::BinaryOperator &inst) {
  // Get operands
  auto lhs{CreateOperandExpr(inst.getOperandUse(0))};
  auto rhs{CreateOperandExpr(inst.getOperandUse(1))};
  
  // Create appropriate binary operation based on LLVM opcode
  switch (inst.getOpcode()) {
    case llvm::BinaryOperator::Add:
    case llvm::BinaryOperator::FAdd:
      return ast.CreateAdd(lhs, rhs);
    // ... other operations
  }
}
```

Sources: [lib/AST/IRToASTVisitor.cpp:672-752]()

## ASTBuilder

The `ASTBuilder` class provides a high-level API for creating Clang AST nodes. It handles precedence and parenthesization for expressions, which is essential for generating valid C code.

```mermaid
classDiagram
    class ASTBuilder {
        -clang::ASTUnit& unit
        -clang::ASTContext& ctx
        -clang::Sema& sema
        +GetLeastIntTypeForBitWidth(size, sign) QualType
        +GetLeastRealTypeForBitWidth(size) QualType
        +CreateIntLit(APSInt) IntegerLiteral*
        +CreateStrLit(string) StringLiteral*
        +CreateFPLit(APFloat) Expr*
        +CreateNull() Expr*
        +CreateVarDecl(DeclContext*, QualType, string) VarDecl*
        +CreateFunctionDecl(DeclContext*, QualType, string) FunctionDecl*
        +CreateStructDecl(DeclContext*, string) RecordDecl*
        +CreateFieldDecl(RecordDecl*, QualType, string) FieldDecl*
        +CreateDeclRef(ValueDecl*) DeclRefExpr*
        +CreateCStyleCast(QualType, Expr*) CStyleCastExpr*
        +CreateUnaryOp(UO_Kind, Expr*) UnaryOperator*
        +CreateBinaryOp(BO_Kind, Expr*, Expr*) BinaryOperator*
        +CreateConditional(Expr*, Expr*, Expr*) ConditionalOperator*
        +CreateArraySub(Expr*, Expr*) ArraySubscriptExpr*
        +CreateCall(Expr*, vector<Expr*>) CallExpr*
    }
```

The `ASTBuilder` provides methods for creating:

- Literal values (integers, floating-point, strings)
- Variable, function, and type declarations
- Expressions (unary/binary operations, casts, function calls)
- Statements (compound, if, while, return)

It also handles type conversion and inference, ensuring that the generated AST has proper types.

Sources: [include/rellic/AST/ASTBuilder.h:22-318](), [lib/AST/ASTBuilder.cpp:25-551]()

## AST Transformation Passes

After the initial AST is created, Rellic applies a series of transformation passes to improve the quality of the generated code. These passes simplify expressions, eliminate dead code, and improve control flow structure.

```mermaid
classDiagram
    class ASTPass {
        <<abstract>>
        +Run()
        #RunImpl()
    }
    
    class TransformVisitor {
        <<abstract>>
        -substitutions: map
        +RunImpl()
        +VisitStmt()
    }
    
    ASTPass <|-- TransformVisitor
    ASTPass <|-- Z3CondSimplify
    ASTPass <|-- ExprCombine
    ASTPass <|-- DeadStmtElim
    
    TransformVisitor <|-- CondBasedRefine
    TransformVisitor <|-- ReachBasedRefine
    TransformVisitor <|-- LoopRefine
    TransformVisitor <|-- NestedCondProp
    
    class ExprCombine {
        +VisitCStyleCastExpr()
        +VisitUnaryOperator()
        +VisitBinaryOperator()
        +VisitArraySubscriptExpr()
        +VisitMemberExpr()
        +VisitParenExpr()
        +RunImpl()
    }
```

### Expression Combination (ExprCombine)

The `ExprCombine` pass applies pattern-matching rules to simplify expressions. For example:

- `*&expr` → `expr`
- `(type)const` → `const` (with appropriate type)
- `!(comparison)` → negated comparison (e.g., `!(a < b)` → `a >= b`)
- `(&base)[0]` → `base`

The pass uses a rule-based approach, where each rule identifies a pattern and provides a substitution.

```cpp
class DerefAddrOfRule : public InferenceRule {
public:
  DerefAddrOfRule()
    : InferenceRule(unaryOperator(
        stmt().bind("deref"), hasOperatorName("*"),
        has(ignoringParenImpCasts(unaryOperator(hasOperatorName("&")))))) {}

  // Match function
  void run(const MatchFinder::MatchResult &result) override {
    match = result.Nodes.getNodeAs<clang::UnaryOperator>("deref");
  }

  // Substitution function
  clang::Stmt *GetOrCreateSubstitution(DecompilationContext &dec_ctx,
                                     clang::Stmt *stmt) override {
    auto deref = clang::cast<clang::UnaryOperator>(stmt);
    auto subexpr = deref->getSubExpr()->IgnoreParenImpCasts();
    auto addr_of = clang::cast<clang::UnaryOperator>(subexpr);
    return addr_of->getSubExpr();
  }
};
```

Sources: [lib/AST/ExprCombine.cpp:27-606]()

## Type System

Rellic maintains a mapping between LLVM types and Clang types through the `TypeProvider` interface and its implementations. The `GetQualType` method in `DecompilationContext` handles the conversion from LLVM types to Clang types.

```mermaid
flowchart TD
    DecompilationContext["DecompilationContext"] --> TypeProvider["TypeProvider"]
    TypeProvider --> TypeProviderCombiner["TypeProviderCombiner"]
    TypeProviderCombiner --> BuilderTypeProvider["BuilderTypeProvider"]
    TypeProviderCombiner --> DebugTypeProvider["DebugTypeProvider"]
    
    subgraph "LLVM Types"
        IntegerType["IntegerType"]
        PointerType["PointerType"]
        FunctionType["FunctionType"]
        StructType["StructType"]
        ArrayType["ArrayType"]
    end
    
    subgraph "Clang Types"
        BuiltinType["BuiltinType"]
        PointerQualType["PointerQualType"]
        FunctionProtoType["FunctionProtoType"]
        RecordType["RecordType"]
        ConstantArrayType["ConstantArrayType"]
    end
    
    IntegerType --> GetQualType["GetQualType()"] --> BuiltinType
    PointerType --> GetQualType --> PointerQualType
    FunctionType --> GetQualType --> FunctionProtoType
    StructType --> GetQualType --> RecordType
    ArrayType --> GetQualType --> ConstantArrayType
```

The type conversion handles various LLVM types:

- Integer types: Mapped to Clang integer types with appropriate width and signedness
- Pointer types: Mapped to Clang pointer types
- Function types: Mapped to Clang function prototype types
- Structure types: Generated as Clang record types with fields
- Array types: Mapped to Clang constant array types

Sources: [lib/AST/Util.cpp:414-535]()

## Z3 Integration

Rellic uses the Z3 theorem prover for symbolic reasoning and condition simplification. This is particularly important for recovering high-level control flow from the lower-level LLVM control flow.

```mermaid
flowchart TD
    subgraph "Z3 Integration"
        Z3Expr["Z3 Expression"]
        HeavySimplify["HeavySimplify()"]
        Prove["Prove()"]
        OrderById["OrderById()"]
        ConvertExpr["ConvertExpr()"]
    end
    
    subgraph "Branch Conditions"
        BranchInst["Branch Instruction"]
        SwitchInst["Switch Instruction"]
        Z3BrEdges["z3_br_edges"]
        Z3SwVars["z3_sw_vars"]
    end
    
    BranchInst --> Z3BrEdges --> Z3Expr
    SwitchInst --> Z3SwVars --> Z3Expr
    
    Z3Expr --> HeavySimplify
    Z3Expr --> Prove
    Z3Expr --> OrderById
    Z3Expr --> ConvertExpr --> ClangExpr["Clang Expression"]
```

The Z3 integration provides:

1. Conversion between Z3 expressions and Clang expressions
2. Simplification of logical conditions
3. Proving logical relations between conditions
4. Ordering of expressions to maintain consistent representation

The `ConvertExpr` method translates Z3 expressions back to Clang expressions:

```cpp
clang::Expr *IRToASTVisitor::ConvertExpr(z3::expr expr) {
  if (expr.decl().decl_kind() == Z3_OP_EQ) {
    // Handle switch case conditions
    // ...
  }
  
  // Handle branch edge conditions
  if (dec_ctx.z3_br_edges_inv.find(hash) != dec_ctx.z3_br_edges_inv.end()) {
    // ...
  }

  switch (expr.decl().decl_kind()) {
    case Z3_OP_TRUE:
      return ast.CreateTrue();
    case Z3_OP_FALSE:
      return ast.CreateFalse();
    case Z3_OP_AND: {
      // Build binary AND expressions
      // ...
    }
    case Z3_OP_OR: {
      // Build binary OR expressions
      // ...
    }
    // ... other operations
  }
}
```

Sources: [lib/AST/IRToASTVisitor.cpp:64-154](), [lib/AST/Util.cpp:339-397]()

## Provenance Tracking

Rellic maintains "provenance" information to track the origin of each AST node in terms of the LLVM instruction or value that produced it. This is essential for various transformations and for debugging the decompilation process.

```mermaid
flowchart TD
    LLVMValue["LLVM Value"] --> CreateOperandExpr["CreateOperandExpr()"]
    LLVMInst["LLVM Instruction"] --> Visit["visit()"]
    
    CreateOperandExpr --> ClangExpr["Clang Expression"]
    Visit --> ClangExpr
    
    ClangExpr --> UseProvenance["use_provenance map"]
    UseProvenance --> LLVMValue
    UseProvenance --> LLVMInst
    
    subgraph "Transformation Passes"
        ExprCombine["ExprCombine"]
        Z3CondSimplify["Z3CondSimplify"]
    end
    
    ExprCombine --> CopyProvenance["CopyProvenance()"]
    Z3CondSimplify --> CopyProvenance
    
    CopyProvenance --> UseProvenance
```

The `use_provenance` map in `DecompilationContext` stores this mapping, and the `CopyProvenance` function ensures that provenance information is maintained during transformations.

Sources: [include/rellic/AST/Util.h:45-49](), [lib/AST/IRToASTVisitor.cpp:397](), [lib/AST/ExprCombine.cpp:49]()

## Conclusion

Rellic's internal architecture follows a staged pipeline approach to decompile LLVM bitcode to C code. The key components are:

1. **IRToASTVisitor**: Translates LLVM IR to Clang AST
2. **ASTBuilder**: Provides utilities for creating Clang AST nodes
3. **AST Transformation Passes**: Refine and simplify the generated AST
4. **Type System**: Maps between LLVM and Clang types
5. **Z3 Integration**: Provides symbolic reasoning for control flow recovery

Understanding these components is essential for contributing to or extending Rellic's capabilities.

---

# Page: AST Utilities

# AST Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rellic/AST/ASTBuilder.h](include/rellic/AST/ASTBuilder.h)
- [include/rellic/AST/Util.h](include/rellic/AST/Util.h)
- [lib/AST/ASTBuilder.cpp](lib/AST/ASTBuilder.cpp)
- [lib/AST/ExprCombine.cpp](lib/AST/ExprCombine.cpp)
- [lib/AST/IRToASTVisitor.cpp](lib/AST/IRToASTVisitor.cpp)
- [lib/AST/Util.cpp](lib/AST/Util.cpp)

</details>



This document covers the utility functions and classes in Rellic for working with Clang's Abstract Syntax Trees (ASTs). These utilities provide essential functionality for AST manipulation, comparison, cloning, conversion, and integration with the Z3 theorem prover during the decompilation process.

## Overview

The AST Utilities are a collection of functions and classes that support AST operations throughout the Rellic decompiler. They are primarily implemented in the `lib/AST/Util.cpp` file and declared in `include/rellic/AST/Util.h`. These utilities serve as building blocks for the core decompilation process and AST refinement passes.

The following diagram illustrates how AST Utilities fit into the overall Rellic system:

```mermaid
graph TD
    LLVM_IR["LLVM IR Bitcode"] --> BCUtils["BC Utilities"]
    BCUtils --> IRToAST["IR to AST Translation"]
    IRToAST --> Initial_AST["Initial Clang AST"]
    Initial_AST --> AST_Passes["AST Refinement Passes"]
    AST_Passes --> Refined_AST["Refined Clang AST"]
    Refined_AST --> C_Code["C Code Output"]
    
    AST_Utils["AST Utilities"] -.->|"supports"| IRToAST
    AST_Utils -.->|"supports"| AST_Passes
    
    subgraph "AST Utilities Components"
        NodeComparison["Node Comparison \n GetHash(), IsEquivalent()"]
        NodeCloning["AST Cloning \n Clone(), ExprCloner"]
        StringConversion["String Conversion \n ClangThingToString()"]
        Z3Integration["Z3 Integration \n Prove(), HeavySimplify()"]
        DecompCtx["DecompilationContext \n GetQualType()"]
    end
```

Sources: [lib/AST/Util.cpp](), [include/rellic/AST/Util.h]()

## Core AST Utility Functions

### AST Node Identification and Comparison

The AST Utilities provide several functions for node identification and semantic comparison:

- `GetHash`: Creates a unique hash for an AST node, used for identification and caching
- `IsEquivalent`: Determines if two expressions have the same semantic meaning
- `Replace`: Recursively replaces one expression with another throughout an AST

```cpp
unsigned GetHash(clang::ASTContext &ctx, clang::Stmt *stmt);
bool IsEquivalent(clang::Expr *a, clang::Expr *b);
template <typename TFrom, typename TIn>
bool Replace(TFrom *from, clang::Expr *to, TIn **in);
```

The implementation of `IsEquivalent` uses the `EqualityVisitor` class, which implements visitor pattern to compare different expression types.

Sources: [lib/AST/Util.cpp:28-199](), [include/rellic/AST/Util.h:15-32]()

### EqualityVisitor

The `EqualityVisitor` class provides a visitor-based approach to compare expressions of different types:

```mermaid
classDiagram
    class EqualityVisitor {
        <<StmtVisitor>>
        +Visit(Expr*, Expr*) bool
        +VisitIntegerLiteral(IntegerLiteral*, Expr*) bool
        +VisitCharacterLiteral(CharacterLiteral*, Expr*) bool
        +VisitStringLiteral(StringLiteral*, Expr*) bool
        +VisitFloatingLiteral(FloatingLiteral*, Expr*) bool
        +VisitCastExpr(CastExpr*, Expr*) bool
        +VisitUnaryOperator(UnaryOperator*, Expr*) bool
        +VisitBinaryOperator(BinaryOperator*, Expr*) bool
        +VisitCallExpr(CallExpr*, Expr*) bool
        +VisitDeclRefExpr(DeclRefExpr*, Expr*) bool
    }
    
    IsEquivalent --> EqualityVisitor : uses
```

Sources: [lib/AST/Util.cpp:34-194]()

### AST Cloning

The `Clone` function creates deep copies of AST expressions while preserving provenance information:

```cpp
clang::Expr *Clone(clang::ASTUnit &unit, clang::Expr *expr, 
                  DecompilationContext::ExprToUseMap &provenance);
```

This function uses `ExprCloner`, a visitor-based class that handles different expression types:

```mermaid
classDiagram
    class ExprCloner {
        <<StmtVisitor>>
        -ASTBuilder ast
        -clang::ASTContext &ctx
        -DecompilationContext::ExprToUseMap &provenance
        +Visit(clang::Stmt*) clang::Expr*
        +VisitIntegerLiteral(IntegerLiteral*) Expr*
        +VisitCharacterLiteral(CharacterLiteral*) Expr*
        +VisitStringLiteral(StringLiteral*) Expr*
        +VisitCastExpr(CastExpr*) Expr*
        +VisitUnaryOperator(UnaryOperator*) Expr*
        +VisitBinaryOperator(BinaryOperator*) Expr*
        +VisitCallExpr(CallExpr*) Expr*
        +VisitDeclRefExpr(DeclRefExpr*) Expr*
    }
    
    Clone --> ExprCloner : instantiates
    ExprCloner --> ASTBuilder : uses to create nodes
    ExprCloner ..> CopyProvenance : uses
```

Sources: [lib/AST/Util.cpp:201-323](), [include/rellic/AST/Util.h:51-52]()

### String Conversion

The `ClangThingToString` functions convert AST nodes and types to their string representations:

```cpp
std::string ClangThingToString(const clang::Stmt *stmt);
std::string ClangThingToString(clang::QualType ty);
```

These are primarily used for debugging and producing the final C code output.

Sources: [lib/AST/Util.cpp:325-337](), [include/rellic/AST/Util.h:54-55]()

## Z3 Integration Utilities

Rellic uses the Z3 theorem prover to reason about and simplify logical expressions. The AST Utilities provide several functions for working with Z3:

- `ApplyTactic`: Applies a Z3 tactic to an expression
- `Prove`: Determines if an expression is provably true
- `HeavySimplify`: Applies multiple simplification strategies to an expression
- `Clone`: Creates a deep copy of a Z3 expression vector
- `OrderById`: Orders sub-expressions by ID to maintain consistent expression structure

```mermaid
graph TD
    Z3Expr["Z3 Expression"] --> ApplyTactic["ApplyTactic()"]
    Z3Expr --> Prove["Prove()"]
    Z3Expr --> HeavySimplify["HeavySimplify()"]
    
    HeavySimplify --> ApplyTactic
    HeavySimplify --> Prove
    
    Z3ExprVec["Z3 Expression Vector"] --> Clone["Clone()"]
    Z3Expr --> OrderById["OrderById()"]
    
    subgraph "Z3 Utilities"
        ApplyTactic
        Prove
        HeavySimplify
        Clone
        OrderById
    end
```

These Z3 utilities are used extensively in passes like `Z3CondSimplify`, `CondBasedRefine`, and `ReachBasedRefine` to improve the quality of conditional expressions in the decompiled code.

Sources: [lib/AST/Util.cpp:339-397](), [include/rellic/AST/Util.h:57-66]()

## DecompilationContext

The `DecompilationContext` class serves as a central repository for information and utilities needed during the decompilation process:

```mermaid
classDiagram
    class DecompilationContext {
        +clang::ASTUnit &ast_unit
        +clang::ASTContext &ast_ctx
        +ASTBuilder ast
        +clang::Expr *marker_expr
        +std::unique_ptr<TypeProvider> type_provider
        +std::unordered_map<Stmt*, Use*> stmt_provenance
        +std::unordered_map<Expr*, Use*> use_provenance
        +std::vector<z3::expr> z3_exprs
        +std::map<Type*, Decl*> type_decls
        +DecompilationContext(clang::ASTUnit &ast_unit)
        +unsigned InsertZExpr(const z3::expr &e)
        +clang::QualType GetQualType(llvm::Type *type)
    }
    
    class ASTBuilder {
        +CreateIntLit(APSInt)
        +CreateBinaryOp(Opcode, Expr*, Expr*)
        +CreateDeclRef(NamedDecl*)
    }
    
    class TypeProvider {
        <<abstract>>
    }
    
    DecompilationContext --> ASTBuilder : contains
    DecompilationContext --> TypeProvider : owns
```

Key responsibilities of `DecompilationContext` include:

1. **Type Conversion**: Converting LLVM types to Clang types with `GetQualType`
2. **Provenance Tracking**: Maintaining relationships between AST nodes and original LLVM IR
3. **Z3 Expression Management**: Storing and retrieving Z3 expressions
4. **AST Building**: Providing access to the `ASTBuilder` utility for creating AST nodes

The `GetQualType` method handles the complex task of converting various LLVM types (void, integer, float, pointer, array, struct, function, etc.) to their Clang equivalents.

Sources: [lib/AST/Util.cpp:399-535]()

## Usage in AST Refinement Passes

The AST Utilities are extensively used in AST refinement passes to improve the quality of decompiled code. For example, the `ExprCombine` pass uses these utilities to identify and simplify expressions:

```cpp
// Example from ExprCombine
bool ExprCombine::VisitCStyleCastExpr(clang::CStyleCastExpr *cast) {
  // ...
  auto sub = dec_ctx.ast.CreateIntLit(result.Val.getInt());
  if (GetHash(dec_ctx.ast_ctx, cast) != GetHash(dec_ctx.ast_ctx, sub)) {
    substitutions[cast] = sub;
  }
  // ...
}
```

The AST utility functions like `GetHash`, `IsEquivalent`, and `Clone` enable passes to identify patterns, check conditions, and create transformed AST nodes, thereby improving the readability of the decompiled code.

Sources: [lib/AST/ExprCombine.cpp:470-606]()

## Summary

The AST Utilities provide essential functionality for working with Clang ASTs in the Rellic decompiler. They support the comparison, identification, and manipulation of AST nodes, provide integration with the Z3 theorem prover, and manage type conversions between LLVM IR and Clang. These utilities form the foundation upon which the more complex AST transformations are built, enabling Rellic to produce higher-quality decompiled C code.

Understanding these utilities is crucial for developers working on extending Rellic's capabilities or improving its decompilation quality, as they are used throughout the system to support the core decompilation process.

---

# Page: Z3 Integration

# Z3 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rellic/AST/Util.h](include/rellic/AST/Util.h)
- [lib/AST/ExprCombine.cpp](lib/AST/ExprCombine.cpp)
- [lib/AST/Util.cpp](lib/AST/Util.cpp)
- [tests/tools/decomp/bool.c](tests/tools/decomp/bool.c)

</details>



This page documents how Rellic integrates the Z3 theorem prover for symbolic reasoning and condition simplification. Z3 (version ≥4.8 required) provides constraint solving capabilities used both during initial AST generation and in refinement passes.

For information about the overall AST transformation process, see page 3.3.

## Purpose and Usage

Z3 is used at two key stages in Rellic's decompilation pipeline:

1. **Control Flow Analysis** (during `GenerateAST`): Models edge conditions, reaching conditions, and branch variables symbolically to enable accurate control flow structuring
2. **AST Refinement** (via `Z3CondSimplify` pass): Simplifies logical expressions to more readable forms

The Z3 integration enables both structural correctness (accurate control flow recovery) and readability improvements (simplified boolean expressions).

## Z3 Expression Management in DecompilationContext

The `DecompilationContext` class manages Z3 expressions throughout the decompilation process. Z3 expressions are stored in the `z3_exprs` vector and accessed by index.

### Z3 Expression Storage

```mermaid
graph TB
    subgraph DecompilationContext
        z3_exprs["z3_exprs vector"]
        InsertZExpr["InsertZExpr(expr)"]
    end
    
    subgraph "AST Generation"
        EdgeCond["Edge Conditions"]
        ReachCond["Reaching Conditions"]
        BranchVar["Branch Variables"]
    end
    
    subgraph "AST Refinement"
        Z3CondSimplify["Z3CondSimplify"]
    end
    
    EdgeCond --> InsertZExpr
    ReachCond --> InsertZExpr
    BranchVar --> InsertZExpr
    InsertZExpr --> z3_exprs
    z3_exprs --> Z3CondSimplify
```

**Key Methods:**

| Method | Description |
|--------|-------------|
| `InsertZExpr(const z3::expr &e)` | Adds a Z3 expression to the context, returns index |

Sources: [lib/AST/Util.cpp:406-410]()

## Z3 Utility Functions

Rellic provides several utility functions in `lib/AST/Util.cpp` that wrap Z3's functionality for common operations:

### Core Z3 Functions

#### ApplyTactic

```mermaid
graph LR
    expr["z3::expr"] --> goal["z3::goal"]
    goal --> tactic["z3::tactic"]
    tactic --> app["apply_result"]
    app --> check["CHECK size == 1"]
    check --> result["z3::goal"]
```

The `ApplyTactic` function applies a Z3 tactic to an expression:
1. Creates a Z3 goal containing the simplified expression
2. Applies the tactic to the goal
3. Verifies exactly one resulting goal (multiple goals indicate complexity)
4. Returns the resulting goal

Sources: [lib/AST/Util.cpp:339-345](), [include/rellic/AST/Util.h:57]()

#### Prove

The `Prove` function determines if a Z3 expression is always true by checking if its negation is unsatisfiable:

```c++
bool Prove(z3::expr expr)
```

Implementation: Applies the `"sat"` tactic to `!expr.simplify()` and checks if the result is decided unsatisfiable.

Sources: [lib/AST/Util.cpp:347-350](), [include/rellic/AST/Util.h:59]()

#### HeavySimplify

The `HeavySimplify` function performs aggressive simplification using multiple Z3 tactics:

```mermaid
graph TD
    expr["Input z3::expr"] --> prove["Prove(expr)"]
    prove --> |"true"| return_true["return ctx.bool_val(true)"]
    prove --> |"false"| tactics["Apply tactics chain"]
    tactics --> aig["aig tactic"]
    aig --> simplify["simplify tactic"]
    simplify --> ctx_solver["ctx-solver-simplify"]
    ctx_solver --> result["Simplified expression"]
```

**Tactics Applied:**
1. `simplify` - Basic algebraic simplifications
2. `aig` - And-Inverter Graph representation
3. `ctx-solver-simplify` - Context-based solver simplification

If `Prove(expr)` succeeds, immediately returns `true`. Otherwise, applies the tactics chain.

Sources: [lib/AST/Util.cpp:352-362](), [include/rellic/AST/Util.h:61]()

#### OrderById

The `OrderById` function normalizes expression structure by sorting subexpressions by their Z3 IDs. This ensures consistent ordering across simplifications:

```mermaid
graph TD
    expr["z3::expr"] --> check_type{"is_and() or is_or()?"}
    check_type --> |"Yes"| sort["Sort args by ID"]
    sort --> recurse["Recursively order each arg"]
    recurse --> rebuild["Rebuild and/or expression"]
    check_type --> |"No"| check_not{"is_not()?"}
    check_not --> |"Yes"| recurse_not["OrderById on arg"]
    check_not --> |"No"| return_expr["Return expr unchanged"]
    rebuild --> return_result["Return ordered expression"]
    recurse_not --> return_negated["Return negated ordered expr"]
```

Recursively processes:
- AND/OR expressions: sorts arguments by ID, recursively orders each
- NOT expressions: recursively orders the negated expression
- Other expressions: returns unchanged

Sources: [lib/AST/Util.cpp:373-397](), [include/rellic/AST/Util.h:66]()

#### Clone (z3::expr_vector)

Utility function to clone a Z3 expression vector:

```c++
z3::expr_vector Clone(z3::expr_vector &vec)
```

Creates a new vector in the same context and copies all expressions.

Sources: [lib/AST/Util.cpp:364-371](), [include/rellic/AST/Util.h:62]()

## Z3CondSimplify Pass

The `Z3CondSimplify` pass simplifies conditions by applying Z3's simplification to all stored Z3 expressions in the decompilation context.

### Pass Execution Flow

```mermaid
graph TD
    Start["Z3CondSimplify::RunImpl()"] --> Log["LOG: Simplifying conditions"]
    Log --> Loop["For each expr in z3_exprs"]
    Loop --> |"i < z3_exprs.size()"| Get["expr = z3_exprs[i]"]
    Get --> Simplify["expr.simplify()"]
    Simplify --> Order["OrderById(simplified)"]
    Order --> Set["z3_exprs.set(i, ordered)"]
    Set --> CheckStop{"stopped()?"}
    CheckStop --> |"No"| Loop
    CheckStop --> |"Yes"| End["End"]
    Loop --> |"i >= size"| End
```

**Steps:**
1. Logs the simplification operation
2. Iterates through each expression in `dec_ctx.z3_exprs`
3. Applies Z3's built-in `simplify()` method
4. Applies `OrderById` to normalize subexpression ordering
5. Updates the expression in the context
6. Continues until all expressions processed or pass is stopped

Sources: [include/rellic/AST/Z3CondSimplify.h:17-28]()

### Integration with Refinement Loop

The `Z3CondSimplify` pass is typically applied within the conditional refinement loop:

```mermaid
graph LR
    CondBasedRefine["CondBasedRefine"] --> Z3CondSimplify["Z3CondSimplify"]
    Z3CondSimplify --> NestedCondProp["NestedCondProp"]
    NestedCondProp --> CheckFixpoint{"Fixpoint reached?"}
    CheckFixpoint --> |"No"| CondBasedRefine
    CheckFixpoint --> |"Yes"| Next["Loop Refinement"]
```

The pass runs iteratively with other conditional refinement passes until a fixpoint is reached.

Sources: Architecture diagram "Diagram 3: Core Decompilation Pipeline Data Flow"

## Z3 Tactic Strategies

Rellic employs different Z3 tactics depending on the simplification goal:

### Tactic Comparison

| Tactic | Purpose | Used In |
|--------|---------|---------|
| `simplify` | Basic algebraic/logical simplification | `HeavySimplify` |
| `aig` | And-Inverter Graph reduction | `HeavySimplify` |
| `ctx-solver-simplify` | Context-aware simplification | `HeavySimplify` |
| `sat` | Satisfiability checking | `Prove` |

### HeavySimplify Tactic Chain

The `HeavySimplify` function combines three tactics in sequence:

```mermaid
graph LR
    Input["z3::expr"] --> T1["simplify"]
    T1 --> T2["aig"]
    T2 --> T3["ctx-solver-simplify"]
    T3 --> Output["Simplified z3::expr"]
```

This chain provides progressive refinement:
1. **simplify**: Performs standard algebraic and propositional simplifications
2. **aig**: Converts to And-Inverter Graph form, which can reveal additional simplifications
3. **ctx-solver-simplify**: Uses contextual information and solver reasoning for deeper simplifications

The combination enables more aggressive simplification than any single tactic alone.

Sources: [lib/AST/Util.cpp:352-362]()

## Example: Boolean Expression Simplification

Test case demonstrating Z3 simplification potential:

```c
if ((a == b) == 0) {
  return 0;
} else {
  return 1;
}
```

The nested equality `(a == b) == 0` is a pattern that emerges from LLVM IR's boolean representations. Z3 can simplify this to `a != b` through logical equivalence reasoning.

Sources: [tests/tools/decomp/bool.c:1-9]()

## Summary

Z3 integration is a critical component of Rellic's approach to producing high-quality decompiled code. The `Z3CondSimplify` pass leverages Z3's powerful symbolic reasoning capabilities to simplify logical expressions, making the resulting code more readable and maintainable.

The integration works through a collection of Z3 expressions maintained in the decompilation context, which are simplified using Z3's algorithms and then used to update the AST. This process helps bridge the gap between the often complex conditions that result from compiler optimizations and the more straightforward code that a human would write.

For more information about how these simplified expressions are used in the broader context of AST refinement, see [AST Refinement Passes](#2.2).

---

# Page: Provenance Tracking

# Provenance Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rellic/AST/ASTBuilder.h](include/rellic/AST/ASTBuilder.h)
- [include/rellic/BC/Util.h](include/rellic/BC/Util.h)
- [lib/AST/ASTBuilder.cpp](lib/AST/ASTBuilder.cpp)
- [lib/AST/IRToASTVisitor.cpp](lib/AST/IRToASTVisitor.cpp)
- [lib/AST/StructGenerator.cpp](lib/AST/StructGenerator.cpp)
- [lib/BC/Util.cpp](lib/BC/Util.cpp)
- [lib/Decompiler.cpp](lib/Decompiler.cpp)

</details>



**Purpose**: This page documents Rellic's provenance tracking system, which maintains bidirectional mappings between LLVM IR constructs and the generated Clang AST nodes. These mappings enable cross-referencing, debugging, and traceability from decompiled C code back to the original LLVM bitcode.

For information about the overall decompilation pipeline, see [Decompilation Pipeline](#3.1). For details on how the web interface uses provenance for cross-referencing, see [rellic-xref](#4.2).

## Overview

Provenance tracking is a core feature of Rellic that records the relationships between input LLVM IR elements and output Clang AST nodes. During the IR-to-AST translation process ([lib/AST/IRToASTVisitor.cpp:1-1447]()), provenance information is systematically recorded in the `DecompilationContext`. This information is later used by tools like `rellic-xref` to provide interactive cross-referencing between IR and decompiled C code.

The provenance system operates at multiple levels:
- **Value-to-Declaration**: Maps LLVM values (functions, globals, arguments) to their corresponding Clang declarations
- **Instruction-to-Statement**: Maps LLVM instructions to Clang statements
- **Use-to-Expression**: Maps LLVM operand uses to Clang expressions
- **Type-to-TypeDecl**: Maps LLVM types to Clang type declarations (structs, unions, typedefs)

Sources: [lib/Decompiler.cpp:160-166](), [lib/AST/IRToASTVisitor.cpp:336-398]()

## Provenance Map Types

### Provenance Data Structures

```mermaid
graph TB
    subgraph "DecompilationContext Provenance Maps"
        VALUE_DECLS["value_decls<br/>std::unordered_map<<br/>llvm::Value*,<br/>clang::ValueDecl*>"]
        STMT_PROV["stmt_provenance<br/>std::unordered_map<<br/>llvm::Instruction*,<br/>clang::Stmt*>"]
        USE_PROV["use_provenance<br/>std::unordered_map<<br/>clang::Expr*,<br/>llvm::Use*>"]
        TYPE_DECLS["type_decls<br/>std::unordered_map<<br/>llvm::Type*,<br/>clang::Decl*>"]
    end
    
    subgraph "DecompilationResult Bidirectional Maps"
        VALUE_TO_DECL["value_to_decl_map<br/>(llvm::Value → clang::ValueDecl)"]
        DECL_PROV["decl_provenance_map<br/>(clang::ValueDecl → llvm::Value)"]
        
        STMT_PROV_MAP["stmt_provenance_map<br/>(llvm::Instruction → clang::Stmt)"]
        VALUE_TO_STMT["value_to_stmt_map<br/>(clang::Stmt → llvm::Instruction)"]
        
        EXPR_USE["expr_use_map<br/>(clang::Expr → llvm::Use)"]
        USE_EXPR["use_expr_map<br/>(llvm::Use → clang::Expr)"]
        
        TYPE_TO_DECL["type_to_decl_map<br/>(llvm::Type → clang::Decl)"]
        TYPE_PROV["type_provenance_map<br/>(clang::Decl → llvm::Type)"]
    end
    
    VALUE_DECLS -->|CopyMap| VALUE_TO_DECL
    VALUE_DECLS -->|CopyMap| DECL_PROV
    
    STMT_PROV -->|CopyMap| STMT_PROV_MAP
    STMT_PROV -->|CopyMap| VALUE_TO_STMT
    
    USE_PROV -->|CopyMap| EXPR_USE
    USE_PROV -->|CopyMap| USE_EXPR
    
    TYPE_DECLS -->|CopyMap| TYPE_TO_DECL
    TYPE_DECLS -->|CopyMap| TYPE_PROV
```

**Provenance Map Conversion Flow**

The provenance maps are built during decompilation in `DecompilationContext` and then converted to bidirectional maps in `DecompilationResult` using the `CopyMap` template function.

Sources: [lib/Decompiler.cpp:50-60](), [lib/Decompiler.cpp:160-166]()

### Map Details

| Map Name | Key Type | Value Type | Purpose |
|----------|----------|------------|---------|
| `value_decls` | `llvm::Value*` | `clang::ValueDecl*` | Maps LLVM values (globals, functions, instructions) to their C declarations |
| `stmt_provenance` | `llvm::Instruction*` | `clang::Stmt*` | Maps LLVM instructions to generated C statements |
| `use_provenance` | `clang::Expr*` | `llvm::Use*` | Maps C expressions to the LLVM operand uses they represent |
| `type_decls` | `llvm::Type*` | `clang::Decl*` | Maps LLVM types to C type declarations (structs, unions, typedefs) |

Sources: [lib/Decompiler.cpp:160-166]()

## Provenance Recording During Translation

### Expression Generation Flow

```mermaid
graph TD
    LLVM_USE["llvm::Use<br/>(operand)"]
    
    CREATE_OPND["ExprGen::CreateOperandExpr<br/>[IRToASTVisitor.cpp:331-399]"]
    
    CONSTANT_CHECK{Is Constant?}
    ALLOCA_CHECK{Is AllocaInst?}
    ARG_CHECK{Is Argument?}
    INST_CHECK{Is Instruction?}
    
    CREATE_CONST["CreateConstantExpr<br/>[IRToASTVisitor.cpp:222-244]"]
    CREATE_REF["CreateRef lambda<br/>[IRToASTVisitor.cpp:333-338]"]
    CREATE_ADDR["ast.CreateAddrOf(CreateRef())<br/>[IRToASTVisitor.cpp:347]"]
    VISIT_INST["visit(inst)<br/>[IRToASTVisitor.cpp:379]"]
    
    CLANG_EXPR["clang::Expr*<br/>(result)"]
    
    RECORD_PROV["dec_ctx.use_provenance[res] = &val<br/>[IRToASTVisitor.cpp:397]"]
    
    LLVM_USE --> CREATE_OPND
    CREATE_OPND --> CONSTANT_CHECK
    
    CONSTANT_CHECK -->|Yes| CREATE_CONST
    CONSTANT_CHECK -->|No| ALLOCA_CHECK
    
    ALLOCA_CHECK -->|Yes| CREATE_ADDR
    ALLOCA_CHECK -->|No| ARG_CHECK
    
    ARG_CHECK -->|Yes| CREATE_REF
    ARG_CHECK -->|No| INST_CHECK
    
    INST_CHECK -->|Yes| VISIT_INST
    
    CREATE_CONST --> CLANG_EXPR
    CREATE_ADDR --> CLANG_EXPR
    CREATE_REF --> CLANG_EXPR
    VISIT_INST --> CLANG_EXPR
    
    CLANG_EXPR --> RECORD_PROV
    
    RECORD_PROV --> RETURN["Return clang::Expr*"]
```

**Expression Provenance Recording**

When `ExprGen::CreateOperandExpr` creates a Clang expression from an LLVM operand, it records the mapping in `dec_ctx.use_provenance` before returning the expression.

Sources: [lib/AST/IRToASTVisitor.cpp:331-399]()

### Key Provenance Recording Points

#### 1. Declaration References

When creating a reference to a declaration (variable, function, etc.), provenance is recorded at [lib/AST/IRToASTVisitor.cpp:336]():

```cpp
auto CreateRef{[this, &val] {
  auto decl{dec_ctx.value_decls[val]};
  auto ref{ast.CreateDeclRef(decl)};
  dec_ctx.use_provenance[ref] = &val;  // Record provenance
  return ref;
}};
```

The `value_decls` map is queried to find the declaration, and the resulting `DeclRefExpr` is mapped to the LLVM `Use`.

Sources: [lib/AST/IRToASTVisitor.cpp:333-338]()

#### 2. Constant Expressions

For constant expressions, provenance is explicitly erased at [lib/AST/IRToASTVisitor.cpp:234]() because constants are evaluated at compile-time and don't correspond to runtime values:

```cpp
if (auto cexpr = llvm::dyn_cast<llvm::ConstantExpr>(constant)) {
  auto inst{cexpr->getAsInstruction()};
  auto expr{visit(inst)};
  dec_ctx.use_provenance.erase(expr);  // Remove provenance for constants
  inst->deleteValue();
  return expr;
}
```

Sources: [lib/AST/IRToASTVisitor.cpp:231-236]()

#### 3. Function Call Arguments

For function calls with `byval` attributes, special handling preserves provenance through temporary pointer variables at [lib/AST/IRToASTVisitor.cpp:486]():

```cpp
if (inst.getParamAttr(i, llvm::Attribute::ByVal).isValid()) {
  auto ptr_type{ast_ctx.getPointerType(
      dec_ctx.GetQualType(inst.getParamByValType(i)))};
  opnd = ast.CreateDeref(ast.CreateCStyleCast(ptr_type, opnd));
  dec_ctx.use_provenance[opnd] = &arg;  // Preserve provenance through cast/deref
}
```

Sources: [lib/AST/IRToASTVisitor.cpp:482-487]()

#### 4. Final Recording

At the end of `CreateOperandExpr`, provenance is always recorded at [lib/AST/IRToASTVisitor.cpp:397]():

```cpp
dec_ctx.use_provenance[res] = &val;
return res;
```

This ensures every expression has a mapping back to its source LLVM operand.

Sources: [lib/AST/IRToASTVisitor.cpp:397-398]()

## Provenance Preservation During Transformations

### CopyProvenance Utility

When AST transformations create new expressions from existing ones, provenance must be preserved. The `CopyProvenance` utility function (referenced but not shown in provided files) is used at several key points:

**Negation Operations** at [lib/AST/IRToASTVisitor.cpp:139]():
```cpp
auto sub{ConvertExpr(expr.arg(0))};
auto neg{ast.CreateLNot(sub)};
CopyProvenance(sub, neg, dec_ctx.use_provenance);  // Copy from sub to neg
```

**Type Casts** at [lib/AST/IRToASTVisitor.cpp:767]():
```cpp
auto cast{ast.CreateCStyleCast(rt, op)};
CopyProvenance(op, cast, dec_ctx.use_provenance);  // Copy through cast
```

**Dereference Operations** at [lib/AST/IRToASTVisitor.cpp:1014]():
```cpp
auto deref{ast.CreateDeref(lhs)};
CopyProvenance(lhs, deref, dec_ctx.use_provenance);  // Copy through deref
```

These ensure that even after AST refinement passes modify the tree, the connection to the original IR is maintained.

Sources: [lib/AST/IRToASTVisitor.cpp:139](), [lib/AST/IRToASTVisitor.cpp:767](), [lib/AST/IRToASTVisitor.cpp:1014]()

## Provenance Export

### DecompilationResult Structure

```mermaid
graph LR
    subgraph "Decompiler::Decompile Function"
        DEC_CTX["DecompilationContext<br/>Working State"]
        RESULT["DecompilationResult<br/>Final Output"]
    end
    
    subgraph "Context Maps (Mutable)"
        CTX_VALUE["value_decls"]
        CTX_STMT["stmt_provenance"]
        CTX_USE["use_provenance"]
        CTX_TYPE["type_decls"]
    end
    
    subgraph "Result Maps (Const Bidirectional)"
        RES_V2D["value_to_decl_map"]
        RES_D2V["decl_provenance_map"]
        RES_S2S["stmt_provenance_map"]
        RES_V2S["value_to_stmt_map"]
        RES_E2U["expr_use_map"]
        RES_U2E["use_expr_map"]
        RES_T2D["type_to_decl_map"]
        RES_T2T["type_provenance_map"]
    end
    
    DEC_CTX --> CTX_VALUE
    DEC_CTX --> CTX_STMT
    DEC_CTX --> CTX_USE
    DEC_CTX --> CTX_TYPE
    
    CTX_VALUE -->|CopyMap| RES_V2D
    CTX_VALUE -->|CopyMap| RES_D2V
    CTX_STMT -->|CopyMap| RES_S2S
    CTX_STMT -->|CopyMap| RES_V2S
    CTX_USE -->|CopyMap| RES_E2U
    CTX_USE -->|CopyMap| RES_U2E
    CTX_TYPE -->|CopyMap| RES_T2D
    CTX_TYPE -->|CopyMap| RES_T2T
    
    RES_V2D --> RESULT
    RES_D2V --> RESULT
    RES_S2S --> RESULT
    RES_V2S --> RESULT
    RES_E2U --> RESULT
    RES_U2E --> RESULT
    RES_T2D --> RESULT
    RES_T2T --> RESULT
```

**Provenance Map Export Process**

At the end of decompilation at [lib/Decompiler.cpp:160-166](), the provenance maps are copied from the mutable `DecompilationContext` to immutable bidirectional maps in `DecompilationResult`:

```cpp
CopyMap(dec_ctx.stmt_provenance, result.stmt_provenance_map,
        result.value_to_stmt_map);
CopyMap(dec_ctx.value_decls, result.value_to_decl_map,
        result.decl_provenance_map);
CopyMap(dec_ctx.type_decls, result.type_to_decl_map,
        result.type_provenance_map);
CopyMap(dec_ctx.use_provenance, result.expr_use_map, result.use_expr_map);
```

The `CopyMap` template function at [lib/Decompiler.cpp:50-60]() creates both forward and inverse mappings:

```cpp
template <typename TKey, typename TValue>
static void CopyMap(const std::unordered_map<TKey*, TValue*>& from,
                    std::unordered_map<const TKey*, const TValue*>& to,
                    std::unordered_map<const TValue*, const TKey*>& inverse) {
  for (auto [key, value] : from) {
    if (value) {
      to[key] = value;        // Forward map
      inverse[value] = key;   // Inverse map
    }
  }
}
```

Sources: [lib/Decompiler.cpp:50-60](), [lib/Decompiler.cpp:160-166]()

## Provenance Use Cases

### Interactive Cross-Referencing (rellic-xref)

The primary consumer of provenance information is the `rellic-xref` web interface, which uses the bidirectional maps to:

1. **Highlight corresponding IR when hovering over C code**: Using `expr_use_map` to find the LLVM `Use` corresponding to a Clang expression
2. **Highlight corresponding C code when hovering over IR**: Using `use_expr_map` to find Clang expressions from LLVM uses
3. **Navigate between function declarations**: Using `value_to_decl_map` and `decl_provenance_map`
4. **Show type definitions**: Using `type_to_decl_map` to locate struct/union definitions

For more details, see [rellic-xref](#4.2).

### Debugging and Validation

Provenance information is valuable for:

- **Verifying correctness**: Checking that every IR construct has a corresponding AST node
- **Debugging transformations**: Tracing how an IR instruction becomes a C statement through multiple refinement passes
- **Analyzing coverage**: Identifying which IR instructions were not translated
- **Test validation**: Ensuring roundtrip tests maintain semantic equivalence by comparing provenance

### Differential Analysis

When comparing decompilation results across different configurations or versions (as in the differential testing workflow), provenance maps enable:

- **Change attribution**: Identifying which IR changes caused specific C code differences
- **Regression detection**: Verifying that AST refinement passes don't lose provenance information
- **Impact analysis**: Understanding how bitcode modifications affect decompiled output

Sources: [lib/Decompiler.cpp:160-166]()

## Implementation Notes

### Memory Management

Provenance maps store raw pointers to LLVM and Clang objects. The lifetime of these objects is managed by:

- **LLVM Module**: Owns all LLVM IR objects (`llvm::Value*`, `llvm::Type*`, etc.)
- **Clang ASTUnit**: Owns all Clang AST objects (`clang::Expr*`, `clang::Decl*`, etc.)

Both the module and AST unit are stored in `DecompilationResult` and must outlive any use of the provenance maps.

### Thread Safety

The provenance maps are populated during the single-threaded decompilation process and are immutable after being copied to `DecompilationResult`. They can be safely read from multiple threads if the underlying LLVM module and Clang AST are not modified.

### Performance Considerations

- **Hash maps**: All provenance maps use `std::unordered_map` for O(1) average-case lookup
- **Pointer keys**: Using raw pointers as keys avoids the overhead of comparing complex objects
- **Bidirectional maps**: Having both forward and inverse maps doubles memory usage but eliminates the need for reverse iteration

Sources: [lib/Decompiler.cpp:50-60]()