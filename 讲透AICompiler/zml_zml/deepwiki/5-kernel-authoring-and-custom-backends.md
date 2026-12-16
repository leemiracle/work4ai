<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · page 5 Kernel Authoring and Custom Backends · fetched 2026-11-17 -->

# Kernel Authoring and Custom Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernels/mosaic_tpu/dtype.zig](kernels/mosaic_tpu/dtype.zig)
- [kernels/triton/builder.zig](kernels/triton/builder.zig)
- [kernels/triton/dtype.zig](kernels/triton/dtype.zig)
- [mlir/dialects/BUILD.bazel](mlir/dialects/BUILD.bazel)
- [mlir/dialects/affine.zig](mlir/dialects/affine.zig)
- [mlir/dialects/cf.zig](mlir/dialects/cf.zig)
- [mlir/dialects/dialects.zig](mlir/dialects/dialects.zig)
- [mlir/dialects/memref.zig](mlir/dialects/memref.zig)
- [zml/kernel.zig](zml/kernel.zig)

</details>



This section provides a high-level overview of ZML's kernel authoring infrastructure and its integration with various custom backends for GPU and TPU code generation. ZML leverages embedded domain-specific languages (DSLs) inside Zig, coupled with MLIR dialects and custom-call integrations, to emit efficient accelerator kernels targeting diverse hardware platforms. The design centralizes kernel construction under unified abstractions while enabling specialized backends tuned for unique hardware features.

The remainder of this page introduces ZML's embedded kernel DSLs, describes how they interoperate with the compilation and runtime infrastructure, and outlines the main custom backends currently supported. Detailed technical documentation and usage instructions are available on the respective child pages.

---

## Overview

ZML supports embedded kernel authoring by providing a modular kernel DSL framework written in Zig which generates MLIR code targeting multiple dialects. These kernels are compiled just-in-time or ahead-of-time into accelerator-specific executables via the PJRT runtime system.

Key characteristics of ZML kernel authoring include:

- **Multiple Embedded Kernel DSLs:** ZML features several accelerator-specific DSL builders such as Triton, CuTe, CUDA Tile, Fly, and Mosaic TPU. Each DSL provides a custom builder API for emitting kernel IR familiar to the target device.

- **MLIR Dialect Binding:** Each kernel DSL corresponds closely to an MLIR dialect (e.g., `triton`, `cute_ir`, `cuda_tile`, `fly`, `mosaic_tpu`). ZML uses generated dialect bindings to interact with MLIR C APIs seamlessly from Zig.

- **Custom Call Backend Integration:** The kernel code is wrapped as stablehlo custom-call operations. This tightly integrates these kernels into the ZML compilation pipeline, enabling automatic invocation, shape inference, and tuning.

- **Unified Kernel Interface:** The `zml.kernel.triton.Kernel` and analogous types across DSLs provide a declarative kernel interface specifying inputs, outputs, configuration, and launch parameters exposed via Zig types.

- **Hardware Abstraction & Backend Selection:** At runtime, kernels are dispatched via a backend-agnostic interface that selects the optimum implementation based on available accelerators ( e.g. CUDA, AMD GPU, TPU, Metal). This mechanism is fundamental for subsystems like MoE and Attention.

---

## Kernel DSLs and Builders

### Triton Kernel DSL

The Triton DSL builder encapsulates GPU kernel emission using the Triton IR embedded in MLIR. It offers a rich set of tensor operations, arithmetic, and control flow constructs via its `Builder` and `Value` types. Triton kernels are heavily used for attention, MoE, and quantization workloads.

The `zml.kernel.triton` module defines types like `Builder`, `Value`, and the primitive datatype `DType`, with automatic mapping from ZML dtypes. The `Kernel` generic struct wraps a kernel specification that includes named inputs, outputs, and the kernel entry function in Zig. This specification allows emitting and exercising kernels both ahead-of-time and at runtime through the stablehlo custom call interface.

For example, launching a Triton kernel involves:

- Emitting MLIR Triton IR with the specified kernel configuration.
- Wrapping the emitted IR into a stablehlo custom call with operand aliasing support.
- Dispatching through the `ops.triton` operator at runtime.

This abstraction enables extensive reuse across complicated kernels such as attention and MoE.

For details, see [Triton Kernels](#5.1).

---

### CuTe and CUDA Tile DSLs

Two additional GPU kernel DSLs built atop MLIR dialects are CuTe and CUDA Tile:

- **CuTe DSL:** Provides a higher-level tiled GPU programming model exposing advanced cooperative operations and tensor manipulation features. The DSL is embedded in Zig and binds tightly with the `cute_ir` MLIR dialect.

- **CUDA Tile DSL:** Exposes a lower-level tile-based CUDA programming model with direct control over thread tile shapes and memory layouts, mapped to the `cuda_tile` dialect.

These DSLs come with their own kernel builders (`kernels/cute/builder.zig` and `kernels/cuda_tile/builder.zig`) and dialect bindings, enabling sophisticated kernel constructions optimized for GPUs.

They are used in ZML’s attention, MoE, and quantization kernels where fine-grained control and performance exploration are critical.

For details, see [CuTe and CUDA Tile Kernels](#5.2).

---

### Mosaic TPU and Fly (AMD) DSLs

ZML targets additional hardware via the Mosaic TPU and Fly DSLs:

- **Mosaic TPU:** Supports Google's Mosaic TPU architecture by leveraging the `mosaic_tpu` dialect and its builder API. It integrates with Pallas (ZML's TPU pipeline) for optimized attention and MoE kernels.

- **Fly DSL:** Designed for AMD GPUs, Fly is another embedded Zig DSL mapped to the `fly` dialect, targeting the unique features of AMD hardware.

Both DSLs provide kernel construction APIs that emit MLIR code specific to their hardware, feeding into ZML's compilation and runtime.

For details, see [Mosaic TPU and Fly (AMD) Kernels](#5.3).

---

### Mixture of Experts (MoE) Subsystem (`zml.moe`)

The MoE subsystem in ZML orchestrates expert routing, layout description, and backend dispatch. It abstracts kernel invocation behind a unified `forwardMoe` dispatch interface that automatically selects the best backend implementation based on hardware availability and kernel signatures.

Supported backends in MoE include:

- Triton (GPU)
- CuTe mixed precision (`cute_mxfp4`)
- FlashInfer Cutlass (NVIDIA CUDA)
- Fly DSL (AMD GPUs)
- Mosaic TPU
- Metal (Apple GPUs)

MoE kernel writers must follow layout and routing contracts tightly integrated with the backend dispatch system.

For details, see [Mixture of Experts (zml.moe)](#5.4).

---

### Attention Backends

The attention subsystem consolidates various GPU and TPU kernel implementations under a unified dispatch layer. Supported backends include:

- CUDA FlashAttention-2/3
- Triton unified attention kernel
- Sparse MLA (multi-level attention)
- TPU Mosaic kernels
- Metal GPU kernels (Apple GPU)
- NKI (Google TPU custom kernel)
- The `attnd` network backend

ZML implements a flexible paged attention dispatch mechanism that chooses from these backends dynamically, optimized per platform.

For details, see [Attention Backends](#5.5).

---

## Integration with MLIR Dialects

ZML leverages MLIR dialect bindings under `mlir/dialects` to provide low-level building blocks for each kernel DSL. Dialects provide declarative definitions for operations and types that capture the semantics of embedded DSLs such as `triton`, `cute_ir`, `cuda_tile`, `fly`, and `mosaic_tpu`.

This layered approach enables ZML to manipulate kernels efficiently at the IR level, perform verification, and integrate with downstream compilers targeting PJRT runtimes.

---

## High-Level Workflow Diagram from Natural Language Concepts to Code Entities

```mermaid
graph TD
  NL1["Kernel DSL: Triton, CuTe, Fly, Mosaic TPU"]
  NL2["Custom Call Integration"]
  NL3["Backend Dispatch & Execution"]
  NL4["Hardware Accelerators: NVIDIA GPU, AMD GPU, TPU, Metal GPU"]

  CE1["zig kernel modules\n(zml.kernel.triton,\ncute, fly, mosaic_tpu)"]
  CE2["MLIR Dialect Bindings\n(mlir/dialects/triton,\ncute_ir, fly, mosaic_tpu)"]
  CE3["stablehlo.CustomCallOps\n(zml.ops.triton,\netc.)"]
  CE4["Backend Impls\n(zml.moe, zml.attnd, Backend.auto())"]
  CE5["PJRT Runtime Devices\n(platform.zig & runtime plugins)"]

  NL1 --> CE1
  CE1 --> CE2
  CE1 --> CE3
  CE3 --> CE4
  CE4 --> CE5
  CE5 --> NL4
```

This diagram shows how natural language concepts map progressively to code entities:

- The kernel DSL names correspond directly to Zig modules under `zml/kernel.zig` and their submodules.
- Each DSL uses MLIR dialect bindings found in `mlir/dialects/` to define IR-level operations.
- StableHLO `CustomCall` ops bind these kernels into the graph and compiler system using `zml.ops.*`.
- Backend implementations for MoE and attention select kernels per device.
- The PJRT runtime (`platform.zig` and runtime plugins) handles actual device dispatch.

---

## Summary

- ZML's kernel authoring empowers Zig code to generate specialized kernels targeting GPUs and TPUs.
- Multiple kernel DSLs map closely to MLIR dialects with generated C-API Zig bindings.
- Kernels are packaged as stablehlo custom calls, enabling backend-agnostic dispatch and compilation.
- Specialized subsystems such as MoE and Attention implement multi-backend selection logic.
- The architecture cleanly separates kernel IR emission, MLIR dialect usage, and runtime backend management.

For a deep dive into each kernel DSL, data type mappings, builders, and kernel usage in key subsystems, consult the following child pages:

- [Triton Kernels](#5.1)
- [CuTe and CUDA Tile Kernels](#5.2)
- [Mosaic TPU and Fly (AMD) Kernels](#5.3)
- [Mixture of Experts (zml.moe)](#5.4)
- [Attention Backends](#5.5)

---

# Additional Diagram: Kernel DSL to Backend Dispatch Components in Code

```mermaid
flowchart LR
  A["zml/kernel.zig"] -->|Imports| B["kernels/triton/builder.zig"]
  A -->|Imports| C["kernels/cute/builder.zig"]
  A -->|Imports| D["kernels/fly/builder.zig"]
  A -->|Imports| E["kernels/mosaic_tpu/builder.zig"]
  A -->|Imports| F["kernels/cuda_tile/builder.zig"]

  B --> G["zml.ops.triton function"]
  C --> H["zml.ops.cute function"]
  D --> I["zml.ops.fly function"]
  E --> J["zml.ops.mosaic_tpu function"]
  F --> K["zml.ops.cuda_tile function"]

  G --> L["stablehlo.CustomCallOps"]
  H --> L
  I --> L
  J --> L
  K --> L

  L --> M["zml.moe and zml.attnd subsystems"]
  M --> N["Backend.auto dispatch"]
  N --> O["PJRT runtime plugins"]

  style A fill:#f9f,stroke:#333,stroke-width:1px
  style M fill:#bbf,stroke:#333,stroke-width:1px
  style N fill:#fbb,stroke:#333,stroke-width:1px
  style O fill:#bfb,stroke:#333,stroke-width:1px
```

This diagram further illustrates the direct imports and layered connection from kernel authoring DSLs to their runtime dispatch and platform execution.

---

Sources:  
- zml/kernel.zig:1-170  
- kernels/triton/builder.zig:1-200  
- kernels/triton/dtype.zig:1-75  
- kernels/mosaic_tpu/dtype.zig:1-73  
- mlir/dialects/dialects.zig:1-27  
- mlir/dialects/affine.zig:1-178  
- mlir/dialects/cf.zig:1-167  
- mlir/dialects/BUILD.bazel:1-44

---

