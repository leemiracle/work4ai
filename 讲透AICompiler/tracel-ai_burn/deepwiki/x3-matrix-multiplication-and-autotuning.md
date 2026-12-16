<!-- source: DeepWiki mcp.deepwiki.com · repo tracel-ai/burn · extra page Matrix Multiplication and Autotuning · fetched 2026-11-17 -->

# Matrix Multiplication and Autotuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-backend-tests/tests/cubecl/collective_skip.rs](crates/burn-backend-tests/tests/cubecl/collective_skip.rs)
- [crates/burn-backend-tests/tests/cubecl/interpolate_nearest.rs](crates/burn-backend-tests/tests/cubecl/interpolate_nearest.rs)
- [crates/burn-backend-tests/tests/cubecl/matmul.rs](crates/burn-backend-tests/tests/cubecl/matmul.rs)
- [crates/burn-backend-tests/tests/cubecl/mod.rs](crates/burn-backend-tests/tests/cubecl/mod.rs)
- [crates/burn-backend-tests/tests/cubecl/scatter_nd.rs](crates/burn-backend-tests/tests/cubecl/scatter_nd.rs)
- [crates/burn-backend-tests/tests/tensor/bool/ops/gather_scatter_nd.rs](crates/burn-backend-tests/tests/tensor/bool/ops/gather_scatter_nd.rs)
- [crates/burn-backend-tests/tests/tensor/bool/ops/mod.rs](crates/burn-backend-tests/tests/tensor/bool/ops/mod.rs)
- [crates/burn-cubecl-fusion/src/engine/codegen/base.rs](crates/burn-cubecl-fusion/src/engine/codegen/base.rs)
- [crates/burn-cubecl-fusion/src/engine/codegen/tensor.rs](crates/burn-cubecl-fusion/src/engine/codegen/tensor.rs)
- [crates/burn-cubecl-fusion/src/engine/codegen/view.rs](crates/burn-cubecl-fusion/src/engine/codegen/view.rs)
- [crates/burn-cubecl-fusion/src/engine/trace/base.rs](crates/burn-cubecl-fusion/src/engine/trace/base.rs)
- [crates/burn-cubecl-fusion/src/optim/matmul/args.rs](crates/burn-cubecl-fusion/src/optim/matmul/args.rs)
- [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs](crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce/optimization.rs](crates/burn-cubecl-fusion/src/optim/reduce/optimization.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce/tune.rs](crates/burn-cubecl-fusion/src/optim/reduce/tune.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/launch.rs](crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/launch.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/tune.rs](crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/tune.rs)
- [crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/unit.rs](crates/burn-cubecl-fusion/src/optim/reduce_broadcasted/unit.rs)
- [crates/burn-cubecl/src/element.rs](crates/burn-cubecl/src/element.rs)
- [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/base.rs](crates/burn-cubecl/src/kernel/conv/conv_transpose2d/base.rs)
- [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/tune.rs](crates/burn-cubecl/src/kernel/conv/conv_transpose2d/tune.rs)
- [crates/burn-cubecl/src/kernel/index/gather_nd.rs](crates/burn-cubecl/src/kernel/index/gather_nd.rs)
- [crates/burn-cubecl/src/kernel/index/scatter_nd.rs](crates/burn-cubecl/src/kernel/index/scatter_nd.rs)
- [crates/burn-cubecl/src/kernel/matmul/base.rs](crates/burn-cubecl/src/kernel/matmul/base.rs)
- [crates/burn-cubecl/src/kernel/reduce/base.rs](crates/burn-cubecl/src/kernel/reduce/base.rs)
- [crates/burn-cubecl/src/kernel/reduce/tune.rs](crates/burn-cubecl/src/kernel/reduce/tune.rs)

</details>



This page describes the matrix multiplication kernel implementations and the autotuning system within Burn's CubeCL-based backends (`burn-cubecl` and `burn-cubecl-fusion`). It covers strategy variants built on top of `cubek` tile-DSL routines (such as CMMA, MMA, TMA, and double buffering), tensor transformation policies, quantization handling, and the runtime autotuning system used to select optimal implementations.

Sources: [crates/burn-cubecl/src/kernel/matmul/base.rs:1-67](), [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:1-215]()

## Overview and Execution Flow

Matrix multiplication in the CubeCL backend is implemented through tile-DSL routines provided by the `cubek` library [crates/burn-cubecl/src/kernel/matmul/base.rs:5-8](). The high-level entry point `matmul` manages output allocation, global/tensor-wide scale dequantization, broadcast-rhs folding, and delegates to tile-DSL launcher routines [crates/burn-cubecl/src/kernel/matmul/base.rs:42-67]().

| Component | Role | Source |
|---|---|---|
| `matmul` | High-level entry point for matrix multiplication supporting autotuning or direct heuristic selection. | [crates/burn-cubecl/src/kernel/matmul/base.rs:42-67]() |
| `MatmulStrategy` | Enum defining runtime execution mode (`Autotune` vs `Cube`). | [crates/burn-cubecl/src/kernel/matmul/base.rs:12-29]() |

### Natural Language to Code Entity Mapping: Matmul Dispatch

This diagram bridges natural language space to code entity space for matrix multiplication invocation and dispatch.

```mermaid
graph TD
    User["UserTensorMatmul"] -->|Calls| MatmulFunc["matmul(lhs, rhs, out, strategy, out_dtype) [crates/burn-cubecl/src/kernel/matmul/base.rs:42-48]"]
    MatmulFunc -->|Checks| TransformPolicy["MatmulTransformPolicy [crates/burn-cubecl/src/kernel/matmul/base.rs:58-63]"]
    TransformPolicy -->|Invokes| TileLaunch["tile::launch() [crates/burn-cubecl/src/kernel/matmul/base.rs:65]"]
    TileLaunch -->|Strategy| StrategyEnum["MatmulStrategy [crates/burn-cubecl/src/kernel/matmul/base.rs:12-29]"]
    StrategyEnum -->|Converts| OpStrategy["MatmulOpStrategy [crates/burn-cubecl/src/kernel/matmul/base.rs:31-39]"]
```

Sources: [crates/burn-cubecl/src/kernel/matmul/base.rs:12-67]()

## Matmul Strategies and Tile-DSL Routines

Burn leverages `cubek`'s tile-DSL routines to execute hardware-accelerated matrix multiplication across different GPU architectures.

### Strategy Variants and Hardware Acceleration

The `MatmulStrategy` enum controls whether kernel execution relies on runtime autotuning or standard heuristic selection [crates/burn-cubecl/src/kernel/matmul/base.rs:12-29]().

```rust
pub enum MatmulStrategy {
    #[cfg(feature = "autotune")]
    Autotune,
    Cube,
}
```
* **`Autotune`**: Measures different tile-DSL routines against the problem shape and hardware capability to select the fastest variant [crates/burn-cubecl/src/kernel/matmul/base.rs:13-15]().
* **`Cube`**: Uses `cubek`'s heuristic rules directly without running a calibration benchmarking phase [crates/burn-cubecl/src/kernel/matmul/base.rs:16-17]().

Under the hood, tile routines utilize specialized hardware features when available:
- **CMMA / MMA**: Cooperative Matrix Multiply and Accumulate instructions (such as Tensor Cores on NVIDIA GPUs or equivalent matrix instructions on AMD/other accelerators) executed via `cubek` tile-DSL.
- **TMA**: Tensor Memory Accelerator asynchronous bulk copy mechanisms for moving data between global and shared memory efficiently.
- **Double Buffering**: Overlapping global-to-shared memory loads with compute cycles to hide latency in heavy matrix multiplication loops.

When executing batched matrix multiplications with broadcast RHS shapes (e.g., `[.., b, m, k] @ [.., 1, k, n]`), Burn applies a metadata transformation policy to fold the batch dimensions into a single matrix multiplication (`[.., 1, b*m, k]`), avoiding redundant RHS re-reads [crates/burn-cubecl/src/kernel/matmul/base.rs:51-63]().

Sources: [crates/burn-cubecl/src/kernel/matmul/base.rs:12-39]()

## Fused Matmuls and Autotuning Architecture

Within `burn-cubecl-fusion`, matrix multiplication operations can be fused with subsequent element-wise operations using `MatmulOptimization` [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:18-21]().

### Natural Language to Code Entity Mapping: Fusion Optimization and Autotune

This diagram maps the fusion and autotune execution flow to their concrete code entities in `burn-cubecl-fusion`.

```mermaid
graph TD
    FusionEngine["FusedOperation::run [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:214-220]"] -->|Wraps| OptExec["MatmulOptimization::execute [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:126-130]"]
    OptExec -->|Builds Arg| TunableArg["MatmulOptimizationTuneArg [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:23-28]"]
    TunableArg -->|Checks Stored Tiles| CheckStored["tile::execute [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:141]"]
    CheckStored -->|Fallback| FallbackRun["MatmulOptimizationTuneArg::execute_fallback [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:68-100]"]
    FallbackRun -->|Launches Fallback| Launcher["FuseTraceLauncher [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:94-96]"]
```

Sources: [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:23-28], [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:68-100], [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:126-145], [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:214-220]()

### Key Components of Fused Matmul Optimization

| Component | Description | Source |
|---|---|---|
| `MatmulOptimization` | Represents a fused matmul operation followed by element-wise operations into a single kernel. | [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:18-21]() |
| `MatmulOptimizationTuneArg` | Holds optimization info and fallback execution handlers for the autotuner. | [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:23-28]() |
| `FusedMatmul` | Struct storing left-hand side (`lhs`), right-hand side (`rhs`), output (`out`), and binary operator IR (`op`). | [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:179-191]() |
| `MatmulArg` | Argument enum representing either normal fuse arguments or quantized data, scales, precision, and schemes. | [crates/burn-cubecl-fusion/src/optim/matmul/args.rs:5-15]() |

Sources: [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:18-191](), [crates/burn-cubecl-fusion/src/optim/matmul/args.rs:5-15]()

## Quantization and Data Handling

Quantized inputs are handled seamlessly across both unfused and fused matmul pipelines:
1. **Quantized Matmul Arguments**: In `burn-cubecl-fusion`, `MatmulArg::Quantized` explicitly carries quantization data, scales, precision types, and `QuantScheme` specifications [crates/burn-cubecl-fusion/src/optim/matmul/args.rs:9-14]().
2. **Framework Fallback**: If a storage-tiled or complex quantized operand requires special handling, the execution path falls back to safe execution routines [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:137-145]().

Sources: [crates/burn-cubecl-fusion/src/optim/matmul/optimization.rs:137-145](), [crates/burn-cubecl-fusion/src/optim/matmul/args.rs:5-15]()

---

