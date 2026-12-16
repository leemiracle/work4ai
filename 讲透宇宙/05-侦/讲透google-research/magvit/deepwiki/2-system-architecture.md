<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/magvit · page 2 System Architecture · fetched 2026-11-24 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [videogvt/configs/maskgvt_bair_config.py](videogvt/configs/maskgvt_bair_config.py)
- [videogvt/configs/maskgvt_bair_multitask_config.py](videogvt/configs/maskgvt_bair_multitask_config.py)

</details>



This document provides a technical overview of the MAGVIT (Masked Generative Video Transformer) system architecture. It describes the core components of the system, their interactions, and the overall system design. For specific details about the 3D-VQ Tokenizer, see [3D-VQ Tokenizer](#2.1). For information about the Transformer models, see [Transformer Models](#2.2).

## Core Architecture

MAGVIT is built around two primary components that work together to enable various video generation and prediction tasks:

1. **3D-VQ Tokenizer**: Converts video frames into discrete tokens through 3D vector quantization
2. **Transformer Model**: Processes these tokens to generate new video sequences

```mermaid
flowchart TD
    subgraph "MAGVIT System Architecture"
        A["Input Video"] --> B["3D-VQ Tokenizer"]
        B --> C["Discrete Tokens"]
        C --> D["Transformer Model"]
        D --> E["Generated Token Sequence"]
        E --> F["Output Video"]
        G["Optional Class Label"] -.-> D
        H["Optional Conditioning Frames"] -.-> B
    end
```

The architecture is flexible enough to support various input types depending on the task, including class labels for conditional generation and conditioning frames for prediction tasks.

Sources: [README.md:30-31]()

## Tokenization Process

The tokenization process transforms raw video data into a sequence of discrete tokens that can be efficiently processed by the transformer model:

```mermaid
flowchart LR
    subgraph "3D-VQ Tokenization"
        A["Input Video<br>(16 frames)"] --> B["Spatial Resolution<br>(64x64/128x128)"]
        B --> C["3D-VQ Tokenizer"]
        C --> D["Temporal Compression (4x)"]
        D --> E["Spatial Compression (16x16)"]
        E --> F["Discrete Tokens"]
        G["Codebook<br>(size: 1024)"] --> F
    end
```

Key specifications of the tokenization process:
- Input: 16 video frames at resolution of 64x64 (BAIR) or 128x128 (UCF-101, Kinetics-600, Something-Something-v2)
- Output: Compressed token representation (temporal: 4x, spatial: 16x16)
- Codebook size: 1024 possible token values

Sources: [README.md:72-81]()

## Model Variants

MAGVIT provides models in two sizes across multiple datasets:

| Model Size | Description |
|------------|-------------|
| Base (B)   | Smaller model with fewer parameters |
| Large (L)  | Larger model with more parameters and better performance |

Each model must be used with its corresponding tokenizer of the same dataset and size:

```mermaid
flowchart TD
    subgraph "Model Variants"
        VQB["3D-VQ Tokenizer<br>Base Model"] --> TRB["Transformer<br>Base Model"]
        VQL["3D-VQ Tokenizer<br>Large Model"] --> TRL["Transformer<br>Large Model"]
    end
    
    subgraph "Dataset-Specific Pairs"
        B1["BAIR Robot<br>Base/Large"]
        U1["UCF-101<br>Base/Large"]
        K1["Kinetics-600<br>Base/Large"]
        S1["Something-Something-v2<br>Base/Large"]
    end
```

Sources: [README.md:86-98]()

## Task Support Architecture

MAGVIT supports multiple video generation and prediction tasks through a unified architecture:

```mermaid
flowchart TD
    subgraph "Task-Specific Architectures"
        ClassGen["Class-Conditional Generation"]
        FramePred["Frame Prediction"]
        MultiTask["Multi-task Learning"]
    end
    
    subgraph "Multi-task Capabilities"
        FP["Frame Prediction"]
        FI["Frame Interpolation"]
        OP["Outpainting"]
        IP["Inpainting"]
    end
    
    MultiTask --> FP
    MultiTask --> FI
    MultiTask --> OP
    MultiTask --> IP
```

### Class-Conditional Generation
For this task, the model generates videos based on class labels:
- Used primarily with UCF-101 dataset
- Transformer takes class label as input to guide generation

### Frame Prediction
For predicting future frames based on past frames:
- Configuration controls number of conditioning frames
- Supported across BAIR, Kinetics-600, and Something-Something-v2 datasets

### Multi-task Learning
MAGVIT's multi-task capability allows a single model to perform various video tasks:
- Frame prediction
- Frame interpolation
- Outpainting (multiple variants: horizontal, vertical, central, dynamic vertical)
- Inpainting (central and dynamic central)

Sources: [videogvt/configs/maskgvt_bair_multitask_config.py:49-77](), [videogvt/configs/maskgvt_bair_config.py:58-63]()

## Configuration System

MAGVIT uses a flexible configuration system to define model and training parameters:

```mermaid
graph TD
    subgraph "Configuration Hierarchy"
        Base["Base Configurations"]
        Dataset["Dataset-Specific Configs"]
        Tasks["Task-Specific Configs"]
        ModelSize["Model Size Configs<br>(Base/Large)"]
        
        Base --> Dataset
        Dataset --> Tasks
        Tasks --> ModelSize
    end
```

Configuration files specify:
- Dataset parameters (image size, frame rate, number of frames)
- Model parameters (tokenizer and transformer settings)
- Task parameters (conditioning frames, mask regions, etc.)
- Training parameters (learning rate, batch size, etc.)

For example, the BAIR Robot Pushing dataset configuration specifies:
- Image size: 64x64
- Frame rate: 10
- 16 frames per clip
- Various task-specific settings for frame prediction

Sources: [videogvt/configs/maskgvt_bair_config.py:31-103](), [videogvt/configs/maskgvt_bair_multitask_config.py:28-92]()

## Component Interaction

The flow of data between MAGVIT's components during different operations:

```mermaid
sequenceDiagram
    participant I as "Input (Video/Class)"
    participant VQ as "3D-VQ Tokenizer"
    participant TR as "Transformer"
    participant O as "Output Video"
    
    alt Frame Prediction
        I->>VQ: Input frames
        VQ->>TR: Tokenized frames
        TR->>TR: Generate future tokens
        TR->>O: Decoded future frames
    else Class-Conditional Generation
        I->>TR: Class label
        TR->>TR: Generate tokens
        TR->>O: Decoded video frames
    else Multi-task Processing
        I->>VQ: Input video/frames
        VQ->>TR: Tokenized content
        TR->>TR: Process according to task
        TR->>O: Decoded video output
    end
```

This interaction pattern showcases the flexibility of the architecture in handling different video generation and prediction tasks with the same core components.

Sources: [README.md:86-98]()

## System Integration with Datasets

MAGVIT is designed to work with several datasets, each with specific model configurations:

| Dataset | Resolution | Model Sizes | Supported Tasks |
|---------|------------|-------------|-----------------|
| BAIR Robot Pushing | 64x64 | B, L | Frame prediction, Multi-task |
| UCF-101 | 128x128 | B, L | Class-conditional generation |
| Kinetics-600 | 128x128 | B, L | Frame prediction |
| Something-Something-v2 | 128x128 | B, L | Multi-task |

Sources: [README.md:72-98]()

---

