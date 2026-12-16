<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 15 Krea-2 Image Generation · fetched 2026-11-19 -->

# Krea-2 Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/models/krea2_dit.py](diffsynth/models/krea2_dit.py)
- [diffsynth/models/krea2_text_encoder.py](diffsynth/models/krea2_text_encoder.py)
- [diffsynth/pipelines/krea2.py](diffsynth/pipelines/krea2.py)
- [diffsynth/utils/lora/krea2.py](diffsynth/utils/lora/krea2.py)
- [diffsynth/utils/state_dict_converters/krea2_dit.py](diffsynth/utils/state_dict_converters/krea2_dit.py)
- [diffsynth/utils/state_dict_converters/krea2_text_encoder.py](diffsynth/utils/state_dict_converters/krea2_text_encoder.py)
- [docs/en/Model_Details/Krea-2.md](docs/en/Model_Details/Krea-2.md)
- [docs/zh/Model_Details/Krea-2.md](docs/zh/Model_Details/Krea-2.md)

</details>



Krea-2 is a high-performance image generation model family developed by the Krea team. It is integrated into DiffSynth-Studio as a specialized pipeline supporting high-resolution generation and rapid inference via its Turbo variant. The architecture leverages a Single-Stream Diffusion Transformer (DiT) backbone combined with a powerful Qwen3-VL text encoder.

## Krea2Pipeline Architecture

The `Krea2Pipeline` manages the orchestration of text encoding, noise scheduling, and the denoising loop using a Single-Stream DiT. It inherits from `BasePipeline` and utilizes the `PipelineUnit` system to modularize stages such as shape checking, noise initialization, and prompt embedding.

### Key Components
*   **Backbone**: `SingleStreamDiT` [diffsynth/pipelines/krea2.py:27](), a transformer-based architecture for processing visual latents.
*   **Text Encoder**: `Krea2TextEncoder` [diffsynth/pipelines/krea2.py:26](), based on the Qwen3-VL architecture [diffsynth/models/krea2_text_encoder.py:5-61]().
*   **VAE**: `QwenImageVAE` [diffsynth/pipelines/krea2.py:28](), used for encoding images to latents and decoding them back to pixel space.
*   **Scheduler**: `FlowMatchScheduler` [diffsynth/pipelines/krea2.py:25](), specifically configured for Krea-2's flow-matching objective.

### Inference Flow
The pipeline follows a structured unit-based execution flow:
1.  **Krea2Unit_ShapeChecker**: Validates and adjusts image dimensions [diffsynth/pipelines/krea2.py:108-118]().
2.  **Krea2Unit_NoiseInitializer**: Generates initial Gaussian noise [diffsynth/pipelines/krea2.py:120-130]().
3.  **Krea2Unit_PromptEmbedder**: Encodes prompts using a specific template and the Qwen3-VL text encoder [diffsynth/pipelines/krea2.py:132-170]().
4.  **Denoising Loop**: Iteratively updates latents using `self.model_fn` (Krea-2 specific) and the scheduler [diffsynth/pipelines/krea2.py:92-99]().

For detailed class definitions and method signatures, see [Krea2Pipeline Architecture](#15.1).

Sources: [diffsynth/pipelines/krea2.py:18-106](), [diffsynth/models/krea2_text_encoder.py:5-80]()

## SingleStreamDiT Architecture

The core of Krea-2 is the `SingleStreamDiT`. Unlike dual-stream models that process text and images in parallel branches before merging, this architecture facilitates deep interaction within a unified transformer sequence.

### Structural Details
*   **Modulation**: Uses `SimpleModulation` and `DoubleSharedModulation` to inject timestep and text conditioning into the transformer blocks [diffsynth/models/krea2_dit.py:93-116]().
*   **Positional Encoding**: Implements Rotary Positional Embeddings (RoPE) to handle spatial relationships [diffsynth/models/krea2_dit.py:13-30]().
*   **Attention Mechanism**: Employs Scaled Dot-Product Attention with `QKNorm` (RMSNorm on Queries and Keys) to maintain training stability [diffsynth/models/krea2_dit.py:135-143]().
*   **Layers**: Consists of multiple transformer blocks with SwiGLU activation functions [diffsynth/models/krea2_dit.py:162-175]().

### Data Flow to Code Mapping
The following diagram illustrates how natural language prompts and visual data are transformed into code entities within the Krea-2 system.

**Krea-2 System Mapping**
```mermaid
graph TD
    subgraph "Natural Language & Input Space"
        A["Prompt String"]
        B["Image Dimensions (H, W)"]
    end

    subgraph "Code Entity Space (diffsynth/pipelines/krea2.py)"
        C["Krea2Pipeline.__call__"]
        D["Krea2Unit_PromptEmbedder"]
        E["Krea2Unit_NoiseInitializer"]
        F["model_fn_krea2"]
    end

    subgraph "Model Components (diffsynth/models/)"
        G["Krea2TextEncoder (Qwen3-VL)"]
        H["SingleStreamDiT"]
        I["QwenImageVAE"]
    end

    A --> D
    D --> G
    B --> E
    G --> F
    E --> F
    F --> H
    H --> I
    I --> J["Final Image (PIL)"]
    C --> D
    C --> E
    C --> F
```
Sources: [diffsynth/models/krea2_dit.py:12-212](), [diffsynth/pipelines/krea2.py:31-40]()

## Model Variants and Loading

DiffSynth-Studio supports two primary versions of the model:
*   **Krea-2-Raw**: The base model optimized for high-quality, detailed generation [docs/en/Model_Details/Krea-2.md:19]().
*   **Krea-2-Turbo**: A distilled version designed for rapid inference with fewer steps [docs/en/Model_Details/Krea-2.md:56]().

### VRAM Management
Due to the large parameter count of the Qwen3-VL text encoder and the DiT, Krea-2 supports advanced VRAM offloading. It can run on as little as 24GB VRAM by offloading parameters to CPU or disk and utilizing `float8_e4m3fn` for loading/preparing stages [docs/en/Model_Details/Krea-2.md:25-34]().

**Pipeline Component Integration**
```mermaid
graph LR
    subgraph "diffsynth/pipelines/krea2.py"
        P["Krea2Pipeline"]
        U["PipelineUnits"]
    end

    subgraph "diffsynth/utils/state_dict_converters/"
        C1["krea2_dit.py"]
        C2["krea2_text_encoder.py"]
    end

    subgraph "diffsynth/utils/lora/"
        L["krea2.py (Krea2LoRALoader)"]
    end

    P --> U
    P --> C1
    P --> C2
    P --> L
```
Sources: [docs/en/Model_Details/Krea-2.md:51-57](), [diffsynth/utils/state_dict_converters/krea2_dit.py:1-5]()

## Krea-2 Training

Krea-2 supports both full parameter fine-tuning and LoRA (Low-Rank Adaptation) training within the DiffSynth-Studio framework.

*   **Unified Training Script**: Training is handled by `examples/krea2/model_training/train.py` [docs/en/Model_Details/Krea-2.md:79]().
*   **LoRA Support**: The `Krea2LoRALoader` and `Krea2LoRAConverter` handle state dict alignment, allowing compatibility with various open-source LoRA formats [diffsynth/utils/lora/krea2.py:5-21]().
*   **Training Tasks**: Supports Supervised Fine-Tuning (`sft`) and custom tasks [docs/en/Model_Details/Krea-2.md:99]().

For training parameters and dataset configuration, see [Krea-2 Training](#15.2).

Sources: [docs/en/Model_Details/Krea-2.md:77-123](), [diffsynth/utils/lora/krea2.py:1-21]()

---

