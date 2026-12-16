<!-- source: DeepWiki mcp.deepwiki.com · repo jacobgil/pytorch-grad-cam · page 3 CAM Methods · fetched 2026-11-19 -->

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

