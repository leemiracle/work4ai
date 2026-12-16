<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · extra page PIR Architecture and Python Bindings · fetched 2026-11-19 -->

# PIR Architecture and Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddle/fluid/pir/dialect/distributed/transforms/dist_to_dense_pass.cc](paddle/fluid/pir/dialect/distributed/transforms/dist_to_dense_pass.cc)
- [paddle/fluid/pybind/pir.cc](paddle/fluid/pybind/pir.cc)
- [paddle/phi/kernels/gpu/nop_kernel.cu](paddle/phi/kernels/gpu/nop_kernel.cu)
- [python/paddle/distributed/auto_parallel/api.py](python/paddle/distributed/auto_parallel/api.py)
- [python/paddle/distributed/auto_parallel/constants.py](python/paddle/distributed/auto_parallel/constants.py)
- [python/paddle/distributed/auto_parallel/sharding.py](python/paddle/distributed/auto_parallel/sharding.py)
- [python/paddle/distributed/auto_parallel/static/dist_context.py](python/paddle/distributed/auto_parallel/static/dist_context.py)
- [python/paddle/distributed/auto_parallel/static/dist_op.py](python/paddle/distributed/auto_parallel/static/dist_op.py)
- [python/paddle/distributed/auto_parallel/static/engine.py](python/paddle/distributed/auto_parallel/static/engine.py)
- [python/paddle/distributed/auto_parallel/static/helper.py](python/paddle/distributed/auto_parallel/static/helper.py)
- [python/paddle/distributed/auto_parallel/static/mix_to_dist_pass.py](python/paddle/distributed/auto_parallel/static/mix_to_dist_pass.py)
- [python/paddle/distributed/auto_parallel/static/parallelizer_v2.py](python/paddle/distributed/auto_parallel/static/parallelizer_v2.py)
- [python/paddle/distributed/auto_parallel/static/pir_pass.py](python/paddle/distributed/auto_parallel/static/pir_pass.py)
- [python/paddle/distributed/auto_parallel/static/utils.py](python/paddle/distributed/auto_parallel/static/utils.py)
- [python/paddle/distributed/passes/__init__.py](python/paddle/distributed/passes/__init__.py)
- [python/paddle/distributed/passes/auto_parallel_gradient_merge.py](python/paddle/distributed/passes/auto_parallel_gradient_merge.py)
- [python/paddle/distributed/passes/auto_parallel_master_grad.py](python/paddle/distributed/passes/auto_parallel_master_grad.py)
- [python/paddle/distributed/passes/pass_utils.py](python/paddle/distributed/passes/pass_utils.py)
- [python/paddle/distributed/passes/pipeline_scheduler_pass/__init__.py](python/paddle/distributed/passes/pipeline_scheduler_pass/__init__.py)
- [python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_1f1b.py](python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_1f1b.py)
- [python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_eager_1f1b.py](python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_eager_1f1b.py)
- [python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_fthenb.py](python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_fthenb.py)
- [python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_pass_base.py](python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_pass_base.py)
- [python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_vpp.py](python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_vpp.py)
- [python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_zero_bubble.py](python/paddle/distributed/passes/pipeline_scheduler_pass/pipeline_zero_bubble.py)
- [python/paddle/jit/dy2static/pir_partial_program.py](python/paddle/jit/dy2static/pir_partial_program.py)
- [python/paddle/jit/dy2static/utils.py](python/paddle/jit/dy2static/utils.py)
- [python/paddle/jit/marker.py](python/paddle/jit/marker.py)
- [test/auto_parallel/hybrid_strategy/semi_auto_llama_dataloader.py](test/auto_parallel/hybrid_strategy/semi_auto_llama_dataloader.py)
- [test/auto_parallel/hybrid_strategy/semi_auto_parallel_sharding_stage_1.py](test/auto_parallel/hybrid_strategy/semi_auto_parallel_sharding_stage_1.py)
- [test/auto_parallel/hybrid_strategy/semi_auto_parallel_sharding_stage_2.py](test/auto_parallel/hybrid_strategy/semi_auto_parallel_sharding_stage_2.py)
- [test/auto_parallel/hybrid_strategy/semi_auto_parallel_sharding_stage_3.py](test/auto_parallel/hybrid_strategy/semi_auto_parallel_sharding_stage_3.py)
- [test/auto_parallel/pir/1F1B_pass_unittest_pir.py](test/auto_parallel/pir/1F1B_pass_unittest_pir.py)
- [test/auto_parallel/pir/CMakeLists.txt](test/auto_parallel/pir/CMakeLists.txt)
- [test/auto_parallel/pir/auto_parallel_double_triple_grad.py](test/auto_parallel/pir/auto_parallel_double_triple_grad.py)
- [test/auto_parallel/pir/mlp_demo.py](test/auto_parallel/pir/mlp_demo.py)
- [test/auto_parallel/pir/sharding_tensor_fusion_save_load.py](test/auto_parallel/pir/sharding_tensor_fusion_save_load.py)
- [test/auto_parallel/pir/test_auto_parallel_double_and_triple_grad.py](test/auto_parallel/pir/test_auto_parallel_double_and_triple_grad.py)
- [test/auto_parallel/pir/test_pipeline_scheduler_1f1b_pir.py](test/auto_parallel/pir/test_pipeline_scheduler_1f1b_pir.py)
- [test/auto_parallel/pir/test_pir_1f1b_plan.py](test/auto_parallel/pir/test_pir_1f1b_plan.py)
- [test/auto_parallel/pir/test_sharding_tensor_fusion_save_load.py](test/auto_parallel/pir/test_sharding_tensor_fusion_save_load.py)
- [test/auto_parallel/pir/test_static_pir_program.py](test/auto_parallel/pir/test_static_pir_program.py)
- [test/auto_parallel/pir/vpp_pass_unittest_pir.py](test/auto_parallel/pir/vpp_pass_unittest_pir.py)
- [test/auto_parallel/semi_auto_parallel_sharding_stage_1.py](test/auto_parallel/semi_auto_parallel_sharding_stage_1.py)
- [test/auto_parallel/semi_auto_parallel_sharding_stage_2.py](test/auto_parallel/semi_auto_parallel_sharding_stage_2.py)
- [test/auto_parallel/semi_auto_parallel_sharding_stage_3.py](test/auto_parallel/semi_auto_parallel_sharding_stage_3.py)
- [test/dygraph_to_static/test_convert_call.py](test/dygraph_to_static/test_convert_call.py)
- [test/sot/test_user_specified_dynamic_dims.py](test/sot/test_user_specified_dynamic_dims.py)

</details>



This document describes PaddlePaddle's Program Intermediate Representation (PIR) architecture and how it is exposed to Python through bindings. PIR is the core intermediate representation used throughout PaddlePaddle for representing computation graphs, enabling optimizations, and supporting distributed execution.

For information about PIR transformation passes, see [2.3.2](#2.3.2). For JIT compilation using PIR, see [4.3](#4.3). For distributed training with PIR, see [5](#5).

## Overview

PIR serves as the central abstraction layer between high-level Python APIs and low-level execution engines. It provides:

- A unified representation for both static and dynamic computation graphs
- Support for operator-level and program-level transformations
- Integration with distributed attributes for auto-parallel execution
- Python bindings for inspection and manipulation

The PIR system is implemented in C++ and exposed to Python through PyBind11 bindings located in [paddle/fluid/pybind/pir.cc]().

## Core PIR Data Structures

### Program Structure Hierarchy

PIR programs follow a hierarchical structure where a `Program` contains one or more `Block`s, each `Block` contains `Operation`s, and each `Operation` produces `Value`s.

```mermaid
graph TB
    Program["Program<br/>(pir::Program)"]
    ModuleOp["Module Operation<br/>(top-level container)"]
    Block["Block<br/>(pir::Block)"]
    Op1["Operation 1<br/>(pir::Operation)"]
    Op2["Operation 2<br/>(pir::Operation)"]
    Op3["Operation 3<br/>(pir::Operation)"]
    Val1["Value (Result)<br/>(pir::Value)"]
    Val2["Value (Result)<br/>(pir::Value)"]
    Val3["Value (Result)<br/>(pir::Value)"]
    
    Program --> ModuleOp
    ModuleOp --> Block
    Block --> Op1
    Block --> Op2
    Block --> Op3
    Op1 --> Val1
    Op2 --> Val2
    Op3 --> Val3
    
    Op2 -.uses.-> Val1
    Op3 -.uses.-> Val1
    Op3 -.uses.-> Val2
```

**Diagram: PIR Hierarchical Structure**

Sources: [paddle/fluid/pybind/pir.cc:413-700]()

### Program (`pir::Program`)

The `Program` class represents a complete computational graph. It is the top-level container that holds all operations and their relationships.

**Key Python Methods:**

| Method | Description |
|--------|-------------|
| `__init__()` | Creates a new program with `IrContext` |
| `global_block()` | Returns the main block containing operations |
| `clone()` | Creates a deep copy of the program |
| `list_vars()` | Returns all values (variables) in the program |
| `num_ops` | Returns the total number of operations |
| `get_value_by_op_id(op_ids)` | Retrieves values produced by specific operations |
| `get_parameter_value_by_name(name)` | Gets parameter value by name |

**Program Attributes:**

- `random_seed` / `_seed`: Random seed for reproducibility
- `num_blocks`: Total number of blocks in the program
- `parameters_num()`: Number of parameter values

Sources: [paddle/fluid/pybind/pir.cc:413-700]()

### Block (`pir::Block`)

A `Block` represents a sequence of operations. Most programs have a single global block, but control flow operations (like `if`, `while`) introduce nested blocks.

**Key Python Methods:**

| Method | Description |
|--------|-------------|
| `ops` | Property returning list of operations in the block |
| `num_ops()` | Returns number of operations |
| `args()` | Returns positional block arguments |
| `kwargs()` | Returns keyword block arguments |
| `add_arg(type)` | Adds a new positional argument |
| `add_kwarg(name, type)` | Adds a new keyword argument |
| `remove_op(op)` | Removes an operation from the block |
| `move_op(op, offset)` | Moves operation to specific position |
| `all_parameters()` | Returns all parameter values in the block |

**Context Manager Support:**

Blocks support Python context manager protocol for setting insertion points:

```python
with block:
    # Operations created here are inserted at block end
    pass
```

Sources: [paddle/fluid/pybind/pir.cc:715-860]()

### Operation (`pir::Operation`)

An `Operation` represents a single computation or control flow instruction. Operations consume input `Value`s through operands and produce output `Value`s as results.

**Key Python Methods:**

| Method | Description |
|--------|-------------|
| `name()` | Returns operation type name (e.g., "pd_op.matmul") |
| `num_operands()` | Number of input operands |
| `num_results()` | Number of output results |
| `operand(index)` | Returns specific operand |
| `result(index)` | Returns specific result value |
| `operands()` | Returns all operands |
| `results()` | Returns all result values |
| `get_parent_block()` | Returns containing block |
| `has_attr(name)` | Checks if attribute exists |
| `str_attr(name)`, `int_attr(name)` | Gets typed attributes |
| `set_bool_attr(name, value)` | Sets boolean attribute |

**Distributed Attributes:**

Operations can have distributed attributes for auto-parallel execution:

- `dist_attr`: Distributed operation attribute
- `op_role`: Role in forward/backward/optimization

Sources: [paddle/fluid/pybind/pir.cc:890-1076]()

### Value (`pir::Value`)

A `Value` represents the result of an operation or a block argument. Values are used as inputs to subsequent operations, forming the data flow graph.

**Key Python Methods:**

| Method | Description |
|--------|-------------|
| `get_defining_op()` | Returns the operation that produced this value |
| `initialized()` | Checks if value is properly initialized |
| `is_dense_tensor_type()` | Checks if value is a dense tensor |
| `replace_all_uses_with(other)` | Replaces all uses with another value |
| `type()` | Returns the type of the value |
| `set_type(type)` | Sets the type of the value |
| `all_used_ops()` | Returns all operations that use this value |

**Special Value Types:**

- `OpResult`: Value produced by an operation
- `BlockArgument`: Value passed as block argument
- Position arguments (indexed) vs keyword arguments (named)

Sources: [paddle/fluid/pybind/pir.cc:1078-1218]()

## Python Bindings Implementation

### PyBind11 Binding Architecture

```mermaid
graph LR
    Python["Python Layer<br/>paddle.pir"]
    PyBind["PyBind11 Bindings<br/>paddle/fluid/pybind/pir.cc"]
    CoreIR["PIR Core C++<br/>pir::Program, pir::Operation"]
    
    Python --> PyBind
    PyBind --> CoreIR
    
    PyBind -.exposes.-> Program["Program class"]
    PyBind -.exposes.-> Block["Block class"]
    PyBind -.exposes.-> Operation["Operation class"]
    PyBind -.exposes.-> Value["Value class"]
    PyBind -.exposes.-> Type["Type classes"]
    PyBind -.exposes.-> Attribute["Attribute classes"]
```

**Diagram: PyBind11 Binding Architecture**

The bindings are organized into separate functions:

- `BindProgram(py::module*)` - Program bindings
- `BindBlock(py::module*)` - Block bindings  
- `BindOperation(py::module*)` - Operation bindings
- `BindValue(py::module*)` - Value bindings
- `BindType(py::module*)` - Type system bindings
- `BindAttribute(py::module*)` - Attribute bindings
- `BindUtils(py::module*)` - Utility functions

Sources: [paddle/fluid/pybind/pir.cc:1-150]()

### Type System

PIR supports various tensor and container types exposed through Python bindings:

**Tensor Types:**

| C++ Type | Python Access | Description |
|----------|---------------|-------------|
| `DenseTensorType` | `paddle.pir.DenseTensorType` | Standard dense tensor |
| `SelectedRowsType` | `paddle.pir.SelectedRowsType` | Sparse tensor with selected rows |
| `DenseTensorArrayType` | `paddle.pir.DenseTensorArrayType` | Array of dense tensors |
| `SparseCooTensorType` | `paddle.pir.SparseCooTensorType` | COO sparse tensor |
| `SparseCsrTensorType` | `paddle.pir.SparseCsrTensorType` | CSR sparse tensor |

**Distributed Types:**

- `DistDenseTensorType`: Distributed tensor with sharding information
- Includes `process_mesh` and `placements` for distributed execution

Sources: [paddle/fluid/pybind/pir.cc:1220-1450]()

### Attribute System

Attributes store metadata and configuration for operations:

**Common Attribute Types:**

| C++ Type | Python Type | Usage |
|----------|-------------|-------|
| `BoolAttribute` | `bool` | Boolean flags |
| `Int32Attribute`, `Int64Attribute` | `int` | Integer values |
| `FloatAttribute`, `DoubleAttribute` | `float` | Floating point values |
| `StrAttribute` | `str` | String values |
| `ArrayAttribute` | `list` | Arrays of attributes |
| `IntArrayAttribute` | `paddle.dialect.IntArrayAttribute` | Integer array (shape, etc.) |
| `PlaceAttribute` | `paddle.dialect.PlaceAttribute` | Device placement |

**Distributed Attributes:**

- `TensorDistAttribute`: Distribution strategy for tensors
- `OperationDistAttribute`: Distribution strategy for operations
- Includes `process_mesh`, `dims_mapping`, `partial_dims`

Sources: [paddle/fluid/pybind/pir.cc:1452-1800]()

## Working with PIR in Python

### Program Creation and Manipulation

Programs can be created, cloned, and modified:

```python
# Create new program
program = paddle.pir.Program()

# Access global block
block = program.global_block()

# Clone program
cloned = program.clone()

# Clone with value mapping
mapper = paddle.pir.IrMapping()
cloned = program.clone(mapper)
```

**IrMapping for Cloning:**

The `IrMapping` class tracks value correspondences during cloning:

- `add(from_value, to_value)`: Adds mapping entry
- `look_up(value)`: Retrieves mapped value
- `has(value)`: Checks if mapping exists

Sources: [paddle/fluid/pybind/pir.cc:862-874]()

### Querying and Traversal

```mermaid
graph TB
    Program["program = paddle.pir.Program()"]
    GetBlock["block = program.global_block()"]
    GetOps["ops = block.ops"]
    IterOps["for op in ops:"]
    GetResults["results = op.results()"]
    GetOperands["operands = op.operands()"]
    
    Program --> GetBlock
    GetBlock --> GetOps
    GetOps --> IterOps
    IterOps --> GetResults
    IterOps --> GetOperands
    
    GetResults --> CheckType["if result.is_dense_tensor_type()"]
    GetOperands --> CheckSource["source = operand.source()"]
```

**Diagram: Common PIR Traversal Pattern**

**Value Name Analysis:**

PIR provides utilities for working with named values through the `name_analysis` module:

- `GetValueFirstName(value)`: Gets primary name of a value
- `GetAllNamedValues(program)`: Returns all named values
- `GetParameterValueByName(program, name)`: Finds parameter by name
- `GetOutputValueByName(program, name)`: Finds output by name

Sources: [paddle/fluid/pybind/pir.cc:514-607]()

### Program Pruning

PIR supports pruning unused operations:

```python
# Prune to specific outputs
program._prune(target_values)

# Prune with custom inputs
program._prune_with_input(input_values, output_values)
```

The pruning process:
1. Marks all operations reachable from output values
2. Replaces input values with `DataOp` operations
3. Removes unreachable operations

Sources: [paddle/fluid/pybind/pir.cc:245-347]()

## Integration with Distributed Training

### Distributed Attributes on PIR

PIR integrates tightly with PaddlePaddle's auto-parallel system through distributed attributes:

```mermaid
graph TB
    Op["Operation<br/>(e.g., pd_op.matmul)"]
    OpDistAttr["op.dist_attr<br/>(OperationDistAttribute)"]
    
    OpDistAttr --> ProcessMesh["process_mesh<br/>Topology of devices"]
    OpDistAttr --> OperandAttrs["operand attrs<br/>Input distribution"]
    OpDistAttr --> ResultAttrs["result attrs<br/>Output distribution"]
    OpDistAttr --> ChunkId["chunk_id<br/>Pipeline stage"]
    
    OperandAttrs --> TensorDist1["TensorDistAttribute<br/>dims_mapping: [-1, 0]"]
    ResultAttrs --> TensorDist2["TensorDistAttribute<br/>dims_mapping: [0, -1]"]
    
    TensorDist1 --> Placements1["placements<br/>[Shard(1)]"]
    TensorDist2 --> Placements2["placements<br/>[Shard(0)]"]
```

**Diagram: Distributed Attributes on PIR Operations**

**Key Components:**

- **ProcessMesh**: Defines device topology (shape, process IDs, dimension names)
- **TensorDistAttribute**: Specifies how tensors are distributed
  - `dims_mapping`: Maps tensor dimensions to mesh dimensions
  - `partial_dims`: Dimensions with partial values (needs reduction)
- **OperationDistAttribute**: Distribution strategy for entire operation

Sources: [paddle/fluid/pybind/pir.cc:1902-2100]()

### Mix-to-Dist Pass

The `apply_mix2dist_pass` converts programs with mixed dense/distributed tensors to fully distributed:

1. **Attribute Completion**: Fills in missing distributed attributes
2. **Type Conversion**: Converts tensor types to `DistDenseTensorType`
3. **SPMD Inference**: Infers distribution strategy for each operation

This pass is applied before the partition and reshard passes in distributed execution.

Sources: [python/paddle/distributed/auto_parallel/static/mix_to_dist_pass.py:1-85]()

### Reshard Operations

PIR includes special operations for redistributing tensors:

- `dist_op.reshard`: Changes tensor distribution (inserted during partition pass)
- Supports various patterns: S→R, R→S, S(0)→S(1), P→R, etc.
- Automatically decomposed into communication primitives

The reshard pass pipeline:

1. **Decompose**: Break composite reshards into atomic operations
2. **Fold**: Merge duplicate reshard operations
3. **Lower**: Convert to collective communication ops (AllReduce, AllGather, etc.)

Sources: [python/paddle/distributed/auto_parallel/static/pir_pass.py:234-398]()

## Integration with JIT Compilation

### PIR in Dynamic-to-Static Conversion

PIR is the target representation for `@paddle.jit.to_static` decoration:

```mermaid
graph LR
    DyGraph["Dynamic Graph<br/>Python execution"]
    SOT["SOT Translation<br/>Bytecode to FunctionGraph"]
    PIRGen["PIR Generation<br/>pir::Program"]
    Passes["Optimization Passes<br/>CSE, DCE, fusion"]
    Execute["Execution<br/>run_program_op"]
    
    DyGraph --> SOT
    SOT --> PIRGen
    PIRGen --> Passes
    Passes --> Execute
```

**Diagram: Dynamic-to-Static with PIR**

**RunnableProgram Class:**

The `RunnableProgram` class in [python/paddle/jit/dy2static/pir_partial_program.py:144-507]() wraps PIR programs for execution:

- Stores input/output values and their names
- Manages forward/backward program splitting
- Applies program passes (CSE, shape optimization, CINN)
- Converts between value names and actual `pir::Value` objects

**Forward-Backward Split:**

```python
[fwd_prog, bwd_prog], prog_attr = program.split_forward_backward()
```

This splits a training program into:
- **Forward program**: Computes outputs from inputs
- **Backward program**: Computes gradients
- **Program attributes**: Metadata for execution (input/output names, etc.)

Sources: [python/paddle/jit/dy2static/pir_partial_program.py:144-507]()

### Pass Infrastructure

PIR passes transform programs for optimization:

**Common Passes:**

| Pass | Purpose |
|------|---------|
| `common_subexpression_elimination_pass` | Removes duplicate computations |
| `dead_code_elimination_pass` | Removes unused operations |
| `pd_op_to_kernel_pass` | Converts dialect ops to kernel ops |
| `fused_gemm_epilogue_pass` | Fuses GEMM with element-wise ops |
| `add_cinn_pass` | Prepares program for CINN compilation |

Passes are applied through `PassManager`:

```python
pm = paddle.pir.PassManager()
pm.add_pass("common_subexpression_elimination_pass", {})
pm.run(program)
```

Sources: [python/paddle/jit/dy2static/pir_partial_program.py:66-74](), [paddle/fluid/pybind/pir.cc:2500-2650]()

## Serialization and Deserialization

PIR programs can be serialized for saving and loading:

**Serialization:**

```python
# Serialize to string
json_str = paddle.pir.serialize_program(program)

# Serialize to file
paddle.pir.serialize_program_to_file(program, filepath)
```

**Deserialization:**

```python
# Deserialize from string
program = paddle.pir.deserialize_program(json_str)

# Deserialize from file  
program = paddle.pir.deserialize_program_from_file(filepath)
```

The serialization format preserves:
- Operation types and attributes
- Value types and connections
- Block structure and control flow
- Parameter values and names

Sources: [paddle/fluid/pybind/pir.cc:2650-2750]()

## Advanced Features

### Control Flow Operations

PIR supports structured control flow through special operations:

**Conditional (`if_op`):**

```python
cond = ...  # condition value
if_op = paddle.pir.IfOp(cond)
true_block = if_op.true_block()
false_block = if_op.false_block()
```

**Loops (`while_op`):**

```python
while_op = paddle.pir.WhileOp()
body_block = while_op.body()
# body_block contains loop operations
```

These operations contain nested blocks and support `yield` operations to return values.

Sources: [paddle/fluid/pybind/pir.cc:3100-3350]()

### Custom Operations

PIR supports custom operations through the `paddle.dialect.PyLayerOp`:

- Wraps user-defined forward/backward functions
- Enables custom autograd behavior
- Integrates with PIR transformation passes

Sources: [paddle/fluid/pybind/pir.cc:3350-3450]()

### Operator Fusion Groups

For CINN compilation, operations are grouped into fusion groups:

- `cinn_op.group`: Represents a fusible operation group
- Contains `ops_attr` listing operations in the group
- Enables joint code generation for efficiency

Sources: [paddle/fluid/pybind/pir.cc:3450-3550]()

---

**Document Sources:**
- [paddle/fluid/pybind/pir.cc]() - Main Python binding implementation
- [python/paddle/jit/dy2static/pir_partial_program.py]() - RunnableProgram for JIT
- [python/paddle/distributed/auto_parallel/static/pir_pass.py]() - Distributed PIR passes
- [python/paddle/distributed/auto_parallel/static/mix_to_dist_pass.py]() - Mix-to-dist conversion
- [python/paddle/distributed/auto_parallel/static/engine.py]() - Engine usage of PIR

---

