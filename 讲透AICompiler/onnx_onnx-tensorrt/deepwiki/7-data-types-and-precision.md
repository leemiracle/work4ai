<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx-tensorrt · page 7 Data Types and Precision · fetched 2026-11-17 -->

# Data Types and Precision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [docs/operators.md](docs/operators.md)
- [half.h](half.h)
- [ieee_half.h](ieee_half.h)

</details>



This document describes the various data types supported by ONNX-TensorRT and how precision is handled during the conversion process from ONNX models to TensorRT engines. For information about the overall model conversion process, see [Model Importer](#2.1).

## Supported Data Types

ONNX-TensorRT supports a range of data types to accommodate different precision requirements in deep learning workloads. The following table summarizes the supported data types:

| Data Type | Description | Support Level |
|-----------|-------------|---------------|
| FLOAT32 (FP32) | 32-bit floating point | Fully supported |
| FLOAT16 (FP16) | 16-bit floating point | Fully supported |
| BFLOAT16 (BF16) | Brain Floating Point (16-bit) | Fully supported |
| INT32 | 32-bit signed integer | Fully supported |
| INT64 | 64-bit signed integer | Fully supported |
| BOOL | Boolean | Fully supported |
| DOUBLE | 64-bit floating point | Limited support (cast to FLOAT32) |
| INT8 | 8-bit signed integer | Supported as quantized type |
| INT4 | 4-bit signed integer | Supported as quantized type |
| FP8 | 8-bit floating point | Supported as quantized type |
| FP4 | 4-bit floating point | Supported as quantized type |
| UINT8 | 8-bit unsigned integer | Input/output tensors only |

Sources: [docs/operators.md:6-13]()

## Data Type Flow During Conversion

The following diagram illustrates how data types are handled during the ONNX to TensorRT conversion process:

```mermaid
flowchart LR
    subgraph "ONNX Model"
        ONNXTensors["ONNX Tensors\nwith Various Data Types"]
    end

    subgraph "ONNX-TensorRT Parser"
        ModelImporter["ModelImporter"]
        ImporterContext["ImporterContext"]
        TypeMapper["Type Mapping & Conversion"]
        WeightsHandler["ShapedWeights Handling"]
    end

    subgraph "TensorRT Engine"
        TRTNetwork["TensorRT Network"]
        TRTLayers["TensorRT Layers"]
    end

    ONNXTensors --> ModelImporter
    ModelImporter --> TypeMapper
    TypeMapper --> ImporterContext
    ImporterContext --> WeightsHandler
    WeightsHandler --> TRTNetwork
    TRTNetwork --> TRTLayers

    classDef default fill:#f9f,stroke:#333,stroke-width:1px;
```

Sources: [half.h:33-35]()

## Type Mapping and Conversions

ONNX-TensorRT performs type mapping between ONNX data types and TensorRT native types. The following diagram shows the relationship between these types:

```mermaid
graph TD
    subgraph "ONNX Data Types"
        ONNX_FP32["FLOAT"]
        ONNX_FP16["FLOAT16"]
        ONNX_INT32["INT32"]
        ONNX_INT64["INT64"]
        ONNX_BOOL["BOOL"]
        ONNX_DOUBLE["DOUBLE"]
        ONNX_INT8["INT8"]
        ONNX_UINT8["UINT8"]
        ONNX_BF16["BFLOAT16"]
        ONNX_FP8["FP8"]
        ONNX_FP4["FP4"]
        ONNX_INT4["INT4"]
    end

    subgraph "TensorRT Data Types"
        TRT_FP32["kFLOAT"]
        TRT_FP16["kHALF"]
        TRT_INT32["kINT32"]
        TRT_INT8["kINT8"]
        TRT_BOOL["kBOOL"]
        TRT_BF16["kBF16"]
        TRT_FP8["kFP8"]
    end

    ONNX_FP32 --> TRT_FP32
    ONNX_FP16 --> TRT_FP16
    ONNX_INT32 --> TRT_INT32
    ONNX_INT64 -- "Converted" --> TRT_INT32
    ONNX_BOOL --> TRT_BOOL
    ONNX_DOUBLE -- "Cast & Clamped" --> TRT_FP32
    ONNX_INT8 --> TRT_INT8
    ONNX_UINT8 -- "Input/Output Only" --> TRT_INT8
    ONNX_BF16 --> TRT_BF16
    ONNX_FP8 --> TRT_FP8
    ONNX_FP4 -- "Quantized" --> TRT_FP16
    ONNX_INT4 -- "Quantized" --> TRT_INT8

    classDef default fill:#f9f,stroke:#333,stroke-width:1px;
```

Sources: [docs/operators.md:6-13]()

## Special Handling for Different Data Types

### FP16 (Half-Precision) Handling

ONNX-TensorRT includes a custom IEEE 754-based half-precision floating-point implementation. The half-precision data type (FP16) is represented by the `float16` typedef, which is an alias for `half_float::half`.

```mermaid
classDiagram
    class half {
        +half()
        +half(float rhs)
        +operator float()
        +operator=(float rhs)
        -uint16 data_
    }
    
    class float16 {
        <<typedef>>
    }
    
    float16 --|> half : is a
    
    classDef default fill:#f9f,stroke:#333,stroke-width:1px;
```

Sources: [half.h:33-35](), [ieee_half.h:1092-1215]()

The `half` class enables:
- Construction from and conversion to single-precision float
- Basic arithmetic operations
- Proper handling of special values (INF, NaN)
- IEEE-compliant rounding modes

### Quantized Types (INT8, INT4, FP8, FP4)

INT8, INT4, FP8, and FP4 are treated as "Quantized Types" in TensorRT. Support for these types is available only through quantization from a floating-point type with higher precision. These types allow for model compression and acceleration but require special handling.

Key points about quantized types:
- They require explicit quantization steps
- Typically used with QuantizeLinear and DequantizeLinear operators
- May have restrictions on zero point values

Sources: [docs/operators.md:11-11]()

### Limited Support for DOUBLE

While ONNX models can contain DOUBLE (64-bit floating point) values, TensorRT has limited support for this type. When DOUBLE values are encountered:

1. The values are cast down to FLOAT32 (32-bit floating point)
2. Values outside the range of FLOAT32 are clamped to `±FLT_MAX`

This behavior is important to consider when working with models that contain large magnitude values that require high precision.

Sources: [docs/operators.md:9-9]()

## Data Type Restrictions in Operators

Different ONNX operators support different subsets of data types. The operator support matrix specifies which data types are supported for each operator. Here's a summary of some common patterns:

1. **Full-precision operations**: Most mathematical operations (Add, Mul, Div, etc.) support FP32, FP16, BF16, and often INT32/INT64
2. **Neural network layers**: Operators like Conv, BatchNormalization, and pooling layers typically support FP32, FP16, and BF16
3. **Boolean operations**: And, Or, Not, and Xor support only BOOL type
4. **Type-specific operations**: Some operators are designed for specific types only

Some examples of operator restrictions:
- `QuantizeLinear`: `y_zero_point` must be 0
- `DequantizeLinear`: `x_zero_point` must be 0
- `Cast`: Supports conversion between FP32, FP16, BF16, INT32, INT64, UINT8, and BOOL

Sources: [docs/operators.md:15-214]()

## Data Type Handling in ImporterContext

The ImporterContext class manages tensors and their data types throughout the conversion process. It provides methods for registering tensors, creating temporary weights with specific data types, and converting between different precision formats.

```mermaid
classDiagram
    class ImporterContext {
        -INetworkDefinition* network
        -StringMap~TensorOrWeights~ mTensors
        -WeightsContext mWeightsContext
        +registerTensor()
        +createNamedTempWeights()
    }
    
    class WeightsContext {
        +convertOnnxWeights()
        +createTempWeights()
    }
    
    class ShapedWeights {
        +DataType type
        +void* values
        +nvinfer1::Dims shape
        +size_bytes()
    }
    
    ImporterContext --> WeightsContext : contains
    WeightsContext --> ShapedWeights : creates
    
    classDef default fill:#f9f,stroke:#333,stroke-width:1px;
```

The `ShapedWeights` class holds the weight data along with its type information, providing a consistent interface for handling weights of different precisions.

## Precision Selection and Optimization

When converting from ONNX to TensorRT, the precision used in the resulting TensorRT engine can have significant impacts on:

1. **Inference speed**: Lower precision typically results in faster inference
2. **Memory usage**: Lower precision reduces memory footprint
3. **Accuracy**: Higher precision generally provides better accuracy

TensorRT provides mechanisms to build engines with different precision profiles:

- FP32 for highest accuracy
- FP16 for balanced performance and accuracy
- INT8 for maximum performance (requires calibration)
- Mixed precision for optimized performance

While ONNX-TensorRT preserves the precision information from the ONNX model, TensorRT's optimization process may automatically select optimal precision for different parts of the network based on the builder configuration.

## Compatibility Considerations

When working with different precision types in ONNX-TensorRT, keep these compatibility considerations in mind:

1. **DOUBLE precision loss**: Double-precision values are truncated to single-precision, which may affect results
2. **INT64 handling**: INT64 values are often converted to INT32, which may cause overflow for large values
3. **Quantized type requirements**: Working with quantized types like INT8 requires proper quantization steps
4. **Hardware-specific support**: Not all hardware accelerators support all precision types (especially for newer types like BF16, FP8)

For optimal model conversion, it's recommended to design ONNX models with TensorRT's supported data types and precision limitations in mind.

# Data Types and Precision

<max_thinking_length>32002</max_thinking_length>