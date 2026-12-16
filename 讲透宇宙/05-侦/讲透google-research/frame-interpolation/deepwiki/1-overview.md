<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/frame-interpolation · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to FILM (Frame Interpolation for Large Motion), a high-quality frame interpolation system implemented in TensorFlow 2. FILM transforms near-duplicate photos into smooth slow-motion footage by generating intermediate frames between existing frames, without requiring pre-trained networks for optical flow or depth estimation.

For installation instructions, see [Installation](#1.1). For detailed explanations of the system architecture, see [System Architecture](#2).

## Purpose and Scope

FILM aims to solve the challenging problem of interpolating frames between images that contain large motion. Unlike many existing approaches, FILM uses a unified single-network approach that doesn't rely on additional pre-trained networks. The system provides:

1. A complete pipeline from data preparation to inference
2. Command-line tools for various interpolation tasks
3. Support for both single and multiple frame interpolation
4. High-resolution image processing capabilities
5. Training pipelines with different loss functions

Sources: [README.md:5-7](), [README.md:90-126]()

## System Architecture

```mermaid
flowchart TD
    subgraph "FILM System"
        A["FILM Neural Network"] --> B["Frame Interpolation"]
        A --> C["Model Training"]
        A --> D["Evaluation"]
        
        B --> E["interpolator_cli"]
        B --> F["interpolator_test"]
        C --> G["training.train"]
        C --> H["build_saved_model_cli"]
        D --> I["eval_cli"]
        
        J["Pre-trained Models"] --> B
    end
    
    subgraph "Input/Output"
        K["Input Frames"] --> B
        B --> L["Interpolated Frames"]
        L --> M["Output Video"]
    end
    
    subgraph "Model Components"
        N["Multi-scale Feature Extractor"]
        O["Shared Convolution Weights"]
    end
    
    A --> N
    A --> O
```

The FILM system consists of a neural network model at its core that performs frame interpolation. The system provides interfaces for running inference, training models, and evaluating performance. The architecture uses a multi-scale feature extractor with shared convolution weights across scales.

Sources: [README.md:5-7](), [README.md:85-126]()

## Key Components

### Neural Network Model

FILM employs a neural network that:
- Takes two input frames and generates intermediate frames
- Uses a multi-scale feature extractor 
- Shares the same convolution weights across scales
- Can be trained using only frame triplets

The model can be trained with different loss functions:
- L1 loss
- VGG-based perceptual loss
- Style loss

Sources: [README.md:5-7](), [README.md:164-172]()

### Command-Line Interfaces

```mermaid
graph TD
    A["FILM System"] --> B["Frame Interpolation"]
    A --> C["Model Training"]
    A --> D["Evaluation"]
    A --> E["Dataset Creation"]
    
    B --> F["eval.interpolator_test"]
    B --> G["eval.interpolator_cli"]
    
    C --> H["training.train"]
    C --> I["training.build_saved_model_cli"]
    
    D --> J["eval.eval_cli"]
    
    E --> K["datasets.create_*_tfrecord"]
    
    F --> L["Single frame interpolation"]
    G --> M["Multiple frame interpolation"]
    G --> N["Video generation"]
```

The system provides multiple command-line interfaces:
- `eval.interpolator_test`: For single frame interpolation between two input frames
- `eval.interpolator_cli`: For multiple frame interpolation and video generation
- `training.train`: For training new models with different loss functions
- `training.build_saved_model_cli`: For creating saved models from checkpoints
- `eval.eval_cli`: For evaluating model performance on benchmark datasets
- `datasets.create_*_tfrecord`: For creating TFRecord files from various datasets

Sources: [README.md:85-126](), [README.md:147-160](), [README.md:180-185](), [README.md:197-236]()

## Interpolation Capabilities

### Single Frame Interpolation

The system can generate a single intermediate frame between two input frames using the `interpolator_test` tool. This is useful for generating frames at specific time points (e.g., t=0.5 for the middle frame).

### Multiple Frame Interpolation

For generating multiple in-between frames, the system uses the `interpolator_cli` tool with the `--times_to_interpolate` parameter. This controls how many times the frame interpolator is invoked, with each invocation doubling the number of frames.

### High-Resolution Support

FILM supports high-resolution frame interpolation using a patch-based approach. By setting `--block_height` and `--block_width` parameters, input images can be subdivided into patches that are processed independently and then reconstructed into the final interpolated frame.

Sources: [README.md:90-126](), [README.md:27-29]()

## Data Flow

```mermaid
flowchart LR
    A["Input Frames"] --> B["FILM Neural Network"]
    B --> C["Feature Extraction"]
    C --> D["Frame Synthesis"]
    D --> E["Interpolated Frame(s)"]
    
    subgraph "Multiple Frame Generation"
        F["Input Frame Pair"] --> G["Recursive Midpoint Interpolation"]
        G --> H["Multiple Output Frames"]
    end
    
    subgraph "High-Resolution Processing"
        I["Input Images"] --> J["Image Subdivision"]
        J --> K["Patch Processing"]
        K --> L["Reconstruction"]
        L --> M["High-Res Output"]
    end
```

The data flow in FILM consists of:
1. Input frames are fed into the neural network
2. The network extracts features at multiple scales
3. The features are processed to synthesize intermediate frames
4. For multiple frame generation, recursive midpoint interpolation is used
5. For high-resolution images, a patch-based approach divides the image, processes each patch, and reconstructs the final output

Sources: [README.md:90-126](), [README.md:27-29]()

## Pre-trained Models

FILM provides pre-trained models with three different training objectives:
- L1: Uses L1 loss for training
- VGG: Uses VGG-based perceptual loss
- Style: Uses style loss

These models can be downloaded from Google Drive and used directly for inference without retraining.

Sources: [README.md:60-83]()

## Datasets

The system supports several benchmark datasets for training and evaluation:
- Vimeo-90K: Primary training dataset
- Middlebury-Other: For evaluation
- UCF101: For evaluation
- Xiph: For evaluation

Each dataset can be processed into TFRecord format using the provided dataset creation scripts.

Sources: [README.md:128-160]()

## Training and Evaluation

FILM provides a complete training pipeline with different loss functions. The training process outputs checkpoints and a SavedModel for inference. The system also includes evaluation tools for benchmark datasets, measuring performance using metrics like PSNR and SSIM.

Sources: [README.md:162-236]()

## Typical Usage

The most common usage scenarios include:
1. Generating a single intermediate frame between two images
2. Creating a slow-motion video sequence from a set of input frames
3. Training a custom model with different loss functions
4. Evaluating model performance on benchmark datasets

Sources: [README.md:85-126](), [README.md:162-236]()

---

