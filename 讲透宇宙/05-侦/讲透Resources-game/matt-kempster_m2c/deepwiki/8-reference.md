<!-- source: DeepWiki mcp.deepwiki.com · repo matt-kempster/m2c · page 8 Reference · fetched 2026-11-16 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/arch_arm.py](m2c/arch_arm.py)
- [m2c/arch_mips.py](m2c/arch_mips.py)
- [m2c/arch_ppc.py](m2c/arch_ppc.py)
- [m2c/asm_file.py](m2c/asm_file.py)
- [m2c/asm_instruction.py](m2c/asm_instruction.py)
- [m2c/asm_pattern.py](m2c/asm_pattern.py)
- [m2c/evaluate.py](m2c/evaluate.py)
- [m2c/flow_graph.py](m2c/flow_graph.py)
- [m2c/instruction.py](m2c/instruction.py)
- [m2c/ir_pattern.py](m2c/ir_pattern.py)
- [m2c/translate.py](m2c/translate.py)
- [run_tests.py](run_tests.py)

</details>



This section provides technical reference material for m2c's internal data structures, configuration options, and pattern catalogs. It is intended for developers working on m2c itself or those needing detailed understanding of m2c's internals for advanced usage.

**Scope of this section:**
- [Options and Flags Reference](#8.1) - Complete listing of all command-line options
- [Target Triples](#8.2) - Valid architecture-compiler-language combinations
- [Data Structures Reference](#8.3) - Core classes like `Expression`, `Type`, `FlowGraph`, `Instruction`
- [Pattern Catalog](#8.4) - All recognized assembly and IR optimization patterns

For usage information and practical examples, see [User Guide](#6). For architectural overviews, see [Core Architecture](#3).

---

## Core Data Structure Overview

The following diagram maps m2c's primary data structures to their source files, organized by subsystem.

**Diagram: Data Structure Organization**

```mermaid
graph TB
    subgraph "Assembly Parsing"
        AsmFile["AsmFile<br/>asm_file.py:165"]
        Function["Function<br/>asm_file.py:57"]
        AsmInstruction["AsmInstruction<br/>asm_instruction.py:152"]
        Instruction["Instruction<br/>instruction.py:107"]
        Register["Register<br/>asm_instruction.py:28"]
        AsmAddressMode["AsmAddressMode<br/>asm_instruction.py:106"]
    end
    
    subgraph "Control Flow"
        FlowGraph["FlowGraph<br/>flow_graph.py"]
        Block["Block<br/>flow_graph.py:101"]
        Node["Node (BaseNode, ConditionalNode,<br/>SwitchNode, ReturnNode)<br/>flow_graph.py"]
        InstrRef["InstrRef<br/>flow_graph.py:67"]
    end
    
    subgraph "Translation IR"
        Expression["Expression<br/>(abstract base)<br/>translate.py"]
        BinaryOp["BinaryOp<br/>translate.py"]
        Literal["Literal<br/>translate.py"]
        Cast["Cast<br/>translate.py"]
        FuncCall["FuncCall<br/>translate.py"]
        StructAccess["StructAccess<br/>translate.py"]
        Statement["Statement<br/>(StoreStmt, ExprStmt)<br/>translate.py"]
    end
    
    subgraph "Type System"
        Type["Type<br/>types.py"]
        TypeData["TypeData<br/>types.py"]
        TypeMap["TypeMap<br/>c_types.py"]
        StructDeclaration["StructDeclaration<br/>types.py"]
    end
    
    subgraph "Architecture Backends"
        Arch["Arch<br/>translate.py:79"]
        MipsArch["MipsArch<br/>arch_mips.py"]
        ArmArch["ArmArch<br/>arch_arm.py:974"]
        PpcArch["PpcArch<br/>arch_ppc.py:421"]
    end
    
    AsmFile --> Function
    Function --> AsmInstruction
    AsmInstruction --> Register
    AsmInstruction --> AsmAddressMode
    
    FlowGraph --> Node
    Node --> Block
    Block --> InstrRef
    InstrRef --> Instruction
    
    Expression --> BinaryOp
    Expression --> Literal
    Expression --> Cast
    Expression --> FuncCall
    Expression --> StructAccess
    
    Type --> TypeData
    
    Arch --> MipsArch
    Arch --> ArmArch
    Arch --> PpcArch
```

**Sources:** [m2c/asm_file.py:57-227](), [m2c/asm_instruction.py:28-152](), [m2c/flow_graph.py:67-133](), [m2c/translate.py:79-123](), [m2c/types.py](), [m2c/arch_mips.py](), [m2c/arch_arm.py:974-1036](), [m2c/arch_ppc.py:421-492]()

---

## Architecture Backend Comparison

The following table compares key attributes of the three supported architecture backends.

| Property | MIPS | ARM | PowerPC |
|----------|------|-----|---------|
| **Class** | `MipsArch` | `ArmArch` | `PpcArch` |
| **File** | `arch_mips.py` | `arch_arm.py` | `arch_ppc.py` |
| **Stack Pointer** | `$sp` | `$sp` | `$r1` |
| **Frame Pointer** | `$fp` | `$r7`, `$r11` | `$r30` |
| **Return Address** | `$ra` | `$lr` | `$lr` |
| **Home Space Size** | 0 | 0 | 8 |
| **Base Return Regs** | `$v0` (int), `$f0` (float) | `$r0` (int), `$f0` (float) | `$r3` (int), `$f1` (float) |
| **Arg Regs (int)** | `$a0`-`$a3` | `$r0`-`$r3` | `$r3`-`$r10` |
| **Arg Regs (float)** | `$f12`, `$f13`, `$f14` | None (use int regs) | `$f1`-`$f13` |
| **Has Delay Slots** | Yes | No | No |
| **Branch Likely** | Yes (IDO) | No | No |
| **Conditional Execution** | No | Yes | No |
| **Barrel Shifter** | No | Yes | No |
| **Comment Regex** | `#.*` | `[@;].*` or `^[ \t]*#.*` | `[#;].*` |
| **Dollar Regs** | Yes | No | Yes |

**Sources:** [m2c/arch_mips.py:805-900](), [m2c/arch_arm.py:974-1036](), [m2c/arch_ppc.py:421-492]()

---

## Expression Type Hierarchy

This diagram shows the inheritance hierarchy of `Expression` subclasses, which form m2c's intermediate representation.

**Diagram: Expression Type Hierarchy**

```mermaid
graph TB
    Expression["Expression<br/>(abstract base)"]
    
    Expression --> Literal["Literal<br/>Immediate values"]
    Expression --> GlobalSymbol["GlobalSymbol<br/>Global variables/functions"]
    Expression --> LocalVar["LocalVar<br/>Stack-local variables"]
    Expression --> PassedInArg["PassedInArg<br/>Function arguments"]
    Expression --> SubroutineArg["SubroutineArg<br/>Outgoing call args"]
    Expression --> Phi["PhiExpr<br/>SSA phi nodes"]
    Expression --> BinaryOp["BinaryOp<br/>+, -, *, /, %, &, |, ^, <<, >>"]
    Expression --> UnaryOp["UnaryOp<br/>-, !, ~, ++, --"]
    Expression --> TernaryOp["TernaryOp<br/>condition ? true : false"]
    Expression --> Cast["Cast<br/>Type conversions"]
    Expression --> FuncCall["FuncCall<br/>Function invocations"]
    Expression --> StructAccess["StructAccess<br/>Member field access"]
    Expression --> ArrayAccess["ArrayAccess<br/>Array indexing"]
    Expression --> AddressOf["AddressOf<br/>& operator"]
    Expression --> SecondF64Half["SecondF64Half<br/>High word of f64"]
    Expression --> ErrorExpr["ErrorExpr<br/>Unresolved expressions"]
    
    BinaryOp --> Condition["Condition<br/>(abstract)"]
    Condition --> ExprCondition["ExprCondition<br/>Boolean expressions"]
```

**Sources:** [m2c/translate.py:600-1500]()

---

## Statement Types

m2c uses a small set of statement types in its intermediate representation.

| Statement Class | Purpose | Common Usage |
|----------------|---------|--------------|
| `StoreStmt` | Memory write or variable assignment | `*ptr = value;` or `var = expr;` |
| `ExprStmt` | Expression with side effects | Function calls: `foo();` |
| `CommentStmt` | Source-level comments | Preserving original asm comments |
| `SetPhiStmt` | SSA phi node assignment | Control flow merge points |

**Sources:** [m2c/translate.py:1500-1600]()

---

## Location Types

The `Location` type represents register or stack memory that can be read/written by instructions.

**Diagram: Location Types**

```mermaid
graph LR
    Location["Location<br/>(union type)"]
    Location --> Register["Register<br/>CPU/FPU registers"]
    Location --> StackLocation["StackLocation<br/>Stack memory offset"]
    
    Register --> RegName["register_name: str<br/>e.g., 'r0', 'f1', 'sp'"]
    StackLocation --> Offset["offset: int<br/>Byte offset from SP"]
    StackLocation --> Symbolic["symbolic_offset: Optional[str]<br/>Pattern matching variable"]
```

**Sources:** [m2c/asm_instruction.py:28-48](), [m2c/instruction.py:23-77]()

---

## Pattern Matching Types

m2c uses two pattern matching systems: ASM patterns (for instruction sequences) and IR patterns (for dataflow).

### ASM Pattern Classes

| Class | Purpose | File |
|-------|---------|------|
| `AsmPattern` | Abstract base for ASM patterns | `asm_pattern.py:68` |
| `SimpleAsmPattern` | Pattern with declarative match/replace | `asm_pattern.py:73` |
| `AsmMatcher` | State machine for pattern matching | `asm_pattern.py:222` |
| `AsmMatch` | Successful match result | `asm_pattern.py:60` |
| `Replacement` | Instructions to substitute | `asm_pattern.py:53` |

### IR Pattern Classes

| Class | Purpose | File |
|-------|---------|------|
| `IrPattern` | Abstract base for IR patterns | `ir_pattern.py:42` |
| `CompiledIrPattern` | Compiled pattern with flowgraph | `ir_pattern.py:102` |
| `IrMatch` | Successful match with mappings | `ir_pattern.py:110` |
| `TryIrMatch` | In-progress match state | `ir_pattern.py:215` |

**Sources:** [m2c/asm_pattern.py:53-86](), [m2c/ir_pattern.py:42-289]()

---

## Key Constants and Enums

### Operator Precedence

From `asm_instruction.py:14-24`:

```python
OP_PRECEDENCE = {
    "*": 0,      # Highest precedence
    "+": 1,
    "-": 1,
    "<<": 2,
    ">>": 2,
    "&": 3,
    "^": 4,
    "|": 5,      # Lowest precedence
}
MAX_PRECEDENCE = 6
```

### Associative Operators

From `translate.py:125-134`:

```python
ASSOCIATIVE_OPS = {"+", "&&", "||", "&", "|", "^", "*"}
COMPOUND_ASSIGNMENT_OPS = {"+", "-", "*", "/", "%", "&", "|", "^", "<<", ">>"}
PSEUDO_FUNCTION_OPS = {
    "MULT_HI", "MULTU_HI", "DMULT_HI", "DMULTU_HI",
    "GLUE_F64", "CLZ"
}
```

**Sources:** [m2c/asm_instruction.py:14-24](), [m2c/translate.py:125-134]()

---

## Instruction Dependencies

Every `Instruction` tracks three sets of locations that describe its behavior:

**Diagram: Instruction Dependency Model**

```mermaid
graph LR
    Instruction["Instruction"]
    
    Instruction --> Inputs["inputs: List[Location]<br/>Locations read by instruction"]
    Instruction --> Clobbers["clobbers: List[Location]<br/>Locations invalidated but not written"]
    Instruction --> Outputs["outputs: List[Location]<br/>Locations written by instruction"]
    
    Inputs --> Order1["Step 1: Read"]
    Clobbers --> Order2["Step 2: Invalidate"]
    Outputs --> Order3["Step 3: Write"]
```

The execution order is: **read inputs → invalidate clobbers → write outputs**. This ordering is critical for dataflow analysis in the flow graph.

**Sources:** [m2c/instruction.py:107-158]()

---

## Reference Pointers

A `Reference` points to where a value was defined, either at the function prologue, at a specific instruction, or at function epilogue.

| Reference Type | Points To | File |
|---------------|-----------|------|
| `PrologueRef` | Value before function entry (args, constants) | `flow_graph.py:53` |
| `InstrRef` | Output of a specific instruction | `flow_graph.py:67` |
| `EpilogueRef` | Return value at function exit | `flow_graph.py:60` |

**Sources:** [m2c/flow_graph.py:45-98]()

---

## Type System Core Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Type` | Immutable wrapper around `TypeData` | `unify()`, `get_pointer_target()`, `get_size_bytes()` |
| `TypeData` | Mutable union-find node with type info | Accessed via `data()` on `Type` |
| `TypeMap` | Maps symbols to C types from headers | `build_typemap()` in `c_types.py` |
| `TypePool` | Registry of all struct definitions | `get_struct_by_tag_name()` |
| `StructDeclaration` | Single struct/union definition | `get_field()`, `size()` |

**Sources:** [m2c/types.py](), [m2c/c_types.py]()

---

## Quick Reference: Common Functions

### Type Casting Functions

From `translate.py:137-222`:

| Function | Purpose |
|----------|---------|
| `as_type(expr, type, silent)` | Cast expression to specific type |
| `as_f32(expr)` | Cast to 32-bit float |
| `as_f64(expr)` | Cast to 64-bit float |
| `as_sintish(expr)` | Cast to signed int |
| `as_uintish(expr)` | Cast to unsigned int |
| `as_s64(expr)` | Cast to signed 64-bit int |
| `as_u64(expr)` | Cast to unsigned 64-bit int |
| `as_intptr(expr)` | Cast to pointer-sized int |
| `as_ptr(expr)` | Cast to generic pointer |

### Instruction Evaluation Functions

From `evaluate.py`:

| Function | Purpose |
|----------|---------|
| `deref(arg, regs, stack_info, size, store)` | Dereference memory address |
| `handle_load(args, type)` | Create load expression with type |
| `make_store(args, type)` | Create store statement |
| `handle_add(left, right)` | Integer addition |
| `handle_sub(left, right)` | Integer subtraction |
| `handle_or(left, right, is_arm)` | Bitwise OR |
| `handle_shift_right(args, signed, arm)` | Right shift (logical or arithmetic) |
| `fold_divmod(expr)` | Recognize and simplify division/modulo patterns |

**Sources:** [m2c/translate.py:137-222](), [m2c/evaluate.py:69-698]()

---

For detailed documentation of specific subsections, see the child pages under this section.

---

