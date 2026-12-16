<!-- source: DeepWiki mcp.deepwiki.com · repo sgl-project/sglang · page 9 Quantization System · fetched 2026-11-19 -->

# Quantization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/sglang/kernels/aot/csrc/cpu/fp8_quant.cpp](python/sglang/kernels/aot/csrc/cpu/fp8_quant.cpp)
- [python/sglang/kernels/aot/csrc/cpu/torch_extension_cpu.cpp](python/sglang/kernels/aot/csrc/cpu/torch_extension_cpu.cpp)
- [python/sglang/kernels/ops/quantization/fp8_kernel.py](python/sglang/kernels/ops/quantization/fp8_kernel.py)
- [python/sglang/kernels/ops/quantization/int8_kernel.py](python/sglang/kernels/ops/quantization/int8_kernel.py)
- [python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py](python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py)
- [python/sglang/srt/layers/quantization/compressed_tensors/schemes/__init__.py](python/sglang/srt/layers/quantization/compressed_tensors/schemes/__init__.py)
- [python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w4a4_nvfp4.py](python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w4a4_nvfp4.py)
- [python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w8a16_fp8.py](python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w8a16_fp8.py)
- [python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w8a8_fp8.py](python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w8a8_fp8.py)
- [python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w8a8_int8.py](python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w8a8_int8.py)
- [python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w8a8_mxfp8.py](python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w8a8_mxfp8.py)
- [python/sglang/srt/layers/quantization/compressed_tensors/utils.py](python/sglang/srt/layers/quantization/compressed_tensors/utils.py)
- [python/sglang/srt/layers/quantization/fp8.py](python/sglang/srt/layers/quantization/fp8.py)
- [python/sglang/srt/layers/quantization/fp8_utils.py](python/sglang/srt/layers/quantization/fp8_utils.py)
- [python/sglang/srt/layers/quantization/marlin_utils_fp4.py](python/sglang/srt/layers/quantization/marlin_utils_fp4.py)
- [python/sglang/srt/model_executor/cpu_graph_runner.py](python/sglang/srt/model_executor/cpu_graph_runner.py)
- [python/sglang/srt/model_loader/utils.py](python/sglang/srt/model_loader/utils.py)
- [python/sglang/test/test_marlin_utils.py](python/sglang/test/test_marlin_utils.py)
- [test/registered/cpu/test_quant_ops.py](test/registered/cpu/test_quant_ops.py)
- [test/registered/e2e/xpu/test_xpu_fp8_linear.py](test/registered/e2e/xpu/test_xpu_fp8_linear.py)
- [test/registered/kernels/ops/quantization/test_compressed_tensors_fp4_numeric.py](test/registered/kernels/ops/quantization/test_compressed_tensors_fp4_numeric.py)
- [test/registered/unit/layers/quantization/test_compressed_tensors_fp4_schemes.py](test/registered/unit/layers/quantization/test_compressed_tensors_fp4_schemes.py)
- [test/registered/unit/layers/quantization/test_compressed_tensors_mixed_precision.py](test/registered/unit/layers/quantization/test_compressed_tensors_mixed_precision.py)
- [test/registered/unit/models/test_qwen3_5_modelopt_fp4.py](test/registered/unit/models/test_qwen3_5_modelopt_fp4.py)

</details>



## Purpose and Scope

SGLang’s quantization system connects model quantization formats to layer-specific execution methods and hardware-optimized kernels. This parent page provides a high-level overview of how quantization configurations are resolved and dispatched across linear and MoE layers. Detailed configurations, scheme registries, and individual method implementations are covered in the designated child pages.

Sources: [python/sglang/srt/layers/quantization/fp8.py:51-56]() [python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py:135-182]()

---

## Quantization Configuration and Registry

Quantization methods implement common base classes such as `QuantizationConfig`, `LinearMethodBase`, and `FusedMoEMethodBase` [python/sglang/srt/layers/quantization/fp8.py:51-56](). The configuration parser inspects model metadata (e.g., HuggingFace config or compressed-tensors dicts) to instantiate the correct scheme handler via factory methods like `get_quantization_config` [python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py:135-182]().

**Natural-language quantization choices to code entities**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Choice["Compressed Tensors or Model Config"]
        LayerType["Linear or FusedMoE Layer"]
    end
    subgraph "CodeEntitySpace"
        ConfigClass["CompressedTensorsConfig"]
        LinearMethod["CompressedTensorsLinearMethod"]
        BaseConfig["QuantizationConfig"]
    end
    Choice --> BaseConfig
    BaseConfig --> ConfigClass
    ConfigClass --> LinearMethod
    LayerType --> LinearMethod
```

Sources: [python/sglang/srt/layers/quantization/fp8.py:51-56]() [python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py:135-182]()

For details, see [Quantization Configuration and Registry](#9.1).

---

## FP8 and ModelOpt Quantization

FP8 quantization relies on 8-bit floating-point types (`float8_e4m3fn` or `float8_e4m3fnuz`) defined in quantization kernel utilities [python/sglang/kernels/ops/quantization/fp8_kernel.py:97-112](). Execution paths leverage Triton scaled matrix multiplication, block-wise quantization scales, and DeepGEMM or AITER backend wrappers depending on the hardware architecture (e.g., Hopper or AMD MI300/MI350 series) [python/sglang/srt/layers/quantization/fp8_utils.py:10-33]().

**FP8 and ModelOpt method flow**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FP8Choice["FP8 E4M3 Quantization"]
        KernelExec["Block-wise GEMM Dispatch"]
    end
    subgraph "CodeEntitySpace"
        Fp8Scheme["CompressedTensorsW8A8Fp8"]
        KernelOps["scaled_fp8_quant"]
        DeepGemmWrapper["deepgemm_w8a8_block_fp8_linear_with_fallback"]
    end
    FP8Choice --> Fp8Scheme
    Fp8Scheme --> KernelOps
    KernelExec --> DeepGemmWrapper
```

Sources: [python/sglang/kernels/ops/quantization/fp8_kernel.py:97-112]() [python/sglang/srt/layers/quantization/fp8_utils.py:10-33]() [python/sglang/srt/layers/quantization/compressed_tensors/schemes/compressed_tensors_w8a8_fp8.py:51-59]()

For details, see [FP8 and ModelOpt Quantization](#9.2).

---

## FP4 and MXFP4 Quantization

For modern hardware architectures supporting sub-byte or 4-bit micro-scaling formats (such as Blackwell GPUs or specialized MoE layers), SGLang provides MXFP4, NVFP4, and FP4 quantization support [python/sglang/srt/layers/quantization/marlin_utils_fp4.py:79-89](). These schemes handle micro-scaling factors, weight repacking, and custom Marlin kernel invocations (`apply_fp4_marlin_linear`) to maximize throughput [python/sglang/srt/layers/quantization/marlin_utils_fp4.py:79-89]().

Sources: [python/sglang/srt/layers/quantization/marlin_utils_fp4.py:79-89]() [python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py:48-51]()

For details, see [FP4 and MXFP4 Quantization](#9.3).

---

## INT8 and Other Quantization Methods

In addition to FP8 and FP4, SGLang supports a wide variety of quantization formats including INT8, AWQ, GPTQ, GGUF, AutoRound, BitsAndBytes, and model-specific compression methods [python/sglang/srt/layers/quantization/compressed_tensors/schemes/__init__.py:19-23](). Quantized KV cache options (such as FP8/FP4 KV cache scaling) are also integrated through these modules.

Sources: [python/sglang/srt/layers/quantization/compressed_tensors/schemes/__init__.py:19-23]()

For details, see [INT8 and Other Quantization Methods](#9.4).

---

## Child Pages for Details

- [Quantization Configuration and Registry](#9.1) — Document QuantizationConfig classes, get_quantization_config factory, compressed-tensors schemes, and method registration.
- [FP8 and ModelOpt Quantization](#9.2) — Explain FP8 quantization (E4M3), ModelOpt integration, block-wise quantization, and DeepGEMM wrapper.
- [FP4 and MXFP4 Quantization](#9.3) — Document FP4/MXFP4/NVFP4 quantization for Blackwell GPUs, microscaling, SM100 support, Marlin utils, and Quark schemes.
- [INT8 and Other Quantization Methods](#9.4) — Cover INT8, AWQ, GPTQ, QServe, GGUF, AutoRound, Petit, ModelSlim, BitsAndBytes, and quantized KV cache (FP8/FP4 KV).

Sources: [python/sglang/srt/layers/quantization/compressed_tensors/compressed_tensors.py:135-182]() [python/sglang/srt/layers/quantization/compressed_tensors/schemes/__init__.py:19-23]()

---

