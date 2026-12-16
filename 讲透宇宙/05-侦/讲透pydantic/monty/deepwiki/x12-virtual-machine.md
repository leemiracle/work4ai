<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · extra page Virtual Machine · fetched 2026-11-25 -->

# Virtual Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/monty/src/bytecode/vm/binary.rs](crates/monty/src/bytecode/vm/binary.rs)
- [crates/monty/src/bytecode/vm/call.rs](crates/monty/src/bytecode/vm/call.rs)
- [crates/monty/src/bytecode/vm/collections.rs](crates/monty/src/bytecode/vm/collections.rs)
- [crates/monty/src/bytecode/vm/compare.rs](crates/monty/src/bytecode/vm/compare.rs)
- [crates/monty/src/bytecode/vm/mod.rs](crates/monty/src/bytecode/vm/mod.rs)
- [crates/monty/src/heap_data.rs](crates/monty/src/heap_data.rs)
- [crates/monty/src/types/iter.rs](crates/monty/src/types/iter.rs)
- [crates/monty/src/types/py_trait.rs](crates/monty/src/types/py_trait.rs)
- [crates/monty/src/value.rs](crates/monty/src/value.rs)

</details>



This page details the architecture and implementation of Monty's stack-based bytecode virtual machine (VM). It covers the core dispatch loop, `CallFrame` and operand stack management, `FrameExit` suspension points, and the execution mechanics for binary, comparison, and collection opcodes.

For information on how source code is compiled into bytecode, see the Bytecode Compiler [crates/monty/src/bytecode/op.rs:1-10](). For details on value representations and the heap arena, see Value System [crates/monty/src/value.rs:42-112]() and Memory Management [crates/monty/src/heap_data.rs:35-144]().

---

## VM Structure and Core State

The execution environment is encapsulated by the `VM` struct, which manages the operand stack, call stack, heap arena, namespaces, and execution context.

### VM Fields

| Field Name | Type | Responsibility |
|------------|------|----------------|
| `stack` | `Vec<Value>` | Operand stack for computational values and expressions [crates/monty/src/bytecode/vm/mod.rs:476-476]() |
| `frames` | `Vec<CallFrame<'a>>` | Call stack tracking active function frames and instruction pointers [crates/monty/src/bytecode/vm/mod.rs:478-478]() |
| `heap` | `&'a mut Heap<T>` | Reference-counted heap holding mutable and immutable Python objects [crates/monty/src/bytecode/vm/mod.rs:480-480]() |
| `namespaces` | `&'a mut Namespaces` | Scope table mapping variable names to storage slots [crates/monty/src/bytecode/vm/mod.rs:482-482]() |
| `interns` | `&'a Interns` | Interned strings, bytes, and function identifiers [crates/monty/src/bytecode/vm/mod.rs:484-484]() |
| `print_writer` | `&'a mut PrintWriter<'p>` | Buffered output destination for Python print statements [crates/monty/src/bytecode/vm/mod.rs:486-486]() |
| `exception_stack` | `Vec<Value>` | Stack tracking active try/except blocks and exception handlers [crates/monty/src/bytecode/vm/mod.rs:488-488]() |
| `instruction_ip` | `usize` | Current instruction pointer of the active frame [crates/monty/src/bytecode/vm/mod.rs:493-493]() |

### Diagram: VM Component Architecture
```mermaid
graph TD
    subgraph "VirtualMachineSpace"
    VM["VM<'a, 'p, T>"] --> Stack["stack: Vec<Value>"]
    VM --> Frames["frames: Vec<CallFrame<'a>>"]
    VM --> Heap["heap: &mut Heap<T>"]
    VM --> Namespaces["namespaces: &mut Namespaces"]
    VM --> Interns["interns: &Interns"]
    VM --> ExceptionStack["exception_stack: Vec<Value>"]
    end
```
Sources: [crates/monty/src/bytecode/vm/mod.rs:473-523]()

---

## CallFrame Lifecycle and Stack Management

Each function invocation or module entry pushes a `CallFrame` onto the VM call stack. The frame maintains the base offset into the operand stack, local variable storage pointers, and instruction pointer (`ip`).

### Diagram: CallFrame Lifecycle
```mermaid
sequenceDiagram
    participant VM as "VM::run"
    participant Call as "Call Opcode"
    participant FrameStack as "frames: Vec<CallFrame>"

    Call->>FrameStack: "Push CallFrame::new_function()"
    VM->>VM: "reload_cache!(self, cached_frame)"
    VM->>VM: "Execute instructions using cached IP/Code"
    VM->>FrameStack: "Pop CallFrame on return"
    Call->>VM: "Push return value onto operand stack"
```
Sources: [crates/monty/src/bytecode/vm/mod.rs:288-351](), [crates/monty/src/bytecode/vm/call.rs:709-800]()

---

## Dispatch Loop and FrameExit Suspension Points

The core execution engine runs inside `VM::run()`, executing opcodes sequentially until a return, exception, or suspension point is reached. Suspension points are represented by `FrameExit` variants, which allow the host environment to perform I/O, execute external functions, or resolve asynchronous futures.

### Key `FrameExit` Variants
- `FrameExit::Return(Value)` — Execution completed normally with a result [crates/monty/src/bytecode/vm/mod.rs:177-177]().
- `FrameExit::ExternalCall { function_name, args }` — Paused for an external host function invocation [crates/monty/src/bytecode/vm/mod.rs:184-188]().
- `FrameExit::OsCall(OsFunctionCall)` — Yielded an OS operation for sandboxed dispatch [crates/monty/src/bytecode/vm/call.rs:57-57]().

### Diagram: Dispatch and Suspension Flow
```mermaid
graph TD
    Dispatch["VM::run() Dispatch Loop"] --> Fetch["Fetch Opcode"]
    Fetch --> Exec["Execute Instruction"]
    Exec --> CheckState{"Suspension or Return?"}
    CheckState -->|Normal| Dispatch
    CheckState -->|ExternalCall| YieldHost["Return FrameExit::ExternalCall"]
    CheckState -->|OsCall| YieldOS["Return FrameExit::OsCall"]
    YieldHost --> Resume["Host calls VM::resume()"]
    YieldOS --> Resume
    Resume --> Dispatch
```
Sources: [crates/monty/src/bytecode/vm/mod.rs:175-281](), [crates/monty/src/bytecode/vm/mod.rs:750-780]()

---

## Binary, Comparison, and Collection Opcodes

The VM dispatches specialized helper methods for collections, arithmetic, and comparisons, interfacing directly with Monty's `PyTrait` value protocols.

### Collection Operations
Collections are constructed directly from operand stack slices via helper routines:
- `build_list(count)` pops elements and allocates a `List` on the heap [crates/monty/src/bytecode/vm/collections.rs:19-24]().
- `build_tuple(count)` allocates a tuple, leveraging inline optimizations for small sizes [crates/monty/src/bytecode/vm/collections.rs:30-34]().
- `build_dict(count)` consumes key-value pairs, managing insertion collisions and drop guards [crates/monty/src/bytecode/vm/collections.rs:41-66]().

### Arithmetic and Binary Operations
Binary operations evaluate operands with automatic cleanup via guards:
- Unary operators (`-`, `+`, `~`) use `unary_op` and `PyTrait` methods [crates/monty/src/bytecode/vm/binary.rs:14-27]().
- Binary arithmetic (`+`, `-`, `*`, `/`) delegates to trait implementations like `py_add` and `py_sub` [crates/monty/src/bytecode/vm/binary.rs:30-62]().
- In-place operators (`+=`, `*=`) attempt mutable updates to preserve object identity when supported [crates/monty/src/bytecode/vm/binary.rs:45-47]().

### Comparison Operations
Comparisons evaluate rich equality and ordering semantics while handling floating-point `NaN` values and incomparable types correctly via `CmpOrder` [crates/monty/src/bytecode/vm/compare.rs:16-105]().

Sources: [crates/monty/src/bytecode/vm/collections.rs:1-167](), [crates/monty/src/bytecode/vm/binary.rs:1-187](), [crates/monty/src/bytecode/vm/compare.rs:1-124]()

---

## Mapping Natural Language Concepts to Code Entities

To bridge high-level architectural concepts to concrete codebase symbols, the following mappings associate VM subsystems with their implementing modules and structs.

### Diagram: System-to-Code Mapping 1
```mermaid
graph LR
    ConceptVM["Virtual Machine Loop"] --> CodeVM["VM struct in crates/monty/src/bytecode/vm/mod.rs"]
    ConceptCall["Function Calls"] --> CodeCall["CallResult in crates/monty/src/bytecode/vm/call.rs"]
    ConceptAsync["Task Scheduler"] --> CodeAsync["Scheduler in crates/monty/src/bytecode/vm/scheduler.rs"]
```
Sources: [crates/monty/src/bytecode/vm/mod.rs:1-523](), [crates/monty/src/bytecode/vm/call.rs:35-110]()

### Diagram: System-to-Code Mapping 2
```mermaid
graph LR
    ConceptCollections["Collection Builders"] --> CodeCol["build_list & build_dict in crates/monty/src/bytecode/vm/collections.rs"]
    ConceptBinary["Binary Operations"] --> CodeBin["binary_add & unary_neg in crates/monty/src/bytecode/vm/binary.rs"]
    ConceptCompare["Comparisons"] --> CodeCmp["cmp_values & compare_eq in crates/monty/src/bytecode/vm/compare.rs"]
```
Sources: [crates/monty/src/bytecode/vm/collections.rs:1-167](), [crates/monty/src/bytecode/vm/binary.rs:1-187](), [crates/monty/src/bytecode/vm/compare.rs:1-124]()

---

