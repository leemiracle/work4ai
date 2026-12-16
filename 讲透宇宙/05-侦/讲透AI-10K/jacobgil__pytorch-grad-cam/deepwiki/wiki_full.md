# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



PyTorch Grad-CAM is a comprehensive library for explainable AI in computer vision. It implements a collection of state-of-the-art techniques for understanding and visualizing what deep neural networks "see" when making predictions. The library provides a unified framework for applying various Class Activation Map (CAM) methods to different model architectures and computer vision tasks.

For installation instructions, see [Installation and Setup](#1.1). For a quick introduction to usage, see [Quick Start Guide](#1.2).

## Purpose and Scope

This library serves several key purposes:

1. **Model Diagnostics** - Understand why models make specific predictions
2. **Research Tool** - Benchmark and develop new explainability methods
3. **Debugging Aid** - Identify biases or failure modes in models
4. **Visualization Tool** - Generate intuitive visualizations of model attention

The pytorch-grad-cam package supports numerous model architectures, including CNNs, Vision Transformers, and object detection systems, making it a versatile tool for explaining predictions across different computer vision applications.

Sources: [README.md:12-16]()

## Key Features

- Comprehensive collection of pixel attribution methods for computer vision
- Support for common CNN networks and Vision Transformers
- Works with classification, object detection, semantic segmentation, and embedding similarity tasks
- Includes smoothing methods for generating cleaner visualizations
- High-performance implementation with batch processing support
- Evaluation metrics for assessing and tuning explanations

Sources: [README.md:18-28]()

## System Architecture

The library follows a modular object-oriented design that enables extensibility while maintaining a consistent interface across different explainability methods.

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "Core Components"
        BaseCAM["BaseCAM Abstract Class"]
        ActGrad["ActivationsAndGradients"]
        CAMMethods["CAM Implementations"]
    end
    
    subgraph "Supporting Utilities"
        ImageUtils["Image Processing Utils"]
        ModelTargets["Model Target Extractors"]
        ReshapeTransforms["Reshape Transforms"]
    end
    
    subgraph "Input/Output"
        Input["Input Images/Tensors"]
        Output["Heatmaps/Visualizations"]
    end
    
    subgraph "Extensions"
        GuidedBP["Guided Backpropagation"]
        DFF["Deep Feature Factorization"]
        Metrics["Evaluation Metrics"]
    end
    
    Input --> BaseCAM
    BaseCAM --> ActGrad
    ActGrad --> CAMMethods
    CAMMethods --> Output
    
    ModelTargets --> BaseCAM
    ReshapeTransforms --> ActGrad
    ImageUtils --> Output
    
    Extensions --> Output
```

The architecture centers around the `BaseCAM` abstract class that defines the interface for all CAM implementations. The `ActivationsAndGradients` class handles extracting activations and gradients from model layers. Various utility functions support image processing, target specification, and model adaptations. Extensions provide additional functionality like guided backpropagation and evaluation metrics.

Sources: [README.md:6-28]()

## CAM Methods

The library implements numerous CAM methods, each with different approaches to generating explanations:

```mermaid
classDiagram
    BaseCAM <|-- GradCAM
    BaseCAM <|-- HiResCAM
    BaseCAM <|-- GradCAMPlusPlus
    BaseCAM <|-- ScoreCAM
    BaseCAM <|-- AblationCAM
    BaseCAM <|-- XGradCAM
    BaseCAM <|-- LayerCAM
    BaseCAM <|-- EigenCAM
    BaseCAM <|-- EigenGradCAM
    BaseCAM <|-- FullGrad
    BaseCAM <|-- FEM
    BaseCAM <|-- KPCACAM
    BaseCAM <|-- ShapleyCAM
    BaseCAM <|-- FinerCAM
    
    class BaseCAM {
        +__init__(model, target_layers)
        +forward(input_tensor, targets)
        +get_cam_weights()*
        +get_cam_image(activations, weights)
    }
    
    class GradCAM {
        +get_cam_weights(activations, grads)
    }
    
    class ScoreCAM {
        +get_cam_weights(activations, grads)
    }
```

Each CAM method implements a different strategy for weighting the activations to produce explanations:

| Method | Description | Approach |
|--------|-------------|----------|
| GradCAM | Original gradient-based CAM | Weights activations by average gradients |
| HiResCAM | Guaranteed faithfulness for certain models | Element-wise multiplies activations with gradients |
| GradCAM++ | Enhanced GradCAM | Uses second-order gradients |
| ScoreCAM | Perturbation-based method | Perturbs input with scaled activations |
| AblationCAM | Fast ablation-based method | Zeros out activations and measures output changes |
| EigenCAM | Factorization-based method | Uses first principal component of activations |
| FinerCAM | Fine-grained classification method | Compares similar classes to highlight discriminative features |

Sources: [README.md:34-51](), [README.md:320-375]()

## Workflow

The typical workflow for generating CAM visualizations involves several steps:

```mermaid
flowchart LR
    A["Input Image"] --> B["Preprocess"]
    B --> C["Forward Pass"]
    C --> D["Extract Activations"]
    
    E["Target Class"] --> F["Backward Pass"]
    F --> G["Extract Gradients"]
    
    D --> H["Compute CAM Weights"]
    G --> H
    
    H --> I["Generate Heatmap"]
    I --> J["Overlay on Image"]
    
    J --> K["Visualization"]
```

This process begins with an input image that is preprocessed and passed through the model. Activations are extracted from target layers, and gradients are computed with respect to a target class or output. The CAM method then uses these activations and gradients to generate a heatmap, which can be overlaid on the original image for visualization.

Example usage:

```python
from pytorch_grad_cam import GradCAM
from pytorch_grad_cam.utils.image import show_cam_on_image
from pytorch_grad_cam.utils.model_targets import ClassifierOutputTarget

# Initialize with model and target layer
cam = GradCAM(model=model, target_layers=[model.layer4[-1]])

# Generate CAM
grayscale_cam = cam(input_tensor=input_tensor, 
                    targets=[ClassifierOutputTarget(281)])

# Visualize
visualization = show_cam_on_image(rgb_img, grayscale_cam[0], use_rgb=True)
```

Sources: [README.md:109-132]()

## Adaptation Framework

A key strength of the library is its ability to adapt to different model architectures and tasks. This is achieved through two main mechanisms:

```mermaid
graph TD
    subgraph "Model Architectures"
        CNN["CNN Models"]
        ViT["Vision Transformers"]
        RCNN["Object Detection Models"]
        SegNet["Segmentation Models"]
    end
    
    subgraph "Adaptation Components"
        RT["Reshape Transforms"]
        MT["Model Targets"]
    end
    
    subgraph "CAM Methods"
        CM["CAM Implementations"]
    end
    
    CNN --> CM
    
    ViT --> RT
    RT --> CM
    
    RCNN --> MT
    MT --> CM
    
    SegNet --> MT
```

1. **Reshape Transforms** - Convert activations from different architectures (e.g., Vision Transformers) into a format compatible with CAM methods
2. **Model Targets** - Specify what outputs to explain for different tasks (e.g., class probabilities, detection boxes, segmentation masks)

This adaptation framework enables the library to work with a wide range of model architectures beyond traditional CNNs, including:

- Vision Transformers (ViT, Swin)
- Object detection models (Faster R-CNN, YOLO)
- Semantic segmentation models
- Hugging Face transformer models

Sources: [README.md:153-181]()

## Evaluation and Metrics

The library includes metrics for quantitatively evaluating explanation quality:

```mermaid
flowchart TD
    CAM["CAM Method"] --> Metrics["Evaluation Metrics"]
    
    Metrics --> CC["Confidence Change"]
    Metrics --> ROAD["ROAD Metrics"]
    
    CC --> Eval["Evaluation Results"]
    ROAD --> Eval
    
    Eval --> Tuning["Method Tuning"]
    Tuning --> CAM
```

These metrics help assess how well the explanations identify important regions in the image:

1. **Confidence Change Metrics** - Measure how model confidence changes when explanations are applied
2. **ROAD Metrics** - Remove and Debias approach for measuring explanation accuracy

This evaluation framework enables users to tune and select the best explanation method for their specific use case.

Sources: [README.md:229-250]()

## Extensions and Advanced Features

The library includes several extensions beyond the basic CAM methods:

1. **Guided Backpropagation** - Combines CAM with guided backpropagation for fine-grained visualizations
2. **Deep Feature Factorization** - Non-negative matrix factorization on activations for concept discovery
3. **Smoothing Techniques** - Methods to reduce noise and improve visualization quality:
   - Augmentation smoothing - Test-time augmentation to center CAMs on objects
   - Eigen smoothing - Uses the first principal component to reduce noise

These extensions enhance the basic functionality and provide additional ways to analyze and understand model behavior.

Sources: [README.md:212-223](), [README.md:252-278]()

## Supported Applications

The library has been tested and optimized for various computer vision tasks:

| Task | Supported Models | Example Use Cases |
|------|------------------|-------------------|
| Classification | CNNs, Vision Transformers | Image category prediction |
| Object Detection | Faster R-CNN, YOLO | Locating objects in images |
| Semantic Segmentation | Various segmentation models | Pixel-level classification |
| Embedding Similarity | CLIP, Siamese networks | Text-image matching, similarity search |

The library includes specialized tutorials for each of these applications, demonstrating how to adapt the framework to different scenarios.

Sources: [README.md:185-205]()

## Summary

PyTorch Grad-CAM provides a comprehensive framework for generating visual explanations of deep learning models in computer vision. Through its extensible architecture and diverse set of CAM methods, it supports a wide range of model architectures and tasks. The inclusion of evaluation metrics and extensions further enhances its utility for both research and practical applications.

The library's design follows clear object-oriented principles, with a strong focus on adaptability and ease of use. This makes it a valuable tool for understanding, diagnosing, and improving deep learning models in computer vision.

Sources: [README.md:6-28](), [setup.py:9-29]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/clip_cat.jpg](examples/clip_cat.jpg)
- [examples/clip_dog.jpg](examples/clip_dog.jpg)
- [requirements.txt](requirements.txt)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document guides you through installing the PyTorch Grad-CAM library and setting up your environment. For information about how to use the library after installation, see the Quick Start Guide (#1.2).

## Prerequisites

Before installing PyTorch Grad-CAM, ensure your system meets the following requirements:

### Prerequisites Diagram

```mermaid
flowchart TD
    A["setup.py configurations"] --> B["python_requires='>=3.8'"]
    A --> C["torch>=1.7.1 requirement"]
    A --> D["CUDA compatibility (via PyTorch)"]
    B --> E["pip install grad-cam"]
```

Sources: [setup.py:28-29]()

## Installation Methods

### Using pip

The recommended installation method is using pip:

```
pip install grad-cam
```

This command automatically installs the package and all required dependencies.

For a specific version:

```
pip install grad-cam==1.5.5
```

Sources: [setup.py:9-29]()

### From Source

For the latest development version, install directly from the GitHub repository:

```
git clone https://github.com/jacobgil/pytorch-grad-cam.git
cd pytorch-grad-cam
pip install -e .
```

Sources: [setup.py:9-29]()

## Dependencies

PyTorch Grad-CAM requires the following libraries, which are automatically installed:

### Dependency Structure

```mermaid
flowchart TD
    A["BaseCAM class"] --> B["Core Dependencies"]
    A --> C["ActivationsAndGradients class"]
    
    B --> D["torch>=1.7.1"]
    B --> E["torchvision>=0.8.2"]
    B --> F["numpy"]
    B --> G["Pillow"]
    
    C --> H["opencv-python (for show_cam_on_image)"]
    C --> I["matplotlib (for visualize_cam)"]
    C --> J["ttach (for TTA in AblationCAM)"]
    C --> K["scikit-learn (for EigenCAM SVD)"]
    C --> L["tqdm (for AblationCAM progress)"]
```

Sources: [requirements.txt:1-9](), [setup.py:6-7]()

### Dependencies Details

| Dependency | Version Requirement | Purpose |
|------------|---------------------|---------|
| PyTorch    | >=1.7.1             | Deep learning framework that powers core functionality |
| torchvision| >=0.8.2             | Computer vision utilities for PyTorch |
| NumPy      | Any                 | Numerical computations and array operations |
| OpenCV     | Any                 | Image processing for visualization and preprocessing |
| Pillow     | Any                 | Image loading and manipulation |
| ttach      | Any                 | Test-time augmentation for methods like AblationCAM |
| tqdm       | Any                 | Progress tracking for computationally intensive methods |
| matplotlib | Any                 | Visualization of CAM results |
| scikit-learn | Any               | Used for factorization techniques in EigenCAM/KPCA_CAM |

Sources: [requirements.txt:1-9]()

## Verifying Installation

After installation, verify that PyTorch Grad-CAM was installed correctly:

```python
# Import the library
from pytorch_grad_cam import GradCAM, ScoreCAM, GradCAMPlusPlus
from pytorch_grad_cam.utils.image import show_cam_on_image

# If no errors occur, the installation was successful
print("PyTorch Grad-CAM installed successfully!")
```

## Environment Setup for Different Use Cases

Depending on your specific use case, you might need different configurations:

### Use Case Configuration

```mermaid
flowchart LR
    A["BaseCAM Applications"] --> B["CNN Models (ResNet, VGG)"]
    A --> C["Vision Transformers (ViT)"]
    A --> D["Object Detection (YOLO, Faster R-CNN)"]
    A --> E["Semantic Segmentation"]
    
    B --> F["GradCAM / GradCAMPlusPlus classes"]
    C --> G["ViT with ReshapeTransform function"]
    D --> H["Detection Models with ClassifierOutputTarget"]
    E --> I["Segmentation with LayerCAM class"]
```

Sources: [setup.py:14]()

## Troubleshooting

### Dependency Conflicts

If you encounter dependency conflicts, use a virtual environment:

```
python -m venv gradcam-env
source gradcam-env/bin/activate  # On Windows: gradcam-env\Scripts\activate
pip install grad-cam
```

### PyTorch Installation Issues

If installation fails because of PyTorch:

1. Install PyTorch separately first according to your system configuration (CUDA version, etc.)
2. Then install grad-cam: `pip install grad-cam`

### Missing Dependencies

If you receive import errors after installation, ensure all dependencies are properly installed:

```
pip install -r requirements.txt
```

Where `requirements.txt` contains all the dependencies listed in the Dependencies section.

Sources: [requirements.txt:1-9]()

## GPU Support

PyTorch Grad-CAM leverages PyTorch's GPU capabilities. To use GPU acceleration:

1. Ensure you have a CUDA-compatible GPU
2. Install the PyTorch version compatible with your CUDA version
3. When using the library, make sure to move your model and tensors to the GPU:

```python
model = model.cuda()  # Move model to GPU
input_tensor = input_tensor.cuda()  # Move input to GPU
```

## Next Steps

After successful installation, proceed to the Quick Start Guide (#1.2) to learn how to use PyTorch Grad-CAM with your models.

Sources: [setup.py:9-29]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cam.py](cam.py)

</details>



This guide provides a quick introduction to using pytorch-grad-cam, a library for visualizing the regions of input that influence a neural network's predictions. For more advanced usage scenarios like object detection or semantic segmentation, see [Applications](#6).

## Installation

pytorch-grad-cam can be installed using pip:

```bash
pip install grad-cam
```

Sources: [README.md:8-8]()

## Basic Workflow

The core workflow for generating visualizations with pytorch-grad-cam follows these steps:

```mermaid
flowchart TD
    A["Load Model"] --> B["Select Target Layers"]
    B --> C["Preprocess Input Image"]
    C --> D["Create CAM Object"]
    D --> E["Generate Heatmap"]
    E --> F["Visualize Result"]
    
    subgraph "Configuration Options"
        G["CAM Method Selection"]
        H["Target Category"]
        I["Smoothing Options"]
    end
    
    G --> D
    H --> E
    I --> E
```

Title: Basic pytorch-grad-cam Workflow

Sources: [README.md:109-132](), [cam.py:58-136]()

## Simple Example

Here's a minimal example using GradCAM with a pre-trained ResNet50 model:

```python
from pytorch_grad_cam import GradCAM
from pytorch_grad_cam.utils.model_targets import ClassifierOutputTarget
from pytorch_grad_cam.utils.image import show_cam_on_image, preprocess_image
from torchvision.models import resnet50

# 1. Load model
model = resnet50(pretrained=True)
target_layers = [model.layer4[-1]]

# 2. Load and preprocess image
rgb_img = ... # Your input image (normalized to 0-1)
input_tensor = preprocess_image(rgb_img)

# 3. Define target category (optional)
targets = [ClassifierOutputTarget(281)]  # 281 is the class index for 'tabby cat'

# 4. Generate CAM
with GradCAM(model=model, target_layers=target_layers) as cam:
    grayscale_cam = cam(input_tensor=input_tensor, targets=targets)
    grayscale_cam = grayscale_cam[0, :]  # First image in batch
    
    # 5. Visualize the results
    visualization = show_cam_on_image(rgb_img, grayscale_cam, use_rgb=True)
```

Sources: [README.md:109-132](), [cam.py:88-136]()

## Code Components Interaction

This diagram shows how the main code components interact during the generation of a class activation map:

```mermaid
sequenceDiagram
    participant User
    participant CAM as "CAM Object (GradCAM, ScoreCAM, etc.)"
    participant Act as "ActivationsAndGradients"
    participant Model as "Neural Network Model"
    participant Utils as "Visualization Utils"
    
    User->>CAM: Create with model and target_layers
    User->>CAM: __call__(input_tensor, targets)
    
    CAM->>Act: Get activations
    Act->>Model: Forward pass
    Model-->>Act: Return outputs
    Act-->>CAM: Return activations
    
    CAM->>Act: Get gradients
    Act->>Model: Backward pass
    Model-->>Act: Compute gradients
    Act-->>CAM: Return gradients
    
    CAM->>CAM: Compute weights from activations and gradients
    CAM->>CAM: Generate grayscale CAM
    CAM-->>User: Return grayscale_cam
    
    User->>Utils: show_cam_on_image(img, cam)
    Utils-->>User: Return visualization
```

Title: Component Interaction in pytorch-grad-cam

Sources: [README.md:109-132](), [cam.py:122-135]()

## Choosing Target Layers

Selecting the appropriate layers is crucial for effective visualizations. Here are recommendations for common architectures:

| Model Architecture | Recommended Target Layers |
|-------------------|---------------------------|
| ResNet18/50       | `model.layer4[-1]`        |
| VGG/DenseNet161   | `model.features[-1]`      |
| MobileNet         | `model.features[-1]`      |
| MNASNet           | `model.layers[-1]`        |
| Vision Transformer| `model.blocks[-1].norm1`  |
| Swin Transformer  | `model.layers[-1].blocks[-1].norm1` |
| FasterRCNN        | `model.backbone`          |

You can pass a list of multiple target layers, and the CAMs will be averaged across them.

Sources: [README.md:137-150](), [cam.py:90-103]()

## Available CAM Methods

pytorch-grad-cam implements many different CAM methods, all inheriting from a common `BaseCAM` class:

```mermaid
classDiagram
    BaseCAM <|-- GradCAM
    BaseCAM <|-- HiResCAM
    BaseCAM <|-- GradCAMPlusPlus
    BaseCAM <|-- ScoreCAM
    BaseCAM <|-- AblationCAM
    BaseCAM <|-- XGradCAM
    BaseCAM <|-- EigenCAM
    BaseCAM <|-- EigenGradCAM
    BaseCAM <|-- LayerCAM
    BaseCAM <|-- FullGrad
    BaseCAM <|-- FEM
    BaseCAM <|-- GradCAMElementWise
    BaseCAM <|-- KPCA_CAM
    BaseCAM <|-- ShapleyCAM
    BaseCAM <|-- FinerCAM
    
    class BaseCAM {
        +model
        +target_layers
        +uses_gradients
        +forward()
        +get_cam_weights()
        +get_cam_image()
        +__call__()
    }
```

Title: CAM Methods Hierarchy

Sources: [README.md:34-51](), [cam.py:7-11](), [cam.py:67-83]()

### Method Selection

Each method has different characteristics:

| Method | Description | Gradient-Based | Performance |
|--------|-------------|----------------|------------|
| GradCAM | The original method, weights activations by gradient | Yes | Fast |
| HiResCAM | Improved version with guaranteed faithfulness | Yes | Fast |
| GradCAMPlusPlus | Uses second-order gradients | Yes | Fast |
| ScoreCAM | Perturbs image by scaled activations | No | Slow (batched) |
| AblationCAM | Zeros out activations to measure impact | Yes | Medium (batched) |
| EigenCAM | First principal component of activations | No | Fast |
| LayerCAM | Better for lower layers | Yes | Fast |

Sources: [README.md:34-51](), [cam.py:67-83]()

## Improving Visualizations with Smoothing

Two smoothing options are available to enhance visualization quality:

1. **Test Time Augmentation** (`aug_smooth=True`):  
   Applies horizontal flips and slight scaling to the input image, then averages the results.

2. **Eigen Smoothing** (`eigen_smooth=True`):  
   Uses the first principal component of `activations*weights` to reduce noise.

You can apply these individually or together:

```python
grayscale_cam = cam(
    input_tensor=input_tensor,
    targets=targets,
    aug_smooth=True,   # Apply test time augmentation
    eigen_smooth=True  # Apply eigen smoothing
)
```

Sources: [README.md:252-278](), [cam.py:130-131]()

## Working with Batches

For batch processing, some methods like AblationCAM and ScoreCAM have optimized implementations. You can control the batch size:

```python
cam.batch_size = 32  # Default is 32
```

The CAM output will have shape `(batch_size, height, width)`.

Sources: [README.md:296-300](), [cam.py:127-128]()

## Next Steps

For more advanced use cases, refer to:

- [Core Architecture](#2) for understanding the inner workings
- [CAM Methods](#3) for details on specific methods
- [Applications](#6) for guides on object detection, semantic segmentation, and more
- [Metrics and Evaluation](#7) for evaluating and tuning CAM methods

For example code showing an end-to-end implementation, see [cam.py:58-153]().

Sources: [README.md:185-205]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_grad_cam/__init__.py](pytorch_grad_cam/__init__.py)
- [pytorch_grad_cam/activations_and_gradients.py](pytorch_grad_cam/activations_and_gradients.py)
- [pytorch_grad_cam/base_cam.py](pytorch_grad_cam/base_cam.py)
- [pytorch_grad_cam/shapley_cam.py](pytorch_grad_cam/shapley_cam.py)

</details>



This document explains the fundamental architecture of the PyTorch Grad-CAM system, focusing on the core components that serve as the foundation for all CAM (Class Activation Map) methods. For specific implementations of CAM methods, see [CAM Methods](#3). For details about activation extraction, see [Activations and Gradients](#2.2).

## Core Design

The PyTorch Grad-CAM library follows a well-structured object-oriented design that enables various explainability methods to be implemented with minimal code duplication. The system is built around a central abstract base class (`BaseCAM`) which defines the standard interface and flow for all CAM implementations, while delegating specific algorithmic details to subclasses.

```mermaid
classDiagram
    class BaseCAM {
        +model
        +target_layers
        +reshape_transform
        +activations_and_grads
        +uses_gradients
        +compute_input_gradient
        +forward()
        +get_cam_weights()*
        +get_cam_image()
        +__call__()
    }
    
    class ActivationsAndGradients {
        +model
        +activations
        +gradients
        +handles
        +reshape_transform
        +save_activation()
        +save_gradient()
        +__call__()
        +release()
    }
    
    BaseCAM o-- ActivationsAndGradients : uses
    
    GradCAM --|> BaseCAM
    HiResCAM --|> BaseCAM
    GradCAMPlusPlus --|> BaseCAM
    ShapleyCAM --|> BaseCAM
    XGradCAM --|> BaseCAM
    ScoreCAM --|> BaseCAM
    AblationCAM --|> BaseCAM
    EigenCAM --|> BaseCAM
    LayerCAM --|> BaseCAM
    
    class GradCAM {
        +get_cam_weights()
    }
    
    class ShapleyCAM {
        +get_cam_weights()
    }
```

Sources: [pytorch_grad_cam/base_cam.py](), [pytorch_grad_cam/activations_and_gradients.py](), [pytorch_grad_cam/__init__.py]()

## Key Components

The core architecture consists of two primary components:

1. **BaseCAM**: Abstract base class providing the template for all CAM implementations
2. **ActivationsAndGradients**: Class responsible for extracting layer activations and gradients

### BaseCAM

The `BaseCAM` class serves as the foundation for all CAM implementations. It defines:

- The common interface for generating class activation maps
- A template method pattern for the CAM generation process
- Shared functionality for processing activations and gradients

All specific CAM methods (GradCAM, ShapleyCAM, etc.) inherit from this class and primarily override the `get_cam_weights` method to implement their unique approach to generating weights.

Key attributes:
- `model`: The PyTorch model being explained
- `target_layers`: List of layers to extract activations from
- `reshape_transform`: Optional function to reshape activations (important for non-CNN architectures)
- `uses_gradients`: Flag indicating if the method uses gradients (most do, but not all)
- `activations_and_grads`: Instance of ActivationsAndGradients for extracting activations and gradients

Key methods:
- `__call__`: Main entry point for generating CAMs
- `forward`: Core implementation of the CAM generation process
- `get_cam_weights`: Abstract method implemented by subclasses to define how weights are calculated
- `get_cam_image`: Applies weights to activations to generate the CAM
- `aggregate_multi_layers`: Combines CAMs from multiple target layers

Sources: [pytorch_grad_cam/base_cam.py:13-223]()

### ActivationsAndGradients

The `ActivationsAndGradients` class is responsible for extracting activations and registering gradients from the target layers of a model. It uses PyTorch's hook mechanism to capture this information during forward and backward passes.

Key attributes:
- `model`: Reference to the model being explained
- `activations`: List to store activations from target layers
- `gradients`: List to store gradients from target layers
- `handles`: References to registered hooks (for cleanup)

Key methods:
- `save_activation`: Hook function to capture activations during forward pass
- `save_gradient`: Hook function to capture gradients during backward pass
- `__call__`: Wrapper around model's forward pass that collects activations and gradients
- `release`: Removes all registered hooks to avoid memory leaks

Sources: [pytorch_grad_cam/activations_and_gradients.py:1-53]()

## Core Workflow

The following diagram illustrates the workflow of the CAM generation process:

```mermaid
sequenceDiagram
    participant Client
    participant BaseCAM as "BaseCAM"
    participant AG as "ActivationsAndGradients"
    participant Model as "Model"
    participant Subclass as "CAM Method (Subclass)"
    
    Client->>BaseCAM: __call__(input_tensor, targets)
    BaseCAM->>BaseCAM: forward(input_tensor, targets)
    BaseCAM->>AG: __call__(input_tensor)
    AG->>Model: Forward pass
    Note over AG,Model: Activations captured via hooks
    AG-->>BaseCAM: Return model outputs
    
    BaseCAM->>Model: zero_grad()
    
    BaseCAM->>BaseCAM: Compute loss from targets
    BaseCAM->>Model: Loss backward pass
    Note over AG,Model: Gradients captured via hooks
    
    BaseCAM->>BaseCAM: compute_cam_per_layer()
    loop For each target layer
        BaseCAM->>Subclass: get_cam_weights(activations, grads)
        Subclass-->>BaseCAM: Return weights
        BaseCAM->>BaseCAM: get_cam_image(weights, activations)
        BaseCAM->>BaseCAM: Scale and post-process CAM
    end
    
    BaseCAM->>BaseCAM: aggregate_multi_layers()
    BaseCAM-->>Client: Return final CAM
```

Sources: [pytorch_grad_cam/base_cam.py:93-130](), [pytorch_grad_cam/base_cam.py:198-209]()

### CAM Generation Process

The core workflow follows these steps:

1. **Initialization**:
   - Create a `BaseCAM` subclass instance with a model and target layers
   - An `ActivationsAndGradients` instance is created to handle hooks

2. **Forward Pass**:
   - When `__call__` is invoked, the forward method runs the model with provided input
   - Layer activations are captured via hooks during this pass

3. **Backward Pass**:
   - If the method uses gradients, a backward pass is performed
   - This calculates gradients with respect to target classes
   - Gradients are captured via hooks

4. **CAM Computation**:
   - For each target layer:
     - The subclass's `get_cam_weights` method calculates weights from activations and gradients
     - Weights are applied to activations to generate a CAM
     - The CAM is scaled to match input dimensions

5. **Aggregation**:
   - If multiple target layers are specified, their CAMs are aggregated
   - The final result is returned as a numpy array

Sources: [pytorch_grad_cam/base_cam.py:142-175]()

## Extension Mechanism

The architecture is designed for extensibility through several mechanisms:

```mermaid
graph TD
    subgraph "Extension Points"
        A["Custom CAM Methods"]
        B["Reshape Transforms"]
        C["Target Selectors"]
        D["Multi-layer Aggregation"]
    end
    
    subgraph "Implementation"
        A1["Inherit from BaseCAM"]
        A2["Override get_cam_weights()"]
        B1["Define custom transform function"]
        B2["Pass to reshape_transform parameter"]
        C1["Create custom target classes"]
        C2["Implement __call__(output)"]
        D1["Override aggregate_multi_layers()"]
    end
    
    A --> A1 --> A2
    B --> B1 --> B2
    C --> C1 --> C2
    D --> D1
```

1. **New CAM Methods**: By subclassing `BaseCAM` and overriding `get_cam_weights`
   - Example: `ShapleyCAM` implements a Shapley value approach by computing Hessian-vector products
   - Each subclass defines its unique weight calculation logic

2. **Reshape Transforms**: Custom functions to handle different model architectures
   - Essential for adapting to non-CNN architectures like Vision Transformers
   - Transforms activations into a format compatible with the CAM computation

3. **Custom Targets**: Flexibility in specifying what outputs to explain
   - Default is classifier outputs, but can be extended to object detection and other tasks
   - Implemented via custom target classes that implement `__call__(output)`

4. **Multi-layer Aggregation**: Customizing how CAMs from multiple layers are combined
   - The default implementation uses mean aggregation
   - Can be overridden for custom aggregation strategies

Sources: [pytorch_grad_cam/base_cam.py:56-64](), [pytorch_grad_cam/shapley_cam.py:11-60]()

## System Constraints and Considerations

The core architecture has several important constraints and design considerations:

1. **Memory Management**: 
   - The `release()` method is crucial for removing hooks to prevent memory leaks
   - Context manager protocol (`__enter__`, `__exit__`) implemented for safe usage with `with` statements

2. **Device Compatibility**:
   - Automatically uses the same device as the model (CPU, GPU, HPU)
   - Special handling for Habana Gaudi processors (HPU)

3. **Test-Time Augmentation**:
   - Built-in support for smoothing results through test-time augmentation
   - Can be enabled via the `aug_smooth` parameter

4. **Computational Graph Handling**:
   - Option to detach activations and gradients for memory efficiency
   - Advanced methods like ShapleyCAM require maintaining the computational graph

Sources: [pytorch_grad_cam/base_cam.py:211-222](), [pytorch_grad_cam/base_cam.py:24-35](), [pytorch_grad_cam/base_cam.py:177-196]()

## Implementation Example

Here's a simplified representation of the workflow when using a CAM method:

```mermaid
graph TD
    subgraph "User Code"
        A["1. Create model"]
        B["2. Identify target layers"]
        C["3. Initialize CAM method"]
        D["4. Process input image"]
        E["5. Generate heatmap"]
    end
    
    subgraph "Internal Flow"
        F["BaseCAM.__call__"]
        G["ActivationsAndGradients.__call__"]
        H["Forward Pass + Hook Execution"]
        I["Backward Pass + Hook Execution"]
        J["get_cam_weights (subclass method)"]
        K["get_cam_image"]
        L["Return CAM heatmap"]
    end
    
    A --> B --> C
    C --> D --> E
    
    E --> F
    F --> G --> H --> I --> J --> K --> L
    L --> E
```

This diagram illustrates the steps a user would take to implement a CAM visualization and how these steps correspond to the internal flow within the architecture.

Sources: [pytorch_grad_cam/base_cam.py:198-209](), [pytorch_grad_cam/activations_and_gradients.py:45-48]()

## Summary

The core architecture of PyTorch Grad-CAM provides:

1. A flexible, extensible foundation for implementing various CAM methods
2. Clean separation of concerns between activation extraction, weight calculation, and visualization
3. Support for different model architectures through reshape transforms
4. A consistent interface for all CAM methods

This design enables researchers and practitioners to easily implement new CAM variants while reusing the core infrastructure for activation and gradient extraction, as well as visualization generation.

Sources: [pytorch_grad_cam/base_cam.py](), [pytorch_grad_cam/activations_and_gradients.py](), [pytorch_grad_cam/__init__.py]()

---

# Page: BaseCAM Class

# BaseCAM Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_grad_cam/base_cam.py](pytorch_grad_cam/base_cam.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of the `BaseCAM` class, which serves as the foundation for all Class Activation Map (CAM) implementations in the pytorch-grad-cam library. The `BaseCAM` class is an abstract base class that defines the common interface and shared functionality for generating class activation maps. For information about specific CAM method implementations, see [CAM Methods](#3).

Sources: [pytorch_grad_cam/base_cam.py:13-223]()

## Class Overview

The `BaseCAM` class implements a template method pattern where concrete CAM implementations inherit from it and override specific methods while retaining common functionality. It handles the extraction of activations and gradients from specified model layers, computes weights for these activations based on the method-specific algorithm, and generates heatmaps that highlight regions of the input that influenced the model's predictions.

```mermaid
classDiagram
    class BaseCAM {
        +model: torch.nn.Module
        +target_layers: List[torch.nn.Module]
        +reshape_transform: Callable
        +compute_input_gradient: bool
        +uses_gradients: bool
        +tta_transforms: tta.Compose
        +detach: bool
        +activations_and_grads: ActivationsAndGradients
        +__init__(model, target_layers, ...)
        +get_cam_weights()* 
        +get_cam_image()
        +forward()
        +compute_cam_per_layer()
        +aggregate_multi_layers()
        +__call__()
    }
    
    class ActivationsAndGradients {
        +model: torch.nn.Module
        +target_layers: List[torch.nn.Module]
        +activations: List
        +gradients: List
        +__call__()
    }
    
    BaseCAM --> ActivationsAndGradients: uses
    
    note for BaseCAM "Abstract base class\nMust implement get_cam_weights()"
```

Sources: [pytorch_grad_cam/base_cam.py:13-50](), [pytorch_grad_cam/base_cam.py:56-64]()

## Constructor Parameters

The `BaseCAM` constructor accepts several parameters that configure how class activation maps are generated:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `torch.nn.Module` | The model to explain. Set to evaluation mode during initialization. |
| `target_layers` | `List[torch.nn.Module]` | List of layers to extract activations and gradients from. |
| `reshape_transform` | `Callable` | Optional function for reshaping activations to make them suitable for CAM generation. Useful for non-CNN architectures like Vision Transformers. |
| `compute_input_gradient` | `bool` | Whether to compute gradients with respect to the input. Default: `False` |
| `uses_gradients` | `bool` | Whether the method uses gradients (most do). Default: `True` |
| `tta_transforms` | `tta.Compose` | Test-time augmentation transforms for smoother CAMs. Default: Horizontal flip and multiply. |
| `detach` | `bool` | Whether to detach tensors from the computational graph. Default: `True` |

Sources: [pytorch_grad_cam/base_cam.py:14-50]()

## CAM Generation Workflow

The `BaseCAM` class implements a complete workflow for generating class activation maps, with specific weighting calculations delegated to subclasses:

```mermaid
flowchart TD
    A["__call__(input_tensor, targets)"] --> B["forward(input_tensor, targets)"]
    B --> C["activations_and_grads(input_tensor)"]
    C --> D["Compute model output"]
    D --> E["Create targets if None"]
    E --> F{"uses_gradients?"}
    F -->|"Yes"| G["Compute gradients"]
    F -->|"No"| H["compute_cam_per_layer()"]
    G --> H
    H --> I["For each target layer"]
    I --> J["get_cam_image()"]
    J --> K["get_cam_weights()"]
    K --> L["Weight activations"]
    L --> M["scale_cam_image()"]
    M --> N["aggregate_multi_layers()"]
    N --> O["Return CAM heatmap"]
```

Sources: [pytorch_grad_cam/base_cam.py:93-130](), [pytorch_grad_cam/base_cam.py:142-170](), [pytorch_grad_cam/base_cam.py:198-209]()

## Core Methods

### 1. `get_cam_weights` (Abstract Method)

This is the main method that concrete CAM implementations must override. It calculates weights for each channel in the target layer's activations:

```python
def get_cam_weights(self, input_tensor, target_layers, targets, activations, grads) -> np.ndarray:
    raise Exception("Not Implemented")
```

The method must return a numpy array of weights that will be used to weight the activations.

Sources: [pytorch_grad_cam/base_cam.py:56-64]()

### 2. `get_cam_image`

Creates a weighted activation map from the activations and gradients:

```python
def get_cam_image(self, input_tensor, target_layer, targets, activations, grads, eigen_smooth=False) -> np.ndarray:
    # Get weights from the subclass implementation
    weights = self.get_cam_weights(input_tensor, target_layer, targets, activations, grads)
    
    # Weight activations with the computed weights
    weighted_activations = weights[:, :, None, None] * activations  # For 2D conv
    
    # Sum across channels to get the CAM
    cam = weighted_activations.sum(axis=1)
    return cam
```

This method handles both 2D and 3D convolutions and supports optional eigen-smoothing.

Sources: [pytorch_grad_cam/base_cam.py:66-91]()

### 3. `forward`

The main computation method that extracts activations and gradients, and computes CAMs for all target layers:

```python
def forward(self, input_tensor, targets, eigen_smooth=False) -> np.ndarray:
    # Forward pass to get activations
    outputs = self.activations_and_grads(input_tensor)
    
    # Backward pass to get gradients (if the method uses gradients)
    if self.uses_gradients:
        self.model.zero_grad()
        loss = sum([target(output) for target, output in zip(targets, outputs)])
        loss.backward(retain_graph=True)
    
    # Compute CAM for each layer and aggregate
    cam_per_layer = self.compute_cam_per_layer(input_tensor, targets, eigen_smooth)
    return self.aggregate_multi_layers(cam_per_layer)
```

Sources: [pytorch_grad_cam/base_cam.py:93-130]()

### 4. `compute_cam_per_layer`

Computes CAM for each target layer:

```python
def compute_cam_per_layer(self, input_tensor, targets, eigen_smooth) -> np.ndarray:
    # Get activations and gradients
    activations_list = [a.cpu().data.numpy() for a in self.activations_and_grads.activations]
    grads_list = [g.cpu().data.numpy() for g in self.activations_and_grads.gradients]
    
    # Compute CAM for each layer
    cam_per_target_layer = []
    for i in range(len(self.target_layers)):
        # Get CAM for this layer
        cam = self.get_cam_image(input_tensor, self.target_layers[i], targets, 
                                 activations_list[i], grads_list[i], eigen_smooth)
        # Scale to input size and add to list
        scaled = scale_cam_image(cam, self.get_target_width_height(input_tensor))
        cam_per_target_layer.append(scaled[:, None, :])
    
    return cam_per_target_layer
```

Sources: [pytorch_grad_cam/base_cam.py:142-170]()

### 5. `aggregate_multi_layers`

Combines CAMs from multiple layers into a single CAM:

```python
def aggregate_multi_layers(self, cam_per_target_layer) -> np.ndarray:
    # Concatenate, ensure positive values, and average across layers
    cam_per_target_layer = np.concatenate(cam_per_target_layer, axis=1)
    cam_per_target_layer = np.maximum(cam_per_target_layer, 0)
    result = np.mean(cam_per_target_layer, axis=1)
    return scale_cam_image(result)
```

Sources: [pytorch_grad_cam/base_cam.py:171-175]()

## The Activation and Gradient Extraction

The `BaseCAM` class delegates the extraction of activations and gradients to an instance of the `ActivationsAndGradients` class. This crucial component hooks into the specified target layers to capture activations during forward passes and gradients during backward passes.

```mermaid
sequenceDiagram
    participant Client
    participant BaseCAM
    participant ActivationsAndGradients
    participant Model
    
    Client->>BaseCAM: __call__(input_tensor, targets)
    BaseCAM->>ActivationsAndGradients: __call__(input_tensor)
    ActivationsAndGradients->>Model: Forward pass
    Model-->>ActivationsAndGradients: Store activations
    
    alt uses_gradients is True
        BaseCAM->>Model: zero_grad()
        BaseCAM->>Model: Compute loss and backward()
        Model-->>ActivationsAndGradients: Store gradients
    end
    
    BaseCAM->>BaseCAM: compute_cam_per_layer()
    BaseCAM->>BaseCAM: get_cam_image() for each layer
    BaseCAM->>BaseCAM: get_cam_weights()
    BaseCAM->>BaseCAM: aggregate_multi_layers()
    BaseCAM-->>Client: Return CAM
```

Sources: [pytorch_grad_cam/base_cam.py:50](), [pytorch_grad_cam/base_cam.py:101-118]()

## Extending BaseCAM

To create a new CAM method, you must subclass `BaseCAM` and implement the `get_cam_weights` method. This method computes weights for each channel in the target layer based on the specific algorithm of your CAM method.

```mermaid
classDiagram
    BaseCAM <|-- GradCAM
    BaseCAM <|-- GradCAMPlusPlus
    BaseCAM <|-- ScoreCAM
    BaseCAM <|-- CustomCAM
    
    class BaseCAM {
        +get_cam_weights()*
        +get_cam_image()
        +forward()
    }
    
    class GradCAM {
        +get_cam_weights()
    }
    
    class GradCAMPlusPlus {
        +get_cam_weights()
    }
    
    class ScoreCAM {
        +get_cam_weights()
    }
    
    class CustomCAM {
        +get_cam_weights()
    }
    
    note for CustomCAM "Your custom implementation"
```

The minimum requirements for a new CAM method:

1. Inherit from `BaseCAM`
2. Implement `get_cam_weights` method to return channel weights
3. Set appropriate values for `uses_gradients` based on whether your method uses gradients

Sources: [pytorch_grad_cam/base_cam.py:56-64]()

## Additional Features

### Test-Time Augmentation

The `BaseCAM` class supports test-time augmentation (TTA) to produce smoother CAMs by averaging results across multiple augmented versions of the input:

```python
def forward_augmentation_smoothing(self, input_tensor, targets, eigen_smooth=False) -> np.ndarray:
    # Apply each transform, get CAM, deaugment, and collect
    cams = []
    for transform in self.tta_transforms:
        augmented_tensor = transform.augment_image(input_tensor)
        cam = self.forward(augmented_tensor, targets, eigen_smooth)
        cam = transform.deaugment_mask(cam)
        cams.append(cam)
    
    # Average the CAMs
    return np.mean(np.float32(cams), axis=0)
```

TTA is activated by passing `aug_smooth=True` to the `__call__` method.

Sources: [pytorch_grad_cam/base_cam.py:177-196](), [pytorch_grad_cam/base_cam.py:198-209]()

### Context Manager Support

The `BaseCAM` class implements the context manager protocol (`__enter__` and `__exit__` methods), allowing it to be used with the `with` statement for automatic resource cleanup:

```python
with GradCAM(model=model, target_layers=[target_layer]) as cam:
    cam_result = cam(input_tensor, targets)
# Resources automatically released after the block
```

Sources: [pytorch_grad_cam/base_cam.py:214-222]()

## Summary

The `BaseCAM` class provides a robust foundation for implementing various Class Activation Map methods. It handles the common tasks of:

1. Extracting activations and gradients from specified model layers
2. Computing weights for activations based on method-specific algorithms
3. Generating and scaling heatmaps
4. Supporting multiple target layers
5. Providing test-time augmentation for smoother results
6. Managing resources properly

By implementing the template method pattern, `BaseCAM` makes it easy to add new CAM methods while maintaining a consistent interface and behavior. To learn about specific CAM method implementations that inherit from `BaseCAM`, see [Gradient-Based Methods](#3.1), [Perturbation-Based Methods](#3.2), and other related pages.

Sources: [pytorch_grad_cam/base_cam.py:13-223]()

---

# Page: Activations and Gradients

# Activations and Gradients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_grad_cam/activations_and_gradients.py](pytorch_grad_cam/activations_and_gradients.py)
- [pytorch_grad_cam/shapley_cam.py](pytorch_grad_cam/shapley_cam.py)

</details>



## Purpose and Scope

This document details the `ActivationsAndGradients` class, a core component in the pytorch-grad-cam library that handles the extraction of activations and gradients from intermediate layers of neural network models. This component is foundational to all CAM methods as it provides the necessary internal model data required for visualization. For information about the abstract CAM interface that uses this component, see [BaseCAM Class](#2.1).

## Overview

The `ActivationsAndGradients` class serves as a bridge between neural network models and CAM methods. It uses PyTorch hooks to capture activations during forward passes and gradients during backward passes, making these values available to CAM algorithms without modifying the original model architecture.

```mermaid
graph TD
    subgraph "ActivationsAndGradients Class"
        Init["Constructor: \nRegister hooks on target layers"]
        Forward["__call__: \nRun model forward pass"]
        SaveAct["save_activation: \nCapture layer outputs"]
        SaveGrad["save_gradient: \nRegister gradient hooks"]
        StoreGrad["_store_grad: \nStore gradients when available"]
        Release["release: \nRemove hooks"]
    end
    
    Init --> SaveAct
    Init --> SaveGrad
    Forward --> SaveAct
    SaveGrad --> StoreGrad
    Init --> Forward
```

Sources: [pytorch_grad_cam/activations_and_gradients.py:1-53]()

## Class Structure and Components

The `ActivationsAndGradients` class has the following key attributes and methods:

| Component | Type | Description |
|-----------|------|-------------|
| `model` | Attribute | The neural network model being analyzed |
| `activations` | Attribute | List that stores the activations from target layers |
| `gradients` | Attribute | List that stores the gradients from target layers |
| `reshape_transform` | Attribute | Optional function to transform the shape of activations/gradients |
| `handles` | Attribute | Stores hook handles for cleanup |
| `save_activation` | Method | Hook function that captures layer outputs |
| `save_gradient` | Method | Hook function that registers gradient hooks |
| `__call__` | Method | Clears stored data and runs model forward pass |
| `release` | Method | Removes registered hooks |

Sources: [pytorch_grad_cam/activations_and_gradients.py:1-53]()

## Hook Registration Mechanism

The `ActivationsAndGradients` class registers two types of hooks on each target layer:

```mermaid
sequenceDiagram
    participant Client
    participant A as "ActivationsAndGradients"
    participant T as "Target Layer"
    participant M as "Model"
    
    Client->>A: __init__(model, target_layers, reshape_transform, detach)
    loop For each target_layer
        A->>T: register_forward_hook(save_activation)
        Note over A,T: Captures layer output during forward pass
        A->>T: register_forward_hook(save_gradient)
        Note over A,T: Sets up gradient hooks during forward pass
    end
    
    Client->>A: __call__(input_tensor)
    A->>A: Reset activations and gradients
    A->>M: model(input_tensor)
    M->>T: forward pass
    T->>A: save_activation(module, input, output)
    A->>A: Store activation (with optional reshape)
    T->>A: save_gradient(module, input, output)
    A->>T: output.register_hook(_store_grad)
    Note over A,T: _store_grad will be called during backward pass
    
    Note over Client,M: Later, during backward pass
    M->>T: backward pass
    T->>A: _store_grad(grad)
    A->>A: Store gradient (with optional reshape)
    
    Client->>A: release()
    A->>T: Remove all hooks
```

Sources: [pytorch_grad_cam/activations_and_gradients.py:5-19](), [pytorch_grad_cam/activations_and_gradients.py:45-52]()

## Activation Storage Process

When a forward pass occurs through the model, the `save_activation` hook captures the output tensor from each target layer:

```mermaid
graph TD
    subgraph "Activation Capture Flow"
        Forward["Model Forward Pass"]
        Hook["save_activation Hook Triggered"]
        
        decision1{"reshape_transform exists?"}
        reshape["Apply reshape_transform"]
        
        decision2{"detach enabled?"}
        detachCPU["Detach and move to CPU"]
        store["Store activation in list"]
    end
    
    Forward --> Hook
    Hook --> decision1
    decision1 -- "Yes" --> reshape
    decision1 -- "No" --> decision2
    reshape --> decision2
    decision2 -- "Yes" --> detachCPU
    decision2 -- "No" --> store
    detachCPU --> store
```

Sources: [pytorch_grad_cam/activations_and_gradients.py:20-27]()

## Gradient Storage Process

During the backward pass, gradients are captured through a custom hook:

```mermaid
graph TD
    subgraph "Gradient Capture Flow"
        Forward["Model Forward Pass"]
        RegHook["save_gradient Hook Triggered"]
        
        Check["Check if output requires grad"]
        Register["Register _store_grad hook"]
        
        Backward["Model Backward Pass"]
        StoreHook["_store_grad Hook Triggered"]
        
        decision1{"reshape_transform exists?"}
        reshape["Apply reshape_transform"]
        
        decision2{"detach enabled?"}
        detachCPU["Detach and move to CPU"]
        store["Store gradient at front of list"]
    end
    
    Forward --> RegHook
    RegHook --> Check
    Check -- "requires_grad=True" --> Register
    Register --> Backward
    Backward --> StoreHook
    
    StoreHook --> decision1
    decision1 -- "Yes" --> reshape
    decision1 -- "No" --> decision2
    reshape --> decision2
    decision2 -- "Yes" --> detachCPU
    decision2 -- "No" --> store
    detachCPU --> store
```

Sources: [pytorch_grad_cam/activations_and_gradients.py:29-43]()

## Integration with CAM Methods

The `ActivationsAndGradients` class is a critical component used by all CAM methods through the `BaseCAM` class:

```mermaid
graph TD
    subgraph "Data Flow Through CAM System"
        Input["Input Image"]
        ActGrad["ActivationsAndGradients"]
        BaseCAM["BaseCAM"]
        CAMMethod["Specific CAM Method\n(e.g., GradCAM, ShapleyCAM)"]
        Output["CAM Heatmap"]
        
        subgraph "Forward Pass"
            FwdPass["Model Forward Pass"]
            GetAct["Extract Activations"]
        end
        
        subgraph "Backward Pass"
            BwdPass["Model Backward Pass"]
            GetGrad["Extract Gradients"]
        end
        
        subgraph "CAM Computation"
            GetWeights["get_cam_weights()"]
            GetImage["get_cam_image()"]
        end
    end
    
    Input --> BaseCAM
    BaseCAM --> ActGrad
    ActGrad --> FwdPass
    FwdPass --> GetAct
    
    BaseCAM --> BwdPass
    BwdPass --> GetGrad
    
    GetAct --> CAMMethod
    GetGrad --> CAMMethod
    CAMMethod --> GetWeights
    GetWeights --> GetImage
    GetImage --> Output
```

Sources: [pytorch_grad_cam/activations_and_gradients.py:1-53](), [pytorch_grad_cam/shapley_cam.py:1-61]()

## Implementation Details

### Hook Registration

The class registers hooks on target layers in its constructor:

```python
def __init__(self, model, target_layers, reshape_transform, detach=True):
    self.model = model
    self.gradients = []
    self.activations = []
    self.reshape_transform = reshape_transform
    self.detach = detach
    self.handles = []
    for target_layer in target_layers:
        self.handles.append(
            target_layer.register_forward_hook(self.save_activation))
        # Uses forward hook instead of backward hook due to PyTorch issue
        self.handles.append(
            target_layer.register_forward_hook(self.save_gradient))
```

Sources: [pytorch_grad_cam/activations_and_gradients.py:5-18]()

### Activation Storage

The `save_activation` method captures outputs from target layers:

```python
def save_activation(self, module, input, output):
    activation = output
    if self.detach:
        if self.reshape_transform is not None:
            activation = self.reshape_transform(activation)
        self.activations.append(activation.cpu().detach())
    else:
        self.activations.append(activation)
```

Sources: [pytorch_grad_cam/activations_and_gradients.py:20-27]()

### Gradient Registration

Instead of using backward hooks (which have issues in PyTorch), the class uses a forward hook to register a custom hook on the output tensor:

```python
def save_gradient(self, module, input, output):
    if not hasattr(output, "requires_grad") or not output.requires_grad:
        # You can only register hooks on tensor requires grad.
        return

    # Gradients are computed in reverse order
    def _store_grad(grad):
        if self.detach:
            if self.reshape_transform is not None:
                grad = self.reshape_transform(grad)
            self.gradients = [grad.cpu().detach()] + self.gradients
        else:
            self.gradients = [grad] + self.gradients

    output.register_hook(_store_grad)
```

Sources: [pytorch_grad_cam/activations_and_gradients.py:29-43]()

### Model Execution

The `__call__` method resets stored data and executes the model:

```python
def __call__(self, x):
    self.gradients = []
    self.activations = []
    return self.model(x)
```

Sources: [pytorch_grad_cam/activations_and_gradients.py:45-48]()

### Resource Cleanup

The `release` method removes all registered hooks:

```python
def release(self):
    for handle in self.handles:
        handle.remove()
```

Sources: [pytorch_grad_cam/activations_and_gradients.py:50-52]()

## Usage in CAM Methods

CAM methods, like `ShapleyCAM`, use the activations and gradients extracted by this class to compute CAM weights:

```python
def get_cam_weights(self,
                    input_tensor,
                    target_layer,
                    target_category,
                    activations,
                    grads):
    
    hvp = torch.autograd.grad(
        outputs=grads,
        inputs=activations,
        grad_outputs=activations,
        retain_graph=False,
        allow_unused=True
    )[0]
    
    if hvp is None:
        hvp = torch.tensor(0).to(self.device)
    else:
        if self.activations_and_grads.reshape_transform is not None:
            hvp = self.activations_and_grads.reshape_transform(hvp)

    if self.activations_and_grads.reshape_transform is not None:
        activations = self.activations_and_grads.reshape_transform(activations)
        grads = self.activations_and_grads.reshape_transform(grads)

    weight = (grads - 0.5 * hvp).detach().cpu().numpy()
    # Computing weights for 2D or 3D images...
```

Sources: [pytorch_grad_cam/shapley_cam.py:24-60]()

## Technical Considerations

1. **Reshape Transforms**: The class supports optional transformation of activation and gradient tensors, which is particularly important for adapting to different model architectures like Vision Transformers.

2. **Memory Management**: The `detach` parameter allows for memory optimization by detaching tensors and moving them to CPU when they're no longer needed for computation.

3. **Gradient Ordering**: Gradients are stored in reverse order (newest at the front) to match how backpropagation works in neural networks.

4. **PyTorch Hook Workaround**: The class uses a forward hook with a custom hook registration instead of backward hooks due to a PyTorch issue (referenced in the code comments).

Sources: [pytorch_grad_cam/activations_and_gradients.py:1-53]()

## Summary

The `ActivationsAndGradients` class is a fundamental component that enables explainability in neural networks by providing access to internal activations and gradients. It abstracts away the complexities of PyTorch hook management, making it easier for CAM methods to focus on their core algorithmic logic.

This class is designed to be framework-agnostic regarding specific model architectures through its support for reshape transforms, making it adaptable to a wide range of models beyond standard CNNs.

---

# Page: CAM Methods

# CAM Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pytorch_grad_cam/__init__.py](pytorch_grad_cam/__init__.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Class Activation Map (CAM) methods implemented in the pytorch-grad-cam library. Class Activation Maps are explainable AI techniques that produce visual heatmaps highlighting regions in an image that most influenced a network's decision. This page covers the various CAM algorithm implementations, their characteristics, and how they differ from each other.

For information about the core architecture underlying all CAM methods, see [Core Architecture](#2). For details on how to apply these methods to specific model architectures, see [Applications](#6).

## CAM Methods Overview

The pytorch-grad-cam library implements a wide variety of CAM methods, all inheriting from a common `BaseCAM` abstract class. These methods can be broadly categorized based on their underlying approach:

1. **Gradient-based methods** - Use activation and gradient information
2. **Perturbation-based methods** - Modify inputs or activations and observe output changes
3. **Factorization-based methods** - Apply matrix factorization techniques to activations
4. **Specialized methods** - Use unique approaches for specific use cases

### Class Hierarchy

```mermaid
classDiagram
    class "BaseCAM" {
        +model
        +target_layers
        +uses_gradients
        +forward(input_tensor, targets, ...)
        +get_cam_weights()*
        +get_cam_image(activations, weights)
    }
    
    BaseCAM <|-- "GradCAM"
    BaseCAM <|-- "HiResCAM"
    BaseCAM <|-- "GradCAMElementWise"
    BaseCAM <|-- "GradCAMPlusPlus"
    BaseCAM <|-- "XGradCAM"
    BaseCAM <|-- "LayerCAM"
    BaseCAM <|-- "FullGrad"
    
    BaseCAM <|-- "ScoreCAM"
    BaseCAM <|-- "AblationCAM"
    BaseCAM <|-- "RandomCAM"
    
    BaseCAM <|-- "EigenCAM"
    BaseCAM <|-- "EigenGradCAM"
    BaseCAM <|-- "KPCA_CAM"
    BaseCAM <|-- "FEM"
    
    BaseCAM <|-- "ShapleyCAM"
    BaseCAM <|-- "FinerCAM"
    
    class "GradCAM" {
        +get_cam_weights()
    }
    class "AblationCAM" {
        +ablation_layer
        +get_cam_weights()
    }
    class "EigenCAM" {
        +get_cam_image()
        +get_eigen_smooth()
    }
```

Sources: [pytorch_grad_cam/__init__.py:1-25]()</code>

### Categorization of Methods

```mermaid
graph TD
    subgraph "Gradient-based Methods"
        GradCAM["GradCAM"]
        HiResCAM["HiResCAM"]
        GradCAMElementWise["GradCAMElementWise"]
        GradCAMPlusPlus["GradCAMPlusPlus"]
        XGradCAM["XGradCAM"]
        LayerCAM["LayerCAM"]
        FullGrad["FullGrad"]
    end
    
    subgraph "Perturbation-based Methods"
        ScoreCAM["ScoreCAM"]
        AblationCAM["AblationCAM"]
        RandomCAM["RandomCAM"]
    end
    
    subgraph "Factorization-based Methods"
        EigenCAM["EigenCAM"]
        EigenGradCAM["EigenGradCAM"]
        KPCA_CAM["KPCA_CAM"]
        FEM["FEM"]
    end
    
    subgraph "Specialized Methods"
        ShapleyCAM["ShapleyCAM"]
        FinerCAM["FinerCAM"]
    end
```

Sources: [pytorch_grad_cam/__init__.py:1-25](), [README.md:34-52]()

## General CAM Workflow

All CAM methods follow a similar general workflow, with variations in how they compute the weights for activations:

```mermaid
flowchart LR
    A["Input Image"] --> B["Extract Activations\nfrom Target Layers"]
    B --> C["Compute Weights\nfor Activations"]
    C --> D["Generate Heatmap"]
    D --> E["Scale and\nVisualize"]
    
    subgraph "Method-specific Implementation"
        C
    end
```

Sources: [README.md:106-132]()

## Gradient-Based Methods

Gradient-based methods compute the importance of each feature map by using gradient information flowing backward through the network.

### GradCAM

The original GradCAM method weights each activation channel by the average gradient of the output with respect to that channel.

**Approach**: Computes the average gradient for each feature map channel and uses it as a weight.

```mermaid
flowchart TD
    A["Feature Maps\n(Activations)"] --> C["Compute Average Gradient\nfor Each Channel"]
    B["Gradients"] --> C
    C --> D["Weight Feature Maps\nby Gradient Values"]
    D --> E["Apply ReLU"]
    E --> F["Final CAM Heatmap"]
```

Sources: [README.md:36](), [README.md:320-322]()

### HiResCAM

HiResCAM is an improved version of GradCAM that provides more faithful explanations by using element-wise products of activations and gradients.

**Approach**: Instead of using average gradients, HiResCAM performs element-wise multiplication of activations and gradients.

Sources: [README.md:37-38](), [README.md:324-326]()

### GradCAMElementWise

Similar to HiResCAM but includes an additional ReLU operation before summing.

**Approach**: Performs element-wise multiplication of activations and gradients, applies ReLU, then sums.

Sources: [README.md:38-39]()

### GradCAMPlusPlus

An improved version of GradCAM that uses second-order gradients to better handle cases with multiple occurrences of the same class.

**Approach**: Uses higher-order derivatives to weight the feature maps.

Sources: [README.md:40](), [README.md:328-330]()

### XGradCAM

A modification of GradCAM that scales the gradients by the normalized activations for better localization.

**Approach**: Normalizes activations and uses them to scale gradients before computing weights.

Sources: [README.md:41](), [README.md:332-334]()

### LayerCAM

Designed to work better with lower-level layers by spatially weighting the activations with positive gradients.

**Approach**: Uses a layer-specific weighting scheme that works well across different network depths.

Sources: [README.md:45](), [README.md:347-349]()

### FullGrad

A method that considers the full gradient computation, including bias terms throughout the network.

**Approach**: Computes gradients of biases from all layers and sums them for a comprehensive explanation.

Sources: [README.md:46](), [README.md:352-354]()

## Perturbation-Based Methods

These methods analyze how model outputs change when parts of the input or activations are modified.

### ScoreCAM

ScoreCAM doesn't require gradients, instead perturbing the input with each activation channel and measuring output changes.

**Approach**: For each activation channel:
1. Scale the channel to [0,1]
2. Upsample to input size
3. Multiply by the original image
4. Measure the change in output score
5. Use these scores as weights for the activation maps

```mermaid
flowchart TD
    A["Input Image"] --> B["Forward Pass"]
    B --> C["Extract Activation Maps"]
    C --> D["For Each Activation Channel"]
    D --> E["Scale, Upsample, Multiply\nwith Original Image"]
    E --> F["Get Target Score\nfrom Modified Input"]
    F --> G["Use Score as Weight\nfor Channel"]
    G --> H["Weight All Channels\nand Combine"]
    H --> I["Final CAM Heatmap"]
```

Sources: [README.md:42](), [README.md:336-338]()

### AblationCAM

AblationCAM systematically zeros out activation units and measures the drop in output.

**Approach**: 
1. Systematically ablate (zero out) activation units
2. Measure the drop in target score
3. Use the score differences as weights

**Note**: The library includes a fast batched implementation to make this computationally feasible.

Sources: [README.md:41](), [README.md:339-341]()

### RandomCAM

A baseline method that uses random weights for activations, useful for comparative evaluations.

**Approach**: Assigns random weights to activation channels.

Sources: [pytorch_grad_cam/__init__.py:16]()

## Factorization-Based Methods

These methods apply matrix factorization techniques to the activation maps to extract important components.

### EigenCAM

A gradient-free method that applies Principal Component Analysis (PCA) to activation maps.

**Approach**: Extracts the first principal component of the activation maps as the CAM.

```mermaid
flowchart TD
    A["Input Image"] --> B["Forward Pass"]
    B --> C["Extract Activation Maps"]
    C --> D["Reshape to 2D Matrix\n(pixels x channels)"]
    D --> E["Apply PCA"]
    E --> F["Use First Principal\nComponent as CAM"]
    F --> G["Final CAM Heatmap"]
```

Sources: [README.md:44](), [README.md:343-345]()

### EigenGradCAM

Combines the ideas of EigenCAM and GradCAM by applying PCA to the product of activations and gradients.

**Approach**: Computes activation * gradient products, then extracts the first principal component.

Sources: [README.md:44](), [README.md:343-345]()

### KPCA_CAM

Similar to EigenCAM but uses Kernel PCA instead of standard PCA for non-linear dimensionality reduction.

**Approach**: Applies Kernel PCA to activation maps to extract important components.

Sources: [README.md:48](), [README.md:360-362]()

### FEM (Feature Enhancement Method)

A gradient-free method that binarizes activations based on statistical thresholding.

**Approach**: Identifies important activations using a rule: activation > mean + k * std.

Sources: [README.md:49](), [README.md:363-367]()

## Specialized Methods

These methods use unique approaches for specific use cases or requirements.

### ShapleyCAM

A method based on Shapley values from cooperative game theory, incorporating both gradients and Hessian-vector products.

**Approach**: Weights activations using gradient and Hessian-vector product information.

Sources: [README.md:50](), [README.md:369-371]()

### FinerCAM

Specifically designed for fine-grained classification tasks, FinerCAM compares similar classes to highlight discriminative features.

**Approach**: Suppresses features shared between similar classes while enhancing discriminative details.

```mermaid
flowchart TD
    A["Input Image"] --> B["Base CAM Method"]
    B --> C["Extract CAMs for\nMultiple Similar Classes"]
    C --> D["Compare CAMs to\nIdentify Shared Features"]
    D --> E["Suppress Shared Features\nEnhance Discriminative Features"]
    E --> F["Final Refined CAM"]
```

Sources: [README.md:51](), [README.md:373-376]()

## Comparison of CAM Methods

Below is a comparison of key characteristics for the different CAM methods:

| Method | Gradient Required | Computational Cost | Key Advantage |
|--------|-------------------|-------------------|---------------|
| GradCAM | Yes | Low | Simple, efficient baseline |
| HiResCAM | Yes | Low | Improved faithfulness guarantees |
| GradCAMElementWise | Yes | Low | Better fine-grained detail |
| GradCAMPlusPlus | Yes | Medium | Better for multiple instances |
| XGradCAM | Yes | Low | Improved localization |
| LayerCAM | Yes | Low | Works well across all layers |
| FullGrad | Yes | Medium | Accounts for all network parameters |
| ScoreCAM | No | High | Doesn't require gradients |
| AblationCAM | No | High (batched) | Precise attribution |
| EigenCAM | No | Low | Class-agnostic feature extraction |
| EigenGradCAM | Yes | Medium | Clean class-specific visualization |
| KPCA_CAM | No | Medium | Non-linear feature extraction |
| FEM | No | Low | Statistical threshold approach |
| ShapleyCAM | Yes | High | Game-theoretic fairness properties |
| FinerCAM | Yes | Medium | Better for fine-grained classification |

Sources: [README.md:34-51]()

## Usage Considerations

When choosing a CAM method, consider:

1. **Computational requirements**: Methods like ScoreCAM and AblationCAM require multiple forward passes
2. **Gradient availability**: Some methods work without gradients (ScoreCAM, EigenCAM)
3. **Task specificity**: Some methods are optimized for specific tasks (FinerCAM for fine-grained classification)
4. **Target layer**: Some methods work better with specific layers (LayerCAM for lower layers)

The library allows smoothing techniques to improve visualization quality:
- `aug_smooth=True`: Applies test-time augmentation for better centering
- `eigen_smooth=True`: Applies PCA to reduce noise

These can be combined for improved visual results.

Sources: [README.md:252-278]()

---

# Page: Gradient-Based Methods

# Gradient-Based Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_grad_cam/fullgrad_cam.py](pytorch_grad_cam/fullgrad_cam.py)
- [pytorch_grad_cam/grad_cam.py](pytorch_grad_cam/grad_cam.py)
- [pytorch_grad_cam/grad_cam_elementwise.py](pytorch_grad_cam/grad_cam_elementwise.py)
- [pytorch_grad_cam/grad_cam_plusplus.py](pytorch_grad_cam/grad_cam_plusplus.py)
- [pytorch_grad_cam/hirescam.py](pytorch_grad_cam/hirescam.py)
- [pytorch_grad_cam/layer_cam.py](pytorch_grad_cam/layer_cam.py)
- [pytorch_grad_cam/xgrad_cam.py](pytorch_grad_cam/xgrad_cam.py)

</details>



This document explains gradient-based Class Activation Mapping (CAM) methods in the pytorch-grad-cam library. These methods use gradient information to identify which parts of an input image most strongly influence a model's predictions, generating heatmaps that highlight important regions. For non-gradient methods such as ScoreCAM, see [Perturbation-Based Methods](#3.2), and for methods using factorization techniques, see [Factorization-Based Methods](#3.3).

## Core Concept

Gradient-based CAM methods use the flow of gradients through a neural network to determine feature importance. The fundamental principle is that the gradient of a target class score with respect to feature maps indicates which features are most relevant for the prediction.

```mermaid
flowchart TD
    A["Input Image"] --> B["Forward Pass"]
    B --> C["Extract Feature Maps (Activations)"]
    D["Target Class"] --> E["Backward Pass"]
    E --> F["Extract Gradients"]
    C --> G["Combine Activations & Gradients"]
    F --> G
    G --> H["Generate CAM Heatmap"]
    H --> I["Resize to Input Size"]
    I --> J["Overlay on Original Image"]
```

Sources: [pytorch_grad_cam/grad_cam.py](), [pytorch_grad_cam/base_cam.py]()

## Inheritance Hierarchy

All gradient-based methods inherit from the `BaseCAM` abstract class, which handles common operations like forward/backward passes and activation/gradient extraction. Each method implements its specific algorithm by overriding `get_cam_weights()` or `get_cam_image()`.

```mermaid
classDiagram
    BaseCAM <|-- GradCAM
    BaseCAM <|-- GradCAMPlusPlus
    BaseCAM <|-- XGradCAM
    BaseCAM <|-- LayerCAM
    BaseCAM <|-- HiResCAM
    BaseCAM <|-- GradCAMElementWise
    BaseCAM <|-- FullGrad
    
    class BaseCAM {
        +model
        +target_layers
        +uses_gradients: true
        +forward()
        +get_cam_weights()*
        +get_cam_image()
    }
    
    class GradCAM {
        +get_cam_weights()
    }
    
    class GradCAMPlusPlus {
        +get_cam_weights()
    }
    
    class XGradCAM {
        +get_cam_weights()
    }
    
    class LayerCAM {
        +get_cam_image()
    }
    
    class HiResCAM {
        +get_cam_image()
    }
    
    class GradCAMElementWise {
        +get_cam_image()
    }
    
    class FullGrad {
        +compute_cam_per_layer()
        +aggregate_multi_layers()
    }
```

Sources: [pytorch_grad_cam/grad_cam.py](), [pytorch_grad_cam/grad_cam_plusplus.py](), [pytorch_grad_cam/xgrad_cam.py](), [pytorch_grad_cam/layer_cam.py](), [pytorch_grad_cam/hirescam.py](), [pytorch_grad_cam/grad_cam_elementwise.py](), [pytorch_grad_cam/fullgrad_cam.py]()

## Implementation Patterns

The gradient-based methods follow two main implementation patterns:

1. **Channel-weighting methods**: Override `get_cam_weights()` to compute weights for each channel (GradCAM, GradCAM++, XGradCAM)
2. **Pixel-weighting methods**: Override `get_cam_image()` to directly compute element-wise weighted activations (LayerCAM, HiResCAM, GradCAMElementWise)

## Implemented Methods

### GradCAM

The original gradient-based CAM method, which computes channel-wise weights by averaging gradients across spatial dimensions.

Key implementation:
```python
def get_cam_weights(self, input_tensor, target_layer, target_category, activations, grads):
    # For 2D images
    if len(grads.shape) == 4:
        return np.mean(grads, axis=(2, 3))
    # For 3D images
    elif len(grads.shape) == 5:
        return np.mean(grads, axis=(2, 3, 4))
```

Sources: [pytorch_grad_cam/grad_cam.py:16-32]()

### GradCAM++

An extension of GradCAM that better handles cases with multiple occurrences of the same object by using higher-order derivatives.

```python
def get_cam_weights(self, input_tensor, target_layers, target_category, activations, grads):
    grads_power_2 = grads**2
    grads_power_3 = grads_power_2 * grads
    # Equation 19 in https://arxiv.org/abs/1710.11063
    sum_activations = np.sum(activations, axis=(2, 3))
    eps = 0.000001
    aij = grads_power_2 / (2 * grads_power_2 +
                           sum_activations[:, :, None, None] * grads_power_3 + eps)
    # Zero out aijs where the activations are 0
    aij = np.where(grads != 0, aij, 0)
    weights = np.maximum(grads, 0) * aij
    weights = np.sum(weights, axis=(2, 3))
    return weights
```

Sources: [pytorch_grad_cam/grad_cam_plusplus.py:13-32]()

### XGradCAM

Modifies GradCAM by normalizing the gradient-activation product by the sum of activations.

```python
def get_cam_weights(self, input_tensor, target_layer, target_category, activations, grads):
    sum_activations = np.sum(activations, axis=(2, 3))
    eps = 1e-7
    weights = grads * activations / \
        (sum_activations[:, :, None, None] + eps)
    weights = weights.sum(axis=(2, 3))
    return weights
```

Sources: [pytorch_grad_cam/xgrad_cam.py:18-29]()

### LayerCAM

Applies positive gradients as pixel-wise weights to activations, producing finer-grained visualizations.

```python
def get_cam_image(self, input_tensor, target_layer, target_category, activations, grads, eigen_smooth):
    spatial_weighted_activations = np.maximum(grads, 0) * activations
    if eigen_smooth:
        cam = get_2d_projection(spatial_weighted_activations)
    else:
        cam = spatial_weighted_activations.sum(axis=1)
    return cam
```

Sources: [pytorch_grad_cam/layer_cam.py:21-34]()

### HiResCAM

Similar to LayerCAM but without applying ReLU to the gradients, preserving both positive and negative contributions.

```python
def get_cam_image(self, input_tensor, target_layer, target_category, activations, grads, eigen_smooth):
    elementwise_activations = grads * activations
    if eigen_smooth:
        print("Warning: HiResCAM's faithfulness guarantees do not hold if smoothing is applied")
        cam = get_2d_projection(elementwise_activations)
    else:
        cam = elementwise_activations.sum(axis=1)
    return cam
```

Sources: [pytorch_grad_cam/hirescam.py:16-31]()

### GradCAMElementWise

Multiplies gradients and activations element-wise, then applies ReLU to focus only on positive contributions.

```python
def get_cam_image(self, input_tensor, target_layer, target_category, activations, grads, eigen_smooth):
    elementwise_activations = np.maximum(grads * activations, 0)
    if eigen_smooth:
        cam = get_2d_projection(elementwise_activations)
    else:
        cam = elementwise_activations.sum(axis=1)
    return cam
```

Sources: [pytorch_grad_cam/grad_cam_elementwise.py:16-29]()

### FullGrad

A comprehensive approach that considers bias terms in addition to feature maps, combining gradients with respect to input and intermediate layers.

```python
def compute_cam_per_layer(self, input_tensor, target_category, eigen_smooth):
    input_grad = input_tensor.grad.data.cpu().numpy()
    grads_list = [g.cpu().data.numpy() for g in
                  self.activations_and_grads.gradients]
    cam_per_target_layer = []
    target_size = self.get_target_width_height(input_tensor)

    # Process input gradients
    gradient_multiplied_input = input_grad * input_tensor.data.cpu().numpy()
    gradient_multiplied_input = np.abs(gradient_multiplied_input)
    gradient_multiplied_input = scale_accross_batch_and_channels(
        gradient_multiplied_input, target_size)
    cam_per_target_layer.append(gradient_multiplied_input)

    # Process bias gradients
    for bias, grads in zip(self.bias_data, grads_list):
        bias = bias[None, :, None, None]
        bias_grad = np.abs(bias * grads)
        # Additional processing...
```

Sources: [pytorch_grad_cam/fullgrad_cam.py:45-74]()

## Algorithm Comparison

The following diagram illustrates how each method processes gradients and activations:

```mermaid
flowchart LR
    A["Activations (A) & Gradients (G)"] 
    
    A --> B["GradCAM"]
    A --> C["GradCAM++"]
    A --> D["XGradCAM"]
    A --> E["LayerCAM"]
    A --> F["HiResCAM"]
    A --> G["GradCAMElementWise"]
    
    B --> B1["weights = mean(G, spatial_dims)"]
    C --> C1["weights = ReLU(G) * α_ij"]
    D --> D1["weights = (G*A)/sum(A)"]
    E --> E1["M = ReLU(G) * A"]
    F --> F1["M = G * A"]
    G --> G1["M = ReLU(G * A)"]
    
    B1 --> B2["CAM = weights ⊗ A"]
    C1 --> C2["CAM = weights ⊗ A"]
    D1 --> D2["CAM = weights ⊗ A"]
    E1 --> E2["CAM = sum(M, channel_dim)"]
    F1 --> F2["CAM = sum(M, channel_dim)"]
    G1 --> G2["CAM = sum(M, channel_dim)"]
```

Sources: All gradient-based method implementations

## Method Comparison Table

| Method | Weight Calculation | Advantages | Best Use Cases |
|--------|-------------------|------------|---------------|
| GradCAM | Mean of gradients across spatial dimensions | Simple, efficient | Single object detection, baseline |
| GradCAM++ | Weighted by α coefficients from higher-order derivatives | Better localization for multiple instances | Images with multiple occurrences of the same class |
| XGradCAM | Normalized by sum of activations | Better focus on relevant areas | When stronger emphasis on active regions is needed |
| LayerCAM | Pixel-wise using positive gradients | Finer-grained visualization | Shallow network layers |
| HiResCAM | Direct multiplication without ReLU | Higher resolution, captures negative contributions | When preservation of detail is critical |
| GradCAMElementWise | ReLU applied after multiplication | Focus on positive contributions only | When only positive contributions are of interest |
| FullGrad | Includes input and bias gradients | More complete attribution | When comprehensive analysis is needed |

Sources: All gradient-based method implementations

## Usage Considerations

When selecting a gradient-based method:

1. Start with standard **GradCAM** as a baseline
2. Use **GradCAM++** for images with multiple instances of the target class
3. Try **LayerCAM** or **HiResCAM** for better visualization of shallow layers or when higher resolution is needed
4. Consider **XGradCAM** for better focus on the most relevant activation regions
5. Use **FullGrad** when comprehensive attribution including bias terms is required

The choice ultimately depends on your specific use case, model architecture, and visualization needs.

---

# Page: Perturbation-Based Methods

# Perturbation-Based Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_grad_cam/ablation_cam.py](pytorch_grad_cam/ablation_cam.py)
- [pytorch_grad_cam/score_cam.py](pytorch_grad_cam/score_cam.py)

</details>



## Purpose and Scope

This document covers perturbation-based Class Activation Mapping (CAM) techniques implemented in the pytorch-grad-cam library. Unlike gradient-based methods discussed in [Gradient-Based Methods](#3.1), perturbation-based methods don't rely on gradients to generate explanations. Instead, they systematically perturb inputs or feature maps and observe the effects on model outputs to identify important regions for predictions.

This page focuses on two key implementations: `ScoreCAM` and `AblationCAM`.

## Overview of Perturbation-Based Approach

Perturbation-based methods follow a fundamentally different approach to generating visual explanations compared to gradient-based methods:

```mermaid
flowchart TD
    A["Input Image"] --> B["Model Forward Pass"]
    B --> C["Extract Feature Maps"]
    C --> D["Apply Perturbations"]
    D --> E["Measure Effect on Predictions"]
    E --> F["Weight Feature Maps"]
    F --> G["Generate Final CAM"]

    subgraph "Key Characteristics"
        H["No Gradients Required"]
        I["More Computationally Intensive"]
        J["Can be More Intuitive"]
    end
```

Perturbation-based methods are characterized by:

1. **Gradient-free operation**: They work without computing gradients, making them suitable for non-differentiable models or operations.
2. **Higher computational cost**: They typically require multiple forward passes through the model.
3. **Intuitive approach**: The methods directly measure how perturbations affect predictions.

Sources: [pytorch_grad_cam/score_cam.py:15](), [pytorch_grad_cam/ablation_cam.py:36-39]()

## ScoreCAM

ScoreCAM perturbs the input by multiplying it with upsampled activation maps and measures the effect on the target class score.

### Algorithm

```mermaid
flowchart TD
    A["Input Image"] --> B["Extract Activation Maps"]
    B --> C["Upsample to Input Size"]
    C --> D["Normalize Activation Maps"]
    D --> E["Multiply Input with Each Map"]
    E --> F["Forward Pass for Each Perturbed Input"]
    F --> G["Collect Target Scores"]
    G --> H["Use Scores as Weights"]
    H --> I["Generate Final CAM"]
```

### Implementation Details

The `ScoreCAM` class inherits from `BaseCAM` with `uses_gradients=False` and implements the core logic in its `get_cam_weights` method:

1. Upsamples activation maps using bilinear interpolation
2. Normalizes each activation map to [0,1] range
3. Creates perturbed inputs by multiplying the original input with each activation map
4. Processes batches of perturbed inputs through the model
5. Collects target scores for each perturbed input
6. Uses softmax on these scores to generate weights for the activation maps

The final CAM is then generated by the base class using these weights.

```python
# Key implementation pattern
input_tensors = input_tensor[:, None, :, :] * upsampled[:, :, None, :, :]
scores = [target(o).cpu().item() for o in self.model(batch)]
weights = torch.nn.Softmax(dim=-1)(scores).numpy()
```

Sources: [pytorch_grad_cam/score_cam.py:6-57]()

## AblationCAM

AblationCAM takes a different approach by systematically ablating (removing) individual activations and measuring the effect on the output.

### Algorithm

```mermaid
flowchart TD
    A["Input Image"] --> B["Get Original Activations"]
    B --> C["Compute Original Score"]
    subgraph "For Each Channel"
        D["Ablate (Zero) Channel"] --> E["Forward Pass"]
        E --> F["Measure Score Drop"]
    end
    F --> G["Weight Channels by Score Impact"]
    G --> H["Generate Final CAM"]
```

### Implementation Details

The `AblationCAM` class uses a specialized `AblationLayer` that replaces a target layer during explanation generation. The process works as follows:

1. The original model performs a forward pass to cache activations and compute baseline scores
2. The target layer is temporarily replaced with an ablation layer
3. For each channel in the activations:
   - The channel is selectively ablated (zeroed out)
   - A forward pass measures the impact on the target score
4. Weights are calculated based on the normalized score differences
5. The original layer is restored to the model

```python
# Score difference calculation
weights = (original_scores - weights) / original_scores
```

To improve efficiency, AblationCAM:
- Processes ablations in batches
- Can selectively ablate only the most promising channels using `ratio_channels_to_ablate`
- Caches activations to avoid redundant computations

Sources: [pytorch_grad_cam/ablation_cam.py:10-147]()

## Channel Selection Optimization

A key optimization in AblationCAM is the ability to selectively ablate only the most promising channels:

```mermaid
flowchart LR
    A["Feature Maps"] --> B["Channel Importance Analysis"]
    B --> C["Select Top Channels to Ablate"]
    C --> D["Process Selected Channels"]
    D --> E["Infer Weights for Skipped Channels"]
```

When `ratio_channels_to_ablate < 1.0`, the method tries to reduce computation by only ablating channels likely to have significant impact. This is controlled by the `ratio_channels_to_ablate` parameter:

- `1.0`: All channels are ablated (default, most accurate)
- `< 1.0`: Only a fraction of channels are ablated (faster but potentially less accurate)

The `assemble_ablation_scores` method handles filling in the weights for channels that weren't explicitly ablated.

Sources: [pytorch_grad_cam/ablation_cam.py:48-70](), [pytorch_grad_cam/ablation_cam.py:107-109]()

## Comparison and Usage Considerations

### Comparison Table

| Method | Gradients Required | Computational Cost | Key Advantage | Potential Limitation |
|--------|-------------------|-------------------|---------------|---------------------|
| ScoreCAM | No | High (N forward passes) | Intuitive weighting mechanism | Slow for large models |
| AblationCAM | No | Medium-High (can be optimized) | Directly measures feature importance | Complex implementation |
| GradCAM (reference) | Yes | Low (1 forward, 1 backward) | Fast | May miss important features |

### When to Use Perturbation-Based Methods

Perturbation-based methods are particularly useful when:

1. Working with models or layers where gradient computation is problematic
2. Explanation quality from gradient-based methods is unsatisfactory
3. Computational efficiency is not the primary concern
4. A more direct measure of feature importance is desired

Both ScoreCAM and AblationCAM can produce more precise and localized explanations than gradient-based methods in many cases, at the cost of increased computation time.

```mermaid
flowchart TD
    A["Choose CAM Method"] --> B{"Gradients Available?"}
    B -->|"No"| C["Use Perturbation-Based Methods"]
    B -->|"Yes"| D{"Speed Critical?"}
    D -->|"Yes"| E["Use Gradient-Based Methods"]
    D -->|"No"| F{"Explanation Quality?"}
    F -->|"Prioritize"| C
    F -->|"Adequate"| E
    
    C --> G{"Computation Budget?"}
    G -->|"Very Limited"| H["AblationCAM with low ratio"]
    G -->|"Limited"| I["AblationCAM"]
    G -->|"Sufficient"| J["ScoreCAM"]
```

## Implementation Code Map

The following diagram shows how the perturbation-based methods are implemented within the codebase:

```mermaid
classDiagram
    class BaseCAM {
        +forward()
        +get_cam_weights()*
        +get_cam_image()
    }
    
    class ScoreCAM {
        -batch_size: int
        +get_cam_weights()
    }
    
    class AblationCAM {
        -batch_size: int
        -ablation_layer: AblationLayer
        -ratio_channels_to_ablate: float
        +get_cam_weights()
        +save_activation()
        +assemble_ablation_scores()
    }
    
    class AblationLayer {
        +forward()
        +set_next_batch()
        +activations_to_be_ablated()
    }
    
    BaseCAM <|-- ScoreCAM
    BaseCAM <|-- AblationCAM
    AblationCAM --> AblationLayer
```

Sources: [pytorch_grad_cam/score_cam.py:6-15](), [pytorch_grad_cam/ablation_cam.py:27-42]()

## Conclusion

Perturbation-based methods offer a gradient-free approach to generating class activation maps by directly measuring how changes to activations affect model outputs. While more computationally intensive than gradient-based alternatives, they can provide higher quality explanations and work in scenarios where gradients are unavailable or unreliable.

ScoreCAM and AblationCAM represent two different approaches to implementing perturbation-based explanations, with ScoreCAM being conceptually simpler but potentially more computationally expensive, and AblationCAM offering more optimization opportunities at the cost of implementation complexity.

---

# Page: Factorization-Based Methods

# Factorization-Based Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_grad_cam/eigen_cam.py](pytorch_grad_cam/eigen_cam.py)
- [pytorch_grad_cam/eigen_grad_cam.py](pytorch_grad_cam/eigen_grad_cam.py)
- [pytorch_grad_cam/kpca_cam.py](pytorch_grad_cam/kpca_cam.py)
- [pytorch_grad_cam/utils/svd_on_activations.py](pytorch_grad_cam/utils/svd_on_activations.py)

</details>



This page documents the factorization-based Class Activation Mapping (CAM) methods implemented in the pytorch-grad-cam library. These methods use dimensionality reduction techniques such as Singular Value Decomposition (SVD) and Kernel Principal Component Analysis (KPCA) to generate explanatory heatmaps from network activations. For gradient-based methods like GradCAM, see [Gradient-Based Methods](#3.1), and for perturbation-based approaches, see [Perturbation-Based Methods](#3.2).

## Overview of Factorization-Based CAM Methods

Factorization-based methods represent an alternative approach to generating class activation maps by identifying dominant patterns in activation tensors rather than relying on direct gradient information or expensive perturbation techniques.

```mermaid
flowchart TD
    A["Input Image"] --> B["Model Forward Pass"]
    B --> C["Extract Target Layer Activations"]
    C --> D{"Method Selection"}
    D -->|"EigenCAM"| E1["SVD on Activations"]
    D -->|"EigenGradCAM"| E2["SVD on Activations × Gradients"]
    D -->|"KPCA_CAM"| E3["Kernel PCA on Activations"]
    E1 --> F["Project to First Principal Component"]
    E2 --> F
    E3 --> F
    F --> G["Generate Heatmap"]
    G --> H["Visualization"]
```

Sources: [pytorch_grad_cam/eigen_cam.py](), [pytorch_grad_cam/eigen_grad_cam.py](), [pytorch_grad_cam/kpca_cam.py]()

## Implemented Methods

The library implements three factorization-based methods, each using different mathematical approaches for dimensionality reduction.

### EigenCAM

EigenCAM performs Singular Value Decomposition (SVD) on layer activations to extract the most important spatial patterns without requiring gradients. This makes it useful for quick visualizations and models where gradient computation is problematic.

```mermaid
classDiagram
    class BaseCAM {
        +model
        +target_layers
        +get_cam_image()*
    }
    class EigenCAM {
        +__init__(model, target_layers, reshape_transform)
        +get_cam_image(input_tensor, target_layer, target_category, activations, grads, eigen_smooth)
    }
    BaseCAM <|-- EigenCAM
    EigenCAM --> "get_2d_projection()" : calls
```

Sources: [pytorch_grad_cam/eigen_cam.py]()

Implementation details:
- Inherits from `BaseCAM` with `uses_gradients=False`
- Referenced paper: https://arxiv.org/abs/2008.00299
- Simply passes activations to the `get_2d_projection` function

### EigenGradCAM

EigenGradCAM extends the EigenCAM concept by incorporating gradient information. It multiplies activations with gradients before applying SVD, combining the benefits of gradient-based methods with factorization techniques.

```mermaid
classDiagram
    class BaseCAM {
        +model
        +target_layers
        +get_cam_image()*
    }
    class EigenGradCAM {
        +__init__(model, target_layers, reshape_transform)
        +get_cam_image(input_tensor, target_layer, target_category, activations, grads, eigen_smooth)
    }
    BaseCAM <|-- EigenGradCAM
    EigenGradCAM --> "get_2d_projection()" : calls
```

Sources: [pytorch_grad_cam/eigen_grad_cam.py]()

Implementation details:
- Similar to EigenCAM but uses gradients
- Passes `grads * activations` to `get_2d_projection`

### KPCA_CAM

KPCA_CAM uses Kernel Principal Component Analysis instead of SVD. This allows for capturing non-linear relationships in the activation space by implicitly mapping the features to a higher-dimensional space.

```mermaid
classDiagram
    class BaseCAM {
        +model
        +target_layers
        +get_cam_image()*
    }
    class KPCA_CAM {
        +kernel: string
        +gamma: float
        +__init__(model, target_layers, reshape_transform, kernel, gamma)
        +get_cam_image(input_tensor, target_layer, target_category, activations, grads, eigen_smooth)
    }
    BaseCAM <|-- KPCA_CAM
    KPCA_CAM --> "get_2d_projection_kernel()" : calls
```

Sources: [pytorch_grad_cam/kpca_cam.py]()

Implementation details:
- Inherits from `BaseCAM` with `uses_gradients=False`
- Configurable kernel function (default: 'sigmoid')
- Optional gamma parameter for controlling kernel scaling
- Uses scikit-learn's KernelPCA implementation

## Technical Implementation

The actual dimensionality reduction and projection operations are implemented in the `svd_on_activations.py` utility file.

### SVD Implementation

```mermaid
flowchart LR
    A["Activation Batch"] --> B["Reshape to 2D Matrix"]
    B --> C["Center Data"]
    C --> D["Apply SVD"]
    D --> E["Project Using First Right Singular Vector"]
    E --> F["Reshape to Original Spatial Dimensions"]
```

The implementation details of `get_2d_projection`:

1. Reshape activations to a 2D matrix (features × spatial dimensions)
2. Center the data by subtracting the mean
3. Apply SVD to get U, S, and VT matrices
4. Project the reshaped activations onto the first right singular vector
5. Reshape the projection back to the original spatial dimensions

Sources: [pytorch_grad_cam/utils/svd_on_activations.py:5-20]()

### KPCA Implementation

```mermaid
flowchart LR
    A["Activation Batch"] --> B["Reshape to 2D Matrix"]
    B --> C["Center Data"]
    C --> D["Apply Kernel PCA\n(n_components=1)"]
    D --> E["Reshape to Original Spatial Dimensions"]
```

The implementation details of `get_2d_projection_kernel`:

1. Reshape activations to a 2D matrix (features × spatial dimensions)
2. Center the data by subtracting the mean
3. Create a KernelPCA object with specified kernel and gamma
4. Fit and transform the data to get projections
5. Reshape the projection back to the original spatial dimensions

Sources: [pytorch_grad_cam/utils/svd_on_activations.py:24-35]()

## Mathematical Basis

The factorization-based methods rely on the following mathematical concepts:

### SVD (Used in EigenCAM and EigenGradCAM)

For a matrix A, SVD decomposes it as:
```
A = U × Σ × V^T
```

Where:
- U contains left singular vectors
- Σ is a diagonal matrix of singular values
- V^T contains right singular vectors

In the implementation, we project the activations onto the first right singular vector (the first row of V^T):
```
projection = A × V^T[0, :]
```

### Kernel PCA (Used in KPCA_CAM)

Kernel PCA extends PCA to capture non-linear patterns by:

1. Implicitly mapping data to a higher-dimensional feature space using a kernel function
2. Performing PCA in this implicit feature space
3. Projecting back to get the principal components

Common kernel functions include:
- Linear: K(x, y) = x^T y
- RBF (Gaussian): K(x, y) = exp(-γ ‖x - y‖²)
- Sigmoid: K(x, y) = tanh(γ x^T y + r)

## Comparison Table

| Method | Uses Gradients | Core Technique | Advantages | Use Cases |
|--------|---------------|---------------|------------|-----------|
| EigenCAM | No | SVD on activations | Fast, no need for backpropagation | Quick visualization, models where gradients are unavailable |
| EigenGradCAM | Yes | SVD on activations × gradients | Combines gradient info with factorization | Better class specificity |
| KPCA_CAM | No | Kernel PCA on activations | Can capture non-linear patterns | Complex feature relationships |

Sources: [pytorch_grad_cam/eigen_cam.py](), [pytorch_grad_cam/eigen_grad_cam.py](), [pytorch_grad_cam/kpca_cam.py]()

## Usage Example

Here's how to use these methods in typical scenarios:

```python
from pytorch_grad_cam import EigenCAM, EigenGradCAM, KPCA_CAM
from pytorch_grad_cam.utils.image import show_cam_on_image

# For EigenCAM (no gradients required)
cam = EigenCAM(model=model, target_layers=[target_layer], reshape_transform=None)

# For EigenGradCAM (uses gradients)
cam = EigenGradCAM(model=model, target_layers=[target_layer], reshape_transform=None)

# For KPCA_CAM with custom kernel
cam = KPCA_CAM(model=model, target_layers=[target_layer], 
               reshape_transform=None, kernel='rbf', gamma=0.1)

# Generate the CAM
grayscale_cam = cam(input_tensor=input_tensor, target_category=None)

# Visualize
visualization = show_cam_on_image(rgb_img, grayscale_cam[0])
```

## Integration with BaseCAM Framework

The factorization-based methods are fully integrated with the pytorch-grad-cam framework through the `BaseCAM` abstract class:

```mermaid
classDiagram
    class BaseCAM {
        +model
        +target_layers
        +reshape_transform
        +uses_gradients
        +forward()
        +get_cam_weights()*
        +get_cam_image()*
    }
    class EigenCAM {
        +get_cam_image()
    }
    class EigenGradCAM {
        +get_cam_image()
    }
    class KPCA_CAM {
        +kernel
        +gamma
        +get_cam_image()
    }
    BaseCAM <|-- EigenCAM
    BaseCAM <|-- EigenGradCAM
    BaseCAM <|-- KPCA_CAM
    note for EigenCAM "Uses SVD on activations"
    note for EigenGradCAM "Uses SVD on activations × gradients"
    note for KPCA_CAM "Uses Kernel PCA on activations"
```

Sources: [pytorch_grad_cam/eigen_cam.py](), [pytorch_grad_cam/eigen_grad_cam.py](), [pytorch_grad_cam/kpca_cam.py]()

## Summary

Factorization-based CAM methods provide alternative approaches to generating explanatory heatmaps by leveraging dimensionality reduction techniques. These methods can be particularly useful when:

1. Gradient computation is problematic or expensive
2. You want to capture the most dominant spatial patterns directly from activations
3. Non-linear relationships in the activation space need to be considered (KPCA_CAM)

Unlike gradient-based methods that weight activations by importance derived from gradients, these methods directly extract the most important activation patterns through matrix factorization techniques.

---

# Page: Specialized Methods

# Specialized Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_grad_cam/finer_cam.py](pytorch_grad_cam/finer_cam.py)
- [pytorch_grad_cam/metrics/cam_mult_image.py](pytorch_grad_cam/metrics/cam_mult_image.py)
- [pytorch_grad_cam/random_cam.py](pytorch_grad_cam/random_cam.py)
- [pytorch_grad_cam/sobel_cam.py](pytorch_grad_cam/sobel_cam.py)
- [pytorch_grad_cam/utils/model_targets.py](pytorch_grad_cam/utils/model_targets.py)

</details>



This page documents the specialized Class Activation Mapping (CAM) methods implemented in the pytorch-grad-cam library. These methods extend beyond the common gradient-based, perturbation-based, and factorization-based approaches covered in previous sections ([Gradient-Based Methods](#3.1), [Perturbation-Based Methods](#3.2), and [Factorization-Based Methods](#3.3)). The specialized methods implement unique techniques tailored for specific use cases or experimental approaches.

## FinerCAM

FinerCAM is a specialized CAM method that extends any existing base CAM method (such as GradCAM) by implementing a comparative approach between categories. It focuses on contrasting a main category against specified comparison categories to provide more discriminative visualizations.

### Implementation Details

FinerCAM does not inherit from `BaseCAM` directly but rather wraps around any existing CAM method:

```mermaid
classDiagram
    class FinerCAM {
        +base_cam
        +compute_input_gradient
        +uses_gradients
        +__call__()
        +forward()
    }
    
    class BaseCAM {
        +model
        +target_layers
        +reshape_transform
        +compute_cam_per_layer()
        +aggregate_multi_layers()
    }
    
    class GradCAM {
        +get_cam_weights()
    }
    
    BaseCAM <|-- GradCAM
    FinerCAM o-- BaseCAM : wraps
```

The key components of FinerCAM include:

1. **Base Method Wrapping**: FinerCAM acts as a wrapper around any CAM method (default is GradCAM)
2. **Category Contrast**: Computes differences between a main category and comparison categories
3. **Weighted Targets**: Uses the `FinerWeightedTarget` class to assign importance to different comparison categories

Sources: [pytorch_grad_cam/finer_cam.py:8-51]()

### FinerWeightedTarget

Central to FinerCAM's operation is the `FinerWeightedTarget` class, which calculates the weighted difference between the main category and comparison categories:

```mermaid
flowchart TD
    A["Input: model output"] --> B["Compute softmax probabilities"]
    B --> C["Extract main category score"]
    B --> D["Extract comparison category scores"]
    C --> E["Calculate weighted difference"]
    D --> E
    E --> F["Return weighted target score"]
    
    subgraph Parameters
        P1["main_category: int"]
        P2["comparison_categories: List[int]"]
        P3["alpha: float - comparison strength"]
    end
```

The target calculates:

```
target = Σ(w_i * (main_score - alpha * comparison_score_i)) / Σ(w_i)
```

where `w_i` are the softmax probabilities for each comparison category.

Sources: [pytorch_grad_cam/utils/model_targets.py:123-147]()

### Usage

FinerCAM is initialized with:
- Model
- Target layers
- An optional reshape transform
- A base CAM method (defaults to GradCAM)

```python
# Example initialization
finer_cam = FinerCAM(
    model=model,
    target_layers=[model.layer4[-1]],
    reshape_transform=None,
    base_method=GradCAM
)
```

When calling FinerCAM, you can specify:
- The main category to visualize
- Comparison categories (by default uses the top k similar categories)
- Alpha parameter that controls the strength of comparison

Sources: [pytorch_grad_cam/finer_cam.py:8-19](), [pytorch_grad_cam/finer_cam.py:24-38]()

## RandomCAM

RandomCAM is a simple CAM method that uses random weights instead of weights calculated from gradients or other techniques. It serves primarily as a baseline or a control in experiments evaluating CAM methods.

### Implementation Details

RandomCAM extends the `BaseCAM` class and overrides the `get_cam_weights` method to return randomly generated weights:

```mermaid
classDiagram
    class BaseCAM {
        +model
        +target_layers
        +reshape_transform
        +get_cam_weights()* 
        +get_cam_image()
        +forward()
    }
    
    class RandomCAM {
        +get_cam_weights()
    }
    
    BaseCAM <|-- RandomCAM
```

The key implementation detail is the `get_cam_weights` method, which returns uniform random values between -1 and 1:

```python
def get_cam_weights(self, input_tensor, target_layer, target_category, activations, grads):
    return np.random.uniform(-1, 1, size=(grads.shape[0], grads.shape[1]))
```

Sources: [pytorch_grad_cam/random_cam.py:1-21]()

## SobelCAM

SobelCAM implements a CAM method based on classical computer vision edge detection using the Sobel operator. Unlike other CAM methods which rely on model activations and gradients, SobelCAM operates directly on the input image.

### Implementation Details

SobelCAM applies the Sobel operator to detect edges in both horizontal and vertical directions, then combines them to create a gradient magnitude map:

```mermaid
flowchart TD
    A["Input: RGB Image"] --> B["Convert to grayscale"]
    B --> C["Apply Sobel X gradient"]
    B --> D["Apply Sobel Y gradient"]
    C --> E["Get absolute X gradient"]
    D --> F["Get absolute Y gradient"]
    E --> G["Combine gradients (weighted average)"]
    F --> G
    G --> H["Output: Gradient magnitude map"]
```

Sources: [pytorch_grad_cam/sobel_cam.py:1-12]()

## Performance Evaluation

When using specialized methods, it's important to evaluate their performance. The library provides metrics specifically designed to assess CAM methods:

### CamMultImageConfidenceChange

This metric evaluates how multiplying the input image with the CAM affects the model's confidence in its prediction:

```mermaid
flowchart LR
    A["Original Image"] --> C["Original Confidence"]
    A --> B["Image × CAM"]
    B --> D["Modified Confidence"]
    C --> E["Confidence Change"]
    D --> E
```

Two specific derived metrics are provided:

1. **DropInConfidence**: Measures how much the confidence drops when the CAM is applied (higher is better)
2. **IncreaseInConfidence**: Binary metric indicating whether confidence increases (should not happen for a good CAM)

Sources: [pytorch_grad_cam/metrics/cam_mult_image.py:1-37]()

## When to Use Specialized Methods

| Method | Best Use Case | Advantages | Limitations |
|--------|--------------|------------|-------------|
| FinerCAM | When contrasting between similar classes is important | Provides more discriminative visualizations by comparing with similar categories | Requires specifying comparison categories |
| RandomCAM | As a baseline for experimental evaluation | Simple implementation, useful as a control | Not intended for actual explanations |
| SobelCAM | When model-independent edge detection is desired | Works without model access, focuses on edge features | Ignores model's decision-making process |

## Integration with Core Architecture

Specialized methods integrate with the pytorch-grad-cam core architecture in different ways:

```mermaid
graph TD
    subgraph Core["Core Architecture"]
        BaseCAM["BaseCAM Abstract Class"]
        ActGrad["ActivationsAndGradients"]
    end
    
    subgraph Specialized["Specialized Methods"]
        RandomCAM["RandomCAM"] --> BaseCAM
        SobelCAM["SobelCAM (standalone)"]
        FinerCAM["FinerCAM"] --> ActGrad
        FinerWeightedTarget["FinerWeightedTarget"]
    end
    
    subgraph Evaluation["Evaluation Metrics"]
        CamMultImage["CamMultImageConfidenceChange"]
        DropIn["DropInConfidence"]
        Increase["IncreaseInConfidence"]
    end
    
    FinerCAM --> FinerWeightedTarget
    CamMultImage --> DropIn
    CamMultImage --> Increase
```

While RandomCAM extends the BaseCAM class directly, FinerCAM takes a more compositional approach by wrapping an existing CAM method. SobelCAM operates independently of the CAM architecture, providing a computer vision-based alternative to model-based explanations.

Sources: [pytorch_grad_cam/finer_cam.py:8-11](), [pytorch_grad_cam/random_cam.py:5-13]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/multiorgan_segmentation.gif](examples/multiorgan_segmentation.gif)
- [pytorch_grad_cam/finer_cam.py](pytorch_grad_cam/finer_cam.py)
- [pytorch_grad_cam/utils/__init__.py](pytorch_grad_cam/utils/__init__.py)
- [pytorch_grad_cam/utils/image.py](pytorch_grad_cam/utils/image.py)
- [pytorch_grad_cam/utils/model_targets.py](pytorch_grad_cam/utils/model_targets.py)

</details>



## Overview

The Utilities module provides essential supporting functionality for the PyTorch Grad-CAM library. It offers tools for image processing, model target specification, and architecture-specific adaptations that enable the core CAM methods to work across different model architectures and computer vision tasks.

This page covers the utility components that support the CAM generation process. For information about the core CAM methods themselves, see [CAM Methods](#3).

```mermaid
graph TD
    subgraph "Utilities Module"
        direction TB
        ImageUtils["Image Utilities"]
        ModelTargets["Model Targets"]
        ReshapeTransforms["Reshape Transforms"]
    end
    
    subgraph "Core Components"
        direction TB
        BaseCAM["BaseCAM"]
        CAMMethods["CAM Methods"]
    end
    
    subgraph "Applications"
        direction TB
        CNNs["CNNs"]
        ViT["Vision Transformers"]
        ObjectDetection["Object Detection"]
        Segmentation["Semantic Segmentation"]
    end
    
    BaseCAM --> CAMMethods
    CAMMethods --> |"uses"| ImageUtils
    CAMMethods --> |"uses"| ModelTargets
    CAMMethods --> |"uses"| ReshapeTransforms
    
    ImageUtils --> |"supports"| Applications
    ModelTargets --> |"enables"| Applications
    ReshapeTransforms --> |"adapts for"| Applications
```

Diagram: Utilities Module in the PyTorch Grad-CAM Ecosystem

Sources: [pytorch_grad_cam/utils/__init__.py:1-5]()

## Image Utilities

The image utilities provide functions for preprocessing input images, processing CAM outputs, and visualizing the results. These functions handle the conversion between different image formats, normalization, and overlay of heatmaps onto original images.

### Key Image Utility Functions

```mermaid
flowchart LR
    subgraph "Image Processing Flow"
        direction LR
        A["Input Image"] --> B["preprocess_image()"]
        B --> C["Model Forward/Backward Pass"]
        C --> D["CAM Generation"]
        D --> E["scale_cam_image()"]
        E --> F["show_cam_on_image()"]
        F --> G["Visualization Output"]
    end
```

Diagram: Image Processing Flow in PyTorch Grad-CAM

| Function | Purpose |
|----------|---------|
| `preprocess_image` | Converts an image to a tensor and applies normalization |
| `deprocess_image` | Converts a tensor back to a displayable image format |
| `show_cam_on_image` | Overlays a CAM heatmap onto the original image |
| `scale_cam_image` | Scales CAM values to the range [0, 1] and resizes to match target dimensions |
| `create_labels_legend` | Creates text labels for concept visualization |
| `show_factorization_on_image` | Visualizes multiple concept activations on an image (used with Deep Feature Factorization) |

#### Example Usage Pattern

1. Preprocess the input image using `preprocess_image`
2. Generate CAM using a CAM method
3. Scale the CAM output using `scale_cam_image`
4. Visualize the result using `show_cam_on_image`

Sources: [pytorch_grad_cam/utils/image.py:14-190]()

## Model Targets

Model targets define how gradients are computed during the backward pass. They specify which outputs to use for gradient calculation, enabling CAM methods to work with different model architectures and vision tasks.

```mermaid
classDiagram
    class ClassifierOutputTarget {
        +category: int
        +__call__(model_output)
    }
    
    class ClassifierOutputSoftmaxTarget {
        +category: int
        +__call__(model_output)
    }
    
    class ClassifierOutputReST {
        +category: int
        +__call__(model_output)
    }
    
    class BinaryClassifierOutputTarget {
        +category: int
        +__call__(model_output)
    }
    
    class SemanticSegmentationTarget {
        +category: int
        +mask: tensor
        +__call__(model_output)
    }
    
    class FasterRCNNBoxScoreTarget {
        +labels: list
        +bounding_boxes: list
        +iou_threshold: float
        +__call__(model_outputs)
    }
    
    class FinerWeightedTarget {
        +main_category: int
        +comparison_categories: list
        +alpha: float
        +__call__(model_output)
    }
```

Diagram: Model Target Classes in PyTorch Grad-CAM

### Target Types

| Target Class | Purpose |
|--------------|---------|
| `ClassifierOutputTarget` | Basic target for classification models, selects raw logits for a specified category |
| `ClassifierOutputSoftmaxTarget` | Applies softmax to outputs before selecting the category |
| `ClassifierOutputReST` | Uses both pre-softmax and post-softmax outputs (ReShape & Texture method) |
| `BinaryClassifierOutputTarget` | For binary classification tasks |
| `SoftmaxOutputTarget` | Returns softmax of all outputs |
| `RawScoresOutputTarget` | Returns raw model outputs |
| `SemanticSegmentationTarget` | For semantic segmentation models, uses a spatial mask |
| `FasterRCNNBoxScoreTarget` | For object detection models like Faster R-CNN, handles bounding boxes |
| `FinerWeightedTarget` | Used by FinerCAM, compares main category with similar categories |

Sources: [pytorch_grad_cam/utils/model_targets.py:1-147](), [pytorch_grad_cam/finer_cam.py:6-37]()

## Reshape Transforms

Reshape transforms adapt the activations extracted from different model architectures to a format suitable for CAM generation. These are essential for making CAM methods work with architectures like Vision Transformers, which have different activation shapes than traditional CNNs.

```mermaid
flowchart TD
    subgraph "Architecture Adaptation"
        direction TB
        A["Model Activations"] --> B["Reshape Transform"]
        B --> C["CAM-Compatible Format"]
    end
    
    subgraph "Common Transforms"
        direction TB
        CNN["CNN\n(No transform needed)"]
        ViT["Vision Transformer\n(reshape_transform_vit)"]
        RCNN["Faster R-CNN\n(reshape_transform_detection)"]
    end
    
    CNN --> |"direct use"| A
    ViT --> |"requires"| B
    RCNN --> |"requires"| B
```

Diagram: Reshape Transforms for Different Architectures

While CNNs typically produce activations in a format directly usable by CAM methods, other architectures require specific transformations:

- **Vision Transformers**: Require reshaping token-based activations to spatial feature maps
- **Object Detection Models**: Need to extract and reshape relevant feature maps
- **Hugging Face Models**: Often need custom transforms based on the specific architecture

The reshape transforms module provides these specialized functions to ensure CAM methods work across different model types.

Sources: [pytorch_grad_cam/utils/__init__.py:4]()

## Common Workflows

The utilities components are typically used together in specific workflows. Here's a detailed look at how they integrate with the core CAM generation process:

```mermaid
sequenceDiagram
    participant App as Application
    participant CAM as CAM Method
    participant ImgUtil as Image Utilities
    participant Target as Model Targets
    participant Transform as Reshape Transforms
    
    App->>ImgUtil: preprocess_image(img)
    ImgUtil-->>App: input_tensor
    
    App->>Target: Create target(category_idx)
    Target-->>App: target
    
    opt Non-CNN Architecture
        App->>Transform: Create reshape_transform
        Transform-->>App: reshape_function
    end
    
    App->>CAM: Create CAM(model, target_layers, reshape_transform)
    App->>CAM: __call__(input_tensor, target)
    
    CAM->>CAM: Forward & backward pass
    CAM->>CAM: Generate CAM
    CAM-->>App: cam_output
    
    App->>ImgUtil: show_cam_on_image(img, cam_output)
    ImgUtil-->>App: visualization
```

Diagram: Typical CAM Generation Workflow with Utilities

### Workflow Example for an Image Classifier

1. Preprocess the input image using `preprocess_image`
2. Create an appropriate target (e.g., `ClassifierOutputTarget` for classification)
3. Optionally define a reshape transform if using a non-CNN architecture
4. Initialize the CAM method with the model, target layers, and reshape transform
5. Call the CAM method with the input tensor and target
6. Visualize the result using `show_cam_on_image`

This workflow demonstrates how the different utility components work together to support the CAM generation process across different model architectures and vision tasks.

Sources: [pytorch_grad_cam/utils/image.py:14-190](), [pytorch_grad_cam/utils/model_targets.py:1-147]()

## Integration with FinerCAM

FinerCAM is a specialized CAM method that leverages the utility components in a unique way:

```mermaid
flowchart TD
    subgraph "FinerCAM Integration"
        direction TB
        FinerCAM["FinerCAM"] --> |"uses"| BaseMethod["Base CAM Method"]
        FinerCAM --> |"creates"| FWT["FinerWeightedTarget"]
        FWT --> |"compares categories"| ModelOutput["Model Output"]
        FWT --> |"passed to"| BaseMethod
    end
```

Diagram: FinerCAM Integration with Utilities

FinerCAM creates `FinerWeightedTarget` instances that compare the main category with similar categories, enabling more focused and accurate attention maps. It demonstrates how the utility components can be extended and integrated in advanced ways.

Sources: [pytorch_grad_cam/finer_cam.py:1-52]()

## Summary

The Utilities module provides essential supporting functionality for PyTorch Grad-CAM:

- **Image Utilities**: Handle preprocessing, scaling, and visualization
- **Model Targets**: Define gradient targets for different architectures and tasks
- **Reshape Transforms**: Adapt activations from various architectures to CAM-compatible formats

These components work together to enable CAM methods to work seamlessly across different model architectures and computer vision tasks. They form a flexible foundation that can be extended to support new architectures and use cases.

---

# Page: Image Utilities

# Image Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/multiorgan_segmentation.gif](examples/multiorgan_segmentation.gif)
- [pytorch_grad_cam/utils/__init__.py](pytorch_grad_cam/utils/__init__.py)
- [pytorch_grad_cam/utils/image.py](pytorch_grad_cam/utils/image.py)

</details>



## Purpose and Scope

The Image Utilities module provides essential functionality for processing input images and visualizing the output of Class Activation Mapping (CAM) methods in the pytorch-grad-cam library. This module handles image preprocessing for model input, conversion of CAM heatmaps into visual representations, and overlaying these visualizations onto original images to create interpretable results. This document details the image processing utilities that support the core CAM functionality (for information about CAM methods themselves, see [CAM Methods](#3)).

## Key Components and Workflow

The Image Utilities module sits at both the input and output stages of the CAM pipeline, handling the preparation of images for model inference and the visualization of resulting activation maps.

```mermaid
flowchart LR
    subgraph "Image Utilities"
        direction TB
        A["preprocess_image()"] --> B["Input Tensor"]
        E["CAM Result"] --> F["scale_cam_image()"]
        F --> G["show_cam_on_image()"]
        G --> H["Visualization"]
    end
    
    B --> C["Model + CAM Method"]
    C --> E
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
    style H fill:#f9f9f9
```

Sources: [pytorch_grad_cam/utils/image.py:14-22](), [pytorch_grad_cam/utils/image.py:35-66](), [pytorch_grad_cam/utils/image.py:162-177]()

## Image Preprocessing and Deprocessing

### Preprocessing

The `preprocess_image` function converts raw images to normalized tensors ready for model inference.

```mermaid
flowchart LR
    A["Input Image"] --> B["ToTensor()"]
    B --> C["Normalize()"]
    C --> D["Unsqueeze(0)"]
    D --> E["Batch-Ready Tensor"]
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
```

Function signature:
```python
preprocess_image(img: np.ndarray, mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5]) -> torch.Tensor
```

The function:
1. Takes a NumPy array representing an image
2. Applies the PyTorch `ToTensor` transform to convert to tensor format
3. Normalizes the tensor using provided mean and standard deviation values
4. Adds a batch dimension with `unsqueeze(0)`
5. Returns the preprocessed tensor ready for model inference

Sources: [pytorch_grad_cam/utils/image.py:14-22]()

### Deprocessing

The `deprocess_image` function performs the inverse operation, converting processed tensors back to displayable images.

Function signature:
```python
deprocess_image(img)
```

The function normalizes the image by:
1. Subtracting the mean
2. Dividing by standard deviation
3. Scaling, shifting, and clipping values to the range [0, 1]
4. Converting to 8-bit unsigned integer format

Sources: [pytorch_grad_cam/utils/image.py:25-32]()

## CAM Visualization

The most important utility for visualization is `show_cam_on_image`, which overlays CAM heatmaps on original images.

```mermaid
flowchart TD
    A["Input Image"] --> E["Overlay Process"]
    B["CAM Mask"] --> C["Apply Colormap"]
    C --> D["Convert to RGB (if needed)"]
    D --> E
    E --> F["Weighted Addition"]
    F --> G["Final Visualization"]
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
```

Function signature:
```python
show_cam_on_image(img: np.ndarray, mask: np.ndarray, use_rgb: bool = False, 
                  colormap: int = cv2.COLORMAP_JET, image_weight: float = 0.5) -> np.ndarray
```

The function:
1. Applies a colormap to the CAM mask (default: `cv2.COLORMAP_JET`)
2. Converts the colormap from BGR to RGB if `use_rgb` is True
3. Performs a weighted addition of the original image and colored heatmap
4. Returns the visualization as an 8-bit RGB image

The `image_weight` parameter controls the transparency of the overlay, with higher values giving more emphasis to the original image.

Sources: [pytorch_grad_cam/utils/image.py:35-66]()

## Factorization Visualization

For methods that produce multiple components (like Deep Feature Factorization), the `show_factorization_on_image` function provides a way to visualize different components with distinct colors.

```mermaid
flowchart TD
    A["Input Image"] --> J["Weighted Addition"]
    B["Component Explanations"] --> C["Find Max Component per Pixel"]
    C --> D["Create Colored Masks"]
    D --> E["Apply HSV Modulation"]
    E --> F["Combine Masks"]
    F --> J
    J --> K["Visualization"]
    G["Component Labels"] --> H["Create Legend"]
    H --> I["Combine with Visualization"]
    K --> I
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#f9f9f9
    style H fill:#f9f9f9
    style I fill:#f9f9f9
    style J fill:#f9f9f9
    style K fill:#f9f9f9
```

Function signature:
```python
show_factorization_on_image(img: np.ndarray, explanations: np.ndarray, colors: List[np.ndarray] = None,
                           image_weight: float = 0.5, concept_labels: List = None) -> np.ndarray
```

Key aspects:
1. Each component is assigned a distinct color
2. Component intensity modulates the color's value (V) in HSV space
3. For overlapping areas, the component with the highest value is displayed
4. Optionally creates a legend showing component labels and their corresponding colors

Sources: [pytorch_grad_cam/utils/image.py:85-159]()

## Scaling Utilities

Two scaling functions are provided to handle resizing of CAM outputs:

### 1. `scale_cam_image`

Function signature:
```python
scale_cam_image(cam, target_size=None)
```

This function:
1. Normalizes each CAM image to the range [0, 1]
2. Optionally resizes to a target size using either `cv2.resize` (for 2D) or `scipy.ndimage.zoom` (for higher dimensions)

Sources: [pytorch_grad_cam/utils/image.py:162-177]()

### 2. `scale_accross_batch_and_channels`

Function signature:
```python
scale_accross_batch_and_channels(tensor, target_size)
```

This function handles scaling for tensors with batch and channel dimensions by:
1. Reshaping to combine batch and channel dimensions
2. Calling `scale_cam_image` on the reshaped tensor
3. Reshaping back to the original batch and channel structure with new spatial dimensions

Sources: [pytorch_grad_cam/utils/image.py:180-190]()

## Integration with CAM Methods

The image utilities are integrated into the CAM method workflow at both input and output stages:

```mermaid
sequenceDiagram
    participant Client
    participant ImgUtils as "Image Utilities"
    participant CAM as "CAM Method"
    participant Model
    
    Client->>ImgUtils: preprocess_image(img)
    ImgUtils->>Client: input_tensor
    Client->>CAM: __call__(input_tensor, target_category)
    CAM->>Model: forward(input_tensor)
    Model-->>CAM: activations
    CAM->>Model: backward(target)
    Model-->>CAM: gradients
    CAM->>CAM: compute_cam
    CAM->>ImgUtils: scale_cam_image(cam)
    ImgUtils-->>CAM: scaled_cam
    CAM-->>Client: cam_result
    Client->>ImgUtils: show_cam_on_image(orig_img, cam_result)
    ImgUtils-->>Client: visualization
```

Sources: [pytorch_grad_cam/utils/image.py:14-22](), [pytorch_grad_cam/utils/image.py:35-66](), [pytorch_grad_cam/utils/image.py:162-177]()

## Usage Examples

### Basic CAM Visualization

A typical workflow using these utilities:

1. Preprocess the input image:
   ```python
   input_tensor = preprocess_image(img, mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
   ```

2. Run the CAM method:
   ```python
   cam_result = cam_method(input_tensor, target_category)
   ```

3. Create visualization:
   ```python
   visualization = show_cam_on_image(img / 255.0, cam_result, use_rgb=True)
   ```

### Factorization Visualization

For methods that produce multiple components:

```python
component_visualizations = show_factorization_on_image(
    img / 255.0, 
    component_results,
    concept_labels=["Component 1", "Component 2", "Component 3"]
)
```

## Summary

The Image Utilities module provides the essential image processing functionality that makes the pytorch-grad-cam library user-friendly and interpretable. These utilities handle the conversion between different image formats and create visual representations that help users understand their model's decision-making process.

The module forms a crucial part of the visualization pipeline, sitting at both the input stage (preprocessing images for model consumption) and the output stage (creating human-interpretable visualizations of model attention).

---

# Page: Model Targets

# Model Targets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_grad_cam/finer_cam.py](pytorch_grad_cam/finer_cam.py)
- [pytorch_grad_cam/utils/model_targets.py](pytorch_grad_cam/utils/model_targets.py)

</details>



## Purpose and Scope

This document describes the Model Targets subsystem of PyTorch Grad-CAM, which provides a flexible interface for specifying what outputs from a neural network should be used for generating class activation maps. Model targets define how to extract and process the model's output logits to compute gradients during the CAM generation process. Different model architectures and computer vision tasks require different target specifications, and this subsystem addresses that need.

For information about the base CAM implementation that uses these targets, see [BaseCAM Class](#2.1). For details on visualizing the resulting heatmaps, see [Image Utilities](#4.1).

## Role in the Architecture

Model targets serve as a bridge between the model's output and the CAM generation process. They extract specific signals from the model output that should be visualized.

```mermaid
flowchart TD
    A["Input Image"] --> B["Model"]
    B --> C["Model Output\n(logits, boxes, etc.)"]
    C --> D["Model Target"]
    D --> E["Target Signal\n(scalar for backprop)"]
    E --> F["Gradient Computation"]
    F --> G["CAM Generation"]
    
    subgraph "Model Target Types"
        H["Classification Targets"]
        I["Segmentation Targets"]
        J["Object Detection Targets"]
        K["Custom Targets"]
    end
    
    D --- H & I & J & K
```

The model target transforms the raw model output into a scalar value that can be used for backpropagation. This step is crucial because it determines what aspects of the model's behavior will be visualized.

Sources: [pytorch_grad_cam/utils/model_targets.py:6-121](). 

## Target Class Hierarchy

Model targets are implemented as callable classes that process the model output in different ways.

```mermaid
classDiagram
    class ModelTarget {
        <<interface>>
        +__call__(model_output)
    }

    class ClassifierOutputTarget {
        -category: int
        +__call__(model_output)
    }

    class ClassifierOutputSoftmaxTarget {
        -category: int
        +__call__(model_output)
    }
    
    class ClassifierOutputReST {
        -category: int
        +__call__(model_output)
    }

    class BinaryClassifierOutputTarget {
        -category: int
        +__call__(model_output)
    }

    class SoftmaxOutputTarget {
        +__call__(model_output)
    }

    class RawScoresOutputTarget {
        +__call__(model_output)
    }

    class SemanticSegmentationTarget {
        -category: int
        -mask: tensor
        +__call__(model_output)
    }

    class FasterRCNNBoxScoreTarget {
        -labels: list
        -bounding_boxes: list
        -iou_threshold: float
        +__call__(model_output)
    }
    
    class FinerWeightedTarget {
        -main_category: int
        -comparison_categories: list
        -alpha: float
        +__call__(model_output)
    }

    ModelTarget <|.. ClassifierOutputTarget
    ModelTarget <|.. ClassifierOutputSoftmaxTarget
    ModelTarget <|.. ClassifierOutputReST
    ModelTarget <|.. BinaryClassifierOutputTarget
    ModelTarget <|.. SoftmaxOutputTarget
    ModelTarget <|.. RawScoresOutputTarget
    ModelTarget <|.. SemanticSegmentationTarget
    ModelTarget <|.. FasterRCNNBoxScoreTarget
    ModelTarget <|.. FinerWeightedTarget
```

Each target class implements a `__call__` method that takes a model output tensor and returns a scalar or tensor that can be used for gradient computation.

Sources: [pytorch_grad_cam/utils/model_targets.py:6-147]().

## Classification Targets

Classification targets are designed for models that output class probabilities or logits.

### ClassifierOutputTarget

The most basic target that extracts the raw logit value for a specific category.

```python
target = ClassifierOutputTarget(category_id)
scalar_output = target(model_output)  # Returns the logit for the specified category
```

This target handles both batched and unbatched outputs, returning `model_output[category]` for unbatched outputs and `model_output[:, category]` for batched outputs.

Sources: [pytorch_grad_cam/utils/model_targets.py:6-13]().

### ClassifierOutputSoftmaxTarget

Similar to `ClassifierOutputTarget`, but applies softmax to the model output before extracting the category value.

```python
target = ClassifierOutputSoftmaxTarget(category_id)
scalar_output = target(model_output)  # Returns the softmax probability for the specified category
```

This is useful when you want to visualize the model's probability predictions rather than the raw logits.

Sources: [pytorch_grad_cam/utils/model_targets.py:16-23]().

### ClassifierOutputReST

This target implements the ReST (Re-attribute with Softmax and Taylor expansion) method proposed in a recent paper (https://arxiv.org/abs/2501.06261).

```python
target = ClassifierOutputReST(category_id)
scalar_output = target(model_output)  # Uses both pre-softmax and post-softmax values
```

It combines the raw logit value with the cross-entropy loss to provide a more robust signal for gradient computation.

Sources: [pytorch_grad_cam/utils/model_targets.py:26-39]().

### BinaryClassifierOutputTarget

Specialized target for binary classification tasks.

```python
target = BinaryClassifierOutputTarget(category)  # 0 or 1
scalar_output = target(model_output)  # Returns model_output * sign
```

When `category` is 1, the sign is positive, and when `category` is 0, the sign is negative. This essentially flips the sign of the output for the negative class.

Sources: [pytorch_grad_cam/utils/model_targets.py:42-51]().

### General Purpose Targets

Two additional targets provide more general functionality:

- `SoftmaxOutputTarget`: Simply applies softmax to the model output.
- `RawScoresOutputTarget`: Returns the raw model output without any processing.

These can be useful when you want to visualize the model's overall behavior rather than focusing on a specific class.

Sources: [pytorch_grad_cam/utils/model_targets.py:54-67]().

## Segmentation and Detection Targets

These targets are designed for more complex computer vision tasks beyond classification.

### SemanticSegmentationTarget

This target is designed for semantic segmentation models. It takes a binary spatial mask and a category, and returns the sum of the category scores for the pixels in the mask.

```python
target = SemanticSegmentationTarget(category_id, binary_mask)
scalar_output = target(model_output)  # Sum of scores for the category in the masked region
```

This allows you to focus on specific regions of interest in the segmentation output.

Sources: [pytorch_grad_cam/utils/model_targets.py:70-80]().

### FasterRCNNBoxScoreTarget

This target is specific to Faster R-CNN object detection models. It evaluates how well the current detection matches original bounding boxes and labels.

```python
target = FasterRCNNBoxScoreTarget(labels, bounding_boxes, iou_threshold=0.5)
scalar_output = target(model_output)  # Score based on IoU and classification confidence
```

For each specified bounding box and label, it finds the best matching detection and computes a score based on IoU overlap and classification confidence. The total score is the sum of all individual box scores.

Sources: [pytorch_grad_cam/utils/model_targets.py:83-121]().

## Specialized Targets

### FinerWeightedTarget

This target is used by the FinerCAM method to compute a weighted difference between a primary category and a set of comparison categories.

```python
target = FinerWeightedTarget(main_category, comparison_categories, alpha)
scalar_output = target(model_output)  # Weighted difference between main and comparison categories
```

It uses softmax probabilities as weights to compute the difference between the main category and comparison categories, scaled by a factor alpha.

Sources: [pytorch_grad_cam/utils/model_targets.py:123-147](), [pytorch_grad_cam/finer_cam.py:6-39]().

## Usage Flow

The following diagram illustrates how model targets are used in the CAM generation process:

```mermaid
sequenceDiagram
    participant Client
    participant CAM as CAM Method
    participant Target as Model Target
    participant Model

    Client->>CAM: __call__(input_tensor, targets)
    
    CAM->>Model: Forward pass
    Model-->>CAM: model_output
    
    CAM->>Target: target(model_output)
    Target-->>CAM: scalar_output
    
    CAM->>Model: Backward pass using scalar_output
    Model-->>CAM: gradients
    
    CAM->>CAM: Compute CAM using activations and gradients
    CAM-->>Client: CAM heatmap
```

Model targets are passed to CAM methods during the call, and they're used to process the model output to get a scalar value for the backward pass.

Sources: [pytorch_grad_cam/utils/model_targets.py:6-147](), [pytorch_grad_cam/finer_cam.py:16-51]().

## Usage Examples

### Basic Classification

```python
from pytorch_grad_cam.utils.model_targets import ClassifierOutputTarget
from pytorch_grad_cam import GradCAM

# For a standard classification model
target_category = 243  # Specific class ID you want to visualize
target = ClassifierOutputTarget(target_category)

# Create the CAM object
cam = GradCAM(model=model, target_layers=[target_layer])

# Generate the CAM
grayscale_cam = cam(input_tensor=input_tensor, targets=[target])
```

### Object Detection with Faster R-CNN

```python
from pytorch_grad_cam.utils.model_targets import FasterRCNNBoxScoreTarget
from pytorch_grad_cam import GradCAM

# For a Faster R-CNN model
labels = [0, 1]  # Classes of the objects you want to visualize
bounding_boxes = [
    [100, 100, 200, 200],  # Format: [x1, y1, x2, y2]
    [300, 300, 400, 400]
]
target = FasterRCNNBoxScoreTarget(labels, bounding_boxes, iou_threshold=0.5)

# Create the CAM object
cam = GradCAM(model=model, target_layers=[target_layer])

# Generate the CAM
grayscale_cam = cam(input_tensor=input_tensor, targets=[target])
```

### Semantic Segmentation

```python
from pytorch_grad_cam.utils.model_targets import SemanticSegmentationTarget
from pytorch_grad_cam import GradCAM
import numpy as np

# For a semantic segmentation model
category = 1  # Category ID you want to visualize
mask = np.zeros((height, width), dtype=np.uint8)
mask[100:200, 100:200] = 1  # Region of interest
target = SemanticSegmentationTarget(category, mask)

# Create the CAM object
cam = GradCAM(model=model, target_layers=[target_layer])

# Generate the CAM
grayscale_cam = cam(input_tensor=input_tensor, targets=[target])
```

## Summary

Model targets are a critical component in the PyTorch Grad-CAM architecture, providing flexibility in specifying what aspects of a model's output should be visualized. By implementing different target classes for various model architectures and computer vision tasks, the library enables CAM techniques to be applied to a wide range of applications beyond basic image classification.

The target classes in the library range from simple classification targets to specialized targets for segmentation, object detection, and advanced methods like FinerCAM. This extensible design allows the PyTorch Grad-CAM framework to adapt to different model architectures and visualization needs.

---

# Page: Extensions

# Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/yolo_eigencam.png](examples/yolo_eigencam.png)
- [pytorch_grad_cam/guided_backprop.py](pytorch_grad_cam/guided_backprop.py)
- [pytorch_grad_cam/utils/find_layers.py](pytorch_grad_cam/utils/find_layers.py)
- [tutorials/Deep Feature Factorizations.ipynb](tutorials/Deep Feature Factorizations.ipynb)
- [tutorials/EigenCAM for YOLO5.ipynb](tutorials/EigenCAM for YOLO5.ipynb)
- [tutorials/bbox.png](tutorials/bbox.png)
- [tutorials/multimage.png](tutorials/multimage.png)

</details>



This page documents the extension features of the PyTorch Grad-CAM library that build upon the core CAM functionality. These extensions provide alternative visualization methods and advanced techniques for model interpretability. This page covers Guided Backpropagation and Deep Feature Factorization (DFF), which offer complementary approaches to the standard CAM visualization methods.

## Extension Overview

The PyTorch Grad-CAM library includes two primary extensions that enhance its model explainability capabilities:

1. **Guided Backpropagation**: A gradient-based visualization technique that highlights features in input images that positively influence specific outputs
2. **Deep Feature Factorization**: A technique for discovering and visualizing concepts within neural networks by factorizing internal activations

```mermaid
graph TD
    subgraph "Core Framework"
        BaseCAM["BaseCAM Abstract Class"]
        ActivationsAndGradients["ActivationsAndGradients Class"]
        CAMMethods["CAM Implementations"]
    end
    
    subgraph "Extensions"
        GB["GuidedBackpropReLUModel"]
        DFF["DeepFeatureFactorization"]
    end
    
    subgraph "Utility Components"
        FindLayers["Layer Finding Utilities"]
        ImageUtils["Image Processing Utilities"]
    end
    
    BaseCAM --> CAMMethods
    GB --> ImageUtils
    DFF --> ActivationsAndGradients
    GB --> FindLayers
    CAMMethods -.-> DFF
```
Sources: [pytorch_grad_cam/guided_backprop.py:1-98](), [tutorials/Deep Feature Factorizations.ipynb:1-247]()

## Guided Backpropagation

Guided Backpropagation is a visualization technique that enhances standard backpropagation by only allowing positive gradients to flow through ReLU activations when they correspond to positive activations. This approach provides pixel-space visualizations that highlight features contributing to specific outputs.

### Implementation

Guided Backpropagation is implemented through three key classes:

1. `GuidedBackpropReLU`: A custom autograd function that modifies the backward pass
2. `GuidedBackpropReLUasModule`: A module wrapper for the autograd function
3. `GuidedBackpropReLUModel`: The main class that applies Guided Backprop to a model

```mermaid
classDiagram
    class GuidedBackpropReLU {
        +forward(input_img)
        +backward(grad_output)
    }
    
    class GuidedBackpropReLUasModule {
        +forward(input_img)
    }
    
    class GuidedBackpropReLUModel {
        -model
        -device
        +forward(input_img)
        +__call__(input_img, target_category)
    }
    
    class Function {
        <<torch.autograd>>
    }
    
    Function <|-- GuidedBackpropReLU
    torch.nn.Module <|-- GuidedBackpropReLUasModule
    GuidedBackpropReLUasModule --> GuidedBackpropReLU : uses
    GuidedBackpropReLUModel --> GuidedBackpropReLUasModule : replaces ReLU with
```
Sources: [pytorch_grad_cam/guided_backprop.py:7-98]()

### How Guided Backpropagation Works

The key idea behind Guided Backpropagation is to modify the backward pass through ReLU activations. In standard backpropagation, gradients flow through ReLU regardless of their sign. In Guided Backpropagation, only positive gradients corresponding to positive activations are passed backward.

```mermaid
flowchart TD
    subgraph "Standard Backprop"
        A1["Input"] --> B1["ReLU"]
        B1 --> C1["Output"]
        C1 -- "Any Gradient" --> B1
        B1 -- "If Input > 0,\npass gradient" --> A1
    end
    
    subgraph "Guided Backprop"
        A2["Input"] --> B2["GuidedBackpropReLU"]
        B2 --> C2["Output"]
        C2 -- "Gradient" --> B2
        B2 -- "If Input > 0 AND Gradient > 0,\npass gradient" --> A2
    end
```
Sources: [pytorch_grad_cam/guided_backprop.py:7-35]()

### Usage Workflow

Using Guided Backpropagation involves temporarily replacing all ReLU modules in a model with `GuidedBackpropReLUasModule`, calculating gradients, and then reverting the model back to its original state.

```mermaid
flowchart TD
    A["Initialize GuidedBackpropReLUModel\nwith target model"] --> B["Replace ReLU with\nGuidedBackpropReLUasModule"]
    B --> C["Forward pass with input image"]
    C --> D["Calculate loss for target category"]
    D --> E["Backward pass to compute gradients"]
    E --> F["Extract input gradients as visualization"]
    F --> G["Replace GuidedBackpropReLUasModule\nwith original ReLU"]
```
Sources: [pytorch_grad_cam/guided_backprop.py:72-98](), [pytorch_grad_cam/utils/find_layers.py:11-15]()

### Code Example

To use Guided Backpropagation:

```python
from pytorch_grad_cam import GuidedBackpropReLUModel

# Initialize with your model
gb_model = GuidedBackpropReLUModel(model=model, device=device)

# Generate visualization for a specific category
visualization = gb_model(input_tensor, target_category=category_index)

# Visualization can now be displayed or saved
```

## Deep Feature Factorization (DFF)

Deep Feature Factorization is a technique for discovering concepts in neural networks by factorizing the activations from intermediate layers. Unlike standard CAM methods that focus on visualizing a single target category, DFF automatically discovers and visualizes multiple concepts present in an image.

### Implementation

The Deep Feature Factorization approach:

1. Extracts activations from a target layer
2. Reshapes the activations into a 2D matrix
3. Applies Non-Negative Matrix Factorization (NMF) to decompose activations
4. Creates visualization heatmaps for each discovered concept
5. Classifies each concept using layers following the target layer

```mermaid
flowchart LR
    A["Input Image"] --> B["Model Forward Pass"]
    B --> C["Extract Activations\nfrom Target Layer"]
    C --> D["Reshape Activations\nto 2D Matrix"]
    D --> E["Apply NMF to Get\nConcept Vectors"]
    E --> F["Generate Concept\nHeatmaps"]
    F --> G["Classify Each Concept\nwith Remaining Layers"]
    G --> H["Colored Visualization\nwith Concept Labels"]
```
Sources: [tutorials/Deep Feature Factorizations.ipynb:77-104]()

### Benefits of DFF

Deep Feature Factorization addresses several limitations of standard CAM methods:

1. **Automatic concept discovery**: Identifies multiple concepts in an image without specifying targets
2. **Comprehensive analysis**: Shows all detected features, not just those relevant to a single category
3. **Concept classification**: Links discovered concepts to output categories
4. **Unified visualization**: Displays all concepts in a single color-coded image

```mermaid
graph TD
    subgraph "Standard CAM"
        A1["Input Image"] --> B1["CAM Method"]
        B1 --> C1["Target-Specific Heatmap"]
        C1 --> D1["Need Multiple Heatmaps\nfor Multiple Targets"]
    end
    
    subgraph "Deep Feature Factorization"
        A2["Input Image"] --> B2["Extract Activations"]
        B2 --> C2["NMF Factorization"]
        C2 --> D2["Multiple Concept Heatmaps"]
        D2 --> E2["Combined Visualization"]
        C2 --> F2["Concept Classification"]
        F2 --> E2
    end
```
Sources: [tutorials/Deep Feature Factorizations.ipynb:33-75]()

### Usage Example

To use Deep Feature Factorization:

```python
from pytorch_grad_cam import DeepFeatureFactorization
from pytorch_grad_cam.utils.image import show_factorization_on_image

# Initialize with your model and target layer
dff = DeepFeatureFactorization(model=model, 
                              target_layer=model.layer4, 
                              computation_on_concepts=model.fc)

# Extract concepts (specify number of components)
concepts, batch_explanations, concept_scores = dff(input_tensor, n_components=5)

# Visualize the factorization
visualization = show_factorization_on_image(rgb_img_float, 
                                          batch_explanations[0],
                                          image_weight=0.3,
                                          concept_labels=concept_labels)
```
Sources: [tutorials/Deep Feature Factorizations.ipynb:209-225]()

## How Extensions Integrate with the Core Library

The extensions in PyTorch Grad-CAM are designed to integrate with the core library while providing alternative visualization approaches. They share common utilities but don't inherit from the `BaseCAM` class that underlies the standard CAM methods.

```mermaid
graph TD
    subgraph "Core Components"
        A["BaseCAM Abstract Class"]
        B["ActivationsAndGradients"]
        C["CAM Methods (GradCAM, etc.)"]
    end
    
    subgraph "Extensions"
        D["GuidedBackpropReLUModel"]
        E["DeepFeatureFactorization"]
    end
    
    subgraph "Utilities"
        F["find_layers.py"]
        G["image_utils.py"]
    end
    
    A --> C
    B --> A
    F --> D
    G --> C
    G --> D
    G --> E
    B -.-> E
    
    classDef core fill:#fff,stroke:#333
    classDef extensions fill:#fff,stroke:#333
    classDef utils fill:#fff,stroke:#333
    
    class A,B,C core
    class D,E extensions
    class F,G utils
```
Sources: [pytorch_grad_cam/guided_backprop.py:1-98](), [pytorch_grad_cam/utils/find_layers.py:1-30](), [tutorials/Deep Feature Factorizations.ipynb:1-247]()

### Extension Point Comparison

| Feature | Guided Backpropagation | Deep Feature Factorization | Standard CAM Methods |
|---------|------------------------|----------------------------|----------------------|
| Visualization Type | Pixel-space visualization | Multi-concept heatmaps | Category-specific heatmaps |
| Requires Gradients | Yes | No | Depends on method |
| Target Layer | Entire model | Single layer | Single layer |
| Target Category | Optional | Discovers automatically | Required |
| Primary Use Case | Feature visualization | Concept discovery | Attribution mapping |
| Inheritance | Custom implementation | Custom implementation | Inherits from BaseCAM |

## Summary

The extensions in PyTorch Grad-CAM provide complementary approaches to model visualization and understanding:

1. **Guided Backpropagation** offers fine-grained pixel-space visualizations that show how specific pixels influence model decisions
2. **Deep Feature Factorization** automatically discovers and visualizes multiple concepts within an image, providing a more comprehensive understanding of what the model sees

These extensions expand the toolkit available for model interpretability beyond the standard CAM methods, giving practitioners more options for understanding and debugging deep learning models. They can be particularly valuable when standard CAM methods don't provide the level of detail or insight needed.

---

# Page: Guided Backpropagation

# Guided Backpropagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_grad_cam/guided_backprop.py](pytorch_grad_cam/guided_backprop.py)
- [pytorch_grad_cam/utils/find_layers.py](pytorch_grad_cam/utils/find_layers.py)

</details>



Guided Backpropagation is a visualization technique that identifies which features in an input image contribute to a particular prediction made by a neural network. It works by modifying the backpropagation algorithm to produce cleaner, more interpretable visualizations compared to standard gradient-based methods. This page documents the implementation of Guided Backpropagation in the pytorch-grad-cam library.

For information about Class Activation Map methods and how they can be combined with Guided Backpropagation, see [CAM Methods](#3).

## Core Concept

Guided Backpropagation modifies how gradients flow through ReLU activations during the backward pass. While standard ReLU backpropagation passes all gradients through positive activations and zeros out gradients for negative activations, Guided Backpropagation adds an additional constraint: it only allows positive gradients to flow through positive activations, blocking negative gradients even when the activation is positive.

### Regular ReLU vs Guided ReLU Behavior

```mermaid
graph TD
    subgraph "Regular_ReLU_Backward"
        A1["Input > 0?"] -->|"Yes"| B1["Pass gradient as is"]
        A1 -->|"No"| C1["Zero gradient"]
    end
    
    subgraph "Guided_ReLU_Backward"
        A2["Input > 0?"] -->|"Yes"| D2["Gradient > 0?"]
        A2 -->|"No"| C2["Zero gradient"]
        D2 -->|"Yes"| B2["Pass gradient"]
        D2 -->|"No"| C2["Zero gradient"]
    end
```

Sources: [pytorch_grad_cam/guided_backprop.py:19-35]()

## Implementation Architecture

The implementation consists of three primary classes:

```mermaid
classDiagram
    class GuidedBackpropReLU {
        +static forward(input_img)
        +static backward(grad_output)
    }
    
    class GuidedBackpropReLUasModule {
        +forward(input_img)
    }
    
    class GuidedBackpropReLUModel {
        -model
        -device
        +forward(input_img)
        +__call__(input_img, target_category)
    }
    
    GuidedBackpropReLUasModule --> GuidedBackpropReLU : "uses"
    GuidedBackpropReLUModel --> GuidedBackpropReLUasModule : "uses for layer replacement"
```

Sources: [pytorch_grad_cam/guided_backprop.py]()

### GuidedBackpropReLU

This class is a custom autograd function (extending `torch.autograd.Function`) that implements the modified backward pass for ReLU. The forward method preserves standard ReLU behavior, while the backward method implements the guided backpropagation algorithm by applying both input and gradient masks.

Sources: [pytorch_grad_cam/guided_backprop.py:7-35]()

### GuidedBackpropReLUasModule

A wrapper class that makes `GuidedBackpropReLU` usable as a PyTorch module, allowing it to be a drop-in replacement for `nn.ReLU`.

Sources: [pytorch_grad_cam/guided_backprop.py:38-43]()

### GuidedBackpropReLUModel

The main class for applying Guided Backpropagation to a PyTorch model. It handles temporarily replacing all ReLU activations in the model with Guided ReLU versions.

Sources: [pytorch_grad_cam/guided_backprop.py:46-98]()

## Processing Flow

The following sequence diagram shows how `GuidedBackpropReLUModel` processes an input image:

```mermaid
sequenceDiagram
    participant Client
    participant GBModel as "GuidedBackpropReLUModel"
    participant FindLayers as "replace_all_layer_type_recursive"
    participant Model as "Neural Network"
    
    Client->>GBModel: __call__(input_img, target_category)
    GBModel->>FindLayers: Replace ReLUs with GuidedReLUs
    FindLayers->>Model: Modify model layers
    Note over Model: Model now uses guided ReLUs
    
    GBModel->>Model: Forward pass with input_img
    Model-->>GBModel: prediction
    GBModel->>Model: Compute loss for target_category
    GBModel->>Model: loss.backward()
    Note over Model: Gradients flow through guided ReLUs
    
    GBModel->>GBModel: Extract input_img.grad
    GBModel->>FindLayers: Restore original ReLUs
    FindLayers->>Model: Revert model layers
    GBModel-->>Client: Return formatted gradients
```

Sources: [pytorch_grad_cam/guided_backprop.py:72-98]()

## Layer Replacement Mechanism

Guided Backpropagation depends on the `replace_all_layer_type_recursive` utility to swap ReLU implementations in the model:

1. Before visualization: All `nn.ReLU` modules are replaced with `GuidedBackpropReLUasModule`
2. During visualization: Gradients flow through the guided version
3. After visualization: Original `nn.ReLU` modules are restored

This approach allows the technique to work without permanently modifying the original model.

Sources: [pytorch_grad_cam/utils/find_layers.py:11-15]()

## Usage Example

```python
from pytorch_grad_cam.guided_backprop import GuidedBackpropReLUModel

# Initialize with your model
gb_model = GuidedBackpropReLUModel(model, device='cuda')

# Compute guided backpropagation
# If target_category is None, uses predicted class
visualization = gb_model(input_tensor, target_category=None)

# Result is numpy array with shape [height, width, channels]
```

## Comparison with Other Visualization Techniques

| Technique | Advantages | Limitations |
|-----------|------------|-------------|
| Vanilla Gradients | Simple, direct implementation | Noisy, can be difficult to interpret |
| Guided Backpropagation | Cleaner, highlights important features | Only shows positive contributions |
| Grad-CAM | Class-specific, localization capability | Lower resolution (depends on activation map size) |
| Guided Grad-CAM | High-resolution, class-specific | More computationally expensive |

Sources: [pytorch_grad_cam/guided_backprop.py]()

## Limitations

- Only works for models using ReLU activations (not compatible with Leaky ReLU, ELU, etc.)
- Requires temporary model modification during inference
- Results are sensitive to model architecture and initialization
- Focuses only on positive contributions to predictions, ignoring negative influences

Sources: [pytorch_grad_cam/guided_backprop.py:72-98]()

---

# Page: Deep Feature Factorization

# Deep Feature Factorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/yolo_eigencam.png](examples/yolo_eigencam.png)
- [tutorials/Deep Feature Factorizations.ipynb](tutorials/Deep Feature Factorizations.ipynb)
- [tutorials/EigenCAM for YOLO5.ipynb](tutorials/EigenCAM for YOLO5.ipynb)
- [tutorials/bbox.png](tutorials/bbox.png)
- [tutorials/multimage.png](tutorials/multimage.png)

</details>



Deep Feature Factorization (DFF) is a technique for interpreting and visualizing neural networks by discovering the different concepts a model detects in an image. While other visualization techniques like Grad-CAM typically answer questions like "where does the model see a cat?", DFF provides a more detailed view by showing all the different concepts detected in an image and how they relate to various classifications. This creates a more comprehensive understanding of the model's internal representations.

For information about Guided Backpropagation, which is another extension technique, see [Guided Backpropagation](#5.1).

## How Deep Feature Factorization Works

DFF works by factorizing internal feature representations from a deep neural network using Non-Negative Matrix Factorization (NMF) to identify different "concepts" the model has learned. These concepts can then be analyzed to understand what patterns the model is detecting.

```mermaid
flowchart LR
    subgraph Input
        img["Input Image"]
    end

    subgraph "Neural Network"
        model["CNN Model"]
        layer["Target Layer Activations"]
    end

    subgraph "Factorization"
        nmf["Non-Negative Matrix\nFactorization"]
        W["Component Matrix (W)"]
        H["Activation Matrix (H)"]
    end

    subgraph "Analysis"
        concepts["Concept Features"]
        heatmaps["Concept Heatmaps"]
        classifier["Classification of Concepts"]
    end

    subgraph "Visualization"
        vis["Combined Visualization"]
    end

    img --> model
    model --> layer
    layer --> nmf
    nmf --> W & H
    W --> concepts
    H --> heatmaps
    concepts --> classifier
    heatmaps & classifier --> vis
```

The process involves:

1. **Feature extraction**: Obtain activations from a target layer in the neural network
2. **Reshaping**: Transform activations into a 2D matrix format
3. **Factorization**: Apply NMF to decompose the activation matrix into component and coefficient matrices
4. **Concept classification**: Pass the concepts through the remaining layers of the network
5. **Visualization**: Create a combined visualization that shows each concept with a distinct color

Sources: [tutorials/Deep Feature Factorizations.ipynb:76-106]()

## Mathematical Background

Deep Feature Factorization builds on Non-Negative Matrix Factorization to decompose the activation tensor into meaningful components:

```mermaid
graph LR
    subgraph "Activation Tensor"
        A["V (Channels × Spatial Dimensions)"]
    end

    subgraph "NMF Decomposition"
        NMF["Non-Negative Matrix\nFactorization"]
    end

    subgraph "Result"
        W["W (Channels × N)"]
        H["H (N × Spatial Dimensions)"]
    end

    A -->|"Factorize"| NMF
    NMF --> W & H
    W -->|"Concept\nRepresentations"| concepts["Feature Concepts"]
    H -->|"Spatial\nActivations"| heatmaps["Concept Heatmaps"]
```

Where:
- V is the reshaped activation tensor from the CNN layer
- W contains the feature representations of each concept
- H contains the spatial activation of each concept
- N is the number of components/concepts to extract

Sources: [tutorials/Deep Feature Factorizations.ipynb:78-102]()

## Implementation in PyTorch Grad-CAM

Deep Feature Factorization is implemented as the `DeepFeatureFactorization` class in the PyTorch Grad-CAM library. It integrates with the rest of the framework while providing specialized functionality for concept discovery.

```mermaid
classDiagram
    class DeepFeatureFactorization {
        +model
        +target_layer
        +computation_on_concepts
        +reshape_transform
        +__call__(input_tensor, n_components)
    }

    class VisualizationUtils {
        +show_factorization_on_image()
    }

    DeepFeatureFactorization --> VisualizationUtils: uses
```

The `DeepFeatureFactorization` class is the main interface for performing deep feature factorization. It takes:

- A PyTorch model
- A target layer to extract activations from
- An optional function to compute on concepts (e.g., the model's classifier)
- An optional reshape transform function

Sources: [tutorials/Deep Feature Factorizations.ipynb:146-155](), [tutorials/Deep Feature Factorizations.ipynb:210-232]()

## Basic Usage

To use DFF in your project, you can follow this basic pattern:

```python
from pytorch_grad_cam import DeepFeatureFactorization
from pytorch_grad_cam.utils.image import show_factorization_on_image

# Initialize DFF with your model
dff = DeepFeatureFactorization(
    model=model,
    target_layer=model.layer4,  # typically the last convolutional layer
    computation_on_concepts=model.fc  # classifier to apply to concepts
)

# Apply to an input image tensor
concepts, batch_explanations, concept_outputs = dff(input_tensor, n_components=5)

# Visualize the results
visualization = show_factorization_on_image(
    rgb_img_float,
    batch_explanations[0],
    image_weight=0.3,
    concept_labels=concept_label_strings
)
```

The `dff()` call returns:
- `concepts`: The feature representations of each concept (W matrix)
- `batch_explanations`: The spatial activations for each concept (H matrix, reshaped)
- `concept_outputs`: The classification scores for each concept

Sources: [tutorials/Deep Feature Factorizations.ipynb:210-232]()

## Visualization

The `show_factorization_on_image` function creates a visualization that overlays the concept heatmaps on the original image. Each concept is assigned a different color, and areas are colored based on which concept has the strongest activation in that region.

The visualization also includes a legend that shows the top class predictions for each concept, helping to interpret what the model is "seeing" in different parts of the image.

```mermaid
flowchart TD
    subgraph "Inputs"
        img["Original Image"]
        explanations["Concept Heatmaps"]
        concept_labels["Concept Classification Labels"]
    end

    subgraph "Processing"
        normalize["Normalize Heatmaps"]
        color_assign["Assign Colors to Concepts"]
        mask_create["Create Combined Mask"]
        overlay["Overlay Masks on Image"]
    end

    subgraph "Output"
        vis["Final Visualization with\nColor-Coded Concepts\nand Class Labels"]
    end

    img --> overlay
    explanations --> normalize
    normalize --> color_assign
    color_assign --> mask_create
    mask_create --> overlay
    concept_labels --> vis
    overlay --> vis
```

Sources: [tutorials/Deep Feature Factorizations.ipynb:197-233]()

## Advantages Over Traditional CAM Methods

DFF offers several advantages over traditional Class Activation Mapping methods:

| Feature | Traditional CAM Methods | Deep Feature Factorization |
|---------|-------------------------|----------------------------|
| Focus | Single class/prediction | Multiple concepts in the image |
| Output | Single heatmap | Multiple concept heatmaps |
| Information | Where a specific class is detected | All concepts detected in the image |
| Granularity | Class level | Sub-class level concepts |
| Visualization | Multiple separate visualizations | Single combined visualization |
| Application | Verifying specific predictions | Discovering what concepts the model uses |

Sources: [tutorials/Deep Feature Factorizations.ipynb:32-74]()

## Use Cases

Deep Feature Factorization is particularly useful for:

1. **Model Understanding**: Discovering what concepts a model has learned
2. **Concept Discovery**: Identifying patterns the model uses for classification
3. **Model Debugging**: Understanding why a model makes certain predictions
4. **Dataset Analysis**: Finding common patterns across multiple images
5. **Multi-Object Images**: Analyzing images containing multiple objects or concepts

Sources: [tutorials/Deep Feature Factorizations.ipynb:8-30](), [tutorials/Deep Feature Factorizations.ipynb:76-106]()

## Limitations and Considerations

When using Deep Feature Factorization, keep in mind:

- The number of components (N) must be specified manually and affects the granularity of concepts
- Results are dependent on the chosen target layer (typically the last convolutional layer works best)
- Computation on concepts is optional but helps with interpretation
- The method works best with models that have well-separated features
- Performance depends on the quality of the NMF decomposition

Sources: [tutorials/Deep Feature Factorizations.ipynb:76-106]()

## Integration with PyTorch Grad-CAM

Deep Feature Factorization fits into the PyTorch Grad-CAM ecosystem as an extension technique that complements the core CAM methods:

```mermaid
graph TD
    subgraph "PyTorch Grad-CAM"
        subgraph "Core Components"
            base["BaseCAM Class"]
            methods["CAM Methods\n(GradCAM, ScoreCAM, etc.)"]
        end

        subgraph "Extensions"
            dff["Deep Feature Factorization"]
            gbp["Guided Backpropagation"]
        end

        subgraph "Utilities"
            img_utils["Image Utilities"]
            vis_utils["Visualization Utilities"]
        end
    end

    methods -->|"extends"| base
    dff -->|"uses"| img_utils
    dff -->|"uses"| vis_utils
```

Unlike the core CAM methods, DFF doesn't inherit from `BaseCAM` as it follows a different approach to model visualization that doesn't focus on gradients or class-specific activations.

Sources: [tutorials/Deep Feature Factorizations.ipynb:146-155]()

## Conclusion

Deep Feature Factorization provides a powerful tool for understanding what concepts a neural network has learned. By factorizing the internal representations and visualizing them in a combined display, it offers insights that traditional CAM methods cannot provide. This approach is particularly valuable for complex images where multiple concepts interact, helping to build a more complete understanding of how deep learning models perceive and classify images.

---

# Page: Applications

# Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dogs_scorecam_vgg16.jpg](examples/dogs_scorecam_vgg16.jpg)
- [usage_examples/swinT_example.py](usage_examples/swinT_example.py)
- [usage_examples/vit_example.py](usage_examples/vit_example.py)

</details>



This page provides an overview of how to apply pytorch-grad-cam to different model architectures and computer vision tasks. It covers the specific adaptations required for various architectures and demonstrates how to use the library in practical scenarios.

For information about the implementation details of CAM methods themselves, see [CAM Methods](#3).

## Model Architecture Adaptations

Pytorch-grad-cam supports a wide range of model architectures, each requiring specific adaptations to extract activations and gradients properly.

```mermaid
flowchart TD
    subgraph "Application Adapters"
        CNNs["CNNs (No Adapt)"]
        ViT["Vision Transformers"]
        SwinT["Swin Transformers"]
        ObjDet["Object Detection Models"]
        SegMod["Segmentation Models"]
        HF["Hugging Face Models"]
    end

    subgraph "Adaptation Components"
        RT["reshape_transform"]
        AL["ablation_layer"]
        MT["model_targets"]
    end

    CNNs --> |"Direct application"| BaseCAM
    ViT --> |"Requires"| RT
    SwinT --> |"Requires"| RT
    ObjDet --> |"Requires"| MT
    SegMod --> |"Requires"| MT
    HF --> |"Requires"| RT

    RT --> BaseCAM
    AL --> BaseCAM
    MT --> BaseCAM

    BaseCAM --> CAM["CAM Visualization"]
```

Sources: [usage_examples/vit_example.py:55-62](), [usage_examples/swinT_example.py:55-62]()

### CNN Architectures

For standard CNN architectures, the CAM methods can be applied directly without any special adaptation. Target layers are typically the last convolutional layer or layers before the classification head.

Example usage for a CNN:

```python
from pytorch_grad_cam import GradCAM
from pytorch_grad_cam.utils.image import show_cam_on_image
import torchvision.models as models

# Load a pre-trained model
model = models.resnet50(pretrained=True)
target_layers = [model.layer4[-1]]  # Last convolutional layer

# Initialize CAM with the model and target layer
cam = GradCAM(model=model, target_layers=target_layers)

# Generate the CAM
grayscale_cam = cam(input_tensor=input_tensor)

# Visualize CAM over the input image
cam_image = show_cam_on_image(rgb_img, grayscale_cam[0, :])
```

Sources: No direct source files, inferred from overall architecture and application pattern

### Vision Transformer Architectures

Vision Transformers (ViT) require a `reshape_transform` function to convert the token-based activations to a spatial format that can be visualized as a heatmap.

```mermaid
flowchart LR
    subgraph "ViT Activation Flow"
        direction TB
        A["Tokens [B, N, D]"] --> |"reshape_transform"| B["Spatial Features [B, C, H, W]"]
        B --> |"CAM Computation"| C["CAM Heatmap [B, H, W]"]
    end
    
    subgraph "reshape_transform Implementation"
        direction TB
        D["Remove CLS Token"] --> E["Reshape to [B, H, W, D]"]
        E --> F["Transpose to [B, D, H, W]"]
    end
```

Example implementation for a ViT model:

```python
from pytorch_grad_cam import GradCAM
from pytorch_grad_cam.utils.image import show_cam_on_image
import torch

def reshape_transform(tensor, height=14, width=14):
    # Remove CLS token (first token)
    result = tensor[:, 1:, :].reshape(tensor.size(0), height, width, tensor.size(2))
    
    # Bring channels to the first dimension like in CNNs
    result = result.transpose(2, 3).transpose(1, 2)
    return result

# Load a pre-trained ViT model
model = torch.hub.load('facebookresearch/deit:main', 
                      'deit_tiny_patch16_224', pretrained=True)

# Select the target layer - typically the last attention block
target_layers = [model.blocks[-1].norm1]

# Initialize CAM with the model, target layer, and reshape transform
cam = GradCAM(model=model, 
              target_layers=target_layers,
              reshape_transform=reshape_transform)

# Generate and visualize the CAM
grayscale_cam = cam(input_tensor=input_tensor)
cam_image = show_cam_on_image(rgb_img, grayscale_cam[0, :])
```

Sources: [usage_examples/vit_example.py:55-102]()

### Swin Transformer Architectures

Similar to ViT, Swin Transformers require a `reshape_transform` function, but with slight modifications to account for the architecture differences.

```python
def reshape_transform(tensor, height=7, width=7):
    result = tensor.reshape(tensor.size(0), height, width, tensor.size(2))
    
    # Bring channels to the first dimension, like in CNNs
    result = result.transpose(2, 3).transpose(1, 2)
    return result

# Load a pre-trained Swin Transformer model
model = timm.create_model('swin_base_patch4_window7_224', pretrained=True)

# Select the target layer
target_layers = [model.layers[-1].blocks[-1].norm2]

# Initialize and use CAM
cam = GradCAM(model=model,
              target_layers=target_layers,
              reshape_transform=reshape_transform)
```

Sources: [usage_examples/swinT_example.py:55-105]()

## Specialized Applications

For more complex tasks like object detection and segmentation, additional adaptations are needed.

```mermaid
flowchart TD
    subgraph "Specialized Applications"
        OD["Object Detection"]
        SS["Semantic Segmentation"]
        NLP["NLP Tasks"]
        POSE["Pose Estimation"]
    end

    subgraph "Required Components"
        MT["Custom model_targets"]
        RT["reshape_transform"]
        BOXL["Bounding Box Logic"]
        EVAL["Evaluation Metrics"]
    end

    OD --> MT
    OD --> BOXL
    SS --> MT
    SS --> RT
    NLP --> RT
    POSE --> MT
    
    MT --> |"Targets specific outputs"| CAM["CAM Generation"]
    RT --> |"Reshapes activations"| CAM
    BOXL --> |"Localizes objects"| CAM
    EVAL --> |"Quantifies performance"| CAM
```

Sources: Not directly referenced in provided files, summarized from system architecture

### Object Detection Models

For object detection models like Faster R-CNN or YOLO, we need to create custom target functions to target specific detections.

Example (conceptual):

```python
def faster_rcnn_target_function(output):
    # Target the highest confidence detection
    boxes = output[0]['boxes']
    scores = output[0]['scores']
    class_ids = output[0]['labels']
    
    max_score_idx = scores.argmax()
    return class_ids[max_score_idx]

# Initialize CAM with the model, target layers, and target function
cam = GradCAM(model=detection_model,
              target_layers=[detection_model.backbone.layer4[-1]],
              target_function=faster_rcnn_target_function)
```

Sources: Not directly referenced in provided files, based on architecture summary

## Using AblationCAM with Different Architectures

When using `AblationCAM`, additional architecture-specific `ablation_layer` implementation is required:

```mermaid
flowchart TD
    subgraph "Model Types"
        CNNs["CNNs"]
        ViT["Vision Transformers"]
        SwinT["Swin Transformers"]
    end

    subgraph "AblationCAM Components"
        ALC["AblationLayer (CNN)"]
        ALV["AblationLayerVit"]
        ALS["AblationLayerSwin"]
        AC["AblationCAM"]
    end

    CNNs --> ALC
    ViT --> ALV
    SwinT --> ALS
    
    ALC --> AC
    ALV --> AC
    ALS --> AC
    
    AC --> |"Generates"| CAM["CAM Visualization"]
```

Example for ViT:

```python
from pytorch_grad_cam import AblationCAM
from pytorch_grad_cam.ablation_layer import AblationLayerVit

# Initialize AblationCAM with the correct ablation layer
cam = AblationCAM(model=model,
                  target_layers=target_layers,
                  reshape_transform=reshape_transform,
                  ablation_layer=AblationLayerVit())
```

Sources: [usage_examples/vit_example.py:95-99]()

## Application Process Flow

The following diagram illustrates the typical workflow to apply CAM methods to any model architecture:

```mermaid
sequenceDiagram
    participant User
    participant Model
    participant BaseCAM
    participant ArchAdapters as "Architecture Adapters"
    participant Viz as "Visualization Utils"
    
    User->>Model: Load pre-trained model
    User->>BaseCAM: Initialize CAM method
    User->>ArchAdapters: Apply necessary adaptations 
    User->>User: Preprocess input image
    User->>BaseCAM: Call CAM(input_tensor)
    BaseCAM->>Model: Forward pass
    BaseCAM->>Model: Backward pass
    BaseCAM->>ArchAdapters: Apply reshape_transform if needed
    BaseCAM->>BaseCAM: Compute CAM weights and image
    BaseCAM->>User: Return grayscale CAM
    User->>Viz: Overlay CAM on original image
    Viz->>User: Return visualization
```

Sources: [usage_examples/vit_example.py:65-127](), [usage_examples/swinT_example.py:65-126]()

## Cross-Architecture Feature Comparison

| Feature | CNNs | Vision Transformers | Object Detection | Segmentation |
|---------|------|---------------------|------------------|--------------|
| Target Layers | Last conv layers | Norm layers in last blocks | Backbone features | Encoder features |
| reshape_transform | Not needed | Required | Model-dependent | Model-dependent |
| AblationLayer | Default | AblationLayerVit | Model-specific | Model-specific |
| BatchSize Optimization | Available | Available | Limited by memory | Limited by memory |
| Augmentation Smoothing | Supported | Supported | Supported | Supported |
| Eigen Smoothing | Supported | Supported | Supported | Supported |

Sources: [usage_examples/vit_example.py:72-81](), [usage_examples/swinT_example.py:72-81]()

## Common Options Across All Applications

Regardless of the model architecture, all CAM methods support these common parameters:

1. `eigen_smooth`: Reduces noise by taking the first principal component of `cam_weights * activations`
2. `aug_smooth`: Applies test-time augmentation to generate a smoother CAM
3. `batch_size`: For methods like `AblationCAM` and `ScoreCAM` that support batched computation

```python
# These parameters work across all architectures
grayscale_cam = cam(input_tensor=input_tensor,
                    targets=None,  # If None, targets the highest scoring class
                    eigen_smooth=True,  # Reduce noise
                    aug_smooth=True)    # Test-time augmentation
```

Sources: [usage_examples/vit_example.py:119-122](), [usage_examples/swinT_example.py:117-120]()

## Further Reading

For more specific information about applying CAM methods to different architectures, refer to:

- [CNN Applications](#6.1)
- [Vision Transformer Applications](#6.2)
- [Object Detection and Segmentation](#6.3)
- [Hugging Face Models](#6.4)

---

# Page: CNN Applications

# CNN Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cam.py](cam.py)
- [examples/dogs_scorecam_vgg16.jpg](examples/dogs_scorecam_vgg16.jpg)

</details>



This page provides a detailed guide on applying PyTorch Grad-CAM visualization techniques to Convolutional Neural Networks (CNNs). It covers model selection, target layer identification, method selection, and visualization workflows specifically for CNN architectures. For applications with Vision Transformers, see [Vision Transformer Applications](#6.2), and for object detection models, see [Object Detection and Segmentation](#6.3).

## Overview of CNN Visualization with Grad-CAM

Convolutional Neural Networks are particularly well-suited for visualization with CAM techniques, as their convolutional layers create feature maps that have clear spatial correspondence with the input image. PyTorch Grad-CAM offers a straightforward workflow for generating visual explanations of CNN decisions.

```mermaid
flowchart TD
    subgraph "CNN Visualization Workflow"
        A["Input Image"] --> B["Model Selection"]
        B --> C["Target Layer Selection"]
        C --> D["CAM Method Selection"]
        D --> E["Visualization Generation"]
        E --> F["Interpretation"]
    end

    subgraph "Example Implementations"
        G["ResNet50"] --> C
        H["VGG16"] --> C
        I["DenseNet"] --> C
        J["MobileNet"] --> C
    end

    subgraph "CAM Methods"
        K["GradCAM"] --> D
        L["GradCAM++"] --> D
        M["ScoreCAM"] --> D
        N["Additional Methods"] --> D
    end
```

Sources: [cam.py:57-153]()

## Selecting CNN Models

The library supports any PyTorch CNN model. Common models can be loaded directly from `torchvision.models` or custom architectures can be used.

```mermaid
classDiagram
    class "CNN Model Selection" {
        +torchvision.models
        +custom_models
        +pretrained_models
    }
    
    "CNN Model Selection" --> "ResNet" : common_choice
    "CNN Model Selection" --> "VGG" : common_choice
    "CNN Model Selection" --> "DenseNet" : common_choice
    "CNN Model Selection" --> "MobileNet" : common_choice
    "CNN Model Selection" --> "Custom CNN" : user_defined
    
    class "ResNet" {
        +resnet18()
        +resnet34()
        +resnet50()
        +resnet101()
        +resnet152()
    }
    
    class "VGG" {
        +vgg11()
        +vgg13()
        +vgg16()
        +vgg19()
    }
```

An example of loading a CNN model from torchvision:

```python
model = models.resnet50(pretrained=True).to(device).eval()
```

Sources: [cam.py:88]()

## Identifying Target Layers in CNNs

Target layers are the CNN layers from which activations and gradients are extracted to generate the CAM visualization. Selecting the appropriate target layer is crucial for effective visualization.

### Common Target Layers by Architecture

| CNN Architecture | Recommended Target Layers | Notes |
|------------------|--------------------------|-------|
| ResNet           | `model.layer4`           | Last convolutional layer before average pooling |
| VGG              | `model.features[-1]`     | Final feature layer |
| DenseNet         | `model.features[-1]`     | Final dense block |
| MobileNet        | `model.layers[-1]`       | Final layer before classifier |

The example below shows how to select the target layer for a ResNet50 model:

```python
target_layers = [model.layer4]
```

Sources: [cam.py:90-103]()

## Preparing Images for CNN Visualization

Before applying CAM methods, input images must be preprocessed to match the model's expected input format.

```mermaid
flowchart LR
    A["Original RGB Image"] --> B["Scaling/Normalization"]
    B --> C["Tensor Conversion"]
    C --> D["Batch Dimension Addition"]
    D --> E["Model-Ready Tensor"]
    
    subgraph "Image Processing Function"
        B
        C
        D
    end
```

Sample code for image preprocessing:

```python
rgb_img = cv2.imread(image_path, 1)[:, :, ::-1]
rgb_img = np.float32(rgb_img) / 255
input_tensor = preprocess_image(rgb_img,
                                mean=[0.485, 0.456, 0.406],
                                std=[0.229, 0.224, 0.225]).to(device)
```

Sources: [cam.py:105-109]()

## Selecting and Applying CAM Methods to CNNs

The library offers multiple CAM methods, each with different characteristics. When applied to CNNs, they all follow a similar workflow but produce different results.

### CAM Method Selection

```mermaid
flowchart TD
    subgraph "CAM Method Selection"
        A["Desired Properties"] --> B{"Computation Speed?"}
        B -->|"Fast"| C["GradCAM"]
        B -->|"Medium"| D["GradCAM++"]
        B -->|"Slower, No Gradients"| E["ScoreCAM"]
        
        A --> F{"Fine-grained Localization?"}
        F -->|"High Precision"| G["LayerCAM"]
        F -->|"Standard"| C
        
        A --> H{"Negative Feature Importance?"}
        H -->|"Yes"| I["XGradCAM"]
        H -->|"No"| C
    end

    subgraph "Method Implementation"
        J["methods[args.method]"]
    end
    
    C --> J
    D --> J
    E --> J
    G --> J
    I --> J
```

Sources: [cam.py:67-83]()

### Applying the Selected Method

```python
cam_algorithm = methods[args.method]
with cam_algorithm(model=model, target_layers=target_layers) as cam:
    cam.batch_size = 32  # For batch methods like ScoreCAM
    grayscale_cam = cam(input_tensor=input_tensor,
                        targets=targets,
                        aug_smooth=args.aug_smooth,
                        eigen_smooth=args.eigen_smooth)
```

Sources: [cam.py:121-131]()

## Specifying CNN Targets

By default, the CAM visualization targets the class with the highest prediction score. However, you can specify particular classes or other targets.

```mermaid
flowchart LR
    A["Default (None)"] -->|"Highest scoring class"| D["Target for CAM"]
    B["ClassifierOutputTarget(class_idx)"] -->|"Specific class"| D
    C["ClassifierOutputReST(class_idx)"] -->|"Class-specific ReST target"| D
    
    D --> E["grayscale_cam = cam(...)"]
```

Sources: [cam.py:111-117]()

## Visualizing CNN Explanations

After generating the CAM, it can be visualized by overlaying it on the original image. Additional visualization techniques include Guided Backpropagation and combined approaches.

### Basic CAM Visualization

```python
grayscale_cam = grayscale_cam[0, :]
cam_image = show_cam_on_image(rgb_img, grayscale_cam, use_rgb=True)
```

Sources: [cam.py:133-136]()

### Enhanced Visualizations

```mermaid
flowchart TD
    A["Input Image"] --> B["Standard CAM"]
    A --> C["Guided Backpropagation"]
    B --> D["Combined Visualization"]
    C --> D
    
    subgraph "Visualization Types"
        B
        C
        D
    end
```

Code for generating enhanced visualizations:

```python
# Standard CAM
cam_image = show_cam_on_image(rgb_img, grayscale_cam, use_rgb=True)

# Guided Backpropagation
gb_model = GuidedBackpropReLUModel(model=model, device=device)
gb = gb_model(input_tensor, target_category=None)

# Combined visualization
cam_mask = cv2.merge([grayscale_cam, grayscale_cam, grayscale_cam])
cam_gb = deprocess_image(cam_mask * gb)
```

Sources: [cam.py:138-143]()

## Common CNN Architectures and Their Characteristics

Different CNN architectures require specific considerations when applying Grad-CAM visualizations.

### ResNet

```mermaid
flowchart LR
    A["Input"] --> B["conv1"]
    B --> C["layer1"]
    C --> D["layer2"]
    D --> E["layer3"]
    E --> F["layer4"]
    F --> G["avgpool"]
    G --> H["fc"]
    
    subgraph "Target Layer"
        F
    end
```

Recommended target layer: `model.layer4`

### VGG

```mermaid
flowchart LR
    A["Input"] --> B["features[0-30]"]
    B --> C["avgpool"]
    C --> D["classifier"]
    
    subgraph "Target Layer"
        E["features[-1]"]
    end
    
    B --> E
```

Recommended target layer: `model.features[-1]`

Sources: [cam.py:94-96]()

## Performance Optimization for CNN Visualization

When working with large CNN models or numerous images, performance optimizations can be applied:

1. **Batch Processing**: For methods that support batching (e.g., ScoreCAM, AblationCAM)
   ```python
   cam.batch_size = 32  # Adjust based on available memory
   ```

2. **Smoothing Techniques**:
   - `aug_smooth`: Apply test-time augmentation to create smoother visualizations
   - `eigen_smooth`: Reduce noise by applying PCA to the weights

Sources: [cam.py:125-131]()

## Example Workflow: Complete CNN Visualization

The following diagram illustrates the complete workflow for CNN visualization using Grad-CAM:

```mermaid
sequenceDiagram
    participant User
    participant Model as CNN Model
    participant CAM as CAM Method
    participant Vis as Visualization Utils
    
    User->>Model: Load pretrained model
    User->>User: Select target layer
    User->>User: Preprocess image
    User->>CAM: Initialize with model & target layer
    User->>CAM: Call with input tensor & targets
    CAM->>Model: Forward pass
    CAM->>Model: Backward pass
    CAM->>CAM: Calculate CAM weights
    CAM->>CAM: Generate heatmap
    CAM->>User: Return grayscale_cam
    User->>Vis: show_cam_on_image(...)
    Vis->>User: Return visualization
    
    opt Enhanced Visualization
        User->>Model: Apply GuidedBackpropReLUModel
        Model->>User: Return gradients
        User->>User: Combine CAM with gradients
    end
```

Sources: [cam.py:57-153]()

## Best Practices for CNN Visualization

1. **Target Layer Selection**:
   - Use the last convolutional layer for general feature importance
   - Use earlier layers for finer-grained localization
   - Consider multiple layers for hierarchical understanding

2. **Method Selection**:
   - GradCAM: Fast, general-purpose visualization
   - GradCAM++: Better for multiple instances of same class
   - LayerCAM: Improved localization for fine details
   - ScoreCAM: No gradient requirement, but slower

3. **Result Interpretation**:
   - Bright regions correspond to important areas for the model's decision
   - Compare visualizations across classes to understand model discrimination
   - Use [Evaluation Metrics](#7) to quantitatively assess visualization quality

Sources: [cam.py:37-43]()

---

# Page: Vision Transformer Applications

# Vision Transformer Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [usage_examples/swinT_example.py](usage_examples/swinT_example.py)
- [usage_examples/vit_example.py](usage_examples/vit_example.py)

</details>



## Purpose and Scope

This page explains how to apply Class Activation Map (CAM) methods to Vision Transformer (ViT) architectures using the PyTorch Grad-CAM library. It covers the key differences between applying CAM to CNNs versus Vision Transformers, the necessary tensor reshape operations, target layer selection, and provides examples for common transformer architectures. For applications with traditional CNN architectures, see [CNN Applications](#6.1).

## Vision Transformer Architecture Considerations

Vision Transformers differ significantly from CNNs in their architecture and feature representation, which affects how CAM methods must be applied.

```mermaid
flowchart TD
    subgraph "CNN Architecture"
        CNNInput["Input Image"] --> CNNConv["Convolutional Layers"]
        CNNConv --> CNNFeature["Feature Maps\n(C×H×W)"]
        CNNFeature --> CNNPool["Global Pooling"]
        CNNPool --> CNNOutput["Class Predictions"]
    end
    
    subgraph "Vision Transformer Architecture"
        VitInput["Input Image"] --> VitPatches["Patch Embedding"]
        VitPatches --> VitTokens["Tokens\n[CLS + Patch Tokens]"]
        VitTokens --> VitBlocks["Transformer Blocks"]
        VitBlocks --> VitFeatures["Token Features\n(N×D)"]
        VitFeatures --> VitOutput["Class Predictions\n(from CLS token)"]
    end
    
    CAMApp["CAM Application"] --> |"For CNNs\n(Direct)"| CNNFeature
    CAMApp --> |"For ViTs\n(Requires Reshaping)"| VitFeatures
```

Sources: [usage_examples/vit_example.py:55-62](), [usage_examples/swinT_example.py:55-62]()

### Key Differences for CAM Application

1. **Feature Organization**: 
   - CNNs: Features are organized as spatial feature maps (C×H×W)
   - ViTs: Features are organized as a sequence of token embeddings (N×D)

2. **Spatial Information**:
   - CNNs: Inherently preserve spatial information in feature maps
   - ViTs: Spatial information must be reconstructed from the sequence of patch tokens

3. **Target Layer Selection**:
   - CNNs: Typically the last convolutional layer
   - ViTs: Typically the normalization layer in the last transformer block

## Reshape Transform Function

Vision Transformers require a reshape transformation to convert token features into a spatial format compatible with CAM visualization.

```mermaid
flowchart LR
    Input["ViT Features\n(B×N×D)"] --> Process["reshape_transform()"]
    Process --> Output["CNN-like Features\n(B×C×H×W)"]
    
    subgraph "reshape_transform Function Steps"
        direction TB
        Step1["1. Remove CLS token\n(for DeiT)"] --> Step2["2. Reshape to spatial grid\n(B×H×W×D)"]
        Step2 --> Step3["3. Transpose dimensions\nto match CNN format\n(B×D×H×W)"]
    end
```

### DeiT Reshape Transform

```python
def reshape_transform(tensor, height=14, width=14):
    # Remove class token and reshape
    result = tensor[:, 1:, :].reshape(tensor.size(0), height, width, tensor.size(2))
    
    # Bring channels to first dimension, like in CNNs
    result = result.transpose(2, 3).transpose(1, 2)
    return result
```

### Swin Transformer Reshape Transform

```python
def reshape_transform(tensor, height=7, width=7):
    # Reshape to spatial grid (no class token removal needed)
    result = tensor.reshape(tensor.size(0), height, width, tensor.size(2))
    
    # Bring channels to first dimension, like in CNNs
    result = result.transpose(2, 3).transpose(1, 2)
    return result
```

Sources: [usage_examples/vit_example.py:55-62](), [usage_examples/swinT_example.py:55-62]()

## Target Layer Selection

Selecting the appropriate target layer is crucial for effective CAM visualization in Vision Transformers.

| Architecture | Recommended Target Layer | Code Example |
|--------------|--------------------------|--------------|
| DeiT / ViT   | Last block's normalization layer | `model.blocks[-1].norm1` |
| Swin Transformer | Last block's second normalization layer | `model.layers[-1].blocks[-1].norm2` |

Sources: [usage_examples/vit_example.py:90](), [usage_examples/swinT_example.py:92]()

## Implementation Workflow

The following diagram illustrates the end-to-end workflow for applying CAM methods to Vision Transformers:

```mermaid
flowchart TD
    LoadModel["Load Transformer Model"] --> SelectLayer["Select Target Layer"]
    SelectLayer --> CreateReshape["Define reshape_transform"]
    CreateReshape --> InitCAM["Initialize CAM Method"]
    InitCAM --> PrepareImage["Preprocess Input Image"]
    PrepareImage --> ApplyCAM["Apply CAM\nwith reshape_transform"]
    ApplyCAM --> Visualize["Visualize Results"]
    
    subgraph "CAM Method Initialization"
        direction TB
        Standard["Standard Method\n(e.g., GradCAM, EigenCAM)"]
        Ablation["AblationCAM\n(requires AblationLayerVit)"]
    end
    
    InitCAM --> Standard
    InitCAM --> Ablation
```

Sources: [usage_examples/vit_example.py:86-103](), [usage_examples/swinT_example.py:86-105]()

## Example Applications

### DeiT Tiny Example

```python
# Load model
model = torch.hub.load('facebookresearch/deit:main',
                      'deit_tiny_patch16_224', pretrained=True)
model.eval()

# Select target layer
target_layers = [model.blocks[-1].norm1]

# Initialize CAM method with reshape transform
cam = GradCAM(model=model,
              target_layers=target_layers,
              reshape_transform=reshape_transform)

# Process image and generate CAM
grayscale_cam = cam(input_tensor=input_tensor)
```

Sources: [usage_examples/vit_example.py:86-122]()

### Swin Transformer Example

```python
# Load model
model = timm.create_model('swin_base_patch4_window7_224', pretrained=True)
model.eval()

# Select target layer
target_layers = [model.layers[-1].blocks[-1].norm2]

# Initialize CAM method with reshape transform
cam = ScoreCAM(model=model,
               target_layers=target_layers,
               reshape_transform=reshape_transform)

# Process image and generate CAM
grayscale_cam = cam(input_tensor=input_tensor)
```

Sources: [usage_examples/swinT_example.py:86-120]()

## Special Considerations for AblationCAM

When using AblationCAM with Vision Transformers, a special ablation layer implementation is required:

```mermaid
flowchart LR
    subgraph "AblationCAM for Vision Transformers"
        AblationCAM["AblationCAM"] --> AblationLayerVit["AblationLayerVit"]
        AblationLayerVit --> HandleTokens["Handles Token\nFeature Structure"]
    end
```

Implementation example:
```python
from pytorch_grad_cam.ablation_layer import AblationLayerVit

cam = AblationCAM(model=model,
                 target_layers=target_layers,
                 reshape_transform=reshape_transform,
                 ablation_layer=AblationLayerVit())
```

Sources: [usage_examples/vit_example.py:95-99](), [usage_examples/swinT_example.py:97-101]()

## Compatibility with CAM Methods

Most CAM methods in the library are compatible with Vision Transformers when used with proper reshape transforms:

| Method | Compatible with ViT | Notes |
|--------|---------------------|-------|
| GradCAM | Yes | Good baseline method |
| ScoreCAM | Yes | Slower but can yield cleaner results |
| GradCAM++ | Yes | Often improves on GradCAM |
| XGradCAM | Yes | Works well with transformers |
| AblationCAM | Yes | Requires AblationLayerVit |
| EigenCAM | Yes | Works well without gradients |
| EigenGradCAM | Yes | Combines Eigen and Grad approaches |
| LayerCAM | Yes | Good for fine-grained attribution |
| FullGrad | Yes | Provides full-gradient visualization |

Sources: [usage_examples/vit_example.py:72-81](), [usage_examples/swinT_example.py:72-81]()

## Best Practices and Troubleshooting

1. **Height and Width Parameters**: 
   - For DeiT/ViT, use height=width=14 for 224×224 images (patch size 16)
   - For Swin Transformer, use height=width=7 for 224×224 images (patch size 4 with window size 7)

2. **Batch Size Optimization**:
   - For ScoreCAM and AblationCAM, increase batch size for faster computation: `cam.batch_size = 32`

3. **Smoothing Techniques**:
   - Consider enabling `eigen_smooth` or `aug_smooth` for cleaner visualizations

4. **Common Issues**:
   - Incorrect reshape dimensions leading to errors or distorted visualizations
   - Using the wrong normalization layer can lead to poor visualizations

Sources: [usage_examples/vit_example.py:55-62](), [usage_examples/vit_example.py:117](), [usage_examples/swinT_example.py:55-62](), [usage_examples/swinT_example.py:115]()

---

# Page: Object Detection and Segmentation

# Object Detection and Segmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_grad_cam/finer_cam.py](pytorch_grad_cam/finer_cam.py)
- [pytorch_grad_cam/utils/model_targets.py](pytorch_grad_cam/utils/model_targets.py)

</details>



## Purpose and Scope

This document explains how to apply pytorch-grad-cam to object detection and segmentation models. While the basic CAM methods were originally designed for image classification tasks, the library provides specialized components that allow them to work with more complex vision models. This page covers how to visualize explanations for object detection models like Faster R-CNN and segmentation models, including how to properly target detections and semantic regions.

For information about applying CAM methods to CNN architectures, see [CNN Applications](#6.1). For Vision Transformers, see [Vision Transformer Applications](#6.2).

## Overview of Object Detection and Segmentation Support

The pytorch-grad-cam library extends CAM visualization capabilities to object detection and segmentation models through specialized target classes. These target classes allow the CAM methods to focus on specific objects or segmentation masks in the model's output.

```mermaid
flowchart TD
    A["Input Image"] --> B["Object Detection/Segmentation Model"]
    B --> C["Model Outputs"]
    C --> D["Bounding Boxes/Masks"]
    
    E["Target Specification"] --> F["Specialized Model Target"]
    F --> G["CAM Generation"]
    
    C --> G
    D --> E
    
    G --> H["Visualization"]
    
    subgraph "Target Types"
        I["FasterRCNNBoxScoreTarget"]
        J["SemanticSegmentationTarget"]
    end
    
    E --> I
    E --> J
```

Sources: [pytorch_grad_cam/utils/model_targets.py:70-121]()

## Target Classes for Object Detection and Segmentation

The library provides two main specialized target classes:

### FasterRCNNBoxScoreTarget

This target class is designed for object detection models like Faster R-CNN. It evaluates how well the detected bounding boxes match the original bounding boxes based on:
1. Intersection over Union (IoU)
2. Classification scores

```mermaid
sequenceDiagram
    participant User
    participant Target as FasterRCNNBoxScoreTarget
    participant Model as Object Detection Model
    participant CAM as CAM Method
    
    User->>Target: Create target with bounding boxes and labels
    User->>CAM: Initialize with model and target layers
    User->>CAM: Generate CAM with target
    CAM->>Model: Forward pass
    Model->>CAM: Return outputs (boxes, scores, labels)
    CAM->>Target: Call with model outputs
    Target->>Target: Calculate IoU between original and detected boxes
    Target->>Target: Check if labels match
    Target->>Target: Calculate score based on IoU and confidence
    Target->>CAM: Return aggregated score
    CAM->>User: Return visualization
```

The `FasterRCNNBoxScoreTarget` class:
- Takes as input the original labels and bounding boxes of interest
- Computes IoU between the original boxes and detected boxes
- Verifies that the detected class matches the expected class
- Combines IoU and confidence scores to generate a target value

Sources: [pytorch_grad_cam/utils/model_targets.py:83-121]()

### SemanticSegmentationTarget

This target class is designed for semantic segmentation models. It:
- Takes a category ID and a binary spatial mask
- Returns the sum of the category scores for pixels within the mask

```mermaid
flowchart LR
    A["Segmentation Model Output"] --> B["SemanticSegmentationTarget"]
    C["Category ID"] --> B
    D["Binary Spatial Mask"] --> B
    B --> E["Sum of scores in mask region"]
    E --> F["CAM Generation"]
```

Sources: [pytorch_grad_cam/utils/model_targets.py:70-80]()

## Using FasterRCNNBoxScoreTarget for Object Detection

The following example illustrates how to use the `FasterRCNNBoxScoreTarget` class with a Faster R-CNN model:

1. **Initialize the target with original detections**:
   ```python
   from pytorch_grad_cam.utils.model_targets import FasterRCNNBoxScoreTarget
   
   # Define original bounding boxes and their class labels
   bounding_boxes = [[x1, y1, x2, y2], ...]  # List of boxes in [x1, y1, x2, y2] format
   labels = [label1, label2, ...]            # Corresponding class labels
   
   # Create the target
   target = FasterRCNNBoxScoreTarget(
       labels=labels,
       bounding_boxes=bounding_boxes,
       iou_threshold=0.5  # Minimum IoU to consider a detection as matching
   )
   ```

2. **Initialize the CAM method with appropriate target layers**:
   ```python
   from pytorch_grad_cam import GradCAM
   
   # For Faster R-CNN, typically use backbone feature extractors
   target_layers = [model.backbone.fpn.get_result()[0]]  # Example for a ResNet+FPN backbone
   
   cam = GradCAM(model=model, target_layers=target_layers)
   ```

3. **Generate and visualize the CAM**:
   ```python
   grayscale_cam = cam(input_tensor=input_tensor, targets=[target])
   
   # Visualize the CAM
   from pytorch_grad_cam.utils.image import show_cam_on_image
   visualization = show_cam_on_image(rgb_img, grayscale_cam[0, :])
   ```

### Implementation Details

The `FasterRCNNBoxScoreTarget` class works by:

1. Comparing the current model's detections with the original boxes using IoU
2. Finding the best matching detection for each original box
3. Checking if the detected class matches the expected class
4. Aggregating scores based on both IoU and confidence

The class assigns higher scores when:
- The detected box has high overlap (IoU) with the original box
- The detection has high confidence
- The detected class matches the expected class

If there's not enough overlap or the class has changed, it assigns a score of 0.

Sources: [pytorch_grad_cam/utils/model_targets.py:83-121]()

## Using SemanticSegmentationTarget

For semantic segmentation models, you can use the `SemanticSegmentationTarget` to focus explanations on specific regions:

1. **Create a binary mask for the region of interest**:
   ```python
   import numpy as np
   
   # Example: create a binary mask (1 where we want to focus, 0 elsewhere)
   # This could be from a specific region or from the model's own predictions
   mask = np.zeros((height, width), dtype=np.float32)
   mask[y1:y2, x1:x2] = 1.0  # Mark region of interest
   ```

2. **Initialize the target**:
   ```python
   from pytorch_grad_cam.utils.model_targets import SemanticSegmentationTarget
   
   # category_id: the class ID you want to explain
   target = SemanticSegmentationTarget(category_id, mask)
   ```

3. **Generate the CAM**:
   ```python
   grayscale_cam = cam(input_tensor=input_tensor, targets=[target])
   visualization = show_cam_on_image(rgb_img, grayscale_cam[0, :])
   ```

### Implementation Details

The `SemanticSegmentationTarget` works by:

1. Taking a category ID and a binary spatial mask
2. Extracting the scores for the specified category from the model output
3. Multiplying these scores by the binary mask
4. Summing the resulting values to get a scalar target

This approach helps focus the explanation on specific regions of interest in the segmentation output.

Sources: [pytorch_grad_cam/utils/model_targets.py:70-80]()

## Complete Workflow for Object Detection Models

The complete workflow for generating CAM visualizations for object detection models involves several steps:

```mermaid
flowchart TD
    A["Input Image"] --> B["Object Detection Model"]
    B --> C["Model Forward Pass"]
    C --> D["Initial Detections"]
    
    D --> E["Select Detections of Interest"]
    E --> F["Create FasterRCNNBoxScoreTarget"]
    
    F --> G["CAM Method"]
    B --> H["Extract Target Layers"]
    H --> G
    
    G --> I["Generate CAM"]
    I --> J["Visualize Results"]
    
    subgraph "Target Specifications"
        K["Bounding Boxes"]
        L["Class Labels"]
        M["IoU Threshold"]
    end
    
    K --> F
    L --> F
    M --> F
```

Key considerations:

1. **Target Layer Selection**: For object detection models, you typically want to use the backbone feature extractor layers or FPN layers that provide rich spatial information.

2. **Detection Targeting**: Use `FasterRCNNBoxScoreTarget` to focus on specific objects in the scene.

3. **Visualization**: The resulting heatmaps show which parts of the image influenced the detection of specific objects.

Sources: [pytorch_grad_cam/utils/model_targets.py:83-121]()

## Complete Workflow for Segmentation Models

For segmentation models, the workflow is slightly different:

```mermaid
flowchart TD
    A["Input Image"] --> B["Segmentation Model"]
    B --> C["Segmentation Predictions"]
    
    C --> D["Extract Region of Interest"]
    D --> E["Create Binary Mask"]
    E --> F["Create SemanticSegmentationTarget"]
    
    G["Category ID"] --> F
    
    F --> H["CAM Method"]
    B --> I["Extract Target Layers"]
    I --> H
    
    H --> J["Generate CAM"]
    J --> K["Visualize Results"]
```

Key considerations:

1. **Target Layer Selection**: For segmentation models, appropriate target layers are typically the final encoding layers before upsampling.

2. **Mask Creation**: The binary mask should highlight the region where you want to understand the model's decision.

3. **Category Selection**: Specify which category in the segmentation output you want to explain.

Sources: [pytorch_grad_cam/utils/model_targets.py:70-80]()

## Advanced Usage: Combining with Other CAM Methods

All standard CAM methods in the library (GradCAM, GradCAM++, XGradCAM, etc.) can be used with the specialized targets for object detection and segmentation. Additionally, you can use methods like `FinerCAM` for more refined explanations.

```mermaid
flowchart LR
    subgraph "CAM Methods"
        A["GradCAM"]
        B["GradCAM++"]
        C["XGradCAM"]
        D["FinerCAM"]
    end
    
    subgraph "Target Types"
        E["FasterRCNNBoxScoreTarget"]
        F["SemanticSegmentationTarget"]
    end
    
    A -->|"can use"| E
    A -->|"can use"| F
    B -->|"can use"| E
    B -->|"can use"| F
    C -->|"can use"| E
    C -->|"can use"| F
    D -->|"can use"| E
    D -->|"can use"| F
```

`FinerCAM` in particular allows for more nuanced explanations by comparing a main category with comparison categories:

Sources: [pytorch_grad_cam/finer_cam.py:8-53]()

## Common Challenges and Solutions

When applying CAM methods to object detection and segmentation models, you might encounter several challenges:

| Challenge | Solution |
|-----------|----------|
| Multiple objects in the scene | Use separate `FasterRCNNBoxScoreTarget` instances for each object |
| Low IoU matches | Adjust the `iou_threshold` parameter in `FasterRCNNBoxScoreTarget` |
| Poor localization in explanations | Try different CAM methods (GradCAM++, XGradCAM) |
| Model architecture incompatibility | Check if reshape transforms are needed for your specific architecture |
| Small objects not explained well | Use higher resolution inputs or focus on feature maps with appropriate resolution |

## Comparison with Classification Models

| Aspect | Classification Models | Object Detection Models | Segmentation Models |
|--------|----------------------|------------------------|---------------------|
| Target Specification | Simple class index | Bounding boxes + labels | Category + spatial mask |
| Target Layers | Final convolutional layers | Backbone feature extractors | Encoder output layers |
| Output Interpretation | Regions important for class | Regions important for object detection | Regions important for segment classification |
| Appropriate CAM Methods | All methods | All methods, especially gradient-based | All methods |
| Typical Challenges | Class ambiguity | Multiple objects, small objects | Fine-grained segmentation boundaries |

## Conclusion

The pytorch-grad-cam library provides flexible components for generating explanations for object detection and segmentation models. The specialized target classes (`FasterRCNNBoxScoreTarget` and `SemanticSegmentationTarget`) allow you to focus the explanations on specific objects or regions of interest, making it possible to understand how these more complex vision models operate on a fine-grained level.

For more advanced applications or custom model architectures, see [Vision Transformer Applications](#6.2) and [Hugging Face Models](#6.4).

---

# Page: Hugging Face Models

# Hugging Face Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_grad_cam/feature_factorization/deep_feature_factorization.py](pytorch_grad_cam/feature_factorization/deep_feature_factorization.py)
- [tests/test_context_release.py](tests/test_context_release.py)
- [tests/test_one_channel.py](tests/test_one_channel.py)
- [tutorials/HuggingFace.ipynb](tutorials/HuggingFace.ipynb)

</details>



This page documents how to apply pytorch-grad-cam's visualization techniques to Hugging Face 🤗 models. It covers the specific adaptations needed to work with various vision transformer architectures found in the Hugging Face model collection, including ViT, Swin Transformer, ConvNext, RegNet, CvT, SegFormer, and Mobile-ViT. For application to CNN architectures, see [CNN Applications](#6.1); for Vision Transformer applications with other frameworks, see [Vision Transformer Applications](#6.2).

## Overview of Hugging Face Integration

Applying eXplainable AI (XAI) techniques to Hugging Face models requires addressing three key challenges:

1. **Transforming activations**: Most transformer architectures organize features differently than CNNs
2. **Handling model outputs**: Hugging Face models often return complex objects rather than plain tensors
3. **Selecting appropriate target layers**: Different model architectures require different target layers

```mermaid
flowchart TD
    subgraph "HuggingFace Model Integration"
        HFModel["Hugging Face Model"]
        ModelWrapper["HuggingfaceToTensorModelWrapper"]
        TargetLayer["Target Layer Selection"]
        ReshapeTransform["Reshape Transform"]
        CAMMethod["CAM Method (GradCAM, etc.)"]
        Visualization["Visualization"]
    end

    HFModel --> ModelWrapper
    ModelWrapper --> CAMMethod
    TargetLayer --> CAMMethod
    ReshapeTransform --> CAMMethod
    CAMMethod --> Visualization
```

Sources: [tutorials/HuggingFace.ipynb:9-211]()

## Core Components for Hugging Face Integration

The pytorch-grad-cam library provides several key components to adapt CAM methods to Hugging Face models:

```mermaid
classDiagram
    class HuggingfaceToTensorModelWrapper {
        +model
        +forward(x)
    }
    
    class ReshapeTransforms {
        +reshape_transform_vit_huggingface(x)
        +reshape_transform_swin(x)
        +cvt_reshape_transform(x, model, width, height)
        +segformer_reshape_transform(x, width, height)
    }
    
    class DeepFeatureFactorization {
        +model
        +target_layer
        +reshape_transform
        +computation_on_concepts
        +__call__(input_tensor, n_components)
    }
    
    HuggingfaceToTensorModelWrapper --> "wraps" HuggingFaceModel
    ReshapeTransforms --> "used by" CAMMethods
    CAMMethods --> "applied to" HuggingfaceToTensorModelWrapper
    DeepFeatureFactorization --> "uses" ReshapeTransforms
```

Sources: [tutorials/HuggingFace.ipynb:270-276](), [pytorch_grad_cam/feature_factorization/deep_feature_factorization.py:36-96]()

### Model Wrapper

Hugging Face vision models typically return objects with a `.logits` property rather than pure tensors. The `HuggingfaceToTensorModelWrapper` converts these outputs to tensors compatible with CAM methods:

```python
class HuggingfaceToTensorModelWrapper(torch.nn.Module):
    def __init__(self, model):
        super(HuggingfaceToTensorModelWrapper, self).__init__()
        self.model = model

    def forward(self, x):
        return self.model(x).logits
```

Sources: [tutorials/HuggingFace.ipynb:270-276]()

### Category Mapping Function

This helper function translates category names to indices for targeting specific classes:

```python
def category_name_to_index(model, category_name):
    name_to_index = dict((v, k) for k, v in model.config.id2label.items())
    return name_to_index[category_name]
```

Sources: [tutorials/HuggingFace.ipynb:278-285]()

## Reshape Transforms for Different Architectures

Different vision model architectures require specific reshape transforms to convert their internal feature representations into a format suitable for CAM methods.

```mermaid
flowchart TD
    subgraph "Reshape Transforms"
        Input["Activations from Target Layer"]
        
        subgraph "ViT Transform"
            RemoveCLS["Remove CLS Token"]
            Reshape2D["Reshape to Height × Width"]
            TransposeFeatures["Transpose Features"]
        end
        
        subgraph "Other Models"
            SwinTransform["Swin Transformer Transform"]
            CvTTransform["CvT Transform with LayerNorm"]
            SegformerTransform["SegFormer Transform (Dynamic Size)"]
        end
        
        Output["Reshaped Activations\nformat: B×C×H×W"]
    end
    
    Input --> RemoveCLS
    Input --> SwinTransform
    Input --> CvTTransform
    Input --> SegformerTransform
    
    RemoveCLS --> Reshape2D --> TransposeFeatures
    
    TransposeFeatures --> Output
    SwinTransform --> Output
    CvTTransform --> Output
    SegformerTransform --> Output
```

Sources: [tutorials/HuggingFace.ipynb:72-124]()

### Vision Transformer (ViT) Reshape Transform

In ViT models, you need to:
1. Remove the class token (first token)
2. Reshape the remaining tokens into a 2D grid
3. Transpose features to the correct dimension order

```python
def reshape_transform_vit_huggingface(x):
    # Remove the CLS token
    activations = x[:, 1:, :]
    # Reshape to a square grid (typically 12×12 or 14×14 depending on model)
    activations = activations.view(activations.shape[0], 12, 12, activations.shape[2])
    # Transpose to B×C×H×W format
    activations = activations.transpose(2, 3).transpose(1, 2)
    return activations
```

Sources: [tutorials/HuggingFace.ipynb:94-102]()

### SegFormer Reshape Transform

SegFormer supports dynamic input sizes. The reshape transform needs to account for the downsampling ratio:

```python
def segformer_reshape_transform_huggingface(tensor, width, height):
    result = tensor.reshape(tensor.size(0),
                          height,
                          width,
                          tensor.size(2))
    result = result.transpose(2, 3).transpose(1, 2)
    return result

# Usage with functools.partial to create a transform for a specific image
from functools import partial
reshape_transform = partial(segformer_reshape_transform_huggingface,
                          width=img_tensor.shape[2]//32,
                          height=img_tensor.shape[1]//32)
```

Sources: [tutorials/HuggingFace.ipynb:110-123]()

### CvT Reshape Transform

CvT models require applying a layer normalization after reshaping:

```python
def reshape_transform_cvt_huggingface(tensor, model, width, height):
    tensor = tensor[:, 1:, :]
    tensor = tensor.reshape(tensor.size(0),
                          height,
                          width,
                          tensor.size(-1))    
    norm = model.layernorm(tensor)
    return norm.transpose(2, 3).transpose(1, 2)
```

Sources: [tutorials/HuggingFace.ipynb:152-161]()

## Target Layer Selection

Selecting the appropriate target layer is crucial for effective visualization. For most models, you want the last layer of the encoder just before pooling or the classifier.

```mermaid
flowchart TD
    subgraph "Target Layer Selection by Model Type"
        start["Select Model Type"]
        
        vit["ViT: model.vit.encoder.layer[-1].output"]
        swin["Swin: model.swin.encoder.layers[-1].blocks[-1].layernorm"]
        cvt["CvT: model.cvt.encoder.stages[-1].layers[-1]"]
        segformer["SegFormer: model.segformer.encoder.block[-1]"]
        
        start --> vit
        start --> swin
        start --> cvt
        start --> segformer
        
        note["Note: Always target layers that output Tensors,\nnot special HuggingFace wrappers"]
        
        vit --> note
        swin --> note
        cvt --> note
        segformer --> note
    end
```

Sources: [tutorials/HuggingFace.ipynb:184-190]()

Important considerations:
- Choose layers that output tensor objects, not HuggingFace wrappers (e.g., `ModelOutput`)
- For most models, target the last layer of the encoder
- In some models like CvT, there might be layer normalization after the target layer that needs to be accounted for

Sources: [tutorials/HuggingFace.ipynb:163-182]()

## Using GradCAM with Hugging Face Models

The following function demonstrates how to run GradCAM on Hugging Face models:

```python
def run_grad_cam_on_image(model: torch.nn.Module,
                         target_layer: torch.nn.Module,
                         targets_for_gradcam: List[Callable],
                         reshape_transform: Optional[Callable],
                         input_tensor: torch.nn.Module,
                         input_image: Image):
    with GradCAM(model=HuggingfaceToTensorModelWrapper(model),
                 target_layers=[target_layer],
                 reshape_transform=reshape_transform) as cam:

        # Replicate the tensor for each of the categories we want to create Grad-CAM for
        repeated_tensor = input_tensor[None, :].repeat(len(targets_for_gradcam), 1, 1, 1)

        batch_results = cam(input_tensor=repeated_tensor,
                          targets=targets_for_gradcam)
        results = []
        for grayscale_cam in batch_results:
            visualization = show_cam_on_image(np.float32(input_image)/255,
                                            grayscale_cam,
                                            use_rgb=True)
            results.append(visualization)
        return np.hstack(results)
```

Sources: [tutorials/HuggingFace.ipynb:294-319]()

## Deep Feature Factorization with Hugging Face Models

Deep Feature Factorization (DFF) provides an alternative approach to visualize model interpretability by clustering features into concepts.

```mermaid
flowchart LR
    subgraph "Deep Feature Factorization Process"
        Input["Input Image"] --> ModelForward["Hugging Face Model\nForward Pass"]
        ModelForward --> ExtractActivations["Extract Activations from Target Layer"]
        ExtractActivations --> ReshapeActivations["Reshape Activations to 2D"]
        ReshapeActivations --> NMF["Non-Negative Matrix Factorization"]
        NMF --> Concepts["Concept Vectors"]
        NMF --> Explanations["Explanation Heatmaps"]
        Concepts --> ClassifyConceptsWithModel["Run Model Classifier on Concepts"]
        ClassifyConceptsWithModel --> ConceptLabels["Concept Labels"]
        Explanations --> Visualization["Visualization"]
        ConceptLabels --> Visualization
        Input --> Visualization
    end
```

Sources: [pytorch_grad_cam/feature_factorization/deep_feature_factorization.py:10-33](), [pytorch_grad_cam/feature_factorization/deep_feature_factorization.py:98-131]()

The `run_dff_on_image` function provides a convenient way to apply DFF to Hugging Face models:

```python
run_dff_on_image(model=model,
                 target_layer=target_layer,
                 classifier=model.classifier,  # For HF models
                 img_pil=image,
                 img_tensor=img_tensor,
                 reshape_transform=reshape_transform,
                 n_components=5,  # Number of concepts to extract
                 top_k=2)  # Top-k classes to show for each concept
```

Sources: [pytorch_grad_cam/feature_factorization/deep_feature_factorization.py:98-131]()

## Example Usage with Different Model Architectures

Here are examples of how to use pytorch-grad-cam with various Hugging Face model architectures:

### ViT (Vision Transformer)

```python
# 1. Load model and prepare input
from transformers import ViTForImageClassification
model = ViTForImageClassification.from_pretrained('google/vit-base-patch16-224')
target_layer = model.vit.encoder.layer[-1].output

# 2. Define reshape transform
def reshape_transform_vit(x):
    activations = x[:, 1:, :]
    activations = activations.view(activations.shape[0], 14, 14, activations.shape[2])
    activations = activations.transpose(2, 3).transpose(1, 2)
    return activations

# 3. Set up targets
remote_control_idx = category_name_to_index(model, 'remote control')
targets = [ClassifierOutputTarget(remote_control_idx)]

# 4. Run GradCAM
visualization = run_grad_cam_on_image(
    model=model,
    target_layer=target_layer,
    targets_for_gradcam=targets,
    reshape_transform=reshape_transform_vit,
    input_tensor=img_tensor,
    input_image=image
)
```

### Swin Transformer

```python
# 1. Load model and prepare input
from transformers import SwinForImageClassification
model = SwinForImageClassification.from_pretrained('microsoft/swin-tiny-patch4-window7-224')
target_layer = model.swin.encoder.layers[-1].blocks[-1].layernorm

# 2. Define reshape transform
def reshape_transform_swin(x):
    activations = x
    activations = activations.view(activations.shape[0], 7, 7, activations.shape[2])
    activations = activations.transpose(2, 3).transpose(1, 2)
    return activations

# 3. Set up targets and run GradCAM
# (similar to the ViT example)
```

## Troubleshooting and Tips

### Common Issues

1. **Getting gradients for ModelOutput objects**: Always use the wrapper to convert model outputs to tensors:
   ```python
   model_wrapper = HuggingfaceToTensorModelWrapper(model)
   ```

2. **Incorrect reshape dimensions**: If your heatmap looks distorted, verify the reshape dimensions match your model's architecture. Print the activation shape to determine the correct values:
   ```python
   print(f"Activation shape: {activation.shape}")
   ```

3. **Layer normalization in CvT models**: For CvT models, remember to apply layer normalization in your reshape transform.

### Performance Optimization

- For batch processing, use the same CAM instance for multiple images to avoid creating new instances repeatedly
- When using context managers, ensure you properly close the CAM instance to free resources:
  ```python
  with GradCAM(...) as cam:
      # Your code here
  # CAM instance is automatically closed
  ```

Sources: [tests/test_context_release.py:23-68](), [tutorials/HuggingFace.ipynb:184-190]()

---

# Page: Metrics and Evaluation

# Metrics and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_grad_cam/metrics/cam_mult_image.py](pytorch_grad_cam/metrics/cam_mult_image.py)
- [pytorch_grad_cam/metrics/perturbation_confidence.py](pytorch_grad_cam/metrics/perturbation_confidence.py)
- [pytorch_grad_cam/metrics/road.py](pytorch_grad_cam/metrics/road.py)
- [pytorch_grad_cam/random_cam.py](pytorch_grad_cam/random_cam.py)
- [pytorch_grad_cam/sobel_cam.py](pytorch_grad_cam/sobel_cam.py)
- [tutorials/CAM Metrics And Tuning Tutorial.ipynb](tutorials/CAM Metrics And Tuning Tutorial.ipynb)

</details>



This page documents the metrics and evaluation methods available in pytorch-grad-cam for benchmarking and comparing different Class Activation Map (CAM) techniques. Understanding which explanation method performs best requires quantitative metrics, not just visual inspection. This page covers metrics that measure the fidelity of explanations in relation to model predictions and explains how to use them to tune explanation parameters.

For implementation details of specific CAM methods, see [CAM Methods](#3).

## Overview of Evaluation Approaches

When evaluating explanations for computer vision models, we need objective metrics to determine if a CAM technique accurately reflects what the model is using for its predictions. The pytorch-grad-cam library offers several evaluation strategies based on different principles:

```mermaid
flowchart TD
    subgraph "Evaluation Approaches"
        A["Perturbation-based Metrics"] --> B["Confidence Change"]
        A --> C["ROAD Metrics"]
        D["Baseline Comparisons"] --> E["RandomCAM"]
        D --> F["SobelCAM"]
    end

    subgraph "Confidence Change Metrics"
        B --> G["DropInConfidence"]
        B --> H["IncreaseInConfidence"]
    end

    subgraph "ROAD Metrics"
        C --> I["ROADMostRelevantFirst"]
        C --> J["ROADLeastRelevantFirst"]
        C --> K["ROADCombined"]
    end
```

Sources: 
- [pytorch_grad_cam/metrics/perturbation_confidence.py]()
- [pytorch_grad_cam/metrics/road.py]()
- [pytorch_grad_cam/metrics/cam_mult_image.py]()
- [pytorch_grad_cam/random_cam.py]()
- [pytorch_grad_cam/sobel_cam.py]()

## Perturbation-based Confidence Metrics

Perturbation-based metrics evaluate CAM methods by measuring how model predictions change when parts of an image are perturbed based on the explanation. The core idea is that removing the most important pixels (as identified by the CAM) should significantly decrease the model's confidence in its prediction.

### Basic Perturbation Framework

The `PerturbationConfidenceMetric` class provides the foundation for this approach:

```mermaid
flowchart TD
    A["Input Image"] --> B["Generate CAM"]
    B --> C["Apply Perturbation"]
    C --> D["Run Model on Perturbed Image"]
    D --> E["Compare Original vs Perturbed Confidence"]
    E --> F["Calculate Metric"]
```

The implementation takes an input tensor, applies CAMs, and calculates how model confidence changes after perturbation:

```python
def __call__(self, input_tensor, cams, targets, model, return_visualization=False, return_diff=True):
    # Get original scores
    with torch.no_grad():
        outputs = model(input_tensor)
        scores = [target(output).cpu().numpy() for target, output in zip(targets, outputs)]
    
    # Apply perturbation
    perturbated_tensors = []
    for i in range(batch_size):
        tensor = self.perturbation(input_tensor[i], torch.from_numpy(cams[i]))
        perturbated_tensors.append(tensor)
    
    # Get new scores
    with torch.no_grad():
        outputs_after = model(perturbated_tensors)
        scores_after = [target(output).cpu().numpy() for target, output in zip(targets, outputs_after)]
    
    # Calculate difference
    result = scores_after - scores
    return result
```

Sources:
- [pytorch_grad_cam/metrics/perturbation_confidence.py:9-52]()

### Image Multiplication Metrics

The simplest perturbation approach multiplies the input image with the CAM, effectively masking out areas with low attribution values.

#### Drop in Confidence

The `DropInConfidence` metric measures how much the model's confidence decreases when only the most relevant pixels (according to the CAM) are kept. A good explanation should result in a minimal drop in confidence.

```python
class DropInConfidence(CamMultImageConfidenceChange):
    def __call__(self, *args, **kwargs):
        scores = super().__call__(*args, **kwargs)
        scores = -scores
        return np.maximum(scores, 0)
```

#### Increase in Confidence

The `IncreaseInConfidence` metric counts the number of cases where the model's confidence actually increases after masking. A good explanation should not lead to an increase in confidence.

Sources:
- [pytorch_grad_cam/metrics/cam_mult_image.py:1-37]()

### Perturbing Regions Selectively

More sophisticated perturbation approaches target specific regions:

1. `RemoveMostRelevantFirst` - Removes pixels with the highest attribution scores.
2. `RemoveLeastRelevantFirst` - Removes pixels with the lowest attribution scores.

```python
class RemoveMostRelevantFirst:
    def __init__(self, percentile, imputer):
        self.percentile = percentile
        self.imputer = imputer
        
    def __call__(self, input_tensor, mask):
        threshold = np.percentile(mask.cpu().numpy(), self.percentile)
        binary_mask = np.float32(mask < threshold)
        return self.imputer(input_tensor, binary_mask)
```

Sources:
- [pytorch_grad_cam/metrics/perturbation_confidence.py:55-81]()

## ROAD Metrics

ROAD (Remove and Debias) metrics provide a more robust evaluation framework based on the paper "A Consistent and Efficient Evaluation Strategy for Attribution Methods." These metrics use linear imputation to fill in removed image regions, which avoids introducing artifacts.

```mermaid
flowchart TD
    A["Input Image"] --> B["Generate CAM"]
    B --> C["Create Binary Mask"]
    C --> D["Apply Linear Imputation"]
    D --> E["Compute Model Output Difference"]
    
    subgraph "ROAD Variants"
        F["ROADMostRelevantFirst"] --> G["Remove Most Important Pixels"]
        H["ROADLeastRelevantFirst"] --> I["Remove Least Important Pixels"]
        J["ROADCombined"] --> K["Difference between LERF and MORF"]
    end
```

### Linear Imputation

The ROAD metrics use a `NoisyLinearImputer` to fill in removed image regions by solving a linear system based on neighboring pixel values:

```python
class NoisyLinearImputer:
    def __call__(self, img, mask):
        # Set up sparse equation system
        A, b = self.setup_sparse_system(mask.numpy(), img.numpy(), neighbors_weights)
        # Solve system
        res = torch.tensor(spsolve(csc_matrix(A), b), dtype=torch.float)
        # Fill in values
        img_infill = imgflt.clone()
        img_infill[:, indices_linear] = res.t() + self.noise * torch.randn_like(res.t())
        return img_infill
```

### ROAD Variants

1. `ROADMostRelevantFirst` - Removes the most relevant pixels according to the CAM and measures the change in model output.
2. `ROADLeastRelevantFirst` - Removes the least relevant pixels.
3. `ROADCombined` - Combines the scores from both approaches for a more robust metric.

```python
class ROADCombined:
    def __init__(self, percentiles=[10, 20, 30, 40, 50, 60, 70, 80, 90]):
        self.percentiles = percentiles
        self.morf_averager = ROADMostRelevantFirstAverage(percentiles)
        self.lerf_averager = ROADLeastRelevantFirstAverage(percentiles)

    def __call__(self, input_tensor, cams, targets, model):
        scores_lerf = self.lerf_averager(input_tensor, cams, targets, model)
        scores_morf = self.morf_averager(input_tensor, cams, targets, model)
        return (scores_lerf - scores_morf) / 2
```

Sources:
- [pytorch_grad_cam/metrics/road.py:27-181]()

## Baseline Methods

To establish baselines for comparison, pytorch-grad-cam provides two simple attribution methods:

### RandomCAM

`RandomCAM` generates random attribution maps, serving as a lower bound for performance:

```python
class RandomCAM(BaseCAM):
    def get_cam_weights(self, input_tensor, target_layer, target_category, activations, grads):
        return np.random.uniform(-1, 1, size=(grads.shape[0], grads.shape[1]))
```

### SobelCAM

`SobelCAM` uses Sobel edge detection to find edges in an image, which can be a non-model-based reference:

```python
def sobel_cam(img):
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    abs_grad_x = cv2.convertScaleAbs(grad_x)
    abs_grad_y = cv2.convertScaleAbs(grad_y)
    grad = cv2.addWeighted(abs_grad_x, 0.5, abs_grad_y, 0.5, 0)
    return grad
```

Sources:
- [pytorch_grad_cam/random_cam.py:1-21]()
- [pytorch_grad_cam/sobel_cam.py:1-12]()

## Evaluation Workflow

This section details how to use these metrics in practice to evaluate and compare different CAM methods.

```mermaid
sequenceDiagram
    participant User
    participant Model
    participant CAMMethods as "CAM Methods"
    participant Metrics as "Evaluation Metrics"
    
    User->>Model: Load model
    User->>CAMMethods: Initialize CAM methods
    User->>Metrics: Initialize metrics
    
    loop For each test image
        User->>Model: Generate predictions
        User->>CAMMethods: Generate CAMs
        User->>Metrics: Evaluate CAMs
    end
    
    User->>User: Compare metrics across methods
    User->>User: Select best method
```

### Example Evaluation Code

```python
# Initialize CAM methods
cam_algorithms = [
    GradCAM(model=model, target_layers=[target_layer]),
    GradCAMPlusPlus(model=model, target_layers=[target_layer]),
    ScoreCAM(model=model, target_layers=[target_layer]),
    AblationCAM(model=model, target_layers=[target_layer]),
    RandomCAM(model=model, target_layers=[target_layer])
]

# Initialize metrics
metrics = {
    'drop_in_confidence': DropInConfidence(),
    'increase_in_confidence': IncreaseInConfidence(),
    'road_combined': ROADCombined()
}

# Evaluate CAMs
results = {}
for name, metric in metrics.items():
    results[name] = []
    for method in cam_algorithms:
        cam = method(input_tensor, targets)
        score = metric(input_tensor, cam, targets, model)
        results[name].append(score)
```

## Tuning CAM Methods

Some CAM methods have parameters that can be tuned using these evaluation metrics.

```mermaid
flowchart TD
    A["Define Parameter Grid"] --> B["Initialize CAM Method"]
    B --> C["Apply CAM with Parameters"]
    C --> D["Evaluate with Metrics"]
    D --> E["Select Best Parameters"]
    E --> F["Final CAM Method"]
```

### Parameter Tuning Example

```python
# Define parameter grid for AblationCAM
ablation_batch_sizes = [1, 2, 4, 8, 16, 32]
results = []

for batch_size in ablation_batch_sizes:
    # Initialize method with parameter
    ablation_cam = AblationCAM(
        model=model, 
        target_layers=[target_layer],
        ablation_batch_size=batch_size
    )
    
    # Generate CAM
    cams = ablation_cam(input_tensor, targets)
    
    # Evaluate with metric
    road_score = ROADCombined()(input_tensor, cams, targets, model)
    results.append((batch_size, road_score))

# Select best parameter
best_batch_size = max(results, key=lambda x: x[1])[0]
```

## Comparison Table of Metrics

| Metric | Approach | Pros | Cons | When to Use |
|--------|----------|------|------|------------|
| DropInConfidence | Multiplies image with CAM | Simple, intuitive | Can introduce artifacts | Quick evaluation |
| IncreaseInConfidence | Counts confidence increases | Easy to interpret | Binary measure | Sanity check |
| ROADMostRelevantFirst | Removes important pixels | More robust | Computationally expensive | Detailed evaluation |
| ROADLeastRelevantFirst | Removes unimportant pixels | Tests comprehensiveness | Computationally expensive | Detailed evaluation |
| ROADCombined | Combines MORF and LERF | Most comprehensive | Most computationally expensive | Final comparison |

Sources:
- [tutorials/CAM Metrics And Tuning Tutorial.ipynb]()

## Practical Considerations

When using these metrics, consider the following:

1. **Computational Cost**: ROAD metrics are more computationally expensive than simpler metrics like DropInConfidence.

2. **Multiple Thresholds**: Using multiple thresholds (percentiles) and averaging the results provides more robust evaluation.

3. **Baseline Comparison**: Always compare your CAM methods against baselines like RandomCAM to ensure they're providing meaningful insights.

4. **Model and Data Dependencies**: Different evaluation metrics may favor different CAM methods depending on the model architecture and dataset.

5. **Consistency**: The most important criterion is consistency across different images and classes.

```mermaid
flowchart TD
    A["Define Evaluation Goals"] --> B["Select Appropriate Metrics"]
    B --> C["Run Benchmarks"]
    C --> D["Compare with Baselines"]
    D --> E["Check Consistency"]
    E --> F["Select Best Method"]
```

Sources:
- [tutorials/CAM Metrics And Tuning Tutorial.ipynb]()

## Implementation Architecture

The metrics system in pytorch-grad-cam is built around a modular architecture that allows for easy extension and customization:

```mermaid
classDiagram
    class PerturbationConfidenceMetric {
        +perturbation
        +__call__(input_tensor, cams, targets, model)
    }
    
    class AveragerAcrossThresholds {
        +imputer
        +percentiles
        +__call__(input_tensor, cams, targets, model)
    }
    
    class RemoveMostRelevantFirst {
        +percentile
        +imputer
        +__call__(input_tensor, mask)
    }
    
    class RemoveLeastRelevantFirst {
        +__call__(input_tensor, mask)
    }
    
    class NoisyLinearImputer {
        +noise
        +weighting
        +__call__(img, mask)
    }
    
    class ROADMostRelevantFirst {
        +__init__(percentile)
    }
    
    class ROADLeastRelevantFirst {
        +__init__(percentile)
    }
    
    class ROADCombined {
        +percentiles
        +morf_averager
        +lerf_averager
        +__call__(input_tensor, cams, targets, model)
    }
    
    class DropInConfidence {
        +__call__()
    }
    
    class IncreaseInConfidence {
        +__call__()
    }
    
    PerturbationConfidenceMetric <|-- CamMultImageConfidenceChange
    CamMultImageConfidenceChange <|-- DropInConfidence
    CamMultImageConfidenceChange <|-- IncreaseInConfidence
    PerturbationConfidenceMetric <|-- ROADMostRelevantFirst
    PerturbationConfidenceMetric <|-- ROADLeastRelevantFirst
    AveragerAcrossThresholds <|-- ROADMostRelevantFirstAverage
    AveragerAcrossThresholds <|-- ROADLeastRelevantFirstAverage
    ROADMostRelevantFirstAverage --* ROADCombined
    ROADLeastRelevantFirstAverage --* ROADCombined
    RemoveMostRelevantFirst --o ROADMostRelevantFirst
    RemoveLeastRelevantFirst --o ROADLeastRelevantFirst
    NoisyLinearImputer --o RemoveMostRelevantFirst
    NoisyLinearImputer --o RemoveLeastRelevantFirst
```

Sources:
- [pytorch_grad_cam/metrics/perturbation_confidence.py]()
- [pytorch_grad_cam/metrics/road.py]()
- [pytorch_grad_cam/metrics/cam_mult_image.py]()

This architecture makes it easy to:
1. Create new perturbation strategies by extending `PerturbationConfidenceMetric`
2. Implement custom imputation methods
3. Combine different evaluation approaches

By understanding this structure, you can extend the library with your own custom metrics or adapt existing ones to your specific needs.

---

# Page: Confidence-Based Metrics

# Confidence-Based Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_grad_cam/metrics/perturbation_confidence.py](pytorch_grad_cam/metrics/perturbation_confidence.py)
- [pytorch_grad_cam/metrics/road.py](pytorch_grad_cam/metrics/road.py)
- [tutorials/CAM Metrics And Tuning Tutorial.ipynb](tutorials/CAM Metrics And Tuning Tutorial.ipynb)

</details>



This page documents the confidence-based evaluation metrics used in pytorch-grad-cam for quantitatively assessing the quality of Class Activation Maps (CAMs). These metrics analyze how modifications to regions highlighted by CAMs affect model confidence, providing an objective measure of CAM effectiveness. For implementation of CAM methods themselves, see [CAM Methods](#3.0).

## Overview

Confidence-based metrics provide an automated, quantitative way to evaluate the quality of explanations produced by different CAM methods. They operate on the principle that removing important regions of an image (as identified by a CAM) should significantly reduce the model's confidence in its prediction, while removing unimportant regions should have minimal impact.

```mermaid
flowchart TD
    subgraph "Confidence-Based Metrics Workflow"
        A["Input Image"] --> B["Generate CAM"]
        B --> C["Create Perturbation Mask"]
        C --> D["Apply Mask and Fill Removed Regions"]
        D --> E["Compare Model Confidence"]
        E --> F["Metric Score"]
    end
```

Sources: [pytorch_grad_cam/metrics/perturbation_confidence.py:9-52](pytorch_grad_cam/metrics/perturbation_confidence.py:9-52)

## Core Concepts

### Perturbation Strategy

The fundamental approach involves perturbing (modifying) an input image based on its CAM and measuring the resulting change in model confidence. Two principal perturbation strategies exist:

1. **Most Relevant First**: Removes pixels with the highest CAM values first, measuring how confidence drops when the most important regions are removed.

2. **Least Relevant First**: Removes pixels with the lowest CAM values first, providing a control measurement that should ideally show less impact on model confidence.

```mermaid
flowchart LR
    subgraph "Perturbation Strategies"
        direction TB
        A1["Original Image"] --> B1["CAM Heatmap"]
        B1 --> C1["Most Relevant First"]
        B1 --> D1["Least Relevant First"]
        C1 --> E1["Remove High-Value Regions"]
        D1 --> F1["Remove Low-Value Regions"]
        E1 --> G1["Expect Large Confidence Drop"]
        F1 --> H1["Expect Small Confidence Drop"]
    end
```

Sources: [pytorch_grad_cam/metrics/perturbation_confidence.py:55-80](pytorch_grad_cam/metrics/perturbation_confidence.py:55-80)

### Imputation Techniques

After removing regions from an image, those regions need to be filled with plausible replacement values to avoid introducing artificial artifacts. This process is called imputation.

The default implementation uses **Noisy Linear Imputation**, which fills in removed pixels by solving a system of linear equations based on neighboring pixel values, optionally adding small random noise to avoid deterministic patterns.

```mermaid
flowchart TD
    subgraph "Noisy Linear Imputation Process"
        A["Binary Mask"] --> B["Identify Removed Pixels"]
        B --> C["Create Linear Equation System"] 
        C --> D["Neighboring Pixel Weights"]
        D --> E["Solve System for Each Color Channel"]
        E --> F["Optional: Add Noise"]
        F --> G["Imputed Image"]
    end
```

Sources: [pytorch_grad_cam/metrics/road.py:49-140](pytorch_grad_cam/metrics/road.py:49-140)

## Implementation Architecture

The implementation follows a flexible, composable design pattern centered around the `PerturbationConfidenceMetric` class.

```mermaid
classDiagram
    class PerturbationConfidenceMetric {
        +perturbation
        +__call__(input_tensor, cams, targets, model)
    }
    
    class RemoveMostRelevantFirst {
        +percentile
        +imputer
        +__call__(input_tensor, mask)
    }
    
    class RemoveLeastRelevantFirst {
        +__call__(input_tensor, mask)
    }
    
    class AveragerAcrossThresholds {
        +imputer
        +percentiles
        +__call__(input_tensor, cams, targets, model)
    }
    
    class NoisyLinearImputer {
        +noise
        +weighting
        +__call__(img, mask)
    }
    
    class ROADMostRelevantFirst
    class ROADLeastRelevantFirst
    class ROADMostRelevantFirstAverage
    class ROADLeastRelevantFirstAverage
    class ROADCombined
    
    PerturbationConfidenceMetric <|-- ROADMostRelevantFirst
    PerturbationConfidenceMetric <|-- ROADLeastRelevantFirst
    AveragerAcrossThresholds <|-- ROADMostRelevantFirstAverage
    AveragerAcrossThresholds <|-- ROADLeastRelevantFirstAverage
    
    RemoveMostRelevantFirst <|-- RemoveLeastRelevantFirst
    
    ROADMostRelevantFirst ..> RemoveMostRelevantFirst
    ROADLeastRelevantFirst ..> RemoveLeastRelevantFirst
    ROADMostRelevantFirstAverage ..> ROADMostRelevantFirst
    ROADLeastRelevantFirstAverage ..> ROADLeastRelevantFirst
    ROADCombined ..> ROADMostRelevantFirstAverage
    ROADCombined ..> ROADLeastRelevantFirstAverage
    
    RemoveMostRelevantFirst ..> NoisyLinearImputer
```

Sources: 
- [pytorch_grad_cam/metrics/perturbation_confidence.py:9-109](pytorch_grad_cam/metrics/perturbation_confidence.py:9-109)
- [pytorch_grad_cam/metrics/road.py:142-181](pytorch_grad_cam/metrics/road.py:142-181)

### Core Classes

#### PerturbationConfidenceMetric

The foundational class for all confidence-based metrics. It:

1. Takes an input image and its CAM
2. Applies a perturbation strategy
3. Measures model confidence before and after perturbation
4. Returns the difference in confidence scores

```python
# Pseudocode overview
def __call__(input_tensor, cams, targets, model):
    # 1. Get original confidence scores
    scores_original = model(input_tensor)
    
    # 2. Apply perturbation to each image based on its CAM
    perturbated_tensors = apply_perturbation(input_tensor, cams)
    
    # 3. Get confidence scores after perturbation
    scores_after = model(perturbated_tensors)
    
    # 4. Return the difference in confidence
    return scores_after - scores_original
```

Sources: [pytorch_grad_cam/metrics/perturbation_confidence.py:9-52](pytorch_grad_cam/metrics/perturbation_confidence.py:9-52)

#### RemoveMostRelevantFirst and RemoveLeastRelevantFirst

These classes implement the two main perturbation strategies:

- `RemoveMostRelevantFirst`: Creates a binary mask where pixels with CAM values above a certain percentile are masked out
- `RemoveLeastRelevantFirst`: Inverts the CAM before applying the same logic, resulting in masking pixels with the lowest CAM values

Both use an imputer to fill in the masked regions.

Sources: [pytorch_grad_cam/metrics/perturbation_confidence.py:55-80](pytorch_grad_cam/metrics/perturbation_confidence.py:55-80)

#### NoisyLinearImputer

Implements a linear imputation technique that:

1. Creates a system of linear equations where each masked pixel is a variable
2. Sets up constraints based on neighboring pixel values
3. Solves the system to find values for masked pixels
4. Optionally adds random noise to the solution

This approach creates natural-looking infills that don't introduce artificial patterns that might affect model confidence.

Sources: [pytorch_grad_cam/metrics/road.py:49-140](pytorch_grad_cam/metrics/road.py:49-140)

## ROAD Metrics

The ROAD (Remove and Debias) metrics implement the approach described in the paper ["A Consistent and Efficient Evaluation Strategy for Attribution Methods"](https://arxiv.org/abs/2202.00449). These metrics are designed to be more robust and consistent compared to simpler perturbation metrics.

### ROAD Implementations

1. **ROADMostRelevantFirst**: Removes the most relevant (highest CAM value) pixels first, typically using the 80th percentile threshold.

2. **ROADLeastRelevantFirst**: Removes the least relevant (lowest CAM value) pixels first, typically using the 20th percentile threshold.

3. **ROADMostRelevantFirstAverage**: Averages the ROADMostRelevantFirst scores across multiple percentile thresholds (10, 20, ..., 90) for robustness.

4. **ROADLeastRelevantFirstAverage**: Similarly averages the ROADLeastRelevantFirst scores across multiple thresholds.

5. **ROADCombined**: Combines the average scores from most and least relevant perturbations:
   ```
   score = (scores_lerf - scores_morf) / 2
   ```
   This provides a balanced assessment of how well the CAM identifies both relevant and irrelevant regions.

```mermaid
flowchart TD
    subgraph "ROAD Metric Computation"
        A["Input Image + CAM"] --> B["Multiple Thresholds"]
        B --> C1["Most Relevant First"]
        B --> C2["Least Relevant First"]
        C1 --> D1["Average Scores"]
        C2 --> D2["Average Scores"]
        D1 --> E["Combined Score"]
        D2 --> E
    end
```

Sources: [pytorch_grad_cam/metrics/road.py:142-181](pytorch_grad_cam/metrics/road.py:142-181)

## Usage Examples

### Basic Usage

```python
# Example usage of ROAD metrics
from pytorch_grad_cam.metrics.road import ROADCombined

# Create the metric
metric = ROADCombined()

# Evaluate a CAM
score = metric(
    input_tensor,  # Original image batch
    cams,          # Generated CAMs
    targets,       # Target functions that extract class scores
    model          # The model being explained
)

# Higher scores indicate better CAMs
```

### Interpreting Results

The confidence-based metrics generally produce scores with the following interpretation:

- For **ROADMostRelevantFirst**: More negative scores are better, indicating larger drops in confidence when important regions are removed.
- For **ROADLeastRelevantFirst**: Scores closer to zero are better, indicating minimal impact when unimportant regions are removed.
- For **ROADCombined**: More positive scores are better, indicating a larger gap between removing important vs. unimportant regions.

## Practical Considerations

### Choosing Threshold Percentiles

The choice of percentile threshold affects how much of the image is masked. Higher percentiles (e.g., 80%) in `RemoveMostRelevantFirst` remove only the most intensely highlighted regions, while lower percentiles (e.g., 20%) in `RemoveLeastRelevantFirst` remove only the least highlighted regions.

Using `AveragerAcrossThresholds` with multiple percentiles produces more robust evaluations by reducing sensitivity to the specific threshold choice.

### Performance Impact

The linear imputation process can be computationally intensive, especially for large images, as it involves solving a system of linear equations. Consider downsizing images if performance becomes an issue.

## Summary

Confidence-based metrics provide a way to quantitatively evaluate CAM quality by measuring how perturbing regions of an image, based on their CAM values, affects model confidence. The ROAD metrics in particular offer a robust evaluation approach that accounts for both relevant and irrelevant features in the image.

These metrics can help researchers and practitioners:
- Compare different CAM methods objectively
- Tune hyperparameters of CAM methods
- Validate the quality of explanations for sensitive applications

Sources:
- [pytorch_grad_cam/metrics/perturbation_confidence.py](pytorch_grad_cam/metrics/perturbation_confidence.py)
- [pytorch_grad_cam/metrics/road.py](pytorch_grad_cam/metrics/road.py)
- [tutorials/CAM Metrics And Tuning Tutorial.ipynb](tutorials/CAM Metrics And Tuning Tutorial.ipynb)

---

# Page: Testing and Benchmarking

# Testing and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_run_all_models.py](tests/test_run_all_models.py)

</details>



This document provides a comprehensive guide to testing and benchmarking the various CAM methods in the pytorch-grad-cam library. It covers the testing framework, test organization, and approaches for benchmarking performance across different models and configurations. For information about specific metrics used to evaluate the quality of CAM explanations, see [Confidence-Based Metrics](#7.1).

## 1. Testing Framework Overview

The pytorch-grad-cam repository includes a systematic testing infrastructure designed to ensure that all CAM methods function correctly across a variety of models, configurations, and parameters. The testing framework uses pytest's parameterization capabilities to test a wide range of combinations without code duplication.

```mermaid
flowchart TD
    subgraph "Test Framework"
        A["Test Parameters"]
        B["Model Configuration"]
        C["CAM Methods"]
        D["Test Assertions"]
    end
    
    subgraph "Parameterized Input"
        A1["CNN Models"]
        A2["Target Layers"]
        A3["Batch Size"]
        A4["Input Dimensions"]
        A5["Target Category"]
        A6["Smoothing Options"]
    end
    
    subgraph "CAM Methods Tested"
        C1["GradCAM"]
        C2["ScoreCAM"]
        C3["GradCAM++"]
        C4["AblationCAM"]
        C5["XGradCAM"]
        C6["EigenCAM"]
        C7["EigenGradCAM"]
        C8["LayerCAM"]
        C9["FullGrad"]
        C10["KPCA_CAM"]
    end
    
    A1 --> A
    A2 --> A
    A3 --> A
    A4 --> A
    A5 --> A
    A6 --> A
    
    C1 --> C
    C2 --> C
    C3 --> C
    C4 --> C
    C5 --> C
    C6 --> C
    C7 --> C
    C8 --> C
    C9 --> C
    C10 --> C
    
    A --> B
    B --> D
    C --> D
```

The test framework ensures that each CAM method runs correctly with various models and configurations, validating that outputs have the expected dimensions and properties.

Sources: [tests/test_run_all_models.py:1-84]()

## 2. Test Components

### 2.1 Test Parameters

The testing framework systematically varies several key parameters to ensure comprehensive coverage:

| Parameter | Variations | Purpose |
|-----------|------------|---------|
| CNN Models | ResNet18, VGG11 | Test across different architecture families |
| Target Layers | `["layer4[-1]", "layer4[-2]"]`, `["features[-1]"]` | Test with different layer depths |
| Batch Size | 1, 2 | Verify batch processing works correctly |
| Input Dimensions | (32,32), (32,40) | Test with square and non-square inputs |
| Target Category | None, 100 | Test both predicted and specified targets |
| Augmentation Smoothing | False | Test without augmentation smoothing |
| Eigenvalue Smoothing | True, False | Test with and without eigenvalue smoothing |

These parameters are combined using pytest's parameterization to create a matrix of test cases covering a large number of scenarios.

Sources: [tests/test_run_all_models.py:25-43]()

### 2.2 CAM Methods Coverage

The testing infrastructure verifies all CAM methods in the library:

```mermaid
graph TD
    subgraph "test_all_cam_models_can_run"
        Run["Run Each CAM Method"]
        Verify["Verify Output Shape"]
    end
    
    subgraph "CAM Methods"
        M1["GradCAM"]
        M2["ScoreCAM"]
        M3["GradCAMPlusPlus"]
        M4["AblationCAM"]
        M5["XGradCAM"]
        M6["EigenCAM"]
        M7["EigenGradCAM"]
        M8["LayerCAM"]
        M9["FullGrad"]
        M10["KPCA_CAM"]
    end
    
    M1 --> Run
    M2 --> Run
    M3 --> Run
    M4 --> Run
    M5 --> Run
    M6 --> Run
    M7 --> Run
    M8 --> Run
    M9 --> Run
    M10 --> Run
    
    Run --> Verify
```

This approach ensures that every CAM method is tested with the same set of parameters, providing consistent coverage across the library.

Sources: [tests/test_run_all_models.py:44-55]()

## 3. Test Implementation

The main test function, `test_all_cam_models_can_run`, follows a consistent pattern:

1. Prepare input tensors with the specified batch size and dimensions
2. Initialize the model (ResNet18 or VGG11)
3. Locate the target layers in the model
4. Create the CAM method instance with the model and target layers
5. Generate the CAM output with the specified parameters
6. Verify that the output shape matches the expected dimensions

```mermaid
sequenceDiagram
    participant Test as test_all_cam_models_can_run
    participant Image as Image Processing
    participant Model as CNN Model
    participant CAM as CAM Method
    participant Assert as Assertions
    
    Test->>Image: Resize image to test dimensions
    Image->>Image: Preprocess image
    Image->>Test: Return input tensor
    Test->>Test: Create batch of tensors
    
    Test->>Model: Initialize model (ResNet18/VGG11)
    Test->>Model: Locate target layers
    
    Test->>CAM: Initialize CAM method
    Test->>CAM: Set batch size
    Test->>Test: Prepare targets (if specified)
    
    Test->>CAM: Generate grayscale CAM
    CAM-->>Test: Return grayscale_cam
    
    Test->>Assert: Verify output batch dimension
    Test->>Assert: Verify output spatial dimensions
```

This systematic testing approach ensures that all CAM methods produce outputs with the correct dimensions regardless of the input configuration.

Sources: [tests/test_run_all_models.py:57-83]()

## 4. Benchmarking Approaches

While the repository doesn't include explicit benchmarking code, you can extend the testing framework to measure and compare different aspects of CAM methods:

### 4.1 Performance Benchmarking

The following metrics can be used to benchmark CAM methods:

| Metric | Measurement Approach | Importance |
|--------|---------------------|------------|
| Execution Time | Measure the time taken for each method to generate CAMs | Critical for real-time applications |
| Memory Usage | Track peak memory consumption during CAM generation | Important for resource-constrained environments |
| GPU Memory | Monitor GPU memory usage for methods that benefit from acceleration | Relevant for production deployment |
| Scalability | Measure how performance scales with batch size or input dimensions | Important for batch processing |

### 4.2 Implementing a Simple Benchmark

Here's a recommended structure for implementing benchmarking:

```mermaid
flowchart TD
    A["Setup Models & Data"] --> B["Initialize CAM Methods"]
    B --> C["Warm-up Runs"]
    C --> D["Timed Execution"]
    D --> E["Record Metrics"]
    E --> F["Compare Results"]
    
    subgraph "Metrics to Record"
        E1["Execution Time"]
        E2["Memory Usage"]
        E3["Output Quality"]
    end
    
    E --> E1
    E --> E2
    E --> E3
```

To implement performance benchmarking, you can extend the existing test framework by adding timing and memory tracking around the CAM method calls.

## 5. Quality Benchmarking

Beyond performance, it's important to benchmark the quality of the explanations produced by different CAM methods:

### 5.1 Quantitative Evaluation

Several metrics can be used to evaluate CAM quality:

1. **Localization Accuracy**: How well the CAM highlights the relevant object
2. **Deletion Score**: Performance drop when pixels highlighted by CAM are removed
3. **Insertion Score**: Performance improvement when only pixels highlighted by CAM are kept
4. **Faithfulness**: Correlation between CAM highlights and model decision

### 5.2 Visualization Comparisons

Visual inspection remains an important part of benchmarking:

```mermaid
flowchart LR
    A["Input Image"] --> B["Generate CAMs with Different Methods"]
    B --> C1["GradCAM Output"]
    B --> C2["ScoreCAM Output"]
    B --> C3["EigenCAM Output"]
    B --> C4["AblationCAM Output"]
    
    C1 --> D["Compare Visualization Quality"]
    C2 --> D
    C3 --> D
    C4 --> D
    
    D --> E["Qualitative Assessment"]
```

Visual comparisons help identify which methods provide the most focused and meaningful explanations for specific model architectures and tasks.

## 6. Custom Testing Extensions

To implement custom testing for your specific models and requirements:

1. Create a modified version of the main test function
2. Replace the standard models with your custom models
3. Identify appropriate target layers in your architecture
4. Add any model-specific preprocessing or target handling
5. Add additional assertions specific to your application

This approach allows you to verify that CAM methods work correctly with your specific models while maintaining the comprehensive coverage of the original test framework.

## 7. Best Practices for Reliable Testing

When extending or customizing the testing framework:

1. **Isolate variables**: Test one change at a time to pinpoint issues
2. **Use realistic inputs**: Test with representative data from your domain
3. **Verify correctness**: Ensure CAMs highlight the correct regions by comparing with ground truth when available
4. **Test edge cases**: Try extreme input sizes, unusual target categories, or complex images
5. **Automate comparison**: Create automated ways to compare CAM outputs across methods or versions

Following these practices ensures that your CAM implementations remain robust as the codebase evolves.

Sources: [tests/test_run_all_models.py:1-84]()