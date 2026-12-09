<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/watermark-anything · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [LICENSE-COCO](LICENSE-COCO)
- [README.md](README.md)

</details>



## Introduction to Watermark Anything

Watermark Anything (WAM) is a system designed to embed and detect localized watermarks in images. Unlike traditional watermarking approaches, WAM can place watermarks in specific regions of an image and supports embedding multiple distinct watermarks within a single image. This overview provides a high-level understanding of the system's purpose, architecture, and functionality.

For detailed information about the system architecture and components, see [Architecture](#2).

Sources: [README.md:1-13]()

## System Purpose

The primary purpose of Watermark Anything is to provide a robust, flexible framework for image watermarking with the following objectives:

- Enable embedding invisible watermarks that preserve image quality
- Support localized watermarking within specific image regions
- Allow multiple watermarks to be embedded within a single image
- Provide reliable detection and decoding of embedded watermarks
- Maintain watermark integrity despite common image modifications (cropping, compression, etc.)

The system is designed to balance two competing goals: imperceptibility (minimal visual impact) and robustness (resistance to removal).

Sources: [README.md:3-4](), [README.md:106-108]()

## Key Features

- **Localized Watermarking**: Embed watermarks in specific regions of an image
- **Multiple Watermarks**: Place different watermarks in different parts of an image
- **Adjustable Trade-off**: Control the balance between visual quality and watermark robustness
- **Pre-trained Models**: Ready-to-use models trained for different scenarios
- **Detection and Decoding**: Extract and decode watermarks from processed images
- **DBSCAN Clustering**: Identify and separate multiple watermarks during detection

Sources: [README.md:3-4](), [README.md:106-108]()

## Core System Architecture

The Watermark Anything system is built around a central `Wam` class that integrates several specialized components.

```mermaid
classDiagram
    class "Wam" {
        +embedder
        +extractor
        +augmenter
        +attenuation
        +scaling_w
        +scaling_i
        +embed(img_pt, wm_msg)
        +detect(img_w)
    }
    
    class "Embedder" {
        +nbits
    }
    
    class "Extractor" {
        +img_size
        +nbits
    }
    
    class "Augmenter" {
        +apply_augmentations()
    }
    
    class "JND" {
        +preprocess()
        +postprocess()
    }
    
    "Wam" *-- "Embedder" : contains
    "Wam" *-- "Extractor" : contains
    "Wam" *-- "Augmenter" : contains
    "Wam" *-- "JND" : contains as attenuation
```

**Core Components:**
- **Wam**: Main class that orchestrates the watermarking process
- **Embedder**: Neural network that embeds watermark bits into images
- **Extractor**: Detects and extracts watermark bits from images
- **Augmenter**: Applies transformations to simulate real-world image alterations
- **JND (Just Noticeable Difference)**: Controls watermark strength for imperceptibility

Sources: [README.md:70-96]()

## Watermarking Process Flow

```mermaid
flowchart TD
    A["Original Image"] --> B["wam.embed()"]
    M["Watermark Message"] --> B
    B --> C["Watermarked Image"]
    C --> D["wam.detect()"]
    D --> E["Predicted Mask"]
    D --> F["Predicted Bits"]
    E --> G["Message Prediction"]
    F --> G
    G --> H["Decoded Message"]
    
    subgraph "Optional Components"
        I["create_random_mask()"]
        J["Multiple Watermark Embedding"]
        K["multiwm_dbscan()"]
    end
    
    I -.-> B
    J -.-> B
    D -.-> K
    K -.-> G
```

This flowchart illustrates the typical watermarking process:
1. An original image and watermark message (binary bits) are inputs to the embedding process
2. The embedding process produces a watermarked image
3. The detection process extracts a predicted mask and bits
4. These are used to decode the embedded message
5. Optional components include random mask creation, multiple watermark embedding, and DBSCAN clustering

Sources: [README.md:110-155](), [README.md:160-205]()

## Model Types and Versions

Watermark Anything comes with two pre-trained models:

| Model Name | Training Dataset | License | Purpose |
|------------|------------------|---------|---------|
| wam_mit.pth | SA-1B (Segment Anything) | MIT | Latest model with enhanced robustness |
| wam_coco.pth | COCO (with safety filters) | CC-BY-NC | Original model from the paper |

Both models can be used with the same code interface but have different licensing terms.

Sources: [README.md:42-46](), [README.md:48-57](), [README.md:242-249]()

## Imperceptibility vs. Robustness Control

```mermaid
graph LR
    A["wam.scaling_w Parameter"] --> B{"Trade-off Control"}
    B -->|"Decrease scaling_w"| C["Higher Imperceptibility"]
    B -->|"Increase scaling_w"| D["Higher Robustness"]
    
    C --> E["Better Image Quality"]
    C --> F["Lower Watermark Robustness"]
    D --> G["Worse Image Quality"]
    D --> H["Higher Watermark Robustness"]
```

The `scaling_w` parameter in the Wam model is a key control mechanism that allows users to adjust the trade-off between:
- **Imperceptibility**: How invisible the watermark appears in the image
- **Robustness**: How well the watermark survives image modifications

For detailed information about this trade-off, see [Imperceptibility vs. Robustness](#6).

Sources: [README.md:106-108]()

## Code Organization

The system is organized into several key modules:

```mermaid
graph TD
    A["watermark_anything/"] --> B["models/"]
    A --> C["data/"]
    A --> D["utils/"]
    B --> E["embedder.py"]
    B --> F["extractor.py"]
    B --> G["augmenter.py"]
    B --> H["jnd.py"]
    C --> I["metrics.py"]
    D --> J["inference_utils.py"]
```

- **models/**: Contains implementations of the core components
  - embedder.py: Neural network models for embedding watermarks
  - extractor.py: Models for detecting and extracting watermarks
  - augmenter.py: Image transformation functions
  - jnd.py: Just Noticeable Difference implementation for visual quality
- **data/**: Data processing and metrics
- **utils/**: Helper functions for inference and visualization

For practical usage examples, see the [Usage](#3) section.

Sources: [README.md:67-96](), [README.md:110-155]()

## Getting Started

To use Watermark Anything, you need to:

1. Install the required dependencies
2. Download the pre-trained model weights
3. Load the model
4. Use the embedding and detection functions

For detailed installation instructions, see [Installation](#3.1).

Basic usage involves:
- Loading a model from checkpoint
- Preparing images for watermarking
- Embedding watermarks using `wam.embed()`
- Detecting watermarks using `wam.detect()`

For detailed usage examples, see [Embedding Watermarks](#3.2) and [Detecting Watermarks](#3.3).

Sources: [README.md:24-39](), [README.md:69-102](), [README.md:110-155]()

## License Information

The code and the model trained on the SA-1B dataset are available under the MIT License, allowing for both academic and commercial use. The original model trained on COCO, as described in the academic paper, is available under the CC-BY-NC License, which restricts commercial use.

Sources: [README.md:242-249](), [LICENSE:1-21](), [LICENSE-COCO:1-400]()

---

