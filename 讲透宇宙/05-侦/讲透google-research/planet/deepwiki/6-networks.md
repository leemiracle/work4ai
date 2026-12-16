<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/planet · page 6 Networks · fetched 2026-11-24 -->

# Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [planet/networks/basic.py](planet/networks/basic.py)
- [planet/networks/conv_ha.py](planet/networks/conv_ha.py)

</details>



This document covers the neural network architectures used in PlaNet for encoding observations, decoding reconstructions, and generating probability distributions. The networks serve as fundamental building blocks that connect the system's state-space models to raw observations and enable learning from visual inputs.

For information about how these networks integrate with state-space models, see [Models](#3). For details on how network configurations are specified, see [Model Configuration](#2.2).

## Network Architecture Overview

PlaNet employs two main categories of neural networks that work together to process observations and generate predictions:

**Basic Networks**: Feed-forward networks that map states to probability distributions over various data types. These are used for predicting rewards, values, and other scalar or vector quantities.

**Convolutional Networks**: Specialized encoder-decoder networks designed for processing visual observations, converting between pixel space and latent feature representations.

```mermaid
graph TD
    A["Raw Observations"] --> B["conv_ha.encoder"]
    B --> C["1024-dim Features"]
    C --> D["State-Space Models"]
    D --> E["State Representations"]
    E --> F["conv_ha.decoder"]
    F --> G["Reconstructed Observations"]
    E --> H["basic.feed_forward"]
    H --> I["Reward/Value Distributions"]
```

*Network Data Flow Architecture*

Sources: [planet/networks/basic.py:1-60](), [planet/networks/conv_ha.py:1-55]()

## Basic Networks

The `feed_forward` function in [planet/networks/basic.py:27-59]() creates multi-layer perceptrons that map input states to probability distributions. These networks are primarily used for predicting scalar values like rewards or generating distributions over action spaces.

### Feed-Forward Architecture

```mermaid
graph TD
    A["Input State"] --> B["Stop Gradient?"]
    B --> C["Dense Layer 1"]
    C --> D["ReLU Activation"]
    D --> E["Dense Layer 2"]
    E --> F["ReLU Activation"]
    F --> G["Output Dense Layer"]
    G --> H["Mean Prediction"]
    F --> I["Std Dense Layer?"]
    I --> J["Learned Standard Deviation"]
    H --> K["Distribution Creation"]
    J --> K
    K --> L["Normal/TruncatedNormal/TanhNormal/Deterministic"]
```

*Basic Feed-Forward Network Structure*

### Distribution Types

The `feed_forward` function supports multiple output distribution types:

| Distribution Type | Use Case | Implementation |
|-------------------|----------|----------------|
| `normal` | General continuous predictions | `tfd.Normal(mean, std)` |
| `truncated_normal` | Bounded continuous values | `tfd.TruncatedNormal(mean, std, low, high)` |
| `tanh_normal` | Action distributions | `tfd.TransformedDistribution` with Tanh bijector |
| `deterministic` | Point estimates | `tfd.Deterministic(mean)` |

Key parameters controlled through configuration:
- `num_layers`: Number of hidden layers (default: 2)
- `units`: Hidden layer size (default: 100)
- `activation`: Activation function (default: `tf.nn.relu`)
- `std`: Standard deviation handling ('learned' or fixed value)

Sources: [planet/networks/basic.py:27-59]()

## Convolutional Networks

The convolutional networks in [planet/networks/conv_ha.py:1-55]() handle the encoding and decoding of visual observations. The "conv_ha" name indicates these are convolutional networks with specific architectural choices for handling high-dimensional observations.

### Encoder Architecture

The `encoder` function [planet/networks/conv_ha.py:26-38]() processes 64x64x3 RGB images through a series of convolutional layers:

```mermaid
graph TD
    A["Input: 64x64x3 Image"] --> B["Reshape to [-1, 64, 64, 3]"]
    B --> C["Conv2D: 32 filters, 4x4, stride=2"]
    C --> D["Conv2D: 64 filters, 4x4, stride=2"] 
    D --> E["Conv2D: 128 filters, 4x4, stride=2"]
    E --> F["Conv2D: 256 filters, 4x4, stride=2"]
    F --> G["Flatten"]
    G --> H["Output: 1024-dim features"]
```

*Convolutional Encoder Architecture*

### Decoder Architecture

The `decoder` function [planet/networks/conv_ha.py:41-54]() reconstructs images from 1024-dimensional state representations:

```mermaid
graph TD
    A["Input State"] --> B["Dense: 1024 units"]
    B --> C["Reshape to [1, 1, 1024]"]
    C --> D["Conv2DTranspose: 128 filters, 5x5, stride=2"]
    D --> E["Conv2DTranspose: 64 filters, 5x5, stride=2"]
    E --> F["Conv2DTranspose: 32 filters, 6x6, stride=2"]
    F --> G["Conv2DTranspose: 3 filters, 6x6, stride=2"]
    G --> H["Output: Normal Distribution over 64x64x3"]
```

*Convolutional Decoder Architecture*

### Network Specifications

**Encoder Layers**:
- Layer 1: 32 filters, 4×4 kernel, stride 2, ReLU → 32×32×32
- Layer 2: 64 filters, 4×4 kernel, stride 2, ReLU → 16×16×64  
- Layer 3: 128 filters, 4×4 kernel, stride 2, ReLU → 8×8×128
- Layer 4: 256 filters, 4×4 kernel, stride 2, ReLU → 4×4×256
- Flatten: → 1024 features

**Decoder Layers**:
- Dense: 1024 → 1×1×1024
- Layer 1: 128 filters, 5×5 kernel, stride 2, ReLU → 2×2×128
- Layer 2: 64 filters, 5×5 kernel, stride 2, ReLU → 4×4×64
- Layer 3: 32 filters, 6×6 kernel, stride 2, ReLU → 8×8×32
- Layer 4: 3 filters, 6×6 kernel, stride 2 → 64×64×3

The decoder outputs a `tfd.Normal` distribution with mean from the final layer and fixed standard deviation of 1.0.

Sources: [planet/networks/conv_ha.py:26-54]()

## Integration with PlaNet System

These networks integrate with the broader PlaNet system through the configuration system and model architectures:

```mermaid
graph TD
    A["Model Configuration"] --> B["Network Selection"]
    B --> C["encoder: conv_ha"]
    B --> D["decoder: conv_ha"] 
    B --> E["head: basic.feed_forward"]
    
    F["State-Space Models"] --> G["DRNN/RSSM/SSM Cells"]
    G --> H["State Representations"]
    
    C --> I["Visual Feature Extraction"]
    I --> F
    H --> D
    H --> E
    D --> J["Image Reconstruction Loss"]
    E --> K["Reward/Value Predictions"]
```

*Network Integration in PlaNet System*

The networks are specified in configuration files where:
- `encoder` and `decoder` typically use "conv_ha" for visual tasks
- Various `head` networks use `basic.feed_forward` for different prediction tasks
- Network parameters are configured through the model configuration system

Sources: [planet/networks/basic.py:1-60](), [planet/networks/conv_ha.py:1-55]()

---

