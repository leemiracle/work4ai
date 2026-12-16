<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/mcsema · page 5 Development and Building · fetched 2026-11-16 -->

# Development and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/vcpkg_ci.yml](.github/workflows/vcpkg_ci.yml)
- [.gitignore](.gitignore)
- [.remill_commit_id](.remill_commit_id)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [cmake/BCCompiler.cmake](cmake/BCCompiler.cmake)
- [cmake/ccache.cmake](cmake/ccache.cmake)
- [cmake/git_watcher.cmake](cmake/git_watcher.cmake)
- [cmake/vcpkg_helper.cmake](cmake/vcpkg_helper.cmake)
- [examples/Maze/scripts/build_klee.sh](examples/Maze/scripts/build_klee.sh)
- [mcsema/Arch/X86/Runtime/CMakeLists.txt](mcsema/Arch/X86/Runtime/CMakeLists.txt)
- [mcsema/OS/Linux/X86/CMakeLists.txt](mcsema/OS/Linux/X86/CMakeLists.txt)
- [mcsema/OS/Linux/generate_abi_wrapper.py](mcsema/OS/Linux/generate_abi_wrapper.py)
- [mcsema/Version/CMakeLists.txt](mcsema/Version/CMakeLists.txt)
- [mcsema/Version/Version.cpp.in](mcsema/Version/Version.cpp.in)
- [mcsema/Version/Version.h](mcsema/Version/Version.h)
- [scripts/docker-lifter-entrypoint.sh](scripts/docker-lifter-entrypoint.sh)

</details>



This page covers building McSema from source, setting up development environments, and understanding the build system architecture. It focuses on the technical aspects of compiling, linking, and packaging McSema components.

For information about using the pre-built McSema tools, see [Getting Started](#2). For details about the internal architecture and design principles, see [Architecture](#3).

## Build System Overview

McSema uses a modern CMake-based build system with vcpkg for dependency management and multi-platform support. The build process generates both the core lifting tools and supporting runtime libraries.

### Build System Architecture

```mermaid
graph TB
    subgraph "Build Configuration"
        A["CMakeLists.txt<br/>Main Build Script"]
        B["cmake/vcpkg_helper.cmake<br/>Dependency Management"]
        C["cmake/BCCompiler.cmake<br/>Bitcode Compiler Setup"]
        D["cmake/git_watcher.cmake<br/>Version Tracking"]
        E["cmake/ccache.cmake<br/>Build Acceleration"]
    end
    
    subgraph "Dependencies"
        F["remill CONFIG<br/>Instruction Semantics"]
        G["anvill CONFIG<br/>Function Recovery"]
        H["protobuf<br/>CFG Format"]
        I["Python3<br/>mcsema-disass"]
    end
    
    subgraph "Build Targets"
        J["mcsema-lift-X.Y<br/>Main Lifter Binary"]
        K["protobuf_python_module_ida<br/>Python CFG Support"]
        L["build_mcsema_disass_python3<br/>Python Tools"]
        M["McSemaVersion<br/>Version Library"]
        N["Runtime Libraries<br/>ABI Support"]
    end
    
    subgraph "Generated Assets"
        O["CFG_pb2.py<br/>Python Protobuf"]
        P["Version.cpp<br/>Git Version Info"]
        Q["runtime_64.S<br/>Assembly Runtime"]
        R["ABI_*.bc<br/>Bitcode Libraries"]
    end
    
    A --> F
    A --> G
    A --> H
    A --> I
    B --> F
    C --> Q
    D --> P
    
    F --> J
    G --> J
    H --> K
    I --> L
    
    J --> O
    K --> O
    L --> O
    M --> P
    N --> Q
    N --> R
```

Sources: [CMakeLists.txt:1-276](), [cmake/vcpkg_helper.cmake:1-58](), [cmake/BCCompiler.cmake:1-195](), [cmake/git_watcher.cmake:1-376]()

### Version Management System

McSema implements automatic version tracking that integrates Git repository state into the build process:

```mermaid
graph LR
    subgraph "Git Repository State"
        A["Git Working Directory"]
        B["Commit Hash"]
        C["Branch Name"]
        D["Dirty State"]
        E["VERSION File"]
    end
    
    subgraph "Version Generation"
        F["git_watcher.cmake<br/>State Monitor"]
        G["Version.cpp.in<br/>Template"]
        H["Version.cpp<br/>Generated Source"]
    end
    
    subgraph "Build Integration"
        I["check_git_mcsema<br/>CMake Target"]
        J["McSemaVersion<br/>Static Library"]
        K["mcsema-lift-X.Y<br/>Linked Binary"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
```

Sources: [cmake/git_watcher.cmake:147-372](), [mcsema/Version/Version.cpp.in:1-68](), [mcsema/Version/CMakeLists.txt:1-20]()

## Dependencies and Environment

### Core Dependencies

McSema requires several key dependencies that must be built in a specific order:

| Dependency | Version | Purpose |
|------------|---------|---------|
| LLVM | 9-11 | Compiler infrastructure |
| Remill | 710013a | Instruction semantics |
| Anvill | bc3183b | Function recovery |
| Python | 3.8+ | Disassembly frontend |
| Protobuf | 3.2.0+ | CFG serialization |

Sources: [README.md:67-84](), [.remill_commit_id:1-2]()

### vcpkg Integration

The build system uses vcpkg for cross-platform dependency management:

```mermaid
graph TD
    subgraph "vcpkg Configuration"
        A["VCPKG_ROOT<br/>Dependency Root"]
        B["vcpkg_helper.cmake<br/>Auto-detection"]
        C["VCPKG_TARGET_TRIPLET<br/>Platform Specific"]
    end
    
    subgraph "Platform Triplets"
        D["x64-linux-rel<br/>Linux Release"]
        E["x64-osx-rel<br/>macOS Release"]
        F["x64-windows-static-md-rel<br/>Windows Release"]
    end
    
    subgraph "Generated Paths"
        G["CMAKE_TOOLCHAIN_FILE<br/>vcpkg.cmake"]
        H["Package Configs<br/>Find Modules"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    
    D --> G
    E --> G
    F --> G
    G --> H
```

Sources: [cmake/vcpkg_helper.cmake:1-58]()

## Build Processes

### Docker Containerized Build

McSema provides a multi-stage Docker build for reproducible environments:

```mermaid
graph TB
    subgraph "Multi-Stage Docker Build"
        A["ubuntu:20.04<br/>base"]
        B["cxx-common-vcpkg-builder<br/>deps"]
        C["Source + Dependencies<br/>build"]
        D["Runtime Distribution<br/>dist"]
    end
    
    subgraph "Build Steps"
        E["Install System Packages<br/>apt-get install"]
        F["Build Remill<br/>scripts/build.sh"]
        G["Build Anvill<br/>cmake + make"]
        H["Build McSema<br/>cmake + ninja"]
        I["Install Python Tools<br/>setup.py"]
    end
    
    subgraph "Build Artifacts"
        J["mcsema-lift-X.Y<br/>Binary"]
        K["mcsema-disass<br/>Python Tool"]
        L["Runtime Libraries<br/>ABI Support"]
        M["Python Packages<br/>site-packages"]
    end
    
    A --> B
    B --> C
    C --> D
    
    E --> F
    F --> G
    G --> H
    H --> I
    
    H --> J
    I --> K
    H --> L
    I --> M
```

Sources: [Dockerfile:1-105](), [scripts/docker-lifter-entrypoint.sh:1-69]()

### Native Build Process

The native build supports Linux, macOS, and Windows with platform-specific configurations:

```mermaid
graph LR
    subgraph "Platform Detection"
        A["CMAKE_HOST_SYSTEM_PROCESSOR"]
        B["Operating System"]
        C["Compiler Detection"]
    end
    
    subgraph "Build Configuration"
        D["FindAndSelectClangCompiler<br/>Bitcode Support"]
        E["configureCcache<br/>Build Acceleration"]
        F["PROJECT_CXXFLAGS<br/>Compiler Options"]
    end
    
    subgraph "Target Generation"
        G["mcsema-lift-${REMILL_LLVM_VERSION}<br/>Main Binary"]
        H["Python Tool Build<br/>setup.py build"]
        I["Runtime Generation<br/>Architecture Specific"]
        J["ABI Library Build<br/>Bitcode Libraries"]
    end
    
    A --> D
    B --> F
    C --> D
    
    D --> G
    E --> G
    F --> G
    
    G --> H
    G --> I
    G --> J
```

Sources: [CMakeLists.txt:28-35](), [cmake/BCCompiler.cmake:24-44](), [cmake/ccache.cmake:17-39]()

## Development Workflow

### Continuous Integration Pipeline

The CI system validates builds across multiple platform and LLVM version combinations:

```mermaid
graph TB
    subgraph "CI Matrix Configuration"
        A["Ubuntu 18.04/20.04<br/>Base Images"]
        B["LLVM 9/10/11<br/>Version Matrix"]
        C["ghcr.io/lifting-bits/cxx-common<br/>Container Registry"]
    end
    
    subgraph "Build Stages"
        D["actions/checkout@v2<br/>Source Retrieval"]
        E["Build Remill<br/>710013a Commit"]
        F["Build Anvill<br/>bc3183b Commit"]
        G["Build McSema<br/>CMAKE_VERBOSE_MAKEFILE=ON"]
        H["Smoke Test<br/>Version + Help + CFG Test"]
    end
    
    subgraph "Test Validation"
        I["mcsema-lift-X.Y --version<br/>Binary Test"]
        J["mcsema-disass --help<br/>Python Tool Test"]
        K["Prebuilt CFG Lifting<br/>Integration Test"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    F --> G
    G --> H
    
    H --> I
    H --> J
    H --> K
```

Sources: [.github/workflows/vcpkg_ci.yml:1-119]()

### Runtime Generation System

McSema generates platform-specific runtime libraries for lifted code execution:

```mermaid
graph TD
    subgraph "Runtime Source Generation"
        A["print_ELF_64_linux.cpp<br/>Linux Generator"]
        B["print_PE_64_windows.cpp<br/>Windows Generator"]
        C["Runtime.cpp<br/>Base Runtime"]
    end
    
    subgraph "Generated Assembly"
        D["runtime_64.S<br/>Linux Assembly"]
        E["runtime_64.asm<br/>Windows Assembly"]
        F["runtime_64.o<br/>Object File"]
    end
    
    subgraph "Runtime Libraries"
        G["mcsema_rt64-X.Y<br/>Static Library"]
        H["runtime_amd64.bc<br/>Bitcode Runtime"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> G
    F --> G
    F --> H
```

Sources: [mcsema/Arch/X86/Runtime/CMakeLists.txt:1-173]()

### ABI Library Generation

The system automatically generates ABI wrapper libraries for system calls:

```mermaid
graph LR
    subgraph "ABI Generation Pipeline"
        A["generate_abi_wrapper.py<br/>Python Script"]
        B["ABI_libc.pph<br/>Preprocessed Headers"]
        C["clang AST Parser<br/>Function Extraction"]
    end
    
    subgraph "Generated Libraries"
        D["ABI_libc.c<br/>C Wrapper Source"]
        E["ABI_libc.h<br/>Header Declarations"]
        F["ABI_*.bc<br/>Bitcode Libraries"]
    end
    
    subgraph "Architecture Support"
        G["ABI_libc_x86<br/>32-bit Target"]
        H["ABI_libc_amd64<br/>64-bit Target"]
        I["ABI_exceptions_*<br/>C++ Exception Support"]
    end
    
    A --> C
    B --> C
    C --> D
    C --> E
    
    D --> F
    E --> F
    
    F --> G
    F --> H
    F --> I
```

Sources: [mcsema/OS/Linux/generate_abi_wrapper.py:1-277](), [mcsema/OS/Linux/X86/CMakeLists.txt:1-96]()

## Build Commands and Usage

### Docker Build Commands

```bash
# Build McSema container
ARCH=amd64; UBUNTU=18.04; LLVM=9; docker build . \
  -t mcsema:llvm${LLVM}-ubuntu${UBUNTU}-${ARCH} \
  -f Dockerfile \
  --build-arg UBUNTU_VERSION=${UBUNTU} \
  --build-arg LLVM_VERSION=${LLVM} \
  --build-arg ARCH=${ARCH}

# Run lifter container
docker run --rm -it --ipc=host -v "$(pwd)":/mcsema/local \
  mcsema:llvm${LLVM}-ubuntu${UBUNTU}-${ARCH}
```

### Native Build Commands

```bash
# Build dependencies
./remill/scripts/build.sh --llvm-version 11 --download-dir ./
pushd remill-build && sudo cmake --build . --target install && popd

# Build Anvill
mkdir anvill-build && pushd anvill-build
cmake -DVCPKG_ROOT=$(pwd)/../vcpkg_ubuntu-20.04_llvm-11_amd64 ../anvill
sudo cmake --build . --target install && popd

# Build McSema
mkdir mcsema-build && pushd mcsema-build
cmake -DVCPKG_ROOT=$(pwd)/../vcpkg_ubuntu-20.04_llvm-11_amd64 ../mcsema
sudo cmake --build . --target install
```

Sources: [README.md:86-238]()

The build system provides comprehensive support for development across multiple platforms while maintaining consistent behavior through containerization and automated testing.

---

