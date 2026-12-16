<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/frame-interpolation · page 4 Interpolation Engine · fetched 2026-11-24 -->

# Interpolation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/interpolator.py](eval/interpolator.py)
- [eval/util.py](eval/util.py)

</details>



The Interpolation Engine is the core component responsible for generating intermediate frames between existing input frames in the FILM (Frame Interpolation for Large Motion) system. This document details the implementation, architecture, and operational modes of the interpolation engine.

For information about using the command-line interfaces that utilize this engine, see [Command-line Interfaces](#3). For details on the specific interpolator class implementation, see [Interpolator Class](#4.1).

## Overview

The interpolation engine takes two input frames and generates one or more intermediate frames based on specified time steps. It provides mechanisms for handling various image sizes, including high-resolution images through patch-based processing, and offers multiple interpolation strategies for generating frames.

```mermaid
flowchart TD
    A["Input Frames"] --> B["Interpolation Engine"]
    B --> C["Interpolator Class"]
    B --> D["Recursive Interpolation"]
    B --> E["Patch-based Processing"]
    
    C --> F["TensorFlow Model"]
    C --> G["Image Alignment"]
    
    F --> H["Frame Synthesis"]
    
    D --> I["Single-step Mode"]
    D --> J["Multi-step Mode"]
    
    E --> K["Image to Patches"]
    E --> L["Patches to Image"]
    
    H --> M["Output Frames"]
    I --> M
    J --> M
    L --> M
```

Sources: [eval/interpolator.py:129-209](), [eval/util.py:62-153]()

## Core Components

### Interpolator Class

The `Interpolator` class is the primary interface for frame interpolation operations. It wraps a TensorFlow saved model and manages the interpolation process, including optional image alignment and patch-based processing for handling high-resolution images.

Key features:
- Loads a pre-trained model from a specified path
- Handles input image padding to ensure compatibility with model requirements
- Supports subdivision of large images into manageable patches
- Provides direct interpolation at specified time steps

```mermaid
classDiagram
    class Interpolator {
        +__init__(model_path, align, block_shape)
        +interpolate(x0, x1, dt)
        +__call__(x0, x1, dt)
        -_model
        -_align
        -_block_shape
    }
    
    Interpolator --> TensorFlowModel : uses
    Interpolator --> ImageProcessing : applies
    
    class TensorFlowModel {
        +__call__(inputs)
    }
    
    class ImageProcessing {
        +pad_to_align()
        +image_to_patches()
        +patches_to_image()
    }
```

Sources: [eval/interpolator.py:129-209]()

### Patch-based Processing

For high-resolution images that may exceed GPU memory constraints, the interpolation engine implements a patch-based approach. Images are divided into non-overlapping patches, processed independently, and then reassembled into the final output image.

```mermaid
flowchart LR
    A["High-res Image"] --> B["image_to_patches()"]
    B --> C["Patch 1"] & D["Patch 2"] & E["..."] & F["Patch N"]
    
    C & D & E & F --> G["Process Each Patch"]
    
    G --> H["Processed Patch 1"] & I["Processed Patch 2"] & J["..."] & K["Processed Patch N"]
    
    H & I & J & K --> L["patches_to_image()"]
    L --> M["Interpolated High-res Image"]
```

Sources: [eval/interpolator.py:66-126](), [eval/interpolator.py:192-209]()

### Recursive Interpolation

The recursive interpolation mechanism generates multiple frames between two input frames by recursively interpolating at midpoints. This approach is particularly useful when the model is specifically trained for midpoint prediction (t=0.5).

```mermaid
flowchart TD
    A["Frame1"] --> B["Midpoint Interpolation"]
    C["Frame2"] --> B
    
    B --> D["Mid Frame"]
    
    A --> E["Recursive Call"]
    D --> E
    
    D --> F["Recursive Call"]
    C --> F
    
    E --> G["Frames 1..Mid"]
    F --> H["Frames Mid..2"]
```

Sources: [eval/util.py:62-92]()

## Interpolation Workflows

### Single Frame Interpolation

The simplest workflow is direct interpolation between two frames at a specified time step. The engine processes the input frames through the TensorFlow model to generate a single intermediate frame.

```mermaid
sequenceDiagram
    participant Client
    participant Interpolator
    participant TFModel as "TensorFlow Model"
    
    Client->>Interpolator: interpolate(x0, x1, dt)
    
    alt Alignment Required
        Interpolator->>Interpolator: _pad_to_align(x0, x1)
    end
    
    Interpolator->>TFModel: __call__(inputs)
    TFModel-->>Interpolator: result
    
    alt Alignment Applied
        Interpolator->>Interpolator: crop_to_bounding_box()
    end
    
    Interpolator-->>Client: interpolated frame
```

Sources: [eval/interpolator.py:153-176]()

### Multiple Frame Interpolation

To generate multiple frames, the engine uses a recursive approach that repeatedly interpolates at midpoints. This allows for the creation of arbitrary numbers of intermediate frames.

```mermaid
flowchart TD
    A["Input Frames"] --> B["interpolate_recursively_from_files()"]
    A --> C["interpolate_recursively_from_memory()"]
    
    B --> D["_recursive_generator()"]
    C --> D
    
    D --> E["Recursive Midpoint Interpolation"]
    
    E --> F["Interpolated Frame 1"]
    E --> G["Interpolated Frame 2"]
    E --> H["..."]
    E --> I["Interpolated Frame N"]
```

Sources: [eval/util.py:94-153]()

### High-Resolution Processing

For high-resolution images, direct processing might exceed available GPU memory. The engine provides a patch-based approach that divides the input into smaller patches, processes each patch independently, and then reconstructs the final image.

```mermaid
sequenceDiagram
    participant Client
    participant Interpolator
    participant PatchProcessor
    
    Client->>Interpolator: __call__(x0, x1, dt)
    
    alt High-resolution (block_shape provided)
        Interpolator->>PatchProcessor: image_to_patches(x0, block_shape)
        Interpolator->>PatchProcessor: image_to_patches(x1, block_shape)
        
        loop For each patch pair
            Interpolator->>Interpolator: interpolate(patch0, patch1, dt)
        end
        
        Interpolator->>PatchProcessor: patches_to_image(output_patches, block_shape)
    else Standard resolution
        Interpolator->>Interpolator: interpolate(x0, x1, dt)
    end
    
    Interpolator-->>Client: interpolated frame
```

Sources: [eval/interpolator.py:177-209]()

## Technical Implementation

### Image Alignment

The interpolation engine can optionally align input images to ensure dimensions are compatible with model requirements. This is done by padding the images so their dimensions are divisible by a specified alignment factor.

```mermaid
flowchart LR
    A["Input Image"] --> B["_pad_to_align()"]
    B --> C["Padded Image"]
    B --> D["Crop Bounding Box"]
    
    C --> E["Model Processing"]
    E --> F["Output Image"]
    
    D --> G["crop_to_bounding_box()"]
    F --> G
    G --> H["Final Output"]
```

Sources: [eval/interpolator.py:30-63](), [eval/interpolator.py:166-175]()

### TensorFlow Model Integration

The interpolation engine wraps a TensorFlow saved model, providing a clean interface to the underlying neural network. The model expects inputs in a specific format and produces interpolated frames.

Input format to the TensorFlow model:
- `x0`: First image batch with shape (batch_size, height, width, channels)
- `x1`: Second image batch with shape (batch_size, height, width, channels)
- `time`: Sub-frame time in range [0,1] with shape (batch_size, 1)

```mermaid
flowchart TD
    A["Interpolator"] --> B["TensorFlow SavedModel"]
    
    C["x0: First Frame"] --> B
    D["x1: Second Frame"] --> B
    E["time: Interpolation Time"] --> B
    
    B --> F["Interpolated Frame"]
```

Sources: [eval/interpolator.py:135-151](), [eval/interpolator.py:170-172]()

### Memory Efficiency

The interpolation engine implements several strategies to manage memory usage:

1. **Patch-based processing**: Divides large images into smaller patches to prevent GPU memory overflow
2. **Streamed processing**: Yields frames one by one rather than loading all frames into memory
3. **On-demand loading**: Can load frames from files as needed rather than preloading

These strategies allow the system to handle large videos and high-resolution images efficiently.

Sources: [eval/interpolator.py:66-126](), [eval/util.py:94-153]()

## Utility Functions

Beyond the core `Interpolator` class, the engine includes several utility functions for managing the interpolation process:

| Function | Purpose |
|----------|---------|
| `_pad_to_align()` | Pads images to ensure dimensions are divisible by a specified factor |
| `image_to_patches()` | Splits an image into non-overlapping patches |
| `patches_to_image()` | Reconstructs an image from patches |
| `_recursive_generator()` | Implements recursive midpoint interpolation algorithm |
| `interpolate_recursively_from_files()` | Generates interpolated frames from image files |
| `interpolate_recursively_from_memory()` | Generates interpolated frames from in-memory images |
| `read_image()` | Reads an image file and converts to floating-point format |
| `write_image()` | Writes a floating-point image to a file |

Sources: [eval/interpolator.py:30-126](), [eval/util.py:29-153]()

## Integration with Other Components

The interpolation engine is a central component that integrates with other parts of the FILM system:

```mermaid
flowchart TD
    A["Command-Line Interfaces"] --> B["Interpolation Engine"]
    C["Model Training"] --> D["Pre-trained Models"]
    D --> B
    
    B --> E["Interpolator Class"]
    B --> F["Utility Functions"]
    
    E --> G["Single Frame API"]
    E --> H["Multiple Frame API"]
    E --> I["High-res Processing"]
    
    G --> J["Output Frames/Video"]
    H --> J
    I --> J
```

Sources: [eval/interpolator.py:129-209](), [eval/util.py:15-163]()

---

