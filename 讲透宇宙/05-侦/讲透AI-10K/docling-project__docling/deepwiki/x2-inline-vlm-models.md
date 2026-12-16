<!-- source: DeepWiki mcp.deepwiki.com · repo docling-project/docling · extra page Inline VLM Models · fetched 2026-11-19 -->

# Inline Vlem Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/pipeline_options.py](docling/datamodel/pipeline_options.py)
- [docling/datamodel/pipeline_options_vlm_model.py](docling/datamodel/pipeline_options_vlm_model.py)
- [docling/datamodel/stage_model_specs.py](docling/datamodel/stage_model_specs.py)
- [docling/datamodel/vlm_engine_options.py](docling/datamodel/vlm_engine_options.py)
- [docling/datamodel/vlm_model_specs.py](docling/datamodel/vlm_model_specs.py)
- [docling/models/extraction/nuextract_transformers_model.py](docling/models/extraction/nuextract_transformers_model.py)
- [docling/models/extraction/transformers_extraction_model.py](docling/models/extraction/transformers_extraction_model.py)
- [docling/models/inference_engines/vlm/auto_inline_engine.py](docling/models/inference_engines/vlm/auto_inline_engine.py)
- [docling/models/inference_engines/vlm/mlx_engine.py](docling/models/inference_engines/vlm/mlx_engine.py)
- [docling/models/inference_engines/vlm/transformers_engine.py](docling/models/inference_engines/vlm/transformers_engine.py)
- [docling/models/inference_engines/vlm/vllm_engine.py](docling/models/inference_engines/vlm/vllm_engine.py)
- [docling/models/utils/hf_model_download.py](docling/models/utils/hf_model_download.py)
- [docling/models/vlm_pipeline_models/hf_transformers_model.py](docling/models/vlm_pipeline_models/hf_transformers_model.py)
- [docling/models/vlm_pipeline_models/mlx_model.py](docling/models/vlm_pipeline_models/mlx_model.py)
- [docling/models/vlm_pipeline_models/vllm_model.py](docling/models/vlm_pipeline_models/vllm_model.py)
- [docling/pipeline/vlm_pipeline.py](docling/pipeline/vlm_pipeline.py)
- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/usage/model_catalog.md](docs/usage/model_catalog.md)
- [tests/test_falcon_ocr_vlm.py](tests/test_falcon_ocr_vlm.py)
- [tests/test_glmocr_vlm.py](tests/test_glmocr_vlm.py)
- [tests/test_hf_model_download_security.py](tests/test_hf_model_download_security.py)
- [tests/test_lightonocr_vlm.py](tests/test_lightonocr_vlm.py)
- [tests/test_mlx_vlm_engine.py](tests/test_mlx_vlm_engine.py)
- [tests/test_vlm_presets_and_runtime_options.py](tests/test_vlm_presets_and_runtime_options.py)

</details>



## Purpose and Scope

This page details the implementation and configuration of **inline** Vision-Language Models (VLMs) in Docling. Inline VLM models execute locally within the same process utilizing various inference frameworks, notably HuggingFace Transformers, MLX, and vLLM. These engines enable direct local inference on document page images for tasks such as text extraction, layout understanding, and structured conversion without relying on external API services.

We cover the architecture, data flow, core classes, and per-engine details for popular models such as Granite Docling and SmolDocling, alongside their specialized configurations and runtime engine selection logic.

---

## Configuration Overview

Inline VLM models are configured primarily using `InlineVlmOptions`, which extends `BaseVlmOptions` and specifies parameters related to the inference framework, model repository ID, quantization, generation limits, and advanced runtime options [docling/datamodel/pipeline_options_vlm_model.py:30-142]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserConfig["User VLM Settings"]
    end
    subgraph "CodeEntitySpace"
        BaseVlmOptions["BaseVlmOptions\ndocling/datamodel/pipeline_options_vlm_model.py"]
        InlineVlmOptions["InlineVlmOptions\ndocling/datamodel/pipeline_options_vlm_model.py"]
        RepoId["repo_id: str"]
        Framework["inference_framework: InferenceFramework"]
        ResponseFmt["response_format: ResponseFormat"]
        Quantize["load_in_8bit: bool"]
    end

    UserConfig --> InlineVlmOptions
    BaseVlmOptions --> InlineVlmOptions
    InlineVlmOptions --> RepoId
    InlineVlmOptions --> Framework
    InlineVlmOptions --> ResponseFmt
    InlineVlmOptions --> Quantize
```

**Diagram: InlineVlmOptions Configuration Hierarchy bridging User Settings to Code Entities**

**Sources:** [docling/datamodel/pipeline_options_vlm_model.py:30-142]()

---

## Supported Inference Frameworks for Inline VLMs

Docling supports three local inference frameworks tailored for distinct hardware architectures and performance profiles [docling/datamodel/pipeline_options_vlm_model.py:120-124]():

| Framework                     | Enum Value                       | Hardware Support      | Remarks                                      |
|-------------------------------|--------------------------------|----------------------|----------------------------------------------|
| HuggingFace Transformers       | `InferenceFramework.TRANSFORMERS` | CPU, CUDA, XPU       | General-purpose, broad model compatibility [docling/models/inference_engines/vlm/transformers_engine.py:87-92]() |
| MLX                           | `InferenceFramework.MLX`        | Apple Silicon (MPS)   | Optimized for Apple M1/M2/M3 devices [docling/models/inference_engines/vlm/mlx_engine.py:68-75]() |
| vLLM                          | `InferenceFramework.VLLM`       | CUDA, XPU            | High-throughput batched inference [docling/models/inference_engines/vlm/vllm_engine.py:35-45]() |

**Sources:** [docling/datamodel/pipeline_options_vlm_model.py:120-124](), [docling/models/inference_engines/vlm/transformers_engine.py:87-92](), [docling/models/inference_engines/vlm/mlx_engine.py:68-75]()

---

### Automatic Engine Selection

The `AutoInlineVlmEngine` provides platform-aware automatic selection of the best available inline VLM engine based on hardware capabilities and model support [docling/models/inference_engines/vlm/auto_inline_engine.py:35-180]().

Selection logic:
1. On **macOS with Apple Silicon** (Metal Performance Shaders available), selects the **MLX** engine if the model supports MLX.
2. On **CUDA devices** with `prefer_vllm=True`, selects the **vLLM** engine [docling/datamodel/vlm_engine_options.py:31-55]().
3. Defaults to the **Transformers** engine otherwise.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AutoSelection["Auto-Select Local Engine"]
    end
    subgraph "CodeEntitySpace"
        AutoEngine["AutoInlineVlmEngine\ndocling/models/inference_engines/vlm/auto_inline_engine.py"]
        MlxEngine["MlxVlmEngine\ndocling/models/inference_engines/vlm/mlx_engine.py"]
        VllmEngine["VllmVlmEngine\ndocling/models/inference_engines/vlm/vllm_engine.py"]
        TfEngine["TransformersVlmEngine\ndocling/models/inference_engines/vlm/transformers_engine.py"]
    end

    AutoSelection --> AutoEngine
    AutoEngine -->|macOS && MPS| MlxEngine
    AutoEngine -->|CUDA && prefer_vllm| VllmEngine
    AutoEngine -->|Fallback/Default| TfEngine
```

**Diagram: Automatic Engine Routing bridging Selection Intent to Engine Classes**

**Sources:** [docling/models/inference_engines/vlm/auto_inline_engine.py:35-180](), [docling/datamodel/vlm_engine_options.py:31-55]()

---

## Pre-Configured Model Specifications

Docling includes ready-to-use model configuration presets that define repository IDs, framework selections, generation parameters, and response formats specialized for document understanding tasks [docling/datamodel/vlm_model_specs.py:25-143]().

### Granite Docling Models
Optimized for structured document understanding producing `DocTags` output [docling/datamodel/vlm_model_specs.py:25-79]().
- `GRANITEDOCLING_TRANSFORMERS`: Transformers-based configuration for CPU/CUDA/XPU [docling/datamodel/vlm_model_specs.py:26-42]()
- `GRANITEDOCLING_VLLM`: vLLM-based high-throughput configuration [docling/datamodel/vlm_model_specs.py:45-46]()
- `GRANITEDOCLING_MLX`: Apple Silicon optimized configuration using `ibm-granite/granite-docling-258M-mlx` [docling/datamodel/vlm_model_specs.py:48-58]()

### SmolDocling Models
Lightweight DocTags-producing models with MLX, Transformers, and vLLM variants [docling/datamodel/vlm_model_specs.py:101-143]().
- `SMOLDOCLING_MLX`: Apple Silicon MPS target [docling/datamodel/vlm_model_specs.py:102-111]()
- `SMOLDOCLING_TRANSFORMERS`: General-purpose transformers configuration [docling/datamodel/vlm_model_specs.py:113-128]()
- `SMOLDOCLING_VLLM`: CUDA-accelerated high-throughput variant [docling/datamodel/vlm_model_specs.py:130-142]()

**Sources:** [docling/datamodel/vlm_model_specs.py:25-143]()

---

## Runtime Engine Architecture and Data Flow

Docling encapsulates VLM engine behavior behind the abstract interface `BaseVlmEngine`. The `VlmConvertModel` stage orchestrates page processing by invoking the configured engine [docling/models/stages/vlm_convert/vlm_convert_model.py:69-180]().

```mermaid
graph TD
    Pipeline["VlmPipeline\ndocling/pipeline/vlm_pipeline.py"] --> Stage["VlmConvertModel\ndocling/models/stages/vlm_convert/vlm_convert_model.py"]
    Stage --> Engine["BaseVlmEngine\ndocling/models/inference_engines/vlm/base.py"]
    Engine --> Tf["TransformersVlmEngine\ndocling/models/inference_engines/vlm/transformers_engine.py"]
    Engine --> Mlx["MlxVlmEngine\ndocling/models/inference_engines/vlm/mlx_engine.py"]
    Engine --> Vllm["VllmVlmEngine\ndocling/models/inference_engines/vlm/vllm_engine.py"]
```

**Diagram: VlmConvertModel to Engine Execution Mapping**

### Execution Flow
1. `VlmPipeline` feeds batches of `Page` objects to `VlmConvertModel` [docling/models/stages/vlm_convert/vlm_convert_model.py:100-150]().
2. High-resolution images and prompts are generated per page.
3. The selected engine processes the batch via `process_images()` or equivalent framework bindings, returning `VlmEngineOutput` [docling/models/inference_engines/vlm/base.py:50-90]().
4. Predictions are mapped into `VlmPrediction` objects and stored in `page.predictions.vlm_response` [docling/models/vlm_pipeline_models/mlx_model.py:165-167]().

**Sources:** [docling/pipeline/vlm_pipeline.py:89-168](), [docling/models/stages/vlm_convert/vlm_convert_model.py:69-180](), [docling/models/inference_engines/vlm/base.py:50-90]()

---

## Engine Implementations

### 1. Transformers VLM Engine
Implemented via `TransformersVlmEngine`, this backend uses HuggingFace `transformers` for flexible execution across CPU, CUDA, and XPU [docling/models/inference_engines/vlm/transformers_engine.py:87-185]().
- Supports `AutoModel`, `AutoModelForCausalLM`, and `AutoModelForImageTextToText` via `transformers_model_type` [docling/models/inference_engines/vlm/transformers_engine.py:160-165]().
- Handles 8-bit quantization using `BitsAndBytesConfig` [docling/models/inference_engines/vlm/transformers_engine.py:200-240]().
- Supports model compilation (`torch.compile`) when configured in `TransformersVlmEngineOptions` [docling/datamodel/vlm_engine_options.py:94-97]().

**Sources:** [docling/datamodel/vlm_engine_options.py:61-98](), [docling/models/inference_engines/vlm/transformers_engine.py:87-185]()

### 2. MLX VLM Engine
`MlxVlmEngine` provides high-performance inference on Apple Silicon using Metal Performance Shaders [docling/models/inference_engines/vlm/mlx_engine.py:68-144]().
- Because MLX models are **not thread-safe**, a global lock `_MLX_GLOBAL_LOCK` serializes access across threads [docling/models/inference_engines/vlm/mlx_engine.py:38-40]().
- Loads models using `mlx_vlm.load()` and parses configuration via `mlx_vlm.utils.load_config()` [docling/models/inference_engines/vlm/mlx_engine.py:116-118]().
- Converts stopping criteria to explicit `GenerationStopper` instances since MLX does not accept HuggingFace `StoppingCriteria` [docling/models/vlm_pipeline_models/mlx_model.py:102-116]().

**Sources:** [docling/models/inference_engines/vlm/mlx_engine.py:68-144](), [docling/models/vlm_pipeline_models/mlx_model.py:40-116]()

### 3. vLLM VLM Engine
`VllmVlmEngine` utilizes vLLM for high-throughput batched generation on CUDA and XPU devices [docling/datamodel/vlm_engine_options.py:172-195]().
- Configures tensor parallelism, GPU memory utilization, and CUDA graph capture modes (`VllmCudaGraphMode`) [docling/datamodel/vlm_engine_options.py:180-195]().
- Separates engine-level initialization arguments from sampling parameters.

**Sources:** [docling/datamodel/vlm_engine_options.py:130-195](), [docling/models/inference_engines/vlm/vllm_engine.py:35-150]()

---

## Model Artifacts Management

Artifact resolution is managed via helper utilities and `HuggingFaceModelDownloadMixin` [docling/models/inference_engines/vlm/_utils.py:179-184](), [docling/models/utils/hf_model_download.py:10-67]().
- If `artifacts_path` is omitted, models are downloaded automatically from HuggingFace [docling/models/inference_engines/vlm/mlx_engine.py:156-161]().
- If a provided `artifacts_path` lacks the expected repository directory (formatted as `owner--model`), a `FileNotFoundError` is raised with guidance to use `docling-tools` [docling/models/inference_engines/vlm/mlx_engine.py:172-180]().

**Sources:** [docling/models/inference_engines/vlm/_utils.py:179-184](), [docling/models/utils/hf_model_download.py:10-67](), [docling/models/inference_engines/vlm/mlx_engine.py:155-180]()

---

## Summary of Framework Support and Features

| Feature                       | Transformers                     | MLX                          | vLLM                        |
|------------------------------|---------------------------------|------------------------------|-----------------------------|
| Primary Device               | CPU, CUDA, XPU                  | Apple Silicon MPS            | CUDA, XPU                   |
| Quantization Support          | 8-bit via `BitsAndBytesConfig`   | Pre-quantized models         | Native vLLM quantization    |
| Thread Safety                | Yes                             | **No** (uses global lock)    | Yes                         |
| Options Class                | `TransformersVlmEngineOptions`  | `MlxVlmEngineOptions`        | `VllmVlmEngineOptions`      |

**Sources:** [docling/datamodel/vlm_engine_options.py:61-195](), [docling/models/inference_engines/vlm/mlx_engine.py:38-40]()

---

## Key Classes and Functions Appendix

| Class / Function                   | Role / Description                                              | Location |
|----------------------------------|----------------------------------------------------------------|----------|
| `InlineVlmOptions`                | Configuration model for inline VLM execution                   | [docling/datamodel/pipeline_options_vlm_model.py:138-209]() |
| `VlmConvertModel`                 | Pipeline stage driving batch VLM inference                     | [docling/models/stages/vlm_convert/vlm_convert_model.py:69-171]() |
| `BaseVlmEngine`                   | Abstract base class for all VLM engines                        | [docling/models/inference_engines/vlm/base.py:180-216]() |
| `TransformersVlmEngine`           | HuggingFace Transformers engine implementation                 | [docling/models/inference_engines/vlm/transformers_engine.py:87-175]() |
| `MlxVlmEngine`                   | Apple Silicon MLX engine implementation                         | [docling/models/inference_engines/vlm/mlx_engine.py:68-144]() |
| `VllmVlmEngine`                  | vLLM high-throughput inference engine                          | [docling/models/inference_engines/vlm/vllm_engine.py:35-200]() |
| `AutoInlineVlmEngine`            | Auto-selecting wrapper picking the optimal local engine          | [docling/models/inference_engines/vlm/auto_inline_engine.py:35-180]() |

**Sources:** [docling/datamodel/pipeline_options_vlm_model.py:138-209](), [docling/models/stages/vlm_convert/vlm_convert_model.py:69-171](), [docling/models/inference_engines/vlm/base.py:180-216](), [docling/models/inference_engines/vlm/transformers_engine.py:87-175](), [docling/models/inference_engines/vlm/mlx_engine.py:68-144](), [docling/models/inference_engines/vlm/vllm_engine.py:35-200](), [docling/models/inference_engines/vlm/auto_inline_engine.py:35-180]()

---

