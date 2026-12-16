<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 6 Qwen-Image Generation · fetched 2026-11-19 -->

# Qwen-Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [diffsynth/models/qwen_image_dit.py](diffsynth/models/qwen_image_dit.py)
- [diffsynth/pipelines/qwen_image.py](diffsynth/pipelines/qwen_image.py)
- [docs/en/Model_Details/Qwen-Image.md](docs/en/Model_Details/Qwen-Image.md)
- [docs/zh/Model_Details/Qwen-Image.md](docs/zh/Model_Details/Qwen-Image.md)
- [examples/flux/README.md](examples/flux/README.md)
- [examples/qwen_image/README.md](examples/qwen_image/README.md)
- [examples/qwen_image/model_inference/FireRed-Image-Edit-1.1.py](examples/qwen_image/model_inference/FireRed-Image-Edit-1.1.py)
- [examples/qwen_image/model_inference_low_vram/FireRed-Image-Edit-1.1.py](examples/qwen_image/model_inference_low_vram/FireRed-Image-Edit-1.1.py)
- [examples/qwen_image/model_training/full/FireRed-Image-Edit-1.1.sh](examples/qwen_image/model_training/full/FireRed-Image-Edit-1.1.sh)
- [examples/qwen_image/model_training/lora/FireRed-Image-Edit-1.1.sh](examples/qwen_image/model_training/lora/FireRed-Image-Edit-1.1.sh)
- [examples/qwen_image/model_training/validate_full/FireRed-Image-Edit-1.1.py](examples/qwen_image/model_training/validate_full/FireRed-Image-Edit-1.1.py)
- [examples/qwen_image/model_training/validate_lora/FireRed-Image-Edit-1.1.py](examples/qwen_image/model_training/validate_lora/FireRed-Image-Edit-1.1.py)

</details>



## Overview

Qwen-Image is a family of image generation models trained and open-sourced by the Alibaba Tongyi Lab Qwen Team [docs/en/Model_Details/Qwen-Image.md:5](). This page provides an overview of the Qwen-Image model family within DiffSynth-Studio, covering the range of capabilities from text-to-image generation to advanced editing, layered composition, and entity-level control.

For detailed information about specific aspects of the Qwen-Image system:
- Pipeline architecture and inference methods: see [QwenImagePipeline Architecture](#6.1)
- Internal DiT model structure: see [QwenImageDiT Model Architecture](#6.2)
- Specific model variants and their unique features: see [Qwen-Image Model Variants](#6.3)
- Training procedures and configuration: see [Qwen-Image Training](#6.4)

Sources: [docs/zh/Model_Details/Qwen-Image.md:1-10](), [docs/en/Model_Details/Qwen-Image.md:1-10]()

## Model Family Overview

The Qwen-Image family includes multiple specialized models that build upon the base architecture, including the recent FireRed series and specialized layered control variants [README.md:47, 74-76]().

```mermaid
graph TB
    Base["Qwen/Qwen-Image<br/>Base text-to-image model"]
    Edit["Qwen/Qwen-Image-Edit<br/>Single image editing"]
    Edit2509["Qwen/Qwen-Image-Edit-2509<br/>Enhanced editing"]
    Edit2511["Qwen/Qwen-Image-Edit-2511<br/>zero_cond_t feature"]
    FireRed10["FireRedTeam/FireRed-Image-Edit-1.0<br/>Community variant"]
    FireRed11["FireRedTeam/FireRed-Image-Edit-1.1<br/>Multi-image editing"]
    Layered["Qwen/Qwen-Image-Layered<br/>Compositional generation"]
    LayeredControl["DiffSynth-Studio/Qwen-Image-Layered-Control<br/>Enhanced layer control"]
    EliGen["DiffSynth-Studio/Qwen-Image-EliGen<br/>Entity-level control"]
    EliGenV2["DiffSynth-Studio/Qwen-Image-EliGen-V2<br/>Enhanced entity control"]
    EliGenPoster["DiffSynth-Studio/Qwen-Image-EliGen-Poster<br/>Poster generation"]
    DistillFull["DiffSynth-Studio/Qwen-Image-Distill-Full<br/>Full model distillation"]
    DistillLoRA["DiffSynth-Studio/Qwen-Image-Distill-LoRA<br/>LoRA distillation"]
    CNNCanny["DiffSynth-Studio/Qwen-Image-Blockwise-ControlNet-Canny<br/>Canny edge control"]
    CNNDepth["DiffSynth-Studio/Qwen-Image-Blockwise-ControlNet-Depth<br/>Depth map control"]
    CNNInpaint["DiffSynth-Studio/Qwen-Image-Blockwise-ControlNet-Inpaint<br/>Inpainting control"]
    InContext["DiffSynth-Studio/Qwen-Image-In-Context-Control-Union<br/>Reference-based control"]
    
    Base --> Edit
    Edit --> Edit2509
    Edit2509 --> Edit2511
    Edit --> FireRed10
    FireRed10 --> FireRed11
    Base --> Layered
    Layered --> LayeredControl
    Base --> EliGen
    EliGen --> EliGenV2
    EliGen --> EliGenPoster
    Base --> DistillFull
    Base --> DistillLoRA
    Base --> CNNCanny
    Base --> CNNDepth
    Base --> CNNInpaint
    Base --> InContext
```

Sources: [docs/zh/Model_Details/Qwen-Image.md:59-77](), [docs/en/Model_Details/Qwen-Image.md:59-77]()

## Core Capabilities

The Qwen-Image family supports multiple generation modes through a unified pipeline defined in `diffsynth/pipelines/qwen_image.py` [diffsynth/pipelines/qwen_image.py:24]():

| Capability | Key Parameter | Description |
|------------|---------------|-------------|
| **Text-to-Image** | `prompt` | Generate images from text descriptions |
| **Image-to-Image** | `input_image`, `denoising_strength` | Modify existing images with varying strength |
| **Image Editing** | `edit_image` | Edit images using Qwen2VL vision-language model |
| **Multi-Image Editing** | `edit_image` (list) | Composite edits from multiple reference images (e.g., FireRed 1.1) |
| **Inpainting** | `inpaint_mask` | Regenerate specific regions with optional blur |
| **Entity Control (EliGen)** | `eligen_entity_prompts`, `eligen_entity_masks` | Per-region prompt control |
| **Layered Generation** | `layer_input_image`, `layer_num` | Compositional multi-layer output |
| **ControlNet** | `blockwise_controlnet_inputs` | Blockwise structural guidance |
| **In-Context control** | `context_image` | Reference-based style or content control |

Sources: [diffsynth/pipelines/qwen_image.py:100-145](), [examples/qwen_image/model_inference_low_vram/FireRed-Image-Edit-1.1.py:35-47]()

## Quick Start Example

The following example demonstrates basic text-to-image generation with VRAM management enabled to run on as little as 8GB VRAM [docs/en/Model_Details/Qwen-Image.md:21]():

```python
from diffsynth.pipelines.qwen_image import QwenImagePipeline, ModelConfig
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

pipe = QwenImagePipeline.from_pretrained(
    torch_dtype=torch.bfloat16,
    device="cuda",
    model_configs=[
        ModelConfig(model_id="Qwen/Qwen-Image", origin_file_pattern="transformer/diffusion_pytorch_model*.safetensors", **vram_config),
        ModelConfig(model_id="Qwen/Qwen-Image", origin_file_pattern="text_encoder/model*.safetensors", **vram_config),
        ModelConfig(model_id="Qwen/Qwen-Image", origin_file_pattern="vae/diffusion_pytorch_model.safetensors", **vram_config),
    ],
    tokenizer_config=ModelConfig(model_id="Qwen/Qwen-Image", origin_file_pattern="tokenizer/"),
    vram_limit=torch.cuda.mem_get_info("cuda")[1] / (1024 ** 3) - 0.5,
)

prompt = "精致肖像，水下少女，蓝裙飘逸，发丝轻扬，光影透澈，气泡环绕，面容恬静，细节精致，梦幻唯美。"
image = pipe(prompt, seed=0, num_inference_steps=40)
image.save("output.jpg")
```

Sources: [docs/en/Model_Details/Qwen-Image.md:23-51](), [diffsynth/pipelines/qwen_image.py:63-96]()

## Pipeline Architecture

The `QwenImagePipeline` class orchestrates the complete generation workflow through modular units [diffsynth/pipelines/qwen_image.py:46-57]():

```mermaid
graph TB
    subgraph "QwenImagePipeline Class"
        Init["__init__() [diffsynth/pipelines/qwen_image.py:26]"]
        FromPretrained["from_pretrained() [diffsynth/pipelines/qwen_image.py:63]"]
        Call["__call__() [diffsynth/pipelines/qwen_image.py:100]"]
    end
    
    subgraph "Core Models"
        TextEncoder["QwenImageTextEncoder [diffsynth/models/qwen_image_text_encoder.py]"]
        DiT["QwenImageDiT [diffsynth/models/qwen_image_dit.py]"]
        VAE["QwenImageVAE [diffsynth/models/qwen_image_vae.py]"]
        ControlNet["QwenImageBlockWiseControlNet [diffsynth/models/qwen_image_controlnet.py]"]
        Processor["Qwen2VLProcessor [transformers]"]
    end
    
    subgraph "Pipeline Units"
        U1["QwenImageUnit_ShapeChecker"]
        U2["QwenImageUnit_NoiseInitializer"]
        U3["QwenImageUnit_InputImageEmbedder"]
        U4["QwenImageUnit_Inpaint"]
        U5["QwenImageUnit_EditImageEmbedder"]
        U6["QwenImageUnit_LayerInputImageEmbedder"]
        U7["QwenImageUnit_ContextImageEmbedder"]
        U8["QwenImageUnit_PromptEmbedder"]
        U9["QwenImageUnit_EntityControl"]
        U10["QwenImageUnit_BlockwiseControlNet"]
    end
    
    subgraph "Scheduler"
        FlowMatch["FlowMatchScheduler('Qwen-Image') [diffsynth/pipelines/qwen_image.py:33]"]
    end
    
    Init --> FlowMatch
    Init --> U1
    Init --> U2
    Init --> U3
    Init --> U4
    Init --> U5
    Init --> U6
    Init --> U7
    Init --> U8
    Init --> U9
    Init --> U10
    
    FromPretrained --> TextEncoder
    FromPretrained --> DiT
    FromPretrained --> VAE
    FromPretrained --> ControlNet
    FromPretrained --> Processor
    
    Call --> U1
    Call --> FlowMatch
```

Sources: [diffsynth/pipelines/qwen_image.py:24-59](), [diffsynth/pipelines/qwen_image.py:62-95]()

## Component Relationships

The following diagram maps high-level capabilities to their code implementations and associated model classes:

```mermaid
graph TB
    subgraph "Natural Language & Logic"
        T2I["Text-to-Image Generation"]
        Edit["Image Editing (Qwen-Image-Edit)"]
        EliGen["Entity-Level Control (EliGen)"]
        CN["Structural Control (ControlNet)"]
    end
    
    subgraph "Code Entity Space (Pipelines & Models)"
        Pipe["QwenImagePipeline [diffsynth/pipelines/qwen_image.py]"]
        DiT_Model["QwenImageDiT [diffsynth/models/qwen_image_dit.py]"]
        Text_Enc["QwenImageTextEncoder [diffsynth/models/qwen_image_text_encoder.py]"]
        VAE_Model["QwenImageVAE [diffsynth/models/qwen_image_vae.py]"]
        CN_Model["QwenImageBlockWiseControlNet [diffsynth/models/qwen_image_controlnet.py]"]
    end
    
    subgraph "Training Logic"
        TrainMod["QwenImageTrainingModule [examples/qwen_image/model_training/train.py]"]
        Loss["FlowMatchSFTLoss [diffsynth/diffusion]"]
    end
    
    T2I --> Pipe
    Edit --> Text_Enc
    EliGen --> DiT_Model
    CN --> CN_Model
    
    Pipe --> DiT_Model
    Pipe --> Text_Enc
    Pipe --> VAE_Model
    
    TrainMod --> Pipe
    TrainMod --> Loss
```

Sources: [diffsynth/pipelines/qwen_image.py:24-59](), [diffsynth/models/qwen_image_dit.py:1-5]()

## Model-Specific Features

Different Qwen-Image variants have unique capabilities integrated into the pipeline:

### Image Editing Models
Edit models (e.g., `Qwen-Image-Edit`, `FireRed-Image-Edit-1.1`) utilize vision-language processing for complex instruction-based changes.
- **Multi-Image Input**: `FireRed-Image-Edit-1.1` is specifically a multi-image editing model, requiring input as a list [examples/qwen_image/model_inference_low_vram/FireRed-Image-Edit-1.1.py:35-38]().
- **Conditioning**: Parameters like `edit_rope_interpolation` and `zero_cond_t` (for the 2511 variant) provide fine-grained control over the editing process [diffsynth/pipelines/qwen_image.py:131-133]().

### Control and Composition
- **Entity Control (EliGen)**: Provides precise layout control via `eligen_entity_prompts` and `eligen_entity_masks` [diffsynth/pipelines/qwen_image.py:125-126]().
- **Layered Generation**: Supports splitting or generating images in layers using `layer_input_image` and `layer_num` [diffsynth/pipelines/qwen_image.py:135-136]().
- **Blockwise ControlNet**: Injects structural guidance through `blockwise_controlnet_inputs` using `QwenImageBlockWiseControlNet` [diffsynth/pipelines/qwen_image.py:37, 123]().

Sources: [diffsynth/pipelines/qwen_image.py:100-145](), [examples/qwen_image/model_inference_low_vram/FireRed-Image-Edit-1.1.py:24-47]()

---

