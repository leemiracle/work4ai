# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [build/steps-codecheck.yml](build/steps-codecheck.yml)
- [build/steps-init.yml](build/steps-init.yml)
- [global.json](global.json)
- [src/Azure/Azure.Quantum.Client/Microsoft.Azure.Quantum.Client.csproj](src/Azure/Azure.Quantum.Client/Microsoft.Azure.Quantum.Client.csproj)
- [src/Qir/Common/cmake/qir_cmake_include.cmake](src/Qir/Common/cmake/qir_cmake_include.cmake)
- [src/Qir/Samples/CMakeLists.txt](src/Qir/Samples/CMakeLists.txt)
- [src/Qir/Tests/CMakeLists.txt](src/Qir/Tests/CMakeLists.txt)
- [src/Qir/Tools/Microsoft.Quantum.Qir.Runtime.Tools.csproj](src/Qir/Tools/Microsoft.Quantum.Qir.Runtime.Tools.csproj)
- [src/Simulation/AutoSubstitution/Microsoft.Quantum.AutoSubstitution.csproj](src/Simulation/AutoSubstitution/Microsoft.Quantum.AutoSubstitution.csproj)
- [src/Simulation/EntryPointDriver.Tests/Tests.Microsoft.Quantum.EntryPointDriver.fsproj](src/Simulation/EntryPointDriver.Tests/Tests.Microsoft.Quantum.EntryPointDriver.fsproj)
- [src/Simulation/Native/CMakeLists.txt](src/Simulation/Native/CMakeLists.txt)
- [src/Simulation/Native/src/CMakeLists.txt](src/Simulation/Native/src/CMakeLists.txt)
- [src/Simulation/Native/src/simulator/CMakeLists.txt](src/Simulation/Native/src/simulator/CMakeLists.txt)
- [src/Simulation/QSharpFoundation.Tests/Tests.Microsoft.Quantum.QSharp.Foundation.csproj](src/Simulation/QSharpFoundation.Tests/Tests.Microsoft.Quantum.QSharp.Foundation.csproj)
- [src/Simulation/Simulators.Tests/Circuits/Arrays.qs](src/Simulation/Simulators.Tests/Circuits/Arrays.qs)
- [src/Xunit/Microsoft.Quantum.Xunit.nuspec](src/Xunit/Microsoft.Quantum.Xunit.nuspec)

</details>



This document provides a comprehensive overview of the Microsoft Quantum Development Kit (QDK) runtime repository, which contains the core libraries, simulators, and tools necessary for creating and executing quantum applications using Q#. The repository focuses on quantum simulation capabilities, Azure Quantum cloud integration, and the Quantum Intermediate Representation (QIR) execution system.

**Note**: This repository represents the "Classic QDK" and has been deprecated in favor of the Modern QDK available at [Microsoft/qsharp](https://github.com/microsoft/qsharp). For current development, refer to the Modern QDK documentation.

For specific implementation details of individual simulators, see [Quantum Simulators](#2). For QIR-specific functionality, see [QIR System](#3). For Azure cloud integration capabilities, see [Azure Quantum Integration](#4).

## Repository Structure and Core Components

The QDK runtime repository is organized into three primary directories that contain the essential runtime components for quantum development:

- **Azure/**: Client libraries for Azure Quantum cloud services and job management
- **Simulation/**: Core Q# simulation infrastructure including multiple simulator implementations
- **Xunit/**: Testing framework specifically designed for Q# quantum programs

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Development Tools"
        EPD["EntryPointDriver<br/>CLI Interface"]
        XUNIT["Microsoft.Quantum.Xunit<br/>Testing Framework"]
        AUTO["AutoSubstitution<br/>Code Optimization"]
    end
    
    subgraph "Simulation Layer"
        QS["QuantumSimulator<br/>Full State Vector"]
        SS["SparseSimulator<br/>Memory Optimized"]
        TS["ToffoliSimulator<br/>Classical Logic"]
        TRACE["QCTraceSimulator<br/>Resource Analysis"]
    end
    
    subgraph "Runtime Core"
        CORE["Microsoft.Quantum.Runtime.Core<br/>Base Runtime"]
        QM["QubitManager<br/>Resource Management"]
        NATIVE["Microsoft.Quantum.Simulator.Runtime<br/>Native C++ Backend"]
    end
    
    subgraph "QIR Ecosystem"
        QIRRT["QIR Runtime<br/>Intermediate Representation"]
        QIRTOOLS["Microsoft.Quantum.Qir.Runtime.Tools<br/>Compilation Tools"]
    end
    
    subgraph "Cloud Integration"
        AZURE["Microsoft.Azure.Quantum.Client<br/>Cloud Services"]
        WORKSPACE["Workspace Management<br/>Job Lifecycle"]
    end
    
    EPD --> QS
    EPD --> AZURE
    XUNIT --> QS
    XUNIT --> SS
    XUNIT --> TS
    XUNIT --> TRACE
    
    QS --> CORE
    SS --> CORE
    TS --> CORE
    TRACE --> CORE
    
    CORE --> QM
    CORE --> NATIVE
    
    QIRTOOLS --> QIRRT
    QIRRT --> NATIVE
    
    AZURE --> WORKSPACE
```

**Sources**: [README.md:13-18](), [src/Azure/Azure.Quantum.Client/Microsoft.Azure.Quantum.Client.csproj:1-50](), [src/Simulation/EntryPointDriver.Tests/Tests.Microsoft.Quantum.EntryPointDriver.fsproj:1-34](), [src/Xunit/Microsoft.Quantum.Xunit.nuspec:1-32]()

## Core Runtime and Simulation Infrastructure

The simulation infrastructure represents the heart of the QDK runtime, providing multiple quantum simulation backends optimized for different use cases. The system implements a layered architecture where high-level Q# operations are translated through the runtime core to native implementations.

### Simulator Implementation Architecture

```mermaid
graph TB
    subgraph "Q# Program Layer"
        QSHARP["Q# Source Files<br/>*.qs Operations"]
        TESTS["Q# Test Cases<br/>@Test Attributes"]
    end
    
    subgraph "Simulation Interface"
        SIMBASE["SimulatorBase<br/>Common Interface"]
        IQUANTUM["IQuantumProcessor<br/>Gate Operations"]
        METADATA["RuntimeMetadata<br/>Operation Tracking"]
    end
    
    subgraph "Simulator Implementations"
        QUANTUMSIM["QuantumSimulator<br/>Full State Vector<br/>src/Simulation/Simulators"]
        SPARSESIM["SparseSimulator<br/>Sparse State Representation<br/>src/Simulation/Simulators"]
        TOFFOLISIM["ToffoliSimulator<br/>Boolean Logic Tracking<br/>src/Simulation/Simulators"]
        TRACESIM["QCTraceSimulator<br/>Resource Estimation<br/>src/Simulation/QCTraceSimulator"]
    end
    
    subgraph "Native Backend"
        RUNTIME["Microsoft.Quantum.Simulator.Runtime<br/>src/Simulation/Native/src"]
        AVX["AVX Optimizations<br/>SIMD Instructions"]
        OPENMP["OpenMP Parallelization<br/>Multi-threading"]
    end
    
    QSHARP --> SIMBASE
    TESTS --> SIMBASE
    
    SIMBASE --> IQUANTUM
    SIMBASE --> METADATA
    
    SIMBASE --> QUANTUMSIM
    SIMBASE --> SPARSESIM
    SIMBASE --> TOFFOLISIM
    SIMBASE --> TRACESIM
    
    QUANTUMSIM --> RUNTIME
    SPARSESIM --> RUNTIME
    
    RUNTIME --> AVX
    RUNTIME --> OPENMP
```

**Sources**: [src/Simulation/Native/CMakeLists.txt:30-91](), [src/Simulation/Native/src/CMakeLists.txt:16-79](), [src/Simulation/Simulators.Tests/Circuits/Arrays.qs:29-48]()

## QIR (Quantum Intermediate Representation) System

The QIR system provides a platform-independent intermediate representation for quantum programs, enabling cross-platform execution and integration with various quantum backends. This system bridges Q# source code to native execution through LLVM-based compilation.

### QIR Compilation and Execution Pipeline

```mermaid
graph LR
    subgraph "Source and Compilation"
        QSOURCE["Q# Source Programs<br/>*.qs files"]
        AUTOSUBST["AutoSubstitution<br/>Code Transformations<br/>Microsoft.Quantum.AutoSubstitution"]
        QIRGEN["QIR Generation<br/>LLVM Bitcode"]
    end
    
    subgraph "QIR Runtime Infrastructure"
        QIRRUNTIME["QIR Runtime Libraries<br/>Microsoft.Quantum.Qir.Runtime.Tools"]
        QIRSTDLIB["QIR Standard Library<br/>Quantum Operations"]
        NATIVESIM["Native Simulator Integration<br/>Microsoft.Quantum.Simulator.Runtime"]
    end
    
    subgraph "Execution Targets"
        LOCALSIM["Local Simulation<br/>Native C++ Backend"]
        AZURECLOUD["Azure Quantum<br/>Cloud Execution"]
        HARDWARE["Quantum Hardware<br/>Multiple Providers"]
    end
    
    subgraph "Development Tools"
        QIRCLI["QIR Command Line Tools<br/>qir-cli"]
        QIRTESTS["QIR Test Suite<br/>src/Qir/Tests"]
        QIRSAMPLES["QIR Samples<br/>src/Qir/Samples"]
    end
    
    QSOURCE --> AUTOSUBST
    AUTOSUBST --> QIRGEN
    QIRGEN --> QIRRUNTIME
    
    QIRRUNTIME --> QIRSTDLIB
    QIRSTDLIB --> NATIVESIM
    
    NATIVESIM --> LOCALSIM
    QIRRUNTIME --> AZURECLOUD
    AZURECLOUD --> HARDWARE
    
    QIRCLI --> QIRRUNTIME
    QIRTESTS --> QIRRUNTIME
    QIRSAMPLES --> QIRRUNTIME
```

**Sources**: [src/Qir/Tools/Microsoft.Quantum.Qir.Runtime.Tools.csproj:1-51](), [src/Simulation/AutoSubstitution/Microsoft.Quantum.AutoSubstitution.csproj:1-42](), [src/Qir/Tests/CMakeLists.txt:1-36](), [src/Qir/Samples/CMakeLists.txt:1-33]()

## Testing and Development Infrastructure

The repository includes a comprehensive testing framework specifically designed for quantum programs, enabling unit testing of quantum operations and validation across different simulation backends.

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| `Microsoft.Quantum.Xunit` | Q# testing framework with xUnit integration | [src/Xunit/Microsoft.Quantum.Xunit.nuspec]() |
| Test Projects | Validation suites for simulators and operations | [src/Simulation/QSharpFoundation.Tests/]() |
| QIR Tests | QIR compilation and execution validation | [src/Qir/Tests/]() |
| Native Tests | C++ simulator unit tests | [src/Simulation/Native/src/simulator/]() |

**Sources**: [src/Xunit/Microsoft.Quantum.Xunit.nuspec:15-26](), [src/Simulation/QSharpFoundation.Tests/Tests.Microsoft.Quantum.QSharp.Foundation.csproj:1-21](), [src/Simulation/Native/src/simulator/CMakeLists.txt:20-41]()

## Build System and Cross-Platform Support

The repository employs a multi-layered build system supporting Windows, macOS, and Linux platforms through PowerShell scripts, CMake for native components, and MSBuild for .NET assemblies.

### Build Process Flow

```mermaid
graph TB
    subgraph "Entry Points"
        BOOTSTRAP["bootstrap.ps1<br/>Main Build Entry"]
        BUILD["build.ps1<br/>Compilation"]
        TEST["test.ps1<br/>Test Execution"]
    end
    
    subgraph "Build Tools"
        DOTNET[".NET 6.0 SDK<br/>Managed Code"]
        CMAKE["CMake 3.20+<br/>Native Components"]
        PWSH["PowerShell<br/>Cross-platform Scripts"]
        RUST["Rust Toolchain<br/>QIR Components"]
    end
    
    subgraph "Build Outputs"
        NUGET["NuGet Packages<br/>Distribution"]
        NATIVE["Native Libraries<br/>Microsoft.Quantum.Simulator.Runtime"]
        MANAGED["Managed Assemblies<br/>.NET Components"]
        QIRLIBS["QIR Libraries<br/>Standard Library"]
    end
    
    subgraph "Platform-Specific"
        WINDOWS["Windows<br/>Visual Studio 2022<br/>MSVC + Spectre"]
        MACOS["macOS<br/>Homebrew + LLVM<br/>OpenMP"]
        LINUX["Linux/WSL<br/>apt packages<br/>libomp-dev"]
    end
    
    BOOTSTRAP --> DOTNET
    BOOTSTRAP --> CMAKE
    BOOTSTRAP --> PWSH
    BOOTSTRAP --> RUST
    
    DOTNET --> MANAGED
    CMAKE --> NATIVE
    RUST --> QIRLIBS
    
    MANAGED --> NUGET
    NATIVE --> NUGET
    QIRLIBS --> NUGET
    
    CMAKE --> WINDOWS
    CMAKE --> MACOS
    CMAKE --> LINUX
```

**Sources**: [README.md:41-129](), [global.json:1-5](), [src/Simulation/Native/CMakeLists.txt:4-91](), [build/steps-init.yml:17-47](), [build/steps-codecheck.yml:11-61]()

## Azure Quantum Cloud Integration

The Azure Quantum integration enables seamless submission and execution of quantum programs on cloud-based quantum hardware and simulators through the Azure Quantum service.

**Sources**: [src/Azure/Azure.Quantum.Client/Microsoft.Azure.Quantum.Client.csproj:8-18](), [src/Simulation/EntryPointDriver.Tests/Tests.Microsoft.Quantum.EntryPointDriver.fsproj:29-33]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Simulation.sln](Simulation.sln)
- [build/steps-codecheck.yml](build/steps-codecheck.yml)
- [build/steps-init.yml](build/steps-init.yml)
- [global.json](global.json)
- [src/Azure/Azure.Quantum.Client/Microsoft.Azure.Quantum.Client.csproj](src/Azure/Azure.Quantum.Client/Microsoft.Azure.Quantum.Client.csproj)
- [src/Qir/Tools/Microsoft.Quantum.Qir.Runtime.Tools.csproj](src/Qir/Tools/Microsoft.Quantum.Qir.Runtime.Tools.csproj)
- [src/Simulation/AutoSubstitution/Microsoft.Quantum.AutoSubstitution.csproj](src/Simulation/AutoSubstitution/Microsoft.Quantum.AutoSubstitution.csproj)
- [src/Simulation/EntryPointDriver.Tests/Tests.Microsoft.Quantum.EntryPointDriver.fsproj](src/Simulation/EntryPointDriver.Tests/Tests.Microsoft.Quantum.EntryPointDriver.fsproj)
- [src/Simulation/QSharpFoundation.Tests/Tests.Microsoft.Quantum.QSharp.Foundation.csproj](src/Simulation/QSharpFoundation.Tests/Tests.Microsoft.Quantum.QSharp.Foundation.csproj)
- [src/Simulation/Simulators.Tests/Circuits/Arrays.qs](src/Simulation/Simulators.Tests/Circuits/Arrays.qs)
- [src/Xunit/Microsoft.Quantum.Xunit.nuspec](src/Xunit/Microsoft.Quantum.Xunit.nuspec)

</details>



This document provides a high-level overview of the Microsoft Quantum Development Kit runtime system architecture, covering the major components and their interactions. The system encompasses quantum simulators, QIR (Quantum Intermediate Representation) infrastructure, Azure Quantum cloud integration, and comprehensive testing frameworks.

For information about specific simulator implementations, see [Quantum Simulators](#2). For details about Azure cloud integration, see [Azure Quantum Integration](#4). For testing methodologies, see [Testing Infrastructure](#5).

## Architecture Overview

The Quantum Development Kit is organized into several interconnected layers that work together to provide a complete quantum development and execution environment:

### High-Level System Components

```mermaid
graph TB
    subgraph "Development Layer"
        EPD["EntryPointDriver"]
        AUTO["AutoSubstitution"]
        XUNIT["Microsoft.Quantum.Xunit"]
    end
    
    subgraph "Simulation Layer"
        QS["QuantumSimulator"]
        SS["SparseSimulator"]
        TS["ToffoliSimulator"]
        TRACE["QCTraceSimulator"]
    end
    
    subgraph "Runtime Core"
        CORE["Microsoft.Quantum.Runtime.Core"]
        QM["QubitManager"]
        NATIVE["Native Libraries"]
    end
    
    subgraph "QIR System"
        QIRRT["QIR Runtime"]
        QIRTOOLS["Microsoft.Quantum.Qir.Runtime.Tools"]
        QIRCLI["Microsoft.Quantum.Qir.CommandLineTool"]
    end
    
    subgraph "Cloud Integration"
        AZURE["Microsoft.Azure.Quantum.Client"]
        WORKSPACE["Workspace Management"]
    end
    
    EPD --> QS
    EPD --> AZURE
    XUNIT --> QS
    XUNIT --> SS
    XUNIT --> TS
    XUNIT --> TRACE
    
    QS --> CORE
    SS --> CORE
    TS --> CORE
    TRACE --> CORE
    
    CORE --> QM
    CORE --> NATIVE
    
    QIRTOOLS --> QIRRT
    QIRCLI --> QIRRT
    
    AZURE --> WORKSPACE
```

Sources: [Simulation.sln:1-238](), [src/Xunit/Microsoft.Quantum.Xunit.nuspec:1-32](), [src/Azure/Azure.Quantum.Client/Microsoft.Azure.Quantum.Client.csproj:1-50]()

## Core Runtime System

The runtime foundation is built around `Microsoft.Quantum.Runtime.Core`, which provides the fundamental abstractions for quantum computation:

### Runtime Component Relationships

```mermaid
graph TB
    subgraph "Runtime Core Components"
        CORE["Microsoft.Quantum.Runtime.Core"]
        QM["QubitManager"]
        METADATA["RuntimeMetadata"]
        SIMBASE["SimulatorBase"]
    end
    
    subgraph "Simulator Implementations"
        QS["QuantumSimulator"]
        SS["SparseSimulator"] 
        TS["ToffoliSimulator"]
        TRACE["QCTraceSimulator"]
    end
    
    subgraph "Native Performance Layer"
        NATIVE["Microsoft.Quantum.Simulator.Runtime"]
        AVX["AVX Optimizations"]
        OPENMP["OpenMP Parallelization"]
    end
    
    CORE --> QM
    CORE --> METADATA
    CORE --> SIMBASE
    
    SIMBASE --> QS
    SIMBASE --> SS
    SIMBASE --> TS
    SIMBASE --> TRACE
    
    QS --> NATIVE
    SS --> NATIVE
    NATIVE --> AVX
    NATIVE --> OPENMP
```

The `QubitManager` handles quantum resource allocation and lifecycle management across all simulator implementations. Each simulator extends `SimulatorBase` which provides common interfaces for quantum operations and state management.

Sources: [Simulation.sln:6-13](), [src/Simulation/Simulators.Tests/Circuits/Arrays.qs:98-102]()

## QIR Toolchain Architecture

The Quantum Intermediate Representation (QIR) system enables cross-platform quantum program execution:

### QIR Processing Pipeline

```mermaid
graph LR
    subgraph "Source & Compilation"
        QSHARP["Q# Source Code"]
        COMPILER["Q# Compiler"]
        AUTO_SUB["AutoSubstitution"]
    end
    
    subgraph "QIR Runtime Infrastructure"
        TOOLS["Microsoft.Quantum.Qir.Runtime.Tools"]
        CLI["Microsoft.Quantum.Qir.CommandLineTool"] 
        RUNTIME["QIR Runtime Libraries"]
    end
    
    subgraph "Execution Targets"
        LOCAL["Native Simulators"]
        AZURE_QS["Azure Quantum Services"]
        HARDWARE["Quantum Hardware Providers"]
    end
    
    QSHARP --> COMPILER
    COMPILER --> AUTO_SUB
    AUTO_SUB --> TOOLS
    
    TOOLS --> CLI
    TOOLS --> RUNTIME
    CLI --> RUNTIME
    
    RUNTIME --> LOCAL
    RUNTIME --> AZURE_QS
    AZURE_QS --> HARDWARE
```

The `AutoSubstitution` component in [src/Simulation/AutoSubstitution/Microsoft.Quantum.AutoSubstitution.csproj:1-42]() performs code transformations and optimizations before QIR generation. The `Microsoft.Quantum.Qir.Runtime.Tools` package provides the core infrastructure for QIR compilation and execution.

Sources: [src/Qir/Tools/Microsoft.Quantum.Qir.Runtime.Tools.csproj:1-51](), [src/Simulation/AutoSubstitution/Microsoft.Quantum.AutoSubstitution.csproj:1-42](), [global.json:1-5]()

## Testing and Development Infrastructure

The testing framework is built around `Microsoft.Quantum.Xunit`, providing specialized quantum testing capabilities:

### Testing Component Structure

```mermaid
graph TB
    subgraph "Testing Framework"
        XUNIT_PKG["Microsoft.Quantum.Xunit"]
        TEST_SDK["Microsoft.NET.Test.Sdk"]
        XUNIT_CORE["xunit"]
    end
    
    subgraph "Test Projects"
        FOUNDATION_TESTS["Tests.Microsoft.Quantum.QSharp.Foundation"]
        SIMULATOR_TESTS["Tests.Microsoft.Quantum.Simulators"]
        EPD_TESTS["Tests.Microsoft.Quantum.EntryPointDriver"]
        QIR_TESTS["Tests.Microsoft.Quantum.Qir.Runtime.Tools"]
    end
    
    subgraph "Test Execution Targets"
        QS_TARGET["@Test(\"QuantumSimulator\")"]
        SS_TARGET["@Test(\"SparseSimulator\")"]
        TS_TARGET["@Test(\"ToffoliSimulator\")"]
    end
    
    XUNIT_PKG --> TEST_SDK
    XUNIT_PKG --> XUNIT_CORE
    
    FOUNDATION_TESTS --> XUNIT_PKG
    SIMULATOR_TESTS --> XUNIT_PKG
    EPD_TESTS --> XUNIT_PKG
    QIR_TESTS --> XUNIT_PKG
    
    XUNIT_PKG --> QS_TARGET
    XUNIT_PKG --> SS_TARGET
    XUNIT_PKG --> TS_TARGET
```

Test methods can specify target simulators using attributes like `@Test("QuantumSimulator")` and `@Test("SparseSimulator")` as seen in [src/Simulation/Simulators.Tests/Circuits/Arrays.qs:29-37]().

Sources: [src/Xunit/Microsoft.Quantum.Xunit.nuspec:22-26](), [src/Simulation/QSharpFoundation.Tests/Tests.Microsoft.Quantum.QSharp.Foundation.csproj:10-20](), [src/Simulation/Simulators.Tests/Circuits/Arrays.qs:29-48]()

## Build System Integration

The build system orchestrates compilation across multiple technologies and platforms:

### Build Process Flow

| Component | Technology | Purpose |
|-----------|------------|---------|
| **PowerShell Scripts** | Cross-platform | Build orchestration and environment setup |
| **CMake** | Native C++ | Native simulator compilation |
| **MSBuild/.NET SDK** | .NET 6.0 | Managed library compilation |
| **Rust Toolchain** | Rust | QIR runtime components |
| **NuGet Packaging** | Package management | Distribution and dependency management |

The build process includes several key stages:

```mermaid
graph LR
    subgraph "Prerequisites"
        BOOTSTRAP["bootstrap.ps1"]
        RUST["Rust Toolchain"]
        DOTNET[".NET 6.0 SDK"]
    end
    
    subgraph "QIR Build"
        QIR_PREREQ["QIR Prerequisites"]
        QIR_STDLIB["QIR stdlib Build"]
        QIR_TEST["QIR Testing"]
    end
    
    subgraph "Native Components"
        NATIVE_PREREQ["Native Prerequisites"]
        NATIVE_BUILD["Native Simulator Build"]
    end
    
    subgraph "Managed Components"
        DOTNET_BUILD[".NET Project Build"]
        NUGET_PACK["NuGet Package Creation"]
    end
    
    BOOTSTRAP --> RUST
    BOOTSTRAP --> DOTNET
    
    RUST --> QIR_PREREQ
    QIR_PREREQ --> QIR_STDLIB
    QIR_STDLIB --> QIR_TEST
    
    DOTNET --> NATIVE_PREREQ
    NATIVE_PREREQ --> NATIVE_BUILD
    
    DOTNET --> DOTNET_BUILD
    DOTNET_BUILD --> NUGET_PACK
```

The system uses Microsoft.Quantum.Sdk version `0.28.302812` as specified in [global.json:3]() to coordinate build dependencies across all projects.

Sources: [build/steps-init.yml:45-47](), [build/steps-codecheck.yml:22-61](), [global.json:1-5]()

## Cross-Component Dependencies

The architecture maintains clear dependency hierarchies while enabling flexible component interactions:

| Source Component | Target Component | Relationship Type |
|------------------|------------------|-------------------|
| **Simulators** | `Microsoft.Quantum.Runtime.Core` | Implementation dependency |
| **EntryPointDriver** | **Azure.Quantum.Client** | Cloud submission capability |
| **Xunit Framework** | **All Simulators** | Testing integration |
| **QIR Tools** | **Native Runtime** | Performance-critical execution |
| **AutoSubstitution** | **Q# Compiler** | Code optimization pipeline |

This layered architecture enables the system to support multiple execution targets while maintaining consistent interfaces and enabling comprehensive testing across all components.

Sources: [Simulation.sln:1-238](), [src/Simulation/EntryPointDriver.Tests/Tests.Microsoft.Quantum.EntryPointDriver.fsproj:29-33]()

---

# Page: Getting Started

# Getting Started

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



This document provides instructions for setting up a development environment and building the Microsoft Quantum Development Kit repository. It covers the prerequisites, build process, and initial development workflow needed to contribute to the quantum simulators, QIR runtime, and Azure Quantum integration components.

For information about the overall system architecture, see [System Architecture](#1.1). For details about specific quantum simulators, see [Quantum Simulators](#2). For QIR-specific setup and development, see [QIR System](#3).

## Prerequisites and System Requirements

The repository requires several tools and dependencies to build successfully across Windows, Linux, and macOS platforms. The prerequisite installation is handled automatically by platform-specific scripts.

### Core Build Tools

The following tools are required for all platforms:

| Tool | Purpose | Installation Method |
|------|---------|-------------------|
| PowerShell Core | Build orchestration | Manual installation required |
| .NET SDK | Managed code compilation | Automatic via build scripts |
| CMake | Native code build system | Platform package managers |
| Ninja | Build system generator | Platform package managers |
| LLVM/Clang 16 | C++ compilation | Platform package managers |

### Platform-Specific Requirements

**Windows:**
- Chocolatey package manager for tool installation
- LLVM 16.0.6 with clang and clang-format
- Visual Studio build tools compatibility

**Linux (Ubuntu 20.04+):**
- APT package manager access
- clang-16, clang-tidy-16, clang-format-16
- ninja-build, libomp-16-dev

**macOS:**
- Homebrew package manager
- LLVM@16 via Homebrew
- Xcode command line tools

### Optional Components

**QIR Runtime:** Requires Rust toolchain with nightly-2022-08-01 for experimental features
**Native Simulators:** Additional OpenMP and AVX optimization libraries
**Experimental Simulators:** Cargo and Rust toolchain for qdk_sim_rs

Sources: [src/Qir/Runtime/prerequisites.ps1:8-85](), [src/Simulation/Native/prerequisites.ps1:6-51](), [build/prerequisites.ps1]()

## Build Process Overview

The build system uses a layered approach with PowerShell orchestration scripts that coordinate platform-specific builds for native C++, Rust, and .NET components.

### Build Architecture

```mermaid
flowchart TD
    bootstrap["bootstrap.ps1<br/>Main Entry Point"]
    prereq["build/prerequisites.ps1<br/>Tool Installation"]
    setenv["build/set-env.ps1<br/>Environment Setup"]
    
    qir_prereq["src/Qir/Runtime/prerequisites.ps1<br/>QIR Dependencies"]
    native_prereq["src/Simulation/Native/prerequisites.ps1<br/>Native Dependencies"]
    
    qir_build["QIR Runtime Build<br/>LLVM/Clang C++"]
    native_build["Native Simulator Build<br/>CMake/Ninja C++"]
    rust_build["qdk_sim_rs Build<br/>Cargo Rust"]
    dotnet_build["Simulation.sln<br/>.NET Build"]
    
    bootstrap --> prereq
    bootstrap --> setenv
    prereq --> qir_prereq
    prereq --> native_prereq
    
    bootstrap --> qir_build
    bootstrap --> native_build
    bootstrap --> rust_build
    bootstrap --> dotnet_build
    
    qir_prereq --> qir_build
    native_prereq --> native_build
```

### Environment Configuration

The build system automatically configures environment variables and paths through `set-env.ps1`. Key variables include:

- `BUILD_CONFIGURATION`: Debug/Release build mode
- `BUILD_VERBOSITY`: MSBuild verbosity level  
- `DROPS_DIR`: Output directory for build artifacts
- `NUGET_OUTDIR`: NuGet package output location
- `QIR_DROPS`: QIR runtime build outputs

Sources: [bootstrap.ps1:8-53](), [build/set-env.ps1:10-81]()

## Initial Setup

### 1. Clone and Bootstrap

```bash
git clone https://github.com/microsoft/qsharp-runtime.git
cd qsharp-runtime
pwsh bootstrap.ps1
```

The bootstrap script handles the complete initial setup:

1. **Prerequisites Installation**: Automatically installs required tools via platform package managers
2. **QIR Standard Library**: Builds the QIR runtime in Release configuration
3. **Native Simulators**: Compiles the full-state and sparse simulators  
4. **Experimental Simulators**: Builds Rust-based qdk_sim_rs if Cargo is available
5. **.NET Solution**: Compiles the main Simulation.sln

### 2. Component-Specific Setup

Individual components can be built independently using their respective scripts:

**QIR Runtime:**
```bash
cd src/Qir/Runtime
pwsh prerequisites.ps1
pwsh build-qir-stdlib.ps1
```

**Native Simulators:**
```bash
cd src/Simulation/Native  
pwsh prerequisites.ps1
pwsh build-native-simulator.ps1
```

**Experimental Rust Simulator:**
```bash
cd src/Simulation/qdk_sim_rs
pwsh prerequisites.ps1
pwsh build-qdk-sim-rs.ps1
```

Sources: [bootstrap.ps1:17-53](), [src/Qir/Runtime/prerequisites.ps1:8-85](), [src/Simulation/Native/build-native-simulator.ps1:18-102]()

## Build System Components

### Build Script Hierarchy

```mermaid
flowchart LR
    subgraph "Main Scripts"
        bootstrap["bootstrap.ps1"]
        build["build/build.ps1"] 
        test["build/test.ps1"]
        pack["build/pack.ps1"]
    end
    
    subgraph "Environment"
        setenv["build/set-env.ps1"]
        prereq["build/prerequisites.ps1"]
    end
    
    subgraph "Component Builds"
        qir_build["src/Qir/Runtime/build-qir-stdlib.ps1"]
        native_build["src/Simulation/Native/build-native-simulator.ps1"] 
        sparse_build["src/Simulation/NativeSparseSimulator/build.ps1"]
        rust_build["src/Simulation/qdk_sim_rs/build-qdk-sim-rs.ps1"]
    end
    
    subgraph "Testing"
        qir_test["src/Qir/Runtime/test-qir-stdlib.ps1"]
        native_test["src/Simulation/Native/test-native-simulator.ps1"]
        rust_test["src/Simulation/qdk_sim_rs/test-qdk-sim-rs.ps1"]
    end
    
    bootstrap --> setenv
    bootstrap --> prereq
    build --> setenv
    test --> setenv
    
    bootstrap --> qir_build
    bootstrap --> native_build  
    bootstrap --> sparse_build
    bootstrap --> rust_build
    
    test --> qir_test
    test --> native_test
    test --> rust_test
```

### Configuration Management

Build configuration is controlled through environment variables with sensible defaults:

| Variable | Default | Purpose |
|----------|---------|---------|
| `BUILD_CONFIGURATION` | Debug | Controls Debug/Release builds |
| `BUILD_VERBOSITY` | m | MSBuild verbosity (q/m/n/d/diag) |
| `ENABLE_NATIVE` | true | Enable/disable native simulator builds |
| `ENABLE_QIRRUNTIME` | true | Enable/disable QIR runtime builds |
| `ENABLE_EXPERIMENTALSIM` | true | Enable/disable Rust simulator builds |

Sources: [build/set-env.ps1:10-16](), [build/build.ps1:11-58]()

## Development Workflow

### Standard Build Commands

**Full Build (Recommended for first setup):**
```bash
pwsh bootstrap.ps1
```

**Incremental Build (After code changes):**
```bash
pwsh build/build.ps1
```

**Run Tests:**
```bash
pwsh build/test.ps1
```

**Create Packages:**
```bash
pwsh build/pack.ps1
```

### Component-Specific Development

For focused development on specific components, use the individual build scripts:

**QIR Development:**
```bash
cd src/Qir/Runtime
pwsh build-qir-stdlib.ps1
pwsh test-qir-stdlib.ps1
```

**Native Simulator Development:**
```bash
cd src/Simulation/Native
pwsh build-native-simulator.ps1  
pwsh test-native-simulator.ps1
```

**Managed Code Development:**
```bash
dotnet build Simulation.sln
dotnet test Simulation.sln
```

### Build Output Locations

The build system organizes outputs in standardized locations:

- **Drops Directory**: `drops/` (build artifacts, packages)
- **Native Binaries**: `src/Simulation/Native/{win10,linux,osx}/`
- **NuGet Packages**: `drops/nugets/`
- **Documentation**: `drops/docs/`
- **Test Results**: Individual component directories

Sources: [build/build.ps1:60-104](), [build/test.ps1:23-98](), [build/pack.ps1:11-197]()

## Platform-Specific Considerations

### Cross-Platform Native Builds

The native build system uses CMake with platform-specific compiler configurations:

**Windows**: Uses clang.exe with Ninja generator for consistency
**Linux**: Uses clang-16 with sanitizers for debugging builds  
**macOS**: Uses default AppleClang with shared library fixes

### CI/CD Integration

The build system includes Azure DevOps pipeline integration through:

- **Component Detection**: Automated dependency scanning
- **Test Results**: TRX format output for test reporting  
- **Artifact Publishing**: Structured output directories for CI consumption
- **Cross-Platform Matrices**: Ubuntu 20.04, macOS-latest, Windows-latest

Sources: [build/ci.yml:26-54](), [src/Qir/qir-utils.ps1:24-132]()

---

# Page: Quantum Simulators

# Quantum Simulators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Simulation/Common/AssemblyInfo.cs](src/Simulation/Common/AssemblyInfo.cs)
- [src/Simulation/Common/Factory.cs](src/Simulation/Common/Factory.cs)
- [src/Simulation/Common/IQuantumProcessor.cs](src/Simulation/Common/IQuantumProcessor.cs)
- [src/Simulation/Common/IQubitManager.cs](src/Simulation/Common/IQubitManager.cs)
- [src/Simulation/Common/QubitManager.cs](src/Simulation/Common/QubitManager.cs)
- [src/Simulation/Core/Properties/AssemblyInfo.cs](src/Simulation/Core/Properties/AssemblyInfo.cs)
- [src/Simulation/QCTraceSimulator.Tests/Tests.Microsoft.Quantum.Simulation.QCTraceSimulatorRuntime.csproj](src/Simulation/QCTraceSimulator.Tests/Tests.Microsoft.Quantum.Simulation.QCTraceSimulatorRuntime.csproj)
- [src/Simulation/Simulators.Tests/OperationsTestHelper.cs](src/Simulation/Simulators.Tests/OperationsTestHelper.cs)
- [src/Simulation/Simulators.Tests/QubitManagerTests.cs](src/Simulation/Simulators.Tests/QubitManagerTests.cs)
- [src/Simulation/Simulators.Tests/TestProjects/Library with Spaces/Library with Spaces.csproj](src/Simulation/Simulators.Tests/TestProjects/Library with Spaces/Library with Spaces.csproj)
- [src/Simulation/Simulators.Tests/TestProjects/Library1/Library1.csproj](src/Simulation/Simulators.Tests/TestProjects/Library1/Library1.csproj)
- [src/Simulation/Simulators.Tests/TestProjects/Library2/Library2.csproj](src/Simulation/Simulators.Tests/TestProjects/Library2/Library2.csproj)
- [src/Simulation/Simulators.Tests/Tests.Microsoft.Quantum.Simulators.csproj](src/Simulation/Simulators.Tests/Tests.Microsoft.Quantum.Simulators.csproj)
- [src/Simulation/Simulators/Microsoft.Quantum.Simulators.csproj](src/Simulation/Simulators/Microsoft.Quantum.Simulators.csproj)

</details>



## Purpose and Scope

This document covers the quantum simulation infrastructure in the Microsoft Quantum Development Kit runtime. It describes the core simulator architecture, qubit management system, and the different simulator implementations available for quantum program execution. For information about the QIR-based execution system, see [QIR System](#3). For details about Azure cloud execution, see [Azure Quantum Integration](#4).

## Simulator Architecture Overview

The quantum simulation system is built around a layered architecture that separates quantum circuit execution from qubit resource management. The core design enables multiple simulator implementations to share common infrastructure while providing different simulation strategies optimized for various use cases.

```mermaid
graph TB
    subgraph "Quantum Programs"
        QSHARP["Q# Operations<br/>Quantum Circuits"]
    end
    
    subgraph "Simulator Implementations"
        QS["QuantumSimulator<br/>Full State Vector"]
        SS["SparseSimulator<br/>Memory Efficient"]
        TS["ToffoliSimulator<br/>Classical Logic"]
        TRACE["QCTraceSimulator<br/>Resource Analysis"]
    end
    
    subgraph "Core Infrastructure"
        SIMBASE["SimulatorBase<br/>Common Framework"]
        QMGR["QubitManager<br/>Resource Management"]
        IPROC["IQuantumProcessor<br/>Circuit Interface"]
    end
    
    subgraph "Native Performance"
        NATIVE["Native Libraries<br/>C++ Implementation"]
        AVX["SIMD Optimizations<br/>Vector Operations"]
    end
    
    QSHARP --> QS
    QSHARP --> SS
    QSHARP --> TS
    QSHARP --> TRACE
    
    QS --> SIMBASE
    SS --> SIMBASE
    TS --> SIMBASE
    TRACE --> SIMBASE
    
    SIMBASE --> QMGR
    SIMBASE --> IPROC
    
    QS --> NATIVE
    SS --> NATIVE
    NATIVE --> AVX
```

Sources: [src/Simulation/Simulators/Microsoft.Quantum.Simulators.csproj:1-49](), [src/Simulation/Common/IQuantumProcessor.cs:1-50](), [src/Simulation/Common/QubitManager.cs:1-50]()

## Core Infrastructure Components

### SimulatorBase and IQuantumProcessor

The simulator architecture centers around the `IQuantumProcessor` interface, which defines the contract for implementing quantum gate operations. This interface provides methods for all fundamental quantum gates including Pauli gates (`X`, `Y`, `Z`), rotation gates (`R`, `RFrac`), controlled operations, and multi-qubit operations like `Exp`.

```mermaid
graph LR
    subgraph "IQuantumProcessor Interface"
        PAULI["Pauli Gates<br/>X, Y, Z"]
        HADAMARD["Hadamard<br/>H"]
        ROTATION["Rotation Gates<br/>R, RFrac, R1, R1Frac"]
        CONTROLLED["Controlled Operations<br/>ControlledX, ControlledR, etc"]
        MULTIQU["Multi-Qubit<br/>Exp, ExpFrac, SWAP"]
    end
    
    subgraph "Simulator Implementations"
        QUANTUM["QuantumSimulator"]
        SPARSE["SparseSimulator"] 
        TOFFOLI["ToffoliSimulator"]
        QTRACE["QCTraceSimulator"]
    end
    
    PAULI --> QUANTUM
    PAULI --> SPARSE
    PAULI --> TOFFOLI
    PAULI --> QTRACE
    
    HADAMARD --> QUANTUM
    HADAMARD --> SPARSE
    HADAMARD --> TOFFOLI
    HADAMARD --> QTRACE
    
    ROTATION --> QUANTUM
    ROTATION --> SPARSE
    ROTATION --> TOFFOLI
    ROTATION --> QTRACE
    
    CONTROLLED --> QUANTUM
    CONTROLLED --> SPARSE
    CONTROLLED --> TOFFOLI
    CONTROLLED --> QTRACE
    
    MULTIQU --> QUANTUM
    MULTIQU --> SPARSE
    MULTIQU --> TOFFOLI
    MULTIQU --> QTRACE
```

Sources: [src/Simulation/Common/IQuantumProcessor.cs:18-391]()

### Qubit Management System

The `QubitManager` class provides comprehensive qubit lifecycle management including allocation, deallocation, borrowing, and resource tracking. It implements the `IQubitManager` interface and supports advanced features like qubit reuse, capacity extension, and scope-aware borrowing.

| Operation | Method | Description |
|-----------|---------|-------------|
| Allocation | `Allocate()`, `Allocate(long)` | Allocates new qubits for exclusive use |
| Deallocation | `Release(Qubit)`, `Release(IQArray<Qubit>)` | Returns qubits to the free pool |
| Borrowing | `Borrow()`, `Borrow(long)` | Temporary access to allocated qubits |
| Returning | `Return(Qubit)`, `Return(IQArray<Qubit>)` | Returns borrowed qubits |
| Disabling | `Disable(Qubit)`, `Disable(IQArray<Qubit>)` | Permanently removes qubits from use |

The system tracks qubit states using an array-based approach with O(1) allocation and deallocation operations. Qubits can be in one of several states: free, allocated, disabled, or allocated-for-borrowing.

Sources: [src/Simulation/Common/QubitManager.cs:21-75](), [src/Simulation/Common/IQubitManager.cs:9-49]()

### Scope-Aware Qubit Borrowing

The `QubitManager` implements a sophisticated borrowing system that tracks operation call stacks to determine which qubits are available for temporary use. This prevents conflicts when multiple operations need qubits simultaneously.

```mermaid
graph TB
    subgraph "Operation Stack Management"
        ONSTART["OnOperationStart<br/>ICallable, IApplyData"]
        ONEND["OnOperationEnd<br/>ICallable, IApplyData"]
        STACK["operationStack<br/>Stack<StackFrame>"]
    end
    
    subgraph "Borrowing Logic"
        INUSE["QubitsInUse<br/>HashSet<Qubit>"]
        AVAILABLE["QubitsAvailableToBorrowCount<br/>Available - InUse"]
        BORROW["Borrow(long)<br/>Smart Allocation"]
    end
    
    subgraph "Qubit States"
        ALLOCATED["Allocated<br/>User Owned"]
        BORROWED["Borrowed<br/>Temporary Use"]
        ALLOC_BORROW["AllocatedForBorrowing<br/>Reference Counted"]
    end
    
    ONSTART --> STACK
    ONEND --> STACK
    STACK --> INUSE
    INUSE --> AVAILABLE
    AVAILABLE --> BORROW
    
    BORROW --> ALLOCATED
    BORROW --> BORROWED
    BORROW --> ALLOC_BORROW
```

Sources: [src/Simulation/Common/QubitManager.cs:77-159](), [src/Simulation/Common/QubitManager.cs:530-648]()

## Available Simulator Implementations

### QuantumSimulator - Full State Vector Simulation

The `QuantumSimulator` provides complete quantum state simulation using full state vectors. It leverages native C++ libraries for performance-critical operations and supports the full range of quantum operations defined in the `IQuantumProcessor` interface.

### SparseSimulator - Memory-Optimized Simulation  

The `SparseSimulator` implements memory-efficient simulation for quantum states with limited non-zero amplitudes. This approach significantly reduces memory requirements for certain classes of quantum algorithms.

### ToffoliSimulator - Classical Logic Simulation

The `ToffoliSimulator` specializes in simulating reversible classical computations and Toffoli gate circuits. It tracks boolean states rather than complex quantum amplitudes, enabling efficient simulation of classical logic embedded in quantum programs.

### QCTraceSimulator - Resource Estimation

The `QCTraceSimulator` focuses on resource analysis and performance estimation rather than actual quantum state simulation. It tracks resource usage metrics, gate counts, and other performance characteristics of quantum programs.

## Integration with Testing Infrastructure

The simulator system integrates closely with the quantum testing framework through specialized test utilities and validation helpers. The testing infrastructure provides comprehensive coverage of simulator functionality including edge cases, resource management, and error conditions.

```mermaid
graph LR
    subgraph "Test Infrastructure"
        XUNIT["Microsoft.Quantum.Xunit<br/>Testing Framework"]
        TESTHELPER["OperationsTestHelper<br/>Test Utilities"]
        QMTEST["QubitManagerTests<br/>Resource Testing"]
    end
    
    subgraph "Validation Features"
        APPLTEST["applyTestShell<br/>Operation Testing"]
        CTRLTEST["ctrlTestShell<br/>Controlled Testing"]
        LEAKTEST["CheckNoQubitLeak<br/>Resource Validation"]
        OVERALLOC["overAllocationTest<br/>Limit Testing"]
    end
    
    subgraph "Tested Components"
        SIMULATORS["All Simulators"]
        QUBITMANAGER["QubitManager"]
        PROCESSORS["IQuantumProcessor"]
    end
    
    XUNIT --> TESTHELPER
    TESTHELPER --> APPLTEST
    TESTHELPER --> CTRLTEST
    TESTHELPER --> LEAKTEST
    TESTHELPER --> OVERALLOC
    
    APPLTEST --> SIMULATORS
    CTRLTEST --> SIMULATORS
    LEAKTEST --> QUBITMANAGER
    OVERALLOC --> QUBITMANAGER
    
    QMTEST --> QUBITMANAGER
```

Sources: [src/Simulation/Simulators.Tests/OperationsTestHelper.cs:102-321](), [src/Simulation/Simulators.Tests/QubitManagerTests.cs:13-446](), [src/Simulation/Simulators.Tests/Tests.Microsoft.Quantum.Simulators.csproj:1-32]()

## Native Performance Integration

The simulator implementations leverage native libraries for performance-critical operations. The build system automatically includes platform-specific native libraries for Windows, macOS, and Linux, providing optimized execution paths for quantum state manipulation.

The native integration supports SIMD optimizations and multi-threading through OpenMP, enabling efficient simulation of larger quantum systems. This performance layer is transparent to users but crucial for achieving practical simulation performance.

Sources: [src/Simulation/Simulators/Microsoft.Quantum.Simulators.csproj:30-47]()

---

# Page: QuantumSimulator

# QuantumSimulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Qir/CommandLineTool/Microsoft.Quantum.Qir.CommandLineTool.csproj](src/Qir/CommandLineTool/Microsoft.Quantum.Qir.CommandLineTool.csproj)
- [src/Simulation/Core/IOperationFactory.cs](src/Simulation/Core/IOperationFactory.cs)
- [src/Simulation/Native/linux/libomp.so](src/Simulation/Native/linux/libomp.so)
- [src/Simulation/Native/src/external/cintrin.hpp](src/Simulation/Native/src/external/cintrin.hpp)
- [src/Simulation/Native/src/external/fusion.hpp](src/Simulation/Native/src/external/fusion.hpp)
- [src/Simulation/Native/src/simulator/capi.cpp](src/Simulation/Native/src/simulator/capi.cpp)
- [src/Simulation/Native/src/simulator/capi.hpp](src/Simulation/Native/src/simulator/capi.hpp)
- [src/Simulation/Native/src/simulator/gates.hpp](src/Simulation/Native/src/simulator/gates.hpp)
- [src/Simulation/Native/src/simulator/local_test.cpp](src/Simulation/Native/src/simulator/local_test.cpp)
- [src/Simulation/Native/src/simulator/simulator.hpp](src/Simulation/Native/src/simulator/simulator.hpp)
- [src/Simulation/Native/src/simulator/simulatorinterface.hpp](src/Simulation/Native/src/simulator/simulatorinterface.hpp)
- [src/Simulation/Native/src/simulator/types.hpp](src/Simulation/Native/src/simulator/types.hpp)
- [src/Simulation/Native/src/simulator/wavefunction.hpp](src/Simulation/Native/src/simulator/wavefunction.hpp)
- [src/Simulation/QSharpFoundation/ClassicalControl.qs](src/Simulation/QSharpFoundation/ClassicalControl.qs)
- [src/Simulation/Simulators/QuantumSimulator/NativeImports.cs](src/Simulation/Simulators/QuantumSimulator/NativeImports.cs)
- [src/Simulation/Simulators/QuantumSimulator/QuantumSimulator.cs](src/Simulation/Simulators/QuantumSimulator/QuantumSimulator.cs)

</details>



The QuantumSimulator provides a full-state quantum simulation implementation that maintains the complete quantum state vector for quantum programs. It serves as the primary high-fidelity simulator in the Microsoft Quantum Development Kit, offering comprehensive quantum gate operations, measurement capabilities, and state manipulation functions.

This simulator is designed for quantum programs requiring exact simulation results and supports advanced features like controlled operations, state injection, and quantum state extraction. For memory-efficient simulation of sparse quantum states, see [SparseSimulator](#2.2). For classical reversible computation simulation, see [ToffoliSimulator](#2.3). For resource estimation without full simulation, see [QCTraceSimulator](#2.4).

## Architecture Overview

The QuantumSimulator follows a layered architecture with a C# wrapper providing the public API and a high-performance C++ backend handling the computational workload.

### System Architecture

```mermaid
graph TB
    subgraph "C# API Layer"
        QS["QuantumSimulator"]
        CNS["CommonNativeSimulator"]
        QS --> CNS
    end
    
    subgraph "Native Interface"
        NI["NativeImports"]
        CAPI["C API Functions"]
        QS --> NI
        NI --> CAPI
    end
    
    subgraph "C++ Implementation"
        SI["SimulatorInterface"]
        SIM["Simulator&lt;WaveFunctionType&gt;"]
        WF["Wavefunction&lt;ComplexType&gt;"]
        FUSED["Fused"]
        
        CAPI --> SI
        SI --> SIM
        SIM --> WF
        WF --> FUSED
    end
    
    subgraph "Native Runtime"
        KERNELS["kernels"]
        GATES["Gates"]
        AVX["AVX/SIMD Optimizations"]
        OMP["OpenMP Parallelization"]
        
        FUSED --> KERNELS
        KERNELS --> GATES
        KERNELS --> AVX
        KERNELS --> OMP
    end
```

Sources: [src/Simulation/Simulators/QuantumSimulator/QuantumSimulator.cs:1-59](), [src/Simulation/Native/src/simulator/simulator.hpp:1-449](), [src/Simulation/Native/src/simulator/wavefunction.hpp:1-840](), [src/Simulation/Native/src/simulator/capi.hpp:1-141]()

## Core Components

### Wavefunction Management

The core quantum state is managed by the `Wavefunction<T>` class template, which maintains the complete state vector and provides quantum operations.

```mermaid
graph TB
    subgraph "Wavefunction Core"
        WF["Wavefunction&lt;ComplexType&gt;"]
        STORAGE["WavefunctionStorage wfn_"]
        QMAP["qubitmap_"]
        PENDING["pending_gates_"]
        RNG["rng_"]
        
        WF --> STORAGE
        WF --> QMAP
        WF --> PENDING
        WF --> RNG
    end
    
    subgraph "Gate Processing"
        DEFERRED["DeferredGate"]
        CLUSTER["Cluster"]
        FUSION["Fused"]
        
        PENDING --> DEFERRED
        DEFERRED --> CLUSTER
        CLUSTER --> FUSION
    end
    
    subgraph "Qubit Management"
        LOGICAL["logical_qubit_id"]
        POSITIONAL["positional_qubit_id"]
        
        QMAP --> LOGICAL
        QMAP --> POSITIONAL
    end
    
    subgraph "Operations"
        ALLOC["allocate_qubit()"]
        RELEASE["release()"]
        APPLY["apply()"]
        MEASURE["measure()"]
        FLUSH["flush()"]
        
        WF --> ALLOC
        WF --> RELEASE
        WF --> APPLY
        WF --> MEASURE
        WF --> FLUSH
    end
```

Sources: [src/Simulation/Native/src/simulator/wavefunction.hpp:334-840](), [src/Simulation/Native/src/simulator/types.hpp:1-40]()

### Gate Fusion and Optimization

The simulator implements sophisticated gate fusion to optimize performance by batching compatible quantum operations.

```mermaid
graph LR
    subgraph "Gate Pipeline"
        GATE["Gate Operation"]
        DEFER["DeferredGate"]
        PENDING["pending_gates_"]
        
        GATE --> DEFER
        DEFER --> PENDING
    end
    
    subgraph "Clustering Algorithm"
        MAKECLUSTER["Cluster::make_clusters()"]
        COMPATIBLE["find_compatible_cluster()"]
        APPEND["append()"]
        
        PENDING --> MAKECLUSTER
        MAKECLUSTER --> COMPATIBLE
        COMPATIBLE --> APPEND
    end
    
    subgraph "Fusion Execution"
        FUSEDAPPLY["fused_.apply()"]
        KERNELS["kernels::*"]
        SIMD["AVX/SIMD"]
        
        APPEND --> FUSEDAPPLY
        FUSEDAPPLY --> KERNELS
        KERNELS --> SIMD
    end
    
    subgraph "Constraints"
        MAXSPAN["fuseSpan"]
        MAXDEPTH["maxDepth"]
        COMMUTE["Commutation Rules"]
        
        MAKECLUSTER --> MAXSPAN
        MAKECLUSTER --> MAXDEPTH
        COMPATIBLE --> COMMUTE
    end
```

Sources: [src/Simulation/Native/src/simulator/wavefunction.hpp:129-329](), [src/Simulation/Native/src/external/fusion.hpp:1-217]()

## Implementation Details

### Memory Management and State Representation

The simulator uses aligned memory allocation and optimized storage for the quantum state vector:

| Component | Type | Description |
|-----------|------|-------------|
| `WavefunctionStorage` | `std::vector<ComplexType, AlignedAlloc<ComplexType, 64>>` | 64-byte aligned storage for state amplitudes |
| `qubitmap_` | `std::vector<positional_qubit_id>` | Maps logical qubit IDs to positional IDs |
| `num_qubits_` | `unsigned` | Current number of allocated qubits |
| `pending_gates_` | `std::vector<DeferredGate>` | Gates awaiting fusion and execution |

The state vector grows exponentially with each qubit allocation: `wfn_.resize(2 * wfn_.size())` when allocating new qubits.

Sources: [src/Simulation/Native/src/simulator/wavefunction.hpp:348-376](), [src/Simulation/Native/src/simulator/types.hpp:15-24]()

### C# to Native Interface

The C# `QuantumSimulator` class delegates operations to native code through P/Invoke calls:

```mermaid
graph TB
    subgraph "C# Public API"
        QSCS["QuantumSimulator"]
        METHODS["H(), X(), Y(), Z(), M(), etc."]
        QSCS --> METHODS
    end
    
    subgraph "Native Imports"
        PINVOKE["[DllImport] Methods"]
        HNAT["HNative()"]
        XNAT["XNative()"]
        MNAT["MNative()"]
        
        METHODS --> PINVOKE
        PINVOKE --> HNAT
        PINVOKE --> XNAT
        PINVOKE --> MNAT
    end
    
    subgraph "C API Layer"
        CAPIHEADER["capi.hpp"]
        CAPIIMPL["capi.cpp"]
        FACTORY["Simulator::get()"]
        
        HNAT --> CAPIHEADER
        CAPIHEADER --> CAPIIMPL
        CAPIIMPL --> FACTORY
    end
    
    subgraph "C++ Implementation"
        SIMINTF["SimulatorInterface"]
        CONCSIM["Simulator&lt;WaveFunctionType&gt;"]
        
        FACTORY --> SIMINTF
        SIMINTF --> CONCSIM
    end
```

Sources: [src/Simulation/Simulators/QuantumSimulator/NativeImports.cs:1-117](), [src/Simulation/Native/src/simulator/capi.hpp:1-141](), [src/Simulation/Native/src/simulator/capi.cpp:1-249]()

### Quantum Operations

The simulator supports comprehensive quantum gate operations through templated implementations:

#### Single-Qubit Gates
- Basic gates: `X`, `Y`, `Z`, `H`, `S`, `T`, `AdjS`, `AdjT`
- Rotation gates: `Rx`, `Ry`, `Rz`, `R(basis, angle)`
- Implementation uses macro expansion: `GATE1IMPL`, `GATE1CIMPL`, `GATE1MCIMPL`

#### Controlled Operations
- Multi-controlled versions of all single-qubit gates
- Controlled exponentials: `CExp`, `MCExp`
- Arbitrary control qubit counts supported

#### Measurements and State Operations
- Single qubit measurement: `M(q)`
- Joint measurements: `Measure(bases, qubits)`
- State injection: `InjectState(qubits, amplitudes)`
- Probability queries: `probability()`, `jointprobability()`

Sources: [src/Simulation/Native/src/simulator/simulator.hpp:129-264](), [src/Simulation/Native/src/simulator/simulatorinterface.hpp:44-84]()

### Performance Optimizations

The simulator incorporates several performance enhancements:

#### Gate Fusion
- Batches compatible gates into clusters for efficient matrix operations
- Respects commutation rules and qubit dependencies
- Configurable fusion span and depth limits

#### SIMD Acceleration
- AVX/AVX-512 instructions for vectorized complex arithmetic
- Aligned memory access patterns
- Custom complex multiplication routines

#### Parallel Execution
- OpenMP parallelization for large state vector operations
- Thread-safe random number generation
- Parallel state injection and extraction

Sources: [src/Simulation/Native/src/simulator/wavefunction.hpp:274-328](), [src/Simulation/Native/src/external/cintrin.hpp:1-174](), [src/Simulation/Simulators/QuantumSimulator/QuantumSimulator.cs:31-37]()

## Usage and Integration

### Initialization and Configuration

The `QuantumSimulator` constructor provides several configuration options:

```csharp
public QuantumSimulator(
    bool throwOnReleasingQubitsNotInZeroState = true,
    UInt32? randomNumberGeneratorSeed = null,
    bool disableBorrowing = false)
```

The simulator automatically initializes the native backend and synchronizes random number generation between managed and native code.

### Qubit Lifecycle

Qubits follow a strict allocation and release pattern:

1. **Allocation**: `allocate()` returns logical qubit IDs and expands the state vector
2. **Operations**: Gates are applied through the fusion pipeline
3. **Release**: `release(q)` requires qubits to be in the |0⟩ state (configurable)

The simulator maintains separate logical and positional qubit identifiers to support efficient qubit reuse and state vector compaction.

### State Management

Advanced state manipulation features include:

- **State Injection**: Direct initialization of quantum states via `InjectState`
- **Partial State Extraction**: `subsytemwavefunction` for extracting separable subsystem states  
- **Basis Permutation**: `permute_basis` for oracle implementations
- **Classical State Queries**: `isclassical`, `getvalue` for computational basis states

Sources: [src/Simulation/Simulators/QuantumSimulator/QuantumSimulator.cs:23-48](), [src/Simulation/Native/src/simulator/wavefunction.hpp:479-540](), [src/Simulation/Native/src/simulator/wavefunction.hpp:574-635]()

---

# Page: SparseSimulator

# SparseSimulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Common/cmake/secure_dependencies.cmake](src/Common/cmake/secure_dependencies.cmake)
- [src/Simulation/Common/Simulators.Dev.props](src/Simulation/Common/Simulators.Dev.props)
- [src/Simulation/NativeSparseSimulator/CMakeLists.txt](src/Simulation/NativeSparseSimulator/CMakeLists.txt)
- [src/Simulation/NativeSparseSimulator/SparseSimulator.h](src/Simulation/NativeSparseSimulator/SparseSimulator.h)
- [src/Simulation/NativeSparseSimulator/SparseSimulatorTests.cpp](src/Simulation/NativeSparseSimulator/SparseSimulatorTests.cpp)
- [src/Simulation/NativeSparseSimulator/capi.cpp](src/Simulation/NativeSparseSimulator/capi.cpp)
- [src/Simulation/NativeSparseSimulator/capi.hpp](src/Simulation/NativeSparseSimulator/capi.hpp)
- [src/Simulation/NativeSparseSimulator/quantum_state.hpp](src/Simulation/NativeSparseSimulator/quantum_state.hpp)

</details>



## Purpose and Scope

The SparseSimulator is a memory-efficient quantum state simulator optimized for quantum states with a limited number of non-zero amplitudes. Unlike full-state simulators that store amplitudes for all 2^n basis states, the SparseSimulator uses sparse data structures (hash maps) to store only non-zero coefficients, enabling simulation of quantum circuits with up to 1024 qubits when the quantum state remains sparse.

For information about full-state quantum simulation, see [QuantumSimulator](#2.1). For resource estimation without state simulation, see [QCTraceSimulator](#2.4).

Sources: [src/Simulation/NativeSparseSimulator/SparseSimulator.h:50-58]()

## Architecture Overview

The SparseSimulator follows a layered architecture with C++ core implementation and C API for interoperability:

```mermaid
graph TB
    subgraph "C# Interop Layer"
        CSHARP["C# SparseSimulator"]
        CAPI["C API Functions"]
    end
    
    subgraph "C++ Core Implementation"
        SPARSE["SparseSimulator Class"]
        QSTATE["QuantumState<N> Templates"]
        BASIC["BasicQuantumState Interface"]
    end
    
    subgraph "Data Structures"
        HASHMAP["std::unordered_map"]
        BITSET["std::bitset<N> Labels"]
        COMPLEX["std::complex<double> Amplitudes"]
    end
    
    subgraph "Native Libraries"
        WIN["Microsoft.Quantum.SparseSimulator.Runtime.dll"]
        LINUX["libMicrosoft.Quantum.SparseSimulator.Runtime.so"]
        MAC["libMicrosoft.Quantum.SparseSimulator.Runtime.dylib"]
    end
    
    CSHARP --> CAPI
    CAPI --> SPARSE
    SPARSE --> QSTATE
    QSTATE --> BASIC
    QSTATE --> HASHMAP
    HASHMAP --> BITSET
    HASHMAP --> COMPLEX
    
    CAPI --> WIN
    CAPI --> LINUX
    CAPI --> MAC
```

Sources: [src/Simulation/NativeSparseSimulator/capi.hpp:17-18](), [src/Simulation/NativeSparseSimulator/SparseSimulator.h:59-82](), [src/Simulation/Common/Simulators.Dev.props:32-36]()

## Core Components and Class Structure

The simulator is built around template-based quantum state classes that adapt to different qubit counts:

```mermaid
graph TB
    subgraph "Template Hierarchy"
        BASIC["BasicQuantumState<br/>Abstract Interface"]
        QS1024["QuantumState&lt;1024&gt;"]
        QS512["QuantumState&lt;512&gt;"]
        QS256["QuantumState&lt;256&gt;"]
        QS128["QuantumState&lt;128&gt;"]
        QS64["QuantumState&lt;64&gt;"]
    end
    
    subgraph "Factory Functions"
        CONSTRUCT["construct_wfn_helper<br/>Creates new states"]
        EXPAND["expand_wfn_helper<br/>Expands existing states"]
    end
    
    subgraph "Main Simulator"
        SPARSE["SparseSimulator<br/>- _quantum_state<br/>- _occupied_qubits<br/>- _queued_operations"]
    end
    
    subgraph "Operation Management"
        QUEUE_H["_queue_H[]<br/>Hadamard gates"]
        QUEUE_RX["_queue_Rx[]<br/>X rotations"]
        QUEUE_RY["_queue_Ry[]<br/>Y rotations"]
        OPERATIONS["_queued_operations<br/>Phase & permutation ops"]
    end
    
    BASIC --> QS1024
    BASIC --> QS512
    BASIC --> QS256
    BASIC --> QS128
    BASIC --> QS64
    
    CONSTRUCT --> QS1024
    EXPAND --> QS1024
    
    SPARSE --> BASIC
    SPARSE --> QUEUE_H
    SPARSE --> QUEUE_RX
    SPARSE --> QUEUE_RY
    SPARSE --> OPERATIONS
```

Sources: [src/Simulation/NativeSparseSimulator/SparseSimulator.h:35-48](), [src/Simulation/NativeSparseSimulator/SparseSimulator.h:725-770](), [src/Simulation/NativeSparseSimulator/quantum_state.hpp:78-98]()

## Memory Efficiency and Sparse Storage

The simulator achieves memory efficiency through several key design principles:

### Sparse Wavefunction Storage

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| **Keys** | `std::bitset<N>` | Basis state labels (computational basis) |
| **Values** | `std::complex<double>` | Non-zero amplitudes only |
| **Container** | `std::unordered_map` | Hash table for O(1) access |
| **Load Factor** | `0.9375` default | Controls hash table density |

The quantum state is represented as:

```
|ψ⟩ = Σ α_i |i⟩  where α_i ≠ 0
```

Only states with `|α_i| > precision_threshold` are stored in the hash map.

Sources: [src/Simulation/NativeSparseSimulator/quantum_state.hpp:84-92](), [src/Simulation/NativeSparseSimulator/quantum_state.hpp:1068-1082]()

### Dynamic Qubit Count Expansion

The simulator automatically expands to accommodate more qubits:

```mermaid
graph LR
    subgraph "Allocation Request"
        REQ["allocate_specific_qubit(q)"]
    end
    
    subgraph "Size Check"
        CHECK{"q >= num_qubits?"}
    end
    
    subgraph "Expansion Process"
        OLD["old_state = _quantum_state"]
        NEW["expand_wfn_helper(old_state, q+1)"]
        RESIZE["Resize all tracking vectors"]
    end
    
    REQ --> CHECK
    CHECK -->|Yes| OLD
    OLD --> NEW
    NEW --> RESIZE
    CHECK -->|No| ASSIGN["Mark qubit as occupied"]
```

Sources: [src/Simulation/NativeSparseSimulator/SparseSimulator.h:126-148]()

## Operation Queuing System

The SparseSimulator implements an advanced operation queuing system to minimize expensive wavefunction reconstructions:

### Gate Categories and Commutation Rules

| Gate Type | Queue Storage | Commutation Rules |
|-----------|---------------|-------------------|
| **Hadamard (H)** | `bool _queue_H[i]` | `HH = I`, anti-commutes with Y |
| **X Rotation** | `double _angles_Rx[i]` | Commutes with X, anti-commutes with Y |
| **Y Rotation** | `double _angles_Ry[i]` | Commutes with Y, anti-commutes with X |
| **Phase/Permutation** | `std::list<operation>` | Applied in batch operations |

### Execution Strategy

```mermaid
graph TD
    subgraph "Gate Application"
        GATE["Apply Gate G"]
        CHECK{"Can queue G?"}
    end
    
    subgraph "Queuing Logic"
        COMMUTE{"G commutes with<br/>queued operations?"}
        QUEUE["Add to queue"]
        EXECUTE["Execute conflicting ops"]
    end
    
    subgraph "Batch Execution"
        PHASE["Execute phase_and_permute()"]
        SINGLE["Execute single-qubit ops"]
        WAVEFUNCTION["Reconstruct wavefunction"]
    end
    
    GATE --> CHECK
    CHECK -->|Yes| COMMUTE
    COMMUTE -->|Yes| QUEUE
    COMMUTE -->|No| EXECUTE
    CHECK -->|No| PHASE
    EXECUTE --> PHASE
    PHASE --> SINGLE
    SINGLE --> WAVEFUNCTION
```

Sources: [src/Simulation/NativeSparseSimulator/SparseSimulator.h:725-735](), [src/Simulation/NativeSparseSimulator/SparseSimulator.h:810-825]()

## C API Interface for Interoperability

The C API provides a bridge between the C++ implementation and higher-level languages:

### Core API Functions

| Function | Purpose | C++ Target |
|----------|---------|------------|
| `init_cpp(num_qubits)` | Create simulator instance | `createSimulator()` |
| `destroy_cpp(sim_id)` | Clean up simulator | `destroySimulator()` |
| `X_cpp(sim_id, q)` | Apply X gate | `SparseSimulator::X()` |
| `MCX_cpp(sim_id, n, c, q)` | Multi-controlled X | `SparseSimulator::MCX()` |
| `Dump_cpp(sim_id, callback)` | Dump wavefunction | `SparseSimulator::dump_all()` |

### Simulator Factory Pattern

```mermaid
graph TB
    subgraph "Factory Management"
        FACTORY["factory.hpp"]
        CREATE["createSimulator(num_qubits)"]
        GET["getSimulator(sim_id)"]
        DESTROY["destroySimulator(sim_id)"]
    end
    
    subgraph "Simulator Storage"
        VECTOR["std::vector<std::shared_ptr<SparseSimulator>>"]
        ID["simulator_id_type"]
    end
    
    subgraph "C API Layer"
        INIT["init_cpp()"]
        GATES["Gate functions<br/>(X_cpp, MCX_cpp, etc.)"]
        MEASURE["Measurement functions<br/>(M_cpp, Measure_cpp)"]
        DUMP["Dump functions<br/>(Dump_cpp, QubitIds_cpp)"]
    end
    
    CREATE --> VECTOR
    GET --> VECTOR
    DESTROY --> VECTOR
    VECTOR --> ID
    
    INIT --> CREATE
    GATES --> GET
    MEASURE --> GET
    DUMP --> GET
```

Sources: [src/Simulation/NativeSparseSimulator/capi.cpp:25-34](), [src/Simulation/NativeSparseSimulator/capi.hpp:19-138]()

## Build System Integration

The SparseSimulator integrates with the broader Q# runtime build system:

### Cross-Platform Native Libraries

```mermaid
graph LR
    subgraph "Source"
        CPP["SparseSimulator.h<br/>capi.cpp<br/>quantum_state.hpp"]
    end
    
    subgraph "Build Process"
        CMAKE["CMakeLists.txt<br/>- Microsoft.Quantum.SparseSimulator.Runtime<br/>- Security flags<br/>- AVX2 optimizations"]
    end
    
    subgraph "Output Libraries"
        WIN["Microsoft.Quantum.SparseSimulator.Runtime.dll"]
        LINUX["libMicrosoft.Quantum.SparseSimulator.Runtime.so"]
        MAC["libMicrosoft.Quantum.SparseSimulator.Runtime.dylib"]
    end
    
    subgraph "Distribution"
        PROPS["Simulators.Dev.props<br/>CopyNativeDlls target"]
        NUGET["NuGet packages"]
    end
    
    CPP --> CMAKE
    CMAKE --> WIN
    CMAKE --> LINUX
    CMAKE --> MAC
    WIN --> PROPS
    LINUX --> PROPS
    MAC --> PROPS
    PROPS --> NUGET
```

### Security and Optimization Features

- **Control Flow Guard**: Windows security feature enabled via `/guard:cf`
- **Spectre Mitigation**: Hardware vulnerability protection
- **AVX2 Optimizations**: SIMD vectorization for performance
- **Static Runtime**: Self-contained deployment without runtime dependencies

Sources: [src/Simulation/NativeSparseSimulator/CMakeLists.txt:20-36](), [src/Common/cmake/secure_dependencies.cmake:3-17](), [src/Simulation/Common/Simulators.Dev.props:32-36]()

---

# Page: ToffoliSimulator

# ToffoliSimulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Simulation/Core/Extensions.cs](src/Simulation/Core/Extensions.cs)
- [src/Simulation/Simulators.Tests/DiagnosticsWrappers.qs](src/Simulation/Simulators.Tests/DiagnosticsWrappers.qs)
- [src/Simulation/Simulators.Tests/ToffoliSimulatorTests.cs](src/Simulation/Simulators.Tests/ToffoliSimulatorTests.cs)
- [src/Simulation/Simulators/QCTraceSimulator/InterfaceUtils.cs](src/Simulation/Simulators/QCTraceSimulator/InterfaceUtils.cs)
- [src/Simulation/Simulators/QuantumSimulator/Dump.cs](src/Simulation/Simulators/QuantumSimulator/Dump.cs)
- [src/Simulation/Simulators/ToffoliSimulator/ToffoliSimulator.cs](src/Simulation/Simulators/ToffoliSimulator/ToffoliSimulator.cs)

</details>



The `ToffoliSimulator` is a specialized quantum simulator that implements classical reversible computation using boolean state representation. This simulator is optimized for quantum algorithms that can be decomposed into Toffoli gates and other reversible classical operations, providing high performance for circuits that remain in the computational basis throughout execution.

This document covers the `ToffoliSimulator` implementation, its constraints, and usage patterns. For full-state quantum simulation, see [QuantumSimulator](#2.1). For resource estimation of quantum programs, see [QCTraceSimulator](#2.4).

## Architecture Overview

The `ToffoliSimulator` implements a classical boolean circuit simulator that can efficiently execute quantum programs constrained to reversible classical operations.

```mermaid
graph TB
    subgraph "ToffoliSimulator Core"
        TS["ToffoliSimulator"]
        State["bool[] State"]
        BorrowedStates["Dictionary<int, Stack<bool>> borrowedQubitStates"]
        DumpFormat["ToffoliDumpFormat DumpFormat"]
    end
    
    subgraph "Operation Implementations"
        TSRelease["TSRelease"]
        TSBorrow["TSBorrow"]
        TSReturn["TSReturn"]
    end
    
    subgraph "Base Infrastructure"
        SimulatorBase["SimulatorBase"]
        QubitManager["QubitManager"]
        IQSharpCore["IQSharpCore"]
    end
    
    subgraph "State Management"
        DoX["DoX(Qubit q)"]
        GetX["GetX(Qubit q)"]
        DoSwap["DoSwap(Qubit q1, Qubit q2)"]
        GetParity["GetParity(IEnumerable<Qubit> qubits)"]
    end
    
    TS --> State
    TS --> BorrowedStates
    TS --> DumpFormat
    TS --> TSRelease
    TS --> TSBorrow
    TS --> TSReturn
    TS --> SimulatorBase
    TS --> QubitManager
    TS --> IQSharpCore
    TS --> DoX
    TS --> GetX
    TS --> DoSwap
    TS --> GetParity
```

Sources: [src/Simulation/Simulators/ToffoliSimulator/ToffoliSimulator.cs:27-54](), [src/Simulation/Simulators/ToffoliSimulator/ToffoliSimulator.cs:372-496]()

## State Representation

The `ToffoliSimulator` maintains quantum state as a simple boolean array where each element represents a qubit in the computational basis.

### Core State Structure

| Component | Type | Purpose |
|-----------|------|---------|
| `State` | `bool[]` | Primary qubit states (true = \|1⟩, false = \|0⟩) |
| `borrowedQubitStates` | `Dictionary<int, Stack<bool>>` | Tracks borrowed qubit original states |
| `DEFAULT_QUBIT_COUNT` | `uint` (65536) | Default simulation capacity |

```mermaid
graph LR
    subgraph "Qubit State Management"
        QubitId0["Qubit ID 0"]
        QubitId1["Qubit ID 1"]
        QubitIdN["Qubit ID N"]
        
        State0["State[0] = false"]
        State1["State[1] = true"]
        StateN["State[N] = false"]
        
        BorrowStack0["BorrowedStates[0]<br/>Stack<bool>"]
        BorrowStack1["BorrowedStates[1]<br/>Stack<bool>"]
    end
    
    QubitId0 --> State0
    QubitId1 --> State1
    QubitIdN --> StateN
    
    QubitId0 --> BorrowStack0
    QubitId1 --> BorrowStack1
```

Sources: [src/Simulation/Simulators/ToffoliSimulator/ToffoliSimulator.cs:68-72](), [src/Simulation/Simulators/ToffoliSimulator/ToffoliSimulator.cs:52-53]()

### State Operations

The simulator provides basic state manipulation methods:

- `DoX(Qubit q)`: Flips the boolean state of a qubit
- `GetX(Qubit q)`: Reads the boolean state of a qubit  
- `DoSwap(Qubit q1, Qubit q2)`: Exchanges states between two qubits
- `GetParity(IEnumerable<Qubit> qubits)`: Computes XOR of multiple qubit states

Sources: [src/Simulation/Simulators/ToffoliSimulator/ToffoliSimulator.cs:74-104]()

## Supported Operations and Constraints

The `ToffoliSimulator` enforces strict constraints on quantum operations to maintain classical reversibility.

### Rotation Constraints

```mermaid
graph TD
    Rotation["Rotation Input<br/>exp(i*θ*σ_axis)"]
    
    CheckAngle["Check: θ = k*(π/2)<br/>where k is integer"]
    
    CheckAxis["Check Axis"]
    AxisX["Pauli.PauliX"]
    AxisI["Pauli.PauliI"]
    AxisYZ["Pauli.PauliY/Z"]
    
    ValidX["Valid: X gate<br/>(k odd)"]
    ValidI["Valid: Identity<br/>(k even)"]
    Invalid["Invalid:<br/>Throw Exception"]
    
    Rotation --> CheckAngle
    CheckAngle --> CheckAxis
    CheckAxis --> AxisX
    CheckAxis --> AxisI
    CheckAxis --> AxisYZ
    
    AxisX --> ValidX
    AxisI --> ValidI
    AxisYZ --> Invalid
```

The `CheckRotation` method validates that rotations conform to these constraints:

- Angles must be multiples of π/2
- Non-identity rotations only allowed around X-axis
- Y and Z rotations that aren't identity are rejected

Sources: [src/Simulation/Simulators/ToffoliSimulator/ToffoliSimulator.cs:173-197](), [src/Simulation/Simulators/ToffoliSimulator/ToffoliSimulator.cs:213-271]()

### Control Qubit Validation

The simulator implements strict validation for controlled operations:

- `CheckControlQubits(IQArray<Qubit> ctrls, Qubit target)`: Validates single-target controlled ops
- `CheckControlQubits(IQArray<Qubit> ctrls, IQArray<Qubit> targets)`: Validates multi-target controlled ops
- `VerifyControlCondition(IQArray<Qubit> ctrls)`: Ensures all control qubits are in |1⟩ state

Sources: [src/Simulation/Simulators/ToffoliSimulator/ToffoliSimulator.cs:108-160]()

## Resource Management

### Qubit Lifecycle Operations

The simulator implements custom resource management through inner classes:

```mermaid
graph TB
    subgraph "Qubit Allocation"
        Allocate["QubitManager.Allocate()"]
        AllocateResult["Qubit with State[id] = false"]
    end
    
    subgraph "Qubit Borrowing"
        TSBorrow["TSBorrow.Apply()"]
        BorrowQubit["BorrowQubit(q)"]
        SaveState["Push original state to stack"]
    end
    
    subgraph "Qubit Return"
        TSReturn["TSReturn.Apply(q)"]
        ReturnQubit["ReturnQubit(q)"]
        ValidateState["Validate state matches original"]
        PopStack["Pop from borrowed stack"]
    end
    
    subgraph "Qubit Release"
        TSRelease["TSRelease.Apply(q)"]
        CheckZero["Check State[q.Id] == false"]
        ReleaseQubit["QubitManager.Release(q)"]
    end
    
    Allocate --> AllocateResult
    TSBorrow --> BorrowQubit
    BorrowQubit --> SaveState
    TSReturn --> ReturnQubit
    ReturnQubit --> ValidateState
    ValidateState --> PopStack
    TSRelease --> CheckZero
    CheckZero --> ReleaseQubit
```

Sources: [src/Simulation/Simulators/ToffoliSimulator/ToffoliSimulator.cs:372-496]()

### Borrowing State Tracking

The simulator maintains a sophisticated borrowing system:

- `BorrowQubit(Qubit q)`: Records original state before borrowing
- `ReturnQubit(Qubit q)`: Validates qubit returned in original state
- Uses `Stack<bool>` per qubit to support nested borrowing

Sources: [src/Simulation/Simulators/ToffoliSimulator/ToffoliSimulator.cs:274-328]()

## State Dumping and Diagnostics

### Dump Formats

The simulator supports multiple output formats via `ToffoliDumpFormat` enum:

| Format | Description | Use Case |
|--------|-------------|----------|
| `Bits` | Binary representation | Human-readable for small states |
| `Hex` | Hexadecimal representation | Compact for larger states |
| `Automatic` | Format chosen based on state size | General purpose |

### Dump Implementation

```mermaid
graph LR
    subgraph "State Dumping Pipeline"
        DumpState["DumpState(long[] ids, string filename)"]
        SelectData["Extract State[id] for each id"]
        ChooseFormat["Apply DumpFormat logic"]
        
        BitsDump["DumpAsBits()"]
        HexDump["DumpAsHex()"]
        AutoDump["Dump() - automatic selection"]
        
        Output["Output to file or console"]
    end
    
    DumpState --> SelectData
    SelectData --> ChooseFormat
    ChooseFormat --> BitsDump
    ChooseFormat --> HexDump
    ChooseFormat --> AutoDump
    BitsDump --> Output
    HexDump --> Output
    AutoDump --> Output
```

Sources: [src/Simulation/Simulators/ToffoliSimulator/ToffoliSimulator.cs:336-367](), [src/Simulation/Simulators.Tests/ToffoliSimulatorTests.cs:232-319]()

## Usage Patterns and Testing

### Basic Operation Testing

The test suite demonstrates typical usage patterns:

- Constructor validation with `DEFAULT_QUBIT_COUNT`
- Measurement operations returning `Result.Zero` or `Result.One`
- X gate operations including adjoint and controlled variants
- SWAP operations for qubit state exchange

### Advanced Functionality

- Rotation operations with validation
- Controlled operation testing with multiple control qubits
- Borrowing/return cycle validation
- State dumping in different formats

Sources: [src/Simulation/Simulators.Tests/ToffoliSimulatorTests.cs:28-229]()

### Integration with Q# Testing Framework

The simulator integrates with the Q# testing infrastructure through operations like:

- `OperationsTestHelper.applyTestShell()` for basic gate testing
- `OperationsTestHelper.ctrlTestShell()` for controlled operation testing
- Custom test operations for validation scenarios

Sources: [src/Simulation/Simulators.Tests/ToffoliSimulatorTests.cs:68-136](), [src/Simulation/Simulators.Tests/DiagnosticsWrappers.qs:7-9]()

## Limitations and Error Handling

### Operation Restrictions

The `ToffoliSimulator` throws exceptions for unsupported operations:

- `InvalidOperationException` for non-π/2 rotations
- `InvalidOperationException` for Y/Z rotations that aren't identity
- `ReleasedQubitsAreNotInZeroState` for improper qubit release
- `ExecutionFailException` for borrowed qubits returned in wrong state

### Performance Characteristics

- Memory usage: 1 byte per allocated qubit
- No time overhead from allocating additional qubits
- Fixed capacity determined at construction (no dynamic resizing)

Sources: [src/Simulation/Simulators/ToffoliSimulator/ToffoliSimulator.cs:46-50](), [src/Simulation/Simulators.Tests/ToffoliSimulatorTests.cs:164-176]()

---

# Page: QCTraceSimulator

# QCTraceSimulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Simulation/QCTraceSimulator/QCTraceSimulatorCore.cs](src/Simulation/QCTraceSimulator/QCTraceSimulatorCore.cs)
- [src/Simulation/QCTraceSimulator/QubitManagerRestrictedReuse.cs](src/Simulation/QCTraceSimulator/QubitManagerRestrictedReuse.cs)
- [src/Simulation/QCTraceSimulator/TraceableQubitFactory.cs](src/Simulation/QCTraceSimulator/TraceableQubitFactory.cs)
- [src/Simulation/QCTraceSimulator/TraceableQubitManager.cs](src/Simulation/QCTraceSimulator/TraceableQubitManager.cs)
- [src/Simulation/Simulators/QCTraceSimulator/QCTraceSimulator.cs](src/Simulation/Simulators/QCTraceSimulator/QCTraceSimulator.cs)
- [src/Simulation/Simulators/QCTraceSimulator/QCTraceSimulatorImpl.cs](src/Simulation/Simulators/QCTraceSimulator/QCTraceSimulatorImpl.cs)
- [src/Simulation/Simulators/ToffoliSimulator/Measure.cs](src/Simulation/Simulators/ToffoliSimulator/Measure.cs)

</details>



The QCTraceSimulator is a quantum simulator designed for resource estimation and performance analysis of Q# programs without performing full quantum state simulation. It traces the execution of quantum operations to collect metrics such as gate counts, circuit depth, qubit usage, and operation call graphs, making it essential for understanding the resource requirements of quantum algorithms.

This simulator is distinct from other simulators in the Q# ecosystem: for full quantum state simulation, see [QuantumSimulator](#2.1); for classical reversible logic simulation, see [ToffoliSimulator](#2.3); for sparse state simulation, see [SparseSimulator](#2.2).

## Architecture Overview

The QCTraceSimulator follows a modular architecture built around a core tracing engine with pluggable listener components that collect different types of metrics.

**QCTraceSimulator Architecture**
```mermaid
graph TB
    subgraph "Public Interface"
        QTS["QCTraceSimulator"]
        CONFIG["QCTraceSimulatorConfiguration"]
    end
    
    subgraph "Implementation Layer"
        IMPL["QCTraceSimulatorImpl"]
        CORE["QCTraceSimulatorCore"]
    end
    
    subgraph "Listener Components"
        POC["PrimitiveOperationsCounter"]
        DC["DepthCounter"]
        WC["WidthCounter"]
        DIUC["DistinctInputsChecker"]
        IQUC["InvalidatedQubitsUseChecker"]
    end
    
    subgraph "Qubit Management"
        TQM["TraceableQubitManager"]
        RTQM["RestrictedTraceableQubitManager"]
        TQF["TraceableQubitFactory"]
    end
    
    QTS --> IMPL
    CONFIG --> IMPL
    IMPL --> CORE
    CORE --> POC
    CORE --> DC
    CORE --> WC
    CORE --> DIUC
    CORE --> IQUC
    IMPL --> TQM
    IMPL --> RTQM
    TQM --> TQF
    RTQM --> TQF
```

Sources: [src/Simulation/Simulators/QCTraceSimulator/QCTraceSimulator.cs:201-458](), [src/Simulation/Simulators/QCTraceSimulator/QCTraceSimulatorImpl.cs:19-279](), [src/Simulation/QCTraceSimulator/QCTraceSimulatorCore.cs:62-461]()

## Core Components

The simulator's core functionality is implemented through several key classes that work together to trace quantum operations and collect metrics.

**Core Component Relationships**
```mermaid
graph LR
    subgraph "QCTraceSimulatorImpl"
        IMPL_INIT["Constructor\nInitializeQCTracerCoreListeners"]
        IMPL_OPS["Primitive Operations\nRFrac, CX, Measure"]
        IMPL_METRICS["Metric Access\nGetMetric, GetMetricStatistic"]
    end
    
    subgraph "QCTraceSimulatorCore"
        CORE_QB["Qubit Lifecycle\nAllocate, Release, Borrow"]
        CORE_OPS["Operation Callbacks\nOnOperationStart, OnOperationEnd"]
        CORE_PRIM["DoPrimitiveOperation"]
        CORE_MEAS["Measurement\nMeasure, Assert, ForceMeasure"]
    end
    
    subgraph "IQCTraceSimulatorListener"
        LISTENER_CB["OnOperationStart\nOnOperationEnd\nOnPrimitiveOperation"]
        LISTENER_QB["OnAllocate\nOnRelease\nOnBorrow\nOnReturn"]
    end
    
    IMPL_INIT --> CORE_QB
    IMPL_OPS --> CORE_PRIM
    IMPL_METRICS --> LISTENER_CB
    CORE_OPS --> LISTENER_CB
    CORE_PRIM --> LISTENER_CB
    CORE_QB --> LISTENER_QB
```

Sources: [src/Simulation/Simulators/QCTraceSimulator/QCTraceSimulatorImpl.cs:66-113](), [src/Simulation/QCTraceSimulator/QCTraceSimulatorCore.cs:90-123](), [src/Simulation/QCTraceSimulator/QCTraceSimulatorCore.cs:405-460]()

### QCTraceSimulatorCore

The `QCTraceSimulatorCore` class serves as the central orchestrator that drives quantum program execution without simulating the actual quantum state. Instead of maintaining quantum amplitudes, it relies on user-provided measurement constraints to determine measurement outcomes.

| Component | Responsibility |
|-----------|----------------|
| Qubit Management | Allocates, releases, borrows, and returns qubits via `IQubitManager` |
| Operation Tracking | Calls listeners on operation start/end via `OnOperationStart`/`OnOperationEnd` |
| Primitive Operations | Notifies listeners of primitive gate executions via `DoPrimitiveOperation` |
| Measurement Logic | Handles measurements using constraints from `Assert`, `AssertProb`, `ForceMeasure` |

Sources: [src/Simulation/QCTraceSimulator/QCTraceSimulatorCore.cs:62-123](), [src/Simulation/QCTraceSimulator/QCTraceSimulatorCore.cs:250-317]()

### Listener System

The simulator uses a modular listener system where each listener implements `IQCTraceSimulatorListener` to collect specific types of metrics:

| Listener | Metrics Collected | Configuration Flag |
|----------|-------------------|-------------------|
| `PrimitiveOperationsCounter` | Gate counts by type (CNOT, QubitClifford, R, T, Measure) | `UsePrimitiveOperationsCounter` |
| `DepthCounter` | Circuit depth and execution time | `UseDepthCounter` |
| `WidthCounter` | Number of qubits used | `UseWidthCounter` |
| `DistinctInputsChecker` | Validates distinct qubit inputs | `UseDistinctInputsChecker` |
| `InvalidatedQubitsUseChecker` | Detects use of invalidated qubits | `UseInvalidatedQubitsUseChecker` |

Sources: [src/Simulation/Simulators/QCTraceSimulator/QCTraceSimulatorImpl.cs:131-161](), [src/Simulation/Simulators/QCTraceSimulator/QCTraceSimulator.cs:54-138]()

## Configuration and Setup

The `QCTraceSimulatorConfiguration` class controls which metrics are collected and how the simulator behaves.

### Key Configuration Options

```csharp
// Enable/disable metric collection components
UseDistinctInputsChecker = false;
UseInvalidatedQubitsUseChecker = false;
UsePrimitiveOperationsCounter = false;
UseDepthCounter = false;
UseWidthCounter = false;

// Optimization settings
OptimizeDepth = false;  // false = optimize for width, true = optimize for depth
EnableRestrictedReuse = false;  // Use restricted qubit reuse manager

// Measurement behavior
ThrowOnUnconstrainedMeasurement = true;  // Throw exception on unconstrained measurements
CallStackDepthLimit = uint.MaxValue;  // Limit call graph depth tracking

// Gate timing for depth calculations
TraceGateTimes = GateTimes.TGatesOnly;  // Dictionary<PrimitiveOperationsGroups, double>
```

### Primitive Operations Groups

The simulator categorizes quantum operations into five primitive groups for counting and timing:

| Group | Description | Examples |
|-------|-------------|----------|
| `CNOT` | Controlled Pauli X gate | CNOT, CX |
| `QubitClifford` | Single-qubit Clifford and Pauli gates | X, Y, Z, H, S |
| `R` | Single-qubit rotations (excluding T and Clifford) | Rx, Ry, Rz with arbitrary angles |
| `T` | T gate and its variants | T, T_x = H.T.H, T_y = Hy.T.Hy |
| `Measure` | All measurement operations | Measure, M |

Sources: [src/Simulation/Simulators/QCTraceSimulator/QCTraceSimulator.cs:20-46](), [src/Simulation/Simulators/QCTraceSimulator/QCTraceSimulator.cs:52-138]()

## Metrics and Statistics Collection

The simulator collects metrics for each edge in the operation call graph, where an edge represents one operation calling another with specific functor variants (Body, Adjoint, Controlled, ControlledAdjoint).

### Metric Access Pattern

```csharp
// Get well-defined metric for top-level operation
double count = simulator.GetMetric<Microsoft.Quantum.Intrinsic.X>("CNOT");

// Get metric for specific call graph edge
double depth = simulator.GetMetric<ChildOp, ParentOp>("Depth", 
    OperationFunctor.Controlled, OperationFunctor.Body);

// Get statistics when metric values vary
double avgCount = simulator.GetMetricStatistic<MyOperation>(
    "CNOT", StatisticsNames.Average);
```

### Statistics Computed

For each metric, the simulator computes multiple statistics on-the-fly rather than storing all individual values:

- Minimum, Maximum, Average values
- Count of observations
- Sum of all values

Sources: [src/Simulation/Simulators/QCTraceSimulator/QCTraceSimulator.cs:238-376](), [src/Simulation/Simulators/QCTraceSimulator/QCTraceSimulatorImpl.cs:33-59]()

## Measurement Handling

Unlike other simulators, QCTraceSimulator does not maintain quantum state. Instead, it uses a constraint-based system where users specify measurement outcomes through `Assert`, `AssertProb`, and `ForceMeasure` operations.

**Measurement Constraint Flow**
```mermaid
graph TD
    ASSERT["Assert/AssertProb\nUser specifies expected outcome"]
    FORCE["ForceMeasure\nUser forces specific outcome"]
    CONSTRAINT["QubitConstraint\nStores measurement constraint"]
    MEASURE["Measure Operation\nChecks constraints"]
    
    OUTCOME_CONSTRAINED["Constrained Outcome\nReturn specified result"]
    OUTCOME_UNCONSTRAINED["Unconstrained Outcome\nReturn Result.Zero or throw"]
    
    ASSERT --> CONSTRAINT
    FORCE --> CONSTRAINT
    CONSTRAINT --> MEASURE
    MEASURE --> OUTCOME_CONSTRAINED
    MEASURE --> OUTCOME_UNCONSTRAINED
    
    UNCONSTRAINED_CHECK{"Constraint\nexists?"}
    MEASURE --> UNCONSTRAINED_CHECK
    UNCONSTRAINED_CHECK -->|Yes| OUTCOME_CONSTRAINED
    UNCONSTRAINED_CHECK -->|No| OUTCOME_UNCONSTRAINED
```

### Constraint Types

| Method | Constraint Type | Behavior |
|--------|----------------|----------|
| `Assert(observable, qubits, result)` | Assert with probability 1.0 | Always returns specified result |
| `AssertProb(observable, qubits, result, prob)` | Assert with given probability | Returns result with specified probability |
| `ForceMeasure(observable, qubits, result)` | Force | Always returns specified result |

### Unconstrained Measurements

When a measurement has no associated constraint:
- If `ThrowOnUnconstrainedMeasurement = true`: Throws `UnconstrainedMeasurementException`
- If `ThrowOnUnconstrainedMeasurement = false`: Returns `Result.Zero` and increments counter

Sources: [src/Simulation/QCTraceSimulator/QCTraceSimulatorCore.cs:250-317](), [src/Simulation/QCTraceSimulator/QCTraceSimulatorCore.cs:322-355]()

## Qubit Management Integration

The simulator integrates with specialized qubit managers that support tracing data and restricted reuse patterns.

### Qubit Manager Types

| Manager | Purpose | Optimization |
|---------|---------|--------------|
| `TraceableQubitManager` | Standard tracing with qubit reuse | Configurable depth vs. width optimization |
| `RestrictedTraceableQubitManager` | Restricted reuse for more accurate resource estimation | Prevents qubit reuse across operation boundaries |

### Traceable Qubit System

The simulator uses `TraceableQubit` objects that carry additional tracing data for each listener:

```mermaid
graph LR
    TQF["TraceableQubitFactory"]
    TQ["TraceableQubit"]
    TD["TraceData[]"]
    
    CONSTRAINT["QubitConstraint\n[0]"]
    LISTENER1["Listener1 Data\n[1]"]
    LISTENER2["Listener2 Data\n[2]"]
    LISTENERN["ListenerN Data\n[N]"]
    
    TQF --> TQ
    TQ --> TD
    TD --> CONSTRAINT
    TD --> LISTENER1
    TD --> LISTENER2
    TD --> LISTENERN
```

Each qubit carries an array of tracing data where:
- Index 0: `QubitConstraint` for measurement predictions
- Index 1+: Listener-specific data for metric collection

Sources: [src/Simulation/QCTraceSimulator/TraceableQubitManager.cs:21-73](), [src/Simulation/QCTraceSimulator/TraceableQubitFactory.cs:13-41](), [src/Simulation/QCTraceSimulator/QCTraceSimulatorCore.cs:115-121]()

---

# Page: Qubit Management

# Qubit Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Simulation/Common/AssemblyInfo.cs](src/Simulation/Common/AssemblyInfo.cs)
- [src/Simulation/Common/Factory.cs](src/Simulation/Common/Factory.cs)
- [src/Simulation/Common/IQuantumProcessor.cs](src/Simulation/Common/IQuantumProcessor.cs)
- [src/Simulation/Common/IQubitManager.cs](src/Simulation/Common/IQubitManager.cs)
- [src/Simulation/Common/QubitManager.cs](src/Simulation/Common/QubitManager.cs)
- [src/Simulation/Core/Properties/AssemblyInfo.cs](src/Simulation/Core/Properties/AssemblyInfo.cs)
- [src/Simulation/Simulators.Tests/OperationsTestHelper.cs](src/Simulation/Simulators.Tests/OperationsTestHelper.cs)
- [src/Simulation/Simulators.Tests/QubitManagerTests.cs](src/Simulation/Simulators.Tests/QubitManagerTests.cs)

</details>



This document covers the core qubit allocation, lifecycle management, and resource tracking infrastructure used across all quantum simulators in the Microsoft Quantum Development Kit. The qubit management system provides efficient O(1) allocation and release operations, implements a sophisticated borrowing mechanism for temporary qubit access, and maintains strict resource tracking to prevent memory leaks.

For information about specific simulator implementations that use this qubit management system, see [Quantum Simulators](#2). For details about the quantum processor interface that interacts with managed qubits, see the `IQuantumProcessor` documentation.

## System Architecture

The qubit management system is built around the `QubitManager` class which implements the `IQubitManager` interface. This design provides a centralized resource management layer that all quantum simulators can utilize.

```mermaid
graph TB
    subgraph "Core Components"
        IQM["IQubitManager<br/>Interface"]
        QM["QubitManager<br/>Main Implementation"]
        SF["StackFrame<br/>Operation Scope Tracking"]
        QNO["QubitNonAbstract<br/>Concrete Qubit Instance"]
    end
    
    subgraph "Configuration Options"
        MEC["MayExtendCapacity<br/>Dynamic Growth"]
        ER["EncourageReuse<br/>Memory Strategy"]
        DB["DisableBorrowing<br/>Simplified Mode"]
    end
    
    subgraph "Core Operations"
        ALLOC["Allocate()<br/>Permanent Assignment"]
        REL["Release()<br/>Return to Pool"]
        BORR["Borrow()<br/>Temporary Access"]
        RET["Return()<br/>End Temporary Access"]
        DIS["Disable()<br/>Permanent Removal"]
    end
    
    subgraph "State Tracking"
        QA["qubits[]<br/>State Array"]
        STATS["NumAllocatedQubits<br/>NumDisabledQubits<br/>Counters"]
        STACK["operationStack<br/>Scope Management"]
    end
    
    IQM --> QM
    QM --> SF
    QM --> QNO
    QM --> MEC
    QM --> ER
    QM --> DB
    QM --> ALLOC
    QM --> REL
    QM --> BORR
    QM --> RET
    QM --> DIS
    QM --> QA
    QM --> STATS
    QM --> STACK
```

Sources: [src/Simulation/Common/QubitManager.cs:21-50](), [src/Simulation/Common/IQubitManager.cs:9-48]()

## Qubit Lifecycle and State Management

The `QubitManager` tracks qubits through multiple states using an efficient array-based representation. Each qubit can be in one of several states: free, allocated, disabled, or allocated for borrowing.

```mermaid
stateDiagram-v2
    [*] --> Free
    Free --> Allocated : Allocate()
    Free --> AllocatedForBorrowing : Borrow() when needed
    Allocated --> Free : Release()
    Allocated --> Disabled : Disable()
    AllocatedForBorrowing --> Free : Return() when refcount=0
    AllocatedForBorrowing --> AllocatedForBorrowing : Borrow() increments refcount
    Disabled --> [*] : Permanent removal
    
    note right of Free
        qubits[i] < Allocated constant
        Points to next free qubit
    end note
    
    note right of Allocated
        qubits[i] = Allocated constant
        Assigned to user operations
    end note
    
    note right of AllocatedForBorrowing
        qubits[i] >= AllocatedForBorrowing
        Reference counted borrowing
    end note
    
    note right of Disabled
        qubits[i] = Disabled constant
        Never reallocated
    end note
```

Sources: [src/Simulation/Common/QubitManager.cs:55-65](), [src/Simulation/Common/QubitManager.cs:227-250]()

## Allocation and Release Operations

The allocation system provides both single qubit and bulk allocation with automatic capacity management. The `QubitManager` maintains separate counters and uses an efficient free list implementation.

### Core Allocation Methods

| Method | Purpose | Complexity | Error Handling |
|--------|---------|------------|----------------|
| `Allocate()` | Single qubit allocation | O(1) | Throws `NotEnoughQubits` |
| `Allocate(long count)` | Bulk allocation | O(n) | Rolls back on failure |
| `Release(Qubit)` | Single qubit release | O(1) | Validates qubit state |
| `Release(IQArray<Qubit>)` | Bulk release | O(n) | Processes all qubits |

The allocation process follows this workflow:

```mermaid
flowchart TD
    START["Allocation Request"]
    CHECK_FREE["Check if free != None"]
    EXTEND["MayExtendCapacity?"]
    GROW["UpdateQubitCapacity(oldSize * 2)"]
    CREATE["CreateQubitObject(free)"]
    UPDATE_FREE["free = qubits[free]"]
    MARK_ALLOC["qubits[temp] = Allocated"]
    UPDATE_COUNT["NumAllocatedQubits++"]
    TRACK_SCOPE["Add to operationStack locals"]
    ERROR["Throw NotEnoughQubits"]
    END["Return Qubit"]
    
    START --> CHECK_FREE
    CHECK_FREE -->|free == None| EXTEND
    CHECK_FREE -->|free available| CREATE
    EXTEND -->|true| GROW
    EXTEND -->|false| ERROR
    GROW --> CREATE
    CREATE --> UPDATE_FREE
    UPDATE_FREE --> MARK_ALLOC
    MARK_ALLOC --> UPDATE_COUNT
    UPDATE_COUNT --> TRACK_SCOPE
    TRACK_SCOPE --> END
```

Sources: [src/Simulation/Common/QubitManager.cs:324-445](), [src/Simulation/Common/QubitManager.cs:66-76]()

## Borrowing System

The borrowing system allows temporary access to already-allocated qubits without permanently allocating new ones. This is essential for quantum operations that need auxiliary qubits for intermediate computations.

### Stack Frame Management

The borrowing system uses a stack-based approach to track operation scope and prevent conflicts:

```mermaid
graph TD
    subgraph "Operation Stack"
        FRAME1["StackFrame 1<br/>Root Operation"]
        FRAME2["StackFrame 2<br/>Current Operation"]
        FRAME3["StackFrame 3<br/>Nested Operation"]
    end
    
    subgraph "StackFrame Contents"
        DATA["IApplyData<br/>Operation Arguments"]
        LOCALS["Dictionary&lt;Qubit, int&gt;<br/>Local Qubit References"]
        ARG_QUBITS["QubitsInArgument<br/>From Operation Parameters"]
    end
    
    subgraph "Borrowing Logic"
        IN_USE["QubitsInUse()<br/>Collect unavailable qubits"]
        FIND_AVAIL["Find available allocated qubits"]
        ALLOC_NEW["Allocate new if needed"]
        REF_COUNT["Increment reference count"]
    end
    
    FRAME1 --> FRAME2
    FRAME2 --> FRAME3
    FRAME3 --> DATA
    FRAME3 --> LOCALS
    FRAME3 --> ARG_QUBITS
    
    DATA --> IN_USE
    LOCALS --> IN_USE
    ARG_QUBITS --> IN_USE
    IN_USE --> FIND_AVAIL
    FIND_AVAIL --> ALLOC_NEW
    FIND_AVAIL --> REF_COUNT
```

Sources: [src/Simulation/Common/QubitManager.cs:80-159](), [src/Simulation/Common/QubitManager.cs:532-635]()

### Borrowing Process

The `Borrow()` method implements a sophisticated algorithm that prefers reusing allocated qubits over creating new ones:

1. **Collect In-Use Qubits**: Examine current stack frame to identify qubits that cannot be borrowed
2. **Search Available Qubits**: Iterate through allocated qubits not in the in-use set
3. **Reference Counting**: For qubits allocated specifically for borrowing, increment reference count
4. **Fallback Allocation**: If insufficient qubits available, allocate new ones marked as "for borrowing only"

Sources: [src/Simulation/Common/QubitManager.cs:575-635](), [src/Simulation/Common/QubitManager.cs:656-692]()

## Configuration Options

The `QubitManager` supports several configuration options that affect its behavior:

### Capacity Management

| Option | Default | Purpose | Impact |
|--------|---------|---------|---------|
| `MayExtendCapacity` | `false` | Allow dynamic growth | Enables unlimited qubit allocation |
| Initial Capacity | `8` minimum | Starting qubit pool size | Affects initial memory usage |
| Growth Factor | `2x` | Expansion multiplier | Exponential capacity growth |

### Memory Strategy

| Option | Default | Purpose | Impact |
|--------|---------|---------|---------|
| `EncourageReuse` | `true` | Immediate qubit reuse | LIFO vs FIFO allocation order |
| `DisableBorrowing` | `false` | Simplified operation | All borrows become allocations |

Sources: [src/Simulation/Common/QubitManager.cs:164-194](), [src/Simulation/Common/QubitManager.cs:47-50]()

## Integration with Quantum Simulators

The qubit management system integrates with quantum simulators through several key interfaces and patterns:

```mermaid
graph LR
    subgraph "Simulator Layer"
        SIM["SimulatorBase"]
        QS["QuantumSimulator"]
        SS["SparseSimulator"]
        TS["ToffoliSimulator"]
    end
    
    subgraph "Qubit Management"
        IQM["IQubitManager"]
        QM["QubitManager"]
    end
    
    subgraph "Quantum Operations"
        IQP["IQuantumProcessor"]
        GATES["Gate Operations<br/>X, Y, Z, H, etc."]
        MEASURE["Measurement Operations"]
    end
    
    subgraph "Operation Lifecycle"
        START["OnOperationStart()"]
        END["OnOperationEnd()"]
        STACK["Stack Management"]
    end
    
    SIM --> IQM
    QS --> QM
    SS --> QM
    TS --> QM
    
    IQM --> IQP
    QM --> START
    QM --> END
    QM --> STACK
    
    IQP --> GATES
    IQP --> MEASURE
```

Sources: [src/Simulation/Common/IQubitManager.cs:37-47](), [src/Simulation/Common/IQuantumProcessor.cs:14-17]()

### Operation Scope Tracking

The qubit manager integrates with the quantum operation execution model through callback methods:

- `OnOperationStart(ICallable, IApplyData)`: Called when quantum operations begin, creates new stack frame
- `OnOperationEnd(ICallable, IApplyData)`: Called when operations complete, pops stack frame

This integration ensures that borrowed qubits are properly scoped to their containing operations and prevents resource leaks.

Sources: [src/Simulation/Common/QubitManager.cs:107-121](), [src/Simulation/Simulators.Tests/QubitManagerTests.cs:245-301]()

---

# Page: QIR System

# QIR System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [Cargo.lock](Cargo.lock)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [bootstrap.ps1](bootstrap.ps1)
- [build/ci-codecheck.yml](build/ci-codecheck.yml)
- [build/ci.yml](build/ci.yml)
- [src/Qir/Common/cmake/qir_cmake_include.cmake](src/Qir/Common/cmake/qir_cmake_include.cmake)
- [src/Qir/Runtime/prerequisites.ps1](src/Qir/Runtime/prerequisites.ps1)
- [src/Qir/Samples/CMakeLists.txt](src/Qir/Samples/CMakeLists.txt)
- [src/Qir/Samples/StandaloneInputReference/qir-driver.cpp](src/Qir/Samples/StandaloneInputReference/qir-driver.cpp)
- [src/Qir/Tests/CMakeLists.txt](src/Qir/Tests/CMakeLists.txt)
- [src/Qir/Tests/QIR-static/qir-driver.cpp](src/Qir/Tests/QIR-static/qir-driver.cpp)
- [src/Qir/check-sources-formatted.ps1](src/Qir/check-sources-formatted.ps1)
- [src/Qir/qir-utils.ps1](src/Qir/qir-utils.ps1)
- [src/Simulation/Native/CMakeLists.txt](src/Simulation/Native/CMakeLists.txt)
- [src/Simulation/Native/build-native-simulator.ps1](src/Simulation/Native/build-native-simulator.ps1)
- [src/Simulation/Native/prerequisites.ps1](src/Simulation/Native/prerequisites.ps1)
- [src/Simulation/Native/src/CMakeLists.txt](src/Simulation/Native/src/CMakeLists.txt)
- [src/Simulation/Native/src/simulator/CMakeLists.txt](src/Simulation/Native/src/simulator/CMakeLists.txt)
- [src/Simulation/NativeSparseSimulator/build.ps1](src/Simulation/NativeSparseSimulator/build.ps1)
- [src/Simulation/qdk_sim_rs/Cargo.toml](src/Simulation/qdk_sim_rs/Cargo.toml)
- [src/Simulation/qdk_sim_rs/prerequisites.ps1](src/Simulation/qdk_sim_rs/prerequisites.ps1)
- [src/Simulation/qdk_sim_rs/test-qdk-sim-rs.ps1](src/Simulation/qdk_sim_rs/test-qdk-sim-rs.ps1)

</details>



The QIR (Quantum Intermediate Representation) System provides a cross-platform quantum program execution infrastructure based on LLVM bitcode. This system enables Q# programs to be compiled to platform-independent QIR and executed on various quantum simulators, hardware providers, and cloud services. The QIR system bridges the gap between high-level Q# quantum programs and low-level execution targets through a standardized intermediate representation.

For information about specific simulator implementations that consume QIR, see [Quantum Simulators](#2). For details about Azure cloud integration and job submission, see [Azure Quantum Integration](#4).

## QIR Compilation Pipeline

The QIR system implements a multi-stage compilation pipeline that transforms Q# source code into executable quantum programs through LLVM-based intermediate representation.

### QIR Compilation Flow

```mermaid
graph TD
    QS["Q# Source Files\n*.qs"] --> QSC["Q# Compiler\nqsc.exe"]
    QSC --> QIR["QIR Bitcode\n*.ll files"]
    QIR --> CLANG["Clang Compiler\nclang++"]
    CLANG --> OBJ["Object Files\n*.obj"]
    OBJ --> LINK["Linker"]
    STDLIB["QIR Standard Library\nqir_stdlib"] --> LINK
    LINK --> EXE["Executable\nQuantum Program"]
    
    EXE --> SIM["Local Simulators"]
    EXE --> AZURE["Azure Quantum"]
    EXE --> HW["Hardware Providers"]
```

Sources: [src/Qir/Tests/QIR-static/qir-driver.cpp:30-36](), [src/Qir/qir-utils.ps1:5-22]()

The compilation process involves several key transformations:

| Stage | Input | Output | Purpose |
|-------|-------|--------|---------|
| Q# Compilation | `*.qs` files | `*.ll` QIR bitcode | High-level to intermediate representation |
| QIR Optimization | Raw QIR | Optimized QIR | Platform-independent optimizations |
| Target Compilation | QIR bitcode | Object files | Platform-specific code generation |
| Linking | Object files + stdlib | Executable | Final program assembly |

### QIR Standard Library Integration

The QIR runtime provides a comprehensive standard library that implements quantum operations and runtime services:

```mermaid
graph TB
    subgraph "QIR Standard Library"
        QSTD["qir_stdlib.h\nStandard Headers"]
        QRT["Quantum Runtime\n__quantum__rt__*"]
        QIS["Quantum Instruction Set\n__quantum__qis__*"]
    end
    
    subgraph "Generated QIR Code"
        QFUNC["Quantum Functions\nMicrosoft__Quantum__*"]
        ARRAYS["Array Operations\nTest_Arrays__Interop"]
        MGMT["Qubit Management\nTestQubitResultManagement"]
    end
    
    QFUNC --> QRT
    ARRAYS --> QRT
    MGMT --> QRT
    QFUNC --> QIS
    
    QRT --> NATIVE["Native Simulators"]
    QIS --> NATIVE
```

Sources: [src/Qir/Tests/QIR-static/qir-driver.cpp:15-16](), [src/Qir/Tests/QIR-static/qir-driver.cpp:47-48](), [src/Qir/Tests/QIR-static/qir-driver.cpp:59]()

## QIR Runtime Architecture

The QIR runtime system provides the foundational infrastructure for executing quantum programs across different target platforms.

### Core Runtime Components

```mermaid
graph TB
    subgraph "QIR Runtime Core"
        QM["QubitManager\nResource Allocation"]
        RT["Runtime Services\n__quantum__rt__*"]
        QIS["Quantum Instructions\n__quantum__qis__*"]
        STD["Standard Library\nqir_stdlib"]
    end
    
    subgraph "Platform Adapters"
        FSIM["Full State Simulator\nMicrosoft.Quantum.Simulator.Runtime"]
        SSIM["Sparse Simulator\nSparse Runtime"]
        AZURE["Azure Quantum\nCloud Execution"]
    end
    
    subgraph "Build System"
        CMAKE["CMake Build\nCMakeLists.txt"]
        CLANG["Clang Toolchain\nclang-16"]
        NINJA["Ninja Build\nbuild.ninja"]
    end
    
    RT --> QM
    QIS --> FSIM
    QIS --> SSIM
    QIS --> AZURE
    
    CMAKE --> CLANG
    CMAKE --> NINJA
    STD --> CMAKE
```

Sources: [src/Qir/Tests/CMakeLists.txt:25-29](), [src/Qir/Common/cmake/qir_cmake_include.cmake:3-41](), [src/Simulation/Native/src/CMakeLists.txt:37]()

### QIR Function Signatures and Interop

The QIR system defines standardized function signatures for quantum operations and classical interoperability:

```mermaid
graph LR
    subgraph "QIR Function Types"
        QGS["Quantum Gate Operations\n__quantum__qis__x__body\n__quantum__qis__k__ctl"]
        QRT["Runtime Functions\n__quantum__rt__*"]
        INTEROP["Interop Functions\nMicrosoft__Quantum__*__Interop"]
    end
    
    subgraph "Data Types"
        QUBIT["QUBIT*\nQubit References"]
        ARRAY["QirArray*\nControl Arrays"]
        TYPES["Primitive Types\nint64_t, double, char"]
    end
    
    QGS --> QUBIT
    QGS --> ARRAY
    INTEROP --> TYPES
    QRT --> QUBIT
```

Sources: [src/Qir/Tests/QIR-static/qir-driver.cpp:20-21](), [src/Qir/Tests/QIR-static/qir-driver.cpp:75-86](), [src/Qir/Samples/StandaloneInputReference/qir-driver.cpp:58-61]()

## Build System and Toolchain

The QIR build system uses CMake with Clang/LLVM toolchain to provide cross-platform compilation with advanced optimization and safety features.

### Build Configuration and Compiler Setup

```mermaid
graph TB
    subgraph "Build Prerequisites"
        LLVM["LLVM 16\nclang-16, clang++-16"]
        CMAKE["CMake 3.20+\nBuild System"]
        NINJA["Ninja\nBuild Generator"]
        RUST["Rust Toolchain\nrustup, cargo"]
    end
    
    subgraph "Platform-Specific Setup"
        WIN["Windows\nChocolatey, Visual Studio"]
        LINUX["Linux\napt packages, clang-16"]
        MAC["macOS\nHomebrew, Xcode"]
    end
    
    subgraph "Build Process"
        PREREQ["prerequisites.ps1"]
        CONFIG["CMAKE Configure"]
        COMPILE["Ninja Build"]
        TEST["CTest Execution"]
    end
    
    LLVM --> CONFIG
    CMAKE --> CONFIG
    NINJA --> COMPILE
    PREREQ --> WIN
    PREREQ --> LINUX
    PREREQ --> MAC
    CONFIG --> COMPILE
    COMPILE --> TEST
```

Sources: [src/Qir/Runtime/prerequisites.ps1:8-85](), [src/Qir/qir-utils.ps1:24-103](), [build/ci.yml:31-43]()

The build system implements sophisticated compiler configuration with security hardening and sanitizers:

| Feature | Configuration | Purpose |
|---------|---------------|---------|
| Spectre Mitigation | `-mspeculative-load-hardening -mretpoline` | Security hardening |
| Sanitizers | `-fsanitize=undefined -fsanitize=address` | Runtime error detection |
| Warning Policy | `-Werror -Weverything` | Strict code quality |
| Optimization | `-O0` (Debug), `-RelWithDebInfo` (Release) | Performance tuning |

Sources: [src/Qir/Common/cmake/qir_cmake_include.cmake:48-51](), [src/Qir/Common/cmake/qir_cmake_include.cmake:152-195]()

### Cross-Platform Build Functions

The QIR build utilities provide platform-aware compilation through PowerShell functions:

```mermaid
graph TD
    subgraph "Build Functions"
        BQP["Build-QirProject\nQ# to QIR Compilation"]
        BCP["Build-CMakeProject\nNative Code Build"]
        TCT["Test-CTest\nTest Execution"]
    end
    
    subgraph "Platform Detection"
        WIN["Windows\nclang.exe, MSVC"]
        LINUX["Linux\nclang-16, GCC compat"]
        MAC["macOS\nAppleClang default"]
    end
    
    subgraph "Configuration"
        CC["CMAKE_C_COMPILER"]
        CXX["CMAKE_CXX_COMPILER"]
        TIDY["CMAKE_CXX_CLANG_TIDY"]
    end
    
    BQP --> BCP
    BCP --> WIN
    BCP --> LINUX
    BCP --> MAC
    WIN --> CC
    LINUX --> CC
    MAC --> CC
    CC --> CXX
    CXX --> TIDY
    BCP --> TCT
```

Sources: [src/Qir/qir-utils.ps1:42-68](), [src/Qir/qir-utils.ps1:105-132]()

## Testing and Validation Framework

The QIR system includes comprehensive testing infrastructure that validates QIR generation, compilation, and execution across multiple scenarios.

### QIR Test Architecture

```mermaid
graph TB
    subgraph "Test Categories"
        STATIC["QIR-static\nStatically Linked Tests"]
        DYNAMIC["QIR-dynamic\nDynamically Linked Tests"]
        SAMPLES["QIR Samples\nReference Implementations"]
        FSIM["FullstateSimulator\nIntegration Tests"]
    end
    
    subgraph "Test Infrastructure"
        CATCH["Catch2 Framework\ncatch.hpp"]
        CTEST["CTest Runner\nctest --verbose"]
        DRIVER["Test Drivers\nqir-driver.cpp"]
    end
    
    subgraph "Validation Types"
        ARRAYS["Array Operations\nTest_Arrays__Interop"]
        QUBITS["Qubit Management\nTestQubitResultManagement"]
        PARTIAL["Partial Application\nTestPartials__Interop"]
        FUNCTORS["Functor Tests\nTestFunctors__Interop"]
    end
    
    STATIC --> CATCH
    DYNAMIC --> CATCH
    DRIVER --> ARRAYS
    DRIVER --> QUBITS
    DRIVER --> PARTIAL
    DRIVER --> FUNCTORS
    CATCH --> CTEST
```

Sources: [src/Qir/Tests/CMakeLists.txt:34-37](), [src/Qir/Tests/QIR-static/qir-driver.cpp:12-13](), [src/Qir/Tests/QIR-static/qir-driver.cpp:49-92]()

### Code Quality and Formatting

The QIR system enforces strict code quality standards through automated formatting and static analysis:

```mermaid
graph LR
    subgraph "Quality Checks"
        FORMAT["clang-format\nCode Formatting"]
        TIDY["clang-tidy\nStatic Analysis"]
        SANITIZE["Sanitizers\nRuntime Checks"]
    end
    
    subgraph "CI Integration"
        CHECK["check-sources-formatted.ps1"]
        CODECHECK["ci-codecheck.yml"]
        PIPELINE["Build Pipeline"]
    end
    
    FORMAT --> CHECK
    TIDY --> CHECK
    CHECK --> CODECHECK
    CODECHECK --> PIPELINE
    SANITIZE --> PIPELINE
```

Sources: [src/Qir/check-sources-formatted.ps1:12-50](), [build/ci-codecheck.yml:22-43]()

## Integration with Quantum Execution Targets

The QIR system serves as the execution layer that connects quantum programs to various runtime targets, from local simulators to cloud quantum hardware.

### QIR Execution Target Integration

```mermaid
graph TB
    subgraph "QIR Executable"
        MAIN["main()\nEntry Point"]
        QENTRY["Quantum Entry Point\nQuantum__*__ExerciseInputs"]
        CLIARGS["CLI Argument Parsing\nCLI11.hpp"]
    end
    
    subgraph "Runtime Binding"
        STDLIB["QIR Standard Library\nqir_stdlib linking"]
        RUNTIME["Simulator Runtime\nNative Library Binding"]
        INTEROP["Interop Arrays\nInteropArray, InteropRange"]
    end
    
    subgraph "Execution Targets"
        LOCAL["Local Simulators\nQuantumSimulator, SparseSimulator"]
        CLOUD["Azure Quantum\nCloud Job Submission"]
        HARDWARE["Hardware Providers\nIonQ, Quantinuum, QCI"]
    end
    
    MAIN --> CLIARGS
    CLIARGS --> QENTRY
    QENTRY --> STDLIB
    STDLIB --> RUNTIME
    RUNTIME --> LOCAL
    RUNTIME --> CLOUD
    RUNTIME --> HARDWARE
    INTEROP --> QENTRY
```

Sources: [src/Qir/Samples/StandaloneInputReference/qir-driver.cpp:119-242](), [src/Simulation/Native/src/CMakeLists.txt:40-73]()

The QIR system provides the critical intermediate layer that enables quantum programs to execute across diverse platforms while maintaining consistent semantics and performance characteristics. Through its LLVM-based foundation and comprehensive runtime support, QIR serves as the universal execution format for the quantum computing ecosystem.

---

# Page: QIR Runtime

# QIR Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Qir/Common/cmake/unit_test_include.cmake](src/Qir/Common/cmake/unit_test_include.cmake)
- [src/Qir/Samples/StandaloneInputReference/CMakeLists.txt](src/Qir/Samples/StandaloneInputReference/CMakeLists.txt)
- [src/Qir/Samples/test-qir-samples.ps1](src/Qir/Samples/test-qir-samples.ps1)
- [src/Qir/Tests/FullstateSimulator/FullstateSimulatorTests.cpp](src/Qir/Tests/FullstateSimulator/FullstateSimulatorTests.cpp)
- [src/Qir/Tests/test-qir-tests.ps1](src/Qir/Tests/test-qir-tests.ps1)

</details>



The QIR Runtime provides the core infrastructure for executing Quantum Intermediate Representation (QIR) programs with native performance optimizations. It serves as the bridge between compiled Q# programs (represented as LLVM bitcode) and quantum simulators or hardware targets. The runtime manages quantum state operations, resource allocation, and provides the standard library of quantum operations required for QIR program execution.

For information about QIR compilation tools and command-line utilities, see [QIR Tools and CLI](#3.2). For details about quantum simulators that work with the QIR runtime, see [Quantum Simulators](#2).

## Architecture Overview

The QIR Runtime consists of several key components that work together to execute quantum programs compiled to QIR format:

```mermaid
graph TB
    subgraph "QIR_Program" ["QIR Program Execution"]
        BITCODE["LLVM Bitcode\n(.bc files)"]
        DRIVER["QIR Driver\n(qir-driver.cpp)"]
        ENTRY["Entry Points\n(__quantum__rt__*)"]
    end
    
    subgraph "Runtime_Core" ["QIR Runtime Core"]
        STDLIB["QIR Standard Library\n(Quantum Operations)"]
        RT_API["Runtime API\n(__quantum__rt__ functions)"]
        QIS_API["QIS API\n(__quantum__qis__ functions)"]
    end
    
    subgraph "Native_Backend" ["Native Backend"]
        SIM_RT["Microsoft.Quantum.Simulator.Runtime"]
        FULLSTATE["FullstateSimulator\n(C++ Implementation)"]
        NATIVE_OPS["Native Quantum Operations\n(Optimized Gates)"]
    end
    
    subgraph "Test_Framework" ["Testing Framework"]
        CATCH_TESTS["Catch2 Tests\n(FullstateSimulatorTests.cpp)"]
        CTEST["CTest Integration"]
        QIR_TESTS["QIR Test Suite"]
    end
    
    BITCODE --> DRIVER
    DRIVER --> ENTRY
    ENTRY --> RT_API
    RT_API --> STDLIB
    STDLIB --> QIS_API
    QIS_API --> SIM_RT
    SIM_RT --> FULLSTATE
    FULLSTATE --> NATIVE_OPS
    
    CATCH_TESTS --> FULLSTATE
    CTEST --> QIR_TESTS
    QIR_TESTS --> RT_API
```

Sources: [src/Qir/Samples/StandaloneInputReference/CMakeLists.txt:4-14](), [src/Qir/Tests/FullstateSimulator/FullstateSimulatorTests.cpp:1-25]()

## Core Runtime Components

The QIR Runtime is built around several essential components that provide the execution environment for quantum programs:

### Runtime Libraries

The primary runtime library is `Microsoft.Quantum.Simulator.Runtime`, which provides the core functionality for quantum program execution. This library is linked to QIR executables and provides the native implementation of quantum operations.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `Microsoft.Quantum.Simulator.Runtime` | Core runtime library | Native C++ with performance optimizations |
| QIR Standard Library | Quantum operation implementations | Built on top of simulator runtime |
| Runtime API (`__quantum__rt__*`) | Memory and resource management | Native runtime functions |
| QIS API (`__quantum__qis__*`) | Quantum instruction set | Direct simulator interface |

### Simulator Integration

The QIR Runtime integrates directly with quantum simulators through the fullstate simulator implementation. The simulator provides the actual quantum state management and gate operations:

```mermaid
graph LR
    subgraph "QIR_Interface" ["QIR Interface Layer"]
        QIR_ENTRY["QIR Entry Points"]
        RT_FUNCS["__quantum__rt__ functions"]
        QIS_FUNCS["__quantum__qis__ functions"]
    end
    
    subgraph "Simulator_Layer" ["Simulator Layer"]
        SIM_RT["Simulator Runtime"]
        QUBIT_MGR["Qubit Management"]
        STATE_MGR["State Management"]
    end
    
    subgraph "Native_Ops" ["Native Operations"]
        GATE_OPS["Gate Operations"]
        MEASURE_OPS["Measurement Operations"]
        MEMORY_OPS["Memory Operations"]
    end
    
    QIR_ENTRY --> RT_FUNCS
    QIR_ENTRY --> QIS_FUNCS
    RT_FUNCS --> SIM_RT
    QIS_FUNCS --> SIM_RT
    SIM_RT --> QUBIT_MGR
    SIM_RT --> STATE_MGR
    QUBIT_MGR --> GATE_OPS
    STATE_MGR --> MEASURE_OPS
    SIM_RT --> MEMORY_OPS
```

Sources: [src/Qir/Samples/StandaloneInputReference/CMakeLists.txt:11-14](), [src/Qir/Tests/FullstateSimulator/FullstateSimulatorTests.cpp:14-24]()

## Execution Model

QIR programs follow a specific execution model that bridges the gap between high-level Q# code and low-level quantum operations:

### Program Lifecycle

1. **Compilation**: Q# source code is compiled to LLVM bitcode (.bc files)
2. **Linking**: QIR bitcode is linked with the runtime library and driver code
3. **Execution**: The resulting executable runs quantum operations through the runtime
4. **Cleanup**: Runtime manages resource deallocation and cleanup

### Driver Implementation

Standalone QIR executables use a driver pattern where `qir-driver.cpp` provides the main entry point and handles command-line arguments, then delegates to the compiled QIR functions:

```mermaid
graph TD
    subgraph "Executable_Structure" ["QIR Executable Structure"]
        MAIN["main()\n(qir-driver.cpp)"]
        CLI_PARSER["CLI11 Argument Parser"]
        QIR_FUNC["Generated QIR Functions\n(from .bc file)"]
    end
    
    subgraph "Runtime_Layer" ["Runtime Layer"]
        RT_INIT["Runtime Initialization"]
        QUBIT_ALLOC["Qubit Allocation"]
        GATE_EXEC["Gate Execution"]
        MEASUREMENT["Measurement"]
        RT_CLEANUP["Runtime Cleanup"]
    end
    
    MAIN --> CLI_PARSER
    CLI_PARSER --> QIR_FUNC
    QIR_FUNC --> RT_INIT
    RT_INIT --> QUBIT_ALLOC
    QUBIT_ALLOC --> GATE_EXEC
    GATE_EXEC --> MEASUREMENT
    MEASUREMENT --> RT_CLEANUP
```

Sources: [src/Qir/Samples/StandaloneInputReference/CMakeLists.txt:4-9](), [src/Qir/Samples/StandaloneInputReference/CMakeLists.txt:16-20]()

## Native Performance Optimizations

The QIR Runtime incorporates several performance optimizations to ensure efficient quantum program execution:

### Build Configuration

The runtime supports different build configurations with varying levels of optimization and debugging support:

| Configuration | Purpose | Optimizations |
|---------------|---------|---------------|
| Debug | Development and testing | AddressSanitizer, LeakSanitizer |
| Release | Production execution | Full compiler optimizations |

### Memory Management

The runtime includes sophisticated memory management with sanitizer support for debugging:

- **AddressSanitizer**: Detects memory corruption and use-after-free errors
- **LeakSanitizer**: Identifies memory leaks in quantum program execution
- **Initialization Order Checking**: Ensures proper object initialization

Sources: [src/Qir/Tests/test-qir-tests.ps1:12-24](), [src/Qir/Samples/test-qir-samples.ps1:6-9]()

## Testing and Validation

The QIR Runtime includes comprehensive testing infrastructure to ensure correctness and reliability:

### Test Framework Integration

The runtime uses multiple testing frameworks:

```mermaid
graph TB
    subgraph "Test_Execution" ["Test Execution Framework"]
        CTEST["CTest\n(CMAKE Integration)"]
        CATCH2["Catch2\n(C++ Unit Tests)"]
        POWERSHELL["PowerShell Scripts\n(Integration Tests)"]
    end
    
    subgraph "Test_Types" ["Test Categories"]
        UNIT_TESTS["Unit Tests\n(FullstateSimulatorTests)"]
        INTEGRATION["Integration Tests\n(Standalone Samples)"]
        QIR_VALIDATION["QIR Validation\n(Standard Gates)"]
    end
    
    subgraph "Test_Environment" ["Test Environment"]
        LIB_PATH["Library Path Setup"]
        ENV_CONFIG["Environment Configuration"]
        SANITIZERS["Sanitizer Configuration"]
    end
    
    CTEST --> UNIT_TESTS
    CATCH2 --> UNIT_TESTS
    POWERSHELL --> INTEGRATION
    
    UNIT_TESTS --> QIR_VALIDATION
    INTEGRATION --> QIR_VALIDATION
    
    CTEST --> LIB_PATH
    POWERSHELL --> ENV_CONFIG
    ENV_CONFIG --> SANITIZERS
```

### Test Infrastructure

The testing system includes several key components:

- **CTest Integration**: [src/Qir/Common/cmake/unit_test_include.cmake:1-23]() provides macros for adding unit tests
- **Environment Setup**: Proper library path configuration for test execution
- **Cross-Platform Support**: Tests run on Windows, Linux, and macOS with appropriate environment variables

### Standard Test Cases

Key test cases validate core QIR functionality:

- `Microsoft__Quantum__Testing__QIR__MeasureRelease__Interop`: Tests measurement and qubit release operations
- `Microsoft__Quantum__Testing__QIR__Test_Simulator_QIS__Interop`: Validates all standard quantum gates against the fullstate simulator

Sources: [src/Qir/Tests/FullstateSimulatorTests.cpp:14-24](), [src/Qir/Common/cmake/unit_test_include.cmake:2-23](), [src/Qir/Tests/test-qir-tests.ps1:28-30]()

---

# Page: QIR Tools and CLI

# QIR Tools and CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Simulation.sln](Simulation.sln)

</details>



The QIR Tools and CLI system provides command-line utilities and runtime infrastructure for working with Quantum Intermediate Representation (QIR) programs. This system enables compilation, execution, and testing of QIR code outside of the traditional Q# development workflow, supporting direct manipulation of LLVM-based quantum programs.

For information about the broader QIR runtime system, see [QIR Runtime](#3.1). For details about quantum simulators that can execute QIR programs, see [Quantum Simulators](#2).

## Core Components

The QIR Tools and CLI system consists of two primary components that work together to provide comprehensive QIR program management:

| Component | Project | Purpose |
|-----------|---------|---------|
| Command Line Tool | `Microsoft.Quantum.Qir.CommandLineTool` | Interactive CLI for QIR operations |
| Runtime Tools | `Microsoft.Quantum.Qir.Runtime.Tools` | Programmatic APIs for QIR execution |

### QIR Tools Architecture

```mermaid
graph TB
    subgraph "Command Line Interface"
        CLI["Microsoft.Quantum.Qir.CommandLineTool"]
        ARGS["Argument Parser"]
        COMMANDS["Command Handlers"]
    end
    
    subgraph "Runtime Tools"
        TOOLS["Microsoft.Quantum.Qir.Runtime.Tools"]
        EXECUTOR["QIR Executor"]
        LOADER["QIR Module Loader"]
        BRIDGE["Runtime Bridge"]
    end
    
    subgraph "Test Infrastructure"
        TOOL_TESTS["Tests.Microsoft.Quantum.Qir.Runtime.Tools"]
        SAMPLES["QIR Sample Projects"]
        VALIDATION["Validation Suite"]
    end
    
    subgraph "QIR Programs"
        STATIC["Static QIR Tests"]
        DYNAMIC["Dynamic QIR Tests"]
        STANDALONE["Standalone References"]
    end
    
    CLI --> ARGS
    ARGS --> COMMANDS
    COMMANDS --> TOOLS
    
    TOOLS --> EXECUTOR
    TOOLS --> LOADER
    TOOLS --> BRIDGE
    
    TOOL_TESTS --> TOOLS
    SAMPLES --> TOOLS
    VALIDATION --> EXECUTOR
    
    STATIC --> LOADER
    DYNAMIC --> LOADER
    STANDALONE --> LOADER
```

**Sources:** [Simulation.sln:104-111]()

## Command Line Tool

The `Microsoft.Quantum.Qir.CommandLineTool` provides a command-line interface for executing and manipulating QIR programs. This tool serves as the primary entry point for developers working directly with QIR code.

### CLI Command Structure

```mermaid
graph LR
    subgraph "Command Line Tool"
        MAIN["Program.Main"]
        PARSER["CommandLineParser"]
        EXEC_CMD["ExecuteCommand"]
        VALIDATE_CMD["ValidateCommand"]
        INFO_CMD["InfoCommand"]
    end
    
    subgraph "Runtime Integration"
        RUNTIME_TOOLS["Microsoft.Quantum.Qir.Runtime.Tools"]
        QIR_EXECUTOR["QirExecutor"]
        MODULE_VALIDATOR["ModuleValidator"]
    end
    
    MAIN --> PARSER
    PARSER --> EXEC_CMD
    PARSER --> VALIDATE_CMD
    PARSER --> INFO_CMD
    
    EXEC_CMD --> QIR_EXECUTOR
    VALIDATE_CMD --> MODULE_VALIDATOR
    INFO_CMD --> RUNTIME_TOOLS
```

**Sources:** [Simulation.sln:110]()

## Runtime Tools

The `Microsoft.Quantum.Qir.Runtime.Tools` library provides programmatic APIs for loading, validating, and executing QIR modules. This component bridges the gap between raw QIR bitcode and the quantum runtime environment.

### Key Runtime Tool Classes

| Class | Responsibility |
|-------|---------------|
| `QirExecutor` | Executes QIR programs with specified parameters |
| `ModuleLoader` | Loads and validates QIR LLVM modules |
| `RuntimeBridge` | Interfaces with quantum simulators |
| `ExecutionContext` | Manages execution state and resources |

### Runtime Tools Integration

```mermaid
graph TB
    subgraph "QIR Runtime Tools"
        QIREXEC["QirExecutor"]
        MODLOADER["ModuleLoader"]
        RTBRIDGE["RuntimeBridge"]
        EXECCTX["ExecutionContext"]
    end
    
    subgraph "LLVM Infrastructure"
        LLVM["LLVM Module"]
        BITCODE["QIR Bitcode"]
        JIT["JIT Compiler"]
    end
    
    subgraph "Quantum Runtime"
        QSIM["QuantumSimulator"]
        TRACE["QCTraceSimulator"]
        SPARSE["SparseSimulator"]
    end
    
    MODLOADER --> LLVM
    LLVM --> BITCODE
    BITCODE --> JIT
    
    QIREXEC --> MODLOADER
    QIREXEC --> RTBRIDGE
    QIREXEC --> EXECCTX
    
    RTBRIDGE --> QSIM
    RTBRIDGE --> TRACE
    RTBRIDGE --> SPARSE
    
    JIT --> EXECCTX
```

**Sources:** [Simulation.sln:104]()

## Testing and Validation Infrastructure

The QIR Tools system includes comprehensive testing infrastructure to validate QIR compilation, execution, and runtime behavior across different scenarios.

### Test Project Structure

```mermaid
graph TB
    subgraph "Core Tests"
        TOOL_TESTS["Tests.Microsoft.Quantum.Qir.Runtime.Tools"]
        UNIT_TESTS["Unit Test Suite"]
        INTEGRATION_TESTS["Integration Test Suite"]
    end
    
    subgraph "QIR Test Programs"
        STATIC_TESTS["qir-gen"]
        DYNAMIC_TESTS["qir-test-random"]
        FULLSTATE_TESTS["qir-test-simulator"]
        STANDALONE_REF["qir-standalone-input-reference"]
    end
    
    subgraph "Test Categories"
        COMPILER_TESTS["Compilation Tests"]
        EXECUTION_TESTS["Execution Tests"]
        VALIDATION_TESTS["Validation Tests"]
    end
    
    TOOL_TESTS --> UNIT_TESTS
    TOOL_TESTS --> INTEGRATION_TESTS
    
    STATIC_TESTS --> COMPILER_TESTS
    DYNAMIC_TESTS --> EXECUTION_TESTS
    FULLSTATE_TESTS --> EXECUTION_TESTS
    STANDALONE_REF --> VALIDATION_TESTS
    
    UNIT_TESTS --> STATIC_TESTS
    INTEGRATION_TESTS --> DYNAMIC_TESTS
    INTEGRATION_TESTS --> FULLSTATE_TESTS
```

**Sources:** [Simulation.sln:106-107](), [Simulation.sln:86-101]()

### QIR Test Project Details

| Project | Purpose | Location |
|---------|---------|----------|
| `qir-gen` | Static QIR compilation tests | QIR-static test group |
| `qir-test-random` | Dynamic execution validation | QIR-dynamic test group |
| `qir-test-simulator` | Full-state simulator integration | FullstateSimulator test group |
| `qir-standalone-input-reference` | Reference implementation samples | StandaloneInputReference samples |

## Integration with Quantum Development Kit

The QIR Tools and CLI integrate with the broader Quantum Development Kit ecosystem to provide a complete quantum development experience.

### System Integration Points

```mermaid
graph LR
    subgraph "Q# Compilation Pipeline"
        QSHARP["Q# Source Code"]
        COMPILER["Q# Compiler"]
        QIR_GEN["QIR Generation"]
    end
    
    subgraph "QIR Tools System"
        CLI_TOOL["Microsoft.Quantum.Qir.CommandLineTool"]
        RUNTIME_TOOLS["Microsoft.Quantum.Qir.Runtime.Tools"]
    end
    
    subgraph "Execution Targets"
        LOCAL_SIM["Local Simulators"]
        AZURE_QUANTUM["Azure Quantum"]
        QIR_RUNTIME["QIR Runtime"]
    end
    
    QSHARP --> COMPILER
    COMPILER --> QIR_GEN
    QIR_GEN --> CLI_TOOL
    QIR_GEN --> RUNTIME_TOOLS
    
    CLI_TOOL --> LOCAL_SIM
    CLI_TOOL --> QIR_RUNTIME
    RUNTIME_TOOLS --> LOCAL_SIM
    RUNTIME_TOOLS --> AZURE_QUANTUM
```

**Sources:** [Simulation.sln:80-111]()

## Usage Patterns

The QIR Tools and CLI support several key usage patterns for quantum development:

### Direct QIR Execution
- Load pre-compiled QIR modules from disk
- Execute with specified simulator backends
- Collect and analyze execution results

### QIR Validation and Testing
- Validate QIR module structure and semantics
- Run test suites against QIR implementations
- Compare execution results across different simulators

### Development Workflow Integration
- Integrate QIR tools into build pipelines
- Automated testing of Q# to QIR compilation
- Performance benchmarking of QIR execution

**Sources:** [Simulation.sln:104-111](), [Simulation.sln:86-107]()

---

# Page: Azure Quantum Integration

# Azure Quantum Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Azure/Azure.Quantum.Client/SubmitterFactory.cs](src/Azure/Azure.Quantum.Client/SubmitterFactory.cs)
- [src/Simulation/Core/Submitters/SubmissionOptions.cs](src/Simulation/Core/Submitters/SubmissionOptions.cs)
- [src/Simulation/EntryPointDriver.Tests/Tests.fs](src/Simulation/EntryPointDriver.Tests/Tests.fs)
- [src/Simulation/EntryPointDriver/Azure/Azure.cs](src/Simulation/EntryPointDriver/Azure/Azure.cs)
- [src/Simulation/EntryPointDriver/Azure/AzureSettings.cs](src/Simulation/EntryPointDriver/Azure/AzureSettings.cs)
- [src/Simulation/EntryPointDriver/Driver.cs](src/Simulation/EntryPointDriver/Driver.cs)
- [src/Simulation/EntryPointDriver/DriverSettings.cs](src/Simulation/EntryPointDriver/DriverSettings.cs)
- [src/Simulation/Simulators.Tests/CoreTests.cs](src/Simulation/Simulators.Tests/CoreTests.cs)
- [src/Simulation/Simulators.Tests/TestProjects/QirExe/QirExe.csproj](src/Simulation/Simulators.Tests/TestProjects/QirExe/QirExe.csproj)

</details>



The Azure Quantum Integration system provides cloud quantum computing capabilities for the Q# runtime, enabling developers to submit Q# programs and QIR code to Azure Quantum services and various quantum hardware providers. This system handles workspace management, authentication, job submission, and target-specific optimizations for quantum cloud execution.

For information about local quantum simulation, see [Quantum Simulators](#2). For details about QIR compilation and execution infrastructure, see [QIR System](#3). For command-line testing and validation frameworks, see [Testing Infrastructure](#5).

## System Architecture

The Azure Quantum integration is built around the `EntryPointDriver` which provides a command-line interface for submitting quantum programs to cloud services. The system supports multiple execution targets including quantum hardware from IonQ, Quantinuum, QCI, and Rigetti, as well as Microsoft's quantum simulators and resource estimators.

```mermaid
graph TB
    subgraph "Command Line Interface"
        EPD["EntryPointDriver"] --> CMD["Commands"]
        CMD --> SIM["simulate"]
        CMD --> SUB["submit"] 
        CMD --> GEN["generateazurepayload"]
    end
    
    subgraph "Azure Integration Layer"
        AZURE["Azure.cs"] --> SETTINGS["AzureSettings"]
        AZURE --> SUBMITTER_FACTORY["SubmitterFactory"]
        SETTINGS --> WORKSPACE["Workspace"]
        SETTINGS --> AUTH["Authentication"]
    end
    
    subgraph "Submission Types"
        QS_SUB["QSharpSubmission"] 
        QIR_SUB["QirSubmission"]
        SUBMITTER_FACTORY --> QS_SUB
        SUBMITTER_FACTORY --> QIR_SUB
    end
    
    subgraph "Target Platforms"
        MS_EST["microsoft.estimator"]
        IONQ["ionq.*"]
        QUANTINUUM["quantinuum.*"] 
        QCI["qci.*"]
        RIGETTI["rigetti.*"]
    end
    
    EPD --> AZURE
    QS_SUB --> MS_EST
    QIR_SUB --> IONQ
    QIR_SUB --> QUANTINUUM
    QIR_SUB --> QCI
    QIR_SUB --> RIGETTI
    QIR_SUB --> MS_EST
```

Sources: [src/Simulation/EntryPointDriver/Driver.cs:1-602](), [src/Simulation/EntryPointDriver/Azure/Azure.cs:1-456](), [src/Azure/Azure.Quantum.Client/SubmitterFactory.cs:1-232]()

## Entry Point Driver Interface

The `Driver` class provides the main command-line interface with three primary commands. Each command supports different Azure Quantum submission options and target configurations.

```mermaid
graph LR
    subgraph "Driver Commands"
        DRIVER["Driver.Run()"] --> SIMULATE["simulate command"]
        DRIVER --> SUBMIT["submit command"] 
        DRIVER --> GENERATE["generateazurepayload command"]
    end
    
    subgraph "Command Options"
        SIMULATE --> SIM_OPTS["--simulator<br/>--target"]
        SUBMIT --> SUB_OPTS["--subscription<br/>--resource-group<br/>--workspace<br/>--target<br/>--location<br/>--shots<br/>--credential"]
        GENERATE --> GEN_OPTS["--target<br/>--verbose"]
    end
    
    subgraph "Option Validation"
        SUB_OPTS --> VAL["AddOptionIfAvailable()"]
        VAL --> MUTUAL["MarkOptionsAsMutuallyExclusive()"]
    end
```

The driver handles option conflicts and provides validation for mutually exclusive options like `--base-uri` and `--location`. Command-line arguments are processed through `System.CommandLine` with custom validators.

Sources: [src/Simulation/EntryPointDriver/Driver.cs:220-258](), [src/Simulation/EntryPointDriver/Driver.cs:475-509](), [src/Simulation/EntryPointDriver/Driver.cs:363-389]()

## Azure Workspace Management

The `AzureSettings` class manages Azure Quantum workspace configuration, authentication, and submission parameters. It supports multiple authentication methods and handles workspace creation with proper credentials.

| Setting | Purpose | Default |
|---------|---------|---------|
| `Subscription` | Azure subscription ID | Required |
| `ResourceGroup` | Azure resource group name | Required |
| `Workspace` | Azure Quantum workspace name | Required |
| `Target` | Quantum hardware or simulator target | None |
| `Location` | Azure region for the workspace | Extracted from BaseUri |
| `Credential` | Authentication method | `CredentialType.Default` |
| `Shots` | Number of program executions | 500 |

```mermaid
graph TB
    subgraph "Authentication Flow"
        SETTINGS["AzureSettings"] --> CRED_CHECK{"AadToken exists?"}
        CRED_CHECK -->|Yes| AAD_CRED["AADTokenCredential"]
        CRED_CHECK -->|No| CRED_FACTORY["CredentialFactory.CreateCredential()"]
        CRED_FACTORY --> DEFAULT["CredentialType.Default"]
        CRED_FACTORY --> CLI["CredentialType.CLI"]
        CRED_FACTORY --> VS["CredentialType.VisualStudio"]
        CRED_FACTORY --> INTERACTIVE["CredentialType.Interactive"]
    end
    
    subgraph "Workspace Creation"
        AAD_CRED --> WORKSPACE["Workspace()"]
        DEFAULT --> WORKSPACE
        CLI --> WORKSPACE
        VS --> WORKSPACE
        INTERACTIVE --> WORKSPACE
        WORKSPACE --> CLIENT_OPTS["CreateClientOptions()"]
    end
```

Sources: [src/Simulation/EntryPointDriver/Azure/AzureSettings.cs:139-149](), [src/Simulation/EntryPointDriver/Azure/AzureSettings.cs:177-190](), [src/Simulation/EntryPointDriver/Azure/AzureSettings.cs:27-41]()

## Target Platforms and Hardware Providers

The `SubmitterFactory` uses regex patterns to match target names to appropriate submitters for different quantum hardware providers. Each provider supports specific target capabilities and submission types.

```mermaid
graph TB
    subgraph "Target Pattern Matching"
        FACTORY["SubmitterFactory"] --> MS_PATTERN["microsoft\.simulator\.([\w-_]+\.)*[\w-_]+"]
        FACTORY --> MS_EST_PATTERN["microsoft\.estimator(\.[\w-_]+)?"]
        FACTORY --> IONQ_PATTERN["ionq\.([\w-_]+\.)*[\w-_]+"]
        FACTORY --> QUANTINUUM_PATTERN["quantinuum\.([\w-_]+\.)*[\w-_]+"]
        FACTORY --> QCI_PATTERN["qci\.([\w-_]+\.)*[\w-_]+"]
        FACTORY --> RIGETTI_PATTERN["rigetti\.([\w-_]+\.)*[\w-_]+"]
    end
    
    subgraph "Submitter Types"
        MS_PATTERN --> MS_SUBMITTER["MicrosoftSimulatorSubmitter"]
        MS_EST_PATTERN --> MS_EST_SUBMITTER["MicrosoftEstimatorSubmitter"] 
        IONQ_PATTERN --> IONQ_SUBMITTER["IonQQirSubmitter"]
        QUANTINUUM_PATTERN --> QUANTINUUM_SUBMITTER["QuantinuumQirSubmitter"]
        QCI_PATTERN --> QCI_SUBMITTER["QCIQirSubmitter"]
        RIGETTI_PATTERN --> RIGETTI_SUBMITTER["RigettiQirSubmitter"]
    end
    
    subgraph "Target Capabilities"
        MS_SUBMITTER --> FULL_COMP["FullComputation"]
        MS_EST_SUBMITTER --> FULL_COMP
        IONQ_SUBMITTER --> BASIC_EXEC["BasicExecution"]
        QUANTINUUM_SUBMITTER --> ADAPTIVE["AdaptiveExecution"]
        QUANTINUUM_SUBMITTER --> BASIC_EXEC
        QCI_SUBMITTER --> ADAPTIVE
        QCI_SUBMITTER --> BASIC_EXEC
        RIGETTI_SUBMITTER --> BASIC_EXEC
    end
```

Sources: [src/Azure/Azure.Quantum.Client/SubmitterFactory.cs:25-55](), [src/Azure/Azure.Quantum.Client/SubmitterFactory.cs:147-168]()

## Submission Workflow

The Azure submission process handles both Q# and QIR submissions through different pathways, with validation, authentication, and job management.

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Driver as "Driver.Submit()"
    participant Azure as "Azure.Submit()"
    participant Factory as "SubmitterFactory"
    participant Submitter as "IQirSubmitter/IQSharpSubmitter"
    participant Workspace as "Azure Workspace"
    
    CLI->>Driver: submit command with args
    Driver->>Azure: Submit(settings, qsSubmission, qirSubmission)
    
    alt QIR submission available
        Azure->>Factory: QirSubmitter(settings)
        Factory-->>Azure: IQirSubmitter instance
        Azure->>Submitter: SubmitAsync(qirStream, entryPoint, args)
    else Q# submission only
        Azure->>Factory: QSharpSubmitter(settings) 
        Factory-->>Azure: IQSharpSubmitter instance
        Azure->>Submitter: SubmitAsync(entryPointInfo, argument)
    end
    
    Submitter->>Workspace: CreateWorkspace()
    Workspace-->>Submitter: Authenticated workspace
    Submitter->>Workspace: Submit job
    Workspace-->>Submitter: IQuantumMachineJob
    Submitter-->>Azure: Job result
    Azure-->>CLI: Display job URI or ID
```

The submission workflow includes dry run validation, error handling for Azure Quantum exceptions, and different output formats for job results.

Sources: [src/Simulation/EntryPointDriver/Azure/Azure.cs:67-108](), [src/Simulation/EntryPointDriver/Azure/Azure.cs:187-201](), [src/Simulation/EntryPointDriver/Azure/Azure.cs:209-260]()

## Submission Options and Job Parameters

The `SubmissionOptions` class encapsulates job configuration parameters that are passed to Azure Quantum services. These options control execution behavior and provide metadata for submitted jobs.

```mermaid
graph LR
    subgraph "SubmissionOptions Configuration"
        OPTIONS["SubmissionOptions"] --> FRIENDLY["FriendlyName"]
        OPTIONS --> SHOTS["Shots"] 
        OPTIONS --> INPUT_PARAMS["InputParams"]
        OPTIONS --> TARGET_CAP["TargetCapability"]
    end
    
    subgraph "Default Values"
        FRIENDLY --> EMPTY_NAME["\"\""]
        SHOTS --> DEFAULT_SHOTS["500"]
        INPUT_PARAMS --> EMPTY_DICT["ImmutableDictionary.Empty"]
        TARGET_CAP --> EMPTY_CAP["\"\""]
    end
    
    subgraph "Job Parameters Parsing" 
        CLI_PARAMS["--job-params key=value"] --> PARSE["Parsers.ParseDictionary()"]
        PARSE --> KEY_VALUE["KeyValuePair<string,string>"]
        KEY_VALUE --> INPUT_PARAMS
    end
```

Job parameters support key-value pairs passed through the `--job-params` command-line option, allowing target-specific configuration. The parsing handles extra equals signs in values as part of the value string.

Sources: [src/Simulation/Core/Submitters/SubmissionOptions.cs:1-66](), [src/Simulation/EntryPointDriver/Driver.cs:115-121](), [src/Simulation/EntryPointDriver.Tests/Tests.fs:985-1018]()

---

# Page: Entry Point Driver

# Entry Point Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Azure/Azure.Quantum.Client/SubmitterFactory.cs](src/Azure/Azure.Quantum.Client/SubmitterFactory.cs)
- [src/Simulation/Core/Submitters/SubmissionOptions.cs](src/Simulation/Core/Submitters/SubmissionOptions.cs)
- [src/Simulation/EntryPointDriver.Tests/Tests.fs](src/Simulation/EntryPointDriver.Tests/Tests.fs)
- [src/Simulation/EntryPointDriver/Azure/Azure.cs](src/Simulation/EntryPointDriver/Azure/Azure.cs)
- [src/Simulation/EntryPointDriver/Azure/AzureSettings.cs](src/Simulation/EntryPointDriver/Azure/AzureSettings.cs)
- [src/Simulation/EntryPointDriver/Driver.cs](src/Simulation/EntryPointDriver/Driver.cs)
- [src/Simulation/EntryPointDriver/DriverSettings.cs](src/Simulation/EntryPointDriver/DriverSettings.cs)
- [src/Simulation/Simulators.Tests/CoreTests.cs](src/Simulation/Simulators.Tests/CoreTests.cs)
- [src/Simulation/Simulators.Tests/TestProjects/QirExe/QirExe.csproj](src/Simulation/Simulators.Tests/TestProjects/QirExe/QirExe.csproj)

</details>



The Entry Point Driver is the command-line interface orchestrator for executing Q# programs, providing a unified interface for local simulation and Azure Quantum cloud submission. It serves as the primary execution entry point for compiled Q# applications, handling argument parsing, simulator selection, and cloud service integration.

For information about the underlying quantum simulators used by this driver, see [Quantum Simulators](#2). For details about Azure Quantum workspace management and cloud integration specifics, see [Azure Client and Workspace Management](#4.2).

## System Architecture

The Entry Point Driver implements a command-based CLI architecture using `System.CommandLine`, providing three primary execution modes: local simulation, Azure Quantum submission, and offline payload generation.

### Command Structure Overview

```mermaid
graph TB
    CLI["Command Line Interface"] --> Driver["Driver.cs"]
    Driver --> RootCmd["RootCommand"]
    RootCmd --> SimulateCmd["simulate (default)"]
    RootCmd --> SubmitCmd["submit"]
    RootCmd --> GenerateCmd["generateazurepayload"]
    
    SimulateCmd --> SimFactory["Simulator Factory"]
    SubmitCmd --> AzureSubmit["Azure.Submit()"]
    GenerateCmd --> PayloadGen["Azure.GenerateAzurePayload()"]
    
    SimFactory --> QSim["QuantumSimulator"]
    SimFactory --> SSim["SparseSimulator"] 
    SimFactory --> TSim["ToffoliSimulator"]
    SimFactory --> CustomSim["Custom Simulator"]
    
    AzureSubmit --> QIRSub["QIR Submitter"]
    AzureSubmit --> QSharpSub["Q# Submitter"]
    AzureSubmit --> QMachine["Quantum Machine"]
```

Sources: [src/Simulation/EntryPointDriver/Driver.cs:220-258](), [src/Simulation/EntryPointDriver/Azure/Azure.cs:67-108]()

### Core Components

The Entry Point Driver is built around several key classes that handle different aspects of program execution:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Driver` | Main orchestrator and command builder | `Run()`, `CreateSimulateEntryPointCommand()` |
| `Azure` | Cloud submission handler | `Submit()`, `GenerateAzurePayload()` |
| `DriverSettings` | Configuration management | Property accessors for simulator names |
| `AzureSettings` | Cloud-specific settings | `CreateWorkspace()`, `CreateCredentials()` |

Sources: [src/Simulation/EntryPointDriver/Driver.cs:27-213](), [src/Simulation/EntryPointDriver/DriverSettings.cs:10-86]()

## Command Line Interface Structure

### Entry Point Resolution

The driver supports both single and multiple entry point scenarios. When a single entry point exists, its command becomes the default, allowing direct execution without subcommands.

```mermaid
graph LR
    Args["Command Line Args"] --> Parser["CommandLineBuilder"]
    Parser --> EntryPoints["Entry Points Collection"]
    
    EntryPoints --> Single{{"Single Entry Point?"}}
    Single -->|Yes| DefaultCmd["Set as Root Default"]
    Single -->|No| SubCommands["Create Sub Commands"]
    
    DefaultCmd --> Execute["Direct Execution"]
    SubCommands --> Named["Named Entry Point Selection"]
    Named --> Execute
```

Sources: [src/Simulation/EntryPointDriver/Driver.cs:246-250](), [src/Simulation/EntryPointDriver/Driver.cs:280-291]()

### Option Management and Shadowing

The driver implements sophisticated option conflict resolution, where entry point parameters can shadow built-in driver options:

```mermaid
graph TB
    UserOption["User Provided Option"] --> Available{{"Alias Available?"}}
    Available -->|Yes| UseValue["Use Provided Value"]
    Available -->|No| Required{{"Required Option?"}}
    
    Required -->|Yes| Error["Show Conflict Error"]
    Required -->|No| DefaultValue["Use Default + Warning"]
    
    DefaultValue --> ShowWarning["Display Override Warning"]
    UseValue --> Proceed["Continue Execution"]
    ShowWarning --> Proceed
    Error --> Exit["Exit with Error"]
```

Sources: [src/Simulation/EntryPointDriver/Driver.cs:311-327](), [src/Simulation/EntryPointDriver/Driver.cs:337-355]()

## Execution Modes

### Simulate Command

The simulate command executes Q# programs using local quantum simulators. It supports multiple simulator types and handles parameter validation.

```mermaid
graph TD
    SimCmd["simulate command"] --> ParseArgs["Parse Arguments"]
    ParseArgs --> ValidateParams["Validate Parameters"]
    ValidateParams --> SelectSim["Select Simulator"]
    
    SelectSim --> QSim["QuantumSimulator"]
    SelectSim --> SSim["SparseSimulator"]
    SelectSim --> TSim["ToffoliSimulator"]
    SelectSim --> Custom["Custom Simulator"]
    
    QSim --> CreateInstance["Create Simulator Instance"]
    SSim --> CreateInstance
    TSim --> CreateInstance
    Custom --> CreateInstance
    
    CreateInstance --> ExecuteEntry["Execute Entry Point"]
    ExecuteEntry --> DisplayResult["Display Result"]
```

Sources: [src/Simulation/EntryPointDriver/Driver.cs:457-469](), [src/Simulation/EntryPointDriver/Driver.cs:529-530]()

### Submit Command 

The submit command handles Azure Quantum job submission with support for multiple submission pathways:

```mermaid
graph TD
    SubmitCmd["submit command"] --> ValidateSettings["Validate Azure Settings"]
    ValidateSettings --> LocationCheck{{"Location/BaseUri provided?"}}
    LocationCheck -->|No| LocationError["Display Location Error"]
    LocationCheck -->|Yes| SelectSubmitter["Select Submitter Type"]
    
    SelectSubmitter --> QIRSubmitter{{"QIR Available?"}}
    QIRSubmitter -->|Yes| SubmitQIR["Submit QIR Entry Point"]
    QIRSubmitter -->|No| QSharpSubmitter{{"Q# Submitter Available?"}}
    
    QSharpSubmitter -->|Yes| SubmitQSharp["Submit Q# Entry Point"]
    QSharpSubmitter -->|No| QuantumMachine{{"Quantum Machine Available?"}}
    
    QuantumMachine -->|Yes| SubmitMachine["Submit via Quantum Machine"]
    QuantumMachine -->|No| NoSubmitterError["Display No Submitter Error"]
    
    SubmitQIR --> HandleResult["Handle Job Result"]
    SubmitQSharp --> HandleResult
    SubmitMachine --> HandleResult
```

Sources: [src/Simulation/EntryPointDriver/Azure/Azure.cs:67-108](), [src/Simulation/EntryPointDriver/Driver.cs:539-560]()

### Generate Azure Payload Command

This hidden command generates Azure Quantum submission payloads offline for debugging and validation purposes.

Sources: [src/Simulation/EntryPointDriver/Azure/Azure.cs:32-54](), [src/Simulation/EntryPointDriver/Driver.cs:518-520]()

## Simulator Integration

### Simulator Selection Logic

The driver supports both built-in and custom simulators through a flexible factory pattern:

```mermaid
graph LR
    SimName["Simulator Name"] --> BuiltIn{{"Built-in Simulator?"}}
    BuiltIn -->|Yes| CreateBuiltIn["Create Built-in Instance"]
    BuiltIn -->|No| CustomFactory["Use Custom Factory"]
    
    CreateBuiltIn --> QSimInstance["QuantumSimulator"]
    CreateBuiltIn --> SSimInstance["SparseSimulator"] 
    CreateBuiltIn --> TSimInstance["ToffoliSimulator"]
    
    CustomFactory --> CustomInstance["Custom Simulator Instance"]
    
    QSimInstance --> ExecuteOn["Execute Entry Point"]
    SSimInstance --> ExecuteOn
    TSimInstance --> ExecuteOn
    CustomInstance --> ExecuteOn
```

Sources: [src/Simulation/EntryPointDriver/DriverSettings.cs:48-54](), [src/Simulation/EntryPointDriver/Driver.cs:193-203]()

### Parameter Type Support

The driver supports comprehensive Q# type system integration for command-line parameter parsing:

| Q# Type | CLI Representation | Parser |
|---------|-------------------|---------|
| `Int` | `--param 42` | Standard integer parser |
| `BigInt` | `--param 9223372036854775808` | Arbitrary precision parser |
| `Double` | `--param 4.2` | Floating point parser |
| `Bool` | `--param true` | Boolean parser |
| `String` | `--param "Hello"` | String parser |
| `Pauli` | `--param PauliX` | Enum parser (case insensitive) |
| `Result` | `--param Zero` | Enum parser with numeric aliases |
| `Range` | `--param "0..2..10"` | Custom range parser |
| Arrays | `--param val1 val2` | Multi-value parsing |

Sources: [src/Simulation/EntryPointDriver.Tests/Tests.fs:240-376]()

## Azure Quantum Integration

### Submission Pipeline

The Azure submission process involves multiple submitter types and error handling strategies:

```mermaid
graph TD
    AzureSettings["AzureSettings"] --> CreateWorkspace["CreateWorkspace()"]
    CreateWorkspace --> Credentials["CreateCredentials()"]
    CreateWorkspace --> ClientOptions["CreateClientOptions()"]
    
    Credentials --> TokenCred["TokenCredential"]
    ClientOptions --> UserAgent["UserAgent Configuration"]
    
    TokenCred --> Workspace["Azure Workspace"]
    UserAgent --> Workspace
    
    Workspace --> SubmitterFactory["SubmitterFactory"]
    SubmitterFactory --> QIRSub["QIR Submitter"]
    SubmitterFactory --> QSharpSub["Q# Submitter"]
    SubmitterFactory --> QMachine["Quantum Machine"]
    
    QIRSub --> JobSubmission["Job Submission"]
    QSharpSub --> JobSubmission
    QMachine --> JobSubmission
    
    JobSubmission --> JobResult["IQuantumMachineJob"]
    JobResult --> DisplayOutput["Display Job URI/ID"]
```

Sources: [src/Simulation/EntryPointDriver/Azure/AzureSettings.cs:177-190](), [src/Azure/Azure.Quantum.Client/SubmitterFactory.cs:91-92]()

### Error Handling and Validation

The driver implements comprehensive error handling for Azure submission scenarios:

```mermaid
graph TD
    Submit["Submit Request"] --> DryRun{{"Dry Run Mode?"}}
    DryRun -->|Yes| Validate["Validate Only"]
    DryRun -->|No| SubmitJob["Submit Job"]
    
    Validate --> ValidationResult["Display Validation Result"]
    SubmitJob --> JobTask["Task<IQuantumMachineJob>"]
    
    JobTask --> TryCatch["Exception Handling"]
    TryCatch --> Success["Success Path"]
    TryCatch --> AzureEx["AzureQuantumException"]
    TryCatch --> TranslationEx["QuantumProcessorTranslationException"]
    TryCatch --> TargetEx["TargetInvocationException"]
    
    Success --> DisplayJob["Display Job Information"]
    AzureEx --> DisplayAzureError["Display Azure Error"]
    TranslationEx --> DisplayTranslationError["Display Translation Error"]
    TargetEx --> HandleInnerEx["Handle Inner Exception"]
```

Sources: [src/Simulation/EntryPointDriver/Azure/Azure.cs:209-260](), [src/Simulation/EntryPointDriver/Azure/Azure.cs:285-296]()

## Testing and Validation

The Entry Point Driver includes comprehensive test coverage validating parameter parsing, simulator integration, and Azure submission workflows. The test suite covers edge cases like parameter shadowing, type validation, and error scenarios.

Key test categories include:
- Parameter type validation for all Q# types
- Simulator selection and execution
- Azure submission with various configurations
- Error handling and validation scenarios
- Command-line option conflicts and shadowing

Sources: [src/Simulation/EntryPointDriver.Tests/Tests.fs:217-1030](), [src/Simulation/Simulators.Tests/CoreTests.cs:68-181]()

---

# Page: Azure Client and Workspace Management

# Azure Client and Workspace Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Azure/Azure.Quantum.Client.Test/WorkspaceTest.cs](src/Azure/Azure.Quantum.Client.Test/WorkspaceTest.cs)
- [src/Azure/Azure.Quantum.Client/Exceptions/WorkspaceClientException.cs](src/Azure/Azure.Quantum.Client/Exceptions/WorkspaceClientException.cs)
- [src/Azure/Azure.Quantum.Client/JobManagement/CloudJob.cs](src/Azure/Azure.Quantum.Client/JobManagement/CloudJob.cs)
- [src/Azure/Azure.Quantum.Client/JobManagement/IWorkspace.cs](src/Azure/Azure.Quantum.Client/JobManagement/IWorkspace.cs)
- [src/Azure/Azure.Quantum.Client/JobManagement/QuotaInfo.cs](src/Azure/Azure.Quantum.Client/JobManagement/QuotaInfo.cs)
- [src/Azure/Azure.Quantum.Client/JobManagement/Workspace.cs](src/Azure/Azure.Quantum.Client/JobManagement/Workspace.cs)
- [src/Simulation/EntryPointDriver.Tests/Tests.qs](src/Simulation/EntryPointDriver.Tests/Tests.qs)
- [src/Simulation/EntryPointDriver/IEntryPoint.cs](src/Simulation/EntryPointDriver/IEntryPoint.cs)

</details>



This document covers the Azure Quantum client library components responsible for managing workspace connections, job submission and lifecycle, resource quotas, and provider status. This system provides the bridge between local Q# programs and cloud-based Azure Quantum services.

For information about command-line entry point execution, see [Entry Point Driver](#4.1). For details about quantum hardware providers and target platforms, see [Target Platforms and Hardware Providers](#4.3).

## Core Architecture

The Azure client system is built around the `Workspace` class which implements the `IWorkspace` interface and provides comprehensive job and resource management capabilities for Azure Quantum services.

```mermaid
graph TB
    subgraph "Client Interface Layer"
        IWorkspace["IWorkspace<br/>Interface"]
        Workspace["Workspace<br/>Implementation"]
    end
    
    subgraph "Job Management"
        CloudJob["CloudJob<br/>Job Lifecycle"]
        JobDetails["JobDetails<br/>Azure Model"]
    end
    
    subgraph "Resource Management"
        QuotaInfo["QuotaInfo<br/>Usage Tracking"]
        ProviderStatusInfo["ProviderStatusInfo<br/>Provider Health"]
    end
    
    subgraph "Azure Integration"
        QuantumJobClient["QuantumJobClient<br/>Azure SDK"]
        TokenCredential["TokenCredential<br/>Authentication"]
        QuantumJobClientOptions["QuantumJobClientOptions<br/>Client Configuration"]
    end
    
    subgraph "Exception Handling"
        WorkspaceClientException["WorkspaceClientException<br/>Error Management"]
        AzureQuantumException["AzureQuantumException<br/>Base Exception"]
    end
    
    IWorkspace --> Workspace
    Workspace --> CloudJob
    Workspace --> QuotaInfo
    Workspace --> ProviderStatusInfo
    Workspace --> QuantumJobClient
    Workspace --> TokenCredential
    Workspace --> QuantumJobClientOptions
    Workspace --> WorkspaceClientException
    CloudJob --> JobDetails
    WorkspaceClientException --> AzureQuantumException
    
    QuantumJobClient --> JobDetails
```

**Sources:** [src/Azure/Azure.Quantum.Client/JobManagement/IWorkspace.cs:1-109](), [src/Azure/Azure.Quantum.Client/JobManagement/Workspace.cs:1-281](), [src/Azure/Azure.Quantum.Client/JobManagement/CloudJob.cs:1-150]()

## Workspace Connection and Authentication

The `Workspace` class manages Azure Quantum workspace connections and handles authentication through Azure credentials.

### Workspace Initialization

The workspace requires core Azure resource identifiers and supports optional authentication and configuration parameters:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `subscriptionId` | `string` | Yes | Azure subscription identifier |
| `resourceGroupName` | `string` | Yes | Resource group containing the workspace |
| `workspaceName` | `string` | Yes | Name of the Azure Quantum workspace |
| `location` | `string` | Yes | Azure region where workspace was created |
| `credential` | `TokenCredential` | No | Authentication credentials (defaults to `DefaultAzureCredentials`) |
| `options` | `QuantumJobClientOptions` | No | Client configuration options |

### Authentication Flow

```mermaid
graph LR
    subgraph "Credential Resolution"
        CredentialParam["credential parameter"]
        CredentialFactory["CredentialFactory.CreateCredential"]
        DefaultCredential["DefaultAzureCredentials"]
    end
    
    subgraph "Client Configuration"
        ClientOptions["QuantumJobClientOptions"]
        ApplicationId["ApplicationId Setup"]
        EnvVariable["AZURE_QUANTUM_NET_APPID"]
    end
    
    subgraph "Azure Client"
        QuantumJobClient["QuantumJobClient"]
        AzureService["Azure Quantum Service"]
    end
    
    CredentialParam --> CredentialFactory
    CredentialFactory --> DefaultCredential
    DefaultCredential --> QuantumJobClient
    
    ClientOptions --> ApplicationId
    EnvVariable --> ApplicationId
    ApplicationId --> QuantumJobClient
    
    QuantumJobClient --> AzureService
```

**Sources:** [src/Azure/Azure.Quantum.Client/JobManagement/Workspace.cs:36-69](), [src/Azure/Azure.Quantum.Client/JobManagement/Workspace.cs:87-108]()

The workspace constructor performs validation and credential setup, with automatic fallback to `DefaultAzureCredentials` when no explicit credential is provided. The client options support application ID tracking for telemetry, combining values from both constructor parameters and environment variables.

## Job Management Operations

The workspace provides comprehensive job lifecycle management through asynchronous operations that interact with the Azure Quantum service.

### Core Job Operations

```mermaid
graph TB
    subgraph "Job Submission Flow"
        SubmitJobAsync["SubmitJobAsync<br/>(CloudJob)"]
        CreateJobAsync["Client.CreateJobAsync<br/>(jobId, JobDetails)"]
        CloudJobResult["CloudJob<br/>(Result)"]
    end
    
    subgraph "Job Monitoring"
        GetJobAsync["GetJobAsync<br/>(jobId)"]
        ListJobsAsync["ListJobsAsync<br/>()"]
        RefreshAsync["CloudJob.RefreshAsync<br/>()"]
    end
    
    subgraph "Job Control"
        CancelJobAsync["CancelJobAsync<br/>(jobId)"]
        WaitForCompletion["CloudJob.WaitForCompletion<br/>()"]
    end
    
    subgraph "Job Status"
        InProgress["InProgress<br/>Property"]
        Succeeded["Succeeded<br/>Property"]
        Failed["Failed<br/>Property"]
    end
    
    SubmitJobAsync --> CreateJobAsync
    CreateJobAsync --> CloudJobResult
    
    GetJobAsync --> CloudJobResult
    ListJobsAsync --> CloudJobResult
    CloudJobResult --> RefreshAsync
    
    CancelJobAsync --> CloudJobResult
    CloudJobResult --> WaitForCompletion
    
    CloudJobResult --> InProgress
    CloudJobResult --> Succeeded
    CloudJobResult --> Failed
```

**Sources:** [src/Azure/Azure.Quantum.Client/JobManagement/Workspace.cs:120-140](), [src/Azure/Azure.Quantum.Client/JobManagement/Workspace.cs:148-166](), [src/Azure/Azure.Quantum.Client/JobManagement/CloudJob.cs:132-141]()

### CloudJob Lifecycle Management

The `CloudJob` class provides job state management and monitoring capabilities:

| Property | Type | Description |
|----------|------|-------------|
| `Id` | `string` | Unique job identifier |
| `Status` | `string` | Current job status (Waiting, Executing, Succeeded, Failed, Cancelled) |
| `InProgress` | `bool` | Whether job is still executing |
| `Succeeded` | `bool` | Whether job completed successfully |
| `Failed` | `bool` | Whether job execution failed |
| `OutputDataUri` | `Uri` | Location of job results when available |

**Sources:** [src/Azure/Azure.Quantum.Client/JobManagement/CloudJob.cs:37-66](), [src/Azure/Azure.Quantum.Client/JobManagement/CloudJob.cs:88-98]()

## Resource and Provider Management

The workspace provides access to quota information and provider status for resource management and availability monitoring.

### Quota Management

The `ListQuotasAsync` method returns quota information through `QuotaInfo` objects:

```mermaid
graph LR
    subgraph "Quota Information"
        QuotaInfo["QuotaInfo"]
        Dimension["Dimension<br/>(quota type)"]
        ProviderId["ProviderId<br/>(quantum provider)"]
        Utilization["Utilization<br/>(current usage)"]
        Limit["Limit<br/>(maximum allowed)"]
        Period["Period<br/>(measurement timeframe)"]
    end
    
    subgraph "Provider Status"
        ProviderStatusInfo["ProviderStatusInfo"]
        ProviderTargets["Targets<br/>(available systems)"]
        ProviderHealth["Provider Health"]
    end
    
    QuotaInfo --> Dimension
    QuotaInfo --> ProviderId
    QuotaInfo --> Utilization
    QuotaInfo --> Limit
    QuotaInfo --> Period
    
    ProviderStatusInfo --> ProviderTargets
    ProviderStatusInfo --> ProviderHealth
```

**Sources:** [src/Azure/Azure.Quantum.Client/JobManagement/QuotaInfo.cs:46-79](), [src/Azure/Azure.Quantum.Client/JobManagement/Workspace.cs:218-226](), [src/Azure/Azure.Quantum.Client/JobManagement/Workspace.cs:235-243]()

### Storage Access Management

The workspace provides secure access to linked Azure Storage through SAS URI generation:

```csharp
Task<string> GetSasUriAsync(string containerName, string blobName = null, CancellationToken cancellationToken = default)
```

This method enables secure upload and download of job input data and results without exposing storage account keys.

**Sources:** [src/Azure/Azure.Quantum.Client/JobManagement/Workspace.cs:254-263]()

## Integration with Entry Point Driver

The workspace integrates with the Entry Point Driver system through the `IEntryPoint` interface for Azure job submission.

```mermaid
graph TB
    subgraph "Entry Point System"
        IEntryPoint["IEntryPoint<br/>Interface"]
        Submit["Submit<br/>(ParseResult, AzureSettings)"]
        GenerateAzurePayload["GenerateAzurePayload<br/>(ParseResult, GenerateAzurePayloadSettings)"]
    end
    
    subgraph "Workspace Integration"
        AzureSettings["AzureSettings<br/>Configuration"]
        Workspace["Workspace<br/>Connection"]
        CloudJob["CloudJob<br/>Submission"]
    end
    
    subgraph "Job Payload"
        JobDetails["JobDetails<br/>Job Definition"]
        InputData["Input Data<br/>Q# Program"]
        TargetConfig["Target Configuration<br/>Provider/Hardware"]
    end
    
    IEntryPoint --> Submit
    IEntryPoint --> GenerateAzurePayload
    Submit --> AzureSettings
    AzureSettings --> Workspace
    Workspace --> CloudJob
    
    GenerateAzurePayload --> JobDetails
    JobDetails --> InputData
    JobDetails --> TargetConfig
    CloudJob --> JobDetails
```

**Sources:** [src/Simulation/EntryPointDriver/IEntryPoint.cs:42-50](), [src/Azure/Azure.Quantum.Client.Test/WorkspaceTest.cs:367-387]()

## Error Handling

The system provides comprehensive error handling through the `WorkspaceClientException` class which captures Azure-specific error information.

### Exception Information

`WorkspaceClientException` captures detailed context for troubleshooting:

| Property | Type | Description |
|----------|------|-------------|
| `ErrorCode` | `string` | Azure service error code |
| `Status` | `int` | HTTP status code from Azure response |
| `SubscriptionId` | `string` | Azure subscription involved in error |
| `ResourceGroupName` | `string` | Resource group context |
| `WorkspaceName` | `string` | Workspace context |
| `Location` | `string` | Azure region context |
| `JobId` | `string` | Job identifier if error is job-related |

### Exception Creation Pattern

The workspace creates context-rich exceptions for all operations:

```csharp
private WorkspaceClientException CreateException(Exception inner, string message, string jobId = "")
{
    return new WorkspaceClientException(message, SubscriptionId, ResourceGroupName, WorkspaceName, Location, jobId, inner);
}
```

This pattern ensures consistent error reporting with full Azure context across all workspace operations.

**Sources:** [src/Azure/Azure.Quantum.Client/Exceptions/WorkspaceClientException.cs:55-79](), [src/Azure/Azure.Quantum.Client/JobManagement/Workspace.cs:265-278]()

---

# Page: Target Platforms and Hardware Providers

# Target Platforms and Hardware Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Simulation/Simulators.Tests/TestProjects/IntrinsicTests/IntrinsicTests.csproj](src/Simulation/Simulators.Tests/TestProjects/IntrinsicTests/IntrinsicTests.csproj)
- [src/Simulation/Simulators.Tests/TestProjects/IonQExe/IonQExe.csproj](src/Simulation/Simulators.Tests/TestProjects/IonQExe/IonQExe.csproj)
- [src/Simulation/Simulators.Tests/TestProjects/QCIExe/QCIExe.csproj](src/Simulation/Simulators.Tests/TestProjects/QCIExe/QCIExe.csproj)
- [src/Simulation/Simulators.Tests/TestProjects/TargetedExe/TargetedExe.csproj](src/Simulation/Simulators.Tests/TestProjects/TargetedExe/TargetedExe.csproj)
- [src/Simulation/Simulators.Tests/TestProjects/UnitTests/UnitTests.csproj](src/Simulation/Simulators.Tests/TestProjects/UnitTests/UnitTests.csproj)
- [src/Simulation/TargetDefinitions/Decompositions/Utils.qs](src/Simulation/TargetDefinitions/Decompositions/Utils.qs)
- [src/Simulation/TargetDefinitions/Tests/DecompositionTests.qs](src/Simulation/TargetDefinitions/Tests/DecompositionTests.qs)
- [src/Simulation/TargetDefinitions/Tests/Reference.qs](src/Simulation/TargetDefinitions/Tests/Reference.qs)
- [src/Simulation/TargetDefinitions/Tests/Tests.TargetDefinitions.csproj](src/Simulation/TargetDefinitions/Tests/Tests.TargetDefinitions.csproj)
- [src/Simulation/TargetDefinitions/Tests/Type1/Tests.Type1.csproj](src/Simulation/TargetDefinitions/Tests/Type1/Tests.Type1.csproj)

</details>



This document covers the quantum hardware provider support and target platform configuration in the Microsoft Quantum Development Kit. It describes how Q# programs can be compiled and executed across different quantum hardware backends, including cloud-based quantum processing units (QPUs) and their specific capabilities.

For information about local quantum simulation, see [Quantum Simulators](#2). For details about Azure Quantum integration and job submission, see [Azure Client and Workspace Management](#4.2).

## Overview

The quantum runtime supports multiple hardware providers through a target-based compilation system. Each hardware provider has specific execution targets and capabilities that determine how Q# programs are compiled and optimized for that platform.

## Supported Hardware Providers

### Hardware Provider Configuration

```mermaid
graph TB
    subgraph "Hardware Providers"
        IONQ["IonQ<br/>Trapped Ion Systems"]
        QUANTINUUM["Quantinuum<br/>Adaptive Execution"]
        QCI["QCI<br/>Photonic Systems"]
    end
    
    subgraph "Execution Targets"
        IONQ_QPU["ionq.qpu"]
        QUANTINUUM_QPU["quantinuum.qpu"]
        QCI_QPU["qci.qpu"]
    end
    
    subgraph "Target Capabilities"
        ADAPTIVE["AdaptiveExecution"]
        BASIC["BasicExecution"]
    end
    
    subgraph "Project Configuration"
        EXEC_TARGET["ExecutionTarget"]
        TARGET_CAP["TargetCapability"]
        PROVIDER_PKG["ProviderPackages"]
    end
    
    IONQ --> IONQ_QPU
    QUANTINUUM --> QUANTINUUM_QPU
    QCI --> QCI_QPU
    
    QUANTINUUM_QPU --> ADAPTIVE
    IONQ_QPU --> BASIC
    QCI_QPU --> BASIC
    
    EXEC_TARGET --> IONQ_QPU
    EXEC_TARGET --> QUANTINUUM_QPU
    EXEC_TARGET --> QCI_QPU
    
    TARGET_CAP --> ADAPTIVE
    TARGET_CAP --> BASIC
```

Sources: [src/Simulation/Simulators.Tests/TestProjects/IonQExe/IonQExe.csproj:11](), [src/Simulation/Simulators.Tests/TestProjects/QCIExe/QCIExe.csproj:11](), [src/Simulation/Simulators.Tests/TestProjects/TargetedExe/TargetedExe.csproj:10-11]()

### IonQ Platform

The IonQ platform provides trapped ion quantum computing capabilities. Projects targeting IonQ are configured with the `ionq.qpu` execution target.

**Project Configuration:**
- `ExecutionTarget`: `ionq.qpu`
- Core packages excluded for provider-specific implementations
- Standard quantum operations supported

### Quantinuum Platform  

Quantinuum systems support advanced capabilities including adaptive execution, which allows for dynamic quantum program execution based on intermediate measurement results.

**Project Configuration:**
- `ExecutionTarget`: `quantinuum.qpu`
- `TargetCapability`: `AdaptiveExecution`
- Enhanced control flow and conditional execution support

### QCI Platform

QCI (Quantum Computing Inc.) provides photonic quantum computing systems with their own execution characteristics.

**Project Configuration:**  
- `ExecutionTarget`: `qci.qpu`
- Specialized core packages for photonic systems
- `Microsoft.Quantum.Type3.Core` package integration

Sources: [src/Simulation/Simulators.Tests/TestProjects/IonQExe/IonQExe.csproj:1-26](), [src/Simulation/Simulators.Tests/TestProjects/QCIExe/QCIExe.csproj:1-26](), [src/Simulation/Simulators.Tests/TestProjects/TargetedExe/TargetedExe.csproj:1-20]()

## Execution Targets and Project Configuration

### MSBuild Property Configuration

The following table shows the key MSBuild properties used to configure projects for different hardware targets:

| Property | Purpose | Example Values |
|----------|---------|----------------|
| `ExecutionTarget` | Specifies the target hardware platform | `ionq.qpu`, `quantinuum.qpu`, `qci.qpu` |
| `TargetCapability` | Defines platform-specific capabilities | `AdaptiveExecution`, `BasicExecution` |
| `IncludeProviderPackages` | Controls inclusion of provider-specific packages | `true`, `false` |
| `IsTargetPackage` | Marks packages as target-specific | `true`, `false` |

### Target-Specific Core Packages

```mermaid
graph LR
    subgraph "Core Package Types"
        CORE["Microsoft.Quantum.QSharp.Core"]
        TYPE1["Microsoft.Quantum.Type1.Core"]
        TYPE3["Microsoft.Quantum.Type3.Core"]
    end
    
    subgraph "Hardware Targets"
        QUANTINUUM_TARGET["quantinuum.qpu"]
        QCI_TARGET["qci.qpu"]
        IONQ_TARGET["ionq.qpu"]
    end
    
    QUANTINUUM_TARGET --> TYPE1
    QCI_TARGET --> TYPE3
    IONQ_TARGET --> CORE
    
    TYPE1 --> CORE
    TYPE3 --> CORE
```

Sources: [src/Simulation/Simulators.Tests/TestProjects/TargetedExe/TargetedExe.csproj:17](), [src/Simulation/Simulators.Tests/TestProjects/QCIExe/QCIExe.csproj:16](), [src/Simulation/Simulators.Tests/TestProjects/IonQExe/IonQExe.csproj:15]()

## Target Capabilities

### Adaptive Execution

Adaptive execution allows quantum programs to make decisions based on measurement results during execution. This capability is primarily supported by Quantinuum systems.

**Features:**
- Conditional quantum operations based on classical data
- Dynamic circuit generation during execution  
- Enhanced quantum-classical hybrid algorithms

### Basic Execution

Standard quantum program execution model where the entire quantum circuit is determined before execution begins.

**Features:**
- Static quantum circuits
- Predefined operation sequences
- Compatible with most quantum hardware platforms

Sources: [src/Simulation/Simulators.Tests/TestProjects/TargetedExe/TargetedExe.csproj:10-11]()

## Target-Specific Decompositions

### Intrinsic Operations

The quantum runtime provides hardware-agnostic intrinsic operations that are decomposed differently based on the target platform. Core intrinsic operations include:

- **Single-qubit gates**: `H`, `X`, `Y`, `Z`, `S`, `T`, `Rx`, `Ry`, `Rz`
- **Two-qubit gates**: `CNOT`, `CZ`, `SWAP`, `Rzz`  
- **Multi-qubit operations**: `CCNOT`, `Exp`
- **Measurement operations**: `MZ`, `Reset`

### Decomposition Strategy

```mermaid
graph TB
    subgraph "Q# Intrinsic Operations"
        INTRINSIC["H, X, Y, Z, CNOT, etc."]
    end
    
    subgraph "Target-Specific Decompositions"
        IONQ_DECOMP["IonQ Decompositions"]
        QUANTINUUM_DECOMP["Quantinuum Decompositions"]  
        QCI_DECOMP["QCI Decompositions"]
    end
    
    subgraph "Hardware-Specific Gates"
        IONQ_GATES["Native IonQ Gates"]
        QUANTINUUM_GATES["Native Quantinuum Gates"]
        QCI_GATES["Native QCI Gates"]
    end
    
    INTRINSIC --> IONQ_DECOMP
    INTRINSIC --> QUANTINUUM_DECOMP
    INTRINSIC --> QCI_DECOMP
    
    IONQ_DECOMP --> IONQ_GATES
    QUANTINUUM_DECOMP --> QUANTINUUM_GATES  
    QCI_DECOMP --> QCI_GATES
```

Sources: [src/Simulation/TargetDefinitions/Tests/Tests.TargetDefinitions.csproj:14-31](), [src/Simulation/TargetDefinitions/Tests/Tests.TargetDefinitions.csproj:34-61]()

### Utility Functions

The decomposition system includes utility functions for common quantum operations:

- **Control collection**: `CollectControls`, `AdjustForSingleControl`
- **Pauli transformations**: `MapPauli`, `RemovePauliI`  
- **Measurement utilities**: `EntangleForJointMeasure`
- **Multi-controlled operations**: `PhaseCCX`, `CCZ`

Sources: [src/Simulation/TargetDefinitions/Decompositions/Utils.qs:65-84](), [src/Simulation/TargetDefinitions/Decompositions/Utils.qs:18-43](), [src/Simulation/TargetDefinitions/Decompositions/Utils.qs:86-116]()

## Testing and Validation

### Cross-Platform Testing Infrastructure

The testing system validates quantum operations across different target platforms using reference implementations and decomposition verification.

```mermaid
graph TB
    subgraph "Test Projects"
        INTRINSIC_TESTS["IntrinsicTests"]
        TARGET_TESTS["TargetDefinitionTests"]
        DECOMP_TESTS["DecompositionTests"]
    end
    
    subgraph "Reference Implementations"
        REF_OPS["Reference.qs<br/>Reference Operations"]
        REF_ASSERT["AssertOperationsEqualReferenced"]
    end
    
    subgraph "Validation Methods"
        UNITARY_VERIFY["VerifyUnitaryAndFunctors"]
        SPARSE_SIM["SparseSimulator Testing"]
        ENTANGLED_STATE["PrepareEntangledState"]
    end
    
    INTRINSIC_TESTS --> REF_OPS
    TARGET_TESTS --> REF_OPS  
    DECOMP_TESTS --> REF_OPS
    
    REF_OPS --> REF_ASSERT
    REF_ASSERT --> UNITARY_VERIFY
    UNITARY_VERIFY --> SPARSE_SIM
    UNITARY_VERIFY --> ENTANGLED_STATE
```

Sources: [src/Simulation/TargetDefinitions/Tests/Reference.qs:94-105](), [src/Simulation/TargetDefinitions/Tests/DecompositionTests.qs:11-14](), [src/Simulation/TargetDefinitions/Tests/DecompositionTests.qs:140-145]()

### Reference Operation Validation

The `Reference.qs` file provides canonical implementations of quantum operations used for cross-platform validation:

**Key Validation Operations:**
- `AssertOperationsEqualReferenced`: Compares actual vs. expected operation behavior
- `PrepareEntangledState`: Creates entangled states for testing
- `VerifyUnitaryAndFunctors`: Tests unitary operations and their adjoints/controlled variants

Sources: [src/Simulation/TargetDefinitions/Tests/Reference.qs:9-73](), [src/Simulation/TargetDefinitions/Tests/Reference.qs:84-105]()

### Performance Optimization

The decomposition tests run primarily on the `SparseSimulator` for performance reasons, as highly entangled test states are efficiently represented in sparse state simulation compared to full state simulation.

Sources: [src/Simulation/TargetDefinitions/Tests/DecompositionTests.qs:7-9](), [src/Simulation/TargetDefinitions/Tests/DecompositionTests.qs:11]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/steps-codecheck.yml](build/steps-codecheck.yml)
- [build/steps-init.yml](build/steps-init.yml)
- [global.json](global.json)
- [src/Azure/Azure.Quantum.Client/Microsoft.Azure.Quantum.Client.csproj](src/Azure/Azure.Quantum.Client/Microsoft.Azure.Quantum.Client.csproj)
- [src/Qir/Tools/Microsoft.Quantum.Qir.Runtime.Tools.csproj](src/Qir/Tools/Microsoft.Quantum.Qir.Runtime.Tools.csproj)
- [src/Simulation/AutoSubstitution/Microsoft.Quantum.AutoSubstitution.csproj](src/Simulation/AutoSubstitution/Microsoft.Quantum.AutoSubstitution.csproj)
- [src/Simulation/EntryPointDriver.Tests/Tests.Microsoft.Quantum.EntryPointDriver.fsproj](src/Simulation/EntryPointDriver.Tests/Tests.Microsoft.Quantum.EntryPointDriver.fsproj)
- [src/Simulation/QSharpFoundation.Tests/Tests.Microsoft.Quantum.QSharp.Foundation.csproj](src/Simulation/QSharpFoundation.Tests/Tests.Microsoft.Quantum.QSharp.Foundation.csproj)
- [src/Simulation/Simulators.Tests/Circuits/Arrays.qs](src/Simulation/Simulators.Tests/Circuits/Arrays.qs)
- [src/Xunit/Microsoft.Quantum.Xunit.nuspec](src/Xunit/Microsoft.Quantum.Xunit.nuspec)

</details>



The testing infrastructure provides comprehensive testing capabilities for Q# programs, quantum operations, and the quantum runtime system. This system enables developers to validate quantum algorithms, simulator implementations, and integration with Azure Quantum services through a unified testing framework built on xUnit.

For information about the specific simulators being tested, see [Quantum Simulators](#2). For details about QIR execution and validation, see [QIR System](#3).

## Overview and Architecture

The testing infrastructure consists of multiple layers that validate different aspects of the quantum development stack, from individual Q# operations to complete quantum programs and runtime components.

```mermaid
flowchart TD
    subgraph "Testing Framework Layer"
        XUNIT["Microsoft.Quantum.Xunit<br/>Q# Testing Framework"]
        TESTATTR["@Test Attributes<br/>Simulator Selection"]
        ASSERTIONS["Quantum Assertions<br/>Measurement Validation"]
    end
    
    subgraph "Test Project Layer" 
        EPDRIVER["EntryPointDriver.Tests<br/>CLI Testing"]
        FOUNDATION["QSharpFoundation.Tests<br/>Core Library Testing"]
        CIRCUITS["Test Circuits<br/>Arrays.qs, etc."]
    end
    
    subgraph "Simulator Testing"
        QSIMTEST["QuantumSimulator Tests<br/>Full State Vector"]
        SSIMTEST["SparseSimulator Tests<br/>Memory Efficient"]
        TSIMTEST["ToffoliSimulator Tests<br/>Classical Logic"]
        TRACETEST["QCTraceSimulator Tests<br/>Resource Analysis"]
    end
    
    subgraph "QIR Testing Infrastructure"
        QIRSTDLIB["QIR stdlib Tests<br/>test-qir-stdlib.ps1"]
        QIRTESTS["QIR Tests<br/>test-qir-tests.ps1"]
        QIRSAMPLES["QIR Samples<br/>test-qir-samples.ps1"]
    end
    
    subgraph "Build Integration"
        CODECHECK["steps-codecheck.yml<br/>CI/CD Pipeline"]
        TESTRUN["Test Execution<br/>dotnet test"]
    end
    
    XUNIT --> TESTATTR
    XUNIT --> ASSERTIONS
    TESTATTR --> QSIMTEST
    TESTATTR --> SSIMTEST
    TESTATTR --> TSIMTEST
    TESTATTR --> TRACETEST
    
    EPDRIVER --> XUNIT
    FOUNDATION --> XUNIT
    CIRCUITS --> XUNIT
    
    CODECHECK --> QIRSTDLIB
    CODECHECK --> QIRTESTS
    CODECHECK --> QIRSAMPLES
    CODECHECK --> TESTRUN
```

**Sources:** [src/Xunit/Microsoft.Quantum.Xunit.nuspec:1-32](), [src/Simulation/EntryPointDriver.Tests/Tests.Microsoft.Quantum.EntryPointDriver.fsproj:1-34](), [build/steps-codecheck.yml:40-61]()

## Q# Testing Framework (Microsoft.Quantum.Xunit)

The `Microsoft.Quantum.Xunit` package provides the foundation for testing Q# programs using the xUnit framework. It extends xUnit with quantum-specific testing capabilities and simulator integration.

### Core Components

```mermaid
classDiagram
    class XunitPackage {
        +id: Microsoft.Quantum.Xunit
        +dependencies: xunit 2.3.1
        +dependencies: Microsoft.NET.Test.Sdk 17.4.1
        +dependencies: Microsoft.Quantum.Runtime.Core 0.28.302812
    }
    
    class TestAttributes {
        +Test("QuantumSimulator")
        +Test("SparseSimulator") 
        +Test("ToffoliSimulator")
        +Test("QCTraceSimulator")
    }
    
    class QuantumAssertions {
        +AssertMeasurement()
        +AssertEqual()
        +AssertPhaseEqual()
    }
    
    class SimulatorSelection {
        +QuantumSimulator
        +SparseSimulator
        +ToffoliSimulator
        +QCTraceSimulator
    }
    
    XunitPackage --> TestAttributes
    XunitPackage --> QuantumAssertions
    TestAttributes --> SimulatorSelection
```

The framework enables:
- **Simulator-specific testing**: Tests can be annotated to run on specific quantum simulators
- **Quantum assertions**: Specialized assertion methods for quantum measurements and states
- **Integration with .NET testing tools**: Compatible with standard .NET testing infrastructure
- **Cross-platform testing**: Supports testing across different target platforms

**Sources:** [src/Xunit/Microsoft.Quantum.Xunit.nuspec:1-32](), [src/Simulation/Simulators.Tests/Circuits/Arrays.qs:29-48]()

## Test Project Structure and Organization

Test projects follow a consistent structure that enables comprehensive validation of different system components.

### Test Project Types

| Test Project | Purpose | Key Dependencies |
|--------------|---------|------------------|
| `EntryPointDriver.Tests` | CLI and entry point validation | xunit, Microsoft.Quantum.EntryPointDriver |
| `QSharpFoundation.Tests` | Core Q# library testing | Microsoft.Quantum.Xunit, QSharp.Core |
| `Simulators.Tests` | Simulator implementation validation | Multiple simulator projects |
| `AutoSubstitution.Tests` | Code optimization testing | Microsoft.Quantum.AutoSubstitution |

### Test Circuit Organization

```mermaid
flowchart LR
    subgraph "Test Circuits"
        ARRAYS["Arrays.qs<br/>Array Operations"]
        QUANTUM["Quantum.qs<br/>Gate Operations"]  
        CLASSICAL["Classical.qs<br/>Control Flow"]
        DIAGNOSTICS["Diagnostics.qs<br/>Assertions"]
    end
    
    subgraph "Test Annotations"
        QSIM["@Test('QuantumSimulator')"]
        SSIM["@Test('SparseSimulator')"]
        TSIM["@Test('ToffoliSimulator')"]
        TRACE["@Test('QCTraceSimulator')"]
    end
    
    ARRAYS --> QSIM
    ARRAYS --> SSIM
    QUANTUM --> QSIM
    QUANTUM --> SSIM
    QUANTUM --> TSIM
    CLASSICAL --> TSIM
    DIAGNOSTICS --> TRACE
```

Test circuits use the `@Test` attribute to specify which simulators should execute each test:

```
@Test("QuantumSimulator")
@Test("SparseSimulator")
function CreateArrayWithPositiveSize() : Unit {
    let xs = [true, size = 3];
    AssertEqual([true, true, true], xs);
}
```

**Sources:** [src/Simulation/EntryPointDriver.Tests/Tests.Microsoft.Quantum.EntryPointDriver.fsproj:1-34](), [src/Simulation/QSharpFoundation.Tests/Tests.Microsoft.Quantum.QSharp.Foundation.csproj:1-21](), [src/Simulation/Simulators.Tests/Circuits/Arrays.qs:29-34]()

## Multi-Simulator Testing Strategy

The testing infrastructure validates quantum operations across multiple simulator implementations to ensure consistent behavior and identify simulator-specific optimizations.

### Simulator Test Coverage Matrix

```mermaid
graph TD
    subgraph "Test Categories"
        ARRAYS["Array Operations<br/>CreateArray, Length, Update"]
        GATES["Quantum Gates<br/>H, CNOT, Measurement"]
        CONTROL["Control Flow<br/>If, For, While"]
        ALLOC["Qubit Management<br/>Allocation, Reset"]
    end
    
    subgraph "Simulator Targets"
        QS["QuantumSimulator<br/>Full State Vector"]
        SS["SparseSimulator<br/>Sparse Representation"]
        TS["ToffoliSimulator<br/>Classical Boolean"]
        TR["QCTraceSimulator<br/>Resource Tracking"]
    end
    
    ARRAYS --> QS
    ARRAYS --> SS
    GATES --> QS
    GATES --> SS
    GATES --> TS
    CONTROL --> QS
    CONTROL --> SS
    CONTROL --> TS
    ALLOC --> QS
    ALLOC --> SS
    ALLOC --> TR
```

### Test Execution Patterns

Tests use specific patterns to validate quantum operations:

- **Measurement assertions**: `AssertMeasurement([PauliX], [q], Zero, "")`
- **State validation**: `AssertEqual()` for classical results
- **Resource validation**: Implicit through `QCTraceSimulator` execution
- **Memory validation**: Tested through `SparseSimulator` execution

**Sources:** [src/Simulation/Simulators.Tests/Circuits/Arrays.qs:29-102]()

## QIR Testing Infrastructure

The QIR (Quantum Intermediate Representation) testing infrastructure validates the compilation and execution of quantum programs through the QIR toolchain.

### QIR Test Pipeline

```mermaid
flowchart TD
    subgraph "QIR Build Process"
        PREREQ["src/Qir/Runtime/prerequisites.ps1<br/>Install Dependencies"]
        BUILD["src/Qir/Runtime/build-qir-stdlib.ps1<br/>Build Standard Library"]
        NATIVE["build-native-simulator.ps1<br/>Native Components"]
    end
    
    subgraph "QIR Test Execution"
        STDLIB["src/Qir/Runtime/test-qir-stdlib.ps1<br/>Standard Library Tests"]
        TESTS["src/Qir/Tests/test-qir-tests.ps1<br/>QIR Runtime Tests"]
        SAMPLES["src/Qir/Samples/test-qir-samples.ps1<br/>Sample Program Tests"]
    end
    
    subgraph "Validation Targets"
        RUNTIME["QIR Runtime<br/>Core Functionality"]
        INTEROP["C++ Interop<br/>Native Integration"]
        PERFORMANCE["Performance<br/>Optimization Validation"]
    end
    
    PREREQ --> BUILD
    BUILD --> NATIVE
    NATIVE --> STDLIB
    STDLIB --> TESTS
    TESTS --> SAMPLES
    
    STDLIB --> RUNTIME
    TESTS --> INTEROP
    SAMPLES --> PERFORMANCE
```

The QIR testing process includes:
- **Prerequisites installation**: Setting up the QIR build environment
- **Standard library testing**: Validating core QIR operations
- **Runtime testing**: Testing the QIR execution engine
- **Sample validation**: End-to-end testing with complete programs

**Sources:** [build/steps-codecheck.yml:22-61](), [src/Qir/Tools/Microsoft.Quantum.Qir.Runtime.Tools.csproj:1-51]()

## Build Integration and Continuous Testing

The testing infrastructure is integrated into the build pipeline through automated CI/CD processes that ensure comprehensive validation across all components.

### Build Pipeline Test Execution

```mermaid
sequenceDiagram
    participant CI as "CI Pipeline"
    participant PREREQ as "Prerequisites"
    participant QIR as "QIR Tests"
    participant SIM as "Simulator Tests"
    participant DOTNET as ".NET Tests"
    
    CI->>PREREQ: Install Dependencies
    PREREQ->>CI: Environment Ready
    
    CI->>QIR: Build QIR stdlib
    QIR->>CI: QIR Built
    
    CI->>SIM: Build Native Simulator
    SIM->>CI: Simulator Built
    
    CI->>QIR: Run QIR Tests
    QIR->>CI: QIR Tests Pass
    
    CI->>DOTNET: Run .NET Tests
    DOTNET->>CI: .NET Tests Pass
    
    CI->>SIM: Run Sample Tests
    SIM->>CI: All Tests Complete
```

The build pipeline executes tests in this order:
1. **QIR standard library tests**: Validate core quantum operations
2. **QIR runtime tests**: Test compilation and execution infrastructure  
3. **QIR sample tests**: End-to-end validation of complete programs
4. **.NET test suite**: Standard unit and integration tests

### Test Configuration

Test projects are configured with:
- **Target Framework**: `net6.0` for cross-platform compatibility
- **Platform Target**: `x64` for optimal performance
- **Test SDK**: `Microsoft.NET.Test.Sdk` version 17.4.1
- **xUnit**: Version 2.4.0+ for test execution

**Sources:** [build/steps-codecheck.yml:1-62](), [src/Simulation/EntryPointDriver.Tests/Tests.Microsoft.Quantum.EntryPointDriver.fsproj:1-34](), [src/Simulation/QSharpFoundation.Tests/Tests.Microsoft.Quantum.QSharp.Foundation.csproj:1-21]()

---

# Page: Q# Testing Framework

# Q# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/steps-codecheck.yml](build/steps-codecheck.yml)
- [build/steps-init.yml](build/steps-init.yml)
- [global.json](global.json)
- [src/Azure/Azure.Quantum.Client/Microsoft.Azure.Quantum.Client.csproj](src/Azure/Azure.Quantum.Client/Microsoft.Azure.Quantum.Client.csproj)
- [src/Qir/Tools/Microsoft.Quantum.Qir.Runtime.Tools.csproj](src/Qir/Tools/Microsoft.Quantum.Qir.Runtime.Tools.csproj)
- [src/Simulation/AutoSubstitution/Microsoft.Quantum.AutoSubstitution.csproj](src/Simulation/AutoSubstitution/Microsoft.Quantum.AutoSubstitution.csproj)
- [src/Simulation/EntryPointDriver.Tests/Tests.Microsoft.Quantum.EntryPointDriver.fsproj](src/Simulation/EntryPointDriver.Tests/Tests.Microsoft.Quantum.EntryPointDriver.fsproj)
- [src/Simulation/QSharpFoundation.Tests/Tests.Microsoft.Quantum.QSharp.Foundation.csproj](src/Simulation/QSharpFoundation.Tests/Tests.Microsoft.Quantum.QSharp.Foundation.csproj)
- [src/Simulation/Simulators.Tests/Circuits/Arrays.qs](src/Simulation/Simulators.Tests/Circuits/Arrays.qs)
- [src/Xunit/Microsoft.Quantum.Xunit.nuspec](src/Xunit/Microsoft.Quantum.Xunit.nuspec)

</details>



The Q# Testing Framework provides xUnit-based testing infrastructure specifically designed for quantum programs and operations. It enables developers to write and execute tests for Q# code across different quantum simulators and execution targets, integrating seamlessly with the .NET testing ecosystem.

This framework handles test discovery, simulator selection, and execution orchestration for quantum operations. For information about the underlying quantum simulators, see [Quantum Simulators](#2). For details about test project organization and validation approaches, see [Test Projects and Validation](#5.2).

## Architecture Overview

The Q# Testing Framework is built as an extension to the standard xUnit testing framework, providing quantum-specific capabilities while maintaining compatibility with existing .NET testing tools.

### Core Testing Infrastructure

```mermaid
graph TB
    subgraph "xUnit Integration Layer"
        XunitPackage["Microsoft.Quantum.Xunit<br/>NuGet Package"]
        TestSdk["Microsoft.NET.Test.Sdk<br/>Test Runner Integration"]
        XunitCore["xunit 2.3.1<br/>Base Testing Framework"]
    end
    
    subgraph "Q# Test Execution"
        TestAttributes["@Test Attributes<br/>Simulator Selection"]
        TestDiscovery["Test Discovery<br/>Q# Operation Scanning"]
        SimulatorFactory["Simulator Factory<br/>Target Instantiation"]
    end
    
    subgraph "Quantum Simulators"
        QuantumSim["QuantumSimulator<br/>Full State Vector"]
        SparseSim["SparseSimulator<br/>Memory Optimized"]
        ToffoliSim["ToffoliSimulator<br/>Classical Logic"]
        TraceSim["QCTraceSimulator<br/>Resource Analysis"]
    end
    
    subgraph "Runtime Infrastructure"
        RuntimeCore["Microsoft.Quantum.Runtime.Core<br/>Base Runtime Services"]
        QSharpCore["Microsoft.Quantum.QSharp.Core<br/>Q# Language Runtime"]
    end
    
    XunitPackage --> TestSdk
    XunitPackage --> XunitCore
    XunitPackage --> TestAttributes
    
    TestAttributes --> TestDiscovery
    TestDiscovery --> SimulatorFactory
    
    SimulatorFactory --> QuantumSim
    SimulatorFactory --> SparseSim
    SimulatorFactory --> ToffoliSim
    SimulatorFactory --> TraceSim
    
    QuantumSim --> RuntimeCore
    SparseSim --> RuntimeCore
    ToffoliSim --> RuntimeCore
    TraceSim --> RuntimeCore
    
    RuntimeCore --> QSharpCore
```

**Core Testing Infrastructure**
Sources: [src/Xunit/Microsoft.Quantum.Xunit.nuspec:1-32]()

### Test Annotation System

The framework uses Q# attributes to specify which simulators should execute each test, enabling targeted testing across different execution environments.

```mermaid
graph LR
    subgraph "Q# Test Operations"
        TestOp["Q# Test Operation<br/>function or operation"]
        TestAttrib1["@Test('QuantumSimulator')"]
        TestAttrib2["@Test('SparseSimulator')"]
        TestAttrib3["@Test('ToffoliSimulator')"]
    end
    
    subgraph "Test Execution Matrix"
        QSimTest["QuantumSimulator<br/>Test Instance"]
        SparseTest["SparseSimulator<br/>Test Instance"]
        ToffoliTest["ToffoliSimulator<br/>Test Instance"]
    end
    
    subgraph "xUnit Test Results"
        QResult["Test Result<br/>QuantumSimulator"]
        SResult["Test Result<br/>SparseSimulator"]  
        TResult["Test Result<br/>ToffoliSimulator"]
    end
    
    TestOp --> TestAttrib1
    TestOp --> TestAttrib2
    TestOp --> TestAttrib3
    
    TestAttrib1 --> QSimTest
    TestAttrib2 --> SparseTest
    TestAttrib3 --> ToffoliTest
    
    QSimTest --> QResult
    SparseTest --> SResult
    ToffoliTest --> TResult
```

**Test Annotation System**
Sources: [src/Simulation/Simulators.Tests/Circuits/Arrays.qs:29-30](), [src/Simulation/Simulators.Tests/Circuits/Arrays.qs:36-37](), [src/Simulation/Simulators.Tests/Circuits/Arrays.qs:47-48]()

## Test Attributes and Simulator Selection

The framework supports multiple test attributes that specify execution targets:

| Attribute | Simulator | Purpose |
|-----------|-----------|---------|
| `@Test("QuantumSimulator")` | `QuantumSimulator` | Full quantum state simulation |
| `@Test("SparseSimulator")` | `SparseSimulator` | Memory-efficient sparse simulation |
| `@Test("ToffoliSimulator")` | `ToffoliSimulator` | Classical reversible logic simulation |
| `@Test("QCTraceSimulator")` | `QCTraceSimulator` | Resource estimation and analysis |

### Example Test Structure

```qsharp
@Test("QuantumSimulator")
@Test("SparseSimulator")
function CreateArrayWithPositiveSize() : Unit {
    let xs = [true, size = 3];
    AssertEqual([true, true, true], xs);
}
```

This pattern allows the same test logic to be executed across multiple simulators, ensuring consistent behavior and enabling performance comparisons.

Sources: [src/Simulation/Simulators.Tests/Circuits/Arrays.qs:29-34](), [src/Simulation/Simulators.Tests/Circuits/Arrays.qs:36-41]()

## Project Configuration and Dependencies

### NuGet Package Structure

The `Microsoft.Quantum.Xunit` package provides the core testing infrastructure with these key dependencies:

- **xunit 2.3.1**: Base xUnit testing framework
- **Microsoft.NET.Test.Sdk 17.4.1**: .NET test runner integration  
- **Microsoft.Quantum.Runtime.Core**: Quantum runtime services

```mermaid
graph TB
    subgraph "Package Dependencies"
        QXunit["Microsoft.Quantum.Xunit<br/>Testing Framework"]
        NetTestSdk["Microsoft.NET.Test.Sdk<br/>17.4.1"]
        Xunit["xunit<br/>2.3.1"]
        RuntimeCore["Microsoft.Quantum.Runtime.Core<br/>0.28.302812"]
    end
    
    subgraph "Test Project Structure"
        TestProj["Test Project<br/>.csproj"]
        QSharpFiles["Q# Test Files<br/>.qs"]
        CSharpFiles["C# Test Files<br/>.cs"]
    end
    
    subgraph "Build Integration"
        MSBuild["MSBuild<br/>Compilation"]
        TestRunner["Test Runner<br/>Discovery & Execution"]
        CISystem["CI Pipeline<br/>Automated Testing"]
    end
    
    QXunit --> NetTestSdk
    QXunit --> Xunit
    QXunit --> RuntimeCore
    
    TestProj --> QXunit
    TestProj --> QSharpFiles
    TestProj --> CSharpFiles
    
    TestProj --> MSBuild
    MSBuild --> TestRunner
    TestRunner --> CISystem
```

**Package Dependencies and Project Structure**
Sources: [src/Xunit/Microsoft.Quantum.Xunit.nuspec:22-26](), [src/Simulation/QSharpFoundation.Tests/Tests.Microsoft.Quantum.QSharp.Foundation.csproj:10-15]()

### Test Project Configuration

Test projects typically follow this structure:

```xml
<Project Sdk="Microsoft.Quantum.Sdk">
  <PropertyGroup>
    <TargetFramework>net6.0</TargetFramework>
    <IsPackable>false</IsPackable>
  </PropertyGroup>
  
  <ItemGroup>
    <PackageReference Include="Microsoft.NET.Test.Sdk" Version="17.4.1" />
    <PackageReference Include="xunit" Version="2.4.1" />
    <PackageReference Include="xunit.runner.visualstudio" Version="2.4.5" />
  </ItemGroup>
  
  <ItemGroup>
    <ProjectReference Include="..\..\Xunit\Microsoft.Quantum.Xunit.csproj" />
  </ItemGroup>
</Project>
```

Sources: [src/Simulation/QSharpFoundation.Tests/Tests.Microsoft.Quantum.QSharp.Foundation.csproj:1-21]()

## Build System Integration

The testing framework integrates with the broader build system through PowerShell scripts and YAML pipeline definitions that coordinate test execution across different components.

### CI Pipeline Integration

```mermaid
graph TB
    subgraph "Build Pipeline Steps"
        Prerequisites["Install Prerequisites<br/>NuGet, .NET SDK"]
        QIRBuild["Build QIR Components<br/>qir-stdlib, native simulator"]
        QSharpBuild["Build Q# Components<br/>Runtime, simulators"]
    end
    
    subgraph "Test Execution"
        QIRTests["QIR Tests<br/>build-qir-tests.ps1<br/>test-qir-tests.ps1"]
        QSharpTests["Q# Framework Tests<br/>xunit test discovery"]
        SampleTests["Sample Tests<br/>test-qir-samples.ps1"]
    end
    
    subgraph "Test Categories"
        UnitTests["Unit Tests<br/>Individual operations"]
        IntegrationTests["Integration Tests<br/>Simulator compatibility"]
        SampleValidation["Sample Validation<br/>End-to-end workflows"]
    end
    
    Prerequisites --> QIRBuild
    Prerequisites --> QSharpBuild
    
    QIRBuild --> QIRTests
    QSharpBuild --> QSharpTests
    QIRBuild --> SampleTests
    
    QIRTests --> UnitTests
    QSharpTests --> UnitTests
    QSharpTests --> IntegrationTests
    SampleTests --> SampleValidation
```

**Build System Integration**
Sources: [build/steps-codecheck.yml:40-61](), [build/steps-codecheck.yml:22-28](), [build/steps-codecheck.yml:30-38]()

The framework supports both automated CI testing and local development workflows, providing consistent test execution across different environments while maintaining integration with the broader Quantum Development Kit build system.

Sources: [build/steps-init.yml:45-47](), [global.json:1-5]()

---

# Page: Test Projects and Validation

# Test Projects and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Simulation/Simulators.Tests/TestProjects/IntrinsicTests/IntrinsicTests.csproj](src/Simulation/Simulators.Tests/TestProjects/IntrinsicTests/IntrinsicTests.csproj)
- [src/Simulation/Simulators.Tests/TestProjects/IonQExe/IonQExe.csproj](src/Simulation/Simulators.Tests/TestProjects/IonQExe/IonQExe.csproj)
- [src/Simulation/Simulators.Tests/TestProjects/QCIExe/QCIExe.csproj](src/Simulation/Simulators.Tests/TestProjects/QCIExe/QCIExe.csproj)
- [src/Simulation/Simulators.Tests/TestProjects/TargetedExe/TargetedExe.csproj](src/Simulation/Simulators.Tests/TestProjects/TargetedExe/TargetedExe.csproj)
- [src/Simulation/Simulators.Tests/TestProjects/UnitTests/UnitTests.csproj](src/Simulation/Simulators.Tests/TestProjects/UnitTests/UnitTests.csproj)

</details>



## Purpose and Scope

This document describes the test project structure and validation approaches used throughout the Microsoft Quantum Development Kit. It covers the organization of test projects, their configuration patterns, and how validation is performed across different quantum execution targets including local simulators and cloud-based quantum hardware providers.

For information about the underlying Q# testing framework and xUnit integration, see [Q# Testing Framework](#5.1). For details about error handling and debugging capabilities, see [Error Handling and Debugging](#5.3).

## Test Project Architecture

The quantum development kit employs a comprehensive testing strategy with multiple specialized test projects designed to validate different aspects of the system. These test projects are organized under the simulators test directory and target various execution environments.

### Test Project Structure

The testing infrastructure consists of several distinct project types, each serving specific validation purposes:

```mermaid
graph TB
    subgraph "Test Project Categories"
        UNIT["UnitTests<br/>General validation"]
        INTRINSIC["IntrinsicTests<br/>Core operations"]
        TARGETED["TargetedExe<br/>Hardware-specific"]
        PROVIDER["Provider Tests<br/>Cloud platforms"]
    end
    
    subgraph "Hardware Target Projects"
        IONQ["IonQExe<br/>ionq.qpu target"]
        QCI["QCIExe<br/>qci.qpu target"] 
        QUANTINUUM["TargetedExe<br/>quantinuum.qpu target"]
    end
    
    subgraph "Supporting Libraries"
        LIB1["Library1<br/>Test dependencies"]
        LIB2["Library2<br/>Test dependencies"]
        LIBSPACE["Library with Spaces<br/>Path handling tests"]
    end
    
    subgraph "Core References"
        SIMULATORS["Microsoft.Quantum.Simulators"]
        QSHARP_CORE["Microsoft.Quantum.QSharp.Core"]
        ENTRY_DRIVER["Microsoft.Quantum.EntryPointDriver"]
    end
    
    UNIT --> LIB1
    UNIT --> LIB2 
    UNIT --> LIBSPACE
    UNIT --> SIMULATORS
    
    INTRINSIC --> QSHARP_CORE
    
    IONQ --> QSHARP_CORE
    QCI --> QSHARP_CORE
    QUANTINUUM --> QSHARP_CORE
    QUANTINUUM --> ENTRY_DRIVER
    
    TARGETED --> QUANTINUUM
    PROVIDER --> IONQ
    PROVIDER --> QCI
```

**Sources:** [src/Simulation/Simulators.Tests/TestProjects/UnitTests/UnitTests.csproj:12-17](), [src/Simulation/Simulators.Tests/TestProjects/IntrinsicTests/IntrinsicTests.csproj:11-13](), [src/Simulation/Simulators.Tests/TestProjects/IonQExe/IonQExe.csproj:14-16](), [src/Simulation/Simulators.Tests/TestProjects/QCIExe/QCIExe.csproj:14-17](), [src/Simulation/Simulators.Tests/TestProjects/TargetedExe/TargetedExe.csproj:14-18]()

### Project Configuration Patterns

All test projects follow consistent configuration patterns using the `Microsoft.Quantum.Sdk` and include standardized xUnit testing dependencies. The following table summarizes the key configuration aspects:

| Project | Target Framework | Output Type | Execution Target | Special Features |
|---------|-----------------|-------------|------------------|------------------|
| UnitTests | net6.0 | Library | Local | `ExposeReferencesViaTestNames=true` |
| IntrinsicTests | net6.0 | Library | Local | Core operation validation |
| IonQExe | net6.0 | Exe | ionq.qpu | `NoEntryPoint=true` |
| QCIExe | net6.0 | Exe | qci.qpu | `NoEntryPoint=true` |
| TargetedExe | net6.0 | Exe | quantinuum.qpu | `AdaptiveExecution` capability |

**Sources:** [src/Simulation/Simulators.Tests/TestProjects/UnitTests/UnitTests.csproj:3-6](), [src/Simulation/Simulators.Tests/TestProjects/IonQExe/IonQExe.csproj:3-11](), [src/Simulation/Simulators.Tests/TestProjects/QCIExe/QCIExe.csproj:3-11](), [src/Simulation/Simulators.Tests/TestProjects/TargetedExe/TargetedExe.csproj:2-12]()

## Validation Approaches

The validation strategy encompasses multiple dimensions to ensure comprehensive coverage across different execution environments and use cases.

### Multi-Target Validation Flow

The test projects implement a multi-target validation approach that tests quantum programs against both local simulators and cloud-based quantum hardware:

```mermaid
graph LR
    subgraph "Source Validation"
        QSHARP["Q# Source Code<br/>*.qs files"]
        COMPILE["Compilation<br/>Microsoft.Quantum.Sdk"]
    end
    
    subgraph "Local Validation" 
        UNIT_TEST["UnitTests<br/>Local simulators"]
        INTRINSIC_TEST["IntrinsicTests<br/>Core operations"]
    end
    
    subgraph "Cloud Platform Validation"
        IONQ_VAL["IonQExe<br/>ionq.qpu validation"]
        QCI_VAL["QCIExe<br/>qci.qpu validation"]
        QUANTINUUM_VAL["TargetedExe<br/>quantinuum.qpu validation"]
    end
    
    subgraph "Validation Results"
        XUNIT["xUnit Test Results<br/>Microsoft.NET.Test.Sdk"]
        REPORTS["Test Reports<br/>Validation feedback"]
    end
    
    QSHARP --> COMPILE
    COMPILE --> UNIT_TEST
    COMPILE --> INTRINSIC_TEST
    COMPILE --> IONQ_VAL
    COMPILE --> QCI_VAL
    COMPILE --> QUANTINUUM_VAL
    
    UNIT_TEST --> XUNIT
    INTRINSIC_TEST --> XUNIT  
    IONQ_VAL --> XUNIT
    QCI_VAL --> XUNIT
    QUANTINUUM_VAL --> XUNIT
    
    XUNIT --> REPORTS
```

**Sources:** [src/Simulation/Simulators.Tests/TestProjects/UnitTests/UnitTests.csproj:19-24](), [src/Simulation/Simulators.Tests/TestProjects/IonQExe/IonQExe.csproj:18-23](), [src/Simulation/Simulators.Tests/TestProjects/QCIExe/QCIExe.csproj:19-24]()

### Package Configuration Strategy

Test projects employ a controlled package inclusion strategy to ensure precise dependency management and avoid conflicts with different quantum execution environments:

| Configuration Property | UnitTests | IntrinsicTests | Hardware Targets | Purpose |
|------------------------|-----------|----------------|------------------|---------|
| `IncludeQSharpCorePackages` | false | false | false | Manual core control |
| `IncludeCSharpRuntime` | false | false | false | Custom runtime provision |
| `IncludeProviderPackages` | N/A | N/A | false | Provider-specific control |
| `NoEntryPoint` | N/A | N/A | true | Executable configuration |

**Sources:** [src/Simulation/Simulators.Tests/TestProjects/UnitTests/UnitTests.csproj:7-9](), [src/Simulation/Simulators.Tests/TestProjects/IntrinsicTests/IntrinsicTests.csproj:6-8](), [src/Simulation/Simulators.Tests/TestProjects/IonQExe/IonQExe.csproj:6-10](), [src/Simulation/Simulators.Tests/TestProjects/QCIExe/QCIExe.csproj:6-10]()

## Hardware-Specific Validation

Each quantum hardware provider requires specific validation approaches due to different capabilities, gate sets, and execution models.

### Provider-Specific Project Configuration

The hardware-specific test projects are configured with distinct execution targets and capabilities:

- **IonQExe**: Targets `ionq.qpu` for trapped ion quantum computing validation
- **QCIExe**: Targets `qci.qpu` with `Microsoft.Quantum.Type3.Core` for photonic quantum computing
- **TargetedExe**: Targets `quantinuum.qpu` with `AdaptiveExecution` capability for mid-circuit measurement scenarios

**Sources:** [src/Simulation/Simulators.Tests/TestProjects/IonQExe/IonQExe.csproj:11](), [src/Simulation/Simulators.Tests/TestProjects/QCIExe/QCIExe.csproj:11](), [src/Simulation/Simulators.Tests/TestProjects/TargetedExe/TargetedExe.csproj:10-11]()

### Dependency and Reference Management

Test projects maintain careful control over their dependencies to ensure proper isolation and targeting:

```mermaid
graph TB
    subgraph "Core Dependencies"
        QSHARP_CORE["Microsoft.Quantum.QSharp.Core<br/>Fundamental operations"]
        SIMULATORS["Microsoft.Quantum.Simulators<br/>Local execution"]
        ENTRY_DRIVER["Microsoft.Quantum.EntryPointDriver<br/>CLI integration"]
    end
    
    subgraph "Provider-Specific Dependencies"
        TYPE1_CORE["Microsoft.Quantum.Type1.Core<br/>Quantinuum target"]
        TYPE3_CORE["Microsoft.Quantum.Type3.Core<br/>QCI target"]
    end
    
    subgraph "Test Framework Dependencies"
        NET_TEST_SDK["Microsoft.NET.Test.Sdk<br/>v17.4.1"]
        XUNIT["xunit<br/>v2.4.1"]
        XUNIT_RUNNER["xunit.runner.visualstudio<br/>v2.4.5"]
        DOTNET_XUNIT["dotnet-xunit<br/>v2.3.1"]
    end
    
    subgraph "Test Libraries"
        LIB1["Library1<br/>Test support"]
        LIB2["Library2<br/>Test support"]
        LIB_SPACES["Library with Spaces<br/>Path handling"]
    end
```

**Sources:** [src/Simulation/Simulators.Tests/TestProjects/UnitTests/UnitTests.csproj:12-17](), [src/Simulation/Simulators.Tests/TestProjects/TargetedExe/TargetedExe.csproj:14-18](), [src/Simulation/Simulators.Tests/TestProjects/QCIExe/QCIExe.csproj:14-17]()

## Advanced Testing Features

### Reference Exposure Configuration

The `UnitTests` project utilizes `ExposeReferencesViaTestNames=true` to enable advanced reference handling during test execution, allowing tests to access and validate internal dependencies.

**Sources:** [src/Simulation/Simulators.Tests/TestProjects/UnitTests/UnitTests.csproj:6]()

### Verbosity and Debugging Support

The `TargetedExe` project includes `QscVerbosity=detailed` configuration to provide comprehensive compilation diagnostics for hardware-targeted quantum programs.

**Sources:** [src/Simulation/Simulators.Tests/TestProjects/TargetedExe/TargetedExe.csproj:5]()

### Target Package Specification

Projects targeting specific quantum hardware use `IsTargetPackage='true'` to identify provider-specific dependencies that should be included in the target execution environment.

**Sources:** [src/Simulation/Simulators.Tests/TestProjects/TargetedExe/TargetedExe.csproj:17](), [src/Simulation/Simulators.Tests/TestProjects/QCIExe/QCIExe.csproj:16]()

---

# Page: Error Handling and Debugging

# Error Handling and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Simulation/AutoSubstitution/Substitution.qs](src/Simulation/AutoSubstitution/Substitution.qs)
- [src/Simulation/Core/AbstractCallable.cs](src/Simulation/Core/AbstractCallable.cs)
- [src/Simulation/Core/Generics/GenericCallable.cs](src/Simulation/Core/Generics/GenericCallable.cs)
- [src/Simulation/Core/Operations/Adjoint.cs](src/Simulation/Core/Operations/Adjoint.cs)
- [src/Simulation/Core/Operations/Controlled.cs](src/Simulation/Core/Operations/Controlled.cs)
- [src/Simulation/Core/Operations/Operation.cs](src/Simulation/Core/Operations/Operation.cs)
- [src/Simulation/Core/Operations/OperationPartial.cs](src/Simulation/Core/Operations/OperationPartial.cs)
- [src/Simulation/Core/RuntimeMetadata.cs](src/Simulation/Core/RuntimeMetadata.cs)
- [src/Simulation/Core/TypeExtensions.cs](src/Simulation/Core/TypeExtensions.cs)
- [src/Simulation/Core/Udts/UDTPartial.cs](src/Simulation/Core/Udts/UDTPartial.cs)
- [src/Simulation/EntryPointDriver/Simulation.cs](src/Simulation/EntryPointDriver/Simulation.cs)
- [src/Simulation/QSharpFoundation/Diagnostics/UnitTests.qs](src/Simulation/QSharpFoundation/Diagnostics/UnitTests.qs)
- [src/Simulation/Simulators.Tests/Circuits/Fail.qs](src/Simulation/Simulators.Tests/Circuits/Fail.qs)
- [src/Simulation/Simulators.Tests/Circuits/RuntimeMetadataTest.qs](src/Simulation/Simulators.Tests/Circuits/RuntimeMetadataTest.qs)
- [src/Simulation/Simulators.Tests/Circuits/UnitTests.qs](src/Simulation/Simulators.Tests/Circuits/UnitTests.qs)
- [src/Simulation/Simulators.Tests/NativeOperationsTests.cs](src/Simulation/Simulators.Tests/NativeOperationsTests.cs)
- [src/Simulation/Simulators.Tests/RuntimeMetadataTests.cs](src/Simulation/Simulators.Tests/RuntimeMetadataTests.cs)
- [src/Simulation/Simulators.Tests/StackTraceTests.cs](src/Simulation/Simulators.Tests/StackTraceTests.cs)
- [src/Simulation/Simulators.Tests/TestProjects/IonQExe/IonQSimulation.qs](src/Simulation/Simulators.Tests/TestProjects/IonQExe/IonQSimulation.qs)
- [src/Simulation/Simulators.Tests/TypeExtensionsTest.cs](src/Simulation/Simulators.Tests/TypeExtensionsTest.cs)

</details>



This document covers the error handling and debugging infrastructure in the Q# runtime, including stack trace generation, runtime metadata tracking, exception propagation, and debugging support. This system provides comprehensive error reporting and debugging capabilities across all simulator implementations.

For information about the testing framework that utilizes these debugging capabilities, see [Q# Testing Framework](#5.1). For details about the specific simulator implementations that support these features, see [Quantum Simulators](#2).

## Stack Trace System

The Q# runtime provides comprehensive stack trace functionality that captures detailed execution context when operations fail. The system works across all simulator types and provides rich debugging information including source code locations and GitHub links.

### Stack Frame Structure

The core of the stack trace system is the `StackFrame` class which captures execution context for each operation in the call chain:

```mermaid
graph TB
    subgraph "StackFrame Components"
        FRAME["StackFrame"]
        CALLABLE["Callable Information"]
        LINE["Line Numbers"]
        SOURCE["Source Code Access"]
        URL["GitHub URLs"]
    end
    
    subgraph "Callable Details"
        FULLNAME["FullName"]
        VARIANT["Variant (Body/Adjoint/Controlled)"]
        STARTLINE["DeclarationStartLineNumber"]
        FAILLINE["FailedLineNumber"]
    end
    
    subgraph "Source Integration"
        PDB["PortablePDBEmbeddedFilesCache"]
        GITHUB["GitHub URL Mapping"]
        EXTRACT["Source Code Extraction"]
    end
    
    FRAME --> CALLABLE
    FRAME --> LINE
    FRAME --> SOURCE
    FRAME --> URL
    
    CALLABLE --> FULLNAME
    CALLABLE --> VARIANT
    LINE --> STARTLINE
    LINE --> FAILLINE
    SOURCE --> PDB
    SOURCE --> EXTRACT
    URL --> GITHUB
```

Sources: [src/Simulation/Simulators.Tests/StackTraceTests.cs:48-118]()

### Stack Trace Collection Process

The stack trace collection process operates through simulator call stack tracking:

```mermaid
sequenceDiagram
    participant OP as "Operation"
    participant SIM as "Simulator"
    participant SC as "StackTraceCollector"
    participant ST as "CallStack"
    
    OP->>SIM: Execute Operation
    SIM->>SC: Track Operation Entry
    SC->>ST: Push StackFrame
    
    note over OP: Operation Fails
    OP->>SIM: Throw ExecutionFailException
    SIM->>SC: Capture Stack Trace
    SC->>ST: Extract CallStack Array
    ST-->>SIM: StackFrame[]
    SIM-->>OP: Return Stack Information
```

Sources: [src/Simulation/Simulators.Tests/StackTraceTests.cs:232-260](), [src/Simulation/Simulators.Tests/StackTraceTests.cs:90-98]()

### Multi-Simulator Support

The stack trace system operates consistently across different simulator implementations:

| Simulator Type | Stack Trace Support | Features |
|----------------|-------------------|----------|
| `QuantumSimulator` | Full | Complete stack traces with source mapping |
| `SparseSimulator` | Full | Complete stack traces with source mapping |
| `ToffoliSimulator` | Full | Complete stack traces with source mapping |

Sources: [src/Simulation/Simulators.Tests/StackTraceTests.cs:34-37](), [src/Simulation/Simulators.Tests/StackTraceTests.cs:75-78]()

### Source Code Integration

The system provides rich source code integration through PDB files:

```mermaid
graph LR
    subgraph "Source Code Access"
        PDB["PortablePDBEmbeddedFilesCache"]
        URL["GitHub URL Generation"]
        EXTRACT["Source Extraction"]
    end
    
    subgraph "Output Formats"
        GITHUB["GitHub Links"]
        SOURCE["Formatted Source Code"]
        LINES["Line Number Padding"]
    end
    
    PDB --> URL
    PDB --> EXTRACT
    URL --> GITHUB
    EXTRACT --> SOURCE
    EXTRACT --> LINES
```

Sources: [src/Simulation/Simulators.Tests/StackTraceTests.cs:116-127](), [src/Simulation/Simulators.Tests/StackTraceTests.cs:293-296]()

## Runtime Metadata Tracking

The runtime metadata system provides detailed tracking of operation execution characteristics, supporting debugging and analysis workflows.

### RuntimeMetadata Structure

The `RuntimeMetadata` class captures comprehensive operation execution details:

```mermaid
graph TB
    subgraph "RuntimeMetadata Properties"
        LABEL["Label: Operation Name"]
        ARGS["FormattedNonQubitArgs: String"]
        ADJ["IsAdjoint: Boolean"]
        CTRL["IsControlled: Boolean"]
        MEAS["IsMeasurement: Boolean"]
        COMP["IsComposite: Boolean"]
    end
    
    subgraph "Qubit Information"
        CONTROLS["Controls: IEnumerable<Qubit>"]
        TARGETS["Targets: IEnumerable<Qubit>"]
    end
    
    subgraph "Hierarchical Structure"
        CHILDREN["Children: IEnumerable<IEnumerable<RuntimeMetadata>>"]
    end
    
    LABEL --> ARGS
    ARGS --> ADJ
    ADJ --> CTRL
    CTRL --> MEAS
    MEAS --> COMP
    CONTROLS --> TARGETS
    TARGETS --> CHILDREN
```

Sources: [src/Simulation/Core/RuntimeMetadata.cs:15-67]()

### Metadata Collection Across Operation Types

Different operation types contribute specific metadata patterns:

```mermaid
graph TB
    subgraph "Intrinsic Operations"
        CNOT["CNOT: IsControlled=true, Controls=[q1], Targets=[q2]"]
        RY["Ry: FormattedNonQubitArgs=(angle), Targets=[q]"]
        MEAS["M: IsMeasurement=true, Targets=[q]"]
    end
    
    subgraph "Composite Operations"
        RESETALL["ResetAll: IsComposite=true, Targets=qubits[]"]
        CONTROLLED["Controlled H: IsControlled=true, Controls=added"]
    end
    
    subgraph "Custom Operations"
        EMPTY["Empty: Label='Empty', no special flags"]
        WRAPPER["WrapperOp: FormattedNonQubitArgs=(op_name)"]
    end
```

Sources: [src/Simulation/Simulators.Tests/RuntimeMetadataTests.cs:199-234](), [src/Simulation/Simulators.Tests/RuntimeMetadataTests.cs:351-385](), [src/Simulation/Simulators.Tests/RuntimeMetadataTests.cs:579-613]()

### Argument Formatting System

The system includes sophisticated argument formatting through `TypeExtensions`:

```mermaid
graph LR
    subgraph "GetNonQubitArgumentsAsString Process"
        INPUT["Object Input"]
        TYPE["Type Analysis"]
        FORMAT["Format Decision"]
        OUTPUT["String Output"]
    end
    
    subgraph "Formatting Rules"
        QUBIT["Qubit/QArray<Qubit> → null"]
        CALLABLE["ICallable → Name"]
        STRING["String → Quoted"]
        ARRAY["Array → [item1, item2]"]
        TUPLE["Tuple → (item1, item2)"]
    end
    
    INPUT --> TYPE
    TYPE --> FORMAT
    FORMAT --> OUTPUT
    FORMAT --> QUBIT
    FORMAT --> CALLABLE
    FORMAT --> STRING
    FORMAT --> ARRAY
    FORMAT --> TUPLE
```

Sources: [src/Simulation/Core/TypeExtensions.cs:155-205](), [src/Simulation/Simulators.Tests/TypeExtensionsTest.cs:27-211]()

## Exception Handling Flow

The Q# runtime implements a structured exception handling system that ensures proper error propagation and cleanup.

### Operation Exception Handling Pattern

All operations follow a consistent exception handling pattern in their `Apply` methods:

```mermaid
sequenceDiagram
    participant CLIENT as "Client Code"
    participant OP as "Operation"
    participant FACTORY as "IOperationFactory"
    participant HANDLER as "Exception Handler"
    
    CLIENT->>OP: Apply(args)
    OP->>FACTORY: StartOperation(this, dataIn)
    
    note over OP: Execute __Body__
    alt Success
        OP->>FACTORY: EndOperation(this, dataOut)
        OP-->>CLIENT: Return result
    else Exception
        OP->>FACTORY: Fail(ExceptionDispatchInfo)
        OP->>HANDLER: Throw exception
        HANDLER-->>CLIENT: Propagate exception
        OP->>FACTORY: EndOperation(this, dataOut)
    end
```

Sources: [src/Simulation/Core/Operations/Operation.cs:89-109]()

### Exception Types and Handling

The system handles various exception types with specific behaviors:

| Exception Type | Usage | Stack Trace | Source |
|----------------|-------|-------------|---------|
| `ExecutionFailException` | Q# operation failures | Full stack trace | [src/Simulation/Simulators.Tests/StackTraceTests.cs:46-47]() |
| `AggregateException` | Async operation wrapping | Inner exception processing | [src/Simulation/Simulators.Tests/StackTraceTests.cs:86-88]() |
| General exceptions | System/runtime errors | Basic stack trace | [src/Simulation/Simulators.Tests/StackTraceTests.cs:271-277]() |

### Controlled and Adjoint Exception Propagation

Variant operations (Controlled, Adjoint) properly propagate exceptions while maintaining metadata:

```mermaid
graph TB
    subgraph "Exception Flow in Variants"
        BASE["Base Operation Exception"]
        CTRL["ControlledOperation Exception"]
        ADJ["AdjointedOperation Exception"]
        META["Metadata Preservation"]
    end
    
    subgraph "Variant Handling"
        CTRLMETA["IsControlled = true"]
        ADJMETA["IsAdjoint = !baseMetadata.IsAdjoint"]
        CONTROLS["Controls = combined"]
    end
    
    BASE --> CTRL
    BASE --> ADJ
    CTRL --> META
    ADJ --> META
    META --> CTRLMETA
    META --> ADJMETA
    META --> CONTROLS
```

Sources: [src/Simulation/Core/Operations/Controlled.cs:117-132](), [src/Simulation/Core/Operations/Adjoint.cs:77-84]()

## Error Logging and Output

The runtime provides configurable error logging with detailed stack trace output formatting.

### Logging Event System

Simulators expose logging events for error message capture:

```mermaid
graph LR
    subgraph "Logging Infrastructure"
        SIM["Simulator"]
        EVENT["OnLog Event"]
        HANDLER["Log Handler"]
        OUTPUT["Console/File Output"]
    end
    
    subgraph "Configuration"
        ENABLE["EnableStackTracePrinting"]
        FORMAT["Message Formatting"]
    end
    
    SIM --> EVENT
    EVENT --> HANDLER
    HANDLER --> OUTPUT
    ENABLE --> FORMAT
    FORMAT --> OUTPUT
```

Sources: [src/Simulation/Simulators.Tests/StackTraceTests.cs:303-304](), [src/Simulation/Simulators.Tests/StackTraceTests.cs:322]()

### Stack Trace Output Format

The system generates formatted stack trace output with consistent structure:

```
Unhandled exception. Microsoft.Quantum.Simulation.Core.ExecutionFailException: Always fail
 ---> Microsoft.Quantum.Simulation.Simulators.Tests.Circuits.AlwaysFail
   at Microsoft.Quantum.Simulation.Simulators.Tests.Circuits.AlwaysFail1 on <source_url>#L<line>
   at Microsoft.Quantum.Simulation.Simulators.Tests.Circuits.AlwaysFail2 on <source_url>#L<line>
   at Microsoft.Quantum.Simulation.Simulators.Tests.Circuits.AlwaysFail3 on <source_url>#L<line>
   at Microsoft.Quantum.Simulation.Simulators.Tests.Circuits.AlwaysFail4 on <source_url>#L<line>
```

Sources: [src/Simulation/Simulators.Tests/StackTraceTests.cs:311-318]()

## Debugging Support Infrastructure

The runtime includes extensive debugging support through proxy classes and metadata integration.

### DebuggerProxy Pattern

Operations implement debugger proxy classes for enhanced debugging experience:

```mermaid
graph TB
    subgraph "Debugger Proxy Classes"
        OPPROXY["Operation<I,O>.DebuggerProxy"]
        CTRLPROXY["ControlledOperation<I,O>.DebuggerProxy"]
        ADJPROXY["AdjointedOperation<I,O>.DebuggerProxy"]
        PARTPROXY["OperationPartial<P,I,O>.DebuggerProxy"]
    end
    
    subgraph "Exposed Properties"
        NAME["Name"]
        FULLNAME["FullName"]
        VARIANT["Variant"]
        SIGNATURE["Signature"]
        BASE["Base Operation"]
    end
    
    OPPROXY --> NAME
    OPPROXY --> FULLNAME
    OPPROXY --> VARIANT
    OPPROXY --> SIGNATURE
    CTRLPROXY --> BASE
    ADJPROXY --> BASE
    PARTPROXY --> BASE
```

Sources: [src/Simulation/Core/Operations/Operation.cs:211-228](), [src/Simulation/Core/Operations/Controlled.cs:138-148](), [src/Simulation/Core/Operations/Adjoint.cs:89-99]()

### Runtime Metadata Integration

The debugging system integrates with runtime metadata for comprehensive operation tracking:

```mermaid
graph LR
    subgraph "Metadata Integration Points"
        GETMETA["GetRuntimeMetadata"]
        ARGS["IApplyData args"]
        RESULT["RuntimeMetadata result"]
    end
    
    subgraph "Operation Types"
        BASIC["Basic Operations"]
        CONTROLLED["Controlled Operations"]
        ADJOINT["Adjoint Operations"]
        PARTIAL["Partial Operations"]
    end
    
    BASIC --> GETMETA
    CONTROLLED --> GETMETA
    ADJOINT --> GETMETA
    PARTIAL --> GETMETA
    GETMETA --> ARGS
    ARGS --> RESULT
```

Sources: [src/Simulation/Core/Operations/Operation.cs:81-87](), [src/Simulation/Core/Operations/Controlled.cs:117-132](), [src/Simulation/Core/Operations/OperationPartial.cs:147-148]()

---

# Page: Build System and Packaging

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

# Page: Build Scripts and Process

# Build Scripts and Process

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



This document covers the build system infrastructure, cross-platform compilation workflow, and automated build orchestration for the Microsoft Quantum Development Kit. The build system handles compilation of mixed-language components including .NET assemblies, native C++ libraries, Rust simulators, and QIR runtime components across Windows, Linux, and macOS platforms.

For information about package distribution and NuGet structure, see [NuGet Packages and Distribution](#6.2).

## Build System Architecture

The build system follows a hierarchical PowerShell-based orchestration model with platform-specific toolchain integration:

```mermaid
graph TB
    subgraph "Entry Points"
        BOOTSTRAP["bootstrap.ps1<br/>Main Entry Point"]
        CI_PIPELINE["build/ci.yml<br/>Azure DevOps Pipeline"]
    end
    
    subgraph "Environment & Prerequisites"
        SET_ENV["build/set-env.ps1<br/>Environment Variables"]
        PREREQ_BUILD["build/prerequisites.ps1<br/>Build Prerequisites"]
        PREREQ_QIR["src/Qir/Runtime/prerequisites.ps1<br/>QIR Prerequisites"]
        PREREQ_NATIVE["src/Simulation/Native/prerequisites.ps1<br/>Native Prerequisites"]
        PREREQ_RUST["src/Simulation/qdk_sim_rs/prerequisites.ps1<br/>Rust Prerequisites"]
    end
    
    subgraph "Build Orchestration"
        BUILD_MAIN["build/build.ps1<br/>Main Build Script"]
        BUILD_QIR["src/Qir/Runtime/build-qir-stdlib.ps1<br/>QIR Standard Library"]
        BUILD_NATIVE["src/Simulation/Native/build-native-simulator.ps1<br/>Native Simulator"]
        BUILD_SPARSE["src/Simulation/NativeSparseSimulator/build.ps1<br/>Sparse Simulator"]
        BUILD_RUST["src/Simulation/qdk_sim_rs/build-qdk-sim-rs.ps1<br/>Rust Simulator"]
    end
    
    subgraph "Testing & Packaging"
        TEST_MAIN["build/test.ps1<br/>Test Runner"]
        PACK_MAIN["build/pack.ps1<br/>Package Creator"]
    end
    
    subgraph "Platform Toolchains"
        CMAKE["CMake + Ninja<br/>C++ Native Builds"]
        DOTNET["dotnet CLI<br/>.NET Builds"]
        CARGO["Cargo<br/>Rust Builds"]
        NUGET["NuGet<br/>Package Management"]
    end
    
    BOOTSTRAP --> SET_ENV
    BOOTSTRAP --> PREREQ_BUILD
    BOOTSTRAP --> BUILD_MAIN
    
    CI_PIPELINE --> BOOTSTRAP
    
    SET_ENV --> BUILD_MAIN
    PREREQ_BUILD --> PREREQ_QIR
    PREREQ_BUILD --> PREREQ_NATIVE
    PREREQ_BUILD --> PREREQ_RUST
    
    BUILD_MAIN --> BUILD_QIR
    BUILD_MAIN --> BUILD_NATIVE
    BUILD_MAIN --> BUILD_SPARSE
    BUILD_MAIN --> BUILD_RUST
    
    BUILD_QIR --> CMAKE
    BUILD_NATIVE --> CMAKE
    BUILD_SPARSE --> CMAKE
    BUILD_RUST --> CARGO
    BUILD_MAIN --> DOTNET
    
    BUILD_MAIN --> TEST_MAIN
    TEST_MAIN --> PACK_MAIN
    PACK_MAIN --> NUGET
```

Sources: [bootstrap.ps1:1-54](), [build/ci.yml:1-54](), [build/set-env.ps1:1-81](), [build/build.ps1:1-105]()

## Bootstrap Process

The build process starts with `bootstrap.ps1`, which serves as the unified entry point for both local development and CI builds:

```mermaid
flowchart TD
    START["bootstrap.ps1 execution"]
    CHECK_AGENT{"Is CI build?<br/>(AGENT_OS defined)"}
    PREREQ["build/prerequisites.ps1<br/>Install toolchain"]
    
    subgraph "Local Development Build"
        QIR_CHECK{"ENABLE_QIRRUNTIME != false"}
        QIR_BUILD["src/Qir/Runtime/build-qir-stdlib.ps1<br/>Release build"]
        NATIVE_CHECK{"ENABLE_NATIVE != false"}
        NATIVE_BUILD["src/Simulation/Native/build-native-simulator.ps1<br/>Release build"]
        SPARSE_BUILD["src/Simulation/NativeSparseSimulator/build.ps1<br/>Release build"]
        RUST_CHECK{"cargo available?"}
        RUST_BUILD["src/Simulation/qdk_sim_rs/build-qdk-sim-rs.ps1<br/>Release build"]
        DOTNET_BUILD["dotnet build Simulation.sln"]
    end
    
    START --> PREREQ
    PREREQ --> CHECK_AGENT
    CHECK_AGENT -->|No| QIR_CHECK
    CHECK_AGENT -->|Yes| END["Exit - CI handles build"]
    
    QIR_CHECK -->|Yes| QIR_BUILD
    QIR_CHECK -->|No| NATIVE_CHECK
    QIR_BUILD --> NATIVE_CHECK
    
    NATIVE_CHECK -->|Yes| NATIVE_BUILD
    NATIVE_CHECK -->|No| DOTNET_BUILD
    NATIVE_BUILD --> SPARSE_BUILD
    SPARSE_BUILD --> RUST_CHECK
    
    RUST_CHECK -->|Yes| RUST_BUILD
    RUST_CHECK -->|No| DOTNET_BUILD
    RUST_BUILD --> DOTNET_BUILD
    DOTNET_BUILD --> END
```

Sources: [bootstrap.ps1:8-54]()

The bootstrap process distinguishes between CI and local builds through the `AGENT_OS` environment variable [bootstrap.ps1:17-18](). For local builds, it forces Release configuration for native components [bootstrap.ps1:21-48]() to ensure optimized binaries during development.

## Environment Configuration

The `build/set-env.ps1` script establishes the build environment by setting standardized variables and output directories:

| Variable | Default | Purpose |
|----------|---------|---------|
| `BUILD_BUILDNUMBER` | "0.0.1.0" | Version number for assemblies |
| `BUILD_CONFIGURATION` | "Debug" | Build configuration (Debug/Release) |
| `BUILD_VERBOSITY` | "m" | MSBuild verbosity level |
| `ASSEMBLY_VERSION` | `$BUILD_BUILDNUMBER` | .NET assembly version |
| `NUGET_VERSION` | "0.0.1-alpha" | NuGet package version |
| `DROPS_DIR` | "../drops" | Root output directory |
| `NUGET_OUTDIR` | "../drops/nugets" | NuGet package output |
| `WHEEL_OUTDIR` | "../drops/wheels" | Python wheel output |

Sources: [build/set-env.ps1:10-42]()

Platform detection is handled through PowerShell automatic variables, setting `BUILD_PLATFORM` to "win-x64", "linux-x64", or "osx-x64" [build/set-env.ps1:44-49]().

## Prerequisites Management

Prerequisites are managed through a hierarchy of PowerShell scripts that install platform-specific toolchains:

```mermaid
graph TB
    subgraph "Prerequisites Hierarchy"
        MAIN_PREREQ["build/prerequisites.ps1<br/>Main Prerequisites"]
        QIR_PREREQ["src/Qir/Runtime/prerequisites.ps1<br/>QIR Toolchain"]
        NATIVE_PREREQ["src/Simulation/Native/prerequisites.ps1<br/>Native Toolchain"] 
        RUST_PREREQ["src/Simulation/qdk_sim_rs/prerequisites.ps1<br/>Rust Toolchain"]
    end
    
    subgraph "Windows Tools"
        CHOCO["Chocolatey Package Manager"]
        LLVM_WIN["LLVM 16.0.6"]
        NINJA_WIN["Ninja Build"]
        CMAKE_WIN["CMake"]
        RUSTUP_WIN["rustup-init.exe"]
    end
    
    subgraph "macOS Tools" 
        BREW["Homebrew Package Manager"]
        LLVM_MAC["llvm@16"]
        NINJA_MAC["ninja"]
        RUSTUP_MAC["sh.rustup.rs"]
    end
    
    subgraph "Linux Tools"
        APT["APT Package Manager"]
        LLVM_LINUX["clang-16, clang-tidy-16, clang-format-16"]
        NINJA_LINUX["ninja-build"]
        OPENMP["libomp-16-dev"]
        RUSTUP_LINUX["sh.rustup.rs"]
    end
    
    MAIN_PREREQ --> QIR_PREREQ
    QIR_PREREQ --> CHOCO
    QIR_PREREQ --> BREW  
    QIR_PREREQ --> APT
    
    CHOCO --> LLVM_WIN
    CHOCO --> NINJA_WIN
    CHOCO --> CMAKE_WIN
    
    BREW --> LLVM_MAC
    BREW --> NINJA_MAC
    
    APT --> LLVM_LINUX
    APT --> NINJA_LINUX
    APT --> OPENMP
    
    RUST_PREREQ --> RUSTUP_WIN
    RUST_PREREQ --> RUSTUP_MAC
    RUST_PREREQ --> RUSTUP_LINUX
```

Sources: [src/Qir/Runtime/prerequisites.ps1:1-87](), [src/Simulation/Native/prerequisites.ps1:1-55](), [src/Simulation/qdk_sim_rs/prerequisites.ps1:1-25]()

The QIR prerequisites script installs specific Rust toolchain versions including nightly support [src/Qir/Runtime/prerequisites.ps1:79-84]():

- `nightly` toolchain
- `nightly-2022-08-01` pinned version  
- `rustfmt`, `clippy`, `llvm-tools-preview` components

## Build Orchestration 

The main build orchestration in `build/build.ps1` coordinates compilation across multiple technology stacks:

```mermaid
flowchart TD
    START["build/build.ps1"]
    
    subgraph "Conditional Builds"
        QIR_CHECK{"ENABLE_QIRRUNTIME != false"}
        QIR_BUILD["src/Qir/Runtime/build-qir-stdlib.ps1<br/>QIR Standard Library"]
        
        NATIVE_CHECK{"ENABLE_NATIVE != false"}
        NATIVE_BUILD["src/Simulation/Native/build-native-simulator.ps1"]
        SPARSE_BUILD["src/Simulation/NativeSparseSimulator/build.ps1"]
        
        RUST_CHECK{"ENABLE_EXPERIMENTALSIM != false<br/>AND cargo available"}
        RUST_BUILD["src/Simulation/qdk_sim_rs/build-qdk-sim-rs.ps1"]
    end
    
    subgraph "Core Build"
        DOTNET_BUILD["dotnet build ../Simulation.sln<br/>BUILD_CONFIGURATION<br/>BUILD_VERBOSITY<br/>ASSEMBLY_CONSTANTS"]
    end
    
    subgraph "QIR Testing Build"
        QIR_TESTS["src/Qir/Tests/build-qir-tests.ps1<br/>-SkipQSharpBuild"]
        QIR_SAMPLES["src/Qir/Samples/build-qir-samples.ps1<br/>-SkipQSharpBuild"]
    end
    
    START --> QIR_CHECK
    QIR_CHECK -->|Yes| QIR_BUILD
    QIR_CHECK -->|No| NATIVE_CHECK
    QIR_BUILD --> NATIVE_CHECK
    
    NATIVE_CHECK -->|Yes| NATIVE_BUILD
    NATIVE_CHECK -->|No| RUST_CHECK
    NATIVE_BUILD --> SPARSE_BUILD
    SPARSE_BUILD --> RUST_CHECK
    
    RUST_CHECK -->|Yes| RUST_BUILD
    RUST_CHECK -->|No| DOTNET_BUILD
    RUST_BUILD --> DOTNET_BUILD
    
    DOTNET_BUILD --> QIR_TESTS
    QIR_TESTS --> QIR_SAMPLES
```

Sources: [build/build.ps1:11-101]()

The `Build-One` function [build/build.ps1:60-83]() standardizes .NET project compilation with consistent parameters:
- Configuration from `BUILD_CONFIGURATION`
- Verbosity from `BUILD_VERBOSITY` 
- Assembly constants from `ASSEMBLY_CONSTANTS`
- Version properties for assembly and documentation output

## Cross-Platform CMake Integration

Native C++ components use a unified CMake build system with platform-specific compiler selection:

```mermaid
graph TB
    subgraph "CMake Build Process"
        CMAKE_CONFIG["CMake Configuration"]
        CMAKE_BUILD["cmake --build . --target install"]
    end
    
    subgraph "Platform Detection"
        WINDOWS{"IsWindows OR<br/>AGENT_OS.StartsWith('Win')"}
        LINUX{"IsLinux OR<br/>AGENT_OS.StartsWith('Lin')"}
        MACOS{"IsMacOS OR<br/>AGENT_OS.StartsWith('Darwin')"}
    end
    
    subgraph "Compiler Selection"
        WIN_CLANG["-DCMAKE_C_COMPILER=clang.exe<br/>-DCMAKE_CXX_COMPILER=clang++.exe"]
        LINUX_CLANG["-DCMAKE_C_COMPILER=clang-16<br/>-DCMAKE_CXX_COMPILER=clang++-16<br/>-DCMAKE_CXX_CLANG_TIDY=clang-tidy-16"]
        MAC_DEFAULT["Default AppleClang"]
    end
    
    subgraph "Build Configuration"
        DEBUG_CONFIG["Debug → Debug"]
        RELEASE_CONFIG["Release → RelWithDebInfo"] 
        SHARED_LIBS["-DBUILD_SHARED_LIBS:BOOL=1"]
        NINJA_GEN["-G Ninja"]
    end
    
    CMAKE_CONFIG --> WINDOWS
    CMAKE_CONFIG --> LINUX
    CMAKE_CONFIG --> MACOS
    
    WINDOWS --> WIN_CLANG
    LINUX --> LINUX_CLANG
    MACOS --> MAC_DEFAULT
    
    WIN_CLANG --> NINJA_GEN
    LINUX_CLANG --> NINJA_GEN
    MAC_DEFAULT --> NINJA_GEN
    
    NINJA_GEN --> SHARED_LIBS
    SHARED_LIBS --> DEBUG_CONFIG
    SHARED_LIBS --> RELEASE_CONFIG
    
    DEBUG_CONFIG --> CMAKE_BUILD
    RELEASE_CONFIG --> CMAKE_BUILD
```

Sources: [src/Qir/qir-utils.ps1:42-102](), [src/Simulation/Native/build-native-simulator.ps1:54-89]()

The `Build-CMakeProject` function in [src/Qir/qir-utils.ps1:24-103]() provides standardized CMake builds with:
- Platform-specific compiler detection
- Build type mapping (Release → RelWithDebInfo for debug symbols)
- Ninja generator for consistent cross-platform builds
- Clang-tidy integration on Linux

## Testing Infrastructure

The test orchestration in `build/test.ps1` coordinates testing across all component types:

| Test Category | Script | Condition |
|---------------|--------|-----------|
| Native Simulators | `src/Simulation/NativeSparseSimulator/test.ps1` | `ENABLE_NATIVE != "false"` |
| Native Simulator | `src/Simulation/Native/test-native-simulator.ps1` | `ENABLE_NATIVE != "false"` |
| .NET Solution | `dotnet test ../Simulation.sln` | Always |
| QIR Standard Library | `src/Qir/Runtime/test-qir-stdlib.ps1` | `ENABLE_QIRRUNTIME != "false"` |
| QIR Tests | `src/Qir/Tests/test-qir-tests.ps1` | `ENABLE_QIRRUNTIME != "false"` |
| QIR Samples | `src/Qir/Samples/test-qir-samples.ps1` | `ENABLE_QIRRUNTIME != "false"` |
| Rust Simulators | `src/Simulation/qdk_sim_rs/test-qdk-sim-rs.ps1` | `ENABLE_EXPERIMENTALSIM != "false"` AND cargo available |

Sources: [build/test.ps1:12-98]()

The `Test-One` function [build/test.ps1:23-43]() standardizes .NET test execution with TRX logger output and consistent parameter passing.

## CI/CD Integration

The Azure DevOps pipeline in `build/ci.yml` defines a multi-platform build matrix:

```mermaid
graph LR
    subgraph "Build Matrix"
        LINUX["ubuntu-20.04<br/>glibc compatibility"]
        MAC["macOS-latest<br/>AppleClang"]
        WINDOWS["windows-latest<br/>Clang"]
    end
    
    subgraph "Triggers"
        PR_TRIGGER["Pull Requests<br/>main, feature/*, release/*"]
        SCHEDULE["Saturday 9 AM UTC<br/>Component Governance"]
    end
    
    subgraph "Build Steps"
        TEMPLATE["build/steps.yml<br/>Build Template"]
        GOVERNANCE["Component Detection<br/>Dependency Scanning"]
    end
    
    PR_TRIGGER --> LINUX
    PR_TRIGGER --> MAC
    PR_TRIGGER --> WINDOWS
    SCHEDULE --> LINUX
    SCHEDULE --> MAC
    SCHEDULE --> WINDOWS
    
    LINUX --> TEMPLATE
    MAC --> TEMPLATE
    WINDOWS --> TEMPLATE
    
    TEMPLATE --> GOVERNANCE
```

Sources: [build/ci.yml:1-54]()

The pipeline uses Ubuntu 20.04 specifically to avoid glibc 2.35 dependencies [build/ci.yml:28-37](), ensuring compatibility with older Linux distributions.

## Package Creation Process

The `build/pack.ps1` script creates multiple package formats through coordinated functions:

```mermaid
flowchart TD
    START["build/pack.ps1"]
    COPY_NATIVE["Copy native binaries<br/>from DROP_NATIVE"]
    
    subgraph "Package Functions"
        PACK_DOTNET["Pack-Dotnet<br/>dotnet pack with version"]
        PACK_ONE["Pack-One<br/>nuget pack with options"]
        PACK_WHEEL["Pack-Wheel<br/>pip wheel for Python"]
    end
    
    subgraph "Output Packages"
        NUGET_CORE["Core .NET packages<br/>NUGET_OUTDIR"]
        NUGET_SIM["Simulator packages<br/>Microsoft.Quantum.Simulators.nuspec"]
        NUGET_TOOLS["Internal tools<br/>INTERNAL_TOOLS_OUTDIR"]
        PYTHON_WHEEL["Python wheels<br/>WHEEL_OUTDIR"]
    end
    
    START --> COPY_NATIVE
    COPY_NATIVE --> PACK_DOTNET
    COPY_NATIVE --> PACK_ONE
    COPY_NATIVE --> PACK_WHEEL
    
    PACK_DOTNET --> NUGET_CORE
    PACK_ONE --> NUGET_SIM
    PACK_DOTNET --> NUGET_TOOLS
    PACK_WHEEL --> PYTHON_WHEEL
```

Sources: [build/pack.ps1:11-198]()

The packaging process first copies cross-platform native binaries from build drops [build/pack.ps1:12-55](), then creates packages with version-specific handling including prerelease alpha versions [build/pack.ps1:67-71]().

---

# Page: NuGet Packages and Distribution

# NuGet Packages and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [build/assets/qdk-nuget-icon.png](build/assets/qdk-nuget-icon.png)
- [src/Simulation/Common/AssemblyCommon.props](src/Simulation/Common/AssemblyCommon.props)
- [src/Simulation/Core/Microsoft.Quantum.Runtime.Core.csproj](src/Simulation/Core/Microsoft.Quantum.Runtime.Core.csproj)
- [src/Simulation/EntryPointDriver/Microsoft.Quantum.EntryPointDriver.csproj](src/Simulation/EntryPointDriver/Microsoft.Quantum.EntryPointDriver.csproj)
- [src/Simulation/Simulators/Microsoft.Quantum.Simulators.nuspec.template](src/Simulation/Simulators/Microsoft.Quantum.Simulators.nuspec.template)

</details>



This document covers the NuGet package structure, dependencies, and distribution mechanism for the Microsoft Quantum Development Kit runtime components. It details how the various quantum simulation and runtime libraries are packaged and distributed to developers.

For information about the build process that creates these packages, see [Build Scripts and Process](#6.1). For details about the testing infrastructure that validates these packages, see [Testing Infrastructure](#5).

## Package Overview

The Q# runtime is distributed through several NuGet packages that provide different levels of functionality:

| Package | Purpose | Target Framework |
|---------|---------|------------------|
| `Microsoft.Quantum.Simulators` | Core quantum simulators and native performance libraries | .NET 6.0 |
| `Microsoft.Quantum.Runtime.Core` | Base runtime infrastructure and abstractions | .NET 6.0 |
| `Microsoft.Quantum.EntryPointDriver` | Command-line interface for standalone Q# applications | .NET 6.0 |

All packages target the x64 platform exclusively to ensure compatibility with the native quantum simulation libraries.

**Sources:** [src/Simulation/Simulators/Microsoft.Quantum.Simulators.nuspec.template:1-35](), [src/Simulation/Core/Microsoft.Quantum.Runtime.Core.csproj:5-9](), [src/Simulation/EntryPointDriver/Microsoft.Quantum.EntryPointDriver.csproj:5-10]()

## Package Architecture and Dependencies

```mermaid
graph TB
    subgraph "NuGet Packages"
        EPD["Microsoft.Quantum.EntryPointDriver<br/>CLI Interface"]
        SIM["Microsoft.Quantum.Simulators<br/>Core Simulators Package"]
        CORE["Microsoft.Quantum.Runtime.Core<br/>Base Runtime"]
    end
    
    subgraph "External Dependencies"
        CMDLINE["System.CommandLine<br/>v2.0.0-beta1"]
        JSON["Newtonsoft.Json<br/>v13.0.1"]
        IMMUTABLE["System.Collections.Immutable<br/>v1.6.0"]
    end
    
    subgraph "Azure Integration"
        AZURE["Microsoft.Azure.Quantum.Client<br/>Cloud Services"]
    end
    
    subgraph "Internal Components"
        COMMON["Microsoft.Quantum.Simulation.Common<br/>Shared Abstractions"]
        TRACE["Microsoft.Quantum.Simulation.QCTraceSimulatorRuntime<br/>Resource Analysis"]
        NATIVE_LINUX["Linux Native Libraries<br/>runtimes/linux-x64/native"]
        NATIVE_OSX["OSX Native Libraries<br/>runtimes/osx-x64/native"]
        NATIVE_WIN["Windows Native Libraries<br/>runtimes/win-x64/native"]
    end
    
    EPD --> SIM
    EPD --> AZURE
    EPD --> CMDLINE
    
    CORE --> JSON
    CORE --> IMMUTABLE
    
    SIM --> CORE
    SIM --> COMMON
    SIM --> TRACE
    SIM --> NATIVE_LINUX
    SIM --> NATIVE_OSX
    SIM --> NATIVE_WIN
```

**Sources:** [src/Simulation/EntryPointDriver/Microsoft.Quantum.EntryPointDriver.csproj:18-25](), [src/Simulation/Core/Microsoft.Quantum.Runtime.Core.csproj:20-23](), [src/Simulation/Simulators/Microsoft.Quantum.Simulators.nuspec.template:19-34]()

## Microsoft.Quantum.Simulators Package Structure

The main simulators package contains both managed and native components organized in a specific structure:

```mermaid
graph TD
    subgraph "Microsoft.Quantum.Simulators Package"
        LIB["lib/<br/>Managed Assemblies"]
        RUNTIMES["runtimes/<br/>Platform-Specific Natives"]
        IMAGES["images/<br/>Package Assets"]
    end
    
    subgraph "Managed Components"
        SIM_DLL["Microsoft.Quantum.Simulators.dll<br/>Main Simulator Implementations"]
        COMMON_DLL["Microsoft.Quantum.Simulation.Common.dll<br/>Shared Infrastructure"]
        TRACE_DLL["Microsoft.Quantum.Simulation.QCTraceSimulatorRuntime.dll<br/>Resource Analysis"]
    end
    
    subgraph "Native Runtimes"
        LINUX_NATIVE["linux-x64/native/<br/>Linux Performance Libraries"]
        OSX_NATIVE["osx-x64/native/<br/>macOS Performance Libraries"]
        WIN_NATIVE["win-x64/native/<br/>Windows Performance Libraries"]
    end
    
    subgraph "Package Assets"
        ICON["qdk-nuget-icon.png<br/>Package Icon"]
    end
    
    LIB --> SIM_DLL
    LIB --> COMMON_DLL
    LIB --> TRACE_DLL
    
    RUNTIMES --> LINUX_NATIVE
    RUNTIMES --> OSX_NATIVE
    RUNTIMES --> WIN_NATIVE
    
    IMAGES --> ICON
```

**Sources:** [src/Simulation/Simulators/Microsoft.Quantum.Simulators.nuspec.template:19-34](), [build/assets/qdk-nuget-icon.png:1]()

## Package Metadata Configuration

All packages share common metadata through the `AssemblyCommon.props` file, which standardizes package information across the quantum development kit:

### Common Package Properties

| Property | Value |
|----------|-------|
| Company | Microsoft |
| Product | Microsoft Quantum Development Kit Preview |
| License | MIT |
| Project URL | https://docs.microsoft.com/azure/quantum/ |
| Repository URL | https://github.com/microsoft/qsharp-runtime |
| Release Notes | https://docs.microsoft.com/azure/quantum/qdk-relnotes/ |

### Package-Specific Configuration

```mermaid
graph LR
    subgraph "AssemblyCommon.props"
        COMPANY["Company: Microsoft"]
        LICENSE["PackageLicenseExpression: MIT"]
        ICON["PackageIcon: qdk-nuget-icon.png"]
        REPO["PublishRepositoryUrl: true"]
    end
    
    subgraph "Individual Package Properties"
        CORE_DESC["Runtime.Core<br/>Description: Core support for Q# runtime<br/>Tags: Quantum Q# QSharp"]
        EPD_DESC["EntryPointDriver<br/>Description: CLI for standalone Q# console apps<br/>Tags: Quantum Q# QSharp"]
        SIM_DESC["Simulators<br/>Description: Classical simulators of quantum computers<br/>Tags: Quantum Q# QSharp"]
    end
    
    COMPANY --> CORE_DESC
    COMPANY --> EPD_DESC
    COMPANY --> SIM_DESC
    
    LICENSE --> CORE_DESC
    LICENSE --> EPD_DESC
    LICENSE --> SIM_DESC
    
    ICON --> CORE_DESC
    ICON --> EPD_DESC
    ICON --> SIM_DESC
```

**Sources:** [src/Simulation/Common/AssemblyCommon.props:3-14](), [src/Simulation/Core/Microsoft.Quantum.Runtime.Core.csproj:11-16](), [src/Simulation/EntryPointDriver/Microsoft.Quantum.EntryPointDriver.csproj:12-16]()

## Build Integration and Packaging Process

The packaging process integrates with the MSBuild system through standardized project configurations:

### Project Configuration Standards

- **Target Framework**: All packages target `net6.0` for consistency
- **Platform Target**: Exclusively `x64` due to native library requirements  
- **Debug Symbols**: Controlled via `DebugSymbols.props` import
- **Assembly Signing**: Handled through `DelaySign.cs` linked files

### Native Library Packaging

The `Microsoft.Quantum.Simulators.nuspec.template` defines how platform-specific native libraries are packaged:

```xml
<file src="..\Native\linux\*" target="runtimes\linux-x64\native" />
<file src="..\Native\osx\*" target="runtimes\osx-x64\native" />
<file src="..\Native\win10\*" target="runtimes\win-x64\native" />
```

This structure follows the .NET runtime identifier (RID) conventions for platform-specific assets.

**Sources:** [src/Simulation/Simulators/Microsoft.Quantum.Simulators.nuspec.template:20-22](), [src/Simulation/Core/Microsoft.Quantum.Runtime.Core.csproj:1-3](), [src/Simulation/Common/AssemblyCommon.props:24-28]()

## Package Distribution and Versioning

### Version Management

Package versions are managed through template substitution in the `.nuspec.template` files, where `$version$` and `$title$` tokens are replaced during the build process. This ensures consistent versioning across all related packages.

### Distribution Channels

The packages are distributed through:
- **NuGet.org**: Primary distribution channel for public releases
- **Internal Feeds**: Development and preview builds for internal testing

### Package Dependencies Resolution

The dependency chain ensures proper loading order and compatibility:

1. `Microsoft.Quantum.EntryPointDriver` depends on `Microsoft.Quantum.Simulators`
2. `Microsoft.Quantum.Simulators` depends on `Microsoft.Quantum.Runtime.Core`
3. External dependencies are pinned to specific versions for stability

**Sources:** [src/Simulation/Simulators/Microsoft.Quantum.Simulators.nuspec.template:4-6](), [src/Simulation/EntryPointDriver/Microsoft.Quantum.EntryPointDriver.csproj:23-25]()