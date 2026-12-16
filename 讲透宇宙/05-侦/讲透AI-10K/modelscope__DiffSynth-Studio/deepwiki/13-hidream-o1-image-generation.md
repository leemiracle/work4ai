<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 13 HiDream-O1-Image Generation · fetched 2026-11-19 -->

# HiDream-O1-Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/diffusion/__init__.py](diffsynth/diffusion/__init__.py)
- [diffsynth/models/hidream_common.py](diffsynth/models/hidream_common.py)
- [diffsynth/pipelines/hidream_o1_image.py](diffsynth/pipelines/hidream_o1_image.py)
- [examples/hidream_o1_image/model_inference/HiDream-O1-Image-Dev.py](examples/hidream_o1_image/model_inference/HiDream-O1-Image-Dev.py)
- [examples/hidream_o1_image/model_inference/HiDream-O1-Image.py](examples/hidream_o1_image/model_inference/HiDream-O1-Image.py)
- [examples/hidream_o1_image/model_inference_low_vram/HiDream-O1-Image-Dev.py](examples/hidream_o1_image/model_inference_low_vram/HiDream-O1-Image-Dev.py)
- [examples/hidream_o1_image/model_inference_low_vram/HiDream-O1-Image.py](examples/hidream_o1_image/model_inference_low_vram/HiDream-O1-Image.py)
- [examples/hidream_o1_image/model_training/validate_full/HiDream-O1-Image-Dev.py](examples/hidream_o1_image/model_training/validate_full/HiDream-O1-Image-Dev.py)
- [examples/hidream_o1_image/model_training/validate_lora/HiDream-O1-Image-Dev.py](examples/hidream_o1_image/model_training/validate_lora/HiDream-O1-Image-Dev.py)

</details>



The HiDream-O1-Image model, developed by HiDream.ai, represents a shift towards unified generative architectures. It utilizes a **Unified Pixel-Level Transformer (UiT)** that integrates components traditionally separated in diffusion pipelines—such as the VAE, DiT, and Text Encoder—into a cohesive framework. In DiffSynth-Studio, this is implemented via the `HiDreamO1ImagePipeline`, supporting high-resolution image generation, image editing, and complex multi-reference personalization.

### Unified Architecture Overview

Unlike standard Stable Diffusion pipelines that operate in a compressed latent space, HiDream-O1-Image processes data using a unified transformer approach. The pipeline manages the flow between text tokens, reference image patches, and noise through a specialized sequence of `PipelineUnit` objects [diffsynth/pipelines/hidream_o1_image.py:31-37]().

#### System-to-Code Mapping: Pipeline Components
The following diagram illustrates how the logical generative steps map to specific `PipelineUnit` implementations and model entities within the codebase.

HiDream-O1-Image Logic to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language & Input Space"
        P["User Prompt"]
        EI["Edit/Ref Images"]
        LB["Layout Bboxes"]
    end

    subgraph "DiffSynth-Studio Code Entities"
        Unit1["HiDreamO1ImageUnit_ShapeChecker"]
        Unit2["HiDreamO1ImageUnit_RefImageEmbedder"]
        Unit3["HiDreamO1ImageUnit_PromptTokenizer"]
        Unit4["HiDreamO1ImageUnit_NoiseInitializer"]
        
        Model["HiDreamO1ImageModel (DiT)"]
        Proc["transformers.AutoProcessor"]
        Sched["FlowMatchScheduler / HiDreamO1FlashScheduler"]
    end

    P --> Unit3
    EI --> Unit2
    LB --> Unit2
    
    Unit3 --> Proc
    Unit2 --> Model
    Unit4 --> Sched
    Model --> |"Denoising Loop"| Model
```
Sources: [diffsynth/pipelines/hidream_o1_image.py:19-38](), [diffsynth/pipelines/hidream_o1_image.py:116-164]()

### Core Components

*   **HiDreamO1ImagePipeline**: The central class managing the inference lifecycle, including model loading via `from_pretrained` and the execution of the denoising loop [diffsynth/pipelines/hidream_o1_image.py:19-114]().
*   **HiDreamO1ImageModel**: The underlying Transformer (DiT) that handles the unified sequence of text and image patches [diffsynth/pipelines/hidream_o1_image.py:13]().
*   **Schedulers**: Supports standard `FlowMatchScheduler` for the base model and `HiDreamO1FlashScheduler` for the "Dev" (distilled) variants [diffsynth/diffusion/__init__.py:1](), [examples/hidream_o1_image/model_inference/HiDream-O1-Image-Dev.py:18]().
*   **Common Utilities**: The `patchify` and `unpatchify` functions handle the transformation between spatial image data and the sequence format required by the UiT [diffsynth/models/hidream_common.py:33-48]().

### Inference Workflow
The pipeline supports several advanced generation modes:
1.  **Text-to-Image**: Standard generation using long, descriptive prompts [examples/hidream_o1_image/model_inference/HiDream-O1-Image.py:19-27]().
2.  **Image-to-Image / Editing**: Modifying existing images by passing them to the `edit_image` parameter [examples/hidream_o1_image/model_inference/HiDream-O1-Image.py:31-40]().
3.  **Subject-Driven Personalization**: Using multiple reference images to maintain identity across generations [examples/hidream_o1_image/model_inference/HiDream-O1-Image.py:48-61]().
4.  **Layout Control**: Providing relative coordinates `[x1, x2, y1, y2]` to position subjects within the frame [examples/hidream_o1_image/model_inference/HiDream-O1-Image.py:80-95]().

#### Data Flow Diagram
This diagram traces the transformation of image data into patches and the role of the RoPE (Rotary Positional Embedding) fix points.

Data Transformation and Positional Encoding
```mermaid
graph LR
    subgraph "Image Processing"
        Raw["PIL Image"]
        Resized["resize_pilimage"]
        Patches["patchify (32x32)"]
    end

    subgraph "Positional Encoding"
        RoPE["get_rope_index_fix_point"]
    end

    subgraph "Model Input"
        UiT["HiDreamO1ImageModel"]
    end

    Raw --> Resized
    Resized --> Patches
    Patches --> UiT
    RoPE --> |"Spatial Indices"| UiT
```
Sources: [diffsynth/models/hidream_common.py:7-17](), [diffsynth/models/hidream_common.py:33-49](), [diffsynth/models/hidream_common.py:98-109]()

### Child Pages

For detailed technical specifications and implementation details, refer to the following child pages:

*   **[HiDreamO1ImagePipeline Architecture](#13.1)**: Detailed documentation of the pipeline class, the `PipelineUnit` runner, and the `vae_output_to_image` logic which handles the unified output.
*   **[HiDream-O1-Image Training](#13.2)**: Coverage of full parameter fine-tuning and LoRA training scripts, including validation workflows for both standard and Dev model variants.

Sources: [diffsynth/pipelines/hidream_o1_image.py:1-114](), [diffsynth/models/hidream_common.py:1-109](), [examples/hidream_o1_image/model_training/validate_lora/HiDream-O1-Image-Dev.py:1-26]()

---

