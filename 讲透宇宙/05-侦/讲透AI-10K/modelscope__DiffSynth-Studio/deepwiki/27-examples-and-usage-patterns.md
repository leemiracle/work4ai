<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/DiffSynth-Studio · page 27 Examples and Usage Patterns · fetched 2026-11-19 -->

# Examples and Usage Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [diffsynth/models/qwen_image_dit.py](diffsynth/models/qwen_image_dit.py)
- [diffsynth/models/wan_video_dit.py](diffsynth/models/wan_video_dit.py)
- [diffsynth/pipelines/qwen_image.py](diffsynth/pipelines/qwen_image.py)
- [diffsynth/pipelines/wan_video.py](diffsynth/pipelines/wan_video.py)
- [diffsynth/utils/xfuser/__init__.py](diffsynth/utils/xfuser/__init__.py)
- [diffsynth/utils/xfuser/xdit_context_parallel.py](diffsynth/utils/xfuser/xdit_context_parallel.py)
- [examples/flux/README.md](examples/flux/README.md)
- [examples/qwen_image/README.md](examples/qwen_image/README.md)
- [examples/wanvideo/README.md](examples/wanvideo/README.md)

</details>



This document provides practical examples and usage patterns for common tasks in DiffSynth-Studio. It demonstrates the general workflow for both inference and training across different model families, highlighting the unified API design that makes it easy to work with various models.

For detailed model-specific examples:
- **Image Generation Examples**: Cover text-to-image, image-to-image, inpainting, editing, and multi-image editing examples across Qwen-Image, FLUX, Z-Image, Anima, ERNIE-Image, JoyAI-Image, HiDream-O1, Ideogram 4, and Krea-2. For details, see [Image Generation Examples](#27.1).
- **Video Generation Examples**: Cover text-to-video, image-to-video, audio-to-video, and speech-to-video examples for LTX-2, WAN, and MOVA. For details, see [Video Generation Examples](#27.2).
- **Music Generation Examples**: Cover ACE-Step text-to-music, cover task, repaint task, turbo and XL variants, and training examples. For details, see [Music Generation Examples](#27.3).
- **Training Examples**: Provide complete training examples: full training, LoRA training, validation scripts, and shell script templates. For details, see [Training Examples](#27.4).

For detailed model documentation, refer to the respective model sections:
- Qwen-Image models: [Qwen-Image Generation](#6)
- FLUX models: [FLUX Image Generation](#7)
- Z-Image models: [Z-Image Generation](#9)
- ACE-Step music models: [ACE-Step Music Generation](#16)
- LTX-2 audio-video models: [LTX-2 Audio-Video Generation](#17)
- WAN video models: [WAN Video Generation](#18)

## Example Code Organization

All example code is located in the `examples/` directory, organized by model family. Each model family follows a consistent structure for inference and training scripts.

```text
examples/
├── qwen_image/
├── flux/
├── zimage/
├── anima/
├── ernie_image/
├── joyai_image/
├── hidream_o1_image/
├── ideogram4/
├── krea2/
├── ltx2/
├── wanvideo/
│   ├── model_inference/              # Standard inference examples
│   ├── model_inference_low_vram/     # Low VRAM optimized examples
│   ├── model_training/               # Training examples
│   │   ├── full/                     # Full model training scripts
│   │   ├── lora/                     # LoRA training scripts
│   │   ├── validate_full/            # Validation after full training
│   │   └── validate_lora/            # Validation after LoRA training
├── mova/
└── ace_step/
```

**Sources:** [README.md:37-86](), [examples/wanvideo/README.md:1-4]()

## General Inference Pattern

All pipelines in DiffSynth-Studio follow a unified inference pattern, regardless of the model family. This pattern consists of four main steps: loading components via `ModelConfig`, setting up VRAM management, executing the `__call__` method, and processing the output.

### Inference Workflow

The following diagram bridges the natural language requirements to the specific code entities used in the inference process.

Title: Inference Logic Flow
```mermaid
graph TB
    subgraph "1. Pipeline Initialization"
        A["BasePipeline.from_pretrained()"]
        A1["ModelConfig list"]
        A2["tokenizer_config"]
        A3["vram_limit"]
        A1 --> A
        A2 --> A
        A3 --> A
    end
    
    subgraph "2. VRAM Configuration"
        B["vram_config dict"]
        B1["offload_dtype"]
        B2["offload_device"]
        B3["computation_dtype"]
        B4["computation_device"]
        B1 --> B
        B2 --> B
        B3 --> B
        B4 --> B
    end
    
    subgraph "3. Pipeline Execution"
        C["WanVideoPipeline.__call__() / QwenImagePipeline.__call__()"]
        C1["prompt"]
        C2["height / width / num_frames"]
        C3["seed"]
        C4["tiled (FastTileWorker)"]
        C1 --> C
        C2 --> C
        C3 --> C
        C4 --> C
    end
    
    subgraph "4. Output Processing"
        D["save_video() / save_image()"]
    end
    
    A --> C
    B --> A
    C --> D
```

**Sources:** [diffsynth/pipelines/wan_video.py:32-145](), [diffsynth/pipelines/qwen_image.py:24-145]()

### VRAM Management Configuration

The framework provides a four-stage VRAM management system. For examples, the typical configuration patterns used in inference scripts allow models to run on consumer-grade hardware by moving model weights layer-by-layer between CPU and GPU.

| Memory Level | Configuration | Use Case |
|--------------|---------------|----------|
| **Standard VRAM** | `offload_device="cpu"`, `computation_device="cuda"` | Models offload to RAM when not in use |
| **Ultra Low VRAM** | `offload_device="disk"`, `computation_device="cuda"` | Models offload to Disk to save RAM/VRAM |

Common VRAM config template used in `WanVideoPipeline` and other large pipelines:
```python
vram_config = {
    "offload_dtype": "disk",
    "offload_device": "disk",
    "onload_dtype": torch.bfloat16,
    "onload_device": "cpu",
    "preparing_dtype": torch.bfloat16,
    "preparing_device": "cuda",
    "computation_dtype": torch.bfloat16,
    "computation_device": "cuda",
}
```

**Sources:** [README.md:50-52](), [diffsynth/pipelines/wan_video.py:120-145]()

## Common Inference Tasks

### Task-to-Pipeline Mapping

| Task | Pipeline Class | Key Features |
|------|----------------|--------------|
| **Text-to-Video** | `WanVideoPipeline` | WAN 2.1 support, USP support [diffsynth/pipelines/wan_video.py:32-88]() |
| **Image-to-Video** | `WanVideoPipeline` | Image embedding via `WanImageEncoder` [diffsynth/pipelines/wan_video.py:62-63]() |
| **Audio-Video** | `LTX2AudioVideoPipeline` | Joint generation with retake [README.md:74-83]() |
| **Text-to-Music** | `AceStepPipeline` | Cover, Repaint, and XL variants [README.md:63-64]() |
| **High-Res Image** | `FluxImagePipeline` | Advanced conditioning, LoRA support [README.md:87-88]() |
| **Multi-modal Edit** | `QwenImagePipeline` | Entity control (EliGen), Layered control [diffsynth/pipelines/qwen_image.py:124-136]() |

## General Training Pattern

DiffSynth-Studio provides a unified training framework. The training pattern is consistent across all model families, utilizing `DiffusionTrainingModule` as the base.

### Training Code Entity Mapping

Title: Training System Architecture
```mermaid
graph LR
    subgraph "Data Layer"
        D1["UnifiedDataset"]
        D2["metadata.csv"]
        D3["Data Operators (LoadImage, ImageCropAndResize)"]
        D2 --> D1
        D3 --> D1
    end
    
    subgraph "Model Layer"
        M1["DiffusionTrainingModule"]
        M2["ModelConfig"]
        M3["LoRA (GeneralLoRALoader)"]
        M2 --> M1
        M3 --> M1
    end
    
    subgraph "Execution Layer"
        T1["Accelerate (Distributed Training)"]
        T2["FlowMatchSFTLoss / DirectDistillLoss"]
        T1 --> T2
    end
    
    D1 --> M1
    M1 --> T1
```

**Sources:** [README.md:50-52](), [diffsynth/pipelines/wan_video.py:53-81]()

### Training Task Types

The framework supports different training tasks through shell scripts. A key feature is **CPU Offload Training**, which enables LoRA training of large models on consumer-grade GPUs by moving weights layer-by-layer.

| Task | Purpose | Script Location Example |
|------|---------|-------------------------|
| **Full Training** | Train all parameters | `examples/wanvideo/model_training/full/*.sh` |
| **LoRA Training** | Parameter-efficient fine-tuning | `examples/wanvideo/model_training/lora/*.sh` |
| **Validation** | Post-training quality check | `examples/wanvideo/model_training/validate_lora/*.py` |
| **Offload Training** | Low-VRAM training via `--enable_model_cpu_offload` | Supported across all models [README.md:50-52]() |

**Sources:** [README.md:50-52](), [README.md:84-85]()

## Next Steps

For specific examples:
- **Image Generation Examples**: Proceed to [Image Generation Examples](#27.1) for Qwen-Image, FLUX, Z-Image, Anima, ERNIE-Image, JoyAI-Image, HiDream-O1, Ideogram 4, and Krea-2.
- **Video Generation Examples**: Proceed to [Video Generation Examples](#27.2) for WAN, LTX-2, and MOVA.
- **Music Generation Examples**: Proceed to [Music Generation Examples](#27.3) for ACE-Step.
- **Training Examples**: Proceed to [Training Examples](#27.4) for full and LoRA training templates.

---

