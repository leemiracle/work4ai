<!-- source: DeepWiki mcp.deepwiki.com · repo jax-ml/jax · page 5 Distributed Computing · fetched 2026-11-17 -->

# Distributed Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jax/_src/BUILD](jax/_src/BUILD)
- [jax/_src/ad_checkpoint.py](jax/_src/ad_checkpoint.py)
- [jax/_src/api.py](jax/_src/api.py)
- [jax/_src/array.py](jax/_src/array.py)
- [jax/_src/core.py](jax/_src/core.py)
- [jax/_src/custom_derivatives.py](jax/_src/custom_derivatives.py)
- [jax/_src/deprecations.py](jax/_src/deprecations.py)
- [jax/_src/dispatch.py](jax/_src/dispatch.py)
- [jax/_src/hijax.py](jax/_src/hijax.py)
- [jax/_src/interpreters/ad.py](jax/_src/interpreters/ad.py)
- [jax/_src/interpreters/mlir.py](jax/_src/interpreters/mlir.py)
- [jax/_src/interpreters/partial_eval.py](jax/_src/interpreters/partial_eval.py)
- [jax/_src/interpreters/pxla.py](jax/_src/interpreters/pxla.py)
- [jax/_src/lax/parallel.py](jax/_src/lax/parallel.py)
- [jax/_src/mesh.py](jax/_src/mesh.py)
- [jax/_src/pjit.py](jax/_src/pjit.py)
- [jax/_src/shard_map.py](jax/_src/shard_map.py)
- [jax/_src/sharding.py](jax/_src/sharding.py)
- [jax/_src/sharding_impls.py](jax/_src/sharding_impls.py)
- [jax/_src/test_util.py](jax/_src/test_util.py)
- [jax/experimental/shard_map.py](jax/experimental/shard_map.py)
- [jax/interpreters/mlir.py](jax/interpreters/mlir.py)
- [tests/array_test.py](tests/array_test.py)
- [tests/custom_api_test.py](tests/custom_api_test.py)
- [tests/hijax_test.py](tests/hijax_test.py)
- [tests/pickle_test.py](tests/pickle_test.py)
- [tests/pjit_test.py](tests/pjit_test.py)
- [tests/shard_map_test.py](tests/shard_map_test.py)

</details>



JAX provides distributed computing capabilities for executing computations across multiple devices, from single-machine multi-GPU setups to large-scale multi-host clusters. This page provides an overview of the core concepts and APIs.

**Subsection Organization:**
- **Section 5.1 Sharding System**: Detailed coverage of `Mesh`, `PartitionSpec`, `NamedSharding`, and the unified `jax.jit` API with automatic SPMD partitioning
- **Section 5.2 Shard Map**: Manual per-device computation with explicit collective operations using `jax.shard_map`

---

## Overview

JAX's distributed computing model is based on Single Program Multiple Data (SPMD) execution, where the same program runs on multiple devices with different data shards:

**Key Components:**

| Component | Description | Primary Files |
|-----------|-------------|---------------|
| `Mesh` | Named device grid topology | [jax/_src/mesh.py:1-300]() |
| `PartitionSpec` | Specification of how array dimensions map to mesh axes | [jax/_src/partition_spec.py]() |
| `NamedSharding` | Combines `Mesh` and `PartitionSpec` to define array layout | [jax/_src/named_sharding.py](), [jax/_src/sharding_impls.py:37-42]() |
| `jax.jit` with shardings | Automatic distributed execution with SPMD partitioning | [jax/_src/pjit.py:422-679](), [jax/_src/api.py:194-354]() |
| `jax.shard_map` | Manual per-device programming with explicit collectives | [jax/_src/shard_map.py]() |
| Collective operations | `psum`, `all_gather`, `all_to_all`, etc. | [jax/_src/lax/parallel.py:59-500]() |

**Execution Flow:**

1. User defines `Mesh` and `PartitionSpec` to describe data distribution
2. `jax.jit` with `in_shardings`/`out_shardings` compiles function with SPMD semantics
3. XLA SPMD partitioner automatically inserts collective communication
4. PJRT runtime executes per-device computations with cross-device synchronization

Sources: [jax/_src/pjit.py:1-100](), [jax/_src/api.py:194-354](), [jax/_src/mesh.py:1-50](), [jax/_src/sharding_impls.py:1-100]()

---

## Core Abstractions

### Mesh

**Mesh Class - Device Grid Topology**

```mermaid
graph TB
    subgraph "Mesh Construction"
        devices_input["np.array(jax.devices())<br/>Device array"]
        axis_names_input["axis_names: tuple[str, ...]<br/>e.g. ('x', 'y')"]
        mesh_init["Mesh.__init__()"]
    end
    
    subgraph "Mesh Instance"
        mesh_devices["mesh.devices: np.ndarray"]
        mesh_shape["mesh.shape: dict[str, int]"]
        mesh_axis_names["mesh.axis_names: tuple"]
        abstract_mesh["mesh.abstract_mesh: AbstractMesh"]
        device_ids["mesh.device_ids: np.ndarray<br/>Device IDs for indexing"]
    end
    
    subgraph "Context Management"
        context_enter["mesh.__enter__()"]
        thread_resources["mesh_lib.thread_resources.env<br/>ThreadLocalState"]
        physical_mesh_storage["physical_mesh attribute"]
    end
    
    devices_input --> mesh_init
    axis_names_input --> mesh_init
    mesh_init --> mesh_devices
    mesh_init --> mesh_shape
    mesh_init --> mesh_axis_names
    mesh_init --> abstract_mesh
    mesh_init --> device_ids
    
    mesh_init --> context_enter
    context_enter --> thread_resources
    thread_resources --> physical_mesh_storage
```

The `Mesh` class ([jax/_src/mesh.py:178-350]()) organizes devices into a multi-dimensional grid with named axes:

```python
# Create 2x2 mesh from 4 devices
devices = np.array(jax.devices()[:4]).reshape(2, 2)
mesh = Mesh(devices, axis_names=('x', 'y'))

# Access properties
mesh.shape       # {'x': 2, 'y': 2}
mesh.devices     # 2x2 np.ndarray of Device objects
mesh.axis_names  # ('x', 'y')
mesh.device_ids  # Integer IDs for device indexing
```

**Context Manager Pattern:**

The mesh context manager ([jax/_src/mesh.py:242-260]()) stores the mesh in `mesh_lib.thread_resources`:

```python
with mesh:
    # mesh is active for jit/shard_map calls
    result = jax.jit(fn, in_shardings=P('x'))(x)
```

Sources: [jax/_src/mesh.py:178-350](), [jax/_src/mesh.py:70-120](), [tests/pjit_test.py:223-240]()

### PartitionSpec

**PartitionSpec - Dimension to Mesh Axis Mapping**

```mermaid
graph TB
    subgraph "PartitionSpec Variants"
        p_single["P('x')<br/>Single axis"]
        p_multi["P('x', 'y')<br/>Multiple axes"]
        p_none["P(None, 'x')<br/>Replicated + sharded"]
        p_tuple["P(('x', 'y'))<br/>Flattened mesh axes"]
        p_replicated["P() or P(None)<br/>Fully replicated"]
        p_unconstrained["P(P.UNCONSTRAINED)<br/>Compiler decides"]
    end
    
    subgraph "PartitionSpec Processing"
        flatten_spec["flatten_spec(spec)<br/>Normalize to tuple"]
        prepare_axis_resources["prepare_axis_resources()<br/>Validate against mesh"]
        canonicalize_spec["Canonicalize None values"]
    end
    
    subgraph "Sharding Creation"
        named_sharding["NamedSharding(mesh, spec)"]
        to_gspmd["to_gspmd_sharding()<br/>Convert to XLA OpSharding"]
    end
    
    p_single --> flatten_spec
    p_multi --> flatten_spec
    p_none --> flatten_spec
    p_tuple --> flatten_spec
    flatten_spec --> prepare_axis_resources
    prepare_axis_resources --> canonicalize_spec
    canonicalize_spec --> named_sharding
    named_sharding --> to_gspmd
```

`PartitionSpec` ([jax/_src/partition_spec.py:58-180]()) specifies how array dimensions map to mesh axes:

**Syntax Examples:**

| PartitionSpec | Meaning | Array Sharding |
|---------------|---------|----------------|
| `P('x')` | Shard dim 0 over mesh axis 'x' | Each device gets 1/N of dim 0 |
| `P('x', 'y')` | Shard dims 0,1 over 'x','y' | Each device gets 1/(N×M) slice |
| `P(None, 'x')` | Replicate dim 0, shard dim 1 | Dim 0 replicated, dim 1 split |
| `P(('x', 'y'))` | Flatten 'x','y', shard dim 0 | Dim 0 split across N×M devices |
| `P()` or `P(None)` | Fully replicated | All devices have full array |
| `P(P.UNCONSTRAINED)` | Compiler chooses | XLA decides optimal sharding |

**Processing Functions:**

- `flatten_spec()` ([jax/_src/named_sharding.py:72-90]()): Normalizes PartitionSpec to flat tuple
- `prepare_axis_resources()` ([jax/_src/sharding_impls.py:935-1015]()): Validates and prepares specs for compilation
- Validation ensures axis names exist in mesh and spec length matches array ndim

Sources: [jax/_src/partition_spec.py:58-180](), [jax/_src/named_sharding.py:72-90](), [jax/_src/sharding_impls.py:935-1015](), [tests/pjit_test.py:267-291]()

### NamedSharding

**NamedSharding - Concrete Array Layout Specification**

```mermaid
graph TB
    subgraph "NamedSharding Construction"
        mesh_input["Mesh instance"]
        spec_input["PartitionSpec instance"]
        named_sharding_init["NamedSharding.__init__()"]
    end
    
    subgraph "NamedSharding Methods"
        device_assignment["_device_assignment<br/>Flattened device list"]
        shard_shape["shard_shape(global_shape)<br/>Per-device shape calculation"]
        devices_indices_map["devices_indices_map(global_shape)<br/>Device -> Index mapping"]
        is_fully_replicated["is_fully_replicated<br/>Check if replicated"]
        addressable_devices_indices_map["addressable_devices_indices_map()<br/>Local device indices"]
    end
    
    subgraph "Conversion & Usage"
        to_xla["_to_xla_hlo_sharding()<br/>Convert to OpSharding proto"]
        named_sharding_to_xla["named_sharding_to_xla_hlo_sharding()"]
        pjit_in_shardings["jax.jit in_shardings parameter"]
        device_put_usage["jax.device_put(arr, sharding)"]
        sharding_constraint["with_sharding_constraint(x, sharding)"]
    end
    
    mesh_input --> named_sharding_init
    spec_input --> named_sharding_init
    named_sharding_init --> device_assignment
    named_sharding_init --> shard_shape
    named_sharding_init --> devices_indices_map
    named_sharding_init --> is_fully_replicated
    named_sharding_init --> addressable_devices_indices_map
    
    named_sharding_init --> to_xla
    to_xla --> named_sharding_to_xla
    named_sharding_init --> pjit_in_shardings
    named_sharding_init --> device_put_usage
    named_sharding_init --> sharding_constraint
```

`NamedSharding` ([jax/_src/named_sharding.py:155-400]()) combines `Mesh` and `PartitionSpec`:

```python
mesh = Mesh(devices, ('x', 'y'))
sharding = NamedSharding(mesh, P('x', 'y'))

# Create sharded array
arr = jax.device_put(data, sharding)

# Use in jit
@jax.jit(in_shardings=sharding, out_shardings=sharding)
def f(x):
    return x * 2
```

**Key Methods:**

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `shard_shape(shape)` | Calculate per-device shape | [jax/_src/sharding_impls.py:250-280]() |
| `devices_indices_map(shape)` | Map devices to array slices | [jax/_src/named_sharding.py:230-270]() |
| `is_fully_replicated` | Check if replicated | [jax/_src/sharding_impls.py:320-330]() |
| `_to_xla_hlo_sharding()` | Convert to XLA OpSharding | [jax/_src/named_sharding.py:400-500]() |
| `addressable_devices_indices_map()` | Local process device mapping | [jax/_src/sharding_impls.py:450-480]() |

**Internal Conversion:**

`NamedSharding` → `GSPMDSharding` → XLA `OpSharding` proto via `named_sharding_to_xla_hlo_sharding()` ([jax/_src/named_sharding.py:665-750]())

Sources: [jax/_src/named_sharding.py:155-400](), [jax/_src/sharding_impls.py:250-480](), [tests/pjit_test.py:503-576]()

---

## Distributed Execution with jax.jit

```mermaid
graph TB
    subgraph "User Code"
        Function["def f(x, y):<br/>  return x @ y"]
        InputArrays["x: Array<br/>y: Array"]
    end
    
    subgraph "Sharding Specification"
        InShardings["in_shardings=<br/>(P('x'), P('y'))"]
        OutShardings["out_shardings=<br/>P('x', 'y')"]
        MeshContext["Mesh context<br/>or explicit mesh"]
    end
    
    subgraph "Compilation"
        PjitInfo["PjitInfo<br/>Parsed arguments"]
        Tracing["Trace function<br/>with abstract inputs"]
        Jaxpr["Jaxpr IR<br/>with sharding annotations"]
        MLIR["MLIR/StableHLO<br/>with GSPMD shardings"]
        XLA["XLA compilation<br/>SPMD partitioner"]
    end
    
    subgraph "Execution"
        ShardInputs["Shard input arrays<br/>across devices"]
        Execute["Execute per-device<br/>computations"]
        Collectives["Insert collectives<br/>for communication"]
        GatherOutputs["Assemble output<br/>arrays"]
    end
    
    Function --> InShardings
    InputArrays --> InShardings
    InShardings --> PjitInfo
    OutShardings --> PjitInfo
    MeshContext --> PjitInfo
    PjitInfo --> Tracing
    Tracing --> Jaxpr
    Jaxpr --> MLIR
    MLIR --> XLA
    XLA --> ShardInputs
    ShardInputs --> Execute
    Execute --> Collectives
    Collectives --> GatherOutputs
```

**jax.jit with Sharding**

The `jax.jit` transformation supports distributed execution through `in_shardings` and `out_shardings` parameters:

```python
@jax.jit(
    in_shardings=P('x', 'y'),       # Input sharding spec
    out_shardings=P('x', None)      # Output sharding spec
)
def f(x):
    return jnp.sum(x, axis=1)

# With mesh context
mesh = Mesh(devices, ('x', 'y'))
with mesh:
    result = f(input_array)
```

**Key Parameters:**

- `in_shardings`: Tree prefix of input positional args, specifies how inputs should be sharded
- `out_shardings`: Tree prefix of outputs, specifies desired output sharding
- If mesh is not provided, uses `mesh_lib.thread_resources.env.physical_mesh` from context
- Sharding specs can be `PartitionSpec`, `NamedSharding`, or `UNSPECIFIED`

**Sharding Propagation:**

When shardings are not fully specified, JAX automatically propagates them:
- If `in_shardings=UNSPECIFIED`: Infer from actual input array shardings
- If `out_shardings=UNSPECIFIED`: Infer from computation
- `with_sharding_constraint` can guide intermediate shardings

Sources: [jax/_src/pjit.py:341-449](), [jax/_src/api.py:194-354](), [tests/pjit_test.py:103-152]()

### Sharding Constraints

```mermaid
graph TB
    subgraph "with_sharding_constraint"
        Input["x: Array<br/>Current sharding"]
        Constraint["with_sharding_constraint(x, P('x'))"]
        Output["x: Array<br/>Resharded to P('x')"]
    end
    
    subgraph "Compilation Behavior"
        CompileTime["At compile time:<br/>Insert resharding ops"]
        RuntimeReshard["At runtime:<br/>Collective communication"]
    end
    
    subgraph "Use Cases"
        GuideCompiler["Guide compiler<br/>sharding decisions"]
        ManualReshard["Explicit reshard<br/>for performance"]
        Intermediate["Control intermediate<br/>array sharding"]
    end
    
    Input --> Constraint
    Constraint --> Output
    Constraint --> CompileTime
    CompileTime --> RuntimeReshard
    Output --> GuideCompiler
    Output --> ManualReshard
    Output --> Intermediate
```

**with_sharding_constraint**

`jax.lax.with_sharding_constraint` allows specifying sharding for intermediate values:

```python
def f(x):
    # x might be sharded as P('x', None)
    y = x @ x.T
    # Force y to be sharded as P('x', 'y')
    y = with_sharding_constraint(y, P('x', 'y'))
    return y.sum()
```

This inserts a resharding operation if the current sharding doesn't match the constraint. The operation compiles to collective communication at runtime.

Sources: [jax/_src/lax/lax.py:8000-8100](), [tests/pjit_test.py:473-554]()

---

## Collective Operations

**Collective Communication Primitives**

```mermaid
graph TB
    subgraph "Primitive Definitions"
        psum_p["psum_p: Primitive<br/>All-reduce sum"]
        pmean_p["pmean_p: Primitive<br/>All-reduce mean"]
        pmax_p["pmax_p: Primitive<br/>All-reduce max"]
        all_gather_p["all_gather_p: Primitive<br/>Concatenate from all"]
        all_to_all_p["all_to_all_p: Primitive<br/>Scatter-gather exchange"]
        ppermute_p["ppermute_p: Primitive<br/>Permuted send-recv"]
        axis_index_p["axis_index_p: Primitive<br/>Device position query"]
    end
    
    subgraph "User API Functions"
        psum_fn["psum(x, axis_name, axis_index_groups)"]
        pmean_fn["pmean(x, axis_name)"]
        all_gather_fn["all_gather(x, axis_name, axis, tiled)"]
        ppermute_fn["ppermute(x, axis_name, perm)"]
        axis_index_fn["axis_index(axis_name)"]
    end
    
    subgraph "Lowering to HLO"
        mlir_lowering["MLIR lowering rules"]
        hlo_all_reduce["HLO AllReduce op"]
        hlo_all_gather["HLO AllGather op"]
        hlo_collective_permute["HLO CollectivePermute op"]
        replica_groups["Replica groups from<br/>axis_index_groups"]
    end
    
    psum_p --> psum_fn
    all_gather_p --> all_gather_fn
    ppermute_p --> ppermute_fn
    axis_index_p --> axis_index_fn
    
    psum_fn --> mlir_lowering
    all_gather_fn --> mlir_lowering
    mlir_lowering --> hlo_all_reduce
    mlir_lowering --> hlo_all_gather
    mlir_lowering --> hlo_collective_permute
    mlir_lowering --> replica_groups
```

JAX provides collective operations ([jax/_src/lax/parallel.py:59-500]()) for inter-device communication:

**All-Reduce Operations:**

| Function | Primitive | Operation | Parameters |
|----------|-----------|-----------|------------|
| `psum(x, axis_name)` | `psum_p` | Sum across devices | `axis_index_groups` for subgroups |
| `pmean(x, axis_name)` | Derived | Mean (sum / axis_size) | Same as psum |
| `pmax(x, axis_name)` | `pmax_p` | Maximum across devices | `axis_index_groups` |
| `pmin(x, axis_name)` | `pmin_p` | Minimum across devices | `axis_index_groups` |

**Gathering Operations:**

- `all_gather(x, axis_name, axis=0, tiled=True)` ([jax/_src/lax/parallel.py:350-400]())
  - `tiled=True`: Concatenates along `axis`
  - `tiled=False`: Adds new leading dimension
  - Primitive: `all_gather_p`

- `all_to_all(x, axis_name, split_axis, concat_axis)` ([jax/_src/lax/parallel.py:450-500]())
  - Scatter-gather pattern for resharding
  - Primitive: `all_to_all_p`

**Other Operations:**

- `ppermute(x, axis_name, perm)`: Permuted point-to-point communication
- `axis_index(axis_name)`: Returns integer device position on axis

**Usage Contexts:**

Collectives require an axis name from the enclosing scope:
- `pmap(fn, axis_name='i')`: Uses axis name 'i'
- `shard_map(fn, mesh=mesh)`: Uses mesh axis names
- `vmap(fn, spmd_axis_name='i')`: Creates SPMD axis

**Example in shard_map:**

```python
@shard_map(mesh, in_specs=P('x'), out_specs=P())
def distributed_sum(x_shard):
    return psum(x_shard, 'x')  # Sum across 'x' axis
```

Sources: [jax/_src/lax/parallel.py:59-500](), [jax/_src/lax/parallel.py:141-160](), [tests/shard_map_test.py:94-127](), [tests/pjit_test.py:1-100]()

### Collective Communication Patterns

```mermaid
graph TB
    subgraph "psum Pattern"
        psum_in["Each device: local value"]
        psum_compute["All-reduce sum"]
        psum_out["Each device: global sum"]
        psum_in --> psum_compute --> psum_out
    end
    
    subgraph "all_gather Pattern"
        ag_in["Each device: shard_i"]
        ag_compute["Gather and concatenate"]
        ag_out["Each device: full array"]
        ag_in --> ag_compute --> ag_out
    end
    
    subgraph "all_to_all Pattern"
        a2a_in["Each device: full array"]
        a2a_compute["Reshape and exchange"]
        a2a_out["Each device: different shard"]
        a2a_in --> a2a_compute --> a2a_out
    end
    
    subgraph "ppermute Pattern"
        pp_in["Each device: value"]
        pp_compute["Permuted send/recv"]
        pp_out["Each device: permuted value"]
        pp_in --> pp_compute --> pp_out
    end
```

**Communication Patterns Explained:**

1. **psum**: Each device contributes a local value, all devices receive the global sum
2. **all_gather**: Each device has a shard, all devices receive the full concatenated array
3. **all_to_all**: Redistributes data by splitting along one axis and concatenating along another
4. **ppermute**: Each device sends its value to a specific target device according to a permutation

Sources: [jax/_src/lax/parallel.py:59-500](), [tests/shard_map_test.py:94-200]()

---

## Implementation Architecture

**Code Path from User API to Execution**

```mermaid
graph TB
    subgraph "User API - jax/_src/api.py"
        jit_decorator["jit() decorator"]
        make_jit["make_jit()"]
        cpp_pjit["_cpp_pjit()"]
    end
    
    subgraph "Sharding Definitions - jax/_src/"
        Mesh_class["mesh.Mesh class"]
        PartitionSpec_class["partition_spec.PartitionSpec"]
        NamedSharding_class["named_sharding.NamedSharding"]
        GSPMDSharding_class["sharding_impls.GSPMDSharding"]
    end
    
    subgraph "Compilation - jax/_src/pjit.py"
        parse_jit_arguments["_parse_jit_arguments()"]
        PjitInfo["PjitInfo dataclass"]
        infer_params["_infer_params()"]
        trace_for_jit["_trace_for_jit()"]
        pjit_call_impl["_pjit_call_impl_python()"]
    end
    
    subgraph "Lowering - jax/_src/interpreters/"
        trace_to_jaxpr["pe.trace_to_jaxpr()"]
        ClosedJaxpr["ClosedJaxpr with shardings"]
        lower_jaxpr_to_module["mlir.lower_jaxpr_to_module()"]
        MLIRModule["MLIR Module with mhlo.sharding"]
    end
    
    subgraph "XLA Compilation"
        xla_computation["XLA HloModuleProto"]
        spmd_partitioner["XLA SPMDPartitioner"]
        hlo_module["Partitioned HLO Module"]
        pjrt_executable["PJRT LoadedExecutable"]
    end
    
    subgraph "Execution - jax/_src/interpreters/pxla.py"
        shard_args_fn["shard_args()"]
        MeshExecutable["MeshExecutable"]
        ExecuteReplicated["ExecuteReplicated.__call__()"]
        result_handlers["global_aval_to_result_handler()"]
        ArrayImpl_result["ArrayImpl with sharding"]
    end
    
    jit_decorator --> make_jit
    make_jit --> cpp_pjit
    cpp_pjit --> parse_jit_arguments
    parse_jit_arguments --> PjitInfo
    
    NamedSharding_class --> PjitInfo
    Mesh_class --> NamedSharding_class
    PartitionSpec_class --> NamedSharding_class
    
    PjitInfo --> infer_params
    infer_params --> trace_for_jit
    trace_for_jit --> trace_to_jaxpr
    trace_to_jaxpr --> ClosedJaxpr
    
    ClosedJaxpr --> pjit_call_impl
    pjit_call_impl --> lower_jaxpr_to_module
    lower_jaxpr_to_module --> MLIRModule
    
    NamedSharding_class --> GSPMDSharding_class
    GSPMDSharding_class --> MLIRModule
    
    MLIRModule --> xla_computation
    xla_computation --> spmd_partitioner
    spmd_partitioner --> hlo_module
    hlo_module --> pjrt_executable
    
    pjrt_executable --> MeshExecutable
    MeshExecutable --> shard_args_fn
    shard_args_fn --> ExecuteReplicated
    ExecuteReplicated --> result_handlers
    result_handlers --> ArrayImpl_result
```

**Key Implementation Modules:**

| Module | Key Components | Purpose |
|--------|---------------|---------|
| [jax/_src/api.py:194-354]() | `jit()`, `make_jit()` | User-facing JIT API |
| [jax/_src/pjit.py:337-449]() | `_parse_jit_arguments()`, `PjitInfo` | Parse and validate sharding specs |
| [jax/_src/pjit.py:460-578]() | `_trace_for_jit()`, `_infer_params()` | Trace function with sharding |
| [jax/_src/interpreters/partial_eval.py:1660-1750]() | `trace_to_jaxpr()` | Build Jaxpr IR |
| [jax/_src/interpreters/mlir.py:500-800]() | `lower_jaxpr_to_module()` | Convert Jaxpr to MLIR |
| [jax/_src/sharding_impls.py:1-200]() | `NamedSharding`, `GSPMDSharding` | Sharding representation |
| [jax/_src/named_sharding.py:665-750]() | `named_sharding_to_xla_hlo_sharding()` | Convert to XLA OpSharding |
| [jax/_src/interpreters/pxla.py:110-250]() | `shard_args()`, `shard_arg_handlers` | Distribute inputs |
| [jax/_src/interpreters/pxla.py:1500-2000]() | `MeshExecutable`, `ExecuteReplicated` | Execute on devices |
| [jax/_src/interpreters/pxla.py:300-320]() | `global_aval_to_result_handler()` | Assemble outputs |

**Data Flow:**

1. **User code**: `@jax.jit(in_shardings=...)` decorates function
2. **Parse**: `_parse_jit_arguments()` creates `PjitInfo` with shardings
3. **Trace**: `_trace_for_jit()` → `trace_to_jaxpr()` builds `ClosedJaxpr`
4. **Lower**: `lower_jaxpr_to_module()` converts to MLIR with sharding annotations
5. **Compile**: XLA SPMD Partitioner creates per-device computation
6. **Execute**: `shard_args()` distributes inputs, `ExecuteReplicated` runs, result handlers assemble outputs

Sources: [jax/_src/pjit.py:337-578](), [jax/_src/api.py:194-354](), [jax/_src/interpreters/pxla.py:110-320](), [jax/_src/interpreters/mlir.py:500-800](), [jax/_src/sharding_impls.py:1-200]()

---

## Sharding Inference and Propagation

```mermaid
graph LR
    subgraph "Input Shardings"
        user_in["User-specified<br/>in_shardings"]
        inferred_in["Inferred from<br/>input arrays"]
        default_in["Default:<br/>Replicated"]
    end
    
    subgraph "Propagation"
        forward_prop["Forward propagation<br/>through operations"]
        constraints["with_sharding_constraint<br/>guides propagation"]
        xla_prop["XLA SPMD partitioner<br/>final decisions"]
    end
    
    subgraph "Output Shardings"
        user_out["User-specified<br/>out_shardings"]
        inferred_out["Inferred from<br/>computation"]
        propagated_out["Propagated from<br/>inputs"]
    end
    
    user_in --> forward_prop
    inferred_in --> forward_prop
    default_in --> forward_prop
    forward_prop --> constraints
    constraints --> xla_prop
    xla_prop --> user_out
    xla_prop --> inferred_out
    xla_prop --> propagated_out
```

**Sharding Inference Rules:**

1. **Input Shardings:**
   - If `in_shardings` is specified: Validate inputs match and use specified sharding
   - If `UNSPECIFIED`: Infer from actual input array shardings
   - Default: Replicated across all devices

2. **Operation Sharding:**
   - Elementwise ops: Preserve input sharding
   - Reductions: Remove reduced dimensions from sharding
   - Matrix multiply: Follows sharding rules (e.g., `(i,k) @ (k,j) -> (i,j)`)

3. **Output Shardings:**
   - If `out_shardings` specified: Acts as `with_sharding_constraint` on outputs
   - Otherwise: Determined by operation semantics and input shardings

4. **XLA SPMD Partitioner:**
   - Takes HLO with sharding annotations
   - Propagates shardings through graph
   - Inserts collectives for communication
   - Optimizes communication patterns

Sources: [jax/_src/pjit.py:464-600](), [jax/_src/interpreters/pxla.py:2000-3000]()

---

## Example Usage Patterns

### Basic Distributed Matrix Multiply

```python
# Create mesh of 4 devices in 2x2 grid
devices = np.array(jax.devices()).reshape(2, 2)
mesh = Mesh(devices, ('x', 'y'))

# Shard inputs: A across 'x', B across 'y'
a_sharding = NamedSharding(mesh, P('x', None))
b_sharding = NamedSharding(mesh, P(None, 'y'))

@jax.jit(
    in_shardings=(a_sharding, b_sharding),
    out_shardings=NamedSharding(mesh, P('x', 'y'))
)
def distributed_matmul(a, b):
    return a @ b

# Input shapes: (100, 64) @ (64, 128) = (100, 128)
# Device sharding:
#   A: Each device gets (50, 64)
#   B: Each device gets (64, 64)
#   Output: Each device gets (50, 64)
result = distributed_matmul(a, b)
```

Sources: [tests/pjit_test.py:196-222]()

### Data Parallel Training Step

```python
mesh = Mesh(jax.devices(), 'data')
replicated = NamedSharding(mesh, P())
data_sharded = NamedSharding(mesh, P('data'))

@jax.jit(
    in_shardings=(replicated, data_sharded),  # params, batch
    out_shardings=(replicated, None)           # params, loss
)
def train_step(params, batch):
    def loss_fn(p):
        predictions = model(p, batch)
        return jnp.mean((predictions - batch['labels'])**2)
    
    # Compute gradient (automatically averaged across devices)
    loss, grads = jax.value_and_grad(loss_fn)(params)
    
    # psum is inserted automatically for gradient all-reduce
    new_params = jax.tree.map(
        lambda p, g: p - 0.01 * g, params, grads
    )
    return new_params, loss
```

Sources: [tests/pjit_test.py:669-708]()

### Explicit Collective with shard_map

```python
mesh = Mesh(devices, 'x')

@shard_map(
    mesh=mesh,
    in_specs=P('x'),
    out_specs=P()
)
def custom_all_reduce(x_shard):
    # Each device processes its shard
    local_result = jnp.sum(x_shard)
    
    # Manually sum across all devices
    global_result = psum(local_result, 'x')
    
    return global_result

result = custom_all_reduce(input_array)
```

Sources: [tests/shard_map_test.py:75-93](), [jax/_src/shard_map.py:1-500]()

---

