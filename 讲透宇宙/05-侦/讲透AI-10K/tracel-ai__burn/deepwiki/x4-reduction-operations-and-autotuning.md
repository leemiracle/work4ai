<!-- source: DeepWiki mcp.deepwiki.com · repo tracel-ai/burn · extra page Reduction Operations and Autotuning · fetched 2026-11-19 -->

# Reduction Operations and Autotuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-backend-tests/tests/fusion/reduce_broadcasted.rs](crates/burn-backend-tests/tests/fusion/reduce_broadcasted.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/aggregation.rs](crates/burn-backend-tests/tests/tensor/float/ops/aggregation.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/arg.rs](crates/burn-backend-tests/tests/tensor/float/ops/arg.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/cumulative.rs](crates/burn-backend-tests/tests/tensor/float/ops/cumulative.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/maxmin.rs](crates/burn-backend-tests/tests/tensor/float/ops/maxmin.rs)
- [crates/burn-backend-tests/tests/tensor/int/ops/cumulative.rs](crates/burn-backend-tests/tests/tensor/int/ops/cumulative.rs)
- [crates/burn-cubecl-fusion/src/engine/codegen/base.rs](crates/burn-cubecl-fusion/src/engine/codegen/base.rs)
- [crates/burn-cubecl-fusion/src/engine/codegen/tensor.rs](crates/burn-cubecl-fusion/src/engine/codegen/tensor.rs)
- [crates/burn-cubecl-fusion/src/engine/codegen/view.rs](crates/burn-cubecl-fusion/src/engine/codegen/view.rs)
- [crates/burn-cubecl-fusion/src/engine/trace/base.rs](crates/burn-cubecl-fusion/src/engine/trace/base.rs)
- [crates/burn-cubecl-fusion/src/optim/matmul/args.rs](crates/burn-cubecl-fusion/src/optim/matmul/args.rs)
- [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs](crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce/optimization.rs](crates/burn-cubecl-fusion/src/optim/reduce/optimization.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce/tune.rs](crates/burn-cubecl-fusion/src/optim/reduce/tune.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/launch.rs](crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/launch.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/optimization.rs](crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/optimization.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/tune.rs](crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/tune.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/unit.rs](crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/unit.rs)
- [crates/burn-cubecl/src/element.rs](crates/burn-cubecl/src/element.rs)
- [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/base.rs](crates/burn-cubecl/src/kernel/conv/conv_transpose2d/base.rs)
- [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/tune.rs](crates/burn-cubecl/src/kernel/conv/conv_transpose2d/tune.rs)
- [crates/burn-cubecl/src/kernel/matmul/base.rs](crates/burn-cubecl/src/kernel/matmul/base.rs)
- [crates/burn-cubecl/src/kernel/reduce/base.rs](crates/burn-cubecl/src/kernel/reduce/base.rs)
- [crates/burn-cubecl/src/kernel/reduce/tune.rs](crates/burn-cubecl/src/kernel/reduce/tune.rs)
- [crates/burn-flex/src/ops/matmul.rs](crates/burn-flex/src/ops/matmul.rs)
- [crates/burn-flex/src/ops/reduce.rs](crates/burn-flex/src/ops/reduce.rs)

</details>



## Purpose and Scope

This page details the implementation of reduction operations and the autotuning system used in the CubeCL backend of Burn. Reduction operations reduce tensor dimensions by aggregating values (sum, mean, argmax, cumulative, etc.) along specified axes. The CubeCL backend supports multiple reduction kernel strategies—including `Unit`, `Plane`, and `Cube`—to optimize performance depending on tensor characteristics. These strategies are selected automatically at runtime by an autotuner, which analyzes tensor metadata and hardware features to choose the best kernel.

The page covers both raw reduction kernels and fused reduction operations (integration with elementwise and broadcasted kernels), as well as the autotuning infrastructure underpinning strategy selection. For details on matrix multiplication autotuning in CubeCL, refer to [3.3.1 Matrix Multiplication and Autotuning](). For fused kernel design, see [3.4 Kernel Fusion System]().

Sources: [crates/burn-cubecl/src/kernel/reduce/base.rs:1-80](), [crates/burn-cubecl/src/kernel/reduce/tune.rs:10-181](), [crates/burn-cubecl-fusion/src/optim/reduce/optimization.rs:43-191]()

---

## Reduction Operations and Kernel Implementation

Reduction collapses one or more dimensions of a tensor by applying aggregation functions such as sum, mean, min, max, argmax, and cumulative scan operations. CubeCL implements these through specialized GPU kernels designed for different workloads and tensor memory layouts.

### Core Reduction API

The main entry points for reduction are defined in `crates/burn-cubecl/src/kernel/reduce/base.rs`:

| Function | Code Range | Description |
|---|---|---|
| `reduce` | [crates/burn-cubecl/src/kernel/reduce/base.rs:170-173]() | Reduces input tensor along specified axis using given strategy and operation |
| `sum` | [crates/burn-cubecl/src/kernel/reduce/base.rs:112-142]() | Specialized reduction to sum all elements of a tensor |
| `sum_fallback` | [crates/burn-cubecl/src/kernel/reduce/base.rs:93-104]() | Sum with fallback strategy if atomic add unsupported |

These functions internally dispatch to Cubek's reduce routines or shared summation kernels. The `sum` operation offers an optimized "one-shot" kernel using atomic add on hardware that supports it via `supports_atomic_add()` [crates/burn-cubecl/src/kernel/reduce/base.rs:85-90](); otherwise, it falls back to multi-step chained kernels [crates/burn-cubecl/src/kernel/reduce/base.rs:136-138]().

#### Diagram: Sum and Reduce Dispatch Flow

```mermaid
graph TB
    UserCode["UserCode"]
    SumFallback["sum_fallback()"]
    Sum["sum()"]
    ReduceAll["reduce()"]
    SharedSum["shared_sum()"]
    ReduceVirtual["reduce_kernel_virtual()"]

    UserCode -->|"sum"| SumFallback
    SumFallback --> Sum
    UserCode -->|"reduce"| ReduceAll

    Sum -->|"OneShot"| SharedSum
    Sum -->|"Chained"| ReduceAll
    ReduceAll --> ReduceVirtual
```
Sources: [crates/burn-cubecl/src/kernel/reduce/base.rs:85-142](), [crates/burn-cubecl/src/kernel/reduce/base.rs:170-173]()

---

### Reduction Operation Types and Identity Values

Reductions rely on an identity value to handle empty input ranges via `empty_reduce_identity()` [crates/burn-cubecl/src/kernel/reduce/base.rs:40-53]():

| Operation | Identity Value / Behavior | Notes |
|---|---|---|
| `Sum`, `Any` | `0.0` | Additive identity |
| `Prod`, `All` | `1.0` | Multiplicative identity |
| `Mean` | `NaN` (for floats), `None` for integers | No mathematically valid identity |
| `Max`, `Min`, `ArgMax`, `ArgMin`, `TopK` | `None` (no identity) | Empty reduction is invalid |

Zero-length axes are handled by `reduce_empty_axis()` [crates/burn-cubecl/src/kernel/reduce/base.rs:64-82](), which explicitly fills the output with the reduction identity or returns an error (`ReduceError::ReduceAxisTooSmall`) if no identity exists.

Sources: [crates/burn-cubecl/src/kernel/reduce/base.rs:38-82]()

---

### Cumulative Operations (`cumsum`, `cumprod`, `cummin`, `cummax`)

In addition to dimensional aggregations, Burn supports prefix-scan operations along dimensions:
- `cumsum` and `cumprod`: Compute cumulative sums and products [crates/burn-backend-tests/tests/tensor/float/ops/cumulative.rs:7-110]().
- `cummin` and `cummax`: Compute cumulative minimums and maximums, including proper NaN propagation semantics [crates/burn-backend-tests/tests/tensor/float/ops/cumulative.rs:113-241]().

Sources: [crates/burn-backend-tests/tests/tensor/float/ops/cumulative.rs:7-241]()

---

## Execution Strategies (`Unit`, `Plane`, `Cube`)

CubeCL provides three principal kernel strategies to implement reductions, selected based on workload size, vectorization possibilities, and hardware:

| Strategy | Description | Optimized For |
|---|---|---|
| `Unit` | One-dimensional reduction units processing entire vectors | Large vector counts (many elements) |
| `Plane` | Plane-level partial reductions independently combined | Balanced workloads |
| `Cube` | Multi-dimensional cube reductions with hierarchical steps | Small vector counts (few elements) |

These strategies correspond to the `RoutineStrategy` enum variants used by the cubek kernel launcher [crates/burn-cubecl/src/kernel/reduce/tune.rs:20-25]().

Sources: [crates/burn-cubecl/src/kernel/reduce/tune.rs:20-25]()

---

## Autotuning System Architecture

The CubeCL backend uses an autotuning mechanism to select the most efficient kernel strategy for reduction operations at runtime. This mechanism benchmarks multiple candidates and caches the best one keyed by tensor shapes, dtypes, and other metadata.

### Core Autotuning Components

| Component | Role | Code Entities |
|---|---|---|
| `LocalTuner` | Thread-local cache and executor of tuning benchmarks | `cubecl::tune::LocalTuner` [crates/burn-cubecl/src/kernel/reduce/tune.rs:84-85]() |
| Autotune Key Types | Encode key characteristics to identify unique tuning cases | `ReduceDimAutotuneKey` [crates/burn-cubecl/src/kernel/reduce/tune.rs:35-40](), `SumAutotuneKey` [crates/burn-cubecl/src/kernel/reduce/base.rs:26-32]() |
| Tunable Sets | Collections of candidate kernel strategies | `with_routine_tunables` [crates/burn-cubecl/src/kernel/reduce/tune.rs:159-167]() |
| Strategies | Different kernel routines with metadata-based priorities | `RoutineStrategy` variants (`Unit`, `Plane`, `Cube`) [crates/burn-cubecl/src/kernel/reduce/tune.rs:20-25]() |

Sources: [crates/burn-cubecl/src/kernel/reduce/base.rs:26-32](), [crates/burn-cubecl/src/kernel/reduce/tune.rs:18-40](), [crates/burn-cubecl/src/kernel/reduce/tune.rs:159-167]()

---

### Autotuning Tuner Setup and Strategy Priorities

The `with_routine_tunables()` function builds a `TunableSet` containing candidates for each routine and vectorization mode [crates/burn-cubecl/src/kernel/reduce/tune.rs:159-167]().

#### Diagram: Autotuning Strategy Routing and Selection Flow

```mermaid
graph TD
    autotune_reduce_dims_plan["autotune_reduce_dims_plan()"] --> ReduceDimAutotuneKey["ReduceDimAutotuneKey"]
    ReduceDimAutotuneKey --> with_routine_tunables["with_routine_tunables()"]
    with_routine_tunables --> Unit["RoutineStrategy::Unit"]
    with_routine_tunables --> Plane["RoutineStrategy::Plane"]
    with_routine_tunables --> Cube["RoutineStrategy::Cube"]
    Unit --> LocalTunerExecute["LocalTuner::execute()"]
    Plane --> LocalTunerExecute
    Cube --> LocalTunerExecute
```
Sources: [crates/burn-cubecl/src/kernel/reduce/tune.rs:77-99](), [crates/burn-cubecl/src/kernel/reduce/tune.rs:159-181]()

---

## Reduction in Fused Kernels (`burn-cubecl-fusion`)

Reduction operations can be fused with adjacent elementwise or broadcasted operations to minimize global memory roundtrips.

### Fused Reduction Structures

- `ReduceOptimization`: Manages fused reduction state and execution flow [crates/burn-cubecl-fusion/src/optim/reduce/optimization.rs:45-47]().
- `FusedReduce`: Encodes reduction IR metadata, including input/output arguments, accumulator type, axis, and `ReduceInstruction` (`Sum`, `Mean`, `ArgMax`, etc.) [crates/burn-cubecl-fusion/src/optim/reduce/optimization.rs:160-170]().
- `FusedReduceAutotuneKey`: Extends `ReduceAutotuneKey` with fusion block statistics (`fuse_num_reads`, `fuse_num_writes`, `fuse_num_ops`) to ensure correct kernel caching [crates/burn-cubecl-fusion/src/optim/reduce/tune.rs:24-32]().
- `FusedReduceBroadcastedLaunch`: Handles specialized broadcasted reductions within fusion traces [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/launch.rs:40-45]().

#### Diagram: Fused Reduction Optimization Flow

```mermaid
graph TD
    ReduceOptimizationExecute["ReduceOptimization::execute()"] --> ReduceOptimizationTuneArg["ReduceOptimizationTuneArg"]
    ReduceOptimizationTuneArg --> fused_reduce_autotune["fused_reduce_autotune()"]
    fused_reduce_autotune --> FusedReduceLaunch["FusedReduceLaunch"]
    FusedReduceLaunch -->|Success| Complete["Execution Finished"]
    FusedReduceLaunch -->|Error| execute_fallback["ReduceOptimizationTuneArg::execute_fallback()"]
    execute_fallback --> Complete
```
Sources: [crates/burn-cubecl-fusion/src/optim/reduce/optimization.rs:45-47](), [crates/burn-cubecl-fusion/src/optim/reduce/optimization.rs:160-170](), [crates/burn-cubecl-fusion/src/optim/reduce/tune.rs:24-32](), [crates/burn-cubecl-fusion/src/optim/reduce/tune.rs:38-120](), [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/launch.rs:40-45]()

---

