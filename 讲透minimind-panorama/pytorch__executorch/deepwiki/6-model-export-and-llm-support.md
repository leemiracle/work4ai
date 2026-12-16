<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/executorch · page 6 Model Export and LLM Support · fetched 2026-11-26 -->

# Model Export and LLM Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/scripts/test_llama_torchao_lowbit.sh](.ci/scripts/test_llama_torchao_lowbit.sh)
- [.ci/scripts/test_llava.sh](.ci/scripts/test_llava.sh)
- [backends/example/example_backend_delegate_passes/merge_to_dim_pass.py](backends/example/example_backend_delegate_passes/merge_to_dim_pass.py)
- [backends/xnnpack/partition/xnnpack_partitioner.py](backends/xnnpack/partition/xnnpack_partitioner.py)
- [examples/models/llama/CMakeLists.txt](examples/models/llama/CMakeLists.txt)
- [examples/models/llama/README.md](examples/models/llama/README.md)
- [examples/models/llama/export_llama_lib.py](examples/models/llama/export_llama_lib.py)
- [examples/models/llama/model.py](examples/models/llama/model.py)
- [examples/models/llama/source_transformation/apply_spin_quant_r1_r2.py](examples/models/llama/source_transformation/apply_spin_quant_r1_r2.py)
- [examples/models/llama/source_transformation/lora.py](examples/models/llama/source_transformation/lora.py)
- [examples/models/llama/source_transformation/pre_quantization.py](examples/models/llama/source_transformation/pre_quantization.py)
- [examples/models/llama/source_transformation/quantize.py](examples/models/llama/source_transformation/quantize.py)
- [examples/models/llama/tests/test_export_llama_lib.py](examples/models/llama/tests/test_export_llama_lib.py)
- [examples/models/llava/CMakeLists.txt](examples/models/llava/CMakeLists.txt)
- [examples/models/llava/README.md](examples/models/llava/README.md)
- [examples/models/llava/export_llava.py](examples/models/llava/export_llava.py)
- [examples/models/llava/main.cpp](examples/models/llava/main.cpp)
- [examples/models/llava/model.py](examples/models/llava/model.py)
- [examples/models/llava/targets.bzl](examples/models/llava/targets.bzl)
- [examples/models/qwen3/config/qwen3_multimethod.yaml](examples/models/qwen3/config/qwen3_multimethod.yaml)
- [examples/models/spark_x2_5/README.md](examples/models/spark_x2_5/README.md)
- [examples/models/spark_x2_5/config/spark_x2_6_1_7b_config.json](examples/models/spark_x2_5/config/spark_x2_6_1_7b_config.json)
- [examples/models/spark_x2_5/config/spark_x2_6_4b_config.json](examples/models/spark_x2_5/config/spark_x2_6_4b_config.json)
- [examples/models/spark_x2_5/test_spark_x2_5.py](examples/models/spark_x2_5/test_spark_x2_5.py)
- [exir/control_flow.py](exir/control_flow.py)
- [extension/export_util/utils.py](extension/export_util/utils.py)
- [extension/llm/export/builder.py](extension/llm/export/builder.py)
- [extension/llm/export/config/llm_config.py](extension/llm/export/config/llm_config.py)
- [extension/llm/export/partitioner_lib.py](extension/llm/export/partitioner_lib.py)
- [extension/llm/export/quantizer_lib.py](extension/llm/export/quantizer_lib.py)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



This page provides a high-level overview of model-specific export utilities in ExecuTorch, with a primary focus on Large Language Models (LLMs) such as LLaMA, Phi-4, Qwen, and Gemma, as well as multimodal and audio/speech models. It covers the configuration management, quantization integration, source transformations, and backend delegation flows used to prepare models for on-device execution.

For detailed technical deep-dives, see the following child pages:
- [LLaMA Model Export](#6.1) — Detailed architecture of `llama_transformer.py`, GGUF conversion, and optimization techniques like SpinQuant and LoRA.
- [LLM Runner Framework](#6.2) — The C++ runtime framework for text and multimodal LLM inference (`TextLLMRunner`, `MultimodalRunner`, etc.).
- [Custom Operators and Extensions](#6.3) — Implementation of LLM-specific custom ops like SDPA with KV cache and quantized MoE ops.
- [Multimodal and Audio Models](#6.4) — Exporting LLaVA, SmolVLM, Parakeet, and Whisper models.

## Overview of LLM Export Architecture

The LLM export process transforms standard PyTorch models (from `torch.nn.Module` or Hugging Face checkpoints) into optimized `.pte` files. This involves source transformations, quantization, and backend-specific partitioning managed centrally via the `LLMEdgeManager` class [extension/llm/export/builder.py:74-137]().

### Model to Code Mapping
The following diagram bridges natural language concepts of model components to their concrete code entities in the repository.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ModelArch["TransformerArchitecture"]
        ExportConfig["ModelConfiguration"]
        QuantMethod["QuantizationAndSpinQuant"]
    end

    subgraph "CodeEntitySpace"
        Transformer["llama_transformer.py"]
        Args["model_args.py"]
        LlmConfig["LlmConfig (llm_config.py)"]
        EdgeManager["LLMEdgeManager (builder.py)"]
        QuantTrans["get_quant_weight_transform (quantize.py)"]
    end

    ModelArch --> Transformer
    ModelArch --> Args
    ExportConfig --> LlmConfig
    LlmConfig --> EdgeManager
    QuantMethod --> QuantTrans
    QuantTrans --> EdgeManager
```
Sources: [extension/llm/export/builder.py:74-137](), [examples/models/llama/export_llama_lib.py:62-86](), [examples/models/llama/model.py:114-128]()

## LLM Configuration and Management

ExecuTorch uses a structured configuration system to manage the complexity of LLM exports.

### LlmConfig System
The `LlmConfig` class in `extension/llm/export/config/llm_config.py` centralizes all parameters needed for export, including:
- **BaseConfig**: Model class (e.g., `llama3`, `phi_4_mini`, `qwen2_5`), checkpoint paths, and tokenizer metadata [extension/llm/export/config/llm_config.py:101-139]().
- **ModelConfig**: Runtime optimizations like `use_kv_cache`, `enable_dynamic_shape`, and `use_sdpa_with_kv_cache` [extension/llm/export/config/llm_config.py:159-188]().
- **QuantizationConfig**: Modes such as `8da4w` (8-bit dynamic activation, 4-bit weight) or `xnnpack_dynamic` [extension/llm/export/config/llm_config.py:228-255]().

### LLMEdgeManager
The `LLMEdgeManager` class acts as the primary orchestrator for the export pipeline. It facilitates:
- **DType Conversion**: Casting models to `fp32`, `fp16`, or `bf16` [extension/llm/export/builder.py:163-181]().
- **Source Transformations**: Applying architectural changes like replacing standard attention with custom SDPA ops [extension/llm/export/builder.py:183-195]().
- **PT2E Quantization**: Applying `torchao`-based quantization passes via `pt2e_quantize()` [extension/llm/export/builder.py:222-234]().

Sources: [extension/llm/export/config/llm_config.py:1-255](), [extension/llm/export/builder.py:74-250]()

## Supported Model Architectures and Modalities

The framework supports a wide range of transformer-based models and non-text modalities through unified factory methods and specialized builders. For details on specific model implementations, refer to the child pages:
- **LLaMA & Variants**: Covered in detail in [LLaMA Model Export](#6.1), including `llama_transformer.py`, static attention for CoreML, and KV cache variants.
- **Multimodal Models**: Exporting models like LLaVA, SmolVLM, and Gemma via multi-component managers (image encoder + text decoder). See [Multimodal and Audio Models](#6.4).
- **Audio and Speech Models**: Real-time ASR and speech processing (Whisper, Parakeet TDT, Sortformer). See [Multimodal and Audio Models](#6.4).

The `EXECUTORCH_DEFINED_MODELS` list identifies models leveraging the core transformer architecture, including various Qwen, Phi, SmolLM, and LiquidAI (LFM) variants [examples/models/llama/export_llama_lib.py:101-129]().

Sources: [examples/models/llama/export_llama_lib.py:101-137](), [examples/models/llava/export_llava.py:72-177]()

## Backend Delegation and Partitioning

To achieve high performance on mobile and edge devices, LLM graphs are partitioned into backend-specific subgraphs using specialized partitioners.

```mermaid
graph LR
    subgraph "GraphDialects"
        Edge["EdgeDialect"]
    end

    subgraph "Partitioners (partitioner_lib.py)"
        XNN["XnnpackDynamicallyQuantizedPartitioner"]
        QNN["get_qnn_partitioner"]
        CoreML["get_coreml_partitioner"]
        Vulkan["get_vulkan_partitioner"]
    end

    subgraph "RuntimeLibraries"
        XNN_Lib["xnnpack_backend"]
        QNN_Lib["qnn_executorch_backend"]
        CoreML_Lib["coremldelegate"]
        Vulkan_Lib["vulkan_backend"]
    end

    Edge --> XNN
    Edge --> QNN
    Edge --> CoreML
    Edge --> Vulkan

    XNN --> XNN_Lib
    QNN --> QNN_Lib
    CoreML --> CoreML_Lib
    Vulkan --> Vulkan_Lib
```
Sources: [extension/llm/export/partitioner_lib.py:11-105](), [examples/models/llama/CMakeLists.txt:162-211]()

ExecuTorch provides a library of partitioners tailored for LLM workloads:
- **XNNPACK**: Supports dynamic quantization for linear layers and KleidiAI acceleration [extension/llm/export/partitioner_lib.py:11-32]().
- **Apple CoreML / MPS**: Optimizes for iOS Neural Engine and GPU targets [extension/llm/export/partitioner_lib.py:52-69](), [extension/llm/export/partitioner_lib.py:85-105]().
- **Qualcomm QNN**: Targets Snapdragon HTP/DSP execution [extension/llm/export/partitioner_lib.py:178-185]().
- **Vulkan**: Provides cross-platform GPU acceleration [extension/llm/export/partitioner_lib.py:35-49]().

Sources: [extension/llm/export/partitioner_lib.py:11-185](), [examples/models/llama/CMakeLists.txt:147-205]()

## Quantization and Custom Operators

LLMs require specialized quantization and operator fusion to fit within memory constraints and maximize throughput.

### Specialized Quantization
ExecuTorch integrates closely with `torchao` to support advanced quantization modes:
- **8da4w**: 8-bit dynamic activation and 4-bit groupwise weight quantization, commonly paired with XNNPACK [examples/models/llama/README.md:46-47]().
- **SpinQuant**: Optimizes weights to reduce outlier saliency, improving accuracy under 4-bit quantization without retraining [examples/models/llama/README.md:52-58]().
- **Quantization Handlers**: Implemented in `examples/models/llama/source_transformation/quantize.py` to manage `int8`, `torchao:8da`, and 4-bit weight-only schemes [examples/models/llama/source_transformation/quantize.py:20-177]().

### Custom Operators
- **SDPA with KV Cache**: Combines Scaled Dot Product Attention with in-place KV cache updates into a unified custom op [examples/models/llava/export_llava.py:116-119]().
- **KV Cache Variants**: Supports standard, static, quantized, and ring KV cache source transformations [examples/models/llama/export_llama_lib.py:67-74]().

For deeper information on operator registration and custom kernel integration, see [Custom Operators and Extensions](#6.3).

Sources: [examples/models/llama/source_transformation/quantize.py:20-177](), [examples/models/llama/README.md:42-58](), [examples/models/llama/export_llama_lib.py:67-86]()

---

## Child Pages
- [LLaMA Model Export](#6.1)
- [LLM Runner Framework](#6.2)
- [Custom Operators and Extensions](#6.3)
- [Multimodal and Audio Models](#6.4)

---

