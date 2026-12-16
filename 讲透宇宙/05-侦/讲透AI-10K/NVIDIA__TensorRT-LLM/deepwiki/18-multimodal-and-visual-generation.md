<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 18 Multimodal and Visual Generation · fetched 2026-11-19 -->

# Multimodal and Visual Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorrt_llm/_torch/models/modeling_gemma3vl.py](tensorrt_llm/_torch/models/modeling_gemma3vl.py)
- [tensorrt_llm/_torch/models/modeling_hyperclovax.py](tensorrt_llm/_torch/models/modeling_hyperclovax.py)
- [tensorrt_llm/_torch/models/modeling_llava_next.py](tensorrt_llm/_torch/models/modeling_llava_next.py)
- [tensorrt_llm/_torch/models/modeling_multimodal_utils.py](tensorrt_llm/_torch/models/modeling_multimodal_utils.py)
- [tensorrt_llm/_torch/models/modeling_phi4mm.py](tensorrt_llm/_torch/models/modeling_phi4mm.py)
- [tensorrt_llm/_torch/models/modeling_qwen2vl.py](tensorrt_llm/_torch/models/modeling_qwen2vl.py)
- [tensorrt_llm/_torch/models/modeling_vila.py](tensorrt_llm/_torch/models/modeling_vila.py)
- [tensorrt_llm/_torch/shared_tensor/__init__.py](tensorrt_llm/_torch/shared_tensor/__init__.py)
- [tensorrt_llm/_torch/shared_tensor/shared_tensor.py](tensorrt_llm/_torch/shared_tensor/shared_tensor.py)
- [tensorrt_llm/_torch/visual_gen/__init__.py](tensorrt_llm/_torch/visual_gen/__init__.py)
- [tensorrt_llm/_torch/visual_gen/config.py](tensorrt_llm/_torch/visual_gen/config.py)
- [tensorrt_llm/_torch/visual_gen/executor.py](tensorrt_llm/_torch/visual_gen/executor.py)
- [tensorrt_llm/_torch/visual_gen/models/flux/pipeline_flux.py](tensorrt_llm/_torch/visual_gen/models/flux/pipeline_flux.py)
- [tensorrt_llm/_torch/visual_gen/models/flux/pipeline_flux2.py](tensorrt_llm/_torch/visual_gen/models/flux/pipeline_flux2.py)
- [tensorrt_llm/_torch/visual_gen/models/ltx2/pipeline_ltx2.py](tensorrt_llm/_torch/visual_gen/models/ltx2/pipeline_ltx2.py)
- [tensorrt_llm/_torch/visual_gen/models/ltx2/pipeline_ltx2_two_stages.py](tensorrt_llm/_torch/visual_gen/models/ltx2/pipeline_ltx2_two_stages.py)
- [tensorrt_llm/_torch/visual_gen/models/wan/defaults.py](tensorrt_llm/_torch/visual_gen/models/wan/defaults.py)
- [tensorrt_llm/_torch/visual_gen/models/wan/pipeline_wan.py](tensorrt_llm/_torch/visual_gen/models/wan/pipeline_wan.py)
- [tensorrt_llm/_torch/visual_gen/models/wan/pipeline_wan_i2v.py](tensorrt_llm/_torch/visual_gen/models/wan/pipeline_wan_i2v.py)
- [tensorrt_llm/_torch/visual_gen/output.py](tensorrt_llm/_torch/visual_gen/output.py)
- [tensorrt_llm/_torch/visual_gen/pipeline.py](tensorrt_llm/_torch/visual_gen/pipeline.py)
- [tensorrt_llm/_torch/visual_gen/pipeline_loader.py](tensorrt_llm/_torch/visual_gen/pipeline_loader.py)
- [tensorrt_llm/inputs/__init__.py](tensorrt_llm/inputs/__init__.py)
- [tensorrt_llm/inputs/multimodal.py](tensorrt_llm/inputs/multimodal.py)
- [tensorrt_llm/inputs/registry.py](tensorrt_llm/inputs/registry.py)
- [tensorrt_llm/inputs/utils.py](tensorrt_llm/inputs/utils.py)
- [tensorrt_llm/serve/chat_utils.py](tensorrt_llm/serve/chat_utils.py)
- [tensorrt_llm/visual_gen/args.py](tensorrt_llm/visual_gen/args.py)
- [tests/integration/defs/examples/visual_gen/golden/visual_gen_lpips/fastwan_lpips_golden_video.json](tests/integration/defs/examples/visual_gen/golden/visual_gen_lpips/fastwan_lpips_golden_video.json)
- [tests/unittest/_torch/multimodal/test_fuse_input_embeds.py](tests/unittest/_torch/multimodal/test_fuse_input_embeds.py)
- [tests/unittest/_torch/multimodal/test_multimodal_runtime.py](tests/unittest/_torch/multimodal/test_multimodal_runtime.py)
- [tests/unittest/_torch/visual_gen/test_fastwan_dmd_math.py](tests/unittest/_torch/visual_gen/test_fastwan_dmd_math.py)
- [tests/unittest/_torch/visual_gen/test_flux_pipeline.py](tests/unittest/_torch/visual_gen/test_flux_pipeline.py)
- [tests/unittest/_torch/visual_gen/test_ltx2_pipeline.py](tests/unittest/_torch/visual_gen/test_ltx2_pipeline.py)
- [tests/unittest/_torch/visual_gen/test_model_loader.py](tests/unittest/_torch/visual_gen/test_model_loader.py)
- [tests/unittest/_torch/visual_gen/test_teacache.py](tests/unittest/_torch/visual_gen/test_teacache.py)
- [tests/unittest/_torch/visual_gen/test_visual_gen_args.py](tests/unittest/_torch/visual_gen/test_visual_gen_args.py)
- [tests/unittest/_torch/visual_gen/test_visual_gen_params.py](tests/unittest/_torch/visual_gen/test_visual_gen_params.py)
- [tests/unittest/inputs/test_chat_template_dispatch.py](tests/unittest/inputs/test_chat_template_dispatch.py)
- [tests/unittest/llmapi/apps/_test_openai_chat.py](tests/unittest/llmapi/apps/_test_openai_chat.py)
- [tests/unittest/llmapi/apps/_test_openai_completions.py](tests/unittest/llmapi/apps/_test_openai_completions.py)
- [tests/unittest/llmapi/apps/test_chat_utils.py](tests/unittest/llmapi/apps/test_chat_utils.py)
- [tests/unittest/visual_gen/test_executor_shared_tensor_ipc.py](tests/unittest/visual_gen/test_executor_shared_tensor_ipc.py)

</details>



## Purpose and scope

This page introduces TensorRT-LLM’s multimodal input path and visual-generation system, and shows how they connect to model processing and execution. It stays at an overview level; implementation details are covered in the child pages. The input utilities load image and video media, while the VisualGen runtime manages configurable pipelines and their execution [tensorrt_llm/inputs/utils.py:71-94,140-170](), [tensorrt_llm/_torch/visual_gen/pipeline.py:112-167]().

Sources: [tensorrt_llm/inputs/utils.py:71-94,140-170](), [tensorrt_llm/_torch/visual_gen/pipeline.py:112-167]()

## Multimodal architecture overview

Multimodal requests connect text and media inputs to model-specific processors and encoders. The input registry defines processor and placeholder concepts, and model implementations such as Qwen2-VL and LLaVA Next integrate multimodal processing with language-model execution [tensorrt_llm/inputs/registry.py:135-154](), [tensorrt_llm/_torch/models/modeling_qwen2vl.py:33-43,73-81](), [tensorrt_llm/_torch/models/modeling_llava_next.py:21-39]().

### From request to model entities

Diagram: Multimodal Input Processing Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        Request["Chat request with text and media"]
        Media["Image or video input"]
        Prompt["Text prompt with media placeholders"]
    end

    subgraph "Code Entity Space"
        ChatParser["parse_chat_message_content_part"]
        Tracker["MultimodalDataTracker"]
        MediaRegistry["MEDIA_IO_REGISTRY"]
        Loader["load_image / load_video"]
        ProcessorRegistry["MULTIMODAL_PLACEHOLDER_REGISTRY"]
        InputProcessor["BaseMultimodalInputProcessor"]
        Model["MultimodalModelMixin"]
        Fusion["fuse_input_embeds"]
    end

    Request --> ChatParser
    Media --> Tracker
    ChatParser --> MediaRegistry
    MediaRegistry --> Loader
    ChatParser --> Prompt
    Prompt --> ProcessorRegistry
    ProcessorRegistry --> InputProcessor
    Loader --> InputProcessor
    InputProcessor --> Model
    Model --> Fusion
```

The serving parser recognizes multimodal chat parts and creates modality data through the media I/O registry; the input registry and model mixins provide the processing path that connects model inputs to embeddings [tensorrt_llm/serve/chat_utils.py:18-24,76-110,128-174](), [tensorrt_llm/inputs/registry.py:135-154](), [tensorrt_llm/_torch/models/modeling_qwen2vl.py:73-78]().

Sources: [tensorrt_llm/serve/chat_utils.py:18-24,76-110,128-174](), [tensorrt_llm/inputs/registry.py:135-154](), [tensorrt_llm/_torch/models/modeling_qwen2vl.py:73-81]()

### Model integration

Model-specific processors adapt the general input path to the model’s processor and placeholder conventions. For example, `LlavaNextInputProcessor` exposes image token IDs and expands image placeholders; Qwen VL model code includes multimodal encoder and model mixins [tensorrt_llm/_torch/models/modeling_llava_next.py:38-43,89-110,112-151](), [tensorrt_llm/_torch/models/modeling_qwen2vl.py:33-43,73-81]().

For registry behavior, media decoding, chat templates, encoder scheduling, and model implementations, see [Multimodal Input Processing](#18.1).

Sources: [tensorrt_llm/_torch/models/modeling_llava_next.py:38-43,89-110,112-151](), [tensorrt_llm/_torch/models/modeling_qwen2vl.py:33-43,73-81]()

## Visual generation pipelines

VisualGen provides a separate pipeline-oriented path for visual generation. `BasePipeline` owns pipeline configuration and runtime components such as the transformer, VAE, text encoder, tokenizer, and scheduler; it also sets up pipeline offloading and optional cache acceleration [tensorrt_llm/_torch/visual_gen/pipeline.py:112-167]().

The pipeline configuration layer discovers components from Diffusers pipeline manifests and carries runtime settings for attention, parallelism, caching, compilation, and CUDA graphs [tensorrt_llm/_torch/visual_gen/config.py:52-79,113-142]().

### Pipeline entities and execution

Diagram: Visual Generation Pipeline Execution Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserArgs["Visual generation arguments"]
        Checkpoint["Diffusers checkpoint"]
        Generate["Image or video generation request"]
    end

    subgraph "Code Entity Space"
        Args["VisualGenArgs"]
        Config["DiffusionPipelineConfig"]
        Discovery["discover_pipeline_components"]
        Loader["PipelineLoader"]
        Executor["VisualGen executor"]
        Base["BasePipeline"]
        Cache["TeaCacheAccelerator / CacheDiTAccelerator"]
        Output["PipelineOutput"]
    end

    UserArgs --> Args
    Args --> Config
    Checkpoint --> Discovery
    Discovery --> Config
    Config --> Loader
    Loader --> Executor
    Executor --> Base
    Generate --> Executor
    Base --> Cache
    Base --> Output
```

The pipeline executor imports `PipelineLoader` and `PipelineOutput`; the pipeline base class initializes its transformer and supports cache accelerator setup. Configuration and component discovery are defined separately in the VisualGen config module [tensorrt_llm/_torch/visual_gen/executor.py:20-28](), [tensorrt_llm/_torch/visual_gen/pipeline.py:43-49,112-167](), [tensorrt_llm/_torch/visual_gen/config.py:32-45,52-79]().

Sources: [tensorrt_llm/_torch/visual_gen/executor.py:20-28](), [tensorrt_llm/_torch/visual_gen/pipeline.py:43-49,112-167](), [tensorrt_llm/_torch/visual_gen/config.py:32-45,52-79]()

For supported model pipelines, configuration, loading, execution, caching accelerators, and serving examples, see [Visual Generation Pipelines](#18.2).

Sources: [tensorrt_llm/_torch/visual_gen/pipeline.py:43-49,112-167](), [tensorrt_llm/_torch/visual_gen/config.py:32-45,113-142]()

## Input modalities and visual generation

The multimodal input utilities handle image and video sources including URLs, local paths, and base64 data URLs. The serving chat parser recognizes text, image, video, audio, and image-embedding content parts; model-specific processors then prepare inputs for their respective architectures [tensorrt_llm/inputs/utils.py:49-94,97-125,128-170](), [tensorrt_llm/serve/chat_utils.py:60-90,128-174]().

Visual generation uses a different pipeline abstraction: its configuration describes pipeline components and runtime options, while `BasePipeline` manages inference components and runtime facilities. These paths complement one another: multimodal input processing prepares media for language-model inference, while VisualGen executes image- or video-generation pipelines [tensorrt_llm/_torch/visual_gen/config.py:52-79,113-142](), [tensorrt_llm/_torch/visual_gen/pipeline.py:112-167]().

| Area | Role | Further reading |
|---|---|---|
| Multimodal input processing | Parse and load media, prepare prompt inputs, and connect model-specific processing. [tensorrt_llm/serve/chat_utils.py:128-174](), [tensorrt_llm/inputs/registry.py:135-154]() | [Multimodal Input Processing](#18.1) |
| Visual generation pipelines | Configure and execute pipeline-based visual generation. [tensorrt_llm/_torch/visual_gen/config.py:113-142](), [tensorrt_llm/_torch/visual_gen/pipeline.py:112-167]() | [Visual Generation Pipelines](#18.2) |
| Visual-generation attention and parallelism | Details of attention backends, sequence parallelism, transformer implementations, and tests. | [Visual Generation Attention and Parallelism](#18.3) |

Sources: [tensorrt_llm/inputs/utils.py:49-94,97-125,128-170](), [tensorrt_llm/serve/chat_utils.py:60-90,128-174](), [tensorrt_llm/_torch/visual_gen/config.py:52-79,113-142](), [tensorrt_llm/_torch/visual_gen/pipeline.py:112-167]()

## Child pages

- [Multimodal Input Processing](#18.1) — Input registry, media decoding, chat templates, encoder scheduling, and multimodal model implementations.
- [Visual Generation Pipelines](#18.2) — Pipeline configuration, loading and execution, caching accelerators, supported models, and serving examples.
- [Visual Generation Attention and Parallelism](#18.3) — VisualGen attention backends, parallelism, transformer implementations, and test suites.

Sources: [tensorrt_llm/inputs/registry.py:135-154](), [tensorrt_llm/inputs/utils.py:71-94,140-170](), [tensorrt_llm/_torch/visual_gen/config.py:52-79,113-142](), [tensorrt_llm/_torch/visual_gen/pipeline.py:112-167]()

---

