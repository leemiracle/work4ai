<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/frame-interpolation · page 2 System Architecture · fetched 2026-11-24 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval/interpolator.py](eval/interpolator.py)
- [eval/util.py](eval/util.py)

</details>



This document provides a comprehensive overview of the system architecture of the FILM (Frame Interpolation for Large Motion) framework. It describes the overall design, key components, and their interactions in the system. For information about using specific command-line interfaces, see [Command-line Interfaces](#3). For details on the interpolation algorithms themselves, see [Interpolation Engine](#4).

## High-Level Architecture Overview

The FILM system architecture is designed around a neural network model that performs frame interpolation without requiring pre-trained networks for optical flow or depth estimation.

### System Component Diagram

```mermaid
graph TD
    A["FILM Neural Network"] --> B["Interpolator Class"]
    B --> C["Frame Processing Pipeline"]
    
    subgraph "Core Components"
        A
        B
        D["Recursive Interpolation"]
        E["Patch-based Processing"]
    end
    
    B --> D
    B --> E
    
    subgraph "Command-line Interfaces"
        F["interpolator_test"]
        G["interpolator_cli"]
    end
    
    B --> F
    B --> G
    
    H["Input Frames"] --> B
    B --> I["Output Frames/Video"]
    
    J["SavedModel"] --> A
```

Sources: [README.md:5-8](), [eval/interpolator.py:15-24]()

## Core Components

The FILM system consists of several core components that work together to provide frame interpolation functionality.

### Interpolator Class

The `Interpolator` class serves as the main interface for the frame interpolation functionality. It loads a TensorFlow SavedModel and provides methods for interpolating frames.

```mermaid
classDiagram
    class "Interpolator" {
        -_model: tf.saved_model
        -_align: int
        -_block_shape: List[int]
        +__init__(model_path, align, block_shape)
        +interpolate(x0, x1, dt): np.ndarray
        +__call__(x0, x1, dt): np.ndarray
    }
```

Key features of the Interpolator:
- Loads and wraps a TensorFlow SavedModel
- Provides direct frame interpolation via `interpolate()` method
- Supports patch-based high-resolution processing
- Handles alignment padding for model requirements

Sources: [eval/interpolator.py:129-210]()

### Neural Network Model

The FILM neural network is the core algorithm that performs the actual frame interpolation.

```mermaid
flowchart LR
    A["Input Frames (x0, x1)"] --> B["FILM Neural Network"]
    C["Interpolation Time (dt)"] --> B
    B --> D["Interpolated Frame"]
    
    subgraph "Neural Network"
        E["Multi-scale Feature Extractor"]
        F["Shared Convolution Weights"]
        G["Frame Synthesis"]
    end
    
    B --> E
    E --> F
    F --> G
    G --> D
```

The model accepts two input frames and a time parameter (between 0 and 1) and produces an interpolated frame at the specified time. It uses a multi-scale feature extractor with shared convolution weights across scales.

Sources: [README.md:5-8]()

### Frame Processing Pipeline

The system includes utilities for processing frames at various stages:

```mermaid
graph TD
    A["Input Frame Files"] --> B["read_image()"]
    B --> C["Frame Data (numpy arrays)"]
    C --> D["Interpolator"]
    D --> E["Interpolated Frame Data"]
    E --> F["write_image()"]
    F --> G["Output Frame Files"]
    
    H["interpolate_recursively_from_files()"] --> I["_recursive_generator()"]
    I --> D
```

These utilities handle:
- Reading image files and converting to numpy arrays
- Processing frames through the interpolator
- Writing output frames to files
- Creating videos from interpolated frames

Sources: [eval/util.py:29-59](), [eval/util.py:62-154]()

## Data Flow

The following diagram illustrates how data flows through the FILM system:

```mermaid
flowchart LR
    A["Input Frames"] --> B["Image Loading"]
    B --> C["Numpy Arrays"]
    C --> D["Interpolator.__call__()"]
    
    subgraph "Processing Options"
        E["Direct Interpolation"]
        F["Recursive Interpolation"]
        G["Patch-based High-Resolution"]
    end
    
    D --> E
    D --> F
    D --> G
    
    E --> H["Output Frames"]
    F --> H
    G --> H
    
    H --> I["Image Writing / Video Creation"]
    
    J["TensorFlow SavedModel"] --> D
```

### Processing Modes

The system supports multiple processing modes:

1. **Direct Interpolation**: For single frame interpolation at a specific time point
2. **Recursive Interpolation**: For generating multiple frames by repeatedly interpolating at midpoints
3. **Patch-based Processing**: For handling high-resolution images by subdividing them into patches

Sources: [eval/interpolator.py:153-209](), [eval/util.py:94-154]()

## Patch-based High-Resolution Processing

For high-resolution images, the system uses a patch-based approach:

```mermaid
graph TD
    A["High-resolution Input Frames"] --> B["image_to_patches()"]
    B --> C["Image Patches"]
    C --> D["Process Each Patch"]
    D --> E["Interpolator.interpolate()"]
    E --> F["Interpolated Patches"]
    F --> G["patches_to_image()"]
    G --> H["Reconstructed High-resolution Output"]
```

This process:
1. Subdivides input images into non-overlapping patches
2. Processes each patch pair independently
3. Reconstructs the final interpolated image from the processed patches

Sources: [eval/interpolator.py:66-126](), [eval/interpolator.py:192-207](), [README.md:27-29]()

## Recursive Interpolation

To generate multiple intermediate frames, the system uses recursive midpoint interpolation:

```mermaid
graph TD
    A["Frame1"] --> B["Midpoint Interpolation (t=0.5)"]
    C["Frame2"] --> B
    B --> D["Middle Frame"]
    
    A --> E["Recursive Call (Frame1, Middle)"]
    D --> E
    
    D --> F["Recursive Call (Middle, Frame2)"]
    C --> F
    
    E --> G["Quarter Frame"]
    F --> H["Three-Quarter Frame"]
```

This recursive approach:
1. First interpolates the frame at the midpoint (t=0.5)
2. Then recursively interpolates between original frames and the midpoint
3. Continues the process to the desired depth

Sources: [eval/util.py:62-93](), [README.md:104-126]()

## System Integration

The following table shows how the core components are integrated with command-line interfaces:

| Interface | Primary Function | Core Components Used |
|-----------|------------------|----------------------|
| `interpolator_test` | Single frame interpolation | Interpolator, direct interpolation |
| `interpolator_cli` | Multiple frame interpolation | Interpolator, recursive interpolation |
| `train` | Model training | Neural network model |
| `eval_cli` | Model evaluation | Interpolator, evaluation metrics |

Sources: [README.md:90-126]()

## Deployment Options

The FILM system can be deployed in various ways:

```mermaid
graph LR
    A["User"] --> B["Command-line Interfaces"]
    B --> C["Python Environment"]
    C --> D["TensorFlow"]
    D --> E["FILM Neural Network"]
    
    F["Docker Container"] --> C
    
    G["Pre-trained Models"] --> E
    
    G --> H["L1 Model"]
    G --> I["Style Model"]
    G --> J["VGG Model"]
```

Deployment options include:
- Direct Python command-line usage
- Docker containerization
- Integration with web services (via Hugging Face Spaces, Replicate)

The system supports multiple pre-trained models optimized for different quality metrics (L1, VGG, Style).

Sources: [README.md:31-58](), [README.md:60-83](), [README.md:15-24]()

This architecture allows the FILM system to provide high-quality frame interpolation capabilities with a flexible interface that supports different usage scenarios, from single frame interpolation to creating slow-motion videos from images.

---

