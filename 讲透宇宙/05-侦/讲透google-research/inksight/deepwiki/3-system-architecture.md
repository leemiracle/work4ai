<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/inksight · page 3 System Architecture · fetched 2026-11-24 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [figures/derender_diagram.svg](figures/derender_diagram.svg)
- [figures/full_diagram.gif](figures/full_diagram.gif)

</details>



## Purpose and Scope

This document describes the technical architecture of InkSight, an offline-to-online handwriting conversion system. It provides an overview of the system's components, data flow, neural network design, and implementation details. For specific information about model variants (Small-p, Small-i, Large-i), see [Model Variants](#3.1). For details on the different inference modes, see [Inference Modes](#3.2).

## High-Level System Architecture

InkSight transforms images of handwritten text into digital ink format through a multi-stage pipeline. The system combines text detection capabilities with neural network models that understand both the visual appearance and the temporal dynamics of handwriting.

```mermaid
graph TD
    User(["User"]) --> InputImage["Input: Handwritten Image"]
    InputImage --> TextDetection["Text Detection"]
    TextDetection --> InkSightModel["InkSight Model"]
    InkSightModel --> DigitalInk["Digital Ink Output"]
    
    subgraph "Text Detection Options"
        docTR["docTR"]
        Tesseract["Tesseract OCR"]
        GCV["Google Cloud Vision API"]
    end
    
    TextDetection -.-> docTR
    TextDetection -.-> Tesseract
    TextDetection -.-> GCV
    
    DigitalInk --> inkML["inkML Format"]
```

Sources: [README.md:51-63]()

The InkSight pipeline consists of three main stages:
1. **Input processing**: Handles handwritten images (word-level or full-page)
2. **Text detection**: Identifies regions containing text using various OCR methods
3. **InkSight model**: Processes the detected text regions to generate digital ink

## Neural Network Architecture

The core of InkSight is its neural network architecture, which combines a Vision Transformer (ViT) with an mT5 encoder-decoder model to convert handwritten text images into digital ink.

```mermaid
flowchart LR
    A["Handwritten Image"] --> B["Text Detection"]
    B --> C["Vision Transformer (ViT)"]
    C --> D["mT5 Encoder-Decoder"]
    D --> E["Digital Ink Generation"]
    E --> F["inkML Format"]
    
    subgraph "Preprocessing"
        A
        B
    end
    
    subgraph "InkSight Neural Network"
        C
        D
        E
    end
    
    subgraph "Output Format"
        F
    end
```

Sources: [README.md:51-63]()

### Vision Transformer (ViT)

The Vision Transformer component processes the input image and extracts visual features that represent the handwritten content. It serves as the visual encoding part of the system, transforming pixel data into feature representations that capture the handwriting characteristics.

### mT5 Encoder-Decoder

The mT5 encoder-decoder processes the features extracted by the Vision Transformer to generate digital ink sequences. This component understands both the visual appearance and the temporal dynamics of handwriting, enabling it to produce stroke-based output that mimics how the text was originally written.

## Inference Modes

InkSight supports three distinct inference modes, each with different characteristics and use cases:

```mermaid
graph TD
    Input["Input Image"] --> Vanilla["Vanilla Mode"]
    Input --> DT["Derender with Text (d+t)"]
    Input --> RD["Recognize and Derender (r+d)"]
    
    Input --> OCR["OCR Detection"]
    OCR -->|"Text guidance"| DT
    
    RD -->|"Internal recognition"| RDText["Text Recognition"]
    RDText -->|"Text guidance"| RDDerender["Derendering"]
    
    Vanilla --> VanillaOut["inkML without text"]
    DT --> DTOut["inkML with OCR text"]
    RDDerender --> RDOut["inkML with recognized text"]
```

Sources: [README.md:51-63]()

| Inference Mode | Description | Use Case | OCR Required |
|----------------|-------------|----------|-------------|
| Vanilla | Direct conversion without text guidance | When text detection is unreliable | No |
| Derender with Text (d+t) | Uses OCR-detected text to guide conversion | Most accurate when OCR is reliable | Yes |
| Recognize and Derender (r+d) | Internally recognizes text before conversion | Balance between other modes | No |

## Core Data Structures

The core data structures in InkSight revolve around representing digital ink programmatically.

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

Sources: Based on utility structure mentioned in the TOC and diagrams

### Ink Class

The `Ink` class is the primary container for digital ink data. It holds multiple `Stroke` objects and provides methods to access and manipulate them. This class is the central data structure used throughout the system for representing handwriting as digital ink.

### Stroke Class

The `Stroke` class represents a single continuous pen stroke as a sequence of x,y coordinates. It contains the spatial trajectory of a pen movement from pen-down to pen-up events. Each handwritten character typically consists of one or more strokes.

## Model Variants

InkSight provides multiple model variants with different characteristics:

```mermaid
graph TD
    InkSight["InkSight System"] --> SmallP["Small-p Model"]
    InkSight --> SmallI["Small-i Model"]
    InkSight --> LargeI["Large-i Model"]
    
    SmallP --> CPU["CPU/GPU Inference"]
    SmallP --> TPU["TPU Inference"]
    
    SmallP --> V["Vanilla Mode"]
    SmallP --> DT["Derender with Text (d+t)"]
    SmallP --> RD["Recognize and Derender (r+d)"]
    
    SmallI --> V2["Vanilla Mode"]
    SmallI --> DT2["Derender with Text (d+t)"]
    SmallI --> RD2["Recognize and Derender (r+d)"]
    
    LargeI --> V3["Vanilla Mode"]
    LargeI --> DT3["Derender with Text (d+t)"]
    LargeI --> RD3["Recognize and Derender (r+d)"]
```

Sources: [README.md:67-76]()

| Model | Availability | Inference Options | Notes |
|-------|--------------|-------------------|-------|
| Small-p | Public | CPU/GPU and TPU | Optimized for general use |
| Small-i | Internal | - | Enhanced capabilities (internal) |
| Large-i | Internal | - | Largest model with best performance (internal) |

## Dataset and Model Output Structure

The structure of the dataset and model outputs follows a hierarchical organization based on the source dataset, model variant, and inference mode:

```mermaid
graph TD
    DatasetRoot["InkSight Dataset"] --> IMGUR5K["IMGUR5K"]
    DatasetRoot --> IAM["IAM"]
    DatasetRoot --> HierText["HierText"]
    
    IMGUR5K --> IMGUR5K_images["images_sample/"]
    IMGUR5K --> IMGUR5K_SmallP["small-p_IMGUR5K_inkml/"]
    IMGUR5K --> IMGUR5K_SmallI["small-i_IMGUR5K_inkml/"]
    IMGUR5K --> IMGUR5K_LargeI["large-i_IMGUR5K_inkml/"]
    
    IMGUR5K_SmallP --> IMGUR5K_SmallP_DT["d+t/"]
    IMGUR5K_SmallP --> IMGUR5K_SmallP_Vanilla["vanilla/"]
    IMGUR5K_SmallP --> IMGUR5K_SmallP_RD["r+d/"]
```

Sources: [README.md:73-76]()

## Integration Options

InkSight provides multiple integration options for different use cases:

```mermaid
graph TD
    subgraph "Usage Options"
        Colab["Colab Notebook"]
        Gradio["Gradio Playground"]
        API["Library API"]
    end
    
    Colab --> InkSightSystem["InkSight System"]
    Gradio --> InkSightSystem
    API --> InkSightSystem
    
    InkSightSystem --> TextDetection["Text Detection"]
    TextDetection --> ModelInference["Model Inference"]
    ModelInference --> DigitalInk["Digital Ink"]
    
    subgraph "Text Detection Options"
        docTR_["docTR"]
        Tesseract_["Tesseract OCR"]
        GCV_["Google Cloud Vision"]
    end
    
    TextDetection --- docTR_
    TextDetection --- Tesseract_
    TextDetection --- GCV_
```

Sources: [README.md:76-119]()

| Integration Option | Description | Use Case |
|--------------------|-------------|----------|
| Colab Notebook | Interactive notebook for experimentation | Research and exploration |
| Gradio Playground | Web interface for interactive demonstration | Quick testing and visualization |
| Library API | Programmatic access to InkSight functionality | Integration into applications |

## Environment Configuration

The InkSight system has specific environment requirements to ensure proper functioning:

```mermaid
graph TD
    Environment["Environment Setup"] --> Conda["Conda Environment"]
    Conda --> TF["TensorFlow 2.15-2.17"]
    Conda --> Dependencies["Other Dependencies"]
    
    Environment --> GPU["GPU Support"]
    Environment --> CPU["CPU Fallback"]
    
    GPU --> CUDAToolkit["CUDA Toolkit"]
    GPU --> CuDNN["cuDNN"]
    
    Dependencies --> docTR_dep["docTR"]
    Dependencies --> Tesseract_dep["Tesseract"]
    Dependencies --> Visualizers["Visualization Tools"]
```

Sources: [README.md:88-99](), [README.md:65-66]()

InkSight requires TensorFlow and tensorflow-text between versions 2.15.0 and 2.17.0. Using versions later than 2.17.0 may lead to unexpected behavior, as noted in the repository documentation.

---

