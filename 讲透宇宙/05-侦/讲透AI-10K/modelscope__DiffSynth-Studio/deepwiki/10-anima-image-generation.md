<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 10 Anima Image Generation · fetched 2026-11-19 -->

# Anima Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/models/anima_dit.py](diffsynth/models/anima_dit.py)
- [diffsynth/models/flux2_dit.py](diffsynth/models/flux2_dit.py)
- [diffsynth/models/flux_dit.py](diffsynth/models/flux_dit.py)
- [diffsynth/pipelines/anima_image.py](diffsynth/pipelines/anima_image.py)
- [diffsynth/pipelines/flux2_image.py](diffsynth/pipelines/flux2_image.py)
- [diffsynth/pipelines/flux_image.py](diffsynth/pipelines/flux_image.py)
- [diffsynth/pipelines/mova_audio_video.py](diffsynth/pipelines/mova_audio_video.py)
- [diffsynth/utils/ses/README.md](diffsynth/utils/ses/README.md)
- [diffsynth/utils/ses/__init__.py](diffsynth/utils/ses/__init__.py)
- [diffsynth/utils/ses/ses.py](diffsynth/utils/ses/ses.py)
- [diffsynth/utils/state_dict_converters/anima_dit.py](diffsynth/utils/state_dict_converters/anima_dit.py)
- [docs/en/Model_Details/Anima.md](docs/en/Model_Details/Anima.md)
- [docs/en/README.md](docs/en/README.md)
- [docs/en/Research_Tutorial/inference_time_scaling.ipynb](docs/en/Research_Tutorial/inference_time_scaling.ipynb)
- [docs/en/Research_Tutorial/inference_time_scaling.md](docs/en/Research_Tutorial/inference_time_scaling.md)
- [docs/zh/Model_Details/Anima.md](docs/zh/Model_Details/Anima.md)
- [docs/zh/README.md](docs/zh/README.md)

</details>



Anima is a high-quality image generation model family developed and open-sourced by **CircleStone Labs** and **Comfy Org**. Within DiffSynth-Studio, the Anima model is integrated via a specialized pipeline that leverages a Diffusion Transformer (DiT) architecture combined with a multi-stage text encoding system.

## Overview

The Anima implementation in DiffSynth-Studio centers around the `AnimaImagePipeline`. This pipeline coordinates several high-performance components, including a `WanVideoVAE`-based autoencoder and a dual-tokenizer text encoder system. It supports both text-to-image and image-to-image workflows with integrated VRAM management for efficient execution on consumer hardware [diffsynth/pipelines/anima_image.py:21-42]().

### Key Components
*   **Pipeline**: `AnimaImagePipeline` manages the denoising loop and component orchestration [diffsynth/pipelines/anima_image.py:21-42]().
*   **Core Model**: `AnimaDiT` serves as the primary Diffusion Transformer [diffsynth/pipelines/anima_image.py:30](), [diffsynth/models/anima_dit.py:16]().
*   **Text Encoding**: Uses `ZImageTextEncoder` which processes inputs from both Qwen-based and T5-XXL tokenizers [diffsynth/pipelines/anima_image.py:29-33]().
*   **VAE**: Utilizes `WanVideoVAE` for latent space transitions [diffsynth/pipelines/anima_image.py:31]().
*   **Scheduler**: Employs the `FlowMatchScheduler` configured for "Z-Image" compatible flow matching [diffsynth/pipelines/anima_image.py:28]().

### System Architecture Diagram
The following diagram illustrates the relationship between the high-level pipeline and the underlying code entities.

```mermaid
graph TD
    subgraph "Natural Language & User Input"
        Prompt["User Prompt (String)"]
        ImgInput["Input Image (PIL.Image)"]
    end

    subgraph "DiffSynth-Studio Code Entities"
        Pipe["AnimaImagePipeline"]
        Runner["unit_runner"]
        DiT["AnimaDiT"]
        VAE["WanVideoVAE"]
        Encoder["ZImageTextEncoder"]
    end

    Prompt --> Pipe
    ImgInput --> Pipe
    Pipe --> Runner
    Runner --> Encoder
    Runner --> VAE
    Pipe -- "Iterative Denoising" --> DiT
    DiT -- "Latents" --> VAE
    VAE -- "Final Pixels" --> Output["Generated Image"]
```
Sources: [diffsynth/pipelines/anima_image.py:21-134](), [diffsynth/models/anima_dit.py:16]()

## AnimaImagePipeline Architecture

The `AnimaImagePipeline` inherits from `BasePipeline` and implements a modular `PipelineUnit` system to handle the preprocessing of shapes, noise, and embeddings.

*   **Initialization**: Sets up the `FlowMatchScheduler` and registers internal units like `AnimaUnit_PromptEmbedder` and `AnimaUnit_NoiseInitializer` [diffsynth/pipelines/anima_image.py:23-42]().
*   **Model Loading**: The `from_pretrained` method facilitates loading weights for the DiT, VAE, and text encoders from local paths or remote repositories via a `ModelPool` [diffsynth/pipelines/anima_image.py:46-70]().
*   **Inference Flow**: The `__call__` method executes the denoising loop, applying Classifier-Free Guidance (CFG) via `cfg_guided_model_fn` [diffsynth/pipelines/anima_image.py:74-134]().

For details on initialization, VAE backends, and inference parameters, see [AnimaImagePipeline Architecture](#10.1).

Sources: [diffsynth/pipelines/anima_image.py:21-134]()

## AnimaDiT and LLMAdapter

The heart of the Anima model is the `AnimaDiT` class. This model utilizes a Transformer-based architecture to predict noise/velocity in the latent space.

*   **AnimaDiT Structure**: Incorporates 3D-aware positional embeddings (via `VideoRopePosition3DEmb` or `LearnablePosEmbAxis`) to handle spatial information effectively [diffsynth/models/anima_dit.py:48-168]().
*   **LLMAdapter**: A critical component within the DiT architecture that maps text embeddings from Large Language Models (like Qwen or T5) into the hidden dimension required by the transformer cross-attention layers.
*   **Attention Mechanisms**: Implements sophisticated attention forwarding with support for `gradient_checkpoint_forward` to optimize memory usage during training and inference [diffsynth/models/anima_dit.py:11-12]().

For details on the internal transformer blocks, Rotary Embeddings, and the LLM embedding mapping, see [AnimaDiT and LLMAdapter](#10.2).

### Model Interaction Diagram

```mermaid
sequenceDiagram
    participant P as AnimaImagePipeline
    participant E as ZImageTextEncoder
    participant D as AnimaDiT
    participant V as WanVideoVAE

    P->>E: encode(prompt)
    E-->>P: text_embeddings
    P->>V: encode(input_image)
    V-->>P: initial_latents
    loop Denoising Steps
        P->>D: forward(latents, text_embeddings, timestep)
        D-->>P: noise_pred
    end
    P->>V: decode(final_latents)
    V-->>P: output_image
```
Sources: [diffsynth/pipelines/anima_image.py:74-134](), [diffsynth/models/anima_dit.py:16]()

## Training and Fine-Tuning

Anima supports multiple training paradigms within the DiffSynth-Studio framework:
*   **Standard SFT**: Supervised Fine-Tuning using the `sft` task defined in the training module [docs/en/Model_Details/Anima.md:109]().
*   **LoRA**: Low-Rank Adaptation for efficient parameter tuning, targeting modules like the DiT backbone [docs/en/Model_Details/Anima.md:114-120]().
*   **Advanced Techniques**: Supports Differential LoRA, FP8 precision training, and Two-Stage Split training to handle large-scale model optimization [docs/en/Model_Details/Anima.md:59-64]().
*   **Unified Training Script**: Utilizes `examples/anima/model_training/train.py` which supports dynamic resolution via `--max_pixels` [docs/en/Model_Details/Anima.md:89-128]().

Sources: [docs/en/Model_Details/Anima.md:87-135]()

---

