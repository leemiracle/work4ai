<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · page 5 Model Conversion and Optimization · fetched 2026-11-17 -->

# Model Conversion and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [express/module/WhileModule.cpp](express/module/WhileModule.cpp)
- [tools/converter/include/ConverterScope.hpp](tools/converter/include/ConverterScope.hpp)
- [tools/converter/include/config.hpp](tools/converter/include/config.hpp)
- [tools/converter/source/common/cli.cpp](tools/converter/source/common/cli.cpp)
- [tools/converter/source/onnx/ConstantOnnx.cpp](tools/converter/source/onnx/ConstantOnnx.cpp)
- [tools/converter/source/onnx/generated/onnx.pb.cc](tools/converter/source/onnx/generated/onnx.pb.cc)
- [tools/converter/source/onnx/generated/onnx.pb.h](tools/converter/source/onnx/generated/onnx.pb.h)
- [tools/converter/source/onnx/onnx.proto](tools/converter/source/onnx/onnx.proto)
- [tools/converter/source/onnx/onnxConverter.cpp](tools/converter/source/onnx/onnxConverter.cpp)
- [tools/converter/source/onnx/onnxOpConverter.cpp](tools/converter/source/onnx/onnxOpConverter.cpp)
- [tools/converter/source/onnx/onnxOpConverter.hpp](tools/converter/source/onnx/onnxOpConverter.hpp)
- [tools/converter/source/optimizer/PostConverter.cpp](tools/converter/source/optimizer/PostConverter.cpp)
- [tools/converter/source/optimizer/Program.cpp](tools/converter/source/optimizer/Program.cpp)
- [tools/converter/source/optimizer/Program.hpp](tools/converter/source/optimizer/Program.hpp)
- [tools/converter/source/optimizer/TemplateMerge.cpp](tools/converter/source/optimizer/TemplateMerge.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxExtraManager.cpp](tools/converter/source/optimizer/onnxextra/OnnxExtraManager.cpp)
- [tools/converter/source/optimizer/onnxextra/OnnxExtraManager.hpp](tools/converter/source/optimizer/onnxextra/OnnxExtraManager.hpp)
- [tools/converter/source/optimizer/onnxextra/OnnxSequenceGRUMerge.cpp](tools/converter/source/optimizer/onnxextra/OnnxSequenceGRUMerge.cpp)
- [tools/converter/source/optimizer/postconvert/ReIndexTensor.cpp](tools/converter/source/optimizer/postconvert/ReIndexTensor.cpp)
- [tools/converter/source/optimizer/tfextra/TFConvolutionMerge.cpp](tools/converter/source/optimizer/tfextra/TFConvolutionMerge.cpp)

</details>



This document covers MNN's model conversion and optimization system, which transforms models from external frameworks (TensorFlow, ONNX, Caffe, TorchScript, TFLite) into the optimized MNN format. The conversion pipeline includes framework-specific parsing, multi-stage graph optimization, operator fusion, layout conversion, and quantization. For LLM-specific model export, see [LLM Model Export Pipeline](#5.4). For runtime execution of converted models, see [Core Architecture](#2).

## MNNConvert Tool

MNNConvert is the command-line tool that orchestrates the entire conversion process. It provides a unified interface for converting models from multiple frameworks with extensive configuration options.

### Command-Line Interface

The command-line interface is initialized in `Cli::initializeMNNConvertArgs` [tools/converter/source/common/cli.cpp:142-143](), which populates the `modelConfig` structure used throughout the pipeline.

**CLI to Code Entity Mapping**
```mermaid
graph TB
    CLI["MNNConvert CLI Entry<br/>Cli::initializeMNNConvertArgs"]
    
    subgraph "Input Arguments [cli.cpp:147-343]"
        Framework["--framework<br/>TF/CAFFE/ONNX/TFLITE/TORCH/JSON"]
        ModelFile["--modelFile<br/>Source model path"]
        MNNModel["--MNNModel<br/>Output .mnn path"]
        OptLevel["--optimizeLevel<br/>0: none, 1: safe, 2: aggressive"]
        Quant["--weightQuantBits<br/>2-8 bits weight quantization"]
        FP16["--fp16<br/>Save weights as half_float"]
        Static["--saveStaticModel<br/>Fixed shape model"]
        TransformerFuse["--transformerFuse<br/>Fuse attention ops"]
        DumpPass["--dumpPass<br/>Verbose optimization output"]
    end
    
    subgraph "Configuration Object [config.hpp:15-82]"
        Config["modelConfig"]
        Model["modelConfig::MODEL_SOURCE"]
        Paths["modelFile, prototxtFile, MNNModel"]
        OptConfig["optimizeLevel, optimizePrefer"]
        QuantConfig["weightQuantBits, weightQuantAsymmetric<br/>weightQuantBlock, useHQQ"]
        Flags["forTraining, keepInputFormat<br/>saveStaticModel, transformerFuse"]
    end
    
    CLI --> Framework
    CLI --> ModelFile
    CLI --> MNNModel
    CLI --> OptLevel
    CLI --> Quant
    CLI --> FP16
    CLI --> Static
    CLI --> TransformerFuse
    CLI --> DumpPass
    
    Framework --> Config
    ModelFile --> Config
    MNNModel --> Config
    OptLevel --> Config
    Quant --> Config
    FP16 --> Config
    Static --> Config
    TransformerFuse --> Config
    DumpPass --> Config
    
    Config --> Model
    Config --> Paths
    Config --> OptConfig
    Config --> QuantConfig
    Config --> Flags
```

Sources: [tools/converter/source/common/cli.cpp:142-565](), [tools/converter/include/config.hpp:15-82]()

### Key Configuration Options

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `framework` | String | Source framework: TF, CAFFE, ONNX, TFLITE, TORCH, JSON | Required |
| `modelFile` | String | Path to source model file | Required |
| `MNNModel` | String | Output MNN model path (.mnn) | Required |
| `optimizeLevel` | Integer | 0=none, 1=safe only, 2=aggressive (may break edge cases) | 1 |
| `optimizePrefer` | Integer | 0=normal, 1=smallest size, 2=fastest speed | 0 |
| `weightQuantBits` | Integer | Quantize weights to 2-8 bits (0=disabled) | 0 |
| `weightQuantAsymmetric` | Boolean | Use asymmetric quantization (better accuracy) | true |
| `weightQuantBlock` | Integer | Block size for block-wise quantization (-1=channel-wise) | -1 |
| `hqq` | Boolean | Use HQQ quantization method for improved accuracy | false |
| `fp16` | Boolean | Save Conv/MatMul weights as half_float | false |
| `saveStaticModel` | Boolean | Generate fixed-shape model (smaller via `MNN_BUILD_MINI`) | false |
| `transformerFuse` | Boolean | Fuse transformer ops like multi-head attention | false |
| `keepInputFormat` | Boolean | Keep input tensor format unchanged | true |
| `forTraining` | Boolean | Preserve BatchNorm and Dropout ops for training | false |
| `dumpPass` | Boolean | Enable verbose output showing changes from each optimization pass | false |

Sources: [tools/converter/source/common/cli.cpp:147-343](), [tools/converter/include/config.hpp:15-82]()

## Conversion Pipeline Architecture

The conversion process follows a multi-stage pipeline that transforms framework-specific representations into optimized MNN format.

```mermaid
graph LR
    subgraph "Stage 1: Framework Parsing"
        TF["TensorFlow<br/>.pb files<br/>tensorflow2MNNNet"]
        ONNX["ONNX<br/>.onnx files<br/>onnx2MNNNet"]
        Caffe["Caffe<br/>.caffemodel + .prototxt<br/>caffe2MNNNet"]
        Torch["TorchScript<br/>.pt files<br/>torch2MNNNet"]
        TFLite["TensorFlow Lite<br/>.tflite files<br/>tflite2MNNNet"]
    end
    
    subgraph "Stage 2: MNN NetT IR [MNN_generated.h]"
        NetT["MNN::NetT<br/>FlatBuffer Table"]
        OpList["oplists: vector&lt;OpT&gt;"]
        TensorNames["tensorName: vector&lt;string&gt;"]
        SourceType["sourceType: NetSource"]
    end
    
    subgraph "Stage 3: Optimization [PostConverter.cpp]"
        RunNetPass["RunNetPass<br/>Basic transformations"]
        RunExtraPass["RunExtraPass<br/>Framework-specific patterns"]
        TemplateMerge["TemplateMerge<br/>5 priority levels"]
    end
    
    subgraph "Stage 4: Output Generation"
        Quantize["Weight Quantization<br/>int2/int4/int8"]
        Serialize["FlatBuffer Serialization<br/>writeFb"]
        MNNFile["Output .mnn file"]
    end
    
    TF --> NetT
    ONNX --> NetT
    Caffe --> NetT
    Torch --> NetT
    TFLite --> NetT
    
    NetT --> OpList
    NetT --> TensorNames
    NetT --> SourceType
    
    OpList --> RunNetPass
    TensorNames --> RunNetPass
    SourceType --> RunNetPass
    
    RunNetPass --> RunExtraPass
    RunExtraPass --> TemplateMerge
    TemplateMerge --> Quantize
    Quantize --> Serialize
    Serialize --> MNNFile
```

Sources: [tools/converter/source/common/cli.cpp:673-790](), [tools/converter/source/optimizer/PostConverter.cpp:265-397]()

### Conversion Flow

The conversion orchestrator performs the following steps:

1. **Parse source model** - Framework-specific parsers like `onnx2MNNNet` [tools/converter/source/onnx/onnxConverter.cpp:24-180]() convert the source into a `MNN::NetT` structure. This includes topological sorting of nodes via `OnnxScope::topoSort` [tools/converter/source/onnx/onnxOpConverter.cpp:26-85]().
2. **Run optimization** - `optimizeNet` performs multi-stage transformations. Framework-specific logic is often handled by specialized converters like `OnnxExtraManager` [tools/converter/source/optimizer/onnxextra/OnnxExtraManager.cpp:23-29]().
3. **Quantize weights** - Apply weight quantization if `weightQuantBits > 0` [tools/converter/include/config.hpp:42]().
4. **Write output** - `writeFb` serializes the final `NetT` to a binary `.mnn` file.

Sources: [tools/converter/source/common/cli.cpp:673-790](), [tools/converter/source/onnx/onnxConverter.cpp:24-180](), [tools/converter/source/onnx/onnxOpConverter.cpp:26-85]()

## Graph Optimization Pipeline

The optimization system uses a three-tier architecture: basic passes (`RunNetPass`), framework-specific patterns (`RunExtraPass`), and template merging (`TemplateMerge`).

### Optimization Tier Architecture

```mermaid
graph TB
    Input["MNN::NetT"]
    
    subgraph "Tier 1: RunNetPass [PostConverter.cpp:144]"
        RemoveInplace["RemoveInplace"]
        RemoveUnuseful["RemoveUnusefulOp"]
        RemoveDropout["RemoveDropout"]
        FuseDupOp["FuseDupOp"]
        RemoveInvalidCast["RemoveInvalidCast"]
        TransformIP["TransformInnerProduct"]
    end
    
    subgraph "Tier 2: RunExtraPass [PostConverter.cpp:172]"
        TFExtra["TFExtra<br/>e.g. TFConvolutionMerge"]
        OnnxExtra["OnnxExtra<br/>e.g. OnnxSequenceGRUMerge"]
        CaffeExtra["CaffeExtra"]
    end
    
    subgraph "Tier 3: TemplateMerge [TemplateMerge.cpp]"
        Front["PASS_PRIORITY_FRONT"]
        High["PASS_PRIORITY_HIGH"]
        Middle["PASS_PRIORITY_MIDDLE"]
        Low["PASS_PRIORITY_LOW"]
        Final["PASS_PRIORITY_FINAL"]
    end
    
    Output["Optimized MNN::NetT"]
    
    Input --> RemoveInplace
    RemoveInplace --> TransformIP
    TransformIP --> TFExtra
    TFExtra --> Front
    Front --> High
    High --> Middle
    Middle --> Low
    Low --> Final
    Final --> Output
```

Sources: [tools/converter/source/optimizer/PostConverter.cpp:265-397](), [tools/converter/source/optimizer/TemplateMerge.cpp:119-172]()

### TemplateMerge: Priority-Based Rewriting

`TemplateMerge` at [tools/converter/source/optimizer/TemplateMerge.cpp:119-172]() implements a template-based graph transformation system. It processes transformations across 5 priority levels, ensuring that optimizations like operator fusion do not violate subgraph boundaries via `crossBoundary` checks [tools/converter/source/optimizer/TemplateMerge.cpp:31-107]().

If `dumpPass` is enabled in `modelConfig` [tools/converter/include/config.hpp:81](), the system logs every node change: `[DumpPass] Merge::PassName changed node: NodeName` [tools/converter/source/optimizer/TemplateMerge.cpp:158-160]().

Sources: [tools/converter/source/optimizer/TemplateMerge.cpp:31-172](), [tools/converter/include/config.hpp:81]()

### Framework-Specific Patterns

Framework patterns are often handled by "Extra" managers. For example:
- **TensorFlow**: `TFConvolutionMerge` transforms `Extra` ops into standard `Convolution` ops [tools/converter/source/optimizer/tfextra/TFConvolutionMerge.cpp:48-120]().
- **ONNX**: `OnnxExtraManager` registers transformations that replace ONNX `Extra` nodes with optimized MNN expressions [tools/converter/source/optimizer/onnxextra/OnnxExtraManager.cpp:43-85]().

Sources: [tools/converter/source/optimizer/tfextra/TFConvolutionMerge.cpp:48-120](), [tools/converter/source/optimizer/onnxextra/OnnxExtraManager.cpp:43-85]()

## Quantization Techniques

MNN supports several quantization schemes to reduce model size and memory footprint.

| Scheme | Description | Configuration |
|--------|-------------|---------------|
| **Weight Quantization** | Converts float weights to 2-8 bit integers. | `weightQuantBits` [config.hpp:42]() |
| **Asymmetric Quant** | Uses different scales/offsets for positive/negative ranges. | `weightQuantAsymmetric` [config.hpp:43]() |
| **Block-wise Quant** | Quantizes weights in blocks to preserve local variance. | `weightQuantBlock` [config.hpp:44]() |
| **HQQ** | Half-Quadratic Quantization for high-precision low-bit weights. | `useHQQ` [config.hpp:45]() |
| **Calibration** | Uses a calibration table for full int8 inference. | `compressionParamsFile` [config.hpp:50]() |

Quantization information is stored in the `extraTensorDescribe` field of the `NetT` structure [tools/converter/source/optimizer/Program.cpp:72-81]().

Sources: [tools/converter/include/config.hpp:42-50](), [tools/converter/source/optimizer/Program.cpp:72-81]()

## Utility Tools

### Model Information Dump
The `dumpModelInfo` function [tools/converter/source/common/cli.cpp:99-140]() allows users to inspect a converted MNN model's inputs, outputs, version, and metadata without running inference.

### Conversion Verification
If a test directory is provided via `--testDir` [tools/converter/include/config.hpp:66](), MNN will compare the outputs of the converted model against the original framework to ensure correctness within a defined `testThredhold` [tools/converter/include/config.hpp:68]().

Sources: [tools/converter/source/common/cli.cpp:99-140](), [tools/converter/include/config.hpp:66-68]()

---

