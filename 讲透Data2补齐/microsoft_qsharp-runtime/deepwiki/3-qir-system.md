<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/qsharp-runtime · page 3 QIR System · fetched 2026-11-22 -->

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

