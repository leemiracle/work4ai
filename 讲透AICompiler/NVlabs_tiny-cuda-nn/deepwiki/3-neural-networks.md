<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/tiny-cuda-nn · page 3 Neural Networks · fetched 2026-11-17 -->

# Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tiny-cuda-nn/common_device.h](include/tiny-cuda-nn/common_device.h)
- [src/network.cu](src/network.cu)

</details>



This document details the neural network components within the Tiny-CUDA-NN library. It covers the core network architecture, available implementations, and how networks can be configured and used. For information about input encodings that transform network inputs, see [Input Encodings](#4).

## Overview

Tiny-CUDA-NN provides optimized neural network implementations designed for high-performance inference and training on NVIDIA GPUs. The library focuses on fully connected multi-layer perceptrons (MLPs) with specialized implementations that leverage CUDA optimizations.

```mermaid
flowchart TD
    subgraph "Neural Network System"
        Network["Network Abstract Base Class"]
        DiffObj["DifferentiableObject"]
        FFMLP["FullyFusedMLP"]
        CMLP["CutlassMLP"]
        ActFunc["Activation Functions"]
        Creation["Network Creation Factory"]
        
        DiffObj --> Network
        Network --> FFMLP
        Network --> CMLP
        ActFunc --> Network
        Network --> Creation
    end
    
    subgraph "External Integration"
        JSON["JSON Configuration"]
        InputEnc["Input Encodings"]
        Train["Training System"]
        
        JSON --> Creation
        Network --> InputEnc
        Network --> Train
    end
```

Sources: [src/network.cu:28-74]()/[include/tiny-cuda-nn/common_device.h:38-167]()

## Network Base Class

All neural networks in Tiny-CUDA-NN derive from the `Network` abstract base class, which itself inherits from `DifferentiableObject`. This common interface enables consistent training and inference across different network implementations.

```mermaid
classDiagram
    class DifferentiableObject {
        <<abstract>>
        +forward()
        +backward()
        +inference()
        +n_params()
    }
    
    class Network {
        <<abstract>>
        +forward_impl()
        +backward_impl()
        +inference_mixed_precision_impl()
        +n_input_dims() : uint32_t
        +n_output_dims() : uint32_t
        +input_layout() : MatrixLayout
        +output_layout() : MatrixLayout
    }
    
    DifferentiableObject <|-- Network
    Network <|-- FullyFusedMLP
    Network <|-- CutlassMLP
    
    class FullyFusedMLP {
        +N_NEURONS : template parameter
        +forward_impl()
        +backward_impl()
        +inference_mixed_precision_impl()
    }
    
    class CutlassMLP {
        +forward_impl()
        +backward_impl()
        +inference_mixed_precision_impl()
    }
```

The `Network` interface defines the following key operations:
- `forward_impl()` - Compute network outputs from inputs
- `backward_impl()` - Compute gradients for backpropagation
- `inference_mixed_precision_impl()` - Perform inference with potentially lower precision

Sources: [src/network.cu:30-47]()

## Network Implementations

Tiny-CUDA-NN provides two primary MLP implementations:

### FullyFusedMLP

The `FullyFusedMLP` implementation uses a "megakernel" approach where the entire network evaluation is performed in a single CUDA kernel. This high-performance implementation:

- Only supports fixed neuron counts (16, 32, 64, or 128 neurons per layer)
- Requires half precision (`__half`) format
- Needs GPU architecture SM 75 or higher (Turing architecture and above)
- Uses CUDA Warp Matrix Multiply-Accumulate (WMMA) operations for maximum throughput
- Offers the highest performance when constraints are met

```mermaid
flowchart LR
    subgraph "FullyFusedMLP Processing"
        Input["Input"] --> WMMA["WMMA Operations"]
        WMMA --> SharedMem["Shared Memory"]
        SharedMem --> Activation["Activation Functions"]
        Activation --> NextLayer["Next Layer or Output"]
    end
```

Sources: [src/network.cu:100-125]()

### CutlassMLP

The `CutlassMLP` is a more flexible implementation based on NVIDIA's CUTLASS template library:

- Supports any number of neurons per layer
- Works with both half (`__half`) and single precision (`float`) formats
- Compatible with all supported CUDA architectures
- Uses optimized matrix multiplication routines from CUTLASS
- Provides a balance between flexibility and performance

```mermaid
flowchart LR
    subgraph "CutlassMLP Processing"
        Input["Input"] --> MatMul["CUTLASS MatMul"]
        MatMul --> Bias["Bias Addition"]
        Bias --> Activation["Activation Functions"]
        Activation --> NextLayer["Next Layer or Output"]
    end
```

Sources: [src/network.cu:126-135]()

## Activation Functions

The library supports various activation functions that can be applied to hidden layers and outputs. These are implemented as GPU device functions in `common_device.h`.

```mermaid
classDiagram
    class Activation {
        <<enumeration>>
        None
        ReLU
        Exponential
        Sine
        Sigmoid
        Squareplus
        Softplus
        Tanh
        LeakyReLU
    }
    
    class ActivationOps {
        +warp_activation() : Forward pass
        +warp_activation_backward() : Backward pass using output values
        +warp_activation_backward_in() : Backward pass using input values
    }
    
    Activation -- ActivationOps
```

Each activation function has:
- Forward implementation for inference
- Backward implementations for gradient computation
- Specialized CUDA kernels for efficient evaluation

Table of activation functions and their properties:

| Activation | Formula | Derivative | Notes |
|------------|---------|------------|-------|
| ReLU | max(x, 0) | x > 0 ? 1 : 0 | Fast, sparse activations |
| Sigmoid | 1/(1+e^(-x)) | s(x) * (1-s(x)) | Output range [0, 1] |
| Tanh | tanh(x) | 1 - tanh^2(x) | Output range [-1, 1] |
| Sine | sin(x) | cos(x) | Periodic, useful for certain tasks |
| Exponential | e^x | e^x | Unbounded positive range |
| Squareplus | 0.5 * (x + sqrt(x² + 4))/K | y²/(y² + 1) | Smooth ReLU approximation |
| Softplus | log(1+e^(x*K))/K | sigmoid(x*K) | Smooth ReLU approximation |
| LeakyReLU | x > 0 ? x : 0.01*x | x > 0 ? 1 : 0.01 | Prevents "dead" neurons |

Sources: [include/tiny-cuda-nn/common_device.h:86-304]()

## Network Creation and Configuration

Networks are created through a factory pattern in the `create_network` function, which accepts a JSON configuration. This allows for flexible specification of network architecture via configuration files.

```mermaid
flowchart TD
    JSON["JSON Configuration"] --> Parser["select_network()"]
    Parser --> Factory["create_network()"]
    
    Factory --> FFMLP["FullyFusedMLP"]
    Factory --> CMLP["CutlassMLP"]
    
    subgraph "JSON Example"
        direction TB
        json["{
            'otype': 'FullyFusedMLP',
            'n_neurons': 128,
            'n_hidden_layers': 5,
            'n_input_dims': 32,
            'n_output_dims': 3,
            'activation': 'ReLU',
            'output_activation': 'None'
        }"]
    end
    
    JSON --- json
```

Key network configuration parameters:
- `otype`: Network type ("FullyFusedMLP", "CutlassMLP", or "MLP" which auto-selects)
- `n_neurons`: Number of neurons per hidden layer
- `n_hidden_layers`: Number of hidden layers in the network
- `n_input_dims`: Dimensionality of the input
- `n_output_dims`: Dimensionality of the output
- `activation`: Activation function for hidden layers
- `output_activation`: Activation function for the output layer

The `select_network` function ([src/network.cu:48-74]()) handles the automatic selection of the appropriate network implementation based on:
- The requested network type
- The GPU architecture
- The precision requirements

Sources: [src/network.cu:48-147]()

## Data Flow

The following diagram illustrates the data flow through a neural network during forward and backward passes:

```mermaid
flowchart TD
    subgraph "Forward Pass"
        Input["Input Data"] -->|"GPUMatrix"| Network
        Network -->|"Layer 1"| Act1["Activation 1"]
        Act1 -->|"Layer 2"| Act2["Activation 2"]
        Act2 -->|"..."| ActN["Activation N"]
        ActN -->|"Output Layer"| Output["Output Data"]
    end
    
    subgraph "Backward Pass"
        GradOut["Output Gradients"] --> BackLayer["Backward Output Layer"]
        BackLayer --> BackActN["Backward Activation N"]
        BackActN --> BackAct2["Backward Activation 2"]
        BackAct2 --> BackAct1["Backward Activation 1"]
        BackAct1 --> GradIn["Input Gradients"]
        
        BackLayer -.->|"Update Weights"| WeightsN["Output Layer Weights"]
        BackActN -.->|"Update Weights"| WeightsNm1["Layer N Weights"]
        BackAct2 -.->|"Update Weights"| Weights2["Layer 2 Weights"]
        BackAct1 -.->|"Update Weights"| Weights1["Layer 1 Weights"]
    end
    
    Output --> GradOut
```

Neural networks in Tiny-CUDA-NN are fully-connected MLPs that operate on batches of data stored in GPU memory. The core computation is a series of matrix multiplications followed by element-wise activation functions. The library uses specialized CUDA kernels to optimize these operations for neural networks.

Sources: [include/tiny-cuda-nn/common_device.h:724-757]()

## Integration with Other Components

Neural networks integrate with other components in the Tiny-CUDA-NN ecosystem, particularly:

```mermaid
flowchart TD
    subgraph "System Integration"
        Network["Network"]
        NetworkWithEnc["NetworkWithInputEncoding"]
        Encoding["Input Encoding"]
        Trainer["Trainer"]
        Optimizer["Optimizer"]
        JSON["JSON Configuration"]
        
        Network --- NetworkWithEnc
        Encoding --- NetworkWithEnc
        Network --- Trainer
        Trainer --- Optimizer
        JSON --> Network
        JSON --> Encoding
        JSON --> Trainer
        JSON --> Optimizer
    end
```

1. **Input Encodings**: Networks can be combined with input encodings through the `NetworkWithInputEncoding` class, which transforms raw inputs before feeding them to the network. For details, see [Input Encodings](#4) and [NetworkWithInputEncoding](#3.3).

2. **Training System**: Networks implement the `DifferentiableObject` interface, allowing them to be used with the training system. This enables automatic computation of gradients for backpropagation. For more information, see [Training System](#5).

3. **JSON Configuration**: Networks can be configured via JSON, making them easy to integrate into configuration-driven applications.

Sources: [src/network.cu:39-47]()

## Summary

Tiny-CUDA-NN provides highly optimized neural network implementations that balance performance and flexibility:

- `FullyFusedMLP`: Maximum performance with fixed neuron counts and half precision
- `CutlassMLP`: Flexible architecture with broader compatibility

The library offers a comprehensive set of activation functions and integrates seamlessly with other Tiny-CUDA-NN components through a consistent interface and JSON-based configuration system.

---

