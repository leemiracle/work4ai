<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/uda · page 4 Model Architectures · fetched 2026-11-24 -->

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [image/main.py](image/main.py)

</details>



## Purpose and Scope

This document provides an overview of the neural network architectures used in the UDA (Unsupervised Data Augmentation) implementation. It covers the high-level architectural design of the models employed for both image classification tasks (CIFAR-10 and SVHN). For detailed training procedures and loss functions, see [Training Pipeline](#5).

## Architecture Overview

UDA supports multiple model architectures for image classification tasks, allowing researchers to experiment with different network structures while applying the same semi-supervised learning methodology.

```mermaid
flowchart TD
    A["UDA Model Selection"] --> B["build_model() function"]
    B --> C{"model_name parameter"}
    
    C -->|"model_name = wrn"| D["WideResNet (WRN)"]
    C -->|"model_name = shake_shake"| E["Shake-Shake"]
    C -->|"model_name = pyramid_net"| F["PyramidNet with Shake-Drop"]
    
    D --> G["build_wrn_model()"]
    E --> H["build_shake_shake_model()"]
    F --> I["build_shake_drop_model()"]
    
    G --> J["Supervised & Unsupervised\nLoss Calculation"]
    H --> J
    I --> J
```

Sources: [image/main.py:221-258](), [image/main.py:248-256](), [image/main.py:602-628]()

The model architecture selection is handled in the `build_model()` function, which routes to the appropriate model builder based on the `model_name` parameter.

## Implementation Structure

The different model architectures are implemented in separate modules within the codebase:

```mermaid
classDiagram
    class main {
        build_model()
        get_model_fn()
        train()
    }
    
    class wrn {
        build_wrn_model()
        residual_block()
        conv()
    }
    
    class shake_shake {
        build_shake_shake_model()
        shake_shake_block()
        shake_block_forward()
    }
    
    class shake_drop {
        build_shake_drop_model()
        shake_drop_block()
        pyramid_residual_block()
    }
    
    main --> wrn : "imports"
    main --> shake_shake : "imports"
    main --> shake_drop : "imports"
```

Sources: [image/main.py:39-41]()

## Wide ResNet (WRN)

Wide ResNet is a variant of ResNet that reduces the depth but increases the width (number of channels) of the network. In UDA, the WRN architecture is primarily used for the CIFAR-10 and SVHN tasks.

### Architecture Details

The WRN architecture used in UDA has the following characteristics:

| Parameter | Description | Configuration |
|-----------|-------------|---------------|
| Depth | Number of layers in the network | 28 |
| Widen factor | Width multiplier for the channels | 2 (WRN-28-2) or 10 (WRN-28-10) |
| wrn_size | Size parameter in the code | 32 for WRN-28-2, 160 for WRN-28-10 |

Sources: [image/main.py:156-158](), [image/main.py:611-613]()

### WRN Implementation

Wide ResNet is constructed by stacking residual blocks with increasing channel widths and periodic downsampling:

```mermaid
flowchart TD
    A["Input Image"] --> B["Initial Convolution\n3x3, 16 channels"]
    B --> C["Group 1\n16*k channels\n(k=widen factor)"]
    C --> D["Group 2\n32*k channels"]
    D --> E["Group 3\n64*k channels"]
    E --> F["Global Average Pooling"]
    F --> G["Fully Connected Layer"]
    G --> H["Output\n(10 classes)"]
    
    subgraph "Residual Block"
        I["BatchNorm+ReLU+Conv 3x3"] --> J["BatchNorm+ReLU+Conv 3x3"]
        J --> K["+ Identity Shortcut"]
    end
```

Sources: [image/main.py:251-253]()

For more detailed information about the WRN implementation, see [Wide ResNet](#4.1).

## Shake-Shake Architecture

Shake-Shake is a regularization method that improves generalization by creating a stochastic combination of multiple branches in residual networks.

### Architecture Variants

UDA supports three variants of the Shake-Shake architecture with different widening factors:

| Model Name | Widening Factor | Description |
|------------|-----------------|-------------|
| shake_shake_32 | 2 | Standard Shake-Shake network |
| shake_shake_96 | 6 | Wider Shake-Shake network |
| shake_shake_112 | 7 | Widest Shake-Shake network |

Sources: [image/main.py:614-622]()

### Shake-Shake Structure

```mermaid
flowchart TD
    A["Input"] --> B["3x3 Convolution"]
    
    B --> C["Group 1\n(shake_shake_blocks)"]
    C --> D["Group 2\n(shake_shake_blocks)"]
    D --> E["Group 3\n(shake_shake_blocks)"]
    
    E --> F["BatchNorm + ReLU"]
    F --> G["Global Average Pooling"]
    G --> H["Fully Connected"]
    H --> I["Output"]
    
    subgraph "Shake-Shake Block"
        J["Input"] --> K["Branch 1: 3x3 Conv - 3x3 Conv"]
        J --> L["Branch 2: 3x3 Conv - 3x3 Conv"]
        K --> M["Shake-Shake Forward Pass"]
        L --> M
        M --> N["Output"]
    end
```

Sources: [image/main.py:254-256]()

For more detailed information about the Shake-Shake implementation, see [Shake-Drop and Shake-Shake](#4.2).

## PyramidNet with Shake-Drop

PyramidNet is a network architecture that gradually increases the feature map dimension at all units to improve accuracy. In UDA, PyramidNet is implemented with Shake-Drop regularization.

### PyramidNet Structure

```mermaid
flowchart TD
    A["Input Image"] --> B["Initial Convolution"]
    
    B --> C["Group 1\nPyramid Blocks"]
    C --> D["Group 2\nPyramid Blocks"]
    D --> E["Group 3\nPyramid Blocks"]
    
    E --> F["BatchNorm + ReLU"]
    F --> G["Global Average Pooling"]
    G --> H["Fully Connected"]
    H --> I["Output"]
    
    subgraph "Pyramid Block with Shake-Drop"
        J["Input"] --> K["BatchNorm + ReLU + Conv"]
        K --> L["BatchNorm + ReLU + Conv"]
        L --> M["Shake-Drop Operation"]
        J --> M
        M --> N["Output"]
    end
```

Sources: [image/main.py:248-250]()

For more details on Shake-Drop implementation, see [Shake-Drop and Shake-Shake](#4.2).

## Model Configuration in UDA

The model selection and configuration in UDA is centralized in the `main.py` file, where hyperparameters for each model are specified:

```mermaid
flowchart LR
    A["Command Line Arguments"] --> B["main() function"]
    
    B --> C["HParams Object Creation"]
    
    C --> D{"FLAGS.model_name switch"}
    
    D -->|"wrn"| E["Set wrn_size parameter\n(32 or 160)"]
    D -->|"shake_shake_32"| F["Set shake_shake_widen_factor=2"]
    D -->|"shake_shake_96"| G["Set shake_shake_widen_factor=6"]
    D -->|"shake_shake_112"| H["Set shake_shake_widen_factor=7"]
    D -->|"pyramid_net"| I["No additional parameters"]
    
    E --> J["train(hparams)"]
    F --> J
    G --> J
    H --> J
    I --> J
    
    J --> K["get_model_fn(hparams)"]
    K --> L["build_model() function"]
```

Sources: [image/main.py:602-628](), [image/main.py:149-151]()

## Model Architecture Integration with UDA

The model architectures are integrated with the UDA methodology through a common interface in the training pipeline:

| Stage | Description |
|-------|-------------|
| Model Selection | Command-line parameter `--model_name` selects the architecture |
| Model Construction | `build_model()` function creates the appropriate network |
| Feature Extraction | Model processes both labeled and augmented unlabeled images |
| Supervised Loss | Cross-entropy on labeled examples |
| Unsupervised Loss | Consistency between predictions on original and augmented unlabeled examples |
| Training | Combined loss with appropriate weighting trains the model |

Sources: [image/main.py:308-330](), [image/main.py:331-385]()

## Performance Considerations

The choice of model architecture significantly impacts both performance and computational requirements:

| Model | Parameters | Relative Speed | Accuracy (CIFAR-10 with 4000 labeled examples) |
|-------|------------|----------------|------------------------------------------------|
| WRN-28-2 | ~1.5M | Fast | ~94.7% |
| WRN-28-10 | ~36M | Slow | ~95.7% |
| Shake-Shake | Varies by width | Medium | ~96.0% |
| PyramidNet | ~26M | Slowest | ~96.3% |

These values are approximate and will vary based on specific hyperparameters and training conditions.

Sources: [README.md:18-24]()

## Summary

UDA supports multiple model architectures for image classification tasks. The flexibility to choose different architectures allows researchers to balance computational requirements, model capacity, and regularization strength. All supported architectures—Wide ResNet, Shake-Shake, and PyramidNet with Shake-Drop—integrate with the UDA methodology through a common interface, enabling consistent application of semi-supervised learning techniques across different model types.

---

