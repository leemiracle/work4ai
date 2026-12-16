<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 11 ERNIE-Image Generation · fetched 2026-11-19 -->

# ERNIE-Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/models/ernie_image_dit.py](diffsynth/models/ernie_image_dit.py)
- [diffsynth/pipelines/ernie_image.py](diffsynth/pipelines/ernie_image.py)
- [docs/en/Model_Details/ERNIE-Image.md](docs/en/Model_Details/ERNIE-Image.md)
- [docs/zh/Model_Details/ERNIE-Image.md](docs/zh/Model_Details/ERNIE-Image.md)
- [examples/ernie_image/model_inference/ERNIE-Image-Turbo.py](examples/ernie_image/model_inference/ERNIE-Image-Turbo.py)
- [examples/ernie_image/model_inference/ERNIE-Image.py](examples/ernie_image/model_inference/ERNIE-Image.py)

</details>



ERNIE-Image is an 8B parameter image generation model developed by Baidu, integrated into DiffSynth-Studio to leverage its advanced instruction-following capabilities and parameter efficiency [docs/en/Model_Details/ERNIE-Image.md:1-3](). The architecture is built upon a Diffusion Transformer (DiT) backbone and is designed to deliver performance comparable to significantly larger models (20B+) while maintaining a compact footprint [docs/en/Model_Details/ERNIE-Image.md:3-4]().

Within DiffSynth-Studio, ERNIE-Image is implemented through the `ErnieImagePipeline`, which orchestrates the interaction between the DiT backbone, the text encoder, and the VAE components [diffsynth/pipelines/ernie_image.py:21-32]().

## System Architecture

The ERNIE-Image implementation follows the standard DiffSynth-Studio pipeline pattern, utilizing a series of `PipelineUnit` objects to handle pre-processing tasks before entering the denoising loop.

### Code Entity Map: Pipeline Structure
The following diagram illustrates how high-level generation concepts map to specific classes and units within the `ErnieImagePipeline`.

ERNIE-Image Pipeline Components
```mermaid
graph TD
    subgraph "Natural Language Space"
        P["Prompt Text"]
        NP["Negative Prompt"]
    end

    subgraph "Code Entity Space (diffsynth/pipelines/ernie_image.py)"
        EIP["ErnieImagePipeline"]
        
        subgraph "Pipeline Units"
            U1["ErnieImageUnit_ShapeChecker"]
            U2["ErnieImageUnit_PromptEmbedder"]
            U3["ErnieImageUnit_NoiseInitializer"]
            U4["ErnieImageUnit_InputImageEmbedder"]
        end
        
        subgraph "Model Components"
            DIT["ErnieImageDiT"]
            TE["ErnieImageTextEncoder"]
            VAE["Flux2VAE"]
        end
    end

    P --> U2
    NP --> U2
    U1 --> EIP
    U2 --> TE
    U3 --> EIP
    U4 --> EIP
    TE --> DIT
    DIT --> VAE
    VAE --> OUT["Generated Image"]
```
Sources: [diffsynth/pipelines/ernie_image.py:21-41](), [diffsynth/pipelines/ernie_image.py:120-140]()

## Pipeline and Inference

The `ErnieImagePipeline` manages the generation process, including VRAM optimization and model loading. It supports a standard 8B variant and a "Turbo" variant optimized for fewer inference steps [docs/en/Model_Details/ERNIE-Image.md:63-64]().

Key features include:
* **VRAM Management**: Can operate with as little as 3GB of VRAM by utilizing the framework's offloading capabilities [docs/en/Model_Details/ERNIE-Image.md:19-21]().
* **Flow Matching**: Uses a `FlowMatchScheduler` specifically tuned for the ERNIE-Image noise distribution [diffsynth/pipelines/ernie_image.py:28-28]().
* **Turbo Support**: The Turbo variant (e.g., `PaddlePaddle/ERNIE-Image-Turbo`) is compatible with the same pipeline but typically requires fewer steps (e.g., 8 steps) and a different `sigma_shift` [examples/ernie_image/model_inference/ERNIE-Image-Turbo.py:21-23]().

For detailed documentation on the pipeline class and its parameters, see [ErnieImagePipeline Architecture](#11.1).

Sources: [diffsynth/pipelines/ernie_image.py:21-64](), [docs/en/Model_Details/ERNIE-Image.md:68-81]()

## Model Architecture and Training

The core of the system is the `ErnieImageDiT`, which utilizes a single-stream attention architecture combined with 3D Rotary Positional Embeddings (RoPE) [diffsynth/pipelines/ernie_image.py:1-5]().

### Model Component Interaction
The DiT interacts with text embeddings and latent representations as shown below:

DiT Internal Data Flow
```mermaid
graph LR
    subgraph "Input Processing"
        PE["ErnieImagePatchEmbedDynamic"]
        RE["ErnieImageEmbedND3 (RoPE)"]
    end

    subgraph "Transformer Backbone"
        SAB["ErnieImageSharedAdaLNBlock"]
        ATTN["ErnieImageAttention"]
        FFN["ErnieImageFeedForward"]
    end

    PE --> SAB
    RE --> ATTN
    SAB --> ATTN
    ATTN --> FFN
    FFN --> SAB
```
Sources: [diffsynth/models/ernie_image_dit.py:26-50](), [diffsynth/models/ernie_image_dit.py:104-167](), [diffsynth/models/ernie_image_dit.py:183-193]()

The framework provides a unified training script `examples/ernie_image/model_training/train.py`, which supports both full parameter fine-tuning and LoRA (Low-Rank Adaptation) for the DiT, VAE, and text encoder [docs/en/Model_Details/ERNIE-Image.md:85-102]().

For details on the internal DiT structure and training configurations, see [ErnieImageDiT Model Architecture and Training](#11.2).

Sources: [diffsynth/models/ernie_image_dit.py:1-17](), [docs/en/Model_Details/ERNIE-Image.md:83-117]()

---

