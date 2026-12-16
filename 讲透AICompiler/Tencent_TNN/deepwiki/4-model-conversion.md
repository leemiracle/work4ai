<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent/TNN · page 4 Model Conversion · fetched 2026-11-17 -->

# Model Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [doc/cn/user/caffe2tnn.md](doc/cn/user/caffe2tnn.md)
- [doc/cn/user/convert.md](doc/cn/user/convert.md)
- [doc/cn/user/onnx2tnn.md](doc/cn/user/onnx2tnn.md)
- [doc/cn/user/support_tflite_mode.md](doc/cn/user/support_tflite_mode.md)
- [doc/cn/user/tf2tnn.md](doc/cn/user/tf2tnn.md)
- [doc/cn/user/tflite2tnn.md](doc/cn/user/tflite2tnn.md)
- [doc/en/user/caffe2tnn_en.md](doc/en/user/caffe2tnn_en.md)
- [doc/en/user/convert_en.md](doc/en/user/convert_en.md)
- [doc/en/user/onnx2tnn_en.md](doc/en/user/onnx2tnn_en.md)
- [doc/en/user/support_tflite_mode_en.md](doc/en/user/support_tflite_mode_en.md)
- [doc/en/user/tflite2tnn_en.md](doc/en/user/tflite2tnn_en.md)
- [tools/convert2tnn/caffe_converter/caffe2tnn.py](tools/convert2tnn/caffe_converter/caffe2tnn.py)
- [tools/convert2tnn/converter.py](tools/convert2tnn/converter.py)
- [tools/convert2tnn/onnx_converter/onnx2tnn.py](tools/convert2tnn/onnx_converter/onnx2tnn.py)
- [tools/convert2tnn/tf_converter/tf2tnn.py](tools/convert2tnn/tf_converter/tf2tnn.py)
- [tools/convert2tnn/tflite_converter/tflite2tnn.py](tools/convert2tnn/tflite_converter/tflite2tnn.py)
- [tools/convert2tnn/utils/args_parser.py](tools/convert2tnn/utils/args_parser.py)
- [tools/convert2tnn/utils/checker.py](tools/convert2tnn/utils/checker.py)
- [tools/convert2tnn/utils/cmd.py](tools/convert2tnn/utils/cmd.py)
- [tools/convert2tnn/utils/parse_path.py](tools/convert2tnn/utils/parse_path.py)
- [tools/convert2tnn/utils/return_code.py](tools/convert2tnn/utils/return_code.py)
- [tools/onnx2tnn/src/core/onnx_fuse/onnx2tnn_transfer_input_name.cc](tools/onnx2tnn/src/core/onnx_fuse/onnx2tnn_transfer_input_name.cc)

</details>



## Purpose and Scope

This document explains how to convert deep learning models from various formats like ONNX, PyTorch, TensorFlow, TensorFlow-Lite, and Caffe into TNN's native format. The model conversion process is a critical first step before deploying models using the TNN inference framework.

For information about hardware acceleration of converted models, see [Hardware Acceleration](#3). For deployment of converted models, see [Deployment](#5).

## Overview of Model Conversion in TNN

TNN uses a hub-and-spoke architecture for model conversion where ONNX serves as the intermediate format for most source frameworks. This design leverages the widespread support for ONNX in the deep learning community while providing a unified pathway to TNN models.

```mermaid
flowchart TD
    subgraph ExternalModels["External Model Formats"]
        PyTorch["PyTorch Model"]
        TensorFlow["TensorFlow Model"]
        Caffe["Caffe Model"]
        ONNX["ONNX Model"]
        TFLite["TensorFlow-Lite Model"]
    end
    
    subgraph Conversion["Conversion Process"]
        direction LR
        PytorchExport["PyTorch Export"]
        TF2ONNX["TensorFlow-ONNX"]
        Caffe2ONNX["Caffe2ONNX"]
        ONNX2TNN["ONNX2TNN"]
        TFLite2TNN["TFLite2TNN"]
    end
    
    subgraph TNNModel["TNN Model Format"]
        TNNProto[".tnnproto"]
        TNNData[".tnnmodel"]
    end
    
    PyTorch --> PytorchExport
    TensorFlow --> TF2ONNX
    Caffe --> Caffe2ONNX
    
    PytorchExport --> ONNX
    TF2ONNX --> ONNX
    Caffe2ONNX --> ONNX
    
    ONNX --> ONNX2TNN
    TFLite --> TFLite2TNN
    
    ONNX2TNN --> TNNProto
    ONNX2TNN --> TNNData
    TFLite2TNN --> TNNProto
    TFLite2TNN --> TNNData
```

Sources: [doc/cn/user/convert.md:5-15](). [doc/en/user/convert_en.md:5-19]().

## Convert2TNN Tool

The `convert2tnn` tool simplifies the model conversion process by integrating multiple converters into a single command-line utility. This tool can handle various source formats and provides options for model optimization, precision control, and model verification.

```mermaid
flowchart TD
    subgraph Convert2TNN["Convert2TNN Tool"]
        CLI["Command Line Interface"]
        Dispatcher["Format Dispatcher"]
    end
    
    subgraph Converters["Format-Specific Converters"]
        ONNX2TNN["ONNX2TNN"]
        TF2TNN["TF2TNN"]
        Caffe2TNN["Caffe2TNN"]
        TFLite2TNN["TFLite2TNN"]
    end
    
    subgraph Utilities["Conversion Utilities"]
        ModelOptimizer["Model Optimizer"]
        HalfPrecision["FP16 Conversion"]
        ModelAlign["Model Alignment"]
        int8Quantizer["INT8 Quantization"]
    end
    
    CLI --> Dispatcher
    Dispatcher --> ONNX2TNN
    Dispatcher --> TF2TNN
    Dispatcher --> Caffe2TNN
    Dispatcher --> TFLite2TNN
    
    ONNX2TNN --> ModelOptimizer
    ONNX2TNN --> HalfPrecision
    ONNX2TNN --> ModelAlign
    ONNX2TNN --> int8Quantizer
    
    TF2TNN --> ModelOptimizer
    TF2TNN --> HalfPrecision
    TF2TNN --> ModelAlign
    TF2TNN --> int8Quantizer
```

Sources: [tools/convert2tnn/converter.py:26-40](). [tools/convert2tnn/onnx_converter/onnx2tnn.py:58-90]().

## Installation Options

### Docker-based Installation (Recommended)

Using the Docker image is the simplest way to access the conversion tools without dealing with dependencies:

1. Pull the pre-built image:
   ```bash
   docker pull ccr.ccs.tencentyun.com/qcloud/tnn-convert
   ```

2. Optionally rename the image for convenience:
   ```bash
   docker tag ccr.ccs.tencentyun.com/qcloud/tnn-convert tnn-convert:latest
   docker rmi ccr.ccs.tencentyun.com/qcloud/tnn-convert
   ```

3. Run the converter with volume mounting to access local files:
   ```bash
   docker run --volume=$(pwd):/workspace -it tnn-convert:latest python3 ./converter.py [command]
   ```

Sources: [doc/cn/user/convert.md:31-43](). [doc/en/user/convert_en.md:36-44]().

### Manual Installation

For those who prefer not to use Docker, manual installation of the required dependencies is possible:

1. Core dependencies (for all conversions):
   - Python 3.6+
   - protobuf 3.4.0+
   - ONNX 1.6.0
   - onnxruntime 1.1.0+
   - numpy 1.17.0+

2. Additional dependencies for TensorFlow conversion:
   - TensorFlow 1.15.0
   - tf2onnx 1.5.5+

3. Build the conversion tools:
   ```bash
   cd <path-to-tnn>/tools/convert2tnn
   ./build.sh
   ```

Sources: [doc/cn/user/convert.md:222-270](). [doc/en/user/convert_en.md:213-255]().

## Model Conversion Process

### Converting ONNX Models

ONNX is the primary intermediate format used in TNN's conversion pipeline. The ONNX converter is the most direct path to TNN models:

```bash
python3 converter.py onnx2tnn model.onnx -optimize -v=v1.0 -o output_dir/
```

Common options:
- `-optimize`: Enable model optimization for models with fixed input shapes
- `-half`: Save model using FP16 precision to reduce size
- `-v`: Specify a version string for the model
- `-align`: Validate model conversion by comparing outputs with the original model

Sources: [tools/convert2tnn/onnx_converter/onnx2tnn.py:58-90](). [doc/en/user/convert_en.md:347-386]().

### Converting TensorFlow Models

TensorFlow models are first converted to ONNX and then to TNN format:

```bash
python3 converter.py tf2tnn -tp model.pb -in input_name:1,224,224,3 -on output_name -optimize -v=v1.0
```

Key parameters:
- `-tp`: Path to the TensorFlow model file (GraphDef format)
- `-in`: Input tensor names and shapes
- `-on`: Output tensor names
- `-optimize`: Enable model optimization
- `-half`: Use half-precision floating point

Note: Only GraphDef (.pb) models are directly supported. Checkpoint or SavedModel formats require additional conversion steps.

Sources: [tools/convert2tnn/tf_converter/tf2tnn.py:51-64](). [doc/en/user/convert_en.md:468-505]().

### Converting Caffe Models

Caffe models follow a similar two-step process - first to ONNX, then to TNN:

```bash
python3 converter.py caffe2tnn model.prototxt model.caffemodel -optimize -v=v1.0
```

Important notes:
- Only the latest Caffe format is supported
- For older Caffe models, use Caffe's `upgrade_net_proto_text` and `upgrade_net_proto_binary` tools first

Sources: [tools/convert2tnn/caffe_converter/caffe2tnn.py:28-36](). [doc/en/user/convert_en.md:421-455]().

### Converting TensorFlow-Lite Models

TensorFlow-Lite models can be directly converted to TNN:

```bash
python3 converter.py tflite2tnn model.tflite -v=v1.0
```

Sources: [tools/convert2tnn/tflite_converter/tflite2tnn.py:26-44](). [doc/en/user/convert_en.md:517-544]().

### Converting PyTorch Models

PyTorch models must first be exported to ONNX format using PyTorch's native export functionality:

```python
import torch
import torch.onnx

# Load your model
model = YourModel()
model.load_state_dict(torch.load("model_weights.pth"))
model.eval()

# Example input for tracing
dummy_input = torch.randn(1, 3, 224, 224)

# Export to ONNX
torch.onnx.export(model, 
                  dummy_input,
                  "model.onnx",
                  export_params=True,
                  opset_version=11,
                  do_constant_folding=True,
                  input_names=["input"],
                  output_names=["output"])
```

Once exported to ONNX, use the onnx2tnn converter to create the TNN model.

Sources: [doc/cn/user/onnx2tnn.md:161-190](). [doc/en/user/onnx2tnn_en.md:168-197]().

## Model Verification

The conversion tools include options for verifying model correctness through input-output alignment:

```mermaid
sequenceDiagram
    participant OriginalModel as "Original Model"
    participant TNNModel as "TNN Model"
    participant Verifier as "Alignment Verifier"
    
    Note over OriginalModel,TNNModel: Same input data
    
    OriginalModel->>OriginalModel: Inference
    OriginalModel->>Verifier: Reference outputs
    TNNModel->>TNNModel: Inference
    TNNModel->>Verifier: TNN outputs
    
    Verifier->>Verifier: Compare outputs
    
    alt Outputs Match
        Verifier->>Verifier: Verification Success
    else Outputs Differ
        Verifier->>Verifier: Identify mismatched layer
    end
```

To enable verification, use the `-align` option with input and reference files:

```bash
python3 converter.py onnx2tnn model.onnx -align -input_file in.txt -ref_file ref.txt
```

Alignment levels:
- `-align` or `-align output`: Verify only the final output
- `-align all`: Full layer-by-layer verification to locate issues

Sources: [doc/cn/user/convert.md:157-169](). [doc/en/user/convert_en.md:160-167]().

## Input and Output File Formats

### Input File Format

```
<number_of_inputs>
<input_name> <shape_dimension_count> <shape_dimensions> <data_type>
<input_data>
...
```

Example:
```
2
input1 4 1 3 224 224 0
[data values...]
input2 4 1 3 112 112 0
[data values...]
```

### Output File Format

```
<number_of_outputs>
<output_name> <shape_dimension_count> <shape_dimensions> <data_type>
<output_data>
...
```

Data type codes:
- 0: float32
- 3: int32

Sources: [doc/cn/user/convert.md:571-628](). [doc/en/user/convert_en.md:550-607]().

## Common Conversion Parameters

| Parameter | Description |
|-----------|-------------|
| `-optimize` | Optimize model for speed (for fixed input shapes only) |
| `-half` | Save model using FP16 precision to reduce size |
| `-v` | Set model version string for tracking |
| `-align` | Enable model output verification |
| `-input_file` | Specify input data file for verification |
| `-ref_file` | Specify reference output data file for verification |
| `-int8` | Quantize model to INT8 (for Conv, LSTM, MatMul layers) |
| `-o` | Specify output directory for TNN model files |

Sources: [tools/convert2tnn/utils/args_parser.py:22-330](). [doc/en/user/convert_en.md:132-147]().

## Output TNN Model Format

Conversion produces two files:
1. `.tnnproto`: Contains the network structure definition
2. `.tnnmodel`: Contains the model weights and parameters

If optimization is enabled, files will be named with an `.opt` suffix (e.g., `model.opt.tnnproto`).

Sources: [tools/convert2tnn/onnx_converter/onnx2tnn.py:93-135](). [tools/convert2tnn/tf_converter/tf2tnn.py:97-104]().

## Model Conversion Limitations

1. Dynamic input shapes: Use caution with the `-optimize` flag, as it may cause errors if model has dynamic input dimensions
2. TensorFlow model formats: Only GraphDef (.pb) format is directly supported
3. Caffe models: Only the latest Caffe format is supported
4. PyTorch models: Must first be exported to ONNX
5. Tensor dimensions: Generally designed for 4D tensors (NCHW format)
6. Batch size: Recommended to use batch size of 1
7. Operator support: Limited to common CNN-based networks; RNN, GAN and other architectures have limited support

Sources: [doc/cn/user/convert.md:159-166](). [doc/en/user/convert_en.md:162-166]().

## Troubleshooting Conversion Issues

If conversion fails or the model doesn't produce correct results:

1. Try disabling optimization by removing the `-optimize` flag
2. Use `-align all` to identify the first layer where outputs diverge
3. Check if your model uses operations not supported by TNN
4. For TensorFlow models, ensure you're using the correct input and output names (use tools like Netron to visualize)
5. Check the model input dimensions and make sure they're properly specified
6. When alignment fails, look at the error messages for specific shape or value mismatch details

Sources: [doc/cn/user/convert.md:143-169](). [doc/en/user/convert_en.md:142-173]().

---

