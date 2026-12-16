<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/uda · page 7 Utilities and Helper Functions · fetched 2026-11-24 -->

# Utilities and Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image/randaugment/custom_ops.py](image/randaugment/custom_ops.py)
- [image/utils.py](image/utils.py)

</details>



This document provides a detailed overview of the utility functions and helper methods that support the UDA (Unsupervised Data Augmentation) implementation. These utilities serve as the infrastructure for model training, neural network construction, and data processing across the UDA codebase. For information about the specific model training process, see [Training Pipeline](#5).

## Overview of Utility Modules

The UDA codebase contains utility functions organized into two main categories:

1. Core training utilities (`image/utils.py`)
2. Neural network layer utilities (`image/randaugment/custom_ops.py`)

These utilities abstract common operations to simplify the implementation of UDA's semi-supervised learning approach.

```mermaid
flowchart TD
    subgraph "UDA Utility Functions"
        A["Core Training Utilities"] 
        B["Neural Network Layer Utilities"]
        
        A --> A1["get_TPU_estimator()"] 
        A --> A2["decay_weights()"] 
        A --> A3["construct_scalar_host_call()"] 
        A --> A4["get_all_variable()"]
        
        B --> B1["conv2d()"]
        B --> B2["fc()"]
        B --> B3["batch_norm()"]
        B --> B4["avg_pool()"]
        B --> B5["global_avg_pool()"]
        B --> B6["zero_pad()"]
        B --> B7["stride_arr()"]
    end
```

Sources: [image/utils.py:25-112](), [image/randaugment/custom_ops.py:36-197]()

## Core Training Utilities

The core training utilities in `image/utils.py` provide essential functionality for configuring training environments, regularizing models, and logging metrics.

### TPU Configuration

The `get_TPU_estimator` function creates and configures a TensorFlow TPU estimator for distributed training. This allows UDA to scale efficiently on TPU hardware.

```mermaid
flowchart TD
    subgraph "TPU Training Setup"
        A["get_TPU_estimator()"] --> B["Configure TPU Cluster"]
        A --> C["Set Session Configuration"]
        A --> D["Create RunConfig"]
        A --> E["Initialize TPUEstimator"]
        
        B --> F["TPUClusterResolver"]
        C --> G["ConfigProto"]
        D --> H["RunConfig with TPUConfig"]
        E --> I["TPUEstimator with model_fn"]
    end
```

Sources: [image/utils.py:34-72]()

### Weight Decay Regularization

The `decay_weights` function applies L2 regularization to model parameters to prevent overfitting.

Sources: [image/utils.py:25-31]()

### Metric Logging

The `construct_scalar_host_call` function sets up TensorFlow summary operations for logging metrics during training, enabling visualization in TensorBoard.

Sources: [image/utils.py:75-101]()

### Variable Collection

The `get_all_variable` function collects all trainable variables and batch normalization statistics, which is useful for operations like checkpoint management.

Sources: [image/utils.py:104-112]()

## Neural Network Layer Utilities

The UDA codebase contains a set of neural network layer utilities in `image/randaugment/custom_ops.py` that provide building blocks for constructing model architectures.

### Layer Construction Utilities

```mermaid
flowchart TD
    subgraph "Neural Network Construction"
        A["Model Architecture"] --> B["Feature Extraction"]
        A --> C["Pooling"]
        A --> D["Classification"]
        A --> E["Normalization"]
        
        B --> B1["conv2d()"]
        C --> C1["avg_pool()"]
        C --> C2["global_avg_pool()"]
        D --> D1["fc()"]
        E --> E1["batch_norm()"]
        
        B1 --> F["WRN/ShakeShake/PyramidNet\nConvolutional Blocks"]
        C1 --> G["Feature Downsampling"]
        C2 --> H["Final Feature Pooling"]
        D1 --> I["Classification Layer"]
        E1 --> J["Training Stability"]
    end
```

Sources: [image/randaugment/custom_ops.py:47-197]()

### Convolution Layers

The `conv2d` function implements a 2D convolution layer with appropriate weight initialization. This is used extensively in the model architectures supported by UDA.

Sources: [image/randaugment/custom_ops.py:100-140]()

### Pooling Layers

UDA provides two pooling functions:
- `global_avg_pool`: Performs global average pooling on a 4D tensor
- `avg_pool`: A wrapper around TensorFlow's average pooling operation

Sources: [image/randaugment/custom_ops.py:47-59](), [image/randaugment/custom_ops.py:186-197]()

### Fully Connected Layers

The `fc` function implements a fully connected (dense) layer with weight and bias initialization, used primarily in the classification heads of UDA models.

Sources: [image/randaugment/custom_ops.py:143-183]()

### Normalization and Support Functions

Additional utility functions include:
- `batch_norm`: A wrapper for batch normalization
- `stride_arr`: Creates stride arrays for convolution/pooling operations
- `zero_pad`: Pads tensors with zeros to adjust filter dimensions

Sources: [image/randaugment/custom_ops.py:70-93](), [image/randaugment/custom_ops.py:96-97](), [image/randaugment/custom_ops.py:62-67]()

## Integration with the UDA System

The utility functions form the foundation of the UDA implementation, supporting both the image and text classification pipelines.

```mermaid
flowchart LR
    subgraph "UDA System Integration"
        A["UDA Training Pipeline"] --> B["Model Construction"]
        A --> C["Training Configuration"]
        A --> D["Model Optimization"]
        A --> E["Metric Reporting"]
        
        B --> B1["custom_ops.py Layer Functions"]
        C --> C1["get_TPU_estimator()"]
        D --> D1["decay_weights()"]
        E --> E1["construct_scalar_host_call()"]
        
        B1 --> F["WRN/ShakeShake/\nPyramidNet Models"]
        C1 --> G["TPU/GPU Training"]
        D1 --> H["Regularized Loss"]
        E1 --> I["TensorBoard Metrics"]
    end
```

Sources: [image/utils.py:25-112](), [image/randaugment/custom_ops.py:36-197]()

## Usage in Image Classification Pipeline

In the image classification pipeline, these utilities are used in the following ways:

1. `get_TPU_estimator` configures the training infrastructure for CIFAR-10 and SVHN experiments
2. `decay_weights` applies regularization to the model parameters
3. Layer utilities from `custom_ops.py` construct the WideResNet, Shake-Shake, and PyramidNet architectures
4. `construct_scalar_host_call` tracks metrics like accuracy and loss during training

### Example Data Flow

The following table demonstrates how these utilities are involved in the training pipeline:

| Stage | Utility Functions Used | Purpose |
|-------|------------------------|---------|
| Model Initialization | `conv2d`, `fc`, `batch_norm`, etc. | Construct the neural network architecture |
| Training Setup | `get_TPU_estimator` | Configure training environment |
| Forward Pass | Neural network layers | Generate predictions |
| Loss Calculation | `decay_weights` | Apply regularization to the loss |
| Metric Logging | `construct_scalar_host_call` | Track and visualize training progress |
| Checkpoint Management | `get_all_variable` | Save and restore model parameters |

## Best Practices for Using Utilities

When working with the UDA codebase, consider these best practices for utilizing the helper functions:

1. Use `get_TPU_estimator` to abstract away the complexity of TPU configuration
2. Apply `decay_weights` consistently to prevent overfitting
3. Leverage the layer utilities in `custom_ops.py` rather than implementing custom versions
4. Use `construct_scalar_host_call` to monitor key metrics during training

## Summary

The utility functions in the UDA codebase provide essential infrastructure for implementing semi-supervised learning with unsupervised data augmentation. These utilities abstract common operations, enabling a clean implementation of the core UDA methodology across different datasets and model architectures.