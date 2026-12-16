<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · extra page Bytecode Translation and Graph Construction · fetched 2026-11-17 -->

# Bytecode Translation and Graph Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddle/cinn/hlir/dialect/operator/transforms/specify_input_dynamic_dim_util.cc](paddle/cinn/hlir/dialect/operator/transforms/specify_input_dynamic_dim_util.cc)
- [paddle/cinn/hlir/dialect/operator/transforms/specify_input_dynamic_dim_util.h](paddle/cinn/hlir/dialect/operator/transforms/specify_input_dynamic_dim_util.h)
- [paddle/fluid/pybind/jit.cc](paddle/fluid/pybind/jit.cc)
- [paddle/fluid/pybind/sot/guards.cc](paddle/fluid/pybind/sot/guards.cc)
- [paddle/fluid/pybind/sot/guards.h](paddle/fluid/pybind/sot/guards.h)
- [python/paddle/jit/sot/infer_meta.py](python/paddle/jit/sot/infer_meta.py)
- [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py](python/paddle/jit/sot/opcode_translator/executor/executor_cache.py)
- [python/paddle/jit/sot/opcode_translator/executor/function_graph.py](python/paddle/jit/sot/opcode_translator/executor/function_graph.py)
- [python/paddle/jit/sot/opcode_translator/executor/guard.py](python/paddle/jit/sot/opcode_translator/executor/guard.py)
- [python/paddle/jit/sot/opcode_translator/executor/instr_flag.py](python/paddle/jit/sot/opcode_translator/executor/instr_flag.py)
- [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py](python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py)
- [python/paddle/jit/sot/opcode_translator/executor/opcode_inline_executor.py](python/paddle/jit/sot/opcode_translator/executor/opcode_inline_executor.py)
- [python/paddle/jit/sot/opcode_translator/executor/pycode_generator.py](python/paddle/jit/sot/opcode_translator/executor/pycode_generator.py)
- [python/paddle/jit/sot/opcode_translator/executor/tracker.py](python/paddle/jit/sot/opcode_translator/executor/tracker.py)
- [python/paddle/jit/sot/opcode_translator/executor/variable_dispatch.py](python/paddle/jit/sot/opcode_translator/executor/variable_dispatch.py)
- [python/paddle/jit/sot/opcode_translator/executor/variables/__init__.py](python/paddle/jit/sot/opcode_translator/executor/variables/__init__.py)
- [python/paddle/jit/sot/opcode_translator/executor/variables/base.py](python/paddle/jit/sot/opcode_translator/executor/variables/base.py)
- [python/paddle/jit/sot/opcode_translator/executor/variables/basic.py](python/paddle/jit/sot/opcode_translator/executor/variables/basic.py)
- [python/paddle/jit/sot/opcode_translator/executor/variables/callable.py](python/paddle/jit/sot/opcode_translator/executor/variables/callable.py)
- [python/paddle/jit/sot/opcode_translator/executor/variables/container.py](python/paddle/jit/sot/opcode_translator/executor/variables/container.py)
- [python/paddle/jit/sot/opcode_translator/executor/variables/iter.py](python/paddle/jit/sot/opcode_translator/executor/variables/iter.py)
- [python/paddle/jit/sot/opcode_translator/executor/virtual_frame.py](python/paddle/jit/sot/opcode_translator/executor/virtual_frame.py)
- [python/paddle/jit/sot/opcode_translator/instruction_utils/__init__.py](python/paddle/jit/sot/opcode_translator/instruction_utils/__init__.py)
- [python/paddle/jit/sot/opcode_translator/instruction_utils/instruction_pass.py](python/paddle/jit/sot/opcode_translator/instruction_utils/instruction_pass.py)
- [python/paddle/jit/sot/opcode_translator/instruction_utils/instruction_utils.py](python/paddle/jit/sot/opcode_translator/instruction_utils/instruction_utils.py)
- [python/paddle/jit/sot/opcode_translator/instruction_utils/opcode_analysis.py](python/paddle/jit/sot/opcode_translator/instruction_utils/opcode_analysis.py)
- [python/paddle/jit/sot/opcode_translator/instruction_utils/opcode_info.py](python/paddle/jit/sot/opcode_translator/instruction_utils/opcode_info.py)
- [python/paddle/jit/sot/symbolic/compile_cache.py](python/paddle/jit/sot/symbolic/compile_cache.py)
- [python/paddle/jit/sot/utils/__init__.py](python/paddle/jit/sot/utils/__init__.py)
- [python/paddle/jit/sot/utils/envs.py](python/paddle/jit/sot/utils/envs.py)
- [python/paddle/jit/sot/utils/exceptions.py](python/paddle/jit/sot/utils/exceptions.py)
- [python/paddle/jit/sot/utils/info_collector.py](python/paddle/jit/sot/utils/info_collector.py)
- [python/paddle/jit/sot/utils/utils.py](python/paddle/jit/sot/utils/utils.py)
- [test/sot/test_09_f_string.py](test/sot/test_09_f_string.py)
- [test/sot/test_analysis_inputs.py](test/sot/test_analysis_inputs.py)
- [test/sot/test_break_graph.py](test/sot/test_break_graph.py)
- [test/sot/test_call_ast.py](test/sot/test_call_ast.py)
- [test/sot/test_delete_fast.py](test/sot/test_delete_fast.py)
- [test/sot/test_enum.py](test/sot/test_enum.py)
- [test/sot/test_faster_guard.py](test/sot/test_faster_guard.py)
- [test/sot/test_force_breakgraph_api.py](test/sot/test_force_breakgraph_api.py)
- [test/sot/test_force_dynamic.py](test/sot/test_force_dynamic.py)
- [test/sot/test_numpy.py](test/sot/test_numpy.py)
- [test/sot/test_numpy_array.py](test/sot/test_numpy_array.py)
- [test/sot/test_numpy_var_if.py](test/sot/test_numpy_var_if.py)
- [test/sot/test_sot_dynamic_shape.py](test/sot/test_sot_dynamic_shape.py)
- [test/sot/test_trace_list_arg.py](test/sot/test_trace_list_arg.py)

</details>



## Purpose and Scope

This document describes how PaddlePaddle's SOT (Symbolic Opcode Translator) system translates Python bytecode into symbolic operations and constructs computation graphs for JIT compilation. This covers the core translation mechanism, the variable system for symbolic execution, and the graph construction process.

For information about how compiled graphs are cached and reused across executions, see [Guard System and Caching](#4.3.2). For broader context on JIT compilation in PaddlePaddle, see [JIT Compilation with SOT](#4.3).

## Overview

SOT enables JIT compilation by intercepting Python bytecode execution and translating it into a static computation graph. The process involves three main stages:

```mermaid
graph LR
    Bytecode["Python Bytecode"]
    Symbolic["Symbolic Execution<br/>(OpcodeExecutor)"]
    Graph["FunctionGraph<br/>(Statement IR)"]
    Compiled["Compiled Function<br/>(StaticFunction)"]
    
    Bytecode --> Symbolic
    Symbolic --> Graph
    Graph --> Compiled
    
    Variables["Variable System<br/>TensorVariable, etc."]
    Variables -.tracks values.-> Symbolic
    Variables -.builds graph.-> Graph
```

**High-Level Translation Flow**

1. **Bytecode Interception**: Python frames are intercepted via `eval_frame` hook
2. **Symbolic Execution**: Bytecode instructions are simulated using symbolic variables
3. **Graph Construction**: Operations on symbolic variables are recorded in a `FunctionGraph`
4. **Compilation**: The graph is compiled to an optimized static function

Sources: [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:390-441](), [python/paddle/jit/sot/opcode_translator/executor/function_graph.py:233-270]()

## Bytecode Interception and Frame Handling

SOT intercepts Python function execution at the bytecode level using PaddlePaddle's `eval_frame` mechanism. When a Python function is called, SOT captures the frame and initiates bytecode translation.

```mermaid
graph TB
    subgraph "Python Runtime"
        Frame["PyFrameObject<br/>(Python frame)"]
        Bytecode["co_code<br/>(bytecode)"]
    end
    
    subgraph "SOT Entry Point"
        Cache["OpcodeExecutorCache"]
        Translate["translate()"]
    end
    
    subgraph "Symbolic Execution"
        VFrame["VirtualFrame"]
        Executor["OpcodeExecutor"]
    end
    
    Frame --> Cache
    Cache --> Translate
    Translate --> VFrame
    VFrame --> Executor
    Bytecode --> Executor
```

**Frame Capture Process**

The `OpcodeExecutorCache` acts as the entry point for bytecode translation. When a frame is encountered:

1. The cache checks if a compiled version exists (see [Guard System and Caching](#4.3.2))
2. If not, `translate()` creates a `VirtualFrame` from the Python frame
3. An `OpcodeExecutor` is instantiated to simulate bytecode execution

**VirtualFrame Structure**

`VirtualFrame` represents a Python frame's state during symbolic execution:

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| `code` | The Python code object being executed | [python/paddle/jit/sot/opcode_translator/executor/virtual_frame.py]() |
| `locals` | Local variables as Variable objects | [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:530-541]() |
| `globals` | Global variables as Variable objects | [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:534-537]() |
| `stack` | Operand stack (VariableStack) | [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:444-449]() |
| `cells` | Cell variables for closures | [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:532-533]() |

Sources: [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:124-148](), [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:347-364]()

## The OpcodeExecutor System

The `OpcodeExecutor` class hierarchy provides the core bytecode simulation mechanism. Each executor type serves a different execution context.

```mermaid
graph TB
    Base["OpcodeExecutorBase<br/>Base class for bytecode execution"]
    Executor["OpcodeExecutor<br/>Main execution + graph breaking"]
    Inline["OpcodeInlineExecutor<br/>Inline function calls"]
    
    Base --> Executor
    Base --> Inline
    
    Methods["Key Methods:<br/>• run()<br/>• step(instr)<br/>• LOAD_FAST()<br/>• CALL_FUNCTION()<br/>• BINARY_ADD()<br/>...100+ opcode handlers"]
    
    Base -.implements.-> Methods
```

**Executor Class Hierarchy**

- **`OpcodeExecutorBase`**: Abstract base class providing core opcode simulation
  - Maintains instruction pointer (`lasti`), stack, and variable environment
  - Implements ~100+ opcode handler methods (one per Python bytecode)
  - Each method named after the opcode (e.g., `LOAD_FAST`, `BINARY_ADD`)

- **`OpcodeExecutor`**: Main executor that handles graph breaks
  - Can split execution into multiple graphs when unsupported operations occur
  - Generates fallback code for non-traceable segments

- **`OpcodeInlineExecutor`**: Handles inline function calls within traced code
  - Used when calling user-defined functions within the main traced function
  - Raises errors instead of breaking graphs to maintain inlining

**Execution Loop**

The core execution loop simulates Python's bytecode interpreter:

```mermaid
graph TD
    Start["run()"]
    CheckLasti{lasti < len<br/>instructions?}
    GetInstr["Get current instruction"]
    StepInstr["step(instruction)"]
    IncrLasti["Increment lasti"]
    HandleOpcode["Call opcode handler method<br/>(e.g., LOAD_FAST, BINARY_ADD)"]
    CheckStop{Stop signal?}
    End["Return/Break"]
    
    Start --> CheckLasti
    CheckLasti -->|Yes| GetInstr
    CheckLasti -->|No| End
    GetInstr --> StepInstr
    StepInstr --> HandleOpcode
    HandleOpcode --> IncrLasti
    IncrLasti --> CheckStop
    CheckStop -->|No| CheckLasti
    CheckStop -->|Yes| End
```

**Example: Opcode Handler Methods**

Each opcode has a corresponding handler method in `OpcodeExecutorBase`:

| Opcode | Method | Purpose | Line Reference |
|--------|--------|---------|----------------|
| `LOAD_FAST` | `LOAD_FAST(instr)` | Load local variable onto stack | [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:992-994]() |
| `LOAD_CONST` | `LOAD_CONST(instr)` | Load constant onto stack | [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:964-966]() |
| `BINARY_ADD` | `BINARY_ADD(instr)` | Pop two values, add them, push result | [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:855]() |
| `CALL_FUNCTION` | `CALL_FUNCTION(instr)` | Call a function with arguments | [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py]() |
| `RETURN_VALUE` | `RETURN_VALUE(instr)` | Return top of stack | [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py]() |

Sources: [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:390-767](), [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:611-672]()

## The Variable System

SOT represents Python values symbolically using a hierarchy of `VariableBase` subclasses. Each variable type corresponds to a Python type or category and knows how to participate in graph construction.

```mermaid
graph TB
    Base["VariableBase<br/>Abstract base class"]
    
    Constant["ConstantVariable<br/>int, float, str, bool, None"]
    Tensor["TensorVariable<br/>paddle.Tensor"]
    Container["ContainerVariable<br/>list, tuple, dict"]
    Callable["CallableVariable<br/>functions, methods"]
    Symbolic["SymbolicVariable<br/>dynamic shape dimensions"]
    
    Base --> Constant
    Base --> Tensor
    Base --> Container
    Base --> Callable
    Base --> Symbolic
    
    ContainerSub["• ListVariable<br/>• TupleVariable<br/>• DictVariable"]
    CallableSub["• FunctionVariable<br/>• MethodVariable<br/>• PaddleApiVariable<br/>• LayerVariable"]
    
    Container --> ContainerSub
    Callable --> CallableSub
```

**Core Variable Types**

| Variable Type | Python Type | Purpose | Example Usage |
|---------------|-------------|---------|---------------|
| `ConstantVariable` | `int`, `float`, `str`, `bool`, `None` | Compile-time constants | Loop bounds, configuration values |
| `TensorVariable` | `paddle.Tensor` | Tensor operations in graph | `x = paddle.ones([2, 3])` |
| `SymbolicVariable` | Dynamic shape dimension | Dynamic shape handling | `shape[0]` when dimension is unknown |
| `ListVariable` | `list` | Mutable sequences | `[x, y, z]` where items are Variables |
| `DictVariable` | `dict` | Key-value mappings | `{'key': value}` where values are Variables |
| `FunctionVariable` | `types.FunctionType` | User-defined functions | Function objects for inline calls |
| `PaddleApiVariable` | Paddle API function | Paddle API calls | `paddle.add`, `paddle.matmul` |

**Variable Creation: VariableFactory**

The `VariableFactory` pattern creates appropriate Variable instances from Python values:

```mermaid
graph LR
    PyValue["Python Value<br/>(e.g., Tensor, int, list)"]
    Factory["VariableFactory.from_value()"]
    Registered["Registered converters<br/>@VariableFactory.register_from_value()"]
    Variable["Appropriate Variable<br/>(e.g., TensorVariable)"]
    
    PyValue --> Factory
    Factory --> Registered
    Registered --> Variable
```

Each Variable class registers a converter function that checks if it can handle a given Python value.

Sources: [python/paddle/jit/sot/opcode_translator/executor/variables/base.py:1-150](), [python/paddle/jit/sot/opcode_translator/executor/variables/basic.py:185-295](), [python/paddle/jit/sot/opcode_translator/executor/variables/basic.py:420-522]()

## TensorVariable: The Core Graph Building Block

`TensorVariable` is the most important variable type as it represents tensors in the computation graph. Understanding its structure is key to understanding graph construction.

**TensorVariable Structure**

```mermaid
graph TB
    TV["TensorVariable"]
    
    Meta["meta: MetaInfoOrNull<br/>Shape, dtype, stop_gradient"]
    VarName["var_name: str<br/>Unique identifier (var_0, var_1, ...)"]
    Graph["graph: FunctionGraph<br/>Reference to graph being built"]
    Tracker["tracker: Tracker<br/>Tracks origin of this variable"]
    
    TV --> Meta
    TV --> VarName
    TV --> Graph
    TV --> Tracker
    
    Symbol["get_symbol() → Symbol<br/>Returns symbol for SIR"]
    Reconstruct["_reconstruct(codegen)<br/>Generates bytecode to load result"]
    
    TV -.provides.-> Symbol
    TV -.provides.-> Reconstruct
```

**Key TensorVariable Attributes**

- **`meta`**: Stores tensor metadata (shape, dtype, stop_gradient, distributed info)
  - Can be `null` if tensor doesn't hold allocation (e.g., fake tensors)
  - Supports dynamic shapes via `SymbolicInt` dimensions
  
- **`var_name`**: Unique identifier like `"var_0"`, `"var_1"` used in graph IR

- **`graph`**: Reference to the `FunctionGraph` being constructed
  - Used to record operations: `self.graph.call_paddle_api(paddle.add, x, y)`

- **`tracker`**: Records how this variable was created (for guard generation)

**TensorVariable Operations**

When operations are performed on TensorVariables, they trigger graph construction:

```mermaid
sequenceDiagram
    participant Code as Python Code
    participant Exec as OpcodeExecutor
    participant Var as TensorVariable
    participant Graph as FunctionGraph
    participant SIR as StatementIRBuilder
    
    Code->>Exec: x + y (BINARY_ADD opcode)
    Exec->>Exec: operator.add(x_var, y_var)
    Exec->>Var: Call __add__ via Dispatcher
    Var->>Graph: call_paddle_api(paddle.add, x, y)
    Graph->>SIR: call_API(paddle.add, symbols...)
    SIR->>SIR: Record operation in IR
    Graph-->>Var: Return new TensorVariable(result)
    Var-->>Exec: Push result onto stack
```

Sources: [python/paddle/jit/sot/opcode_translator/executor/variables/basic.py:420-919](), [python/paddle/jit/sot/opcode_translator/executor/function_graph.py:558-583]()

## FunctionGraph: Recording the Computation

`FunctionGraph` is the central data structure that records all operations during symbolic execution. It maintains the computation graph and compiles it into an executable function.

**FunctionGraph Components**

```mermaid
graph TB
    FG["FunctionGraph"]
    
    subgraph "IR Construction"
        Builder["sir_builder: StatementIRBuilder<br/>Builds Statement IR"]
        InnerOut["inner_out: set<br/>Variables created by this graph"]
        InputVars["input_variables: list<br/>Variables from outside"]
    end
    
    subgraph "Code Generation"
        PyCodeGen["pycode_gen: PyCodeGen<br/>Generates new bytecode"]
        SideEffects["side_effects: SideEffects<br/>Tracks mutable operations"]
    end
    
    subgraph "Guard Generation"
        Guards["_global_guarded_variables<br/>Variables needing guards"]
    end
    
    FG --> Builder
    FG --> InnerOut
    FG --> InputVars
    FG --> PyCodeGen
    FG --> SideEffects
    FG --> Guards
```

**Key FunctionGraph Methods**

| Method | Purpose | When Called |
|--------|---------|-------------|
| `call_paddle_api(func, *args, **kwargs)` | Record a Paddle API call | When TensorVariable performs operation |
| `call_tensor_method(method_name, *args)` | Record a tensor method call | When calling `tensor.reshape()`, etc. |
| `call_layer(layer, *args, **kwargs)` | Record a Layer forward call | When calling `nn.Linear(x)`, etc. |
| `compile_graph(*ret_vars)` | Compile graph to executable function | After symbolic execution completes |
| `add_global_guarded_variable(var)` | Mark variable for guard generation | When variable used in control flow |

**Graph Construction Example**

Consider the Python code:
```python
def foo(x, y):
    z = paddle.add(x, y)
    return z * 2
```

During symbolic execution:

```mermaid
graph TD
    Start["Start: x_var, y_var as inputs"]
    
    Add["call_paddle_api(paddle.add, x_var, y_var)<br/>Creates z_var"]
    RecordAdd["sir_builder.call_API()<br/>Records: z = paddle.add(x, y)"]
    
    Mul["call_paddle_api(paddle.multiply, z_var, 2)<br/>Creates result_var"]
    RecordMul["sir_builder.call_API()<br/>Records: result = paddle.multiply(z, 2)"]
    
    Compile["compile_graph(result_var)<br/>Returns compiled function"]
    
    Start --> Add
    Add --> RecordAdd
    RecordAdd --> Mul
    Mul --> RecordMul
    RecordMul --> Compile
```

Sources: [python/paddle/jit/sot/opcode_translator/executor/function_graph.py:233-384](), [python/paddle/jit/sot/opcode_translator/executor/function_graph.py:472-504](), [python/paddle/jit/sot/opcode_translator/executor/function_graph.py:558-631]()

## Statement IR: The Graph Representation

Operations recorded by `FunctionGraph` are stored in **Statement IR (SIR)**, a sequence-based intermediate representation. The `StatementIRBuilder` constructs this IR during symbolic execution.

**Statement IR Structure**

```mermaid
graph TB
    SIR["StatementIR"]
    
    Name["name: str<br/>(e.g., 'SIR_0')"]
    Inputs["inputs: list[Symbol]<br/>Input tensor symbols"]
    Outputs["outputs: list[Symbol]<br/>Output tensor symbols"]
    Stmts["statements: list[Statement]<br/>Sequence of operations"]
    
    SIR --> Name
    SIR --> Inputs
    SIR --> Outputs
    SIR --> Stmts
    
    CallStmt["CallStatement<br/>API calls"]
    LayerStmt["LayerStatement<br/>Layer forwards"]
    MethodStmt["MethodStatement<br/>Tensor methods"]
    
    Stmts --> CallStmt
    Stmts --> LayerStmt
    Stmts --> MethodStmt
```

**Statement Types**

Each operation type is represented by a different statement:

| Statement Type | Python Code Example | IR Representation |
|----------------|---------------------|-------------------|
| `CallStatement` | `paddle.add(x, y)` | `CallStatement(api=paddle.add, inputs=[x, y], outputs=[z])` |
| `MethodStatement` | `x.reshape([2, -1])` | `MethodStatement(method='reshape', inputs=[x, [2,-1]], outputs=[y])` |
| `LayerStatement` | `linear(x)` | `LayerStatement(layer=linear, inputs=[x], outputs=[y])` |

**Symbol Mapping**

Variables are converted to `Symbol` objects for the IR:

```mermaid
graph LR
    TensorVar["TensorVariable<br/>var_name='var_0'"]
    GetSymbol["get_symbol()"]
    Symbol["Symbol('var_0')"]
    
    TensorVar --> GetSymbol
    GetSymbol --> Symbol
    
    SIR["StatementIR<br/>Uses symbols as identifiers"]
    Symbol --> SIR
```

Sources: [python/paddle/jit/sot/symbolic/builder.py](), [python/paddle/jit/sot/symbolic/statement_ir.py]()

## Symbolic Execution Process: Step-by-Step

This section traces how a simple function is symbolically executed to build a computation graph.

**Example Function**
```python
def add_and_double(x, y):
    z = x + y
    return z * 2
```

**Execution Trace**

```mermaid
sequenceDiagram
    participant Exec as OpcodeExecutor
    participant Stack as VariableStack
    participant Graph as FunctionGraph
    participant SIR as StatementIRBuilder
    
    Note over Exec: LOAD_FAST 'x'
    Exec->>Stack: Push x_var (TensorVariable)
    
    Note over Exec: LOAD_FAST 'y'
    Exec->>Stack: Push y_var (TensorVariable)
    
    Note over Exec: BINARY_ADD
    Exec->>Stack: Pop y_var, x_var
    Exec->>Graph: call_paddle_api(paddle.add, x_var, y_var)
    Graph->>SIR: call_API(paddle.add, [Symbol('var_0'), Symbol('var_1')])
    SIR->>SIR: Add CallStatement to IR
    Graph-->>Exec: Return z_var (TensorVariable with var_name='var_2')
    Exec->>Stack: Push z_var
    
    Note over Exec: LOAD_CONST 2
    Exec->>Stack: Push ConstantVariable(2)
    
    Note over Exec: BINARY_MULTIPLY
    Exec->>Stack: Pop 2, z_var
    Exec->>Graph: call_paddle_api(paddle.multiply, z_var, ConstantVariable(2))
    Graph->>SIR: call_API(paddle.multiply, [Symbol('var_2'), 2])
    SIR->>SIR: Add CallStatement to IR
    Graph-->>Exec: Return result_var (TensorVariable with var_name='var_3')
    Exec->>Stack: Push result_var
    
    Note over Exec: RETURN_VALUE
    Exec->>Stack: Pop result_var
    Exec->>Graph: compile_graph(result_var)
    Graph->>SIR: finalize([Symbol('var_3')])
```

**Variable State Tracking**

| Step | Opcode | Stack State | Graph Operations |
|------|--------|-------------|------------------|
| 1 | `LOAD_FAST 'x'` | `[x_var]` | - |
| 2 | `LOAD_FAST 'y'` | `[x_var, y_var]` | - |
| 3 | `BINARY_ADD` | `[z_var]` | `z_var = paddle.add(x_var, y_var)` |
| 4 | `LOAD_CONST 2` | `[z_var, 2]` | - |
| 5 | `BINARY_MULTIPLY` | `[result_var]` | `result_var = paddle.multiply(z_var, 2)` |
| 6 | `RETURN_VALUE` | `[]` | Compile graph with output=result_var |

Sources: [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:611-628](), [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:843-871]()

## Handling Control Flow and Function Calls

SOT handles different code patterns with specialized mechanisms:

**Function Call Handling**

When a user-defined function is called within traced code:

```mermaid
graph TD
    CallOp["CALL_FUNCTION opcode"]
    CheckFunc{Is function<br/>traceable?}
    
    Inline["Create OpcodeInlineExecutor<br/>Inline the function"]
    BreakGraph["Break graph<br/>Fallback to eager mode"]
    
    CallOp --> CheckFunc
    CheckFunc -->|Yes<br/>UserDefinedFunctionVariable| Inline
    CheckFunc -->|No<br/>Unsupported function| BreakGraph
    
    InlineFrame["Create VirtualFrame<br/>for called function"]
    InlineExec["Execute bytecode<br/>in nested context"]
    InlineReturn["Return result<br/>as Variable"]
    
    Inline --> InlineFrame
    InlineFrame --> InlineExec
    InlineExec --> InlineReturn
```

**Control Flow Handling**

Conditional jumps require special handling:

```mermaid
graph TD
    Jump["POP_JUMP_IF_* opcode"]
    PopPred["Pop predicate from stack"]
    CheckPred{Predicate type?}
    
    ConstPred["ConstantVariable<br/>Compile-time known"]
    TensorPred["TensorVariable<br/>Data-dependent"]
    SymbolicPred["SymbolicVariable<br/>Dynamic shape"]
    
    Jump --> PopPred
    PopPred --> CheckPred
    
    CheckPred --> ConstPred
    CheckPred --> TensorPred
    CheckPred --> SymbolicPred
    
    TakeJump["Directly take jump<br/>(or not)"]
    BreakGraph2["Break graph<br/>Handle both branches separately"]
    AddConstraint["Add symbolic constraint<br/>Continue with constraint"]
    
    ConstPred --> TakeJump
    TensorPred --> BreakGraph2
    SymbolicPred --> AddConstraint
```

**Graph Breaking**

When unsupported operations are encountered, SOT "breaks" the graph:

1. Compile the current partial graph
2. Generate code to execute the compiled graph
3. Generate fallback code for unsupported operations
4. Resume tracing after the unsupported section

Sources: [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:264-287](), [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:290-324](), [python/paddle/jit/sot/opcode_translator/executor/variables/callable.py:240-354]()

## Graph Compilation and Code Generation

After symbolic execution completes, the `FunctionGraph` is compiled into an executable function and new bytecode is generated to call it.

**Compilation Pipeline**

```mermaid
graph TB
    CompileGraph["compile_graph(ret_vars)"]
    
    FindOutputs["Find all TensorVariables<br/>in return values"]
    FindInputs["Find all input TensorVariables<br/>from IR"]
    
    Finalize["sir_builder.finalize(outputs)"]
    SIR["StatementIR with<br/>complete operation sequence"]
    
    CompileFn["sir_builder.compile_fn()<br/>Convert SIR to static function"]
    StaticFunc["to_static()<br/>dy2static compilation"]
    
    CompileGraph --> FindOutputs
    FindOutputs --> FindInputs
    FindInputs --> Finalize
    Finalize --> SIR
    SIR --> CompileFn
    CompileFn --> StaticFunc
```

**PyCodeGen: Bytecode Generation**

The `PyCodeGen` class generates new Python bytecode that:

1. Loads the compiled static function
2. Prepares input tensors
3. Calls the compiled function
4. Unpacks and returns results

**Generated Bytecode Structure**

For the earlier `add_and_double` example, the generated bytecode conceptually looks like:

```python
# Generated by PyCodeGen (pseudocode)
def add_and_double_compiled(x, y):
    # Load compiled function
    graph_fn = LOAD_OBJECT(compiled_sir_function)
    
    # Prepare inputs
    inputs = BUILD_TUPLE(x, y)
    
    # Call compiled function
    outputs = CALL_FUNCTION(graph_fn, inputs)
    
    # Unpack outputs
    result = UNPACK_SEQUENCE(outputs, count=1)
    
    # Return
    return result
```

**Code Generation Methods**

| PyCodeGen Method | Purpose | Example Usage |
|------------------|---------|---------------|
| `gen_load_object(obj, name)` | Load a Python object (like compiled function) | Loading the static function |
| `gen_load_fast(name)` | Load local variable | Loading input tensors |
| `gen_build_tuple(count)` | Create tuple from stack | Packing function inputs |
| `gen_call_function(argc)` | Call function | Calling compiled function |
| `gen_unpack_sequence(count)` | Unpack sequence | Unpacking function outputs |
| `gen_store_fast(name)` | Store to local variable | Storing intermediate results |

Sources: [python/paddle/jit/sot/opcode_translator/executor/function_graph.py:472-557](), [python/paddle/jit/sot/opcode_translator/executor/pycode_generator.py:388-1085]()

## Dynamic Shape Support

SOT supports dynamic tensor shapes through the `SymbolicInt` type and `SymbolicVariable` class, enabling compilation of code with runtime-dependent dimensions.

**SymbolicInt in TensorVariable**

When a tensor dimension is unknown at compile time, it's represented as `SymbolicInt`:

```mermaid
graph LR
    Tensor["paddle.Tensor<br/>shape=[?, 128, 768]"]
    Meta["MetaInfo<br/>shape=[SymbolicInt(), 128, 768]"]
    TensorVar["TensorVariable<br/>with dynamic first dimension"]
    
    Tensor --> Meta
    Meta --> TensorVar
    
    ShapeAccess["x.shape[0]"]
    SymbolicVar["SymbolicVariable<br/>representing dynamic dimension"]
    
    TensorVar --> ShapeAccess
    ShapeAccess --> SymbolicVar
```

**SymbolicVariable Operations**

`SymbolicVariable` represents integer values derived from tensor shapes:

- Can participate in arithmetic: `batch_size * 2`, `seq_len + 1`
- Used in shape specifications: `reshape(x, [batch_size, -1])`
- Can have constraints: `batch_size >= 4`

**Dynamic Shape Analysis Flow**

```mermaid
sequenceDiagram
    participant Code as Python Code
    participant Exec as OpcodeExecutor
    participant TensorVar as TensorVariable
    participant SymVar as SymbolicVariable
    participant Graph as FunctionGraph
    
    Code->>Exec: s = x.shape[0]
    Exec->>TensorVar: getattr('shape')
    TensorVar->>TensorVar: Return ListVariable([SymbolicInt(), 128, 768])
    TensorVar->>Exec: Return shape as ListVariable
    Exec->>Exec: BINARY_SUBSCR with index 0
    Exec->>SymVar: Create SymbolicVariable(SymbolicInt())
    
    Code->>Exec: y = x.reshape([s, -1])
    Exec->>Graph: call_paddle_api(paddle.reshape, x, [s, -1])
    Graph->>Graph: Convert SymbolicVariable to symbol
    Graph->>Graph: Record reshape operation with symbolic shape
```

**Constraint Propagation**

When symbolic values are used in control flow, constraints are tracked:

```python
# If s < 10, we know s is constrained
if s < 10:
    # Constraint: s < 10 is added to SymbolicVariable
    result = x.reshape([s, -1])
```

Sources: [python/paddle/jit/sot/opcode_translator/executor/variables/basic.py:799-825](), [python/paddle/jit/sot/symbolic_shape/symbolic_value.py](), [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:202-261]()

## Complete Translation Example

Let's trace a complete example from Python code to compiled graph:

**Input Code**
```python
@paddle.jit.to_static
def example(x, y):
    z = paddle.nn.functional.relu(x + y)
    return z * 2
```

**Translation Process Visualization**

```mermaid
graph TD
    Start["Python function called"]
    
    subgraph "1. Frame Capture"
        Cache["OpcodeExecutorCache.__call__()"]
        Translate["translate(frame)"]
        CreateVFrame["VirtualFrame.from_function()"]
    end
    
    subgraph "2. Symbolic Execution"
        Executor["OpcodeExecutor(vframe, graph)"]
        
        LOAD1["LOAD_FAST 'x' → x_var"]
        LOAD2["LOAD_FAST 'y' → y_var"]
        ADD["BINARY_ADD → add_var<br/>graph.call_paddle_api(paddle.add)"]
        
        LOAD_RELU["LOAD_GLOBAL 'relu' → relu_func"]
        CALL_RELU["CALL_FUNCTION → relu_var<br/>graph.call_paddle_api(paddle.nn.functional.relu)"]
        
        LOAD_CONST["LOAD_CONST 2 → 2"]
        MUL["BINARY_MULTIPLY → result_var<br/>graph.call_paddle_api(paddle.multiply)"]
        
        RETURN["RETURN_VALUE"]
    end
    
    subgraph "3. Graph Compilation"
        CompileGraph["graph.compile_graph(result_var)"]
        BuildSIR["sir_builder.finalize()"]
        CompileSIR["compile_fn() → StaticFunction"]
    end
    
    subgraph "4. Code Generation"
        PyCodeGen["PyCodeGen.compile_function()"]
        NewBytecode["Generate bytecode to call StaticFunction"]
    end
    
    Start --> Cache
    Cache --> Translate
    Translate --> CreateVFrame
    CreateVFrame --> Executor
    
    Executor --> LOAD1
    LOAD1 --> LOAD2
    LOAD2 --> ADD
    ADD --> LOAD_RELU
    LOAD_RELU --> CALL_RELU
    CALL_RELU --> LOAD_CONST
    LOAD_CONST --> MUL
    MUL --> RETURN
    
    RETURN --> CompileGraph
    CompileGraph --> BuildSIR
    BuildSIR --> CompileSIR
    
    CompileSIR --> PyCodeGen
    PyCodeGen --> NewBytecode
```

**Generated StatementIR (Conceptual)**

```
SIR_0:
  inputs: [Symbol('var_0'), Symbol('var_1')]  # x, y
  statements:
    - CallStatement(paddle.add, [Symbol('var_0'), Symbol('var_1')], [Symbol('var_2')])
    - CallStatement(paddle.nn.functional.relu, [Symbol('var_2')], [Symbol('var_3')])
    - CallStatement(paddle.multiply, [Symbol('var_3'), 2], [Symbol('var_4')])
  outputs: [Symbol('var_4')]
```

**Variable Tracking Throughout Execution**

| Stage | Variable Name | Type | Represents |
|-------|---------------|------|------------|
| Initial | `x_var` | TensorVariable | Input parameter x |
| Initial | `y_var` | TensorVariable | Input parameter y |
| After ADD | `add_var` | TensorVariable | Result of x + y (var_2) |
| After RELU | `relu_var` | TensorVariable | Result of relu(add_var) (var_3) |
| After MUL | `result_var` | TensorVariable | Result of relu_var * 2 (var_4) |

Sources: [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:347-364](), [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:611-628](), [python/paddle/jit/sot/opcode_translator/executor/function_graph.py:472-557]()

## Summary

The SOT bytecode translation system transforms Python functions into optimized static computation graphs through these key mechanisms:

1. **Bytecode Interception**: Captures Python frames via `eval_frame` hook
2. **Symbolic Execution**: `OpcodeExecutor` simulates bytecode using `Variable` objects
3. **Variable System**: Represents Python values symbolically (TensorVariable, ConstantVariable, etc.)
4. **Graph Construction**: `FunctionGraph` records operations in Statement IR
5. **Compilation**: Statement IR is compiled to static functions via dy2static
6. **Code Generation**: `PyCodeGen` creates bytecode to invoke compiled functions

This architecture enables PaddlePaddle to optimize dynamic Python code while maintaining compatibility with Python semantics, supporting features like dynamic shapes, control flow, and function inlining.

Sources: [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py](), [python/paddle/jit/sot/opcode_translator/executor/function_graph.py](), [python/paddle/jit/sot/opcode_translator/executor/variables/]()

---

