<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · extra page Cranelift Interpreter · fetched 2026-11-17 -->

# Cranelift Interpreter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cranelift/codegen/meta/src/shared/instructions.rs](cranelift/codegen/meta/src/shared/instructions.rs)
- [cranelift/codegen/src/data_value.rs](cranelift/codegen/src/data_value.rs)
- [cranelift/codegen/src/ir/immediates.rs](cranelift/codegen/src/ir/immediates.rs)
- [cranelift/codegen/src/isa/s390x/lower.rs](cranelift/codegen/src/isa/s390x/lower.rs)
- [cranelift/filetests/filetests/runtests/alias.clif](cranelift/filetests/filetests/runtests/alias.clif)
- [cranelift/fuzzgen/Cargo.toml](cranelift/fuzzgen/Cargo.toml)
- [cranelift/fuzzgen/src/config.rs](cranelift/fuzzgen/src/config.rs)
- [cranelift/fuzzgen/src/function_generator.rs](cranelift/fuzzgen/src/function_generator.rs)
- [cranelift/fuzzgen/src/lib.rs](cranelift/fuzzgen/src/lib.rs)
- [cranelift/fuzzgen/src/print.rs](cranelift/fuzzgen/src/print.rs)
- [cranelift/interpreter/src/environment.rs](cranelift/interpreter/src/environment.rs)
- [cranelift/interpreter/src/frame.rs](cranelift/interpreter/src/frame.rs)
- [cranelift/interpreter/src/interpreter.rs](cranelift/interpreter/src/interpreter.rs)
- [cranelift/interpreter/src/lib.rs](cranelift/interpreter/src/lib.rs)
- [cranelift/interpreter/src/state.rs](cranelift/interpreter/src/state.rs)
- [cranelift/interpreter/src/step.rs](cranelift/interpreter/src/step.rs)
- [cranelift/interpreter/src/value.rs](cranelift/interpreter/src/value.rs)
- [fuzz/build.rs](fuzz/build.rs)
- [fuzz/fuzz_targets/component_api.rs](fuzz/fuzz_targets/component_api.rs)
- [fuzz/fuzz_targets/cranelift-fuzzgen.rs](fuzz/fuzz_targets/cranelift-fuzzgen.rs)
- [fuzz/fuzz_targets/cranelift-icache.rs](fuzz/fuzz_targets/cranelift-icache.rs)

</details>



## Purpose and Scope

The Cranelift Interpreter is a reference implementation for executing Cranelift IR instructions. It serves primarily as a testing tool to validate the correctness of Cranelift's code generation by providing a definitive semantics for each instruction. The interpreter can execute Cranelift IR directly without compilation to machine code, making it invaluable for differential testing where interpreter results are compared against compiled code output.

For information about the broader testing infrastructure that uses the interpreter, see [Cranelift Testing](#5.2). For details about the filetest system that drives interpreter-based tests, see [Filetests](#5.2.1).

**Sources:** [cranelift/interpreter/src/lib.rs:1-13](), [cranelift/interpreter/src/interpreter.rs:1-4]()

## Architecture Overview

The interpreter is organized into several key components that work together to execute Cranelift IR:

```mermaid
graph TB
    subgraph "High-Level Interface"
        Interpreter["Interpreter<br/>(interpreter.rs)"]
    end
    
    subgraph "Execution State"
        InterpreterState["InterpreterState<br/>(interpreter.rs)"]
        State["State trait<br/>(state.rs)"]
        Frame["Frame<br/>(frame.rs)"]
        FunctionStore["FunctionStore<br/>(environment.rs)"]
    end
    
    subgraph "Instruction Execution"
        StepFn["step() function<br/>(step.rs)"]
        InstructionContext["InstructionContext<br/>(instruction.rs)"]
    end
    
    subgraph "Value Representation"
        DataValue["DataValue<br/>(codegen/data_value.rs)"]
        DataValueExt["DataValueExt trait<br/>(value.rs)"]
    end
    
    Interpreter -->|"manages"| InterpreterState
    InterpreterState -->|"implements"| State
    InterpreterState -->|"contains"| FunctionStore
    InterpreterState -->|"maintains stack of"| Frame
    
    Interpreter -->|"calls"| StepFn
    StepFn -->|"receives"| InstructionContext
    StepFn -->|"mutates"| State
    
    Frame -->|"stores"| DataValue
    StepFn -->|"operates on"| DataValue
    DataValue -->|"extended by"| DataValueExt
```

**Sources:** [cranelift/interpreter/src/lib.rs:1-13](), [cranelift/interpreter/src/interpreter.rs:23-29](), [cranelift/interpreter/src/state.rs:1-23]()

## Core Components

### Interpreter and InterpreterState

The `Interpreter` struct provides the high-level interface for executing functions. It orchestrates the interpretation loop, manages fuel consumption for bounded execution, and handles control flow between blocks and function calls [cranelift/interpreter/src/interpreter.rs:26-29]().

```mermaid
graph LR
    Interpreter["Interpreter&lt;'a&gt;"]
    InterpreterState["InterpreterState&lt;'a&gt;"]
    
    Interpreter -->|"state: InterpreterState&lt;'a&gt;"| InterpreterState
    Interpreter -->|"fuel: Option&lt;u64&gt;"| Fuel["Fuel Tracking"]
    
    InterpreterState -->|"functions: FunctionStore"| FunctionStore
    InterpreterState -->|"frame_stack: Vec&lt;Frame&gt;"| FrameStack
    InterpreterState -->|"stack: Vec&lt;u8&gt;"| Stack["Memory Stack"]
    InterpreterState -->|"libcall_handler: LibCallHandler"| LibCallHandler
    InterpreterState -->|"pinned_reg: DataValue"| PinnedReg["Pinned Register"]
```

**Key methods of `Interpreter`:**
- `call_by_name()`: Call a function by its string name [cranelift/interpreter/src/interpreter.rs:44-55]().
- `call_by_index()`: Call a function by its `FuncIndex` [cranelift/interpreter/src/interpreter.rs:59-68]().
- `call()`: Core function execution logic [cranelift/interpreter/src/interpreter.rs:71-89]().
- `block()`: Execute instructions within a block [cranelift/interpreter/src/interpreter.rs:93-152]().
- `with_fuel()`: Enable bounded execution [cranelift/interpreter/src/interpreter.rs:39-41]().

The `InterpreterState` implements the `State` trait and maintains:
- **Function stack**: Stack of `Frame` objects for nested calls [cranelift/interpreter/src/interpreter.rs:231]().
- **Memory stack**: Byte vector for stack allocations [cranelift/interpreter/src/interpreter.rs:233]().
- **Function store**: Named function registry [cranelift/interpreter/src/interpreter.rs:230]().
- **Pinned register**: Architecture-specific pinned register value [cranelift/interpreter/src/interpreter.rs:235]().

**Sources:** [cranelift/interpreter/src/interpreter.rs:23-166](), [cranelift/interpreter/src/interpreter.rs:228-238]()

### State Trait

The `State` trait abstracts the interpreter's interaction with execution state, enabling different state implementations for various use cases [cranelift/interpreter/src/state.rs:23-87]():

| Method | Purpose |
|--------|---------|
| `get_function()` | Resolve `FuncRef` to `Function` [cranelift/interpreter/src/state.rs:25]() |
| `get_current_function()` | Get currently executing function [cranelift/interpreter/src/state.rs:27]() |
| `push_frame()` / `pop_frame()` | Manage call stack [cranelift/interpreter/src/state.rs:32-34]() |
| `current_frame()` / `current_frame_mut()` | Access current frame [cranelift/interpreter/src/state.rs:36-37]() |
| `checked_load()` / `checked_store()` | Checked memory operations [cranelift/interpreter/src/state.rs:54-67]() |
| `stack_address()` | Compute stack slot addresses [cranelift/interpreter/src/state.rs:46-51]() |
| `function_address()` | Get function pointer value [cranelift/interpreter/src/state.rs:70-74]() |
| `resolve_global_value()` | Resolve global value chains [cranelift/interpreter/src/state.rs:81]() |
| `get_pinned_reg()` / `set_pinned_reg()` | Pinned register access [cranelift/interpreter/src/state.rs:84-86]() |

This abstraction allows the interpreter to work in isolated environments (bounds-checked memory) or with direct host memory access.

**Sources:** [cranelift/interpreter/src/state.rs:15-87](), [cranelift/interpreter/src/state.rs:118-143]()

### Step Function

The `step` function is the heart of the interpreter. It executes a single Cranelift instruction given its context and current state [cranelift/interpreter/src/step.rs:62-65]():

```rust
pub fn step<'a, I>(
    state: &mut dyn State<'a>, 
    inst_context: I
) -> Result<ControlFlow<'a>, StepError>
```

**Control flow variants returned:**
- `ControlFlow::Assign(values)`: Assign result values to instruction outputs.
- `ControlFlow::Continue`: Continue to next instruction.
- `ControlFlow::ContinueAt(block, args)`: Branch to a block.
- `ControlFlow::Call(function, args)`: Call a function.
- `ControlFlow::ReturnCall(function, args)`: Tail call.
- `ControlFlow::Return(values)`: Return from function.
- `ControlFlow::Trap(trap)`: Execution trap.

The step function implements semantics for all Cranelift opcodes defined in the IR [cranelift/codegen/meta/src/shared/instructions.rs:14-220](), including control flow, arithmetic, memory access, and SIMD.

**Sources:** [cranelift/interpreter/src/step.rs:59-77](), [cranelift/interpreter/src/interpreter.rs:104-149]()

### Frame Management

The `Frame` struct represents a call frame (activation record) for a function invocation [cranelift/interpreter/src/frame.rs:13-19]():

```mermaid
graph TB
    Frame["Frame&lt;'a&gt;"]
    Function["function: &'a Function"]
    Registers["registers: Vec&lt;Option&lt;DataValue&gt;&gt;"]
    
    Frame --> Function
    Frame --> Registers
    
    Registers -->|"indexed by"| ValueRef["ValueRef (SSA name)"]
    Registers -->|"contains"| DataValue["DataValue"]
```

The frame pre-allocates slots for all SSA values in the function to avoid allocations during execution [cranelift/interpreter/src/frame.rs:24-31](). Each SSA `Value` is used as an index into the vector.

**Key operations:**
- `get(name: ValueRef)`: Retrieve value for SSA reference, handling aliases [cranelift/interpreter/src/frame.rs:35-60]().
- `set(name: ValueRef, value: DataValue)`: Assign value to SSA reference [cranelift/interpreter/src/frame.rs:69-73]().
- `get_all()` / `set_all()`: Batch operations [cranelift/interpreter/src/frame.rs:63-65](), [cranelift/interpreter/src/frame.rs:76-81]().
- `rename()`: Rename SSA references, used for block arguments [cranelift/interpreter/src/frame.rs:87-97]().

**Sources:** [cranelift/interpreter/src/frame.rs:1-109]()

### Value Representation

Cranelift instructions operate on `DataValue` enum variants representing typed values [cranelift/codegen/src/data_value.rs:14-28]():

| Variant | Type | Description |
|---------|------|-------------|
| `I8(i8)` ... `I128(i128)` | Integer | Signed integers of various widths |
| `F16(Ieee16)` ... `F128(Ieee128)` | Float | IEEE floating point values |
| `V16([u8; 2])` ... `V128([u8; 16])` | Vector | SIMD vector values |

The `DataValueExt` trait extends `DataValue` with arithmetic, bitwise, and conversion operations needed by the interpreter [cranelift/interpreter/src/value.rs:17-99](). These operations handle IEEE 754 semantics and overflow detection [cranelift/interpreter/src/value.rs:111-115]().

**Sources:** [cranelift/codegen/src/data_value.rs:8-28](), [cranelift/interpreter/src/value.rs:17-99]()

## Execution Flow

The following sequence shows how a function call flows through the interpreter [cranelift/interpreter/src/interpreter.rs:71-152]():

```mermaid
sequenceDiagram
    participant Client
    participant Interpreter
    participant State as InterpreterState
    participant Step as step()
    participant Frame
    
    Client->>Interpreter: call_by_name(name, args)
    Interpreter->>State: functions.index_of(name)
    State-->>Interpreter: FuncIndex
    Interpreter->>Interpreter: call(function, args)
    Interpreter->>State: push_frame(function)
    State->>Frame: Frame::new(function)
    Interpreter->>Frame: set_all(params, args)
    
    loop For each instruction in block
        Interpreter->>Interpreter: consume_fuel()
        Interpreter->>Step: step(state, inst_context)
        Step->>State: current_frame().get(arg)
        State-->>Step: DataValue
        Step->>Step: Execute instruction
        
        alt Assign result
            Step-->>Interpreter: ControlFlow::Assign(values)
            Interpreter->>Frame: set_all(results, values)
        else Continue
            Step-->>Interpreter: ControlFlow::Continue
        else Branch
            Step-->>Interpreter: ControlFlow::ContinueAt(block, args)
            Interpreter->>Frame: set_all(block_params, args)
        else Call
            Step-->>Interpreter: ControlFlow::Call(func, args)
            Interpreter->>Interpreter: call(func, args)
        else Return
            Step-->>Interpreter: ControlFlow::Return(values)
            Interpreter->>State: pop_frame()
            Interpreter-->>Client: Return values
        end
    end
```

**Sources:** [cranelift/interpreter/src/interpreter.rs:71-152](), [cranelift/interpreter/src/interpreter.rs:154-166]()

## Integration with Testing

The interpreter is primarily invoked through the filetest infrastructure. Test files use the `test interpret` directive to enable interpreter-based testing [cranelift/filetests/filetests/runtests/alias.clif:1]().

```mermaid
graph TB
    TestFile[".clif test file"]
    FileTestRunner["Filetest Runner"]
    TestInterpreter["test interpret directive"]
    Interpreter["Interpreter::new()"]
    
    TestFile -->|"parsed by"| FileTestRunner
    TestFile -->|"contains"| TestInterpreter
    FileTestRunner -->|"creates"| Interpreter
    FileTestRunner -->|"calls"| CallByName["call_by_name()"]
    CallByName -->|"executes"| Function["Cranelift IR Function"]
    Function -->|"returns"| Results["DataValue results"]
    FileTestRunner -->|"compares"| ExpectedResults["Expected results from ; run: comments"]
```

### Differential Testing

The interpreter can be combined with `test run` for differential testing [cranelift/filetests/filetests/runtests/alias.clif:1-2](). This validates that the optimizing compiler produces the same results as the reference interpreter.

The `cranelift-fuzzgen` crate uses the interpreter for differential fuzzing. It generates random Cranelift IR functions and inputs, then executes them both with the Cranelift compiler (producing native code) and the interpreter. The results are compared to detect discrepancies [fuzz/fuzz_targets/cranelift-fuzzgen.rs:23-33](). The `FuzzGen` struct generates functions and test inputs [cranelift/fuzzgen/src/lib.rs:40-171](), and the `TestCase` struct encapsulates the generated function, ISA, and inputs [fuzz/fuzz_targets/cranelift-fuzzgen.rs:150-164]().

The `cranelift-fuzzgen` also includes statistics tracking for fuzzing runs, categorizing results into success, trap, timeout, or error [fuzz/fuzz_targets/cranelift-fuzzgen.rs:37-125]().

**Sources:** [cranelift/filetests/filetests/runtests/alias.clif:1-36](), [cranelift/filetests/filetests/runtests/pinned-reg.clif:1-14](), [fuzz/fuzz_targets/cranelift-fuzzgen.rs:23-33](), [cranelift/fuzzgen/src/lib.rs:40-171](), [fuzz/fuzz_targets/cranelift-fuzzgen.rs:150-164](), [fuzz/fuzz_targets/cranelift-fuzzgen.rs:37-125]()

---

