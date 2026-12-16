<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 9 Z-Image Generation · fetched 2026-11-19 -->

# Z-Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [diffsynth/diffusion/base_pipeline.py](diffsynth/diffusion/base_pipeline.py)
- [diffsynth/models/dinov3_image_encoder.py](diffsynth/models/dinov3_image_encoder.py)
- [diffsynth/models/siglip2_image_encoder.py](diffsynth/models/siglip2_image_encoder.py)
- [diffsynth/models/z_image_dit.py](diffsynth/models/z_image_dit.py)
- [diffsynth/pipelines/z_image.py](diffsynth/pipelines/z_image.py)
- [diffsynth/utils/state_dict_converters/dino_v3.py](diffsynth/utils/state_dict_converters/dino_v3.py)
- [docs/en/Model_Details/FLUX2.md](docs/en/Model_Details/FLUX2.md)
- [docs/en/Model_Details/HiDream-O1-Image.md](docs/en/Model_Details/HiDream-O1-Image.md)
- [docs/en/Model_Details/Z-Image.md](docs/en/Model_Details/Z-Image.md)
- [docs/zh/Model_Details/FLUX2.md](docs/zh/Model_Details/FLUX2.md)
- [docs/zh/Model_Details/HiDream-O1-Image.md](docs/zh/Model_Details/HiDream-O1-Image.md)
- [docs/zh/Model_Details/Z-Image.md](docs/zh/Model_Details/Z-Image.md)
- [examples/flux2/model_inference/KleinBase4B-i2L-v2.py](examples/flux2/model_inference/KleinBase4B-i2L-v2.py)
- [examples/flux2/model_inference_low_vram/KleinBase4B-i2L-v2.py](examples/flux2/model_inference_low_vram/KleinBase4B-i2L-v2.py)
- [examples/flux2/model_training/full/KleinBase4B-i2L-v2.sh](examples/flux2/model_training/full/KleinBase4B-i2L-v2.sh)

</details>



Z-Image is a family of advanced image generation models developed by the Multimodal Interaction Team of Alibaba Tongyi Lab (Tongyi-MAI). Integrated into DiffSynth-Studio, it provides high-quality text-to-image, image-to-image, and specialized style-transfer capabilities through the `ZImagePipeline` [[diffsynth/pipelines/z_image.py:27-58]]().

## Model Family Overview

The Z-Image ecosystem within DiffSynth-Studio supports several model variants, ranging from high-fidelity base models to ultra-fast distilled versions and specialized control models.

| Model Variant | Description |
|---|---|
| **Z-Image** | The standard high-quality base diffusion model [[docs/en/Model_Details/Z-Image.md:55]](). |
| **Z-Image-Turbo** | A distilled, high-speed version optimized for fast inference (typically 8 steps) [[docs/en/Model_Details/Z-Image.md:57]](). |
| **Z-Image-i2L** | "Image-to-LoRA" variant that extracts styles/content from reference images into LoRA weights [[docs/en/Model_Details/Z-Image.md:56]](). |
| **ControlNet-Union** | Specialized models for structural control (Depth, Inpaint, Tile) based on Z-Image-Turbo [[docs/en/Model_Details/Z-Image.md:58-60]](). |

### System Architecture

The following diagram illustrates the relationship between the high-level pipeline and the underlying code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt & Config"]
        StyleRef["Style Reference Images"]
    end

    subgraph "Code Entity Space (diffsynth/pipelines/z_image.py)"
        Pipeline["ZImagePipeline"]
        Config["ModelConfig"]
        Runner["PipelineUnitRunner"]
        
        subgraph "PipelineUnits"
            Embedder["ZImageUnit_PromptEmbedder"]
            VAE_Enc["ZImageUnit_EditImageEmbedderVAE"]
            I2L_Unit["ZImageUnit_Image2LoRA"]
            CN_Unit["ZImageUnit_PAIControlNet"]
        end
    end

    subgraph "Models (diffsynth/models/)"
        DiT["ZImageDiT"]
        TextEnc["ZImageTextEncoder"]
        VAE["FluxVAEEncoder/Decoder"]
        I2L_Model["ZImageImage2LoRAModel"]
    end

    UserPrompt --> Pipeline
    StyleRef --> Pipeline
    Pipeline --> Config
    Pipeline --> Runner
    Runner --> Embedder
    Runner --> CN_Unit
    
    Embedder --> TextEnc
    CN_Unit --> DiT
    I2L_Unit --> I2L_Model
    VAE_Enc --> VAE
```
**Sources:** [[diffsynth/pipelines/z_image.py:27-58]](), [[docs/en/Model_Details/Z-Image.md:22-45]]()

## Pipeline Capabilities

The `ZImagePipeline` serves as the central orchestrator for Z-Image models. It manages the lifecycle of components including the text encoder, VAE, and the DiT transformer.

*   **VRAM Management:** Supports advanced `vram_config` for CPU offloading, enabling inference on consumer hardware with as little as 8GB VRAM [[docs/en/Model_Details/Z-Image.md:19-34]]().
*   **Image-to-LoRA (i2L):** A unique feature allowing users to encode reference images into a LoRA state dict using the `ZImageImage2LoRAModel` [[diffsynth/pipelines/z_image.py:43]]().
*   **Structural Control:** Integration with `ZImageControlNet` for multi-task structural control via `ZImageUnit_PAIControlNet` [[diffsynth/pipelines/z_image.py:40-54]]().
*   **Scheduler:** Utilizes `FlowMatchScheduler` configured specifically for the "Z-Image" family [[diffsynth/pipelines/z_image.py:34]]().
*   **Multi-Modal Encoding:** Leverages `Siglip2ImageEncoder` and `DINOv3ImageEncoder` for high-fidelity visual conditioning [[diffsynth/pipelines/z_image.py:41-42]]().

For details on the pipeline implementation and inference parameters, see **[ZImagePipeline Architecture](#9.1)**.

**Sources:** [[diffsynth/pipelines/z_image.py:27-165]](), [[docs/en/Model_Details/Z-Image.md:1-65]]()

## Model Architecture

The core of Z-Image is a Diffusion Transformer (DiT). The architecture is designed for unified sequence processing, allowing it to handle both text and image tokens seamlessly using sophisticated modulation techniques.

```mermaid
graph LR
    subgraph "ZImageDiT (diffsynth/models/z_image_dit.py)"
        Input["Noise + Context Tokens"] --> Blocks["ZImageTransformerBlock"]
        Blocks --> Output["Denoised Latents"]
        
        subgraph "Internal Components"
            Mod["adaLN_modulation"]
            Attn["Attention (RoPE)"]
            FFN["FeedForward (SiLU)"]
        end
    end
    
    subgraph "Conditioning (diffsynth/models/)"
        SigLIP["Siglip2ImageEncoder"]
        DINO["DINOv3ImageEncoder"]
        TextEnc["ZImageTextEncoder"]
    end
    
    SigLIP --> Input
    DINO --> Input
    TextEnc --> Input
```
**Sources:** [[diffsynth/models/z_image_dit.py:156-203]](), [[diffsynth/pipelines/z_image.py:35-43]]()

The architecture incorporates `ZImageTransformerBlock` which supports per-token modulation for noisy and clean tokens [[diffsynth/models/z_image_dit.py:207-210]](). It also utilizes advanced visual encoders like `Siglip2ImageEncoder428M` and `DINOv3ImageEncoder` to support complex image conditioning [[diffsynth/pipelines/z_image.py:39-42]]().

For details on the internal block structures and Omni mode, see **[ZImageDiT Model Architecture](#9.2)**.

## Training and Fine-tuning

DiffSynth-Studio provides comprehensive training scripts for the Z-Image family, supporting both full-parameter fine-tuning and LoRA on various hardware including NVIDIA GPUs and Ascend NPUs.

*   **Standard Training:** Full and LoRA training scripts are available for Z-Image and Z-Image-Turbo [[docs/en/Model_Details/Z-Image.md:55-57]]().
*   **NPU Support:** Optimized for Ascend hardware using `torch_npu` and specialized patches applied during pipeline initialization [[diffsynth/pipelines/z_image.py:89-90]]().
*   **Advanced Techniques:** Includes support for **Image-to-LoRA** training and experimental distillation tasks [[docs/zh/Model_Details/Z-Image.md:61-65]]().
*   **Validation:** Automated validation scripts (e.g., `validate_full`, `validate_lora`) allow for testing models immediately after training epochs [[docs/en/Model_Details/Z-Image.md:55-60]]().

For details on training configurations and data preparation, see **[Z-Image Training](#9.3)**.

**Sources:** [[docs/en/Model_Details/Z-Image.md:51-65]](), [[diffsynth/pipelines/z_image.py:8-14]](), [[diffsynth/models/z_image_dit.py:11-12]]()

---

