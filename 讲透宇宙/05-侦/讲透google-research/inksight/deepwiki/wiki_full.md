# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [environment.yml](environment.yml)

</details>



This page covers the essential steps to set up and begin using InkSight, a system for converting offline handwritten text into digital ink. You'll learn how to install the required dependencies, set up your environment, download model weights, and run your first inference. For detailed information about the system architecture and components, see [System Architecture](#3).

## System Requirements

Before installing InkSight, ensure your system meets the following requirements:

| Component | Minimum Requirement | Recommended |
|-----------|---------------------|-------------|
| Python    | 3.10                | 3.10        |
| RAM       | 8GB                 | 16GB+       |
| GPU       | Not required        | NVIDIA GPU with CUDA support |
| Disk Space| 2GB                 | 5GB+        |
| OS        | Linux, macOS, Windows | Linux     |

**Important Note:** InkSight requires TensorFlow and tensorflow-text between versions 2.15.0 and 2.17.0. Versions later than 2.17.0 may lead to unexpected behavior.

Sources: [README.md:65-66]()

## Installation Process

The recommended way to install InkSight is using Conda, which manages the environment and dependencies. The following diagram illustrates the installation process:

**Installation Workflow**
```mermaid
flowchart TD
    A["Clone Repository"] --> B["Create Conda Environment"]
    B --> C["Activate Environment"]
    C --> D["Download Model Weights"]
    D --> E["Run Example Notebook"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

### 1. Clone the Repository

First, clone the InkSight repository to your local machine:

```bash
git clone https://github.com/google-research/inksight.git
cd inksight
```

Sources: [README.md:92-93]()

### 2. Set Up the Conda Environment

InkSight provides an `environment.yml` file that contains all necessary dependencies. Create and activate the environment:

```bash
conda env create -f environment.yml
conda activate inksight
```

This will create a Conda environment named `inksight` with all required packages, including:
- TensorFlow 2.16.1
- tensorflow-text 2.16.1
- matplotlib
- numpy
- pytesseract
- and other dependencies

Sources: [README.md:95-97](), [environment.yml:1-201]()

**Dependency Structure**
```mermaid
flowchart LR
    inksight["inksight environment"] --> tf["tensorflow 2.16.1"]
    inksight --> tftext["tensorflow-text 2.16.1"]
    inksight --> py["python 3.10"]
    inksight --> ocr["pytesseract 0.3.13"]
    inksight --> vis["matplotlib 3.7.1"]
    inksight --> util["numpy, pandas, etc."]
    
    style inksight stroke-width:2px
```

## Model Weights

InkSight provides several model variants. For getting started, you'll likely want to use the Small-p model:

**Available Models:**
- Public version [Small-p model for CPU/GPU inference](https://huggingface.co/Derendering/InkSight-Small-p)
- Public version [Small-p model for TPU inference](https://storage.googleapis.com/derendering_model/small-p-tpu.zip)

Download the appropriate model weights for your hardware setup. For most users, the CPU/GPU inference model is recommended.

Sources: [README.md:70-72]()

## Basic Usage

After installation and downloading the model weights, you can begin using InkSight through the provided example notebook:

**System Components Interaction**
```mermaid
flowchart TD
    Input["Input Image"] --> Preproc["Preprocessing"]
    Preproc --> TextDet["Text Detection"]
    TextDet --> Model["InkSight Model"]
    Model --> DigitalInk["Digital Ink Output"]
    
    subgraph "Text Detection Options"
        docTR["docTR"]
        Tesseract["Tesseract OCR"]
        GCV["Google Cloud Vision API"]
    end
    
    TextDet --- docTR
    TextDet --- Tesseract
    TextDet --- GCV
    
    style Input stroke-width:2px
    style Model stroke-width:2px
    style DigitalInk stroke-width:2px
```

The example Colab notebook demonstrates both word-level and full-page handwriting conversion. It provides examples using free, open-source text detection options:
- docTR
- Tesseract OCR

You can run the notebook directly in Colab or locally after setting up your environment.

Sources: [README.md:76]()

### Running the Example Notebook

To run the example notebook locally:

```bash
jupyter notebook colab.ipynb
```

Or open it directly in Google Colab using the link provided in the repository README.

Sources: [README.md:37-39]()

## Using the Gradio Playground

InkSight also provides a Gradio-based interactive playground that offers a user-friendly interface for experimenting with the model:

**Gradio Playground Setup**
```mermaid
flowchart LR
    Clone["Clone HF Space"] --> Install["Install Requirements"]
    Install --> Run["Run app.py"]
    Run --> Interface["Interactive UI"]
    
    style Clone stroke-width:2px
    style Run stroke-width:2px
    style Interface stroke-width:2px
```

To set up and run the Gradio Playground locally:

1. Clone the Hugging Face space:
```bash
git clone https://huggingface.co/spaces/Derendering/Model-Output-Playground
```

2. Install the required dependencies:
```bash
cd Model-Output-Playground
pip install -r requirements.txt
```

3. Run the Gradio application:
```bash
python app.py
```

This will start a local web server where you can interact with the InkSight model through a user-friendly interface.

Sources: [README.md:102-119]()

## Troubleshooting

If you encounter issues during installation or while running the model, consider these common solutions:

| Issue | Solution |
|-------|----------|
| TensorFlow version conflicts | Ensure you're using TensorFlow and tensorflow-text between versions 2.15.0 and 2.17.0 |
| CUDA errors | Verify your NVIDIA drivers are compatible with the installed CUDA version |
| Memory errors | Try running inference on smaller images or reduce batch size if applicable |
| Model loading failures | Check that you've downloaded the correct model weights for your hardware |

If problems persist, consider opening an issue on the GitHub repository with details about your environment and the error message.

Sources: [README.md:65-66](), [README.md:98-99]()

## Next Steps

After successfully setting up InkSight, you may want to explore:

- [System Architecture](#3) for understanding how InkSight works internally
- [Model Variants](#3.1) to learn about different model options
- [Inference Modes](#3.2) to understand the different ways to use InkSight
- [Example Usage](#4) for more detailed usage examples
- [Dataset](#5) to explore the available datasets for testing

Sources: [README.md:51-53]()

---

# Page: System Architecture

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

# Page: Model Variants

# Model Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/dataset.md](docs/dataset.md)

</details>



## Purpose and Scope

This document details the different model variants available in the InkSight system (Small-p, Small-i, and Large-i), their characteristics, and how they differ from each other. It explains which variants are publicly available and which are for internal use only. For information about the different inference modes that can be used with these models, see [Inference Modes](#3.2).

## Overview of Model Variants

InkSight offers three model variants, each designed with different capabilities and availability:

1. **Small-p**: The publicly available model variant
2. **Small-i**: An internal model variant
3. **Large-i**: A larger internal model variant

All three variants share the same fundamental architecture based on Vision Transformer (ViT) and mT5 encoder-decoder, but differ in their parameter sizes and optimization.

### Model Architecture

```mermaid
graph TD
    Input["Input: Handwritten Image"] --> ViT["Vision Transformer (ViT)"]
    ViT --> mT5["mT5 Encoder-Decoder"]
    mT5 --> Output["Output: Digital Ink (inkML)"]
    
    subgraph "ModelVariants"
        SmallP["Small-p (Public)"]
        SmallI["Small-i (Internal)"]
        LargeI["Large-i (Internal)"]
    end
```

Sources: [README.md:51-53]()

## Small-p Model

Small-p is the publicly released model variant designed for general use.

### Key Characteristics

- **Availability**: Publicly available
- **Inference Options**:
  - CPU/GPU version: Available on [Hugging Face](https://huggingface.co/Derendering/InkSight-Small-p)
  - TPU optimized version: Available as a separate download
- **Documentation**: Complete documentation and example code available
- **Architecture**: Uses Vision Transformer (ViT) and mT5 encoder-decoder

### Download and Usage

The Small-p model can be downloaded from:
- Hugging Face: For CPU/GPU inference
- Google Cloud Storage: For TPU inference

```bash
# CPU/GPU version
# Clone from Hugging Face
git clone https://huggingface.co/Derendering/InkSight-Small-p

# TPU version
# Download from Google Cloud Storage
wget https://storage.googleapis.com/derendering_model/small-p-tpu.zip
unzip small-p-tpu.zip
```

Sources: [README.md:70-72]()

## Small-i and Large-i Models

Small-i and Large-i are internal model variants that are not publicly available.

### Key Characteristics

- **Availability**: Internal use only (not publicly released)
- **Dataset Examples**: Output samples from these models are included in the InkSight dataset
- **Comparison**: Based on naming convention, Large-i likely has more parameters than Small-i

Sources: [docs/dataset.md:8-12]()

## Model Variants in the Dataset

The InkSight dataset includes examples of outputs from all three model variants, allowing for comparison between them.

### Dataset Organization by Model Variant

```mermaid
graph TD
    Dataset["InkSight Dataset"] --> IMGUR5K["IMGUR5K"]
    Dataset --> IAM["IAM"]
    Dataset --> HierText["HierText"]
    
    IMGUR5K --> IMGUR5K_Images["images_sample/"]
    IMGUR5K --> SmallP_IMGUR5K["small-p_IMGUR5K_inkml/"]
    IMGUR5K --> SmallI_IMGUR5K["small-i_IMGUR5K_inkml/"]
    IMGUR5K --> LargeI_IMGUR5K["large-i_IMGUR5K_inkml/"]
    
    SmallP_IMGUR5K --> SmallP_DT["d+t/"]
    SmallP_IMGUR5K --> SmallP_Vanilla["vanilla/"]
    SmallP_IMGUR5K --> SmallP_RD["r+d/"]
```

The dataset structure follows this pattern for each dataset (IMGUR5K, IAM, HierText), with each model variant having three subdirectories for different inference modes:
- `d+t/`: Derender with Text mode
- `vanilla/`: Vanilla mode
- `r+d/`: Recognize and Derender mode

Sources: [docs/dataset.md:32-43]()

## Model Variant Comparison

The following table compares the key characteristics of the InkSight model variants:

| Feature | Small-p | Small-i | Large-i |
|---------|---------|---------|---------|
| Availability | Public | Internal | Internal |
| Dataset Examples | Yes | Yes | Yes |
| Inference Modes Support | All three modes | All three modes | All three modes |
| Release Status | Released (Oct 2024) | Not released | Not released |

Sources: [README.md:70-72](), [docs/dataset.md:8-12]()

## Visualizing Model Outputs

To compare outputs from different model variants, you can use the dataset visualization tool:

```bash
# Compare outputs from different models on HierText dataset
python visualize_dataset.py --dataset HierText --num_samples 3 --model Small-i
```

This allows direct comparison of how each model variant performs on the same input images.

Sources: [docs/dataset.md:79-84]()

## Model Selection in the Processing Pipeline

```mermaid
graph TD
    Input["Handwritten Image"] --> TextDetection["Text Detection"]
    TextDetection --> ModelSelection["Model Selection"]
    
    ModelSelection --> SmallP["Small-p Model"]
    ModelSelection --> SmallI["Small-i Model (Internal)"]
    ModelSelection --> LargeI["Large-i Model (Internal)"]
    
    SmallP --> InferenceMode["Inference Mode Selection"]
    SmallI --> InferenceMode
    LargeI --> InferenceMode
    
    InferenceMode --> Output["Digital Ink Output (inkML)"]
```

Sources: [README.md:51-53](), [docs/dataset.md:8-12]()

## Usage Considerations

- **Public Use**: Only the Small-p model is available for public use
- **Comparing Models**: To compare the output quality across model variants, use the provided dataset examples
- **Model Selection**: For production use, the Small-p model is the only option available outside Google

Sources: [README.md:70-72]()

---

# Page: Inference Modes

# Inference Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [colab.ipynb](colab.ipynb)
- [docs/dataset.md](docs/dataset.md)

</details>



This page documents the three inference modes available in the InkSight system for converting handwritten images to digital ink. It explains the technical differences between each mode, their advantages, limitations, and usage scenarios. For information about the model variants that implement these modes, see [Model Variants](#3.1).

## Overview

InkSight offers three distinct inference modes that determine how the system processes input images and generates digital ink:

1. **Vanilla Mode**: Direct conversion without text guidance
2. **Derender with Text (DT)**: Uses external OCR for text guidance
3. **Recognize and Derender (RD)**: Performs internal text recognition for guidance

Each mode represents a different approach to the offline-to-online handwriting conversion process, with varying trade-offs in terms of accuracy, speed, and external dependencies.

### Inference Modes Comparison

```mermaid
flowchart TD
    InputImage["Input Image"] --> VanillaMode["Vanilla Mode"]
    InputImage --> DTMode["Derender with Text Mode"]
    InputImage --> RDMode["Recognize and Derender Mode"]
    
    VanillaMode --> VanillaOutput["Digital Ink Output (no text guidance)"]
    
    InputImage --> OCR["Text Detection (OCR)"]
    OCR --> ExtractedText["Extracted Text"]
    ExtractedText --> DTMode
    DTMode --> DTOutput["Digital Ink Output (with OCR text guidance)"]
    
    RDMode --> InternalRecognition["Internal Text Recognition"]
    InternalRecognition --> RecognizedText["Recognized Text"]
    RecognizedText --> RDDerender["Derendering Process"]
    RDDerender --> RDOutput["Digital Ink Output (with internal text guidance)"]
```

Sources: [README.md:88-107]()(for dataset structure), [docs/dataset.md:71-75]() (for mode descriptions)

## Vanilla Mode

Vanilla Mode represents the most straightforward approach to derendering, where the model directly converts handwritten images to digital ink without using any text information for guidance.

### Vanilla Mode Process

```mermaid
flowchart LR
    subgraph "Vanilla Mode Flow"
        direction LR
        Input["Input Image"] --> Encoder["Vision Transformer (ViT)"]
        Encoder --> Decoder["mT5 Encoder-Decoder"]
        Decoder --> DigitalInk["Digital Ink Generation"]
        DigitalInk --> InkML["inkML Output"]
    end
```

### Characteristics

- **Text Guidance**: None
- **Dependencies**: No external OCR service required
- **Process**: Direct image-to-ink conversion
- **File Output Location**: `{model}_{dataset}_inkml/vanilla/` in the dataset structure

### When to Use

- When text recognition is not critical for the derendering process
- For simple handwriting samples with clear strokes
- When you don't have access to OCR services
- For prioritizing speed over accuracy in complex cases
- When processing images where text detection might be challenging

Sources: [README.md:88-107](), [docs/dataset.md:72-75]()

## Derender with Text (DT) Mode

The Derender with Text mode enhances the conversion process by using externally recognized text as guidance for the derendering process. This mode first performs text detection using OCR, then feeds the recognized text along with the image to guide the derendering.

### DT Mode Process

```mermaid
flowchart LR
    subgraph "Derender with Text Mode Flow"
        direction LR
        Input["Input Image"] --> OCR["Text Detection (OCR)"]
        OCR --> TextExtraction["Extracted Text"]
        
        Input --> Encoder["Vision Transformer (ViT)"]
        TextExtraction --> Encoder
        
        Encoder --> Decoder["mT5 Encoder-Decoder"]
        Decoder --> DigitalInk["Digital Ink Generation"]
        DigitalInk --> InkML["inkML Output"]
    end
    
    subgraph "OCR Options"
        direction TB
        docTR["docTR"]
        Tesseract["Tesseract OCR"]
        GCV["Google Cloud Vision API"]
    end
    
    OCR --- docTR
    OCR --- Tesseract
    OCR --- GCV
```

### Characteristics

- **Text Guidance**: External OCR
- **Dependencies**: Requires an OCR service:
  - Google Cloud Vision API (used in original implementation)
  - docTR (open-source alternative)
  - Tesseract OCR (open-source alternative)
- **Process**: OCR → Text Extraction → Guided Derendering
- **File Output Location**: `{model}_{dataset}_inkml/d+t/` in the dataset structure

### When to Use

- When high accuracy in stroke generation is required
- For complex handwriting with varying styles
- When OCR services are accessible
- For documents where text content is known to be recognizable
- When the handwriting quality might make direct derendering challenging

Sources: [README.md:76-78](), [docs/dataset.md:73]()

## Recognize and Derender (RD) Mode

The Recognize and Derender mode combines text recognition and derendering in a single integrated process. Unlike the DT mode, RD performs text recognition internally without relying on external OCR services.

### RD Mode Process

```mermaid
flowchart LR
    subgraph "Recognize and Derender Mode Flow"
        direction LR
        Input["Input Image"] --> Encoder["Vision Transformer (ViT)"]
        Encoder --> TextRecognition["Internal Text Recognition"]
        TextRecognition --> RecognizedText["Recognized Text"]
        
        Input --> Derender["Derendering with Text Guidance"]
        RecognizedText --> Derender
        
        Derender --> DigitalInk["Digital Ink Generation"]
        DigitalInk --> InkML["inkML Output"]
    end
```

### Characteristics

- **Text Guidance**: Internal recognition
- **Dependencies**: None external (self-contained)
- **Process**: Internal Recognition → Guided Derendering
- **File Output Location**: `{model}_{dataset}_inkml/r+d/` in the dataset structure

### When to Use

- When external OCR services are unavailable
- For consistent handwriting samples where internal recognition works well
- When you need a fully self-contained solution
- For applications requiring privacy (no external API calls)
- When speed and independence from external services are priorities

Sources: [README.md:88-107](), [docs/dataset.md:75]()

## Mode Selection Guide

The following table provides a comprehensive comparison of the three inference modes to help select the appropriate mode for specific use cases:

| Feature | Vanilla Mode | Derender with Text | Recognize and Derender |
|---------|-------------|-------------------|------------------------|
| **Text Guidance** | None | External OCR | Internal Recognition |
| **External Dependencies** | None | OCR service | None |
| **Accuracy for Complex Handwriting** | Lower | Higher | Medium |
| **Processing Speed** | Fastest | Slower (OCR step) | Medium |
| **API Calls Required** | No | Yes (if using Cloud Vision) | No |
| **Best Use Case** | Simple handwriting, quick results | Complex handwriting, highest accuracy | Balance of accuracy and independence |
| **Directory in Dataset** | `.../vanilla/` | `.../d+t/` | `.../r+d/` |

### Output Format

Regardless of the inference mode used, the output is always in the `inkML` format with appropriate annotation fields indicating which inference mode was used:

```mermaid
classDiagram
    class InkML {
        +annotation: application = "InkSight"
        +annotation: sourceDataset
        +annotation: inferenceMode
        +annotation: exampleId
        +annotation: textField?
        +trace(s): Stroke data
    }
    
    class InferenceMode {
        "Vanilla"
        "Derender with Text"
        "Recognize and Derender"
    }
    
    InkML --> InferenceMode: contains
```

The `textField` annotation will be present in the DT and RD modes, containing either the OCR-extracted text or internally recognized text, respectively.

Sources: [docs/dataset.md:45-70]()

## Implementation Details

When using the InkSight system, the inference mode is determined by the directory structure in the dataset:

```
├── <model>_<dataset>_inkml/
│   ├── d+t/                # Derender with Text mode
│   ├── vanilla/            # Vanilla mode
│   └── r+d/                # Recognize and Derender mode
```

Each mode operates on the same input images but produces different digital ink outputs based on its processing approach. These outputs are stored as `.inkml` files with the appropriate annotations indicating the inference mode used.

For practical examples of using these inference modes, refer to the example code in the [colab.ipynb](colab.ipynb) notebook, which demonstrates how to load and visualize samples generated with different modes.

Sources: [colab.ipynb:83-107](), [README.md:88-107]()

---

# Page: Example Usage

# Example Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [colab.ipynb](colab.ipynb)
- [test_inputs/page.jpg](test_inputs/page.jpg)
- [test_inputs/word.jpg](test_inputs/word.jpg)

</details>



This page provides practical examples for using InkSight to convert offline handwritten content (images) into digital ink format. It covers both word-level and full-page handwriting conversion workflows and explains the different inference modes available in the system.

For information about the overall system architecture, see [System Architecture](#3), and for details about different model variants, see [Model Variants](#3.1).

## Workflow Overview

Below is a diagram showing the typical workflow when using InkSight:

```mermaid
graph TD
    Input["Input Handwritten Image"] --> Preprocess["load_and_pad_img_dir()"]
    Preprocess --> SingleWord["Single Word?"]
    
    SingleWord -->|"Yes"| DirectInference["Direct Model Inference"]
    SingleWord -->|"No"| TextDetection["Text Detection"]
    
    TextDetection --> DocTR["docTR OCR Predictor"]
    TextDetection --> Tesseract["pytesseract.image_to_string()"]
    
    DocTR --> Regions["Detected Text Regions"]
    Tesseract --> OCRText["Extracted Text"]
    
    Regions --> ProcessRegions["Process Each Region"]
    ProcessRegions --> DirectInference
    
    DirectInference --> InferenceMode["Select Inference Mode"]
    
    InferenceMode -->|"inference_mode='vanilla'"| VanillaMode["Vanilla Mode"]
    InferenceMode -->|"text=ocr_text, inference_mode='d+t'"| DtMode["Derender with Text Mode"]
    InferenceMode -->|"inference_mode='r+d'"| RdMode["Recognize and Derender Mode"]
    
    VanillaMode --> ModelOutput["Model Output"]
    DtMode --> ModelOutput
    RdMode --> ModelOutput
    
    ModelOutput --> InkObject["ink = output['ink']"]
    RdMode --> RecognizedText["recognized_text = output['text']"]
    
    InkObject --> Visualization["Visualization"]
    
    Visualization --> PlotInk["plot_ink()"]
    Visualization --> PlotGif["plot_ink_to_gif()"]
```

Sources: [colab.ipynb:36-100](), [README.md:50-75]()

## Basic Model Usage

### Loading the Model

The InkSight model can be loaded using TensorFlow's saved_model API:

```python
import tensorflow as tf

# Load the Small-p model
model = tf.saved_model.load("path/to/small-p-model")
```

### Basic Inference Pipeline

The basic inference pipeline consists of:
1. Loading and preprocessing the input image
2. Running the model inference
3. Processing the output (digital ink)

```python
from utils.io import load_and_pad_img_dir

# Load and preprocess the image
img = load_and_pad_img_dir("path/to/image.jpg")

# Run inference
output = model(tf.convert_to_tensor([img]))
ink = output["ink"]
```

Sources: [colab.ipynb:118-137](), [colab.ipynb:320-347]()

## Word-Level vs. Full-Page Conversion

### Word-Level Conversion

For single words or short phrases, the model can be applied directly:

```python
# Process a single word image
word_img = load_and_pad_img_dir("test_inputs/word.jpg")
output = model(tf.convert_to_tensor([word_img]))
word_ink = output["ink"]
```

Sources: [colab.ipynb:320-347](), [test_inputs/word.jpg:1-52]()

### Full-Page Conversion

For full pages, you need to detect text regions first, then process each region:

```python
# Using docTR for text detection
from doctr.models import ocr_predictor

# Load the text detection model
detector = ocr_predictor(det_arch='db_resnet50', reco_arch='crnn_vgg16_bn', pretrained=True)

# Detect text regions in the full page
result = detector([full_page_img])
regions = result.result[0].regions

# Process each region
all_inks = []
for region in regions:
    box = region.bbox
    region_img = full_page_img.crop(box).resize((224, 224))
    output = model(tf.convert_to_tensor([region_img]))
    all_inks.append(output["ink"])
```

Sources: [colab.ipynb:36-100](), [README.md:76-76]()

## Core Data Structures

Understanding the core data structures is essential for working with InkSight:

```mermaid
classDiagram
    class Ink {
        +strokes: List[Stroke]
        +__init__(list_of_strokes=None)
        +__len__()
        +__getitem__(index)
    }
    
    class Stroke {
        +x: List[float]
        +y: List[float]
        +__init__(list_of_coordinates=None)
        +__len__()
        +__getitem__(index)
    }
    
    class inkml_to_ink {
        <<function>>
        +inkml_file: str
        +return: Ink
    }
    
    class plot_ink {
        <<function>>
        +ink: Ink
        +ax: matplotlib.axes
        +lw: float
        +input_image: PIL.Image
        +with_path: bool
        +path_color: str
    }
    
    class plot_ink_to_gif {
        <<function>>
        +ink: Ink
        +output_filename: str
        +lw: float
        +input_image: PIL.Image
        +path_color: str
        +fps: int
    }
    
    Ink "1" o-- "*" Stroke : contains
    inkml_to_ink ..> Ink : creates
    plot_ink ..> Ink : uses
    plot_ink_to_gif ..> Ink : uses
```

Sources: [colab.ipynb:300-316](), [colab.ipynb:507-533](), [colab.ipynb:193-229](), [colab.ipynb:452-503]()

## Using Different Inference Modes

InkSight supports three inference modes, each with different characteristics and use cases:

### Inference Mode Comparison

| Mode | Flag | Description | Use Case |
|------|------|-------------|----------|
| Vanilla | `inference_mode="vanilla"` | Direct conversion without text guidance | When stroke fidelity is more important than text accuracy |
| Derender with Text | `inference_mode="d+t"`, `text=ocr_text` | Uses OCR text for guidance | When reliable OCR text is available |
| Recognize and Derender | `inference_mode="r+d"` | Recognizes text internally, then uses it for guidance | Best balance of text accuracy and stroke fidelity |

Sources: [README.md:50-70](), [colab.ipynb:36-100]()

### Vanilla Mode Example

```python
# Vanilla mode (direct derendering)
output = model(tf.convert_to_tensor([img]), inference_mode="vanilla")
ink = output["ink"]
```

### Derender with Text Mode Example

```python
# Get text using OCR
import pytesseract
text = pytesseract.image_to_string(img)

# Derender with Text mode
output = model(
    tf.convert_to_tensor([img]),
    text=text,
    inference_mode="d+t"
)
ink = output["ink"]
```

### Recognize and Derender Mode Example

```python
# Recognize and Derender mode
output = model(tf.convert_to_tensor([img]), inference_mode="r+d")
ink = output["ink"]
recognized_text = output["text"]  # The text recognized by the model
```

Sources: [README.md:50-70](), [colab.ipynb:36-100]()

## Working with Digital Ink

### Accessing Ink Data

The `Ink` and `Stroke` classes provide an interface for working with digital ink:

```python
from utils.ink import Ink, Stroke

# Create a stroke manually
stroke = Stroke([(10, 20), (15, 25), (20, 30)])

# Create an ink with multiple strokes
ink = Ink([stroke, Stroke([(30, 40), (35, 45)])])

# Access stroke data
for i, stroke in enumerate(ink.strokes):
    print(f"Stroke {i} has {len(stroke)} points")
    for j in range(len(stroke)):
        x, y = stroke[j]
        print(f"Point {j}: ({x}, {y})")
```

Sources: [colab.ipynb:300-316](), [colab.ipynb:507-533]()

### Visualizing Ink

InkSight provides utilities for visualizing digital ink:

```python
from utils.visualize import plot_ink, plot_ink_to_gif
import matplotlib.pyplot as plt

# Static visualization
fig, ax = plt.subplots(figsize=(8, 8))
plot_ink(ink, ax, input_image=img)
plt.show()

# Animated visualization
plot_ink_to_gif(ink, "output.gif", input_image=img, fps=30)
```

Sources: [colab.ipynb:193-229](), [colab.ipynb:452-503]()

## I/O Operations

### Working with inkML Files

```python
from utils.io import inkml_to_ink, parse_inkml_annotations

# Load inkML file to Ink object
ink = inkml_to_ink("path/to/file.inkml")

# Parse annotations from inkML file
annotations = parse_inkml_annotations("path/to/file.inkml")
```

Sources: [colab.ipynb:329-347](), [colab.ipynb:535-567]()

### Image Preprocessing

```python
from utils.io import load_and_pad_img_dir

# Load and preprocess an image
img = load_and_pad_img_dir("path/to/image.jpg")
```

Sources: [colab.ipynb:171-190](), [colab.ipynb:401-420]()

## Text Detection Options

InkSight supports multiple text detection methods for full-page conversion:

### docTR

```python
from doctr.models import ocr_predictor

detector = ocr_predictor(det_arch='db_resnet50', reco_arch='crnn_vgg16_bn', pretrained=True)
result = detector([img])
regions = result.result[0].regions
```

### Tesseract OCR

```python
import pytesseract
from PIL import Image

img = Image.open("path/to/image.jpg")
text = pytesseract.image_to_string(img)
```

Sources: [README.md:76-76]()

## Complete Example Workflow

Here's a complete example demonstrating how to process a handwritten image using all three inference modes:

```python
# Import necessary libraries
import tensorflow as tf
from utils.ink import Ink, Stroke
from utils.io import load_and_pad_img_dir
from utils.visualize import plot_ink, plot_ink_to_gif
import matplotlib.pyplot as plt

# Load the model
model = tf.saved_model.load("path/to/small-p-model")

# Load and preprocess the image
img = load_and_pad_img_dir("test_inputs/word.jpg")

# 1. Vanilla mode
vanilla_output = model(tf.convert_to_tensor([img]), inference_mode="vanilla")
vanilla_ink = vanilla_output["ink"]

# 2. Derender with Text mode
import pytesseract
text = pytesseract.image_to_string(img)
d_t_output = model(tf.convert_to_tensor([img]), text=text, inference_mode="d+t")
d_t_ink = d_t_output["ink"]

# 3. Recognize and Derender mode
r_d_output = model(tf.convert_to_tensor([img]), inference_mode="r+d")
r_d_ink = r_d_output["ink"]
r_d_text = r_d_output["text"]

# Visualize the results
fig, axes = plt.subplots(1, 3, figsize=(18, 6))
plot_ink(vanilla_ink, axes[0], input_image=img)
axes[0].set_title("Vanilla Mode")

plot_ink(d_t_ink, axes[1], input_image=img)
axes[1].set_title("Derender with Text Mode")

plot_ink(r_d_ink, axes[2], input_image=img)
axes[2].set_title("Recognize and Derender Mode")

plt.tight_layout()
plt.show()

# Generate animated visualizations
plot_ink_to_gif(vanilla_ink, "vanilla_output.gif", input_image=img)
plot_ink_to_gif(d_t_ink, "d_t_output.gif", input_image=img)
plot_ink_to_gif(r_d_ink, "r_d_output.gif", input_image=img)
```

Sources: [colab.ipynb:1-100](), [test_inputs/word.jpg:1-52]()

## Working with the Dataset

InkSight includes a dataset with sample inputs and model outputs. The structure is:

```
├── IMGUR5k
│   └── images_sample
│       ├── 0rMi6_45.png
│       ├── 0wxvqTL_23.png
│       ├── ...
├── large-i_IMGUR5K_inkml
│   └── d+t
│   └── vanilla
│   └── r+d
├── small-i_IMGUR5K_inkml
│   └── d+t
│   └── vanilla
│   └── r+d
└── small-p_IMGUR5K_inkml
│   └── d+t
│   └── vanilla
│   └── r+d
```

To visualize outputs from the dataset:

```python
from utils.io import inkml_to_ink, load_and_pad_img_dir
from utils.visualize import plot_ink
import matplotlib.pyplot as plt

# Load an input image
img = load_and_pad_img_dir("IMGUR5k/images_sample/0rMi6_45.png")

# Load the inkML files for different inference modes
vanilla_ink = inkml_to_ink("small-p_IMGUR5K_inkml/vanilla/0rMi6_45.inkml")
d_t_ink = inkml_to_ink("small-p_IMGUR5K_inkml/d+t/0rMi6_45.inkml")
r_d_ink = inkml_to_ink("small-p_IMGUR5K_inkml/r+d/0rMi6_45.inkml")

# Visualize the results
fig, axes = plt.subplots(1, 4, figsize=(20, 5))
axes[0].imshow(img)
axes[0].set_title("Original Image")

plot_ink(vanilla_ink, axes[1], input_image=img)
axes[1].set_title("Vanilla Mode")

plot_ink(d_t_ink, axes[2], input_image=img)
axes[2].set_title("Derender with Text Mode")

plot_ink(r_d_ink, axes[3], input_image=img)
axes[3].set_title("Recognize and Derender Mode")

plt.tight_layout()
plt.show()
```

Sources: [colab.ipynb:76-107]()

---

# Page: Dataset

# Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dataset.md](docs/dataset.md)
- [visualize_dataset.py](visualize_dataset.py)

</details>



This page documents the InkSight dataset, its structure, content, and how to access and use it. The dataset provides digital ink outputs generated by the InkSight models for handwriting conversion. For information about dataset visualization tools, see [Dataset Visualization](#5.1).

## Overview

The InkSight dataset consists of model outputs from three variants (Small-p, Small-i, Large-i) applied to three public handwriting datasets:

- [IMGUR5K](https://github.com/facebookresearch/IMGUR5K-Handwriting-Dataset) - A dataset of handwritten text images from Imgur
- [IAM](https://fki.tic.heia-fr.ch/databases/iam-handwriting-database) - A collection of handwritten English text
- [HierText](https://github.com/google-research-datasets/hiertext) - A hierarchical text dataset with text regions and lines

Each sample in the dataset includes:

1. The original input handwritten image
2. Generated digital ink in the standard `.inkml` format
3. Results from three different inference modes

The dataset is publicly available and can be used for research or application development related to handwriting digitization.

Sources: [docs/dataset.md:6-19]()

## Dataset Access

The complete dataset is hosted on Hugging Face and can be downloaded using:

```bash
git clone https://huggingface.co/datasets/Derendering/InkSight-Derenderings
```

This will download the entire dataset to your local machine. By default, the visualization script expects the dataset to be in `./InkSight-Derenderings`.

Sources: [docs/dataset.md:21-27](), [visualize_dataset.py:77-78]()

## Dataset Structure

The dataset follows a hierarchical organization based on source dataset, model variant, and inference mode.

### Hierarchical Organization

```mermaid
graph TD
    subgraph "InkSight Dataset Structure"
        DS["Dataset Root"]
        DS --> IMGUR["IMGUR5K"]
        DS --> IAM["IAM"]
        DS --> HierText["HierText"]
        
        IMGUR --> IMGURimages["images_sample/"]
        IMGUR --> IMGURsmp["small-p_imgur5k_inkml/"]
        IMGUR --> IMGURsmi["small-i_imgur5k_inkml/"]
        IMGUR --> IMGURlgi["large-i_imgur5k_inkml/"]
        
        IMGURsmp --> IMGURsmpDT["d+t/"]
        IMGURsmp --> IMGURsmpV["vanilla/"]
        IMGURsmp --> IMGURsmpRD["r+d/"]
        
        IMGURimages --> img1["exampleId.png"]
        IMGURsmpDT --> ink1["exampleId.inkml"]
    end
```

The dataset is organized as follows:
- Top level: Source dataset (IMGUR5K, IAM, HierText)
- Each dataset contains:
  - `images_sample/` - Directory with original input images
  - Model output directories (e.g., `small-p_imgur5k_inkml/`)
- Each model output directory contains:
  - `d+t/` - Results from Derender with Text mode
  - `vanilla/` - Results from Vanilla mode
  - `r+d/` - Results from Recognize and Derender mode

The file naming convention uses a unique example ID that remains consistent across all representations of the same content, allowing for easy cross-referencing.

Sources: [docs/dataset.md:30-43](), [visualize_dataset.py:19-20]()

### File Format and Content

The digital ink traces are stored in `.inkml` format, which is an XML-based standard for representing digital ink data. Each `.inkml` file contains:

1. **Stroke data**: X and Y coordinates representing the handwriting strokes
2. **Annotations**: Metadata about the sample

The annotation fields include:

| Field | Example Value | Description |
|-------|---------------|-------------|
| application | "InkSight" | Model/system that generated the ink |
| sourceDataset | "HierText", "IMGUR5K", or "IAM" | Original dataset source |
| inferenceMode | "Derender with Text", "Vanilla", or "Recognize and Derender" | Model inference mode used |
| exampleId | "0d44ea16f816055c_76" | Unique identifier matching the source dataset |
| textField | "Hello World" | Text content (from OCR or recognition) |

These annotations provide valuable context about how each digital ink sample was generated and the source material from which it was derived.

Sources: [docs/dataset.md:45-70]()

## Inference Modes

The dataset contains outputs from three different inference modes, each representing a different approach to the offline-to-online handwriting conversion task:

```mermaid
flowchart LR
    subgraph "InkSight Inference Modes"
        direction TB
        img["Input Image"]
        
        img --> vanilla["Vanilla Mode"]
        img --> dt["Derender with Text (d+t)"]
        img --> rd["Recognize and Derender (r+d)"]
        
        ocr["OCR via Google Cloud Vision API"] --> dt
        rd --> rdtext["Internal Text Recognition"]
        rdtext --> rd
        
        vanilla --> vout["Digital Ink without Text Guidance"]
        dt --> dtout["Digital Ink with OCR Text Guidance"]
        rd --> rdout["Digital Ink with Internal Recognition"]
    end
```

1. **d+t (Derender with Text)**: Uses external OCR (Google Cloud Vision API) to recognize text in the image before derendering, providing text guidance to the model. The recognized text is stored in the `textField` annotation.

2. **vanilla**: Performs direct derendering without any text guidance. This mode relies solely on the visual information in the image to generate digital ink.

3. **r+d (Recognize and Derender)**: A combined approach where the model first recognizes the text in the image and then uses this recognized text to guide the derendering process. The recognized text is stored in the `textField` annotation.

These three modes demonstrate different levels of text awareness in the conversion process, offering options for scenarios with and without available text recognition.

Sources: [docs/dataset.md:71-75](), [visualize_dataset.py:33-34]()

## Dataset Integration with Code

The dataset is designed to work seamlessly with the InkSight utilities for visualization and processing. Here's how the dataset integrates with the codebase:

```mermaid
flowchart TD
    subgraph "Dataset Integration with Code"
        Dataset["InkSight Dataset"]
        visScript["visualize_dataset.py"]
        utilsIO["utils.io Module"]
        utilsVis["utils.visualize Module"]
        
        Dataset -- "Input Images" --> visScript
        Dataset -- "InkML Files" --> visScript
        
        visScript -- "load_and_pad_img_dir()" --> utilsIO
        visScript -- "inkml_to_ink()" --> utilsIO
        visScript -- "parse_inkml_annotations()" --> utilsIO
        
        utilsIO -- "returns Ink object" --> visScript
        utilsIO -- "returns annotations dict" --> visScript
        
        visScript -- "plot_ink()" --> utilsVis
    end
```

The visualization script (`visualize_dataset.py`) serves as a bridge between the dataset and the utility modules, using several key functions:

- `load_and_pad_img_dir()`: Loads original input images
- `inkml_to_ink()`: Parses inkML files into the internal `Ink` representation
- `parse_inkml_annotations()`: Extracts metadata from inkML files
- `plot_ink()`: Visualizes the ink strokes, optionally overlaid on the original image

This integration allows for easy exploration and comparison of different models and inference modes on the same input data.

Sources: [visualize_dataset.py:5-6](), [visualize_dataset.py:41-59]()

## Using the Dataset

To explore and visualize samples from the dataset, you can use the provided visualization script:

```bash
# Show 3 samples from HierText dataset using Small-i model
python visualize_dataset.py --dataset HierText --num_samples 3 --model Small-i
```

The script accepts the following parameters:

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `--dataset` | Dataset to visualize | "HierText" | "IMGUR5K", "IAM", "HierText" |
| `--num_samples` | Number of samples to display | 3 | Any positive integer |
| `--model` | Model variant to use | "Small-i" | "Small-i", "Large-i", "Small-p" |
| `--data_dir` | Base directory containing the data | "./InkSight-Derenderings" | Path to dataset |

When executed, the script randomly selects samples from the specified dataset and model, then displays:
1. The original input image
2. The digital ink output from each inference mode
3. For `d+t` and `r+d` modes, the text used for guidance

This visualization provides a quick way to assess the quality and characteristics of the different model variants and inference modes.

Sources: [docs/dataset.md:77-84](), [visualize_dataset.py:67-85]()

## Research Usage and Citation

If you use the InkSight dataset in your research, please cite:

```bibtex
@article{mitrevski2024inksight,
  title={InkSight: Offline-to-Online Handwriting Conversion by Learning to Read and Write},
  author={Mitrevski, Blagoj and Rak, Arina and Schnitzler, Julian and Li, Chengkun and Maksai, Andrii and Berent, Jesse and Musat, Claudiu},
  journal={arXiv preprint arXiv:2402.05804},
  year={2024}
}
```

Sources: [docs/dataset.md:86-97]()

---

# Page: Dataset Visualization

# Dataset Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dataset.md](docs/dataset.md)
- [utils/visualize.py](utils/visualize.py)
- [visualize_dataset.py](visualize_dataset.py)

</details>



This page explains how to visualize and explore the InkSight dataset using the provided tools. These tools allow you to examine the original handwritten images alongside the generated digital ink outputs from different model variants and inference modes.

## Purpose

The InkSight dataset visualization capabilities serve multiple purposes:

1. Exploring dataset samples to understand input-output relationships
2. Comparing different inference modes (Vanilla, Derender with Text, Recognize and Derender)
3. Evaluating model outputs visually
4. Creating visual assets for analysis and documentation

For information about the overall dataset structure and format, see [Dataset](#5).

## Visualization Tools Overview

InkSight provides two main types of visualization tools:

1. **Static Visualization**: Renders ink strokes as colored static images
2. **Animated Visualization**: Creates GIF animations showing stroke sequence

```mermaid
flowchart TD
    subgraph "Dataset Visualization System"
        D["Dataset Samples"]
        V["visualize_dataset.py"]
        U["utils.visualize Module"]
        O["Visualization Output"]
    end

    D -->|"Input Image & inkML"| V
    V -->|"Calls"| U
    U -->|"Renders"| O

    subgraph "Visualization Types"
        O1["Static Images"]
        O2["Animated GIFs"]
    end

    O --> O1
    O --> O2
    
    subgraph "Utility Functions"
        U1["plot_ink()"]
        U2["plot_ink_to_gif()"] 
    end
    
    U --> U1
    U --> U2
```

Sources: [utils/visualize.py:12-49](), [utils/visualize.py:51-108](), [visualize_dataset.py:9-65]()

## The `visualize_dataset.py` Script

The primary tool for exploring the dataset is the `visualize_dataset.py` script. This command-line utility loads samples from the dataset and renders them with their corresponding digital ink outputs.

### Command-Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--dataset` | str | "HierText" | Dataset to visualize ("IMGUR5K", "IAM", "HierText") |
| `--num_samples` | int | 3 | Number of random samples to visualize |
| `--model` | str | "Small-i" | Model variant to use ("Small-i", "Large-i", "Small-p") |
| `--data_dir` | str | "./InkSight-Derenderings" | Base directory containing the data |

Sources: [visualize_dataset.py:67-84]()

### Data Flow in Visualization Process

```mermaid
flowchart TD
    A["Input Arguments"] --> B["visualize_samples()"]
    B -->|"Builds paths"| C["Dataset & Model Paths"]
    C -->|"Selects"| D["Random Samples"]
    
    subgraph "For Each Sample"
        E["Load Input Image"] -->|"load_and_pad_img_dir()"| F["Padded Image"]
        G["Load inkML Files"] -->|"inkml_to_ink()"| H["Ink Objects"]
        I["Extract Text"] -->|"parse_inkml_annotations()"| J["Text Field Data"]
        
        F --> K["Plot Visualization"]
        H --> K
        J --> K
    end
    
    D --> E
    D --> G
    D --> I
    
    K -->|"Displays"| L["Matplotlib Figure"]
```

Sources: [visualize_dataset.py:9-65]()

## Visualization Components

### 1. Static Ink Visualization

The `plot_ink()` function renders ink strokes with rainbow coloring, optionally overlaid on the original image. Each stroke is colored differently, with a gradient effect to indicate stroke direction.

Key parameters:
- `ink`: Ink object containing strokes to visualize
- `ax`: Matplotlib axis to plot on
- `lw`: Line width (default: 1.8)
- `input_image`: Optional background image
- `with_path`: Whether to show stroke outlines (default: True)
- `path_color`: Color of stroke outline (default: "white")

Example usage in the visualization script:

```python
plot_ink(ink, ax, input_image=img, lw=1.8)
```

Sources: [utils/visualize.py:12-49](), [visualize_dataset.py:56]()

### 2. Animated Ink Visualization

The `plot_ink_to_gif()` function creates an animated GIF showing the stroke sequence, which helps visualize the temporal aspect of handwriting.

Key parameters:
- `ink`: Ink object to animate
- `output_filename`: Path for the output GIF file
- `lw`: Line width (default: 1.8)
- `input_image`: Optional background image
- `path_color`: Color of stroke outline (default: "white")
- `fps`: Frames per second (default: 30)

Sources: [utils/visualize.py:51-108]()

## Visualization Output Structure

When running the visualization script, it creates a figure with multiple panels:

```mermaid
graph LR
    subgraph "Visualization Output Layout"
        A["Input Image"] --- B["d+t Mode Output"]
        B --- C["r+d Mode Output"]
        C --- D["vanilla Mode Output"]
    end

    subgraph "Labels"
        B1["OCR Input: TEXT"]
        C1["Recognized: TEXT"] 
        D1["Vanilla"]
    end

    B --> B1
    C --> C1
    D --> D1
```

Sources: [visualize_dataset.py:38-61]()

## How to Visualize Dataset Samples

### Basic Usage

To visualize 3 random samples from the HierText dataset using the Small-i model:

```bash
python visualize_dataset.py --dataset HierText --num_samples 3 --model Small-i
```

### Custom Data Directory

If your dataset is in a custom location:

```bash
python visualize_dataset.py --dataset IMGUR5K --num_samples 5 --model Large-i --data_dir /path/to/data
```

Sources: [visualize_dataset.py:84](), [docs/dataset.md:82-83]()

## Implementation Details

### Ink Rendering Process

```mermaid
flowchart TD
    A["Ink Object"] --> B["Extract Strokes"]
    B --> C["For Each Stroke"]
    
    subgraph "Stroke Processing"
        D["Extract x,y Coordinates"] --> E["Create Line Segments"]
        E --> F["Apply Rainbow Coloring"]
        F --> G["Create LineCollection"]
        G --> H["Apply Path Effects"]
    end
    
    C --> D
    H --> I["Add to Matplotlib Axis"]
    I --> J["Set Display Bounds"]
    J --> K["Invert Y-Axis"]
```

Sources: [utils/visualize.py:12-49]()

### Animation Creation Process

```mermaid
flowchart TD
    A["Ink Object"] --> B["Extract Strokes"]
    B --> C["Convert to Segments"]
    C --> D["Create Animation Function"]
    
    subgraph "Animation Update Function"
        E["Track Current Frame"] --> F["Find Current Segment"]
        F --> G["Apply Coloring"]
        G --> H["Create LineCollection"]
        H --> I["Add to Plot"]
    end
    
    D --> E
    I --> J["Create FuncAnimation"]
    J --> K["Save as GIF"]
```

Sources: [utils/visualize.py:51-108]()

## Integrating Visualization in Your Own Projects

You can incorporate the visualization utilities into your own Python scripts:

```python
from utils.io import inkml_to_ink, load_and_pad_img_dir
from utils.visualize import plot_ink, plot_ink_to_gif
import matplotlib.pyplot as plt

# Create a figure
fig, ax = plt.subplots(figsize=(6, 6))

# Load data
ink = inkml_to_ink("path/to/sample.inkml")
img = load_and_pad_img_dir("path/to/image.png")

# Static visualization
plot_ink(ink, ax, input_image=img)
plt.show()

# Animated visualization
plot_ink_to_gif(ink, "output.gif", input_image=img)
```

Sources: [utils/visualize.py:12-49](), [utils/visualize.py:51-108]()

## Common Use Cases

### Comparing Inference Modes

The visualization script is particularly useful for comparing the outputs of different inference modes:

1. **d+t (Derender with Text)**: Shows ink with OCR-detected text as guidance
2. **r+d (Recognize and Derender)**: Shows ink with model-recognized text
3. **vanilla**: Shows ink without text guidance

This comparison helps understand how text guidance affects the quality of the generated digital ink.

Sources: [visualize_dataset.py:33-61](), [docs/dataset.md:71-75]()

### Evaluating Model Variants

By changing the `--model` parameter, you can compare outputs from different model variants:

1. **Small-p**: Smallest model variant
2. **Small-i**: Intermediate model variant
3. **Large-i**: Largest and most capable model variant

Sources: [visualize_dataset.py:73-75](), [docs/dataset.md:8]()

## Conclusion

The dataset visualization tools in InkSight provide powerful capabilities for exploring and understanding the relationship between handwritten images and their digital ink representations. These tools are essential for evaluating model performance, comparing different inference modes, and gaining insights into the offline-to-online handwriting conversion process.

---

# Page: Core Utilities

# Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/__init__.py](utils/__init__.py)
- [utils/ink.py](utils/ink.py)
- [utils/io.py](utils/io.py)
- [utils/visualize.py](utils/visualize.py)

</details>



The Core Utilities module is the foundation of the InkSight system, providing essential data structures and helper functions that support the conversion of offline handwriting to digital ink. This page gives an overview of the utilities package and its components. For detailed information about specific components, see the child pages: [Ink Data Structure](#6.1), [I/O Utilities](#6.2), and [Visualization Tools](#6.3).

## Module Structure

The utilities module is organized into three main components, each handling a specific aspect of the InkSight workflow:

```mermaid
graph TD
    subgraph "utils Package"
        Utils["utils/__init__.py"]
        Ink["utils/ink.py"]
        IO["utils/io.py"]
        Visualize["utils/visualize.py"]
    end

    Utils -->|"exports"| InkClasses["Stroke, Ink classes"]
    Utils -->|"exports"| IOFunctions["inkml_to_ink, parse_inkml_annotations, load_and_pad_img_dir"]
    Utils -->|"exports"| VisualizeFunctions["plot_ink, plot_ink_to_gif"]

    Ink -->|"defines"| InkClasses
    IO -->|"defines"| IOFunctions
    Visualize -->|"defines"| VisualizeFunctions

    InkClasses -->|"used by"| IOFunctions
    InkClasses -->|"used by"| VisualizeFunctions
```

Sources: [utils/__init__.py:1-13]()

## Key Components

### Data Structures

The module provides two primary data structures to represent handwritten content:

- `Stroke`: Represents a single continuous stroke with x,y coordinates
- `Ink`: Container class that holds multiple strokes comprising handwritten content

```mermaid
classDiagram
    class Stroke {
        +x: List[float]
        +y: List[float]
        +__init__(list_of_coordinates)
        +__len__()
        +__getitem__(index)
    }
    
    class Ink {
        +strokes: List[Stroke]
        +__init__(list_of_strokes)
        +__len__()
        +__getitem__(index)
    }
    
    Ink "1" o-- "*" Stroke : contains
```

Sources: [utils/ink.py:1-42]()

### I/O Functions

The I/O utilities handle the loading, parsing, and conversion of various file formats:

- `inkml_to_ink`: Converts InkML files to the `Ink` data structure
- `parse_inkml_annotations`: Extracts annotation metadata from InkML files
- `load_and_pad_img_dir`: Loads and pads images to a consistent size while maintaining aspect ratio

Sources: [utils/io.py:1-72]()

### Visualization Tools

The visualization utilities enable both static and animated rendering of ink data:

- `plot_ink`: Creates a static visualization of ink strokes with rainbow coloring
- `plot_ink_to_gif`: Generates an animated GIF showing the stroke sequence over time

Sources: [utils/visualize.py:1-108]()

## Utility Workflow and Data Flow

The following diagram illustrates how the various utilities work together in a typical InkSight workflow:

```mermaid
flowchart LR
    subgraph "Input"
        InkML["InkML File"]
        Image["Handwritten Image"]
    end

    subgraph "Processing"
        inkml_to_ink["inkml_to_ink()"]
        parse_inkml_annotations["parse_inkml_annotations()"]
        load_and_pad_img_dir["load_and_pad_img_dir()"]
    end

    subgraph "Data Structures"
        Stroke["Stroke Class"]
        Ink["Ink Class"]
    end

    subgraph "Visualization"
        plot_ink["plot_ink()"]
        plot_ink_to_gif["plot_ink_to_gif()"]
    end

    subgraph "Output"
        Static["Static Visualization"]
        Animated["Animated GIF"]
    end

    InkML --> inkml_to_ink
    InkML --> parse_inkml_annotations
    Image --> load_and_pad_img_dir

    inkml_to_ink --> Ink
    Ink --> plot_ink
    Ink --> plot_ink_to_gif
    load_and_pad_img_dir --> plot_ink
    load_and_pad_img_dir --> plot_ink_to_gif

    plot_ink --> Static
    plot_ink_to_gif --> Animated
```

Sources: [utils/__init__.py:1-13](), [utils/ink.py:1-42](), [utils/io.py:1-72](), [utils/visualize.py:1-108]()

## Integration with the InkSight System

The Core Utilities serve as the foundation for manipulating and visualizing digital ink in the InkSight system. Here's how they integrate with the broader system architecture:

```mermaid
flowchart TD
    subgraph "InkSight System"
        TextDetection["Text Detection"]
        InkSightModel["InkSight Model"]
        DigitalInk["Digital Ink"]
    end

    subgraph "utils.io"
        load_and_pad_img_dir["load_and_pad_img_dir()"]
        inkml_to_ink["inkml_to_ink()"]
        parse_annotations["parse_inkml_annotations()"]
    end

    subgraph "utils.ink"
        Stroke["Stroke Class"]
        Ink["Ink Class"]
    end

    subgraph "utils.visualize"
        plot_ink["plot_ink()"]
        plot_ink_to_gif["plot_ink_to_gif()"]
    end

    TextDetection --> InkSightModel
    InkSightModel --> DigitalInk

    load_and_pad_img_dir -.->|"Preprocesses"| TextDetection
    DigitalInk -.->|"Represented by"| Ink
    Ink -.->|"Contains"| Stroke
    Ink -->|"Visualized by"| plot_ink
    Ink -->|"Animated by"| plot_ink_to_gif
    inkml_to_ink -.->|"Loads"| DigitalInk
    parse_annotations -.->|"Extracts metadata"| DigitalInk
```

Sources: [utils/__init__.py:1-13](), [utils/ink.py:1-42](), [utils/io.py:1-72](), [utils/visualize.py:1-108]()

## Usage Example

Here's a simplified example of how these utilities work together in practice:

```python
from utils import inkml_to_ink, load_and_pad_img_dir, plot_ink, plot_ink_to_gif

# Load ink data from InkML file
ink = inkml_to_ink('path/to/file.inkml')

# Load and preprocess the corresponding image
image = load_and_pad_img_dir('path/to/image.jpg')

# Create static visualization
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(4, 4))
plot_ink(ink, ax, input_image=image)
plt.savefig('static_visualization.png')

# Create animated visualization
plot_ink_to_gif(ink, 'animation.gif', input_image=image)
```

## Core Utility Functions and Parameters

The following table summarizes the key functions provided by the utilities module:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `inkml_to_ink(inkml_file)` | Convert InkML file to Ink object | `inkml_file`: Path to InkML file |
| `parse_inkml_annotations(inkml_file)` | Extract annotations from InkML file | `inkml_file`: Path to InkML file |
| `load_and_pad_img_dir(file_dir, im_size)` | Load and pad image to square format | `file_dir`: Path to image, `im_size`: Target size (default: 224) |
| `plot_ink(ink, ax, lw, input_image, with_path, path_color, N)` | Render ink strokes | `ink`: Ink object, `ax`: Matplotlib axis, `input_image`: Optional background |
| `plot_ink_to_gif(ink, output_filename, lw, input_image, path_color, fps, N)` | Create animated GIF of strokes | `ink`: Ink object, `output_filename`: Output path, `fps`: Frames per second |

Sources: [utils/__init__.py:1-13](), [utils/io.py:1-72](), [utils/visualize.py:1-108]()

## Summary

The Core Utilities module provides the essential building blocks for the InkSight system:

1. **Data Structures** (`utils.ink`): Classes for representing digital ink
2. **I/O Functions** (`utils.io`): Tools for loading and converting between formats
3. **Visualization Tools** (`utils.visualize`): Functions for static and animated visualization

These utilities work together to support the various components of the InkSight system, from data loading to visualization, forming the foundation upon which the higher-level functionality is built.

For more detailed information about each component, refer to the dedicated pages on [Ink Data Structure](#6.1), [I/O Utilities](#6.2), and [Visualization Tools](#6.3).

---

# Page: Ink Data Structure

# Ink Data Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/__init__.py](utils/__init__.py)
- [utils/ink.py](utils/ink.py)

</details>



This page documents the core data structure used in InkSight to represent handwritten digital ink. The Ink Data Structure provides a programmatic representation of handwriting as a collection of strokes, where each stroke consists of a series of x,y coordinates. For information about loading and saving ink data, see [I/O Utilities](#6.2), and for visualizing ink, see [Visualization Tools](#6.3).

## Overview

InkSight uses a straightforward object-oriented approach to represent digital ink. The structure consists of two primary classes: `Stroke` and `Ink`. These classes form the foundation for handling all handwritten content throughout the system.

```mermaid
classDiagram
    direction LR
    class Ink {
        +strokes: List[Stroke]
        +__len__(): int
        +__getitem__(index): Stroke
    }
    
    class Stroke {
        +x: List[float]
        +y: List[float]
        +__len__(): int
        +__getitem__(index): Tuple[float, float]
    }
    
    Ink "1" o-- "*" Stroke : contains
```

Sources: [utils/ink.py:1-42]()

## Stroke Class

The `Stroke` class represents a single continuous pen stroke in handwriting. Each stroke is modeled as a series of x,y coordinate points that trace the path of the pen.

### Properties

- `x`: List of x-coordinates for each point in the stroke
- `y`: List of y-coordinates for each point in the stroke

### Methods

- `__len__()`: Returns the number of points in the stroke
- `__getitem__(index)`: Returns the (x,y) coordinate pair at the specified index

### Initialization

A stroke can be initialized empty or with a list of coordinate pairs:

```python
# Empty stroke
stroke = Stroke()

# Stroke with coordinates
stroke = Stroke([(10, 20), (15, 25), (20, 30)])
```

Sources: [utils/ink.py:1-21]()

## Ink Class

The `Ink` class acts as a container for multiple `Stroke` objects that collectively represent a complete handwritten input, such as a word, sentence, or paragraph.

### Properties

- `strokes`: List of `Stroke` objects

### Methods

- `__len__()`: Returns the number of strokes in the ink
- `__getitem__(index)`: Returns the stroke at the specified index

### Initialization

An `Ink` object can be initialized empty or with a list of `Stroke` objects:

```python
# Empty ink
ink = Ink()

# Ink with strokes
ink = Ink([stroke1, stroke2, stroke3])
```

Sources: [utils/ink.py:24-42]()

## Data Model Representation

The following diagram illustrates how the Ink Data Structure represents handwritten content in memory:

```mermaid
graph TD
    subgraph "Ink Object"
        I["Ink"] --> S1["Stroke 1"]
        I --> S2["Stroke 2"]
        I --> S3["Stroke 3"]
    end
    
    subgraph "Stroke 1 Points"
        S1 --> P11["(x1,y1)"]
        S1 --> P12["(x2,y2)"]
        S1 --> P13["(x3,y3)"]
        S1 --> P14["..."]
    end
    
    subgraph "Stroke 2 Points"
        S2 --> P21["(x1,y1)"]
        S2 --> P22["(x2,y2)"]
        S2 --> P23["..."]
    end
    
    subgraph "Stroke 3 Points"
        S3 --> P31["(x1,y1)"]
        S3 --> P32["(x2,y2)"]
        S3 --> P33["..."]
    end
```

Sources: [utils/ink.py:1-42]()

## Usage Examples

### Iterating Through Strokes and Points

The `Ink` and `Stroke` classes support iteration through their respective collections:

```python
# Iterate through all strokes in an ink object
for stroke in ink:
    # Iterate through all points in a stroke
    for point in stroke:
        x, y = point
        # Process point coordinates
```

### Creating Ink From Scratch

```python
# Create empty strokes
stroke1 = Stroke()
stroke2 = Stroke()

# Add points to first stroke
stroke1.x = [10, 20, 30]
stroke1.y = [15, 25, 35]

# Add points to second stroke
stroke2.x = [50, 60, 70]
stroke2.y = [55, 65, 75]

# Create ink with these strokes
ink = Ink([stroke1, stroke2])
```

Sources: [utils/ink.py:1-42]()

## Integration with InkSight System

The Ink Data Structure serves as the bridge between different components of the InkSight system. It is particularly important in the following areas:

```mermaid
flowchart LR
    subgraph "System Components"
        A["InkSight Model"] --> B["Ink Data Structure"]
        C["IO Utilities"] <--> B
        B --> D["Visualization Tools"]
        E["INKML Format"] <--> C
    end
```

1. **Model Output**: The InkSight model produces results in the form of `Ink` objects
2. **Data Exchange**: The structure provides a standardized format for exchanging handwriting data throughout the system
3. **Persistence**: I/O utilities convert between the `Ink` structure and persistent formats like inkML
4. **Visualization**: Visualization tools render `Ink` objects for display or animation

Sources: [utils/__init__.py:1-13](), [utils/ink.py:1-42]()

## Technical Specifications

### Memory Efficiency

The structure is designed to be memory-efficient with simple arrays for coordinate storage:

| Class | Attribute | Type | Description |
|-------|-----------|------|-------------|
| `Stroke` | `x` | List[float] | X-coordinates |
| `Stroke` | `y` | List[float] | Y-coordinates |
| `Ink` | `strokes` | List[Stroke] | Collection of strokes |

### Limitations

- The structure does not currently store temporal information (like timestamp for each point)
- No built-in support for pressure sensitivity or pen tilt
- No native handling of text annotations (these are managed separately)

Sources: [utils/ink.py:1-42]()

## Summary

The Ink Data Structure provides a simple yet effective representation of handwritten content in the InkSight system. Through the `Stroke` and `Ink` classes, it allows for efficient storage, manipulation, and rendering of digital ink data. This structure forms the foundation upon which the various input, processing, and output components of InkSight are built.

---

# Page: I/O Utilities

# I/O Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/__init__.py](utils/__init__.py)
- [utils/io.py](utils/io.py)

</details>



This document details the input/output (I/O) utilities provided by the InkSight system for file handling, format conversion, and image preprocessing. These utilities serve as the foundation for data processing in the InkSight workflow, enabling operations on handwritten images and digital ink formats.

For information about the Ink data structure used by these utilities, see [Ink Data Structure](#6.1). For visualization tools that work with the data processed by these utilities, see [Visualization Tools](#6.3).

## Overview

The I/O utilities provide three primary functions:

1. Converting InkML files to internal Ink objects
2. Extracting annotations from InkML files
3. Loading and preprocessing input images

These utilities serve as bridges between external file formats and the internal data structures used by the InkSight system.

```mermaid
graph LR
    subgraph "External Data"
        InkML["InkML Files"]
        Images["Input Images"]
    end
    
    subgraph "I/O Utilities"
        InkMLToInk["inkml_to_ink()"]
        ParseAnnotations["parse_inkml_annotations()"]
        LoadPadImage["load_and_pad_img_dir()"]
    end
    
    subgraph "Internal Data"
        InkObj["Ink Objects"]
        Annotations["Annotation Dictionary"]
        ProcessedImages["Preprocessed Images"]
    end
    
    InkML --> InkMLToInk --> InkObj
    InkML --> ParseAnnotations --> Annotations
    Images --> LoadPadImage --> ProcessedImages
    
    style InkMLToInk fill:#f5f5f5,stroke:#333
    style ParseAnnotations fill:#f5f5f5,stroke:#333
    style LoadPadImage fill:#f5f5f5,stroke:#333
```

Sources: [utils/io.py:1-73]()

## InkML to Ink Conversion

The `inkml_to_ink` function converts InkML files (XML-based format for representing digital ink) into the internal `Ink` objects used by InkSight.

### Function Signature

```
inkml_to_ink(inkml_file) -> Ink
```

- **Parameters**:
  - `inkml_file` (str): Path to the InkML file
- **Returns**:
  - `Ink`: An Ink object containing the strokes from the InkML file

### Process Flow

```mermaid
flowchart TD
    A["Input: InkML File Path"] --> B["Parse XML with ElementTree"]
    B --> C["Extract Trace Elements"]
    C --> D["For each trace:"]
    D --> E["Parse point coordinates"]
    E --> F["Create Stroke objects"]
    F --> G["Collect Strokes into Ink object"]
    G --> H["Return Ink object"]
```

Sources: [utils/io.py:6-27]()

### Implementation Details

The function uses Python's `ElementTree` XML parser to extract stroke information from the InkML file. Each `trace` element in the InkML file corresponds to a stroke (continuous pen movement), which is converted into a `Stroke` object. The points of each stroke are parsed from comma-separated x,y coordinates. All strokes are then collected into an `Ink` object.

## Annotation Parsing

The `parse_inkml_annotations` function extracts annotation metadata from InkML files.

### Function Signature

```
parse_inkml_annotations(inkml_file) -> dict
```

- **Parameters**:
  - `inkml_file` (str): Path to the InkML file
- **Returns**:
  - `dict`: Dictionary mapping annotation types to their values

### Process Flow

```mermaid
flowchart TD
    A["Input: InkML File Path"] --> B["Parse XML with ElementTree"]
    B --> C["Find all annotation elements"]
    C --> D["Create dictionary mapping annotation types to values"]
    D --> E["Return annotation dictionary"]
```

Sources: [utils/io.py:30-43]()

### Annotation Types

InkML annotations can include various metadata about the handwriting sample, such as:

- Text content (what was written)
- Author information
- Creation date
- Language
- Processing information

This function makes all annotation data easily accessible in a Python dictionary format.

## Image Loading and Preprocessing

The `load_and_pad_img_dir` function loads images and preprocesses them for the InkSight model by resizing and padding.

### Function Signature

```
load_and_pad_img_dir(file_dir, im_size=224) -> PIL.Image
```

- **Parameters**:
  - `file_dir` (str): Path to the image file
  - `im_size` (int): Target size for the processed image (default: 224)
- **Returns**:
  - `PIL.Image`: Padded image

### Process Flow

```mermaid
flowchart TD
    A["Input: Image File Path"] --> B["Load image with PIL"]
    B --> C["Calculate resize ratio\nto maintain aspect ratio"]
    C --> D["Resize image"]
    D --> E{"Is height < target size?"}
    E -- Yes --> F["Pad top and bottom"]
    E -- No --> G["Pad left and right"]
    F --> H["Return padded image"]
    G --> H
```

Sources: [utils/io.py:46-72]()

### Preprocessing Details

This function performs several important steps:

1. Loads the image using PIL (Python Imaging Library)
2. Calculates the appropriate resizing ratio to maintain aspect ratio
3. Resizes the image according to this ratio
4. Adds white padding to reach the target size:
   - If height is less than target, pads top and bottom
   - If width is less than target, pads left and right

The resulting image maintains its aspect ratio but has standardized dimensions suitable for input to neural networks.

## Integration with InkSight System

The I/O utilities are fundamental components in the InkSight data processing pipeline, bridging external and internal data formats.

```mermaid
graph TD
    subgraph "Data Input"
        A["Handwritten Image"] 
        B["InkML Files"]
    end
    
    subgraph "I/O Utilities"
        C["load_and_pad_img_dir()"] 
        D["inkml_to_ink()"]
        E["parse_inkml_annotations()"]
    end
    
    subgraph "InkSight Processing"
        F["Text Detection"]
        G["InkSight Model"]
    end
    
    subgraph "Data Output"
        H["Digital Ink (Ink objects)"]
        I["Annotations"]
    end
    
    A --> C
    B --> D
    B --> E
    
    C --> F
    F --> G
    G --> H
    
    D --> H
    E --> I
```

Sources: [utils/__init__.py:1-14](), [utils/io.py:1-73]()

## Usage Examples

### Converting InkML to Ink Objects

```python
from utils import inkml_to_ink

# Load an InkML file and convert it to an Ink object
ink = inkml_to_ink('path/to/handwriting.inkml')

# Now the ink object can be used for processing or visualization
print(f"Number of strokes: {len(ink)}")
```

### Extracting Annotations

```python
from utils import parse_inkml_annotations

# Extract annotations from an InkML file
annotations = parse_inkml_annotations('path/to/handwriting.inkml')

# Access specific annotations
if 'text' in annotations:
    print(f"Text content: {annotations['text']}")
```

### Processing Input Images

```python
from utils import load_and_pad_img_dir

# Load and preprocess an image
image = load_and_pad_img_dir('path/to/image.jpg')

# The image is now ready for model input
# Standard size (224x224 by default) with maintained aspect ratio
```

## Summary

The I/O utilities in InkSight provide essential functionality for data handling and format conversion. They enable:

1. Working with InkML files through conversion to internal data structures
2. Extracting metadata through annotation parsing
3. Preprocessing input images for neural network processing

These utilities serve as the foundation for the InkSight system's ability to process handwritten content and convert it to digital ink format.

Sources: [utils/io.py:1-73](), [utils/__init__.py:1-14]()

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/__init__.py](utils/__init__.py)
- [utils/visualize.py](utils/visualize.py)

</details>



InkSight provides specialized visualization tools for displaying and animating digital ink data. These tools allow users to generate both static visualizations and animated GIFs that show the progressive drawing of handwritten strokes. This document covers the core visualization capabilities of the InkSight system and their usage.

For information about the underlying Ink data structure that these visualization tools operate on, see [Ink Data Structure](#6.1). For tools to load and save ink data, see [I/O Utilities](#6.2).

## Overview of Visualization Tools

InkSight provides two primary visualization functions:

1. `plot_ink()` - For creating static visualizations of ink strokes
2. `plot_ink_to_gif()` - For generating animated GIFs showing the progressive drawing of strokes

Both functions use a consistent rainbow coloring scheme that helps distinguish between different strokes in the visualization.

```mermaid
flowchart TD
    I["Ink Object"] --> V["Visualization Tools"]
    
    subgraph V["Visualization Functions"]
        plot_ink["plot_ink()"] 
        plot_gif["plot_ink_to_gif()"]
    end
    
    plot_ink --> S["Static Visualization"]
    plot_gif --> A["Animated GIF"]
    
    subgraph "Optional Inputs"
        img["Background Image"]
        lw["Line Width"]
        pc["Path Color"]
        fps["Frames Per Second"]
    end
    
    img --> plot_ink
    img --> plot_gif
    lw --> plot_ink
    lw --> plot_gif
    pc --> plot_ink
    pc --> plot_gif
    fps --> plot_gif
```

Sources: [utils/visualize.py:12-108](), [utils/__init__.py:3-11]()

## Static Visualization with `plot_ink()`

The `plot_ink()` function creates a static visualization of ink strokes on a provided matplotlib axis. It represents each stroke with a distinct color from a rainbow palette and applies a gradient effect to enhance visual appeal.

### Function Signature and Parameters

```
plot_ink(ink, ax, lw=1.8, input_image=None, with_path=True, path_color="white", N=224)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `ink` | `Ink` | The Ink object containing strokes to visualize |
| `ax` | `matplotlib.axes.Axes` | The matplotlib axis to draw on |
| `lw` | `float` | Line width of the strokes (default: 1.8) |
| `input_image` | `PIL.Image` | Optional background image |
| `with_path` | `bool` | Whether to show path effects/outline (default: True) |
| `path_color` | `str` | Color of path outline (default: "white") |
| `N` | `int` | Max value for x and y axes (default: 224) |

### Visualization Process

```mermaid
flowchart TD
    Ink["Ink Object"] --> plotink["plot_ink()"]
    
    subgraph plotink["plot_ink() Process"]
        direction TB
        bg["Setup Background\n(if provided)"]
        cm["Create Color Map"]
        ps["Process Each Stroke"]
        subgraph ps["For Each Stroke"]
            direction TB
            coords["Extract Coordinates"]
            color["Calculate Colors\nwith Gradient"]
            segments["Create Line Segments"]
            lc["Create Line Collection"]
            path["Apply Path Effects\n(if enabled)"]
            add["Add to Axis"]
        end
        limits["Set Axis Limits"]
    end
    
    bg --> cm --> ps --> limits
    coords --> color --> segments --> lc --> path --> add
```

Sources: [utils/visualize.py:12-49]()

## Animated Visualization with `plot_ink_to_gif()`

The `plot_ink_to_gif()` function creates an animated GIF showing the progressive drawing of strokes. This provides a more dynamic visualization that mimics the natural flow of handwriting.

### Function Signature and Parameters

```
plot_ink_to_gif(ink, output_filename, lw=1.8, input_image=None, path_color="white", fps=30, N=224)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `ink` | `Ink` | The Ink object containing strokes to animate |
| `output_filename` | `str` | Path where the GIF will be saved |
| `lw` | `float` | Line width of the strokes (default: 1.8) |
| `input_image` | `PIL.Image` | Optional background image |
| `path_color` | `str` | Color of path outline (default: "white") |
| `fps` | `int` | Frames per second (default: 30) |
| `N` | `int` | Max value for x and y axes (default: 224) |

### Animation Process

```mermaid
flowchart TD
    Ink["Ink Object"] --> plotgif["plot_ink_to_gif()"]
    
    subgraph plotgif["plot_ink_to_gif() Process"]
        direction TB
        setup["Setup Figure & Axis"]
        bg["Setup Background\n(if provided)"]
        cm["Create Color Map"]
        segments["Pre-compute All Segments"]
        animation["Create Animation"]
        save["Save Animation as GIF"]
        
        subgraph animation["Animation Process"]
            direction TB
            update["Update Function Per Frame"]
            find["Find Current Stroke/Segment"]
            draw["Draw Up to Current Segment"]
        end
    end
    
    setup --> bg --> cm --> segments --> animation --> save
    update --> find --> draw
```

Sources: [utils/visualize.py:51-108]()

## Common Visualization Features

Both visualization functions share several key features:

1. **Rainbow Coloring**: Each stroke is assigned a different color from the rainbow palette, making it easy to distinguish between different strokes.

2. **Color Gradient**: Each stroke has a gradient effect, with the color becoming slightly less opaque along the stroke's length, helping to convey the direction of writing.

3. **Background Image Support**: Both functions can overlay the ink visualization on a provided background image, which is automatically darkened to improve stroke visibility.

4. **Path Effects**: A subtle outline can be added around strokes to improve visibility, especially when overlaid on background images.

## Usage Examples

To create a static visualization:

```python
import matplotlib.pyplot as plt
from utils import plot_ink, inkml_to_ink

# Load ink from inkML file
ink = inkml_to_ink('path/to/inkml_file.inkml')

# Create a figure and axis
fig, ax = plt.subplots(figsize=(6, 6))

# Plot the ink
plot_ink(ink, ax, lw=2.0)

# Show the plot
plt.tight_layout()
plt.show()
```

To create an animated GIF:

```python
from utils import plot_ink_to_gif, inkml_to_ink

# Load ink from inkML file
ink = inkml_to_ink('path/to/inkml_file.inkml')

# Create animated GIF
plot_ink_to_gif(ink, 'output_animation.gif', fps=24)
```

Sources: [utils/visualize.py:12-108](), [utils/__init__.py:3-11]()

## Visualization Parameters

### Color Mapping and Appearance

The visualization tools use a combination of techniques to create visually appealing renderings:

- **Rainbow Colormap**: Each stroke is assigned a distinct color from a rainbow color palette.
- **Darker Base Color**: Each stroke's base color is darkened slightly for better visibility.
- **Alpha Gradient**: A gradient is applied along each stroke, with the alpha channel decreasing slightly to create a fading effect.
- **Path Effects**: When enabled, a white outline is added around each stroke to improve visibility, especially when displayed over a background image.

```mermaid
flowchart TD
    subgraph "Stroke Visualization Process"
        direction TB
        stroke["Individual Stroke"] --> extract["Extract x,y Coordinates"]
        extract --> base["Assign Base Color\nfrom Rainbow Palette"]
        base --> darken["Darken Color\nfor Visibility"]
        darken --> alpha["Apply Alpha Gradient"]
        alpha --> segments["Create Line Segments"]
        segments --> lc["Create Line Collection"]
        lc --> path["Apply Path Effects\n(if enabled)"]
        path --> add["Add to Matplotlib Axis"]
    end
```

Sources: [utils/visualize.py:29-44](), [utils/visualize.py:86-97]()

## Integration with InkSight System

The visualization tools are designed to work seamlessly with the entire InkSight pipeline, allowing visualization at any stage of the process.

```mermaid
flowchart LR
    input["Handwritten Image"] --> model["InkSight Model"]
    model --> ink["Digital Ink\n(Ink Object)"]
    ink --> vis["Visualization Tools"]
    
    subgraph vis["Visualization"]
        static["Static Visualization\nplot_ink()"]
        animated["Animated GIF\nplot_ink_to_gif()"]
    end
    
    orig["Original Image"] -.-> vis
```

Sources: [utils/visualize.py:12-108](), [utils/__init__.py:3-11]()

## Technical Implementation Details

### Static Visualization Implementation

The static visualization uses matplotlib's `LineCollection` to efficiently render the ink strokes. This approach is more efficient than using multiple `plot()` calls, especially for complex ink with many points.

Key implementation aspects:
- Creates a collection of line segments from the stroke coordinates
- Applies a color gradient along each stroke
- Optionally adds path effects for better visibility
- Efficiently renders all segments in a batch

### Animation Implementation

The animation uses matplotlib's `FuncAnimation` class to create frame-by-frame animations. For each frame, it:

1. Determines which stroke and segment should be displayed based on the current frame number
2. Creates a `LineCollection` containing all segments up to the current point
3. Applies appropriate colors and effects
4. Updates the plot

This creates a fluid animation that shows the progressive drawing of each stroke, similar to how a person would write.

Sources: [utils/visualize.py:73-107]()

## Summary

InkSight's visualization tools provide flexible and visually appealing ways to display digital ink data. Whether you need static visualizations for analysis and documentation or animated visualizations to demonstrate the writing process, these tools offer a comprehensive solution with multiple customization options.

For processing and manipulating the underlying ink data, see [Ink Data Structure](#6.1). For loading and saving ink data, refer to [I/O Utilities](#6.2).

---

# Page: Gradio Playground

# Gradio Playground

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [colab.ipynb](colab.ipynb)

</details>



## Purpose and Scope

The Gradio Playground provides an interactive web interface for experimenting with the InkSight handwriting conversion system. It allows users to upload images of handwritten text and see the resulting digital ink output in real-time without needing to write code. This document covers how to set up, access, and use the Gradio Playground locally or through the hosted version on Hugging Face. For detailed information about the underlying InkSight model architecture, see [System Architecture](#3).

Sources: [README.md:102-119]()

## Overview

The Gradio Playground builds on the [Gradio](https://github.com/gradio-app/gradio) framework to create a web-based user interface for the InkSight system. It allows users to:

1. Upload handwritten text images
2. Process them through the InkSight model 
3. Visualize the resulting digital ink output
4. Experiment with different model settings and inference modes

```mermaid
graph TD
    subgraph "Gradio Playground"
        Upload["Upload Image Interface"] --> Preprocessing["Preprocessing"]
        Preprocessing --> ModelInference["InkSight Model Inference"]
        ModelInference --> Visualization["Digital Ink Visualization"]
        Settings["Settings Panel"] --> ModelInference
    end

    User["User"] --> Upload
    Visualization --> User
    Settings --> User
```

Sources: [README.md:102-119]()

## Access Options

### Online Access

The Gradio Playground is hosted on Hugging Face, providing the easiest way to experiment with InkSight without any local setup:

- URL: https://huggingface.co/spaces/Derendering/Model-Output-Playground
- Accessible through web browsers
- No installation required

### Local Installation

For those who prefer to run the playground locally or need offline access, the README provides installation instructions:

1. Clone the Hugging Face space repository
2. Install the required dependencies
3. Run the application locally

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Run app.py"]
    C --> D["Access via Browser\nhttp://localhost:7860"]

    classDef step fill:#f9f9f9,stroke:#333,stroke-width:1px
    class A,B,C,D step
```

Sources: [README.md:107-119]()

## Setup Instructions

To set up and run the Gradio Playground locally, follow these steps:

1. Clone the Hugging Face space repository:

```
git clone https://huggingface.co/spaces/Derendering/Model-Output-Playground
```

2. Navigate to the cloned directory:

```
cd Model-Output-Playground
```

3. Install the required dependencies:

```
pip install -r requirements.txt
```

4. Launch the application:

```
python app.py
```

5. The playground will be accessible at `http://localhost:7860` in your web browser.

Sources: [README.md:107-119]()

## System Integration

The Gradio Playground serves as a user-friendly interface to the core InkSight functionality, integrating with various components of the system. It acts as a wrapper around the model inference process, handling image uploads, preprocessing, model execution, and visualization of results.

```mermaid
graph TD
    subgraph "InkSight System"
        subgraph "Core Components"
            TextDetection["Text Detection"]
            InkSightModel["InkSight Model"]
            IO["I/O Utilities"]
            Viz["Visualization Tools"]
        end

        subgraph "Gradio App"
            AppPy["app.py"]
            Gradio["Gradio Interface"]
            UIComponents["Interface Components"]
        end
    end

    Gradio --> AppPy
    AppPy --> TextDetection
    AppPy --> InkSightModel
    AppPy --> IO
    InkSightModel --> Viz
    Viz --> Gradio
    
    User["User"] --> Gradio
    Gradio --> User
```

Sources: [README.md:102-119]()

## Interface Components

The Gradio Playground interface typically includes the following components:

| Component | Purpose |
|-----------|---------|
| Image Upload | Allows users to upload handwritten text images |
| Model Settings | Configure model variant and inference mode |
| Process Button | Initiates the conversion process |
| Output Display | Shows the resulting digital ink |
| Animation Controls | Controls for viewing the ink animation |
| Download Options | Export the digital ink in various formats |

Sources: [README.md:102-119]()

## Workflow Process

When using the Gradio Playground, the typical workflow follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio Interface"
    participant Preprocessing
    participant TextDetection
    participant InkSightModel as "InkSight Model"
    participant Visualization

    User->>GradioUI: Upload handwritten image
    User->>GradioUI: Select model settings
    User->>GradioUI: Click "Process"
    GradioUI->>Preprocessing: Prepare image
    Preprocessing->>TextDetection: Detect text regions
    TextDetection->>InkSightModel: Process regions
    InkSightModel->>GradioUI: Return digital ink
    GradioUI->>Visualization: Render ink output
    Visualization->>User: Display result
    User->>GradioUI: Download digital ink
```

Sources: [README.md:102-119]()

## Model Settings

The Gradio Playground likely exposes several configuration options that users can adjust:

### Model Variants

The playground might support selecting between different model variants:

- Small-p: The publicly available model optimized for general use
- Small-i/Large-i: May be available in some versions of the playground

### Inference Modes

Users can experiment with different inference modes:

- Vanilla Mode: Direct conversion without text guidance
- Derender with Text (d+t): Uses OCR text to guide the conversion
- Recognize and Derender (r+d): Uses model's internal text recognition

Sources: [README.md:102-119]()

## Output Formats

The Gradio Playground likely supports exporting the generated digital ink in various formats:

```mermaid
graph LR
    InkOutput["Digital Ink Output"] --> InkML["InkML Format"]
    InkOutput --> SVG["SVG Format"]
    InkOutput --> GIF["Animated GIF"]
    
    style InkOutput fill:#f9f9f9,stroke:#333,stroke-width:1px
    style InkML fill:#f9f9f9,stroke:#333,stroke-width:1px
    style SVG fill:#f9f9f9,stroke:#333,stroke-width:1px
    style GIF fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:102-119]()

## Connection to Colab Example

The Gradio Playground provides a user-friendly alternative to the Colab notebook example. While the Colab allows for more programmatic control and customization, the Gradio interface offers a more accessible way to try out the InkSight system without coding experience.

| Feature | Gradio Playground | Colab Notebook |
|---------|------------------|----------------|
| Interface | Web GUI | Code cells & output |
| Setup | Simple clone & run | Requires Python knowledge |
| Customization | Limited to UI options | Fully customizable |
| Target Users | General users | Developers & researchers |
| Integration Options | Fixed | Extensible |

Sources: [README.md:37-39](), [README.md:102-119]()

## Troubleshooting

When running the Gradio Playground locally, you might encounter these common issues:

1. **Dependency conflicts**: Ensure you're using TensorFlow and tensorflow-text between versions 2.15.0 and 2.17.0 as specified in the warning in the README.

2. **Port conflicts**: If port 7860 is already in use, Gradio will attempt to use a different port. Check your terminal output for the correct URL.

3. **Memory issues**: Processing large images might require significant memory. Consider using smaller images or increasing your system's available memory.

Sources: [README.md:65-66](), [README.md:102-119]()

## Summary

The Gradio Playground offers an accessible way to interact with the InkSight offline-to-online handwriting conversion system. Whether accessed through the Hugging Face space or installed locally, it provides a user-friendly interface for experimenting with the system's capabilities without requiring programming skills. The playground bridges the gap between the technical complexity of the InkSight architecture and end-user application, making the technology accessible to a wider audience.

Sources: [README.md:102-119]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page outlines the process and guidelines for contributing to the InkSight project. It covers the requirements for contribution, workflow for submitting changes, and the community standards that contributors should adhere to.

## Overview

InkSight is an open-source project that welcomes contributions from the community. Whether you're fixing bugs, improving documentation, or adding new features, your help is appreciated. This guide will help you understand the contribution process.

Sources: [CONTRIBUTING.md:1-4]()

## Contributor License Agreement

Before your contributions can be accepted, you must sign a Contributor License Agreement (CLA). This gives Google permission to use and redistribute your contributions as part of the project.

- Visit https://cla.developers.google.com/ to sign the CLA
- You generally only need to submit a CLA once, even if you contribute to different Google projects
- Both individual contributors and companies need to complete the CLA

```mermaid
flowchart TD
    A["Developer"] -->|"Makes contribution"| B["Pull Request"]
    B -->|"Check CLA"| C{"CLA Signed?"}
    C -->|"No"| D["Sign CLA"]
    D -->|"Complete"| E["Review Process"]
    C -->|"Yes"| E
    E -->|"Approved"| F["Merged into InkSight"]
```

Sources: [CONTRIBUTING.md:6-17]()

## Contribution Workflow

The following diagram illustrates the standard workflow for contributing to InkSight:

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Test Changes"]
    E --> F["Commit Changes"]
    F --> G["Push to Fork"]
    G --> H["Create Pull Request"]
    H --> I["Code Review"]
    I --> J["Address Feedback"]
    J -->|"If needed"| I
    I -->|"Approved"| K["Merge to main"]
```

### Setting Up Development Environment

1. Fork the InkSight repository on GitHub
2. Clone your fork locally
3. Set up the development environment using the provided configuration:
   ```bash
   # Install dependencies from environment.yml
   conda env create -f environment.yml
   conda activate inksight
   ```

### Making Changes

1. Create a new branch for your changes
2. Make your changes to the codebase
3. Ensure your code follows the project's style guidelines
4. Add appropriate tests for your changes
5. Verify that all tests pass

### Code Structure

When contributing, it's helpful to understand how the codebase is organized:

```mermaid
classDiagram
    class "InkSight Repository" {
        +utils/ (Core utilities)
        +tests/ (Test suite)
        +examples/ (Example usage)
        +docs/ (Documentation)
    }
    
    class "utils" {
        +ink.py (Ink data structures)
        +io.py (Input/output functions)
        +visualize.py (Visualization tools)
    }
    
    "InkSight Repository" -- "utils"
```

Sources: [CONTRIBUTING.md:19-24]()

## Pull Requests and Code Reviews

All submissions, including those from project members, require review. GitHub pull requests are used for this purpose.

### Pull Request Guidelines

1. Create a descriptive title that summarizes your changes
2. Include a detailed description of the changes made
3. Reference any related issues
4. Ensure all tests pass
5. Keep pull requests focused on a single change to make review easier

### Code Review Process

1. Project maintainers will review your code
2. Feedback may be provided on your implementation
3. You may need to make additional changes based on feedback
4. Once approved, a maintainer will merge your changes

Sources: [CONTRIBUTING.md:19-24]()

## Changelog Management

When making significant changes, you should update the changelog following the [Keep a Changelog](https://keepachangelog.com/) format.

### Changelog Structure

The changelog follows specific headers for different types of changes:

- Added: New features
- Changed: Changes to existing functionality
- Deprecated: Features that will be removed in upcoming releases
- Removed: Features that were removed
- Fixed: Bug fixes
- Security: Vulnerability fixes

### Releasing Process

For project maintainers, the release process involves:

1. Create a new header for the version in the format `# [X.Y.Z] - YYYY-MM-DD`
2. Move changes from the "Unreleased" section to the new version section
3. Update the comparison URLs at the bottom of the file

```mermaid
flowchart TD
    A["Contribution Merged"] --> B["Update CHANGELOG.md"]
    B --> C{"Is it release time?"}
    C -->|"No"| D["Add to [Unreleased] section"]
    C -->|"Yes"| E["Create new version section"]
    E --> F["Update version links"]
    F --> G["Create GitHub release"]
```

Sources: [CHANGELOG.md:1-22]()

## Community Guidelines

This project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/). All contributors are expected to adhere to these guidelines when participating in the project.

Key principles include:
- Be respectful and inclusive
- Be collaborative
- Be pragmatic
- Support others in the community

Sources: [CONTRIBUTING.md:26-29]()

## License Information

InkSight is licensed under the Apache License 2.0. By contributing to the project, you agree that your contributions will be licensed under the same license.

Key points of the Apache License 2.0:
- You can freely use, modify, and distribute the code
- You must include the original license and copyright notice
- You must indicate significant changes made to the code
- Contributions are automatically licensed under the same terms unless explicitly stated otherwise

```mermaid
flowchart LR
    A["Contributor"] -->|"Submits code"| B["InkSight Repository"]
    B -->|"Licensed under"| C["Apache License 2.0"]
    A -->|"Agrees to"| C
    C -->|"Grants rights to"| D["Users of InkSight"]
```

Sources: [LICENSE:1-202](), [CONTRIBUTING.md:131-137]()

## Best Practices for Contributions

When contributing to InkSight, consider these best practices:

1. **Understand the system**: Familiarize yourself with the InkSight architecture before making changes
2. **Start small**: Begin with smaller contributions to get familiar with the codebase
3. **Document your changes**: Add appropriate documentation for new features or changes
4. **Test thoroughly**: Ensure your changes don't break existing functionality
5. **Follow coding conventions**: Maintain the same style as the existing codebase

## Getting Help

If you need assistance with your contribution:

1. Check existing documentation in the wiki
2. Look at the examples in the repository
3. Open an issue on GitHub with specific questions

By following these guidelines, you can make valuable contributions to the InkSight project while maintaining high code quality and consistency.