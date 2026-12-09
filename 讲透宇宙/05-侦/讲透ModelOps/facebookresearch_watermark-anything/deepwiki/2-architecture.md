<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/watermark-anything · page 2 Architecture · fetched 2026-11-28 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/inference_utils.py](notebooks/inference_utils.py)

</details>



This document provides a technical overview of the Watermark Anything system architecture, explaining its core components, workflows, and integration patterns. It describes how different parts of the system interact to embed and detect localized watermarks in images.

For information about using the system, see [Usage](#3). For details about training the model, see [Training](#4).

## System Overview

**Watermark Anything System Architecture**
```mermaid
classDiagram
    class Wam {
        +embedder
        +extractor
        +augmenter
        +attenuation
        +scaling_w
        +scaling_i
        +embed(img_pt, wm_msg)
        +detect(img_w)
    }
    
    class Embedder {
        +nbits
    }
    
    class Extractor {
        +img_size
        +nbits
    }
    
    class Augmenter {
        +apply_augmentations()
    }
    
    class JND {
        +preprocess()
        +postprocess()
    }
    
    Wam *-- Embedder : "contains"
    Wam *-- Extractor : "contains"
    Wam *-- Augmenter : "contains"
    Wam *-- JND : "contains as attenuation"
```

The Watermark Anything architecture follows a modular design centered around the `Wam` class, which integrates four specialized components:

1. **Embedder**: Embeds watermark bits into images
2. **Extractor**: Detects and extracts watermark bits from watermarked images
3. **Augmenter**: Simulates real-world image transformations for robustness
4. **JND (Just Noticeable Difference)**: Controls watermark strength for imperceptibility

This architecture enables flexible watermarking while maintaining separation of concerns between different functional aspects.

Sources: [notebooks/inference_utils.py:23-26](), [notebooks/inference_utils.py:67-68]()

## Core Components

### Wam

The `Wam` class serves as the central component coordinating the watermarking process. It encapsulates the embedder, extractor, augmenter, and JND components, providing a unified interface for watermark embedding and detection.

**Wam Component Relationships**
```mermaid
flowchart TD
    A["Wam"] --> B["embed()"]
    A --> C["detect()"]
    
    B --> D["Embedder"]
    B --> E["Augmenter"]
    B --> F["JND attenuation"]
    
    C --> G["Extractor"]
    
    H["scaling_w parameter"] --> B
    H --> C
    
    I["scaling_i parameter"] --> B
```

Key properties:
- `embedder`: Model for embedding watermark bits
- `extractor`: Model for detecting watermark bits
- `augmenter`: Component for applying transformations
- `attenuation`: JND component for controlling watermark strength
- `scaling_w`: Parameter controlling imperceptibility/robustness trade-off
- `scaling_i`: Parameter controlling image quality loss weight

Key methods:
- `embed(img_pt, wm_msg)`: Embeds a watermark message into an image
- `detect(img_w)`: Detects and extracts a watermark from an image

Sources: [notebooks/inference_utils.py:67-68](), [README.md:106-108]()

### Embedder

The Embedder component embeds watermark bits into images. Various embedder models can be configured, with the default being `vae_small`.

Key attributes:
- `nbits`: Number of bits in the watermark message (default: 32)

Sources: [notebooks/inference_utils.py:58](), [README.md:217]()

### Extractor

The Extractor component detects and extracts watermark bits from images. The default extractor model is `sam_base`, based on the Segment Anything Model.

Key attributes:
- `img_size`: Size of the input image (default: 256x256)
- `nbits`: Number of bits in the watermark message (default: 32)

Sources: [notebooks/inference_utils.py:59](), [README.md:216]()

### Augmenter

The Augmenter component applies transformations to images during training to simulate real-world alterations, making the watermarking system more robust.

Configuration is loaded from the `augmentation_config` file, which defines the types and parameters of augmentations to apply.

Sources: [notebooks/inference_utils.py:54-60](), [README.md:216-217]()

### JND (Just Noticeable Difference)

The JND component controls watermark strength to ensure imperceptibility by determining how much modification can be applied to each image region without being noticeable.

Key methods:
- `preprocess()`: Prepares images for JND calculation using `unnormalize_img`
- `postprocess()`: Applies JND-based attenuation using `normalize_img`

Sources: [notebooks/inference_utils.py:62-64](), [README.md:235]()

## Workflow Architecture

### Embedding Workflow

**Watermark Embedding Process**
```mermaid
sequenceDiagram
    participant User
    participant Wam
    participant Embedder
    participant JND
    
    User->>Wam: "embed(img_pt, wm_msg)"
    Wam->>Embedder: "Process image and message"
    Embedder->>Wam: "Return embedded image"
    Wam->>JND: "Apply attenuation (if configured)"
    JND->>Wam: "Return attenuated image"
    Wam->>User: "Return watermarked image"
```

The embedding workflow processes an input image and watermark message through the following steps:

1. User calls `wam.embed(img_pt, wm_msg)` with an image and watermark message
2. Embedder processes the image and watermark message
3. JND component applies attenuation (if configured)
4. Watermarked image is returned as part of the output dictionary

This process can be customized by applying a mask to watermark only specific regions:
```python
mask = create_random_mask(img_pt, num_masks=1, mask_percentage=proportion_masked)
img_w = outputs['imgs_w'] * mask + img_pt * (1 - mask)
```

Sources: [README.md:131-135]()

### Detection Workflow

**Watermark Detection Process**
```mermaid
sequenceDiagram
    participant User
    participant Wam
    participant Extractor
    
    User->>Wam: "detect(img_w)"
    Wam->>Extractor: "Process watermarked image"
    Extractor->>Wam: "Return mask and bit predictions"
    Wam->>User: "Return predictions"
```

The detection workflow extracts watermark information from a watermarked image through:

1. User calls `wam.detect(img_w)` with a watermarked image
2. Extractor processes the image to detect watermark mask and bits
3. System returns predictions, including:
   - Mask predictions: Location of the watermark (`preds[:, 0, :, :]`)
   - Bit predictions: Watermark message content (`preds[:, 1:, :, :]`)

The predicted message is then decoded using the `msg_predict_inference` function, which combines mask and bit predictions to extract the watermark message.

Sources: [README.md:138-144]()

### Multiple Watermark Workflow

The system supports embedding and detecting multiple watermarks in a single image using DBSCAN clustering.

**Multiple Watermark Detection Process**
```mermaid
flowchart TD
    A["Watermarked Image"] --> B["wam.detect()"]
    B --> C["Predicted Mask"]
    B --> D["Predicted Bits"]
    C --> E["multiwm_dbscan()"]
    D --> E
    E --> F["Cluster Centroids"]
    F --> G["Decoded Messages"]
```

Multiple watermark workflow:

1. Detection process produces mask and bit predictions
2. `multiwm_dbscan` function applies DBSCAN clustering to group pixels with similar bit predictions
3. Each cluster's centroid represents a different watermark message
4. Messages are decoded from each centroid

The DBSCAN clustering parameters:
- `epsilon`: Minimum distance between decoded messages in a cluster
- `min_samples`: Minimum number of pixels required to form a cluster

Sources: [README.md:160-205](), [notebooks/inference_utils.py:111-167]()

## Configuration Architecture

The system uses a configuration-based approach to initialize components and control behavior.

**Model Configuration and Initialization**
```mermaid
flowchart TD
    A["load_model_from_checkpoint()"] --> B["JSON Parameters"]
    A --> C["Checkpoint Weights"]
    
    B --> D["embedder_config"]
    B --> E["extractor_config"]
    B --> F["augmentation_config"]
    B --> G["attenuation_config"]
    
    D --> H["build_embedder()"]
    E --> I["build_extractor()"]
    F --> J["Augmenter()"]
    G --> K["JND()"]
    
    H --> L["Wam()"]
    I --> L
    J --> L
    K --> L
    C --> L
```

The configuration architecture:

1. Load parameters from a JSON file using `load_model_from_checkpoint`
2. Load model weights from a checkpoint file
3. Construct individual components based on configurations
4. Assemble components into a complete `Wam` model

Key configuration files:
- `embedder_config`: Configures the embedder model
- `extractor_config`: Configures the extractor model
- `augmentation_config`: Defines augmentations for training
- `attenuation_config`: Configures the JND component

Sources: [notebooks/inference_utils.py:35-78]()

## Imperceptibility-Robustness Trade-off Control

A key architectural feature is the ability to control the trade-off between imperceptibility and robustness through the `scaling_w` parameter.

**Trade-off Control System**
```mermaid
graph TD
    A["wam.scaling_w Factor"] --> B{"Trade-off Control"}
    B -->|"Decrease scaling_w"| C["Higher Imperceptibility"]
    B -->|"Increase scaling_w"| D["Higher Robustness"]
    
    C --> E["Better Image Quality"]
    C --> F["Lower Watermark Robustness"]
    D --> G["Worse Image Quality"]
    D --> H["Higher Watermark Robustness"]
```

This control system allows users to:
- Decrease `scaling_w` to prioritize image quality (imperceptibility)
- Increase `scaling_w` to prioritize watermark robustness
- Find an optimal balance for specific use cases

The README recommends a default value of 2.0 for `scaling_w`, which can be adjusted based on requirements.

Sources: [README.md:106-108]()

## Implementation Structure

The system's implementation follows this structure:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Wam | `watermark_anything.models.Wam` | Main model integrating all components |
| Embedder | `watermark_anything.models.build_embedder` | Embeds watermark bits into images |
| Extractor | `watermark_anything.models.build_extractor` | Detects watermark bits from images |
| Augmenter | `watermark_anything.augmentation.augmenter.Augmenter` | Applies augmentations for robustness |
| JND | `watermark_anything.modules.jnd.JND` | Controls watermark strength |
| Utilities | `notebooks.inference_utils` | Helper functions for inference |

Sources: [notebooks/inference_utils.py:23-26](), [notebooks/inference_utils.py:35-78]()

## Summary

The Watermark Anything architecture provides a flexible, modular system for embedding and detecting localized watermarks in images. Its key features include:

1. Modular design with separate embedder, extractor, augmenter, and JND components
2. Support for single and multiple watermark embedding and detection
3. Configurable trade-off between imperceptibility and robustness
4. Compatibility with different mask types for localized watermarking

This architecture enables robust watermarking that can withstand various image transformations while maintaining visual imperceptibility.

---

