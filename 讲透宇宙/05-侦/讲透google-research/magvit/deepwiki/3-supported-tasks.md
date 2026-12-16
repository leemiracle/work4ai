<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/magvit · page 3 Supported Tasks · fetched 2026-11-24 -->

# Supported Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [videogvt/configs/maskgvt_bair_config.py](videogvt/configs/maskgvt_bair_config.py)
- [videogvt/configs/maskgvt_bair_multitask_config.py](videogvt/configs/maskgvt_bair_multitask_config.py)

</details>



This page provides a comprehensive overview of the video synthesis tasks supported by the MAGVIT (Masked Generative Video Transformer) system. MAGVIT is designed as a versatile framework capable of handling multiple video generation and manipulation tasks through its transformer-based architecture. For information about the underlying system architecture, see [System Architecture](#2).

## Task Overview

MAGVIT supports three primary task categories:

1. Class-conditional video generation
2. Frame prediction
3. Multi-task video manipulation (including frame interpolation, outpainting, and inpainting)

The system uses a combination of a 3D Vector Quantized (3D-VQ) tokenizer and transformer model to perform these tasks with different configurations based on the specific application.

```mermaid
flowchart TD
    subgraph "MAGVIT Tasks"
        A["Class-conditional Generation"]
        B["Frame Prediction"]
        C["Multi-task Learning"]
        
        C1["Frame Interpolation"]
        C2["Outpainting"]
        C3["Inpainting"]
        
        C --> C1
        C --> C2
        C --> C3
    end
    
    input["Input Data"] --> tokenizer["3D-VQ Tokenizer"]
    tokenizer --> tokens["Discrete Tokens"]
    tokens --> transformer["Transformer Model"]
    transformer --> output["Output Video"]
    
    A -.-> transformer
    B -.-> transformer
    C -.-> transformer
```

Sources: [README.md:28-31](), [videogvt/configs/maskgvt_bair_multitask_config.py:49-61]()

## Class-conditional Video Generation

Class-conditional video generation involves creating videos based on class labels. This task is primarily supported on the UCF-101 dataset, where videos are generated according to specified action categories.

### Implementation Details

- **Input**: Class label (e.g., "playing basketball", "dancing")
- **Output**: Generated video matching the class description
- **Model Variants**: Base (B) and Large (L) models
- **Performance**: FVD scores of 159 (Base) and 76 (Large) on UCF-101

```mermaid
sequenceDiagram
    participant "Class Label" as CL
    participant "Transformer" as TR
    participant "3D-VQ Decoder" as D
    participant "Generated Video" as GV
    
    CL->>TR: Input class ID
    TR->>TR: Generate token sequence
    TR->>D: Pass generated tokens
    D->>GV: Decode to pixel space
```

Sources: [README.md:87-90]()

## Frame Prediction

Frame prediction involves forecasting future frames in a video sequence based on observed frames. This task is supported across multiple datasets: BAIR Robot Pushing, Kinetics-600, and Something-Something-v2.

### Implementation Details

- **Input**: One or more conditioning frames
- **Output**: Predicted future frames
- **Conditioning Mode**: "cond->input" (conditioning frames are fed to the input)
- **Datasets**: 
  - BAIR Robot Pushing (64×64 resolution)
  - Kinetics-600 (128×128 resolution)
  - Something-Something-v2 (128×128 resolution)
- **Model Variants**: Base (B) and Large (L) models

```mermaid
graph TD
    subgraph "Frame Prediction Task"
        direction LR
        A["Input Frames"] --> B["3D-VQ Tokenizer"]
        B --> C["Tokens"]
        C --> D["Transformer"]
        D --> E["Predicted Tokens"]
        E --> F["Decoder"]
        F --> G["Future Frames"]
    end
    
    subgraph "Configuration"
        direction LR
        H["cond_frames: 1"]
        I["cond_latent_frames: 1"]
        J["condition_mode: cond->input"]
        K["weight_mode: mask+refine+recons"]
    end
    
    H -.-> D
    I -.-> D
    J -.-> D
    K -.-> D
```

Sources: [README.md:91-94](), [videogvt/configs/maskgvt_bair_config.py:57-63]()

## Multi-task Learning

A key strength of MAGVIT is its ability to handle multiple video tasks with a unified model. The multi-task learning approach allows a single model to perform various video manipulation tasks, including frame prediction, frame interpolation, outpainting, and inpainting.

### Task Types

The multi-task configuration supports the following tasks:

1. **Frame Prediction**: As described in the previous section
2. **Frame Interpolation**: Generating intermediate frames between existing frames
3. **Outpainting**: Extending the video outside its original boundaries
   - Horizontal outpainting (`outpainting_h`)
   - Vertical outpainting (`outpainting_v`)
   - Central outpainting (`outpainting_c`)
   - Dynamic vertical outpainting (`outpainting_dv`)
4. **Inpainting**: Filling in missing regions within the video
   - Central inpainting (`inpainting_c`)
   - Dynamic central inpainting (`inpainting_dv`)

```mermaid
graph TD
    subgraph "Multi-task MAGVIT"
        direction LR
        A["Input Video"] --> B["3D-VQ Tokenizer"]
        B --> C["Token Sequence"]
        C --> D["Transformer"]
        D --> E["Modified Token Sequence"]
        E --> F["Decoder"]
        F --> G["Output Video"]
        
        subgraph "Task Selection"
            T1["frame_prediction"]
            T2["frame_interpolation"]
            T3["outpainting (4 variants)"]
            T4["inpainting (2 variants)"]
        end
        
        T1 -.-> D
        T2 -.-> D
        T3 -.-> D
        T4 -.-> D
    end
```

Sources: [README.md:95-98](), [videogvt/configs/maskgvt_bair_multitask_config.py:49-77]()

### Frame Interpolation

Frame interpolation involves generating intermediate frames between existing frames in a video sequence. This task is particularly useful for creating smooth slow-motion effects or increasing frame rates.

```mermaid
graph LR
    subgraph "Frame Interpolation"
        F1["Frame 1"] --> T["Transformer"]
        F2["Frame n"] --> T
        T --> O["Interpolated Frames"]
    end
```

Sources: [videogvt/configs/maskgvt_bair_multitask_config.py:63]()

### Outpainting

Outpainting extends the video beyond its original boundaries. MAGVIT supports multiple outpainting variants:

- **Horizontal Outpainting**: Extends the video horizontally
- **Vertical Outpainting**: Extends the video vertically
- **Central Outpainting**: Extends from the center outward
- **Dynamic Vertical Outpainting**: Adaptively extends vertically with constant padding

```mermaid
graph TD
    subgraph "Outpainting Variants"
        direction LR
        I["Input Video Region"] --> M["MAGVIT Transformer"]
        M --> O["Extended Video"]
        
        subgraph "Conditioning Regions"
            OH["rectangle_horizontal"]
            OV["rectangle_vertical"]
            OC["rectangle_central"]
            ODV["dynamic_vertical"]
        end
        
        OH -.-> M
        OV -.-> M
        OC -.-> M
        ODV -.-> M
    end
```

Sources: [videogvt/configs/maskgvt_bair_multitask_config.py:64-73]()

### Inpainting

Inpainting fills in missing or damaged regions within a video. MAGVIT supports:

- **Central Inpainting**: Fills in a central rectangular region
- **Dynamic Central Inpainting**: Fills in adaptively determined central regions

```mermaid
graph TD
    subgraph "Inpainting Process"
        direction LR
        I["Video with Missing Region"] --> M["MAGVIT Transformer"]
        M --> O["Completed Video"]
        
        subgraph "Conditioning Regions"
            IC["rectangle_central"]
            IDV["dynamic_central"]
        end
        
        IC -.-> M
        IDV -.-> M
    end
```

Sources: [videogvt/configs/maskgvt_bair_multitask_config.py:74-77]()

## Dataset-Task Compatibility

The following table shows which tasks are supported on each dataset:

| Dataset | Class-conditional Generation | Frame Prediction | Multi-task Learning |
|---------|:----------------------------:|:----------------:|:-------------------:|
| UCF-101 | ✓ | | |
| BAIR Robot Pushing | | ✓ | ✓ |
| Kinetics-600 | | ✓ | |
| Something-Something-v2 | | ✓ | ✓ |

Sources: [README.md:87-98]()

## Model Performance

Performance metrics for each task and dataset combination:

| Task | Dataset | Model Size | FVD Score |
|------|---------|:----------:|:---------:|
| Class-conditional | UCF-101 | B | 159 |
| Class-conditional | UCF-101 | L | 76 |
| Frame prediction | BAIR Robot Pushing | B | 76 (48) |
| Frame prediction | BAIR Robot Pushing | L | 62 (31) |
| Frame prediction | Kinetics-600 | B | 24.5 |
| Frame prediction | Kinetics-600 | L | 9.9 |
| Multi-task | BAIR Robot Pushing | B | 32.8 |
| Multi-task | BAIR Robot Pushing | L | 22.8 |
| Multi-task | Something-Something-v2 | B | 43.4 |
| Multi-task | Something-Something-v2 | L | 27.3 |

Note: Lower FVD (Fréchet Video Distance) scores indicate better performance.

Sources: [README.md:87-98]()

## Task Configuration System

The MAGVIT system uses a hierarchical configuration system to define task-specific parameters. Each task has its own configuration section in the config files.

```mermaid
graph TD
    subgraph "Task Configuration Hierarchy"
        root["Base Configuration"]
        fp["Frame Prediction Config"]
        fi["Frame Interpolation Config"]
        op["Outpainting Config"]
        ip["Inpainting Config"]
        
        root --> fp
        root --> fi
        root --> op
        root --> ip
        
        op --> oph["Outpainting Horizontal"]
        op --> opv["Outpainting Vertical"]
        op --> opc["Outpainting Central"]
        op --> opdv["Outpainting Dynamic Vertical"]
        
        ip --> ipc["Inpainting Central"]
        ip --> ipdv["Inpainting Dynamic Central"]
    end
```

Sources: [videogvt/configs/maskgvt_bair_config.py:57-63](), [videogvt/configs/maskgvt_bair_multitask_config.py:49-77]()

---

