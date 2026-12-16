<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/tiny-cuda-nn · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCUMENTATION.md](DOCUMENTATION.md)
- [README.md](README.md)
- [include/tiny-cuda-nn/common.h](include/tiny-cuda-nn/common.h)
- [include/tiny-cuda-nn/config.h](include/tiny-cuda-nn/config.h)
- [include/tiny-cuda-nn/gpu_memory.h](include/tiny-cuda-nn/gpu_memory.h)
- [include/tiny-cuda-nn/multi_stream.h](include/tiny-cuda-nn/multi_stream.h)

</details>



Tiny-CUDA-NN is a high-performance neural network framework focused on GPU acceleration through CUDA. It provides a compact, self-contained implementation that enables both training and inference of neural networks with a specific emphasis on speed and efficiency for small-to-medium sized architectures.

This document provides a high-level overview of the Tiny-CUDA-NN library, its purpose, capabilities, and architecture. For more details on specific components, see the dedicated pages on [Core Systems](#2), [Neural Networks](#3), [Input Encodings](#4), and [Training System](#5).

## Purpose and Key Features

Tiny-CUDA-NN was designed to provide lightning-fast neural network primitives that leverage the full power of NVIDIA GPUs, particularly specialized for:

- **Performance-critical applications** like real-time rendering where milliseconds matter
- **Small to medium-sized neural networks** that can benefit from specialized implementations
- **Applications requiring input encoding techniques** such as those used in NeRF and similar fields

The framework's key features include:

- A "fully fused" MLP implementation that significantly outperforms general-purpose frameworks
- Multiresolution hash encoding for efficient representation of spatial data
- Various input encodings optimized for different use cases
- Efficient memory management tailored for GPU computation
- Support for multiple optimizers and loss functions
- Integration with PyTorch through extension modules

Performance is a primary focus, with the fully fused MLP implementation demonstrating significantly faster execution than equivalent TensorFlow implementations:

```mermaid
graph LR
    subgraph "Performance Comparison"
        direction LR
        FF["Fully Fused MLP"] -->|"~10-20x faster"| TF["TensorFlow w/ XLA"]
    end
```

Sources: [README.md:5-8]()

## Architecture Overview

Tiny-CUDA-NN follows a modular architecture designed around several key abstractions:

```mermaid
graph TD
    subgraph "Tiny-CUDA-NN Main Components"
        API["JSON Configuration API"] --> Model["TrainableModel"]
        
        Model --> Network["Network Classes"]
        Model --> Encoding["Input Encodings"]
        Model --> Loss["Loss Functions"]
        Model --> Optimizer["Optimizers"]
        Model --> Trainer["Training System"]
        
        Network --> FFMLP["FullyFusedMLP"]
        Network --> CMLP["CutlassMLP"]
        
        Encoding --> GridEnc["Grid Encoding"]
        Encoding --> FreqEnc["Frequency Encoding"]
        Encoding --> OtherEnc["Other Encodings"]
        
        CoreInfra["Core Infrastructure"] --> Network
        CoreInfra --> Encoding
        CoreInfra --> Trainer
        
        GPUMem["GPU Memory Management"] --> CoreInfra
        MultiStream["Multi-Stream Processing"] --> CoreInfra
        MathUtils["Math Utilities"] --> CoreInfra
    end
```

Sources: [include/tiny-cuda-nn/common.h](), [include/tiny-cuda-nn/config.h](), [README.md:10-66]()

The architecture is built around a hierarchical organization of components:

1. **Core Infrastructure** provides the foundation with memory management, multi-stream processing, and mathematical utilities
2. **Neural Networks** and **Input Encodings** form the computational pipeline
3. **Training System** combines networks with optimizers and loss functions
4. **API Layer** provides a consistent interface for configuration and usage

## Core Infrastructure

### Memory Management

Tiny-CUDA-NN implements specialized memory management to maximize GPU performance:

```mermaid
classDiagram
    class GPUMemory~T~ {
        -T* m_data
        -size_t m_size
        -bool m_managed
        +resize(size_t)
        +enlarge(size_t)
        +copy_from_host()
        +copy_to_host()
        +memset()
    }
    
    class GPUMemoryArena {
        -CUdeviceptr m_base_address
        -size_t m_size
        -std::vector~CUmemGenericAllocationHandle~ m_handles
        +allocate(size_t)
        +free(size_t)
        +enlarge(size_t)
    }
    
    class Allocation {
        -uint8_t* m_data
        -cudaStream_t m_stream
        -size_t m_offset
        -std::shared_ptr~GPUMemoryArena~ m_workspace
        +data()
        +stream()
    }
    
    GPUMemoryArena --> Allocation : creates
    Allocation --> GPUMemoryArena : references
```

The memory management system consists of:

- `GPUMemory<T>`: Template class for type-safe GPU memory allocation and manipulation
- `GPUMemoryArena`: Efficient memory arena that minimizes allocation overhead during training
- `Allocation`: RAII wrapper for temporary allocations from the arena

Sources: [include/tiny-cuda-nn/gpu_memory.h:59-392](), [include/tiny-cuda-nn/gpu_memory.h:426-697]()

### Multi-Stream Processing

To leverage parallelism on the GPU, Tiny-CUDA-NN provides tools for managing multiple CUDA streams:

```mermaid
classDiagram
    class StreamAndEvent {
        -cudaStream_t m_stream
        -cudaEvent_t m_event
        +wait_for(cudaEvent_t)
        +wait_for(cudaStream_t)
        +signal(cudaStream_t)
        +get()
    }
    
    class MultiStream {
        -std::vector~StreamAndEvent~ m_streams
        -size_t m_n_streams
        -cudaEvent_t m_event
        +wait_for(cudaStream_t)
        +signal(cudaStream_t)
        +resize(size_t)
        +get(size_t)
    }
    
    class SyncedMultiStream {
        -std::shared_ptr~MultiStream~ m_multi_stream
        -cudaStream_t m_main_stream
        -size_t m_n_streams
        +get(size_t)
    }
    
    SyncedMultiStream --> MultiStream : contains
    MultiStream --> StreamAndEvent : contains
```

This system enables:
- Parallel execution of neural network operations
- Efficient synchronization between streams
- Resource sharing across multiple operations

Sources: [include/tiny-cuda-nn/multi_stream.h:41-94](), [include/tiny-cuda-nn/multi_stream.h:96-148](), [include/tiny-cuda-nn/multi_stream.h:196-252]()

## Neural Networks

Tiny-CUDA-NN provides two primary neural network implementations:

1. **FullyFusedMLP**: A highly optimized implementation for small MLPs that fuses operations for maximum throughput. Limited to hidden layers of size 16, 32, 64, or 128.

2. **CutlassMLP**: A more flexible implementation based on CUTLASS matrix multiplications. Supports arbitrary network sizes while still maintaining good performance.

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
    }
    
    class FullyFusedMLP {
        -n_neurons: uint32_t
        -n_hidden_layers: uint32_t
        -activation: Activation
        -output_activation: Activation
        +forward_impl()
        +backward_impl()
    }
    
    class CutlassMLP {
        -n_neurons: uint32_t
        -n_hidden_layers: uint32_t
        -activation: Activation
        -output_activation: Activation
        +forward_impl()
        +backward_impl()
    }
    
    DifferentiableObject <|-- Network
    Network <|-- FullyFusedMLP
    Network <|-- CutlassMLP
```

The neural networks are designed to work with different precision types depending on GPU architecture, automatically selecting the optimal configuration.

Sources: [README.md:175-178](), [DOCUMENTATION.md:31-58]()

## Input Encodings

Input encodings transform raw input data into more expressive representations before feeding it into neural networks. Tiny-CUDA-NN offers several encodings:

```mermaid
classDiagram
    class Encoding {
        <<abstract>>
        +forward_impl()
        +backward_impl()
        +inference_mixed_precision_impl()
    }
    
    class GridEncoding {
        -resolution: uint32_t
        -n_levels: uint32_t
        -n_features_per_level: uint32_t
        -per_level_scale: float
        +forward_impl()
        +backward_impl()
    }
    
    class FrequencyEncoding {
        -n_frequencies: uint32_t
        +forward_impl()
        +backward_impl()
    }
    
    class OneBlob {
        -n_bins: uint32_t
        +forward_impl()
        +backward_impl()
    }
    
    class CompositeEncoding {
        -encodings: vector~Encoding~
        -reduction_type: ReductionType
        +forward_impl()
        +backward_impl()
    }
    
    Encoding <|-- GridEncoding
    Encoding <|-- FrequencyEncoding
    Encoding <|-- OneBlob
    Encoding <|-- CompositeEncoding
```

Notable encodings include:

- **Grid Encoding**: Multiresolution hash encoding for efficient spatial representation, key to the performance of Instant Neural Graphics Primitives
- **Frequency Encoding**: Sinusoidal encoding popularized by NeRF
- **OneBlob Encoding**: Optimized for inputs with limited dynamic range
- **Composite Encoding**: Combines multiple encodings, useful for heterogeneous inputs

Sources: [README.md:180-188](), [DOCUMENTATION.md:60-191]()

## Network with Input Encoding

A key design pattern in Tiny-CUDA-NN is combining networks with input encodings:

```mermaid
classDiagram
    class DifferentiableObject {
        <<abstract>>
        +forward()
        +backward()
        +inference()
        +n_params()
    }
    
    class NetworkWithInputEncoding {
        -encoding: std::shared_ptr~Encoding~
        -network: std::shared_ptr~Network~
        +forward_impl()
        +backward_impl()
        +inference_mixed_precision_impl()
    }
    
    DifferentiableObject <|-- NetworkWithInputEncoding
    NetworkWithInputEncoding --> "1" Encoding : contains
    NetworkWithInputEncoding --> "1" Network : contains
```

This composition allows for flexible combinations of input encodings and network architectures, enabling adaptation to different problem domains.

Sources: [include/tiny-cuda-nn/config.h:46-51](), [include/tiny-cuda-nn/config.h:53-63]()

## Training System

The training system ties together networks, optimizers, and loss functions:

```mermaid
classDiagram
    class Trainer {
        -model: DifferentiableObject
        -optimizer: Optimizer
        -loss: Loss
        +training_step()
        +forward()
        +backward()
    }
    
    class Optimizer {
        <<abstract>>
        +step()
        +learning_rate()
        +set_learning_rate()
    }
    
    class Loss {
        <<abstract>>
        +evaluate()
        +gradient()
    }
    
    Trainer --> "1" DifferentiableObject : trains
    Trainer --> "1" Optimizer : uses
    Trainer --> "1" Loss : uses
```

Tiny-CUDA-NN provides multiple optimizers and loss functions:

- **Optimizers**: Adam, SGD, Shampoo, Novograd, and more
- **Loss Functions**: L1, L2, Relative L2, Cross Entropy, and others

Sources: [README.md:190-213](), [DOCUMENTATION.md:194-284](), [DOCUMENTATION.md:287-449]()

## Configuration System

Tiny-CUDA-NN uses a JSON-based configuration system to create and configure all components:

```mermaid
graph TD
    subgraph "Configuration System"
        JSON["JSON Configuration"] --> |"create_from_config()"| Model["TrainableModel"]
        
        Model --> Network["Network"]
        Model --> Encoding["Encoding"]
        Model --> Loss["Loss"]
        Model --> Optimizer["Optimizer"]
        Model --> Trainer["Trainer"]
    end
```

This allows for flexible creation of complete training setups with minimal code:

```cpp
// JSON configuration
nlohmann::json config = {
    {"loss", {"otype", "L2"}},
    {"optimizer", {"otype", "Adam", "learning_rate", 1e-3}},
    {"encoding", {"otype", "HashGrid", "n_levels", 16, /*...*/}},
    {"network", {"otype", "FullyFusedMLP", /*...*/}}
};

// Create trainable model
auto model = tcnn::create_from_config(n_input_dims, n_output_dims, config);

// Training step
model.trainer->training_step(inputs, targets, &loss);
```

Sources: [README.md:11-66](), [include/tiny-cuda-nn/config.h:46-65]()

## Integration with PyTorch

Tiny-CUDA-NN can be used as a PyTorch extension, providing its efficient implementations while integrating with the PyTorch ecosystem:

```mermaid
graph TD
    subgraph "PyTorch Integration"
        PythonAPI["PyTorch Python Classes"] --> CPPBindings["C++ Binding Layer"]
        CPPBindings --> TCNNCore["Tiny-CUDA-NN Library"]
        
        Encoder["tcnn.Encoding"] --> PythonAPI
        Network["tcnn.Network"] --> PythonAPI
        Combined["tcnn.NetworkWithInputEncoding"] --> PythonAPI
    end
```

The integration allows using the components either as a combined network with encoding or as separate modules in a PyTorch pipeline.

Sources: [README.md:125-166]()

## Applications

Tiny-CUDA-NN has been used in several significant research projects, particularly in the field of neural rendering:

- Instant Neural Graphics Primitives (hash encoding + fast MLP)
- Neural Radiance Caching for real-time rendering
- Various NeRF-related frameworks like NerfAcc and Nerfstudio

Its efficiency has made it a popular choice for performance-critical applications where rapid neural network evaluation is required.

Sources: [README.md:236-266]()

---

