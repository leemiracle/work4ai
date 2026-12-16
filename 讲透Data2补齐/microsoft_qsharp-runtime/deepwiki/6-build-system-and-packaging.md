<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/qsharp-runtime · page 6 Build System and Packaging · fetched 2026-11-22 -->

# Build System and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [bootstrap.ps1](bootstrap.ps1)
- [build/build.ps1](build/build.ps1)
- [build/ci-codecheck.yml](build/ci-codecheck.yml)
- [build/ci.yml](build/ci.yml)
- [build/pack.ps1](build/pack.ps1)
- [build/set-env.ps1](build/set-env.ps1)
- [build/test.ps1](build/test.ps1)
- [src/Qir/Runtime/prerequisites.ps1](src/Qir/Runtime/prerequisites.ps1)
- [src/Qir/Samples/StandaloneInputReference/qir-driver.cpp](src/Qir/Samples/StandaloneInputReference/qir-driver.cpp)
- [src/Qir/Tests/QIR-static/qir-driver.cpp](src/Qir/Tests/QIR-static/qir-driver.cpp)
- [src/Qir/check-sources-formatted.ps1](src/Qir/check-sources-formatted.ps1)
- [src/Qir/qir-utils.ps1](src/Qir/qir-utils.ps1)
- [src/Simulation/Native/build-native-simulator.ps1](src/Simulation/Native/build-native-simulator.ps1)
- [src/Simulation/Native/prerequisites.ps1](src/Simulation/Native/prerequisites.ps1)
- [src/Simulation/NativeSparseSimulator/build.ps1](src/Simulation/NativeSparseSimulator/build.ps1)
- [src/Simulation/qdk_sim_rs/Cargo.toml](src/Simulation/qdk_sim_rs/Cargo.toml)
- [src/Simulation/qdk_sim_rs/prerequisites.ps1](src/Simulation/qdk_sim_rs/prerequisites.ps1)
- [src/Simulation/qdk_sim_rs/test-qdk-sim-rs.ps1](src/Simulation/qdk_sim_rs/test-qdk-sim-rs.ps1)

</details>



This document covers the build infrastructure, cross-platform compilation, and package distribution system for the Microsoft Quantum Development Kit. It explains how native libraries, .NET assemblies, and Python packages are built and packaged for distribution across Windows, Linux, and macOS platforms.

For information about testing infrastructure and validation, see [Testing Infrastructure](#5). For details about specific simulator implementations, see [Quantum Simulators](#2).

## Build Architecture Overview

The build system consists of a multi-layered PowerShell-based orchestration that coordinates compilation of native C++ libraries, .NET assemblies, and Rust crates across multiple platforms.

### Build Orchestration Flow

```mermaid
flowchart TD
    bootstrap["bootstrap.ps1<br/>Main Entry Point"] --> setenv["build/set-env.ps1<br/>Environment Setup"]
    bootstrap --> prereq["Prerequisites Installation"]
    
    prereq --> qirprereq["src/Qir/Runtime/prerequisites.ps1<br/>QIR Runtime Tools"]
    prereq --> nativeprereq["src/Simulation/Native/prerequisites.ps1<br/>Native Simulator Tools"]
    prereq --> rustprereq["src/Simulation/qdk_sim_rs/prerequisites.ps1<br/>Rust Toolchain"]
    
    setenv --> buildsys["build/build.ps1<br/>Main Build Script"]
    
    buildsys --> qirbuild["QIR Standard Library<br/>CMake + Clang"]
    buildsys --> nativebuild["Native Simulators<br/>CMake + Clang"]
    buildsys --> rustbuild["Experimental Simulators<br/>Cargo"]
    buildsys --> dotnetbuild["Simulation.sln<br/>dotnet build"]
    
    nativebuild --> packscript["build/pack.ps1<br/>Package Creation"]
    dotnetbuild --> packscript
    rustbuild --> packscript
    
    packscript --> nugets["NuGet Packages<br/>.nupkg files"]
    packscript --> wheels["Python Wheels<br/>.whl files"]
```

Sources: [bootstrap.ps1:1-54](), [build/build.ps1:1-105](), [build/pack.ps1:1-198]()

### Environment Configuration System

The `set-env.ps1` script establishes a standardized environment for all build operations, setting up output directories and platform-specific variables.

| Environment Variable | Purpose | Default Value |
|---------------------|---------|---------------|
| `BUILD_CONFIGURATION` | Build configuration | `Debug` |
| `BUILD_VERBOSITY` | MSBuild verbosity | `m` (minimal) |
| `NUGET_OUTDIR` | NuGet package output | `drops/nugets` |
| `WHEEL_OUTDIR` | Python wheel output | `drops/wheels` |
| `QIR_DROPS` | QIR runtime binaries | `src/Qir/drops` |
| `NATIVE_SIMULATOR` | Native simulator path | `src/Simulation/Native/build/drop` |

Sources: [build/set-env.ps1:10-43]()

## Prerequisites and Tool Management

### Cross-Platform Tool Installation

The build system automatically installs required tools through platform-specific package managers:

```mermaid
flowchart LR
    subgraph Windows["Windows (Chocolatey)"]
        wintools["choco install llvm ninja cmake<br/>LLVM 16.0.6"]
    end
    
    subgraph macOS["macOS (Homebrew)"]
        mactools["brew install llvm@16 ninja<br/>brew install clang-format@16"]
    end
    
    subgraph Linux["Linux (apt)"]
        linuxtools["apt install clang-16 ninja-build<br/>apt install clang-tidy-16"]
    end
    
    rustinstall["Rust Installation<br/>rustup toolchain nightly"]
    
    wintools --> rustinstall
    mactools --> rustinstall
    linuxtools --> rustinstall
```

Sources: [src/Qir/Runtime/prerequisites.ps1:9-58](), [src/Simulation/Native/prerequisites.ps1:6-51]()

### Rust Toolchain Configuration

For experimental simulators and QIR components, specific Rust toolchain versions are installed:

- Nightly toolchain: `nightly-2022-08-01`
- Components: `rustfmt`, `clippy`, `llvm-tools-preview`
- Target support for cross-compilation

Sources: [src/Simulation/qdk_sim_rs/prerequisites.ps1:23-24](), [src/Qir/Runtime/prerequisites.ps1:77-84]()

## Cross-Platform Compilation

### CMake Build Configuration

Native components use CMake with Ninja generator for consistent cross-platform builds:

```mermaid
flowchart TD
    cmakeconfig["CMake Configuration"] --> compilerselection{"Platform Detection"}
    
    compilerselection -->|Windows| windowscompiler["CMAKE_C_COMPILER=clang.exe<br/>CMAKE_CXX_COMPILER=clang++.exe"]
    compilerselection -->|Linux| linuxcompiler["CMAKE_C_COMPILER=clang-16<br/>CMAKE_CXX_COMPILER=clang++-16<br/>CMAKE_CXX_CLANG_TIDY=clang-tidy-16"]
    compilerselection -->|macOS| maccompiler["Default AppleClang<br/>No explicit compiler override"]
    
    windowscompiler --> buildconfig["cmake -G Ninja<br/>-D BUILD_SHARED_LIBS:BOOL=1<br/>-D CMAKE_BUILD_TYPE"]
    linuxcompiler --> buildconfig
    maccompiler --> buildconfig
    
    buildconfig --> sanitizers["Debug Sanitizer Flags<br/>-fsanitize=address,undefined"]
    buildconfig --> install["cmake --build . --target install"]
```

Sources: [src/Qir/qir-utils.ps1:42-68](), [src/Simulation/Native/build-native-simulator.ps1:54-89]()

### Native Library Build Process

The native simulator build process handles platform-specific library naming and dependency management:

| Platform | Library Extension | Runtime Dependencies |
|----------|------------------|---------------------|
| Windows | `.dll`, `.lib` | MSVC Runtime |
| Linux | `.so` | glibc 2.31+ (Ubuntu 20.04) |
| macOS | `.dylib` | OpenMP via Homebrew |

The build system copies native libraries to standardized platform directories for packaging:

- `src/Simulation/Native/win10/` - Windows binaries
- `src/Simulation/Native/linux/` - Linux binaries  
- `src/Simulation/Native/osx/` - macOS binaries

Sources: [build/pack.ps1:12-55](), [src/Simulation/Native/build-native-simulator.ps1:91-95]()

## Package Creation and Distribution

### NuGet Package Structure

The packaging system creates both regular and symbol packages for .NET components:

```mermaid
flowchart TD
    dotnetpack["Pack-Dotnet Function"] --> projects["C# Project Files"]
    nugetpack["Pack-One Function"] --> nuspecs["NuSpec Files"]
    
    projects --> corepackages["Core Runtime Packages<br/>Microsoft.Quantum.Runtime.Core<br/>Microsoft.Azure.Quantum.Client<br/>Microsoft.Quantum.EntryPointDriver"]
    
    nuspecs --> simpackage["Microsoft.Quantum.Simulators<br/>Contains native binaries"]
    
    corepackages --> nugetout["$Env:NUGET_OUTDIR<br/>.nupkg + .snupkg files"]
    simpackage --> nugetout
    
    nugetout --> versioning["Version: $Env:NUGET_VERSION<br/>Assembly: $Env:ASSEMBLY_VERSION"]
```

Sources: [build/pack.ps1:89-126](), [build/pack.ps1:175-192]()

### Key NuGet Packages Created

The build system produces the following primary packages:

- `Microsoft.Quantum.Runtime.Core` - Core runtime infrastructure
- `Microsoft.Quantum.Simulators` - Contains native simulation libraries
- `Microsoft.Azure.Quantum.Client` - Azure Quantum integration
- `Microsoft.Quantum.EntryPointDriver` - Command-line execution
- `Microsoft.Quantum.Xunit` - Testing framework

Sources: [build/pack.ps1:175-187]()

### Python Wheel Distribution

Rust-based simulators are packaged as Python wheels using the `Pack-Wheel` function:

```python
# Wheel packaging process
pip wheel --wheel-dir $OutPath .
```

The Cargo configuration supports multiple output formats:

- `crate-type = ["rlib", "staticlib", "cdylib"]` for Rust consumption
- Python bindings via PyO3 when `python` feature is enabled
- WebAssembly support when `wasm` feature is enabled

Sources: [build/pack.ps1:153-172](), [src/Simulation/qdk_sim_rs/Cargo.toml:34-54]()

## CI/CD Integration

### Azure Pipelines Configuration

The build system integrates with Azure DevOps through YAML pipeline definitions:

```mermaid
flowchart LR
    trigger["PR Triggers<br/>main, feature/*, release/*"] --> matrix["Build Matrix"]
    
    matrix --> platforms["ubuntu-20.04<br/>macOS-latest<br/>windows-latest"]
    
    platforms --> steps["build/steps.yml<br/>Shared Build Steps"]
    
    steps --> componentgov["Component Governance<br/>Dependency Scanning"]
    
    subgraph "Environment Variables"
        civar["CI=true"]
        buildvar["Build.Major/Minor"]
        dropsvar["Drops.Dir"]
    end
    
    platforms --> civar
```

Sources: [build/ci.yml:19-54](), [build/ci-codecheck.yml:19-44]()

### Build Conditionals

The build system uses environment variables to control which components are built:

- `ENABLE_NATIVE` - Controls native simulator compilation
- `ENABLE_QIRRUNTIME` - Controls QIR runtime compilation  
- `ENABLE_EXPERIMENTALSIM` - Controls experimental Rust simulators

These flags allow for selective builds in CI environments where certain toolchains may not be available.

Sources: [build/build.ps1:11-58](), [bootstrap.ps1:17-49]()

### Version Management

Package versions are controlled through environment variables set by the CI system:

- `NUGET_VERSION` - NuGet package version (e.g., "0.0.1-alpha")
- `ASSEMBLY_VERSION` - .NET assembly version
- `PYTHON_VERSION` - Python package version with alpha suffix

The pack script can force prerelease versions for internal tools by modifying the version string to append "-alpha".

Sources: [build/pack.ps1:67-71](), [build/pack.ps1:104-108](), [build/set-env.ps1:10-15]()

---

