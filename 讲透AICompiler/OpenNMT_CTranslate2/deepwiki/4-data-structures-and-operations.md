<!-- source: DeepWiki mcp.deepwiki.com · repo OpenNMT/CTranslate2 · page 4 Data Structures and Operations · fetched 2026-11-17 -->

# Data Structures and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/ctranslate2/layers/common.h](include/ctranslate2/layers/common.h)
- [include/ctranslate2/storage_view.h](include/ctranslate2/storage_view.h)
- [python/ctranslate2/specs/common_spec.py](python/ctranslate2/specs/common_spec.py)
- [src/layers/common.cc](src/layers/common.cc)
- [src/storage_view.cc](src/storage_view.cc)
- [tests/ops_test.cc](tests/ops_test.cc)
- [tests/storage_view_test.cc](tests/storage_view_test.cc)

</details>



## Purpose and Scope

This page provides an overview of the foundational data structures and operation primitives that power model execution in CTranslate2. The system is organized into three layers:

1. **StorageView**: The core tensor abstraction for managing multi-dimensional data with device and type information.
2. **Operations Layer**: Primitive operations (GEMM, convolutions, activations) with device dispatch.
3. **Neural Network Layers**: High-level components (Dense, LayerNorm, Embeddings) built on operations.

For information about specific hardware backends and optimizations, see [Hardware Optimization](#6). For model architecture components that use these layers, see [Model Architecture](#3).

---

## System Architecture

The data structures and operations form a three-tier architecture where higher-level abstractions are built on lower-level primitives:

```mermaid
graph TB
    subgraph "Model Architecture (Page 3)"
        TransformerLayers["TransformerEncoder<br/>TransformerDecoder<br/>MultiHeadAttention"]
    end
    
    subgraph "Neural Network Layers (Page 4.3)"
        Dense["layers::Dense<br/>src/layers/common.cc"]
        LayerNorm["layers::LayerNorm<br/>src/layers/common.cc"]
        Embeddings["layers::Embeddings<br/>src/layers/common.cc"]
        Conv1D["layers::Conv1D<br/>src/layers/common.cc"]
    end
    
    subgraph "Operations Layer (Page 4.2)"
        Gemm["ops::Gemm<br/>include/ctranslate2/ops/gemm.h"]
        LayerNormOp["ops::LayerNorm<br/>include/ctranslate2/ops/layer_norm.h"]
        Gather["ops::Gather<br/>include/ctranslate2/ops/gather.h"]
        Conv1DOp["ops::Conv1D<br/>include/ctranslate2/ops/conv1d.h"]
        Quantize["ops::Quantize<br/>ops::Dequantize"]
        Transpose["ops::Transpose"]
        Softmax["ops::SoftMax"]
    end
    
    subgraph "StorageView (Page 4.1)"
        StorageView["StorageView<br/>include/ctranslate2/storage_view.h<br/>Multi-dimensional tensor<br/>Device: CPU/CUDA<br/>Type: float32/float16/int8/etc"]
    end
    
    subgraph "Hardware Backends (Page 6)"
        CPUBackends["CPU: MKL, DNNL, OpenBLAS"]
        GPUBackends["GPU: cuBLAS, cuDNN, Flash Attention"]
    end
    
    TransformerLayers --> Dense
    TransformerLayers --> LayerNorm
    TransformerLayers --> Embeddings
    
    Dense --> Gemm
    Dense --> Quantize
    LayerNorm --> LayerNormOp
    Embeddings --> Gather
    Embeddings --> Quantize
    Conv1D --> Conv1DOp
    
    Gemm --> StorageView
    LayerNormOp --> StorageView
    Gather --> StorageView
    Conv1DOp --> StorageView
    Quantize --> StorageView
    
    Gemm --> CPUBackends
    Gemm --> GPUBackends
    LayerNormOp --> CPUBackends
    Conv1DOp --> CPUBackends
    Conv1DOp --> GPUBackends
```

**Sources:** [include/ctranslate2/storage_view.h:53-250](), [include/ctranslate2/layers/common.h:1-193](), [include/ctranslate2/ops/ops.h:1-47]()

---

## StorageView: Tensor Abstraction

`StorageView` ([include/ctranslate2/storage_view.h:53-250]()) is the fundamental data structure representing multi-dimensional tensors. It combines memory management, shape information, device location, and data type.

### Key Capabilities

| Capability | Methods | Description |
|------------|---------|-------------|
| **Memory Management** | `reserve()`, `resize()`, `release()`, `owns_data()` | Allocation, deallocation, ownership tracking |
| **Shape Operations** | `reshape()`, `expand_dims()`, `squeeze()` | Dimension manipulation |
| **Device Transfer** | `to(Device)`, `move_to()` | CPU ↔ GPU transfers |
| **Type Conversion** | `to(DataType)`, `to_float16()`, `to_float32()` | Type casting (float32 ↔ float16 ↔ bfloat16) |
| **Data Access** | `data<T>()`, `at()`, `index()`, `scalar_at()` | Typed data pointers and element access |
| **Copy Operations** | `copy_from()`, `shallow_copy()`, `sync_copy()` | Deep and shallow copying |
| **View Operations** | `view()` | Create views over existing memory |

### StorageView Structure

```mermaid
classDiagram
    class StorageView {
        -DataType _dtype
        -Device _device
        -int _device_index
        -Allocator* _allocator
        -void* _data
        -dim_t _allocated_size
        -dim_t _size
        -Shape _shape
        +StorageView(Shape, DataType, Device)
        +to(Device) StorageView
        +to(DataType) StorageView
        +reshape(Shape) StorageView
        +resize(Shape) StorageView
        +data~T~() T*
        +copy_from(StorageView) StorageView
        +device() Device
        +dtype() DataType
        +shape() Shape
        +size() dim_t
    }
    
    class DataType {
        <<enumeration>>
        FLOAT32
        FLOAT16
        BFLOAT16
        INT8
        INT16
        INT32
    }
    
    class Device {
        <<enumeration>>
        CPU
        CUDA
    }
    
    class Allocator {
        <<interface>>
        +allocate(size, device_index) void*
        +free(ptr, device_index) void
    }
    
    StorageView --> DataType
    StorageView --> Device
    StorageView --> Allocator
```

**Sources:** [include/ctranslate2/storage_view.h:53-250](), [src/storage_view.cc:11-140]()

### Construction and Initialization

StorageView supports multiple construction patterns, from raw buffer views to initialized vectors:

```cpp
// From shape (uninitialized memory)
StorageView a({4, 512}, DataType::FLOAT32, Device::CPU);

// From shape with initialization value
StorageView b({64, 64}, static_cast<float>(0.0), Device::CPU);

// From shape and data vector (copy)
StorageView c({2, 4}, std::vector<float>{1, 2, 3, 4, 5, 6, 7, 8}, Device::CPU);

// Scalar storage
StorageView scalar(3.14f, Device::CPU);

// View over existing memory (no copy)
float* existing_buffer = ...;
StorageView view({256, 768}, existing_buffer, Device::CPU);
```

**Sources:** [src/storage_view.cc:11-64](), [tests/storage_view_test.cc:4-18]()

---

## Operations Layer

The operations layer provides primitive computational kernels that are device-agnostic at the API level but dispatch to optimized implementations based on device and data type.

### Core Operations

Operations are organized into several categories:

**Linear Algebra**
- `ops::Gemm` - General matrix multiplication with optional bias, activation, and residual.
- `ops::MatMul` - Matrix multiplication.
- `ops::Conv1D` - 1D convolution.

**Tensor Manipulation**
- `ops::Transpose` - Tensor transposition.
- `ops::Concat` - Concatenation along an axis.
- `ops::Split` - Split tensor along an axis.
- `ops::Gather` - Gather elements by indices.
- `ops::Squeeze` / `ops::Unsqueeze` - Dimension manipulation.

**Normalization and Activation**
- `ops::LayerNorm` - Layer normalization.
- `ops::SoftMax` - Softmax with optional masking.
- `ops::GELU`, `ops::ReLU`, `ops::Swish`, `ops::Tanh` - Activation functions.

**Quantization**
- `ops::Quantize` - Convert float to int8/int16 with scaling.
- `ops::Dequantize` - Convert int8/int16 to float with scaling.

**Sources:** [include/ctranslate2/ops/ops.h:1-47](), [tests/ops_test.cc:6-119]()

### Operation Dispatch Mechanism

Operations use a dispatch system to select implementations based on device and data type:

```mermaid
graph LR
    subgraph "User Code"
        Call["ops::Gemm(alpha, beta)(a, b, c)"]
    end
    
    subgraph "Operation Class"
        OpGemm["ops::Gemm::operator()<br/>Runtime dispatch point"]
    end
    
    subgraph "Device Dispatch"
        DeviceSwitch["DEVICE_AND_TYPE_DISPATCH<br/>macro expands to:<br/>if (device == CPU) {...}<br/>else if (device == CUDA) {...}"]
    end
    
    subgraph "Type Dispatch"
        TypeSwitch["Template instantiation:<br/>T = float, float16_t, int8_t, etc."]
    end
    
    subgraph "Backend Implementations"
        CPUImpl["CPU: primitives~Device::CPU~::gemm<br/>Calls MKL/DNNL/OpenBLAS"]
        GPUImpl["GPU: primitives~Device::CUDA~::gemm<br/>Calls cuBLAS"]
    end
    
    Call --> OpGemm
    OpGemm --> DeviceSwitch
    DeviceSwitch --> TypeSwitch
    TypeSwitch --> CPUImpl
    TypeSwitch --> GPUImpl
```

**Sources:** [src/layers/common.cc:169-174](), [src/storage_view.cc:99-117]()

---

## Neural Network Layers

Neural network layers are high-level components that combine operations with model parameters to implement common architectural patterns.

### Layer Hierarchy

```mermaid
classDiagram
    class Layer {
        <<interface>>
        +output_type() DataType
        +output_size() dim_t
    }
    
    class Embeddings {
        -StorageView _embeddings
        -StorageView* _qscale
        -ops::Gather _gather_op
        +operator()(ids, output)
    }
    
    class Dense {
        -StorageView _weight
        -StorageView* _bias
        -StorageView* _qscale
        -ops::Gemm _gemm_op
        -ops::Quantize _quantize_op
        -ops::Dequantize _dequantize_op
        +operator()(input, output)
        +select_weights(index)
    }
    
    class LayerNorm {
        -StorageView _gamma
        -StorageView* _beta
        -float _epsilon
        +operator()(input, output)
    }
    
    class Conv1D {
        -StorageView _weight
        -StorageView* _bias
        -ops::Conv1D _conv_op
        +operator()(input, output)
    }
    
    class PositionEncoder {
        <<abstract>>
        #get_position_encoding(max_time) StorageView
        +operator()(input, index)
    }
    
    Layer <|-- Embeddings
    Layer <|-- Dense
    Layer <|-- LayerNorm
    Layer <|-- Conv1D
    Layer <|-- PositionEncoder
```

**Sources:** [include/ctranslate2/layers/common.h:46-193]()

### Dense Layer

The `layers::Dense` class implements fully-connected linear transformations. It handles both floating-point and quantized execution paths (INT8/INT16/AWQ) by wrapping `ops::Gemm` and quantization primitives.

**Sources:** [include/ctranslate2/layers/common.h:125-155]()

### Embeddings Layer

The `layers::Embeddings` class ([src/layers/common.cc:49-81]()) handles token lookup. It supports:
- Standard float lookup via `ops::Gather`.
- Quantized lookup (INT8/INT16) with automatic dequantization using stored `_qscale` values.

**Sources:** [src/layers/common.cc:49-81](), [include/ctranslate2/layers/common.h:53-65]()

### Position Encoders

The system provides multiple ways to inject positional information:
- `PositionEmbedding`: Learnable encodings loaded from the model ([src/layers/common.cc:182-185]()).
- `SinusoidalPositionEncoder`: Fixed encodings computed via sine/cosine functions ([src/layers/common.cc:204-210]()).

**Sources:** [src/layers/common.cc:151-210](), [include/ctranslate2/layers/common.h:89-123]()

---

## Memory Management

`StorageView` manages memory through device-specific allocators. It distinguishes between the logical size of the tensor and the physical allocated memory.

**Key behaviors:**
- `reserve(size)`: Reallocates only if the requested size exceeds `_allocated_size` ([src/storage_view.cc:161-171]()).
- `release()`: Frees the buffer and resets shape information ([src/storage_view.cc:151-159]()).
- `reshape(new_shape)`: Updates the shape without reallocating, provided the total size remains consistent ([src/storage_view.cc:183-217]()).

**Sources:** [src/storage_view.cc:141-217](), [include/ctranslate2/storage_view.h:104-114]()

---

## Type System and Quantization

CTranslate2 supports multiple data types with transparent conversions. `StorageView::to(DataType)` handles conversions between FLOAT32, FLOAT16, and BFLOAT16 using optimized primitives ([src/storage_view.cc:95-123]()).

For low-bit inference, the `ops::Quantize` and `ops::Dequantize` primitives are used to move between floating-point and integer domains (INT8/INT16) ([tests/ops_test.cc:109-119]()).

**Sources:** [src/storage_view.cc:95-123](), [include/ctranslate2/types.h:1-20](), [python/ctranslate2/specs/common_spec.py:27-33]()

---

