<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · extra page Call Dispatch · fetched 2026-11-25 -->

# Call Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/monty-python/tests/test_inputs.py](crates/monty-python/tests/test_inputs.py)
- [crates/monty/src/bytecode/vm/call.rs](crates/monty/src/bytecode/vm/call.rs)
- [crates/monty/src/bytecode/vm/mod.rs](crates/monty/src/bytecode/vm/mod.rs)
- [crates/monty/src/function.rs](crates/monty/src/function.rs)
- [crates/monty/src/heap_data.rs](crates/monty/src/heap_data.rs)
- [crates/monty/src/types/py_trait.rs](crates/monty/src/types/py_trait.rs)
- [crates/monty/src/value.rs](crates/monty/src/value.rs)
- [crates/monty/test_cases/function__ops.py](crates/monty/test_cases/function__ops.py)
- [crates/monty/tests/inputs.rs](crates/monty/tests/inputs.rs)
- [crates/monty/tests/main.rs](crates/monty/tests/main.rs)
- [crates/monty/tests/name_lookup.rs](crates/monty/tests/name_lookup.rs)

</details>



Call dispatch is the mechanism by which function, method, and constructor calls are routed to their appropriate implementations within Monty. This encompasses dispatching built-in functions, user-defined functions (`def`), closures, external/host functions, OS operations, and object methods.

The dispatch system determines whether a call completes synchronously (returning a `Value`), pushes a new call frame (`CallFrame`) onto the virtual machine stack, or suspends execution to yield a `FrameExit` back to the host environment.

Sources: [crates/monty/src/bytecode/vm/call.rs:1-110]()

---

## Callable Value Types and Primary Dispatch

Monty's central dispatch entry point for invocation is `VM::call_function`, which inspects the `Value` enum variant [crates/monty/src/value.rs:50-112]() and routes execution accordingly:

| Value Variant | Description | Dispatch Target / Handling | Result Type |
| ------------- | ----------- | -------------------------- | ----------- |
| `Value::Builtin(Builtins)` | Interpreter-native builtins & types | `Builtins::call` | `CallResult::Value` |
| `Value::ModuleFunction(ModuleFunctions)` | Built-in module function | Module function dispatch | `CallResult::Value` or `CallResult::OsCall` |
| `Value::DefFunction(FunctionId)` | User-defined function | `VM::call_def_function` | `CallResult::FramePushed` |
| `Value::Ref(HeapId)` | Heap-allocated object (closures, defaults, etc.) | `VM::call_heap_callable` | Varies (`CallResult`) |

Heap objects referenced via `Value::Ref(HeapId)` are further resolved in `VM::call_heap_callable` against the heap storage managed by `Heap` [crates/monty/src/heap_data.rs:35-144]().

### Diagram: Value Variants to Dispatch Logic

```mermaid
flowchart TB
    subgraph "ValueVariants [crates/monty/src/value.rs]"
        VBuiltin["Value::Builtin"]
        VModuleFn["Value::ModuleFunction"]
        VDefFn["Value::DefFunction"]
        VRef["Value::Ref"]
    end

    subgraph "HeapDataVariants [crates/monty/src/heap_data.rs]"
        HClosure["HeapData::Closure"]
        HFnDefaults["HeapData::FunctionDefaults"]
        HCoroutine["HeapData::Coroutine"]
    end

    subgraph "VMDispatch [crates/monty/src/bytecode/vm/call.rs]"
        CallFunction["VM::call_function"]
        HeapCall["VM::call_heap_callable"]
        DefCall["VM::call_def_function"]
    end

    VBuiltin --> CallFunction
    VModuleFn --> CallFunction
    VDefFn --> CallFunction
    VRef --> CallFunction

    CallFunction -->|For Value::Ref| HeapCall
    CallFunction -->|For Value::DefFunction| DefCall

    HeapCall --> HClosure
    HeapCall --> HFnDefaults
    HeapCall --> HCoroutine

    HClosure --> DefCall
    HFnDefaults --> DefCall
```

Sources: [crates/monty/src/value.rs:50-112](), [crates/monty/src/bytecode/vm/call.rs:1-110](), [crates/monty/src/heap_data.rs:35-144]()

---

## VM Call Opcode Implementations & Optimizations

The bytecode virtual machine implements dedicated opcodes for calling functions, methods, and builtins efficiently [crates/monty/src/bytecode/vm/call.rs:1-295]():

| Opcode | Stack Layout | Implementation Function | Purpose / Optimization |
| ------ | ------------ | ----------------------- | ---------------------- |
| `CallFunction` | `[callable, arg0, ..., argN]` | `exec_call_function` | Generic function call with positional arguments |
| `CallBuiltinFunction` | `[arg0, ..., argN]` | `exec_call_builtin_function` | Direct builtin invocation by ID (omits callable on stack) |
| `CallBuiltinType` | `[arg0, ..., argN]` | `exec_call_builtin_type` | Direct builtin type construction (`list()`, `int()`, etc.) |
| `CallFunctionKw` | `[callable, pos…, kwnames, kwvals]` | `exec_call_function_kw` | Handles keyword argument binding |
| `CallAttr` | `[object, arg0, ..., argN]` | `exec_call_attr` | Method invocation without keyword arguments |
| `CallAttrKw` | `[object, pos…, kwnames, kwvals]` | `exec_call_attr_kw` | Method invocation with keyword arguments |

Sources: [crates/monty/src/bytecode/vm/call.rs:1-295]()

---

## CallResult and VM Control Flow

When a call executes, it yields a `CallResult` enum [crates/monty/src/bytecode/vm/call.rs:35-110]() which dictates the VM's subsequent action:

- `CallResult::Value(Value)`: The call completed synchronously; the value is pushed onto the operand stack.
- `CallResult::FramePushed`: A user-defined function or closure frame has been installed; execution proceeds into the new frame.
- `CallResult::External(EitherStr, ArgValues)`: The call requires host resolution (external function); the VM suspends and yields `FrameExit::ExternalCall`.
- `CallResult::OsCall(OsFunctionCall)`: An OS operation is requested; the VM suspends and yields `FrameExit::OsCall`.
- `CallResult::MethodCall`: Method invocation on a host-backed instance or class type.

The VM main dispatch loop handles `CallResult` variants using the `handle_call_result!` macro [crates/monty/src/bytecode/vm/mod.rs:159-172]().

### Diagram: Natural Language to Code Entities (Call Dispatch Mapping)

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        UserFunc["User-Defined Function Call"]
        BuiltinCall["Builtin Function Call"]
        ExtCall["External Host Call"]
        OsOp["OS Operation"]
    end

    subgraph "CodeEntitySpace"
        DefFn["Value::DefFunction(FunctionId)"]
        BuiltinFn["Value::Builtin(Builtins)"]
        ExtVal["External Function Lookup"]
        CallFunc["VM::call_function"]
        CallHeap["VM::call_heap_callable"]
        ResultEnum["CallResult enum"]
    end

    UserFunc --> DefFn
    BuiltinCall --> BuiltinFn
    ExtCall --> ExtVal
    OsOp --> CallFunc

    DefFn --> CallFunc
    BuiltinFn --> CallFunc
    ExtVal --> CallFunc

    CallFunc --> CallHeap
    CallHeap --> ResultEnum
```

Sources: [crates/monty/src/bytecode/vm/call.rs:35-110](), [crates/monty/src/bytecode/vm/mod.rs:159-172]()

---

## Execution Flow and Synchronous Re-entry

For operations executing in restricted contexts (such as comparisons or object formatting where host suspension is disallowed), calls must complete synchronously. `CallResult::require_synchronous` enforces this constraint [crates/monty/src/bytecode/vm/call.rs:112-130]():

1. If a frame was pushed (`CallResult::FramePushed`), re-entry guards are established via `RunReentryGuard` [crates/monty/src/bytecode/vm/call.rs:115-125]().
2. The VM runs inner bytecode loops synchronously until a `FrameExit::Return` is reached [crates/monty/src/bytecode/vm/call.rs:132-151]().
3. If an un-suspendable suspension attempt (such as an external function inside `__init__` or formatting) is encountered, a `NotImplementedError` or `NotImplemented` exception is raised [crates/monty/tests/main.rs:62-74, 151-171]().

Sources: [crates/monty/src/bytecode/vm/call.rs:112-151](), [crates/monty/tests/main.rs:62-74, 151-171]()

---

