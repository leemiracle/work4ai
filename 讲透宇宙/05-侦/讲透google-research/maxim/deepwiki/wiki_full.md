# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



MAXIM (Multi-Axis MLP for Image Processing) is an image processing framework designed to perform a variety of restoration and enhancement tasks including denoising, deblurring, deraining, dehazing, and enhancement. This document provides an introduction to the MAXIM architecture, its key components, supported tasks, and basic usage information.

For detailed installation instructions, see [Installation and Setup](#2). For specifics on individual image processing tasks, see [Image Processing Tasks](#3).

Sources: [README.md:20-33]()

## System Architecture

MAXIM employs a Multi-Axis MLP architecture built on a UNet-like structure with specialized components for image processing tasks. The architecture processes images through encoder-decoder blocks with skip connections and cross-gating mechanisms.

### High-Level Architecture Overview

```mermaid
graph TD
    subgraph "MAXIM Architecture"
        Input["Input Image"] --> Encoder["Encoder Blocks"]
        Encoder --> Bottleneck["Bottleneck"]
        Bottleneck --> Decoder["Decoder Blocks"]
        Encoder -- "Skip Connections" --> CrossGating["Cross-Gating Block"]
        CrossGating --> Decoder
        Decoder --> Output["Output Image"]
    end

    subgraph "Core Components"
        MultiAxisMLP["Multi-Axis MLP Block"] --> GridGMLP["Grid gMLP Layer"]
        MultiAxisMLP --> BlockGMLP["Block gMLP Layer"]
        CrossGating2["Cross-Gating Block"] --> FeatureFusion["Feature Fusion"]
    end
```

Sources: [README.md:62-64]()

### Image Processing Pipeline

The following diagram illustrates the standard processing pipeline for an input image in MAXIM:

```mermaid
flowchart LR
    Input["Input Image"] --> Preprocess["Preprocessing"]
    Preprocess --> Model["MAXIM Model"]
    Model --> Postprocess["Postprocessing"]
    Postprocess --> Output["Enhanced Output"]

    subgraph "Preprocessing"
        Pad1["Make dimensions even"]
        Pad2["Pad to multiple of 64"]
        BatchFormat["Add batch dimension"]
    end

    subgraph "MAXIM Model"
        MaximBlock["Multi-Axis MLP Blocks"]
        SkipConnections["Skip Connections"]
        CrossGating["Cross-Gating"]
    end

    subgraph "Postprocessing"
        RemovePad["Remove padding"]
        ClipValues["Clip values to 0-1 range"]
    end
```

Sources: [README.md:62-64]()

## Model Variants

MAXIM offers two main model variants with different parameter counts and computational requirements:

| Model Variant | Parameters | FLOPs | Primary Use Cases |
|---------------|------------|-------|------------------|
| MAXIM-2S      | 14.1M      | 216G  | Deraining, Dehazing, Enhancement |
| MAXIM-3S      | 22.2M      | 339G  | Denoising, Deblurring |

Each variant is optimized for specific image processing tasks while maintaining the same architectural principles.

Sources: [README.md:85-99]()

## Supported Tasks and Datasets

MAXIM supports five main image processing tasks, each with specific datasets and performance metrics:

```mermaid
graph TD
    MAXIM["MAXIM Framework"] --> Denoising["Denoising<br>(SIDD, DND)"]
    MAXIM --> Deblurring["Deblurring<br>(GoPro, HIDE, REDS, RealBlur)"]
    MAXIM --> Deraining["Deraining<br>(Rain13k, Raindrop)"]
    MAXIM --> Dehazing["Dehazing<br>(RESIDE-Indoor, RESIDE-Outdoor)"]
    MAXIM --> Enhancement["Enhancement<br>(LOL, FiveK)"]

    subgraph "Task Performance Metrics"
        Metrics["PSNR, SSIM"]
    end
```

### Performance Summary

| Task | Dataset | PSNR | SSIM | Model Used |
|------|---------|------|------|------------|
| Denoising | SIDD | 39.96 | 0.960 | MAXIM-3S |
| Denoising | DND  | 39.84 | 0.954 | MAXIM-3S |
| Deblurring | GoPro | 32.86 | 0.961 | MAXIM-3S |
| Deblurring | RealBlur-R | 39.45 | 0.962 | MAXIM-3S |
| Deraining | Rain13k | 33.24 | 0.933 | MAXIM-2S |
| Dehazing | RESIDE-Indoor | 38.11 | 0.991 | MAXIM-2S |
| Enhancement | LOL | 23.43 | 0.863 | MAXIM-2S |

Sources: [README.md:85-99]()

## Usage Overview

MAXIM provides multiple interfaces for using the pre-trained models:

```mermaid
flowchart TD
    subgraph "MAXIM Usage Options"
        CLI["Command Line Interface<br>run_eval.py"] --> RunModel["Run pre-trained models"]
        API["Python API<br>predict.py"] --> Integration["Integration with applications"]
        Demo["Interactive Demos"] --> Colab["Colab Notebook"]
        Demo --> Replicate["Replicate Web Demo"]
        Demo --> HFSpaces["Hugging Face Spaces"]
    end

    subgraph "Example CLI Command"
        Example["python3 maxim/run_eval.py --task Denoising --ckpt_path ${CKPT_PATH} --input_dir input --output_dir output"]
    end
```

### Basic Usage Example

To run image processing on a sample image:

1. Download the appropriate checkpoint for your task
2. Use the run_eval.py script with the appropriate parameters:

```
python3 maxim/run_eval.py --task [Task] --ckpt_path [CHECKPOINT_PATH] \
  --input_dir [INPUT_DIRECTORY] --output_dir [OUTPUT_DIRECTORY] --has_target=False
```

Replace `[Task]` with one of: Denoising, Deblurring, Deraining, Dehazing, or Enhancement.

Sources: [README.md:103-171]()

## Available Implementations

MAXIM is available in multiple implementations:

1. Official implementation (this repository)
2. PyTorch implementation: maxim-pytorch
3. TensorFlow port: maxim-tf
4. Web demos via Hugging Face Spaces and Replicate

For using specific implementations or deployment options, see [Deployment Options](#4.4).

Sources: [README.md:35-49]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [maxim/models/maxim.py](maxim/models/maxim.py)
- [maxim/predict.py](maxim/predict.py)

</details>



This document describes the system architecture of MAXIM (Multi-Axis MLP for Image Processing), a neural network framework designed for various image processing tasks. It covers the core components, their interactions, and the overall system design. For information about specific model variants, see [Model Variants](#1.2).

## Overview

MAXIM is a UNet-like architecture that uses Multi-Axis MLP blocks for image processing tasks such as denoising, deblurring, deraining, dehazing, and enhancement. The system combines a multi-stage, multi-scale design with novel Multi-Axis gated MLP blocks for efficient and effective image processing.

```mermaid
flowchart TD
    subgraph "MAXIM System Architecture"
        Input["Input Image"] --> Preprocessing["Preprocessing"]
        Preprocessing --> MAXIMModel["MAXIM Model"]
        MAXIMModel --> Postprocessing["Postprocessing"]
        Postprocessing --> Output["Enhanced Output Image"]

        subgraph "MAXIM Model"
            direction LR
            CoreArch["UNet-like Architecture"] --> |"Contains"| MAB["Multi-Axis MLP Blocks"]
            CoreArch --> |"Contains"| CGB["Cross-Gating Blocks"]
            CoreArch --> |"Contains"| SAM["Supervised Attention Module"]
        end
    end
```

Sources: [README.md:62-64](), [maxim/models/maxim.py:15-16]()

## Key Components

### Multi-Axis MLP Architecture

The core of MAXIM is the Multi-Axis MLP architecture, which consists of several specialized components working together:

```mermaid
classDiagram
    class MAXIM {
        +features: int
        +depth: int
        +num_stages: int
        +__call__(x, train): outputs
    }
    
    class UNetEncoderBlock {
        +features: int
        +block_size: Sequence[int]
        +grid_size: Sequence[int]
        +__call__(x, skip, enc, dec, deterministic): x, bridge
    }
    
    class UNetDecoderBlock {
        +features: int
        +block_size: Sequence[int]
        +grid_size: Sequence[int]
        +__call__(x, bridge, deterministic): x
    }
    
    class BottleneckBlock {
        +features: int
        +block_size: Sequence[int]
        +grid_size: Sequence[int]
        +__call__(x, deterministic): x
    }
    
    class CrossGatingBlock {
        +features: int
        +block_size: Sequence[int]
        +grid_size: Sequence[int]
        +__call__(x, y, deterministic): x, y
    }
    
    class ResidualSplitHeadMultiAxisGmlpLayer {
        +block_size: Sequence[int]
        +grid_size: Sequence[int]
        +__call__(x, deterministic): x
    }
    
    MAXIM --> UNetEncoderBlock: contains
    MAXIM --> UNetDecoderBlock: contains
    MAXIM --> BottleneckBlock: contains
    MAXIM --> CrossGatingBlock: contains
    UNetEncoderBlock --> ResidualSplitHeadMultiAxisGmlpLayer: uses
    BottleneckBlock --> ResidualSplitHeadMultiAxisGmlpLayer: uses
    UNetDecoderBlock --> UNetEncoderBlock: uses
    CrossGatingBlock --> GetSpatialGatingWeights: uses
    ResidualSplitHeadMultiAxisGmlpLayer --> GridGmlpLayer: contains
    ResidualSplitHeadMultiAxisGmlpLayer --> BlockGmlpLayer: contains
```

Sources: [maxim/models/maxim.py:605-677](), [maxim/models/maxim.py:225-267]()

### Core Model Structure

The MAXIM model follows a UNet-like architecture with encoder-decoder structure and skip connections, but with specialized MLP blocks for feature processing:

```mermaid
flowchart TB
    Input["Input Image"] --> Encoder1["Encoder Block 1"]
    Encoder1 --> Encoder2["Encoder Block 2"]
    Encoder2 --> Encoder3["Encoder Block 3"]
    Encoder3 --> Bottleneck["Bottleneck Blocks"]
    Bottleneck --> Decoder3["Decoder Block 3"]
    Decoder3 --> Decoder2["Decoder Block 2"]
    Decoder2 --> Decoder1["Decoder Block 1"]
    Decoder1 --> Output["Output Image"]
    
    Encoder1 --"Skip Connection"--> CGB1["Cross-Gating Block 1"]
    Encoder2 --"Skip Connection"--> CGB2["Cross-Gating Block 2"]
    Encoder3 --"Skip Connection"--> CGB3["Cross-Gating Block 3"]
    
    CGB1 --> Decoder1
    CGB2 --> Decoder2
    CGB3 --> Decoder3
    
    subgraph "Multi-Axis MLP Block"
        MAB[("Multi-Axis MLP")]
        GMAB["GridGmlpLayer (Global Mixing)"]
        BMAB["BlockGmlpLayer (Local Mixing)"]
        MAB --> GMAB
        MAB --> BMAB
    end
```

Sources: [maxim/models/maxim.py:605-677](), [maxim/models/maxim.py:342-407](), [maxim/models/maxim.py:409-443]()

## Multi-Stage Processing

MAXIM implements a multi-stage processing approach where the output from one stage feeds into the next, allowing for progressive refinement of the image:

```mermaid
flowchart LR
    Input["Input Image"] --> Stage1["Stage 1 Processing"]
    Stage1 --> SAM1["Supervised Attention Module"]
    SAM1 --> Out1["Intermediate Output"]
    SAM1 --> Stage2["Stage 2 Processing"]
    Stage2 --> SAM2["Supervised Attention Module"]
    SAM2 --> Out2["Intermediate Output"]
    SAM2 --> Stage3["Stage 3 Processing"]
    Stage3 --> Out3["Final Output"]
```

Sources: [maxim/models/maxim.py:562-602](), [maxim/models/maxim.py:685-876]()

## Multi-Axis MLP Blocks

The core innovation of MAXIM is the Multi-Axis MLP block, which combines two types of gated MLP layers:

1. **GridGmlpLayer**: Processes features globally across the grid
2. **BlockGmlpLayer**: Processes features locally within each block

This dual-processing approach allows the model to capture both global and local information efficiently.

```mermaid
flowchart TD
    Input["Input Features"] --> Split["Split Features"]
    Split --> GridPath["Grid Path"]
    Split --> BlockPath["Block Path"]
    
    subgraph "GridGmlpLayer (Global Mixing)"
        GridPath --> BlockImages1["Block Images"]
        BlockImages1 --> LayerNorm1["Layer Normalization"]
        LayerNorm1 --> DenseProj1["Dense Projection"]
        DenseProj1 --> GeLU1["GeLU Activation"]
        GeLU1 --> GridGating["Grid Gating Unit"]
        GridGating --> DenseOut1["Dense Output"]
        DenseOut1 --> UnblockImages1["Unblock Images"]
    end
    
    subgraph "BlockGmlpLayer (Local Mixing)"
        BlockPath --> BlockImages2["Block Images"]
        BlockImages2 --> LayerNorm2["Layer Normalization"]
        LayerNorm2 --> DenseProj2["Dense Projection"]
        DenseProj2 --> GeLU2["GeLU Activation"]
        GeLU2 --> BlockGating["Block Gating Unit"]
        BlockGating --> DenseOut2["Dense Output"]
        DenseOut2 --> UnblockImages2["Unblock Images"]
    end
    
    UnblockImages1 --> Concat["Concatenate Features"]
    UnblockImages2 --> Concat
    Concat --> OutputProj["Output Projection"]
    OutputProj --> Output["Output Features"]
```

Sources: [maxim/models/maxim.py:152-176](), [maxim/models/maxim.py:198-222](), [maxim/models/maxim.py:225-267]()

## Cross-Gating Mechanism

The Cross-Gating mechanism allows for feature modulation between two sources of information (for example, between encoder and decoder paths):

```mermaid
flowchart LR
    X["Features X"] --> XNorm["Layer Norm X"]
    XNorm --> XProj["Dense Projection X"]
    XProj --> XGeLU["GeLU Activation X"]
    XGeLU --> GetGatingX["Get Spatial Gating Weights X"]
    
    Y["Features Y"] --> YNorm["Layer Norm Y"]
    YNorm --> YProj["Dense Projection Y"]
    YProj --> YGeLU["GeLU Activation Y"]
    YGeLU --> GetGatingY["Get Spatial Gating Weights Y"]
    
    GetGatingX --> |"GX"| GateY["Gate Y using X"]
    GetGatingY --> |"GY"| GateX["Gate X using Y"]
    
    Y --> GateY
    X --> GateX
    
    GateY --> YOut["Y Output"]
    GateX --> Combine["Combine Signals"]
    YOut --> Combine
    
    Combine --> XOut["X Output"]
```

Sources: [maxim/models/maxim.py:499-559](), [maxim/models/maxim.py:446-496]()

## Inference Pipeline

The inference pipeline consists of preprocessing, model application, and postprocessing steps:

```mermaid
flowchart TD
    Input["Input Image"] --> Preprocess["Preprocessing"]
    
    subgraph "Preprocessing"
        MakeEven["Make Shape Even"]
        ModPadding["Pad to Multiple of 64"]
        ExpandDims["Add Batch Dimension"]
        MakeEven --> ModPadding
        ModPadding --> ExpandDims
    end
    
    Preprocess --> ModelInference["Model Inference"]
    
    ModelInference --> Postprocess["Postprocessing"]
    
    subgraph "Postprocessing"
        ExtractOutput["Extract Last Scale Output"]
        RemovePadding["Remove Padding"]
        ClipValues["Clip Values to 0-1 Range"]
        ExtractOutput --> RemovePadding
        RemovePadding --> ClipValues
    end
    
    Postprocess --> Output["Enhanced Output Image"]
```

Sources: [maxim/predict.py:112-146]()

## Model Configuration

MAXIM offers different model configurations through its factory function, with variants optimized for different tasks:

| Variant | Features | Depth | Stages | Parameters | FLOPs |
|---------|----------|-------|--------|------------|-------|
| S-1     | 32       | 3     | 1      | 6.1M       | 93G   |
| S-2     | 32       | 3     | 2      | 13.4M      | 207G  |
| S-3     | 32       | 3     | 3      | 20.6M      | 320G  |
| M-1     | 64       | 3     | 1      | 19.4M      | 308G  |
| M-2     | 64       | 3     | 2      | 40.8M      | 675G  |
| M-3     | 64       | 3     | 3      | 62.3M      | 1042G |

These variants are selected based on the specific image processing task, with MAXIM-3S (equivalent to M-2) used for denoising and deblurring tasks, and MAXIM-2S (equivalent to S-3) used for deraining, dehazing, and enhancement tasks.

Sources: [maxim/models/maxim.py:880-974](), [README.md:85-99]()

## Task-Specific Model Deployment

The system provides easy access to task-specific models through a unified prediction interface:

```mermaid
flowchart TD
    InputImage["Input Image"] --> PredictAPI["predict.py API"]
    
    PredictAPI --> TaskSelection["Task Selection"]
    
    TaskSelection --> Denoising["Denoising Model"]
    TaskSelection --> DeblurGoPro["Deblurring (GoPro) Model"]
    TaskSelection --> DeblurREDS["Deblurring (REDS) Model"]
    TaskSelection --> DeblurRealBlurR["Deblurring (RealBlur_R) Model"]
    TaskSelection --> DeblurRealBlurJ["Deblurring (RealBlur_J) Model"]
    TaskSelection --> DerainingStreak["Deraining (Rain streak) Model"]
    TaskSelection --> DerainingDrop["Deraining (Rain drop) Model"]
    TaskSelection --> DehazingIndoor["Dehazing (Indoor) Model"]
    TaskSelection --> DehazingOutdoor["Dehazing (Outdoor) Model"]
    TaskSelection --> EnhancementLowLight["Enhancement (Low-light) Model"]
    TaskSelection --> EnhancementRetouching["Enhancement (Retouching) Model"]
    
    Denoising --> ModelInference["Apply Selected Model"]
    DeblurGoPro --> ModelInference
    DeblurREDS --> ModelInference
    DeblurRealBlurR --> ModelInference
    DeblurRealBlurJ --> ModelInference
    DerainingStreak --> ModelInference
    DerainingDrop --> ModelInference
    DehazingIndoor --> ModelInference
    DehazingOutdoor --> ModelInference
    EnhancementLowLight --> ModelInference
    EnhancementRetouching --> ModelInference
    
    ModelInference --> OutputImage["Enhanced Output Image"]
```

Sources: [maxim/predict.py:41-148]()

In summary, the MAXIM architecture combines a UNet-like structure with innovative Multi-Axis MLP blocks and a Cross-Gating mechanism to effectively handle various image processing tasks. The system allows for flexible configuration through different model variants and provides a unified interface for task-specific model deployment.

---

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [maxim/models/maxim.py](maxim/models/maxim.py)

</details>



This page describes the different model variants available in the MAXIM (Multi-Axis MLP for Image Processing) framework. MAXIM offers several model configurations with different parameter counts and computational requirements, allowing users to choose the appropriate variant based on their specific image processing task and resource constraints.

For information about the overall system architecture, see [System Architecture](#1.1).

## MAXIM Model Variant Taxonomy

MAXIM provides two primary model variant families with different configurations:

```mermaid
flowchart TD
    MAXIM["MAXIM Model Variants"] --> ProductionVariants["Production Variants"]
    MAXIM --> ExperimentalVariants["Experimental Variants"]
    
    ProductionVariants --> MAXIM2S["MAXIM-2S 
    (14.1M params, 216G FLOPs)"]
    ProductionVariants --> MAXIM3S["MAXIM-3S
    (22.2M params, 339G FLOPs)"]
    
    ExperimentalVariants --> SVariants["S-Series (Smaller)"]
    ExperimentalVariants --> MVariants["M-Series (Medium)"]
    
    SVariants --> S1["S-1 
    (6.1M params, 93G FLOPs)"]
    SVariants --> S2["S-2
    (13.4M params, 207G FLOPs)"]
    SVariants --> S3["S-3
    (20.6M params, 320G FLOPs)"]
    
    MVariants --> M1["M-1
    (19.4M params, 308G FLOPs)"]
    MVariants --> M2["M-2
    (40.8M params, 675G FLOPs)"]
    MVariants --> M3["M-3
    (62.3M params, 1042G FLOPs)"]
```

Sources: [README.md:85-99](), [maxim/models/maxim.py:880-974]()

## Production Model Variants

The two main production variants used in the MAXIM paper and provided with pre-trained checkpoints are MAXIM-2S and MAXIM-3S. These variants are optimized for different image processing tasks based on their capacity and computational requirements.

| Variant | Parameters | FLOPs | Primary Tasks |
|---------|------------|-------|---------------|
| MAXIM-2S | 14.1M | 216G | Deraining, Dehazing, Enhancement |
| MAXIM-3S | 22.2M | 339G | Denoising, Deblurring |

### Task-Specific Applications

```mermaid
flowchart LR
    MAXIM2S["MAXIM-2S
    14.1M params
    216G FLOPs"] --> Deraining["Deraining
    Rain13k & Raindrop"]
    
    MAXIM2S --> Dehazing["Dehazing
    RESIDE-Indoor & RESIDE-Outdoor"]
    
    MAXIM2S --> Enhancement["Enhancement
    LOL & FiveK"]
    
    MAXIM3S["MAXIM-3S
    22.2M params
    339G FLOPs"] --> Denoising["Denoising
    SIDD & DND"]
    
    MAXIM3S --> Deblurring["Deblurring
    GoPro, HIDE, REDS, RealBlur"]
```

Sources: [README.md:85-99]()

## Experimental Model Variants

In addition to the main production variants, MAXIM includes experimental model configurations referred to as the S-series (Smaller) and M-series (Medium) with varying depths and stages.

### S-Series Variants

The S-series models use a base feature dimension of 32 channels:

| Variant | Features | Depth | Stages | Groups | Parameters | FLOPs |
|---------|----------|-------|--------|--------|------------|-------|
| S-1 | 32 | 3 | 1 | 2 | 6.1M | 93G |
| S-2 | 32 | 3 | 2 | 2 | 13.4M | 207G |
| S-3 | 32 | 3 | 3 | 2 | 20.6M | 320G |

### M-Series Variants

The M-series models use a base feature dimension of 64 channels:

| Variant | Features | Depth | Stages | Groups | Parameters | FLOPs |
|---------|----------|-------|--------|--------|------------|-------|
| M-1 | 64 | 3 | 1 | 2 | 19.4M | 308G |
| M-2 | 64 | 3 | 2 | 2 | 40.8M | 675G |
| M-3 | 64 | 3 | 3 | 2 | 62.3M | 1042G |

Sources: [maxim/models/maxim.py:880-974]()

## Key Configuration Parameters

The following parameters distinguish the different MAXIM variants:

```mermaid
classDiagram
    class MAXIM {
        +features: Base channel dimension
        +depth: Number of downsampling levels
        +num_stages: Number of model stages
        +num_groups: Blocks per stage
        +num_bottleneck_blocks: Bottleneck blocks count
        +block_gmlp_factor: Block gMLP projection factor
        +grid_gmlp_factor: Grid gMLP projection factor
        +input_proj_factor: Input projection factor
        +channels_reduction: Channel reduction factor
    }
    
    class MAXIMVariant {
        +S-Series: features=32
        +M-Series: features=64
        +StageNumbers: 1, 2, or 3
    }
    
    MAXIM <|-- MAXIMVariant
```

Sources: [maxim/models/maxim.py:606-666](), [maxim/models/maxim.py:880-974]()

## Architecture Impact of Variant Parameters

The key parameters that differentiate variants primarily affect model capacity and computational complexity:

1. **features**: Base channel dimension - higher values increase capacity but also computation
2. **depth**: Controls the number of downsampling levels in the UNet-like architecture
3. **num_stages**: Defines how many processing stages the model has - more stages means higher quality but more computation
4. **num_groups**: Number of processing blocks per stage

### Parameter Scaling Relationship

```mermaid
graph LR
    subgraph "Parameter Impact"
        Features["features
        (base channels)"] -- "quadratic impact" --> ModelSize["Model Size & Computation"]
        NumStages["num_stages
        (processing stages)"] -- "linear impact" --> ModelSize
        Depth["depth
        (downsampling levels)"] -- "exponential impact" --> ModelSize
    end
```

Sources: [maxim/models/maxim.py:606-666](), [maxim/models/maxim.py:880-974]()

## Variant Selection Guidelines

The appropriate model variant should be selected based on:

1. **Task complexity**: More complex tasks (like deblurring) benefit from larger variants
2. **Resource constraints**: Consider available memory and computational power
3. **Input image resolution**: Higher resolutions may require more efficient variants
4. **Quality requirements**: Higher quality typically requires larger models

### Recommended Variants by Task

| Image Processing Task | Recommended Variant | Rationale |
|-----------------------|---------------------|-----------|
| Denoising | MAXIM-3S | Complex noise patterns require larger model capacity |
| Deblurring | MAXIM-3S | Motion blur correction needs deeper features |
| Deraining | MAXIM-2S | Structured rain patterns can be handled with moderate capacity |
| Dehazing | MAXIM-2S | Global atmospheric effects need moderate capacity |
| Enhancement | MAXIM-2S | Color/exposure adjustments work well with moderate capacity |

Sources: [README.md:85-99]()

## How to Use Different Model Variants

You can specify the desired model variant when creating a MAXIM model using the `Model()` factory function. The function accepts a `variant` parameter that determines the model configuration.

For the experimental variants (S-1, S-2, S-3, M-1, M-2, M-3), use:

```python
from maxim.models.maxim import Model

# Create an S-2 variant
model = Model(variant="S-2")

# Create an M-1 variant
model = Model(variant="M-1")
```

For the production variants (MAXIM-2S, MAXIM-3S), the recommended approach is to use the pre-trained checkpoints provided in the repository:

```python
# Load MAXIM-2S pre-trained for Deraining
ckpt_path = "${RAIN13K_CKPT_PATH}"
```

The model variant is implicitly defined by the checkpoint you load.

Sources: [maxim/models/maxim.py:880-974](), [README.md:106-171]()

## Model Variant Configuration Details

The `Model()` factory function in [maxim/models/maxim.py:880-974]() contains the detailed configurations for each experimental variant:

```mermaid
graph TD
    ModelFactory["Model() Factory Function"] --> ConfigDict["Variant Configuration Dictionary"]
    
    ConfigDict --> S1Config["S-1 Config:
    features=32, depth=3, num_stages=1, 
    num_groups=2, num_bottleneck_blocks=2"]
    
    ConfigDict --> S2Config["S-2 Config:
    features=32, depth=3, num_stages=2, 
    num_groups=2, num_bottleneck_blocks=2"]
    
    ConfigDict --> S3Config["S-3 Config:
    features=32, depth=3, num_stages=3, 
    num_groups=2, num_bottleneck_blocks=2"]
    
    ConfigDict --> M1Config["M-1 Config:
    features=64, depth=3, num_stages=1, 
    num_groups=2, num_bottleneck_blocks=2"]
    
    ConfigDict --> M2Config["M-2 Config:
    features=64, depth=3, num_stages=2, 
    num_groups=2, num_bottleneck_blocks=2"]
    
    ConfigDict --> M3Config["M-3 Config:
    features=64, depth=3, num_stages=3, 
    num_groups=2, num_bottleneck_blocks=2"]
    
    ModelFactory --> MAXIMClass["MAXIM Class Instance"]
```

Additional parameters common across all variants include:
- `block_gmlp_factor=2`
- `grid_gmlp_factor=2`
- `input_proj_factor=2`
- `channels_reduction=4`

Sources: [maxim/models/maxim.py:880-974]()

## Summary

MAXIM provides a range of model variants to accommodate different image processing tasks and resource constraints. The two primary production variants (MAXIM-2S and MAXIM-3S) are optimized for specific tasks, while the experimental variants offer additional flexibility in model capacity. When selecting a variant, consider both the complexity of the image processing task and the available computational resources.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides detailed instructions for installing and setting up the MAXIM (Multi-Axis MLP for Image Processing) system. It covers environment preparation, package installation, checkpoint downloading, and verification steps to ensure proper functionality. For information about using MAXIM after installation, see [Using MAXIM](#4).

## 1. System Requirements

Before installing MAXIM, ensure your system meets the following requirements:

```mermaid
graph TD
    subgraph "System Requirements"
        Python["Python 3.7+"]
        PIP["pip package manager"]
        ML["ML Frameworks"]
    end
    
    ML --> TF["TensorFlow 2.0+"]
    ML --> JAX["JAX 0.1.55+"]
    ML --> JAXLIB["JAXLIB 0.1.37+"]
    
    subgraph "Optional Requirements"
        GPU["CUDA-compatible GPU"]
        CUDA["CUDA Toolkit"]
        CUDNN["cuDNN"]
    end
    
    GPU --- CUDA
    CUDA --- CUDNN
    
    GPU -.- |"Recommended for\nfaster inference"| Performance["Performance"]
```

**Hardware Requirements:**
- CPU: Any 64-bit processor
- RAM: 8GB minimum (16GB+ recommended)
- GPU: Optional but recommended for faster inference
- Storage: At least 1GB for the codebase and additional space for model checkpoints (~100MB per checkpoint)

**Software Requirements:**
- Python 3.7 or higher
- pip package manager

Sources: [requirements.txt:1-12](), [README.md:66-78]()

## 2. Basic Installation

Follow these steps to install MAXIM:

### 2.1. Clone the Repository

First, clone the MAXIM repository from GitHub:

```bash
git clone https://github.com/google-research/maxim.git
cd maxim
```

### 2.2. Install Dependencies

Install all required dependencies using pip:

```bash
pip install -r requirements.txt
```

This command installs the following key packages:
- absl-py (≥0.12.0)
- chex (≥0.0.7)
- clu (≥0.0.3)
- einops (≥0.3.0)
- flax (≥0.3.3)
- ml-collections (==0.1.0)
- numpy (≥1.19.5)
- pandas (≥1.1.0)
- tensorflow (≥2.0.0-beta1)
- jax (≥0.1.55)
- jaxlib (≥0.1.37)

### 2.3. Install MAXIM Package

Install the MAXIM package:

```bash
pip install .
```

This makes the `maxim` package available in your Python environment.

Sources: [README.md:66-78](), [setup.py:17-43]()

## 3. Installation Architecture

The following diagram illustrates how the MAXIM components are organized within the Python package structure:

```mermaid
graph TD
    subgraph "Python Package Structure"
        maxim_pkg["maxim package"] --> maxim_mod["maxim module"]
        maxim_pkg --> models_mod["maxim.models module"]
    end
    
    subgraph "Code Organization"
        maxim_mod --> predict["predict.py: Prediction API"]
        maxim_mod --> run_eval["run_eval.py: Evaluation/CLI"]
        
        models_mod --> model_impl["maxim.py: Model Implementation"]
        models_mod --> init["__init__.py: Model Exports"]
    end
    
    subgraph "Installation Process"
        setup["setup.py"] --> |"installs"| maxim_pkg
        requirements["requirements.txt"] --> |"defines"| deps["Dependencies"]
        deps --> |"required by"| setup
    end
```

Sources: [setup.py:27-43]()

## 4. Downloading Pre-trained Models

MAXIM provides pre-trained model checkpoints for various image processing tasks. Use the following instructions to download and use them:

### 4.1. Available Checkpoints

The following diagram shows the available model variants and their respective tasks:

```mermaid
graph LR
    subgraph "Model Variants"
        MAXIM2S["MAXIM-2S: 14.1M params, 216G FLOPs"]
        MAXIM3S["MAXIM-3S: 22.2M params, 339G FLOPs"]
    end
    
    subgraph "Image Processing Tasks"
        subgraph "MAXIM-3S Tasks"
            Denoising["Denoising (SIDD, DND)"]
            Deblurring["Deblurring (GoPro, HIDE, REDS, RealBlur)"]
        end
        
        subgraph "MAXIM-2S Tasks"
            Deraining["Deraining (Rain13k, Raindrop)"]
            Dehazing["Dehazing (RESIDE-Indoor, RESIDE-Outdoor)"]
            Enhancement["Enhancement (LOL, FiveK)"]
        end
    end
    
    MAXIM3S --> Denoising
    MAXIM3S --> Deblurring
    MAXIM2S --> Deraining
    MAXIM2S --> Dehazing
    MAXIM2S --> Enhancement
```

### 4.2. Checkpoint Download

Checkpoints can be downloaded from Google Cloud Storage. Here's a table of available checkpoints:

| Task | Dataset | Model | Checkpoint URL |
|------|---------|-------|---------------|
| Denoising | SIDD | MAXIM-3S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Denoising/SIDD/) |
| Deblurring | GoPro | MAXIM-3S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Deblurring/GoPro) |
| Deblurring | REDS | MAXIM-3S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Deblurring/REDS) |
| Deblurring | RealBlur-R | MAXIM-3S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Deblurring/RealBlur_R) |
| Deblurring | RealBlur-J | MAXIM-3S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Deblurring/RealBlur_J) |
| Deraining | Rain13k | MAXIM-2S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Deraining/Rain13k) |
| Deraining | Raindrop | MAXIM-2S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Deraining/Raindrop) |
| Dehazing | SOTS-Indoor | MAXIM-2S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Dehazing/SOTS-Indoor) |
| Dehazing | SOTS-Outdoor | MAXIM-2S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Dehazing/SOTS-Outdoor) |
| Enhancement | LOL | MAXIM-2S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Enhancement/LOL) |
| Enhancement | FiveK | MAXIM-2S | [GCS Link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Enhancement/FiveK) |

After downloading, organize the checkpoints in a directory structure that matches the task and dataset names for easier access.

Sources: [README.md:80-99]()

## 5. Verifying Installation

To verify that your installation was successful, run one of the provided example commands using a downloaded checkpoint:

```bash
python3 maxim/run_eval.py --task Denoising --ckpt_path ${SIDD_CKPT_PATH} \
  --input_dir maxim/images/Denoising --output_dir maxim/images/Results --has_target=False
```

Replace `${SIDD_CKPT_PATH}` with the path to your downloaded checkpoint.

If the command runs successfully and produces output images in the specified output directory, your installation is working correctly.

Sources: [README.md:103-171]()

## 6. Alternative Installation Methods

### 6.1. Interactive Demos

For quick testing without full installation, you can use:

```mermaid
graph TD
    subgraph "Demo Options"
        colab["Colab Notebook"]
        replicate["Replicate Web Demo"]
        huggingface["Hugging Face Spaces"]
    end
    
    colab --> |"Interactive Python\nEnvironment"| colabURL["github.com/google-research/maxim/blob/master/colab_inference_demo.ipynb"]
    
    replicate --> |"Web Interface"| replicateURL["replicate.com/google-research/maxim"]
    
    huggingface --> |"Task-specific\nDemos"| denoising["Denoising Space"]
    huggingface --> enhancement["Enhancement Space"]
    huggingface --> dehazing["Dehazing Space"]
    huggingface --> deraining["Deraining Space"]
    huggingface --> deblurring["Deblurring Space"]
```

- **Colab Notebook**: Run in browser without local installation
  ```
  https://colab.research.google.com/github/google-research/maxim/blob/master/colab_inference_demo.ipynb
  ```

- **Replicate Web Demo**: Upload and process images via web interface
  ```
  https://replicate.com/google-research/maxim
  ```

- **Hugging Face Spaces**: Task-specific demos
  - [Denoising](https://huggingface.co/spaces/sayakpaul/sidd-denoising-maxim)
  - [Low-light enhancement](https://huggingface.co/spaces/sayakpaul/lol-enhancement-maxim)
  - [Image retouching](https://huggingface.co/spaces/sayakpaul/fivek-retouching-maxim)
  - [Dehazing indoors](https://huggingface.co/spaces/sayakpaul/sots-indoor-dehazing-maxim)
  - [Dehazing outdoors](https://huggingface.co/spaces/sayakpaul/sots-outdoor-dehazing-maxim)
  - [Image deraining](https://huggingface.co/spaces/sayakpaul/rain13k-deraining-maxim)
  - [Image deblurring](https://huggingface.co/spaces/sayakpaul/gopro-deblurring-maxim)

### 6.2. TensorFlow Port

A TensorFlow port of MAXIM is available for users who prefer the TensorFlow ecosystem:

```bash
# Install the TensorFlow port
pip install git+https://github.com/sayakpaul/maxim-tf.git
```

The TensorFlow port provides the same functionality as the original JAX implementation but can be used within TensorFlow workflows.

Sources: [README.md:36-45](), [README.md:47-59]()

## 7. Troubleshooting

### 7.1. Common Installation Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| ImportError for JAX or TensorFlow | Version incompatibility | Install specific versions: `pip install jax==0.1.55 jaxlib==0.1.37` |
| CUDA-related errors | CUDA/cuDNN mismatch | Ensure compatible versions of CUDA and cuDNN are installed |
| ModuleNotFoundError | Package not installed | Check if all dependencies are installed: `pip install -r requirements.txt` |
| Memory errors during inference | Model too large for available RAM/VRAM | Use smaller MAXIM-2S model variant or reduce batch size |

### 7.2. Checkpoint Loading Issues

If you encounter issues loading checkpoints, verify:

1. The checkpoint path is correct
2. You're using the appropriate task parameter for the checkpoint
3. The checkpoint files are not corrupted (try re-downloading)

For additional help, refer to [Using MAXIM](#4) for detailed usage instructions.

Sources: [README.md:66-78](), [README.md:103-171]()

---

# Page: Image Processing Tasks

# Image Processing Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [maxim/predict.py](maxim/predict.py)

</details>



This page provides a comprehensive overview of the image processing tasks supported by the MAXIM (Multi-Axis MLP for Image Processing) framework. MAXIM is designed to handle multiple foundational image restoration and enhancement tasks using a unified architecture with task-specific training. For information about the model architecture itself, see [Multi-Axis MLP Architecture](#5.1).

## Overview of Supported Tasks

MAXIM supports five primary image processing tasks, each addressing specific types of image degradation or enhancement needs:

```mermaid
flowchart TD
    MAXIM["MAXIM Framework"] --> Denoising["Image Denoising"]
    MAXIM --> Deblurring["Image Deblurring"]
    MAXIM --> Deraining["Image Deraining"]
    MAXIM --> Dehazing["Image Dehazing"]
    MAXIM --> Enhancement["Image Enhancement"]
    
    Denoising --> DenoisingDS["Datasets: SIDD, DND"]
    Deblurring --> DeblurringDS["Datasets: GoPro, HIDE, REDS, RealBlur"]
    Deraining --> DerainingDS["Datasets: Rain13k, Raindrop"]
    Dehazing --> DehazingDS["Datasets: RESIDE-Indoor, RESIDE-Outdoor"]
    Enhancement --> EnhancementDS["Datasets: LOL, FiveK"]
```

Sources: [README.md:86-99](). [predict.py:44-75]()

## Task-Specific Model Variants

MAXIM employs two model variants across different tasks:

```mermaid
graph TB
    subgraph "MAXIM Model Variants"
        MAXIM2S["MAXIM-2S (14.1M params, 216G FLOPs)"]
        MAXIM3S["MAXIM-3S (22.2M params, 339G FLOPs)"]
    end
    
    subgraph "Image Processing Tasks"
        Denoising["Denoising (SIDD, DND)"]
        Deblurring["Deblurring (GoPro, HIDE, REDS, RealBlur)"]
        Deraining["Deraining (Rain13k, Raindrop)"]
        Dehazing["Dehazing (RESIDE-Indoor, RESIDE-Outdoor)"]
        Enhancement["Enhancement (LOL, FiveK)"]
    end
    
    MAXIM3S --> Denoising
    MAXIM3S --> Deblurring
    MAXIM2S --> Deraining
    MAXIM2S --> Dehazing
    MAXIM2S --> Enhancement
```

Sources: [README.md:86-99]()

## Common Processing Pipeline

All image processing tasks in MAXIM follow a similar input-output pipeline, regardless of the specific task:

```mermaid
flowchart LR
    Input["Input Degraded Image"] --> Preprocessing["Preprocessing"]
    Preprocessing --> |"1. Make shape even"| Padding1["Even shape padding"]
    Preprocessing --> |"2. Pad to multiple of 64"| Padding2["Mod padding"]
    Preprocessing --> |"3. Expand dimensions"| BatchFormat["Add batch dimension"]
    
    BatchFormat --> ModelInference["MAXIM Model Inference"]
    
    ModelInference --> Postprocessing["Postprocessing"]
    Postprocessing --> |"1. Extract outputs"| ExtractOutput["Handle multi-scale outputs"]
    Postprocessing --> |"2. Remove padding"| Unpadding["Restore original dimensions"]
    Postprocessing --> |"3. Clip values"| ClipValues["Clip to range 0-1"]
    
    ClipValues --> Output["Enhanced Output Image"]
```

Sources: [predict.py:112-146]()

## Detailed Task Descriptions

### 1. Image Denoising

Image denoising focuses on removing noise artifacts from images while preserving important details and structures.

**Implementation Details:**
- Uses the MAXIM-3S model variant (22.2M parameters)
- Trained and evaluated on SIDD and DND datasets
- Achieves 39.96 PSNR / 0.960 SSIM on SIDD and 39.84 PSNR / 0.954 SSIM on DND

**Practical Applications:**
- Low-light photography enhancement
- Medical imaging clarity
- Improving computer vision system inputs

Sources: [README.md:87-88](), [predict.py:44-45]()

### 2. Image Deblurring

Image deblurring aims to restore sharp, clear images from blurry inputs caused by camera motion, defocus, or other factors.

**Implementation Details:**
- Uses the MAXIM-3S model variant (22.2M parameters)
- Multiple dataset specializations:
  - GoPro (motion blur): 32.86 PSNR / 0.961 SSIM
  - HIDE: 32.83 PSNR / 0.956 SSIM
  - REDS: 28.93 PSNR / 0.865 SSIM
  - RealBlur-R: 39.45 PSNR / 0.962 SSIM
  - RealBlur-J: 32.84 PSNR / 0.935 SSIM

**Practical Applications:**
- Surveillance footage enhancement
- Smartphone photography improvement
- Document scanning clarity

Sources: [README.md:89-93](), [predict.py:46-56]()

### 3. Image Deraining

Image deraining focuses on removing rain streaks or raindrops from images to restore clear visibility.

**Implementation Details:**
- Uses the MAXIM-2S model variant (14.1M parameters)
- Two specialized models:
  - Rain streak removal (Rain13k dataset): 33.24 PSNR / 0.933 SSIM
  - Raindrop removal (Raindrop dataset): 31.87 PSNR / 0.935 SSIM

**Practical Applications:**
- Outdoor surveillance systems
- Autonomous driving in adverse weather
- Enhancing outdoor photography

Sources: [README.md:94-95](), [predict.py:58-62]()

### 4. Image Dehazing

Image dehazing aims to remove atmospheric haze, fog, or smoke from images to restore visibility and color fidelity.

**Implementation Details:**
- Uses the MAXIM-2S model variant (14.1M parameters)
- Two environment specializations:
  - Indoor dehazing (RESIDE-Indoor): 38.11 PSNR / 0.991 SSIM
  - Outdoor dehazing (RESIDE-Outdoor): 34.19 PSNR / 0.985 SSIM

**Practical Applications:**
- Landscape photography enhancement
- Outdoor security systems
- Satellite and aerial imagery improvement

Sources: [README.md:96-97](), [predict.py:64-68]()

### 5. Image Enhancement

Image enhancement improves overall image quality, addressing issues like low-light conditions or color/contrast adjustments.

**Implementation Details:**
- Uses the MAXIM-2S model variant (14.1M parameters)
- Two enhancement specializations:
  - Low-light enhancement (LOL dataset): 23.43 PSNR / 0.863 SSIM
  - Photo retouching (FiveK dataset): 26.15 PSNR / 0.945 SSIM

**Practical Applications:**
- Night photography improvement
- Automated photo editing
- Improving visibility in dark scenes

Sources: [README.md:98-99](), [predict.py:70-74]()

## Performance Summary

The following table summarizes the performance metrics for each task and dataset:

| Task | Dataset | Model Variant | Parameters | FLOPs | PSNR | SSIM |
|:-----|:--------|:--------------|:-----------|:------|:-----|:-----|
| Denoising | SIDD | MAXIM-3S | 22.2M | 339G | 39.96 | 0.960 |
| Denoising | DND | MAXIM-3S | 22.2M | 339G | 39.84 | 0.954 |
| Deblurring | GoPro | MAXIM-3S | 22.2M | 339G | 32.86 | 0.961 |
| Deblurring | HIDE | MAXIM-3S | 22.2M | 339G | 32.83 | 0.956 |
| Deblurring | REDS | MAXIM-3S | 22.2M | 339G | 28.93 | 0.865 |
| Deblurring | RealBlur-R | MAXIM-3S | 22.2M | 339G | 39.45 | 0.962 |
| Deblurring | RealBlur-J | MAXIM-3S | 22.2M | 339G | 32.84 | 0.935 |
| Deraining | Rain13k | MAXIM-2S | 14.1M | 216G | 33.24 | 0.933 |
| Deraining | Raindrop | MAXIM-2S | 14.1M | 216G | 31.87 | 0.935 |
| Dehazing | RESIDE-Indoor | MAXIM-2S | 14.1M | 216G | 38.11 | 0.991 |
| Dehazing | RESIDE-Outdoor | MAXIM-2S | 14.1M | 216G | 34.19 | 0.985 |
| Enhancement | LOL | MAXIM-2S | 14.1M | 216G | 23.43 | 0.863 |
| Enhancement | FiveK | MAXIM-2S | 14.1M | 216G | 26.15 | 0.945 |

Sources: [README.md:86-99]()

## Task Selection and Model Loading

MAXIM's implementation allows for selecting specific task models at runtime through the prediction API:

```mermaid
graph TD
    Input["Input Image"] --> TaskSelection["Task Selection"]
    TaskSelection -->|"Image Denoising"| DenoisingModel["MAXIM-3S SIDD Model"]
    TaskSelection -->|"Image Deblurring"| DeblurringModels["MAXIM-3S Models"]
    TaskSelection -->|"Image Deraining"| DerainingModels["MAXIM-2S Models"]
    TaskSelection -->|"Image Dehazing"| DehazingModels["MAXIM-2S Models"]
    TaskSelection -->|"Image Enhancement"| EnhancementModels["MAXIM-2S Models"]
    
    DeblurringModels --> GoPro["GoPro Model"]
    DeblurringModels --> REDS["REDS Model"]
    DeblurringModels --> RealBlurR["RealBlur_R Model"]
    DeblurringModels --> RealBlurJ["RealBlur_J Model"]
    
    DerainingModels --> RainStreak["Rain Streak Model"]
    DerainingModels --> RainDrop["Rain Drop Model"]
    
    DehazingModels --> Indoor["Indoor Model"]
    DehazingModels --> Outdoor["Outdoor Model"]
    
    EnhancementModels --> LowLight["Low-light Model"]
    EnhancementModels --> Retouching["Retouching Model"]
    
    DenoisingModel --> Processing["Image Processing Pipeline"]
    GoPro --> Processing
    REDS --> Processing
    RealBlurR --> Processing
    RealBlurJ --> Processing
    RainStreak --> Processing
    RainDrop --> Processing
    Indoor --> Processing
    Outdoor --> Processing
    LowLight --> Processing
    Retouching --> Processing
    
    Processing --> Output["Enhanced Output Image"]
```

Sources: [predict.py:85-107](), [predict.py:108-112]()

## Using Task-Specific Models

To use MAXIM for a specific image processing task, you can either:

1. Use the run_eval.py command-line interface
2. Use the predict.py API directly
3. Use one of the demo interfaces (Colab, Replicate, or Hugging Face Spaces)

For usage examples, refer to the [Command Line Interface](#4.1) and [Prediction API](#4.2) documentation.

Sources: [README.md:104-171]()

---

# Page: Denoising

# Denoising

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the image denoising capabilities of the MAXIM (Multi-Axis MLP for Image Processing) system. Image denoising is the process of removing unwanted noise from digital images while preserving important details and features. This document explains how MAXIM approaches denoising, the model architecture used, performance metrics, datasets, and practical usage instructions.

For information about other image processing tasks supported by MAXIM, see the following pages:
- For image deblurring, see [Deblurring](#3.2)
- For image deraining, see [Deraining](#3.3)
- For image dehazing, see [Dehazing](#3.4)
- For image enhancement, see [Enhancement](#3.5)

Sources: [README.md:16-19](https://github.com/google-research/maxim/README.md)

## Overview of Image Denoising in MAXIM

Image denoising aims to recover a clean image from a noisy input. The noise can originate from various sources, including sensor limitations, poor lighting conditions, or digital artifacts. MAXIM tackles this challenge using a Multi-Axis MLP architecture specifically tailored for image restoration tasks.

### Denoising Process Flow

```mermaid
flowchart LR
    subgraph "Input"
        noisyImg["Noisy Image"]
    end
    
    subgraph "MAXIM-3S Processing"
        noisyImg --> preprocess["Preprocessing"]
        preprocess --> model["Multi-Axis MLP Model"]
        model --> postprocess["Postprocessing"]
    end
    
    subgraph "Output"
        postprocess --> denoisedImg["Denoised Image"]
    end
```

For denoising tasks, MAXIM uses the MAXIM-3S variant, which features a larger parameter count (22.2M) and computational footprint (339G FLOPs) compared to the MAXIM-2S variant used for some other tasks.

Sources: [README.md:87-88](https://github.com/google-research/maxim/README.md)

## Model Architecture for Denoising

The MAXIM-3S architecture used for denoising follows the general MAXIM structure but is specifically trained and optimized for noise removal.

### MAXIM-3S Denoising Architecture

```mermaid
graph TD
    input["Noisy Input Image"] --> encoder["Encoder"]
    
    subgraph "MAXIM-3S Architecture"
        encoder --> e1["Encoder Block 1"]
        e1 --> e2["Encoder Block 2"]
        e2 --> e3["Encoder Block 3"]
        
        e3 --> bottleneck["Bottleneck Block"]
        
        bottleneck --> d3["Decoder Block 3"]
        d3 --> d2["Decoder Block 2"]
        d2 --> d1["Decoder Block 1"]
        
        e1 --"Skip Connection"--> cg1["Cross-Gating Block 1"]
        cg1 --> d1
        
        e2 --"Skip Connection"--> cg2["Cross-Gating Block 2"]
        cg2 --> d2
        
        e3 --"Skip Connection"--> cg3["Cross-Gating Block 3"]
        cg3 --> d3
    end
    
    d1 --> output["Denoised Output Image"]
    
    subgraph "Multi-Axis MLP Block (in each Encoder/Decoder)"
        mamlp["Multi-Axis MLP"] --> gridMLP["Grid MLP\n(Global Feature Mixing)"]
        mamlp --> blockMLP["Block MLP\n(Local Feature Mixing)"]
        gridMLP --> featureCombine["Feature Combination"]
        blockMLP --> featureCombine
    end
```

The key components that make MAXIM effective for denoising include:

1. **Multi-Axis MLP Blocks**: Combine both global and local feature mixing, allowing the model to simultaneously capture noise patterns across the entire image and preserve local details.

2. **Cross-Gating Mechanism**: Enables effective information flow between encoder and decoder paths, helping preserve important image features.

3. **Three-Scale Architecture**: The "3S" in MAXIM-3S indicates a three-scale architecture that processes features at multiple resolutions, allowing it to handle noise patterns at different frequencies.

Sources: [README.md:62-64](https://github.com/google-research/maxim/README.md)

## Datasets

MAXIM's denoising models are trained and evaluated on two primary datasets:

### SIDD (Smartphone Image Denoising Dataset)

- Contains real-world noisy images captured by smartphone cameras under various conditions
- Provides paired noisy and clean (ground truth) images
- Used as the primary training dataset for MAXIM's denoising capabilities

### DND (Darmstadt Noise Dataset)

- Another real-world noise benchmark with diverse scenes
- Used primarily for evaluation
- Provides a challenging test set with varied noise characteristics

Sources: [README.md:87-88](https://github.com/google-research/maxim/README.md)

## Performance Metrics

MAXIM achieves state-of-the-art performance on standard denoising benchmarks:

| Dataset | PSNR | SSIM | Model | Parameters | FLOPs |
|---------|------|------|-------|------------|-------|
| SIDD    | 39.96| 0.960| MAXIM-3S | 22.2M | 339G |
| DND     | 39.84| 0.954| MAXIM-3S | 22.2M | 339G |

PSNR (Peak Signal-to-Noise Ratio) and SSIM (Structural Similarity Index) are standard metrics for evaluating image restoration quality:
- Higher PSNR indicates better noise removal
- Higher SSIM indicates better preservation of structural information

Sources: [README.md:87-88](https://github.com/google-research/maxim/README.md)

## Using MAXIM for Denoising

### Command Line Interface

To denoise images using a pre-trained MAXIM model:

1. Download the SIDD checkpoint from the [official Google Cloud Storage](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Denoising/SIDD/)

2. Run the following command:

```bash
python3 maxim/run_eval.py --task Denoising --ckpt_path ${SIDD_CKPT_PATH} \
  --input_dir maxim/images/Denoising --output_dir maxim/images/Results --has_target=False
```

Replace `${SIDD_CKPT_PATH}` with the path to your downloaded checkpoint file.

Sources: [README.md:107-114](https://github.com/google-research/maxim/README.md)

### Alternate Usage Methods

MAXIM's denoising capabilities are also available through:

1. **Colab Notebook**: Interactive demonstration of the denoising capabilities
   
   [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/google-research/maxim/blob/master/colab_inference_demo.ipynb)

2. **Replicate Web Demo**: Web interface for testing denoising on custom images
   
   [https://replicate.com/google-research/maxim](https://replicate.com/google-research/maxim)

3. **Hugging Face Space**: Dedicated space for SIDD denoising using MAXIM
   
   [https://huggingface.co/spaces/sayakpaul/sidd-denoising-maxim](https://huggingface.co/spaces/sayakpaul/sidd-denoising-maxim)

Sources: [README.md:39-49](https://github.com/google-research/maxim/README.md)

## Processing Pipeline

The complete denoising pipeline in MAXIM follows these steps:

```mermaid
flowchart LR
    subgraph "Input"
        input["Noisy Image"]
    end
    
    subgraph "Preprocessing"
        input --> padEven["Make dimensions even"]
        padEven --> padMod["Pad to multiple of 64"]
        padMod --> expandDims["Add batch dimension"]
    end
    
    subgraph "Model Inference"
        expandDims --> inference["MAXIM-3S Model Inference"]
    end
    
    subgraph "Postprocessing"
        inference --> extractOutput["Extract output"]
        extractOutput --> unpad["Remove padding"]
        unpad --> clip["Clip values to 0-1 range"]
    end
    
    subgraph "Output"
        clip --> result["Denoised Image"]
    end
```

This pipeline ensures that:
1. Images are properly formatted for the model
2. The model can effectively process the input
3. The output is correctly formatted as a final denoised image

Sources: [README.md:107-114](https://github.com/google-research/maxim/README.md)

## Visual Results

Below is a visual representation of the denoising results achievable with MAXIM:

```mermaid
graph TD
    subgraph "Before Denoising"
        noisyImage["Noisy Input Image\n(with artifacts and noise)"]
    end
    
    subgraph "After Denoising with MAXIM-3S"
        cleanImage["Denoised Output Image\n(with preserved details)"]
    end
    
    noisyImage -->|"MAXIM-3S Processing"| cleanImage
    
    style noisyImage fill:none,stroke:black
    style cleanImage fill:none,stroke:black
```

For actual visual examples, refer to the repository's README which shows sample results. The MAXIM denoising results demonstrate significant noise reduction while preserving important image details, textures, and edges.

Sources: [README.md:176-179](https://github.com/google-research/maxim/README.md)

## Relationship to Other MAXIM Tasks

Denoising shares architectural similarities with other MAXIM tasks but differs in training data and optimization targets:

```mermaid
graph TD
    maxim["MAXIM Architecture"]
    
    maxim --> denoising["Denoising\n(MAXIM-3S, 22.2M params)"]
    maxim --> deblurring["Deblurring\n(MAXIM-3S, 22.2M params)"]
    maxim --> deraining["Deraining\n(MAXIM-2S, 14.1M params)"]
    maxim --> dehazing["Dehazing\n(MAXIM-2S, 14.1M params)"]
    maxim --> enhancement["Enhancement\n(MAXIM-2S, 14.1M params)"]
    
    denoising -->|"Trained on"| siddDataset["SIDD Dataset"]
    denoising -->|"Evaluated on"| dndDataset["DND Dataset"]
```

While denoising uses the larger MAXIM-3S architecture (like deblurring), other tasks use the smaller MAXIM-2S variant. This suggests that denoising and deblurring are more complex tasks requiring additional model capacity.

Sources: [README.md:86-99](https://github.com/google-research/maxim/README.md)

---

# Page: Deblurring

# Deblurring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [maxim/images/Deblurring/input/109fromGOPR1096.MP4.png](maxim/images/Deblurring/input/109fromGOPR1096.MP4.png)
- [maxim/images/Deblurring/input/110fromGOPR1087.MP4.png](maxim/images/Deblurring/input/110fromGOPR1087.MP4.png)

</details>



## Overview

This document provides a comprehensive technical explanation of the deblurring capabilities within the MAXIM (Multi-Axis MLP for Image Processing) system. Image deblurring is the task of recovering a sharp image from a blurry one, addressing issues such as motion blur, defocus blur, or camera shake. MAXIM implements state-of-the-art deblurring using its Multi-Axis MLP architecture, specifically with the MAXIM-3S model variant.

For other image restoration tasks provided by MAXIM, see [Image Processing Tasks](#3).

Sources: [README.md:88-93]()

## Deblurring Architecture

MAXIM uses the MAXIM-3S model for deblurring tasks, which has 22.2 million parameters and requires 339G FLOPs. This is a larger model compared to the MAXIM-2S (14.1M parameters) used for other tasks like deraining and enhancement.

```mermaid
flowchart TD
    subgraph "MAXIM Deblurring System"
        Input["Blurry Input Image"] --> Preprocess["Preprocessing
        - Image padding
        - Normalization"]
        
        Preprocess --> Model["MAXIM-3S Model
        22.2M parameters
        339G FLOPs"]
        
        Model --> Postprocess["Postprocessing
        - Remove padding
        - Denormalization"]
        
        Postprocess --> Output["Sharp Output Image"]
    end
```

The MAXIM-3S architecture leverages a UNet-like structure with Multi-Axis MLP blocks to efficiently capture and process blur patterns at multiple scales.

Sources: [README.md:89-93]()

## Supported Datasets and Performance

MAXIM has been trained and evaluated on several benchmark deblurring datasets, achieving state-of-the-art performance:

| Dataset | PSNR | SSIM | Model | Description |
|:--------|:----:|:----:|:------|:------------|
| GoPro | 32.86 | 0.961 | MAXIM-3S | Synthetic blur from high-speed camera frames |
| HIDE | 32.83 | 0.956 | MAXIM-3S | Human-centric motion deblurring dataset |
| REDS | 28.93 | 0.865 | MAXIM-3S | REalistic and Dynamic Scenes dataset |
| RealBlur-R | 39.45 | 0.962 | MAXIM-3S | Real blur with raw image processing |
| RealBlur-J | 32.84 | 0.935 | MAXIM-3S | Real blur with JPEG compression |

MAXIM holds state-of-the-art status for deblurring on multiple benchmarks as indicated by the "Papers with Code" badges in the GitHub repository.

Sources: [README.md:1-6](), [README.md:89-93]()

## Model Architecture Details

The deblurring model uses a specialized version of the MAXIM architecture optimized for handling blur patterns.

```mermaid
flowchart TD
    subgraph "MAXIM-3S Internal Architecture for Deblurring"
        Input["Blurry Image"] --> E1["Encoder Block 1"]
        E1 --> E2["Encoder Block 2"]
        E2 --> E3["Encoder Block 3"]
        
        E3 --> Bottleneck["Bottleneck
        Multi-Axis MLP Block"]
        
        Bottleneck --> D3["Decoder Block 3"]
        D3 --> D2["Decoder Block 2"]
        D2 --> D1["Decoder Block 1"]
        
        E1 --> CG1["Cross-Gating Block 1"]
        CG1 --> D1
        
        E2 --> CG2["Cross-Gating Block 2"]
        CG2 --> D2
        
        E3 --> CG3["Cross-Gating Block 3"]
        CG3 --> D3
        
        D1 --> Output["Sharp Image"]
    end
```

Each encoder and decoder block contains Multi-Axis MLP layers that combine both local and global feature mixing, which is particularly effective at modeling the complex patterns present in motion blur. The cross-gating blocks facilitate information flow between encoder and decoder paths at multiple scales.

Sources: [README.md:62-64]()

## Usage Instructions

### Running Deblurring

To perform deblurring on your own images, first download the appropriate checkpoint and run the evaluation script:

```bash
python3 maxim/run_eval.py --task Deblurring --ckpt_path ${GOPRO_CKPT_PATH} \
  --input_dir maxim/images/Deblurring --output_dir maxim/images/Results --has_target=False
```

Where:
- `${GOPRO_CKPT_PATH}` should be replaced with the path to the downloaded checkpoint
- `--input_dir` specifies the directory containing blurry input images
- `--output_dir` specifies where the deblurred images will be saved
- `--has_target=False` indicates that ground truth sharp images are not available

Sources: [README.md:119-122]()

### Available Checkpoints

Pre-trained model checkpoints for different datasets are available from Google Cloud Storage:

- GoPro: https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Deblurring/GoPro
- REDS: https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Deblurring/REDS
- RealBlur-R: https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Deblurring/RealBlur_R
- RealBlur-J: https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Deblurring/RealBlur_J

The GoPro-trained model works well for general purposes and is recommended for most use cases.

Sources: [README.md:89-93]()

## Online Demos

You can try MAXIM's deblurring capabilities without installing anything using the provided online demos:

1. Hugging Face Space: A web interface created by [@sayakpaul](https://github.com/sayakpaul) at https://huggingface.co/spaces/sayakpaul/gopro-deblurring-maxim

2. Replicate: An interactive web demo available at https://replicate.com/google-research/maxim

3. Google Colab: A notebook that allows interactive experimentation in a cloud environment [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/google-research/maxim/blob/master/colab_inference_demo.ipynb)

Sources: [README.md:45-47](), [README.md:56-59]()

## Results Visualization

The MAXIM deblurring models achieve impressive visual results on both synthetic and realistic blur datasets:

```mermaid
graph TD
    subgraph "MAXIM Deblurring Results Comparison"
        B1["Blurry Input\n(GoPro)"] --> M1["MAXIM Output\nPSNR: 32.86, SSIM: 0.961"]
        B2["Blurry Input\n(RealBlur)"] --> M2["MAXIM Output\nPSNR: 39.45, SSIM: 0.962"]
    end
```

Visual examples of MAXIM's deblurring capabilities show significant improvement in image clarity, especially in regions with complex textures and motion patterns.

Sources: [README.md:186-192]()

## Implementation Details

The MAXIM deblurring implementation is built upon the MAXIM architecture, which is a UNet-like structure with Multi-Axis MLP blocks. These blocks combine both local and global feature mixing through Grid gMLP and Block gMLP layers, enabling effective modeling of complex blur patterns.

Key implementation aspects:
- Three-scale architecture (MAXIM-3S) with skip connections
- Cross-gating blocks for effective information flow between encoder and decoder paths
- Multi-scale processing to handle various types of blur
- Specialized pre-processing for handling blur characteristics

The implementation draws inspiration from other methods such as HINet (by Megvii), while advancing the state-of-the-art through its novel Multi-Axis MLP architecture.

Sources: [README.md:236](), [README.md:62-64]()

---

# Page: Deraining

# Deraining

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the image deraining capabilities of the MAXIM framework. Deraining is the process of removing rain effects (both streaks and raindrops) from degraded images. For other image restoration tasks supported by MAXIM, see [Denoising](#3.1), [Deblurring](#3.2), [Dehazing](#3.4), and [Enhancement](#3.5).

Sources: [README.md:10-15]()

## Overview

Image deraining addresses two main types of rain degradation:

1. **Rain Streak Removal**: Eliminating line-like patterns caused by falling raindrops captured during image exposure
2. **Raindrop Removal**: Removing water droplets adhered to camera lenses causing localized distortions

MAXIM uses the MAXIM-2S model variant (14.1M parameters, 216G FLOPs) for both deraining tasks and achieves state-of-the-art performance across multiple benchmarks.

### Deraining in MAXIM Architecture

```mermaid
flowchart TD
    Input["Input Rain-Degraded Image"] --> Preprocess["preprocessing()"]
    Preprocess --> Model["MAXIM-2S Model"]
    Model --> Postprocess["postprocessing()"]
    Postprocess --> Output["Derained Output Image"]
    
    subgraph "MAXIM-2S Internal Flow"
        Model --> Encoder["Encoder Blocks"]
        Encoder --> Bottleneck["Bottleneck Processing"]
        Bottleneck --> Decoder["Decoder Blocks"]
        Encoder -- "Skip Connections" --> CrossGating["CrossGatingBlock()"]
        CrossGating --> Decoder
    end
```

Sources: [README.md:94-95](), [README.md:127-138]()

## Datasets and Performance

MAXIM's deraining capability is trained and evaluated on two primary datasets:

### Rain13k Dataset
- **Purpose**: Rain streak removal
- **Composition**: Combines Rain100H, Rain100L, Rain12, Rain1400, and Rain12600 datasets
- **Performance**: 33.24 PSNR, 0.933 SSIM

### Raindrop Dataset
- **Purpose**: Raindrop removal from camera lenses
- **Composition**: Real-world images with water droplets on glass surfaces
- **Performance**: 31.87 PSNR, 0.935 SSIM

| Task | Dataset | PSNR | SSIM | Model | Parameters | FLOPs | Checkpoint |
|------|---------|------|------|-------|------------|-------|------------|
| Rain Streak Removal | Rain13k | 33.24 | 0.933 | MAXIM-2S | 14.1M | 216G | [link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Deraining/Rain13k) |
| Raindrop Removal | Raindrop | 31.87 | 0.935 | MAXIM-2S | 14.1M | 216G | [link](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Deraining/Raindrop) |

The model achieves state-of-the-art performance on multiple deraining benchmarks including Rain100H, Rain100L, Test100, Test2800, and Test1200.

Sources: [README.md:94-95](), [README.md:11-15]()

## Technical Implementation

### Multi-Axis MLP for Deraining

```mermaid
flowchart TD
    Input["Input Features"] --> SplitDim["feature_splitting()"]
    SplitDim --> GridMLP["grid_gmlp_layer()"]
    SplitDim --> BlockMLP["block_gmlp_layer()"]
    
    GridMLP --> Global["Global Feature Extraction"]
    BlockMLP --> Local["Local Feature Extraction"]
    
    Global --> Fusion["feature_fusion()"]
    Local --> Fusion
    
    Fusion --> Output["Output Features"]
```

The Multi-Axis MLP architecture is particularly effective for deraining because:

1. The grid-based MLP captures global rain patterns and overall image structure
2. The block-based MLP focuses on local details and fine rain elements
3. This dual processing allows effective separation of rain features from underlying image content

Sources: [README.md:64]()

### Processing Pipeline

```mermaid
flowchart LR
    subgraph "run_eval.py"
        CLI["CLI Arguments"]
        TaskSelection["--task Deraining"]
        CheckpointPath["--ckpt_path"]
        InputDir["--input_dir"]
        OutputDir["--output_dir"]
    end
    
    CLI --> LoadImage["Load Image"]
    LoadImage --> Preprocess["Pad & Normalize"]
    Preprocess --> MAXIM["MAXIM_Deraining Model"]
    MAXIM --> Postprocess["Restore Image"]
    Postprocess --> SaveOutput["Save Result"]
    
    CheckpointPath --> |"Load Weights"| MAXIM
    InputDir --> LoadImage
    OutputDir --> SaveOutput
```

Sources: [README.md:127-138]()

## Usage Guide

### Using Pre-trained Models

To use the pre-trained models for deraining tasks:

For rain streak removal:
```
python3 maxim/run_eval.py --task Deraining --ckpt_path ${RAIN13K_CKPT_PATH} \
  --input_dir maxim/images/Deraining --output_dir maxim/images/Results --has_target=False
```

For raindrop removal:
```
python3 maxim/run_eval.py --task Deraining --ckpt_path ${RAINDROP_CKPT_PATH} \
  --input_dir maxim/images/Deraining --output_dir maxim/images/Results --has_target=False
```

Sources: [README.md:127-138]()

### Online Demos

The deraining capability can be accessed through:

1. **Hugging Face Space**: For online image deraining without local setup
   - URL: https://huggingface.co/spaces/sayakpaul/rain13k-deraining-maxim
   
2. **Replicate Web Demo**: For testing with custom images
   - URL: https://replicate.com/google-research/maxim

Sources: [README.md:44](), [README.md:57]()

## Examples

Visual comparison on various deraining benchmarks shows MAXIM's effectiveness at removing both rain streaks and raindrops while preserving image details.

The results gallery contains sample outputs:
- Rain13k (rain streak) results: [link](https://console.cloud.google.com/storage/browser/gresearch/maxim/results/Deraining/Rain13k/)
- Raindrop results: [link](https://console.cloud.google.com/storage/browser/gresearch/maxim/results/Deraining/Raindrop/)

Sources: [README.md:199-208]()

## Integration with Other MAXIM Components

```mermaid
flowchart TD
    subgraph "MAXIM Framework"
        CoreModels["models/maxim.py"] --> |"Implements"| TaskModels["Task-Specific Models"]
        
        TaskModels --> Denoising["DenoiseMAXIM()"]
        TaskModels --> Deblurring["DeblurMAXIM()"]
        TaskModels --> Deraining["DerainingMAXIM()"]
        TaskModels --> Dehazing["DehazeMAXIM()"]
        TaskModels --> Enhancement["EnhanceMAXIM()"]
        
        Deraining --> RainStreaks["Rain13k Model"]
        Deraining --> RainDrops["Raindrop Model"]
        
        Interface["run_eval.py"] --> |"Loads"| Deraining
        Demos["Hugging Face Space/Replicate"] --> |"Uses"| Deraining
    end
```

Sources: [README.md:38-45](), [README.md:57]()

---

# Page: Dehazing

# Dehazing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [maxim/images/Dehazing/input/0010_0.95_0.16.png](maxim/images/Dehazing/input/0010_0.95_0.16.png)
- [maxim/images/Dehazing/input/0014_0.8_0.12.png](maxim/images/Dehazing/input/0014_0.8_0.12.png)

</details>



## Purpose and Scope

This document covers the image dehazing functionality within the MAXIM (Multi-Axis MLP for Image Processing) system. Image dehazing refers to the process of removing haze, fog, or smoke from digital images to enhance visibility and improve image quality. For information about other image processing tasks like denoising, see [Denoising](#3.1), deblurring, see [Deblurring](#3.2), or image enhancement, see [Enhancement](#3.5).

Sources: [README.md:96-97]()

## Overview of Dehazing in MAXIM

The MAXIM system implements image dehazing using the MAXIM-2S model architecture with 14.1M parameters and 216G FLOPs. The dehazing functionality is separated into two specialized models - one for indoor scenes and another for outdoor environments - each trained on different datasets to handle the unique characteristics of haze in these settings.

```mermaid
flowchart TD
    subgraph "MAXIM Dehazing System"
        Input["Hazy Image Input"] --> Preprocessing["Preprocessing Module"]
        Preprocessing --> ModelSelection["Model Selection"]
        
        ModelSelection --> IndoorModel["Indoor Dehazing Model (MAXIM-2S)"]
        ModelSelection --> OutdoorModel["Outdoor Dehazing Model (MAXIM-2S)"]
        
        IndoorModel --> Postprocessing["Postprocessing Module"]
        OutdoorModel --> Postprocessing
        
        Postprocessing --> Output["Dehazed Image Output"]
    end
```

Sources: [README.md:96-97]()

## Performance Metrics

The MAXIM dehazing models achieve state-of-the-art performance on standard dehazing benchmarks:

| Dataset | Model | PSNR | SSIM | Parameters | FLOPs |
|---------|-------|------|------|------------|-------|
| RESIDE-Indoor | MAXIM-2S | 38.11 | 0.991 | 14.1M | 216G |
| RESIDE-Outdoor | MAXIM-2S | 34.19 | 0.985 | 14.1M | 216G |

Sources: [README.md:96-97]()

## Dehazing Architecture and Implementation

MAXIM implements dehazing using the MAXIM-2S model architecture, which leverages Multi-Axis MLP blocks in a UNet-like structure. The model processes hazy images through a series of encoder-decoder blocks with skip connections.

```mermaid
graph TD
    subgraph "MAXIM-2S Dehazing Model Architecture"
        Input["Hazy Image"] --> Encoder["Encoder Blocks"]
        Encoder --> Bottleneck["Bottleneck"]
        Bottleneck --> Decoder["Decoder Blocks"]
        Encoder -- "Skip Connections" --> CrossGating["Cross-Gating Blocks"]
        CrossGating --> Decoder
        Decoder --> Output["Dehazed Image"]
    end
    
    subgraph "Multi-Axis MLP Block"
        InputFeatures["Input Features"] --> GridMLPLayer["Grid MLP Layer (Global Mixing)"]
        InputFeatures --> BlockMLPLayer["Block MLP Layer (Local Mixing)"]
        GridMLPLayer --> FeatureCombination["Feature Combination"]
        BlockMLPLayer --> FeatureCombination
        FeatureCombination --> OutputFeatures["Output Features"]
    end
```

Sources: [README.md:62-64]()

## Datasets

The MAXIM dehazing models are trained on standard benchmarks:

1. **RESIDE-Indoor**: A dataset containing synthesized hazy indoor images with corresponding ground truth clear images.

2. **RESIDE-Outdoor**: A dataset containing synthesized hazy outdoor images with corresponding ground truth clear images.

These datasets provide paired examples of hazy and clear images, allowing the model to learn the mapping between them through supervised learning.

Sources: [README.md:96-97]()

## Usage Instructions

### Command Line Interface

To use the MAXIM dehazing functionality via the command line interface:

```
# For Indoor Dehazing
python3 maxim/run_eval.py --task Dehazing --ckpt_path ${REDISE_INDOOR_CKPT_PATH} \
  --input_dir maxim/images/Dehazing --output_dir maxim/images/Results --has_target=False

# For Outdoor Dehazing
python3 maxim/run_eval.py --task Dehazing --ckpt_path ${REDISE_OUTDOOR_CKPT_PATH} \
  --input_dir maxim/images/Dehazing --output_dir maxim/images/Results --has_target=False
```

Where:
- `--task Dehazing`: Specifies the dehazing task
- `--ckpt_path`: Path to the checkpoint file for the pre-trained model
- `--input_dir`: Directory containing input hazy images
- `--output_dir`: Directory where dehazed images will be saved
- `--has_target=False`: Indicates that ground truth images are not available

Sources: [README.md:143-154]()

### Dehazing Workflow

```mermaid
flowchart LR
    subgraph "Dehazing Workflow"
        Input["Input Hazy Image"] --> Preprocess["run_eval.py Preprocessing"]
        Preprocess --> |"Even shape padding"| Padding1["make_shapes_even()"]
        Preprocess --> |"Pad to multiple of 64"| Padding2["pad_factor()"]
        Preprocess --> |"Expand dimensions"| BatchDim["tf.expand_dims()"]
        
        BatchDim --> ModelInference["MAXIM Model Inference"]
        
        ModelInference --> Postprocess["run_eval.py Postprocessing"]
        Postprocess --> |"Extract outputs"| ExtractOutput["extract_outputs()"]
        Postprocess --> |"Remove padding"| Unpadding["unpad_image()"]
        Postprocess --> |"Clip values"| ClipValues["tf.clip_by_value()"]
        
        ClipValues --> Output["Dehazed Output Image"]
    end
```

Sources: [README.md:143-154]()

## Deployment Options

The MAXIM dehazing models can be deployed and used in several ways:

1. **Colab Notebook**: Interactive demo for testing dehazing on custom images

2. **Hugging Face Spaces**:
   - Indoor dehazing: https://huggingface.co/spaces/sayakpaul/sots-indoor-dehazing-maxim
   - Outdoor dehazing: https://huggingface.co/spaces/sayakpaul/sots-outdoor-dehazing-maxim

3. **Replicate Web Demo**: Web interface for testing dehazing

4. **Python API**: For programmatic access and integration into other applications

```mermaid
graph TD
    subgraph "Dehazing Deployment Options"
        MAXIMDehazing["MAXIM Dehazing Models"]
        
        MAXIMDehazing --> Colab["Colab Notebook Demo"]
        MAXIMDehazing --> HFSpaces["Hugging Face Spaces"]
        MAXIMDehazing --> Replicate["Replicate Web Demo"]
        MAXIMDehazing --> CLI["Command Line Interface (run_eval.py)"]
        MAXIMDehazing --> API["Python API (predict.py)"]
        
        HFSpaces --> IndoorSpace["sots-indoor-dehazing-maxim"]
        HFSpaces --> OutdoorSpace["sots-outdoor-dehazing-maxim"]
    end
```

Sources: [README.md:39-45](), [README.md:56-59]()

## Pre-trained Models

Pre-trained models for both indoor and outdoor dehazing are available:

| Environment | Checkpoint Path | Output Examples |
|-------------|----------------|----------------|
| Indoor | [SOTS-Indoor checkpoint](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Dehazing/SOTS-Indoor) | [Indoor dehazing examples](https://console.cloud.google.com/storage/browser/gresearch/maxim/results/Dehazing/RESIDE-Indoor/) |
| Outdoor | [SOTS-Outdoor checkpoint](https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Dehazing/SOTS-Outdoor) | [Outdoor dehazing examples](https://console.cloud.google.com/storage/browser/gresearch/maxim/results/Dehazing/RESIDE-Outdoor/) |

Sources: [README.md:96-97]()

## Example Results

The MAXIM dehazing models can significantly improve the visibility and quality of hazy images, as demonstrated in the results available in the repository. Typical improvements include:

- Increased contrast and visibility
- Recovery of color information
- Removal of atmospheric scatter effects
- Preservation of fine details

For visual examples, refer to the image links provided in the pre-trained models section.

Sources: [README.md:211-215]()

---

# Page: Enhancement

# Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the image enhancement capabilities within the MAXIM framework. Image enhancement refers to the task of improving the visual quality of images by adjusting properties such as brightness, contrast, color balance, and sharpness. In MAXIM, enhancement focuses on two primary applications:

1. Low-light image enhancement
2. Photo retouching (color enhancement)

For information about other image restoration tasks like denoising, deblurring, deraining, or dehazing, please refer to their respective documentation sections ([Denoising](#3.1), [Deblurring](#3.2), [Deraining](#3.3), [Dehazing](#3.4)).

Sources: [README.md:98-99]()

## Overview of Image Enhancement in MAXIM

Image enhancement in MAXIM addresses the challenge of improving visually degraded images, specifically focusing on low-light conditions and color/tone adjustments. Unlike other restoration tasks that remove specific artifacts (like noise, blur, or rain), enhancement aims to holistically improve image quality by adjusting multiple visual properties simultaneously.

```mermaid
flowchart TD
    subgraph "Enhancement Tasks"
        LowLight["Low-light Enhancement<br>(LOL dataset)"]
        Retouching["Photo Retouching<br>(FiveK dataset)"]
    end
    
    Input["Input Image"] --> MAXIM["MAXIM-2S Model<br>14.1M parameters<br>216G FLOPs"]
    MAXIM --> Enhancement["Enhanced Output"]
    
    LowLight -.- MAXIM
    Retouching -.- MAXIM
    
    subgraph "Enhancement Results"
        MetricsLOL["LOL Performance:<br>PSNR: 23.43, SSIM: 0.863"]
        MetricsFiveK["FiveK Performance:<br>PSNR: 26.15, SSIM: 0.945"]
    end
    
    LowLight -.-> MetricsLOL
    Retouching -.-> MetricsFiveK
```

Sources: [README.md:98-99]()

## Enhancement Tasks

### Low-Light Enhancement

Low-light enhancement focuses on improving images captured in poorly lit environments. These images typically suffer from:
- Inadequate brightness
- Low contrast
- Poor visibility of details
- Color distortion
- Increased noise

The LOL (Low-Light) dataset is used for training and evaluating low-light enhancement. The MAXIM-2S model achieves a PSNR of 23.43 and SSIM of 0.863 on this dataset.

### Photo Retouching

Photo retouching involves adjusting color, contrast, and tone to improve the overall aesthetic appeal of an image. This task is similar to what professional photographers do in post-processing.

The FiveK (MIT-Adobe 5K) dataset is used for this task, which contains 5,000 RAW images, each with multiple retouched versions by expert photographers. MAXIM-2S achieves a PSNR of 26.15 and SSIM of 0.945 on this dataset.

Sources: [README.md:98-99](), [README.md:159-170]()

## Enhancement Pipeline

The following diagram illustrates the image enhancement pipeline within MAXIM:

```mermaid
flowchart LR
    Input["Input Image"] --> Preproc["Preprocessing"]
    Preproc --> |"1. Make dimensions even"| Padding1["Even padding"]
    Preproc --> |"2. Pad to multiple of 64"| Padding2["Mod padding"]
    Preproc --> |"3. Add batch dimension"| BatchFormat["Batch formatting"]
    
    BatchFormat --> MAXIM["MAXIM-2S Model"]
    
    subgraph "MAXIM Enhancement Model"
        Encoder["Encoder"] --> Bottleneck["Bottleneck"]
        Bottleneck --> Decoder["Decoder"]
        Encoder -- "Skip Connections" --> CrossGating["Cross-Gating Block"]
        CrossGating --> Decoder
    end
    
    MAXIM --> Postproc["Postprocessing"]
    Postproc --> |"1. Handle multi-scale outputs"| Extract["Output extraction"]
    Postproc --> |"2. Remove padding"| Unpad["Unpadding"]
    Postproc --> |"3. Clip values to [0,1]"| Clip["Value clipping"]
    
    Clip --> Output["Enhanced Image"]
```

Sources: [README.md:98-99](), [README.md:159-170]()

## Model Architecture for Enhancement

MAXIM uses a specialized Multi-Axis MLP architecture for enhancement tasks. The MAXIM-2S variant (smaller than MAXIM-3S) is employed for both enhancement tasks, offering a good balance between performance and computational efficiency.

```mermaid
graph TD
    subgraph "MAXIM-2S Enhancement Model"
        Input["Input Image"] --> UNet["UNet-like Architecture"]
        
        subgraph "Feature Extraction"
            Encoder["Encoder with Multi-Axis MLP Blocks"]
            Bottleneck["Bottleneck Blocks"]
            Decoder["Decoder with Multi-Axis MLP Blocks"]
        end
        
        UNet --> Output["Enhanced Output"]
        
        Input --> Encoder
        Encoder --> Bottleneck
        Bottleneck --> Decoder
        Encoder -- "Skip Connections via<br>Cross-Gating Blocks" --> Decoder
        Decoder --> Output
        
        subgraph "Multi-Axis MLP Block"
            GridMLP["Grid gMLP Layer<br>(Global spatial mixing)"]
            BlockMLP["Block gMLP Layer<br>(Local spatial mixing)"]
            
            GridMLP --> FeatureCombine["Feature Combination"]
            BlockMLP --> FeatureCombine
        end
    end
```

Sources: [README.md:98-99]()

## Usage

### Running Enhancement Inference

To perform image enhancement with MAXIM, you need to:

1. Download the appropriate checkpoint for your enhancement task
2. Run the evaluation script with the correct parameters

#### For Low-Light Enhancement:

```
python3 maxim/run_eval.py --task Enhancement --ckpt_path ${LOL_CKPT_PATH} \
  --input_dir maxim/images/Enhancement --output_dir maxim/images/Results --has_target=False
```

#### For Photo Retouching:

```
python3 maxim/run_eval.py --task Enhancement --ckpt_path ${FIVEK_CKPT_PATH} \
  --input_dir maxim/images/Enhancement --output_dir maxim/images/Results --has_target=False
```

Sources: [README.md:159-170]()

### Online Demos

Several online demos are available for testing MAXIM's enhancement capabilities:

1. **Colab Demo**: An interactive Jupyter notebook that allows you to run enhancement on your own images.
2. **Replicate Web Demo**: A web interface for quick testing.
3. **Hugging Face Spaces**:
   - Low-light enhancement: https://huggingface.co/spaces/sayakpaul/lol-enhancement-maxim
   - Image retouching: https://huggingface.co/spaces/sayakpaul/fivek-retouching-maxim

Sources: [README.md:38-45](), [README.md:47-49](), [README.md:56-59]()

## Performance and Results

MAXIM-2S delivers state-of-the-art performance for image enhancement tasks:

| Task | Dataset | PSNR | SSIM | Model | Parameters | FLOPs | 
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| Low-Light Enhancement | LOL | 23.43 | 0.863 | MAXIM-2S | 14.1M | 216G |
| Photo Retouching | FiveK | 26.15 | 0.945 | MAXIM-2S | 14.1M | 216G |

The performance metrics show that MAXIM is particularly effective at photo retouching tasks, where it achieves a very high SSIM score (0.945), indicating excellent perceptual similarity to expert-retouched photos.

### Visual Results

For visual examples of enhancement results, pre-processed images are available at:
- Low-light enhancement: https://console.cloud.google.com/storage/browser/gresearch/maxim/results/Enhancement/LOL/
- Photo retouching: https://console.cloud.google.com/storage/browser/gresearch/maxim/results/Enhancement/FiveK/

The enhancement results show significant improvements in:
- Brightness and visibility (for low-light images)
- Color balance and tone (for retouching)
- Overall image aesthetics

Sources: [README.md:98-99](), [README.md:217-221]()

## Technical Considerations

When using MAXIM for enhancement tasks, keep in mind:

1. **Model Size**: MAXIM-2S (14.1M parameters) is used for enhancement, which is smaller than MAXIM-3S (22.2M parameters) used for other tasks like denoising and deblurring.

2. **Computational Requirements**: Despite the smaller model size, enhancement still requires significant computational resources (216G FLOPs).

3. **Task-Specific Checkpoints**: Be sure to use the appropriate pre-trained checkpoint for your specific enhancement task (LOL vs. FiveK).

4. **Image Preprocessing**: For optimal results, ensure your input images are properly formatted and within the expected range.

Sources: [README.md:98-99](), [README.md:159-170]()

## Available Checkpoints

Pre-trained checkpoints for enhancement tasks are available at:

- Low-light enhancement (LOL): https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Enhancement/LOL
- Photo retouching (FiveK): https://console.cloud.google.com/storage/browser/gresearch/maxim/ckpt/Enhancement/FiveK

Sources: [README.md:98-99]()

---

# Page: Using MAXIM

# Using MAXIM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [maxim/predict.py](maxim/predict.py)

</details>



This document provides a comprehensive guide on how to use the MAXIM (Multi-Axis MLP for Image Processing) system for various image processing tasks. You'll learn about the available interfaces, supported tasks, and step-by-step instructions for processing images using MAXIM.

For an overview of the MAXIM architecture, see [Overview](#1). For installation instructions, see [Installation and Setup](#2). For specific image processing tasks, see [Image Processing Tasks](#3).

## Interfaces for Using MAXIM

MAXIM provides several interfaces for using its image processing capabilities:

MAXIM Usage Interfaces:
```mermaid
graph TD
    InputImage["Input Image"] --> Methods
    
    subgraph "Methods for Using MAXIM"
        Methods --> CLI["Command Line Interface\nrun_eval.py"]
        Methods --> API["Python API\npredict.py"]
        Methods --> Demo["Interactive Demos"]
        
        Demo --> Colab["Colab Notebook"]
        Demo --> Replicate["Replicate Web Demo"]
        Demo --> HF["Hugging Face Spaces"]
    end
    
    CLI --> Processing
    API --> Processing
    Demo --> Processing
    
    subgraph "Processing"
        Processing --> Preprocess["Preprocessing\npadding, normalization"]
        Preprocess --> ModelInference["Model Inference"]
        ModelInference --> Postprocess["Postprocessing\nunpadding, clipping"]
    end
    
    Postprocess --> OutputImage["Output Image"]
```

Sources: [README.md:104-171](). [maxim/predict.py:85-148]()

### Command Line Interface

The `run_eval.py` script provides a command-line interface for running inference on images:

```bash
python3 maxim/run_eval.py --task <TASK> --ckpt_path <CHECKPOINT_PATH> \
  --input_dir <INPUT_DIRECTORY> --output_dir <OUTPUT_DIRECTORY> --has_target=False
```

Parameters:
- `--task`: Image processing task (Denoising, Deblurring, Deraining, Dehazing, Enhancement)
- `--ckpt_path`: Path to the pre-trained model checkpoint
- `--input_dir`: Directory containing input images
- `--output_dir`: Directory to save output images
- `--has_target`: Whether input directory contains target images (default: False)

Sources: [README.md:104-171]()

### Prediction API

For programmatic use, MAXIM provides a Python API through the `predict.py` module:

```python
from maxim.predict import Predictor

predictor = Predictor()
predictor.setup()

output_path = predictor.predict(
    model="Image Denoising",
    image="path/to/input/image.jpg"
)
```

The `predict` method takes:
- `model`: Selected model type (string)
- `image`: Path to the input image

Available model options:
| Model Type | Description |
|------------|-------------|
| Image Denoising | For removing noise from images |
| Image Deblurring (GoPro) | For removing blur trained on GoPro dataset |
| Image Deblurring (REDS) | For removing blur trained on REDS dataset |
| Image Deblurring (RealBlur_R) | For removing blur from RealBlur_R dataset |
| Image Deblurring (RealBlur_J) | For removing blur from RealBlur_J dataset |
| Image Deraining (Rain streak) | For removing rain streaks |
| Image Deraining (Rain drop) | For removing rain drops |
| Image Dehazing (Indoor) | For removing haze from indoor scenes |
| Image Dehazing (Outdoor) | For removing haze from outdoor scenes |
| Image Enhancement (Low-light) | For enhancing low-light images |
| Image Enhancement (Retouching) | For photo retouching |

Sources: [maxim/predict.py:41-148]()

### Interactive Demos

MAXIM offers several interactive demos:

1. **Colab Notebook**: An interactive Python notebook for trying MAXIM
   - Access via the "Open In Colab" badge in the README
   
2. **Replicate Web Demo**: A web interface for quickly testing MAXIM
   - Allows uploading your own images

3. **Hugging Face Spaces**: Task-specific demos
   - Separate demos available for denoising, deblurring, deraining, dehazing, and enhancement

Sources: [README.md:46-59]()

## Image Processing Pipeline

MAXIM processes images through the following standard pipeline:

```mermaid
flowchart LR
    Input["Input Image"] --> Preprocessing
    
    subgraph "Preprocessing"
        Preprocessing --> Norm["Normalize to [0,1]"]
        Norm --> EvenPad["make_shape_even()"]
        EvenPad --> ModPad["mod_padding_symmetric()"]
        ModPad --> BatchDim["Add Batch Dimension"]
    end
    
    BatchDim --> Model["MAXIM Model Inference"]
    
    Model --> Postprocessing
    
    subgraph "Postprocessing"
        Postprocessing --> Extract["Extract Output"]
        Extract --> Unpad["Remove Padding"]
        Unpad --> Clip["Clip to [0,1]"]
        Clip --> Scale["Scale to [0,255]"]
    end
    
    Scale --> Output["Output Image"]
```

Sources: [maxim/predict.py:112-146]()

### Key Processing Steps

1. **Preprocessing**:
   - The input image is normalized to the range [0, 1]
   - `make_shape_even()` pads images to have even dimensions
   - `mod_padding_symmetric()` adds padding to make dimensions multiples of 64
   - Batch dimension is added to match model input requirements

2. **Model Inference**:
   - The appropriate MAXIM model processes the image based on the selected task

3. **Postprocessing**:
   - Multi-scale outputs are handled
   - Padding is removed to restore original dimensions
   - Pixel values are clipped to [0, 1] and scaled to [0, 255]

Sources: [maxim/predict.py:112-146]()

## Tasks and Models

MAXIM provides pre-trained models for different image processing tasks:

```mermaid
graph TD
    subgraph "TaskModelMapping"
        subgraph "Image Processing Tasks"
            Denoising["Denoising\nSIDD, DND"]
            Deblurring["Deblurring\nGoPro, HIDE, REDS, RealBlur"]
            Deraining["Deraining\nRain13k, Raindrop"]
            Dehazing["Dehazing\nRESIDE-Indoor, RESIDE-Outdoor"]
            Enhancement["Enhancement\nLOL, FiveK"]
        end
        
        subgraph "Pre-trained Models"
            MAXIM3S["MAXIM-3S\n22.2M params, 339G FLOPs"]
            MAXIM2S["MAXIM-2S\n14.1M params, 216G FLOPs"]
        end
        
        MAXIM3S --> Denoising
        MAXIM3S --> Deblurring
        MAXIM2S --> Deraining
        MAXIM2S --> Dehazing
        MAXIM2S --> Enhancement
    end
```

Sources: [README.md:80-99]()

## Code Component Relationships

The following diagram shows the relationships between the main MAXIM code components:

```mermaid
graph TD
    subgraph "MAXIMCodeStructure"
        subgraph "User Interfaces"
            RunEval["run_eval.py\nCommand Line Interface"]
            PredictAPI["predict.py\nPrediction API"]
            Demos["Interactive Demos\nColab, Replicate, HF Spaces"]
        end
        
        subgraph "Core Implementation"
            Model["Model Implementation\nmodels/maxim.py"]
            ModelVariants["Model Variants Dict\n_MODEL_VARIANT_DICT"]
            PreprocessUtils["Preprocessing Utilities\nmake_shape_even(), mod_padding_symmetric()"]
            ModelConfigs["Model Configurations\n_MODEL_CONFIGS"]
        end
        
        RunEval --> Model
        RunEval --> ModelVariants
        RunEval --> PreprocessUtils
        
        PredictAPI --> Model
        PredictAPI --> ModelVariants
        PredictAPI --> PreprocessUtils
        PredictAPI --> ModelConfigs
        
        Demos --> PredictAPI
    end
```

Sources: [maxim/predict.py:28-39](), [README.md:107-170]()

## Task-Specific Usage

### Denoising

To run image denoising using the command line:

```bash
python3 maxim/run_eval.py --task Denoising --ckpt_path ${SIDD_CKPT_PATH} \
  --input_dir maxim/images/Denoising --output_dir maxim/images/Results --has_target=False
```

Model details:
- Variant: MAXIM-3S
- Parameters: 22.2M
- FLOPs: 339G
- Datasets: SIDD, DND

Sources: [README.md:107-113]()

### Deblurring

To run image deblurring using the command line:

```bash
python3 maxim/run_eval.py --task Deblurring --ckpt_path ${GOPRO_CKPT_PATH} \
  --input_dir maxim/images/Deblurring --output_dir maxim/images/Results --has_target=False
```

Multiple checkpoint options:
- GoPro
- HIDE
- REDS
- RealBlur-R
- RealBlur-J

Model details:
- Variant: MAXIM-3S
- Parameters: 22.2M
- FLOPs: 339G

Sources: [README.md:116-122]()

### Deraining

To run rain streak removal:

```bash
python3 maxim/run_eval.py --task Deraining --ckpt_path ${RAIN13K_CKPT_PATH} \
  --input_dir maxim/images/Deraining --output_dir maxim/images/Results --has_target=False
```

To run rain drop removal:

```bash
python3 maxim/run_eval.py --task Deraining --ckpt_path ${RAINDROP_CKPT_PATH} \
  --input_dir maxim/images/Deraining --output_dir maxim/images/Results --has_target=False
```

Model details:
- Variant: MAXIM-2S
- Parameters: 14.1M
- FLOPs: 216G

Sources: [README.md:125-138]()

### Dehazing

To run indoor dehazing:

```bash
python3 maxim/run_eval.py --task Dehazing --ckpt_path ${REDISE_INDOOR_CKPT_PATH} \
  --input_dir maxim/images/Dehazing --output_dir maxim/images/Results --has_target=False
```

To run outdoor dehazing:

```bash
python3 maxim/run_eval.py --task Dehazing --ckpt_path ${REDISE_OUTDOOR_CKPT_PATH} \
  --input_dir maxim/images/Dehazing --output_dir maxim/images/Results --has_target=False
```

Model details:
- Variant: MAXIM-2S
- Parameters: 14.1M
- FLOPs: 216G

Sources: [README.md:141-154]()

### Enhancement

To run low-light enhancement:

```bash
python3 maxim/run_eval.py --task Enhancement --ckpt_path ${LOL_CKPT_PATH} \
  --input_dir maxim/images/Enhancement --output_dir maxim/images/Results --has_target=False
```

To run photo retouching:

```bash
python3 maxim/run_eval.py --task Enhancement --ckpt_path ${FIVEK_CKPT_PATH} \
  --input_dir maxim/images/Enhancement --output_dir maxim/images/Results --has_target=False
```

Model details:
- Variant: MAXIM-2S
- Parameters: 14.1M
- FLOPs: 216G

Sources: [README.md:157-170]()

## Practical Examples

### Example 1: Using the Command Line Interface

To denoise an image using MAXIM from the command line:

1. Download the SIDD denoising checkpoint
2. Place your noisy images in an input directory
3. Run:
   ```bash
   python3 maxim/run_eval.py --task Denoising --ckpt_path path/to/sidd_checkpoint.npz \
     --input_dir path/to/input_images --output_dir path/to/output_directory --has_target=False
   ```
4. Find the denoised results in your output directory

Sources: [README.md:107-113]()

### Example 2: Using the Python API

To deblur an image using the MAXIM Python API:

```python
from maxim.predict import Predictor

# Initialize the predictor
predictor = Predictor()
predictor.setup()

# Process an image
output_path = predictor.predict(
    model="Image Deblurring (GoPro)",
    image="path/to/blurry_image.jpg"
)

# output_path now contains the path to the deblurred image
print(f"Processed image saved to: {output_path}")
```

Sources: [maxim/predict.py:85-148]()

### Example 3: Using Interactive Demos

For quick testing without local installation:

1. Open the [Colab Notebook](https://colab.research.google.com/github/google-research/maxim/blob/master/colab_inference_demo.ipynb)
2. Upload your image
3. Select the desired processing task
4. Run the notebook cells to process your image
5. Download the result

Alternatively, use the Replicate web demo for a simpler interface with similar functionality.

Sources: [README.md:46-59]()

## Performance and Requirements

- **Hardware Requirements**: 
  - GPU recommended for faster processing
  - Memory requirements increase with image resolution

- **Model Performance**:
  - MAXIM-3S (22.2M params, 339G FLOPs): Used for denoising and deblurring
  - MAXIM-2S (14.1M params, 216G FLOPs): Used for deraining, dehazing, and enhancement
  - Processing time depends on image size and hardware capabilities

Sources: [README.md:80-99]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [maxim/run_eval.py](maxim/run_eval.py)

</details>



This document provides a comprehensive guide to using the command line interface (CLI) for the MAXIM (Multi-Axis MLP for Image Processing) system. The CLI is implemented in the `run_eval.py` script and allows users to evaluate pre-trained MAXIM models on different image processing tasks.

For information about using the Python API for programmatic access, see [Prediction API](#4.2).

## Overview

The MAXIM Command Line Interface is designed to provide a straightforward way to run inference with pre-trained models for various image restoration and enhancement tasks. The CLI handles all aspects of the inference pipeline, including:

1. Loading model checkpoints
2. Processing input images
3. Running inference with the appropriate model variant
4. Post-processing outputs
5. Saving results and calculating metrics (if ground truth is available)

```mermaid
flowchart TD
    subgraph "MAXIM Command Line Interface"
        CLI["run_eval.py script"]
        CLI --> |"1. Parse args"| ParseArgs["Process command arguments"]
        ParseArgs --> |"2. Load model"| LoadModel["Load appropriate model variant"]
        LoadModel --> |"3. Process images"| ProcessImages["Process input images"]
        ProcessImages --> |"4. Calculate metrics"| Metrics["Calculate metrics (optional)"]
        ProcessImages --> |"5. Save results"| SaveResults["Save processed images"]
    end
    
    subgraph "Input/Output"
        InputDir["Input directory\n(input/target folders)"] --> CLI
        CLI --> OutputDir["Output directory\n(processed images)"]
    end
    
    subgraph "Models"
        ModelCheckpoints["Pre-trained checkpoints"] --> LoadModel
    end
```

Sources: [maxim/run_eval.py:15-420](), [README.md:104-171]()

## CLI Arguments

The command line interface provides several arguments to customize the evaluation process:

| Argument | Description | Type | Default | Required |
|----------|-------------|------|---------|----------|
| `--task` | Image processing task to perform | Enum | 'Denoising' | Yes |
| `--ckpt_path` | Path to model checkpoint | String | N/A | Yes |
| `--input_dir` | Input directory containing images | String | N/A | Yes |
| `--output_dir` | Output directory for processed images | String | N/A | Yes |
| `--has_target` | Whether ground truth images are available | Boolean | True | No |
| `--save_images` | Whether to save processed images | Boolean | True | No |
| `--geometric_ensemble` | Whether to use ensemble inference | Boolean | False | No |

Sources: [maxim/run_eval.py:32-43]()

## Task-Model Mapping

MAXIM provides different model variants optimized for specific image processing tasks:

```mermaid
graph TD
    subgraph "Tasks and Model Variants"
        Task["Task Selection\n(--task flag)"] --> |"Denoising"| Denoising["MAXIM-3S\n(22.2M params, 339G FLOPs)"]
        Task --> |"Deblurring"| Deblurring["MAXIM-3S\n(22.2M params, 339G FLOPs)"]
        Task --> |"Deraining"| Deraining["MAXIM-2S\n(14.1M params, 216G FLOPs)"]
        Task --> |"Dehazing"| Dehazing["MAXIM-2S\n(14.1M params, 216G FLOPs)"]
        Task --> |"Enhancement"| Enhancement["MAXIM-2S\n(14.1M params, 216G FLOPs)"]
    end
```

Sources: [maxim/run_eval.py:46-53](), [README.md:85-99]()

## Image Processing Pipeline

When you run the CLI, the following image processing pipeline is automatically executed:

```mermaid
flowchart LR
    Input["Input Image"] --> Preprocess["Preprocessing"]
    
    subgraph "Preprocessing"
        direction TB
        MakeEven["make_shape_even\nEnsure even dimensions"] --> ModPadding["mod_padding_symmetric\nPad to multiple of 64"]
        ModPadding --> AddBatch["Add batch dimension"]
        AddBatch --> Augment["Optional: Geometric augmentation\n(if --geometric_ensemble=True)"]
    end
    
    Preprocess --> ModelInference["Model Inference"]
    
    ModelInference --> Postprocess["Postprocessing"]
    
    subgraph "Postprocessing"
        direction TB
        GetOutput["Extract final output\n(handle multi-stage outputs)"] --> Deaugment["Optional: De-augmentation\n(if geometric_ensemble=True)"]
        Deaugment --> RemovePad["Remove padding\n(restore original dimensions)"]
    end
    
    Postprocess --> Output["Output Image"]
    
    Output --> |"If --save_images=True"| SaveImage["Save to output_dir"]
    Output --> |"If --has_target=True"| CalcPSNR["Calculate PSNR metrics"]
```

Sources: [maxim/run_eval.py:318-320](), [maxim/run_eval.py:348-406]()

## Directory Structure

The CLI expects a specific directory structure for input images:

```mermaid
graph TD
    InputDir["input_dir\n(specified by --input_dir)"] --> InputSubdir["input/\n(source images)"]
    InputDir --> |"Optional (if --has_target=True)"| TargetSubdir["target/\n(ground truth images)"]
    
    InputSubdir --> |"Contains"| SourceImages["Source images\n(JPG, PNG, etc.)"]
    TargetSubdir --> |"Contains"| GTImages["Ground truth images\n(same filenames as source)"]
    
    OutputDir["output_dir\n(specified by --output_dir)"] --> |"Stores"| ProcessedImages["Processed images"]
```

Sources: [maxim/run_eval.py:326-338]()

## Usage Examples

Below are examples of how to use the CLI for different image processing tasks. For each task, you'll need to download the corresponding pre-trained model checkpoint.

### Image Denoising

```bash
python3 maxim/run_eval.py --task Denoising --ckpt_path ${SIDD_CKPT_PATH} \
  --input_dir maxim/images/Denoising --output_dir maxim/images/Results --has_target=False
```

### Image Deblurring

```bash
python3 maxim/run_eval.py --task Deblurring --ckpt_path ${GOPRO_CKPT_PATH} \
  --input_dir maxim/images/Deblurring --output_dir maxim/images/Results --has_target=False
```

### Image Deraining

For rain streak removal:
```bash
python3 maxim/run_eval.py --task Deraining --ckpt_path ${RAIN13K_CKPT_PATH} \
  --input_dir maxim/images/Deraining --output_dir maxim/images/Results --has_target=False
```

For rain drop removal:
```bash
python3 maxim/run_eval.py --task Deraining --ckpt_path ${RAINDROP_CKPT_PATH} \
  --input_dir maxim/images/Deraining --output_dir maxim/images/Results --has_target=False
```

### Image Dehazing

For indoor dehazing:
```bash
python3 maxim/run_eval.py --task Dehazing --ckpt_path ${REDISE_INDOOR_CKPT_PATH} \
  --input_dir maxim/images/Dehazing --output_dir maxim/images/Results --has_target=False
```

For outdoor dehazing:
```bash
python3 maxim/run_eval.py --task Dehazing --ckpt_path ${REDISE_OUTDOOR_CKPT_PATH} \
  --input_dir maxim/images/Dehazing --output_dir maxim/images/Results --has_target=False
```

### Image Enhancement

For low-light enhancement:
```bash
python3 maxim/run_eval.py --task Enhancement --ckpt_path ${LOL_CKPT_PATH} \
  --input_dir maxim/images/Enhancement --output_dir maxim/images/Results --has_target=False
```

For photo retouching:
```bash
python3 maxim/run_eval.py --task Enhancement --ckpt_path ${FIVEK_CKPT_PATH} \
  --input_dir maxim/images/Enhancement --output_dir maxim/images/Results --has_target=False
```

Sources: [README.md:104-171]()

## Technical Details

### Code Structure and Functions

The main CLI script consists of several key components that handle different aspects of the inference process:

```mermaid
classDiagram
    class run_eval {
        +main() : Entry point
        +get_params() : Load model parameters
        +make_shape_even() : Ensure image has even dimensions
        +mod_padding_symmetric() : Pad image to be multiple of factor
        +save_img() : Save image to disk
        +calculate_psnr() : Calculate PSNR metric
        +augment_image() : Apply geometric augmentations
        +deaugment_image() : Reverse geometric augmentations
        +is_image_file() : Check valid image extensions
    }
    
    class "Model" {
        +apply() : Run inference
    }
    
    run_eval --> "Model" : uses
```

Sources: [maxim/run_eval.py:64-309](), [maxim/run_eval.py:320-416]()

### Evaluation Flow

When using the CLI, the evaluation follows this process:

1. Parse command line arguments
2. Load model parameters from checkpoint
3. Create output directory if saving images
4. For each image in the input directory:
   - Load the input image
   - Load the target image (if available)
   - Preprocess the image (make dimensions even, add padding)
   - Apply geometric augmentation (if enabled)
   - Run model inference
   - Handle multi-stage outputs
   - Remove padding to get original resolution
   - Calculate PSNR (if target is available)
   - Save processed image (if enabled)
5. Calculate and display average PSNR and standard deviation

Sources: [maxim/run_eval.py:320-416]()

## Advanced Features

### Geometric Ensemble Inference

The CLI supports geometric ensemble inference, which can improve the quality of results. When enabled with `--geometric_ensemble=True`, the image is processed in multiple geometric transformations (rotations and flips), and the results are averaged:

1. The input image is augmented using rotations and flips (8 variations)
2. Each augmented version is processed by the model
3. The results are de-augmented (rotated/flipped back) and averaged

This can lead to better results but increases processing time.

Sources: [maxim/run_eval.py:251-289]()

### Performance Evaluation

When ground truth images are available (`--has_target=True`), the CLI automatically calculates PSNR (Peak Signal-to-Noise Ratio) metrics for each image and reports the average PSNR and standard deviation:

```
average psnr = XX.XXXX
std psnr = X.XXXX
```

This allows for quantitative evaluation of the model's performance.

Sources: [maxim/run_eval.py:116-145](), [maxim/run_eval.py:412-415]()

## Troubleshooting

### Common Issues

1. **Incorrect Directory Structure**: Ensure your input directory contains an "input" subdirectory with source images, and optionally a "target" subdirectory if using `--has_target=True`.

2. **Memory Issues**: If you encounter memory issues, try processing smaller images or using a model variant with fewer parameters.

3. **CUDA Out of Memory**: For large images, consider splitting them into smaller patches or using CPU inference.

4. **Missing Checkpoint**: Make sure you've downloaded the correct pre-trained model checkpoint for your task.

---

# Page: Prediction API

# Prediction API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [maxim/predict.py](maxim/predict.py)

</details>



## Overview

The MAXIM Prediction API provides a programmatic interface for using the MAXIM (Multi-Axis MLP for Image Processing) models. This API makes it easy to incorporate MAXIM's image processing capabilities into applications, scripts, or other systems without having to handle low-level implementation details. For command-line usage, see [Command Line Interface](#4.1).

The API abstracts away the complexities of model loading, image preprocessing, running inference, and post-processing, allowing you to focus on using the enhanced images rather than implementing the restoration pipeline.

Sources: [maxim/predict.py:41-148]()

## Architecture and Integration

The Prediction API is designed to be a simple yet powerful interface to the MAXIM models. It serves as a bridge between applications and the underlying image processing capabilities.

### System Context Diagram

```mermaid
graph TD
    subgraph "External Applications"
        app1["Custom Python Applications"]
        app2["Web Services"]
        app3["Image Processing Pipelines"]
    end

    subgraph "MAXIM System"
        predict["Prediction API (predict.py)"]
        models["MAXIM Models (maxim.py)"]
        eval["Evaluation System (run_eval.py)"]
        
        predict --> models
        eval --> models
    end
    
    app1 --> predict
    app2 --> predict
    app3 --> predict
```

Sources: [maxim/predict.py:41-148](), [README.md:56-59]()

## API Components

The Prediction API is implemented in the `Predictor` class, which provides two main methods:

1. `setup()`: Initializes the models and loads parameters
2. `predict()`: Processes an input image with the selected model

### Class Structure

```mermaid
classDiagram
    class BasePredictor {
        <<External>>
    }
    
    class Predictor {
        +setup()
        +predict(model: str, image: Path)
        -params: dict
        -models: dict
    }
    
    BasePredictor <|-- Predictor
```

Sources: [maxim/predict.py:41-148]()

## Workflow

The Prediction API follows a clear workflow for processing images:

```mermaid
flowchart TD
    A["Input Image & Model Selection"] --> B["Setup (Load Models & Parameters)"]
    B --> C["Image Preprocessing"]
    C --> D["Model Inference"]
    D --> E["Output Post-processing"]
    E --> F["Return Enhanced Image"]
    
    subgraph "Image Preprocessing"
        C1["Convert to RGB"]
        C2["Normalize to [0,1]"]
        C3["Make dimensions even"]
        C4["Pad to multiples of 64"]
        C5["Add batch dimension"]
        
        C1 --> C2 --> C3 --> C4 --> C5
    end
    
    subgraph "Output Post-processing"
        E1["Select final prediction"]
        E2["Remove padding"]
        E3["Clip values to [0,1]"]
        E4["Convert to 8-bit"]
        
        E1 --> E2 --> E3 --> E4
    end
```

Sources: [maxim/predict.py:85-147]()

## Using the Prediction API

### Basic Usage

To use the Prediction API, you need to:

1. Initialize the `Predictor` class
2. Call the `predict` method with your desired model and input image

```python
from maxim.predict import Predictor

# Initialize the predictor
predictor = Predictor()
predictor.setup()

# Process an image
output_path = predictor.predict(
    model="Image Denoising",
    image="path/to/your/image.jpg"
)

# Output path contains the processed image
print(f"Processed image saved to: {output_path}")
```

Sources: [maxim/predict.py:85-147]()

## Available Models

The Prediction API provides access to a comprehensive set of image restoration and enhancement models trained on different tasks and datasets:

| Model | Description | Task | Dataset |
|-------|-------------|------|---------|
| Image Denoising | Removes noise from images | Denoising | SIDD |
| Image Deblurring (GoPro) | Removes motion blur | Deblurring | GoPro |
| Image Deblurring (REDS) | Removes motion blur | Deblurring | REDS |
| Image Deblurring (RealBlur_R) | Removes realistic blur | Deblurring | RealBlur_R |
| Image Deblurring (RealBlur_J) | Removes realistic blur | Deblurring | RealBlur_J |
| Image Deraining (Rain streak) | Removes rain streaks | Deraining | Rain13k |
| Image Deraining (Rain drop) | Removes rain drops | Deraining | Raindrop |
| Image Dehazing (Indoor) | Removes haze in indoor scenes | Dehazing | RESIDE-Indoor |
| Image Dehazing (Outdoor) | Removes haze in outdoor scenes | Dehazing | RESIDE-Outdoor |
| Image Enhancement (Low-light) | Enhances low-light images | Enhancement | LOL |
| Image Enhancement (Retouching) | Enhances image aesthetics | Enhancement | FiveK |

Sources: [maxim/predict.py:44-75](), [README.md:85-99]()

## Input and Output Specifications

### Input
- **model**: A string specifying which model to use (choose from the available models list)
- **image**: A path to the input image file (supports common image formats like JPEG, PNG)

### Output
- A `Path` object pointing to the location of the processed output image (PNG format)

Sources: [maxim/predict.py:85-106]()

## Technical Implementation Details

### Model Loading and Management

The `setup` method initializes all available models and preloads their parameters:

```mermaid
flowchart LR
    setup["setup()"] --> load_params["Load parameters for all models"]
    setup --> import_module["Import model module"]
    setup --> initialize_models["Initialize model instances"]
    
    subgraph "Parameter Loading"
        ckpt1["denoising-SIDD/checkpoint.npz"]
        ckpt2["debluring-GoPro/checkpoint.npz"]
        ckpt3["...other checkpoints"]
        
        load_params --> ckpt1
        load_params --> ckpt2
        load_params --> ckpt3
    end
    
    subgraph "Model Configuration"
        config1["Configure model variants"]
        config2["Create ConfigDict objects"]
        
        initialize_models --> config1 --> config2
    end
```

Sources: [maxim/predict.py:42-83]()

### Image Processing Pipeline

The internal processing pipeline consists of several key steps:

1. **Image Loading and Normalization**:
   - Loads the image and converts to RGB
   - Normalizes pixel values to [0,1] range

2. **Preprocessing**:
   - Makes image dimensions even using `make_shape_even()`
   - Adds padding to make dimensions multiples of 64 using `mod_padding_symmetric()`
   - Adds batch dimension for model compatibility

3. **Model Inference**:
   - Applies the selected model to the preprocessed image
   - Handles multi-stage outputs by selecting the final prediction

4. **Post-processing**:
   - Removes padding to restore original dimensions
   - Clips values to [0,1] range
   - Converts to 8-bit format (0-255)
   - Saves as PNG

Sources: [maxim/predict.py:108-147](), [maxim/run_eval.py:32-38]()

## Implementation Details

The Prediction API uses several helper functions imported from `run_eval.py`:
- `get_params`: Loads model parameters from checkpoint files
- `mod_padding_symmetric`: Applies symmetric padding to make dimensions multiples of a factor
- `make_shape_even`: Ensures image dimensions are even numbers
- `augment_image`: Used for data augmentation

The API also handles multi-scale and multi-stage outputs from the model by selecting the last output of the last stage, which typically represents the highest resolution and quality result.

Sources: [maxim/predict.py:30-38](), [maxim/predict.py:125-130]()

## Conclusion

The MAXIM Prediction API provides a clean, easy-to-use interface for leveraging MAXIM's powerful image processing models in your applications. By handling all the preprocessing, model management, and postprocessing details, it allows you to focus on integrating enhanced images into your workflow rather than implementing complex image processing pipelines.

---

# Page: Colab Demo

# Colab Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [colab_inference_demo.ipynb](colab_inference_demo.ipynb)

</details>



This document provides a comprehensive guide to the MAXIM Colab demonstration notebook. The Colab demo enables users to run inference using pre-trained MAXIM models for various image processing tasks without the need for local setup. It's designed to allow quick experimentation with the MAXIM image processing capabilities directly in a browser environment.

For information about the command line interface, see [Command Line Interface](#4.1). For using the Prediction API, see [Prediction API](#4.2).

## 1. Overview

The MAXIM Colab Demo is an interactive Jupyter notebook hosted on Google Colab that provides an accessible way to try out the pre-trained MAXIM models. This notebook simplifies the inference process by handling all the setup, model loading, and visualization steps in a user-friendly environment.

### Key Features

- Run inference using pre-trained MAXIM models for image processing tasks
- Process images from local uploads, URLs, or Google Drive
- Visualize before/after comparisons of processed images
- Support for all MAXIM tasks: denoising, deblurring, deraining, dehazing, and enhancement

The Colab notebook is accessible via the MAXIM repository and can be launched directly from GitHub using the "Open in Colab" button.

Sources: [README.md:22-23](), [README.md:46-49]()

## 2. Workflow and Architecture

The Colab Demo provides a streamlined workflow for running inference with MAXIM models, abstracting away much of the complexity of setting up the environment and handling the model operations.

### Demo Workflow

```mermaid
flowchart TD
    subgraph "Colab Demo Workflow"
        A["Clone Repository"] --> B["Install Dependencies"]
        B --> C["Import Model Libraries"]
        C --> D["Download Pre-trained Model"]
        D --> E["Load Input Image"]
        E --> F["Run Inference"]
        F --> G["Visualize Results"]
    end
```

Sources: [colab_inference_demo.ipynb:27-56](), [colab_inference_demo.ipynb:70-95]()

### Inference Pipeline

The demo implements the following inference pipeline for image processing:

```mermaid
flowchart LR
    subgraph "MAXIM Inference Pipeline"
        Input["Input Image"] --> Preprocess["Pre-processing"]
        Preprocess --> |"make_shape_even()\nmod_padding_symmetric()"| PaddedInput["Padded Input"]
        PaddedInput --> ModelInference["MAXIM Model Inference"]
        ModelInference --> |"Multi-axis MLP Processing"| RawOutput["Raw Prediction"]
        RawOutput --> Postprocess["Post-processing"]
        Postprocess --> |"Unpad & Clip Values"| Output["Enhanced Output Image"]
    end
```

Sources: [colab_inference_demo.ipynb:595-656]()

## 3. Setup and Installation

The Colab demo automatically handles the setup process. When you run the notebook, it performs the following steps:

1. Clones the MAXIM repository
2. Installs required dependencies
3. Builds and installs the MAXIM package

These steps are implemented in the first cell of the notebook, which contains the installation commands:

```mermaid
flowchart TD
    subgraph "Setup Process"
        Clone["git clone repository"] --> InstallReq["pip install requirements"]
        InstallReq --> UpgradeJax["Upgrade JAX"]
        UpgradeJax --> BuildSetup["python setup.py build"]
        BuildSetup --> InstallSetup["python setup.py install"]
    end
```

Sources: [colab_inference_demo.ipynb:44-55]()

## 4. Model Configuration and Loading

The demo is pre-configured to work with the MAXIM model variants for different image processing tasks.

```mermaid
flowchart TD
    subgraph "Model Configuration & Loading"
        Task["Select Task"] --> |"Determine model variant"| ModelConfig["Configure Model Parameters"]
        ModelConfig --> |"S-2 or S-3 variant"| BuildModel["Build MAXIM Model"]
        DownloadWeights["Download Pre-trained Weights"] --> LoadParams["Load Model Parameters"]
        BuildModel --> ModelInstance["MAXIM Model Instance"]
        LoadParams --> ModelInstance
    end
```

The model configuration is managed through dictionaries that map tasks to model variants and define model configuration parameters:

```
_MODEL_VARIANT_DICT = {
    'Denoising': 'S-3',
    'Deblurring': 'S-3',
    'Deraining': 'S-2',
    'Dehazing': 'S-2',
    'Enhancement': 'S-2',
}
```

The notebook provides helper functions to download model weights from Google Drive and load them into the model.

Sources: [colab_inference_demo.ipynb:98-115](), [colab_inference_demo.ipynb:171-234](), [colab_inference_demo.ipynb:604-612]()

## 5. Image Processing Pipeline

The image processing pipeline consists of three main stages: pre-processing, model inference, and post-processing.

### 5.1 Pre-processing

The `pre_process` function handles input image preparation:

```mermaid
flowchart LR
    subgraph "Pre-processing"
        LoadImage["Load Image"] --> |"Convert to RGB"| Normalize["Normalize to 0-1"]
        Normalize --> MakeEven["Make Shape Even"]
        MakeEven --> |"make_shape_even()"| PadMod64["Pad to Multiple of 64"]
        PadMod64 --> |"mod_padding_symmetric()"| AddBatch["Add Batch Dimension"]
    end
```

Key pre-processing steps:
1. Load and normalize the image to [0,1] range
2. Pad the image to have even dimensions
3. Further pad to ensure dimensions are multiples of 64 (required by model architecture)
4. Add batch dimension for model input

Sources: [colab_inference_demo.ipynb:594-599](), [colab_inference_demo.ipynb:614-629]()

### 5.2 Model Inference

The inference step is a straightforward call to the model with the processed input:

```python
def predict(input_img):
  # handle multi-stage outputs, obtain the last scale output of last stage
  return model.apply({'params': flax.core.freeze(params)}, input_img)
```

Sources: [colab_inference_demo.ipynb:632-634]()

### 5.3 Post-processing

The `post_process` function handles output refinement:

```mermaid
flowchart LR
    subgraph "Post-processing"
        ModelOutput["Model Output"] --> HandleMultiStage["Handle Multi-stage Outputs"]
        HandleMultiStage --> |"Select last scale"| ArrayConversion["Convert to NumPy Array"]
        ArrayConversion --> Unpad["Remove Padding"]
        Unpad --> ClipValues["Clip Values to 0-1"]
        ClipValues --> |"Scale to 0-255"| ConvertUint8["Convert to uint8"]
    end
```

Key post-processing steps:
1. Handle multi-stage outputs (if any)
2. Convert to NumPy array
3. Remove padding to restore original dimensions
4. Clip values to [0,1] range
5. Scale to [0,255] and convert to uint8

Sources: [colab_inference_demo.ipynb:637-656]()

## 6. Running Inference

The notebook provides a straightforward workflow for running inference on images:

```mermaid
flowchart TD
    subgraph "Inference Workflow"
        LoadModel["Load Pre-trained Model"] --> PrepareInput["Prepare Input Image"]
        PrepareInput --> |"pre_process()"| RunInference["Run Model Inference"]
        RunInference --> |"predict()"| ProcessOutput["Process Output"]
        ProcessOutput --> |"post_process()"| Visualize["Visualize Results"]
    end
```

The demo supports different input sources:
- Local image files
- Images from URLs
- Images from Google Drive

Example code for processing an image from a URL:

```python
url = "https://phototraces.b-cdn.net/wp-content/uploads/2021/02/id_Free_RAW_Photos_for_Editing_09_Uneditedd.jpg"
image_bytes = BytesIO(requests.get(url).content)
input_img, height, width, height_even, width_even = pre_process(image_bytes)
preds = predict(input_img)
result = post_process(preds, height, width, height_even, width_even)
```

Sources: [colab_inference_demo.ipynb:802-808]()

## 7. Visualization

The demo includes functionality to visualize the results by displaying the original and processed images side by side:

```mermaid
flowchart LR
    subgraph "Visualization"
        OriginalImage["Original Image"] --> CreateFigure["Create Figure with Subplots"]
        ProcessedImage["Processed Image"] --> CreateFigure
        CreateFigure --> PlotOriginal["Plot Original Image"]
        CreateFigure --> PlotProcessed["Plot Processed Image"]
        PlotOriginal --> AddLabels["Add Titles and Labels"]
        PlotProcessed --> AddLabels
        AddLabels --> DisplayFigure["Display Figure"]
    end
```

Example code for visualization:

```python
f, ax = plt.subplots(1,2, figsize = (35,20))
ax[0].imshow(np.array(Image.open(image_bytes)))  # Original image
ax[1].imshow(result)  # Processed image
ax[0].set_title("Original Image")
ax[1].set_title("Enhanced Image")
plt.show()
```

Sources: [colab_inference_demo.ipynb:810-818]()

## 8. Advanced Features

### 8.1 Batch Processing

The notebook includes optional code for batch processing multiple images, particularly useful when working with a collection of images:

```python
# Process multiple images from Google Drive
images = ["../gdrive/My Drive/maxim/input/"+i for i in os.listdir("../gdrive/My Drive/maxim/input/") 
         if i.endswith(('jpeg', 'png', 'jpg',"PNG","JPEG","JPG"))]

for path in images:
  im = Image.fromarray(predict(path))
  im.save("../gdrive/My Drive/maxim/output/"+path.split('/')[-1])
```

Sources: [colab_inference_demo.ipynb:756-764]()

### 8.2 TFLite Conversion

The demo also includes functionality to convert the MAXIM model to TensorFlow Lite format for deployment on mobile or edge devices:

```mermaid
flowchart TD
    subgraph "TFLite Conversion"
        CreateFunction["Create tf.function"] --> |"jax2tf.convert()"| SpecifyInputs["Specify Input Signature"]
        SpecifyInputs --> CreateConverter["Create TFLite Converter"]
        CreateConverter --> SetOptions["Set Conversion Options"]
        SetOptions --> Convert["Convert Model"]
        Convert --> SaveModel["Save TFLite Model"]
    end
```

The conversion process involves:
1. Creating a TensorFlow function from the JAX function using `jax2tf.convert`
2. Setting up a TFLite converter with the concrete function
3. Setting conversion options (including optimization)
4. Converting the model
5. Saving the TFLite model to disk

Sources: [colab_inference_demo.ipynb:823-891]()

## 9. Troubleshooting and Tips

### Memory Management

For large images, the notebook may encounter memory issues. The demo includes a `resize` function to handle this:

```python
def resize(path, new_width_height = 1280, save_image = False, convert_RGB = True, 
           clip_full_hd = False, quality = 100):
  # Resizes image while maintaining aspect ratio
  # ...
```

This function resizes images while maintaining aspect ratio to fit within memory constraints.

Sources: [colab_inference_demo.ipynb:245-287]()

### Model Selection

To work with different tasks, update the task parameter when creating the `DummyFlags` object:

```python
FLAGS = DummyFlags(ckpt_path = MODEL_PATH, task = "Enhancement")
```

Supported tasks include:
- Denoising
- Deblurring
- Deraining
- Dehazing
- Enhancement

Each task corresponds to a specific model variant (S-2 or S-3) and pre-trained weights.

Sources: [colab_inference_demo.ipynb:701](), [colab_inference_demo.ipynb:291-310]()

## 10. Summary

The MAXIM Colab Demo provides a user-friendly interface to experiment with state-of-the-art image processing models. It abstracts away the complexities of model setup and inference, allowing users to focus on the results and applications of the technology.

By following the workflow outlined in this document, users can quickly get started with MAXIM models for various image processing tasks directly in their browser, without needing to set up a local development environment.

Sources: [README.md:46-49](), [colab_inference_demo.ipynb:8-13]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cog.yaml](cog.yaml)

</details>



## Overview

This document covers the various deployment options available for the MAXIM image processing system. It explains how to deploy MAXIM models using different platforms and frameworks to serve different use cases - from interactive demos to containerized services. For information about using the command line interface, see [Command Line Interface](#4.1), and for the Python API details, see [Prediction API](#4.2).

## Interactive Demos

MAXIM provides several interactive demo options that allow users to quickly test the models without setting up a local environment.

### Colab Notebook

The Colab notebook provides an interactive environment to test different MAXIM models directly in the browser:

- Available at [`colab_inference_demo.ipynb`](https://colab.research.google.com/github/google-research/maxim/blob/master/colab_inference_demo.ipynb)
- Allows uploading custom images
- Supports all MAXIM tasks: denoising, deblurring, deraining, dehazing, and enhancement
- No installation required

Sources: [README.md:23-23](), [README.md:47-49]()

### Replicate Web Demo

Replicate provides a web interface for running MAXIM models:

- Hosted at [replicate.com/google-research/maxim](https://replicate.com/google-research/maxim)
- Simple user interface for uploading images and selecting tasks
- Displays input and output images side-by-side
- No account required for basic usage

Sources: [README.md:49-49](), [README.md:56-58]()

### Hugging Face Spaces

Multiple task-specific demos are available on Hugging Face Spaces, created by [@sayakpaul](https://github.com/sayakpaul):

- Separate spaces for each task:
  - Denoising: [sidd-denoising-maxim](https://huggingface.co/spaces/sayakpaul/sidd-denoising-maxim)
  - Low-light enhancement: [lol-enhancement-maxim](https://huggingface.co/spaces/sayakpaul/lol-enhancement-maxim)
  - Image retouching: [fivek-retouching-maxim](https://huggingface.co/spaces/sayakpaul/fivek-retouching-maxim)
  - Dehazing indoors: [sots-indoor-dehazing-maxim](https://huggingface.co/spaces/sayakpaul/sots-indoor-dehazing-maxim)
  - Dehazing outdoors: [sots-outdoor-dehazing-maxim](https://huggingface.co/spaces/sayakpaul/sots-outdoor-dehazing-maxim)
  - Image deraining: [rain13k-deraining-maxim](https://huggingface.co/spaces/sayakpaul/rain13k-deraining-maxim)
  - Image deblurring: [gopro-deblurring-maxim](https://huggingface.co/spaces/sayakpaul/gopro-deblurring-maxim)

Sources: [README.md:38-45]()

## Containerization with Cog/Docker

MAXIM can be deployed as a containerized service using Cog, which simplifies Docker container creation.

### Configuration

The Cog configuration is defined in `cog.yaml`:

```yaml
build:
  cuda: "11.2"
  gpu: true
  python_version: "3.8"
  system_packages:
    - "libgl1-mesa-glx"
    - "libglib2.0-0"
  python_packages:
    - "numpy==1.21.1"
    - "ipython==7.21.0"
    - "absl-py==1.0.0"
    - "chex==0.1.3"
    - "clu==0.0.6"
    - "einops==0.4.1"
    - "flax==0.4.1"
    - "ml-collections==0.1.1"
    - "pandas==1.4.2"
    - "tensorflow==2.8.0"
  run:
    - pip install --upgrade pip
    - pip install jax[cuda11_cudnn805] -f https://storage.googleapis.com/jax-releases/jax_releases.html

predict: "maxim/predict.py:Predictor"
```

The predict key points to the `Predictor` class in `maxim/predict.py` which handles input and output for the container.

Sources: [cog.yaml:1-23]()

### Building and Running

To build and deploy MAXIM using Cog:

1. Install Cog: `pip install cog`
2. Clone the MAXIM repository
3. Build the container: `cog build`
4. Run predictions: `cog predict -i task="Denoising" -i input=@path/to/image.png`

This will build a Docker container with all necessary dependencies and expose the MAXIM models through the `predict.py` API.

Sources: [cog.yaml:1-23]()

## TensorFlow Port

MAXIM models have been ported to TensorFlow, making them available for TensorFlow users.

### Overview

- Available at [github.com/sayakpaul/maxim-tf](https://github.com/sayakpaul/maxim-tf)
- Provides TensorFlow-compatible implementations of MAXIM models
- Enables integration with TensorFlow-based applications and services
- Compatible with TensorFlow Serving for production deployments

### Model Loading

The TensorFlow port allows loading MAXIM models using the standard TensorFlow model loading API:

```python
import tensorflow as tf
model = tf.keras.models.load_model('path/to/tf_model')
```

Sources: [README.md:38-38]()

## Deployment Architecture

### Deployment Options Diagram

```mermaid
flowchart TD
    subgraph "MAXIM Repository"
        Models["MAXIM Models"]
        PredictAPI["predict.py:Predictor"]
        RunEval["run_eval.py"]
    end

    subgraph "Interactive Demos"
        Colab["Colab Notebook Demo"]
        Replicate["Replicate Web Demo"]
        HF["Hugging Face Spaces"]
    end

    subgraph "Containerization"
        Cog["Cog Configuration\ncog.yaml"]
        Docker["Docker Container"]
    end

    subgraph "Framework Ports"
        TF["TensorFlow Port\nsayakpaul/maxim-tf"]
        PyTorch["PyTorch Implementation\nvztu/maxim-pytorch"]
    end

    Models --> PredictAPI
    Models --> RunEval
    
    PredictAPI --> Colab
    PredictAPI --> Replicate
    
    Cog --> Docker
    PredictAPI --> Cog
    
    Models --> TF
    Models --> PyTorch
    TF --> HF
```

Sources: [README.md:37-45](), [cog.yaml:1-23](), [README.md:49-49]()

### Deployment Workflow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Interface as "Deployment Interface"
    participant MAXIM as "MAXIM Model"
    participant Preprocessing as "Preprocessing"
    participant Postprocessing as "Postprocessing"
    
    User->>Interface: Upload Image
    User->>Interface: Select Task
    Interface->>Preprocessing: Process Image
    
    Note over Preprocessing: 1. Make shape even<br>2. Pad to multiple of 64<br>3. Add batch dimension
    
    Preprocessing->>MAXIM: Forward Pass
    
    Note over MAXIM: Process with appropriate<br>task-specific model
    
    MAXIM->>Postprocessing: Raw Output
    
    Note over Postprocessing: 1. Remove padding<br>2. Clip values to [0,1]<br>3. Convert to output format
    
    Postprocessing->>Interface: Processed Image
    Interface->>User: Display Results
```

Sources: [README.md:104-171]()

## Code Structure Mapping

The following diagram maps the deployment options to their corresponding code entities:

```mermaid
graph TD
    subgraph "Deployment Entry Points"
        RunEval["run_eval.py CLI\nmaxim/run_eval.py"]
        PredictAPI["Prediction API\nmaxim/predict.py:Predictor"]
        ColabDemo["Colab Notebook\ncolab_inference_demo.ipynb"]
    end
    
    subgraph "Core Model Code"
        ModelClass["MAXIM Model\nmaxim/models/maxim.py"]
        ModelVariants["Model Variants\nMAXIM-2S, MAXIM-3S"]
    end
    
    subgraph "Container Configuration"
        CogConfig["Cog Config\ncog.yaml"]
        PredictClass["Predictor Class\nmaxim/predict.py:Predictor"]
    end
    
    subgraph "External Deployments"
        TFPort["TensorFlow Port\nsayakpaul/maxim-tf"]
        PyTorchPort["PyTorch Port\nvztu/maxim-pytorch"]
        HFSpaces["Hugging Face Spaces\nsayakpaul/*-maxim"]
    end
    
    RunEval --> ModelClass
    PredictAPI --> ModelClass
    ColabDemo --> PredictAPI
    
    ModelClass --> ModelVariants
    
    CogConfig --> PredictClass
    PredictClass --> ModelClass
    
    ModelClass --> TFPort
    ModelClass --> PyTorchPort
    TFPort --> HFSpaces
```

Sources: [README.md:37-45](), [cog.yaml:23-23](), [README.md:104-171]()

## Summary

MAXIM offers multiple deployment options to suit different needs:

| Deployment Option | Use Case | Technical Requirements | Setup Complexity |
|-------------------|----------|------------------------|------------------|
| Colab Notebook | Quick testing, experimentation | Web browser | Low |
| Replicate Web Demo | No-setup testing | Web browser | None |
| Hugging Face Spaces | Task-specific demos | Web browser | None |
| Cog/Docker | Self-hosted service, API | Docker, GPU support | Medium |
| TensorFlow Port | Integration with TF ecosystem | TensorFlow, Python | Medium |
| Python API | Programmatic usage | Python, JAX, FLAX | Medium |

Sources: [README.md:37-49](), [cog.yaml:1-23]()

Each deployment option provides different trade-offs between ease of use, customization, and resource requirements. For development and testing, the interactive demos are recommended. For production deployments, the Docker container or TensorFlow port offers more scalable and robust solutions.

---

# Page: Technical Details

# Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [maxim/models/maxim.py](maxim/models/maxim.py)

</details>



This document provides an in-depth exploration of the technical architecture and implementation details of MAXIM (Multi-Axis MLP for Image Processing). For installation instructions, see [Installation and Setup](#2), and for information about using MAXIM for specific image processing tasks, see [Image Processing Tasks](#3).

## Architecture Overview

MAXIM is built on a novel multi-axis MLP architecture specifically designed for image processing tasks. The model utilizes a UNet-like encoder-decoder structure enhanced with specialized MLP-based blocks to effectively capture both local and global image dependencies.

**Core Technical Innovations:**
- Multi-Axis MLP blocks that process features along different spatial dimensions
- Cross-Gating mechanisms for feature interaction
- Multi-stage and multi-scale architecture for progressive refinement

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "MAXIM Architecture"
        Input["Input Image"] --> Encoder
        
        subgraph "Encoder"
            EncBlock1["Encoder Block 1"]
            EncBlock2["Encoder Block 2"] 
            EncBlock3["Encoder Block 3"]
            
            EncBlock1 --> EncBlock2 --> EncBlock3
        end
        
        Encoder --> Bottleneck["Bottleneck Blocks"]
        
        Bottleneck --> Decoder
        
        subgraph "Decoder"
            DecBlock3["Decoder Block 3"]
            DecBlock2["Decoder Block 2"]
            DecBlock1["Decoder Block 1"]
            
            DecBlock3 --> DecBlock2 --> DecBlock1
        end
        
        Encoder -.-> |"Skip Connections \n(Cross-Gating)"| Decoder
        
        Decoder --> Output["Output Image"]
        
        subgraph "Multi-Stage Structure"
            direction LR
            Stage1["Stage 1"] --> Stage2["Stage 2"] --> Stage3["Stage 3"]
            SAM1["SAM"] --> SAM2["SAM"]
        end
        
        Decoder --> SAM1
        Stage2 --> SAM2
    end
```

Sources: [maxim/models/maxim.py:605-877](), [README.md:62-66]()

## Multi-Axis MLP Architecture

The core innovation in MAXIM is its Multi-Axis MLP architecture, which uses specialized MLP blocks to model dependencies across different spatial dimensions of image features.

### Multi-Axis MLP Block

```mermaid
flowchart TD
    Input["Input Features"] --> Split["Split Features"]
    Split --> |"Path 1"| GridPath["Grid Path"]
    Split --> |"Path 2"| BlockPath["Block Path"]
    
    subgraph "GridGmlpLayer"
        GridPath --> GridBlock["Block Images"]
        GridBlock --> GridLayerNorm["Layer Norm"]
        GridLayerNorm --> GridDense["Dense Projection"]
        GridDense --> GridGELU["GELU Activation"]
        GridGELU --> GridGating["Grid Gating Unit"]
        GridGating --> GridDenseOut["Dense Projection"]
        GridDenseOut --> GridDropout["Dropout"]
        GridDropout --> GridUnblock["Unblock Images"]
    end
    
    subgraph "BlockGmlpLayer"
        BlockPath --> BlockBlock["Block Images"]
        BlockBlock --> BlockLayerNorm["Layer Norm"]
        BlockLayerNorm --> BlockDense["Dense Projection"]
        BlockDense --> BlockGELU["GELU Activation"]
        BlockGELU --> BlockGating["Block Gating Unit"]
        BlockGating --> BlockDenseOut["Dense Projection"]
        BlockDenseOut --> BlockDropout["Dropout"]
        BlockDropout --> BlockUnblock["Unblock Images"]
    end
    
    GridUnblock --> Concat["Concatenate Features"]
    BlockUnblock --> Concat
    Concat --> OutputProj["Output Projection"]
    OutputProj --> Add["Add Residual"]
    Input --> Add
    Add --> Output["Output Features"]
```

Sources: [maxim/models/maxim.py:225-267](), [maxim/models/maxim.py:152-222]()

The Multi-Axis MLP Block (`ResidualSplitHeadMultiAxisGmlpLayer`) consists of two parallel branches:

1. **GridGmlpLayer**: Handles global (grid-level) feature mixing
   - Rearranges image into grids
   - Applies a spatial gating mechanism across grids
   - Captures long-range dependencies

2. **BlockGmlpLayer**: Handles local (block-level) feature mixing
   - Rearranges image into blocks
   - Applies a spatial gating mechanism within blocks
   - Captures fine-grained local details

Both layers use specialized gating units (`GridGatingUnit` and `BlockGatingUnit`) that perform spatial mixing along different axes.

Sources: [maxim/models/maxim.py:133-196]()

## Cross-Gating Block

The Cross-Gating Block enables effective interaction between different feature streams, particularly for skip connections and multi-stage feature fusion.

```mermaid
flowchart LR
    X["X Features"] --> XProj["X Projection"]
    Y["Y Features"] --> YProj["Y Projection"]
    
    XProj --> XLN["Layer Norm"]
    YProj --> YLN["Layer Norm"]
    
    XLN --> XDense["Dense"]
    YLN --> YDense["Dense"]
    
    XDense --> XGating["Get Spatial Gating Weights"]
    YDense --> YGating["Get Spatial Gating Weights"]
    
    XGating --> CrossGatingY["Cross Gating: Y * GX"]
    YGating --> CrossGatingX["Cross Gating: X * GY"]
    
    CrossGatingX --> XOut["X Output"]
    CrossGatingY --> YOut["Y Output"]
    
    YOut --> Add["Add To X"]
    XProj --> Add
    Add --> Output["Final Output"]
```

Sources: [maxim/models/maxim.py:499-559]()

The Cross-Gating Block:
- Takes two feature streams X and Y
- Computes spatial gating weights for each stream
- Applies cross-modulation: X is gated by weights from Y, and Y is gated by weights from X
- Enables effective information exchange between different feature streams

## Model Implementation Details

### Model Configuration and Variants

MAXIM comes in several variants with different capacities:

| Variant | Features | Depth | Stages | #Parameters | FLOPs |
|---------|----------|-------|--------|------------|-------|
| S-1     | 32       | 3     | 1      | 6.1M       | 93.2G |
| S-2     | 32       | 3     | 2      | 13.4M      | 206.7G|
| S-3     | 32       | 3     | 3      | 20.6M      | 320.3G|
| M-1     | 64       | 3     | 1      | 19.4M      | 308.5G|
| M-2     | 64       | 3     | 2      | 40.8M      | 675.3G|
| M-3     | 64       | 3     | 3      | 62.3M      | 1042.0G|

Sources: [maxim/models/maxim.py:880-974]()

The model configuration parameters include:
- `features`: Base feature dimension
- `depth`: Number of encoder/decoder blocks
- `num_stages`: Number of processing stages
- `num_groups`: Number of residual blocks per stage
- `block_size_hr/lr`: Block sizes for high/low resolution stages
- `grid_size_hr/lr`: Grid sizes for high/low resolution stages

### Processing Pipeline

```mermaid
flowchart TD
    Input["Input Image"] --> PreProcess["Preprocessing"]
    PreProcess --> ModelInference["MAXIM Model Inference"]
    ModelInference --> PostProcess["Postprocessing"]
    PostProcess --> Output["Output Image"]
    
    subgraph "Model Inference Flow"
        InputConv["Input Convolution"] --> EncoderBlocks["Encoder Blocks"]
        EncoderBlocks --> Bottleneck["Bottleneck Blocks"]
        Bottleneck --> DecoderBlocks["Decoder Blocks"]
        DecoderBlocks --> OutputConv["Output Convolution"]
        
        subgraph "Multi-Scale Processing"
            Scale1["Scale 1 (Original)"]
            Scale2["Scale 2 (1/2)"]
            Scale3["Scale 3 (1/4)"]
        end
        
        subgraph "Multi-Stage Processing"
            Stage1["Stage 1"] --> SAM1["SAM"]
            SAM1 --> Stage2["Stage 2"] 
            Stage2 --> SAM2["SAM"]
            SAM2 --> Stage3["Stage 3"]
        end
    end
```

Sources: [maxim/models/maxim.py:669-877](), [README.md:105-171]()

The processing pipeline consists of:
1. **Input Processing**: The model accepts images of various sizes
2. **Feature Extraction**: Multiple encoder blocks extract features at different scales
3. **Bottleneck Processing**: Multi-Axis MLP blocks process features
4. **Feature Reconstruction**: Decoder blocks reconstruct the processed image
5. **Multi-Stage Refinement**: Optional additional stages with Supervised Attention Modules (SAM)

### Key Components Implementation

#### 1. UNet Encoder-Decoder Structure

The encoder and decoder follow a UNet-like structure:
- **Encoder**: Multiple `UNetEncoderBlock` instances with downsampling
- **Bottleneck**: `BottleneckBlock` instances with Multi-Axis MLPs
- **Decoder**: Multiple `UNetDecoderBlock` instances with upsampling
- **Skip Connections**: Enhanced with Cross-Gating blocks

Sources: [maxim/models/maxim.py:342-443]()

#### 2. Supervised Attention Module (SAM)

The SAM module enables multi-stage training and refinement:
- Takes features from a decoder stage
- Outputs an intermediate restored image
- Provides attention-weighted features for the next stage

```mermaid
flowchart LR
    Features["Decoder Features"] --> Conv1["Conv 3x3"]
    Features --> Conv2["Conv 3x3"]
    Input["Input Image"] --> Add
    Conv2 --> Add["Add"]
    Add --> IntOutput["Intermediate Output"]
    IntOutput --> SigmoidConv["Sigmoid(Conv 3x3)"]
    Conv1 --> Multiply["Multiply"]
    SigmoidConv --> Multiply
    Multiply --> AddRes["Add Residual"]
    Features --> AddRes
    AddRes --> NextStage["Features for Next Stage"]
```

Sources: [maxim/models/maxim.py:562-602]()

## Implementation Examples

### Multi-Axis MLP Block Implementation

The Multi-Axis MLP block combines global and local feature processing:

1. The input features are split into two parts
2. One part goes through the `GridGmlpLayer` for global processing
3. The other part goes through the `BlockGmlpLayer` for local processing
4. The outputs are concatenated and projected back to the original dimension

This approach enables the model to capture both global context and local details efficiently.

Sources: [maxim/models/maxim.py:225-267]()

### Cross-Gating Implementation

The Cross-Gating mechanism enables effective feature interaction:

1. Features from two sources (X and Y) are normalized and projected
2. Spatial gating weights are computed for each source
3. The features are cross-modulated: X is multiplied by gating weights from Y, and vice versa
4. The modulated features are combined with residual connections

This mechanism is particularly important for skip connections in the UNet-like structure and for multi-stage feature fusion.

Sources: [maxim/models/maxim.py:499-559]()

## Performance Considerations

The computational complexity of MAXIM increases with:
- Base feature dimension (`features`)
- Number of stages (`num_stages`)
- Depth of the encoder-decoder structure (`depth`)

For resource-constrained environments, smaller variants like MAXIM-2S (14.1M parameters) provide a good trade-off between performance and efficiency. For high-quality processing, larger variants like MAXIM-3S (22.2M parameters) are recommended.

The model has been specifically optimized for various image processing tasks:
- MAXIM-3S for denoising, deblurring tasks
- MAXIM-2S for deraining, dehazing, enhancement tasks

Sources: [README.md:85-99]()

## Technical Optimizations

MAXIM includes several optimization techniques to enhance performance:

1. **Block and Grid Processing**: By partitioning images into blocks and grids, the model can efficiently process both local and global information
2. **Channel Attention**: The model uses squeeze-and-excitation style channel attention to emphasize important features
3. **Multi-Scale Supervision**: The architecture supports supervision at multiple scales, improving gradient flow
4. **Multi-Stage Processing**: Progressive refinement through multiple stages with intermediate supervision

These optimizations enable MAXIM to achieve state-of-the-art performance across various image processing tasks.

Sources: [maxim/models/maxim.py:92-131](), [maxim/models/maxim.py:669-877]()

---

# Page: Multi-Axis MLP Architecture

# Multi-Axis MLP Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [maxim/models/maxim.py](maxim/models/maxim.py)

</details>



## Purpose and Scope

This document explains the Multi-Axis MLP (Multi-Layer Perceptron) architecture used in the MAXIM model for image processing tasks. It covers the core architectural components such as Multi-Axis MLP blocks, Grid and Block gMLP layers, and Cross-Gating blocks, as well as how these elements are integrated into a UNet-like structure for efficient image restoration. For information about specific image processing tasks and performance evaluation, see [Performance Evaluation](#5.2).

## Architecture Overview

The MAXIM architecture introduces a novel approach to image processing by using Multi-Axis MLP blocks instead of traditional convolutions or transformer blocks. This design leverages both local and global feature interactions through specialized mixing operations that operate along different axes of the feature tensors.

```mermaid
flowchart TD
    subgraph "MAXIM Framework"
        Input["Input Image"] --> Encoder["Encoder Blocks"]
        Encoder --> Bottleneck["Bottleneck Blocks"]
        Bottleneck --> Decoder["Decoder Blocks"]
        Decoder --> Output["Output Image"]
        
        Encoder -- "Skip Connections" --> CrossGating["Cross-Gating Blocks"]
        CrossGating --> Decoder
    end
    
    subgraph "Block Components"
        MAMB["Multi-Axis MLP Block"]
        MAMB --> GridGMLP["Grid gMLP Layer\n(Global Mixing)"]
        MAMB --> BlockGMLP["Block gMLP Layer\n(Local Mixing)"]
        
        CGB["Cross-Gating Block"]
        CGB --> GatingX["X-Gating Mechanism"]
        CGB --> GatingY["Y-Gating Mechanism"]
    end
    
    Encoder --> MAMB
    Bottleneck --> MAMB
    Decoder --> MAMB
```

Sources: [maxim/models/maxim.py:226-267](), [README.md:62-64]()

## Core Components

### Multi-Axis MLP Block

The heart of the MAXIM architecture is the Multi-Axis MLP block, implemented as `ResidualSplitHeadMultiAxisGmlpLayer`. This block splits the input features into two parallel branches and processes them through Grid gMLP and Block gMLP layers respectively, enabling both global and local feature interactions.

```mermaid
flowchart LR
    Input["Input Features"] --> LayerNorm["LayerNorm"]
    LayerNorm --> DenseProj["Dense Projection"]
    DenseProj --> GELU["GELU Activation"]
    GELU --> Split["Split Features"]
    
    Split --> GridPath["Grid Path"]
    Split --> BlockPath["Block Path"]
    
    GridPath --> GridGMLP["GridGmlpLayer\n(Global Mixing)"]
    BlockPath --> BlockGMLP["BlockGmlpLayer\n(Local Mixing)"]
    
    GridGMLP --> Concat["Concatenate"]
    BlockGMLP --> Concat
    
    Concat --> OutProject["Output Projection"]
    OutProject --> Dropout["Dropout"]
    
    Input -- "Residual" --> Add["Add"]
    Dropout --> Add
    Add --> Output["Output Features"]
```

The Multi-Axis MLP block:
1. Takes input features and applies normalization
2. Projects to a higher dimension with a dense layer
3. Splits the projected features into two parts
4. Processes one part through GridGmlpLayer for global context
5. Processes the other part through BlockGmlpLayer for local context
6. Combines the two processed features and projects back to original dimension
7. Applies residual connection to maintain gradient flow

Sources: [maxim/models/maxim.py:226-267]()

### Grid gMLP Layer

The `GridGmlpLayer` handles global (grid) mixing of tokens, providing communication across the entire spatial dimension. It operates by:

1. Rearranging the input into a grid of blocks
2. Applying a spatial gating unit on the grid-level tokens
3. Rearranging back to the original spatial format

```mermaid
flowchart TD
    Input["Input (n, h, w, c)"] --> BlockImages["Block Images\nRearrange to (n, gh×gw, fh×fw, c)"]
    BlockImages --> LayerNorm["LayerNorm"]
    LayerNorm --> DenseProj["Dense Projection"]
    DenseProj --> GELU["GELU Activation"]
    GELU --> GridGating["GridGatingUnit\n(Spatial Gating)"]
    GridGating --> OutProj["Output Projection"]
    OutProj --> Dropout["Dropout"]
    Dropout --> Add["Add (Residual)"]
    BlockImages -- "Residual" --> Add
    Add --> UnblockImages["Unblock Images\nRearrange to (n, h, w, c)"]
    UnblockImages --> Output["Output (n, h, w, c)"]
```

The Grid gating unit operates along the spatial dimension, enabling tokens to gather information from the entire grid, which is crucial for capturing global context.

Sources: [maxim/models/maxim.py:133-176]()

### Block gMLP Layer

The `BlockGmlpLayer` complements the Grid gMLP by handling local mixing of tokens within each block. It follows a similar pattern but focuses on interactions within local spatial regions:

```mermaid
flowchart TD
    Input["Input (n, h, w, c)"] --> BlockImages["Block Images\nRearrange to (n, gh×gw, fh×fw, c)"]
    BlockImages --> LayerNorm["LayerNorm"]
    LayerNorm --> DenseProj["Dense Projection"]
    DenseProj --> GELU["GELU Activation"]
    GELU --> BlockGating["BlockGatingUnit\n(Local Spatial Gating)"]
    BlockGating --> OutProj["Output Projection"]
    OutProj --> Dropout["Dropout"]
    Dropout --> Add["Add (Residual)"]
    BlockImages -- "Residual" --> Add
    Add --> UnblockImages["Unblock Images\nRearrange to (n, h, w, c)"]
    UnblockImages --> Output["Output (n, h, w, c)"]
```

The key difference between BlockGmlpLayer and GridGmlpLayer is in the gating unit's orientation - Block gating operates along a different axis to focus on local spatial relationships.

Sources: [maxim/models/maxim.py:179-222]()

### Cross-Gating Block

The `CrossGatingBlock` enables efficient feature interaction between different levels of the network, particularly in skip connections. It applies mutual gating where features from one branch modulate features from another branch and vice versa.

```mermaid
flowchart TD
    InputX["Input X"] --> ConvX["Conv1x1"]
    InputY["Input Y"] --> ConvY["Conv1x1\n(+Upsample if needed)"]
    
    ConvX --> ShortcutX["Shortcut X"]
    ConvY --> ShortcutY["Shortcut Y"]
    
    ConvX --> NormX["LayerNorm X"]
    ConvY --> NormY["LayerNorm Y"]
    
    NormX --> DenseX["Dense Projection"]
    NormY --> DenseY["Dense Projection"]
    
    DenseX --> GeluX["GELU"]
    DenseY --> GeluY["GELU"]
    
    GeluX --> GatingX["GetSpatialGatingWeights X"]
    GeluY --> GatingY["GetSpatialGatingWeights Y"]
    
    GatingX -- "Gates Y" --> ModY["Y * GatingX"]
    GatingY -- "Gates X" --> ModX["X * GatingY"]
    
    ModY --> OutProjY["Output Projection Y"]
    ModX --> OutProjX["Output Projection X"]
    
    OutProjY --> DropoutY["Dropout Y"]
    OutProjX --> DropoutX["Dropout X"]
    
    ShortcutY --> AddY["Add Y"]
    DropoutY --> AddY
    
    ShortcutX --> AddX["Add X"]
    DropoutX --> AddX
    AddY --> AddX
    
    AddY --> OutputY["Output Y"]
    AddX --> OutputX["Output X"]
```

This cross-gating mechanism allows features from different levels to mutually enhance each other, which is particularly important for complex image restoration tasks where both high-level semantic information and low-level details are needed.

Sources: [maxim/models/maxim.py:446-559]()

## MAXIM UNet Architecture

The MAXIM model integrates the Multi-Axis MLP blocks into a UNet-like architecture with multiple stages and scales:

```mermaid
flowchart TD
    InputImg["Input Image"] --> InputConv["Input Conv"]
    
    subgraph "Encoder Path"
        Enc1["UNetEncoderBlock 1\n(Multi-Axis MLP + RCAB)"]
        Enc2["UNetEncoderBlock 2\n(Multi-Axis MLP + RCAB)"]
        Enc3["UNetEncoderBlock 3\n(Multi-Axis MLP + RCAB)"]
        
        InputConv --> Enc1
        Enc1 --> Enc2
        Enc2 --> Enc3
    end
    
    subgraph "Bottleneck"
        Enc3 --> Bottleneck["BottleneckBlock\n(Multi-Axis MLP + RDCAB)"]
    end
    
    subgraph "Cross-Gating & Skip Connections"
        Enc1 -- "Bridge" --> CG1["CrossGatingBlock 1"]
        Enc2 -- "Bridge" --> CG2["CrossGatingBlock 2"]
        Enc3 -- "Bridge" --> CG3["CrossGatingBlock 3"]
        
        Bottleneck -- "Global Feature" --> CG3
        CG3 -- "Global Feature" --> CG2
        CG2 -- "Global Feature" --> CG1
    end
    
    subgraph "Decoder Path"
        Dec3["UNetDecoderBlock 3\n(Multi-Axis MLP + RCAB)"]
        Dec2["UNetDecoderBlock 2\n(Multi-Axis MLP + RCAB)"]
        Dec1["UNetDecoderBlock 1\n(Multi-Axis MLP + RCAB)"]
        
        Bottleneck --> Dec3
        CG3 -- "Skip Feature" --> Dec3
        Dec3 --> Dec2
        CG2 -- "Skip Feature" --> Dec2
        Dec2 --> Dec1
        CG1 -- "Skip Feature" --> Dec1
    end
    
    Dec1 --> OutputConv["Output Conv"]
    InputImg -- "Residual" --> Add["Add"]
    OutputConv --> Add
    Add --> OutputImg["Output Image"]
```

The architecture consists of:

1. **Encoder Path**: A series of UNetEncoderBlocks that progressively downsample the input while increasing the feature channels. Each block contains Multi-Axis MLP blocks and Residual Channel Attention Blocks (RCAB).

2. **Bottleneck**: Contains bottleneck blocks with Multi-Axis MLP layers and Residual Dense Channel Attention Blocks (RDCAB) for feature refinement.

3. **Cross-Gating & Skip Connections**: Cross-gating blocks that enable feature interaction between encoder and decoder paths.

4. **Decoder Path**: A series of UNetDecoderBlocks that progressively upsample the features while utilizing skip connections from the encoder path.

Sources: [maxim/models/maxim.py:605-877]()

## Multi-Stage Processing

MAXIM employs a multi-stage processing approach, where each stage consists of a full UNet-like network with Multi-Axis MLPs. The outputs from one stage are fed into the next stage for progressive refinement.

```mermaid
flowchart TD
    Input["Input Image"] --> Stage1["Stage 1 MAXIM"]
    
    subgraph "Stage 1"
        Stage1 --> Encoder1["Encoder"]
        Encoder1 --> Bottleneck1["Bottleneck"]
        Bottleneck1 --> Decoder1["Decoder"]
        Decoder1 --> SAM1["Supervised Attention Module"]
    end
    
    subgraph "Stage 2"
        SAM1 --> Stage2["Stage 2 MAXIM"]
        Stage2 --> Encoder2["Encoder"]
        Encoder2 --> Bottleneck2["Bottleneck"]
        Bottleneck2 --> Decoder2["Decoder"]
        Decoder2 --> SAM2["Supervised Attention Module"]
    end
    
    subgraph "Stage 3"
        SAM2 --> Stage3["Stage 3 MAXIM"]
        Stage3 --> Encoder3["Encoder"]
        Encoder3 --> Bottleneck3["Bottleneck"]
        Bottleneck3 --> Decoder3["Decoder"]
        Decoder3 --> OutputConv["Output Conv"]
    end
    
    OutputConv --> Output["Output Image"]
```

This multi-stage design allows the model to gradually refine the image restoration process, with Supervised Attention Modules (SAM) providing intermediate supervision between stages.

Sources: [maxim/models/maxim.py:605-877]()

## Model Variants and Parameters

MAXIM comes in several variants with different parameter sizes and computational requirements:

| Variant | Features | Depth | Stages | Groups | Parameters | FLOPs |
|---------|----------|-------|--------|--------|------------|-------|
| MAXIM-2S | 32/64 | 3 | 2 | 2 | 14.1M | 216G |
| MAXIM-3S | 32/64 | 3 | 3 | 2 | 22.2M | 339G |

The key parameters that define the MAXIM architecture include:

- **features**: Base channel dimension
- **depth**: Number of downsampling/upsampling steps
- **num_stages**: Number of progressive refinement stages
- **num_groups**: Number of Multi-Axis MLP blocks per level
- **block_size/grid_size**: Parameters for local/global mixing operations
- **input_proj_factor**: Expansion factor for feature projection
- **channels_reduction**: Reduction factor for channel attention

Sources: [maxim/models/maxim.py:880-974](), [README.md:85-99]()

## Code Implementation

The Multi-Axis MLP components are implemented in the `maxim.py` file:

1. `ResidualSplitHeadMultiAxisGmlpLayer`: Combines Grid and Block gMLP layers
2. `GridGmlpLayer`: Handles global token mixing
3. `BlockGmlpLayer`: Handles local token mixing
4. `CrossGatingBlock`: Implements cross-modulation of features
5. `MAXIM`: The main model class integrating all components

The implementation uses Flax (JAX-based neural network library) and follows a functional design pattern with explicit dimension handling.

Sources: [maxim/models/maxim.py:226-267](), [maxim/models/maxim.py:133-176](), [maxim/models/maxim.py:179-222](), [maxim/models/maxim.py:446-559]()

## Integration with Image Processing Tasks

The Multi-Axis MLP architecture is designed to be versatile for various image processing tasks:

```mermaid
flowchart LR
    Input["Input Image"] --> MAXIM["MAXIM Model"]
    
    MAXIM --> subgraph "Image Restoration Tasks"
        Denoising["Denoising\n(SIDD, DND datasets)"]
        Deblurring["Deblurring\n(GoPro, HIDE, REDS, RealBlur)"]
        Deraining["Deraining\n(Rain13k, Raindrop)"]
        Dehazing["Dehazing\n(RESIDE)"]
        Enhancement["Enhancement\n(LOL, FiveK)"]
    end
    
    MAXIM --> Outputs["Restored Images"]
```

The architecture can handle diverse image degradations without task-specific modifications to the core design. Different model variants (MAXIM-2S, MAXIM-3S) are selected based on the complexity of the task.

Sources: [README.md:80-99]()

## Summary

The Multi-Axis MLP Architecture represents a significant departure from traditional CNN-based or Transformer-based approaches to image processing. By combining local and global mixing operations through specialized MLP blocks, it achieves state-of-the-art performance across various image restoration tasks. The architecture's flexibility and efficiency make it suitable for a wide range of applications, from denoising and deblurring to enhancement and dehazing.

---

# Page: Performance Evaluation

# Performance Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [maxim/run_eval.py](maxim/run_eval.py)

</details>



This page provides a comprehensive analysis of MAXIM's performance across different image processing tasks and datasets. It covers evaluation metrics, methodologies, and benchmark results for the MAXIM model variants. For information about the model architecture itself, see [Multi-Axis MLP Architecture](#5.1).

## Evaluation Metrics

MAXIM's performance is primarily evaluated using two standard image quality assessment metrics:

### Peak Signal-to-Noise Ratio (PSNR)

PSNR measures the ratio between the maximum possible power of a signal and the power of corrupting noise. Higher PSNR values indicate better image quality.

The PSNR calculation is implemented in the `calculate_psnr` function in the evaluation script:

```python
def calculate_psnr(img1, img2, crop_border, test_y_channel=False):
  """Calculate PSNR (Peak Signal-to-Noise Ratio).
  
  Ref: https://en.wikipedia.org/wiki/Peak_signal-to-noise_ratio
  """
  # ...
  mse = np.mean((img1 - img2)**2)
  if mse == 0:
    return float('inf')
  return 20. * np.log10(255. / np.sqrt(mse))
```

### Structural Similarity Index (SSIM)

SSIM is a perceptual metric that quantifies image quality degradation caused by processing. It considers luminance, contrast, and structure. SSIM values range from -1 to 1, with 1 indicating perfect similarity.

Sources: [maxim/run_eval.py:116-145]()

## Evaluation Methodology

The evaluation process follows a standardized pipeline that ensures fair comparison across different methods and datasets:

```mermaid
flowchart LR
    Input["Input Image"] --> Preprocess["Preprocessing"]
    Preprocess --> |"1. Make shape even"| EvenShape["make_shape_even()"]
    Preprocess --> |"2. Pad to multiple of 64"| PadMod["mod_padding_symmetric()"]
    Preprocess --> |"3. Add batch dimension"| BatchDim["np.expand_dims()"]
    
    BatchDim --> ModelInfer["Model Inference"]
    ModelInfer --> |"Optional"| Ensemble["Geometric Ensemble"]
    
    ModelInfer --> Postprocess["Postprocessing"]
    Ensemble --> Postprocess
    
    Postprocess --> |"1. Handle multi-scale outputs"| Extract["Extract last scale output"]
    Postprocess --> |"2. Unpad to original size"| Unpad["Remove padding"]
    Postprocess --> |"3. Calculate metrics"| Metrics["PSNR/SSIM calculation"]
    
    Metrics --> Results["Performance Results"]
```

Sources: [maxim/run_eval.py:320-416]()

### Geometric Ensemble

For improved performance, MAXIM supports geometric ensemble inference, which:

1. Applies multiple geometric transformations (rotations and flips) to the input image
2. Processes each transformed version through the model
3. Reverse-transforms the outputs
4. Averages the results for the final prediction

This technique can yield higher quality results at the cost of increased computation time.

```mermaid
flowchart TD
    subgraph "Geometric Ensemble"
        Input["Input Image"] --> Augment["augment_image()"]
        Augment --> |"8 variations"| Variations["Rotated/Flipped Images"]
        Variations --> ModelProcess["Process each variation"]
        ModelProcess --> DeAugment["deaugment_image()"]
        DeAugment --> Average["Average results"]
        Average --> Output["Enhanced Output"]
    end
```

Sources: [maxim/run_eval.py:251-289]()

## Model Variants and Task Allocation

MAXIM offers two main model variants with different parameter counts and computational requirements:

```mermaid
graph TD
    subgraph "MAXIM Model Variants"
        MAXIM["MAXIM Models"]
        MAXIM --> MAXIM2S["MAXIM-2S
        14.1M parameters
        216G FLOPs"]
        MAXIM --> MAXIM3S["MAXIM-3S
        22.2M parameters
        339G FLOPs"]
        
        MAXIM3S --> Task1["Denoising"]
        MAXIM3S --> Task2["Deblurring"]
        
        MAXIM2S --> Task3["Deraining"]
        MAXIM2S --> Task4["Dehazing"]
        MAXIM2S --> Task5["Enhancement"]
    end
```

The model variant selection for each task is specified in the `_MODEL_VARIANT_DICT` in the evaluation script:

```python
_MODEL_VARIANT_DICT = {
    'Denoising': 'S-3',
    'Deblurring': 'S-3',
    'Deraining': 'S-2',
    'Dehazing': 'S-2',
    'Enhancement': 'S-2',
}
```

Sources: [maxim/run_eval.py:47-53]()

## Performance Results

MAXIM achieves state-of-the-art performance across multiple image processing tasks and datasets. The following table summarizes the quantitative results:

| Task | Dataset | PSNR | SSIM | Model | Parameters | FLOPs |
|:-----|:--------|:----:|:----:|:------|:----------:|:-----:|
| **Denoising** | SIDD | 39.96 | 0.960 | MAXIM-3S | 22.2M | 339G |
| **Denoising** | DND | 39.84 | 0.954 | MAXIM-3S | 22.2M | 339G |
| **Deblurring** | GoPro | 32.86 | 0.961 | MAXIM-3S | 22.2M | 339G |
| **Deblurring** | HIDE | 32.83 | 0.956 | MAXIM-3S | 22.2M | 339G |
| **Deblurring** | REDS | 28.93 | 0.865 | MAXIM-3S | 22.2M | 339G |
| **Deblurring** | RealBlur-R | 39.45 | 0.962 | MAXIM-3S | 22.2M | 339G |
| **Deblurring** | RealBlur-J | 32.84 | 0.935 | MAXIM-3S | 22.2M | 339G |
| **Deraining** | Rain13k | 33.24 | 0.933 | MAXIM-2S | 14.1M | 216G |
| **Deraining** | Raindrop | 31.87 | 0.935 | MAXIM-2S | 14.1M | 216G |
| **Dehazing** | RESIDE-Indoor | 38.11 | 0.991 | MAXIM-2S | 14.1M | 216G |
| **Dehazing** | RESIDE-Outdoor | 34.19 | 0.985 | MAXIM-2S | 14.1M | 216G |
| **Enhancement** | LOL | 23.43 | 0.863 | MAXIM-2S | 14.1M | 216G |
| **Enhancement** | FiveK | 26.15 | 0.945 | MAXIM-2S | 14.1M | 216G |

Sources: [README.md:85-99]()

## Performance Analysis by Task

### Denoising Performance

MAXIM-3S achieves superior performance on standard denoising benchmarks:
- **SIDD dataset**: 39.96 dB PSNR, 0.960 SSIM
- **DND dataset**: 39.84 dB PSNR, 0.954 SSIM

```mermaid
graph LR
    subgraph "MAXIM_DenoiseProcess"
        NoisyInput["Noisy Image"] --> MAXIM3S["MAXIM-3S Model"]
        MAXIM3S --> CleanOutput["Clean Image Output"]
    end

    style NoisyInput stroke-dasharray: 5 5
    style CleanOutput stroke-width:2px
```

### Deblurring Performance

MAXIM-3S exhibits strong performance across multiple deblurring datasets:
- **GoPro**: 32.86 dB PSNR, 0.961 SSIM (synthetic blur)
- **HIDE**: 32.83 dB PSNR, 0.956 SSIM (synthetic blur) 
- **REDS**: 28.93 dB PSNR, 0.865 SSIM (synthetic blur)
- **RealBlur-R**: 39.45 dB PSNR, 0.962 SSIM (realistic blur)
- **RealBlur-J**: 32.84 dB PSNR, 0.935 SSIM (realistic blur)

The model demonstrates effective deblurring capabilities on both synthetic and realistic blur datasets.

### Deraining Performance

MAXIM-2S exhibits strong performance on deraining datasets:
- **Rain13k**: 33.24 dB PSNR, 0.933 SSIM (rain streak removal)
- **Raindrop**: 31.87 dB PSNR, 0.935 SSIM (raindrop removal)

### Dehazing Performance

MAXIM-2S shows exceptional results on dehazing tasks:
- **RESIDE-Indoor**: 38.11 dB PSNR, 0.991 SSIM
- **RESIDE-Outdoor**: 34.19 dB PSNR, 0.985 SSIM

### Enhancement Performance

MAXIM-2S demonstrates effective performance on image enhancement tasks:
- **LOL**: 23.43 dB PSNR, 0.863 SSIM (low-light enhancement)
- **FiveK**: 26.15 dB PSNR, 0.945 SSIM (photo retouching)

Sources: [README.md:80-99]()

## Evaluation Process Implementation

The performance evaluation procedure is implemented in the `run_eval.py` script, which processes test images and calculates quality metrics. The core evaluation loop is outlined below:

```mermaid
flowchart TD
    Start["Start Evaluation"] --> LoadParams["Load model parameters"]
    LoadParams --> LoadImages["Load test images"]
    LoadImages --> InitModel["Initialize model"]
    
    InitModel --> ProcessLoop["For each image"]
    
    ProcessLoop --> PreprocessImage["Preprocess image
    - Make shape even
    - Mod padding (multiple of 64)
    - Expand dimensions"]
    
    PreprocessImage --> |"Optional"| EnsembleAugment["Geometric augmentation"]
    PreprocessImage --> ModelApply["Model inference"]
    EnsembleAugment --> ModelApply
    
    ModelApply --> ExtractPreds["Extract predictions"]
    ExtractPreds --> |"Optional"| Deaugment["Geometric deaugmentation"]
    
    ExtractPreds --> Unpad["Unpad to original size"]
    Deaugment --> Unpad
    
    Unpad --> CalculatePSNR["Calculate PSNR"]
    CalculatePSNR --> SaveResults["Save results"]
    
    SaveResults --> NextImage["Next image"]
    NextImage --> |"More images"| ProcessLoop
    NextImage --> |"No more images"| CalcStats["Calculate statistics"]
    
    CalcStats --> ReportResults["Report average PSNR"]
    ReportResults --> End["End Evaluation"]
```

The evaluation process includes several key components:

1. **Model Loading**: Loads pre-trained model parameters from checkpoints
2. **Preprocessing**: Prepares images for model input with proper padding and formatting
3. **Inference**: Runs the model on input images, with optional geometric ensemble
4. **Postprocessing**: Extracts predictions and removes padding
5. **Metric Calculation**: Computes PSNR and other metrics
6. **Results Aggregation**: Calculates average scores across the test set

Sources: [maxim/run_eval.py:320-416]()

## Performance Optimization Techniques

Several techniques can be employed to optimize MAXIM's performance:

1. **Geometric Ensemble**: As described earlier, applying multiple geometric transformations and averaging the results can improve performance at the cost of increased computation.

2. **Model Selection**: Choosing the appropriate model variant for each task:
   - MAXIM-3S (larger model) for tasks requiring finer details like denoising and deblurring
   - MAXIM-2S (smaller model) for tasks like deraining, dehazing, and enhancement

3. **Padding Strategy**: The implementation uses symmetric padding to avoid boundary artifacts:
   ```python
   image = jnp.pad(
       image, [(padh // 2, padh // 2), (padw // 2, padw // 2), (0, 0)],
       mode='reflect')
   ```

Sources: [maxim/run_eval.py:91-101](), [maxim/run_eval.py:311-317]()

## Summary

MAXIM demonstrates state-of-the-art performance across various image processing tasks. The model's versatility is evidenced by its superior results on multiple benchmarks spanning denoising, deblurring, deraining, dehazing, and enhancement tasks.

Key performance characteristics:
- MAXIM-3S (22.2M parameters) excels at detail-intensive tasks like denoising and deblurring
- MAXIM-2S (14.1M parameters) provides strong performance on deraining, dehazing, and enhancement tasks
- Geometric ensemble techniques can further improve results
- The evaluation framework provides a standardized methodology for performance assessment

These benchmark results establish MAXIM as a leading solution for image processing tasks, with particularly strong performance on denoising and dehazing tasks where it achieves PSNR values above 39 dB and SSIM values above 0.95.

Sources: [README.md:20-31](), [README.md:85-99]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides guidelines and information for contributing to the MAXIM project, a multi-axis MLP framework for image processing tasks. For information about using MAXIM models for specific image processing tasks, see [Using MAXIM](#4).

## Overview

MAXIM is an open-source project released under the Apache License 2.0. The project welcomes contributions from the community, including bug fixes, feature enhancements, documentation improvements, and more.

```mermaid
flowchart TD
    subgraph "Contribution Process"
        A["Fork Repository"] --> B["Set Up Environment"]
        B --> C["Make Changes"]
        C --> D["Test Changes"]
        D --> E["Submit Pull Request"]
        E --> F["Code Review"]
        F --> G["Merge"]
    end
```

Sources: [CONTRIBUTING.md:1-30]()

## Licensing and Legal Requirements

### Apache License 2.0

The MAXIM project is licensed under the Apache License 2.0, which allows for free use, modification, and distribution of the code, subject to certain conditions.

### Contributor License Agreement

All contributions to MAXIM must be accompanied by a Contributor License Agreement (CLA):

- You (or your employer) retain the copyright to your contribution
- The CLA gives Google permission to use and redistribute your contributions as part of the project
- If you've already submitted a CLA for another Google project, you generally don't need to submit a new one
- Visit https://cla.developers.google.com/ to see your current agreements or sign a new one

Sources: [CONTRIBUTING.md:6-17](), [LICENSE:1-202]()

## Development Setup

Before contributing to MAXIM, you need to set up your development environment:

```mermaid
flowchart LR
    subgraph "Development Environment Setup"
        A["Clone Repository"] --> B["Install Dependencies"]
        B --> C["Set Up Project"]
    end
    
    B --> |"pip install -r requirements.txt"| B1["Install Required Packages"]
    C --> |"pip install ."| C1["Install Project in Development Mode"]
```

### Required Steps

1. Fork and clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Set up the project: `pip install .`

Sources: [README.md:67-78]()

## Repository Structure

Understanding the repository structure is essential for effective contributions:

```mermaid
flowchart TD
    subgraph "MAXIM Repository Structure"
        Root["github.com/google-research/maxim"] --> Docs["Documentation Files"]
        Root --> Setup["Setup Files"]
        Root --> MaximDir["maxim/"]
        
        Docs --> README["README.md"]
        Docs --> CONTRIBUTING["CONTRIBUTING.md"]
        Docs --> LICENSE["LICENSE"]
        
        Setup --> Requirements["requirements.txt"]
        Setup --> SetupPy["setup.py"]
        Setup --> Cog["cog.yaml"]
        
        MaximDir --> RunEval["run_eval.py"]
        MaximDir --> Predict["predict.py"]
        MaximDir --> ModelsDir["models/"]
        MaximDir --> ImagesDir["images/"]
        
        ModelsDir --> MaximModel["maxim.py"]
        ModelsDir --> ModelInit["__init__.py"]
        
        ImagesDir --> TaskDirs["Task-specific directories"]
    end
```

Sources: [README.md:61-101]()

## Contribution Workflow

### Creating Issues

Before submitting a contribution, consider opening an issue to discuss proposed changes, especially for larger modifications. This helps ensure your contribution aligns with the project's goals.

### Pull Request Process

The MAXIM project follows a standard GitHub pull request workflow:

1. **Fork the repository**: Create your own fork of the project
2. **Create a branch**: Make your changes in a new branch
3. **Make your changes**: Implement your feature or fix
4. **Test your changes**: Ensure your changes work as expected
5. **Submit a pull request**: Open a PR against the main repository
6. **Code review**: Address feedback from project maintainers
7. **Merge**: Once approved, your changes will be merged

All submissions, including those from project members, require review through GitHub pull requests.

```mermaid
flowchart LR
    subgraph "GitHub Pull Request Workflow"
        A["Fork Repository"] --> B["Create Branch"]
        B --> C["Make Changes"]
        C --> D["Test Changes"]
        D --> E["Submit PR"]
        E --> F["Code Review"]
        F --> G["Address Feedback"]
        G --> |"Changes Approved"| H["Merge PR"]
        G --> |"More Changes Needed"| F
    end
```

Sources: [CONTRIBUTING.md:19-24]()

## Code Standards and Guidelines

When contributing to MAXIM, please follow these guidelines:

### Documentation

- Document new features, APIs, or significant changes
- Use clear, concise language in comments and documentation
- Include examples where appropriate

### Code Style

While the repository doesn't explicitly define a code style guide, follow the conventions used in the existing codebase:
- Consistent indentation
- Meaningful variable and function names
- Clear comments for complex sections

### Testing

- Test your changes to ensure they work as expected
- For model modifications, verify performance on relevant datasets
- Include test cases for new features when possible

## Community Guidelines

The MAXIM project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/), which emphasize:

- Using welcoming and inclusive language
- Being respectful of differing viewpoints and experiences
- Gracefully accepting constructive criticism
- Focusing on what is best for the community

Sources: [CONTRIBUTING.md:26-30]()

## Acknowledgements

When contributing, consider that your work may be building upon or extending the work of others. The MAXIM repository acknowledges that it is built on other repositories including:
- vision_transformer
- musiq
- HiT
- MPRNet
- HINet

Your contributions should similarly respect and acknowledge prior work where applicable.

Sources: [README.md:234-236]()

## Alternative Implementations

If you're interested in contributing alternative implementations, note that there are already some community implementations available:

- PyTorch implementation: maxim-pytorch
- TensorFlow port: maxim-tf

These can serve as reference points for other implementation approaches.

```mermaid
flowchart LR
    subgraph "MAXIM Implementations"
        Original["MAXIM (Official)"] --- PyTorch["maxim-pytorch"]
        Original --- TensorFlow["maxim-tf"]
        Original --- NewImpl["Your Implementation"]
    end
```

Sources: [README.md:36-45]()