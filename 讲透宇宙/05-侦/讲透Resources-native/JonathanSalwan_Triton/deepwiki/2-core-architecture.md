<!-- source: DeepWiki mcp.deepwiki.com · repo JonathanSalwan/Triton · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/arch/architecture.cpp](src/libtriton/arch/architecture.cpp)
- [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp](src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp)
- [src/libtriton/arch/arm/arm32/arm32Cpu.cpp](src/libtriton/arch/arm/arm32/arm32Cpu.cpp)
- [src/libtriton/arch/x86/x8664Cpu.cpp](src/libtriton/arch/x86/x8664Cpu.cpp)
- [src/libtriton/arch/x86/x86Cpu.cpp](src/libtriton/arch/x86/x86Cpu.cpp)
- [src/libtriton/arch/x86/x86Specifications.cpp](src/libtriton/arch/x86/x86Specifications.cpp)
- [src/libtriton/bindings/python/namespaces/initArchNamespace.cpp](src/libtriton/bindings/python/namespaces/initArchNamespace.cpp)
- [src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp](src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp)
- [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp](src/libtriton/bindings/python/namespaces/initRegNamespace.cpp)
- [src/libtriton/context/context.cpp](src/libtriton/context/context.cpp)
- [src/libtriton/includes/triton/aarch64Cpu.hpp](src/libtriton/includes/triton/aarch64Cpu.hpp)
- [src/libtriton/includes/triton/archEnums.hpp](src/libtriton/includes/triton/archEnums.hpp)
- [src/libtriton/includes/triton/architecture.hpp](src/libtriton/includes/triton/architecture.hpp)
- [src/libtriton/includes/triton/arm32Cpu.hpp](src/libtriton/includes/triton/arm32Cpu.hpp)
- [src/libtriton/includes/triton/context.hpp](src/libtriton/includes/triton/context.hpp)
- [src/libtriton/includes/triton/cpuInterface.hpp](src/libtriton/includes/triton/cpuInterface.hpp)
- [src/libtriton/includes/triton/externalLibs.hpp](src/libtriton/includes/triton/externalLibs.hpp)
- [src/libtriton/includes/triton/shortcutRegister.hpp](src/libtriton/includes/triton/shortcutRegister.hpp)
- [src/libtriton/includes/triton/x8664Cpu.hpp](src/libtriton/includes/triton/x8664Cpu.hpp)
- [src/libtriton/includes/triton/x86Cpu.hpp](src/libtriton/includes/triton/x86Cpu.hpp)
- [src/libtriton/includes/triton/x86Specifications.hpp](src/libtriton/includes/triton/x86Specifications.hpp)

</details>



The Core Architecture of Triton defines the fundamental components and their interactions that enable dynamic binary analysis capabilities. This page describes the main architectural components, their responsibilities, and how they work together to support symbolic execution, taint analysis, and constraint solving across multiple CPU architectures.

For information about specific architecture implementations, see [Architecture Support](#2.2).

## Overview of Core Components

Triton's architecture follows a modular design that separates concerns into distinct components while maintaining a cohesive interface through the `TritonContext` class.

```mermaid
graph TD
    subgraph "Main User Interface"
        TritonContext["TritonContext"]
    end

    subgraph "Core Analysis Engines"
        SymbolicEngine["SymbolicEngine"]
        TaintEngine["TaintEngine"]
        SolverEngine["SolverEngine"]
    end

    subgraph "Architecture Support"
        Architecture["Architecture"]
        CpuInterface["CpuInterface"]
        x86["x86 Implementation"]
        x8664["x86-64 Implementation"]
        arm32["ARM32 Implementation"]
        aarch64["AArch64 Implementation"]
        riscv["RISC-V Implementation"]
    end

    subgraph "Expression Representation"
        AstContext["AstContext"]
        AstNodes["AST Nodes"]
    end
    
    TritonContext --> Architecture
    TritonContext --> SymbolicEngine
    TritonContext --> TaintEngine
    TritonContext --> SolverEngine
    TritonContext --> AstContext
    
    Architecture --> CpuInterface
    CpuInterface --> x86
    CpuInterface --> x8664
    CpuInterface --> arm32
    CpuInterface --> aarch64
    CpuInterface --> riscv
    
    SymbolicEngine --> AstContext
    SolverEngine --> AstContext
    TaintEngine --> SymbolicEngine
```

Sources:
- [src/libtriton/engines/symbolic/symbolicEngine.cpp:23-44]()(constructor showing dependencies)
- [src/libtriton/arch/architecture.cpp:53-71]()(architecture initialization)
- [src/libtriton/context/context.cpp]()(context implementation)

## TritonContext: The Central Interface

`TritonContext` serves as the main entry point for using Triton. It coordinates all the components and provides a unified API for binary analysis. This class acts as a facade that manages interactions between different subsystems.

```mermaid
classDiagram
    class TritonContext {
        +setArchitecture(architecture_e)
        +processing(Instruction)
        +buildSemantics(Instruction)
        +getSymbolicRegister(Register)
        +getSymbolicMemory(address)
        +getModel(AstNode)
        +taintRegister(Register)
        +taintMemory(MemoryAccess)
        +symbolizeRegister(Register)
        +symbolizeMemory(MemoryAccess)
        +simplify(AstNode)
    }
    
    class SymbolicEngine {
        +newSymbolicExpression()
        +newSymbolicVariable()
        +getSymbolicExpression()
        +getSymbolicRegister()
        +getOperandAst()
    }
    
    class TaintEngine {
        +taintRegister()
        +taintMemory()
        +isTainted()
    }
    
    class SolverEngine {
        +getModel()
        +getModels()
        +isSat()
    }
    
    class Architecture {
        +setArchitecture()
        +disassembly()
        +getRegister()
        +getParentRegister()
        +getConcreteRegisterValue()
    }
    
    TritonContext --> SymbolicEngine : manages
    TritonContext --> TaintEngine : manages
    TritonContext --> SolverEngine : manages
    TritonContext --> Architecture : manages
```

The `TritonContext` class delegates operations to the appropriate components:
- Architecture-specific operations to the `Architecture` class
- Symbolic execution to the `SymbolicEngine`
- Taint analysis to the `TaintEngine`
- Constraint solving to the `SolverEngine`

Python users interact primarily with the `TritonContext` class through the Python bindings, which expose most of Triton's functionality.

Sources:
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp:18-456]()(Python API documentation)
- [src/libtriton/bindings/python/modules/tritonCallbacks.cpp:214-227]()(TritonContext constructor in Python)

## Architecture Abstraction Layer

The `Architecture` class provides an abstraction layer to support multiple CPU architectures in Triton. It manages the concrete state of registers and memory, and delegates architecture-specific operations to the appropriate CPU implementation.

```mermaid
classDiagram
    class Architecture {
        -architecture_e arch
        -CpuInterface* cpu
        +setArchitecture(architecture_e)
        +disassembly(Instruction)
        +getRegister(register_e)
        +getParentRegister(Register)
        +getConcreteRegisterValue(Register)
        +setConcreteRegisterValue(Register, value)
        +getConcreteMemoryValue(address)
        +setConcreteMemoryValue(address, value)
    }
    
    class CpuInterface {
        <<interface>>
        +disassembly(Instruction)
        +isFlag(register_e)
        +isRegister(register_e)
        +getRegister(register_e)
        +getConcreteRegisterValue(Register)
        +getConcreteMemoryValue(address)
    }
    
    class x86Cpu {
        +disassembly(Instruction)
        +getRegister(register_e)
        +isFlag(register_e)
    }
    
    class x8664Cpu {
        +disassembly(Instruction)
        +getRegister(register_e)
        +isFlag(register_e)
    }
    
    class arm32Cpu {
        +disassembly(Instruction)
        +getRegister(register_e)
        +isFlag(register_e)
        +isThumb()
        +setThumb(bool)
    }
    
    class aarch64Cpu {
        +disassembly(Instruction)
        +getRegister(register_e)
        +isFlag(register_e)
    }
    
    Architecture o-- CpuInterface : contains
    CpuInterface <|-- x86Cpu : implements
    CpuInterface <|-- x8664Cpu : implements
    CpuInterface <|-- arm32Cpu : implements
    CpuInterface <|-- aarch64Cpu : implements
```

The architecture abstraction layer follows a strategy pattern, allowing Triton to support different CPU architectures through a common interface.

Key components:
- `architecture_e`: An enumeration of supported architectures (ARCH_X86, ARCH_X86_64, ARCH_ARM32, ARCH_AARCH64, ARCH_RV32, ARCH_RV64)
- `CpuInterface`: Abstract interface that all CPU implementations must follow
- CPU implementations (x86Cpu, x8664Cpu, arm32Cpu, aarch64Cpu, riscv32Cpu, riscv64Cpu): Concrete implementations for different architectures

When a user sets the architecture via `tritonContext.setArchitecture()`, the appropriate CPU implementation is instantiated and used for all subsequent operations.

Sources:
- [src/libtriton/arch/architecture.cpp:53-71]()(architecture initialization)
- [src/libtriton/includes/triton/archEnums.hpp:32-40]()(architecture enumeration)
- [src/libtriton/includes/triton/cpuInterface.hpp:40-185]()(CPU interface definition)

## Symbolic Execution Engine

The Symbolic Engine is the core component that handles symbolic execution in Triton. It creates and manages symbolic expressions and variables, and provides methods to compute the symbolic values of registers and memory.

```mermaid
graph TD
    subgraph "SymbolicEngine"
        SymbolicExpressions["Symbolic Expressions"]
        SymbolicVariables["Symbolic Variables"]
        MemorySymbolic["Memory Symbolic State"]
        RegisterSymbolic["Register Symbolic State"]
    end
    
    subgraph "Expression Creation"
        NewExpr["newSymbolicExpression()"]
        NewVar["newSymbolicVariable()"]
    end
    
    subgraph "AST Operations"
        GetAst["getOperandAst()"]
        GetRegAst["getRegisterAst()"]
        GetMemAst["getMemoryAst()"]
    end
    
    subgraph "Symbolization"
        SymbolizeReg["symbolizeRegister()"]
        SymbolizeMem["symbolizeMemory()"]
    end
    
    NewExpr --> SymbolicExpressions
    NewVar --> SymbolicVariables
    GetAst --> SymbolicExpressions
    GetRegAst --> RegisterSymbolic
    GetMemAst --> MemorySymbolic
    SymbolizeReg --> RegisterSymbolic
    SymbolizeMem --> MemorySymbolic
```

The Symbolic Engine tracks the symbolic state of the program being analyzed, allowing Triton to reason about the values that registers and memory locations can take.

Key components:
- `SymbolicExpression`: Represents a symbolic formula that defines the value of a register, memory location, or temporary computation
- `SymbolicVariable`: Represents an input to the program that can take any value within its domain
- Memory and register maps: Map concrete registers and memory addresses to their symbolic expressions

The Symbolic Engine provides several important methods:
- `newSymbolicExpression()`: Creates a new symbolic expression
- `newSymbolicVariable()`: Creates a new symbolic variable
- `getSymbolicExpressions()`: Returns all symbolic expressions
- `getSymbolicRegister()`: Returns the symbolic expression assigned to a register
- `getSymbolicMemory()`: Returns the symbolic expression assigned to a memory address
- `getOperandAst()`: Returns the AST corresponding to an operand

Sources:
- [src/libtriton/engines/symbolic/symbolicEngine.cpp:23-44]()(SymbolicEngine constructor)
- [src/libtriton/engines/symbolic/symbolicEngine.cpp:367-425]()(newSymbolicExpression implementation)
- [src/libtriton/engines/symbolic/symbolicEngine.cpp:663-673]()(newSymbolicVariable implementation)
- [src/libtriton/includes/triton/symbolicEngine.hpp:60-348]()(SymbolicEngine class definition)

## Abstract Syntax Tree System

The Abstract Syntax Tree (AST) system is used to represent symbolic formulas in Triton. It provides a way to express complex operations on symbolic values.

```mermaid
classDiagram
    class AstContext {
        +variable(SymbolicVariable)
        +bv(value, size)
        +equal(node1, node2)
        +extract(high, low, node)
        +concat(nodes)
        +ite(ifNode, thenNode, elseNode)
        +land(node1, node2)
        +lor(node1, node2)
        +lnot(node)
        +bvadd(node1, node2)
        +bvsub(node1, node2)
        +bvmul(node1, node2)
        +bvudiv(node1, node2)
        +bvshl(node1, node2)
        +bvlshr(node1, node2)
    }
    
    class AbstractNode {
        <<abstract>>
        +evaluate()
        +getChildren()
        +getBitvectorSize()
        +isSymbolized()
        +toString()
    }
    
    class BinaryNode {
        <<abstract>>
        -lhs: AbstractNode
        -rhs: AbstractNode
    }
    
    class UnaryNode {
        <<abstract>>
        -child: AbstractNode
    }
    
    class VariableNode {
        -symVar: SymbolicVariable
    }
    
    class BvNode {
        -value: value
        -size: size
    }
    
    AstContext --> AbstractNode : creates
    AbstractNode <|-- BinaryNode : extends
    AbstractNode <|-- UnaryNode : extends
    AbstractNode <|-- VariableNode : extends
    AbstractNode <|-- BvNode : extends
```

The AST system represents symbolic formulas as a tree of nodes, where each node represents an operation or a value. This allows Triton to manipulate and reason about symbolic expressions.

Key components:
- `AstContext`: Factory for creating AST nodes
- `AbstractNode`: Base class for all AST nodes
- Node types: Various node types for different operations (binary operations, unary operations, variables, constants, etc.)

The AST system is used by the Symbolic Engine to represent symbolic expressions and by the Solver Engine to solve constraints.

Sources:
- [src/libtriton/engines/symbolic/symbolicEngine.cpp:367-425]()(AST usage in newSymbolicExpression)
- [src/libtriton/includes/triton/symbolicEngine.hpp:60-348]()(AST usage in SymbolicEngine)

## Instruction Processing Flow

The instruction processing flow in Triton shows how an instruction is analyzed through the system, from disassembly to symbolic execution.

```mermaid
sequenceDiagram
    participant User
    participant TritonContext
    participant Architecture
    participant CpuImpl as CPU Implementation
    participant IrBuilder
    participant SymbolicEngine
    
    User->>TritonContext: processing(Instruction)
    TritonContext->>Architecture: disassembly(Instruction)
    Architecture->>CpuImpl: disassembly(Instruction)
    CpuImpl-->>Architecture: Disassembled instruction
    Architecture-->>TritonContext: Disassembled instruction
    
    TritonContext->>TritonContext: buildSemantics(Instruction)
    TritonContext->>IrBuilder: buildSemantics(Instruction)
    IrBuilder->>Semantics: buildSemantics(Instruction)
    
    Note over Semantics: Architecture-specific semantics<br>Translates instruction into symbolic effects
    
    Semantics->>SymbolicEngine: createSymbolicExpression()
    SymbolicEngine-->>Semantics: Symbolic expression
    Semantics-->>IrBuilder: Symbolic expressions
    IrBuilder-->>TritonContext: Instruction with symbolic effects
    TritonContext-->>User: Processed instruction
```

The instruction processing flow illustrates how Triton analyzes an instruction:

1. The user calls `TritonContext.processing(instruction)`
2. The instruction is disassembled using the appropriate architecture implementation
3. The semantics of the instruction are built, translating the instruction into symbolic effects
4. Symbolic expressions are created to represent the effects of the instruction
5. The instruction with its symbolic effects is returned to the user

This process allows Triton to analyze the effects of instructions on the program's state, enabling symbolic execution and other analyses.

Sources:
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp:307-308]()(processing method documentation)
- [src/libtriton/arch/architecture.cpp:236-252]()(disassembly implementation)
- [src/libtriton/arch/x86/x8664Cpu.cpp:510-639]()(x86-64 disassembly implementation)

## Architecture Support Matrix

Triton supports multiple CPU architectures through a common interface. The following table shows the currently supported architectures:

| Architecture | Description | Enum Value | Implementation Class |
|--------------|-------------|------------|----------------------|
| x86          | 32-bit x86  | ARCH_X86   | x86Cpu               |
| x86-64       | 64-bit x86  | ARCH_X86_64| x8664Cpu             |
| ARM32        | 32-bit ARM  | ARCH_ARM32 | Arm32Cpu             |
| AArch64      | 64-bit ARM  | ARCH_AARCH64 | AArch64Cpu         |
| RISC-V 32    | 32-bit RISC-V | ARCH_RV32 | riscv32Cpu          |
| RISC-V 64    | 64-bit RISC-V | ARCH_RV64 | riscv64Cpu          |

Each architecture implementation provides its own register set, instruction semantics, and other architecture-specific details, but all are accessed through the common `CpuInterface` interface.

Sources:
- [src/libtriton/includes/triton/archEnums.hpp:32-40]()(architecture enumeration)
- [src/libtriton/arch/architecture.cpp:53-71]()(architecture initialization)

## Initialization and Configuration

When setting up Triton for analysis, the typical initialization flow is as follows:

```mermaid
flowchart TD
    Start([Start Analysis]) --> CreateContext["Create TritonContext"]
    CreateContext --> SetArch["Set Architecture"]
    SetArch --> SetModes["Set Analysis Modes"]
    SetModes --> PrepareMemory["Load Binary/Set Memory"]
    PrepareMemory --> SetRegisters["Set Initial Register Values"]
    SetRegisters --> DefineSymbolicVariables["Define Symbolic Variables"]
    DefineSymbolicVariables --> RunAnalysis["Run Analysis"]
    
    subgraph "Common Modes"
        Mode1["SYMBOLIZE_INDEX_ROTATION"]
        Mode2["TAINT_THROUGH_POINTERS"]
        Mode3["CONCRETIZE_UNDEFINED_REGISTERS"]
        Mode4["ONLY_ON_SYMBOLIZED"]
        Mode5["AST_OPTIMIZATIONS"]
    end
```

Triton's flexibility allows various configuration options through modes and callbacks, which can be set after creating a TritonContext and before running analysis:

1. **Create TritonContext**: Initialize the core analysis environment
2. **Set Architecture**: Define the CPU architecture to analyze (e.g., `ARCH_X86_64`)
3. **Set Analysis Modes**: Configure analysis behavior (e.g., enable AST optimizations)
4. **Load Binary/Set Memory**: Load the program to analyze into Triton's memory
5. **Set Initial Register Values**: Set the initial state of registers
6. **Define Symbolic Variables**: Create symbolic variables for inputs
7. **Run Analysis**: Process instructions and analyze the results

This initialization process prepares Triton for analyzing a binary with the desired configuration.

Sources:
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp:323-324]()(setArchitecture method documentation)
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp:352-353]()(setMode method documentation)

## Integration with Python

Triton provides comprehensive Python bindings, allowing users to build analysis tools in Python while leveraging the performance of the C++ core.

```mermaid
graph TD
    subgraph "Python API"
        PyTritonContext["PyTritonContext"]
        PyAstContext["PyAstContext"]
        PyInstruction["PyInstruction"]
        PyRegister["PyRegister"]
        PySymbolicExpression["PySymbolicExpression"]
    end
    
    subgraph "C++ Core"
        TritonContext["TritonContext"]
        AstContext["AstContext"]
        Instruction["Instruction"]
        Register["Register"]
        SymbolicExpression["SymbolicExpression"]
    end
    
    PyTritonContext --> TritonContext
    PyAstContext --> AstContext
    PyInstruction --> Instruction
    PyRegister --> Register
    PySymbolicExpression --> SymbolicExpression
```

The Python bindings provide a one-to-one mapping of Triton's C++ API, making it easy to use Triton's full functionality from Python. This enables users to write powerful analysis scripts without having to work directly with C++.

Example Python usage:
```python
from triton import TritonContext, ARCH, REG

# Create a Triton context and set the architecture
ctx = TritonContext()
ctx.setArchitecture(ARCH.X86_64)

# Create an instruction
instruction = ctx.Instruction(b"\x48\x89\xd8")  # mov rax, rbx

# Set initial register values
ctx.setConcreteRegisterValue(ctx.registers.rbx, 0x1122334455667788)

# Process the instruction
ctx.processing(instruction)

# Get the symbolic expression for rax
raxExpr = ctx.getSymbolicRegister(ctx.registers.rax)
print(raxExpr)
```

Sources:
- [src/libtriton/bindings/python/modules/tritonCallbacks.cpp:73-245]()(Python module initialization)
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp:18-456]()(Python TritonContext documentation)

## Summary

Triton's core architecture provides a flexible and powerful framework for dynamic binary analysis. The key components work together to enable symbolic execution, taint analysis, and constraint solving:

1. **TritonContext**: The main interface that coordinates all components
2. **Architecture**: An abstraction layer for multiple CPU architectures
3. **Symbolic Engine**: Manages symbolic expressions and variables
4. **Taint Engine**: Performs taint analysis on data flow
5. **Solver Engine**: Interfaces with SMT solvers for constraint solving
6. **AST System**: Represents symbolic formulas

This modular design allows Triton to be used for a wide range of applications, including vulnerability discovery, reverse engineering, and program verification.

Sources:
- [src/libtriton/context/context.cpp:31-37]()(Triton description)

---

