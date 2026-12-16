<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · extra page MLIR Bindings and Dialects · fetched 2026-11-17 -->

# MLIR Bindings and Dialects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernels/common/control_flow.zig](kernels/common/control_flow.zig)
- [kernels/mosaic_tpu/README.md](kernels/mosaic_tpu/README.md)
- [kernels/triton/README.md](kernels/triton/README.md)
- [mlir/BUILD.bazel](mlir/BUILD.bazel)
- [mlir/dialects/arith.zig](mlir/dialects/arith.zig)
- [mlir/dialects/cute_ir/BUILD.bazel](mlir/dialects/cute_ir/BUILD.bazel)
- [mlir/dialects/cute_ir/README.md](mlir/dialects/cute_ir/README.md)
- [mlir/dialects/cute_ir/cute_ir.zig](mlir/dialects/cute_ir/cute_ir.zig)
- [mlir/dialects/cute_ir/cute_nvgpu.zig](mlir/dialects/cute_ir/cute_nvgpu.zig)
- [mlir/dialects/cute_ir/include/cute_ir-c/Dialect/BUILD.bazel](mlir/dialects/cute_ir/include/cute_ir-c/Dialect/BUILD.bazel)
- [mlir/dialects/cute_ir/include/cute_ir-c/Dialect/Cute.h](mlir/dialects/cute_ir/include/cute_ir-c/Dialect/Cute.h)
- [mlir/dialects/cute_ir/include/cute_ir-c/Dialect/CuteNVGPU.h](mlir/dialects/cute_ir/include/cute_ir-c/Dialect/CuteNVGPU.h)
- [mlir/dialects/cute_ir/include/cute_ir-c/Dialect/CuteNVGPUTypes.h](mlir/dialects/cute_ir/include/cute_ir-c/Dialect/CuteNVGPUTypes.h)
- [mlir/dialects/cute_ir/include/cute_ir-c/Dialect/CuteTypes.h](mlir/dialects/cute_ir/include/cute_ir-c/Dialect/CuteTypes.h)
- [mlir/dialects/cute_ir/include/cute_ir/Dialect/Cute/IR/BUILD.bazel](mlir/dialects/cute_ir/include/cute_ir/Dialect/Cute/IR/BUILD.bazel)
- [mlir/dialects/func.zig](mlir/dialects/func.zig)
- [mlir/dialects/math.zig](mlir/dialects/math.zig)
- [mlir/dialects/scf.zig](mlir/dialects/scf.zig)
- [mlir/dialects/stablehlo/stablehlo.zig](mlir/dialects/stablehlo/stablehlo.zig)
- [mlir/mlir.h](mlir/mlir.h)
- [mlir/mlir.zig](mlir/mlir.zig)
- [stdx/meta.zig](stdx/meta.zig)

</details>



This page documents ZML's MLIR integration layer, covering the Zig MLIR C-API bindings in `mlir/`, the StableHLO dialect wrapper, and the broad set of registered upstream and custom dialects (`func`, `arith`, `scf`, `llvm`, `nvvm`, `vector`, `memref`, `mosaic_tpu`, `cute_ir`, `cuda_tile`, and `ttir`).

---

## 1. Zig MLIR C-API Bindings (`mlir/`)

ZML interfaces with LLVM and MLIR entirely through a thin C-API wrapper layer written in Zig (`mlir/mlir.zig`) paired with a C shim (`mlir/register.cc`) and declarative build rules (`mlir/BUILD.bazel`). 

### Core Architecture and the `Methods` Mixin

Instead of writing redundant wrapper boilerplates for every MLIR entity (such as `Context`, `Operation`, `Value`, `Type`, `Attribute`, and `Location`), ZML implements a compile-time mixin pattern called `Methods(T, NativeT)` [mlir/mlir.zig:98-131](). This mixin injects standard operations—such as pointer conversion (`.ptr()`), equality comparison (`.eql()`), safe type casting (`.isA()`), and stream formatting (`.format()`)—into each opaque Zig wrapper struct [mlir/mlir.zig:98-131]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MLIR Context"]
        B["MLIR Operation"]
        C["MLIR Type / Attribute"]
    end

    subgraph "Code Entity Space"
        D["mlir.Context [mlir/mlir.zig:133-149]()"]
        E["mlir.Operation [mlir/mlir.zig:21-43]()"]
        F["mlir.Methods(T, NativeT) [mlir/mlir.zig:98-131]()"]
        G["c.MlirContext / c.MlirOperation [mlir/mlir.h:1-18]()"]
    end

    A --> D
    B --> E
    C --> F
    D --> G
    E --> G
    F --> G
```
*Diagram 1: Mapping high-level MLIR structural concepts to their underlying Zig and C-API entities.*

Sources: `[mlir/mlir.zig:1-131]()`, `[mlir/mlir.h:1-18]()`, `[mlir/BUILD.bazel:4-35]()`

---

## 2. StableHLO Dialect Wrapper (`mlir/dialects/stablehlo/stablehlo.zig`)

ZML compiles high-level operations into **StableHLO**, ensuring hardware-portable intermediate representations that lower cleanly via XLA.

### Implementation and Operation Factories

The StableHLO wrapper exposes unary, binary, and casting operations as high-order comptime generator functions [mlir/dialects/stablehlo/stablehlo.zig:55-89](). For instance, element-wise unary operations are generated via `unaryOp`, which automatically configures result type inference and operation location [mlir/dialects/stablehlo/stablehlo.zig:67-77]().

```zig
fn unaryOp(comptime op_name: []const u8) type {
    return struct {
        pub fn call(ctx: *mlir.Context, value: *const mlir.Value, location: *const mlir.Location) *mlir.Operation {
            return mlir.Operation.make(ctx, op_name, .{
                .operands = .{ .flat = &.{value} },
                .result_type_inference = true,
                .location = location,
            });
        }
    };
}
```
*Reference implementation pattern for StableHLO unary operations [mlir/dialects/stablehlo/stablehlo.zig:67-77]().*

Advanced operations such as `composite`, `cholesky`, and fine-grained `DotPrecision` / `DotAlgorithm` control are explicitly defined to support complex tensor lowering and hardware acceleration overrides [mlir/dialects/stablehlo/stablehlo.zig:91-169]().

Sources: `[mlir/dialects/stablehlo/stablehlo.zig:1-169]()`

---

## 3. Registered Dialects Overview

ZML registers a wide variety of upstream LLVM/MLIR dialects alongside specialized domain-specific dialects for GPU/TPU kernel emission. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        H["Standard Control Flow & Math"]
        I["GPU / TPU Custom Dialects"]
    end

    subgraph "Code Entity Space"
        J["mlir/dialects/func.zig [mlir/dialects/func.zig:1-101]()"]
        K["mlir/dialects/arith.zig [mlir/dialects/arith.zig:1-194]()"]
        L["mlir/dialects/scf.zig [mlir/dialects/scf.zig:1-179]()"]
        M["mlir/dialects/math.zig [mlir/dialects/math.zig:1-187]()"]
        N["kernels/mosaic_tpu [kernels/mosaic_tpu/README.md:1-34]()"]
        O["mlir/dialects/cute_ir/cute_nvgpu.zig [mlir/dialects/cute_ir/cute_nvgpu.zig:1-46]()"]
        P["kernels/triton/README.md [kernels/triton/README.md:1-26]()"]
    end

    H --> J
    H --> K
    H --> L
    H --> M
    I --> N
    I --> O
    I --> P
```
*Diagram 2: Dialect categorization from logical grouping to file and module namespaces.*

### Summary of Registered Dialects

| Dialect Namespace | Purpose & Role in ZML | Key Bindings File |
| :--- | :--- | :--- |
| `func` | Function definitions, external declarations, and calls. | `[mlir/dialects/func.zig:1-101]()` |
| `arith` | Integer/float scalar arithmetic, constants, and comparisons. | `[mlir/dialects/arith.zig:1-194]()` |
| `scf` | Structured control flow (`scf.for`, `scf.if`, `scf.while`, `scf.parallel`). | `[mlir/dialects/scf.zig:1-179]()` |
| `math` | Special math functions (`math.exp`, `math.sqrt`, `math.fma`, `math.powf`). | `[mlir/dialects/math.zig:1-187]()` |
| `llvm` & `nvvm` | Low-level LLVM IR constructs and NVIDIA NVVM intrinsic lowering. | `[mlir/mlir.h:1-18]()` |
| `vector` & `memref` | Vector register operations and memory reference abstractions. | `[mlir/mlir.h:1-18]()` |
| `mosaic_tpu` | TPU Pallas / Mosaic kernel IR generation for Google TPUs. | `[kernels/mosaic_tpu/README.md:1-34]()` |
| `cute_ir` / `cute_nvgpu` | NVIDIA CuTe layout and GPU atom definitions (TMA, MMA). | `[mlir/dialects/cute_ir/cute_nvgpu.zig:1-46]()` |
| `cuda_tile` | CUDA tile-based programming abstractions. | Third-party submodule bindings |
| `ttir` (Triton) | Triton GPU kernel IR emission for custom attention/MoE kernels. | `[kernels/triton/README.md:1-26]()` |

Sources: `[mlir/mlir.h:1-18]()`, `[mlir/dialects/func.zig:1-101]()`, `[mlir/dialects/arith.zig:1-194]()`, `[mlir/dialects/scf.zig:1-179]()`, `[mlir/dialects/math.zig:1-187]()`, `[kernels/mosaic_tpu/README.md:1-34]`, `[mlir/dialects/cute_ir/cute_nvgpu.zig:1-46]()`, `[kernels/triton/README.md:1-26]()`

---

