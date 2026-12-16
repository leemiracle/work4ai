<!-- source: DeepWiki mcp.deepwiki.com · repo XiaoMi/mace · page 2 Model Conversion Pipeline · fetched 2026-11-17 -->

# Model Conversion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [mace/ops/registry/ops_registry.cc](mace/ops/registry/ops_registry.cc)
- [tools/bazel_adb_run.py](tools/bazel_adb_run.py)
- [tools/common.py](tools/common.py)
- [tools/converter.py](tools/converter.py)
- [tools/device.py](tools/device.py)
- [tools/python/convert.py](tools/python/convert.py)
- [tools/python/quantize/quantize_util.py](tools/python/quantize/quantize_util.py)
- [tools/python/transform/base_converter.py](tools/python/transform/base_converter.py)
- [tools/python/transform/caffe_converter.py](tools/python/transform/caffe_converter.py)
- [tools/python/transform/megengine_converter.py](tools/python/transform/megengine_converter.py)
- [tools/python/transform/onnx_converter.py](tools/python/transform/onnx_converter.py)
- [tools/python/transform/pytorch_converter.py](tools/python/transform/pytorch_converter.py)
- [tools/python/transform/shape_inference.py](tools/python/transform/shape_inference.py)
- [tools/python/transform/tensorflow_converter.py](tools/python/transform/tensorflow_converter.py)
- [tools/python/transform/transformer.py](tools/python/transform/transformer.py)
- [tools/python/utils/config_parser.py](tools/python/utils/config_parser.py)
- [tools/python/validate.py](tools/python/validate.py)
- [tools/sh_commands.py](tools/sh_commands.py)
- [tools/validate.py](tools/validate.py)

</details>



This document describes MACE's model conversion pipeline, which transforms models from popular deep learning frameworks like TensorFlow, Caffe, ONNX, and PyTorch into MACE's internal representation. The pipeline includes model conversion, optimization, and validation to ensure the converted models run efficiently on mobile and embedded devices.

## Overview

The model conversion pipeline is an essential part of MACE's workflow, serving as the bridge between training frameworks and the MACE runtime engine. It processes input models through several stages including parsing configuration, converting model format, optimizing the converted model, and validating the result.

```mermaid
flowchart TD
    subgraph Input
        A["Original Model\n(TensorFlow/Caffe/ONNX/PyTorch)"]
        B["YAML Configuration"]
    end
    
    subgraph "Model Conversion Pipeline"
        C["converter.py"]
        D["Framework-specific Converter"]
        E["Transformer"]
        F["Validation"]
        
        C --> D
        D --> E
        E --> F
    end
    
    subgraph Output
        G["MACE Model (.pb)"]
        H["Model Parameters (.data)"]
        I["Embedded Code (optional)"]
    end
    
    A --> C
    B --> C
    F --> G
    F --> H
    F --> I
```

Sources: [tools/converter.py:1-807](tools/converter.py:1-807), [tools/python/transform/transformer.py:1-170](tools/python/transform/transformer.py:1-170)

## Key Components

### 1. Configuration Processing

The conversion process starts with parsing a YAML configuration file that specifies:
- Input model details (path, checksum, format)
- Input/output tensor specifications
- Target devices and optimizations
- Conversion options like quantization

```mermaid
classDiagram
    class YAMLConfig {
        +library_name: string
        +target_abis: list
        +target_socs: list
        +model_graph_format: string
        +model_data_format: string
        +models: dict
    }
    
    class ModelConfig {
        +platform: string
        +model_file_path: string
        +weight_file_path: string
        +model_sha256_checksum: string
        +subgraphs: dict
        +quantize: bool
        +winograd: int
    }
    
    class SubgraphConfig {
        +input_tensors: list
        +input_shapes: list
        +output_tensors: list
        +output_shapes: list
        +input_data_formats: list
        +output_data_formats: list
    }
    
    YAMLConfig --> ModelConfig: contains
    ModelConfig --> SubgraphConfig: contains
```

Sources: [tools/converter.py:440-779](tools/converter.py:440-779), [tools/python/utils/config_parser.py:1-170](tools/python/utils/config_parser.py:1-170)

### 2. Framework-Specific Converters

MACE provides specialized converters for different deep learning frameworks:

| Framework | Converter Implementation | Source File |
|-----------|--------------------------|-------------|
| TensorFlow | `TensorflowConverter` | tensorflow_converter.py |
| ONNX | `OnnxConverter` | onnx_converter.py |
| Caffe | `CaffeConverter` | caffe_converter.py |
| PyTorch | `PytorchConverter` | pytorch_converter.py |

Each converter is responsible for:
1. Loading the model from its native format
2. Extracting the model's graph structure, operations, and parameters
3. Converting to MACE's internal representation (NetDef protobuf)

Sources: [tools/python/transform/tensorflow_converter.py:158-231](tools/python/transform/tensorflow_converter.py:158-231), [tools/python/transform/onnx_converter.py:291-435](tools/python/transform/onnx_converter.py:291-435), [tools/python/transform/caffe_converter.py:94-125](tools/python/transform/caffe_converter.py:94-125), [tools/python/transform/pytorch_converter.py:67-76](tools/python/transform/pytorch_converter.py:67-76)

### 3. Transformer System

The Transformer is a key component that applies a series of optimizations and transformations to the converted model. It works by iteratively applying transformation rules until no further changes can be made.

```mermaid
flowchart TD
    subgraph "Transformer Pipeline"
        A["Input Model\n(MACE NetDef)"]
        B["Construct Op Graph"]
        C["Apply Transformer Rules"]
        D["Optimized Model"]
        
        A --> B
        B --> C
        C -->|Apply until no changes| C
        C --> D
    end
    
    subgraph "Transformer Rules"
        TR1["Remove Useless Ops"]
        TR2["Fold BatchNorm"]
        TR3["Transpose Filters"]
        TR4["Quantize Nodes"]
        TR5["..."]
    end
    
    C --> TR1
    C --> TR2
    C --> TR3
    C --> TR4
    C --> TR5
```

Major transformation rules include:
- Operator fusion (e.g., Conv + BatchNorm → Conv with adjusted weights)
- Layout transformations for different devices
- General graph optimizations (eliminate identity ops, fold reshapes)
- Quantization for reduced model size and faster inference
- Memory optimizations

Sources: [tools/python/transform/transformer.py:45-178](tools/python/transform/transformer.py:45-178), [tools/python/transform/base_converter.py:342-402](tools/python/transform/base_converter.py:342-402)

### 4. Model Output Formats

The model conversion pipeline can output models in different formats:

1. **File format**: 
   - Model structure stored in a `.pb` file (Protocol Buffer)
   - Model weights stored in a separate `.data` file

2. **Code format**:
   - Model structure and/or weights embedded directly in C++ code
   - Useful for compilation directly into the application binary

The selection between these formats is controlled by the configuration options `model_graph_format` and `model_data_format`.

Sources: [tools/converter.py:493-514](tools/converter.py:493-514), [tools/python/convert.py:98-114](tools/python/convert.py:98-114)

### 5. Validation System

The pipeline includes a validation mechanism to ensure the converted model produces results similar to the original model:

```mermaid
flowchart LR
    A["Generate Test Inputs"] --> B["Run Original Model"]
    A --> C["Run Converted Model"]
    B --> D["Original Output"]
    C --> E["MACE Output"]
    D --> F["Compare Outputs"]
    E --> F
    F --> G["Calculate Similarity"]
    G --> H{"Validation Passes?"}
    H -->|Yes| I["Conversion Success"]
    H -->|No| J["Conversion Failure"]
```

The validation system:
1. Generates random or predefined input data
2. Runs both the original and converted models with the same inputs
3. Compares the outputs using similarity metrics
4. Reports success if the similarity exceeds a threshold

Sources: [tools/validate.py:1-136](tools/validate.py:1-136), [tools/sh_commands.py:628-781](tools/sh_commands.py:628-781)

## Conversion Process Flow

The full conversion process can be broken down into these sequential steps:

```mermaid
flowchart TD
    A["Parse YAML Config"] --> B["Format Model Config"]
    B --> C["Download Model Files"]
    C --> D["Select Framework-specific Converter"]
    D --> E["Convert to MACE NetDef"]
    E --> F["Apply Transformations"]
    F --> G["Generate Output Files"]
    G --> H["Validate Conversion"]
    
    subgraph "Framework Conversion"
        D1["TensorFlow Converter"]
        D2["ONNX Converter"]
        D3["Caffe Converter"]
        D4["PyTorch Converter"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    D1 --> E
    D2 --> E
    D3 --> E
    D4 --> E
```

Sources: [tools/converter.py:799-813](tools/converter.py:799-813), [tools/python/convert.py:70-115](tools/python/convert.py:70-115)

## Class Structure

The key classes in the model conversion pipeline and their relationships:

```mermaid
classDiagram
    class ConverterInterface {
        +run()
    }
    
    class Transformer {
        -_registered_transformers: dict
        -_model: NetDef
        -_op_converters: dict
        +run()
        -transform_fake_quantize()
        -remove_useless_op()
        -fold_batchnorm()
        -quantize_nodes()
        -...()
    }
    
    class TensorflowConverter {
        -_op_converters: dict
        +run()
        -convert_ops()
        -convert_tensors()
        -...()
    }
    
    class OnnxConverter {
        -_op_converters: dict
        +run()
        -convert_ops()
        -convert_tensors()
        -...()
    }
    
    class CaffeConverter {
        -_op_converters: dict
        +run()
        -convert_ops()
        -convert_tensors()
        -...()
    }
    
    class PytorchConverter {
        -_op_converters: dict
        +run()
        -convert_ops()
        -convert_tensors()
        -...()
    }
    
    ConverterInterface <|-- Transformer
    ConverterInterface <|-- TensorflowConverter
    ConverterInterface <|-- OnnxConverter
    ConverterInterface <|-- CaffeConverter
    ConverterInterface <|-- PytorchConverter
```

Sources: [tools/python/transform/base_converter.py:404-491](tools/python/transform/base_converter.py:404-491), [tools/python/transform/transformer.py:45-147](tools/python/transform/transformer.py:45-147), [tools/python/transform/tensorflow_converter.py:158-278](tools/python/transform/tensorflow_converter.py:158-278), [tools/python/transform/onnx_converter.py:291-451](tools/python/transform/onnx_converter.py:291-451)

## Practical Usage

To run model conversion with the MACE converter, you typically use the `converter.py` script as follows:

1. Create a YAML configuration file defining your model and conversion parameters
2. Run the converter with the configuration:
   ```bash
   python tools/converter.py convert --config=<path_to_yaml_config>
   ```
3. Optionally run validation to ensure the converted model is correct:
   ```bash
   python tools/converter.py run --config=<path_to_yaml_config> --validate
   ```

Common conversion parameters include:
- `--target_abis`: Target ABIs (e.g., armeabi-v7a, arm64-v8a)
- `--model_graph_format`: Format of model structure output (file or code)
- `--model_data_format`: Format of model data output (file or code)
- `--target_socs`: Target system-on-chips for optimization

Sources: [tools/converter.py:1-40](tools/converter.py:1-40), [.gitlab-ci.yml:165-173](/.gitlab-ci.yml:165-173)

## Quantization in Model Conversion

MACE supports model quantization to reduce model size and improve inference speed:

1. **Quantization Types**:
   - Post-training quantization (default)
   - Quantize-aware training (with fake quantization ops in the source model)

2. **Quantization Process**:
   - Analyze tensor value ranges
   - Convert from floating-point to fixed-point representation
   - Apply scaling factors during inference

The quantization process is integrated into the transformer and can be enabled through the configuration.

Sources: [tools/python/quantize/quantize_util.py:25-102](tools/python/quantize/quantize_util.py:25-102), [tools/python/transform/transformer.py:104-105](tools/python/transform/transformer.py:104-105)

## Conclusion

The Model Conversion Pipeline is a critical component that enables MACE to support models from various deep learning frameworks. It provides a comprehensive set of transformations and optimizations to ensure the models run efficiently on mobile and embedded devices. Understanding this pipeline is essential for effectively deploying models to MACE's runtime system.

For more information about using the converted models at runtime, see the Core Runtime System section.

---

