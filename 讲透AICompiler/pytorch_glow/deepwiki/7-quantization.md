<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/glow · page 7 Quantization · fetched 2026-11-17 -->

# Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/fr2en.cpp](examples/fr2en.cpp)
- [include/glow/Quantization/Base/Base.h](include/glow/Quantization/Base/Base.h)
- [include/glow/Quantization/Quantization.h](include/glow/Quantization/Quantization.h)
- [lib/Quantization/Base/Base.cpp](lib/Quantization/Base/Base.cpp)
- [lib/Quantization/Quantization.cpp](lib/Quantization/Quantization.cpp)
- [tests/unittests/MLTest.cpp](tests/unittests/MLTest.cpp)
- [tests/unittests/QuantizationTest.cpp](tests/unittests/QuantizationTest.cpp)
- [tools/loader/ImageClassifier.cpp](tools/loader/ImageClassifier.cpp)
- [tools/loader/Loader.cpp](tools/loader/Loader.cpp)
- [tools/loader/Loader.h](tools/loader/Loader.h)
- [tools/loader/ModelRunner.cpp](tools/loader/ModelRunner.cpp)
- [tools/loader/TextTranslator.cpp](tools/loader/TextTranslator.cpp)

</details>



This document describes Glow's neural network quantization system, which allows converting models from floating-point to fixed-point (integer) representation for improved performance and reduced memory usage. For general information about the Glow compiler, see [Overview](#1). For tensor representation, see [Tensor System](#2.2).

## Introduction

Quantization in Glow converts neural network models from floating-point (typically 32-bit) to fixed-point (typically 8-bit) representation. This conversion significantly reduces memory requirements and computational complexity while maintaining reasonable accuracy. The quantization process involves:

1. Profiling the model with representative data to gather statistics
2. Computing quantization parameters based on those statistics
3. Converting the model to use quantized operators instead of floating-point ones
4. Applying optimizations specific to quantized computation

```mermaid
flowchart TD
    subgraph "Quantization Process"
        direction LR
        FPModel["Floating-point Model"] --> Profiling["Profile Execution"]
        Profiling --> ParamGen["Quantization Parameter Generation"]
        ParamGen --> Conversion["Convert to Quantized Model"]
        Conversion --> Optimizations["Quantized-specific Optimizations"]
        Optimizations --> IntModel["Fixed-point Model"]
    end
    
    subgraph "Performance Benefits"
        direction LR
        IntModel --> ReducedMemory["4x Memory Reduction"]
        IntModel --> SpeedUp["2-4x Inference Speedup"]
        IntModel --> EnergyEfficiency["Improved Energy Efficiency"]
    end
```

Sources:
- [lib/Quantization/Quantization.cpp:53-110](lib/Quantization/Quantization.cpp:53-110)
- [include/glow/Quantization/Base/Base.h:207-307](include/glow/Quantization/Base/Base.h:207-307)

## Quantization Fundamentals

### Quantization Parameters

At the core of Glow's quantization system are two fundamental parameters:
- **Scale (S)**: Defines the step size between adjacent quantized values
- **Offset (O)**: Defines the zero point in the quantized space

The conversion between floating-point and quantized values follows these equations:
- Quantization: `quantized = round(float / scale) + offset`
- Dequantization: `float = (quantized - offset) * scale`

These parameters are stored in `TensorQuantizationParams` structures and computed during the quantization process.

### Quantization Schemas

Glow supports multiple quantization schemas that control how scale and offset parameters are determined:

| Schema | Description |
|--------|-------------|
| **Asymmetric** | General case where offset can be any value, resulting in potentially asymmetric quantization ranges |
| **Symmetric** | Range is centered around 0, forcing the offset to be 0 |
| **SymmetricWithUnsigned** | Range is centered around 0 with offset at minimum value of quantized type, enabling unsigned types |
| **SymmetricWithPower2Scale** | Range is centered at 0 with scale value being a power of 2 for more efficient computation |

```mermaid
flowchart TD
    subgraph "Quantization Schema Selection"
        direction TB
        Input["Tensor Data Range"] --> Decision{"Schema?"}
        Decision -->|"Asymmetric"| Asymmetric["Full Range Utilization\n(Default)"]
        Decision -->|"Symmetric"| Symmetric["Zero-centered Range\nOffset = 0"]
        Decision -->|"SymmetricWithUnsigned"| SymUnsigned["Zero-centered Range\nOffset = qmin"]
        Decision -->|"SymmetricWithPower2Scale"| SymPow2["Zero-centered Range\nScale = 2^n"]
    end
```

Sources:
- [include/glow/Quantization/Base/Base.h:60-63](include/glow/Quantization/Base/Base.h:60-63)
- [include/glow/Quantization/Base/Base.h:217-236](include/glow/Quantization/Base/Base.h:217-236)
- [lib/Quantization/Base/Base.cpp:234-347](lib/Quantization/Base/Base.cpp:234-347)

### Calibration Methods

Calibration adjusts quantization parameters to better represent the typical distribution of values:

| Calibration Method | Description |
|--------------------|-------------|
| **None** | Uses raw min/max values from profiling without adjustment |
| **KLMinimization** | Uses Kullback-Leibler divergence to minimize information loss when narrowing the dynamic range |

KL minimization often provides better accuracy by focusing the quantization range on the most frequently occurring values, even if it means clipping outliers.

Sources:
- [include/glow/Quantization/Base/Base.h:240-248](include/glow/Quantization/Base/Base.h:240-248)
- [tests/unittests/QuantizationTest.cpp:106-133](tests/unittests/QuantizationTest.cpp:106-133)

## Quantization Process

```mermaid
flowchart TD
    subgraph "Detailed Quantization Flow"
        direction TB
        Model["Original FP32 Model"] --> Profiling["Profile Model\n(collect min/max/histograms)"]
        Profiling --> NodeProfInfo["NodeProfilingInfo\nFor each tensor"]
        NodeProfInfo --> ComputeParams["Compute Quantization Parameters\n(scale, offset)"]
        ComputeParams --> NodeQuantInfo["NodeQuantizationInfo\nFor each tensor"]
        NodeQuantInfo --> FunctionQuantizer["Function Quantizer\nTransform graph"]
        FunctionQuantizer --> SpecializedOps["Specialized Quantized Ops\n(e.g., RowwiseQuantizedFC)"]
        FunctionQuantizer --> LookupTables["Int Lookup Tables\n(for non-linear functions)"]
        SpecializedOps --> QuantizedModel["Quantized Model"]
        LookupTables --> QuantizedModel
    end
```

Sources:
- [lib/Quantization/Quantization.cpp:42-54](lib/Quantization/Quantization.cpp:42-54)
- [lib/Quantization/Quantization.cpp:586-618](lib/Quantization/Quantization.cpp:586-618)

### 1. Profiling

The first step is to profile the model with representative data to collect statistics about the distribution of activation values:

1. The model is run in a special profiling mode to collect min/max values and histograms
2. Statistics are collected for each tensor in the network
3. These statistics are stored in `NodeProfilingInfo` objects
4. Profiling information can be saved to a file (YAML format) for later use

```cpp
std::vector<NodeProfilingInfo> generateNodeProfilingInfos(
    PlaceholderBindings &bindings, 
    const Function *F,
    const LoweredInfoMap &loweredMap = {});
```

Sources:
- [lib/Quantization/Quantization.cpp:42-54](lib/Quantization/Quantization.cpp:42-54)
- [examples/fr2en.cpp:407-412](examples/fr2en.cpp:407-412)

### 2. Computing Quantization Parameters

Once profiling data is collected, quantization parameters are computed for each tensor:

1. For each node in the graph, scale and offset are calculated based on:
   - Min/max values and histograms from profiling
   - Selected quantization schema (Asymmetric, Symmetric, etc.)
   - Calibration method (None or KLMinimization)
2. Special handling is applied for certain node types:
   - Bias inputs to Convolution and FullyConnected nodes get precision specialization
   - Parameters can be determined for the entire tensor or per row/channel

```cpp
std::vector<NodeQuantizationInfo> generateNodeQuantizationInfos(
    Function *F,
    const QuantizationConfiguration &quantConfig,
    const LoweredInfoMap &loweredMap = {});
```

Sources:
- [lib/Quantization/Quantization.cpp:50-54](lib/Quantization/Quantization.cpp:50-54)
- [lib/Quantization/Base/Base.cpp:79-95](lib/Quantization/Base/Base.cpp:79-95)

### 3. Quantizing the Function

The `quantizeFunction` method transforms the original floating-point function to use quantized computation:

1. Creates a `FunctionQuantizer` with the quantization parameters
2. Converts operations to their quantized equivalents where possible
3. Inserts quantize/dequantize nodes where necessary
4. Handles special cases for various node types
5. Applies various optimizations specific to quantized computation

```cpp
void quantizeFunction(
    Function *F, 
    const QuantizationConfiguration &quantConfig,
    const Backend &B, 
    const LoweredInfoMap &loweredMap = {},
    const KindSet &doNotQuantizeKinds = {});
```

Sources:
- [lib/Quantization/Quantization.cpp:586-618](lib/Quantization/Quantization.cpp:586-618)
- [lib/Quantization/Quantization.cpp:178-179](lib/Quantization/Quantization.cpp:178-179)

### 4. Special Optimizations

After the basic quantization process, several specialized optimizations can be applied:

#### Rowwise Quantization

For specific operators like FullyConnected, rowwise quantization stores a separate scale/offset for each row of weights:

```mermaid
flowchart TD
    subgraph "Rowwise Quantization"
        direction TB
        FC["FullyConnected Node"] -->|"Quantize"| RWQFC["RowwiseQuantizedFullyConnected"]
        Weights["Float Weights\n(M×N)"] -->|"Quantize per row"| QWeights["Int8 Weights\n(M×N)"]
        Weights -->|"Compute per row"| Scales["M scales"]
        Weights -->|"Compute per row"| Offsets["M offsets"]
        QWeights --> RWQFC
        Scales --> RWQFC
        Offsets --> RWQFC
        Input["Quantized Input"] --> RWQFC
        Bias["Quantized Bias"] --> RWQFC
        RWQFC --> Output["Quantized Output"]
    end
```

Sources:
- [lib/Quantization/Quantization.cpp:622-758](lib/Quantization/Quantization.cpp:622-758)

#### Channelwise Quantization

Similar to rowwise quantization, but for Conv operators, with per-output-channel quantization:

```mermaid
flowchart TD
    subgraph "Channelwise Quantization"
        direction TB
        Conv["Convolution Node"] -->|"Quantize"| CWQConv["ChannelwiseQuantizedConvolution"]
        Filters["Float Filters"] -->|"Quantize per channel"| QFilters["Int8 Filters"]
        Filters -->|"Compute per channel"| Scales["Channel scales"]
        Filters -->|"Compute per channel"| Offsets["Channel offsets"]
        QFilters --> CWQConv
        Scales --> CWQConv
        Offsets --> CWQConv
        Input["Quantized Input"] --> CWQConv
        Bias["Quantized Bias"] --> CWQConv
        CWQConv --> Output["Quantized Output"]
    end
```

Sources:
- [lib/Quantization/Quantization.cpp:762-876](lib/Quantization/Quantization.cpp:762-876)

#### Lookup Tables for Non-Linear Functions

For operations like Sigmoid, Tanh, Log, and Exp, which are non-linear and complex to compute in integer arithmetic, Glow uses integer lookup tables:

```cpp
Node *replaceQuantizedLogWithLookupTable(Function &F, const LogNode &LN);
Node *replaceQuantizedExpWithLookupTable(Function &F, const ExpNode &EN);
Node *replaceQuantizedTanhWithLookupTable(Function &F, const TanhNode &TN);
Node *replaceQuantizedSigmoidWithLookupTable(Function &F, const SigmoidNode &SN);
```

Sources:
- [include/glow/Quantization/Quantization.h:68-87](include/glow/Quantization/Quantization.h:68-87)
- [lib/Quantization/Quantization.cpp:480-510](lib/Quantization/Quantization.cpp:480-510)

## Quantization Configuration

Glow's quantization system is configured through the `QuantizationConfiguration` struct, which includes:

```cpp
struct QuantizationConfiguration {
  // Profiling information for nodes
  std::vector<NodeProfilingInfo> infos{};
  
  // Hash of the original graph for verification
  llvm::hash_code graphPreLowerHash{0};
  
  // Whether to check the graph hash during quantization
  bool checkGraphPreLowerHash{false};
  
  // Quantization precision (Int8QTy, Int16QTy, etc.)
  ElemKind precision{ElemKind::Int8QTy};
  
  // Quantization schema
  Schema schema{Schema::Asymmetric};
  
  // Calibration method
  Calibration calibration{Calibration::None};
  
  // Whether to enable the calibration for constant weights
  bool calibrateConstants{false};
  
  // Whether to use rowwise quantization
  bool enableRowwise{false};
  
  // Whether to use channelwise quantization
  bool enableChannelwise{false};
  
  // New name for the quantized function
  std::string newFuncName{""};
  
  // If true, abort if any node can't be quantized
  bool assertAllNodesQuantized{false};
  
  // Precision used for bias quantization (usually Int32QTy)
  ElemKind precisionBias{ElemKind::Int32QTy};
  
  // If true, don't quantize FC bias inputs
  bool skipQuantizeFCBias{false};
};
```

Sources:
- [include/glow/Quantization/Base/Base.h:256-307](include/glow/Quantization/Base/Base.h:256-307)
- [tools/loader/Loader.cpp:616-634](tools/loader/Loader.cpp:616-634)

## Command-Line Interface

The Glow loader framework provides several command-line options for controlling quantization:

| Option | Description |
|--------|-------------|
| `--dump-profile=<file>` | Perform profiling and dump results to file |
| `--load-profile=<file>` | Load profiling information and quantize model |
| `--quantization-schema=<schema>` | Set the quantization schema (asymmetric, symmetric, etc.) |
| `--quantization-precision=<precision>` | Set the quantization precision (Int8, Int16) |
| `--quantization-precision-bias=<precision>` | Set the quantization precision for bias (Int8, Int16, Int32) |
| `--enable-rowwise` | Enable rowwise quantization for FullyConnected nodes |
| `--enable-channelwise` | Enable channelwise quantization for Convolution nodes |
| `--assert-all-nodes-quantized` | Abort if any node can't be quantized |
| `--num-histogram-bins=<N>` | Number of bins for histogram during profiling |
| `--quantization-calibration=<method>` | Set the calibration method (none, KL) |
| `--calibrate-constants` | Enable calibration for constant weights |

Sources:
- [tools/loader/Loader.cpp:69-146](tools/loader/Loader.cpp:69-146)
- [tools/loader/Loader.cpp:616-634](tools/loader/Loader.cpp:616-634)

## Usage Example

The following shows a typical quantization workflow in Glow:

```mermaid
flowchart TD
    subgraph "Quantization Workflow"
        direction TB
        LoadModel["Load Model"] --> Profile["Profile Model\n--dump-profile=profile.yaml"]
        Profile --> Quantize["Quantize Model\n--load-profile=profile.yaml"]
        Quantize --> RowChannel{"Need per-row/channel?"}
        RowChannel -->|"Yes"| EnableSpecial["Enable specialized quantization\n--enable-rowwise\n--enable-channelwise"]
        RowChannel -->|"No"| RunInference["Run Inference"]
        EnableSpecial --> RunInference
    end
```

A simple example for quantizing a model:

1. **Profiling Phase:**
   ```bash
   ./image-classifier model.onnx -image-mode=0to1 -dump-profile=profile.yaml 
   ```

2. **Quantization Phase:**
   ```bash
   ./image-classifier model.onnx -image-mode=0to1 -load-profile=profile.yaml \
       -quantization-schema=symmetric_with_uint8 -enable-rowwise
   ```

Sources:
- [tools/loader/Loader.cpp:637-683](tools/loader/Loader.cpp:637-683)
- [examples/fr2en.cpp:407-412](examples/fr2en.cpp:407-412)

## Quantization System Architecture

The following diagram shows the key components of Glow's quantization system and their relationships:

```mermaid
classDiagram
    class NodeProfilingInfo {
        +string nodeOutputName_
        +TensorProfilingParams tensorProfilingParams_
        +float min()
        +float max()
        +vector~float~ histogram()
    }
    
    class NodeQuantizationInfo {
        +string nodeOutputName_
        +TensorQuantizationParams tensorQuantizationParams_
        +float scale()
        +int32_t offset()
    }
    
    class TensorProfilingParams {
        +float min
        +float max
        +vector~float~ histogram
    }
    
    class TensorQuantizationParams {
        +float scale
        +int32_t offset
    }
    
    class QuantizationConfiguration {
        +vector~NodeProfilingInfo~ infos
        +ElemKind precision
        +Schema schema
        +Calibration calibration
        +bool enableRowwise
        +bool enableChannelwise
    }
    
    class FunctionQuantizer {
        -Module& mod_
        -Backend& B_
        -Schema schema_
        -ElemKind quantizationPrecision_
        -map nodeToTQP_
        +quantize()
        +enableRowwise()
        +enableChannelwise()
    }
    
    NodeProfilingInfo --> TensorProfilingParams
    NodeQuantizationInfo --> TensorQuantizationParams
    FunctionQuantizer --> QuantizationConfiguration
    QuantizationConfiguration --> NodeProfilingInfo
```

Sources:
- [include/glow/Quantization/Base/Base.h:38-119](include/glow/Quantization/Base/Base.h:38-119)
- [lib/Quantization/Quantization.cpp:55-585](lib/Quantization/Quantization.cpp:55-585)

## Conclusion

Glow's quantization system provides a comprehensive framework for converting neural networks from floating-point to fixed-point representation, offering significant benefits in terms of memory usage and computational efficiency. The system supports various quantization schemas, calibration methods, and specialized optimizations like rowwise and channelwise quantization.

The quantization process involves profiling the model to collect statistics, computing optimal quantization parameters, and transforming the function to use quantized operations. The system is highly configurable through both programmatic APIs and command-line options, making it flexible for different use cases.

Sources:
- [lib/Quantization/Quantization.cpp:56-66](lib/Quantization/Quantization.cpp:56-66)
- [tools/loader/Loader.cpp:616-634](tools/loader/Loader.cpp:616-634)

---

