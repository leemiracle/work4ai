<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 14 Ideogram 4 Image Generation · fetched 2026-11-19 -->

# Ideogram 4 Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/configs/model_configs.py](diffsynth/configs/model_configs.py)
- [diffsynth/configs/vram_management_module_maps.py](diffsynth/configs/vram_management_module_maps.py)
- [diffsynth/diffusion/flow_match.py](diffsynth/diffusion/flow_match.py)
- [diffsynth/models/ideogram4_dit.py](diffsynth/models/ideogram4_dit.py)
- [diffsynth/models/ideogram4_vae.py](diffsynth/models/ideogram4_vae.py)
- [diffsynth/pipelines/ideogram4.py](diffsynth/pipelines/ideogram4.py)
- [docs/en/Model_Details/Ideogram-4.md](docs/en/Model_Details/Ideogram-4.md)
- [docs/en/index.rst](docs/en/index.rst)
- [docs/zh/Model_Details/Ideogram-4.md](docs/zh/Model_Details/Ideogram-4.md)
- [docs/zh/index.rst](docs/zh/index.rst)
- [examples/ideogram4/model_inference/ideogram-4-fp8.py](examples/ideogram4/model_inference/ideogram-4-fp8.py)

</details>



Ideogram 4 is a high-performance image generation model open-sourced by Ideogram, characterized by its ability to follow complex structured prompts and generate high-fidelity images with accurate text rendering. Within DiffSynth-Studio, Ideogram 4 is integrated via a flow-matching framework, supporting both the original FP8 quantized weights and repackaged BF16 versions for inference and training.

## Architectural Overview

The Ideogram 4 implementation in DiffSynth-Studio utilizes a Diffusion Transformer (DiT) backbone combined with a powerful text encoder and VAE. The system supports structured JSON-formatted prompts, allowing for precise control over high-level descriptions, style, and compositional deconstruction.

### System Components and Code Entities

The following diagram illustrates the relationship between the natural language concepts of the Ideogram 4 system and their corresponding implementations in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Structured JSON Prompt"]
        B["Flow Matching"]
        C["Quantized Inference"]
    end

    subgraph "Code Entity Space (diffsynth)"
        D["Ideogram4Pipeline"]
        E["FlowMatchScheduler"]
        F["Ideogram4DiT"]
        G["Fp8Linear"]
        H["Ideogram4Unit_PromptEmbedder"]
    end

    A -- "Parsed by" --> H
    B -- "Managed by" --> E
    C -- "Implemented via" --> G
    D -- "Orchestrates" --> F
    D -- "Uses" --> E
    F -- "Contains" --> G
    H -- "Feeds" --> F
```

Sources: [diffsynth/pipelines/ideogram4.py:18-38](), [diffsynth/models/ideogram4_dit.py:20-51](), [diffsynth/diffusion/flow_match.py:5-21]()

## Ideogram4Pipeline

The `Ideogram4Pipeline` serves as the high-level interface for generating images. It inherits from `BasePipeline` and organizes the generation process into several `PipelineUnit` stages.

### Key Features
* **Model Loading**: Supports loading DiT, text encoder, and VAE components via `from_pretrained`. It specifically handles the fetching of dual DiT models (positive and optional unconditional) for Classifier-Free Guidance (CFG) [diffsynth/pipelines/ideogram4.py:41-65]().
* **Structured Prompts**: The pipeline is designed to work with JSON-structured prompts that include `high_level_description`, `style_description`, and `compositional_deconstruction` [docs/en/Model_Details/Ideogram-4.md:39-71]().
* **Inference Flow**: The `__call__` method executes a sequence of units including shape checking, prompt embedding, and noise initialization before entering the denoising loop [diffsynth/pipelines/ideogram4.py:68-125]().

For details on initialization and the unit-based runner system, see [Ideogram4Pipeline Architecture](#14.1).

Sources: [diffsynth/pipelines/ideogram4.py:18-125](), [docs/en/Model_Details/Ideogram-4.md:87-98]()

## Ideogram4DiT and Quantization

The core of Ideogram 4 is the `Ideogram4DiT`, a transformer-based model that operates on latent representations. 

### Model Architecture
* **MRoPE**: Utilizes Multi-axis Rotary Positional Embeddings (`Ideogram4MRoPE`) to handle spatial and textual token positions effectively [diffsynth/models/ideogram4_dit.py:120-156]().
* **Adaptive Layer Norm**: Implements modulation via `AdaLayerNorm` for conditioning the transformer blocks [diffsynth/models/ideogram4_dit.py:86-98]().
* **FP8 Support**: Includes a specialized `Fp8Linear` layer that holds `e4m3` float8 weights with per-row float32 scales, enabling efficient inference on compatible hardware [diffsynth/models/ideogram4_dit.py:20-51]().

For details on the internal transformer blocks and the weight loading mechanism for FP8, see [Ideogram4DiT and FP8 Quantization](#14.2).

Sources: [diffsynth/models/ideogram4_dit.py:86-218](), [diffsynth/configs/vram_management_module_maps.py:12-17]()

## Model Configuration and VAE

Ideogram 4 utilizes specific VAE normalization parameters to map between image space and the DiT's latent space.

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **VAE** | `Flux2VAE` | Used for encoding/decoding images [diffsynth/pipelines/ideogram4.py:29](). |
| **Latent Processing** | `diffsynth.models.ideogram4_vae` | Provides `encode` and `decode` functions with specific `LATENT_SHIFT` and `LATENT_SCALE` constants [diffsynth/models/ideogram4_vae.py:5-66](). |
| **Scheduler** | `FlowMatchScheduler` | Configured with the `"Ideogram4"` template for specific timestep shifting [diffsynth/diffusion/flow_match.py:7-21](). |

### Data Flow Diagram

The following diagram traces the data transformation from input prompt to final image output within the pipeline.

```mermaid
graph LR
    Input["JSON Prompt"] --> PE["Ideogram4Unit_PromptEmbedder"]
    PE --> TE["Ideogram4TextEncoder"]
    TE --> DiT["Ideogram4DiT (Denoising Loop)"]
    Scheduler["FlowMatchScheduler"] -- "Timesteps" --> DiT
    DiT --> Latents["Latent Tensors"]
    Latents --> VAE_Dec["ideogram4_vae.decode"]
    VAE_Dec --> Output["Final Image"]
```

Sources: [diffsynth/pipelines/ideogram4.py:103-125](), [diffsynth/models/ideogram4_vae.py:60-66](), [diffsynth/diffusion/flow_match.py:168-175]()

## Child Pages
* [Ideogram4Pipeline Architecture](#14.1) — Detailed documentation of the pipeline class, JSON prompt handling, and inference parameters.
* [Ideogram4DiT and FP8 Quantization](#14.2) — Technical deep dive into the DiT architecture, MRoPE implementation, and FP8 linear layer mechanics.

---

