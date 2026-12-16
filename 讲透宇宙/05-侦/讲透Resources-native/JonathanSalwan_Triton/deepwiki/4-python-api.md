<!-- source: DeepWiki mcp.deepwiki.com · repo JonathanSalwan/Triton · page 4 Python API · fetched 2026-11-16 -->

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/bindings/python/modules/tritonCallbacks.cpp](src/libtriton/bindings/python/modules/tritonCallbacks.cpp)
- [src/libtriton/bindings/python/objects/pyAstNode.cpp](src/libtriton/bindings/python/objects/pyAstNode.cpp)
- [src/libtriton/bindings/python/objects/pyBitsVector.cpp](src/libtriton/bindings/python/objects/pyBitsVector.cpp)
- [src/libtriton/bindings/python/objects/pyImmediate.cpp](src/libtriton/bindings/python/objects/pyImmediate.cpp)
- [src/libtriton/bindings/python/objects/pyInstruction.cpp](src/libtriton/bindings/python/objects/pyInstruction.cpp)
- [src/libtriton/bindings/python/objects/pyMemoryAccess.cpp](src/libtriton/bindings/python/objects/pyMemoryAccess.cpp)
- [src/libtriton/bindings/python/objects/pyPathConstraint.cpp](src/libtriton/bindings/python/objects/pyPathConstraint.cpp)
- [src/libtriton/bindings/python/objects/pyRegister.cpp](src/libtriton/bindings/python/objects/pyRegister.cpp)
- [src/libtriton/bindings/python/objects/pySolverModel.cpp](src/libtriton/bindings/python/objects/pySolverModel.cpp)
- [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp](src/libtriton/bindings/python/objects/pySymbolicExpression.cpp)
- [src/libtriton/bindings/python/objects/pySymbolicVariable.cpp](src/libtriton/bindings/python/objects/pySymbolicVariable.cpp)
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp](src/libtriton/bindings/python/objects/pyTritonContext.cpp)
- [src/libtriton/engines/symbolic/symbolicEngine.cpp](src/libtriton/engines/symbolic/symbolicEngine.cpp)
- [src/libtriton/includes/triton/pythonObjects.hpp](src/libtriton/includes/triton/pythonObjects.hpp)
- [src/libtriton/includes/triton/symbolicEngine.hpp](src/libtriton/includes/triton/symbolicEngine.hpp)

</details>



## Overview

This page provides detailed documentation on Triton's Python API, which offers a high-level interface to Triton's dynamic binary analysis framework. The Python bindings allow users to leverage Triton's powerful capabilities including symbolic execution, taint analysis, and SMT solving without dealing directly with the C++ core implementation.

The Python API serves as the primary way most users interact with Triton, enabling quick prototyping and development of binary analysis tools, vulnerability research, and reverse engineering scripts.

For information about the underlying Symbolic Execution Engine, see [Symbolic Execution Engine](#3). For information about core architecture support, see [Architecture Support](#2.2).

## Core Components

The Python API revolves around several key components that provide access to Triton's functionality.

### TritonContext

The `TritonContext` class is the main entry point to Triton's functionality. It manages the state of the analysis and provides methods to access all of Triton's features.

```mermaid
classDiagram
    class TritonContext {
        +setArchitecture(arch)
        +processing(instruction)
        +getAstContext()
        +symbolizeRegister(reg)
        +symbolizeMemory(mem)
        +getSymbolicRegister(reg)
        +getSymbolicMemory(addr)
        +getModel(constraint)
        +setConcreteRegisterValue(reg, value)
        +getConcreteRegisterValue(reg)
        +setConcreteMemoryValue(addr, value)
        +getConcreteMemoryValue(addr)
        +taintRegister(reg)
        +taintMemory(mem)
        +buildSemantics(instruction)
        +disassembly(instruction)
    }
```

Basic usage of `TritonContext`:

```python
from triton import TritonContext, ARCH

# Create a Triton context
ctx = TritonContext()

# Set the target architecture
ctx.setArchitecture(ARCH.X86_64)

# Process an instruction
inst = Instruction(b"\x48\x31\xC0")  # xor rax, rax
ctx.processing(inst)
```

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:18-457](src/libtriton/bindings/python/objects/pyTritonContext.cpp:18-457)

### Creating and Managing Objects

The Python API provides several constructors for creating Triton objects:

```mermaid
flowchart LR
    subgraph "Object Creation"
        User["Python User"] --> Create["Create Objects"]
        Create --> Inst["Instruction()"]
        Create --> MemAcc["MemoryAccess()"]
        Create --> Imm["Immediate()"]
        Create --> BB["BasicBlock()"]
    end
    
    subgraph "Context Processing"
        Inst --> TritonContext
        TritonContext --> Analysis["Analyze"]
        Analysis --> SymExpr["Symbolic Expressions"]
        Analysis --> Constraints["Constraints"]
        Analysis --> TaintInfo["Taint Information"]
    end
```

These objects can be created independently and then passed to the `TritonContext` for processing.

Sources: [src/libtriton/bindings/python/modules/tritonCallbacks.cpp:79-241](src/libtriton/bindings/python/modules/tritonCallbacks.cpp:79-241)

## Working with Architecture

The Python API supports multiple architectures, allowing for architecture-independent binary analysis.

```mermaid
flowchart TD
    TritonContext --> SetArch["setArchitecture()"]
    SetArch --> Architectures
    
    subgraph "Architectures"
        ARCH_X86["ARCH.X86"]
        ARCH_X86_64["ARCH.X86_64"]
        ARCH_ARM32["ARCH.ARM32"]
        ARCH_AARCH64["ARCH.AARCH64"]
        ARCH_RISCV["ARCH.RV32/RV64"]
    end
    
    Architectures --> Architecture["Internal Architecture Object"]
    Architecture --> Registers["Architecture-specific Registers"]
    Architecture --> Instructions["Architecture-specific Instructions"]
    Architecture --> Semantics["Instruction Semantics"]
```

Example of setting architecture and accessing architecture-specific features:

```python
# Set architecture to x86-64
ctx.setArchitecture(ARCH.X86_64)

# Access architecture-specific registers
rax = ctx.registers.rax
rbx = ctx.registers.rbx

# Set concrete values
ctx.setConcreteRegisterValue(rax, 0x1234)
```

Sources: [src/libtriton/arch/architecture.cpp:52-64](src/libtriton/arch/architecture.cpp:52-64), [src/libtriton/arch/x86/x8664Cpu.cpp:26-46](src/libtriton/arch/x86/x8664Cpu.cpp:26-46), [src/libtriton/arch/x86/x86Cpu.cpp:26-46](src/libtriton/arch/x86/x86Cpu.cpp:26-46)

## Working with Instructions and Operands

The Python API provides classes for working with machine code instructions and their operands.

### Instruction

The `Instruction` class represents a machine code instruction and provides methods to access its properties and operands.

```python
# Create an instruction
inst = Instruction()
inst.setOpcode(b"\x48\x89\xD8")  # mov rax, rbx
inst.setAddress(0x1000)

# Disassemble the instruction
ctx.disassembly(inst)

# Process the instruction
ctx.processing(inst)

# Get instruction information
print(inst)                     # 0x1000: mov rax, rbx
print(inst.getDisassembly())    # mov rax, rbx
print(inst.getOperands())       # [rax, rbx]
print(inst.getType())           # OPCODE.X86.MOV
```

Sources: [src/libtriton/bindings/python/objects/pyInstruction.cpp:19-198](src/libtriton/bindings/python/objects/pyInstruction.cpp:19-198)

### Register

The `Register` class represents a CPU register and provides methods to access its properties.

```python
# Get a register
rax = ctx.registers.rax

# Get register information
print(rax)                     # rax:64 bv[63..0]
print(rax.getName())           # rax
print(rax.getBitSize())        # 64
print(rax.getSize())           # 8 (bytes)
```

Sources: [src/libtriton/bindings/python/objects/pyRegister.cpp:31-134](src/libtriton/bindings/python/objects/pyRegister.cpp:31-134)

### MemoryAccess

The `MemoryAccess` class represents a memory access and provides methods to access its properties.

```python
# Create a memory access
mem = MemoryAccess(0x1000, 4)  # 4 bytes at address 0x1000

# Get memory information
print(mem)                     # [@0x1000]:32 bv[31..0]
print(mem.getAddress())        # 0x1000
print(mem.getSize())           # 4
print(mem.getBitSize())        # 32
```

More complex memory accesses with base, index, and scale:

```python
# Example of a memory access with base, index, and scale
# [rax + rbx*2 + 0x10]
mem = MemoryAccess()
mem.setBaseRegister(ctx.registers.rax)
mem.setIndexRegister(ctx.registers.rbx)
mem.setScale(2)
mem.setDisplacement(0x10)
```

Sources: [src/libtriton/bindings/python/objects/pyMemoryAccess.cpp:31-116](src/libtriton/bindings/python/objects/pyMemoryAccess.cpp:31-116)

### Immediate

The `Immediate` class represents an immediate value in an instruction.

```python
# Create an immediate
imm = Immediate(0x1234, 4)  # 4-byte (32-bit) immediate with value 0x1234

# Get immediate information
print(imm)                    # 0x1234:32 bv[31..0]
print(imm.getValue())         # 0x1234
print(imm.getSize())          # 4
print(imm.getBitSize())       # 32
```

Sources: [src/libtriton/bindings/python/objects/pyImmediate.cpp:32-112](src/libtriton/bindings/python/objects/pyImmediate.cpp:32-112)

## Symbolic Execution

The Python API provides classes for working with symbolic execution, allowing users to reason about program behavior symbolically.

```mermaid
flowchart TD
    TritonContext --> SymExec["Symbolic Execution"]
    
    SymExec --> Symbolize["Symbolize Variables"]
    Symbolize --> SymReg["symbolizeRegister()"]
    Symbolize --> SymMem["symbolizeMemory()"]
    
    SymExec --> GetExpr["Get Expressions"]
    GetExpr --> GetRegExpr["getSymbolicRegister()"]
    GetExpr --> GetMemExpr["getSymbolicMemory()"]
    
    SymExec --> AstManip["AST Manipulation"]
    AstManip --> AstContext["getAstContext()"]
    
    SymExec --> Solve["Constraint Solving"]
    Solve --> GetModel["getModel()"]
    Solve --> GetModels["getModels()"]
    
    AstContext --> Operations["AST Operations"]
    Operations --> BvOps["bvadd, bvsub, bvand, ..."]
    Operations --> LogicOps["equal, land, lor, ..."]
    
    GetModel --> Models["Concrete Models"]
```

### SymbolicVariable

The `SymbolicVariable` class represents a symbolic variable, which can represent an unknown value.

```python
# Symbolize a register
sym_rax = ctx.symbolizeRegister(ctx.registers.rax)

# Get symbolic variable information
print(sym_rax)                    # SymVar_0:64
print(sym_rax.getName())          # SymVar_0
print(sym_rax.getId())            # 0
print(sym_rax.getBitSize())       # 64
print(sym_rax.getType())          # SYMBOLIC.REGISTER_VARIABLE
```

Sources: [src/libtriton/bindings/python/objects/pySymbolicVariable.cpp:27-79](src/libtriton/bindings/python/objects/pySymbolicVariable.cpp:27-79)

### SymbolicExpression

The `SymbolicExpression` class represents a symbolic expression, which can describe how values are computed.

```python
# Process an instruction
inst = Instruction(b"\x48\x01\xD8")  # add rax, rbx
ctx.processing(inst)

# Get the symbolic expressions generated
exprs = inst.getSymbolicExpressions()

# Get symbolic expression information
for expr in exprs:
    print(expr)                     # (define-fun ref!0 () (_ BitVec 64) (bvadd rax rbx))
    print(expr.getId())             # 0
    print(expr.getAst())            # (bvadd rax rbx)
    print(expr.getType())           # SYMBOLIC.REGISTER_EXPRESSION
    if expr.isRegister():
        print(expr.getOrigin())     # rax:64 bv[63..0]
```

Sources: [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp:19-132](src/libtriton/bindings/python/objects/pySymbolicExpression.cpp:19-132)

### AST System

The AST (Abstract Syntax Tree) system is used to represent symbolic expressions and manipulate them.

```python
# Get the AST context
ast_ctx = ctx.getAstContext()

# Create AST nodes
bv1 = ast_ctx.bv(10, 64)           # 10 as a 64-bit bitvector
bv2 = ast_ctx.bv(20, 64)           # 20 as a 64-bit bitvector
add_node = ast_ctx.bvadd(bv1, bv2) # bvadd(10, 20)

# Evaluate the expression
result = add_node.evaluate()        # 30

# Use Python operators
result_node = bv1 + bv2             # Same as ast_ctx.bvadd(bv1, bv2)
result_node = bv1 & bv2             # Same as ast_ctx.bvand(bv1, bv2)
result_node = bv1 == bv2            # Same as ast_ctx.equal(bv1, bv2)
```

```mermaid
classDiagram
    class AstNode {
        +evaluate()
        +getBitvectorSize()
        +getChildren()
        +isSymbolized()
        +simplify()
    }
    
    class AbstractNode {
        <<abstract>>
    }
    
    class BinaryNode {
        <<abstract>>
    }
    
    class BvaddNode {
    }
    
    class BvandNode {
    }
    
    class VariableNode {
    }
    
    class BvNode {
    }
    
    AbstractNode <|-- BinaryNode
    AbstractNode <|-- VariableNode
    AbstractNode <|-- BvNode
    
    BinaryNode <|-- BvaddNode
    BinaryNode <|-- BvandNode
    
    AstNode --> AbstractNode
```

Sources: [src/libtriton/bindings/python/objects/pyAstNode.cpp:140-376](src/libtriton/bindings/python/objects/pyAstNode.cpp:140-376)

## Solver and Constraints

The Python API provides classes for working with constraints and solving them to find concrete values.

### SolverModel

The `SolverModel` class represents a model returned by the solver, which assigns concrete values to symbolic variables.

```python
# Symbolize a register
sym_rax = ctx.symbolizeRegister(ctx.registers.rax)

# Create a constraint
ast_ctx = ctx.getAstContext()
constraint = ast_ctx.equal(ctx.getSymbolicRegister(ctx.registers.rax).getAst(), 
                           ast_ctx.bv(0x1234, 64))

# Solve the constraint
model = ctx.getModel(constraint)

# Get model information
for sym_var_id, model_data in model.items():
    print(model_data)               # SymVar_0:64 = 0x1234
    print(model_data.getVariable()) # SymVar_0:64
    print(hex(model_data.getValue())) # 0x1234
```

Sources: [src/libtriton/bindings/python/objects/pySolverModel.cpp:19-81](src/libtriton/bindings/python/objects/pySolverModel.cpp:19-81)

### PathConstraint

The `PathConstraint` class represents a constraint on the execution path, which is used to explore different execution paths.

```python
# Get path constraints
constraints = ctx.getPathConstraints()

# Explore path constraints
for pc in constraints:
    if pc.isMultipleBranches():
        branches = pc.getBranchConstraints()
        for branch in branches:
            print(branch['constraint'])  # The constraint for this branch
            print(branch['srcAddr'])     # Source address
            print(branch['dstAddr'])     # Destination address
            print(branch['isTaken'])     # Whether this branch was taken
```

Sources: [src/libtriton/bindings/python/objects/pyPathConstraint.cpp:27-75](src/libtriton/bindings/python/objects/pyPathConstraint.cpp:27-75)

## Integration Flow

The following diagram illustrates how the different components of the Python API interact:

```mermaid
sequenceDiagram
    participant User as "Python User"
    participant TritonContext as "TritonContext"
    participant Instruction as "Instruction"
    participant SymEngine as "Symbolic Engine"
    participant SolverEngine as "Solver Engine"
    
    User->>TritonContext: Create context
    User->>TritonContext: setArchitecture(ARCH)
    User->>Instruction: Create instruction
    User->>TritonContext: processing(instruction)
    TritonContext->>Instruction: disassembly()
    TritonContext->>Instruction: buildSemantics()
    Instruction->>SymEngine: createSymbolicExpression()
    User->>TritonContext: symbolizeRegister(reg)
    TritonContext->>SymEngine: symbolizeRegister(reg)
    SymEngine-->>User: SymbolicVariable
    User->>TritonContext: getSymbolicRegister(reg)
    TritonContext->>SymEngine: getSymbolicRegister(reg)
    SymEngine-->>User: SymbolicExpression
    User->>TritonContext: getModel(constraint)
    TritonContext->>SolverEngine: getModel(constraint)
    SolverEngine-->>User: Model with concrete values
```

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:461-650](src/libtriton/bindings/python/objects/pyTritonContext.cpp:461-650), [src/libtriton/engines/symbolic/symbolicEngine.cpp:23-140](src/libtriton/engines/symbolic/symbolicEngine.cpp:23-140)

## Example Use Cases

### Basic Block Analysis

```python
from triton import TritonContext, ARCH, Instruction

ctx = TritonContext()
ctx.setArchitecture(ARCH.X86_64)

# Define a basic block of instructions
opcodes = [
    b"\x48\x89\xD8",  # mov rax, rbx
    b"\x48\x01\xC8",  # add rax, rcx
    b"\x48\xC1\xE0\x02",  # shl rax, 2
    b"\x48\x83\xC0\x10",  # add rax, 0x10
]

# Process the basic block
addr = 0x1000
for opcode in opcodes:
    inst = Instruction(addr, opcode)
    ctx.processing(inst)
    print(inst)
    addr += len(opcode)
```

### Symbolic Execution and Constraint Solving

```python
from triton import TritonContext, ARCH, Instruction

ctx = TritonContext()
ctx.setArchitecture(ARCH.X86_64)

# Symbolize a register
sym_rax = ctx.symbolizeRegister(ctx.registers.rax)

# Process an instruction
inst = Instruction(b"\x48\x35\x34\x12\x00\x00")  # xor rax, 0x1234
ctx.processing(inst)

# Get the resulting expression
expr = ctx.getSymbolicRegister(ctx.registers.rax)
print(expr)  # (define-fun ref!0 () (_ BitVec 64) (bvxor SymVar_0 (_ bv4660 64)))

# Create a constraint
ast_ctx = ctx.getAstContext()
constraint = ast_ctx.equal(expr.getAst(), ast_ctx.bv(0, 64))

# Solve the constraint
model = ctx.getModel(constraint)
print(model)  # {0: SymVar_0:64 = 0x1234}
```

### Taint Analysis

```python
from triton import TritonContext, ARCH, Instruction, MemoryAccess

ctx = TritonContext()
ctx.setArchitecture(ARCH.X86_64)

# Taint a register
ctx.taintRegister(ctx.registers.rax)

# Check if register is tainted
print(ctx.isRegisterTainted(ctx.registers.rax))  # True

# Process an instruction that propagates taint
inst = Instruction(b"\x48\x89\xC3")  # mov rbx, rax
ctx.processing(inst)

# Check if taint propagated
print(ctx.isRegisterTainted(ctx.registers.rbx))  # True
```

## Python API vs. C++ API

The Python API provides a simplified interface to Triton's C++ core, making it easier to use while still providing access to all of Triton's functionality. Here's a comparison of the two APIs:

| Feature | Python API | C++ API |
|---------|------------|---------|
| Ease of use | Higher-level, more accessible | Lower-level, more complex |
| Performance | Slightly slower due to overhead | Faster, direct access |
| Integration | Easy integration with Python tools | Integration with C++ applications |
| Prototyping | Rapid prototyping and development | More verbose, slower development |
| Flexibility | Dynamic typing, easier to experiment | Static typing, more rigorous |

In most cases, the Python API is recommended for users who want to quickly develop analysis tools or scripts, while the C++ API is more appropriate for performance-critical applications or for extending Triton itself.

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:18-30](src/libtriton/bindings/python/objects/pyTritonContext.cpp:18-30)

---

