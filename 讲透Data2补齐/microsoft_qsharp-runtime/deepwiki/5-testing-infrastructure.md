<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/qsharp-runtime · page 5 Testing Infrastructure · fetched 2026-11-22 -->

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

