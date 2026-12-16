<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · extra page Bytecode Compiler · fetched 2026-11-25 -->

# Bytecode Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/monty/src/bytecode/builder.rs](crates/monty/src/bytecode/builder.rs)
- [crates/monty/src/bytecode/code/location_table.rs](crates/monty/src/bytecode/code/location_table.rs)
- [crates/monty/src/bytecode/code/mod.rs](crates/monty/src/bytecode/code/mod.rs)
- [crates/monty/src/bytecode/compiler.rs](crates/monty/src/bytecode/compiler.rs)
- [crates/monty/src/bytecode/mod.rs](crates/monty/src/bytecode/mod.rs)
- [crates/monty/src/bytecode/op.rs](crates/monty/src/bytecode/op.rs)
- [crates/monty/src/expressions.rs](crates/monty/src/expressions.rs)
- [crates/monty/src/parse.rs](crates/monty/src/parse.rs)
- [crates/monty/src/prepare.rs](crates/monty/src/prepare.rs)
- [crates/monty/tests/fixtures/location_table_v1.bin](crates/monty/tests/fixtures/location_table_v1.bin)
- [crates/monty/tests/parse_errors.rs](crates/monty/tests/parse_errors.rs)
- [crates/monty/tests/unit/location_table.rs](crates/monty/tests/unit/location_table.rs)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

The Bytecode Compiler is responsible for transforming the prepared AST (output from the [Name Resolution and Preparation](3.2.2) phase) into executable bytecode instructions suitable for the Monty VM. It generates immutable `Code` objects comprising the bytecode stream, constant pools, exception handler tables, and source location metadata used for generating tracebacks.

The compiler fully respects Python semantics for variable scoping, expression evaluation order, control flow, and closure creation. It also enforces limits stemming from the underlying bytecode encoding, performs recursive compilation of nested functions and lambdas, and supports exception handling structures like `try-except-finally`.

This phase is the final compilation step before execution; see [Virtual Machine](3.3.1) for runtime details.

Sources: `[crates/monty/src/bytecode/compiler.rs:1-10]()`

---

## Architecture Overview

The compiler comprises three tightly coupled components:

- **`Compiler`** — The main state machine that recursively traverses prepared AST nodes (types `PreparedNode`, `Expr`), manages compilation contexts (e.g. modules, functions), tracks control flow and exception handlers, and calls into `CodeBuilder` to emit opcodes.
- **`CodeBuilder`** — An encoder that constructs raw bytecode streams, emits operands, handles forward jumps via patching, maintains constant pools, source location tables, and exception metadata.
- **`Code`** — The final immutable code object for a module or function, containing bytecode vector, constants, location entries, exception table, the number of locals, max stack size, and local variable names.

### Compiler Data Flow and Components (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ASTInput["Prepared AST Nodes"] --> CompilerProc["Bytecode Compiler Process"]
        CompilerProc --> EmitBytecode["Bytecode & Metadata Generation"]
    end

    subgraph "CodeEntitySpace"
        ASTInput -.-> PreparedNode["PreparedNode / Expr crates/monty/src/expressions.rs"]
        CompilerProc -.-> CompilerStruct["crate::bytecode::Compiler crates/monty/src/bytecode/compiler.rs"]
        CompilerStruct --> CodeBuilderStruct["crate::bytecode::CodeBuilder crates/monty/src/bytecode/builder.rs"]
        CodeBuilderStruct --> CodeStruct["crate::bytecode::Code crates/monty/src/bytecode/code/mod.rs"]
        EmitBytecode -.-> CodeStruct
    end
```

| Component    | Purpose                                                             | Key Fields/Concepts                                 |
|--------------|---------------------------------------------------------------------|----------------------------------------------------|
| `Compiler`   | AST traversal, semantic analysis, context tracking                  | `code: CodeBuilder`, `functions: Vec<Function>`, control-flow stacks (loops/finally) |
| `CodeBuilder`| Opcode and operand emission, jump patching, constants, locations    | `bytecode: Vec<u8>`, `constants: Vec<Value>`, `location_table`, `max_stack_depth` |
| `Code`       | Immutable compiled representation of bytecode with metadata         | Bytecode slice, constant pool, exception table, local variable names, stack size |

Sources: `[crates/monty/src/bytecode/compiler.rs:41-75](), [crates/monty/src/bytecode/builder.rs:13-66](), [crates/monty/src/bytecode/code/mod.rs:9-136]()`

---

## Compilation Entry Points

Compilation starts from either module-level code or function bodies.

```mermaid
graph LR
    subgraph "Entry Points"
        MOD["compile_module(nodes, interns, num_locals)"]
        FUNC["compile_function_body(body, interns, functions, num_locals, cell_base)"]
    end
    
    subgraph "Common Path"
        BLOCK["compile_block(statements)"]
        STMT["compile_stmt(statement)"]
        EXPR["compile_expr(expression)"]
    end
    
    subgraph "Recursion"
        FUNCDEF["compile_function_def(PreparedFunctionDef)"]
        LAMBDA["compile_lambda(expression)"]
    end
    
    MOD --> BLOCK --> STMT --> EXPR
    FUNC --> BLOCK
    STMT --> FUNCDEF
    EXPR --> LAMBDA
    
    FUNCDEF -.recursive call to.-> FUNC
    LAMBDA -.recursive call to.-> FUNC
```

- **Module Compilation (`compile_module`)** compiles top-level statements sequentially into a module `Code` object. It implicitly returns `None` or the last expression's value in REPL mode.
- **Function Compilation (`compile_function_body`)** compiles function code and nested functions, handling closure cell indexing using `cell_base`.
- The compiler recurses on nested function definitions (`PreparedFunctionDef`) and lambda expressions, compiling each as separate `Code` objects and emitting `MakeFunction` or `MakeClosure` ops.

Sources: `[crates/monty/src/bytecode/compiler.rs:179-231]()`

---

## Statement Compilation

The compiler dispatches on the `PreparedNode` variants to compile each statement type with appropriate bytecode sequences.

```mermaid
graph TB
    subgraph "Control Flow Statements"
        IF["Node::If → compile_if()"]
        FOR["Node::For → compile_for()"]
        WHILE["Node::While → compile_while()"]
        TRY["Node::Try → compile_try()"]
        BREAK["Node::Break → emit Jump to loop exit"]
        CONTINUE["Node::Continue → emit Jump to loop start"]
    end
    
    subgraph "Value Statements"
        EXPR["Node::Expr → compile_expr() + Pop"]
        RETURN["Node::Return → compile_expr() + ReturnValue"]
        ASSIGN["Node::Assign → compile_expr() + compile_store()"]
        OPASSIGN["Node::OpAssign → load + binary op + store"]
    end
    
    subgraph "Definitions"
        FUNCDEF["Node::FunctionDef → compile_function_def()"]
        IMPORT["Node::Import → emit LoadModule + store"]
    end
    
    subgraph "No-ops"
        PASS["Node::Pass → no op"]
        GLOBAL["Node::Global → no op"]
    end
```

### Assignment Bytecode Patterns

| Assignment Variant         | Bytecode Sequence                                            | Example            |
|---------------------------|--------------------------------------------------------------|--------------------|
| Simple assignment          | `compile_expr(value)` + `compile_store(target)`              | `x = 5`            |
| Operator assignment        | `compile_name(target)` + `compile_expr(value)` + `InplaceOp` + `compile_store(target)` | `x += 3`            |
| Tuple unpacking assignment | `compile_expr(iterable)` + `UnpackSequence(count)` + store each target | `a, b = (1, 2)`     |
| Subscript assignment       | `compile_expr(value)` + `compile_name(target)` + `compile_expr(index)` + `StoreSubscr` | `lst[0] = 5`        |
| Attribute assignment       | `compile_expr(value)` + `compile_expr(object)` + `StoreAttr(name_id)` | `obj.x = 5`         |

Sources: `[crates/monty/src/bytecode/compiler.rs:238-394]()`

---

## Expression Compilation

Expressions compile into a sequence of bytecode instructions that leave exactly one value on the stack (the value of the expression).

```mermaid
graph TB
    subgraph "Literal Expressions"
        LIT["Expr::Literal → LoadNone/LoadTrue/LoadFalse/LoadSmallInt/LoadConst"]
    end
    
    subgraph "Variable Access"
        NAME["Expr::Name → LoadLocal/LoadGlobal/LoadCell"]
        BUILTIN["Expr::Builtin → LoadConst(Value::Builtin)"]
    end
    
    subgraph "Binary Operations"
        OP["Expr::Op → compile left + compile right + BinaryOp"]
        CMP["Expr::CmpOp → compile left + compile right + Compare"]
        CHAIN["Expr::ChainCmp → compile chained comparisons"]
    end
    
    subgraph "Unary Operations"
        NOT["Expr::Not → compile operand + UnaryNot"]
        NEG["Expr::UnaryMinus → compile operand + UnaryNeg"]
        POS["Expr::UnaryPlus → compile operand + UnaryPos"]
        INV["Expr::UnaryInvert → compile operand + UnaryInvert"]
    end
    
    subgraph "Collection Literals"
        LIST["Expr::List → compile items + BuildList(count)"]
        TUPLE["Expr::Tuple → compile items + BuildTuple(count)"]
        DICT["Expr::Dict → compile pairs + BuildDict(count)"]
        SET["Expr::Set → compile items + BuildSet(count)"]
    end
    
    subgraph "Access Operations"
        SUBSCR["Expr::Subscript → compile object + compile index + BinarySubscr"]
        ATTR["Expr::AttrGet → compile object + LoadAttr(name_id)"]
    end
    
    subgraph "Function Calls"
        CALL["Expr::Call → compile_call()"]
        ATTRCALL["Expr::AttrCall → compile object + compile method call"]
        INDIRECT["Expr::IndirectCall → compile callable + compile call arguments"]
    end
```

**Order of Evaluation:**

- Left operand of binary ops is compiled first (closer to stack bottom), right operand second (top of stack).
- For calls, the callable is compiled first, then positional arguments left-to-right, then keyword arguments.
- After all args, call opcode is emitted with argument counts.

Sources: `[crates/monty/src/bytecode/compiler.rs:619-833]()`

---

## Bytecode Emission and CodeBuilder

The `CodeBuilder` emits raw bytecode corresponding to Monty VM `Opcode`s, managing operands, jump targets, and tracking the maximum operand stack size.

### CodeBuilder Architecture and Emission (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CompileActions["Instruction Emission Methods"] --> BytecodeStream["Raw Bytecode Stream"]
        CompileActions --> ConstantManagement["Constant Pool"]
        CompileActions --> MetadataTracking["Location & Exception Tables"]
    end

    subgraph "CodeEntitySpace"
        CompileActions -.-> CB["CodeBuilder crates/monty/src/bytecode/builder.rs"]
        CB --> EmitMethod["CodeBuilder::emit / emit_u8 / emit_u16"]
        CB --> ConstField["CodeBuilder::constants"]
        CB --> LocTableField["CodeBuilder::location_table"]
        CB --> ExcTableField["CodeBuilder::exception_table"]
        EmitMethod -.-> RawBytes["CodeBuilder::bytecode: Vec<u8>"]
    end
```

### Operand Encoding

Monty's bytecode uses variable-width operands:

| Operand Format | Examples                         | Notes                           |
|----------------|--------------------------------|--------------------------------|
| None           | `Pop`, `LoadNone`               | Single-byte opcode              |
| u8             | `LoadLocal`, `StoreLocal`       | For slots ≤ 255                |
| u16            | `LoadConst`, `Jump`             | Little-endian 2-byte operands  |
| u8+u8          | `CallFunctionKw`                | Positional count + kw count    |
| u16+u8         | `MakeFunction` (`func_id`, defaults count) | 2-byte function index + defaults count |
| u16+u8+u8      | `MakeClosure`                   | Function index + defaults + cell counts |

### Methods

```mermaid
graph TB
    EMIT["emit(op) - no operand"]
    U8["emit_u8(op, val) - 1 byte operand"]
    I8["emit_i8(op, val) - signed 1 byte operand"]
    U16["emit_u16(op, val) - 2 byte operand"]
    U8U8["emit_u8_u8(op, val1, val2) - 2 bytes operand"]
    U16U8["emit_u16_u8(op, val1, val2) - 3 bytes operand"]
    U16U8U8["emit_u16_u8_u8(op, val1, val2, val3) - 4 bytes operand"]
    
    SPECIAL["Specialized emitters"]
    LOADLOCAL["emit_load_local(slot) - uses LoadLocal0..3 specialized opcodes for common locals"]
    STORELOCAL["emit_store_local(slot)"]
    CALLBUILTIN["emit_call_builtin_function(id, argc)"]
    CALLTYPE["emit_call_builtin_type(id, argc)"]
    CALLFNKW["emit_call_function_kw(pos_count, kw_name_ids)"]
    CALLATTRKW["emit_call_attr_kw(attr_name_id, pos_count, kw_name_ids)"]
    
    EMIT --> U8 --> I8 --> U16 --> U8U8 --> U16U8 --> U16U8U8
    SPECIAL --> LOADLOCAL
    SPECIAL --> STORELOCAL
    SPECIAL --> CALLBUILTIN
    SPECIAL --> CALLTYPE
    SPECIAL --> CALLFNKW
    SPECIAL --> CALLATTRKW
```

### Example Opcode Emission

```rust
builder.emit(Opcode::LoadNone)?;
builder.emit_u8(Opcode::LoadLocal, 5)?;
builder.emit_u16(Opcode::LoadConst, const_idx)?;
builder.emit_u8_u8(Opcode::UnpackEx, before, after)?;
builder.emit_u16_u8(Opcode::MakeFunction, func_idx, defaults_count)?;
builder.emit_u16_u8_u8(Opcode::MakeClosure, func_idx, defaults_count, cell_count)?;
```

Sources: `[crates/monty/src/bytecode/builder.rs:14-142](), [crates/monty/src/bytecode/op.rs:69-288]()`

---

## Jump Patching Mechanism

Python control flow requires jumps to code locations not yet emitted when the jump instruction is generated. Monty handles this with a two-phase jump emission and patching process.

### Jump Emission and Patching

```mermaid
graph TB
    FORWARD_JUMP["emit_jump(JumpIfFalse) → JumpLabel"]
    PLACEHOLDER["Placeholder operand bytes reserved (0x0000)"]
    BODY_CODE["emit jump target code"]
    PATCH["patch_jump(JumpLabel) writes actual offset"]
    
    FORWARD_JUMP --> PLACEHOLDER --> BODY_CODE
    PATCH -.writes to placeholder bytes.-|> PLACEHOLDER
```

- `emit_jump` emits a jump opcode with a dummy 2-byte operand (offset 0).
- Returns a `JumpLabel` holding the jump target offset placeholder.
- After the target code is emitted, `patch_jump` calculates relative offset and writes it back.
- Offsets are relative to the byte following the jump (opcode + 2 bytes), signed i16.

### Relative Offset Calculation

- Offset range: -32768 to +32767
- `offset = target_pos - jump_pos - 3` (3 bytes = opcode + u16 operand length)
- Forward jumps have positive offsets; backward jumps (e.g., loops) have negative offsets.

Sources: `[crates/monty/src/bytecode/builder.rs:261-337](), [crates/monty/src/bytecode/compiler.rs:84-141]()`

---

## Try-Except-Finally Compilation

Monty supports Python's rich exception handling with nested try blocks, multiple except handlers, else blocks, and finally clauses.

### Exception Handler Table Construction

```mermaid
graph TB
    TRY_BLOCK["Record try_start offset"]
    FINALLY_PUSH["If finally present, push FinallyTarget for pending jumps"]
    TRY_BODY["compile try body statements"]
    JUMP_AFTER["emit Jump to skip handlers on normal flow"]
    TRY_END["record try_end offset"]
    
    HANDLERS_START["for each except handler:"]
    HANDLER_START["record handler_start offset"]
    STORE_VAR["emit StoreLocal for 'as' variable if present"]
    HANDLER_BODY["compile handler body statements"]
    CLEAR_EXC["emit ClearException instruction"]
    
    EXC_ENTRY["Create ExceptionEntry with try and handler offsets"]
    
    TRY_BLOCK --> FINALLY_PUSH --> TRY_BODY --> JUMP_AFTER --> TRY_END
    HANDLERS_START --> HANDLER_START --> STORE_VAR --> HANDLER_BODY --> CLEAR_EXC --> EXC_ENTRY
    
    EXC_ENTRY -.added to exception table.->
```

- Exception handlers are stored as `ExceptionEntry` records mapping try ranges to handler code.
- `FinallyTarget` tracks jumps (`return`, `break`, `continue`) that must execute finally blocks before continuing control flow.
- The compiler maintains stack and depth information to support nested exception handling and control flow within finally blocks.

Sources: `[crates/monty/src/bytecode/compiler.rs:1304-1635](), [crates/monty/src/bytecode/builder.rs:45-46]()`

---

## Function and Closure Compilation

Functions, including nested and lambda functions, are compiled into their own `Code` objects by recursively invoking the compiler on their bodies.

### Closure Compilation Workflow

```mermaid
graph TB
    FUNC_DEF["Encounter PreparedFunctionDef"]
    NEW_COMPILER["Create new Compiler instance"]
    COMPILE_BODY["compile_function_body() → Code + nested Functions"]
    CREATE_FUNC_STRUCT["Create Function struct with function id"]
    FREEVARS_LOAD["For each free variable: emit_load_local(cell)"]
    EMIT_MAKE["Emit MakeFunction or MakeClosure opcode"]
    
    FUNC_DEF --> NEW_COMPILER --> COMPILE_BODY --> CREATE_FUNC_STRUCT --> EMIT_MAKE
    FREEVARS_LOAD --> EMIT_MAKE
```

- `cell_base` offset is used to translate namespace slots to closure cell indices.
- If the function has free variables or captures closures, a `MakeClosure` opcode is emitted with the count of captured variables.
- Otherwise, `MakeFunction` is emitted.
- The compiled function index is encoded as a `u16` operand.

Sources: `[crates/monty/src/bytecode/compiler.rs:396-476](), [crates/monty/src/bytecode/compiler.rs:478-555](), [crates/monty/src/bytecode/compiler.rs:166-171]()`

---

## Stack Depth Tracking

The compiler tracks the operand stack depth to pre-allocate the VM operand stack efficiently.

| Opcode           | Stack Effect Description                  | Effect on Stack Depth                   |
|------------------|------------------------------------------|---------------------------------------|
| `LoadNone`       | Pushes None                               | +1                                    |
| `Pop`            | Removes top of stack                      | -1                                    |
| `BinaryAdd`      | Pops two operands, pushes result          | -1 (pop 2, push 1)                    |
| `BuildList(n)`   | Pops n elements, pushes list              | 1 - n                                |
| `CallFunction(n)`| Pops callable + n arguments, pushes result | -n                                  |

- `CodeBuilder` maintains a `current_stack_depth` that increments/decrements per opcode semantics.
- `max_stack_depth` records the maximum depth encountered during compilation.
- Upon emitting an opcode, the stack depth is updated accordingly.

Sources: `[crates/monty/src/bytecode/builder.rs:56-59](), [crates/monty/src/bytecode/builder.rs:424-432]()`

---

## Location Tracking for Tracebacks

To produce Python-style tracebacks with line information and caret highlighting of source expressions, the compiler integrates source location tracking.

```mermaid
graph TB
    SET_LOCATION["set_location(range, focus) before emitting opcode"]
    EMIT_OPCODE["emit opcode"]
    RECORD_LOCATION["create LocationEntry(bytecode_offset, range, focus)"]
    APPEND_TABLE["append LocationEntry to location_table"]
    
    SET_LOCATION --> EMIT_OPCODE --> RECORD_LOCATION --> APPEND_TABLE
```

- Before emitting bytecode for a source construct, `set_location` establishes the source position.
- The emitted instruction's bytecode offset is recorded alongside the position and optional focused subrange (caret position).
- The location table in the `Code` object maps bytecode offsets to source locations, facilitating traceback generation at runtime.

Sources: `[crates/monty/src/bytecode/builder.rs:82-85](), [crates/monty/src/bytecode/builder.rs:453-459](), [crates/monty/src/bytecode/code.rs:181-196]()`

---

## Compilation Limits

The bytecode format imposes limits enforced by the compiler to avoid invalid or unrepresentable programs:

| Limit                        | Reason/Encoding                                          | Reported Error / Behavior                    |
|------------------------------|---------------------------------------------------------|----------------------------------------------|
| **Maximum call arguments: 255**       | Call bytecode operand for argument count is u8           | Compile error: "more than 255 call arguments" |
| **Maximum unpacking targets: 255**    | `UnpackSequence` uses u8 operand                         | "too many targets in tuple unpacking"        |
| **Maximum closure cells: 255**        | `MakeClosure` operand u8 for closure variable count       | "more than 255 closure variables"             |
| **Maximum local variables: 65535**    | Local variable indexes encoded as u16 in `LoadLocalW`      | Compile error: "uses too many distinct names" |
| **Jump offset range: ±32767**         | Jump operands are 16-bit signed integers                   | Panic or compile error if code exceeds       |

These limits originate from the compact operand encoding design to balance bytecode size and VM implementation complexity.

Sources: `[crates/monty/src/bytecode/compiler.rs:41-75](), [crates/monty/src/bytecode/builder.rs:410-415]()`

---

# Summary

The Monty Bytecode Compiler transforms the prepared AST into an efficient, compact bytecode representation executable by the Monty VM. Recursive compilation of nested functions, closure capture, and complex control flow structures like `try-except-finally` are supported. The compiler manages operand stack depth, jump offsets, source location tracking, and enforces format constraints for correctness.

This comprehensive design enables a robust Python sandbox interpreter with near-CPython semantics and well-structured bytecode generation.

Sources: 
- `[crates/monty/src/bytecode/compiler.rs:1-231]()`
- `[crates/monty/src/bytecode/builder.rs:13-142]()`
- `[crates/monty/src/bytecode/code.rs:9-136]()`
- `[crates/monty/src/bytecode/op.rs:69-288]()`

---

