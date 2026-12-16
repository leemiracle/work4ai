<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/vmoe · page 5 Distributed Computing · fetched 2026-11-24 -->

# Distributed Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/moe.py](vmoe/moe.py)
- [vmoe/moe_test.py](vmoe/moe_test.py)
- [vmoe/partitioning.py](vmoe/partitioning.py)
- [vmoe/train/periodic_actions.py](vmoe/train/periodic_actions.py)

</details>



## Purpose and Scope

This document covers the distributed computing infrastructure in VMoE, which enables efficient multi-device execution of Mixture of Experts models. The system handles device mesh management, array sharding, and SPMD (Single Program Multiple Data) parallel execution patterns.

**Scope**:
- Hardware and logical mesh creation for TPUs, GPUs, and CPUs
- Partition specifications and axis resource mapping
- SPMD execution with `pjit` and sharding constraints
- MoE-specific all-to-all communication patterns

**Related Pages**:
- For MoE layer implementation details, see [MoE Layers and Routing](#3.2)
- For checkpoint management with sharded arrays, see [Sharded Checkpoints](#6.1)
- For training loop integration, see [Training Loop and Orchestration](#4.1)

## Overview

VMoE's distributed computing system transforms a collection of physical devices into a logical computation mesh optimized for Mixture of Experts models. The system operates in three layers:

**Physical Hardware Layer**: Detects and organizes available devices (TPUs, GPUs, CPUs) into platform-specific hardware meshes.

**Logical Mesh Layer**: Maps hardware devices to logical axes named `'expert'` and `'replica'`, abstracting physical topology.

**Execution Layer**: Implements SPMD patterns where the same program runs on multiple devices with different data and parameters, using JAX's `pjit` for compilation and sharding constraints for data distribution.

The system supports two parallelism strategies:
- **Model Parallelism** (expert axis): Experts distributed across devices
- **Data Parallelism** (replica axis): Model replicas process different data batches

### Key Design Principles

1. **Platform Adaptation**: Different mesh topologies for TPUs (4D) vs GPUs/CPUs (2D)
2. **Expert Partitioning**: Experts divided across devices where `num_partitions` divides `num_experts`
3. **Contiguous Device Slicing**: Process-local devices form contiguous slices in the mesh for efficient communication
4. **Regex-Based Sharding**: Flexible PartitionSpec assignment using regular expressions

Sources: [vmoe/partitioning.py:15-63]()

---

## Mesh and Partitioning

The mesh and partitioning system creates a logical view of physical devices optimized for MoE computation. This involves three stages: hardware mesh construction, logical mesh creation, and partition specification assignment.

### Hardware Mesh Construction

Hardware meshes organize physical devices according to platform-specific topologies:

```mermaid
graph TB
    subgraph "Device Detection"
        Devices["jax.devices()"]
        Platform{"Platform Detection"}
    end
    
    subgraph "TPU Hardware Mesh"
        TPUCoords["Device Coordinates<br/>(core_on_chip, x, y, z)"]
        TPUMesh["4D numpy array<br/>shape: (nc, nx, ny, nz)"]
        TPUFunc["get_hardware_mesh_tpu()"]
    end
    
    subgraph "GPU/CPU Hardware Mesh"
        OtherCoords["Device Coordinates<br/>(device_on_process, process)"]
        OtherMesh["2D numpy array<br/>shape: (nd, nh)"]
        OtherFunc["get_hardware_mesh_other()"]
    end
    
    Devices --> Platform
    Platform -->|"platform == 'tpu'"| TPUFunc
    Platform -->|"platform != 'tpu'"| OtherFunc
    
    TPUFunc --> TPUCoords
    TPUCoords --> TPUMesh
    
    OtherFunc --> OtherCoords
    OtherCoords --> OtherMesh
```

**TPU Hardware Mesh** (4D):
- Dimensions: `(core_on_chip, x, y, z)` representing TPU topology
- Created by `get_hardware_mesh_tpu()` which maps device coordinates to a 4D array
- Device coordinates extracted via `get_device_coords_tpu()` using `device.core_on_chip` and `device.coords` attributes

**GPU/CPU Hardware Mesh** (2D):
- Dimensions: `(device_on_process, process)` representing multi-process setup
- Created by `get_hardware_mesh_other()` which maps device IDs and process indices
- Device coordinates extracted via `get_device_coords_other()` using `device.id` and `device.process_index`

| Function | Platform | Output Shape | Key Attributes Used |
|----------|----------|--------------|---------------------|
| `get_hardware_mesh_tpu()` | TPU | `(nc, nx, ny, nz)` | `device.core_on_chip`, `device.coords` |
| `get_hardware_mesh_other()` | GPU/CPU | `(nd, nh)` | `device.id`, `device.process_index` |
| `get_device_coords_tpu()` | TPU | `(core_on_chip, x, y, z)` | Device attributes |
| `get_device_coords_other()` | GPU/CPU | `(device_on_process, process)` | Device ID and process |

Sources: [vmoe/partitioning.py:184-230]()

### Logical Mesh Creation

The logical mesh transforms hardware topology into axes named `'expert'` and `'replica'`:

```mermaid
graph TB
    subgraph "Input"
        NumPart["num_partitions<br/>(expert parallelism)"]
        HWMesh["Hardware Mesh<br/>numpy array"]
    end
    
    subgraph "Partitioning Logic"
        AutoMesh["get_auto_logical_mesh()"]
        TPULogic["get_auto_logical_mesh_tpu()<br/>Heuristic for TPUs"]
        OtherLogic["get_auto_logical_mesh_other()<br/>Heuristic for GPU/CPU"]
    end
    
    subgraph "Mesh Construction"
        CalcReplicas["Calculate replicas<br/>per dimension"]
        Reshape["Reshape and transpose<br/>hardware mesh"]
        LogicalMesh["get_logical_mesh()<br/>Create Mesh object"]
    end
    
    subgraph "Output"
        Mesh["jax.sharding.Mesh<br/>axis_names=('expert', 'replica')<br/>devices: (num_partitions, num_replicas)"]
    end
    
    NumPart --> AutoMesh
    HWMesh --> AutoMesh
    
    AutoMesh -->|TPU| TPULogic
    AutoMesh -->|Other| OtherLogic
    
    TPULogic --> CalcReplicas
    OtherLogic --> CalcReplicas
    
    CalcReplicas --> Reshape
    Reshape --> LogicalMesh
    LogicalMesh --> Mesh
```

**Automatic Mesh Selection** via `get_auto_logical_mesh()`:
- Takes `num_partitions` (number of expert partitions) and optional `devices` list
- Selects platform-specific heuristic based on `devices[0].platform`
- Returns `Mesh` with shape `(num_partitions, num_replicas)`

**TPU-Specific Heuristics** in `get_auto_logical_mesh_tpu()`:
- For TPUv2/v3 (single core per chip): prioritize x-axis, then y-axis, then core-axis
- For TPUv4 (multiple cores per chip): prioritize z-axis, then y, then x, then core
- These heuristics optimize for average performance across ViT-{B,L,H} + Experts

**GPU/CPU Heuristics** in `get_auto_logical_mesh_other()`:
- Maximizes partitions within single process to minimize cross-process communication
- Factors `num_partitions` into divisors of hardware mesh shape `(nd, nh)`

**Contiguous Device Slicing**:
- `get_logical_mesh()` calls `get_logical_mesh_tile_by_process()` if processes don't have contiguous device slices
- Ensures all devices in a process form a contiguous slice for efficient local operations
- Checked by `processes_have_contiguous_device_slices()`

Sources: [vmoe/partitioning.py:117-181](), [vmoe/partitioning.py:233-306]()

### Partition Specifications

Partition specifications (`PartitionSpec`) define how array axes map to mesh axes:

```mermaid
graph LR
    subgraph "Input"
        PyTree["PyTree (TrainState, dict, etc.)"]
        Regexes["axis_resources_regexes<br/>List of (regex, spec) tuples"]
    end
    
    subgraph "Processing"
        Flatten["Flatten PyTree<br/>to dict with '/' keys"]
        Match["Match regex patterns<br/>to parameter names"]
        CreateSpec["Create PartitionSpec<br/>for each parameter"]
    end
    
    subgraph "Output"
        SpecTree["PyTree of PartitionSpec<br/>matching input structure"]
    end
    
    PyTree --> Flatten
    Regexes --> Match
    Flatten --> Match
    Match --> CreateSpec
    CreateSpec --> SpecTree
    
    style Flatten fill:#f9f9f9
    style Match fill:#f9f9f9
    style CreateSpec fill:#f9f9f9
```

**Function**: `tree_axis_resources_from_regexes(tree, axis_resources_regexes)`

Creates a PyTree with `PartitionSpec` leaves by matching parameter names against regex patterns.

**Example Usage**:
```python
tree = {
  'dense': {'kernel': np.zeros((5, 10))},
  'moe': {
    'kernel': np.zeros((32, 10, 10)),  # Expert dimension = 32
    'router': np.zeros((10, 32)),
  },
}
axis_resources_regexes = [
  ('.*/moe/kernel', ('expert',)),  # Shard first axis across experts
]
resources = tree_axis_resources_from_regexes(
  tree=tree, axis_resources_regexes=axis_resources_regexes)
# Result:
# {
#   'dense': {'kernel': PartitionSpec()},
#   'moe': {
#     'kernel': PartitionSpec(('expert',)),
#     'router': PartitionSpec(),
#   },
# }
```

**Implementation Details**:
- Flattens PyTree using `flax.traverse_util.flatten_dict()` with `sep='/'`
- Compiles regex patterns and converts unparsed specs to `PartitionSpec` objects
- Searches each flattened key against all patterns, returning first match
- Unmatched parameters get `PartitionSpec()` (replicated across all devices)
- Skips arrays with single element (`np.prod(value.shape) <= 1`)

| Parameter Pattern | PartitionSpec | Meaning |
|-------------------|---------------|---------|
| `.*/moe/.*/kernel` | `PartitionSpec('expert')` | First axis sharded across expert axis |
| `.*/moe/.*/bias` | `PartitionSpec()` | Replicated across all devices |
| `.*/encoder/.*` | `PartitionSpec('replica')` | First axis sharded across replica axis |
| `.*/dense_.*` | `PartitionSpec(None, 'expert')` | Second axis sharded across expert axis |

Sources: [vmoe/partitioning.py:359-421]()

### Sharding Constraints

The `with_sharding_constraint()` function provides explicit sharding hints during compilation:

**Function Signature**:
```python
def with_sharding_constraint(x: PyTree, partition_spec: PartitionSpec)
```

**Behavior**:
- If no mesh is active (`pxla.thread_resources.env.physical_mesh.empty`), returns input unchanged
- Otherwise, wraps `lax.with_sharding_constraint()` to enforce the specified sharding
- Used throughout MoE layers to ensure data is sharded correctly before and after operations

**Common Usage Pattern**:
```python
# Before dispatch to experts
data = with_sharding_constraint(data, PartitionSpec(('expert', 'replica')))
# After receive from experts  
data = with_sharding_constraint(data, PartitionSpec(('expert', 'replica')))
```

Sources: [vmoe/partitioning.py:424-429](), [vmoe/moe.py:46]()

### Mesh Logging and Debugging

The `log_logical_mesh()` function provides detailed mesh information:

**Output Format**:
- Logs axis names and shape
- Displays device coordinates in a formatted grid
- Shows process index for each device
- Example output for 2x4 mesh:
```
Logical device mesh has axis_names = ('expert', 'replica')
Logical device mesh has shape = (2, 4)
Logical device mesh:
+--------------------------------+
| (0, 0, 0, 0)[0] (0, 1, 0, 0)[0] (0, 0, 1, 0)[0] (0, 1, 1, 0)[0] |
| (0, 0, 0, 1)[1] (0, 1, 0, 1)[1] (0, 0, 1, 1)[1] (0, 1, 1, 1)[1] |
+--------------------------------+
```

Sources: [vmoe/partitioning.py:318-356]()

---

## SPMD Execution Patterns

SPMD (Single Program Multiple Data) execution patterns enable efficient parallel computation where the same program runs on multiple devices with different data and parameters. VMoE uses JAX's `pjit` for compilation and implements custom communication primitives for MoE layers.

### Core SPMD Transform: sparse_moe_spmd

The `sparse_moe_spmd()` function is a Flax lift transformation that wraps a target module to execute in SPMD fashion across experts:

```mermaid
graph TB
    subgraph "Input"
        Target["Target Module<br/>(e.g., MlpBlock)"]
        VarAxes["variable_axes<br/>{'params': 0}"]
        SplitRngs["split_rngs<br/>{'params': True/False}"]
    end
    
    subgraph "Transformation"
        Wrapper["sparse_moe_spmd()<br/>lift_transform wrapper"]
        Dispatch["dispatcher.dispatch()<br/>Prepare inputs"]
        Vmap["flax.core.lift.vmap()<br/>Apply across experts"]
        Combine["dispatcher.combine()<br/>Combine outputs"]
    end
    
    subgraph "Execution"
        ExpertFn["Expert function<br/>on (E, G*C, ...) data"]
        Params["Expert parameters<br/>sharded on axis 0"]
    end
    
    subgraph "Output"
        TransformedTarget["Transformed Module<br/>Callable with dispatcher arg"]
    end
    
    Target --> Wrapper
    VarAxes --> Wrapper
    SplitRngs --> Wrapper
    
    Wrapper --> Dispatch
    Dispatch --> Vmap
    Vmap --> ExpertFn
    ExpertFn --> Params
    Vmap --> Combine
    Combine --> TransformedTarget
```

**Function Signature**:
```python
def sparse_moe_spmd(
    target: flax.linen.transforms.Target,
    variable_axes: Mapping[flax.core.lift.CollectionFilter, flax.core.lift.InOutAxis],
    split_rngs: Mapping[flax.core.lift.PRNGSequenceFilter, bool],
    has_aux: bool = False,
    methods=None
) -> TransformedTarget
```

**Parameters**:
- `target`: Flax module class to "expertify" (e.g., `MlpBlock`)
- `variable_axes`: Maps variable collections to vmap axis. Typically `{'params': 0}` means parameters are stacked along axis 0
- `split_rngs`: Controls whether PRNGKeys are split per expert. `{'params': True}` gives each expert unique initialization
- `has_aux`: Set to `True` if target returns auxiliary outputs (e.g., metrics) that shouldn't be combined
- `methods`: Methods to wrap (defaults to `__call__`)

**Execution Flow**:
1. Dispatcher prepares inputs: `(G, S, ...) -> (E, G*C, ...)`
2. `vmap` applies expert function with different parameters and inputs per expert
3. Dispatcher combines outputs: `(E, G*C, ...) -> (G, S, ...)`

**Usage Example** (from tests):
```python
# Define expert module
class DummyExpert(nn.Module):
  @nn.compact
  def __call__(self, x):
    p = self.param('p', nn.initializers.normal(), ())
    return x + p

# Wrap with sparse_moe_spmd
moe_layer = sparse_moe_spmd(
    DummyExpert,
    variable_axes={'params': 0},
    split_rngs={'params': True}
)()

# Call with dispatcher
output = moe_layer.apply(variables, dispatcher, input_data)
```

Sources: [vmoe/moe.py:388-448]()

### SPMD with Named Axes: sparse_moe_spmd_with_axes

Extension of `sparse_moe_spmd()` that integrates with Flax's logical axis naming system:

**Function Signature**:
```python
def sparse_moe_spmd_with_axes(
    target: flax.linen.transforms.Target,
    variable_axes: Mapping[flax.core.lift.CollectionFilter, flax.core.lift.InOutAxis],
    split_rngs: Mapping[flax.core.lift.PRNGSequenceFilter, bool],
    partitioning_axis_names: Mapping[str, str],
    has_aux: bool = False,
    methods=None
) -> TransformedTarget
```

**Additional Parameter**:
- `partitioning_axis_names`: Maps collection names to logical axis names. E.g., `{'params': 'expert'}` means parameters are associated with the 'expert' logical axis

**Integration with Flax Partitioning**:
- Automatically creates `{collection}_axes` metadata for each collection in `partitioning_axis_names`
- Uses `_add_axis_to_metadata()` to annotate parameters with logical axis names
- Enables use of `nn.partitioning.logical_to_mesh_axes()` and `nn.partitioning.axis_rules`

**Usage Pattern**:
```python
# Expert with explicit axis annotation
class DummyExpertWithAxes(nn.Module):
  @nn.compact
  def __call__(self, x):
    p = nn.partitioning.param_with_axes(
        'p', nn.initializers.normal(), (1,), axes=('dim',))
    return x + p

# Wrap with named axes
moe_layer = sparse_moe_spmd_with_axes(
    DummyExpertWithAxes,
    variable_axes={'params': 0},
    split_rngs={'params': True},
    partitioning_axis_names={'params': 'expert'}
)(name='moe')

# Define axis rules for pjit
axis_rules = [('expert', 'Y'), ('dim', None)]
with nn.partitioning.axis_rules(axis_rules):
    output = pjit.pjit(...)(variables, x, w)
```

Sources: [vmoe/moe.py:451-474]()

### All-to-All Communication: _dispatch and _receive

MoE layers require all-to-all communication to redistribute data between the data-parallel and expert-parallel layouts:

```mermaid
graph TB
    subgraph "Before Dispatch (Data-Parallel Layout)"
        BeforeData["Data shape: (G, E, C, ...)<br/>Sharded on G axis<br/>(groups distributed across devices)"]
    end
    
    subgraph "_dispatch() Operation"
        DispatchConstraint1["with_sharding_constraint<br/>partition_spec"]
        ReshapeDispatch["Reshape and transpose<br/>to enable all-to-all"]
        DispatchConstraint2["with_sharding_constraint<br/>partition_spec"]
    end
    
    subgraph "After Dispatch (Expert-Parallel Layout)"
        AfterDispatch["Data shape: (E, G*C, ...)<br/>Sharded on E axis<br/>(experts distributed across devices)"]
    end
    
    subgraph "Expert Processing"
        ExpertCompute["Apply expert functions<br/>Each device processes its experts"]
    end
    
    subgraph "_receive() Operation"
        ReceiveConstraint1["with_sharding_constraint<br/>partition_spec"]
        ReshapeReceive["Reshape and transpose<br/>to enable all-to-all"]
        ReceiveConstraint2["with_sharding_constraint<br/>partition_spec"]
    end
    
    subgraph "After Receive (Data-Parallel Layout)"
        AfterReceive["Data shape: (G, E, C, ...)<br/>Sharded on G axis"]
    end
    
    BeforeData --> DispatchConstraint1
    DispatchConstraint1 --> ReshapeDispatch
    ReshapeDispatch --> DispatchConstraint2
    DispatchConstraint2 --> AfterDispatch
    
    AfterDispatch --> ExpertCompute
    ExpertCompute --> ReceiveConstraint1
    
    ReceiveConstraint1 --> ReshapeReceive
    ReshapeReceive --> ReceiveConstraint2
    ReceiveConstraint2 --> AfterReceive
```

**_dispatch() Function**:

Transforms data from group-parallel to expert-parallel layout:

```python
def _dispatch(data: Array, partition_spec: Optional[PartitionSpec]) -> Array:
  """Dispatches data to experts using all_to_all.
  
  Args:
    data: (G, E, C, ...) array in group-parallel layout
    partition_spec: Optional sharding constraint
    
  Returns:
    (E, G*C, ...) array in expert-parallel layout
  """
```

**Implementation Steps**:
1. Apply initial sharding constraint to input
2. If `num_groups % num_experts == 0`: reshape to `(E, G//E, E, C, ...)` and swap axes
3. Otherwise: swap group and expert axes directly
4. Reshape to flatten group and capacity dimensions
5. Apply final sharding constraint
6. Reshape to final output shape `(E, G*C, ...)`

**_receive() Function**:

Inverse operation, transforming data from expert-parallel to group-parallel layout:

```python
def _receive(data: Array, num_groups: int, 
             partition_spec: Optional[PartitionSpec]) -> Array:
  """Receives data from experts using all_to_all.
  
  Args:
    data: (E, G*C, ...) array in expert-parallel layout
    num_groups: Number of groups (for reshaping)
    partition_spec: Optional sharding constraint
    
  Returns:
    (G, E, C, ...) array in group-parallel layout
  """
```

**Why Two Patterns?**:
- When `num_groups % num_experts == 0`: Can factor groups into `(experts, groups_per_expert)` for more efficient communication
- Otherwise: Simple transpose between group and expert axes

**Performance Considerations**:
- All-to-all communication is the main bottleneck in MoE layers
- Proper sharding constraints are critical for performance
- The reshape operations are designed to minimize data movement

Sources: [vmoe/moe.py:488-519]()

### Dispatcher Integration with SPMD

Dispatchers implement the `BaseDispatcher` interface and handle data preparation for experts:

| Dispatcher Type | Communication Pattern | Use Case |
|-----------------|----------------------|----------|
| `EinsumDispatcher` | Einsum-based dispatch/combine | Flexible routing with arbitrary weights |
| `ExpertIndicesDispatcher` | Scatter/gather with indices | Memory-efficient sparse routing |
| `DenseEinsumDispatcher` | All-to-all (capacity = group_size) | Dense MoE (all tokens to all experts) |
| `Bfloat16Dispatcher` | Wrapper converting to bfloat16 | Reduced bandwidth for dispatch/receive |

**BaseDispatcher Interface**:
```python
class BaseDispatcher(abc.ABC):
  @abc.abstractmethod
  def dispatch(self, data: Array) -> Array:
    """(G, S, ...) -> (E, G*C, ...)"""
    
  @abc.abstractmethod
  def combine(self, data: Array) -> Array:
    """(E, G*C, ...) -> (G, S, ...)"""
```

**Integration with _dispatch/_receive**:
- Dispatcher's `dispatch()` method reshapes `(G, S, ...) -> (G, E, C, ...)`
- Then `_dispatch()` performs all-to-all to get `(E, G*C, ...)`
- After expert computation, `_receive()` performs inverse all-to-all to get `(G, E, C, ...)`
- Dispatcher's `combine()` method reshapes `(G, E, C, ...) -> (G, S, ...)`

**Example: EinsumDispatcher.dispatch()**:
```python
def dispatch(self, data: Array) -> Array:
  # data shape: (G, S, ...)
  dispatch_weights = self.combine_weights > 0  # (G, S, E, C)
  data = jnp.einsum("GSEC,GS...->GEC...", dispatch_weights, data)
  # data shape: (G, E, C, ...)
  return _dispatch(data, self.partition_spec)
  # output shape: (E, G*C, ...)
```

Sources: [vmoe/moe.py:50-228]()

### Compilation with pjit

SPMD execution requires compilation with `pjit` (parallel JIT):

**Key Concepts**:
- `pjit` compiles a function with awareness of array sharding across devices
- `in_shardings`: Specifies how input arrays are sharded
- `out_shardings`: Specifies how output arrays should be sharded
- Uses `NamedSharding(mesh, partition_spec)` to combine mesh and partition specs

**Usage Pattern with Mesh**:
```python
from jax.experimental import pjit
import jax.sharding

# Create mesh
devices = np.asarray(jax.devices()[:num_devices])
devices = devices.reshape(num_experts, num_devices // num_experts)
mesh = jax.sharding.Mesh(devices, ('expert', 'replica'))

# Define sharding
data_sharding = jax.sharding.NamedSharding(
    mesh, jax.sharding.PartitionSpec(('expert', 'replica')))
param_sharding = jax.sharding.NamedSharding(
    mesh, jax.sharding.PartitionSpec(('expert',)))

# Compile with pjit
@pjit.pjit(
    in_shardings=(param_sharding, data_sharding),
    out_shardings=data_sharding
)
def apply_fn(variables, x):
  return model.apply(variables, dispatcher, x)

# Execute within mesh context
with mesh:
  output = apply_fn(variables, input_data)
```

**Mesh Context Manager**:
- `with jax.sharding.Mesh(devices, axis_names):` establishes active mesh
- All `pjit` compilations and `with_sharding_constraint` calls use this mesh
- Must be active during both compilation and execution

Sources: [vmoe/moe_test.py:497-543]()

### Testing SPMD Execution

The test suite demonstrates key SPMD patterns:

**Test: Initialize with Split RNGs**:
- Creates MoE layer with `split_rngs={'params': True}` vs `False`
- Verifies that with `split_rngs=True`, each expert gets unique random initialization
- With `split_rngs=False`, all experts share the same initialization

**Test: Apply Across Different Device Counts**:
- Tests cases where `num_devices == num_experts`, `num_devices > num_experts`, and `num_devices < num_experts`
- Verifies correct output regardless of device/expert ratio
- Demonstrates that logical mesh adapts to available hardware

**Test: Named Axes Integration**:
- Uses `sparse_moe_spmd_with_axes` with `partitioning_axis_names`
- Combines with Flax's `nn.partitioning.axis_rules` and `nn.partitioning.logical_to_mesh_axes`
- Demonstrates integration with Flax's partitioning utilities

Sources: [vmoe/moe_test.py:349-626]()

### Performance Optimization Patterns

**1. Contiguous Device Slices**:
- Ensures process-local devices form contiguous slice in mesh
- Reduces inter-process communication overhead
- Implemented via `get_logical_mesh_tile_by_process()`

**2. Platform-Specific Heuristics**:
- TPU mesh prioritizes specific axis orderings based on hardware topology
- Different strategies for TPUv2/v3 vs TPUv4
- Optimized for common ViT-{B,L,H} + Expert configurations

**3. Precision Control**:
- All dispatchers support `einsum_precision` parameter
- Can use `jax.lax.Precision.HIGHEST` for numerical stability
- `Bfloat16Dispatcher` wrapper reduces bandwidth at cost of precision

**4. Capacity Factor Tuning**:
- `compute_capacity()` function calculates expert buffer sizes
- Supports `ceil_or_round` and `multiple_of` parameters
- Making capacity multiple of 4 avoids padding on accelerators

Sources: [vmoe/partitioning.py:117-181](), [vmoe/partitioning.py:273-306](), [vmoe/moe.py:230-257]()

---

