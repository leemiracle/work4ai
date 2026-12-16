<!-- source: DeepWiki mcp.deepwiki.com · repo jacobgil/pytorch-grad-cam · page 5 Extensions · fetched 2026-11-19 -->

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

