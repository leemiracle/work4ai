<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · extra page Guard System and Caching · fetched 2026-11-19 -->

# Guard System and Caching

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



This document describes the guard-based caching mechanism in PaddlePaddle's Symbolic Opcode Translator (SOT). Guards are runtime conditions that enable safe reuse of compiled code by validating that the execution environment matches the assumptions made during compilation. For information about the overall JIT compilation process, see [4.3 JIT Compilation with SOT](#4.3). For details on how bytecode is translated to graphs, see [4.3.1 Bytecode Translation and Graph Construction](#4.3.1).

## Overview

The guard system enables aggressive code caching by recording all assumptions made during compilation and validating them before reusing cached code. When a Python function is first encountered, SOT compiles it to static PIR and records guards that capture the input conditions (tensor shapes, types, etc.). On subsequent invocations, SOT checks these guards: if they pass, the cached compiled code executes; if they fail, SOT compiles a new version with guards appropriate for the new inputs.

**Key Components:**
- **Guard Objects**: Conditions that check runtime properties (shapes, types, values)
- **OpcodeExecutorCache**: Maps code objects to lists of (compiled_code, guard_fn) pairs
- **Guard Chain**: Linked guard checks forming validation logic
- **Guard Tree**: Optimized tree structure for efficient multi-guard checking

Sources: [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:66-148](), [python/paddle/jit/sot/opcode_translator/executor/guard.py:1-100]()

## Guard Architecture

```mermaid
graph TB
    subgraph "Python Layer"
        Frame["Frame Object<br/>f_locals, f_globals"]
        Variables["Variables<br/>TensorVariable, ConstantVariable"]
    end
    
    subgraph "Guard Creation"
        MakeGuard["make_stringified_guard()<br/>make_faster_guard()"]
        StringifiedExpr["StringifiedExpression<br/>Python lambda string"]
        FasterGuard["C++ Guard Objects<br/>ShapeMatchGuard, DtypeMatchGuard"]
    end
    
    subgraph "Guard Storage"
        GuardFn["Guard Function<br/>Callable[[Frame], bool]"]
        GuardChain["GuardChain<br/>list[GuardNodeBase]"]
        GuardTree["GuardTree<br/>Optimized lookup structure"]
    end
    
    subgraph "Guard Checking"
        StringCheck["String-based Check<br/>eval(guard_expr)"]
        FasterCheck["C++ Check<br/>guard->check(value)"]
        TreeLookup["Tree Lookup<br/>O(log n) checking"]
    end
    
    Variables --> MakeGuard
    MakeGuard --> StringifiedExpr
    MakeGuard --> FasterGuard
    StringifiedExpr --> GuardFn
    FasterGuard --> GuardChain
    GuardChain --> GuardTree
    
    Frame --> StringCheck
    Frame --> FasterCheck
    Frame --> TreeLookup
    
    GuardFn --> StringCheck
    GuardChain --> FasterCheck
    GuardTree --> TreeLookup
```

**Guard Checking Paths:**
1. **String-based (Legacy)**: Evaluates Python lambda expressions
2. **Faster Guards**: Uses C++ implementations for performance
3. **Guard Tree**: Optimized multi-guard validation with early exit

Sources: [python/paddle/jit/sot/opcode_translator/executor/guard.py:25-150](), [paddle/fluid/pybind/sot/guards.h:33-120]()

## Guard Types

The system provides specialized guard implementations for different validation requirements:

### C++ Guard Implementations

| Guard Type | Purpose | Check Logic |
|------------|---------|-------------|
| `TypeMatchGuard` | Validates object type | `Py_TYPE(value) == expected_` |
| `IdMatchGuard` | Validates object identity | `value == expected_` |
| `ValueMatchGuard` | Validates object value equality | `PyObject_Equal(value, expected_value_)` |
| `ShapeMatchGuard` | Validates tensor shape | Checks each dimension, allows dynamic dims |
| `DtypeMatchGuard` | Validates tensor dtype | `tensor->type() == expected_` |
| `LengthMatchGuard` | Validates sequence length | `PySequence_Size(value) == expected_` |
| `LayerMatchGuard` | Validates Layer identity and training mode | `value == layer_ptr_ && training_match` |
| `AttributeMatchGuard` | Validates object attribute | `getattr(value, attr_name) == attr_ptr_` |

**Dynamic Shape Handling:**

```mermaid
graph LR
    Shape["Tensor Shape<br/>[2, -1, 3]"]
    Expected["Expected Shape<br/>[2, std::nullopt, 3]"]
    
    Shape --> Check["check_shape()"]
    Expected --> Check
    MinSize["min_non_specialized_number"] --> Check
    
    Check --> StaticDim["Static Dims:<br/>exact match required"]
    Check --> DynamicDim["Dynamic Dims:<br/>≥ min_non_specialized_number"]
```

For dynamic dimensions (represented as `std::nullopt`), the guard checks that the actual dimension is at least `min_non_specialized_number` (configurable via `ENV_SOT_SPECIALIZED_DIM_NUMBERS`). Static dimensions require exact matches.

Sources: [paddle/fluid/pybind/sot/guards.cc:60-162](), [paddle/fluid/pybind/sot/guards.h:81-167]()

### Guard Expression Generation

Variables implement guard creation through two methods:

```mermaid
graph TB
    Variable["VariableBase"]
    
    Variable --> StringGuard["make_stringified_guard()"]
    Variable --> FasterGuard["make_faster_guard()"]
    
    StringGuard --> StringExpr["StringifiedExpression<br/>expr: lambda frame: ...]"]
    StringGuard --> FreeVars["free_vars: dict[str, Any]"]
    
    FasterGuard --> GuardNode["GuardNode"]
    FasterGuard --> ExprNode["ExprNode<br/>trace_value_from_frame()"]
    
    StringExpr --> Compile["compile(expr, '<string>', 'eval')"]
    GuardNode --> CppCheck["C++ guard->check(value)"]
```

**TensorVariable Guard Example:**

[python/paddle/jit/sot/opcode_translator/executor/variables/basic.py:529-574]() shows how `TensorVariable` creates faster guards:

```python
@check_faster_guard
def make_faster_guard(self):
    expr_node = self.tracker.guard_tree_expr_node()
    meta = self.origin_meta.unwrap_unsafe()
    return [
        # Check shape
        GuardNode(ShapeMatchGuard(meta.shape, min_non_specialized_number), [expr_node]),
        # Check dtype
        GuardNode(DtypeMatchGuard(meta.dtype), [expr_node]),
        # Check stop_gradient
        GuardNode(ValueMatchGuard(meta.stop_gradient), 
                 [AttributeExprNode(expr_node, "stop_gradient")]),
        # Check dist info
        TensorDistMetaMatchGuardNode(meta.dist_info, [expr_node, ...]),
    ]
```

Sources: [python/paddle/jit/sot/opcode_translator/executor/variables/basic.py:529-690](), [python/paddle/jit/sot/opcode_translator/executor/guard.py:150-250]()

## Cache System Architecture

```mermaid
graph TB
    subgraph "OpcodeExecutorCache Singleton"
        Cache["cache: dict[CodeType, tuple]"]
        TranslateCount["translate_count: int"]
        SymbolicInputs["code_symbolic_inputs<br/>Track dynamic axes"]
        CompileTime["compile_time_stats<br/>Per-code compilation time"]
        HitCount["consecutive_cache_hit_count<br/>Fast path tracking"]
    end
    
    subgraph "Cache Entry"
        GuardedFns["GuardedFunctions<br/>list[(CustomCode, Guard)]"]
        TreeStructure["GuardTree<br/>Optimized lookup"]
    end
    
    subgraph "Lookup Process"
        Check1["Check cache size limit<br/>MAX_CACHE_SIZE=20"]
        Check2["Try fast path<br/>threshold=32 hits"]
        Check3["Guard tree lookup"]
        Check4["Fallback: linear scan"]
    end
    
    Cache --> GuardedFns
    Cache --> TreeStructure
    
    GuardedFns --> Check1
    Check1 --> Check2
    Check2 --> Check3
    Check3 --> Check4
```

**Cache Lookup Flow:**

The `OpcodeExecutorCache.__call__()` method implements the cache lookup:

1. **First Call**: Code not in cache → translate and create initial guard
2. **Cache Hit Path**: 
   - Check if fast path enabled (32+ consecutive hits) → return first cached code
   - Otherwise, proceed to guard checking
3. **Guard Validation**:
   - Try guard tree lookup (if enabled)
   - Fallback to linear guard checking
   - On success, return cached `CustomCode`
4. **Cache Miss**: All guards failed → translate new version

Sources: [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:124-148](), [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:158-241]()

## Cache Entry Structure

```mermaid
graph LR
    Code["types.CodeType<br/>Python function bytecode"]
    
    CacheEntry["Cache Entry"]
    
    Code --> CacheEntry
    
    CacheEntry --> GuardedFns["GuardedFunctions"]
    CacheEntry --> Tree["GuardTree"]
    
    GuardedFns --> Entry1["(CustomCode1, Guard1)"]
    GuardedFns --> Entry2["(CustomCode2, Guard2)"]
    GuardedFns --> EntryN["(CustomCodeN, GuardN)"]
    
    Tree --> Chain1["GuardChain1"]
    Tree --> Chain2["GuardChain2"]
    Tree --> ChainN["GuardChainN"]
```

Each code object maps to:
- **GuardedFunctions**: List of (compiled_code, guard_function) pairs, one per input specialization
- **GuardTree**: C++ tree structure for efficient guard validation across specializations

Maximum 20 specializations per code object (`MAX_CACHE_SIZE`).

Sources: [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:76-82]()

## Guard Creation Process

```mermaid
sequenceDiagram
    participant Executor as OpcodeExecutor
    participant Graph as FunctionGraph
    participant Vars as Input Variables
    participant Guards as Guard System
    
    Executor->>Graph: compile_graph(ret_vars)
    Graph->>Graph: _find_tensor_inputs()
    Graph->>Vars: make_faster_guard()
    Vars->>Guards: Create GuardNodes
    Guards-->>Vars: GuardChain
    Vars-->>Graph: GuardChain list
    Graph->>Graph: Build GuardTree
    Graph-->>Executor: (compiled_fn, guard_chain)
    Executor->>Executor: Cache entry with guards
```

**Detailed Flow:**

1. **Translation**: `OpcodeExecutor.run()` simulates bytecode execution
2. **Graph Compilation**: `FunctionGraph.compile_graph()` extracts input/output tensors
3. **Guard Creation**: 
   - `FunctionGraph.guard_chain` property aggregates guards from all inputs
   - Calls `find_traceable_vars()` to find variables needing guards
   - Each variable's `make_faster_guard()` creates specialized guard nodes
4. **Cache Storage**: Store (compiled_code, guard_fn, guard_chain) tuple

Sources: [python/paddle/jit/sot/opcode_translator/executor/function_graph.py:353-383](), [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:347-364]()

## Guard Checking Mechanisms

### Stringified Guard (Legacy)

[python/paddle/jit/sot/opcode_translator/executor/guard.py:200-250]() implements string-based guards:

```python
def make_guard(guards: list[StringifiedExpression]) -> Guard:
    """Creates a callable guard function from string expressions"""
    expr_string = " and ".join(guard.inlined_expr for guard in guards)
    guard_fn = eval(f"lambda frame: {expr_string}", free_vars)
    guard_fn.expr = expr_string
    return guard_fn
```

**Guard Expression Example:**
```python
lambda frame: (
    len(frame.f_locals['x'].shape) == 2 and
    frame.f_locals['x'].shape[0] == 4 and
    frame.f_locals['x'].dtype == paddle.float32 and
    frame.f_locals['x'].stop_gradient == True
)
```

### Faster Guard (C++)

[paddle/fluid/pybind/sot/guards.cc:99-162]() implements efficient C++ guards:

```cpp
bool ShapeMatchGuard::check(PyObject* value) {
    auto tensor = GetTensorFromPyObject(value);
    HANDLE_NULL_TENSOR(tensor);
    auto shape = tensor->shape();
    return check_shape<std::vector<int64_t>>(
        expected_, shape.size(), shape, min_non_specialized_number_);
}
```

**Performance Characteristics:**
- **String Guards**: ~100-500μs per check (Python eval overhead)
- **Faster Guards**: ~1-10μs per check (C++ direct comparison)
- **Guard Tree**: Amortized O(log n) with early exit

Sources: [paddle/fluid/pybind/sot/guards.cc:99-162](), [python/paddle/jit/sot/opcode_translator/executor/guard.py:200-280]()

### Guard Tree Optimization

The `GuardTree` (C++ implementation) provides O(log n) guard checking:

```mermaid
graph TB
    Root["Root Node"]
    
    Root --> Check1["Guard Check 1<br/>Type Match"]
    
    Check1 -->|Pass| Check2A["Guard Check 2A<br/>Shape Match [4, 8]"]
    Check1 -->|Fail| Return1["Return None"]
    
    Check2A -->|Pass| Cache1["Cache Index: 0"]
    Check2A -->|Fail| Check2B["Guard Check 2B<br/>Shape Match [8, 16]"]
    
    Check2B -->|Pass| Cache2["Cache Index: 1"]
    Check2B -->|Fail| Return2["Return None"]
```

**Benefits:**
- Early exit on first guard failure
- Shared guard checks across specializations
- Reduces redundant validation

Enabled via `ENV_SOT_ENABLE_GUARD_TREE=1`.

Sources: [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:200-241]()

## Cache Lookup Algorithm

```mermaid
flowchart TD
    Start["lookup(frame, guarded_fns, guard_tree)"]
    
    CheckSize["len(guarded_fns) >= MAX_CACHE_SIZE?"]
    CheckFast["Fast path enabled?<br/>consecutive hits ≥ 32"]
    TreeEnabled["Guard tree enabled?"]
    TreeLookup["cache_index = guard_tree.lookup(frame)"]
    TreeFound["cache_index is not None?"]
    LinearScan["Linear scan guarded_fns"]
    GuardPass["guard_fn(frame) == True?"]
    CompileLimit["Compile time limit reached?"]
    Translate["translate(frame)"]
    AddCache["Add to guarded_fns and guard_tree"]
    
    Start --> CheckSize
    CheckSize -->|Yes| ReturnNone["Return CustomCode(None, False)"]
    CheckSize -->|No| CheckFast
    CheckFast -->|Yes| ReturnFirst["Return guarded_fns[0][0]"]
    CheckFast -->|No| TreeEnabled
    TreeEnabled -->|Yes| TreeLookup
    TreeEnabled -->|No| LinearScan
    TreeLookup --> TreeFound
    TreeFound -->|Yes| ReturnCached["Return guarded_fns[cache_index][0]"]
    TreeFound -->|No| CompileLimit
    LinearScan --> GuardPass
    GuardPass -->|Yes| ReturnCached
    GuardPass -->|No| NextGuard["Try next guard"]
    NextGuard --> LinearScan
    NextGuard -->|All failed| CompileLimit
    CompileLimit -->|Yes| ReturnNone
    CompileLimit -->|No| Translate
    Translate --> AddCache
    AddCache --> ReturnNew["Return new CustomCode"]
```

**Cache Limits:**

| Parameter | Default | Environment Variable |
|-----------|---------|---------------------|
| Max cache entries per code | 20 | `MAX_CACHE_SIZE` |
| Max compile time per code | 40s | `MAX_COMPILE_TIME_PER_CODE` |
| Max total compile time | 15 min | `MAX_COMPILE_TIME_TOTAL` |
| Fast path threshold | 32 hits | `CACHE_HIT_FASTPATH_THRESHOLD` |

Sources: [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:158-341]()

## Guard Validation Modes

The system supports multiple validation modes controlled by environment variables:

### Strict Guard Check Mode

Enabled via `ENV_SOT_ENABLE_STRICT_GUARD_CHECK=1`:

```python
if enable_strict_guard:
    mirror_guard_result = guard_fn.mirror_guard(frame)  # String-based
    guard_result = guard_fn(frame)  # Faster guard
    assert mirror_guard_result == guard_result, "Guard mismatch!"
```

Validates that string-based and C++ guards produce identical results. Used for testing and debugging.

### Guard Tree Mode

Enabled via `ENV_SOT_ENABLE_GUARD_TREE=1`:

```python
cache_index = guard_tree.lookup(frame)
if cache_index is not None:
    return guarded_fns[cache_index][0]
```

Uses optimized tree structure instead of linear guard checking.

### Unsafe Cache Fast Path

Enabled via `ENV_SOT_UNSAFE_CACHE_FASTPATH=1`:

After 32 consecutive cache hits on the same entry:
```python
if consecutive_cache_hit_count[code] >= 32:
    return guarded_fns[0][0]  # Skip all guard checks
```

**Risk**: May return stale code if guards would have failed. Only safe in inference scenarios with stable inputs.

Sources: [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:184-198](), [python/paddle/jit/sot/utils/envs.py:126-162]()

## Dynamic Shape Support

```mermaid
graph TB
    Input["Input Tensor<br/>shape=[B, 128]"]
    Analyse["analyse_dynamic_axes()<br/>Identify symbolic dimensions"]
    Tracker["Tracker.trace_value_from_frame()"]
    SymbolicInputs["code_symbolic_inputs[code]"]
    
    Input --> Analyse
    Analyse --> Tracker
    Tracker --> SymbolicInputs
    
    Analyse --> DynamicAxes["dynamic_axes = [0]"]
    
    DynamicAxes --> MetaInfo["MetaInfo<br/>shape=[SymbolicInt(B), 128]"]
    MetaInfo --> Guard["ShapeMatchGuard<br/>expected=[nullopt, 128]"]
    
    Guard --> Check["check_shape():<br/>actual[0] ≥ min_number<br/>actual[1] == 128"]
```

**Dynamic Shape Guard Creation:**

[python/paddle/jit/sot/opcode_translator/executor/variables/basic.py:454-481]() shows how `TensorVariable` identifies dynamic axes:

1. Call `analyse_dynamic_axes()` during initialization
2. Extract shape dimensions that are `SymbolicVariable`
3. Store mapping in `OpcodeExecutorCache.code_symbolic_inputs`
4. Create guards with `std::nullopt` for dynamic dimensions

**Min Non-Specialized Number:**

Controlled by `ENV_SOT_SPECIALIZED_DIM_NUMBERS` (default: "0"). Dynamic dimensions must be ≥ this value. Set to higher values to avoid specializing on small dimensions like batch size 1.

Sources: [python/paddle/jit/sot/opcode_translator/executor/variables/basic.py:454-481](), [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:95-99]()

## Cache Management and Statistics

### Cache State Management

[python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:95-122]() provides cache introspection:

```python
class OpcodeExecutorCache:
    def get_symbolic_inputs(self, code):
        """Get tracked dynamic axes for a code object"""
        return self.code_symbolic_inputs.get(code, {})
    
    def clear(self):
        """Clear all cached compilations"""
        self.cache.clear()
        self.translate_count = 0
        self.code_symbolic_inputs.clear()
        self.compile_time_stats.clear()
    
    def dump_state(self):
        """Serialize cache state"""
        return {
            "cache": self.cache,
            "translate_count": self.translate_count,
            "code_symbolic_inputs": self.code_symbolic_inputs,
            "compile_time_stats": self.compile_time_stats,
        }
```

### Compilation Time Tracking

```mermaid
graph LR
    Translate["translate(frame)"]
    Start["time.time()"]
    Compile["Compile graph"]
    End["time.time()"]
    
    Translate --> Start
    Start --> Compile
    Compile --> End
    End --> UpdateStats["compile_time_stats[code] += elapsed"]
    
    UpdateStats --> CheckPerCode["elapsed ≥ MAX_COMPILE_TIME_PER_CODE?"]
    UpdateStats --> CheckTotal["total ≥ MAX_COMPILE_TIME_TOTAL?"]
    
    CheckPerCode -->|Yes| SkipCompile["Return CustomCode(None, False)"]
    CheckTotal -->|Yes| SkipCompile
```

Prevents excessive compilation time when a function has many input variations.

Sources: [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:139-147](), [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:210-235]()

## Guard Error Analysis

The cache provides debugging utilities to analyze guard failures:

[python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:366-450]() implements guard analysis:

```python
def analyse_guard_error(self, guard_fn, frame):
    """Compare expected vs actual values when guard fails"""
    for free_var_name, expected_value in guard_fn.__globals__.items():
        try:
            actual_value = eval(free_var_name, frame.f_globals, frame.f_locals)
            if actual_value != expected_value:
                print(f"[Cache] Guard mismatch: {free_var_name}")
                print(f"  Expected: {expected_value}")
                print(f"  Actual: {actual_value}")
        except Exception:
            pass
```

**Output Example:**
```
[Cache] Guard mismatch: ___t_0
  Expected: TensorMeta(shape=[4, 8], dtype=float32)
  Actual: TensorMeta(shape=[8, 16], dtype=float32)
```

Helps developers understand why cache misses occur.

Sources: [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:366-450]()

## Integration with Translation Pipeline

```mermaid
sequenceDiagram
    participant Frame as Python Frame
    participant Cache as OpcodeExecutorCache
    participant Executor as OpcodeExecutor
    participant Graph as FunctionGraph
    
    Frame->>Cache: __call__(frame)
    
    alt First call
        Cache->>Cache: translate(frame)
        Cache->>Executor: Create OpcodeExecutor
        Executor->>Graph: Build FunctionGraph
        Graph->>Graph: compile_graph()
        Graph-->>Cache: (compiled_fn, guard_chain)
        Cache-->>Frame: CustomCode
    else Cache hit
        Cache->>Cache: lookup(frame, guarded_fns, guard_tree)
        Cache->>Cache: Check guards
        Cache-->>Frame: Cached CustomCode
    else Cache miss
        Cache->>Cache: translate(frame)
        Cache->>Cache: Append new guard
        Cache-->>Frame: New CustomCode
    end
```

The guard system integrates at the entry point of SOT translation via `OpcodeExecutorCache.__call__()`, which is installed as the `eval_frame` callback in CPython.

Sources: [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:124-148](), [paddle/fluid/pybind/sot/eval_frame.cc:1-200]()

---

