<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · page 8 Quantization and Model Optimization · fetched 2026-11-19 -->

# Quantization and Model Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aten/src/ATen/native/tags.yaml](aten/src/ATen/native/tags.yaml)
- [test/custom_operator/test_infer_schema_annotation.py](test/custom_operator/test_infer_schema_annotation.py)
- [test/custom_operator/test_inplace_tag.py](test/custom_operator/test_inplace_tag.py)
- [test/custom_operator/test_out_variant.py](test/custom_operator/test_out_variant.py)
- [test/inductor/test_mkldnn_pattern_matcher.py](test/inductor/test_mkldnn_pattern_matcher.py)
- [test/test_fake_tensor.py](test/test_fake_tensor.py)
- [tools/testing/discover_tests.py](tools/testing/discover_tests.py)
- [torch/_dynamo/polyfills/itertools.py](torch/_dynamo/polyfills/itertools.py)
- [torch/_higher_order_ops/auto_functionalize.py](torch/_higher_order_ops/auto_functionalize.py)
- [torch/_higher_order_ops/base_hop.py](torch/_higher_order_ops/base_hop.py)
- [torch/_higher_order_ops/while_loop.py](torch/_higher_order_ops/while_loop.py)
- [torch/_inductor/fx_passes/ddp_fusion.py](torch/_inductor/fx_passes/ddp_fusion.py)
- [torch/_inductor/runtime/runtime_utils.py](torch/_inductor/runtime/runtime_utils.py)
- [torch/_library/utils.py](torch/_library/utils.py)
- [torch/_subclasses/fake_impls.py](torch/_subclasses/fake_impls.py)
- [torch/_subclasses/fake_tensor.py](torch/_subclasses/fake_tensor.py)
- [torch/_subclasses/functional_tensor.py](torch/_subclasses/functional_tensor.py)
- [torch/csrc/distributed/autograd/engine/dist_engine.cpp](torch/csrc/distributed/autograd/engine/dist_engine.cpp)
- [torch/sparse/__init__.py](torch/sparse/__init__.py)
- [torch/utils/_pytree.py](torch/utils/_pytree.py)
- [torchgen/model.py](torchgen/model.py)
- [torchgen/native_function_generation.py](torchgen/native_function_generation.py)

</details>



PyTorch provides a comprehensive stack for model optimization, focusing primarily on quantization to reduce model size and improve inference latency. The stack is divided into two main paradigms: legacy **Eager Mode Quantization** and modern **PT2E (PyTorch 2.0 Export) Graph Mode Quantization**. Additionally, the infrastructure supports advanced graph-level fusions, hardware-specific optimizations via **TorchInductor**, and advanced numerical formats like FP8 and low-bit integers.

### High-Level Architecture

The quantization flow typically involves preparation (inserting observers or fake-quantization modules), calibration/training, and conversion into a quantized representation (`quint8`, `qint8`, or `float8_e4m3fn`). 

#### Natural Language to Code Entity Mapping

The following diagram maps high-level quantization concepts and workflows to their primary implementations within the PyTorch repository.

```mermaid
graph TD
    subgraph "Entry Points"
        A["nn.Module (Eager)"]
        B["ExportedProgram (PT2E)"]
        FP8["FP8 Tensors"]
    end

    subgraph "Optimization Workflows"
        A --> C["Eager Mode Quantization"]
        B --> D["PT2E Quantization"]
        FP8 --> FE["_quantize_fp8e4m3"]
    end

    subgraph "Backends and Dispatch"
        C --> E["PackedLinearWeight / qlinear.cpp"]
        D --> F["mkldnn_fusion.py"]
        D --> G["quantization.py"]
    end

    subgraph "Core Code Entities"
        C1["QConfig / PerChannelMinMaxObserver"]
        D1["prepare_fx / convert_fx"]
        FE1["test_mkldnn_pattern_matcher.py"]
    end

    C -.-> C1
    D -.-> D1
    FE -.-> FE1
```
Sources: [test/inductor/test_mkldnn_pattern_matcher.py:21-24](), [torch/_inductor/fx_passes/quantization.py:34-55]()

---

## PT2E Quantization (Post-Training and QAT)

PT2E is the recommended quantization workflow for PyTorch 2.0. It operates on `ExportedProgram` artifacts produced by `torch.export` and targets graph representations using FX nodes. It supports backend-specific quantizers that integrate directly with TorchInductor lowering and hardware accelerators.

* **Workflow**: Uses functions like `prepare_fx` and `convert_fx` to insert observers and lower models into quantized graph modules.
* **Inductor Integration**: Quantized patterns (such as quantized convolutions and linears) are matched and lowered via optimization passes [test/inductor/test_mkldnn_pattern_matcher.py:21-24]().
* **Advanced Numerics**: Supports low-bit weight-only quantization and FP8 scaling formats.

For details, see [PT2E Quantization (Post-Training and QAT)](#8.1).

Sources: [test/inductor/test_mkldnn_pattern_matcher.py:21-24]()

---

## Eager Mode Quantization

Eager Mode Quantization is the legacy approach operating directly on standard `nn.Module` hierarchies using manual module swapping, fusion helpers, and explicit stub modules (`QuantStub`, `DeQuantStub`).

* **Key Components**: Relies on `QConfig` configurations containing observers like `PerChannelMinMaxObserver` and fake-quantization modules.
* **Operator Library**: Quantized operators are registered in ATen and executed via backend engines like FBGEMM, QNNPACK, and OneDNN.
* **Packed Parameters**: Weights are prepacked into custom data structures to optimize memory layouts and access patterns during inference.

For details, see [Eager Mode Quantization](#8.2).

Sources: [test/inductor/test_mkldnn_pattern_matcher.py:21-24]()

---

## Model Optimization and Fusions

Beyond standard quantization flows, PyTorch includes infrastructure for operator fusion, specialized kernel implementations, and hardware-specific acceleration.

* **Primitive Caching**: OneDNN integration uses caching layers to avoid redundant primitive creation overhead during dynamic and static shape executions [test/inductor/test_mkldnn_pattern_matcher.py:21-24]().
* **CUDA Kernels**: Specialized CUDA kernels handle low-bit rowwise quantized embeddings with efficient decompression and accumulation.
* **Reference Numerics**: Validation passes and reference implementations ensure numerical parity across backends.

### System Entity Mapping: Quantized Execution Stack

```mermaid
graph LR
    subgraph "ATen Quantized Operators"
        QOP["qlinear.cpp"]
    end

    subgraph "CPU Backends"
        FBG["PackedLinearWeight"]
        ONED["PackedLinearWeightsOnednn"]
    end

    subgraph "Caching and Execution"
        PC["LinearPrimitiveCache"]
        KE["embedding_bag_nbits_rowwise_offsets_kernel"]
    end

    QOP --> FBG
    QOP --> ONED
    ONED --> PC
    KE --> QOP
```
Sources: [test/inductor/test_mkldnn_pattern_matcher.py:21-24]()

---

