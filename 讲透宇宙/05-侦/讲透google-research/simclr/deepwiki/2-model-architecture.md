<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/simclr · page 2 Model Architecture · fetched 2026-11-24 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model.py](model.py)
- [model_util.py](model_util.py)
- [requirements.txt](requirements.txt)
- [tf2/model.py](tf2/model.py)

</details>



This page details the core architecture of SimCLR models. SimCLR is a self-supervised learning framework that uses contrastive learning to learn visual representations without requiring labeled data. This document focuses on the model architecture components, their configurations, and how they interact during different training phases.

For information about data preprocessing and augmentations, see [Data Pipeline](#3). For details about training procedures, see [Training Pipeline](#4).

## Overview

SimCLR's model architecture consists of three main components:

1. **ResNet Backbone**: The base encoder network that extracts representations from images
2. **Projection Head**: A network that maps representations to the space where contrastive loss is applied 
3. **Supervised Head**: A classification layer used during fine-tuning or evaluation

```mermaid
flowchart TD
    subgraph "SimCLR Model Architecture"
        Input["Input Images"]
        BaseEncoder["Base Encoder (ResNet)"]
        ProjHead["Projection Head"]
        SupHead["Supervised Head"]
        
        Input --> BaseEncoder
        BaseEncoder --> Representations["Image Representations"]
        Representations --> ProjHead --> ProjectedRep["Projected Representations"]
        Representations --> SupHead --> Logits["Classification Logits"]
        
        ProjectedRep --> ContrastiveLoss["Contrastive Loss"]
        Logits --> SupervisedLoss["Supervised Loss"]
    end
```

Sources: [model.py:61-86](), [tf2/model.py:227-280]()

## ResNet Backbone

The base encoder network is a ResNet architecture that converts input images into feature representations. SimCLR supports multiple ResNet variants:

- ResNet-50 (default)
- ResNet-101
- ResNet-152
- ResNet with Selective Kernels (SK)

Additionally, the width multiplier can be adjusted (1x, 2x, 3x, 4x) to control the network capacity.

The backbone is implemented in the `resnet.py` file and used in both TensorFlow 1 and 2 implementations of SimCLR.

```mermaid
flowchart TD
    subgraph "ResNet Backbone Configuration"
        Input["Input Images"]
        ResNet["ResNet Model"]
        Output["Feature Representations"]
        
        Input --> ResNet --> Output
        
        Config["Configuration Options:
                - Depth: 50, 101, 152
                - Width Multiplier: 1x, 2x, 3x, 4x
                - SK: True/False
                - fine_tune_after_block: -1 to 4"]
        
        ResNet --- Config
    end
```

Sources: [tf2/model.py:233-236](), [README.md:19-33]()

## Projection Head

The projection head transforms the representations from the base encoder into a space where contrastive loss is applied. SimCLR offers three modes for the projection head:

| Mode | Description | Implementation |
|------|-------------|----------------|
| `none` | No projection, directly uses the encoder output | Identity function |
| `linear` | Single linear layer with batch normalization | FC → BN |
| `nonlinear` | Multi-layer projection with ReLUs | FC → BN → ReLU → FC → BN |

For the `nonlinear` mode, the number of projection layers can be configured via the `num_proj_layers` parameter.

```mermaid
flowchart LR
    subgraph "Projection Head Variants"
        direction TB
        
        Representations["Base Encoder Representations"]
        
        subgraph "No Projection (none)"
            IdFunc["Identity Function"]
        end
        
        subgraph "Linear Projection"
            FC1["Linear Layer"]
            BN1["Batch Norm"]
            FC1 --> BN1
        end
        
        subgraph "Nonlinear Projection"
            FC2["Linear Layer (1)"]
            BN2["Batch Norm (1)"]
            RELU["ReLU"]
            FC3["Linear Layer (2)"]
            BN3["Batch Norm (2)"]
            
            FC2 --> BN2 --> RELU --> FC3 --> BN3
        end
        
        Representations --> IdFunc
        Representations --> FC1
        Representations --> FC2
        
        IdFunc --> ProjOutput1["Projected Representation"]
        BN1 --> ProjOutput2["Projected Representation"]
        BN3 --> ProjOutput3["Projected Representation"]
    end
```

Sources: [model_util.py:141-177](), [tf2/model.py:157-213]()

### Implementation Details

In the TensorFlow 1 implementation, the projection head is implemented in the `projection_head` function in `model_util.py`:

```python
def projection_head(hiddens, is_training, name='head_contrastive'):
  # Creates projection head based on mode (none, linear, or nonlinear)
```

In the TensorFlow 2 implementation, it's implemented as the `ProjectionHead` class in `tf2/model.py`:

```python
class ProjectionHead(tf.keras.layers.Layer):
  # Implements projection head with different modes
```

The projection head output is used during pretraining, while during fine-tuning, the selection of which representation to use can be controlled by the `ft_proj_selector` flag.

Sources: [model_util.py:141-177](), [tf2/model.py:157-213]()

## Supervised Head

The supervised head is a simple linear classifier that maps representations to class logits for supervised classification tasks. It's used during:

1. Fine-tuning with labeled data
2. Linear evaluation of pretrained representations
3. Simultaneous pretraining and linear evaluation (when `lineareval_while_pretraining=True`)

The supervised head consists of a single linear layer that outputs logits for the number of classes in the dataset.

```mermaid
flowchart LR
    subgraph "Supervised Head"
        Representations["Image Representations"] 
        Linear["Linear Layer"] 
        Logits["Classification Logits"]
        
        Representations --> Linear --> Logits
    end
```

Sources: [model_util.py:180-187](), [tf2/model.py:216-225]()

## Training Modes

SimCLR operates in two main training modes, which affect how the model architecture is used:

### Pretraining Mode

In pretraining mode:
- Two augmented views are generated from each input image
- The base encoder and projection head are used to extract representations
- Contrastive loss is applied between different views of the same image and views of different images
- No labels are required

```mermaid
flowchart TD
    subgraph "Pretraining Mode"
        OriginalImg["Original Image"]
        Aug1["Augmented View 1"]
        Aug2["Augmented View 2"]
        Encoder1["Base Encoder"]
        Encoder2["Base Encoder (shared weights)"]
        ProjHead1["Projection Head"]
        ProjHead2["Projection Head (shared weights)"]
        ContrastLoss["Contrastive Loss"]
        
        OriginalImg --> Aug1 & Aug2
        Aug1 --> Encoder1 --> Rep1["Representation 1"]
        Aug2 --> Encoder2 --> Rep2["Representation 2"]
        Rep1 --> ProjHead1 --> Proj1["Projected Rep 1"]
        Rep2 --> ProjHead2 --> Proj2["Projected Rep 2"]
        Proj1 & Proj2 --> ContrastLoss
    end
```

### Fine-tuning Mode

In fine-tuning mode:
- Single view of each input image is used
- Early layers of the base encoder can be frozen (controlled by `fine_tune_after_block`)
- The supervised head is trained on labeled data
- The projection head can be optionally used through the `ft_proj_selector` parameter

```mermaid
flowchart TD
    subgraph "Fine-tuning Mode"
        InputImg["Input Image (with label)"]
        Encoder["Base Encoder"]
        FrozenLayers["Frozen Layers (optional)"]
        TrainableLayers["Trainable Layers"]
        ProjHead["Projection Head (optional)"]
        SupHead["Supervised Head"]
        SupLoss["Supervised Loss"]
        
        InputImg --> Encoder
        Encoder --> FrozenLayers --> TrainableLayers --> Rep["Representation"]
        Rep --> ProjHead --> ProjRep["Projected Rep (optional)"]
        Rep --> SupHead --> Logits["Classification Logits"]
        Logits --> SupLoss
    end
```

Sources: [model.py:42-50](), [tf2/model.py:241-280]()

## Model Configuration Options

The SimCLR model architecture is highly configurable through various flags:

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `resnet_depth` | Depth of ResNet model | 50 | 18, 50, 101, 152 |
| `width_multiplier` | Width multiplier for ResNet | 1 | 1, 2, 3, 4 |
| `proj_head_mode` | Type of projection head | nonlinear | none, linear, nonlinear |
| `proj_out_dim` | Dimension of projection head output | 128 | any integer |
| `num_proj_layers` | Number of layers in projection head | 3 | any integer |
| `ft_proj_selector` | Which projection head layer to use for fine-tuning | 1 | 0, 1, 2, ... |
| `fine_tune_after_block` | ResNet block after which to fine-tune | -1 | -1, 0, 1, 2, 3, 4 |

### Performance Considerations

Based on the pre-trained models table in the README, larger models generally perform better:

- Increasing ResNet depth improves performance (50 → 101 → 152)
- Wider networks (2x, 3x) achieve better results
- Using Selective Kernels (SK) consistently improves performance
- The best performance comes from the deepest and widest models (ResNet-152 with 3X width and SK)

Sources: [README.md:19-33](), [tf2/model.py:227-280]()

## Implementation Differences Between TF1 and TF2

While the overall architecture is the same, there are some implementation differences between the TensorFlow 1 and TensorFlow 2 versions:

1. TF1 uses functions for the projection and supervised heads, while TF2 implements them as classes
2. TF1 uses tf.Estimator while TF2 uses Keras model subclassing
3. TF2 implementation has better support for eager execution and distributed training

Both implementations maintain the same architectural concepts and configuration options.

Sources: [model.py:61-86](), [tf2/model.py:227-280](), [model_util.py:141-177]()

---

