<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/morph-net · page 7 Probabilistic Gating · fetched 2026-11-24 -->

# Probabilistic Gating

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/framework/op_handler_util.py](morph_net/framework/op_handler_util.py)
- [morph_net/probabilistic_gating/BUILD](morph_net/probabilistic_gating/BUILD)
- [morph_net/probabilistic_gating/activation_gating.py](morph_net/probabilistic_gating/activation_gating.py)
- [morph_net/probabilistic_gating/activation_gating_test.py](morph_net/probabilistic_gating/activation_gating_test.py)

</details>



## Purpose and Scope

This document explains the Probabilistic Gating component in MorphNet, which implements stochastic activation gating for neural network structure learning. Probabilistic Gating enables the network to learn which neurons or filters to keep active during training through trainable gating probabilities. This is one of the key regularization methods used in MorphNet for structure learning. For information about other regularization methods, see [Regularization Methods](#2.1).

```mermaid
flowchart LR
    subgraph "MorphNet Structure Learning"
        direction TB
        A["Input Network"] --> B["Apply Probabilistic Gating"]
        B --> C["Training with Regularization"]
        C --> D["Learn Channel Importance"]
        D --> E["Output Pruned Structure"]
    end
    
    subgraph "Probabilistic Gating Details"
        direction TB
        F["LogisticSigmoidGating"] --> G["Sample Gate Values"]
        G --> H["Apply Gates to Activations"]
        H --> I["Backpropagate Through Gates"]
        I --> J["Update Gate Probabilities"]
    end
    
    B --> F
```

Sources: [morph_net/probabilistic_gating/activation_gating.py:1-12]()

## Core Concepts

Probabilistic Gating in MorphNet implements stochastic activation gating using sampling techniques based on the Logistic-Sigmoid reparameterization trick. This approach allows the network to learn which neurons are important during training by associating a trainable probability with each channel.

### Key Features

- **Stochastic Binary Gating**: Channels are either fully on or off based on sampling from learned probabilities
- **Differentiable Approximation**: Uses the Logistic-Sigmoid trick to maintain differentiability
- **Channel-wise Operation**: Gates are applied at the channel level (typically the last dimension)
- **Training/Inference Modes**: Different behavior during training (stochastic) vs. inference (deterministic)
- **Integration with Common Ops**: Can be applied to batch normalization, ReLU, and other operations

Sources: [morph_net/probabilistic_gating/activation_gating.py:1-19]()

## LogisticSigmoidGating

The core implementation is the `LogisticSigmoidGating` Keras layer which provides the gating functionality.

```mermaid
classDiagram
    class LogisticSigmoidGating {
        +axis
        +temperature
        +straight_through
        +log_odds_init
        +soft_mask_for_inference
        +keep_first_channel_alive
        +annealing_rate
        +global_step
        +logits
        +build(activation_shape)
        +call(activation, is_training)
    }
    
    class logistic_sigmoid_gating {
        <<function>>
        +activation
        +axis
        +is_training
        +temperature
        +straight_through
        +log_odds_init
        +soft_mask_for_inference
        +keep_first_channel_alive
        +annealing_rate
        +global_step
        +scope
    }
    
    class _logistic_sigmoid_sample {
        <<function>>
        +logits
        +tau
        +straight_through
    }
    
    LogisticSigmoidGating --> _logistic_sigmoid_sample : "uses"
    logistic_sigmoid_gating --> LogisticSigmoidGating : "instantiates"
```

Sources: [morph_net/probabilistic_gating/activation_gating.py:30-141](), [morph_net/probabilistic_gating/activation_gating.py:144-166](), [morph_net/probabilistic_gating/activation_gating.py:169-230]()

### Implementation Details

The `LogisticSigmoidGating` layer:

1. Creates trainable parameters (logits) that represent the log odds ratio (`log(p/(1-p))`) of keeping each channel active
2. During training, samples from these probabilities to create binary masks
3. Applies these masks to the activations to effectively "turn off" certain channels
4. During inference, can either use deterministic thresholding or soft masks based on configuration

Key parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `axis` | The axis on which to gate (typically channel axis) | 3 |
| `temperature` | Controls the "sharpness" of sampling | 0.001 |
| `straight_through` | Whether to use Straight Through estimator for gradients | False |
| `log_odds_init` | Initial value for log odds | 2.5 (≈92% on) |
| `soft_mask_for_inference` | Whether to use soft mask during inference | True |
| `keep_first_channel_alive` | Whether to always keep first channel active | True |
| `annealing_rate` | Rate for temperature annealing (optional) | None |

Sources: [morph_net/probabilistic_gating/activation_gating.py:43-86]()

### Sampling Mechanism

The core of the probabilistic gating is the sampling mechanism implemented in `_logistic_sigmoid_sample`:

1. Uses a logistic distribution to generate samples
2. Adds these samples to the logits
3. Applies sigmoid function (or hard thresholding if using straight-through)
4. Returns binary or continuous masks based on configuration

```mermaid
flowchart TD
    A["Logits (log odds)"] --> B["Add Logistic Sample"]
    B --> C{"straight_through?"}
    C -->|"Yes"| D["Hard Binary Mask\n(Forward Pass)"]
    C -->|"No"| E["Soft Mask\nσ((logits + sample)/τ)"]
    D --> F["Soft Gradient\n(Backward Pass)"]
    E --> G["Same Gradient\n(Backward Pass)"]
    F --> H["Apply to Activation"]
    G --> H
```

Sources: [morph_net/probabilistic_gating/activation_gating.py:169-230]()

## Integration with Neural Networks

MorphNet provides several utilities to easily add gating to common neural network operations.

### Helper Functions

| Function | Description |
|----------|-------------|
| `gated_batch_norm` | Adds gating to batch normalization operations |
| `gated_relu_activation` | Adds gating to ReLU activation functions |
| `add_gating_to_fn` | General utility to add gating to any TensorFlow function |

Examples of usage:

```python
# Add gating to batch normalization
gated_bn = activation_gating.gated_batch_norm()
gated_activation = gated_bn(activation, is_training=True)

# Add gating to ReLU
gated_relu = activation_gating.gated_relu_activation()
gated_activation = gated_relu(activation, is_training=True)
```

Sources: [morph_net/probabilistic_gating/activation_gating.py:233-307]()

## Usage in MorphNet Framework

Within the MorphNet framework, Probabilistic Gating serves as one of the regularization methods for structure learning. It works by:

1. Adding trainable gate parameters to key operations in the network
2. During training, these gates learn which channels are important
3. After training, channels with low gate probabilities can be pruned
4. The pruned structure can then be used to define a new, more efficient network architecture

```mermaid
flowchart TD
    subgraph "Neural Network"
        Conv1["Conv2D Layer"] --> BN1["BatchNorm"]
        BN1 --> Act1["ReLU"]
        Act1 --> Conv2["Conv2D Layer"]
        Conv2 --> BN2["BatchNorm"]
        BN2 --> Act2["ReLU"]
    end
    
    subgraph "Gated Network"
        GConv1["Conv2D Layer"] --> GBN1["gated_batch_norm()"]
        GBN1 --> GAct1["ReLU"]
        GAct1 --> GConv2["Conv2D Layer"]
        GConv2 --> GBN2["gated_batch_norm()"]
        GBN2 --> GAct2["ReLU"]
    end
    
    Original["Original Network"] --> Gated["Add Probabilistic Gating"]
    Gated --> Train["Train with Regularization"]
    Train --> Extract["Extract Channel Importance\n(gate probabilities)"]
    Extract --> Prune["Prune Low-Probability Channels"]
    Prune --> Retrain["Retrain Pruned Network"]
```

Sources: [morph_net/probabilistic_gating/activation_gating.py:1-12](), [morph_net/probabilistic_gating/activation_gating.py:233-307]()

## Integration with OpRegularizerManager

The Probabilistic Gating mechanism integrates with MorphNet's `OpRegularizerManager` framework. When using Logistic Sigmoid Gating, special handling is provided by the framework:

1. The `op_handler_util.py` detects gating operations with checks like `'GumbelPrefix' in op.type`
2. This allows the regularization framework to properly account for these operations when calculating costs and applying regularization

Sources: [morph_net/framework/op_handler_util.py:34-35]()

## Technical Implementation Notes

### Custom TensorFlow Operations

The `_logistic_sigmoid_sample` function defines a custom TensorFlow operation using `function.Defun` to properly handle both forward and backward passes. This is crucial for maintaining differentiability during training while implementing stochastic binary behavior.

### Temperature Parameter

The `temperature` parameter (tau) controls the sharpness of the sigmoid function during sampling:
- Lower values (closer to 0) make the sigmoid more like a step function
- Higher values make the sigmoid smoother
- The temperature can be annealed during training to gradually increase the discreteness of the gates

### Straight-Through Estimator

When `straight_through=True`, the implementation uses the Straight-Through estimator:
- Forward pass: Uses hard binary thresholding (completely on/off)
- Backward pass: Uses gradients from a differentiable approximation (sigmoid)

This technique allows using truly binary values while still allowing gradient flow during backpropagation.

Sources: [morph_net/probabilistic_gating/activation_gating.py:169-230]()

## Testing and Verification

The `activation_gating_test.py` file contains unit tests that verify the correct behavior of the probabilistic gating mechanisms, including:

1. Testing mask generation with different logit values
2. Verifying the proper graph construction
3. Testing integration with operations like batch normalization
4. Verifying behavior in training vs. inference modes

Sources: [morph_net/probabilistic_gating/activation_gating_test.py:20-115]()

---

