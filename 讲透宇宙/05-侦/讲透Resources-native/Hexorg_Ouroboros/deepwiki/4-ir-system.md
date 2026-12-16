<!-- source: DeepWiki mcp.deepwiki.com · repo Hexorg/Ouroboros · page 4 IR System · fetched 2026-11-16 -->

# IR System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ir/address.rs](src/ir/address.rs)
- [src/ir/expression.rs](src/ir/expression.rs)
- [src/ir/mod.rs](src/ir/mod.rs)

</details>



The Intermediate Representation (IR) System serves as the core analysis engine of the Ouroboros decompiler, responsible for lifting machine code instructions into symbolic expressions and control flow structures. This system transforms raw x86 assembly into an analyzable intermediate form that enables higher-level decompilation processes.

The IR System handles the conversion from binary instructions to `BasicBlock` collections, tracks symbolic execution state through `Expression` trees, and manages memory locations via `Address` types. For information about how IR data is stored and managed across the application, see [Memory Management System](#5). For details about control flow analysis and program structure discovery, see [Control Flow Analysis](#4.2).

## Core Data Structures

The IR System is built around three fundamental data types that represent program state and operations:

```mermaid
graph TB
    subgraph "Core IR Types"
        ADDRESS["Address"]
        EXPR["Expression"]
        VARSYM["VariableSymbol"]
    end
    
    subgraph "Address Implementation"
        ADDR_VAL["Address(u64)"]
        ADDR_ITER["AddressIterator"]
        ADDR_OPS["Add/Sub Operations"]
    end
    
    subgraph "Expression Components"
        EXPR_VEC["Vec&lt;ExpressionOp&gt;"]
        EXPR_OP["ExpressionOp"]
        OP_IDX["OpIdx (usize)"]
    end
    
    subgraph "Variable Types"
        VAR_REG["VariableSymbol::Register"]
        VAR_CALL["VariableSymbol::CallResult"]
        VAR_RAM["VariableSymbol::Ram"]
    end
    
    ADDRESS --> ADDR_VAL
    ADDRESS --> ADDR_ITER
    ADDRESS --> ADDR_OPS
    
    EXPR --> EXPR_VEC
    EXPR --> EXPR_OP
    EXPR --> OP_IDX
    
    VARSYM --> VAR_REG
    VARSYM --> VAR_CALL
    VARSYM --> VAR_RAM
    
    EXPR_OP --> VARSYM
    VAR_CALL --> EXPR
    VAR_RAM --> EXPR
```

**Sources:** [src/ir/address.rs:1-113](), [src/ir/expression.rs:1-114](), [src/ir/expression.rs:965-986]()

### Address Type

The `Address` struct wraps a 64-bit unsigned integer representing memory locations throughout the program. It implements the `DiscreteFinite` trait from the `nodit` crate, enabling its use in interval maps for efficient range-based storage and lookup operations.

| Property | Implementation |
|----------|----------------|
| Core Type | `Address(u64)` |
| Display Format | Hexadecimal (e.g., `0x401000`) |
| Arithmetic | Add/Sub operations supported |
| Special Values | `Address::NULL` constant (0x0) |

**Sources:** [src/ir/address.rs:7-8](), [src/ir/address.rs:61-62](), [src/ir/address.rs:72-97]()

### Expression System

The `Expression` type represents symbolic computations using a postfix notation stored as `Vec<ExpressionOp>`. Each expression maintains operations in reverse execution order, with the entry point at the last element. The system implements intelligent algebraic simplification during construction.

```mermaid
graph LR
    subgraph "Expression Structure"
        EXPR_VEC["Vec&lt;ExpressionOp&gt;"]
        ENTRY["get_entry_point()"]
        OPS["ExpressionOp variants"]
    end
    
    subgraph "Operation Types"
        VAL["Value(i64)"]
        VAR["Variable(VariableSymbol)"]
        DEREF["Dereference(OpIdx)"]
        ASSIGN["Assign(OpIdx, OpIdx)"]
        ADD["Add(OpIdx, OpIdx)"]
        SUB["Sub(OpIdx, OpIdx)"]
        MUL["Multiply(OpIdx, OpIdx)"]
        CMP["Comparison Ops"]
        BITOPS["Bitwise Ops"]
    end
    
    EXPR_VEC --> ENTRY
    EXPR_VEC --> OPS
    
    OPS --> VAL
    OPS --> VAR
    OPS --> DEREF
    OPS --> ASSIGN
    OPS --> ADD
    OPS --> SUB
    OPS --> MUL
    OPS --> CMP
    OPS --> BITOPS
```

**Sources:** [src/ir/expression.rs:83-84](), [src/ir/expression.rs:965-986](), [src/ir/expression.rs:953-955]()

### VariableSymbol Types

The `VariableSymbol` enum represents different memory spaces and variable types within the decompiled program:

| Variant | Purpose | Example |
|---------|---------|---------|
| `Register(Register)` | CPU register state | `?EAX`, `?ESP` |
| `CallResult{call_from, call_to}` | Function return values | `call_0x401000_result` |
| `Ram(Expression)` | Memory locations | `[?ESP+4]`, `[0x408000]` |

**Sources:** [src/ir/expression.rs:12-20](), [src/ir/expression.rs:22-40]()

## Lifting Process

The `lift()` function in [src/ir/mod.rs:115-532]() performs the core transformation from `iced_x86::Instruction` arrays to `BlockStorage` collections. This process involves instruction-by-instruction analysis with symbolic state tracking.

```mermaid
flowchart TD
    INPUT["iced_x86::Instruction[]"]
    LIFT_START["lift() function"]
    CURRENT_BLOCK["current_block: BasicBlock"]
    INSTRUCTION_LOOP["Process each instruction"]
    
    subgraph "Instruction Processing"
        GET_IP["Extract instruction.ip()"]
        CHECK_EXISTING["Check if blocks.contains_point()"]
        MATCH_CODE["Match instruction.code()"]
        
        subgraph "Operation Handlers"
            MOV_HANDLER["MOV operations"]
            ARITH_HANDLER["ADD/SUB/MUL operations"] 
            STACK_HANDLER["PUSH/POP operations"]
            CONTROL_HANDLER["JMP/CALL/RET operations"]
        end
    end
    
    BLOCK_STORAGE["BlockStorage (NoditMap)"]
    
    INPUT --> LIFT_START
    LIFT_START --> CURRENT_BLOCK
    CURRENT_BLOCK --> INSTRUCTION_LOOP
    INSTRUCTION_LOOP --> GET_IP
    GET_IP --> CHECK_EXISTING
    CHECK_EXISTING --> MATCH_CODE
    
    MATCH_CODE --> MOV_HANDLER
    MATCH_CODE --> ARITH_HANDLER
    MATCH_CODE --> STACK_HANDLER
    MATCH_CODE --> CONTROL_HANDLER
    
    MOV_HANDLER --> BLOCK_STORAGE
    ARITH_HANDLER --> BLOCK_STORAGE
    STACK_HANDLER --> BLOCK_STORAGE
    CONTROL_HANDLER --> BLOCK_STORAGE
```

**Sources:** [src/ir/mod.rs:115-532](), [src/ir/mod.rs:42-102]()

### Instruction Translation

The `op_to_expression()` function handles operand conversion from `iced_x86` types to `Expression` objects:

| OpKind | Translation | Example |
|--------|-------------|---------|
| `Register` | Register state lookup | `EAX → current_block.get_register_state(EAX)` |
| `Memory` | Memory address calculation | `[EBP+8] → Expression with base+displacement` |
| `Immediate*` | Direct value conversion | `0x100 → Expression::from(256)` |

**Sources:** [src/ir/mod.rs:42-102]()

## Control Flow Handling

The IR System manages control flow through the `NextBlock` enumeration within `BasicBlock` structures:

```mermaid
graph TD
    subgraph "NextBlock Variants"
        UNCONDITIONAL["Unconditional(Address)"]
        CONDITIONAL["ConditionalJump{condition, true_branch, false_branch}"]
        CALL["Call{origin, destination, return_instruction}"]
        RETURN["Return"]
    end
    
    subgraph "Block Termination"
        JUMP_INSTR["Jump Instructions"]
        CALL_INSTR["Call Instructions"] 
        RET_INSTR["Return Instructions"]
        FALL_THROUGH["Fall-through"]
    end
    
    JUMP_INSTR --> UNCONDITIONAL
    JUMP_INSTR --> CONDITIONAL
    CALL_INSTR --> CALL
    RET_INSTR --> RETURN
    FALL_THROUGH --> UNCONDITIONAL
    
    CONDITIONAL --> EXPR_CONDITION["Expression-based condition"]
    CALL --> EXPR_DESTINATION["Expression-based call target"]
```

**Sources:** [src/ir/mod.rs:466-525](), [src/ir/mod.rs:441-465]()

## Symbolic State Management

Each `BasicBlock` maintains symbolic execution state through register and memory mappings. The system tracks how values flow through the program by maintaining `Expression` objects that represent the current state of each storage location.

### Register State Tracking

Register values are stored as `HashMap<Register, Expression>` within each `BasicBlock`. When instructions modify registers, the corresponding `Expression` is updated to reflect the new symbolic value.

### Memory State Management  

Memory locations use `Expression` objects as keys in a `HashMap<Expression, Expression>` mapping, where the key represents the memory address and the value represents the stored data. This approach enables symbolic memory analysis where addresses themselves may be computed values.

**Sources:** [src/ir/mod.rs:141-174](), [src/ir/mod.rs:196-227]()

## Integration Points

The IR System interfaces with several other components of the decompiler:

| Component | Interface | Purpose |
|-----------|-----------|----------|
| `iced_x86` | `Instruction` input | Raw instruction decoding |
| `BlockStorage` | `NoditMap<Address, BasicBlock>` | Efficient interval-based block storage |
| `ControlFlowGraph` | `BasicBlock` nodes | Graph construction for analysis |
| `SymbolTable` | `Address` resolution | Symbol name lookup |

The `BlockStorage` type alias defines the primary data structure used throughout the system: `NoditMap<Address, Interval<Address>, BasicBlock>`, providing efficient range-based access to basic blocks by address ranges.

**Sources:** [src/ir/mod.rs:40](), [src/ir/mod.rs:1-11]()

---

