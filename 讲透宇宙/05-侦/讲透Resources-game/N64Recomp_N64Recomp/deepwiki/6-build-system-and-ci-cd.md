<!-- source: DeepWiki mcp.deepwiki.com · repo N64Recomp/N64Recomp · page 6 Build System and CI/CD · fetched 2026-11-16 -->

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)

</details>



## Purpose and Scope

This document details the build system and continuous integration/continuous deployment (CI/CD) infrastructure of the N64Recomp repository. It covers the CMake-based build configuration, dependency management via Git submodules, and the automated testing pipeline implemented through GitHub Actions. This infrastructure ensures the N64Recomp codebase remains buildable across multiple platforms and architectures.

For information about the core recompilation engine that transforms N64 assembly into C code, see [Core Recompilation Engine](#2).

Sources: [CMakeLists.txt:1-196](), [.github/workflows/validate.yml:1-66]()

## Build System Overview

N64Recomp uses CMake as its primary build system, enabling cross-platform builds while maintaining a unified build configuration. The build system generates multiple targets including libraries and executables that form the complete N64Recomp toolchain.

```mermaid
flowchart TD
    subgraph "Build Process"
        CMake["CMake Configuration
        (CMakeLists.txt)"] --> Targets["Project Targets Generation"]
        Targets --> Compilation["Compilation Process"]
        Compilation --> Artifacts["Build Artifacts"]
    end

    subgraph "Dependencies"
        Git["Git Submodules
        (.gitmodules)"] --> Rabbitizer["rabbitizer
        (MIPS Instruction Library)"]
        Git --> ELFIO["ELFIO
        (ELF Parsing)"]
        Git --> FMT["fmt
        (Formatting)"]
        Git --> TOML["tomlplusplus
        (Configuration)"]
        Git --> SLJIT["sljit
        (JIT Compiler)"]
    end

    subgraph "Build Targets"
        Targets --> CoreLib["N64Recomp
        (Core Library)"]
        Targets --> ElfLib["N64RecompElf
        (ELF Parsing)"]
        Targets --> CLI["N64RecompCLI
        (Command Line Tool)"]
        Targets --> RSP["RSPRecomp
        (RSP Microcode Tool)"]
        Targets --> ModTool["RecompModTool
        (Modding Tool)"]
        Targets --> OfflineMod["OfflineModRecomp
        (Offline Mod Tool)"]
        Targets --> LiveRecomp["LiveRecomp
        (JIT Library)"]
    end

    CMake --> Git
```

The build system is configured to use C17 and C++20 standards, ensuring modern language features are available throughout the codebase.

Sources: [CMakeLists.txt:1-4](), [.gitmodules:1-15]()

## Project Structure and Components

The N64Recomp project is organized into multiple components, each with specific responsibilities:

| Component | Type | Purpose | Dependencies |
|-----------|------|---------|--------------|
| `N64Recomp` | Library | Core recompilation functionality | SymbolLists, fmt, rabbitizer, tomlplusplus |
| `N64RecompElf` | Library | ELF file parsing | fmt |
| `N64RecompCLI` | Executable | Command-line interface | N64Recomp, N64RecompElf |
| `RSPRecomp` | Executable | RSP microcode recompiler | fmt, rabbitizer, tomlplusplus |
| `RecompModTool` | Executable | Tool for mod creation | fmt, tomlplusplus, N64RecompElf |
| `OfflineModRecomp` | Executable | Offline mod recompiler | N64Recomp |
| `LiveRecomp` | Library | JIT recompilation | N64Recomp, sljit |
| `SymbolLists` | Library | Symbol management | None |

```mermaid
classDiagram
    class N64Recomp {
        +analysis.cpp
        +operations.cpp
        +cgenerator.cpp
        +recompilation.cpp
        +mod_symbols.cpp
    }
    
    class N64RecompElf {
        +elf.cpp
        +symbol_lists.cpp
    }
    
    class N64RecompCLI {
        +config.cpp
        +main.cpp
    }
    
    class RSPRecomp {
        +rsp_recomp.cpp
    }
    
    class RecompModTool {
        +config.cpp
        +mod_symbols.cpp
        +main.cpp
    }
    
    class OfflineModRecomp {
        +config.cpp
        +main.cpp
    }
    
    class LiveRecomp {
        +live_generator.cpp
        +sljitLir.c
    }
    
    class SymbolLists {
        +symbol_lists.cpp
    }
    
    class Dependencies {
        +rabbitizer
        +ELFIO
        +fmt
        +tomlplusplus
        +sljit
    }
    
    N64RecompCLI --> N64Recomp : uses
    N64RecompCLI --> N64RecompElf : uses
    RecompModTool --> N64RecompElf : uses
    OfflineModRecomp --> N64Recomp : uses
    LiveRecomp --> N64Recomp : uses
    LiveRecomp --> Dependencies : uses sljit
    N64Recomp --> SymbolLists : uses
    N64Recomp --> Dependencies : uses rabbitizer, fmt, tomlplusplus
    N64RecompElf --> Dependencies : uses fmt, ELFIO
    RSPRecomp --> Dependencies : uses fmt, rabbitizer, tomlplusplus
```

Sources: [CMakeLists.txt:78-195]()

## Dependency Management

N64Recomp uses Git submodules to manage external dependencies. This approach ensures consistent versions of dependencies across all development environments and deployments.

### Core Dependencies

1. **rabbitizer**: A MIPS instruction library used for parsing and analyzing N64 assembly code
2. **ELFIO**: A C++ library for reading and generating ELF files
3. **fmt**: A modern formatting library for C++
4. **tomlplusplus**: A TOML parser and serializer for C++
5. **sljit**: A stack-less Just-In-Time compiler used by the LiveRecomp component

The dependencies are declared in `.gitmodules` and integrated into the build system through CMake:

```mermaid
flowchart TD
    subgraph "Dependency Management"
        Submodules[".gitmodules
        Git Submodule Declarations"] --> Init["git submodule init/update
        Fetches dependency code"]
        Init --> CMakeIntegration["CMake Integration
        add_subdirectory()/target_link_libraries()"]
    end
    
    subgraph "Library Integration"
        CMakeIntegration --> Rabbitizer["rabbitizer Library
        MIPS instruction handling"]
        CMakeIntegration --> FMT["fmt Library
        String formatting"]
        CMakeIntegration --> TOML["tomlplusplus Library
        Configuration parsing"]
        CMakeIntegration --> ELFIO["ELFIO Library
        ELF file parsing"]
        CMakeIntegration --> SLJIT["sljit Library
        JIT compilation"]
    end
    
    subgraph "Project Components"
        Rabbitizer --> N64Recomp["N64Recomp Core Library"]
        FMT --> N64Recomp
        FMT --> N64RecompElf["N64RecompElf Library"]
        TOML --> N64Recomp
        ELFIO --> N64RecompElf
        SLJIT --> LiveRecomp["LiveRecomp Library"]
    end
```

Sources: [.gitmodules:1-15](), [CMakeLists.txt:8-62]()

## Build Configuration

The build system supports multiple build configurations and platforms, controlled through CMake:

### Build Types

- **Debug**: Includes debug symbols and minimal optimization, useful for development and debugging
- **Release**: Optimized build for production use, with debug symbols stripped

### Platform Support

The build system supports multiple platforms:
- Linux (x86_64 and ARM64)
- Windows (x86_64)
- macOS (Intel and Apple Silicon)

### Compiler Requirements

- C17 standard for C code
- C++20 standard for C++ code
- Standard-compliant compilers (GCC, Clang, MSVC)

Sources: [CMakeLists.txt:1-4](), [.github/workflows/validate.yml:14-18]()

## CI/CD Pipeline

N64Recomp uses GitHub Actions for continuous integration and validation of the codebase. The pipeline ensures that all changes can be built successfully across different platforms and configurations.

```mermaid
flowchart TD
    subgraph "GitHub Events"
        Push["Push to main branch"] --> Trigger
        PR["Pull Request opened/updated"] --> Trigger
        Trigger["Workflow Trigger
        (.github/workflows/validate.yml)"] --> Matrix
    end
    
    subgraph "Build Matrix"
        Matrix["Build Matrix Configuration
        - OS: Ubuntu, Windows, macOS
        - Arch: x64, ARM64
        - Type: Debug, Release"] --> Jobs
        Jobs["Job Creation
        10 separate build jobs"] --> Checkout
    end
    
    subgraph "Job Steps"
        Checkout["Checkout Code with Submodules"] --> Cache
        Cache["Configure ccache
        (speeds up builds)"] --> InstallDeps
        InstallDeps["Install Dependencies
        (ninja, etc)"] --> Configure
        Configure["CMake Configuration"] --> Build
        Build["Build N64Recomp"] --> Results
    end
    
    Results["Build Results"] --> Notification["Status Notification
    Success/Failure"]
```

### Build Matrix

The CI/CD pipeline uses a build matrix to test multiple configurations:

- **Operating Systems**:
  - Ubuntu Latest (x64)
  - Windows Latest (x64)
  - macOS 13 (Intel/x64)
  - macOS 14 (Apple Silicon/ARM64)
  - Ubuntu 22.04 (ARM64 via Blaze)

- **Build Types**:
  - Debug
  - Release

This matrix ensures the code builds correctly across all supported environments.

### Build Acceleration

The CI/CD pipeline uses ccache to speed up builds by caching compiled objects between runs:

1. The ccache configuration is unique per platform and build type
2. Cache hits significantly reduce build times for subsequent runs
3. The cache is shared across builds of the same branch

Sources: [.github/workflows/validate.yml:1-66]()

## Building the Project Locally

To build N64Recomp locally, follow these general steps:

1. **Clone the repository with submodules**:
   ```
   git clone --recursive https://github.com/N64Recomp/N64Recomp.git
   ```

2. **Create a build directory**:
   ```
   cd N64Recomp
   mkdir build
   cd build
   ```

3. **Configure with CMake**:
   ```
   cmake .. -DCMAKE_BUILD_TYPE=Release
   ```

4. **Build the project**:
   ```
   cmake --build . --config Release
   ```

### Platform-Specific Considerations

#### Windows
- Visual Studio or Ninja generator is recommended
- MSVC compiler is required for best compatibility

#### Linux
- GCC or Clang compilers are supported
- Install dependencies: `ninja-build`, etc.

#### macOS
- Clang compiler is used by default
- Install dependencies with Homebrew: `brew install ninja`

Sources: [.github/workflows/validate.yml:29-45]()

## Ignored Files and Build Artifacts

The repository's `.gitignore` configuration excludes various files to keep the repository clean:

- Build outputs (`build/`, `Debug/`, `Release/`, etc.)
- Compiled binaries (`.exe`, `.o`, etc.)
- IDE-specific files (`.vscode/`, `.vs/`, etc.)
- Input/output files (`.elf`, `.z64`, etc.)
- User-specific configuration files

This ensures that only source code and build configuration files are tracked in version control.

Sources: [.gitignore:1-51]()