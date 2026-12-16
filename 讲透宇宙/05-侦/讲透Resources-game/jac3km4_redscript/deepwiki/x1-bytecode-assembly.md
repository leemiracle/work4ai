<!-- source: DeepWiki mcp.deepwiki.com · repo jac3km4/redscript · extra page Bytecode Assembly · fetched 2026-11-16 -->

# Bytecode Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/backend/src/assemble.rs](crates/compiler/backend/src/assemble.rs)
- [crates/compiler/backend/src/inputs.rs](crates/compiler/backend/src/inputs.rs)
- [crates/compiler/backend/src/lib.rs](crates/compiler/backend/src/lib.rs)
- [crates/compiler/backend/src/monomorph.rs](crates/compiler/backend/src/monomorph.rs)
- [crates/compiler/frontend/src/ir.rs](crates/compiler/frontend/src/ir.rs)
- [crates/compiler/frontend/src/types.rs](crates/compiler/frontend/src/types.rs)
- [crates/decompiler/src/control_flow.rs](crates/decompiler/src/control_flow.rs)
- [crates/decompiler/src/decompiler.rs](crates/decompiler/src/decompiler.rs)
- [crates/decompiler/src/lib.rs](crates/decompiler/src/lib.rs)
- [crates/io/src/definition.rs](crates/io/src/definition.rs)

</details>



This page documents the bytecode assembly phase of the redscript compiler backend. Bytecode assembly is the final step in the compilation pipeline where the compiler's Intermediate Representation (IR) is translated into binary bytecode instructions that can be executed by the REDengine virtual machine.

For information about the preceding step in the pipeline, see [Monomorphization](4.3.1).

## Overview of Bytecode Assembly

Bytecode assembly takes the compiler's IR (after monomorphization has created concrete types from any templates/generics) and transforms it into a sequence of low-level `Instr` bytecode instructions. The `Assembler` struct manages this process, converting IR constructs into primitive operations that the REDengine virtual machine can directly execute.

**Assembly Pipeline Flow**

```mermaid
flowchart LR
    IRBlock["ir::Block"] --> |"block_builder()"| Assembler
    Assembler --> |"emit(Instr<Label>)"| InstrStream["Vec<Instr<Label>>"]
    InstrStream --> |"into_code()"| BytecodeInstr["Vec<Instr>"]
    BytecodeInstr --> ScriptBundle["ScriptBundle"]
    
    subgraph "Assembler Methods"
        Assembler -->|"assemble_block()"| ControlFlow["JumpIfFalse, Jump, Switch"]
        Assembler -->|"assemble_call()"| CallInstr["InvokeStatic, InvokeVirtual"]
        Assembler -->|"assemble_expr()"| ExprInstr["Local, ObjectField, Assign"]
        Assembler -->|"assemble_const()"| ConstInstr["StringConst, I32Const, EnumConst"]
    end
```

Sources: [crates/compiler/backend/src/assemble.rs:22-44](), [crates/compiler/backend/src/monomorph.rs:370-390]()

## Assembler Component

The `Assembler` struct is the core component responsible for bytecode assembly. It maintains the state needed during the assembly process and provides methods for converting IR constructs to bytecode instructions.

**Assembler Structure and Key Methods**

```mermaid
classDiagram
    class Assembler {
        -code: Vec~Instr~Label~~
        -locals: Vec~(ir::Local, PoolLocalIndex)~
        -params: Vec~(ir::Local, PoolParameterIndex)~
        -captures: Vec~(ir::Local, PoolFieldIndex)~
        -labels: Slab~u32~
        -virtual_offset: u32
        -symbols: &Symbols
        -type_env: &ScopedMap
        -bundle: &mut ScriptBundle
        -monomorph: &mut Monomorphizer
        +new()
        +emit()
        +new_label()
        +mark_label()
        +assemble_block()
        +assemble()
        +assemble_expr()
        +assemble_call()
        +assemble_const()
        +emit_call()
        +emit_intrinsic()
        +into_code()
    }
    
    class block_builder {
        "Builder function for bytecode assembly"
    }
    
    Assembler -- block_builder
```

The `Assembler` manages:
- **Instruction Stream**: `Vec<Instr<Label>>` that accumulates bytecode instructions
- **Variable Mapping**: Maps `ir::Local` to `PoolLocalIndex` and `PoolParameterIndex`
- **Label Resolution**: `Slab<u32>` for forward and backward jumps
- **Type Context**: Access to `Symbols` and type environment for instruction generation

Sources: [crates/compiler/backend/src/assemble.rs:46-60](), [crates/compiler/backend/src/assemble.rs:63-129]()

## Bytecode Assembly Process

The bytecode assembly process starts with the `block_builder` function, which creates an `Assembler` instance and uses it to convert an `ir::Block` into bytecode instructions.

**Assembly Process Flow**

```mermaid
flowchart TD
    Start["block_builder()"] --> CreateAssembler["Assembler::new()"]
    CreateAssembler --> ProcessBlock["assembler.assemble_block()"]
    ProcessBlock --> ProcessStmts["for stmt in block.stmts"]
    ProcessStmts -->|"ir::Stmt::Expr"| AssembleExpr["assemble_expr()"]
    ProcessStmts -->|"ir::Stmt::Block"| NestedBlock["Recursive assemble_block()"]
    ProcessStmts -->|"ir::Stmt::While"| WhileLoop["emit(JumpIfFalse), new_label()"]
    ProcessStmts -->|"ir::Stmt::Branches"| IfElse["emit(JumpIfFalse), mark_label()"]
    ProcessStmts -->|"ir::Stmt::Switch"| SwitchStmt["emit(Switch), SwitchLabel"]
    ProcessStmts -->|"ir::Stmt::Return"| ReturnStmt["emit(Return)"]
    AssembleExpr -->|"ir::Call"| AssembleCall["assemble_call()"]
    AssembleExpr -->|"ir::Const"| AssembleConst["assemble_const()"]
    ProcessBlock --> FinalizeCode["assembler.into_code()"]
    FinalizeCode --> ResolveLabels["Convert Label to Offset"]
    ResolveLabels --> ReturnInstr["Vec<Instr>"]
```

Sources: [crates/compiler/backend/src/assemble.rs:22-44](), [crates/compiler/backend/src/assemble.rs:152-162](), [crates/compiler/backend/src/assemble.rs:163-324]()

### Statement Translation

The `assemble` method processes `ir::Stmt` variants one by one, emitting bytecode instructions for each. The translation maps IR constructs to specific `Instr` types:

| IR Statement Type | Generated Instructions | Assembler Method |
|-------------------|------------------------|------------------|
| `ir::Stmt::Expr` | Expression instructions | `assemble_expr()` |
| `ir::Stmt::Block` | Recursive statement processing | `assemble_block()` |
| `ir::Stmt::While` | `JumpIfFalse`, `Jump`, labels | Direct `emit()` calls |
| `ir::Stmt::Branches` | `JumpIfFalse`, `Jump`, conditional labels | `new_label()`, `mark_label()` |
| `ir::Stmt::Switch` | `Switch`, `SwitchLabel`, `SwitchDefault` | Switch-specific instructions |
| `ir::Stmt::InitArray` | `ArrayResize`, `ArrayElement`, `Assign` | Array construction pattern |
| `ir::Stmt::Break/Continue` | `Jump` to appropriate label | Jump to loop labels |
| `ir::Stmt::Return` | `Return`, optional expression | Return with value handling |

Sources: [crates/compiler/backend/src/assemble.rs:163-324]()

### Expression Translation

The `assemble_expr` method translates `ir::Expr` variants into specific `Instr` bytecode instructions:

| IR Expression Type | Generated Instructions | Key Methods |
|-------------------|------------------------|-------------|
| `ir::Expr::Call` | `InvokeStatic`, `InvokeVirtual`, `ParamEnd` | `assemble_call()` |
| `ir::Expr::Const` | `StringConst`, `I32Const`, `EnumConst`, etc. | `assemble_const()` |
| `ir::Expr::Null` | `Null`, `WeakRefNull` | Direct `emit()` |
| `ir::Expr::NewClass` | `New` | Class instantiation |
| `ir::Expr::NewStruct` | `Construct` | Struct construction |
| `ir::Expr::Field` | `ObjectField`, `StructField` | Field access patterns |
| `ir::Expr::Index` | `ArrayElement`, `StaticArrayElement` | Array indexing |
| `ir::Expr::Conditional` | `Conditional` with label jumps | Ternary operator |
| `ir::Expr::Local` | `Local`, `Param` | Variable references |
| `ir::Expr::DynCast` | `DynamicCast` | Type casting |

Sources: [crates/compiler/backend/src/assemble.rs:326-450]()

## Function Call Translation

The `assemble_call` method generates bytecode for different `ir::Call` variants. Each call type produces specific instruction patterns:

**Call Type Translation Map**

```mermaid
flowchart TD
    IRCall["ir::Call"] --> CallVariant{"Call Variant"}
    CallVariant -->|"ir::Call::FreeFunction"| FreeFuncCall["InvokeStatic or emit_intrinsic()"]
    CallVariant -->|"ir::Call::Static"| StaticCall["InvokeStatic with class context"]
    CallVariant -->|"ir::Call::Instance"| InstanceCall["Context + InvokeVirtual"]
    CallVariant -->|"ir::Call::Closure"| ClosureCall["Context + InvokeVirtual via Call method"]
    
    FreeFuncCall --> IntrinsicCheck{"symbols[function].intrinsic()"}
    IntrinsicCheck -->|"Some(intrinsic)"| EmitIntrinsic["emit_intrinsic()"]
    IntrinsicCheck -->|"None"| RegularFunc["emit_call() with InvokeStatic"]
    
    InstanceCall --> EmitContextInstr["emit(Context)"]
    EmitContextInstr --> ProcessReceiver["assemble_expr(receiver)"]
    ProcessReceiver --> EmitCallInstr["emit_call() with InvokeVirtual"]
    
    ClosureCall --> FindCallMethod["find Call method in closure class"]
    FindCallMethod --> CallMethodInvoke["InvokeVirtual on Call method"]
```

Sources: [crates/compiler/backend/src/assemble.rs:452-596](), [crates/compiler/backend/src/assemble.rs:642-701]()

### Intrinsic Handling

The `emit_intrinsic` method handles `ir::Intrinsic` functions with dedicated bytecode instructions. Intrinsics bypass normal function call overhead:

| Intrinsic Function | Generated Instructions | Usage |
|--------------------|------------------------|-------|
| `Intrinsic::Equals` | `Equals` | Type-specific equality |
| `Intrinsic::NotEquals` | `NotEquals` | Type-specific inequality |
| `Intrinsic::ToString` | `ToString` | String conversion |
| `Intrinsic::ArrayClear` | `ArrayClear` | Array operations |
| `Intrinsic::ArraySize` | `ArraySize` | Array length |
| `Intrinsic::ToVariant` | `ToVariant` | Variant boxing |
| `Intrinsic::FromVariant` | `FromVariant` | Variant unboxing |
| `Intrinsic::AsRef` | `AsRef` | Reference creation |
| `Intrinsic::Deref` | `Deref` | Reference dereferencing |
| `Intrinsic::RefToWeakRef` | `RefToWeakRef` | Reference conversion |
| `Intrinsic::NameOf` | `CNameConst` | Compile-time type names |

Sources: [crates/compiler/backend/src/assemble.rs:703-777](), [crates/compiler/frontend/src/ir.rs:500-575]()

## Control Flow Translation

Control flow structures from `ir::Stmt` are translated into bytecode using the `Label` system and jump instructions.

### Conditional Branches (ir::Stmt::Branches)

**Branch Assembly Pattern**

```mermaid
flowchart TD
    BranchesStmt["ir::Stmt::Branches"] --> CreateNextLabel["next_branch = new_label()"]
    CreateNextLabel --> CreateExitLabel["exit = new_label()"]
    CreateExitLabel --> ProcessBranches["for branch in branches"]
    ProcessBranches --> EmitJumpIfFalse["emit(JumpIfFalse(next_branch))"]
    EmitJumpIfFalse --> AssembleCondition["assemble_expr(branch.condition)"]
    AssembleCondition --> AssembleBlock["assemble_block(branch.block)"]
    AssembleBlock --> EmitJumpExit["emit(Jump(exit))"]
    EmitJumpExit --> MarkNextLabel["mark_label(next_branch)"]
    MarkNextLabel --> UpdateNextLabel["next_branch = new_label()"]
    ProcessBranches --> ProcessDefault["if let Some(default)"]
    ProcessDefault --> MarkExitLabel["mark_label(exit)"]
```

Sources: [crates/compiler/backend/src/assemble.rs:186-204]()

### Switch Statements (ir::Stmt::Switch)

Switch statements generate specialized bytecode instructions for efficient case matching:

**Switch Assembly Pattern**

```mermaid
flowchart TD
    SwitchStmt["ir::Stmt::Switch"] --> CreateEndLabel["end = new_label()"]
    CreateEndLabel --> CreateNextLabel["next_label = new_label()"]
    CreateNextLabel --> EmitSwitchInstr["emit(Switch::new(typ, next_label))"]
    EmitSwitchInstr --> AssembleScrutinee["assemble_expr(scrutinee)"]
    AssembleScrutinee --> ProcessCases["for case in branches"]
    ProcessCases --> MarkCaseLabel["mark_label(next_label)"]
    MarkCaseLabel --> CreateBodyLabel["body_label = new_label()"]
    CreateBodyLabel --> EmitSwitchLabel["emit(SwitchLabel::new(next_label, body_label))"]
    EmitSwitchLabel --> AssembleMatcher["assemble_expr(case.matcher)"]
    AssembleMatcher --> MarkBodyLabel["mark_label(body_label)"]
    MarkBodyLabel --> AssembleCaseBlock["assemble_block(case.block)"]
    ProcessCases --> HandleDefault["if let Some(default)"]
    HandleDefault --> EmitSwitchDefault["emit(SwitchDefault)"]
    EmitSwitchDefault --> MarkEndLabel["mark_label(end)"]
```

Sources: [crates/compiler/backend/src/assemble.rs:205-247]()

## Constant Translation

The `assemble_const` method translates `ir::Const` variants into specific constant instructions based on their type:

| IR Constant Type | Generated Instruction | Bundle Operation |
|------------------|----------------------|------------------|
| `ir::Const::Str` | `StringConst(idx)` | `bundle.strings_mut().add()` |
| `ir::Const::CName` | `CNameConst(idx)` | `bundle.cnames_mut().add()` |
| `ir::Const::ResRef` | `ResourceConst(idx)` | `bundle.resources_mut().add()` |
| `ir::Const::TweakDbId` | `TweakDbIdConst(idx)` | `bundle.tdb_ids_mut().add()` |
| `ir::Const::EnumVariant` | `EnumConst { enum_, value }` | Lookup in enum values |
| `ir::Const::I32(0)` | `I32Zero` | Optimized zero constant |
| `ir::Const::I32(1)` | `I32One` | Optimized one constant |
| `ir::Const::I32(val)` | `I32Const(val)` | Regular integer constant |
| `ir::Const::F32/F64` | `F32Const/F64Const` | Floating-point constants |
| `ir::Const::Bool(true/false)` | `TrueConst/FalseConst` | Boolean constants |

Sources: [crates/compiler/backend/src/assemble.rs:598-640](), [crates/compiler/frontend/src/ir.rs:439-457]()

## Label Management

The `Assembler` maintains a `Slab<u32>` of labels for forward and backward jumps. The label system enables structured control flow generation:

**Label Lifecycle**

```mermaid
flowchart LR
    CreateLabel["new_label()"] --> |"labels.insert(u32::MAX)"| LabelId["Label(idx)"]
    LabelId --> |"emit(Jump(label))"| UseInJump["Jump instructions"]
    LabelId --> |"mark_label(label)"| StoreOffset["labels[idx] = virtual_offset"]
    FinalizeCode["into_code()"] --> |"resolve all labels"| ResolveJumps["Convert Label to Offset"]
    ResolveJumps --> |"map_err(AssembleError::UnresolvedLabel)"| FinalInstr["Vec<Instr>"]
```

**Key Label Methods:**
- `new_label()`: Creates unique `Label` by inserting `u32::MAX` placeholder in `Slab`
- `mark_label()`: Sets `labels[label] = virtual_offset` for current position  
- `into_code()`: Resolves all `Label` references to byte `Offset` values

Sources: [crates/compiler/backend/src/assemble.rs:137-149](), [crates/compiler/backend/src/assemble.rs:780-828]()

## Example of Generated Bytecode

Below is an example of bytecode generated for a string interpolation operation, showing how high-level operations are converted to low-level instructions:

```
// Test;Int32 (f0)
assign
local 0
i32.const 1990
assign
local 1
string.const 0
return
invoke.static j212 l5 f1 0000000000000011
as_ref 0
invoke.static j173 l5 f1 0000000000000011
as_ref 0
invoke.static j96 l5 f1 0000000000000011
as_ref 0
invoke.static j57 l5 f1 0000000000000011
as_ref 0
string.const 1
as_ref 0
to_string 0
local 1
param.end
as_ref 0
string.const 2
param.end
```

Sources: [crates/compiler/backend/tests/snapshots/bytecode__bytecode@string-interp.reds.snap:7-41]()

## Bytecode Instruction Finalization

The final step in bytecode generation is to convert from the internal representation with labels to the final bytecode with resolved offsets. This happens in the `into_code` method, which:

1. Resolves all label references to actual byte offsets
2. Converts from the internal `Instr<Label>` format to the final `Instr` format
3. Handles any necessary alignment or padding

Sources: [crates/compiler/backend/src/assemble.rs:780-828]()

## Integration with the Compilation Pipeline

Bytecode generation integrates with the rest of the compilation pipeline through the `Monomorphizer`:

```mermaid
sequenceDiagram
    participant IR as "IR Code"
    participant Mono as "Monomorphizer"
    participant Assembly as "Assembly"
    participant BG as "Bytecode Generation"
    participant Bundle as "Script Bundle"
    
    IR ->> Mono: Generate concrete types
    Mono ->> Assembly: Prepare for assembly
    Assembly ->> BG: assemble_block()
    BG ->> Bundle: Add bytecode to function
    Bundle ->> Mono: Update bundle
```

The `Monomorphizer` orchestrates the bytecode generation process within its `function_body` method, which is called during various stages of compilation like processing methods, free functions, and closure bodies.

Sources: [crates/compiler/backend/src/monomorph.rs:370-383](), [crates/compiler/backend/src/monomorph.rs:95-161]()

---

