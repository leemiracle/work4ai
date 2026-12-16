<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 8 FLUX.2 Image Generation · fetched 2026-11-19 -->

# FLUX.2 Image Generation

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



This page documents the FLUX.2 image generation pipeline and its improvements over FLUX.1. FLUX.2 introduces support for dual text encoders (Mistral 3 Small and Qwen3), multi-image editing capabilities, and advanced inference optimization through Spectral Evolution Search (SES).

For FLUX.1 image generation, see [FLUX Image Generation](#7). For architectural details of the Flux2DiT model, see [Flux2ImagePipeline Architecture](#8.1). For SES inference optimization, see [SES Inference Optimization](#8.2).

## Overview and Key Capabilities

FLUX.2 extends the FLUX.1 architecture with several advanced features:

| Feature | Description |
|---------|-------------|
| **Dual Text Encoders** | Support for both Mistral 3 Small and Qwen3 text encoders with multi-layer hidden state extraction |
| **Edit Image Processing** | Multi-image conditioning for image editing tasks with automatic resizing |
| **Context Images** | Support for reference images that guide generation |
| **Embedded Guidance** | Built-in guidance parameter for classifier-free guidance |
| **SES Optimization** | Spectral Evolution Search for improved inference-time quality |
| **Dynamic Shift** | Adaptive timestep shifting based on image resolution |

Sources: [diffsynth/pipelines/flux2_image.py:1-46](), [docs/en/Model_Details/FLUX2.md:1-102]()

## Flux2ImagePipeline Architecture

### Pipeline Initialization and Components

The `Flux2ImagePipeline` class is the primary interface for generating images with FLUX.2 models. It orchestrates the interaction between text encoders, the DiT model, and the VAE.

Title: Flux2ImagePipeline Component Map
```mermaid
graph TB
    subgraph "Flux2ImagePipeline_Initialization"
        Init["Flux2ImagePipeline.from_pretrained"]
        
        BasePipe["BasePipeline<br/>parent_class"]
        Scheduler["FlowMatchScheduler<br/>'FLUX.2'"]
        
        TE1["text_encoder<br/>Flux2TextEncoder<br/>Mistral_3_Small"]
        TE2["text_encoder_qwen3<br/>ZImageTextEncoder<br/>Qwen3"]
        DiT["dit<br/>Flux2DiT"]
        VAE["vae<br/>Flux2VAE"]
        TOK["tokenizer<br/>AutoTokenizer"]
    end
    
    subgraph "Pipeline_Units"
        U1["Flux2Unit_ShapeChecker"]
        U2["Flux2Unit_PromptEmbedder"]
        U3["Flux2Unit_Qwen3PromptEmbedder"]
        U4["Flux2Unit_NoiseInitializer"]
        U5["Flux2Unit_InputImageEmbedder"]
        U6["Flux2Unit_EditImageEmbedder"]
        U7["Flux2Unit_ImageIDs"]
    end
    
    Init --> BasePipe
    Init --> Scheduler
    Init --> TE1
    Init --> TE2
    Init --> DiT
    Init --> VAE
    Init --> TOK
    
    Init --> U1
    Init --> U2
    Init --> U3
    Init --> U4
    Init --> U5
    Init --> U6
    Init --> U7
```

**Pipeline Component Initialization**

The `Flux2ImagePipeline` class [diffsynth/pipelines/flux2_image.py:21]() inherits from `BasePipeline` and initializes the following components:

- **Scheduler**: `FlowMatchScheduler` configured with "FLUX.2" profile [diffsynth/pipelines/flux2_image.py:28]().
- **Text Encoders**: Supports `Flux2TextEncoder` (Mistral 3 Small) [diffsynth/pipelines/flux2_image.py:29]() and `ZImageTextEncoder` (Qwen3) [diffsynth/pipelines/flux2_image.py:30]().
- **DiT Model**: `Flux2DiT` handles the denoising process [diffsynth/pipelines/flux2_image.py:31]().
- **VAE**: `Flux2VAE` manages latent space transformations [diffsynth/pipelines/flux2_image.py:32]().
- **Pipeline Units**: A sequence of units (e.g., `Flux2Unit_PromptEmbedder`, `Flux2Unit_EditImageEmbedder`) that process inputs before the denoising loop [diffsynth/pipelines/flux2_image.py:35-44]().

Sources: [diffsynth/pipelines/flux2_image.py:21-46](), [docs/en/Model_Details/FLUX2.md:77-97]()

### Loading Pretrained Models

The `from_pretrained` method [diffsynth/pipelines/flux2_image.py:50]() handles component loading and optionally configures the VRAM management system.

```python
# Example: Loading FLUX.2-dev with VRAM management
from diffsynth.pipelines.flux2_image import Flux2ImagePipeline, ModelConfig
import torch

vram_config = {
    "offload_dtype": "disk",
    "offload_device": "disk",
    "onload_dtype": torch.float8_e4m3fn,
    "onload_device": "cpu",
    "preparing_dtype": torch.float8_e4m3fn,
    "preparing_device": "cuda",
    "computation_dtype": torch.bfloat16,
    "computation_device": "cuda",
}

pipe = Flux2ImagePipeline.from_pretrained(
    torch_dtype=torch.bfloat16,
    device="cuda",
    model_configs=[
        ModelConfig(model_id="black-forest-labs/FLUX.2-dev", origin_file_pattern="text_encoder/*.safetensors", **vram_config),
        ModelConfig(model_id="black-forest-labs/FLUX.2-dev", origin_file_pattern="transformer/*.safetensors", **vram_config),
        ModelConfig(model_id="black-forest-labs/FLUX.2-dev", origin_file_pattern="vae/diffusion_pytorch_model.safetensors"),
    ],
    tokenizer_config=ModelConfig(model_id="black-forest-labs/FLUX.2-dev", origin_file_pattern="tokenizer/"),
)
```

Sources: [diffsynth/pipelines/flux2_image.py:50-72](), [docs/en/Model_Details/FLUX2.md:30-58]()

## Dual Text Encoder System

FLUX.2 supports two distinct text encoders, allowing for more nuanced prompt understanding.

### Mistral 3 Small Encoder

The `Flux2Unit_PromptEmbedder` [diffsynth/pipelines/flux2_image.py:175]() manages the Mistral 3 Small processing.

Title: Mistral 3 Small Text Encoding Flow
```mermaid
graph LR
    subgraph "Mistral_3_Small_Encoding"
        Prompt["User Prompt"]
        SysMsg["System Message"]
        
        Format["format_text_input<br/>Remove [IMG] tokens"]
        Apply["tokenizer.apply_chat_template<br/>max_length: 512"]
        
        Forward["text_encoder forward<br/>output_hidden_states: True"]
        
        Stack["Stack layers<br/>10, 20, 30"]
        
        TextIDs["prepare_text_ids<br/>Cartesian product"]
    end
    
    Prompt --> Format
    SysMsg --> Format
    Format --> Apply
    Apply --> Forward
    Forward --> Stack
    Stack --> TextIDs
```

**Processing Pipeline**:
1. **Formatting**: `format_text_input` removes `[IMG]` tokens to prevent Pixtral validation issues [diffsynth/pipelines/flux2_image.py:186-202]().
2. **Chat Template**: Uses `tokenizer.apply_chat_template` with a system message [diffsynth/pipelines/flux2_image.py:207]().
3. **Hidden State Extraction**: Extracts and stacks hidden states from layers 10, 20, and 30 [diffsynth/pipelines/flux2_image.py:223-228]().

Sources: [diffsynth/pipelines/flux2_image.py:175-300]()

### Qwen3 Encoder

The `Flux2Unit_Qwen3PromptEmbedder` [diffsynth/pipelines/flux2_image.py:301]() handles the Qwen3 text encoder (implemented via `ZImageTextEncoder`), which extracts hidden states from layers 9, 18, and 27 [diffsynth/pipelines/flux2_image.py:346-351]().

Sources: [diffsynth/pipelines/flux2_image.py:301-427](), [diffsynth/models/z_image_text_encoder.py:1-50]()

## Edit Image Processing

FLUX.2 supports image-to-image and multi-image editing via the `edit_image` parameter in the `__call__` method [diffsynth/pipelines/flux2_image.py:87]().

**Edit Image Processing Details**:
- **Automatic Resizing**: If `edit_image_auto_resize` is enabled, images are scaled to fit a target area while maintaining aspect ratio [diffsynth/pipelines/flux2_image.py:476-486]().
- **Latent Concatenation**: Edit images are encoded via VAE and concatenated along the sequence dimension [diffsynth/pipelines/flux2_image.py:513-524]().
- **4D Position IDs**: The pipeline generates position IDs for the concatenated latents, with each image in the sequence offset by 10 units in the time dimension to maintain spatial/temporal separation [diffsynth/pipelines/flux2_image.py:530-534]().

Sources: [diffsynth/pipelines/flux2_image.py:468-534](), [docs/en/Model_Details/FLUX2.md:86-87]()

## Pipeline Units

The `Flux2ImagePipeline` uses a series of `PipelineUnit` objects to modularize the generation flow:

| Unit | Role |
|------|------|
| `Flux2Unit_ShapeChecker` | Validates height/width as multiples of 16 [diffsynth/pipelines/flux2_image.py:163](). |
| `Flux2Unit_PromptEmbedder` | Mistral 3 Small text encoding [diffsynth/pipelines/flux2_image.py:175](). |
| `Flux2Unit_Qwen3PromptEmbedder` | Qwen3 text encoding [diffsynth/pipelines/flux2_image.py:301](). |
| `Flux2Unit_NoiseInitializer` | Generates initial latent noise [diffsynth/pipelines/flux2_noise.py:1](). |
| `Flux2Unit_InputImageEmbedder` | VAE encoding for img2img [diffsynth/pipelines/flux2_image.py:447](). |
| `Flux2Unit_EditImageEmbedder` | Multi-image latent processing for editing [diffsynth/pipelines/flux2_image.py:468](). |
| `Flux2Unit_ImageIDs` | Generation of 4D RoPE position IDs [diffsynth/pipelines/flux2_image.py:537](). |
| `Flux2Unit_Inpaint` | Handles masking for inpainting tasks [diffsynth/pipelines/flux2_image.py:560](). |

Sources: [diffsynth/pipelines/flux2_image.py:35-44](), [diffsynth/pipelines/flux2_image.py:163-560]()

## SES Inference Optimization

Spectral Evolution Search (SES) is an optimization technique integrated with the FLUX.2 pipeline to improve generation quality. It utilizes wavelet decomposition and cross-entropy methods to search for optimal noise patterns in the frequency domain.

For detailed implementation, see [SES Inference Optimization](#8.2).

Sources: [docs/en/Model_Details/FLUX2.md:1-102](), [docs/en/Research_Tutorial/inference_time_scaling.md:1-141]()

## Model Variants and Training

The FLUX.2 family includes several variants supported for both inference and training (Full and LoRA):

| Model ID | Parameters | Type |
|----------|------------|------|
| `FLUX.2-dev` | ~12B | Developer/Base [docs/en/Model_Details/FLUX2.md:9]() |
| `FLUX.2-klein-9B` | 9B | Optimized [docs/en/Model_Details/FLUX2.md:11]() |
| `FLUX.2-klein-4B` | 4B | Lightweight [docs/en/Model_Details/FLUX2.md:10]() |

Training is supported via unified scripts using `FlowMatchSFTLoss` or `DirectDistillLoss` in the training framework.

Sources: [docs/en/Model_Details/FLUX2.md:60-68](), [diffsynth/pipelines/flux2_image.py:1-46]()

---

