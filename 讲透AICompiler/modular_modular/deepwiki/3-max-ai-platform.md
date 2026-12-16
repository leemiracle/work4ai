<!-- source: DeepWiki mcp.deepwiki.com · repo modular/modular · page 3 MAX AI Platform · fetched 2026-11-17 -->

# MAX AI Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [max/python/docs/pipelines.lib.arch_lookup.rst](max/python/docs/pipelines.lib.arch_lookup.rst)
- [max/python/docs/pipelines.lib.generate.rst](max/python/docs/pipelines.lib.generate.rst)
- [max/python/docs/pipelines.lib.rst](max/python/docs/pipelines.lib.rst)
- [max/python/docs/pipelines.rst](max/python/docs/pipelines.rst)
- [max/python/max/pipelines/__init__.py](max/python/max/pipelines/__init__.py)
- [max/python/max/pipelines/architectures/dspark_draft/arch.py](max/python/max/pipelines/architectures/dspark_draft/arch.py)
- [max/python/max/pipelines/architectures/dspark_draft/model.py](max/python/max/pipelines/architectures/dspark_draft/model.py)
- [max/python/max/pipelines/architectures/gemma3/model_config.py](max/python/max/pipelines/architectures/gemma3/model_config.py)
- [max/python/max/pipelines/architectures/gemma3_modulev3/model_config.py](max/python/max/pipelines/architectures/gemma3_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/gemma3multimodal/model_config.py](max/python/max/pipelines/architectures/gemma3multimodal/model_config.py)
- [max/python/max/pipelines/architectures/gemma3multimodal_modulev3/model_config.py](max/python/max/pipelines/architectures/gemma3multimodal_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/gemma4/recipes/gemma4_12b_dspark.yaml](max/python/max/pipelines/architectures/gemma4/recipes/gemma4_12b_dspark.yaml)
- [max/python/max/pipelines/architectures/gemma4/recipes/gemma4_31b_dspark.yaml](max/python/max/pipelines/architectures/gemma4/recipes/gemma4_31b_dspark.yaml)
- [max/python/max/pipelines/architectures/gemma4/recipes/gemma4_31b_dspark_nvfp4.yaml](max/python/max/pipelines/architectures/gemma4/recipes/gemma4_31b_dspark_nvfp4.yaml)
- [max/python/max/pipelines/architectures/gpt_oss/model_config.py](max/python/max/pipelines/architectures/gpt_oss/model_config.py)
- [max/python/max/pipelines/architectures/gpt_oss_modulev3/model_config.py](max/python/max/pipelines/architectures/gpt_oss_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/idefics3_modulev3/model_config.py](max/python/max/pipelines/architectures/idefics3_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/llama3/model_config.py](max/python/max/pipelines/architectures/llama3/model_config.py)
- [max/python/max/pipelines/architectures/llama3_modulev3/model_config.py](max/python/max/pipelines/architectures/llama3_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/mistral/model_config.py](max/python/max/pipelines/architectures/mistral/model_config.py)
- [max/python/max/pipelines/architectures/olmo2/model_config.py](max/python/max/pipelines/architectures/olmo2/model_config.py)
- [max/python/max/pipelines/architectures/olmo2_modulev3/model_config.py](max/python/max/pipelines/architectures/olmo2_modulev3/model_config.py)
- [max/python/max/pipelines/architectures/olmo3/model_config.py](max/python/max/pipelines/architectures/olmo3/model_config.py)
- [max/python/max/pipelines/architectures/qwen3/model_config.py](max/python/max/pipelines/architectures/qwen3/model_config.py)
- [max/python/max/pipelines/architectures/speculators_common/__init__.py](max/python/max/pipelines/architectures/speculators_common/__init__.py)
- [max/python/max/pipelines/architectures/speculators_common/draft_config.py](max/python/max/pipelines/architectures/speculators_common/draft_config.py)
- [max/python/max/pipelines/architectures/speculators_common/weight_adapters.py](max/python/max/pipelines/architectures/speculators_common/weight_adapters.py)
- [max/python/max/pipelines/lib/__init__.py](max/python/max/pipelines/lib/__init__.py)
- [max/python/max/pipelines/lib/interfaces/__init__.py](max/python/max/pipelines/lib/interfaces/__init__.py)
- [max/python/max/pipelines/lib/interfaces/arch_config.py](max/python/max/pipelines/lib/interfaces/arch_config.py)
- [max/python/max/pipelines/lib/interfaces/pipeline_model.py](max/python/max/pipelines/lib/interfaces/pipeline_model.py)
- [max/tests/integration/architectures/dspark_draft/test_weight_audit.py](max/tests/integration/architectures/dspark_draft/test_weight_audit.py)

</details>



## Purpose and Scope

The MAX AI Platform is a high-performance AI inference framework designed to bridge the gap between model research and production deployment. It provides a unified stack encompassing GPU-accelerated kernels, sophisticated model execution pipelines, memory management, distributed communication, and a robust serving infrastructure. MAX is built on top of the Mojo programming language and C++ MLRT runtime, leveraging systems programming capabilities to achieve peak hardware utilization across diverse modalities, including text, image, audio, and video generation.

As a parent overview page, this document summarizes the major sub-systems of the MAX AI Platform. For deep technical details, refer to the child pages:
- Pipeline creation, manifests, and execution variants: see [Pipeline Framework and Orchestration](#3.1)
- Paged KV cache, block managers, and Jenga offload: see [KV Cache Management](#3.1.1)
- EAGLE/MTP draft models and sampling kernels: see [Speculative Decoding and Sampling](#3.1.2)
- Rust-based KV components and bindings: see [Rust KV Components (rust_kv)](#3.1.3)
- MOGG Kernel API, builtin registrations, and quantization strategies: see [GPU Kernel API and Quantization](#3.2)
- `LayoutTensor` and `TileTensor` memory abstractions: see [Tensor Layout System](#3.3)
- Flash Attention, MHA, and MLA implementations: see [Attention Kernels (MHA and MLA)](#3.4)
- OpenAI-compatible serving, schedulers, and metrics: see [Serving Infrastructure](#3.5)
- Accuracy verification and cross-framework comparison: see [Pipeline Testing and Verification](#3.6)
- Python-level graph construction and weight loading: see [MAX Graph API](#3.7)
- Model families, weight adapters, and configs: see [Model Architectures](#3.8)
- Llama3, DeepSeek, Qwen, and MoE layers: see [LLM and MoE Architectures](#3.8.1)
- Vision-language and diffusion models: see [Multimodal and Diffusion Architectures](#3.8.2)
- Multi-GPU communication, collectives, and EP over NVSHMEM: see [Distributed Computing and Communication](#3.9)
- High-performance matrix multiplication and linear algebra kernels: see [GEMM and Linear Algebra Kernels](#3.10)
- Normalization, softmax, RoPE, and non-attention operator kernels: see [Neural Network Operator Kernels](#3.11)
- C++ graph compiler, MLIR dialects, and lowering passes: see [Graph Compiler (MLIR Dialects and Lowering)](#3.12)
- MLRT runtime, `DeviceContext`, drivers, and HAL plugin ABI: see [MLRT Runtime and Device Driver Layer](#3.13)

Sources: [max/python/max/pipelines/lib/interfaces/pipeline_model.py:1-61](), [max/python/max/pipelines/lib/__init__.py:1-40]()

---

## Architecture Overview

The MAX AI Platform is structured into layers that transition from high-level model definitions to low-level hardware-specific execution. It utilizes graph-based representations executed via the optimized inference engine or a flexible interpreter for development and eager execution.

### Diagram: Pipeline to Graph Entity Mapping

This diagram bridges natural language concepts of pipeline orchestration to code entities defined in the repository (e.g., `TextGenerationPipeline`, `PIPELINE_REGISTRY`, `MAXModelConfig`, and `InferenceSession`).

```mermaid
graph TD
    subgraph "OrchestrationLayer [max/python/max/pipelines/lib/]"
        Pipeline["TextGenerationPipeline"]
        Registry["PIPELINE_REGISTRY"]
        ModelConfig["MAXModelConfig"]
        PipelineArgs["PipelineArgs"]
        ModelManifest["ModelManifest"]
    end
    
    subgraph "ModelDefinitionLayer [max/python/max/pipelines/]"
        PipelineModel["PipelineModel"]
        NNModule["Module"]
        WeightLoader["auto_cast_weights_from_env"]
    end
    
    subgraph "GraphExecutionLayer [max/python/max/engine/]"
        InferenceSession["InferenceSession"]
        CompiledCallable["CompiledCallable"]
        PipelineModelWithKVCache["PipelineModelWithKVCache"]
    end

    Registry -->|"retrieve"| Pipeline
    PipelineArgs -->|"configures"| ModelConfig
    Pipeline -->|"instantiates"| ModelConfig
    Pipeline -->|"builds"| PipelineModel
    PipelineModel -->|"inherits"| NNModule
    ModelManifest -->|"validates"| ModelConfig
    NNModule -->|"compiles"| InferenceSession
    InferenceSession -->|"produces"| CompiledCallable
    PipelineModelWithKVCache -->|"manages"| PipelineModel
```
Sources: [max/python/max/pipelines/lib/registry.py:27-149](), [max/python/max/pipelines/lib/__init__.py:14-90](), [max/python/max/pipelines/lib/interfaces/pipeline_model.py:33-80]()

### Core Subsystems

* **Pipeline System**: Orchestrates the full inference lifecycle, managing tokenization, KV cache layouts, and token sampling [max/python/max/pipelines/lib/__init__.py:14-23](). For details, see [Pipeline Framework and Orchestration](#3.1).
* **Neural Network Modules**: Provides reusable layers that construct MAX computation graphs, integrated with weight loading, casting (`_cast_to_parameter_dtypes`), and pipeline configuration bindings [max/python/max/pipelines/lib/interfaces/pipeline_model.py:93-134](). For details, see [Model Architectures](#3.8).
* **Graph Interpreter and Execution**: Executes MO operations using registered handlers backed by the underlying graph compiler and execution runtime. For details, see [Graph Compiler (MLIR Dialects and Lowering)](#3.12).
* **Inference Engine**: Manages compiled model lifecycles through `InferenceSession`, handling kernel dispatch and weight binding [max/python/max/pipelines/lib/interfaces/pipeline_model.py:33-35](). For details, see [MLRT Runtime and Device Driver Layer](#3.13).

Sources: [max/python/max/pipelines/lib/interfaces/pipeline_model.py:1-134](), [max/python/max/pipelines/lib/__init__.py:14-110]()

---

## Pipeline and Model Lifecycle

MAX uses a registry-based architecture (`PIPELINE_REGISTRY`) to map model architectures to optimized implementations supporting text, multimodal, audio, and diffusion workflows.

### Diagram: Engine Execution and Speculative Decoding Flow

This diagram maps model execution pipelines, speculator configurations, and draft checking routines to specific code files and classes.

```mermaid
graph LR
    subgraph "PipelineOrchestration [max/python/max/pipelines/lib/]"
        TextGenPipeline["TextGenerationPipeline"]
        MemoryEst["MemoryEstimator"]
        PipelineConfig["PipelineConfig"]
    end
    
    subgraph "SpeculativeDecoding [max/python/max/pipelines/architectures/speculators_common/]"
        DraftConfig["DSparkSpeculatorsDraftConfig"]
        WeightAdapter["validate_draft_checkpoint_weights"]
        KVParams["construct_draft_kv_params"]
    end
    
    subgraph "ModelExecution [max/python/max/pipelines/lib/interfaces/]"
        ModelWithCache["PipelineModelWithKVCache"]
        AlwaysSignal["AlwaysSignalBuffersMixin"]
        BatchProc["BatchProcessor"]
    end

    TextGenPipeline -->|"uses"| PipelineConfig
    PipelineConfig -->|"estimates"| MemoryEst
    PipelineConfig -->|"configures"| DraftConfig
    DraftConfig -->|"validates"| WeightAdapter
    DraftConfig -->|"constructs"| KVParams
    TextGenPipeline -->|"instantiates"| ModelWithCache
    ModelWithCache -->|"mixes in"| AlwaysSignal
    ModelWithCache -->|"processes"| BatchProc
```
Sources: [max/python/max/pipelines/lib/interfaces/pipeline_model.py:38-44](), [max/python/max/pipelines/architectures/speculators_common/draft_config.py:56-90](), [max/python/max/pipelines/architectures/speculators_common/weight_adapters.py:30-46]()

* **Eager Execution and Precompilation**: Supports structured execution with memory planning via `MemoryEstimator` and graph capture switches. For details, see [Pipeline Framework and Orchestration](#3.1).
* **Speculative Decoding**: Implements unified draft models (such as DSpark/EAGLE), validation of checkpoint weights (`validate_draft_checkpoint_weights`), and specialized KV parameter construction (`construct_draft_kv_params`) [max/python/max/pipelines/architectures/speculators_common/draft_config.py:56-86](), [max/python/max/pipelines/architectures/speculators_common/weight_adapters.py:30-47](). For details, see [Speculative Decoding and Sampling](#3.1.2).
* **Configuration & Weight Loading**: Utilizes Pydantic-based configuration (`PipelineConfig`, `MAXModelConfig`) and automated weight adapters with automatic type casting (`_cast_to_parameter_dtypes`) [max/python/max/pipelines/lib/interfaces/pipeline_model.py:93-134](). For details, see [Model Architectures](#3.8).

Sources: [max/python/max/pipelines/architectures/speculators_common/draft_config.py:1-86](), [max/python/max/pipelines/architectures/speculators_common/weight_adapters.py:1-47]()

---

## Serving, Modality, and Hardware Acceleration

* **Serving Infrastructure**: Delivers OpenAI-compatible REST APIs, supporting structured outputs, tool-calling, and reasoning parsers [max/python/max/pipelines/lib/__init__.py:202-204](). For details, see [Serving Infrastructure](#3.5).
* **Multimodal and Audio Support**: Supports vision-language models, image generation, video sampling, and audio generation pipelines using tokenizers such as `AudioGenerationTokenizer` and `PixelGenerationTokenizer` [max/python/max/pipelines/lib/__init__.py:43-95](). For details, see [Multimodal and Diffusion Architectures](#3.8.2).
* **Hardware Acceleration and Distributed Execution**: Optimized for NVIDIA Hopper (SM90) and Blackwell (SM100) GPUs, AMD CDNA4, and Apple Silicon, with distributed AllReduce, AllGather, and Expert Parallelism over NVSHMEM. For details, see [Distributed Computing and Communication](#3.9).

Sources: [max/python/max/pipelines/lib/__init__.py:43-95](), [max/python/max/pipelines/lib/interfaces/pipeline_model.py:161-179]()

---

