<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page Sharding Propagation and OpStrategy · fetched 2026-11-19 -->

# Sharding Propagation and OpStrategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/nn.md](docs/source/nn.md)
- [test/distributed/tensor/test_convolution_ops.py](test/distributed/tensor/test_convolution_ops.py)
- [test/distributed/tensor/test_dtensor.py](test/distributed/tensor/test_dtensor.py)
- [test/distributed/tensor/test_dtensor_ops.py](test/distributed/tensor/test_dtensor_ops.py)
- [test/distributed/tensor/test_math_ops.py](test/distributed/tensor/test_math_ops.py)
- [test/distributed/tensor/test_op_strategy.py](test/distributed/tensor/test_op_strategy.py)
- [test/distributed/tensor/test_placement_types.py](test/distributed/tensor/test_placement_types.py)
- [test/distributed/tensor/test_redistribute.py](test/distributed/tensor/test_redistribute.py)
- [test/distributed/tensor/test_single_dim_strategy.py](test/distributed/tensor/test_single_dim_strategy.py)
- [test/distributed/tensor/test_tensor_ops.py](test/distributed/tensor/test_tensor_ops.py)
- [test/distributed/tensor/test_utils.py](test/distributed/tensor/test_utils.py)
- [test/distributed/tensor/test_view_ops.py](test/distributed/tensor/test_view_ops.py)
- [test/test_nn.py](test/test_nn.py)
- [torch/distributed/tensor/_collective_utils.py](torch/distributed/tensor/_collective_utils.py)
- [torch/distributed/tensor/_decompositions.py](torch/distributed/tensor/_decompositions.py)
- [torch/distributed/tensor/_dtensor_spec.py](torch/distributed/tensor/_dtensor_spec.py)
- [torch/distributed/tensor/_ops/_conv_ops.py](torch/distributed/tensor/_ops/_conv_ops.py)
- [torch/distributed/tensor/_ops/_math_ops.py](torch/distributed/tensor/_ops/_math_ops.py)
- [torch/distributed/tensor/_ops/_matrix_ops.py](torch/distributed/tensor/_ops/_matrix_ops.py)
- [torch/distributed/tensor/_ops/_tensor_ops.py](torch/distributed/tensor/_ops/_tensor_ops.py)
- [torch/distributed/tensor/_ops/_view_ops.py](torch/distributed/tensor/_ops/_view_ops.py)
- [torch/distributed/tensor/_ops/single_dim_strategy.py](torch/distributed/tensor/_ops/single_dim_strategy.py)
- [torch/distributed/tensor/_ops/strategy_validation.py](torch/distributed/tensor/_ops/strategy_validation.py)
- [torch/distributed/tensor/_ops/utils.py](torch/distributed/tensor/_ops/utils.py)
- [torch/distributed/tensor/_redistribute.py](torch/distributed/tensor/_redistribute.py)
- [torch/distributed/tensor/_sharding_prop.py](torch/distributed/tensor/_sharding_prop.py)
- [torch/distributed/tensor/_utils.py](torch/distributed/tensor/_utils.py)
- [torch/distributed/tensor/placement_types.py](torch/distributed/tensor/placement_types.py)
- [torch/nn/functional.py](torch/nn/functional.py)
- [torch/nn/functional.pyi.in](torch/nn/functional.pyi.in)
- [torch/nn/modules/__init__.py](torch/nn/modules/__init__.py)
- [torch/nn/modules/linear_cross_entropy.py](torch/nn/modules/linear_cross_entropy.py)
- [torch/nn/modules/linear_cross_entropy_options.py](torch/nn/modules/linear_cross_entropy_options.py)
- [torch/nn/modules/loss.py](torch/nn/modules/loss.py)
- [torch/overrides.py](torch/overrides.py)
- [torch/testing/_internal/common_modules.py](torch/testing/_internal/common_modules.py)
- [torch/testing/_internal/common_ops_unbacked.py](torch/testing/_internal/common_ops_unbacked.py)

</details>



## Purpose and Scope

This document describes the **sharding propagation system** within PyTorch's DTensor abstraction. DTensor manages distributed tensors via sharding, replication, and partial aggregations across device meshes. The propagation system automatically determines how sharding specifications (placements) evolve across operators. Given input DTensors with known placements (e.g., `Shard(0)`, `Replicate()`, `Partial('sum')`), the system computes all valid output placements and selects the optimal sharding strategy among them. This process enables Single Program Multiple Data (SPMD) parallelism with automated communication insertion.

Sources: `[torch/distributed/tensor/_sharding_prop.py:1-50]()`, `[torch/distributed/tensor/_op_schema.py:1-40]()`

---

## Core Data Structures

### OpStrategy and OpSpec

Sharding propagation is modeled as a *strategy enumeration and selection* problem. Each operator can support multiple valid sharding configurations, describing permissible input-output placement mappings along with associated redistribution costs.

```mermaid
classDiagram
    class "OpStrategy" as OpStrategy {
        +List~OpSpec~ strategies
        +DeviceMesh mesh
        +int ndim
        +max_num_shards()
    }
    class "OpSpec" as OpSpec {
        +DTensorSpec output_specs
        +List~DTensorSpec~ input_specs
        +List~float~ redistribute_cost
    }
    class "DTensorSpec" as DTensorSpec {
        +DeviceMesh mesh
        +Tuple~Placement~ placements
        +TensorMeta tensor_meta
        +bool use_strided_shard_as_shard_order
        +Optional[List[int]] shard_order
    }
    class "TupleStrategy" as TupleStrategy {
        +List~OpStrategy~ children
    }
    OpStrategy "1" *-- "many" OpSpec : contains
    OpSpec "1" o-- "1" DTensorSpec : output_specs
    OpSpec "1" o-- "many" DTensorSpec : input_specs
    TupleStrategy "1" *-- "many" OpStrategy : aggregates
```
*Figure 1: Core OpStrategy and OpSpec class hierarchy for strategy representation.*

- `OpStrategy` (`[torch/distributed/tensor/_op_schema.py:122-226]()`) represents all valid sharding strategies for a single operator invocation on a given device mesh.
- `OpSpec` (`[torch/distributed/tensor/_op_schema.py:1-40]()`) describes one valid sharding configuration pairing input and output `DTensorSpec`s with an associated cost for redistributions required to realize it.
- `DTensorSpec` (`[torch/distributed/tensor/_dtensor_spec.py:1-30]()`) details the full sharding placement for one tensor, including placements per dimension, underlying device mesh, and meta information such as shape, stride, and dtype.
- `TupleStrategy` (`[torch/distributed/tensor/_op_schema.py:1-40]()`) aggregates multiple `OpStrategy` instances for multi-output operators (e.g., batch norm or foreach ops).

Sources: `[torch/distributed/tensor/_op_schema.py:122-226]()`, `[torch/distributed/tensor/_dtensor_spec.py:1-30]()`

---

## Sharding Propagation Workflow

### High-Level Execution Flow

When a DTensor operation is dispatched, `ShardingPropagator` orchestrates sharding propagation:

```mermaid
graph TD
    A["DTensorOPDispatch"] --> B["CreateOpSchema"]
    B --> C{RegistryLookup}
    
    C -- "ShardingPropRule" --> D["ExecRegisterPropRule"]
    C -- "OpStrategy" --> E["ExecRegisterOpStrategy"]
    C -- "Single-DimStrategy" --> F["ExecRegisterSingleDimStrategy"]
    
    D --> G["FinalizeOutputSpecs"]
    E --> H["_select_min_redistribute_cost"]
    F --> H
    
    H --> I["InsertRedistributePrimitives"]
    I --> J["LocalKernelExecution"]
    G --> J
```
*Figure 2: Sharding Propagation and Dispatch Execution Flow.*

- The dispatch creates an `OpSchema` (`[torch/distributed/tensor/_op_schema.py:1-40]()`) instance describing the operator and input/output tensor meta (sharding specs).
- The propagator checks registries for propagation rules first.
- If no direct propagation rule matches, it falls back on full operator strategies enumerating valid sharding configurations or single-dimension strategy expansions.
- The minimum cost redistributive strategy is selected via `generate_redistribute_costs` (`[torch/distributed/tensor/_ops/utils.py:1-50]()`).
- Necessary communication and redistribution nodes are inserted via `redistribute_local_tensor` (`[torch/distributed/tensor/_redistribute.py:28-29]()`) before local computation proceeds.

Sources: `[torch/distributed/tensor/_sharding_prop.py:170-402]()`, `[torch/distributed/tensor/_redistribute.py:28-29]()`

---

### The `ShardingPropagator` Class

This class is the central component coordinating sharding propagation (`[torch/distributed/tensor/_sharding_prop.py:20-178]()`):

- Maintains three registries mapping `OpOverload`s to:
  1. **Sharding Propagation Rules** – Used for simple one-to-one sharding propagations, e.g., `aten.clone`, `aten.view`, where output shares same placements as input (`[torch/distributed/tensor/_ops/_tensor_ops.py:1-50]()`).
  2. **Op Strategies** – Used for complex ops with multiple valid sharding methods and associated costs, e.g., `aten.mm`, `aten.equal` (`[torch/distributed/tensor/_ops/_tensor_ops.py:1-50]()`).
  3. **Single-Dimension Strategies** – Useful for generic pointwise or reduction operations with uniform behavior across mesh dimensions (`[torch/distributed/tensor/_ops/single_dim_strategy.py:22-43]()`).

- Validates that the output tensor meta count matches the operator schema expected tensor outputs (`[torch/distributed/tensor/_sharding_prop.py:1-50]()`).
- Enforces consistency of special flags like `_StridedShard` across inputs and outputs after strategy selection (`[torch/distributed/tensor/_sharding_prop.py:1-50]()`).

Sources: `[torch/distributed/tensor/_sharding_prop.py:20-178]()`, `[torch/distributed/tensor/_ops/_tensor_ops.py:1-50]()`, `[torch/distributed/tensor/_ops/single_dim_strategy.py:22-43]()`

---

## Registration Mechanisms

Sharding propagation logic for operators is registered through Python decorators, categorized as:

### 1. Propagation Rules (`register_prop_rule`)

- For operations where output distribution directly follows inputs without complex alternatives.
- These rules implement fast direct mapping from input `DTensorSpec` to output `DTensorSpec`.
- Example: `aten.clone`, `aten.detach` just propagate the input spec as output with same sharding.
- Registered using `@register_prop_rule(op)` decorator (`[torch/distributed/tensor/_ops/utils.py:1-50]()`).

### 2. Op Strategies (`register_op_strategy`)

- For operations supporting multiple valid sharding configurations.
- Returns a full `OpStrategy` listing candidate `OpSpec`s with redistribution costs.
- The system chooses the lowest-cost plan for communication.
- Supports runtime specialization according to static arguments (e.g., `memory_format`, `dtype`).
- Registered via `@register_op_strategy(op)` decorator (`[torch/distributed/tensor/_ops/utils.py:1-50]()`).

### 3. Single-Dim Strategies (`register_single_dim_strategy`)

- Designed for ops with dimensionwise behavior (e.g., pointwise ops, reductions).
- Defines a template “single-dim strategy” with placeholders for sharding along a dimension.
- The placeholder is replaced by concrete `Shard` or `_StridedShard` based on input sharding.
- Expanded to all mesh dimensions via Cartesian product or shortest path (Dijkstra-based) search (`[torch/distributed/tensor/_redistribute.py:78-127]()`).
- Registered by `@register_single_dim_strategy(op)` decorator (`[torch/distributed/tensor/_ops/single_dim_strategy.py:20-142]()`).
- Uses the `_ShardingPlaceholder` class (`[torch/distributed/tensor/_ops/single_dim_strategy.py:20-142]()`) to represent a generic shard along a dimension prior to expansion.

Sources: `[torch/distributed/tensor/_ops/utils.py:1-50]()`, `[torch/distributed/tensor/_ops/single_dim_strategy.py:20-142]()`, `[torch/distributed/tensor/_ops/_tensor_ops.py:1-50]()`, `[torch/distributed/tensor/_redistribute.py:78-127]()`

---

## Mathematical Logic in Propagation

### Pointwise and Broadcasting

- Pointwise ops use `_common_pointwise_single_dim_strategy` (`[torch/distributed/tensor/_ops/_math_ops.py:1-50]()`) which considers broadcasting semantics.
- If an output dimension maps to an input dimension, that input dimension is sharded correspondingly.
- If output dimension is broadcasted from input, input is replicated along that dimension (`[torch/distributed/tensor/_ops/_math_ops.py:1-50]()`).
- Also handles appending `Partial` placement rules for partial reductions in pointwise contexts.

Sources: `[torch/distributed/tensor/_ops/_math_ops.py:1-50]()`

---

### Reductions

- Reduction operations (sum, mean, max, min, etc.) convert sharding along reduction dims into partial aggregations (`Partial` placements).
- Linear reductions support partial placements with commutative accumulation.
- Non-linear norms (e.g., p-norm) use specialized `_NormPartial` partial placements (`[torch/distributed/tensor/_ops/_math_ops.py:63-209]()`), handling mathematical transformations:
  - Pre-reduction transform raises tensor to power p (`[torch/distributed/tensor/_ops/_math_ops.py:63-209]()`).
  - Post-reduction transform applies p-th root (`[torch/distributed/tensor/_ops/_math_ops.py:63-209]()`).
- After reduction, `map_placements_after_reduction` (`[torch/distributed/tensor/_ops/_math_ops.py:63-209]()`) remaps placements to output shape dimensions since reduced dims disappear or shrink.

Sources: `[torch/distributed/tensor/_ops/_math_ops.py:63-209]()`

---

## Strategy Validation

To guarantee correctness of sharding propagation rules, DTensor includes a strategy validation framework (`[torch/distributed/tensor/_ops/strategy_validation.py:1-50]()`):

| Component          | Functionality                                                                                                           |
|--------------------|------------------------------------------------------------------------------------------------------------------------|
| **Ground Truth**   | Runs operators on fully replicated (unsharded) tensors to get reference outputs.                                         |
| **Discrepancy**    | Represents mismatches between DTensor’s propagation results and ground truth (`[torch/distributed/tensor/_ops/strategy_validation.py:1-50]()`). |
| **Mitigations**    | Uses `_FalsePositiveMitigations` (`[torch/distributed/tensor/_ops/strategy_validation.py:1-50]()`) to detect masked errors via negated samples.      |
| **Normalization**  | `normalize_placement` (`[torch/distributed/tensor/_ops/strategy_validation.py:1-50]()`) converts `Shard` on size-1 dims to `Replicate` to reduce noise. |

The framework exhaustively runs ops on sample inputs with different input sharding configurations and compares outputs against full tensor results.

Sources: `[torch/distributed/tensor/_ops/strategy_validation.py:1-50]()`, `[test/distributed/tensor/test_dtensor_ops.py:93-170]()`

---

## Diagram: Mapping Natural Concepts to Code Entities

```mermaid
graph TD
  subgraph ConceptualDomain
    A1["OperatorWithInputSharding"]
    A2["ValidOutputShardingOptions"]
    A3["CommunicationCostEstimation"]
    A4["StrategySelection"]
  end

  subgraph CodeEntityDomain
    B1["OpSchema"]
    B2["OpStrategy"]
    B3["OpSpec"]
    B4["_select_min_redistribute_cost"]
    B5["register_op_strategy"]
    B6["ShardingPropagator"]
    B7["register_prop_rule"]
    B8["register_single_dim_strategy"]
  end

  A1 --> B1
  A2 --> B2
  B2 --> B3
  A3 --> B3
  B3 --> B4
  B1 --> B5
  B1 --> B7
  B1 --> B8
  B6 --> B4
  B6 --> B5
  B6 --> B7
  B6 --> B8
  B6 --> B3
```
*Figure 3: Mapping from Conceptual Domain to Code Entity Domain.*

Sources: `[torch/distributed/tensor/_op_schema.py:122-226]()`, `[torch/distributed/tensor/_sharding_prop.py:20-178]()`

---

## Diagram: Sharding Propagation Registration and Dispatch Flow

```mermaid
graph TD
  Dispatcher["DTensorOpDispatcher"]
  Propagator["ShardingPropagator"]

  Dispatcher --> Propagator

  subgraph Registries
    PR["register_prop_rule"]
    OS["register_op_strategy"]
    SDS["register_single_dim_strategy"]
  end

  Propagator --> PR
  Propagator --> OS
  Propagator --> SDS

  PR -- "Simple output placement rule" --> OutputSharding["OutputSharding"]
  OS -- "Enumerate & choose" --> OpStrategy1["OpStrategy"]
  SDS -- "Template + expand" --> OpStrategy2["OpStrategy"]

  OpStrategy1 --> Selection["_select_min_redistribute_cost"]
  OpStrategy2 --> Selection
```
*Figure 4: Sharding Propagation Registration and Dispatch Flow.*

Sources: `[torch/distributed/tensor/_sharding_prop.py:170-402]()`, `[torch/distributed/tensor/_ops/utils.py:1-50]()`

---

## References and Source Lines

- `[torch/distributed/tensor/_op_schema.py:122-226]()`
- `[torch/distributed/tensor/_sharding_prop.py:20-402]()`
- `[torch/distributed/tensor/_ops/utils.py:1-50]()`
- `[torch/distributed/tensor/_ops/single_dim_strategy.py:20-142]()`
- `[torch/distributed/tensor/_ops/_math_ops.py:63-209]()`
- `[torch/distributed/tensor/_ops/strategy_validation.py:1-50]()`
- `[test/distributed/tensor/test_dtensor_ops.py:93-170]()`
- `[test/distributed/tensor/test_op_strategy.py:123-189]()`

---

