<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Frame Evaluation and Bytecode Analysis · fetched 2026-11-17 -->

# Frame Evaluation and Bytecode Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/dynamo/_test_nested_graph_breaks_helper.py](test/dynamo/_test_nested_graph_breaks_helper.py)
- [test/dynamo/test_comprehensions.py](test/dynamo/test_comprehensions.py)
- [test/dynamo/test_cudagraphs.py](test/dynamo/test_cudagraphs.py)
- [test/dynamo/test_error_messages.py](test/dynamo/test_error_messages.py)
- [test/dynamo/test_frame_init.py](test/dynamo/test_frame_init.py)
- [test/dynamo/test_nested_graph_breaks.py](test/dynamo/test_nested_graph_breaks.py)
- [test/dynamo/test_nested_graph_breaks_wrapped.py](test/dynamo/test_nested_graph_breaks_wrapped.py)
- [test/dynamo/test_profiler.py](test/dynamo/test_profiler.py)
- [test/dynamo/test_pycode.py](test/dynamo/test_pycode.py)
- [test/dynamo/test_recompile_ux.py](test/dynamo/test_recompile_ux.py)
- [test/dynamo/test_reorder_logs.py](test/dynamo/test_reorder_logs.py)
- [test/dynamo/test_skip_guard_eval_unsafe.py](test/dynamo/test_skip_guard_eval_unsafe.py)
- [test/dynamo/test_streams.py](test/dynamo/test_streams.py)
- [test/dynamo/test_tp_hash.py](test/dynamo/test_tp_hash.py)
- [test/dynamo/test_tp_richcompare.py](test/dynamo/test_tp_richcompare.py)
- [test/dynamo/test_tp_slots.py](test/dynamo/test_tp_slots.py)
- [test/dynamo/test_tree_map.py](test/dynamo/test_tree_map.py)
- [test/inductor/test_user_streams.py](test/inductor/test_user_streams.py)
- [torch/_C/_dynamo/__init__.pyi](torch/_C/_dynamo/__init__.pyi)
- [torch/_C/_dynamo/eval_frame.pyi](torch/_C/_dynamo/eval_frame.pyi)
- [torch/_dynamo/bytecode_analysis.py](torch/_dynamo/bytecode_analysis.py)
- [torch/_dynamo/cache_size.py](torch/_dynamo/cache_size.py)
- [torch/_dynamo/code_context.py](torch/_dynamo/code_context.py)
- [torch/_dynamo/comprehension_graph_break.py](torch/_dynamo/comprehension_graph_break.py)
- [torch/_dynamo/convert_frame.py](torch/_dynamo/convert_frame.py)
- [torch/_dynamo/graph_bytecode_inputs.py](torch/_dynamo/graph_bytecode_inputs.py)
- [torch/_dynamo/output_graph.py](torch/_dynamo/output_graph.py)
- [torch/_dynamo/pgo.py](torch/_dynamo/pgo.py)
- [torch/_dynamo/polyfills/pytree.py](torch/_dynamo/polyfills/pytree.py)
- [torch/_dynamo/polyfills/tensor.py](torch/_dynamo/polyfills/tensor.py)
- [torch/_dynamo/replay_record.py](torch/_dynamo/replay_record.py)
- [torch/_dynamo/variables/ctx_manager.py](torch/_dynamo/variables/ctx_manager.py)
- [torch/_dynamo/variables/streams.py](torch/_dynamo/variables/streams.py)
- [torch/_functorch/_aot_autograd/streams.py](torch/_functorch/_aot_autograd/streams.py)
- [torch/csrc/dynamo/cache_entry.cpp](torch/csrc/dynamo/cache_entry.cpp)
- [torch/csrc/dynamo/cpython_defs.c](torch/csrc/dynamo/cpython_defs.c)
- [torch/csrc/dynamo/cpython_defs.h](torch/csrc/dynamo/cpython_defs.h)
- [torch/csrc/dynamo/cpython_includes.h](torch/csrc/dynamo/cpython_includes.h)
- [torch/csrc/dynamo/eval_frame.c](torch/csrc/dynamo/eval_frame.c)
- [torch/csrc/dynamo/eval_frame.h](torch/csrc/dynamo/eval_frame.h)
- [torch/csrc/dynamo/eval_frame_cpp.cpp](torch/csrc/dynamo/eval_frame_cpp.cpp)
- [torch/csrc/dynamo/extra_state.cpp](torch/csrc/dynamo/extra_state.cpp)
- [torch/csrc/dynamo/extra_state.h](torch/csrc/dynamo/extra_state.h)
- [torch/csrc/dynamo/framelocals_mapping.cpp](torch/csrc/dynamo/framelocals_mapping.cpp)
- [torch/csrc/dynamo/init.cpp](torch/csrc/dynamo/init.cpp)
- [torch/csrc/utils/python_compat.h](torch/csrc/utils/python_compat.h)

</details>



## Purpose and Scope

This page details how TorchDynamo intercepts Python frame execution using CPython's frame evaluation API (`eval_frame` / `set_eval_frame`), analyzes bytecode of Python functions, and invokes symbolic conversion to build an `OutputGraph`. This mechanism serves as the primary frontend for `torch.compile()`, enabling dynamic tracing, graph capture, nested graph breaks, and resume function generation.

It covers:
- Frame evaluation hook installation and dispatch
- Frame skip logic and caching checks
- Bytecode analysis, cleaning, and transformation utilities
- Symbolic execution orchestration via `InstructionTranslator`
- Nested graph breaks and resume function generation

For related technical details, see:
- Variable tracking and symbolic execution [2.2.2]()
- Guard system and recompilation [2.2.3]()

Sources: [torch/_dynamo/convert_frame.py:1-22](), [torch/_dynamo/eval_frame.py:3-23]()

---

## Frame Evaluation Hook Mechanism

TorchDynamo hooks into CPython's frame evaluation to intercept Python code execution dynamically. This is implemented using PEP 523 (frame evaluation API), allowing Dynamo to inspect, analyze, and rewrite frames at runtime before Python executes their bytecode.

### Hook Installation and Dispatch

- The hook registration is managed via `set_eval_frame` in `torch._dynamo.eval_frame` [torch/_dynamo/eval_frame.py:63-63](). This is a C-extension interface implemented in C++ (`eval_frame_cpp`) that registers a callback with the Python interpreter.
- The `_maybe_set_eval_frame` wrapper provides a safety check via `justknobs_check` to allow disabling the compiler via feature flags [torch/_dynamo/eval_frame.py:176-185]().
- When Python executes a code object, it calls the registered frame evaluation callback instead of the default interpreter eval loop.
- TorchDynamo's callback inspects the frame, performs cache lookups using guard managers, and decides whether to compile or execute eagerly.

**Diagram: Frame Evaluation Dispatch Flow**
```mermaid
graph TD
    UserCode["torch.compile(fn)"] --> SetEvalFrame["torch._dynamo.eval_frame.set_eval_frame()"]
    SetEvalFrame --> CPythonHook["eval_frame_cpp: _PyEval_EvalFrameDefault"]
    CPythonHook --> CheckSkip{"torch._dynamo.eval_frame.skip_code()"}
    CheckSkip -->|Yes| EagerExec["Execute eagerly"]
    CheckSkip -->|No| ConvertFrame["torch._dynamo.convert_frame.ConvertFrame"]
    ConvertFrame --> CacheCheck{"CacheEntry lookup"}
    CacheCheck -->|Yes| ExecuteCompiled["Execute compiled GuardedCode"]
    CacheCheck -->|No| AnalyzeBytecode["torch._dynamo.convert_frame.transform_code_object()"]
    AnalyzeBytecode --> ExecuteCompiled
```
Sources: [torch/_dynamo/eval_frame.py:59-71](), [torch/_dynamo/eval_frame.py:176-185](), [torch/_dynamo/convert_frame.py:11-22]()

### Frame Skip Logic

Dynamo applies strict heuristics to exclude frames from tracing to avoid infinite loops, internal library tracing, or unsupported runtime overhead:

| Skip Reason | Location / Function | Description / Notes |
| :--- | :--- | :--- |
| Internal Dynamo code | `skip_code()` | Frames belonging to `torch._dynamo.*` or compiler internals [torch/_dynamo/eval_frame.py:114-114]() |
| User disable decorators | `torch._dynamo.disable` | Marks specific user functions or modules to run eagerly [torch/_dynamo/decorators.py:90-108]() |
| Recompilation limit hit | `exceeds_recompile_limit` | Stops tracing to prevent performance degradation on unstable code paths [torch/_dynamo/convert_frame.py:101-103]() |
| Valid cached entry | Cache lookup | Matches existing cached `GuardedCode` cache entries [torch/_dynamo/convert_frame.py:105-107]() |

Sources: [torch/_dynamo/eval_frame.py:105-115](), [torch/_dynamo/convert_frame.py:98-103]()

---

## Bytecode Analysis Pipeline

Once a frame is selected for compilation, TorchDynamo analyzes and cleans the Python bytecode before handing it over to the symbolic execution engine.

### Bytecode Extraction and Cleaning

- Bytecode instructions are extracted using Python's standard `dis` module and transformed via `transform_code_object()` [torch/_dynamo/convert_frame.py:96-96]().
- Key transformation utilities include:
  - **Dead Code Removal** (`remove_dead_code`): Eliminates unreachable or ineffective bytecode instructions [torch/_dynamo/convert_frame.py:90-90]().
  - **Exception Table Propagation** (`propagate_inst_exn_table_entries`): Maintains exception handling table entries consistent with modified bytecode structure [torch/_dynamo/convert_frame.py:95-95]().
  - **Jump Optimization** (`remove_pointless_jumps`): Simplifies redundant control flow jumps [torch/_dynamo/convert_frame.py:90-90]().

**Diagram: Bytecode Analysis to Symbolic Execution**
```mermaid
graph TB
    Frame["frame.f_code"] --> Extract["dis.get_instructions()"]
    Extract --> Analysis["Bytecode Analysis Pipeline"]
    
    Analysis --> DeadCode["torch._dynamo.bytecode_analysis.remove_dead_code()"]
    Analysis --> PropExn["torch._dynamo.bytecode_transformation.propagate_inst_exn_table_entries()"]
    Analysis --> JumpOpt["torch._dynamo.bytecode_analysis.remove_pointless_jumps()"]
    
    DeadCode --> Cleaned["torch._dynamo.bytecode_transformation.transform_code_object()"]
    PropExn --> Cleaned
    JumpOpt --> Cleaned
    
    Cleaned --> InstrTranslator["torch._dynamo.symbolic_convert.InstructionTranslator"]
    InstrTranslator --> OutputGraph["torch._dynamo.output_graph.OutputGraph"]
```
Sources: [torch/_dynamo/convert_frame.py:88-97](), [torch/_dynamo/bytecode_transformation.py:91-97]()

---

## Instruction Translation and OutputGraph Construction

The core symbolic execution engine is driven by `InstructionTranslator`, which simulates the Python virtual machine stack using `VariableTracker` abstractions.

### InstructionTranslator Architecture

- Iterates through bytecode instructions, maintaining local variable states (`symbolic_locals`), stack values (`stack`), and exception blocks (`ExceptionStack`) [torch/_dynamo/convert_frame.py:147-153]().
- Interacts directly with `OutputGraph` [torch/_dynamo/output_graph.py:5-20]() to record operations into an underlying FX `Graph` via `SubgraphTracer`.

**Diagram: InstructionTranslator Internal State**
```mermaid
graph TB
    IT["torch._dynamo.symbolic_convert.InstructionTranslator"] --> Stack["self.stack: List[VariableTracker]"]
    IT --> Locals["self.symbolic_locals: Dict[str, VariableTracker]"]
    IT --> Output["self.output: OutputGraph"]
    
    IT --> Run["run()"]
    Run --> Step["step()"]
    
    Step --> OpDispatch{"Opcode Dispatch"}
    OpDispatch --> LoadFast["LOAD_FAST"]
    OpDispatch --> CallFn["CALL_FUNCTION"]
    OpDispatch --> BinaryOp["BINARY_OP"]
    
    LoadFast --> Push["push() VariableTracker"]
    CallFn --> Pop["pop() args & target"]
    BinaryOp --> PopTwo["popn(2) operands"]
    
    Pop --> EmitNode["Emit FX Node"]
    PopTwo --> EmitNode
    EmitNode --> PushResult["push() result VariableTracker"]
```
Sources: [torch/_dynamo/convert_frame.py:147-153](), [torch/_dynamo/output_graph.py:5-20]()

---

## Nested Graph Breaks and Resume Function Generation

When TorchDynamo encounters an unsupported operation, custom object, or side effect that cannot be traced symbolically, it triggers a **graph break**.

### Graph Break Lifecycle
1. **Detection**: `InstructionTranslator` encounters an unsupported construct (e.g., `torch._dynamo.graph_break()` or unknown C extension call).
2. **Graph Compilation**: The accumulated FX graph up to this point is packaged, sent to the compiler backend (e.g., Inductor), and compiled into a native callable.
3. **Resume Function Generation**: Dynamo generates a **resume function** (prefixed with `___torch_dynamo_resume_in_`) containing the remaining bytecode after the graph break point [torch/_dynamo/convert_frame.py:146-146]().
4. **Execution Flow**: The compiled graph executes first, mutating inputs and updating local states, and control seamlessly resumes in the generated bytecode function via the Python interpreter.

Sources: [torch/_dynamo/convert_frame.py:146-146](), [torch/_dynamo/output_graph.py:5-20]()

---

## Summary and Source Citations

- Frame evaluation hook and C++ integration: [torch/_dynamo/eval_frame.py:59-71](), [torch/_dynamo/eval_frame.py:176-185]()
- Bytecode analysis and transformation: [torch/_dynamo/convert_frame.py:88-97](), [torch/_dynamo/bytecode_transformation.py:89-95]()
- InstructionTranslator and OutputGraph: [torch/_dynamo/convert_frame.py:147-153](), [torch/_dynamo/output_graph.py:5-20]()
- Resume execution utilities: [torch/_dynamo/convert_frame.py:146-146]()

---

