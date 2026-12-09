# Page: Overview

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

# Page: Architecture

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

# Page: Components

# Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/inference_utils.py](notebooks/inference_utils.py)

</details>



This document details the key components of the Watermark Anything (WAM) system. It explains the core building blocks that enable the embedding and detection of localized watermarks in images. For information about how these components work together in a complete workflow, see [Workflow](#2.2).

## System Overview

The Watermark Anything model is composed of four primary components that work together to embed and extract watermarks:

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
        +embed_message(image, message)
    }
    
    class Extractor {
        +img_size
        +nbits
        +extract_watermark(image)
    }
    
    class Augmenter {
        +apply_augmentations(image)
    }
    
    class JND {
        +preprocess(image)
        +postprocess(image)
        +apply(image, watermark_strength)
    }
    
    Wam *-- Embedder : contains
    Wam *-- Extractor : contains
    Wam *-- Augmenter : contains
    Wam *-- JND : contains as attenuation
```

Sources: [notebooks/inference_utils.py:57-67]()

## Component Details

### Embedder

The embedder is responsible for inserting watermark messages into images. It is implemented as a neural network that takes an original image and a watermark message (a sequence of bits) as input and produces a modified image with the embedded watermark.

**Key characteristics:**
- Configured with a specific number of bits (`nbits`) for the watermark message
- Implemented as various model architectures (e.g., "vae_small" as seen in the codebase)
- Processes input images to embed binary watermark messages

```mermaid
flowchart LR
    subgraph "Embedder"
        I["Image"] --> NN["Neural Network Model"]
        M["Message (nbits)"] --> NN
        NN --> WI["Watermarked Image"]
    end
```

Sources: [notebooks/inference_utils.py:58](), [README.md:131]()

### Extractor

The extractor component detects and extracts embedded watermarks from images. It is also implemented as a neural network that produces two key outputs:
1. A mask prediction indicating where in the image the watermark is located
2. Bit predictions representing the decoded watermark message

**Key characteristics:**
- Configured with image size (`img_size`) and number of bits (`nbits`)
- Returns predictions with a mask channel and bit channels
- Implemented using architectures like "sam_base" (Segment Anything Model variant)

```mermaid
flowchart LR
    subgraph "Extractor"
        WI["Watermarked Image"] --> NN["Neural Network Model"]
        NN --> MP["Mask Predictions"]
        NN --> BP["Bit Predictions"]
    end
```

Sources: [notebooks/inference_utils.py:59](), [README.md:138-140]()

### Augmenter

The augmenter applies various transformations to images during training and potentially during inference to enhance the robustness of the watermarking system to real-world image modifications.

**Key characteristics:**
- Configurable with different augmentation techniques
- Helps the model learn to withstand common image alterations
- Configured via YAML files (e.g., "configs/all_augs.yaml")

```mermaid
flowchart LR
    subgraph "Augmenter"
        I["Image"] --> AT["Apply Transformations"]
        CFG["Augmentation Config"] --> AT
        AT --> AI["Augmented Image"]
    end
```

Sources: [notebooks/inference_utils.py:60](), [README.md:216]()

### JND (Just Noticeable Difference)

The JND component controls the perceptibility of the watermark. It attenuates the watermark strength based on image characteristics to ensure the watermark remains imperceptible to human viewers while being detectable by the extraction algorithm.

**Key characteristics:**
- Named "attenuation" in the codebase
- Preprocesses and postprocesses images
- Determines appropriate watermark strength for different image regions
- Examples include "jnd_1_3_blue" as referenced in the codebase

```mermaid
flowchart LR
    subgraph "JND (attenuation)"
        I["Image"] --> PP["Preprocess"]
        PP --> AW["Apply Watermark with Attenuation"]
        AW --> PO["Postprocess"]
        PO --> WI["Watermarked Image"]
    end
```

Sources: [notebooks/inference_utils.py:62-64](), [README.md:226]()

## Scaling Parameters

The Watermark Anything model includes two important scaling parameters that control the trade-off between watermark imperceptibility and robustness:

1. **scaling_w**: Controls the strength of the watermark. Higher values make the watermark more robust but potentially more visible.
2. **scaling_i**: Controls the importance of image fidelity in the process.

These parameters allow users to adjust the system based on their specific requirements.

```mermaid
graph TD
    subgraph "Scaling Parameters"
        SW["scaling_w"] --> TR["Trade-off Control"]
        SI["scaling_i"] --> TR
        TR -->|"Increase scaling_w"| HR["Higher Robustness"]
        TR -->|"Decrease scaling_w"| HI["Higher Imperceptibility"]
    end
```

Sources: [notebooks/inference_utils.py:67](), [README.md:107-108]()

## Component Integration 

The components work together during embedding and detection processes:

```mermaid
flowchart TD
    subgraph "Embedding Process"
        I["Original Image"] --> E["Embedder"]
        M["Watermark Message"] --> E
        E --> W["Watermarked Features"]
        W --> A["Augmenter (Training only)"]
        A --> J["JND Attenuation"]
        J --> WI["Watermarked Image"]
    end

    subgraph "Detection Process"
        WI2["Watermarked Image"] --> EX["Extractor"]
        EX --> MP["Mask Prediction"]
        EX --> BP["Bit Predictions"]
        MP --> MD["Message Decoding"]
        BP --> MD
        MD --> DM["Decoded Message"]
    end
```

Sources: [README.md:131-154](), [notebooks/inference_utils.py:67]()

## Component Instantiation

The Watermark Anything model (Wam) is instantiated with all its components as follows:

```mermaid
flowchart TD
    subgraph "Model Instantiation"
        EC["Embedder Config"] --> EB["Build Embedder"]
        XC["Extractor Config"] --> XB["Build Extractor"]
        AC["Augmenter Config"] --> AB["Build Augmenter"]
        JC["JND Config"] --> JB["Build JND"]
        
        EB --> W["Wam Constructor"]
        XB --> W
        AB --> W
        JB --> W
        SW["scaling_w"] --> W
        SI["scaling_i"] --> W
        
        W --> WM["Wam Model"]
    end
```

Sources: [notebooks/inference_utils.py:49-67]()

## Component Configuration

The components are configured through configuration files and parameters:

| Component | Configuration | Example |
|-----------|---------------|---------|
| Embedder | `--embedder_model` parameter | vae_small |
| Extractor | `--extractor_model` parameter | sam_base |
| Augmenter | `--augmentation_config` parameter | configs/all_augs.yaml |
| JND | `--attenuation` parameter | jnd_1_3_blue |
| Scaling | `--scaling_w` and `--scaling_i` parameters | 2.0 and 1.0 |

Sources: [README.md:215-226](), [notebooks/inference_utils.py:50-55]()

---

# Page: Workflow

# Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/inference_utils.py](notebooks/inference_utils.py)

</details>



This document explains the operational workflow of the Watermark Anything system, detailing the end-to-end process of embedding watermarks into images, detecting their presence, and decoding the embedded messages. For information about the system's components, see [Components](#2.1), and for usage instructions, see [Usage](#3).

## Overview of Watermarking Process

The Watermark Anything system follows a three-stage workflow: embedding, detection, and decoding. This process can handle both single and multiple watermarks in a single image, with different procedures for each case.

**Watermarking Workflow Diagram**

```mermaid
flowchart TD
    subgraph "Embedding Phase"
        A["Original Image"] --> B["wam.embed()"]
        M["Watermark Message (32-bit)"] --> B
        B --> C["Watermarked Region"]
        N["Mask (Optional)"] --> D
        C --> D["Apply Mask"]
        A --> D
        D --> E["Final Watermarked Image"]
    end
    
    subgraph "Detection Phase"
        E --> F["wam.detect()"]
        F --> G["Predicted Mask"]
        F --> H["Bit Predictions"]
    end
    
    subgraph "Decoding Phase"
        G --> I["msg_predict_inference()"]
        H --> I
        I --> J["Decoded Message"]
        J --> K["Calculate Bit Accuracy"]
    end
```

Sources: [README.md:113-155]()

## Single Watermark Workflow

### Embedding Process

The embedding process takes an original image and a watermark message (typically a 32-bit sequence) and produces a watermarked image:

1. Load and preprocess the original image
2. Generate or provide a 32-bit watermark message
3. Call `wam.embed()` to embed the message into the image
4. Optionally apply a mask to localize the watermark to specific regions
5. Output the watermarked image

```mermaid
classDiagram
    class "EmbeddingProcess" {
        +img_pt: torch.Tensor[1,3,H,W]
        +wm_msg: torch.Tensor[32]
        +mask: torch.Tensor[1,1,H,W]
    }
    
    class "wam.embed()" {
        +Input: img_pt, wm_msg
        +Output: dict with 'imgs_w'
    }
    
    class "create_random_mask()" {
        +Input: img_pt, num_masks, mask_percentage
        +Output: masks[num_masks,1,H,W]
    }
    
    "EmbeddingProcess" --> "wam.embed()"
    "EmbeddingProcess" --> "create_random_mask()"
```

Sources: [README.md:127-135](), [notebooks/inference_utils.py:82-109]()

### Detection Process

The detection process analyzes a watermarked image to identify regions containing watermarks:

1. Input the watermarked image to `wam.detect()`
2. Extract the predicted mask (probability map of watermark locations)
3. Extract the bit predictions (per-pixel predictions for each bit)

```mermaid
classDiagram
    class "DetectionProcess" {
        +img_w: torch.Tensor[1,3,H,W]
    }
    
    class "wam.detect()" {
        +Input: img_w
        +Output: dict with 'preds'
    }
    
    class "DetectionOutputs" {
        +mask_preds: torch.Tensor[1,256,256]
        +bit_preds: torch.Tensor[1,32,256,256]
    }
    
    "DetectionProcess" --> "wam.detect()"
    "wam.detect()" --> "DetectionOutputs"
```

Sources: [README.md:138-140]()

### Decoding Process

The decoding process extracts the embedded message from the detection outputs:

1. Use `msg_predict_inference()` to combine mask and bit predictions into a message
2. Compare the decoded message with the original to calculate bit accuracy

**Sample Code Structure**
```
mask_preds = F.sigmoid(preds[:, 0, :, :])  # Predicted mask
bit_preds = preds[:, 1:, :, :]  # Predicted bits
pred_message = msg_predict_inference(bit_preds, mask_preds)  # Decoded message
bit_acc = (pred_message == wm_msg).float().mean().item()  # Accuracy
```

Sources: [README.md:142-144]()

## Multiple Watermark Workflow

The Watermark Anything system can embed and detect multiple watermarks in a single image, each with a different message and location.

### Embedding Multiple Watermarks

The process for embedding multiple watermarks involves:

1. Generate multiple watermark messages
2. Create separate masks for each message
3. Embed each message individually
4. Combine the results into a single watermarked image

```mermaid
flowchart TD
    A["Original Image"] --> B["For Each Message"]
    B --> C["wam.embed()"]
    B --> D["Apply Mask"]
    D --> E["Combine Watermarked Regions"]
    E --> F["Final Multi-Watermarked Image"]
    
    M1["Message 1"] --> C
    M2["Message 2"] --> C
    
    S1["Mask 1"] --> D
    S2["Mask 2"] --> D
```

Sources: [README.md:180-186]()

### Detecting Multiple Watermarks

Multiple watermark detection requires clustering to separate different watermarked regions:

1. Detect watermarks using `wam.detect()`
2. Apply DBSCAN clustering with `multiwm_dbscan()` to group similar regions
3. Extract centroids representing different messages

**DBSCAN Clustering Process**

```mermaid
flowchart LR
    A["Detection Outputs"] --> B["multiwm_dbscan()"]
    B --> C["Cluster Centroids"]
    B --> D["Pixel Cluster Labels"]
    
    subgraph "DBSCAN Parameters"
        E["epsilon: Min distance"]
        F["min_samples: Min pixels"]
    end
    
    E --> B
    F --> B
```

Sources: [README.md:193-195](), [notebooks/inference_utils.py:111-167]()

### Multiple Watermark Table

| Process Step | Input | Function | Output |
|--------------|-------|----------|--------|
| Multiple Embedding | Original image, Messages, Masks | Sequential `wam.embed()` | Multi-watermarked image |
| Multiple Detection | Watermarked image | `wam.detect()` | Predictions map |
| Clustering | Predictions, Parameters | `multiwm_dbscan()` | Centroids, Positions |
| Decoding | Centroids | Message comparison | Bit accuracies |

Sources: [README.md:176-206]()

## Key Utility Functions

### Model Loading

The `load_model_from_checkpoint()` function is crucial for initializing the Watermark Anything model:

```mermaid
flowchart TD
    A["load_model_from_checkpoint()"] --> B["Load JSON Parameters"]
    B --> C["Load Configurations"]
    C --> D["Build Components"]
    D --> E["Create Wam Instance"]
    E --> F["Load Checkpoint Weights"]
    F --> G["Return Initialized Model"]
    
    subgraph "Components"
        H["embedder"]
        I["extractor"]
        J["augmenter"]
        K["attenuation (JND)"]
    end
    
    D --> H
    D --> I
    D --> J
    D --> K
```

Sources: [notebooks/inference_utils.py:35-78]()

### Mask Creation

The `create_random_mask()` function generates masks for localizing watermarks:

1. Calculates the area based on the provided percentage
2. Determines mask dimensions with reasonable aspect ratios
3. Places masks randomly while avoiding overlaps
4. Returns a tensor of shape `[num_masks, 1, height, width]`

Sources: [notebooks/inference_utils.py:82-109]()

## Scaling Factor Control

The `wam.scaling_w` parameter controls the trade-off between imperceptibility and robustness:

```mermaid
flowchart LR
    A["wam.scaling_w"] --> B{"Trade-off Control"}
    B -->|"Lower value"| C["Better Image Quality"]
    B -->|"Higher value"| D["Better Watermark Robustness"]
```

Sources: [README.md:106-108]()

## Complete Workflow Implementation

The entire workflow can be implemented using the functions demonstrated in the README examples. The process always follows the pattern of:

1. Loading the model with `load_model_from_checkpoint()`
2. Preparing the image and message
3. Embedding with `wam.embed()`
4. Detecting with `wam.detect()`
5. Decoding with `msg_predict_inference()`
6. For multiple watermarks, using `multiwm_dbscan()` to separate different messages

The practical implementation can be found in the provided examples in the repository, particularly in the inference notebook.

Sources: [README.md:70-71](), [README.md:113-155](), [README.md:160-206]()

---

# Page: Usage

# Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/colab.ipynb](notebooks/colab.ipynb)

</details>



This document provides a comprehensive guide on how to use the Watermark Anything system. It covers installation, basic usage patterns for embedding and detecting watermarks, and advanced features such as handling multiple watermarks in a single image. For information about the system architecture and components, see [Architecture](#2), and for training your own models, see [Training](#4).

## Installation

Before using Watermark Anything, you need to set up the environment and install the necessary dependencies.

### Environment Setup

The system requires Python 3.10.14, PyTorch 2.5.1, CUDA 12.4, and Torchvision 0.20.1. You can set up a Conda environment with these requirements:

```bash
conda create -n "watermark_anything" python=3.10.14
conda activate watermark_anything
conda install pytorch torchvision pytorch-cuda=12.4 -c pytorch -c nvidia
```

Then install the required packages:

```bash
pip install -r requirements.txt
```

### Model Weights

Download the pre-trained model weights to the `checkpoints` directory:

```bash
wget https://dl.fbaipublicfiles.com/watermark_anything/wam_mit.pth -P checkpoints/
```

Alternatively, you can download the model using Hugging Face:

```python
from huggingface_hub import hf_hub_download
ckpt_path = hf_hub_download(
    repo_id="facebook/watermark-anything",
    filename="checkpoint.pth"
)
```

Sources: [README.md:24-66]()

## Basic Usage Flow

The typical workflow for using Watermark Anything involves loading the model, embedding watermarks, and then detecting them when needed.

```mermaid
flowchart TD
    A["Load Model<br>(load_model_from_checkpoint)"] --> B["Prepare Image<br>(default_transform)"]
    B --> C["Create Watermark Message<br>(torch.randint)"]
    C --> D["Embed Watermark<br>(wam.embed)"]
    D --> E["Save Watermarked Image<br>(save_image)"]
    E --> F["Detect Watermark<br>(wam.detect)"]
    F --> G["Decode Message<br>(msg_predict_inference)"]
```

Sources: [README.md:77-155]()

### Loading the Model

To start using the system, first load the pre-trained model:

```python
import os
import torch
from notebooks.inference_utils import load_model_from_checkpoint

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Load the model from the specified checkpoint
exp_dir = "checkpoints"
json_path = os.path.join(exp_dir, "params.json")
ckpt_path = os.path.join(exp_dir, 'checkpoint.pth')
wam = load_model_from_checkpoint(json_path, ckpt_path).to(device).eval()
```

The `load_model_from_checkpoint` function initializes the Watermark Anything model with the parameters specified in the JSON file and loads the weights from the checkpoint.

Sources: [README.md:77-96]()

## Embedding Watermarks

### Single Watermark Embedding

To embed a single watermark into an image:

```mermaid
flowchart LR
    A["Original Image"] --> B["Image Transformation<br>(default_transform)"]
    C["Watermark Message<br>(32-bit binary)"] --> D["Embedding Process<br>(wam.embed)"]
    B --> D
    E["Mask<br>(create_random_mask)"] --> F["Apply Mask"]
    D --> F
    F --> G["Watermarked Image"]
```

The code entities and their relationships in the embedding process:

```mermaid
classDiagram
    class "User Code" {
        +img_pt: torch.Tensor
        +wm_msg: torch.Tensor
        +mask: torch.Tensor
    }
    class "Wam Model" {
        +embed(img_pt, wm_msg): dict
        +detect(img_w): dict
    }
    class "Outputs" {
        +imgs_w: torch.Tensor
        +preds: torch.Tensor
        +mask_preds: torch.Tensor
        +bit_preds: torch.Tensor
    }
    "User Code" --> "Wam Model" : passes inputs
    "Wam Model" --> "Outputs" : returns
```

The basic steps for embedding a watermark are:

1. **Prepare the image**: Load and transform the image to the format expected by the model
2. **Create a watermark message**: Generate a binary message (typically 32 bits)
3. **Create a mask** (optional): Define which parts of the image should be watermarked
4. **Embed the watermark**: Use the `wam.embed()` method to embed the watermark
5. **Apply the mask** (if using): Combine the watermarked and original image using the mask
6. **Save the watermarked image**: Store the result for later use

Example code:

```python
# Define a 32-bit message to be embedded
wm_msg = torch.randint(0, 2, (32,)).float().to(device)

# Load and preprocess the image
img = Image.open(img_path).convert("RGB")
img_pt = default_transform(img).unsqueeze(0).to(device)  # [1, 3, H, W]

# Embed the watermark message into the image
outputs = wam.embed(img_pt, wm_msg)

# Create a mask to watermark only a part of the image (optional)
proportion_masked = 0.5
mask = create_random_mask(img_pt, num_masks=1, mask_percentage=proportion_masked)
img_w = outputs['imgs_w'] * mask + img_pt * (1 - mask)

# Save the watermarked image
save_image(unnormalize_img(img_w), "watermarked_image.png")
```

Sources: [README.md:112-155]()

## Detecting Watermarks

After embedding watermarks, you can detect and decode them using the following process:

```mermaid
flowchart TD
    A["Watermarked Image"] --> B["Watermark Detection<br>(wam.detect)"]
    B --> C["Mask Prediction<br>(mask_preds)"]
    B --> D["Bit Prediction<br>(bit_preds)"]
    C --> E["Message Prediction<br>(msg_predict_inference)"]
    D --> E
    E --> F["Decoded Message"]
```

The basic steps for detecting a watermark are:

1. **Load the watermarked image**: Prepare the image for the model
2. **Detect the watermark**: Use the `wam.detect()` method to obtain predictions
3. **Extract the mask**: Process the first channel of the predictions
4. **Extract the bit predictions**: Process the remaining channels
5. **Decode the message**: Use the mask and bit predictions to extract the embedded message

Example code:

```python
# Detect the watermark in the watermarked image
preds = wam.detect(img_w)["preds"]  # [1, 33, 256, 256]
mask_preds = F.sigmoid(preds[:, 0, :, :])  # [1, 256, 256], predicted mask
bit_preds = preds[:, 1:, :, :]  # [1, 32, 256, 256], predicted bits

# Predict the embedded message and calculate bit accuracy
pred_message = msg_predict_inference(bit_preds, mask_preds).cpu().float()
bit_acc = (pred_message == wm_msg).float().mean().item()

print(f"Predicted message: {pred_message[0].numpy()}")
print(f"Bit accuracy: {bit_acc}")
```

Sources: [README.md:138-154]()

## Advanced Usage

### Multiple Watermarks

Watermark Anything can embed and detect multiple watermarks in a single image, each potentially with different messages and locations.

```mermaid
flowchart LR
    A["Original Image"] --> B["Multiple Embedding Process"]
    C["Message 1"] --> B
    D["Message 2"] --> B
    E["Mask 1"] --> B
    F["Mask 2"] --> B
    B --> G["Multi-watermarked Image"]
    G --> H["Detection Process<br>(wam.detect)"]
    H --> I["DBSCAN Clustering<br>(multiwm_dbscan)"]
    I --> J["Cluster 1<br>Message"]
    I --> K["Cluster 2<br>Message"]
```

The process involves:

1. **Prepare multiple watermark messages**: Create several binary messages
2. **Create multiple masks**: Define different regions for each watermark
3. **Embed watermarks sequentially**: Apply each watermark to its designated region
4. **Detect watermarks**: Use the standard detection process
5. **Cluster the predictions**: Use DBSCAN to separate different watermarks
6. **Decode each message**: Process each cluster to extract the embedded messages

Example code:

```python
# Multiple 32-bit messages to hide
wm_msgs = torch.randint(0, 2, (2, 32)).float().to(device)
proportion_masked = 0.1  # max proportion per watermark

# Create masks for each watermark
masks = create_random_mask(img_pt, num_masks=len(wm_msgs), mask_percentage=proportion_masked)

# Embed multiple watermarks
multi_wm_img = img_pt.clone()
for ii in range(len(wm_msgs)):
    wm_msg, mask = wm_msgs[ii].unsqueeze(0), masks[ii]
    outputs = wam.embed(img_pt, wm_msg) 
    multi_wm_img = outputs['imgs_w'] * mask + multi_wm_img * (1 - mask)

# Detect the watermarks
preds = wam.detect(multi_wm_img)["preds"]
mask_preds = F.sigmoid(preds[:, 0, :, :])
bit_preds = preds[:, 1:, :, :]

# Cluster and decode messages
epsilon = 1  # min distance between decoded messages in a cluster
min_samples = 500  # min number of pixels to form a cluster
centroids, positions = multiwm_dbscan(bit_preds, mask_preds, epsilon=epsilon, min_samples=min_samples)
```

Sources: [README.md:162-206]()

### Controlling Imperceptibility vs. Robustness

The system allows you to control the trade-off between imperceptibility (visual quality) and robustness (resistance to manipulation) through the `scaling_w` parameter.

```mermaid
flowchart TB
    A["wam.scaling_w Parameter"] --> B["Trade-off Control"]
    B -->|"Decrease (e.g., 0.5)"| C["Higher Imperceptibility"]
    B -->|"Increase (e.g., 5.0)"| D["Higher Robustness"]
    C --> E["Better Visual Quality<br>Lower Watermark Resistance"]
    D --> F["Lower Visual Quality<br>Higher Watermark Resistance"]
```

The default value is 2.0, but you can adjust it based on your requirements:

```python
# Increase for more robust watermarks (may reduce image quality)
wam.scaling_w = 5.0

# Decrease for more imperceptible watermarks (may reduce robustness)
wam.scaling_w = 0.5
```

This parameter directly affects the strength of the watermark signal applied to the image. Higher values make the watermark more robust against modifications but may make it more visible, while lower values make the watermark less noticeable but potentially easier to remove.

Sources: [README.md:106-108]()

## Complete Usage Example

Here's a table summarizing the main functions used in the Watermark Anything workflow:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `load_model_from_checkpoint` | Loads the model from a checkpoint | JSON path, checkpoint path | `wam` model |
| `default_transform` | Prepares images for the model | PIL Image | Tensor |
| `wam.embed` | Embeds a watermark message | Image tensor, message tensor | Dictionary with watermarked image |
| `wam.detect` | Detects a watermark | Watermarked image tensor | Dictionary with predictions |
| `msg_predict_inference` | Decodes the watermark message | Bit predictions, mask predictions | Predicted message |
| `create_random_mask` | Creates masks for watermarking | Image tensor, parameters | Mask tensor |
| `multiwm_dbscan` | Clusters predictions for multiple watermarks | Bit predictions, mask predictions | Centroids, positions |

Sources: [README.md:77-206]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides comprehensive instructions for installing the Watermark Anything (WAM) system and its dependencies. It covers environment setup, package installation, and model weight configuration necessary to get the system running. For information about using the system after installation, see [Embedding Watermarks](#3.2) and [Detecting Watermarks](#3.3).

## System Requirements

The Watermark Anything system has been tested with the following specifications:

| Component | Version |
|-----------|---------|
| Python | 3.10.14 |
| PyTorch | 2.5.1 |
| CUDA | 12.4 |
| Torchvision | 0.20.1 |

The system requires a CUDA-compatible GPU for optimal performance during both training and inference.

Sources: [README.md:29-30]()

## Installation Process Overview

```mermaid
flowchart TD
    A["Environment Setup"]
    B["PyTorch Installation"]
    C["Dependencies Installation"]
    D["Model Weights Download"]
    E["Verification"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    subgraph "Installation Steps"
        A
        B
        C
        D
        E
    end
```

Sources: [README.md:27-66]()

## Environment Setup

The first step is to create and activate a Conda environment with the appropriate Python version:

```bash
conda create -n "watermark_anything" python=3.10.14
conda activate watermark_anything
```

Sources: [README.md:31-32]()

## PyTorch Installation

Install PyTorch with CUDA support using Conda:

```bash
conda install pytorch torchvision pytorch-cuda=12.4 -c pytorch -c nvidia
```

This installs PyTorch 2.5.1, Torchvision 0.20.1, and PyTorch CUDA 12.4 which are the versions the system has been tested with.

Sources: [README.md:33]()

## Dependencies Installation

Install the required packages using pip:

```bash
pip install -r requirements.txt
```

This command installs all additional dependencies specified in the requirements.txt file, which includes packages necessary for the WAM system's functionality.

Sources: [README.md:36-38]()

## Model Weights Installation

### Directory Structure

Before downloading model weights, ensure you have the appropriate directory structure:

```mermaid
flowchart LR
    A["Project Root"]
    B["checkpoints/"]
    C["requirements.txt"]
    D["wam_mit.pth"]
    
    A --> B
    A --> C
    B --> D
```

Sources: [README.md:42-46]()

### Downloading Weights

The Watermark Anything system provides two model weight options:

1. **MIT License Model** (Recommended)
   - Trained on SA-1B dataset
   - Available under MIT license
   - Download using wget:
     ```bash
     wget https://dl.fbaipublicfiles.com/watermark_anything/wam_mit.pth -P checkpoints/
     ```

2. **Publication Model** (Optional)
   - Model used in the original publication
   - Available under Non-commercial License
   - Download using wget:
     ```bash
     wget https://dl.fbaipublicfiles.com/watermark_anything/wam_coco.pth -P checkpoints/
     ```

Alternatively, you can download the model using the Hugging Face Hub:

```python
from huggingface_hub import hf_hub_download
ckpt_path = hf_hub_download(
    repo_id="facebook/watermark-anything",
    filename="checkpoint.pth"
)
```

Sources: [README.md:42-66]()

## Installation Verification

After completing the installation steps, you can verify your setup by running a basic inference example. The system includes notebooks for this purpose.

```mermaid
flowchart TD
    A["Installation Complete"]
    B["Load Model"]
    C["Run Basic Inference"]
    D["Check Results"]
    
    A --> B
    B --> C
    C --> D
    
    subgraph "Verification Process"
        B["load_model_from_checkpoint"]
        C["wam.embed() and wam.detect()"]
        D["Check Detection Results"]
    end
```

A basic verification involves:

1. Loading the model from the downloaded checkpoint
2. Performing a basic watermark embedding and detection
3. Checking if the detection successfully recovers the embedded message

The simplest way to verify is by running the inference notebook:

```bash
jupyter notebook notebooks/inference.ipynb
```

Sources: [README.md:71-72]()

## Model Loading Structure

The model loading process connects the checkpoint file to the Watermark Anything system components:

```mermaid
flowchart LR
    A["load_model_from_checkpoint()"]
    B["checkpoint.pth"]
    C["params.json"]
    D["Watermark Anything Model (wam)"]
    E["Embedder"]
    F["Extractor"]
    G["Augmenter"]
    H["JND"]
    
    A --> B
    A --> C
    A --> D
    D --> E
    D --> F
    D --> G
    D --> H
```

The `load_model_from_checkpoint()` function initializes the WAM model with its components (embedder, extractor, augmenter, and JND/attenuation module) from the saved checkpoint and parameters.

Sources: [README.md:77-96]()

## Troubleshooting

If you encounter issues during installation, try the following:

1. **CUDA Version Mismatch**: Ensure that your installed CUDA version matches the PyTorch CUDA version (12.4). You can check your CUDA version with `nvcc --version`.

2. **Missing Dependencies**: If you encounter "module not found" errors, try installing the specific missing package with pip.

3. **Checkpoint Loading Issues**: Ensure that the checkpoint file is correctly placed in the `checkpoints/` directory and that you're using the correct path when loading the model.

4. **Memory Issues**: If you encounter CUDA out of memory errors, try reducing batch sizes during inference or using a GPU with more memory.

---

# Page: Embedding Watermarks

# Embedding Watermarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/colab.ipynb](notebooks/colab.ipynb)
- [notebooks/inference_utils.py](notebooks/inference_utils.py)

</details>



This document provides technical documentation on how to embed watermarks into images using the Watermark Anything (WAM) system. It covers the basic embedding process, options for controlling watermark placement, and configurations for the imperceptibility-robustness trade-off. For information about detecting and extracting watermarks, see [Detecting Watermarks](#3.3).

## Overview of Watermark Embedding

Watermark Anything allows embedding of bit-based messages (watermarks) into specific regions of images. The system uses a neural network-based approach that enables:

1. Embedding arbitrary binary messages (default is 32 bits)
2. Localizing watermarks to specific image regions
3. Controlling the trade-off between watermark visibility and robustness
4. Embedding multiple distinct watermarks in different regions of the same image

Sources: [README.md:111-118]()

## Basic Embedding Process

The watermark embedding process involves several distinct steps:

```mermaid
flowchart LR
    subgraph "Inputs"
        A["Original Image"]
        B["Binary Message"]
        C["Optional Mask"]
    end
    
    subgraph "Embedding Process"
        D["wam.embed()"]
    end
    
    subgraph "Outputs"
        E["Watermarked Image"]
    end
    
    A --> D
    B --> D
    C -.-> D
    D --> E
```

Sources: [README.md:114-135]()

### 1. Loading the Model

Before embedding watermarks, you must load a pre-trained WAM model:

```python
# Load the model from the specified checkpoint
wam = load_model_from_checkpoint(json_path, ckpt_path).to(device).eval()
```

The `load_model_from_checkpoint` function initializes a `Wam` object containing the necessary components for watermarking:

```mermaid
classDiagram
    class "load_model_from_checkpoint()" {
        Creates and loads weights
    }
    class "Wam" {
        +embedder
        +extractor
        +augmenter
        +attenuation
        +scaling_w
        +scaling_i
        +embed()
        +detect()
    }
    "load_model_from_checkpoint()" --> "Wam" : creates
```

Sources: [notebooks/inference_utils.py:35-78](), [README.md:90-96]()

### 2. Creating a Watermark Message

You need to define a binary message to embed. By default, the system uses 32-bit messages:

```python
# Define a 32-bit message to be embedded
wm_msg = torch.randint(0, 2, (32,)).float().to(device)
```

This creates a random 32-bit binary message as a tensor.

Sources: [README.md:117]()

### 3. Embedding the Watermark

The watermark embedding is performed using the `wam.embed()` method:

```python
# Load and preprocess the image
img = Image.open(img_path).convert("RGB")
img_pt = default_transform(img).unsqueeze(0).to(device)  # [1, 3, H, W]

# Embed the watermark message into the image
outputs = wam.embed(img_pt, wm_msg)
img_w = outputs['imgs_w']  # Watermarked image
```

The `embed()` method takes the original image tensor and the watermark message as inputs and returns a dictionary containing the watermarked image.

Sources: [README.md:125-132]()

### 4. Using Masks for Localized Watermarks

A key feature of Watermark Anything is the ability to embed watermarks in specific regions of the image using masks:

```mermaid
flowchart TD
    A["Original Image"] --> B["Create Mask"]
    C["Watermark Message"] --> D["wam.embed()"]
    A --> D
    B --> E["Apply Mask"]
    D --> E
    E --> F["Final Watermarked Image"]
    
    subgraph "Mask Application"
        E
    end
```

You can create random masks or use predefined masks to control watermark placement:

```python
# Create a random mask to watermark only a part of the image
mask = create_random_mask(img_pt, num_masks=1, mask_percentage=proportion_masked)  # [1, 1, H, W]
img_w = outputs['imgs_w'] * mask + img_pt * (1 - mask)  # [1, 3, H, W]
```

The `create_random_mask` function generates a binary mask where 1 indicates regions to watermark. The watermarked image is created by combining the watermarked regions with the original image regions according to the mask.

Sources: [README.md:134-135](), [notebooks/inference_utils.py:82-109]()

## Controlling Watermark Properties

### Imperceptibility-Robustness Trade-off

The Watermark Anything system allows you to control the trade-off between watermark imperceptibility (visual quality) and robustness (resistance to modifications):

```mermaid
flowchart LR
    A["wam.scaling_w"] --> B{"+/-"}
    B -->|"Increase"| C["+ Robustness"]
    B -->|"Decrease"| D["+ Imperceptibility"]
    C --> E["- Image Quality"]
    D --> F["+ Image Quality"]
    C --> G["+ Watermark Resistance"]
    D --> H["- Watermark Resistance"]
```

The `scaling_w` parameter controls this trade-off:

- Higher values: More robust watermarks but potentially more visible artifacts
- Lower values: More imperceptible watermarks but potentially less robust

By default, `scaling_w` is set to 2.0. You can adjust this parameter during model initialization or after loading:

```python
# Adjust the scaling_w parameter to control imperceptibility/robustness trade-off
wam.scaling_w = 1.5  # Lower value for better imperceptibility
```

Sources: [README.md:106-108]()

## Advanced Usage: Multiple Watermarks

Watermark Anything supports embedding multiple distinct watermarks in different regions of the same image:

```mermaid
flowchart LR
    A["Original Image"] --> B["Multiple Embedding Process"]
    C["Message 1"] --> B
    D["Message 2"] --> B
    E["Mask 1"] --> B
    F["Mask 2"] --> B
    B --> G["Multi-watermarked Image"]
    
    subgraph "Multiple Embedding Process"
        H["Embed & Apply Each Message/Mask Pair"]
    end
```

The process for embedding multiple watermarks involves:

1. Creating multiple binary messages
2. Creating multiple masks (one per message)
3. Sequentially applying each watermark to distinct regions

```python
# Multiple 32-bit messages to hide
wm_msgs = torch.randint(0, 2, (2, 32)).float().to(device)
proportion_masked = 0.1  # max proportion per watermark, randomly placed

# Create multiple random masks
masks = create_random_mask(img_pt, num_masks=len(wm_msgs), mask_percentage=proportion_masked)

# Embed multiple watermarks sequentially
multi_wm_img = img_pt.clone()
for ii in range(len(wm_msgs)):
    wm_msg, mask = wm_msgs[ii].unsqueeze(0), masks[ii]
    outputs = wam.embed(img_pt, wm_msg) 
    multi_wm_img = outputs['imgs_w'] * mask + multi_wm_img * (1 - mask)
```

During detection, DBSCAN clustering is used to separate and identify the different embedded watermarks.

Sources: [README.md:167-187]()

## Complete Embedding Workflow

Here's a complete workflow for embedding a single watermark:

| Step | Description | Key Code |
|------|-------------|----------|
| 1 | Load model | `wam = load_model_from_checkpoint(json_path, ckpt_path)` |
| 2 | Create message | `wm_msg = torch.randint(0, 2, (32,)).float().to(device)` |
| 3 | Load image | `img_pt = default_transform(img).unsqueeze(0).to(device)` |
| 4 | Embed watermark | `outputs = wam.embed(img_pt, wm_msg)` |
| 5 | Create mask (optional) | `mask = create_random_mask(img_pt, num_masks=1, mask_percentage=proportion_masked)` |
| 6 | Apply mask (optional) | `img_w = outputs['imgs_w'] * mask + img_pt * (1 - mask)` |
| 7 | Save watermarked image | `save_image(unnormalize_img(img_w), output_path)` |

Sources: [README.md:114-155]()

## Performance Considerations

When embedding watermarks, consider the following factors:

1. Image quality: Use `wam.scaling_w` to adjust the trade-off between imperceptibility and robustness
2. Image size: The system operates on images with a default size of 256×256 pixels, though the output can be saved at the original resolution
3. Mask placement: Carefully choose mask placement for optimal watermark detection
4. Bit length: The default model uses 32-bit messages, which balances uniqueness and robustness

Watermark embedding is a computationally efficient process that can be performed in real-time on most modern GPUs.

Sources: [README.md:106-108]()

---

# Page: Detecting Watermarks

# Detecting Watermarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/colab.ipynb](notebooks/colab.ipynb)
- [notebooks/inference_utils.py](notebooks/inference_utils.py)

</details>



This document explains how to detect and decode watermarks that have been embedded in images using the Watermark Anything system. It covers both single and multiple watermark detection processes, including how to use the detection API, interpret results, and visualize detected watermarks.

For information about embedding watermarks into images, see [Embedding Watermarks](#3.2). For working with multiple watermarks, see [Multiple Watermarks](#3.4).

## Detection Process Overview

Detecting watermarks in images involves using the Watermark Anything model to predict both the position (mask) and content (bits) of embedded watermarks. The detection process operates on normalized image tensors and produces outputs that can be used to decode the original embedded message.

```mermaid
flowchart TD
    A["Watermarked Image"] --> B["wam.detect()"]
    B --> C["Detection Output"]
    C --> D["Predicted Mask"]
    C --> E["Predicted Bits"]
    D --> F["Message Prediction"]
    E --> F
    F --> G["Decoded Message"]
    
    subgraph "Optional Multiple Watermark Detection"
        H["DBSCAN Clustering"]
        I["Multiple Message Extraction"]
    end
    
    D --> H
    E --> H
    H --> I
    I --> G
```

Sources: [README.md:115-141](), [notebooks/inference_utils.py:111-167]()

## Basic Watermark Detection

### Loading a Model

Before detecting watermarks, you need to load a pre-trained Watermark Anything model:

```mermaid
classDiagram
    class "load_model_from_checkpoint()" {
        +json_path: config file path
        +ckpt_path: model weights path
        +return: Wam model
    }
    
    class "Wam" {
        +embedder
        +extractor
        +augmenter
        +attenuation
        +scaling_w
        +scaling_i
        +detect(img_w): detection results
    }
    
    "load_model_from_checkpoint()" --> "Wam" : returns
```

Sources: [notebooks/inference_utils.py:35-78](), [README.md:90-96]()

To load a model, you need to provide a configuration file and checkpoint path:

```python
# Load the model from checkpoint
exp_dir = "checkpoints"
json_path = os.path.join(exp_dir, "params.json")
ckpt_path = os.path.join(exp_dir, "checkpoint.pth")
wam = load_model_from_checkpoint(json_path, ckpt_path).to(device).eval()
```

### Detection API

The core detection function in the Watermark Anything model is `wam.detect()`, which takes a watermarked image tensor as input and returns predictions:

```mermaid
sequenceDiagram
    participant User
    participant "wam.detect()" as detect
    participant "Extractor" as extractor
    
    User->>detect: img_w [1, 3, H, W]
    detect->>extractor: Process image
    extractor-->>detect: Raw predictions
    detect-->>User: {"preds": [1, 33, 256, 256]}
```

Sources: [README.md:138-140]()

The detection function returns predictions with shape `[batch_size, 33, height, width]`, where:
- The first channel `preds[:, 0, :, :]` represents the predicted mask (location of watermarks)
- The remaining 32 channels `preds[:, 1:, :, :]` contain the predicted bits for each pixel

### Extracting and Decoding the Watermark

To extract the watermark from the detection output:

1. Process the mask predictions:
   ```python
   mask_preds = F.sigmoid(preds[:, 0, :, :])  # [1, 256, 256], predicted mask
   ```

2. Extract the bit predictions:
   ```python
   bit_preds = preds[:, 1:, :, :]  # [1, 32, 256, 256], predicted bits
   ```

3. Predict the embedded message using the `msg_predict_inference` function:
   ```python
   pred_message = msg_predict_inference(bit_preds, mask_preds).cpu().float()  # [1, 32]
   ```

4. Calculate bit accuracy if the original message is known:
   ```python
   bit_acc = (pred_message == wm_msg).float().mean().item()
   ```

Sources: [README.md:138-144]()

## Multiple Watermark Detection

When an image contains multiple watermarks, the system uses DBSCAN (Density-Based Spatial Clustering of Applications with Noise) to cluster the predicted bits and identify distinct watermarks.

```mermaid
flowchart TD
    A["Watermarked Image"] --> B["wam.detect()"]
    B --> C["Detection Output"]
    C --> D["Predicted Mask"]
    C --> E["Predicted Bits"]
    D --> F["Identify Valid Pixels"]
    E --> F
    F --> G["DBSCAN Clustering"]
    G --> H["Cluster Centroids"]
    H --> I["Predicted Messages"]
    
    subgraph "DBSCAN Parameters"
        J["epsilon: Cluster Distance"]
        K["min_samples: Minimum Cluster Size"]
    end
    
    J --> G
    K --> G
```

Sources: [notebooks/inference_utils.py:111-167](), [README.md:168-195]()

### Using DBSCAN for Multiple Watermark Detection

The `multiwm_dbscan` function handles the clustering of bit predictions:

```python
# DBSCAN parameters
epsilon = 1  # min distance between decoded messages in a cluster
min_samples = 500  # min number of pixels to form a cluster

# Detect watermarks and run clustering
preds = wam.detect(multi_wm_img)["preds"]
mask_preds = F.sigmoid(preds[:, 0, :, :])
bit_preds = preds[:, 1:, :, :]

# Get centroids (predicted messages) and positions (cluster assignments)
centroids, positions = multiwm_dbscan(
    bit_preds, mask_preds, 
    epsilon=epsilon, 
    min_samples=min_samples
)
```

The function returns:
1. `centroids`: A dictionary mapping cluster IDs to predicted messages
2. `positions`: A tensor with cluster assignments for each pixel

Sources: [README.md:169-196](), [notebooks/inference_utils.py:111-167]()

### DBSCAN Parameter Tuning

The DBSCAN clustering parameters affect detection performance:

| Parameter | Description | Typical Value | Effect if Increased | Effect if Decreased |
|-----------|-------------|---------------|---------------------|---------------------|
| `epsilon` | Maximum distance between samples in a cluster | 1 | Larger clusters, may merge distinct watermarks | Smaller, more fractured clusters |
| `min_samples` | Minimum number of samples to form a core point | 500 | Fewer clusters, noise filtering | More clusters, may include noise |

Tuning these parameters depends on:
- Image resolution (higher resolution may need higher `min_samples`)
- Expected watermark size (smaller watermarks need lower `min_samples`)
- Number of expected watermarks (more watermarks may need lower `epsilon`)

Sources: [notebooks/inference_utils.py:111-167](), [README.md:169-170]()

## Practical Example

Here's a complete example of detecting a single watermark in an image:

```python
# Load and preprocess the image
img_path = os.path.join(img_dir, "example.jpg")
img = Image.open(img_path).convert("RGB")
img_pt = default_transform(img).unsqueeze(0).to(device)  # [1, 3, H, W]

# Detect the watermark
preds = wam.detect(img_pt)["preds"]  # [1, 33, 256, 256]
mask_preds = F.sigmoid(preds[:, 0, :, :])  # [1, 256, 256], predicted mask
bit_preds = preds[:, 1:, :, :]  # [1, 32, 256, 256], predicted bits

# Predict the embedded message
pred_message = msg_predict_inference(bit_preds, mask_preds).cpu().float()  # [1, 32]
print("Predicted message:", pred_message[0].numpy())

# Resize mask for visualization
mask_preds_res = F.interpolate(
    mask_preds.unsqueeze(1), 
    size=(img_pt.shape[-2], img_pt.shape[-1]), 
    mode="bilinear", 
    align_corners=False
)

# Save or display results
save_image(mask_preds_res, "predicted_mask.png")
```

Sources: [README.md:124-155]()

## Visualizing Detection Results

The `plot_outputs` function provides a way to visualize detection results:

```mermaid
flowchart TD
    A["Original Image"] --> F["plot_outputs()"]
    B["Watermarked Image"] --> F
    C["Ground Truth Mask"] --> F
    D["Predicted Mask"] --> F
    E["Cluster Labels (optional)"] --> F
    G["Cluster Centroids (optional)"] --> F
    
    F --> H["Visualization Output"]
    H --> I["Original vs Watermarked"]
    H --> J["Difference Image"]
    H --> K["Target vs Predicted Mask"]
    H --> L["Cluster Map (if multiple watermarks)"]
```

Sources: [notebooks/inference_utils.py:185-254]()

The function generates multiple plots:
1. The original image
2. The watermarked image
3. The difference between original and watermarked images
4. The target (ground truth) mask
5. The predicted mask
6. For multiple watermarks: a color-coded map of detected clusters

Sources: [notebooks/inference_utils.py:185-254]()

## Performance Considerations

Several factors can affect watermark detection performance:

1. **Image Manipulations**: Modifications like resizing, cropping, compression, or filtering can degrade detection performance.

2. **Watermark Strength**: The `wam.scaling_w` parameter controls the trade-off between imperceptibility and detection robustness.
   ```
   # Increase for better detection (but less imperceptible)
   wam.scaling_w = 3.0
   
   # Decrease for better visual quality (but less robust detection)
   wam.scaling_w = 1.0
   ```

3. **Resolution**: Detection works best when the input image has similar resolution to what the model was trained on (typically 256×256 pixels).

Sources: [README.md:106-108]()

## Summary

The Watermark Anything system provides a robust framework for detecting both single and multiple watermarks in images. The detection process involves:

1. Loading a pre-trained model
2. Running the detection function on watermarked images
3. Processing the predicted mask and bits
4. Decoding the embedded message

For multiple watermarks, the DBSCAN clustering algorithm identifies distinct watermarks and extracts their respective messages. Visualization tools help in understanding and verifying the detection results.

---

# Page: Multiple Watermarks

# Multiple Watermarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [notebooks/colab.ipynb](notebooks/colab.ipynb)
- [notebooks/inference_utils.py](notebooks/inference_utils.py)

</details>



## Purpose and Scope

This document explains how to embed, detect, and decode multiple distinct watermarks within a single image using the Watermark Anything (WAM) system. For basic single watermark usage, see [Embedding Watermarks](#3.2) and [Detecting Watermarks](#3.3).

## Overview of Multiple Watermarks

The Watermark Anything system supports embedding several independent watermarks in different regions of the same image. Each watermark can carry a unique message (bit sequence), making it possible to associate different metadata with specific areas of an image.

```mermaid
flowchart LR
    subgraph "Input"
        A["Original Image"] 
        B["Message 1 (32 bits)"]
        C["Message 2 (32 bits)"]
        D["..."]
        E["Message N (32 bits)"]
    end
    
    subgraph "Processing"
        F["WAM.embed()"]
        G["Multiple Masks Creation"]
    end
    
    subgraph "Output"
        H["Single Image with\nMultiple Watermarks"]
    end
    
    A --> F
    B --> F
    C --> F
    E --> F
    G --> F
    F --> H
```

Sources: [README.md:162-186]()

## How Multiple Watermarks Work

### Technical Approach

The multi-watermark approach works by:

1. Creating separate masks for different regions of the image
2. Embedding different watermark messages in each masked region
3. Using DBSCAN clustering during detection to separate and identify each watermark

When detecting multiple watermarks, the system identifies clusters of pixels that contain similar bit patterns, with each cluster representing a distinct watermark message.

```mermaid
flowchart TD
    subgraph "Embedding Phase"
        A["Original Image"]
        B["Create Multiple Masks"]
        C["Embed Message 1 in Region 1"]
        D["Embed Message 2 in Region 2"]
        E["Final Multi-watermarked Image"]
    end
    
    subgraph "Detection Phase"
        F["Multi-watermarked Image"]
        G["WAM.detect()"]
        H["Bit Predictions per Pixel"]
        I["Mask Predictions"]
        J["DBSCAN Clustering"]
        K["Identified Clusters (Messages)"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    
    E --> F
    F --> G
    G --> H
    G --> I
    H --> J
    I --> J
    J --> K
```

Sources: [README.md:164-204](), [notebooks/inference_utils.py:111-167]()

## Embedding Multiple Watermarks

### Process

The embedding process for multiple watermarks requires:

1. Creating multiple watermark messages (bit sequences)
2. Generating separate masks for each message
3. Embedding each message individually, then combining the results

### Key Parameters

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `num_masks` | Number of watermarks to embed | 2-5 |
| `mask_percentage` | Maximum proportion of image per watermark | 0.1-0.3 |
| `wm_msgs` | Array of bit sequences to embed | 32-bit sequences |

### Code Implementation

The process for embedding multiple watermarks involves:

1. Creating multiple watermark messages (typically 32-bit sequences)
2. Creating random masks or defining custom regions for each watermark
3. Sequential embedding and combination of watermarked regions

The key function for creating masks is `create_random_mask()` in [notebooks/inference_utils.py:82-109](), which ensures non-overlapping regions between different watermarks.

Sources: [README.md:162-186]()

## Detecting Multiple Watermarks

The detection of multiple watermarks uses DBSCAN (Density-Based Spatial Clustering of Applications with Noise) to identify distinct clusters of pixels that likely contain different watermark messages.

```mermaid
classDiagram
    class "multiwm_dbscan" {
        +Process bit predictions
        +Apply threshold to mask
        +Find valid pixels
        +Perform DBSCAN clustering
        +Calculate centroids for each cluster
        +Return predicted messages and labels
    }
    
    class "DBSCAN Parameters" {
        +epsilon: Cluster distance threshold
        +min_samples: Minimum pixels for cluster
    }
    
    class "Watermark Detection" {
        +WAM.detect()
        +Extract mask predictions
        +Extract bit predictions
    }
    
    "Watermark Detection" --> "multiwm_dbscan" : Provides inputs
    "DBSCAN Parameters" --> "multiwm_dbscan" : Configures
```

Sources: [notebooks/inference_utils.py:111-167]()

### Key Detection Parameters

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `epsilon` | Maximum distance between samples in a cluster | 1 |
| `min_samples` | Minimum number of pixels for a cluster | 500-3000 |

These parameters significantly affect detection performance:

- Higher `epsilon` makes the algorithm more lenient in grouping pixels together
- Higher `min_samples` requires larger watermarked regions but reduces false positives

### DBSCAN Clustering Process

The `multiwm_dbscan` function in [notebooks/inference_utils.py:111-167]() performs the following steps:

1. Thresholds the bit predictions and mask
2. Selects valid pixels (where mask > 0.5)
3. Applies DBSCAN to cluster pixels with similar bit patterns
4. Calculates the centroid (average bit pattern) for each cluster
5. Returns the centroids as the detected watermark messages

```mermaid
flowchart TD
    A["Bit Predictions (32 bits per pixel)"] --> B["Apply Threshold"]
    C["Mask Predictions"] --> D["Select Valid Pixels"]
    B --> E["Apply DBSCAN to Valid Pixels"]
    D --> E
    E --> F["Identify Unique Clusters"]
    F --> G["Calculate Cluster Centroids"]
    G --> H["Return Message Predictions"]
```

Sources: [notebooks/inference_utils.py:111-167]()

## Practical Example Workflow

A typical workflow for working with multiple watermarks includes:

```mermaid
flowchart LR
    A["Define Multiple Messages"] --> B["Create Random Masks"]
    B --> C["Embed Each Watermark"]
    C --> D["Combine into Final Image"]
    D --> E["Detect with WAM.detect()"]
    E --> F["Apply multiwm_dbscan"]
    F --> G["Compare Detected Messages\nwith Original Messages"]
```

The evaluation process typically calculates bit accuracy or Hamming distance between detected messages and the original embedded messages to assess system performance.

Sources: [README.md:187-204]()

## Best Practices for Multiple Watermarks

### Recommended Settings

- **Non-overlapping regions**: Ensure watermarked regions do not overlap to avoid interference
- **Min region size**: Each watermarked region should contain at least 3000-5000 pixels (in a 256×256 image) for reliable detection
- **Message length**: Standard 32-bit messages provide a good balance between payload and robustness
- **Scaling factor**: Adjust `wam.scaling_w` to control the trade-off between imperceptibility and robustness

### Visualization

The system includes visualization tools that can display:
- Multiple watermark regions with different colors
- The predicted messages for each region
- Confidence scores for each detection

The `plot_outputs()` function in [notebooks/inference_utils.py:185-254]() supports visualizing multiple watermarks by color-coding different detected regions.

Sources: [notebooks/inference_utils.py:176-254]()

## Training for Multiple Watermark Support

The model requires specific training to properly support multiple watermarks. The training process uses:

- Augmentation configuration optimized for multiple watermarks ([configs/all_augs_multi_wm.yaml]())
- Special augmentation parameters (`--multiple_w 1 --roll_probability 0.2`)
- Fine-tuning of a base model with these parameters

For complete training details, see [Training](#4) and [Finetuning](#4.2).

Sources: [README.md:227-241]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an overview of the training process for the Watermark Anything (WAM) system. It covers the two-stage training pipeline, key configuration parameters, and the commands needed to train your own watermarking model. For detailed information about specific training stages, see [Pretraining](#4.1) and [Finetuning](#4.2).

## Training Pipeline Overview

The Watermark Anything model employs a two-stage training pipeline designed to achieve both robustness and imperceptibility. This approach allows the model to create watermarks that can withstand various image transformations while remaining visually imperceptible.

```mermaid
flowchart LR
    A["Training Data"] --> B["Pretraining Stage"]
    B --> C["Finetuning Stage"]
    C --> D["Trained Model"]
    D --> E["Checkpoint Files"]
    
    subgraph "Stage 1: Robustness"
        B
        F["Augmentation Training"]
        G["Watermark Accuracy Loss"]
    end
    
    subgraph "Stage 2: Imperceptibility & Multi-WM"
        C
        H["JND Attenuation"]
        I["Multiple Watermarks"]
    end
    
    B --> F
    F --> G
    G --> C
    C --> H
    C --> I
```

Sources: [README.md:208-241]()

## Training Configuration Parameters

The training process is controlled by numerous parameters that affect the model's performance, balancing between watermark robustness and image quality. Below are the key parameters used in both training stages:

| Parameter | Description | Example Value |
|-----------|-------------|--------------|
| `augmentation_config` | YAML file specifying image transformations for training | `configs/all_augs.yaml` |
| `extractor_model` | Model architecture for watermark extraction | `sam_base` |
| `embedder_model` | Model architecture for watermark embedding | `vae_small` |
| `img_size` | Size of input images for training | 256 |
| `batch_size` | Number of images per batch | 8-16 |
| `epochs` | Number of training epochs | 200-300 |
| `optimizer` | Optimization algorithm with parameters | `AdamW,lr=5e-5` |
| `scheduler` | Learning rate scheduler | `CosineLRScheduler` |
| `nbits` | Number of bits in watermark message | 32 |
| `scaling_w` | Watermark strength factor | 0.3-2.0 |
| `attenuation` | JND module for imperceptibility | `jnd_1_3_blue` |
| `lambda_w` | Weight for watermark loss | 1.0 |
| `lambda_w2` | Weight for additional watermark losses | 6.0-10.0 |

Sources: [README.md:214-240]()

## Training Data Requirements

The model is trained using dataset with high-quality images. The examples in the repository use the COCO dataset, though the released model was trained on the Segment Anything (SA-1B) dataset.

```mermaid
flowchart TD
    A["Dataset"] --> B["Training Split"]
    A --> C["Validation Split"]
    
    B --> D["Image Directory"]
    B --> E["Annotation File"]
    
    C --> F["Image Directory"]
    C --> G["Annotation File"]
    
    H["train.py Script"] --> I["Dataset Parameters"]
    
    I --> J["train_dir"]
    I --> K["train_annotation_file"]
    I --> L["val_dir"]
    I --> M["val_annotation_file"]
```

Sources: [README.md:222-224](), [README.md:238-240]()

## Training Process Stages

### Pretraining for Robustness

The pretraining stage focuses on training the model to generate watermarks that can withstand various image transformations. This is achieved by applying a wide range of augmentations to watermarked images during training.

Key characteristics of the pretraining stage:
- Uses extensive augmentations defined in the augmentation config
- Focuses on watermark robustness by maximizing watermark accuracy after transformations
- Uses a lower `scaling_w` value (0.3) to start with subtle watermarks
- Higher emphasis on watermark loss (λ_w and λ_w2)
- No perceptual or image distortion losses used at this stage

Example pretraining command:

```bash
torchrun --nproc_per_node=2  train.py \
    --local_rank -1  --output_dir <PRETRAINING_OUTPUT_DIRECTORY> \
    --augmentation_config configs/all_augs.yaml --extractor_model sam_base --embedder_model vae_small \
    --img_size 256 --batch_size 16 --batch_size_eval 32 --epochs 300 \
    --optimizer "AdamW,lr=5e-5" --scheduler "CosineLRScheduler,lr_min=1e-6,t_initial=300,warmup_lr_init=1e-6,warmup_t=10" \
    --seed 42 --perceptual_loss none --lambda_i 0.0 --lambda_d 0.0 --lambda_w 1.0 --lambda_w2 10.0 \
    --nbits 32 --scaling_i 1.0 --scaling_w 0.3 \
    --train_dir <COCO_TRAIN_DIRECTORY_PATH> --train_annotation_file <COCO_TRAIN_ANNOTATION_FILE_PATH> \
    --val_dir <COCO_VALIDATION_DIRECTORY_PATH> --val_annotation_file <COCO_VALIDATION_ANNOTATION_FILE_PATH>
```

Sources: [README.md:210-224]()

### Finetuning for Imperceptibility and Multiple Watermarks

The finetuning stage builds upon the robustness achieved in pretraining, focusing on making watermarks visually imperceptible and adding support for multiple watermarks in a single image.

Key characteristics of the finetuning stage:
- Starts from the checkpoint produced in the pretraining stage
- Introduces JND (Just Noticeable Difference) attenuation to improve imperceptibility
- Enables training with multiple watermarks per image
- Uses a higher `scaling_w` value (2.0) for stronger watermarks
- Adds roll probability to simulate watermark position changes
- Continues with a similar loss structure but with adjusted weights

Example finetuning command:

```bash
torchrun --nproc_per_node=8 train.py \
    --local_rank 0 --debug_slurm --output_dir <FINETUNING_OUTPUT_DIRECTORY>\
    --augmentation_config configs/all_augs_multi_wm.yaml --extractor_model sam_base --embedder_model vae_small \
    --resume_from <PRETRAINING_OUTPUT_DIRECTORY>/checkpoint.pth \
    --attenuation jnd_1_3_blue --img_size 256 --batch_size 8 --batch_size_eval 16 --epochs 200 \
    --optimizer "AdamW,lr=1e-4" --scheduler "CosineLRScheduler,lr_min=1e-6,t_initial=100,warmup_lr_init=1e-6,warmup_t=5" \
    --seed 42 --perceptual_loss none --lambda_i 0 --lambda_d 0 --lambda_w 1.0 --lambda_w2 6.0 \
    --nbits 32 --scaling_i 1.0 --scaling_w 2.0 --multiple_w 1 --roll_probability 0.2 \
    --train_dir <COCO_TRAIN_DIRECTORY_PATH> --train_annotation_file <COCO_TRAIN_ANNOTATION_FILE_PATH> \
    --val_dir <COCO_VALIDATION_DIRECTORY_PATH> --val_annotation_file <COCO_VALIDATION_ANNOTATION_FILE_PATH>
```

Sources: [README.md:227-240]()

## Training Script Architecture

The `train.py` script orchestrates the entire training process, connecting the configuration parameters to the model components.

```mermaid
classDiagram
    class "train.py" {
        +parse_args()
        +setup_model()
        +train_one_epoch()
        +evaluate()
        +save_checkpoint()
    }
    
    class "Wam" {
        +embedder
        +extractor
        +augmenter
        +attenuation
        +scaling_w
        +scaling_i
    }
    
    class "Optimizer" {
        +AdamW
        +learning_rate
    }
    
    class "Scheduler" {
        +CosineLRScheduler
        +warmup_t
        +t_initial
    }
    
    class "Dataset" {
        +images
        +annotations
    }
    
    class "Augmentations" {
        +configs/all_augs.yaml
        +configs/all_augs_multi_wm.yaml
    }
    
    "train.py" --> "Wam": instantiates
    "train.py" --> "Optimizer": configures
    "train.py" --> "Scheduler": configures
    "train.py" --> "Dataset": loads
    "train.py" --> "Augmentations": applies
```

Sources: [README.md:214-240]()

## Trade-off Control

A critical aspect of training is controlling the trade-off between imperceptibility and robustness. This is primarily controlled by the `scaling_w` parameter:

```mermaid
flowchart LR
    A["scaling_w Parameter"] --> B{"Trade-off Control"}
    B -->|"Lower value (e.g., 0.3)"| C["Higher Imperceptibility"]
    B -->|"Higher value (e.g., 2.0)"| D["Higher Robustness"]
    
    C --> E["Better Image Quality"]
    C --> F["Lower Watermark Robustness"]
    
    D --> G["Stronger Watermark Signal"]
    D --> H["More Visible Artifacts"]
```

During training, the model starts with a lower `scaling_w` value (0.3) in the pretraining stage to focus on learning the fundamentals of watermark embedding and extraction. In the finetuning stage, this value is increased (2.0) to strengthen the watermark signal while using the JND attenuation to maintain visual quality.

After training, users can further adjust this parameter at inference time to find the optimal balance for their specific use case. See [Imperceptibility vs. Robustness](#6) for more details on this trade-off.

Sources: [README.md:106-108](), [README.md:214-240]()

## Checkpoint Management

Training produces checkpoint files that contain the trained model weights and can be loaded for further training or inference.

```mermaid
flowchart LR
    A["Pretraining"] --> B["checkpoint.pth"]
    B --> C["Finetuning"]
    C --> D["Final Checkpoint"]
    D --> E["Inference"]
    
    F["--output_dir Parameter"] --> G["Checkpoint Directory"]
    H["--resume_from Parameter"] --> I["Load Previous Checkpoint"]
```

The `--output_dir` parameter specifies where to save checkpoints during training. The `--resume_from` parameter is used to load a previous checkpoint for finetuning or continuing training.

Sources: [README.md:214-240]()

## Distributed Training

The Watermark Anything model supports distributed training using PyTorch's `torchrun` utility. This allows training on multiple GPUs to accelerate the process.

```bash
torchrun --nproc_per_node=<NUM_GPUS> train.py [other parameters]
```

The `--nproc_per_node` parameter specifies the number of GPUs to use for training. The `--local_rank` parameter is used by PyTorch for distributed training coordination.

Sources: [README.md:214-240]()

---

# Page: Pretraining

# Pretraining

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the pretraining phase of the Watermark Anything (WAM) system. Pretraining focuses on optimizing the model for **robustness** against various image transformations and attacks. This is the first phase of the complete training process, followed by finetuning, which is covered in [Finetuning](#4.2).

Sources: [README.md:210-224]()

## Pretraining Overview

Pretraining establishes the model's ability to maintain watermark detection accuracy even when images undergo various transformations. During this phase, the watermark embedding and extraction capabilities are trained with emphasis on robustness rather than imperceptibility.

```mermaid
flowchart LR
    A["Training Data"] --> B["Pretraining Process"]
    B --> C["Pretrained Model"]
    D["Augmentation Config"] --> B
    E["Model Architecture"] --> B
    F["Training Parameters"] --> B
    
    subgraph "Optimization Focus"
        G["Robustness to\nImage Transformations"]
    end
    
    B --> G
    C --> H["Checkpoint for Finetuning"]
```

Sources: [README.md:210-224]()

## Technical Implementation

### Command Line Usage

The pretraining process is executed using the `train.py` script with specific command-line arguments:

```
torchrun --nproc_per_node=2 train.py --local_rank -1 --output_dir <PRETRAINING_OUTPUT_DIRECTORY> ...
```

For the complete command with all parameters, refer to the [README.md:210-224]().

Sources: [README.md:210-224]()

### Key Components and Parameters

```mermaid
classDiagram
    class PretrainingConfig {
        +augmentation_config: "configs/all_augs.yaml"
        +extractor_model: "sam_base"
        +embedder_model: "vae_small"
        +img_size: 256
        +batch_size: 16
        +batch_size_eval: 32
        +epochs: 300
        +optimizer: "AdamW,lr=5e-5"
        +scheduler: "CosineLRScheduler"
        +lambda_i: 0.0
        +lambda_d: 0.0
        +lambda_w: 1.0
        +lambda_w2: 10.0
        +nbits: 32
        +scaling_i: 1.0
        +scaling_w: 0.3
    }
    
    class DataConfig {
        +train_dir: "<COCO_PATH>"
        +train_annotation_file: "<COCO_ANNO>"
        +val_dir: "<COCO_VAL_PATH>"
        +val_annotation_file: "<COCO_VAL_ANNO>"
    }
    
    class AugmentationConfig {
        +types: "all_augs.yaml"
        +transformations: "multiple"
        +application_strategy: "random"
    }
    
    PretrainingConfig --> DataConfig: uses
    PretrainingConfig --> AugmentationConfig: applies
```

Sources: [README.md:210-224]()

## Critical Parameters

### Model Architecture

- **Extractor Model**: `sam_base` - Based on the Segment Anything Model architecture
- **Embedder Model**: `vae_small` - A small variational autoencoder for watermark embedding

### Training Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `img_size` | 256 | Input image resolution |
| `batch_size` | 16 | Training batch size |
| `batch_size_eval` | 32 | Evaluation batch size |
| `epochs` | 300 | Total training epochs |
| `nbits` | 32 | Number of bits in watermark message |

Sources: [README.md:210-224]()

### Optimization Settings

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `optimizer` | AdamW with lr=5e-5 | Optimization algorithm |
| `scheduler` | CosineLRScheduler | Learning rate scheduler |
| `lr_min` | 1e-6 | Minimum learning rate |
| `t_initial` | 300 | Scheduler cycles |
| `warmup_t` | 10 | Warmup epochs |

Sources: [README.md:210-224]()

### Loss Function Weights

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `lambda_i` | 0.0 | Image fidelity loss weight (disabled during pretraining) |
| `lambda_d` | 0.0 | Discriminator loss weight (disabled during pretraining) |
| `lambda_w` | 1.0 | Watermark accuracy loss weight |
| `lambda_w2` | 10.0 | Secondary watermark loss weight |

These parameters show that during pretraining, the focus is entirely on watermark robustness (`lambda_w` and `lambda_w2`), with image quality concerns (`lambda_i` and `lambda_d`) disabled.

Sources: [README.md:210-224]()

### Watermark Scaling

- `scaling_i`: 1.0 - Image scaling factor
- `scaling_w`: 0.3 - Watermark strength factor (lower than in finetuning)

Sources: [README.md:210-224]()

## Augmentation Pipeline

The augmentation pipeline is a critical component of pretraining as it simulates various transformations and attacks that watermarked images might undergo in real-world scenarios.

```mermaid
flowchart TD
    A["Original Image"] --> B["Augmentation Pipeline"]
    B --> C["Augmented Image"]
    
    subgraph "Augmentation Types (all_augs.yaml)"
        D["Geometric\nTransformations"]
        E["Color\nAdjustments"]
        F["Digital\nOperations"]
        G["Noise\nAddition"]
    end
    
    D --> B
    E --> B
    F --> B
    G --> B
```

The augmentation configuration specified in `configs/all_augs.yaml` includes various transformations to ensure the watermark is robust against different types of manipulations.

Sources: [README.md:212]()

## Pretraining in the Training Pipeline

```mermaid
flowchart LR
    A["Training Data"] --> B["Pretraining\n(Robustness Focus)"]
    B --> C["Checkpoint"]
    C --> D["Finetuning\n(Imperceptibility Focus)"]
    D --> E["Final Model"]
    
    subgraph "Pretraining Parameters"
        F["scaling_w: 0.3"]
        G["lambda_i: 0.0"]
        H["lambda_d: 0.0"]
        I["lambda_w: 1.0"]
        J["lambda_w2: 10.0"]
    end
    
    subgraph "Finetuning Parameters"
        K["scaling_w: 2.0"]
        L["attenuation: jnd_1_3_blue"]
        M["multiple_w: 1"]
        N["roll_probability: 0.2"]
    end
    
    F --> B
    G --> B
    H --> B
    I --> B
    J --> B
    
    K --> D
    L --> D
    M --> D
    N --> D
```

This diagram illustrates how pretraining fits into the overall training pipeline. The pretrained model checkpoint is used as a starting point for finetuning, with different parameter sets optimized for each stage.

Sources: [README.md:210-241]()

## Expected Outcomes

After pretraining, the model should:

1. Be able to embed watermarks that are robust against various image transformations
2. Successfully extract watermarks from transformed images
3. Have a strong foundation for the subsequent finetuning phase
4. Not yet be optimized for imperceptibility (which is addressed in finetuning)

## Transition to Finetuning

Once pretraining is complete, the model checkpoint is used as the starting point for finetuning, where the focus shifts to imperceptibility and handling multiple watermarks. This transition is done by using the `--resume_from` parameter in the finetuning command.

Example:
```
--resume_from <PRETRAINING_OUTPUT_DIRECTORY>/checkpoint.pth
```

For more details on the finetuning process, see [Finetuning](#4.2).

Sources: [README.md:228-234]()

---

# Page: Finetuning

# Finetuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the finetuning process in the Watermark Anything system. Finetuning is the second phase of training that improves imperceptibility and enables support for multiple watermarks. For information about the initial training phase, see [Pretraining](#4.1).

## Purpose of Finetuning

Finetuning in Watermark Anything serves two key purposes:

1. **Imperceptibility Enhancement** - Optimize the model to create watermarks that are less visible to the human eye
2. **Multiple Watermark Support** - Enable the embedding and detection of multiple distinct watermarks in a single image

The finetuning process builds upon a pretrained model that already possesses robustness against common image transformations and attacks.

Sources: [README.md:227-241]()

## Finetuning Architecture

The finetuning process is a continuation of the training pipeline that introduces specific enhancements to the model.

```mermaid
flowchart LR
    A["Pretrained Model"]-->B["Finetuning Phase"]
    B-->C["Finetuned Model"]
    
    subgraph "Finetuning Components"
        D["JND Attenuation"]
        E["Multi-watermark Support"]
        F["Imperceptibility Tuning"]
    end
    
    D-->B
    E-->B
    F-->B
```

Sources: [README.md:228-240]()

## Key Finetuning Parameters

Finetuning introduces several critical parameters that weren't used during the pretraining phase:

| Parameter | Description | Purpose |
|-----------|-------------|---------|
| `attenuation` | Just Noticeable Difference model (`jnd_1_3_blue`) | Controls watermark visibility |
| `multiple_w` | Flag to enable multiple watermark support | Allows embedding multiple messages |
| `roll_probability` | Probability of applying roll augmentation | Improves robustness to image shifts |
| `augmentation_config` | Configuration for training augmentations | Uses multi-watermark specific augmentations |

Sources: [README.md:228-240]()

## Multiple Watermark Support

One of the primary features enabled during finetuning is the ability to embed and detect multiple watermarks in a single image. This requires specialized training approaches.

```mermaid
flowchart TD
    A["Original Image"] --> B["Embedding Process"]
    B --> C["Multi-watermarked Image"]
    C --> D["Detection Process"]
    D --> E["DBSCAN Clustering"]
    E --> F["Multiple Decoded Messages"]
    
    G["Message 1"] --> B
    H["Message 2"] --> B
    I["Message N"] --> B
    
    J["Mask 1"] --> B
    K["Mask 2"] --> B
    L["Mask N"] --> B
```

During finetuning, the model learns to:
1. Embed multiple distinct watermarks in different regions of an image
2. Detect multiple watermarks simultaneously
3. Separate and decode distinct watermark messages

Sources: [README.md:161-206]()

## Imperceptibility Enhancement

Finetuning introduces JND (Just Noticeable Difference) attenuation, which is a perceptual model that helps control watermark visibility.

```mermaid
flowchart LR
    A["Original Image"] --> B["WAM Embedder"]
    C["Watermark Message"] --> B
    B --> D["JND Attenuation"]
    D --> E["Watermarked Image"]
    
    subgraph "JND Attenuation"
        F["Preprocess"] --> G["Apply Attenuation Map"] --> H["Postprocess"]
    end
    
    D --- F
```

The `jnd_1_3_blue` attenuation model used during finetuning helps to:
1. Identify areas of the image where changes are less perceptible to humans
2. Adjust watermark strength adaptively based on image content
3. Balance imperceptibility with robustness

Sources: [README.md:234]()

## Comparison with Pretraining

The following table highlights the key differences between the pretraining and finetuning phases:

| Aspect | Pretraining | Finetuning |
|--------|-------------|------------|
| **Primary Goal** | Robustness | Imperceptibility & Multiple Watermarks |
| **Attenuation** | None | `jnd_1_3_blue` |
| **Multiple Watermarks** | Not supported | Supported (`multiple_w=1`) |
| **Learning Rate** | 5e-5 | 1e-4 |
| **Augmentation Config** | `all_augs.yaml` | `all_augs_multi_wm.yaml` |
| **Lambda W2** | 10.0 | 6.0 |
| **Training Duration** | 300 epochs | 200 epochs |

Sources: [README.md:212-241]()

## Finetuning Command

The complete finetuning command includes all necessary parameters for optimizing the model:

```bash
torchrun --nproc_per_node=8 train.py \
    --local_rank 0 --debug_slurm --output_dir <FINETUNING_OUTPUT_DIRECTORY>\
    --augmentation_config configs/all_augs_multi_wm.yaml --extractor_model sam_base --embedder_model vae_small \
    --resume_from <PRETRAINING_OUTPUT_DIRECTORY>/checkpoint.pth \
    --attenuation jnd_1_3_blue --img_size 256 --batch_size 8 --batch_size_eval 16 --epochs 200 \
    --optimizer "AdamW,lr=1e-4" --scheduler "CosineLRScheduler,lr_min=1e-6,t_initial=100,warmup_lr_init=1e-6,warmup_t=5" \
    --seed 42 --perceptual_loss none --lambda_i 0 --lambda_d 0 --lambda_w 1.0 --lambda_w2 6.0 \
    --nbits 32 --scaling_i 1.0 --scaling_w 2.0 --multiple_w 1 --roll_probability 0.2 \
    --train_dir <COCO_TRAIN_DIRECTORY_PATH> --train_annotation_file <COCO_TRAIN_ANNOTATION_FILE_PATH> \
    --val_dir <COCO_VALIDATION_DIRECTORY_PATH> --val_annotation_file <COCO_VALIDATION_ANNOTATION_FILE_PATH>
```

Key aspects of this command include:
- Resuming from a pretrained checkpoint
- Enabling JND attenuation
- Configuring multi-watermark support
- Setting optimizer and learning rate scheduler parameters
- Balancing watermark strength and imperceptibility

Sources: [README.md:231-240]()

## Finetuning Workflow

The following diagram illustrates how the finetuning process fits into the overall model training workflow:

```mermaid
flowchart LR
    A["Training Data"] --> B["Pretraining Phase"]
    B --> C["Pretrained Checkpoint"]
    C --> D["Finetuning Phase"]
    D --> E["Final Model"]
    
    F["Robustness Augmentations"] --> B
    G["JND Attenuation"] --> D
    H["Multi-watermark Config"] --> D
    
    subgraph "Finetuning Parameters"
        I["attenuation: jnd_1_3_blue"]
        J["multiple_w: 1"]
        K["roll_probability: 0.2"]
        L["scaling_w: 2.0"]
    end
    
    I --> D
    J --> D
    K --> D
    L --> D
```

The finetuning process takes a pretrained model that's already robust to various transformations and refines it to:
1. Generate less perceptible watermarks using JND attenuation
2. Support multiple watermark embedding and detection
3. Fine-tune the trade-off between imperceptibility and robustness

Sources: [README.md:212-241]()

## Post-Finetuning Usage

After finetuning, the model can be used with the scaling_w parameter to control the trade-off between imperceptibility and robustness:

```mermaid
graph TB
    A["Finetuned Model"] --> B["Inference"]
    B --> C["Watermarking Images"]
    
    D["wam.scaling_w Parameter"] --> B
    
    subgraph "Trade-off Control"
        E["Low scaling_w (e.g., 0.5)"]
        F["Default scaling_w (2.0)"]
        G["High scaling_w (e.g., 4.0)"]
    end
    
    E -->|"Better Imperceptibility"| B
    F -->|"Balanced Performance"| B
    G -->|"Better Robustness"| B
```

The `scaling_w` parameter can be adjusted at inference time without retraining, allowing users to control the visibility-robustness balance according to their specific needs.

Sources: [README.md:106-108]()

---

# Page: Examples and Demos

# Examples and Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/images/alpaca.jpg](assets/images/alpaca.jpg)
- [assets/images/ducks.jpg](assets/images/ducks.jpg)
- [assets/images/trex_bike.jpg](assets/images/trex_bike.jpg)
- [assets/masks/ducks_1.jpg](assets/masks/ducks_1.jpg)
- [notebooks/colab.ipynb](notebooks/colab.ipynb)
- [notebooks/inference.ipynb](notebooks/inference.ipynb)

</details>



This page provides practical examples and demonstrations of the Watermark Anything system, showcasing how to use the framework to embed and detect localized watermarks in images. It covers basic usage patterns as well as more advanced scenarios. For information about training the watermarking model, see [Training](#4).

## Introduction

The examples in this document demonstrate how to use Watermark Anything in various scenarios, from simple single watermark embedding to more complex use cases with multiple watermarks. These examples serve as a starting point for users to understand the system's capabilities and adapt it to their specific needs.

Sources: [notebooks/colab.ipynb:16-30](), [notebooks/inference.ipynb:16-22]()

## Prerequisites

Before running any examples, you need to:

1. Install the required dependencies
2. Download the pre-trained model weights
3. Set up your environment with the necessary imports

The following code snippet demonstrates the basic setup:

```python
# Clone repository (if using Colab)
!git clone https://github.com/facebookresearch/watermark-anything.git
%cd watermark-anything

# Download model weights
!wget https://dl.fbaipublicfiles.com/watermark_anything/wam_mit.pth -P checkpoints/ 

# Install dependencies
!pip install -r requirements.txt

# Import required libraries
import os
import numpy as np
from PIL import Image
import torch
from watermark_anything.data.metrics import msg_predict_inference
from notebooks.inference_utils import (
    load_model_from_checkpoint, 
    default_transform, 
    create_random_mask, 
    unnormalize_img,
    plot_outputs,
    msg2str
)

# Load the model
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
exp_dir = "checkpoints"
json_path = os.path.join(exp_dir, "params.json")
ckpt_path = os.path.join(exp_dir, 'wam_mit.pth')
wam = load_model_from_checkpoint(json_path, ckpt_path).to(device).eval()
```

Sources: [notebooks/colab.ipynb:34-62](), [notebooks/colab.ipynb:74-103](), [notebooks/inference.ipynb:74-103]()

## Basic Example: Single Watermark

The most basic use case is embedding a single watermark into an image. This example demonstrates the complete workflow from loading an image to watermark embedding and detection.

```mermaid
flowchart TD
    A["Load Image"] --> B["Create Random Mask"]
    B --> C["Generate Message"]
    C --> D["Embed Watermark"]
    D --> E["Watermarked Image"]
    E --> F["Detect Watermark"]
    F --> G["Visualize Results"]
    
    subgraph "Step 1: Preparation"
        A
        B
        C
    end
    
    subgraph "Step 2: Embedding"
        D
        E
    end
    
    subgraph "Step 3: Detection"
        F
        G
    end
    
    %% Code entities mapped to steps
    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class B,D,F codeEntity;
```

### Step 1: Preparation

First, load an image and create a random mask that determines where the watermark will be embedded:

```python
# Load image
def load_img(path):
    img = Image.open(path).convert("RGB")
    img = default_transform(img).unsqueeze(0).to(device)
    return img

# Load an image from a directory
img_path = os.path.join("assets/images", "your_image.jpg")
img_pt = load_img(img_path)

# Create a random mask (proportion_masked controls how much of the image is watermarked)
proportion_masked = 0.5
mask = create_random_mask(img_pt.shape, proportion_masked=proportion_masked, seed=42)
```

### Step 2: Embedding

Next, embed a watermark message into the image using the mask:

```python
# Generate a random message or use a predefined one
msg = torch.randint(0, 2, (wam.nbits,)).float().to(device)
print(f"Original message to hide: {msg2str(msg)}")

# Embed the watermark
img_w = wam.embed(img_pt, msg, mask=mask)

# Save the watermarked image (optional)
output_path = os.path.join("outputs", "watermarked_image.jpg")
save_image(unnormalize_img(img_w), output_path)
```

### Step 3: Detection

Finally, detect the watermark from the watermarked image:

```python
# Detect the watermark
outputs = wam.detect(img_w)
predicted_mask, predicted_bits = outputs["mask_pred"], outputs["bits_pred"]

# Use the metrics function to predict the message from the bits
predicted_msg = msg_predict_inference(predicted_bits)
accuracy = (predicted_msg == msg).float().mean().item()
print(f"Message prediction accuracy: {accuracy:.2%}")

# Visualize the results
plot_outputs(img_pt, img_w, mask, predicted_mask, msg, predicted_msg)
```

Sources: [notebooks/colab.ipynb:126-146](), [notebooks/inference.ipynb:133-146]()

## Advanced Example: Multiple Watermarks

Watermark Anything also supports embedding multiple watermarks in different regions of an image. This is useful when you want to watermark specific objects or areas with different messages.

```mermaid
flowchart TD
    A["Load Image"] --> B["Create Multiple Masks"]
    B --> C["Generate Multiple Messages"]
    C --> D["Embed Multiple Watermarks"]
    D --> E["Watermarked Image"]
    E --> F["Detect Watermarks"]
    F --> G["DBSCAN Clustering"]
    G --> H["Decode Messages"]
    H --> I["Visualize Results"]
    
    subgraph "Preparation"
        A
        B["create_random_mask()"]
        C
    end
    
    subgraph "Embedding"
        D["wam.embed()"]
        E
    end
    
    subgraph "Detection and Clustering"
        F["wam.detect()"]
        G["DBSCAN for multiple watermarks"]
        H["msg_predict_inference()"]
        I
    end
    
    %% Code entities mapped to steps
    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class B,D,F,G,H codeEntity;
```

### Creating Multiple Masks

To embed multiple watermarks, you need to create separate masks for each region:

```python
# Create multiple masks for different regions
mask1 = create_random_mask(img_pt.shape, proportion_masked=0.3, seed=42)
mask2 = create_random_mask(img_pt.shape, proportion_masked=0.3, seed=43)
# Ensure masks don't overlap
mask2 = mask2 * (1 - mask1)
```

### Embedding Multiple Watermarks

Embed different messages into each masked region:

```python
# Create different messages for each watermark
msg1 = torch.randint(0, 2, (wam.nbits,)).float().to(device)
msg2 = torch.randint(0, 2, (wam.nbits,)).float().to(device)

# First embedding
img_w = wam.embed(img_pt, msg1, mask=mask1)
# Second embedding on already watermarked image
img_w = wam.embed(img_w, msg2, mask=mask2)
```

### Detecting Multiple Watermarks

Detecting multiple watermarks requires additional clustering to separate the different watermarked regions:

```python
# Detect watermarks
outputs = wam.detect(img_w)
predicted_mask, predicted_bits = outputs["mask_pred"], outputs["bits_pred"]

# Use DBSCAN clustering to separate multiple watermarked regions
from sklearn.cluster import DBSCAN
# Flatten the mask for clustering
flat_mask = predicted_mask.squeeze().flatten().cpu().numpy()
# Get indices where mask value is above threshold
indices = np.where(flat_mask > 0.5)[0]
# Extract spatial coordinates
h, w = predicted_mask.shape[-2:]
y_coords = indices // w
x_coords = indices % w
points = np.column_stack((y_coords, x_coords))

# Apply DBSCAN clustering
clustering = DBSCAN(eps=20, min_samples=100).fit(points)
labels = clustering.labels_

# Process each cluster to extract separate watermarks
for label in set(labels):
    if label == -1:  # Skip noise
        continue
    # Create mask for this cluster
    cluster_mask = torch.zeros_like(predicted_mask)
    cluster_indices = indices[labels == label]
    cluster_y = cluster_indices // w
    cluster_x = cluster_indices % w
    cluster_mask[0, 0, cluster_y, cluster_x] = 1
    
    # Predict message for this cluster
    cluster_msg = msg_predict_inference(predicted_bits * cluster_mask)
    print(f"Cluster {label} message: {msg2str(cluster_msg)}")
```

Sources: To implement this advanced example, you would need to adapt the single watermark code. The functionality is implied by the system architecture but not explicitly shown in the notebooks.

## Parameter Adjustment Example

The Watermark Anything system allows adjusting parameters to control the trade-off between watermark imperceptibility and robustness. For more details on this trade-off, see [Imperceptibility vs. Robustness](#6).

```mermaid
graph LR
    A["Original Image"] --> B["Low scaling_w\n(High Imperceptibility)"]
    A --> C["High scaling_w\n(High Robustness)"]
    
    B --> D["Better Image Quality\nLower Watermark Robustness"]
    C --> E["Worse Image Quality\nHigher Watermark Robustness"]
    
    subgraph "Parameter Adjustment"
        F["wam.scaling_w = value"]
    end
    
    F --> B
    F --> C
    
    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class F codeEntity;
```

This example demonstrates how to adjust the `scaling_w` parameter to control the imperceptibility-robustness trade-off:

```python
# Load the model as before
wam = load_model_from_checkpoint(json_path, ckpt_path).to(device).eval()

# Adjust scaling_w for higher imperceptibility (less visible watermark)
wam.scaling_w = 1.0  # Lower value for better imperceptibility
img_w_imperceptible = wam.embed(img_pt, msg, mask=mask)

# Adjust scaling_w for higher robustness (more robust but more visible watermark)
wam.scaling_w = 3.0  # Higher value for better robustness
img_w_robust = wam.embed(img_pt, msg, mask=mask)

# Compare the results
plot_outputs(img_pt, img_w_imperceptible, mask, outputs_imperceptible["mask_pred"], 
             msg, msg_predict_inference(outputs_imperceptible["bits_pred"]))
plot_outputs(img_pt, img_w_robust, mask, outputs_robust["mask_pred"], 
             msg, msg_predict_inference(outputs_robust["bits_pred"]))
```

Sources: This example is based on the system architecture description and the parameter `scaling_w` mentioned in the documentation.

## Using Custom Masks

Instead of random masks, you can use custom masks to watermark specific regions of interest in an image:

```python
# Load a custom mask from a file
custom_mask_path = os.path.join("assets/masks", "custom_mask.png")
custom_mask_img = Image.open(custom_mask_path).convert("L")
custom_mask = default_transform(custom_mask_img).unsqueeze(0).to(device)

# Or create a mask programmatically (e.g., a circular mask)
h, w = img_pt.shape[-2:]
y, x = torch.meshgrid(torch.arange(h), torch.arange(w))
center_y, center_x = h // 2, w // 2
radius = min(h, w) // 4
circular_mask = ((y - center_y)**2 + (x - center_x)**2 <= radius**2).float()
circular_mask = circular_mask.unsqueeze(0).unsqueeze(0).to(device)

# Embed watermark using the custom mask
img_w_custom = wam.embed(img_pt, msg, mask=circular_mask)
```

Sources: This example is an adaptation based on the mask creation capabilities shown in [notebooks/colab.ipynb:112-123]()

## Practical Example: Watermarking Object Regions

A common use case is to watermark specific objects in an image. This example shows how to use the watermarking system with semantic segmentation masks:

```mermaid
flowchart TD
    A["Input Image"] --> B["Semantic Segmentation"]
    B --> C["Object Masks"]
    C --> D["Embed Watermarks"]
    D --> E["Watermarked Image"]
    
    subgraph "External Segmentation"
        B
    end
    
    subgraph "Watermarking Process"
        C --> F["Message 1"]
        C --> G["Message 2"]
        F --> D
        G --> D
    end
    
    classDef codeEntity fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class D codeEntity;
```

The following code demonstrates how you might integrate Watermark Anything with a segmentation model:

```python
# This example assumes you have segmentation masks for objects in your image
# You could use Segment Anything Model (SAM) or another segmentation tool to get these masks

# Load image and segmentation masks
img_pt = load_img("assets/images/image_with_objects.jpg")
object1_mask = load_img("assets/masks/object1_mask.png")
object2_mask = load_img("assets/masks/object2_mask.png")

# Create different messages for each object
msg1 = torch.randint(0, 2, (wam.nbits,)).float().to(device)  # E.g., "Object 1 info"
msg2 = torch.randint(0, 2, (wam.nbits,)).float().to(device)  # E.g., "Object 2 info"

# Embed watermarks for each object
img_w = wam.embed(img_pt, msg1, mask=object1_mask)
img_w = wam.embed(img_w, msg2, mask=object2_mask)

# Detect and visualize watermarks
outputs = wam.detect(img_w)
# Process outputs to separate different watermarked regions...
```

Sources: This example is a practical application that combines concepts from the basic examples with real-world usage scenarios.

## Example with Image Transformations

This example demonstrates the robustness of Watermark Anything against common image transformations:

```python
from torchvision import transforms

# Embed a watermark
img_w = wam.embed(img_pt, msg, mask=mask)

# Apply various transformations to the watermarked image
transform_list = [
    ("Rotation", transforms.RandomRotation(15)),
    ("Color Jitter", transforms.ColorJitter(brightness=0.2, contrast=0.2)),
    ("Resize", transforms.Resize((224, 224))),
    ("Crop", transforms.CenterCrop(200)),
    ("Jpeg Compression", lambda x: transforms.ToPILImage()(x).save("temp.jpg", quality=70))
]

# Test watermark detection after each transformation
for name, transform in transform_list:
    # Apply transformation
    if name == "Jpeg Compression":
        transform(unnormalize_img(img_w))
        transformed_img = default_transform(Image.open("temp.jpg")).unsqueeze(0).to(device)
    else:
        transformed_img = transform(img_w)
    
    # Detect watermark
    outputs = wam.detect(transformed_img)
    predicted_msg = msg_predict_inference(outputs["bits_pred"])
    accuracy = (predicted_msg == msg).float().mean().item()
    
    print(f"Transformation: {name}, Accuracy: {accuracy:.2%}")
```

Sources: This example is inferred from the system's robustness capabilities mentioned in the system architecture overview.

## Summary Table of Example Scenarios

| Example | Description | Key Functions | Parameters to Adjust |
|---------|-------------|--------------|----------------------|
| Single Watermark | Basic watermarking of one region | `wam.embed()`, `wam.detect()` | `scaling_w` |
| Multiple Watermarks | Watermarking different regions with different messages | `wam.embed()` (multiple calls), DBSCAN clustering | `scaling_w`, DBSCAN parameters |
| Custom Masks | Using predefined masks for specific regions | `create_random_mask()` or custom mask creation | `proportion_masked` |
| Imperceptibility vs. Robustness | Adjusting the visibility-robustness trade-off | `wam.scaling_w = value` | `scaling_w` (lower for imperceptibility, higher for robustness) |
| Object Region Watermarking | Watermarking semantic objects | Integration with segmentation models | Segmentation parameters, `scaling_w` |
| Transform Robustness | Testing against image transformations | Various transformation functions | Transformation parameters |

Sources: [notebooks/colab.ipynb](), [notebooks/inference.ipynb]()

## Conclusion

These examples demonstrate the versatility and capabilities of the Watermark Anything system. From basic single-region watermarking to more complex scenarios with multiple watermarks and custom masks, the system provides a flexible framework for embedding and detecting localized watermarks in images.

For more advanced usage, you can explore the trade-off between imperceptibility and robustness by adjusting the `scaling_w` parameter, or integrate the system with other computer vision tools like semantic segmentation models.

Remember that all examples can be adapted and extended to suit your specific use cases and requirements.

---

# Page: Imperceptibility vs. Robustness

# Imperceptibility vs. Robustness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the fundamental trade-off between imperceptibility and robustness in the Watermark Anything system. Understanding and controlling this trade-off is essential for adapting the watermarking behavior to specific use cases and requirements.

## Understanding the Trade-off

In digital watermarking, there exists an inherent tension between two desirable properties:

1. **Imperceptibility**: The ability of a watermark to remain visually undetectable to human observers
2. **Robustness**: The ability of a watermark to survive various transformations and manipulations

These properties compete with each other - as one improves, the other typically degrades. Watermark Anything provides mechanisms to control this balance based on specific requirements.

```mermaid
graph LR
    subgraph "Watermarking Properties"
        A["Imperceptibility"] <-->|"Trade-off"| B["Robustness"]
    end
    
    subgraph "Effects"
        C["Higher Visual Quality"]---A
        D["Less Detectable"]---A
        E["Survives Transformations"]---B
        F["Resists Attacks"]---B
    end
```

Sources: [README.md:106-108]()

## Technical Implementation

The Watermark Anything model implements this trade-off control through several parameters and components:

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
    
    class JND {
        +preprocess()
        +postprocess()
    }
    
    class AugmentationConfig {
        +transformations
        +probabilities
    }
    
    Wam o-- JND : "uses for imperceptibility"
    Wam o-- AugmentationConfig : "trains for robustness"
```

Sources: [README.md:212-223](), [README.md:228-241]()

### Key Control Parameter: scaling_w

The primary parameter for controlling the imperceptibility-robustness trade-off is `scaling_w`. This parameter determines the strength of the watermark embedding:

- **Higher `scaling_w` values**: Increase watermark robustness at the cost of visual quality
- **Lower `scaling_w` values**: Improve visual quality at the cost of watermark robustness
- **Default value**: 2.0

```mermaid
flowchart LR
    A["scaling_w Parameter"] --> B{"Trade-off Control"}
    B -->|"Decrease value"| C["Higher Imperceptibility"]
    B -->|"Increase value"| D["Higher Robustness"]
    
    C --> E["Better Image Quality"]
    C --> F["Lower Detection Rate"]
    
    D --> G["More Visible Artifacts"]
    D --> H["Higher Detection Rate"]
```

Sources: [README.md:106-108]()

## Training for Different Properties

The Watermark Anything training pipeline reflects this trade-off in its two-phase approach:

### Pretraining for Robustness

The first training phase prioritizes robustness by:
- Using a diverse set of augmentations that simulate real-world transformations
- Setting `scaling_w` to a lower value (0.3) during training
- Focusing on watermark detection without image quality constraints

```
lambda_i: 0.0 (no image quality loss)
lambda_d: 0.0 (no detection quality loss)
lambda_w: 1.0 (watermark message recovery loss)
lambda_w2: 10.0 (watermark bit accuracy loss)
```

Sources: [README.md:212-223]()

### Finetuning for Imperceptibility

The second phase emphasizes imperceptibility by:
- Incorporating the Just Noticeable Difference (JND) attenuation model
- Increasing the `scaling_w` to 2.0 for deployment
- Adding support for multiple watermarks

The JND module (`jnd_1_3_blue`) adapts the watermark strength to human visual perception, making the watermark less noticeable while maintaining robustness.

Sources: [README.md:228-241]()

## Practical Usage

### Setting the scaling_w Parameter

You can adjust the `scaling_w` parameter during inference to control the trade-off:

```python
# Load the model
wam = load_model_from_checkpoint(json_path, ckpt_path).to(device).eval()

# Adjust the watermark strength based on your needs
# Higher value = more robust but more visible
# Lower value = less visible but less robust
wam.scaling_w = 1.5  # Default is 2.0
```

### Recommended Values

| Use Case | Recommended scaling_w | Expected Result |
|----------|----------------------|-----------------|
| High-quality images with minimal modifications | 0.5 - 1.0 | Nearly imperceptible watermarks, survives minor edits |
| Standard use with moderate transformations | 1.5 - 2.5 | Good balance of quality and robustness |
| Maximum robustness for heavily modified images | 3.0 - 4.0 | More visible watermarks, survives major manipulations |

Sources: [README.md:106-108]()

## Attenuation for Imperceptibility

The system uses a Just Noticeable Difference (JND) model to improve imperceptibility without significantly compromising robustness:

```mermaid
flowchart TD
    A["Input Image"] --> B["JND Model"]
    B --> C["Perceptual Attenuation Map"]
    C --> D["Watermark Strength Control"]
    D --> E["Adaptive Embedding"]
    
    subgraph "Technical Implementation"
        F["attenuation: jnd_1_3_blue"]
    end
    
    F --> B
```

The JND model analyzes the input image to determine areas where changes would be less noticeable to the human eye. The watermark strength is then adaptively adjusted to be stronger in high-texture or high-luminance areas and weaker in smooth or low-luminance areas.

Sources: [README.md:232-236]()

## Examples of Different Trade-off Settings

When considering how to set `scaling_w`, think about:

1. **Image content**: Textured images can hide watermarks better than uniform ones
2. **Expected modifications**: More aggressive modifications require stronger watermarks
3. **Viewing conditions**: Professional uses might require higher imperceptibility
4. **Detection requirements**: Critical applications may need higher detection reliability

Remember that `scaling_w` provides a global adjustment, while the JND attenuation model provides local adaptations based on image content.

## Relationship to System Architecture

The imperceptibility vs. robustness trade-off is a fundamental property that influences multiple components in the Watermark Anything system:

```mermaid
graph TD
    subgraph "Imperceptibility Components"
        A["JND Attenuation"]
        B["scaling_i Parameter"]
    end
    
    subgraph "Robustness Components"
        C["Augmenter"]
        D["scaling_w Parameter"]
        E["Watermark Extractor"]
    end
    
    subgraph "Training Configuration"
        F["lambda Parameters"]
        G["Pretraining Phase"]
        H["Finetuning Phase"]
    end
    
    A --> I["Trade-off Control"]
    B --> I
    C --> I
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
```

Sources: [README.md:212-241]()

## Conclusion

The imperceptibility vs. robustness trade-off is central to watermarking technology. Watermark Anything provides flexible control over this trade-off through:

1. The `scaling_w` parameter for global adjustment
2. JND-based attenuation for perceptually-aware local adjustment
3. A two-phase training approach that prioritizes both properties

By understanding these mechanisms, users can optimize the system for their specific requirements, balancing the visual quality of images against the resilience of the embedded watermarks.

---

# Page: Contribution Guide

# Contribution Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)

</details>



This document provides guidelines and instructions for contributing to the Watermark Anything project. It covers the entire contribution process from setting up your development environment to submitting your changes. For information about using the system, see [Usage](#3).

## Table of Contents

- [Setting Up the Development Environment](#setting-up-the-development-environment)
- [Contribution Workflow](#contribution-workflow)
- [Code Standards](#code-standards)
- [Testing Guidelines](#testing-guidelines)
- [Documentation Guidelines](#documentation-guidelines)
- [Issue Reporting](#issue-reporting)
- [Code of Conduct](#code-of-conduct)
- [Legal Requirements](#legal-requirements)

## Setting Up the Development Environment

Before you can contribute to Watermark Anything, you'll need to set up your development environment.

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Install Dependencies"]
    C --> D["Set Up Development Environment"]
    D --> E["Create Branch"]
    E --> F["Make Changes"]
```

1. **Fork the Repository**: Fork the [watermark-anything repository](https://github.com/facebookresearch/watermark-anything) to your GitHub account.

2. **Clone the Repository**: Clone your forked repository to your local machine.

3. **Install Dependencies**: Install the project dependencies.

4. **Set Up Development Environment**: Configure your development environment with appropriate settings.

5. **Create a Branch**: Create a new branch for your changes.

Sources: [.github/CONTRIBUTING.md:9-10]()

## Contribution Workflow

The following diagram illustrates the contribution workflow for the Watermark Anything project:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Add Tests"]
    E --> F["Run Linting"]
    F --> G["Commit Changes"]
    G --> H["Push to Fork"]
    H --> I["Create Pull Request"]
    I --> J["Review Process"]
    J --> K["Address Feedback"]
    K --> L["Merge"]
    
    subgraph "Local Development"
        C
        D
        E
        F
        G
    end
    
    subgraph "GitHub"
        A
        B
        H
        I
        J
        K
        L
    end
```

1. **Make Changes**: Implement your feature or fix a bug on your branch.

2. **Add Tests**: Add appropriate tests for your changes.

3. **Run Linting**: Ensure your code adheres to the project's coding standards.

4. **Commit Changes**: Commit your changes with a clear and descriptive commit message.

5. **Push to Fork**: Push your branch to your forked repository on GitHub.

6. **Create Pull Request**: Create a pull request from your branch to the main repository's `main` branch.

7. **Review Process**: Maintainers will review your pull request and provide feedback.

8. **Address Feedback**: Make any requested changes to your pull request.

9. **Merge**: Once approved, a maintainer will merge your pull request.

Sources: [.github/CONTRIBUTING.md:7-12]()

## Code Standards

When contributing to Watermark Anything, please follow these coding standards:

```mermaid
graph TD
    A["Code Standards"] --> B["Code Style"]
    A --> C["Documentation"]
    A --> D["Testing"]
    A --> E["Architecture"]
    
    B --> B1["PEP 8 Compliance"]
    B --> B2["Linting"]
    
    C --> C1["Docstrings"]
    C --> C2["Comments"]
    
    D --> D1["Unit Tests"]
    D --> D2["Integration Tests"]
    
    E --> E1["Component Relations"]
    E --> E2["System Integration"]
```

1. **Code Style**: Follow PEP 8 style guidelines for Python code.

2. **Documentation**: Include docstrings and comments to explain your code.

3. **Testing**: Write tests for new features and bug fixes.

4. **Linting**: Ensure your code passes all linting checks.

The Watermark Anything system consists of several key components that you may need to modify:

```mermaid
classDiagram
    class WamSystem {
        "Contribution Areas"
    }
    
    class CoreComponents {
        "Embedder"
        "Extractor"
        "Augmenter"
        "JND"
    }
    
    class Utilities {
        "Visualization"
        "DBSCAN Clustering"
        "Random Mask Generation"
    }
    
    class TrainingPipeline {
        "Pretraining"
        "Finetuning"
        "Training Configuration"
    }
    
    class Documentation {
        "Code Comments"
        "README"
        "Wiki"
        "Examples"
    }
    
    class Testing {
        "Unit Tests"
        "Integration Tests"
        "Benchmarks"
    }
    
    WamSystem --> CoreComponents
    WamSystem --> Utilities
    WamSystem --> TrainingPipeline
    WamSystem --> Documentation
    WamSystem --> Testing
```

## Testing Guidelines

All contributions should include appropriate tests:

1. **Unit Tests**: Write unit tests for individual functions and methods.

2. **Integration Tests**: Write integration tests for components that interact with each other.

3. **Test Coverage**: Aim to maintain or improve test coverage with your changes.

## Documentation Guidelines

Good documentation is essential for the project's usability:

1. **Code Documentation**: Include docstrings for all functions, classes, and methods.

2. **README Updates**: Update the README if your changes affect installation or basic usage.

3. **Wiki Documentation**: Consider updating relevant wiki pages if your changes affect system architecture or usage patterns.

## Issue Reporting

Before submitting a pull request, check if there's an existing issue related to your changes. If not, you may want to create one:

1. **Bug Reports**: Provide clear steps to reproduce the issue, expected behavior, and actual behavior.

2. **Feature Requests**: Describe the feature you'd like to see and why it would be valuable.

| Issue Type | What to Include |
|------------|----------------|
| Bug Report | Steps to reproduce, expected behavior, actual behavior, environment details |
| Feature Request | Description of the feature, use cases, benefits |
| Documentation Issue | What's unclear or missing, suggested improvements |

Sources: [.github/CONTRIBUTING.md:20-26]()

## Code of Conduct

All contributors are expected to adhere to the project's Code of Conduct:

- Use welcoming and inclusive language
- Be respectful of differing viewpoints and experiences
- Gracefully accept constructive criticism
- Focus on what is best for the community
- Show empathy towards other community members

Unacceptable behaviors include harassment, trolling, and discriminatory comments. Violations can be reported to opensource-conduct@meta.com.

Sources: [.github/CODE_OF_CONDUCT.md:1-80]()

## Legal Requirements

Before your contributions can be accepted, you must complete the following legal requirements:

1. **Contributor License Agreement (CLA)**: Complete the CLA at https://code.facebook.com/cla. This only needs to be done once for all Meta open source projects.

2. **Licensing**: By contributing to Watermark Anything, you agree that your contributions will be licensed under the project's license.

Sources: [.github/CONTRIBUTING.md:14-31]()