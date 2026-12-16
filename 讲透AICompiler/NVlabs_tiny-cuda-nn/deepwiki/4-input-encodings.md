<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/tiny-cuda-nn · page 4 Input Encodings · fetched 2026-11-17 -->

# Input Encodings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tiny-cuda-nn/encoding.h](include/tiny-cuda-nn/encoding.h)
- [include/tiny-cuda-nn/encodings/composite.h](include/tiny-cuda-nn/encodings/composite.h)
- [include/tiny-cuda-nn/encodings/empty.h](include/tiny-cuda-nn/encodings/empty.h)
- [src/encoding.cu](src/encoding.cu)

</details>



## Purpose and Scope

Input encodings in Tiny-CUDA-NN transform raw input data (such as spatial coordinates) into higher-dimensional representations that neural networks can process more effectively. This page documents the encoding system architecture, available encoding types, and how they integrate with networks. For information on how to combine encodings with neural networks, see [NetworkWithInputEncoding](#3.3).

Sources: [include/tiny-cuda-nn/encoding.h:25-28]()

## Core Architecture

All encodings inherit from the base `Encoding<T>` class, which itself inherits from `DifferentiableObject<float, T, T>`. This inheritance structure ensures encodings support forward and backward passes, making them compatible with automatic differentiation during training.

```mermaid
classDiagram
    class DifferentiableObject {
        <<abstract>>
        +forward()
        +backward()
        +inference()
        +n_params()
    }
    
    class Encoding {
        <<abstract>>
        +forward_impl()
        +backward_impl()
        +inference_mixed_precision_impl()
        +set_padded_output_width()
        +required_output_alignment()
        +preferred_output_layout()
        +n_nested()
        +nested()
    }
    
    class GridEncoding {
        +forward_impl()
        +backward_impl()
        -m_hashmap
        -m_n_levels
    }
    
    class FrequencyEncoding {
        +forward_impl()
        +backward_impl()
        -m_n_frequencies
    }
    
    class SphericalHarmonicsEncoding {
        +forward_impl()
        +backward_impl()
        -m_degree
    }
    
    class OneBlobEncoding {
        +forward_impl()
        +backward_impl()
        -m_n_bins
    }
    
    class CompositeEncoding {
        +forward_impl()
        +backward_impl()
        -m_nested
        -m_reduction_type
    }
    
    class IdentityEncoding {
        +forward_impl()
        +backward_impl()
        -m_scale
        -m_offset
    }
    
    class TriangleWaveEncoding {
        +forward_impl()
        +backward_impl()
        -m_n_frequencies
    }
    
    class EmptyEncoding {
        +forward_impl()
        +backward_impl()
        -m_n_to_pad
    }
    
    DifferentiableObject <|-- Encoding
    Encoding <|-- GridEncoding
    Encoding <|-- FrequencyEncoding
    Encoding <|-- SphericalHarmonicsEncoding
    Encoding <|-- OneBlobEncoding
    Encoding <|-- CompositeEncoding
    Encoding <|-- IdentityEncoding
    Encoding <|-- TriangleWaveEncoding
    Encoding <|-- EmptyEncoding
```

Sources: [include/tiny-cuda-nn/encoding.h:39-73](), [src/encoding.cu:54-115]()

### Encoding Interface

The base `Encoding<T>` class defines several key methods that all implementations must provide:

| Method | Purpose |
|--------|---------|
| `forward_impl` | Transforms input data into encoded representation |
| `backward_impl` | Computes gradients during backpropagation |
| `input_width` | Returns the number of input dimensions |
| `output_width` | Returns the number of output dimensions |
| `set_padded_output_width` | Sets the padded output width for memory alignment |
| `required_output_alignment` | Returns the required alignment for outputs |
| `preferred_output_layout` | Returns the preferred memory layout (AoS or SoA) |

Sources: [include/tiny-cuda-nn/encoding.h:39-73]()

### Data Flow Through Encodings

```mermaid
flowchart LR
    subgraph "Input Data Flow"
        Input["Raw Input\n(e.g., coordinates)"] --> Encoding["Encoding Transform"]
        Encoding --> EncodedFeatures["Encoded Features"]
        EncodedFeatures --> Network["Neural Network"]
    end
    
    subgraph "Gradient Flow"
        dL_doutput["dL/dOutput"] --> Backward["Encoding Backward Pass"]
        Backward --> dL_dinput["dL/dInput"]
    end
    
    Network --> dL_doutput
```

Sources: [include/tiny-cuda-nn/encoding.h:44-51]()

## Available Encodings

Tiny-CUDA-NN provides several built-in encodings, each with different characteristics and applications:

| Encoding | Description | Primary Use Cases |
|----------|-------------|-------------------|
| Grid (HashGrid) | Multi-resolution hash/tiled/dense grid | Spatial locations, high-frequency details |
| Frequency | Sinusoidal functions at different frequencies | Continuous signals, positional encoding |
| Spherical Harmonics | Specialized functions for spherical coordinates | Directional data (normals, view directions) |
| OneBlob | One-hot-like encoding of scalar values | Categorical or discretized inputs |
| Composite | Combines multiple different encodings | Complex input types requiring multiple encoding strategies |
| Identity | Passes input through (optional scaling) | Baseline or when raw input is sufficient |
| TriangleWave | Triangle waves at different frequencies | Alternative to sinusoidal encoding |
| Empty | Swallows inputs without producing outputs | Placeholder or when inputs should be ignored |

Sources: [src/encoding.cu:54-115]()

### Encoding Factory System

The library uses a factory pattern to instantiate encodings based on JSON configuration:

```mermaid
flowchart TD
    JSON["JSON Configuration"] --> Factory["Encoding Factory System"]
    Factory --> EncodingType["Determine Encoding Type ('otype')"]
    
    EncodingType --> |"'Composite'"| CreateComposite["Create CompositeEncoding"]
    EncodingType --> |"'Frequency'"| CreateFrequency["Create FrequencyEncoding"]
    EncodingType --> |"'HashGrid'"| CreateGrid["Create GridEncoding"]
    EncodingType --> |"'Identity'"| CreateIdentity["Create IdentityEncoding"]
    EncodingType --> |"'OneBlob'"| CreateOneBlob["Create OneBlobEncoding"]
    EncodingType --> |"'SphericalHarmonics'"| CreateSH["Create SphericalHarmonicsEncoding"]
    EncodingType --> |"'TriangleWave'"| CreateTriangle["Create TriangleWaveEncoding"]
    EncodingType --> |"'Empty'"| CreateEmpty["Create EmptyEncoding"]
    
    CreateComposite --> Result["Encoding<T>*"]
    CreateFrequency --> Result
    CreateGrid --> Result
    CreateIdentity --> Result
    CreateOneBlob --> Result
    CreateSH --> Result
    CreateTriangle --> Result
    CreateEmpty --> Result
```

Sources: [src/encoding.cu:43-159]()

## Composite Encoding

The `CompositeEncoding` deserves special mention as it allows combining multiple encodings to handle complex input structures. It can operate in two reduction modes:

1. **Concatenation** (default): Outputs from different encodings are concatenated
2. **Sum**: Outputs from different encodings are summed element-wise
3. **Product**: Outputs from different encodings are multiplied element-wise

```mermaid
flowchart TD
    Input["Input Vector"] --> Split["Split Input Dimensions"]
    
    Split --> Enc1["Encoding 1"]
    Split --> Enc2["Encoding 2"]
    Split --> Enc3["Encoding 3"]
    
    Enc1 --> Out1["Encoded Output 1"]
    Enc2 --> Out2["Encoded Output 2"]
    Enc3 --> Out3["Encoded Output 3"]
    
    subgraph "Reduction Modes"
        Out1 --> |"Concatenation"| Concat["[Out1, Out2, Out3]"]
        Out2 --> |"Concatenation"| Concat
        Out3 --> |"Concatenation"| Concat
        
        Out1 --> |"Sum"| Sum["Out1 + Out2 + Out3"]
        Out2 --> |"Sum"| Sum
        Out3 --> |"Sum"| Sum
        
        Out1 --> |"Product"| Prod["Out1 * Out2 * Out3"]
        Out2 --> |"Product"| Prod
        Out3 --> |"Product"| Prod
    end
    
    Concat --> FinalOutput["Final Encoded Output"]
    Sum --> FinalOutput
    Prod --> FinalOutput
```

Sources: [include/tiny-cuda-nn/encodings/composite.h:25-29](), [include/tiny-cuda-nn/encodings/composite.h:136-459]()

### Nested Encodings in Composite

The `CompositeEncoding` constructs and manages multiple nested encodings:

```mermaid
classDiagram
    class CompositeEncoding {
        -m_nested: vector<shared_ptr<Encoding<T>>>
        -m_dims_to_encode_begin: vector<uint32_t>
        -m_n_dims_to_encode: uint32_t
        -m_reduction_type: ReductionType
        +forward_impl()
        +backward_impl()
        +padded_output_width()
        +n_nested()
        +nested(idx)
    }
    
    class ForwardContext {
        +nested: vector<unique_ptr<Context>>
        +to_reduce: GPUMatrixDynamic<T>
    }
    
    CompositeEncoding --> ForwardContext: creates
    CompositeEncoding --> "0..*" Encoding: contains
```

Sources: [include/tiny-cuda-nn/encodings/composite.h:135-461]()

## JSON Configuration

Input encodings are typically configured using JSON. Here are examples for various encoding types:

### Basic Encodings

```json
{
  "otype": "Frequency",
  "n_frequencies": 12
}
```

```json
{
  "otype": "HashGrid",
  "n_levels": 16,
  "n_features_per_level": 2,
  "log2_hashmap_size": 19,
  "base_resolution": 16
}
```

```json
{
  "otype": "OneBlob",
  "n_bins": 16
}
```

### Composite Encoding Example

```json
{
  "otype": "Composite",
  "nested": [
    {
      "n_dims_to_encode": 3,
      "otype": "HashGrid",
      "n_levels": 8
    },
    {
      "n_dims_to_encode": 3,
      "otype": "Frequency",
      "n_frequencies": 4
    }
  ],
  "reduction": "Concatenation"
}
```

Sources: [src/encoding.cu:54-115](), [include/tiny-cuda-nn/encodings/composite.h:138-211]()

## Memory Management and Alignment

Encodings handle memory alignment for optimal GPU performance. The `set_alignment` method ensures that output widths are properly aligned:

```mermaid
flowchart TD
    Encoding["Encoding::set_alignment(alignment)"] --> Calculation["Calculate padded_width = next_multiple(output_width, lcm(alignment, required_alignment))"]
    Calculation --> SetPadded["set_padded_output_width(padded_width)"]
```

Different encodings may prefer different memory layouts (AoS or SoA) based on their access patterns. The `preferred_output_layout()` method specifies this preference for each implementation.

Sources: [include/tiny-cuda-nn/encoding.h:70-72]()

## Integration with Neural Networks

Encodings are typically used with neural networks through the `NetworkWithInputEncoding` class, which combines an encoding with a network. This allows end-to-end training of both the encoding parameters (if trainable) and the network parameters.

```mermaid
flowchart LR
    Input["Input Data"] --> Encoder["Input Encoding"]
    Encoder --> EncodedFeatures["Encoded Features"]
    EncodedFeatures --> Network["Neural Network"]
    Network --> Output["Output"]
    
    subgraph "NetworkWithInputEncoding"
        Encoder
        EncodedFeatures
        Network
    end
```

For more details on this integration, see [NetworkWithInputEncoding](#3.3).

Sources: [include/tiny-cuda-nn/encoding.h:39-73]()

---

