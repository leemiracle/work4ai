<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 12 Quantization System · fetched 2026-11-19 -->

# Quantization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorrt_llm/_torch/autotuner.py](tensorrt_llm/_torch/autotuner.py)
- [tensorrt_llm/_torch/custom_ops/cute_dsl_custom_ops.py](tensorrt_llm/_torch/custom_ops/cute_dsl_custom_ops.py)
- [tensorrt_llm/_torch/custom_ops/torch_custom_ops.py](tensorrt_llm/_torch/custom_ops/torch_custom_ops.py)
- [tensorrt_llm/_torch/custom_ops/trtllm_gen_custom_ops.py](tensorrt_llm/_torch/custom_ops/trtllm_gen_custom_ops.py)
- [tensorrt_llm/_torch/models/modeling_bert.py](tensorrt_llm/_torch/models/modeling_bert.py)
- [tensorrt_llm/_torch/models/modeling_deepseekv3.py](tensorrt_llm/_torch/models/modeling_deepseekv3.py)
- [tensorrt_llm/_torch/models/modeling_llama.py](tensorrt_llm/_torch/models/modeling_llama.py)
- [tensorrt_llm/_torch/models/modeling_llama_min_latency.py](tensorrt_llm/_torch/models/modeling_llama_min_latency.py)
- [tensorrt_llm/_torch/models/modeling_mixtral.py](tensorrt_llm/_torch/models/modeling_mixtral.py)
- [tensorrt_llm/_torch/models/modeling_mllama.py](tensorrt_llm/_torch/models/modeling_mllama.py)
- [tensorrt_llm/_torch/models/modeling_nemotron.py](tensorrt_llm/_torch/models/modeling_nemotron.py)
- [tensorrt_llm/_torch/models/modeling_qwen.py](tensorrt_llm/_torch/models/modeling_qwen.py)
- [tensorrt_llm/_torch/models/modeling_qwen3.py](tensorrt_llm/_torch/models/modeling_qwen3.py)
- [tensorrt_llm/_torch/models/modeling_qwen3_moe.py](tensorrt_llm/_torch/models/modeling_qwen3_moe.py)
- [tensorrt_llm/_torch/models/modeling_qwen_moe.py](tensorrt_llm/_torch/models/modeling_qwen_moe.py)
- [tensorrt_llm/_torch/models/modeling_utils.py](tensorrt_llm/_torch/models/modeling_utils.py)
- [tensorrt_llm/_torch/modules/attention.py](tensorrt_llm/_torch/modules/attention.py)
- [tensorrt_llm/_torch/modules/embedding.py](tensorrt_llm/_torch/modules/embedding.py)
- [tensorrt_llm/_torch/modules/linear.py](tensorrt_llm/_torch/modules/linear.py)
- [tensorrt_llm/_torch/utils.py](tensorrt_llm/_torch/utils.py)
- [tests/unittest/_torch/attention/test_flashinfer_decode_tensor_cores.py](tests/unittest/_torch/attention/test_flashinfer_decode_tensor_cores.py)
- [tests/unittest/_torch/misc/test_autotuner.py](tests/unittest/_torch/misc/test_autotuner.py)

</details>



## Purpose and Scope

TensorRT-LLM’s quantization system connects model-level quantization settings with quantized linear-layer execution and supporting weight and scale transformations. This page provides a high-level map of those parts; detailed configuration, kernel, and weight-management behavior belongs in the linked child pages. [tensorrt_llm/_torch/modules/linear.py:21-37]()

Sources: [tensorrt_llm/_torch/modules/linear.py:21-37]()

## Quantization Architecture and Code Entities

At a high level, quantization involves selecting settings, preparing weights and scales, and executing compatible operations. In the PyTorch linear module, `Linear`-related code imports `QuantConfig` and `QuantAlgo`, alongside FP8 and FP4 utilities and weight-preprocessing functionality. [tensorrt_llm/_torch/modules/linear.py:21-37]()

The diagram maps these concepts to code entities visible in the provided source. It is a navigation aid, not a complete execution trace.

**Diagram: Quantization concepts and code entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Settings["Quantization settings"]
        Algorithm["Algorithm selection"]
        Weights["Weight preparation"]
        Execution["Quantized execution"]
    end

    subgraph "Code Entity Space"
        QuantConfig["QuantConfig"]
        QuantAlgo["QuantAlgo"]
        Preprocess["preprocess_weights_for_mixed_gemm"]
        FP8Utils["fp8_utils"]
        FP4Utils["fp4_utils"]
        Linear["tensorrt_llm/_torch/modules/linear.py"]
    end

    Settings --> QuantConfig
    Algorithm --> QuantAlgo
    Weights --> Preprocess
    Weights --> FP8Utils
    Weights --> FP4Utils
    QuantConfig --> Linear
    QuantAlgo --> Linear
    Preprocess --> Linear
    FP8Utils --> Linear
    FP4Utils --> Linear
    Linear --> Execution
```

The linear module also defines `WeightMode` values for vanilla, fused QKV, and fused gate-up weights, and `TensorParallelMode` values for column and row layouts. These names provide useful entry points when tracing how layer weights are represented and sharded. [tensorrt_llm/_torch/modules/linear.py:56-117]()

Sources: [tensorrt_llm/_torch/modules/linear.py:21-37](), [tensorrt_llm/_torch/modules/linear.py:56-117]()

## Quantization Methods and Dispatch

Quantized execution is not confined to a single kernel implementation: the C++ Torch-operator build groups a range of quantization-related operations under `th_common_gemm_quant`. Its source list includes FP8 and FP4 operations, MXFP8 quantization and GEMM, weight-only quantization, and `tinygemm2`. [cpp/tensorrt_llm/thop/CMakeLists.txt:79-114]()

The Python custom-op modules provide another navigation point. `torch_custom_ops.py` imports FP4 utilities and conditionally imports CuTe DSL NVFP4 runners; `cute_dsl_custom_ops.py` contains CuTe DSL custom operations and tuning support. These references identify integration areas, without implying that a particular algorithm always dispatches to a particular backend. [tensorrt_llm/_torch/custom_ops/torch_custom_ops.py:28-44](), [tensorrt_llm/_torch/custom_ops/torch_custom_ops.py:61-68](), [tensorrt_llm/_torch/custom_ops/cute_dsl_custom_ops.py:19-36]()

**Diagram: Quantized method areas and implementation entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        FP8["FP8 quantization and GEMM"]
        FP4["FP4 quantization and GEMM"]
        WeightOnly["Weight-only quantization"]
        DSL["CuTe DSL integration"]
    end

    subgraph "Code Entity Space"
        FP8Ops["fp8Quantize.cpp"]
        FP8Gemm["fp8BlockScalingGemm.cpp"]
        FP4Ops["fp4Op.cpp"]
        FP4Gemm["fp4Gemm.cpp"]
        Tiny["tinygemm2.cpp"]
        WeightOps["weightOnlyQuantGemm.cpp"]
        TorchOps["torch_custom_ops.py"]
        CuteOps["cute_dsl_custom_ops.py"]
    end

    FP8 --> FP8Ops
    FP8 --> FP8Gemm
    FP4 --> FP4Ops
    FP4 --> FP4Gemm
    FP4 --> Tiny
    WeightOnly --> WeightOps
    DSL --> TorchOps
    DSL --> CuteOps
```

These entities are build-listed in the `th_common_gemm_quant` family or imported by the Python custom-op layer. The child page covers methods and backend integration in detail. [cpp/tensorrt_llm/thop/CMakeLists.txt:79-114](), [tensorrt_llm/_torch/custom_ops/torch_custom_ops.py:28-68]()

Sources: [cpp/tensorrt_llm/thop/CMakeLists.txt:79-114](), [tensorrt_llm/_torch/custom_ops/torch_custom_ops.py:28-68](), [tensorrt_llm/_torch/custom_ops/cute_dsl_custom_ops.py:19-36]()

## Weight Quantization and Scale Management

Weight preparation and scale handling connect quantization choices to the tensor layouts expected by execution code. The linear module imports `preprocess_weights_for_mixed_gemm`, FP8 scale and layout helpers, and FP4 utilities; it also defines weight modes and sharding metadata used to distinguish vanilla and fused weights. [tensorrt_llm/_torch/modules/linear.py:21-37](), [tensorrt_llm/_torch/modules/linear.py:56-96]()

FP4 quantized activations are represented in `_torch.utils` by `Fp4QuantizedTensor`, which holds an FP4 tensor and a scaling factor, with a flag for whether the scale factors are swizzled. For details on transformations, scale layouts, and quantization workflows, see [Weight Quantization and Scale Management](#12.3). [tensorrt_llm/_torch/utils.py:210-217]()

Sources: [tensorrt_llm/_torch/modules/linear.py:21-37](), [tensorrt_llm/_torch/modules/linear.py:56-96](), [tensorrt_llm/_torch/utils.py:210-217]()

## Child Pages

These child pages provide the detailed treatment of each part of the system:

- [Quantization Configuration](#12.1) — `QuantConfig`, `QuantAlgo`, quantization mode flags, and how settings flow through model configuration.
- [Linear Layer Quantization Methods](#12.2) — FP8, NVFP4, and INT4/8 linear-layer methods, block-scale GEMM, FP4 operators, and CUTLASS/CuTe DSL integration.
- [Weight Quantization and Scale Management](#12.3) — Weight transformations, scale handling, `fp8_utils`, `fp4_utils`, quantization workflows, and AWQ/SmoothQuant integration.

Sources: [tensorrt_llm/_torch/modules/linear.py:21-37](), [tensorrt_llm/_torch/modules/linear.py:56-96](), [tensorrt_llm/_torch/utils.py:210-217](), [cpp/tensorrt_llm/thop/CMakeLists.txt:79-114]()

---

