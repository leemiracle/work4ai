<!-- source: DeepWiki mcp.deepwiki.com · repo modular/modular · extra page Multimodal and Diffusion Architectures · fetched 2026-11-17 -->

# Multimodal and Diffusion Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [bazel/pip/pycross/dependency.py](bazel/pip/pycross/dependency.py)
- [bazel/pip/pycross/generate.py](bazel/pip/pycross/generate.py)
- [bazel/pip/pycross/package.py](bazel/pip/pycross/package.py)
- [bazel/pip/pycross/template.py](bazel/pip/pycross/template.py)
- [bazel/pip/pycross/test_dependency.py](bazel/pip/pycross/test_dependency.py)
- [bazel/pip/pydeps/import_dependency_compare.py](bazel/pip/pydeps/import_dependency_compare.py)
- [bazel/pip/requirements/pycross_lock_file.bzl](bazel/pip/requirements/pycross_lock_file.bzl)
- [bazel/pip/requirements/pyproject.toml](bazel/pip/requirements/pyproject.toml)
- [bazel/pip/requirements/uv.lock](bazel/pip/requirements/uv.lock)
- [bazel/public-patches/torch-cuda-deps.patch](bazel/public-patches/torch-cuda-deps.patch)
- [max/CLAUDE.md](max/CLAUDE.md)
- [max/examples/diffusion/BUILD.bazel](max/examples/diffusion/BUILD.bazel)
- [max/examples/diffusion/flux2_comparison.py](max/examples/diffusion/flux2_comparison.py)
- [max/examples/diffusion/simple_offline_generation.py](max/examples/diffusion/simple_offline_generation.py)
- [max/examples/diffusion/wan_comparison.py](max/examples/diffusion/wan_comparison.py)
- [max/examples/diffusion/wan_mem_repro.py](max/examples/diffusion/wan_mem_repro.py)
- [max/python/max/benchmark/pyproject.toml](max/python/max/benchmark/pyproject.toml)
- [max/python/max/pipelines/architectures/gemma4/BUILD.bazel](max/python/max/pipelines/architectures/gemma4/BUILD.bazel)
- [max/python/max/pipelines/architectures/gemma4/__init__.py](max/python/max/pipelines/architectures/gemma4/__init__.py)
- [max/python/max/pipelines/architectures/gemma4/arch.py](max/python/max/pipelines/architectures/gemma4/arch.py)
- [max/python/max/pipelines/architectures/gemma4/batch_processor.py](max/python/max/pipelines/architectures/gemma4/batch_processor.py)
- [max/python/max/pipelines/architectures/gemma4/batch_vision_inputs.py](max/python/max/pipelines/architectures/gemma4/batch_vision_inputs.py)
- [max/python/max/pipelines/architectures/gemma4/context.py](max/python/max/pipelines/architectures/gemma4/context.py)
- [max/python/max/pipelines/architectures/gemma4/gemma4.py](max/python/max/pipelines/architectures/gemma4/gemma4.py)
- [max/python/max/pipelines/architectures/gemma4/layers/attention.py](max/python/max/pipelines/architectures/gemma4/layers/attention.py)
- [max/python/max/pipelines/architectures/gemma4/layers/decoder_layer.py](max/python/max/pipelines/architectures/gemma4/layers/decoder_layer.py)
- [max/python/max/pipelines/architectures/gemma4/layers/moe.py](max/python/max/pipelines/architectures/gemma4/layers/moe.py)
- [max/python/max/pipelines/architectures/gemma4/layers/multimodal_embedder.py](max/python/max/pipelines/architectures/gemma4/layers/multimodal_embedder.py)
- [max/python/max/pipelines/architectures/gemma4/model.py](max/python/max/pipelines/architectures/gemma4/model.py)
- [max/python/max/pipelines/architectures/gemma4/model_config.py](max/python/max/pipelines/architectures/gemma4/model_config.py)
- [max/python/max/pipelines/architectures/gemma4/video_processor.py](max/python/max/pipelines/architectures/gemma4/video_processor.py)
- [max/python/max/pipelines/architectures/gemma4/vision_model/attention.py](max/python/max/pipelines/architectures/gemma4/vision_model/attention.py)
- [max/python/max/pipelines/architectures/gemma4/vision_model/embedding.py](max/python/max/pipelines/architectures/gemma4/vision_model/embedding.py)
- [max/python/max/pipelines/architectures/gemma4/vision_model/encoding.py](max/python/max/pipelines/architectures/gemma4/vision_model/encoding.py)
- [max/python/max/pipelines/architectures/gemma4/vision_model/projection.py](max/python/max/pipelines/architectures/gemma4/vision_model/projection.py)
- [max/python/max/pipelines/architectures/gemma4/vision_model/vision_model.py](max/python/max/pipelines/architectures/gemma4/vision_model/vision_model.py)
- [max/python/max/pipelines/architectures/gemma4/weight_adapters.py](max/python/max/pipelines/architectures/gemma4/weight_adapters.py)
- [max/python/max/pipelines/architectures/kimik2_5/BUILD.bazel](max/python/max/pipelines/architectures/kimik2_5/BUILD.bazel)
- [max/python/max/pipelines/architectures/kimik2_5/__init__.py](max/python/max/pipelines/architectures/kimik2_5/__init__.py)
- [max/python/max/pipelines/architectures/kimik2_5/arch.py](max/python/max/pipelines/architectures/kimik2_5/arch.py)
- [max/python/max/pipelines/architectures/kimik2_5/batch_processor.py](max/python/max/pipelines/architectures/kimik2_5/batch_processor.py)
- [max/python/max/pipelines/architectures/kimik2_5/kimik2_5.py](max/python/max/pipelines/architectures/kimik2_5/kimik2_5.py)
- [max/python/max/pipelines/architectures/kimik2_5/layers/language_model.py](max/python/max/pipelines/architectures/kimik2_5/layers/language_model.py)
- [max/python/max/pipelines/architectures/kimik2_5/layers/vision/attention.py](max/python/max/pipelines/architectures/kimik2_5/layers/vision/attention.py)
- [max/python/max/pipelines/architectures/kimik2_5/layers/vision/data_processing.py](max/python/max/pipelines/architectures/kimik2_5/layers/vision/data_processing.py)
- [max/python/max/pipelines/architectures/kimik2_5/layers/vision/encoder.py](max/python/max/pipelines/architectures/kimik2_5/layers/vision/encoder.py)
- [max/python/max/pipelines/architectures/kimik2_5/layers/vision/mlp.py](max/python/max/pipelines/architectures/kimik2_5/layers/vision/mlp.py)
- [max/python/max/pipelines/architectures/kimik2_5/layers/vision/patch_embedding.py](max/python/max/pipelines/architectures/kimik2_5/layers/vision/patch_embedding.py)
- [max/python/max/pipelines/architectures/kimik2_5/layers/vision/patch_merger.py](max/python/max/pipelines/architectures/kimik2_5/layers/vision/patch_merger.py)
- [max/python/max/pipelines/architectures/kimik2_5/layers/vision/rotary_embedding.py](max/python/max/pipelines/architectures/kimik2_5/layers/vision/rotary_embedding.py)
- [max/python/max/pipelines/architectures/kimik2_5/layers/vision/transformer.py](max/python/max/pipelines/architectures/kimik2_5/layers/vision/transformer.py)
- [max/python/max/pipelines/architectures/kimik2_5/model.py](max/python/max/pipelines/architectures/kimik2_5/model.py)
- [max/python/max/pipelines/architectures/kimik2_5/model_config.py](max/python/max/pipelines/architectures/kimik2_5/model_config.py)
- [max/python/max/pipelines/architectures/kimik2_5/vision_processor.py](max/python/max/pipelines/architectures/kimik2_5/vision_processor.py)
- [max/python/max/pipelines/architectures/kimik2_5/weight_adapters.py](max/python/max/pipelines/architectures/kimik2_5/weight_adapters.py)
- [max/python/max/pipelines/architectures/llama3/batch_processor.py](max/python/max/pipelines/architectures/llama3/batch_processor.py)
- [max/python/max/pipelines/lib/_model_components.py](max/python/max/pipelines/lib/_model_components.py)
- [max/python/max/pipelines/lib/interfaces/batch_processor.py](max/python/max/pipelines/lib/interfaces/batch_processor.py)
- [max/python/max/pipelines/lib/pixel_tokenizer.py](max/python/max/pipelines/lib/pixel_tokenizer.py)
- [max/python/max/pipelines/lib/vision_encoder_cache.py](max/python/max/pipelines/lib/vision_encoder_cache.py)
- [max/tests/integration/architectures/gemma4/BUILD.bazel](max/tests/integration/architectures/gemma4/BUILD.bazel)
- [max/tests/integration/architectures/gemma4/_attention_helpers.py](max/tests/integration/architectures/gemma4/_attention_helpers.py)
- [max/tests/integration/architectures/gemma4/configs/gemma4_e4b/config.json](max/tests/integration/architectures/gemma4/configs/gemma4_e4b/config.json)
- [max/tests/integration/architectures/gemma4/conftest.py](max/tests/integration/architectures/gemma4/conftest.py)
- [max/tests/integration/architectures/gemma4/test_attention.py](max/tests/integration/architectures/gemma4/test_attention.py)
- [max/tests/integration/architectures/gemma4/test_batch_vision_inputs.py](max/tests/integration/architectures/gemma4/test_batch_vision_inputs.py)
- [max/tests/integration/architectures/gemma4/test_config_init.py](max/tests/integration/architectures/gemma4/test_config_init.py)
- [max/tests/integration/architectures/gemma4/test_per_layer_embeddings.py](max/tests/integration/architectures/gemma4/test_per_layer_embeddings.py)
- [max/tests/integration/architectures/gemma4/test_video_processor.py](max/tests/integration/architectures/gemma4/test_video_processor.py)
- [max/tests/integration/architectures/kimik2_5/test_graph_capture_vision_inputs.py](max/tests/integration/architectures/kimik2_5/test_graph_capture_vision_inputs.py)
- [max/tests/integration/architectures/kimik2_5/vision/BUILD.bazel](max/tests/integration/architectures/kimik2_5/vision/BUILD.bazel)
- [max/tests/integration/architectures/kimik2_5/vision/_transformer_graphs.py](max/tests/integration/architectures/kimik2_5/vision/_transformer_graphs.py)
- [max/tests/integration/architectures/kimik2_5/vision/conftest.py](max/tests/integration/architectures/kimik2_5/vision/conftest.py)
- [max/tests/integration/architectures/kimik2_5/vision/precompile_transformer.py](max/tests/integration/architectures/kimik2_5/vision/precompile_transformer.py)
- [max/tests/integration/architectures/kimik2_5/vision/test_encoder.py](max/tests/integration/architectures/kimik2_5/vision/test_encoder.py)
- [max/tests/integration/architectures/kimik2_5/vision/test_mlp.py](max/tests/integration/architectures/kimik2_5/vision/test_mlp.py)
- [max/tests/integration/architectures/kimik2_5/vision/test_patch_embedding.py](max/tests/integration/architectures/kimik2_5/vision/test_patch_embedding.py)
- [max/tests/integration/architectures/kimik2_5/vision/test_patch_merger.py](max/tests/integration/architectures/kimik2_5/vision/test_patch_merger.py)
- [max/tests/integration/architectures/kimik2_5/vision/test_tpool_patch_merger.py](max/tests/integration/architectures/kimik2_5/vision/test_tpool_patch_merger.py)
- [max/tests/integration/architectures/kimik2_5/vision/test_transformer.py](max/tests/integration/architectures/kimik2_5/vision/test_transformer.py)
- [max/tests/integration/architectures/kimik2_5/vision/test_vision_processor.py](max/tests/integration/architectures/kimik2_5/vision/test_vision_processor.py)
- [max/tests/integration/architectures/kimik2_5/vision/test_vision_transformer_eval.py](max/tests/integration/architectures/kimik2_5/vision/test_vision_transformer_eval.py)
- [max/tests/integration/unorganized/test_vision_encoder_cache.py](max/tests/integration/unorganized/test_vision_encoder_cache.py)

</details>



This wiki page details the implementation of multimodal and diffusion models within the MAX AI platform. It covers Vision-Language Models (VLMs) such as Gemma 4 multimodal, Kimi K2.5 vision, InternVL, Qwen-VL, and Idefics3, along with vision encoder caching infrastructure. It also covers diffusion and video generation models like FLUX.2 and Wan, their executors, block-level compilation components, autoencoders, schedulers, and pixel generation pipelines.

---

## 1. Vision-Language Models (VLMs) & Vision Encoder Caching

The MAX platform supports state-of-the-art Vision-Language Models, combining a vision encoder for spatial/temporal visual features and a language model for reasoning and text generation.

### Gemma 4 Multimodal Architecture

Gemma 4 Multimodal integrates text generation with high-throughput vision encoders and supports speculative decoding via unified multi-token prediction (MTP) graphs.

The primary VLM model implementation is `Gemma3_MultiModalModel` [max/python/max/pipelines/architectures/gemma4/model.py:170-176], which inherits from `AlwaysSignalBuffersMixin` and `PipelinedModel` [max/python/max/pipelines/architectures/gemma4/model.py:170-176]. Its inputs are structured via `Gemma3MultiModalModelInputs` [max/python/max/pipelines/architectures/gemma4/model.py:133-167], encapsulating `tokens`, `input_row_offsets`, `signal_buffers`, `return_n_logits`, and dynamic `vision_embeddings` / `vision_scatter_indices`.

Raw image/video inputs are prepared using `VisionRawInputs` [max/python/max/pipelines/architectures/gemma4/batch_vision_inputs.py:39-51] and packed via host staging buffers for high-speed host-to-device transfers.

```mermaid
graph TD
    UserReq["OpenResponsesRequest"] --> PixelTokenizer["PixelGenerationTokenizer"]
    PixelTokenizer --> Context["Gemma4Context"]
    Context --> RawInputs["VisionRawInputs"]
    RawInputs --> ModalModel["Gemma3_MultiModalModel"]
    ModalModel --> TextModel["Gemma4TextModel"]
    ModalModel --> VisionModel["Gemma4VisionModel"]
    TextModel --> KVCache["MultiKVCacheParams"]
    VisionModel --> KVCache
    KVCache --> Outputs["ModelOutputs"]

    subgraph "Natural Language to Code Entities"
        UserReq -->|"Mapped by Pipeline"| PixelTokenizer
        ModalModel -->|"Instantiates"| TextModel
        ModalModel -->|"Instantiates"| VisionModel
    end

    style UserReq fill:#fff,stroke:#333,stroke-width:2px
    style ModalModel fill:#fff,stroke:#333,stroke-width:2px
    style TextModel fill:#fff,stroke:#333,stroke-width:2px
    style VisionModel fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for Gemma 4 Multimodal execution.*

Sources:
- [max/python/max/pipelines/architectures/gemma4/model.py:133-167]()
- [max/python/max/pipelines/architectures/gemma4/model.py:170-176]()
- [max/python/max/pipelines/architectures/gemma4/batch_vision_inputs.py:39-51]()

### Kimi K2.5 Vision Architecture

Kimi K2.5 / Kimi-VL integrates multimodal capabilities (such as NVFP4 and MXFP4 weight configs) using `KimiK2_5Model` [max/python/max/pipelines/architectures/kimik2_5/model.py:170-176] registered via `kimik2_5_arch` and `kimivl_arch` [max/python/max/pipelines/architectures/kimik2_5/arch.py:26-93]. 

- **`KimiK2_5ModelInputs`**: Encapsulates `image_token_indices`, `precomputed_image_embeddings`, `pixel_values`, `grid_thws`, `cu_seqlens`, `max_seqlen`, and `vision_position_ids` [max/python/max/pipelines/architectures/kimik2_5/model.py:130-166].
- **Weight Adapters & Quantization**: Handles FP8 attention quant configs and NVFP4/MXFP4 weight layouts via `kimik2_5_weight_rules` [max/python/max/pipelines/architectures/kimik2_5/arch.py:43-43].

Sources:
- [max/python/max/pipelines/architectures/kimik2_5/model.py:130-166]()
- [max/python/max/pipelines/architectures/kimik2_5/arch.py:26-93]()

### Vision Encoder Caching

To prevent redundant computation, MAX employs a reference-counted LRU cache for vision encoder outputs (`VisionEncoderCache`) [max/python/max/pipelines/lib/vision_encoder_cache.py:14-18]. It stores per-image/video encoder embeddings so the vision encoder runs once per unique image hash.

- **`VisionCachePlan`**: Resolved block-mode vision encoder cache reservation containing `bytes_per_device`, `hidden_size`, and `dtype` [max/python/max/pipelines/lib/vision_encoder_cache.py:72-91].
- **`concat_device_buffers`**: Concatenates 2D `Buffer` objects along dimension 0 on device [max/python/max/pipelines/lib/vision_encoder_cache.py:94-135].
- **`_VisionBlockPool`**: Fixed-size block storage backing the cache, sharded across devices where block `b` resides on device `b % n_devices` [max/python/max/pipelines/lib/vision_encoder_cache.py:153-193].

Sources:
- [max/python/max/pipelines/lib/vision_encoder_cache.py:14-18]()
- [max/python/max/pipelines/lib/vision_encoder_cache.py:72-91]()
- [max/python/max/pipelines/lib/vision_encoder_cache.py:94-135]()
- [max/python/max/pipelines/lib/vision_encoder_cache.py:153-193]()

### InternVL, Qwen-VL, Pixtral, and Idefics3

Additional VLM architectures are supported through dedicated integration modules:
- **InternVL**: Implemented in `max/python/max/pipelines/architectures/internvl/model.py`.
- **Qwen-VL**: Includes support for chat and image editing pipelines (`QwenImageEditPipeline`).
- **Pixtral**: Implemented in `max/python/max/pipelines/architectures/pixtral/model.py`.
- **Idefics3**: Implemented in `max/python/max/pipelines/architectures/idefics3/model.py`.

Sources:
- [max/python/max/pipelines/architectures/internvl/model.py]()
- [max/python/max/pipelines/architectures/pixtral/model.py]()
- [max/python/max/pipelines/architectures/idefics3/model.py]()

---

## 2. Diffusion and Video Generation Models

MAX provides high-performance execution engines for state-of-the-art image and video diffusion models.

### FLUX.2

`Flux2Executor` implements the `PipelineExecutor` interface for FLUX.2 image generation [max/examples/diffusion/flux2_comparison.py:58-60]. 

- **`Flux2ExecutorInputs`**: Structured input dataclass encapsulating `tokens`, `text_ids`, `latents`, `latent_image_ids`, `timesteps`, `dts`, `guidance`, and optional `input_image`.
- **`Flux2TimestepGuidanceEmbeddings`**: Computes combined timestep and guidance embeddings via sinusoidal time projections and MLP blocks.
- **`Flux2Modulation`**: Generates shift, scale, and gate parameters from timestep embeddings.
- **`DenoiseStep`**: Fused module performing concat, transformer denoiser forward, and Euler scheduler integration in a single graph.

```mermaid
graph TD
    FluxReq["Prompt / Image Request"] --> FluxExec["PixelGenerationPipeline"]
    FluxExec --> TextEnc["Text Encoder Component"]
    FluxExec --> ImgEnc["Image Encoder Component"]
    TextEnc --> DenoiserComp["DenoiseStep (Flux2Transformer2DModel)"]
    ImgEnc --> DenoiserComp
    DenoiserComp --> EulerSched["Euler Scheduler Step"]
    EulerSched --> VaeDec["VaeDecoder"]
    VaeDec --> FinalImage["Decoded Pixel Image"]

    subgraph "Natural Language to Code Entities"
        FluxReq -->|"Creates"| FluxExec
        FluxExec -->|"Invokes"| DenoiserComp
    end

    style FluxReq fill:#fff,stroke:#333,stroke-width:2px
    style FluxExec fill:#fff,stroke:#333,stroke-width:2px
    style DenoiserComp fill:#fff,stroke:#333,stroke-width:2px
    style VaeDec fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Natural Language Space to Code Entity Space mapping for FLUX.2 generation.*

Sources:
- [max/examples/diffusion/flux2_comparison.py:58-60]()

### Wan (Video Diffusion)

`WanExecutor` implements video generation (Text-to-Video and Image-to-Video).
- **`WanExecutorInputs`**: Encapsulates `tokens`, `latents`, `timesteps`, `step_coefficients`, `rope_cos`, `rope_sin`, and video dimensions.
- **`WanTransformer`**: Utilizes block-level compilation where each transformer block is compiled independently to minimize peak VRAM for 14B models, with dual-expert MoE support.

Sources:
- [max/examples/diffusion/wan_comparison.py]()

---

## 3. Autoencoders, Schedulers, and Pixel Generation Pipelines

Diffusion models rely on VAE autoencoders and schedulers for latent-pixel roundtrips.

- **Autoencoders**: Variational autoencoders like `VAE_FLUX2` [max/python/max/pipelines/architectures/autoencoders/vae_flux2.py] translate between latents and pixel space.
- **Schedulers**: Managed via `SchedulerFactory` in `max.pipelines.diffusion.schedulers` [max/python/max/pipelines/diffusion/schedulers.py] to configure step deltas and noise schedules.
- **Pixel Generation Pipelines**: Orchestrated via `PixelGenerationPipeline` [max/python/max/pipelines/diffusion/pipeline.py], utilizing `PixelGenerationTokenizer` [max/python/max/pipelines/lib/pixel_tokenizer.py:162-180] (featuring `LockedTokenizer` for thread-safe encoding) and `PixelContext` [max/python/max/pipelines/context/pixel_context.py].

Sources:
- [max/python/max/pipelines/architectures/autoencoders/vae_flux2.py]()
- [max/python/max/pipelines/diffusion/schedulers.py]()
- [max/python/max/pipelines/diffusion/pipeline.py]()
- [max/python/max/pipelines/lib/pixel_tokenizer.py:162-180]()
- [max/python/max/pipelines/context/pixel_context.py]()

---

