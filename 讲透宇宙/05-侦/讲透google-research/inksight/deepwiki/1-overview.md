<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/inksight · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/full_diagram.gif](figures/full_diagram.gif)

</details>



## Purpose and Scope

InkSight is an offline-to-online handwriting conversion system that transforms photographs of handwritten text into digital ink. This page provides a high-level overview of the system, its architecture, and core components. For detailed installation instructions, see [Getting Started](#2), and for in-depth technical details on the architecture, see [System Architecture](#3).

## What is InkSight?

InkSight converts static images of handwritten text into digital ink - a vector representation of handwriting that preserves the temporal stroke order and dynamics of the original writing. This conversion enables:

- Searchable, editable digital versions of handwritten documents
- Preservation of the natural feel and appearance of handwriting
- Processing of existing handwritten content without specialized equipment

The system handles diverse writing styles and backgrounds, supporting both word-level and full-page conversion.

```mermaid
flowchart LR
    A["Handwritten Image"] --> B["InkSight System"]
    B --> C["Digital Ink (inkML format)"]
    
    subgraph "Key Capabilities"
        D["Word-level conversion"]
        E["Full-page conversion"]
        F["Multiple writing styles"]
        G["Various backgrounds"]
    end
```

Sources: [README.md:51-53]()

## System Architecture

InkSight uses a neural architecture combining a Vision Transformer (ViT) with an mT5 encoder-decoder to process handwritten content. The system processes input through several stages:

```mermaid
flowchart TD
    A["Input: Handwritten Image"] --> B["Text Detection"]
    B --> C["InkSight Model Processing"]
    C --> D["Digital Ink Output (inkML)"]
    
    subgraph "Text Detection Options"
        B1["docTR"]
        B2["Tesseract OCR"]
        B3["Google Cloud Vision API"]
    end
    
    B -.-> B1
    B -.-> B2
    B -.-> B3
    
    subgraph "InkSight Model"
        C1["Vision Transformer (ViT)"]
        C2["mT5 Encoder-Decoder"]
    end
    
    C --> C1
    C1 --> C2
```

Sources: [README.md:53-55](), [README.md:56-60]()

### Model Architecture

The InkSight model leverages a combined reading and writing approach - it "reads" the handwritten content using the Vision Transformer, then "writes" it as digital ink using the mT5 encoder-decoder. This integration of reading and writing priors in a multi-task training framework enables the system to handle a wide variety of handwriting styles and backgrounds.

```mermaid
flowchart LR
    subgraph "InkSight Model Architecture"
        A["Input Image"] --> B["Vision Transformer"]
        B --> C["Feature Extraction"]
        C --> D["mT5 Encoder-Decoder"]
        D --> E["Digital Ink Generation"]
    end
```

Sources: [README.md:53-55]()

## Key Components

### Model Variants

InkSight offers several model variants with different capabilities and resource requirements:

| Model | Description | Availability |
|-------|-------------|--------------|
| Small-p | Public version for CPU/GPU inference | Available on Hugging Face |
| Small-i | Internal model variant | Reference only |
| Large-i | Internal model variant with enhanced capabilities | Reference only |

For detailed information on model variants and their specific characteristics, see [Model Variants](#3.1).

Sources: [README.md:70-72]()

### Inference Modes

InkSight supports three inference modes:

```mermaid
flowchart TD
    A["Input Image"] --> B["Inference Mode"]
    B --> C["Vanilla"]
    B --> D["Derender with Text (d+t)"]
    B --> E["Recognize and Derender (r+d)"]
    
    C --> F["Direct conversion without text guidance"]
    D --> G["Uses OCR text to guide conversion"]
    E --> H["Internal text recognition followed by conversion"]
```

For detailed information on when and how to use each inference mode, see [Inference Modes](#3.2).

Sources: [README.md:73-75]()

## Core Data Structures

InkSight uses two primary data structures to represent handwritten content:

```mermaid
classDiagram
    class Ink {
        +strokes: List[Stroke]
        +__len__()
        +__getitem__(index)
    }
    
    class Stroke {
        +x: List[float]
        +y: List[float]
        +__len__()
        +__getitem__(index)
    }
    
    Ink "1" o-- "*" Stroke : contains
```

- **Ink**: A collection of strokes that together form handwritten content
- **Stroke**: A sequence of x,y coordinates representing a continuous pen movement

For more details on the data structures and how to work with them, see [Ink Data Structure](#6.1).

## Dataset and Resources

InkSight provides:

- Model weights for the public Small-p model
- A dataset containing model-generated samples in universal inkML format
- Human expert digital ink traces in NPY format
- Example inference code for both word-level and full-page text processing

For more information on the dataset structure and usage, see [Dataset](#5).

```mermaid
flowchart LR
    A["InkSight Resources"] --> B["Model Weights"]
    A --> C["Dataset"]
    A --> D["Example Code"]
    
    C --> C1["Model-Generated Samples (inkML)"]
    C --> C2["Human Expert Traces (NPY)"]
    
    D --> D1["Word-Level Inference"]
    D --> D2["Full-Page Inference"]
```

Sources: [README.md:68-78]()

## Getting Started

To start using InkSight, you can:

1. Install the required dependencies using the provided environment configuration
2. Run the example Colab notebook
3. Try the Gradio playground
4. Use the model with your own handwriting samples

For detailed installation and setup instructions, see [Getting Started](#2).

Sources: [README.md:88-99](), [README.md:102-119]()

---

