<!-- source: DeepWiki mcp.deepwiki.com · repo Vector35/binaryninja-api · page 3 Intermediate Language System · fetched 2026-11-16 -->

# Intermediate Language System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/about/index.md](docs/about/index.md)
- [docs/about/privacy.md](docs/about/privacy.md)
- [docs/dev/archplatform-disassembly.md](docs/dev/archplatform-disassembly.md)
- [docs/dev/archplatform-lifting.md](docs/dev/archplatform-lifting.md)
- [docs/dev/archplatform-platform.md](docs/dev/archplatform-platform.md)
- [docs/dev/bnil-hlil.md](docs/dev/bnil-hlil.md)
- [docs/dev/bnil-llil.md](docs/dev/bnil-llil.md)
- [docs/dev/bnil-mlil.md](docs/dev/bnil-mlil.md)
- [docs/dev/bnil-modifying.md](docs/dev/bnil-modifying.md)
- [docs/dev/bnil-overview.md](docs/dev/bnil-overview.md)
- [docs/dev/flags.md](docs/dev/flags.md)
- [docs/dev/typelibraries.md](docs/dev/typelibraries.md)
- [docs/guide/types/attributes.md](docs/guide/types/attributes.md)
- [highlevelil.cpp](highlevelil.cpp)
- [highlevelilinstruction.cpp](highlevelilinstruction.cpp)
- [highlevelilinstruction.h](highlevelilinstruction.h)
- [lowlevelil.cpp](lowlevelil.cpp)
- [lowlevelilinstruction.cpp](lowlevelilinstruction.cpp)
- [lowlevelilinstruction.h](lowlevelilinstruction.h)
- [mediumlevelil.cpp](mediumlevelil.cpp)
- [mediumlevelilinstruction.cpp](mediumlevelilinstruction.cpp)
- [mediumlevelilinstruction.h](mediumlevelilinstruction.h)
- [python/highlevelil.py](python/highlevelil.py)
- [python/lowlevelil.py](python/lowlevelil.py)
- [python/mediumlevelil.py](python/mediumlevelil.py)

</details>



The Intermediate Language (IL) system is Binary Ninja's core analysis framework that represents program behavior through multiple levels of abstraction. This document covers the three IL levels (LLIL, MLIL, HLIL), their instruction structures, SSA forms, and how they integrate with the analysis pipeline.

For information about architecture plugins that perform IL lifting, see [Architecture Integration](#3.4). For details about the Function object that provides access to IL, see [Function Analysis](#2.2).

## IL Architecture Overview

Binary Ninja uses a multi-level IL architecture where each level provides progressively higher abstraction of program behavior. All three levels maintain bidirectional mappings, enabling analysis at any level while preserving precise relationships to assembly instructions.

```mermaid
graph TD
    Assembly["Assembly Instructions<br/>(Architecture-specific)"]
    LLIL["Low-Level IL (LLIL)<br/>Register-based operations"]
    LiftedIL["Lifted IL<br/>(LLIL with flag semantics)"]
    LLIL_SSA["LLIL SSA Form"]
    MLIL["Medium-Level IL (MLIL)<br/>Variable-based operations"]
    MLIL_SSA["MLIL SSA Form"]
    HLIL["High-Level IL (HLIL)<br/>Structured control flow"]
    HLIL_SSA["HLIL SSA Form"]
    PseudoC["Pseudo C<br/>(Text representation)"]
    
    Assembly -->|"Architecture::GetInstructionLowLevelIL"| LLIL
    LLIL -->|"Apply flag semantics"| LiftedIL
    LiftedIL -->|"BNGetLowLevelILSSAForm"| LLIL_SSA
    LLIL_SSA -->|"BNGetMediumLevelIL"| MLIL
    MLIL -->|"BNGetMediumLevelILSSAForm"| MLIL_SSA
    MLIL_SSA -->|"BNGetHighLevelIL"| HLIL
    HLIL -->|"BNGetHighLevelILSSAForm"| HLIL_SSA
    HLIL -->|"Render"| PseudoC
```

**IL Transformation Pipeline**: Assembly instructions are lifted to LLIL by architecture plugins, then progressively transformed to higher levels. Each level can be converted to SSA form for data flow analysis.

Sources: [python/lowlevelil.py:32-37](), [python/mediumlevelil.py:34-35](), [python/highlevelil.py:36-37](), [lowlevelil.cpp:40-43]()

### IL Level Characteristics

| Level | Representation | Key Characteristics | Primary Use Cases |
|-------|----------------|---------------------|-------------------|
| **LLIL** | Register operations | Architecture-independent register transfers, explicit stack operations | Architecture analysis, register tracking |
| **Lifted IL** | LLIL with flag semantics | Flag conditions resolved to boolean expressions | Conditional branch analysis |
| **MLIL** | Variable operations | Registers and stack slots unified into variables, implicit memory operations | Data flow analysis, type propagation |
| **HLIL** | Structured control flow | `if`, `while`, `for` constructs, decompiled expressions | Source code recovery, high-level analysis |

Sources: [python/lowlevelil.py:28-45](), [python/mediumlevelil.py:30-47](), [python/highlevelil.py:29-51]()

## IL Instruction Structure

All IL instructions share a common structure based on tree-based expressions. Each instruction consists of an operation type, operands, and metadata.

```mermaid
graph LR
    subgraph "IL Instruction Components"
        Instr["LowLevelILInstruction<br/>MediumLevelILInstruction<br/>HighLevelILInstruction"]
        Operation["operation: enum"]
        Size["size: int"]
        Address["address: uint64"]
        Operands["operands: array[ExpressionIndex]"]
        Attributes["attributes: int"]
        SourceOp["sourceOperand: int"]
    end
    
    Instr --> Operation
    Instr --> Size
    Instr --> Address
    Instr --> Operands
    Instr --> Attributes
    Instr --> SourceOp
```

**Core IL Instruction Structure**: All IL levels use similar structures with operation type, size, address, and operand indices.

Sources: [python/lowlevelil.py:294-312](), [python/mediumlevelil.py:178-185](), [python/highlevelil.py:124-131]()

### Instruction Representation

IL instructions are stored as two types of entities:

1. **Expressions** (`ExpressionIndex`): Tree nodes representing operations and their operands.
2. **Instructions** (`InstructionIndex`): Top-level statements that can have side effects.

```mermaid
graph TB
    subgraph "Expression vs Instruction"
        I0["Instruction 0: LLIL_SET_REG<br/>ExpressionIndex: 0"]
        E0["Expression 0: LLIL_SET_REG<br/>reg=eax, src=expr(1)"]
        E1["Expression 1: LLIL_ADD<br/>left=expr(2), right=expr(3)"]
        E2["Expression 2: LLIL_REG<br/>reg=ebx"]
        E3["Expression 3: LLIL_CONST<br/>value=5"]
        
        I0 -.maps to.-> E0
        E0 --> E1
        E1 --> E2
        E1 --> E3
    end
    
    subgraph "Core Structure"
        CS["CoreLowLevelILInstruction"]
        CSFields["operation: LowLevelILOperation<br/>attributes: int<br/>size: int<br/>operands: (index, index, index, index)<br/>address: uint64"]
        CS --> CSFields
    end
```

**Expression Tree Structure**: Instructions reference expressions which form trees. Each expression has an index and operation-specific operands.

Sources: [python/lowlevelil.py:47-51](), [python/mediumlevelil.py:50-53](), [python/highlevelil.py:56-59]()

### Accessing Instruction Operands

The IL API provides type-safe property accessors for instruction operands based on operation type:

```mermaid
graph LR
    subgraph "Python IL Instruction Properties"
        Inst["LowLevelILInstruction"]
        Props["Operation-specific properties"]
        
        SetReg["operation: LLIL_SET_REG"]
        DestProp["inst.dest → ILRegister"]
        SrcProp["inst.src → LowLevelILInstruction"]
        
        Add["operation: LLIL_ADD"]
        LeftProp["inst.left → LowLevelILInstruction"]
        RightProp["inst.right → LowLevelILInstruction"]
    end
    
    Inst --> Props
    Props --> SetReg
    Props --> Add
    SetReg --> DestProp
    SetReg --> SrcProp
    Add --> LeftProp
    Add --> RightProp
```

**Property-Based Operand Access**: Each operation type exposes specific properties that decode operands into appropriate types (registers, expressions, constants, etc.).

Sources: [lowlevelilinstruction.cpp:57-112](), [mediumlevelilinstruction.cpp:56-99](), [highlevelilinstruction.cpp:57-95]()

## Low-Level IL (LLIL)

LLIL is the first IL level generated by architecture plugins. It represents assembly instructions in an architecture-independent form while maintaining register-level granularity.

### LLIL Operations

LLIL defines operations for register manipulation, memory access, control flow, and arithmetic:

```mermaid
graph TB
    subgraph "LLIL Operation Categories"
        RegOps["Register Operations<br/>LLIL_SET_REG<br/>LLIL_REG<br/>LLIL_SET_REG_SPLIT<br/>LLIL_REG_SPLIT"]
        
        MemOps["Memory Operations<br/>LLIL_LOAD<br/>LLIL_STORE<br/>LLIL_PUSH<br/>LLIL_POP"]
        
        ArithOps["Arithmetic Operations<br/>LLIL_ADD, LLIL_SUB<br/>LLIL_MUL, LLIL_DIV<br/>LLIL_AND, LLIL_OR, LLIL_XOR<br/>LLIL_LSL, LLIL_LSR, LLIL_ASR"]
        
        FlagOps["Flag Operations<br/>LLIL_SET_FLAG<br/>LLIL_FLAG<br/>LLIL_FLAG_COND<br/>LLIL_FLAG_GROUP"]
        
        ControlOps["Control Flow<br/>LLIL_JUMP<br/>LLIL_JUMP_TO<br/>LLIL_CALL<br/>LLIL_RET<br/>LLIL_IF<br/>LLIL_GOTO"]
    end
```

**LLIL Operation Types**: LLIL provides operations organized into categories for different instruction behaviors.

Sources: [python/lowlevelil.py:28-45](), [lowlevelilinstruction.h:197-240]()

### LLIL Register and Flag Representation

LLIL uses architecture-specific register and flag indices wrapped in type-safe objects:

```mermaid
graph LR
    subgraph "LLIL Register Types"
        ILReg["ILRegister"]
        RegArch["arch: Architecture"]
        RegIdx["index: RegisterIndex"]
        RegName["name: RegisterName"]
        
        ILReg --> RegArch
        ILReg --> RegIdx
        ILReg --> RegName
    end
    
    subgraph "LLIL Flag Types"
        ILFlag["ILFlag"]
        FlagArch["arch: Architecture"]
        FlagIdx["index: FlagIndex"]
        FlagName["name: FlagName"]
        
        ILFlag --> FlagArch
        ILFlag --> FlagIdx
        ILFlag --> FlagName
    end
```

**Register and Flag Representation**: LLIL uses index-based references with architecture context, supporting both architectural and temporary registers/flags.

Sources: [python/lowlevelil.py:96-132](), [python/lowlevelil.py:158-181]()

## Medium-Level IL (MLIL)

MLIL transforms LLIL's register-based operations into variable-based operations, providing a more abstract view of program behavior.

### MLIL Key Transformations

MLIL applies several transformations to LLIL:

1. **Register to Variable Mapping**: Multiple registers and stack locations unified into variables.
2. **Stack Frame Analysis**: Stack offset calculations resolved to variables.
3. **Memory Operations**: Implicit loads/stores for variable access.
4. **Call Argument Recognition**: Parameters identified from calling convention.

Sources: [python/mediumlevelil.py:69-85](), [mediumlevelil.cpp:69-114]()

### MLIL Variables

MLIL introduces the `Variable` concept that unifies storage locations:

```mermaid
graph LR
    subgraph "Variable Types"
        Var["Variable"]
        Type["type: VariableSourceType"]
        Storage["storage: int"]
    end
    
    subgraph "SSA Form"
        SSAVar["SSAVariable"]
        SVar["var: Variable"]
        SVer["version: int"]
        SSAVar --> SVar
        SSAVar --> SVer
    end
```

**MLIL Variable Structure**: Variables abstract storage locations and can represent registers, stack offsets, or flags. SSA variables add a versioning layer.

Sources: [python/mediumlevelil.py:92-136](), [mediumlevelilinstruction.h:67-89]()

## High-Level IL (HLIL)

HLIL represents the highest level of abstraction, producing structured control flow similar to source code.

### HLIL Control Flow Structures

HLIL transforms unstructured control flow (gotos, conditional branches) into structured constructs:

```mermaid
graph TB
    subgraph "Control Flow Constructs"
        If["HLIL_IF<br/>(condition, true_expr, false_expr)"]
        While["HLIL_WHILE<br/>(condition, body)"]
        DoWhile["HLIL_DO_WHILE<br/>(body, condition)"]
        For["HLIL_FOR<br/>(init, condition, update, body)"]
        Switch["HLIL_SWITCH<br/>(condition, cases, default)"]
    end
```

**Structured Control Flow**: HLIL provides high-level control flow constructs that closely match source code patterns.

Sources: [python/highlevelil.py:155-166](), [highlevelilinstruction.cpp:134-141]()

## SSA Forms

All three IL levels support Static Single Assignment (SSA) form, which is essential for data flow analysis. In SSA form, each variable is assigned exactly once, and phi functions merge values from different control flow paths.

### SSA Variable Representation

SSA variables pair a base variable with a version number:

```mermaid
graph LR
    subgraph "SSA Variable Structure"
        SSAVar["SSAVariable"]
        BaseVar["var: Variable"]
        Version["version: int"]
        
        SSAVar --> BaseVar
        SSAVar --> Version
    end
```

**SSA Variable Components**: Each SSA variable combines a base variable with a version number and provides access to definition and use sites.

Sources: [python/mediumlevelil.py:92-136](), [lowlevelilinstruction.h:93-106]()

## IL Mappings and Navigation

Binary Ninja maintains precise mappings between IL levels, enabling navigation from assembly to high-level representations and vice versa.

### Instruction Mappings

Each IL level provides methods to map to other levels:

```mermaid
graph TB
    subgraph "IL Level Mappings"
        LLIL_Inst["LLIL Instruction"]
        MLIL_Inst["MLIL Instruction"]
        
        LLIL_Inst -->|"llil_instr.mlil"| MLIL_Inst
        MLIL_Inst -->|"mlil_instr.llil"| LLIL_Inst
    end
```

**Bidirectional IL Mappings**: Instructions can be mapped upward (to higher abstraction) or downward (to lower abstraction) using core mapping structures.

Sources: [python/mediumlevelil.py:69-88](), [mediumlevelil.cpp:119-181]()

### Expression Index vs Instruction Index

IL uses two index types for different purposes:

- **ExpressionIndex**: Identifies tree nodes representing operations.
- **InstructionIndex**: Identifies top-level statements that can be navigated sequentially.

Sources: [python/lowlevelil.py:47-49](), [python/mediumlevelil.py:50-52](), [python/highlevelil.py:56-58]()

## Accessing IL from the API

IL is accessed primarily through the `Function` object, which provides methods for each IL level.

### Python IL Access

IL functions are iterable and provide indexing access to instructions:

```mermaid
graph LR
    subgraph "IL Iteration Methods"
        DirectIter["for instr in func.llil:"]
        IndexAccess["instr = func.llil[index]"]
    end
```

Sources: [python/lowlevelil.py:54](), [python/mediumlevelil.py:54-55](), [python/highlevelil.py:60-61]()

### C++ IL Access

C++ IL functions are obtained through reference-counted pointers:

Sources: [lowlevelil.cpp:40-43](), [mediumlevelil.cpp:184-187](), [highlevelil.cpp:35-38]()

---

## Summary

The IL system is Binary Ninja's core analysis framework providing three levels of abstraction:

- **LLIL**: Architecture-independent register operations.
- **MLIL**: Variable-based operations with implicit memory access.
- **HLIL**: Structured control flow with high-level programming constructs.

Each level supports SSA form for data flow analysis and maintains precise bidirectional mappings to other levels.

Sources: [python/lowlevelil.py:1-45](), [python/mediumlevelil.py:1-47](), [python/highlevelil.py:1-51](), [lowlevelil.cpp:1-50]()

---

