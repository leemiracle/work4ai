<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/sam2 · page 4 Building and Loading Models · fetched 2026-11-19 -->

# Building and Loading Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sam2/build_sam.py](sam2/build_sam.py)

</details>



This document provides detailed instructions for constructing and loading SAM2 models for both image and video segmentation tasks. It covers various model configurations, methods for loading models from local files or Hugging Face, and specialized build functions for different use cases.

For information about the core architecture of SAM2 models, see [Core Architecture](#3). For details on using the models for specific segmentation tasks, see [Using SAM2 for Image Segmentation](#5) and [Using SAM2 for Video Segmentation](#6).

## Model Variants

SAM2 is available in several sizes and versions, providing a trade-off between performance, speed, and resource requirements.

### Available Model Configurations

The latest SAM 2.1 models include:

| Model | Size (M) | Speed (FPS) | SA-V test (J&F) | MOSE val (J&F) | LVOS v2 (J&F) |
|:-----:|:--------:|:------------:|:---------------:|:--------------:|:-------------:|
| sam2.1_hiera_tiny | 38.9 | 91.2 | 76.5 | 71.8 | 77.3 |
| sam2.1_hiera_small | 46 | 84.8 | 76.6 | 73.5 | 78.3 |
| sam2.1_hiera_base_plus | 80.8 | 64.1 | 78.2 | 73.7 | 78.2 |
| sam2.1_hiera_large | 224.4 | 39.5 | 79.5 | 74.6 | 80.6 |

Previous SAM 2.0 models are also available in the same size configurations with slightly different performance metrics.

Sources: [README.md:162-182]()

## Model Building Process

SAM2 provides several functions for building models, with a flexible configuration system based on Hydra.

### Model Building Flow

```mermaid
flowchart TD
    subgraph "User Interface"
        A["User Code"] --> B{"Loading Method"}
        B -->|"Local Files"| C["Local File Loading"]
        B -->|"Hugging Face"| D["Hugging Face Loading"]
    end
    
    subgraph "Builder Functions"
        C -->|"Image Segmentation"| E["build_sam2()"]
        C -->|"Video Segmentation"| F["build_sam2_video_predictor()"]
        
        D -->|"Image Segmentation"| G["build_sam2_hf()"]
        D -->|"Video Segmentation"| H["build_sam2_video_predictor_hf()"]
        
        G --> E
        H --> F
    end
    
    subgraph "Configuration & Instantiation"
        E --> I["Parse Config (Hydra)"]
        F --> J["Parse Config with Overrides"]
        
        I --> K["Instantiate Model"]
        J --> L["Instantiate Video Predictor"]
        
        M["Config File (.yaml)"] --> I
        M --> J
        N["Checkpoint File (.pt)"] --> O["Load State Dict"]
        
        K --> O
        L --> O
    end
    
    subgraph "Model Types"
        O --> P["SAM2Base Model"]
        O --> Q["SAM2VideoPredictor"]
        O --> R["SAM2VideoPredictorVOS"]
    end
```

Sources: [build_sam.py:71-141](), [README.md:57-123]()

## Loading Models from Local Files

To load a model from local files, you need both a configuration file and a checkpoint file. 

### Image Segmentation Models

```python
import torch
from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor

checkpoint = "./checkpoints/sam2.1_hiera_large.pt"
model_cfg = "configs/sam2.1/sam2.1_hiera_l.yaml"
predictor = SAM2ImagePredictor(build_sam2(model_cfg, checkpoint))

with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
    predictor.set_image(<your_image>)
    masks, _, _ = predictor.predict(<input_prompts>)
```

### Video Segmentation Models

```python
import torch
from sam2.build_sam import build_sam2_video_predictor

checkpoint = "./checkpoints/sam2.1_hiera_large.pt"
model_cfg = "configs/sam2.1/sam2.1_hiera_l.yaml"
predictor = build_sam2_video_predictor(model_cfg, checkpoint)

with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
    state = predictor.init_state(<your_video>)
    
    # Add prompts and get immediate output on the same frame
    frame_idx, object_ids, masks = predictor.add_new_points_or_box(state, <your_prompts>)
    
    # Propagate to track objects throughout the video
    for frame_idx, object_ids, masks in predictor.propagate_in_video(state):
        # Process frames
        pass
```

Sources: [README.md:86-123](), [build_sam.py:71-97](), [build_sam.py:100-141]()

## Loading Models from Hugging Face

SAM2 supports loading models directly from Hugging Face Hub, which simplifies the process by automatically downloading the correct configuration and checkpoint files.

### Available Hugging Face Models

```mermaid
flowchart TD
    subgraph "Hugging Face Model IDs"
        HF["Hugging Face Hub"] --> SAM2["SAM 2.0 Models"]
        HF --> SAM21["SAM 2.1 Models"]
        
        SAM2 --> T2["facebook/sam2-hiera-tiny"]
        SAM2 --> S2["facebook/sam2-hiera-small"]
        SAM2 --> BP2["facebook/sam2-hiera-base-plus"]
        SAM2 --> L2["facebook/sam2-hiera-large"]
        
        SAM21 --> T21["facebook/sam2.1-hiera-tiny"]
        SAM21 --> S21["facebook/sam2.1-hiera-small"]
        SAM21 --> BP21["facebook/sam2.1-hiera-base-plus"]
        SAM21 --> L21["facebook/sam2.1-hiera-large"]
    end
    
    subgraph "Model Files"
        T2 --> CFT2["sam2_hiera_t.yaml"]
        T2 --> CKT2["sam2_hiera_tiny.pt"]
        
        S2 --> CFS2["sam2_hiera_s.yaml"]
        S2 --> CKS2["sam2_hiera_small.pt"]
        
        BP2 --> CFBP2["sam2_hiera_b+.yaml"]
        BP2 --> CKBP2["sam2_hiera_base_plus.pt"]
        
        L2 --> CFL2["sam2_hiera_l.yaml"]
        L2 --> CKL2["sam2_hiera_large.pt"]
        
        T21 --> CFT21["sam2.1_hiera_t.yaml"]
        T21 --> CKT21["sam2.1_hiera_tiny.pt"]
        
        S21 --> CFS21["sam2.1_hiera_s.yaml"]
        S21 --> CKS21["sam2.1_hiera_small.pt"]
        
        BP21 --> CFBP21["sam2.1_hiera_b+.yaml"]
        BP21 --> CKBP21["sam2.1_hiera_base_plus.pt"]
        
        L21 --> CFL21["sam2.1_hiera_l.yaml"]
        L21 --> CKL21["sam2.1_hiera_large.pt"]
    end
```

Sources: [build_sam.py:35-68]()

### Image Segmentation Example

```python
import torch
from sam2.sam2_image_predictor import SAM2ImagePredictor

predictor = SAM2ImagePredictor.from_pretrained("facebook/sam2.1-hiera-large")

with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
    predictor.set_image(<your_image>)
    masks, _, _ = predictor.predict(<input_prompts>)
```

### Video Segmentation Example

```python
import torch
from sam2.sam2_video_predictor import SAM2VideoPredictor

predictor = SAM2VideoPredictor.from_pretrained("facebook/sam2.1-hiera-large")

with torch.inference_mode(), torch.autocast("cuda", dtype=torch.bfloat16):
    state = predictor.init_state(<your_video>)
    
    # Add prompts and get immediate output
    frame_idx, object_ids, masks = predictor.add_new_points_or_box(state, <your_prompts>)
    
    # Propagate through video
    for frame_idx, object_ids, masks in predictor.propagate_in_video(state):
        # Process frames
        pass
```

Sources: [README.md:124-158](), [build_sam.py:144-161]()

## Model Builder Configuration

The build functions accept various parameters to customize model behavior and performance characteristics.

### Core Builder Functions and Parameters

```mermaid
classDiagram
    class build_sam2 {
        +config_file: str
        +ckpt_path: str = None
        +device: str = "cuda"
        +mode: str = "eval"
        +hydra_overrides_extra: list = []
        +apply_postprocessing: bool = True
        +kwargs: dict
    }
    
    class build_sam2_video_predictor {
        +config_file: str
        +ckpt_path: str = None
        +device: str = "cuda"
        +mode: str = "eval"
        +hydra_overrides_extra: list = []
        +apply_postprocessing: bool = True
        +vos_optimized: bool = False
        +kwargs: dict
    }
    
    class build_sam2_hf {
        +model_id: str
        +device: str = "cuda"
        +mode: str = "eval"
        +hydra_overrides_extra: list = []
        +apply_postprocessing: bool = True
        +kwargs: dict
    }
    
    class build_sam2_video_predictor_hf {
        +model_id: str
        +device: str = "cuda"
        +mode: str = "eval"
        +hydra_overrides_extra: list = []
        +apply_postprocessing: bool = True
        +vos_optimized: bool = False
        +kwargs: dict
    }
    
    build_sam2_hf ..> build_sam2: calls
    build_sam2_video_predictor_hf ..> build_sam2_video_predictor: calls
```

Sources: [build_sam.py:71-161]()

### Important Parameters

- **config_file**: Path to the model configuration file
- **ckpt_path**: Path to the model checkpoint file
- **device**: Device to load the model on ("cuda" or "cpu")
- **mode**: Model mode ("eval" or "train")
- **hydra_overrides_extra**: Additional configuration overrides for Hydra
- **apply_postprocessing**: Whether to apply postprocessing to improve mask quality
- **vos_optimized**: (Only for video) Whether to use the optimized video object segmentation variant

### Postprocessing Configuration

When `apply_postprocessing=True`, the following optimizations are applied:

For all models:
- Dynamic multimask via stability
- Stability delta of 0.05
- Stability threshold of 0.98

For video models, additional optimizations:
- Binarization of masks from points for memory encoding
- Small hole filling up to area of 8

Sources: [build_sam.py:81-88](), [build_sam.py:119-130]()

## Optimized Video Segmentation

For video tasks requiring higher performance, SAM2 provides a specialized optimized video predictor.

### Using the Optimized Video Predictor

```python
predictor = build_sam2_video_predictor(
    config_file="configs/sam2.1/sam2.1_hiera_l.yaml",
    ckpt_path="checkpoints/sam2.1_hiera_large.pt",
    vos_optimized=True  # Enable optimized video processing
)
```

This optimization uses `torch.compile` to accelerate the entire model, which can significantly improve processing speed for video object segmentation (VOS).

Sources: [README.md:17-21](), [build_sam.py:113-117]()

## Internal Model Loading Process

The diagram below illustrates the internal process for loading a SAM2 model:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Builder as "Builder Function"
    participant Hydra as "Hydra Config System"
    participant Model as "Model Class"
    participant Checkpoint as "Checkpoint Loader"
    
    User->>Builder: Call build_sam2() or build_sam2_video_predictor()
    Builder->>Hydra: compose(config_name=config_file)
    Hydra->>Hydra: Parse config
    Hydra->>Hydra: Apply overrides
    Hydra->>Hydra: OmegaConf.resolve()
    Hydra->>Model: instantiate(cfg.model)
    Builder->>Checkpoint: _load_checkpoint(model, ckpt_path)
    Checkpoint->>Checkpoint: torch.load(ckpt_path)
    Checkpoint->>Model: model.load_state_dict(sd)
    Model->>Builder: Return loaded model
    Builder->>Builder: model.to(device)
    Builder->>Builder: model.eval() if mode=="eval"
    Builder->>User: Return ready-to-use model
```

Sources: [build_sam.py:71-97](), [build_sam.py:164-174]()

## Summary

This document has covered:

1. The available SAM2 model variants, their sizes, and performance characteristics
2. Different methods for building and loading models (local files and Hugging Face)
3. Configuration options and parameters for customizing model behavior
4. Optimized model variants for video segmentation tasks
5. The internal process of model loading and initialization

For information on how to use the loaded models for image segmentation tasks, see [Using SAM2 for Image Segmentation](#5). For video segmentation tasks, see [Using SAM2 for Video Segmentation](#6).

---

