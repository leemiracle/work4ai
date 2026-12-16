<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/hip · page 3 Building with HIP · fetched 2026-11-17 -->

# Building with HIP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [bin/hipcc_cmake_linker_helper](bin/hipcc_cmake_linker_helper)
- [bin/hipdemangleatp](bin/hipdemangleatp)
- [cmake/FindHIP.cmake](cmake/FindHIP.cmake)
- [cmake/FindHIP/run_hipcc.cmake](cmake/FindHIP/run_hipcc.cmake)
- [cmake/FindHIP/run_make2cmake.cmake](cmake/FindHIP/run_make2cmake.cmake)
- [docs/install/build.rst](docs/install/build.rst)
- [docs/understand/amd_clr.rst](docs/understand/amd_clr.rst)
- [hip-lang-config.cmake.in](hip-lang-config.cmake.in)

</details>



## Purpose and Scope

This page describes the overall process of building applications and libraries with HIP, including the available build integration methods and how they route compilation through the HIP toolchain. It provides an architectural overview of HIP's build infrastructure and guidance on choosing the appropriate integration method for your project.

For detailed information on specific components:
- The `hipcc` compiler driver and its operation: see [The hipcc Compiler Driver](#3.1)
- Modern CMake integration using `find_package(hip-lang)`: see [Modern CMake Integration (hip-lang)](#3.2)
- Legacy CMake integration using `FindHIP.cmake`: see [Legacy CMake Integration (FindHIP)](#3.3)
- Version queries and configuration utilities: see [Configuration and Versioning](#3.4)

For information about platform-specific backend compilation, see [Platform Portability](#4).

## Build Integration Overview

HIP provides multiple paths for integrating GPU compilation into build systems. The choice depends on your CMake version, project requirements, and compatibility needs.

### Build Integration Methods

```mermaid
graph TB
    subgraph "Project Configuration"
        CMake["CMake Project<br/>CMakeLists.txt"]
        Manual["Manual Build<br/>Makefile/Script"]
    end
    
    subgraph "HIP Integration Layer"
        FindHIP["FindHIP.cmake<br/>find_package(HIP)"]
        HipLang["hip-lang-config.cmake<br/>find_package(hip-lang)"]
        HipConfig["hip-config.cmake<br/>find_package(hip)"]
        DirectHipcc["Direct hipcc Invocation"]
    end
    
    subgraph "Compilation Mechanism"
        CustomCmd["Custom Commands<br/>run_hipcc.cmake<br/>Per-file compilation"]
        NativeLang["Native CMake HIP Language<br/>CMAKE_HIP_COMPILER"]
        ManualInvoke["Manual hipcc calls"]
    end
    
    subgraph "Compiler Driver"
        Hipcc["hipcc<br/>Platform routing"]
    end
    
    subgraph "Backend Compilers"
        Clang["HIP-Clang<br/>AMD Backend"]
        Nvcc["nvcc<br/>NVIDIA Backend"]
    end
    
    CMake -->|"Legacy Projects<br/>CMake < 3.21"| FindHIP
    CMake -->|"Modern Projects<br/>CMake >= 3.21"| HipLang
    CMake -->|"Modern Projects<br/>CMake >= 3.21"| HipConfig
    Manual --> DirectHipcc
    
    FindHIP --> CustomCmd
    HipLang --> NativeLang
    HipConfig --> NativeLang
    DirectHipcc --> ManualInvoke
    
    CustomCmd --> Hipcc
    NativeLang --> Hipcc
    ManualInvoke --> Hipcc
    
    Hipcc -->|"HIP_PLATFORM=amd"| Clang
    Hipcc -->|"HIP_PLATFORM=nvidia"| Nvcc
```

**Integration Method Comparison**

| Method | CMake Version | Primary Interface | Compilation Model | Use Case |
|--------|---------------|-------------------|-------------------|----------|
| `FindHIP.cmake` | Any (< 3.21) | `HIP_ADD_EXECUTABLE()` macro | Custom commands via `run_hipcc.cmake` | Legacy projects, backward compatibility |
| `hip-lang` package | >= 3.21 | `CMAKE_HIP_COMPILER`, `hip-lang::device` target | Native CMake HIP language | New projects with modern CMake |
| `hip` package | >= 3.21 | `hip::host`, `hip::device` imported targets | Native CMake HIP language | Projects needing explicit target linking |
| Direct `hipcc` | Any | Manual command invocation | Shell/Makefile execution | Non-CMake build systems |

Sources: [cmake/FindHIP.cmake:6-15](), [hip-lang-config.cmake.in:65-77]()

## Build Process Architecture

The HIP build process abstracts platform-specific compilation behind a unified interface. All integration methods ultimately invoke the `hipcc` compiler driver, which routes to the appropriate backend compiler.

### HIP Build Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer<br/>CMakeLists.txt"
    participant CMake as "CMake<br/>Configuration"
    participant FindMod as "Find Module<br/>FindHIP/hip-lang-config"
    participant RunHipcc as "run_hipcc.cmake<br/>Script"
    participant Hipcc as "hipcc<br/>Compiler Driver"
    participant Hipconfig as "hipconfig<br/>Query Tool"
    participant Backend as "Backend Compiler<br/>clang/nvcc"
    
    Dev->>CMake: Configure project
    CMake->>FindMod: find_package(HIP) or<br/>find_package(hip-lang)
    
    FindMod->>Hipconfig: Query platform/compiler/runtime
    Hipconfig-->>FindMod: HIP_PLATFORM=amd/nvidia<br/>HIP_COMPILER=clang/nvcc<br/>HIP_RUNTIME=rocclr/cuda
    
    FindMod->>CMake: Set HIP_FOUND, compiler flags,<br/>include directories
    
    CMake->>Dev: Configuration complete
    
    Dev->>CMake: Build target
    
    alt Legacy FindHIP
        CMake->>RunHipcc: Execute custom command<br/>per source file
        RunHipcc->>Hipconfig: Query platform again
        RunHipcc->>Hipcc: Invoke with source file
    else Modern hip-lang
        CMake->>Hipcc: Direct invocation via<br/>CMAKE_HIP_COMPILER
    end
    
    Hipcc->>Backend: Route to platform compiler<br/>with preprocessed flags
    Backend-->>Hipcc: Object file
    Hipcc-->>CMake: Compilation complete
    
    CMake->>Backend: Link executable via<br/>CMAKE_HIP_LINK_EXECUTABLE
    Backend-->>CMake: Final binary
```

Sources: [cmake/FindHIP.cmake:162-175](), [cmake/FindHIP/run_hipcc.cmake:48-66]()

### File-Level Build Components

```mermaid
graph TB
    subgraph "CMake Configuration Files"
        FindHIP["FindHIP.cmake<br/>Legacy module<br/>Macros and custom commands"]
        HipLangConfig["hip-lang-config.cmake.in<br/>Modern CMake package<br/>Targets and properties"]
    end
    
    subgraph "Helper Scripts"
        RunHipcc["run_hipcc.cmake<br/>Executes hipcc per source file<br/>Generates dependency files"]
        RunMake2Cmake["run_make2cmake.cmake<br/>Converts make deps to CMake"]
        LinkerHelper["hipcc_cmake_linker_helper<br/>Shell script for linking<br/>Sets HIP_CLANG_PATH or HCC_HOME"]
    end
    
    subgraph "Compiler Tools"
        HipccBin["bin/hipcc<br/>Compiler driver script"]
        HipconfigBin["bin/hipconfig<br/>Configuration query tool"]
    end
    
    subgraph "Target Definition Locations"
        HipLangTargets["hip-lang-targets.cmake<br/>hip-lang::device<br/>hip-lang::amdhip64"]
    end
    
    FindHIP -->|"Locates"| HipccBin
    FindHIP -->|"Locates"| HipconfigBin
    FindHIP -->|"Locates"| LinkerHelper
    FindHIP -->|"Includes"| RunHipcc
    FindHIP -->|"Includes"| RunMake2Cmake
    
    HipLangConfig -->|"Includes"| HipLangTargets
    
    RunHipcc -->|"Executes"| HipccBin
    RunHipcc -->|"Queries"| HipconfigBin
    RunHipcc -->|"Uses"| RunMake2Cmake
    
    LinkerHelper -->|"Executes"| HipccBin
    
    HipLangTargets -.->|"References"| HipccBin
```

Sources: [cmake/FindHIP.cmake:112-141](), [hip-lang-config.cmake.in:65-83](), [bin/hipcc_cmake_linker_helper:1-16]()

## Legacy Build Integration (FindHIP.cmake)

The `FindHIP.cmake` module provides backward-compatible integration for projects that cannot use CMake's native HIP language support. It defines wrapper macros that create custom commands for each HIP source file.

### FindHIP Key Variables and Macros

| Variable/Macro | Purpose | Scope |
|----------------|---------|-------|
| `HIP_ROOT_DIR` | HIP installation directory | Configuration |
| `HIP_HIPCC_EXECUTABLE` | Path to `hipcc` binary | Located by module |
| `HIP_HIPCONFIG_EXECUTABLE` | Path to `hipconfig` binary | Located by module |
| `HIP_PLATFORM` | Platform identifier (amd/nvidia) | Queried from `hipconfig` |
| `HIP_COMPILER` | Compiler identifier (clang/nvcc) | Queried from `hipconfig` |
| `HIP_RUNTIME` | Runtime identifier (rocclr/cuda) | Queried from `hipconfig` |
| `HIP_VERSION` | HIP version string | Queried from `hipconfig` |
| `HIP_HIPCC_FLAGS` | Global flags for `hipcc` | Compilation flags |
| `HIP_CLANG_FLAGS` | AMD-specific flags for clang | Compilation flags |
| `HIP_NVCC_FLAGS` | NVIDIA-specific flags for nvcc | Compilation flags |

Sources: [cmake/FindHIP.cmake:13-26](), [cmake/FindHIP.cmake:82-141](), [cmake/FindHIP.cmake:162-175]()

### run_hipcc.cmake Execution

When CMake executes a custom command for a HIP source file, it invokes `run_hipcc.cmake` with specific parameters. This script orchestrates dependency generation and compilation.

**run_hipcc.cmake Workflow**

```mermaid
sequenceDiagram
    participant CMake as "CMake<br/>Custom Command"
    participant RunHipcc as "run_hipcc.cmake"
    participant Hipcc as "hipcc"
    participant Make2Cmake as "run_make2cmake.cmake"
    
    CMake->>RunHipcc: Execute with parameters:<br/>verbose, build_configuration,<br/>generated_file
    
    Note over RunHipcc: Load configured variables:<br/>HIP_HIPCC_EXECUTABLE,<br/>HIP_HOST_COMPILER, flags
    
    RunHipcc->>Hipcc: Query platform/compiler/runtime<br/>via hipconfig
    
    RunHipcc->>Hipcc: Generate dependency file<br/>hipcc -M source.cu -o deps.pre
    
    RunHipcc->>Make2Cmake: Convert make deps to CMake<br/>deps.pre → deps.tmp
    
    RunHipcc->>RunHipcc: Copy if different<br/>deps.tmp → deps
    
    RunHipcc->>Hipcc: Compile source<br/>hipcc -c source.cu -o object.o
    
    alt Compilation Success
        RunHipcc-->>CMake: Object file generated
    else Compilation Failure
        RunHipcc->>RunHipcc: Delete output file
        RunHipcc-->>CMake: FATAL_ERROR
    end
```

Sources: [cmake/FindHIP/run_hipcc.cmake:28-177](), [cmake/FindHIP/run_make2cmake.cmake:22-53]()

## Modern Build Integration (hip-lang)

Modern CMake integration treats HIP as a first-class language, similar to C, C++, or CUDA. This approach uses CMake's native language support introduced in CMake 3.21.

### hip-lang Package Structure

The `hip-lang` package provides the core HIP language support for CMake, defining compiler variables and link targets.

**hip-lang-config.cmake Key Elements**

```mermaid
graph TB
    subgraph "Package Configuration"
        Config["hip-lang-config.cmake<br/>Main configuration file"]
        Vars["Variables:<br/>HIP_COMPILER=clang/nvcc<br/>HIP_RUNTIME=rocclr/cuda"]
    end
    
    subgraph "Dependency Management"
        FindDep["find_dependency macro<br/>Locate required packages"]
        HsaRuntime["hsa-runtime64<br/>AMD HSA runtime"]
        AmdComgr["amd_comgr<br/>AMD code object manager"]
    end
    
    subgraph "CMake Language Integration"
        HipCompiler["CMAKE_HIP_COMPILER<br/>Set to clang/amdclang++"]
        DeviceRuntime["_CMAKE_HIP_DEVICE_RUNTIME_TARGET<br/>Points to hip-lang::device"]
    end
    
    subgraph "Imported Targets"
        DeviceTarget["hip-lang::device<br/>INTERFACE library<br/>Device compilation flags"]
        AmdhipTarget["hip-lang::amdhip64<br/>Runtime library<br/>Host linkage"]
    end
    
    subgraph "Target Properties"
        IncludeDirs["INTERFACE_INCLUDE_DIRECTORIES<br/>/opt/rocm/include"]
        CompileDefs["INTERFACE_COMPILE_DEFINITIONS<br/>__HIP_ROCclr__=1"]
        LinkOpts["INTERFACE_LINK_OPTIONS<br/>--hip-link<br/>--rtlib=compiler-rt"]
    end
    
    Config --> Vars
    Config --> FindDep
    Config --> HipCompiler
    Config --> DeviceRuntime
    
    FindDep -.->|"Static builds only"| HsaRuntime
    FindDep -.->|"Static builds only"| AmdComgr
    
    Config --> DeviceTarget
    Config --> AmdhipTarget
    
    DeviceTarget --> IncludeDirs
    DeviceTarget --> CompileDefs
    DeviceTarget --> LinkOpts
    
    AmdhipTarget --> IncludeDirs
    AmdhipTarget --> CompileDefs
```

Sources: [hip-lang-config.cmake.in:45-57](), [hip-lang-config.cmake.in:74-90](), [hip-lang-config.cmake.in:121-123]()

### Compiler-rt Linkage Requirement

The `hip-lang` package automatically configures linking with `compiler-rt`, which provides runtime support for device code including support for `__fp16` and `_Float16` types.

**Compiler-rt Detection Logic**

The configuration executes the HIP compiler to verify `compiler-rt` availability:

```
CMAKE_HIP_COMPILER -print-libgcc-file-name --rtlib=compiler-rt [-unwindlib=libgcc]
```

If successful, the following link options are added to `hip-lang::device`:
- `--rtlib=compiler-rt`
- `-unwindlib=libgcc` (Linux only)

If the query fails, configuration terminates with a fatal error because `compiler-rt` is mandatory for device code linking.

Sources: [hip-lang-config.cmake.in:100-119]()

## Version Management

HIP version information is stored in the `VERSION` file at the repository root and exposed through multiple mechanisms.

### VERSION File Format

```mermaid
graph LR
    VersionFile["VERSION file"]
    
    subgraph "Version Components"
        Major["#HIP_VERSION_MAJOR<br/>7"]
        Minor["#HIP_VERSION_MINOR<br/>13"]
        Patch["#HIP_VERSION_PATCH<br/>0"]
    end
    
    subgraph "CMake Variables"
        HipVer["HIP_VERSION=7.13.0"]
    end
    
    subgraph "Query Interfaces"
        Hipconfig["hipconfig --version"]
        FindPackage["find_package(HIP VERSION)"]
    end
    
    VersionFile --> Major
    VersionFile --> Minor
    VersionFile --> Patch
    
    Major --> HipVer
    Minor --> HipVer
    Patch --> HipVer
    
    HipVer --> Hipconfig
    HipVer --> FindPackage
```

The `VERSION` file uses a simple line-based format with comment markers indicating the purpose of each version component. CMake configuration scripts parse this file to set version variables.

Sources: [VERSION:1-7]()

### Version Query in FindHIP

The `FindHIP.cmake` module queries version information using `hipconfig`:

```cmake
execute_process(
    COMMAND ${HIP_HIPCONFIG_EXECUTABLE} --version
    OUTPUT_VARIABLE _hip_version
    OUTPUT_STRIP_TRAILING_WHITESPACE
)
set(HIP_VERSION ${_hip_version} CACHE STRING "Version of HIP as computed from hipcc")
```

Sources: [cmake/FindHIP.cmake:162-175]()

## Linker Configuration

HIP requires special linker configuration because it must route linking through the HIP compiler driver to properly handle device code and runtime libraries.

### hipcc_cmake_linker_helper

The `hipcc_cmake_linker_helper` script is used as a wrapper for the linker to ensure environment variables like `HIP_CLANG_PATH` are set correctly based on the compiler being used.

```bash
HIP_PATH="$( command cd -P "$( dirname "$SOURCE" )/.." && pwd )"
HIP_COMPILER=$(eval "$HIP_PATH/bin/hipconfig --compiler")
if [ "$HIP_COMPILER" = "clang" ]; then
  HIP_CLANG_PATH=$1 $HIP_PATH/bin/hipcc "${@:2}"
fi
```

Sources: [bin/hipcc_cmake_linker_helper:7-16]()

## Build System Summary

```mermaid
graph TB
    subgraph "User Interface"
        LegacyUser["Legacy Projects:<br/>HIP_ADD_EXECUTABLE<br/>HIP_ADD_LIBRARY"]
        ModernUser["Modern Projects:<br/>add_executable<br/>enable_language(HIP)<br/>hip-lang::device"]
    end
    
    subgraph "Configuration Layer"
        FindHIP["FindHIP.cmake<br/>Custom command generation"]
        HipLang["hip-lang-config.cmake<br/>Native language integration"]
    end
    
    subgraph "Execution Layer"
        RunHipcc["run_hipcc.cmake<br/>Per-file compilation script"]
        CMakeHip["CMake HIP Language<br/>Direct compiler invocation"]
    end
    
    subgraph "Compiler Infrastructure"
        LinkerHelper["hipcc_cmake_linker_helper<br/>Environment setup"]
        Hipcc["hipcc compiler driver<br/>Platform routing"]
        Hipconfig["hipconfig query tool<br/>Platform detection"]
    end
    
    subgraph "Backend"
        Clang["HIP-Clang<br/>AMD GPUs"]
        Nvcc["nvcc<br/>NVIDIA GPUs"]
    end
    
    LegacyUser --> FindHIP
    ModernUser --> HipLang
    
    FindHIP --> RunHipcc
    HipLang --> CMakeHip
    
    RunHipcc --> Hipcc
    RunHipcc --> Hipconfig
    CMakeHip --> Hipcc
    
    FindHIP --> LinkerHelper
    HipLang --> LinkerHelper
    LinkerHelper --> Hipcc
    
    Hipcc --> Clang
    Hipcc --> Nvcc
```

Sources: [cmake/FindHIP.cmake](), [hip-lang-config.cmake.in](), [cmake/FindHIP/run_hipcc.cmake](), [bin/hipcc_cmake_linker_helper]()

---

