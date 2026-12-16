<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/rellic · page 2 Getting Started · fetched 2026-11-16 -->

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

