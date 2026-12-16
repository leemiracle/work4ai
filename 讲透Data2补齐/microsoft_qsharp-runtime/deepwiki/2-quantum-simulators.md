<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/qsharp-runtime · page 2 Quantum Simulators · fetched 2026-11-22 -->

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

