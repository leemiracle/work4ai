<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorflow · page 13 Grappler Graph Optimization · fetched 2026-11-19 -->

# Grappler Graph Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorflow/c/experimental/grappler/BUILD](tensorflow/c/experimental/grappler/BUILD)
- [tensorflow/c/experimental/grappler/grappler.cc](tensorflow/c/experimental/grappler/grappler.cc)
- [tensorflow/c/experimental/grappler/grappler.h](tensorflow/c/experimental/grappler/grappler.h)
- [tensorflow/c/experimental/grappler/grappler_internal.h](tensorflow/c/experimental/grappler/grappler_internal.h)
- [tensorflow/c/experimental/grappler/grappler_test.cc](tensorflow/c/experimental/grappler/grappler_test.cc)
- [tensorflow/core/grappler/optimizers/BUILD](tensorflow/core/grappler/optimizers/BUILD)
- [tensorflow/core/grappler/optimizers/auto_mixed_precision.cc](tensorflow/core/grappler/optimizers/auto_mixed_precision.cc)
- [tensorflow/core/grappler/optimizers/auto_mixed_precision.h](tensorflow/core/grappler/optimizers/auto_mixed_precision.h)
- [tensorflow/core/grappler/optimizers/auto_mixed_precision_test.cc](tensorflow/core/grappler/optimizers/auto_mixed_precision_test.cc)
- [tensorflow/core/grappler/optimizers/auto_parallel.cc](tensorflow/core/grappler/optimizers/auto_parallel.cc)
- [tensorflow/core/grappler/optimizers/auto_parallel_test.cc](tensorflow/core/grappler/optimizers/auto_parallel_test.cc)
- [tensorflow/core/grappler/optimizers/common_subgraph_elimination.cc](tensorflow/core/grappler/optimizers/common_subgraph_elimination.cc)
- [tensorflow/core/grappler/optimizers/common_subgraph_elimination_test.cc](tensorflow/core/grappler/optimizers/common_subgraph_elimination_test.cc)
- [tensorflow/core/grappler/optimizers/custom_graph_optimizer_registry.cc](tensorflow/core/grappler/optimizers/custom_graph_optimizer_registry.cc)
- [tensorflow/core/grappler/optimizers/custom_graph_optimizer_registry.h](tensorflow/core/grappler/optimizers/custom_graph_optimizer_registry.h)
- [tensorflow/core/grappler/optimizers/custom_graph_optimizer_registry_test.cc](tensorflow/core/grappler/optimizers/custom_graph_optimizer_registry_test.cc)
- [tensorflow/core/grappler/optimizers/meta_optimizer.cc](tensorflow/core/grappler/optimizers/meta_optimizer.cc)
- [tensorflow/core/grappler/optimizers/meta_optimizer.h](tensorflow/core/grappler/optimizers/meta_optimizer.h)
- [tensorflow/core/grappler/optimizers/meta_optimizer_test.cc](tensorflow/core/grappler/optimizers/meta_optimizer_test.cc)
- [tensorflow/core/grappler/optimizers/mkl_remapper_test.cc](tensorflow/core/grappler/optimizers/mkl_remapper_test.cc)
- [tensorflow/core/grappler/optimizers/remapper.cc](tensorflow/core/grappler/optimizers/remapper.cc)
- [tensorflow/core/grappler/optimizers/remapper_test.cc](tensorflow/core/grappler/optimizers/remapper_test.cc)
- [tensorflow/core/grappler/optimizers/tfg_optimizer_hook.cc](tensorflow/core/grappler/optimizers/tfg_optimizer_hook.cc)
- [tensorflow/core/grappler/optimizers/tfg_optimizer_hook.h](tensorflow/core/grappler/optimizers/tfg_optimizer_hook.h)
- [tensorflow/core/grappler/optimizers/tfg_optimizer_hook_test.cc](tensorflow/core/grappler/optimizers/tfg_optimizer_hook_test.cc)
- [tensorflow/core/grappler/optimizers/tfg_passes_builder.cc](tensorflow/core/grappler/optimizers/tfg_passes_builder.cc)
- [tensorflow/core/grappler/optimizers/tfg_passes_builder.h](tensorflow/core/grappler/optimizers/tfg_passes_builder.h)
- [tensorflow/core/grappler/utils/grappler_test.cc](tensorflow/core/grappler/utils/grappler_test.cc)
- [tensorflow/core/ir/importexport/BUILD](tensorflow/core/ir/importexport/BUILD)
- [tensorflow/core/protobuf/rewriter_config.proto](tensorflow/core/protobuf/rewriter_config.proto)
- [tensorflow/python/distribute/integration_test/saved_model_test.py](tensorflow/python/distribute/integration_test/saved_model_test.py)
- [tensorflow/python/grappler/auto_mixed_precision_test.py](tensorflow/python/grappler/auto_mixed_precision_test.py)
- [tensorflow/python/grappler/layout_optimizer_test.py](tensorflow/python/grappler/layout_optimizer_test.py)
- [tensorflow/python/grappler/remapper_test.py](tensorflow/python/grappler/remapper_test.py)
- [tensorflow/tf_framework_version_script.lds](tensorflow/tf_framework_version_script.lds)
- [tensorflow/tf_private_symbols.lds](tensorflow/tf_private_symbols.lds)
- [third_party/xla/xla/tsl/util/use_cudnn.cc](third_party/xla/xla/tsl/util/use_cudnn.cc)

</details>



Grappler is TensorFlow's primary graph optimization framework. It operates on the `GraphDef` representation to perform various graph-level transformations, including hardware-independent optimizations such as constant folding and arithmetic simplification, as well as hardware-dependent transformations like operation fusion and automatic mixed-precision conversion.

At a high level, Grappler serves as a meta-optimizer orchestrating a pipeline of individual optimization passes. It is extensible, supporting custom optimizer registration and integrates with MLIR-based optimization passes through the TensorFlow Graph (TFG) dialect.

---

### Grappler Architecture Overview

The core orchestration of Grappler is managed by the `MetaOptimizer` class, which sequences multiple graph rewriting passes based on configuration and profiling information. Grappler works on a `GrapplerItem`, which encapsulates a TensorFlow graph (`GraphDef`) along with metadata, and it outputs an optimized `GraphDef`.

Key components of Grappler include:

- **Meta-Optimizer**  
  Orchestrates execution of multiple graph optimization passes such as constant folding, arithmetic simplification, and remapping. The optimizers selected are driven via `ConfigProto` settings (e.g., `RewriterConfig`). It supports multiple optimization iterations for progressive graph refinement.  
  Defined mainly in `tensorflow/core/grappler/optimizers/meta_optimizer.cc`.

- **Remapper**  
  A specialized pass targeting operation fusion. It detects subgraphs matching specific patterns (e.g., `Conv2D + BiasAdd + Activation`) and fuses them into more efficient single operations (e.g., `_FusedConv2D`). It also includes platform-specific fusions such as Intel's `_MklSwish` op. The remapper relies on graph view abstractions and symbolic shapes for pattern matching and fusion decisions.  
  Implemented in `tensorflow/core/grappler/optimizers/remapper.cc`.

- **Auto Mixed Precision (AMP)**  
  Automatically transforms parts of the graph to use lower precision data types like `float16` or `bfloat16` where numerically safe and beneficial, particularly on hardware accelerators (e.g., NVIDIA GPUs with Tensor Cores). It inserts `Cast` operations to handle precision transitions and maintains correctness. AMP is enabled based on device capabilities and optimization configuration.  
  Core implementation lives in `tensorflow/core/grappler/optimizers/auto_mixed_precision.cc` and uses predefined allow/deny lists for safe ops from `auto_mixed_precision_lists.h`.

- **TFG Optimizer Hook**  
  Embeds MLIR-based optimization passes within Grappler by converting the TensorFlow `GraphDef` into the MLIR TFG dialect, running a pass pipeline, and converting the optimized module back to `GraphDef`. This integration allows leveraging the powerful MLIR ecosystem for graph transformations while maintaining compatibility with Grappler’s existing interface.  
  Managed by the `TFGGrapplerOptimizer` class in `tensorflow/core/grappler/optimizers/tfg_optimizer_hook.cc`, with pass pipelines constructed in `tfg_passes_builder.cc`.

- **Custom Optimizer Registration**  
  Grappler supports registering bespoke graph optimizers that can be plugged into the optimization pipeline, enabling extensibility beyond built-in transformations through the `CustomGraphOptimizerRegistry`.

---

### Code Entity Space: Grappler Optimization Lifecycle

The diagram below bridges the conceptual components of Grappler to their key code entities, illustrating the flow of optimization request from entry point to final optimized graph.

**Grappler Execution Flow and Key Code Entities**
```mermaid
graph TD
    subgraph EntryPoint
        A["MetaOptimizer::Optimize()"]
    end

    subgraph PassSelection
        B["GetOptimizers (config-driven)"]
        C["CustomGraphOptimizerRegistry"]
    end

    subgraph CoreOptimizers
        D["Remapper"]
        E["ArithmeticOptimizer"]
        F["ConstantFolding"]
        G["AutoMixedPrecision"]
    end

    subgraph MLIRIntegration
        H["TFGGrapplerOptimizer"]
        I["ImportGraphDef (TFG Dialect)"]
        J["Run MLIR Pass Pipeline"]
        K["ExportGraphDef"]
    end

    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    H --> I
    I --> J
    J --> K
    K --> A
```

---

## 13.1 Meta-Optimizer and Pass Pipeline

The `MetaOptimizer` is the orchestrator of the optimization lifecycle in Grappler. It repeatedly applies a set of registered optimizers to the input graph, producing incrementally optimized versions. The number of iterations and the specific passes executed are configurable through the `RewriterConfig` found in TensorFlow's `ConfigProto`.

Internally, `MetaOptimizer` builds its list of optimization passes by combining built-in optimizers (e.g., `ConstantFolding`, `FunctionOptimizer`, `ModelPruner`) and custom optimizers registered via the global registry. It respects optimizer attributes such as "run-once" for limiting optimization iterations.

For MLIR integration, Grappler uses the `TFGGrapplerOptimizer` hook, which converts `GraphDef` into an MLIR TFG dialect module, executes a user-configurable MLIR pass pipeline (defined by a `TFGPassPipelineBuilder`), and converts the optimized MLIR module back to a `GraphDef`. This TFG optimizer runs inside the MetaOptimizer as just another optimizer, allowing seamless integration.

The graph rewriting lifecycle handled by the MetaOptimizer ensures grappler-wide graph validation and size/debug logging before and after optimization rounds, and facilitates interaction with Grappler's cluster abstraction and device information.

For implementation details, see [Meta-Optimizer and Pass Pipeline](#13.1).

---

## 13.2 Op Fusion, Mixed Precision and TensorRT

### Op Fusion via Remapper

The `Remapper` optimizer targets graph patterns where multiple operations can be amalgamated into a single, fused operation yielding better kernel utilization and runtime efficiency. Common fusions include:

- `Conv2D + BiasAdd + <Activation>` → `_FusedConv2D`  
- `MatMul + BiasAdd + <Activation>` → `_FusedMatMul`  
- `DepthwiseConv2dNative + BiasAdd + <Activation>` → `_FusedDepthwiseConv2dNative`

Supported activation functions commonly include `Relu`, `Relu6`, and `Elu`, with some extended support like `LeakyRelu` and `Mish`.

The remapper employs the `RemapperContext` that tracks nodes to preserve, inferred graph properties, and layout/environment flags essential for safe and profitable fusions.

### Automatic Mixed Precision (AMP)

The `AutoMixedPrecision` pass targets conversion of eligible floating-point operations from `float32` to reduced precision formats (`float16` or `bfloat16`) to leverage hardware acceleration features. It consults allowlists and denylists of operations safe for conversion and adapts casts appropriately to preserve numerical correctness.

The decision to enable AMP depends on device capability checks such as GPU architecture or Intel MKL support (AMX instructions), and the user can toggle this via graph rewrite configurations.

### TensorRT (tf2tensorrt) Integration

While not detailed in this page, Grappler additionally supports integration with TensorRT for runtime kernel optimizations targeting NVIDIA GPUs. This is exposed via the TensorRT conversion and optimization passes within the Grappler pipeline.

### MKL/oneDNN Integration

When MKL (oneDNN) is enabled, Grappler's `Remapper` and other passes can exploit MKL-specific layout and fusion patterns. The `MklLayoutPass` rewrites the graph to use MKL-optimized kernels, propagating layout metadata to reduce layout conversions, improving performance on Intel CPU platforms.

---

**Mapping of Fusion and Mixed Precision to Code**

```mermaid
graph LR
    subgraph FusionPatterns
        R1["Conv2D + BiasAdd + Activation"] --> FusedConv["_FusedConv2D"]
        R2["MatMul + BiasAdd + Activation"] --> FusedMatMul["_FusedMatMul"]
        R3["DepthwiseConv2dNative + BiasAdd + Activation"] --> FusedDepthwise["_FusedDepthwiseConv2dNative"]
    end

    subgraph AutoMixedPrecision
        AMP["AutoMixedPrecision"]
        AMP --> AllowList["Safe FP16 ops"]
        AMP --> DenyList["Ops requiring FP32"]
        AMP --> Casts["Insert Cast nodes"]
    end

    subgraph MKLIntegration
        MKL["MklLayoutPass & oneDNN Kernels"]
        FusionPatterns --> MKL
        AMP -.-> MKL
    end

    FusedConv --> MKL
    FusedMatMul --> MKL
```

---

### Summary

Grappler's graph optimization combines several orthogonal strategies:

- The **MetaOptimizer** controls the global optimization procedure.
- The **Remapper** fuses common operation subgraphs improving kernel efficiency.
- **AutoMixedPrecision** exploits lower-precision hardware to accelerate computation.
- The **TFG optimizer hook** extends Grappler with scalable MLIR-based transformations.
- **Custom optimizers** enable extensibility for specialized use cases.
- Hardware-specific optimizations, including MKL and TensorRT, enhance performance on target platforms.

For comprehensive technical details on the MetaOptimizer orchestration and the remapper, mixed precision, and TensorRT passes, refer to the child pages:

- [Meta-Optimizer and Pass Pipeline](#13.1)
- [Op Fusion, Mixed Precision and TensorRT](#13.2)

---

**Sources:**  
- tensorflow/core/grappler/optimizers/meta_optimizer.cc:1-160  
- tensorflow/core/grappler/optimizers/remapper.cc:59-130  
- tensorflow/core/grappler/optimizers/auto_mixed_precision.cc:16-188  
- tensorflow/core/grappler/optimizers/tfg_optimizer_hook.cc:1-168  
- tensorflow/core/grappler/optimizers/tfg_passes_builder.cc:27-67  
- tensorflow/core/grappler/optimizers/custom_graph_optimizer_registry.h:25-50

---

