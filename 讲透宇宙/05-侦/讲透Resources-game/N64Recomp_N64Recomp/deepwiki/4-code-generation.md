<!-- source: DeepWiki mcp.deepwiki.com · repo N64Recomp/N64Recomp · page 4 Code Generation · fetched 2026-11-16 -->

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cgenerator.cpp](src/cgenerator.cpp)

</details>



This document describes the code generation system in N64Recomp, which transforms analyzed MIPS instructions into executable output formats. The N64Recomp system supports multiple output targets, with C code generation being the primary focus, while also offering just-in-time compilation capabilities through the LiveGenerator. For information about the runtime environment needed to execute the generated code, see [Runtime Environment](#4.2).

## Overview of the Code Generation System

The N64Recomp code generation system takes the internal representation of analyzed N64 instructions and transforms them into executable code. This process involves translating MIPS registers, operations, and control flow structures into the target language or format.

```mermaid
flowchart TD
    subgraph "Input"
        AnalyzedCode["Analyzed N64 Code
        - Functions
        - Instruction Operations
        - Control Flow"]
    end

    subgraph "Code Generation System"
        Generator["Generator Interface
        (Abstract Generator Class)"]
        CGen["CGenerator
        (C Code Generation)"]
        LiveGen["LiveGenerator
        (JIT Code Generation)"]
        Generator --> CGen
        Generator --> LiveGen
    end

    subgraph "Output"
        CCode["C Source Files"]
        NativeCode["Native Executable Code"]
    end

    AnalyzedCode --> Generator
    CGen --> CCode
    LiveGen --> NativeCode
```

Sources: [src/cgenerator.cpp:7-8]()

## Generator Architecture

The code generation system is built around an abstract `Generator` interface that defines the operations needed to emit code for different instruction types. Concrete implementations like `CGenerator` and `LiveGenerator` provide platform-specific implementations.

```mermaid
classDiagram
    class Generator {
        <<interface>>
        +process_binary_op(BinaryOp, InstructionContext)
        +process_unary_op(UnaryOp, InstructionContext)
        +process_store_op(StoreOp, InstructionContext)
        +emit_function_start(string, size_t)
        +emit_function_end()
        +emit_goto(string)
        +emit_function_call(Context, size_t)
        +emit_return(Context, size_t)
    }
    
    class CGenerator {
        -std::ofstream output_file
        +emit_function_start(string, size_t)
        +emit_function_end()
        +emit_goto(string)
        +emit_function_call(Context, size_t)
        +emit_return(Context, size_t)
        +process_binary_op(BinaryOp, InstructionContext)
        +process_unary_op(UnaryOp, InstructionContext)
        +process_store_op(StoreOp, InstructionContext)
    }
    
    class LiveGenerator {
        -sljit_compiler* compiler
        +LiveGeneratorOutput finish()
        +process_binary_op(BinaryOp, InstructionContext)
        +process_unary_op(UnaryOp, InstructionContext)
        +process_store_op(StoreOp, InstructionContext)
    }
    
    Generator <|-- CGenerator
    Generator <|-- LiveGenerator
```

Sources: [src/cgenerator.cpp:395-660]()

## C Code Generation

The `CGenerator` class is responsible for generating C code from the analyzed N64 instructions. It implements the `Generator` interface and provides methods to emit C code for various N64 operations.

### Operation Translation

The system translates N64 operations into C equivalents using a combination of function calls and operators:

#### Binary Operations

Binary operations handle arithmetic, logical, and comparison operations between two operands. The system uses a mapping table (`c_op_fields`) to determine whether each operation should be expressed as a function call or with an infix operator.

```mermaid
flowchart TD
    BinOp["Binary Operation
    (e.g., ADD, SUB, OR)"]
    
    subgraph "Operation Mapping"
        OpMap["BinaryOpType to Operation Mapping"]
        FuncString["Function String
        (e.g., 'ADD32', 'MEM_W')"]
        InfixString["Infix String
        (e.g., '+', '==', '&')"]
        OpMap --> FuncString
        OpMap --> InfixString
    end
    
    subgraph "Operand Translation"
        OpA["Operand A
        (e.g., Rs, Rt, Imm)"]
        OpB["Operand B
        (e.g., Rt, Imm)"]
        StrA["String Representation A"]
        StrB["String Representation B"]
        OpA --> StrA
        OpB --> StrB
    end
    
    BinOp --> OpMap
    BinOp --> OpA
    BinOp --> OpB
    
    FuncString --> |"If function"| FuncCall["Function call: FUNC(A, B)"]
    InfixString --> |"If infix"| InfixExpr["Infix expression: A OP B"]
    
    FuncCall --> CExpr["C Expression"]
    InfixExpr --> CExpr
    
    StrA --> FuncCall
    StrA --> InfixExpr
    StrB --> FuncCall
    StrB --> InfixExpr
```

Sources: [src/cgenerator.cpp:11-79](), [src/cgenerator.cpp:344-393](), [src/cgenerator.cpp:565-573]()

Example binary operation mappings:

| Operation Type | Function String | Infix String | Example Output |
|----------------|----------------|--------------|----------------|
| Add64          |                | +            | `a + b`        |
| Sub32          | SUB32          |              | `SUB32(a, b)`  |
| And64          |                | &            | `a & b`        |
| LW             | MEM_W          |              | `MEM_W(a, b)`  |
| Equal          |                | ==           | `a == b`       |

Sources: [src/cgenerator.cpp:25-71]()

#### Unary Operations

Unary operations transform a single operand and include type conversions, arithmetic negation, and bit manipulations. The system defines various unary operation types that are applied during operand string generation.

```mermaid
flowchart LR
    UnaryOp["Unary Operation
    (e.g., ToS32, NegateFloat)"]
    
    Operand["Operand
    (e.g., Rd, Rs)"]
    
    OpStr["Operand String
    (e.g., 'ctx->r4')"]
    
    UnaryTrans["Apply Unary Transformation
    (e.g., 'S32(ctx->r4)', '-ctx->f2.fl')"]
    
    Operand --> OpStr
    UnaryOp --> UnaryTrans
    OpStr --> UnaryTrans
    
    UnaryTrans --> FinalStr["Final String"]
```

Sources: [src/cgenerator.cpp:126-342](), [src/cgenerator.cpp:574-583]()

Example unary operations:

| Operation Type | Example Output           |
|----------------|--------------------------|
| ToS32          | `S32(ctx->r4)`           |
| NegateFloat    | `-ctx->f2.fl`            |
| AbsFloat       | `fabsf(ctx->f2.fl)`      |
| ConvertSFromD  | `CVT_S_D(ctx->f4.d)`     |

Sources: [src/cgenerator.cpp:217-341]()

#### Store Operations

Store operations write data to memory. These are handled by the `process_store_op` method, which generates appropriate memory access syntax based on the store type.

```mermaid
flowchart TD
    StoreOp["Store Operation
    (e.g., SW, SH, SD)"]
    
    BaseReg["Base Register"]
    Offset["Immediate Offset"]
    Value["Value to Store"]
    
    StoreType{"Store Type"}
    
    StoreType -->|"SD, SDL, SDR"| FuncSyntax["Function Syntax"]
    StoreType -->|"SW, SH, SB"| AssignSyntax["Assignment Syntax"]
    StoreType -->|"Special"| RdramSyntax["Function with RDRAM"]
    
    FuncSyntax --> Output1["SD(value, offset, base)"]
    AssignSyntax --> Output2["MEM_W(offset, base) = value"]
    RdramSyntax --> Output3["do_swl(rdram, offset, base, value)"]
    
    BaseReg --> StoreType
    Offset --> StoreType
    Value --> StoreType
```

Sources: [src/cgenerator.cpp:585-660]()

Example store operations:

| Store Type | Example Output                         |
|------------|----------------------------------------|
| SD         | `SD(ctx->r5, 16, ctx->r29)`            |
| SW         | `MEM_W(4, ctx->r2) = ctx->r4`          |
| SWL        | `do_swl(rdram, 0, ctx->r2, ctx->r4)`   |

Sources: [src/cgenerator.cpp:604-659]()

### Register Representation

The system translates N64 registers into their C code representation through helper functions:

| Register Type | Function           | Example Output   |
|---------------|-------------------|------------------|
| General Purpose | `gpr_to_string`  | `ctx->r4`        |
| Floating Point (float) | `fpr_to_string` | `ctx->f6.fl`     |
| Floating Point (double) | `fpr_double_to_string` | `ctx->f4.d`      |

Sources: [src/cgenerator.cpp:81-107]()

### Control Flow Generation

#### Function Generation

Functions are emitted with appropriate declarations and context setup:

```c
RECOMP_FUNC void function_name(uint8_t* rdram, recomp_context* ctx) {
    uint64_t hi = 0, lo = 0, result = 0;
    int c1cs = 0;
    // Function body
}
```

Sources: [src/cgenerator.cpp:395-407]()

#### Branches and Jumps

Conditional branches are implemented using if statements and goto statements:

```mermaid
flowchart TD
    Branch["Branch Instruction
    (e.g., BEQ, BNE)"]
    
    Condition["Condition Expression
    (e.g., ctx->r4 == 0)"]
    
    IfStmt["if (condition) {
        goto target;
    }"]
    
    GotoStmt["goto target;"]
    
    Branch --> Condition
    Condition --> IfStmt
    Branch -->|"Unconditional"| GotoStmt
```

Sources: [src/cgenerator.cpp:431-456]()

#### Switch Statements for Jump Tables

Jump tables are implemented using switch statements:

```c
switch (jr_addend_XXXXXXXX >> 2) {
    case 0: goto label_0; break;
    case 1: goto label_1; break;
    // ...
    default: switch_error(__func__, 0xXXXXXXXX, 0xXXXXXXXX);
}
```

Sources: [src/cgenerator.cpp:463-478]()

### Special Operations

The C generator also handles special operations that don't fit into the regular operation categories:

1. System calls: `recomp_syscall_handler(rdram, ctx, 0xXXXXXXXX)`
2. Break instructions: `do_break(0xXXXXXXXX)`
3. Function calls: `function_name(rdram, ctx)`
4. Mult/div operations: Special handling for multiply/divide operations that affect HI/LO registers

Sources: [src/cgenerator.cpp:512-547]()

## Relocation and Reference Handling

The system handles relocations (sections of code that need to be adjusted based on load addresses) by generating appropriate macro invocations in the output code:

```mermaid
flowchart TD
    Reloc["Relocation in Instruction"]
    
    RelocType{"Relocation Type"}
    
    RelocType -->|"R_MIPS_HI16"| HI16["RELOC_HI16(section, offset)"]
    RelocType -->|"R_MIPS_LO16"| LO16["RELOC_LO16(section, offset)"]
    
    RefTag{"Reference Tag?"}
    
    RefTag -->|"Yes"| RefPrefix["Add REF_ prefix"]
    RefTag -->|"No"| NoPrefix["No prefix"]
    
    RefPrefix --> FinalHI["REF_RELOC_HI16(section, offset)"]
    RefPrefix --> FinalLO["REF_RELOC_LO16(section, offset)"]
    
    NoPrefix --> RegHI["RELOC_HI16(section, offset)"]
    NoPrefix --> RegLO["RELOC_LO16(section, offset)"]
```

Sources: [src/cgenerator.cpp:109-124]()

## Summary

The code generation system in N64Recomp provides a flexible architecture for translating analyzed N64 instructions into different output formats. The primary output format is C code, implemented by the `CGenerator` class, which handles register translation, operation mapping, and control flow generation. The system is designed with a clean separation between the abstract generator interface and concrete implementations, allowing for future expansion to additional output formats.

---

