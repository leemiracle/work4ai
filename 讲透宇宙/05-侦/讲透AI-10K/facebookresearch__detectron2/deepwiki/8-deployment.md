<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/detectron2 · page 8 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detectron2/export/README.md](detectron2/export/README.md)
- [detectron2/export/__init__.py](detectron2/export/__init__.py)
- [detectron2/export/c10.py](detectron2/export/c10.py)
- [detectron2/export/caffe2_export.py](detectron2/export/caffe2_export.py)
- [detectron2/export/caffe2_inference.py](detectron2/export/caffe2_inference.py)
- [detectron2/export/caffe2_modeling.py](detectron2/export/caffe2_modeling.py)
- [detectron2/export/caffe2_patch.py](detectron2/export/caffe2_patch.py)
- [detectron2/export/flatten.py](detectron2/export/flatten.py)
- [detectron2/export/shared.py](detectron2/export/shared.py)
- [detectron2/structures/image_list.py](detectron2/structures/image_list.py)
- [detectron2/utils/develop.py](detectron2/utils/develop.py)
- [detectron2/utils/testing.py](detectron2/utils/testing.py)
- [detectron2/utils/torch_version_utils.py](detectron2/utils/torch_version_utils.py)
- [tests/structures/test_imagelist.py](tests/structures/test_imagelist.py)
- [tests/test_export_torchscript.py](tests/test_export_torchscript.py)
- [tools/deploy/export_model.py](tools/deploy/export_model.py)

</details>



This page provides comprehensive documentation for deploying Detectron2 models in production environments. It covers the different export methods, formats, and runtimes supported by Detectron2, along with their requirements, limitations, and usage examples. For information about training models, see [Training System](#4), and for model evaluation, see [Evaluation](#5).

## Overview of Deployment Options

Detectron2 models need to be exported to deployable formats for production environments. The export process transforms a Python model into a serialized format that can be loaded and executed without Detectron2 dependencies.

### Deployment Architecture and Code Entity Mapping

```mermaid
graph TD
    subgraph "Export Classes and Functions"
        TracingAdapter["TracingAdapter<br/>(flatten.py)"]
        scripting_with_instances["scripting_with_instances<br/>(torchscript.py)"]
        Caffe2Tracer["Caffe2Tracer<br/>(api.py)"]
        dump_torchscript_IR["dump_torchscript_IR<br/>(torchscript.py)"]
    end

    subgraph "Output Formats"
        torch_jit_TracedModule["torch.jit.TracedModule"]
        torch_jit_ScriptModule["torch.jit.ScriptModule"]
        Caffe2Model["Caffe2Model<br/>(api.py)"]
        onnx_ModelProto["onnx.ModelProto"]
    end

    subgraph "Runtime Execution"
        torch_jit_load["torch.jit.load()"]
        ProtobufDetectionModel["ProtobufDetectionModel<br/>(caffe2_inference.py)"]
        onnxruntime["ONNX Runtime"]
    end

    TracingAdapter --> torch_jit_TracedModule
    scripting_with_instances --> torch_jit_ScriptModule
    Caffe2Tracer --> Caffe2Model
    Caffe2Tracer --> onnx_ModelProto
    Caffe2Tracer --> torch_jit_TracedModule

    torch_jit_TracedModule --> torch_jit_load
    torch_jit_ScriptModule --> torch_jit_load
    Caffe2Model --> ProtobufDetectionModel
    onnx_ModelProto --> onnxruntime
```

### Export Method Implementation Flow

```mermaid
flowchart TD
    subgraph "Core Export Pipeline"
        build_model["build_model(cfg)"]
        DetectionCheckpointer["DetectionCheckpointer.resume_or_load()"]
        get_sample_inputs["get_sample_inputs()"]
        
        subgraph "Tracing Path"
            TracingAdapter_init["TracingAdapter.__init__()"]
            torch_jit_trace["torch.jit.trace()"]
        end
        
        subgraph "Scripting Path"
            scripting_fields["Define Instance fields"]
            scripting_with_instances_call["scripting_with_instances()"]
        end
        
        subgraph "Caffe2 Path"
            Caffe2Tracer_init["Caffe2Tracer.__init__()"]
            export_caffe2["export_caffe2()"]
            export_onnx["export_onnx()"]
        end
        
        torch_jit_save["torch.jit.save()"]
    end

    build_model --> DetectionCheckpointer
    DetectionCheckpointer --> get_sample_inputs
    
    get_sample_inputs --> TracingAdapter_init
    TracingAdapter_init --> torch_jit_trace
    torch_jit_trace --> torch_jit_save
    
    get_sample_inputs --> scripting_fields
    scripting_fields --> scripting_with_instances_call
    scripting_with_instances_call --> torch_jit_save
    
    get_sample_inputs --> Caffe2Tracer_init
    Caffe2Tracer_init --> export_caffe2
    Caffe2Tracer_init --> export_onnx
```

Sources: [detectron2/export/__init__.py:1-31](), [detectron2/export/flatten.py:186-318](), [detectron2/export/api.py:22-107](), [tools/deploy/export_model.py:179-243]()

## Export Methods

Detectron2 provides three export methods implemented through specific classes and functions:

| Export Method | Implementation | Key Functions | Batch Support | Meta Architectures | Dependencies |
|---------------|----------------|---------------|---------------|-------------------|--------------|
| **Tracing** | `TracingAdapter` + `torch.jit.trace` | `TracingAdapter.__init__()`, `flatten_to_tuple()` | Fixed batch size | `GeneralizedRCNN`, `RetinaNet`, PointRend, Cascade R-CNN | PyTorch, torchvision |
| **Scripting** | `scripting_with_instances()` | `scripting_with_instances()`, `patch_builtin_len()` | Dynamic batch size | `GeneralizedRCNN`, `RetinaNet` | PyTorch, torchvision |
| **Caffe2 Tracing** | `Caffe2Tracer` | `Caffe2Tracer.export_caffe2()`, `export_onnx_model()` | No batch inference | `GeneralizedRCNN`, `RetinaNet`, `PanopticFPN` | Caffe2 ops |

### Implementation Classes

```mermaid
classDiagram
    class TracingAdapter {
        +model: nn.Module
        +flattened_inputs: Tuple[torch.Tensor]
        +inputs_schema: Schema
        +outputs_schema: Schema
        +__init__(model, inputs, inference_func)
        +forward(*args)
    }
    
    class Caffe2Tracer {
        +traceable_model: Caffe2MetaArch
        +inputs: tuple
        +traceable_inputs: tuple
        +__init__(cfg, model, inputs)
        +export_caffe2(): Caffe2Model
        +export_onnx(): onnx.ModelProto
        +export_torchscript(): torch.jit.TracedModule
    }
    
    class Caffe2Model {
        +_predict_net: caffe2_pb2.NetDef
        +_init_net: caffe2_pb2.NetDef
        +save_protobuf(output_dir)
        +__call__(inputs)
    }
    
    TracingAdapter --> Schema : uses
    Caffe2Tracer --> Caffe2Model : creates
    
    note for TracingAdapter "detectron2/export/flatten.py"
    note for Caffe2Tracer "detectron2/export/api.py"
    note for Caffe2Model "detectron2/export/api.py"
```

Sources: [detectron2/export/flatten.py:186-318](), [detectron2/export/api.py:22-107](), [detectron2/export/torchscript.py](), [docs/tutorials/deployment.md:19-52]()

### Feature Support Matrix

Each export method has different capabilities and constraints:

```mermaid
graph TD
    subgraph "Feature Support"
        direction TB
        DynamicResolution["Dynamic Input Resolution"]
        BatchInference["Batch Inference"]
        CustomExtensions["Custom Extensions"]
        CPUDeployment["CPU Deployment"]
        GPUDeployment["GPU Deployment"]
        PostProcessing["Includes Post-Processing"]
    end

    subgraph "Export Methods"
        direction TB
        Tracing["Tracing"]
        Scripting["Scripting"]
        Caffe2Tracing["Caffe2 Tracing (Deprecated)"]
    end

    Tracing --> DynamicResolution
    Scripting --> DynamicResolution
    Caffe2Tracing --> DynamicResolution

    Scripting --> BatchInference
    
    Tracing --> CustomExtensions
    Scripting --> CustomExtensions
    
    Tracing --> CPUDeployment
    Scripting --> CPUDeployment
    Caffe2Tracing --> CPUDeployment
    
    Tracing --> GPUDeployment
    Scripting --> GPUDeployment
    Caffe2Tracing --> GPUDeployment
    
    Tracing -.-> |"Partial"| PostProcessing
    Scripting -.-> |"Partial"| PostProcessing
    Caffe2Tracing -.- |"No"| PostProcessing

    style Caffe2Tracing fill:#f9f9f9,stroke:#666,stroke-width:2px,stroke-dasharray: 5 5
```

Sources: [docs/tutorials/deployment.md:19-52](https://github.com/facebookresearch/detectron2)

## TorchScript Export with Tracing or Scripting

TorchScript is the recommended approach for deploying Detectron2 models. It supports both tracing and scripting methods, with the output model being loadable in both Python and C++ without Detectron2 dependencies.

### Export Process Flow

```mermaid
flowchart TD
    subgraph "TorchScript Export Process"
        direction TB
        Start["Start Export Process"]
        BuildModel["Build Model"]
        LoadWeights["Load Weights"]
        PrepareInputs["Prepare Sample Inputs"]
        
        subgraph "Tracing Method"
            CreateAdapter["Create TracingAdapter"]
            Trace["torch.jit.trace"]
            SaveTracedModel["Save Traced Model"]
        end
        
        subgraph "Scripting Method"
            DefineFields["Define Instance Fields"]
            Script["scripting_with_instances"]
            SaveScriptedModel["Save Scripted Model"]
        end
        
        FinalModel["Deployable TorchScript Model"]
    end
    
    Start --> BuildModel
    BuildModel --> LoadWeights
    LoadWeights --> PrepareInputs
    
    PrepareInputs --> CreateAdapter
    CreateAdapter --> Trace
    Trace --> SaveTracedModel
    SaveTracedModel --> FinalModel
    
    PrepareInputs --> DefineFields
    DefineFields --> Script
    Script --> SaveScriptedModel
    SaveScriptedModel --> FinalModel
```

Sources: [tools/deploy/export_model.py:62-104](https://github.com/facebookresearch/detectron2), [tools/deploy/export_model.py:108-151](https://github.com/facebookresearch/detectron2), [detectron2/export/torchscript.py](https://github.com/facebookresearch/detectron2), [detectron2/export/flatten.py:186-318](https://github.com/facebookresearch/detectron2)

### TracingAdapter Implementation

`TracingAdapter` class in `detectron2/export/flatten.py` converts models with complex input/output structures into forms compatible with `torch.jit.trace`.

#### Schema System for Data Flattening

```mermaid
classDiagram
    class TracingAdapter {
        +model: nn.Module
        +flattened_inputs: Tuple[torch.Tensor]
        +inputs_schema: Schema
        +outputs_schema: Schema
        +__init__(model, inputs, inference_func, allow_non_tensor)
        +forward(*args): Tuple[torch.Tensor]
    }
    
    class Schema {
        <<dataclass>>
        +flatten(obj): Tuple[tuple, Schema]
        +__call__(values): Any
    }
    
    class InstancesSchema {
        +__call__(values): Instances
        +flatten(obj): Tuple[tuple, InstancesSchema]
    }
    
    class TensorWrapSchema {
        +class_name: str
        +__call__(values): Union[Boxes, ROIMasks]
        +flatten(obj): Tuple[tuple, TensorWrapSchema]
    }
    
    class DictSchema {
        +keys: List[str]
        +schemas: List[Schema]
        +sizes: List[int]
    }
    
    class ListSchema {
        +schemas: List[Schema]
        +sizes: List[int]
    }
    
    Schema <|-- InstancesSchema
    Schema <|-- TensorWrapSchema
    Schema <|-- DictSchema
    Schema <|-- ListSchema
    TracingAdapter --> Schema : uses
    
    note for TracingAdapter "flatten.py:186-318"
    note for InstancesSchema "flatten.py:123-137"
    note for TensorWrapSchema "flatten.py:140-154"
```

#### Flatten to Tuple Function Implementation

The `flatten_to_tuple()` function maps complex objects to tensors:

```mermaid
flowchart TD
    flatten_to_tuple["flatten_to_tuple(obj)"]
    
    subgraph "Type Detection"
        check_str["isinstance(obj, (str, bytes))"]
        check_list["isinstance(obj, list)"]
        check_tuple["isinstance(obj, tuple)"]
        check_dict["isinstance(obj, collections.abc.Mapping)"]
        check_instances["isinstance(obj, Instances)"]
        check_tensor_wrap["isinstance(obj, (Boxes, ROIMasks))"]
    end
    
    subgraph "Schema Assignment"
        IdentitySchema["IdentitySchema.flatten()"]
        ListSchema_flatten["ListSchema.flatten()"]
        TupleSchema["TupleSchema.flatten()"]
        DictSchema_flatten["DictSchema.flatten()"]
        InstancesSchema_flatten["InstancesSchema.flatten()"]
        TensorWrapSchema_flatten["TensorWrapSchema.flatten()"]
    end
    
    flatten_to_tuple --> check_str
    check_str -->|Yes| IdentitySchema
    check_str -->|No| check_list
    check_list -->|Yes| ListSchema_flatten
    check_list -->|No| check_tuple
    check_tuple -->|Yes| TupleSchema
    check_tuple -->|No| check_dict
    check_dict -->|Yes| DictSchema_flatten
    check_dict -->|No| check_instances
    check_instances -->|Yes| InstancesSchema_flatten
    check_instances -->|No| check_tensor_wrap
    check_tensor_wrap -->|Yes| TensorWrapSchema_flatten
    check_tensor_wrap -->|No| IdentitySchema
```

Sources: [detectron2/export/flatten.py:14-184](), [detectron2/export/flatten.py:186-318](), [tests/test_export_torchscript.py:287-338]()

### Usage Examples with Specific APIs

#### Tracing Export with TracingAdapter

```python
# tools/deploy/export_model.py:108-151
from detectron2.export import TracingAdapter
from detectron2.modeling.postprocessing import detector_postprocess
import torch

# Build model
model = build_model(cfg)
model.eval()

# For GeneralizedRCNN models
def inference_func(model, inputs):
    # Use do_postprocess=False to return ROI masks
    return model.inference(inputs, do_postprocess=False)[0]

# Create TracingAdapter
traceable_model = TracingAdapter(model, inputs, inference_func)

# Trace with torch.jit.trace
ts_model = torch.jit.trace(traceable_model, (image,))
torch.jit.save(ts_model, "model.ts")

# The model outputs require schema conversion
outputs = traceable_model.outputs_schema(ts_model(input["image"]))
```

#### Scripting Export with scripting_with_instances

```python
# tests/test_export_torchscript.py:42-97
from detectron2.export import scripting_with_instances
from detectron2.structures import Boxes
from torch import Tensor

# Define Instance fields mapping
fields = {
    "proposal_boxes": Boxes,
    "objectness_logits": Tensor,
    "pred_boxes": Boxes,
    "scores": Tensor,
    "pred_classes": Tensor,
    "pred_masks": Tensor,
}

# Script the model with instance field definitions
script_model = scripting_with_instances(model, fields)
torch.jit.save(script_model, "model.ts")

# Usage in production
script_model = torch.jit.load("model.ts")
outputs = script_model.inference(inputs, do_postprocess=False)
```

#### Caffe2 Export with Caffe2Tracer

```python
# tools/deploy/export_model.py:40-59
from detectron2.export import Caffe2Tracer

# Initialize tracer
tracer = Caffe2Tracer(cfg, model, inputs)

# Export to different formats
caffe2_model = tracer.export_caffe2()
onnx_model = tracer.export_onnx()
ts_model = tracer.export_torchscript()

# Save Caffe2 protobuf
caffe2_model.save_protobuf(output_dir)
caffe2_model.save_graph(os.path.join(output_dir, "model.svg"), inputs=inputs)

# Use the model
results = caffe2_model(inputs)  # Returns detectron2 format
```

Sources: [tools/deploy/export_model.py:108-151](), [tests/test_export_torchscript.py:42-97](), [tools/deploy/export_model.py:40-59](), [detectron2/export/__init__.py:5-6]()

## Caffe2 Export (Deprecated)

The Caffe2 export method is being deprecated but is still available. It converts parts of the model to Caffe2 operators and then exports to Caffe2, TorchScript, or ONNX format.

### Caffe2 Export Implementation

The Caffe2 export system consists of several key classes that convert PyTorch models to Caffe2 format.

#### Caffe2Tracer and Model Classes

```mermaid
classDiagram
    class Caffe2Tracer {
        +traceable_model: Caffe2MetaArch
        +inputs: tuple
        +traceable_inputs: tuple
        +__init__(cfg: CfgNode, model: nn.Module, inputs)
        +export_caffe2(): Caffe2Model
        +export_onnx(): onnx.ModelProto
        +export_torchscript(): torch.jit.TracedModule
    }
    
    class Caffe2Model {
        +_predict_net: caffe2_pb2.NetDef
        +_init_net: caffe2_pb2.NetDef
        +_predictor: ProtobufDetectionModel
        +save_protobuf(output_dir)
        +save_graph(output_file, inputs)
        +load_protobuf(dir): Caffe2Model
        +__call__(inputs): List[Dict]
    }
    
    class ProtobufDetectionModel {
        +protobuf_model: ProtobufModel
        +size_divisibility: int
        +device: str
        +_convert_outputs: Callable
        +forward(batched_inputs)
    }
    
    class ProtobufModel {
        +ws_name: str
        +net: core.Net
        +_input_blobs: List[str]
        +forward(inputs): Tuple[torch.Tensor]
    }
    
    Caffe2Tracer --> Caffe2Model : creates
    Caffe2Model --> ProtobufDetectionModel : uses
    ProtobufDetectionModel --> ProtobufModel : contains
    
    note for Caffe2Tracer "api.py:22-108"
    note for Caffe2Model "api.py:110-230"
    note for ProtobufDetectionModel "caffe2_inference.py:125-161"
    note for ProtobufModel "caffe2_inference.py:17-123"
```

#### Meta Architecture Conversion Classes

```mermaid
classDiagram
    class Caffe2MetaArch {
        <<abstract>>
        +_wrapped_model: nn.Module
        +tensor_mode: bool
        +get_caffe2_inputs(batched_inputs): tuple
        +encode_additional_info(predict_net, init_net)
        +forward(inputs): tuple
        +get_outputs_converter(predict_net, init_net): Callable
    }
    
    class Caffe2GeneralizedRCNN {
        +roi_heads_patcher: ROIHeadsPatcher
        +forward(inputs): tuple
        +get_outputs_converter(predict_net, init_net): Callable
    }
    
    class Caffe2RetinaNet {
        +forward(inputs): tuple
        +_encode_anchor_generator_cfg(predict_net)
        +get_outputs_converter(predict_net, init_net): Callable
    }
    
    class ROIHeadsPatcher {
        +heads: ROIHeads
        +use_heatmap_max_keypoint: bool
        +patch_roi_heads(tensor_mode)
        +mock_roi_heads(tensor_mode)
    }
    
    Caffe2MetaArch <|-- Caffe2GeneralizedRCNN
    Caffe2MetaArch <|-- Caffe2RetinaNet
    Caffe2GeneralizedRCNN --> ROIHeadsPatcher : uses
    
    note for Caffe2MetaArch "caffe2_modeling.py:135-243"
    note for Caffe2GeneralizedRCNN "caffe2_modeling.py:245-287"
    note for Caffe2RetinaNet "caffe2_modeling.py:290-414"
    note for ROIHeadsPatcher "caffe2_patch.py:117-189"
```

#### META_ARCH_CAFFE2_EXPORT_TYPE_MAP

The export system uses a registry to map meta architectures to their Caffe2 equivalents:

```python
META_ARCH_CAFFE2_EXPORT_TYPE_MAP = {
    "GeneralizedRCNN": Caffe2GeneralizedRCNN,
    "RetinaNet": Caffe2RetinaNet,
}
```

Sources: [detectron2/export/api.py:22-108](), [detectron2/export/caffe2_modeling.py:135-243](), [detectron2/export/caffe2_modeling.py:245-287](), [detectron2/export/caffe2_modeling.py:417-420](), [detectron2/export/caffe2_inference.py:17-161](), [detectron2/export/caffe2_patch.py:117-189]()

### Export Process Flow

```mermaid
flowchart TD
    subgraph "Caffe2 Export Process"
        direction TB
        Start["Start Export Process"]
        BuildModel["Build Model"]
        LoadWeights["Load Weights"]
        PrepareInputs["Prepare Sample Inputs"]
        CreateTracer["Create Caffe2Tracer"]
        
        subgraph "Export Options"
            ExportCaffe2["export_caffe2()"]
            ExportONNX["export_onnx()"]
            ExportTS["export_torchscript()"]
        end
        
        SaveModel["Save Model"]
        FinalModel["Deployable Model"]
    end
    
    Start --> BuildModel
    BuildModel --> LoadWeights
    LoadWeights --> PrepareInputs
    PrepareInputs --> CreateTracer
    CreateTracer --> ExportCaffe2
    CreateTracer --> ExportONNX
    CreateTracer --> ExportTS
    ExportCaffe2 --> SaveModel
    ExportONNX --> SaveModel
    ExportTS --> SaveModel
    SaveModel --> FinalModel
```

Sources: [detectron2/export/api.py:22-107](https://github.com/facebookresearch/detectron2), [tools/deploy/export_model.py:40-59](https://github.com/facebookresearch/detectron2)

### Caffe2 Export Implementation Details

#### Export Process with ONNX Intermediate Format

```mermaid
flowchart TD
    subgraph "Caffe2 Export Pipeline"
        Caffe2Tracer_init["Caffe2Tracer.__init__()"]
        META_ARCH_MAP["META_ARCH_CAFFE2_EXPORT_TYPE_MAP lookup"]
        create_traceable["Create traceable model (Caffe2GeneralizedRCNN/Caffe2RetinaNet)"]
        get_caffe2_inputs["get_caffe2_inputs()"]
        
        subgraph "ONNX Conversion"
            export_onnx_model["export_onnx_model()"]
            onnx_graph_to_caffe2["Caffe2Backend.onnx_graph_to_caffe2_net()"]
        end
        
        subgraph "Optimization"
            fuse_alias_placeholder["fuse_alias_placeholder()"]
            remove_reshape_for_fc["remove_reshape_for_fc()"]
            group_norm_replace["group_norm_replace_aten_with_caffe2()"]
        end
        
        encode_additional_info["encode_additional_info()"]
        Caffe2Model_create["Caffe2Model(predict_net, init_net)"]
    end
    
    Caffe2Tracer_init --> META_ARCH_MAP
    META_ARCH_MAP --> create_traceable
    create_traceable --> get_caffe2_inputs
    get_caffe2_inputs --> export_onnx_model
    export_onnx_model --> onnx_graph_to_caffe2
    onnx_graph_to_caffe2 --> fuse_alias_placeholder
    fuse_alias_placeholder --> remove_reshape_for_fc
    remove_reshape_for_fc --> group_norm_replace
    group_norm_replace --> encode_additional_info
    encode_additional_info --> Caffe2Model_create
```

#### Caffe2 Compatible Classes

The system uses Caffe2-compatible implementations in `detectron2/export/c10.py`:

```python
# Key Caffe2 compatible components
class Caffe2RPN(Caffe2Compatible, rpn.RPN)
class Caffe2ROIPooler(Caffe2Compatible, poolers.ROIPooler)
class Caffe2FastRCNNOutputsInference
class Caffe2MaskRCNNInference  
class Caffe2KeypointRCNNInference
```

#### Usage Example with Full Pipeline

```python
# Based on tools/deploy/export_model.py and detectron2/export/api.py
from detectron2.export import Caffe2Tracer
import onnx

tracer = Caffe2Tracer(cfg, model, inputs)

# Method 1: Export to Caffe2 protobuf
caffe2_model = tracer.export_caffe2()
caffe2_model.save_protobuf("output_dir")  # Saves model.pb, model_init.pb, model.pbtxt

# Method 2: Export to ONNX
onnx_model = tracer.export_onnx()
onnx.save(onnx_model, "model.onnx")

# Method 3: Export to TorchScript via Caffe2 tracing
ts_model = tracer.export_torchscript()
torch.jit.save(ts_model, "model.ts")
```

Sources: [detectron2/export/api.py:22-107](), [detectron2/export/caffe2_export.py:125-169](), [detectron2/export/caffe2_modeling.py:417-420](), [detectron2/export/c10.py:172-289]()

## Using Exported Models

### Python Inference with TorchScript Models

```python
import torch

# Load the model
model = torch.jit.load("model.ts")

# Prepare input
image = prepare_image()  # returns a tensor of shape CHW
inputs = {"image": image, "height": image.shape[1], "width": image.shape[2]}

# Run inference
with torch.no_grad():
    outputs = model([inputs])
    
# Post-process outputs
# The structure depends on how the model was exported
```

### C++ Inference with TorchScript Models

```cpp
#include <torch/script.h>

int main() {
    // Load the model
    torch::jit::script::Module model = torch::jit::load("model.ts");
    
    // Prepare input tensor
    torch::Tensor image = /* load your image as a tensor */;
    
    // Create a vector of inputs
    std::vector<torch::jit::IValue> inputs;
    inputs.push_back(image);
    
    // Run inference
    auto outputs = model.forward(inputs).toTuple();
    
    // Process outputs
    // ...
    
    return 0;
}
```

### Python Inference with Caffe2 Models

```python
from detectron2.export import Caffe2Model

# Load the model
model = Caffe2Model.load_protobuf("output_dir")

# Prepare input
inputs = [{"image": image}]

# Run inference
outputs = model(inputs)

# Outputs are in Detectron2's format (list of Instances objects)
```

Sources: [docs/tutorials/deployment.md:126-132](https://github.com/facebookresearch/detectron2), [detectron2/export/api.py:110-230](https://github.com/facebookresearch/detectron2), [detectron2/export/caffe2_inference.py:125-161](https://github.com/facebookresearch/detectron2)

## C++ Deployment with Caffe2

For Caffe2 models, a C++ deployment example is provided with Detectron2:

```mermaid
flowchart TD
    subgraph "C++ Deployment Architecture"
        direction TB
        Init["Initialize Caffe2"]
        Load["Load Protobuf Files"]
        CreateWorkspace["Create Workspace"]
        PreprocessInput["Preprocess Input"]
        RunNetOnce["Run Net Once"]
        FetchOutputs["Fetch Outputs"]
        PostProcess["Post-process Outputs"]
    end

    Input["Input Image"] --> PreprocessInput
    Init --> Load
    Load --> CreateWorkspace
    CreateWorkspace --> PreprocessInput
    PreprocessInput --> RunNetOnce
    RunNetOnce --> FetchOutputs
    FetchOutputs --> PostProcess
    PostProcess --> Result["Detection Results"]
```

Sources: [docs/tutorials/deployment.md:112-125](https://github.com/facebookresearch/detectron2)

## Important Considerations

1. **Post-processing**: The exported models may not include post-processing operations. You might need to implement them separately.

2. **Input Format**: 
   - For TorchScript models, the input format depends on how the model was exported.
   - For Caffe2 models, inputs need a special format described in the documentation.

3. **Dynamic Resolution**: All export methods support dynamic input resolution, but tracing requires fixed batch size.

4. **Custom Extensions**: If your model contains custom extensions, verify they are supported by the chosen export method.

5. **Caffe2 Deployment**: The exported Caffe2 model does not contain post-processing steps. You'll need to implement these yourself.

Sources: [docs/tutorials/deployment.md:120-132](https://github.com/facebookresearch/detectron2)

## Command-Line Export Tool

The `tools/deploy/export_model.py` script provides a complete export interface:

### Command Line Arguments

```bash
python tools/deploy/export_model.py \
    --config-file CONFIG_FILE \
    --output OUTPUT_DIR \
    --format {caffe2,onnx,torchscript} \
    --export-method {caffe2_tracing,tracing,scripting} \
    [--sample-image IMAGE_FILE] \
    [--run-eval] \
    [--opts CONFIG_OVERRIDES]
```

### Export Function Implementations

```mermaid
flowchart TD
    main["main()"]
    setup_cfg["setup_cfg(args)"]
    build_model_call["build_model(cfg)"]
    DetectionCheckpointer_load["DetectionCheckpointer(torch_model).resume_or_load()"]
    
    subgraph "Export Method Dispatch"
        export_caffe2_tracing["export_caffe2_tracing(cfg, torch_model, inputs)"]
        export_scripting["export_scripting(torch_model)"]
        export_tracing["export_tracing(torch_model, inputs)"]
    end
    
    subgraph "Implementation Functions"
        Caffe2Tracer_export["Caffe2Tracer.export_caffe2()"]
        scripting_with_instances_call["scripting_with_instances()"]
        TracingAdapter_trace["TracingAdapter + torch.jit.trace()"]
    end
    
    main --> setup_cfg
    setup_cfg --> build_model_call
    build_model_call --> DetectionCheckpointer_load
    
    DetectionCheckpointer_load --> export_caffe2_tracing
    DetectionCheckpointer_load --> export_scripting
    DetectionCheckpointer_load --> export_tracing
    
    export_caffe2_tracing --> Caffe2Tracer_export
    export_scripting --> scripting_with_instances_call
    export_tracing --> TracingAdapter_trace
```

### Sample Input Generation

The `get_sample_inputs()` function in `tools/deploy/export_model.py:154-176` handles input preparation:

```python
def get_sample_inputs(args):
    if args.sample_image is None:
        # Get from dataset
        data_loader = build_detection_test_loader(cfg, cfg.DATASETS.TEST[0])
        first_batch = next(iter(data_loader))
        return first_batch
    else:
        # Process single image
        original_image = detection_utils.read_image(args.sample_image, format=cfg.INPUT.FORMAT)
        # Apply same preprocessing as DefaultPredictor
        aug = T.ResizeShortestEdge([cfg.INPUT.MIN_SIZE_TEST, cfg.INPUT.MIN_SIZE_TEST], cfg.INPUT.MAX_SIZE_TEST)
        image = aug.get_transform(original_image).apply_image(original_image)
        return [{"image": torch.as_tensor(image.astype("float32").transpose(2, 0, 1)), 
                 "height": height, "width": width}]
```

Sources: [tools/deploy/export_model.py:179-243](), [tools/deploy/export_model.py:154-176](), [tools/deploy/export_model.py:40-104]()

## Troubleshooting

Common issues when exporting models:

1. **Unsupported Operations**: Some custom operations may not be supported in the target format. Consider replacing them with standard operations.

2. **Input Shape Issues**: Tracing is sensitive to input shapes. Make sure to use representative inputs for tracing.

3. **Dynamic Control Flow**: Models with control flow that depends on input values might not trace correctly. Consider using scripting instead.

4. **Device Placement**: Ensure inputs and models are on the same device (CPU/GPU) during export.

5. **Post-processing Differences**: The exported model might produce outputs in a different format than the original model. Make sure your post-processing logic handles this correctly.

Sources: [tests/test_export_torchscript.py:36-39](https://github.com/facebookresearch/detectron2), [detectron2/export/flatten.py:246-278](https://github.com/facebookresearch/detectron2)

## Related Tools and Utilities

- **dump_torchscript_IR**: Utility to dump the TorchScript IR for debugging.
- **flatten_to_tuple**: Function to flatten complex objects to tuples for tracing.
- **TracingAdapter**: Class to adapt a model for tracing by handling input/output format conversion.
- **Caffe2Tracer**: Class for tracing models to Caffe2 format.
- **Caffe2Model**: Class to wrap Caffe2 models with a PyTorch-like interface.

Sources: [detectron2/export/__init__.py:1-31](https://github.com/facebookresearch/detectron2), [detectron2/export/flatten.py:158-184](https://github.com/facebookresearch/detectron2)

---

