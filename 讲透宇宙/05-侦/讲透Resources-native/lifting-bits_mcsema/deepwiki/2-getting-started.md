<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/mcsema · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/vcpkg_ci.yml](.github/workflows/vcpkg_ci.yml)
- [.remill_commit_id](.remill_commit_id)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [cmake/vcpkg_helper.cmake](cmake/vcpkg_helper.cmake)
- [examples/Maze/scripts/build_klee.sh](examples/Maze/scripts/build_klee.sh)
- [mcsema/Arch/X86/Runtime/CMakeLists.txt](mcsema/Arch/X86/Runtime/CMakeLists.txt)
- [mcsema/OS/Linux/X86/CMakeLists.txt](mcsema/OS/Linux/X86/CMakeLists.txt)
- [mcsema/OS/Linux/generate_abi_wrapper.py](mcsema/OS/Linux/generate_abi_wrapper.py)
- [scripts/docker-lifter-entrypoint.sh](scripts/docker-lifter-entrypoint.sh)
- [scripts/lift_directory.py](scripts/lift_directory.py)
- [scripts/lift_program.py](scripts/lift_program.py)
- [tools/mcsema_disass/__main__.py](tools/mcsema_disass/__main__.py)

</details>



This document provides installation instructions and basic usage examples for McSema, covering the essential steps to set up the binary lifting framework and perform your first lifting operation. 

For detailed architectural information about McSema's internal systems, see [Architecture](#3). For comprehensive documentation of individual tools, see [Tools and Components](#4).

## Overview

McSema transforms native executable binaries into LLVM bitcode through a two-phase process: control flow recovery using `mcsema-disass`, followed by instruction translation using `mcsema-lift`. The system supports multiple installation methods and provides both containerized and native build options.

## Prerequisites

McSema requires several core dependencies regardless of installation method:

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python | 3.8+ | Control flow recovery frontend |
| IDA Pro | 7.5+ | Binary disassembly (primary) |
| LLVM | 9-11 | Bitcode generation backend |
| Remill | 710013a | Instruction semantics library |
| Anvill | bc3183b | Function recovery library |

## Installation Methods

### Docker Installation (Recommended)

Docker provides the most reliable installation method with pre-configured dependencies.

**Installation Workflow**

```mermaid
graph TD
    A["git clone mcsema"] --> B["Add disassembler to Dockerfile"]
    B --> C["docker build with LLVM/Ubuntu params"]
    C --> D["docker run with volume mount"]
    D --> E["Ready: mcsema-disass + mcsema-lift-X.Y"]
    
    style A fill:#f9f9f9
    style E fill:#e8f5e8
```

#### Step 1: Clone Repository
```bash
git clone https://github.com/lifting-bits/mcsema
cd mcsema
```

#### Step 2: Configure Disassembler
Add your IDA Pro installation to the `Dockerfile` (lines 98-104 provide template).

#### Step 3: Build Container
```bash
ARCH=amd64; UBUNTU=20.04; LLVM=11; docker build . \
  -t mcsema:llvm${LLVM}-ubuntu${UBUNTU}-${ARCH} \
  --build-arg UBUNTU_VERSION=${UBUNTU} \
  --build-arg LLVM_VERSION=${LLVM} \
  --build-arg ARCH=${ARCH}
```

#### Step 4: Run Container
```bash
# For lifting operations
docker run --rm -it --ipc=host -v "$(pwd)":/mcsema/local mcsema:llvm${LLVM}-ubuntu${UBUNTU}-${ARCH}

# For disassembly operations  
docker run --rm -it --entrypoint=mcsema-disass --ipc=host -v "$(pwd)":/mcsema/local mcsema:llvm${LLVM}-ubuntu${UBUNTU}-${ARCH}
```

Sources: [Dockerfile:1-119](), [README.md:88-119]()

### Native Installation

Native builds provide direct system integration but require manual dependency management.

**Native Build Dependencies Workflow**

```mermaid
graph LR
    A["System packages"] --> B["remill build"]
    B --> C["anvill build"] 
    C --> D["mcsema build"]
    D --> E["mcsema-lift-X.Y + mcsema-disass"]
    
    subgraph "Build Outputs"
        F["mcsema-lift-11.0"]
        G["mcsema-disass"]
        H["libmcsema_rt64-11.0.a"]
    end
    
    E --> F
    E --> G
    E --> H
```

#### Linux Prerequisites (Ubuntu 18.04/20.04)
```bash
sudo apt-get install \
    git curl cmake python3 python3-pip python3-virtualenv \
    wget xz-utils pixz clang rpm build-essential \
    gcc-multilib g++-multilib libtinfo-dev lsb-release \
    zip zlib1g-dev ccache
```

#### Build Process
```bash
# Clone dependencies
git clone https://github.com/lifting-bits/remill.git
git clone https://github.com/lifting-bits/anvill.git
git clone https://github.com/lifting-bits/mcsema.git

# Build remill
cd remill && git checkout -b release_710013a 710013a
./scripts/build.sh --llvm-version 11 --download-dir ./
pushd remill-build && sudo cmake --build . --target install && popd

# Build anvill  
cd ../anvill && git checkout -b release_bc3183b bc3183b
mkdir anvill-build && cd anvill-build
cmake -DVCPKG_ROOT=$(pwd)/../vcpkg_ubuntu-20.04_llvm-11_amd64 ../anvill
sudo cmake --build . --target install

# Build mcsema
cd ../mcsema && mkdir mcsema-build && cd mcsema-build  
cmake -DVCPKG_ROOT=$(pwd)/../vcpkg_ubuntu-20.04_llvm-11_amd64 ../mcsema
sudo cmake --build . --target install
```

Sources: [README.md:121-241](), [CMakeLists.txt:22-276](), [.remill_commit_id:1]()

## Basic Usage Workflow

McSema operates through a two-phase lifting process with distinct tools and file formats.

**End-to-End Lifting Process**

```mermaid
graph TB
    subgraph "Phase 1: Control Flow Recovery"
        A["binary.exe"] --> B["mcsema-disass"]
        B --> C["binary.cfg (CFG.proto)"]
        D["IDA Pro / Binary Ninja"] --> B
    end
    
    subgraph "Phase 2: Instruction Translation"  
        C --> E["mcsema-lift-11.0"]
        E --> F["binary.bc (LLVM bitcode)"]
    end
    
    subgraph "Phase 3: Optional Recompilation"
        F --> G["remill-clang-11.0"]
        H["libmcsema_rt64-11.0.a"] --> G
        G --> I["binary.lifted (executable)"]
    end
    
    style C fill:#f3e5f5
    style F fill:#e8f5e8
    style I fill:#fff3e0
```

### Step 1: Control Flow Recovery
```bash
mcsema-disass \
    --arch amd64 \
    --os linux \
    --binary /path/to/binary \
    --output binary.cfg \
    --entrypoint main \
    --disassembler /path/to/ida64
```

### Step 2: Instruction Translation  
```bash
mcsema-lift-11.0 \
    --arch amd64 \
    --os linux \
    --cfg binary.cfg \
    --output binary.bc
```

### Step 3: Optional Recompilation
```bash
remill-clang-11.0 \
    -rdynamic \
    -o binary.lifted \
    binary.bc \
    /usr/local/lib/libmcsema_rt64-11.0.a \
    -lm
```

Sources: [tools/mcsema_disass/__main__.py:59-199](), [scripts/lift_program.py:222-292](), [tools/mcsema_lift/Lift.cpp:1]()

## Automated Lifting Script

The `lift_program.py` script automates the complete workflow including library resolution and recompilation.

**lift_program.py Workflow**

```mermaid
graph TD
    A["lift_program.py"] --> B["binary_info() analysis"]
    B --> C["Setup workspace dirs"]
    C --> D["Copy binary + libraries"]
    D --> E["mcsema-disass execution"]
    E --> F["mcsema-lift-X.Y execution"] 
    F --> G["remill-clang-X.Y compilation"]
    G --> H["Generate run scripts"]
    
    subgraph "Workspace Structure"
        I["bin/ - executables"]
        J["lib/ - shared libraries"]
        K["cfg/ - control flow graphs"]
        L["bc/ - LLVM bitcode"]
        M["log/ - debug output"]
    end
    
    C --> I
    C --> J  
    C --> K
    C --> L
    C --> M
```

### Usage Example
```bash
python scripts/lift_program.py \
    --llvm_version 11.0 \
    --disassembler /path/to/ida \
    --workspace_dir ./workspace \
    --binary /bin/ls
```

This generates:
- `workspace/bin/ls` - original binary runner
- `workspace/bin/ls.lifted` - lifted binary runner  
- `workspace/bc/hash.bc` - LLVM bitcode
- `workspace/cfg/hash.cfg` - control flow graph

Sources: [scripts/lift_program.py:1-314]()

## Verification

### Installation Verification
```bash
# Check tool installation
mcsema-lift-11.0 --version
mcsema-disass --help

# Test with prebuilt CFG
mcsema-lift-11.0 --arch amd64 --os linux \
    --cfg ./tests/test_suite_generator/generated/prebuilt_cfg/amd64/linux/cfg/hello_world \
    --output hello_world.bc
```

### Integration Testing
McSema includes a comprehensive test suite for validation:

```bash
cd tests/MakingTests.md  # See testing documentation
python3 start.py         # Run integration tests
```

Sources: [.github/workflows/vcpkg_ci.yml:63-71](), [README.md:251-253]()

## Architecture-Specific Considerations

### Supported Platforms

| Architecture | OS Support | Tool Suffix |
|--------------|------------|-------------|
| x86 (32-bit) | Linux, Windows | `mcsema-lift-X.Y` |
| amd64 (64-bit) | Linux, Windows, macOS | `mcsema-lift-X.Y` |
| aarch64 | Linux, macOS | `mcsema-lift-X.Y` |

### Runtime Library Selection

McSema generates architecture-specific runtime libraries:

- `libmcsema_rt32-X.Y.a` - 32-bit runtime
- `libmcsema_rt64-X.Y.a` - 64-bit runtime  

These are automatically generated during build from:
- [mcsema/Arch/X86/Runtime/print_ELF_64_linux.cpp:1]()
- [mcsema/Arch/X86/Runtime/Runtime.cpp:1]()

Sources: [mcsema/Arch/X86/Runtime/CMakeLists.txt:38-173](), [README.md:26-32]()

## Next Steps

After successful installation and basic usage:

1. **Explore Examples**: Review the [Maze KLEE integration](examples/Maze/README.md) for symbolic execution workflows
2. **Study Architecture**: Read [Architecture](#3) for deeper understanding of McSema's design
3. **Tool Documentation**: Consult [Tools and Components](#4) for detailed command references
4. **Debugging**: Reference [Debugging and Troubleshooting](#8) for common issues

For advanced use cases including libFuzzer integration and ABI libraries, see the respective documentation sections.

Sources: [README.md:366-398](), [examples/Maze/README.md:1]()

---

