<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/convnetjs · extra page Activation and Pooling Layers · fetched 2026-11-19 -->

# Activation and Pooling Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/convnet_layers_nonlinearities.js](src/convnet_layers_nonlinearities.js)
- [src/convnet_layers_pool.js](src/convnet_layers_pool.js)

</details>



## Purpose and Scope

This document details the activation (nonlinearity) layers and pooling operations available in ConvNetJS. Activation functions introduce non-linearity into neural networks, allowing them to learn complex patterns, while pooling operations reduce spatial dimensions and provide translation invariance. These components are essential building blocks that work alongside the convolutional and fully connected layers covered in [Convolutional and Fully Connected Layers](#2.3.2).

## Activation Layers

Activation layers apply element-wise nonlinear transformations to their inputs. ConvNetJS implements four common activation functions: ReLU, Sigmoid, Tanh, and Maxout.

```mermaid
flowchart LR
    subgraph "Common Layer Interface"
        forward["forward(V, is_training)"]
        backward["backward()"]
        getParams["getParamsAndGrads()"]
        toJSON["toJSON()"]
        fromJSON["fromJSON(json)"]
    end
    
    subgraph "Activation Layers"
        ReluLayer["ReluLayer"]
        SigmoidLayer["SigmoidLayer"]
        TanhLayer["TanhLayer"]
        MaxoutLayer["MaxoutLayer"]
    end
    
    ReluLayer --> forward
    ReluLayer --> backward
    ReluLayer --> getParams
    ReluLayer --> toJSON
    ReluLayer --> fromJSON
    
    SigmoidLayer --> forward
    SigmoidLayer --> backward
    SigmoidLayer --> getParams
    SigmoidLayer --> toJSON
    SigmoidLayer --> fromJSON
    
    TanhLayer --> forward
    TanhLayer --> backward
    TanhLayer --> getParams
    TanhLayer --> toJSON
    TanhLayer --> fromJSON
    
    MaxoutLayer --> forward
    MaxoutLayer --> backward
    MaxoutLayer --> getParams
    MaxoutLayer --> toJSON
    MaxoutLayer --> fromJSON
```

Sources: [src/convnet_layers_nonlinearities.js:1-290]()

### ReLU Layer

The Rectified Linear Unit (ReLU) implements the nonlinearity `f(x) = max(0, x)`, which outputs the input for all positive values and zero for all negative values.

#### Implementation Details

- **Forward Pass**: Clones the input volume and applies the threshold function to each element
- **Backward Pass**: Gradients only flow through units that were active (positive) in the forward pass
- **Parameters**: None (parameter-free layer)

```mermaid
flowchart LR
    subgraph "ReluLayer"
        in["Input x"] --> operation["max(0,x)"] --> out["Output"]
    end
    
    subgraph "Gradient Flow"
        grad_in["Input Gradient"] --> condition{"x > 0?"}
        condition -->|"Yes"| pass["Pass Gradient"]
        condition -->|"No"| zero["Zero Gradient"]
    end
```

Sources: [src/convnet_layers_nonlinearities.js:5-56]()

### Sigmoid Layer

The Sigmoid layer implements the nonlinearity `f(x) = 1/(1+e^(-x))`, which squashes the input into the range (0,1).

#### Implementation Details

- **Forward Pass**: Applies the sigmoid function to each element of the input volume
- **Backward Pass**: Computes the derivative as `v * (1 - v)` where `v` is the output of the sigmoid
- **Parameters**: None (parameter-free layer)

```mermaid
flowchart LR
    subgraph "SigmoidLayer"
        in["Input x"] --> operation["1/(1+e^(-x))"] --> out["Output [0,1]"]
    end
    
    subgraph "Gradient Flow"
        grad_in["Input Gradient"] --> scale["Scale by v*(1-v)"] --> grad_out["Output Gradient"]
    end
```

Sources: [src/convnet_layers_nonlinearities.js:58-110]()

### Tanh Layer

The Tanh layer implements the hyperbolic tangent nonlinearity `f(x) = (e^(2x) - 1)/(e^(2x) + 1)`, which squashes the input into the range (-1,1).

#### Implementation Details

- **Forward Pass**: Applies the tanh function to each element of the input volume
- **Backward Pass**: Computes the derivative as `(1 - v^2)` where `v` is the output of the tanh
- **Parameters**: None (parameter-free layer)

```mermaid
flowchart LR
    subgraph "TanhLayer"
        in["Input x"] --> operation["tanh(x)"] --> out["Output [-1,1]"]
    end
    
    subgraph "Gradient Flow"
        grad_in["Input Gradient"] --> scale["Scale by (1-v^2)"] --> grad_out["Output Gradient"]
    end
```

Sources: [src/convnet_layers_nonlinearities.js:228-283]()

### Maxout Layer

The Maxout layer implements a more complex nonlinearity that takes groups of neurons and outputs the maximum value within each group. This allows the network to learn a piecewise linear approximation of any convex function.

#### Implementation Details

- **Forward Pass**: Divides input units into groups of size `group_size` and outputs the maximum value within each group
- **Backward Pass**: Gradient only flows through the unit that had the maximum value in each group
- **Configuration**: Requires specifying `group_size` (default 2)
- **Output Size**: The output depth is reduced by a factor of `group_size`

```mermaid
flowchart TD
    subgraph "MaxoutLayer"
        in["Input Features"] --> groups["Group into blocks of size group_size"]
        groups --> max["Take maximum within each group"]
        max --> out["Output Features (reduced depth)"]
    end
    
    subgraph "Memory Management"
        switches["Store indices of max values"]
        switches --> backward["Use during backward pass"]
    end
```

Sources: [src/convnet_layers_nonlinearities.js:112-226]()

## Pooling Layer

The Pooling layer reduces the spatial dimensions (width and height) of the input volume. ConvNetJS implements max pooling, which takes the maximum value in each pooling window.

### Implementation Details

- **Forward Pass**: Slides a window of size `sx × sy` over the input volume and takes the maximum value within each window
- **Backward Pass**: Gradient only flows through the unit that had the maximum value in each pooling window
- **Configuration**:
  - `sx`, `sy`: Filter size (default: `sy = sx`)
  - `stride`: Step size for sliding the window (default: 2)
  - `pad`: Zero-padding around the input volume (default: 0)

```mermaid
flowchart TD
    subgraph "PoolLayer Configuration"
        sx["sx: Filter width"]
        sy["sy: Filter height"]
        stride["stride: Step size"]
        pad["pad: Zero padding"]
    end
    
    subgraph "Forward Process"
        input["Input Volume"] --> slide["Slide window across volume"]
        slide --> max["Take maximum in each window"]
        max --> output["Output Volume (reduced size)"]
    end
    
    subgraph "Size Calculation"
        calc["out_sx = floor((in_sx + pad*2 - sx)/stride + 1)"]
    end
    
    subgraph "Backward Process"
        switches["Track position (switchx, switchy) of max values"]
        grad["Route gradients only to max positions"]
    end
```

Sources: [src/convnet_layers_pool.js:1-126]()

## Common Layer Interface

All activation and pooling layers share a common interface that makes them compatible with the `Net` class in ConvNetJS.

### Key Methods

| Method | Description |
|--------|-------------|
| `forward(V, is_training)` | Processes input volume `V` and returns the layer's output |
| `backward()` | Computes gradients with respect to the input volume |
| `getParamsAndGrads()` | Returns layer parameters and gradients (empty for activation/pooling) |
| `toJSON()` | Serializes layer configuration to JSON |
| `fromJSON(json)` | Deserializes layer configuration from JSON |

### Layer Dimensions

All layers maintain their spatial dimensions through these properties:
- `out_sx`: Output width
- `out_sy`: Output height  
- `out_depth`: Output depth (channels)

```mermaid
flowchart TD
    subgraph "Layer Lifecycle"
        creation["1. Layer Creation/Configuration"]
        forward["2. Forward Pass (Inference/Training)"]
        backward["3. Backward Pass (Training Only)"]
        params["4. Parameter Updates (via Trainer)"]
        serialization["5. Serialization/Deserialization"]
    end
    
    creation --> forward
    forward --> backward
    backward --> params
    params --> forward
    
    creation --> serialization
    serialization --> creation
```

Sources: [src/convnet_layers_nonlinearities.js:1-290](), [src/convnet_layers_pool.js:1-126]()

## Implementation Notes

### Activation Layers

- All activation functions operate element-wise on the input volume
- None have learnable parameters (return empty array from `getParamsAndGrads()`)
- ReLU is generally the most computationally efficient activation function
- Forward and backward operations preserve the spatial dimensions of the input

### Pooling Layer

- Primarily uses max pooling rather than average pooling
- Tracks the positions of maximum values to properly route gradients during backpropagation
- Reduces spatial dimensions while preserving depth
- Helps provide translation invariance and reduces computation in subsequent layers

Sources: [src/convnet_layers_pool.js:30-92](), [src/convnet_layers_nonlinearities.js:17-56]()

---

