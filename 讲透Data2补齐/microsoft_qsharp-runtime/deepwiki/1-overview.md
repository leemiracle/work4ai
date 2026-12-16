<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/qsharp-runtime · page 1 Overview · fetched 2026-11-22 -->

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

