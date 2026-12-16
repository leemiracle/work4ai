<!-- source: DeepWiki mcp.deepwiki.com · repo keras-team/keras · page 5 Model Export and Deployment · fetched 2026-11-19 -->

# Model Export and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [keras/src/backend/common/remat_test.py](keras/src/backend/common/remat_test.py)
- [keras/src/backend/jax/__init__.py](keras/src/backend/jax/__init__.py)
- [keras/src/backend/jax/core.py](keras/src/backend/jax/core.py)
- [keras/src/backend/numpy/__init__.py](keras/src/backend/numpy/__init__.py)
- [keras/src/backend/numpy/core.py](keras/src/backend/numpy/core.py)
- [keras/src/backend/openvino/core.py](keras/src/backend/openvino/core.py)
- [keras/src/backend/openvino/nn.py](keras/src/backend/openvino/nn.py)
- [keras/src/backend/tensorflow/__init__.py](keras/src/backend/tensorflow/__init__.py)
- [keras/src/backend/tensorflow/core.py](keras/src/backend/tensorflow/core.py)
- [keras/src/backend/tests/device_scope_test.py](keras/src/backend/tests/device_scope_test.py)
- [keras/src/backend/torch/__init__.py](keras/src/backend/torch/__init__.py)
- [keras/src/backend/torch/core.py](keras/src/backend/torch/core.py)
- [keras/src/ops/core.py](keras/src/ops/core.py)
- [keras/src/ops/core_test.py](keras/src/ops/core_test.py)

</details>



This document describes Keras 3's model export system, which enables trained models to be converted into inference-optimized formats for deployment across various runtime environments. The export system supports SavedModel, ONNX, LiteRT (TensorFlow Lite), and OpenVINO IR formats, allowing models trained with any backend (TensorFlow, JAX, PyTorch) to be deployed to production inference servers, mobile devices, edge hardware, and specialized accelerators.

For information about training models and the underlying operation system, see [Models and Training](#3) and [Operations](#4). For details on backend architecture, see [Multi-Backend Architecture](#1.1).

## Export System Architecture

The export system is built on a flexible architecture that abstracts format-specific conversion logic behind a unified API. All export operations funnel through backend-specific implementations that handle the translation from Keras models to target formats.

### Core Export Classes

```mermaid
graph TB
    subgraph "Public API"
        Model["keras.Model"]
        ExportMethod["model.export()<br/>(filepath, format)"]
    end
    
    subgraph "Export Dispatcher"
        ExportArchive["ExportArchive<br/>keras/src/export/saved_model.py:42"]
        ExportSavedModel["export_saved_model()"]
        ExportONNX["export_onnx()<br/>keras/src/export/onnx.py:14"]
        ExportLiteRT["export_litert()<br/>keras/src/export/litert.py:9"]
        ExportOpenVINO["export_openvino()<br/>keras/src/export/openvino.py:13"]
    end
    
    subgraph "Backend Implementations"
        TFExportArchive["TFExportArchive<br/>backend.tensorflow.export"]
        JAXExportArchive["JaxExportArchive<br/>backend.jax.export"]
        TorchExportArchive["TorchExportArchive<br/>backend.torch.export"]
        OpenVINOExportArchive["OpenvinoExportArchive<br/>backend.openvino.export"]
        NumpyExportArchive["NumpyExportArchive<br/>backend.numpy.export"]
    end
    
    subgraph "Conversion Tools"
        TF2ONNX["tf2onnx.convert<br/>keras/src/utils/module_utils.py:69"]
        TFLiteConverter["tf.lite.TFLiteConverter"]
        OVConvert["openvino.convert_model"]
        TorchONNX["torch.onnx.export"]
    end
    
    Model --> ExportMethod
    ExportMethod --> ExportSavedModel
    ExportMethod --> ExportONNX
    ExportMethod --> ExportLiteRT
    ExportMethod --> ExportOpenVINO
    
    ExportSavedModel --> ExportArchive
    ExportArchive --> TFExportArchive
    ExportArchive --> JAXExportArchive
    ExportArchive --> TorchExportArchive
    ExportArchive --> OpenVINOExportArchive
    ExportArchive --> NumpyExportArchive
    
    ExportONNX --> TF2ONNX
    ExportONNX --> TorchONNX
    ExportLiteRT --> TFLiteConverter
    ExportOpenVINO --> OVConvert
```

**Sources:** [keras/src/export/saved_model.py:1-106](), [keras/src/export/onnx.py:1-220](), [keras/src/export/litert.py:1-249](), [keras/src/export/openvino.py:1-205]()

The `ExportArchive` class serves as the primary abstraction for creating serving endpoints. It inherits from backend-specific implementations (`BackendExportArchive`) that are selected at import time based on the configured backend.

| Backend | Export Archive Class | Location |
|---------|---------------------|----------|
| TensorFlow | `TFExportArchive` | `backend.tensorflow.export` |
| JAX | `JaxExportArchive` | `backend.jax.export` |
| PyTorch | `TorchExportArchive` | `backend.torch.export` |
| OpenVINO | `OpenvinoExportArchive` | `backend.openvino.export` |
| NumPy | `NumpyExportArchive` | `backend.numpy.export` |

**Sources:** [keras/src/export/saved_model.py:12-35]()

### Input Signature Resolution

All export formats require knowledge of the model's input signature (shape and dtype of inputs). Keras provides utilities to automatically infer or explicitly specify input signatures:

```mermaid
graph TD
    subgraph "Signature Inference"
        GetInputSig["get_input_signature()<br/>export_utils.py:9"]
        FunctionalPath["Functional Model:<br/>map inputs to InputSpec"]
        SequentialPath["Sequential Model:<br/>map inputs to InputSpec"]
        SubclassPath["Subclassed Model:<br/>infer from _build_shapes_dict"]
    end
    
    subgraph "Signature Transformation"
        MakeInputSpec["make_input_spec()<br/>export_utils.py:82"]
        MakeTFSpec["make_tf_tensor_spec()<br/>export_utils.py:105"]
        ConvertToTensor["convert_spec_to_tensor()<br/>export_utils.py:137"]
    end
    
    subgraph "Input Types"
        InputSpec["keras.InputSpec"]
        TFTensorSpec["tf.TensorSpec"]
        KerasTensor["backend.KerasTensor"]
        BackendTensor["Backend Tensor"]
    end
    
    GetInputSig --> FunctionalPath
    GetInputSig --> SequentialPath
    GetInputSig --> SubclassPath
    
    FunctionalPath --> MakeInputSpec
    SequentialPath --> MakeInputSpec
    SubclassPath --> MakeInputSpec
    
    MakeInputSpec --> InputSpec
    InputSpec --> MakeTFSpec
    KerasTensor --> MakeInputSpec
    BackendTensor --> MakeInputSpec
    
    MakeTFSpec --> TFTensorSpec
    TFTensorSpec --> ConvertToTensor
```

**Sources:** [keras/src/export/export_utils.py:9-145]()

The `get_input_signature()` function handles three model types differently:

- **Functional models**: Extract input structure from `model._inputs_struct` and wrap in a single-element list
- **Sequential models**: Extract from `model.inputs` 
- **Subclassed models**: Infer from `model._build_shapes_dict` recorded during first call

**Sources:** [keras/src/export/export_utils.py:29-48]()

## SavedModel Export

SavedModel is TensorFlow's native serialization format and serves as an intermediate representation for other export formats. The `ExportArchive` class provides fine-grained control over serving endpoints.

### ExportArchive API

The `ExportArchive` class allows registering multiple serving endpoints with different behaviors:

```mermaid
sequenceDiagram
    participant User
    participant Archive as ExportArchive
    participant Backend as BackendExportArchive
    participant TFTrackable as tf.tracking.AutoTrackable
    participant Filesystem
    
    User->>Archive: ExportArchive()
    Archive->>TFTrackable: Create AutoTrackable
    
    User->>Archive: track(model)
    Archive->>Archive: _track_layer(model)
    Archive->>TFTrackable: Register variables
    
    User->>Archive: add_endpoint(name, fn, input_signature)
    Archive->>Archive: make_tf_tensor_spec(input_signature)
    Archive->>Backend: add_endpoint(name, fn, spec)
    Backend->>Backend: Create tf.function or jax2tf/torch_xla
    Backend-->>Archive: Return decorated_fn
    Archive->>TFTrackable: setattr(name, decorated_fn)
    
    User->>Archive: write_out(filepath)
    Archive->>Backend: write_out(filepath)
    Backend->>Filesystem: tf.saved_model.save()
    
    User->>Filesystem: tf.saved_model.load()
    Filesystem-->>User: Revived model with endpoints
```

**Sources:** [keras/src/export/saved_model.py:107-470]()

The `ExportArchive` workflow:

1. **Instantiate**: Create `ExportArchive()` instance
2. **Track resources**: Call `.track(model)` to register variables and lookup tables
3. **Add endpoints**: Call `.add_endpoint(name, fn, input_signature)` for each serving function
4. **Write out**: Call `.write_out(filepath)` to save the artifact

**Sources:** [keras/src/export/saved_model.py:173-368]()

### Backend-Specific Export Behavior

Each backend implements export differently:

**TensorFlow Backend**: Direct `tf.function` tracing and `tf.saved_model.save()`.

**JAX Backend**: Uses `jax2tf.convert()` to translate JAX functions to TensorFlow format. Supports `jax2tf_kwargs` for controlling conversion:
- `enable_xla`: Enable XLA compilation
- `native_serialization`: Use JAX's native serialization
- `polymorphic_shapes`: Specify symbolic shape constraints

**Sources:** [keras/src/export/saved_model.py:195-203]()

**PyTorch Backend**: Uses `torch_xla` to convert PyTorch models to XLA format, then exports via TensorFlow SavedModel. Note: Dynamic shapes not yet supported.

**Sources:** [keras/src/export/saved_model_test.py:63-65](), [keras/src/export/saved_model_test.py:81-84]()

### Endpoint Registration

Endpoints can be registered in multiple ways:

```python
# Method 1: Provide input signature
export_archive.add_endpoint(
    "serve",
    model.call,
    input_signature=[keras.InputSpec(shape=(None, 3), dtype="float32")]
)

# Method 2: Use already-traced tf.function
@tf.function()
def serving_fn(x):
    return model(x)
serving_fn(tf.random.normal((2, 3)))  # Trace function
export_archive.add_endpoint("serve", serving_fn)

# Method 3: Combined track and add endpoint
export_archive.track_and_add_endpoint(
    "serve",
    model,
    input_signature=[keras.InputSpec(shape=(None, 3), dtype="float32")]
)
```

**Sources:** [keras/src/export/saved_model.py:208-314](), [keras/src/export/saved_model.py:370-436]()

## ONNX Export

ONNX (Open Neural Network Exchange) is a cross-platform format that enables model deployment on diverse runtimes including ONNX Runtime, TensorRT, and others.

### ONNX Export Flow

```mermaid
graph TB
    subgraph "Input Processing"
        Model["Keras Model"]
        GetSig["get_input_signature()"]
        InputSig["Input Signature<br/>(InputSpec/TensorSpec)"]
    end
    
    subgraph "Backend Dispatch"
        BackendCheck{Backend Type}
    end
    
    subgraph "TensorFlow/JAX Path"
        MakeTFSpec["make_tf_tensor_spec()"]
        GetConcreteFn["get_concrete_fn()<br/>onnx.py:209"]
        ExportArchive2["ExportArchive"]
        TF2ONNX["tf2onnx.convert.from_function()"]
        PatchTF2ONNX["patch_tf2onnx()<br/>tf2onnx_lib.py:13"]
    end
    
    subgraph "PyTorch Path"
        ConvertSpec["convert_spec_to_tensor()"]
        SampleInputs["Sample Inputs"]
        TorchDynamo["torch.onnx.export(dynamo=True)"]
        TorchScript["torch.onnx.export(dynamo=False)"]
    end
    
    subgraph "Output"
        ONNXFile[".onnx file"]
    end
    
    Model --> GetSig
    GetSig --> InputSig
    InputSig --> BackendCheck
    
    BackendCheck -->|TF/JAX| MakeTFSpec
    MakeTFSpec --> GetConcreteFn
    GetConcreteFn --> ExportArchive2
    ExportArchive2 --> TF2ONNX
    PatchTF2ONNX --> TF2ONNX
    TF2ONNX --> ONNXFile
    
    BackendCheck -->|PyTorch| ConvertSpec
    ConvertSpec --> SampleInputs
    SampleInputs --> TorchDynamo
    TorchDynamo -->|fallback| TorchScript
    TorchDynamo --> ONNXFile
    TorchScript --> ONNXFile
```

**Sources:** [keras/src/export/onnx.py:14-220]()

### TensorFlow/JAX Export Path

For TensorFlow and JAX backends, ONNX export follows this process:

1. Convert input signature to `tf.TensorSpec` via `make_tf_tensor_spec()`
2. Create concrete function using `get_concrete_fn()`, which internally:
   - Creates an `ExportArchive`
   - Adds endpoint with input signature
   - For JAX, applies `jax2tf_kwargs` with `enable_xla=False` and `native_serialization=False`
3. Apply `patch_tf2onnx()` to ensure NumPy 2.0 compatibility
4. Use `tf2onnx.convert.from_function()` to convert to ONNX

**Sources:** [keras/src/export/onnx.py:88-103](), [keras/src/export/onnx.py:209-220]()

The JAX backend requires specific conversion parameters:

```python
kwargs = {
    "is_static": True,
    "jax2tf_kwargs": {
        "enable_xla": False,
        "native_serialization": False,
    }
}
```

**Sources:** [keras/src/export/onnx.py:181-206]()

### PyTorch Export Path

For PyTorch backend:

1. Convert input signature to sample tensors via `convert_spec_to_tensor()` with `replace_none_number=1`
2. Attempt TorchDynamo-based ONNX exporter (`torch.onnx.export(dynamo=True)`)
3. If TorchDynamo fails, fall back to TorchScript-based exporter
4. Optimize with `onnx_program.optimize()` if available (PyTorch >= 2.6.0)

**Sources:** [keras/src/export/onnx.py:105-170]()

**Limitation**: PyTorch backend does not support dynamic shapes for ONNX export. All `None` dimensions are replaced with `1`.

**Sources:** [keras/src/export/onnx.py:53-56]()

### ONNX Opset Version

The `opset_version` parameter controls which ONNX operator set to use. If not specified, backends use their defaults:

```python
# Specify opset version
onnx.export_onnx(model, filepath, opset_version=17)
```

**Sources:** [keras/src/export/onnx_test.py:256-278]()

### tf2onnx NumPy 2.0 Compatibility Patch

The `patch_tf2onnx()` function modifies `tf2onnx` internals to work with NumPy 2.0, which removed `np.object`. The patch:

- Patches `rewrite_constant_fold()` to handle constant folding operations
- Patches `Node.get_value_attr()` for external tensor storage

**Sources:** [keras/src/export/tf2onnx_lib.py:1-182]()

## LiteRT (TensorFlow Lite) Export

LiteRT (formerly TensorFlow Lite) is optimized for mobile and edge device deployment. The export system handles conversion complexity and supports various model structures.

### LiteRT Export Architecture

```mermaid
graph TB
    subgraph "Export API"
        ExportLiteRT["export_litert()<br/>litert.py:9"]
        LiteRTExporter["LiteRTExporter<br/>litert.py:34"]
    end
    
    subgraph "Input Signature Processing"
        GetInputSig2["get_input_signature()"]
        AnalyzeStruct{Analyze Structure}
        SingleInput["Single Input"]
        FlatList["Flat List"]
        NestedStruct["Nested Structure"]
    end
    
    subgraph "Adapter Creation"
        CreateAdapter["_create_nested_inputs_adapter()<br/>litert.py:137"]
        FlattenPaths["tree.flatten_with_path()"]
        CreateInputLayers["Create Input Layers"]
        PackStructure["tree.pack_sequence_as()"]
        FunctionalModel["Functional Model"]
    end
    
    subgraph "TFLite Conversion"
        ConvertToTFLite["_convert_to_tflite()<br/>litert.py:196"]
        TFLiteConverter2["tf.lite.TFLiteConverter"]
        ApplyKwargs["_apply_converter_kwargs()<br/>litert.py:226"]
    end
    
    subgraph "Output"
        TFLiteFile[".tflite file"]
    end
    
    ExportLiteRT --> LiteRTExporter
    LiteRTExporter --> GetInputSig2
    GetInputSig2 --> AnalyzeStruct
    
    AnalyzeStruct -->|single| SingleInput
    AnalyzeStruct -->|flat list| FlatList
    AnalyzeStruct -->|nested| NestedStruct
    
    SingleInput --> ConvertToTFLite
    FlatList --> ConvertToTFLite
    NestedStruct --> CreateAdapter
    
    CreateAdapter --> FlattenPaths
    FlattenPaths --> CreateInputLayers
    CreateInputLayers --> PackStructure
    PackStructure --> FunctionalModel
    FunctionalModel --> ConvertToTFLite
    
    ConvertToTFLite --> TFLiteConverter2
    TFLiteConverter2 --> ApplyKwargs
    ApplyKwargs --> TFLiteFile
```

**Sources:** [keras/src/export/litert.py:1-249]()

### Input Structure Handling

LiteRT export handles three input structure types:

| Structure Type | Example | Handling |
|---------------|---------|----------|
| Single input | `InputSpec(shape=(None, 10))` | Direct conversion |
| Flat list | `[InputSpec(...), InputSpec(...)]` | Direct conversion |
| Nested structure | `{"x": InputSpec(...), "y": InputSpec(...)}` | Creates adapter model |

**Sources:** [keras/src/export/litert.py:76-110]()

For nested structures (dictionaries or nested lists), the system creates an adapter model:

1. Flatten the nested structure with `tree.flatten_with_path()` to get paths and specs
2. Create `Input` layers for each flattened input
3. Reconstruct nested structure with `tree.pack_sequence_as()`
4. Pass reconstructed structure to original model
5. Build `Functional` model with flat inputs and original model's outputs

**Sources:** [keras/src/export/litert.py:137-194]()

### TFLite Conversion

The conversion process:

1. Create `tf.lite.TFLiteConverter.from_keras_model(model)`
2. Set `target_spec.supported_ops` to include both TFLite builtins and TensorFlow ops
3. Enable resource variables: `experimental_enable_resource_variables = True`
4. Apply additional kwargs (optimizations, quantization settings)
5. Call `converter.convert()` to generate TFLite model bytes

**Sources:** [keras/src/export/litert.py:196-224]()

### Optimization Options

The `**kwargs` parameter accepts TFLite converter options:

```python
# Example: Apply quantization
model.export(
    filepath,
    format="litert",
    optimizations=[tensorflow.lite.Optimize.DEFAULT]
)

# Example: Optimize for size
model.export(
    filepath,
    format="litert",
    optimizations=[tensorflow.lite.Optimize.OPTIMIZE_FOR_SIZE]
)
```

**Sources:** [keras/src/export/litert_test.py:458-520]()

### Batch Size Handling

LiteRT models are exported with batch dimension `None` by default (dynamic batching). The interpreter can resize inputs at runtime:

```python
interpreter = LiteRTInterpreter(model_path)
interpreter.allocate_tensors()

# Resize for different batch size
input_details = interpreter.get_input_details()
interpreter.resize_tensor_input(input_details[0]["index"], new_shape)
interpreter.allocate_tensors()
```

**Sources:** [keras/src/export/litert_test.py:305-322]()

## OpenVINO Export

OpenVINO is Intel's toolkit for optimizing models for deployment on Intel hardware (CPUs, GPUs, VPUs). Export produces two files: `.xml` (model structure) and `.bin` (weights).

### OpenVINO Export Flow by Backend

```mermaid
graph TB
    subgraph "Export Entry Point"
        ExportOV["export_openvino()<br/>openvino.py:13"]
        CheckFilepath{".xml extension?"}
    end
    
    subgraph "Backend Routing"
        BackendCheck2{Backend Type}
    end
    
    subgraph "OpenVINO Backend Path"
        ParameterizeInputs["parameterize_inputs()"]
        CreateParams["Create ov.parameter nodes"]
        ModelCall["model(*params)"]
        CreateResults["Create ov.result nodes"]
        OVModel["ov.Model(results, parameters)"]
        SetDynamicShape["Set PartialShape with dynamic dims"]
    end
    
    subgraph "TF/JAX Backend Path"
        MakeTFSpec2["make_tf_tensor_spec()"]
        GetConcreteFn2["get_concrete_fn()"]
        OVConvertTF["ov.convert_model(concrete_fn)"]
        SetNames["set_names()"]
    end
    
    subgraph "PyTorch Backend Path"
        ConvertSpec2["convert_spec_to_tensor()"]
        TorchJIT["torch.jit.trace()"]
        OVConvertTorch["ov.convert_model(traced)"]
        SetNames2["set_names()"]
    end
    
    subgraph "Output Files"
        XMLFile[".xml<br/>(model structure)"]
        BINFile[".bin<br/>(weights)"]
    end
    
    ExportOV --> CheckFilepath
    CheckFilepath -->|yes| BackendCheck2
    BackendCheck2 -->|openvino| ParameterizeInputs
    BackendCheck2 -->|tf/jax| MakeTFSpec2
    BackendCheck2 -->|torch| ConvertSpec2
    
    ParameterizeInputs --> CreateParams
    CreateParams --> ModelCall
    ModelCall --> CreateResults
    CreateResults --> OVModel
    OVModel --> SetDynamicShape
    
    MakeTFSpec2 --> GetConcreteFn2
    GetConcreteFn2 --> OVConvertTF
    OVConvertTF --> SetNames
    
    ConvertSpec2 --> TorchJIT
    TorchJIT --> OVConvertTorch
    OVConvertTorch --> SetNames2
    
    SetDynamicShape --> XMLFile
    SetNames --> XMLFile
    SetNames2 --> XMLFile
    XMLFile --> BINFile
```

**Sources:** [keras/src/export/openvino.py:13-205]()

### OpenVINO Backend Direct Export

When using the OpenVINO backend, export creates OpenVINO IR directly:

1. **Parameterize inputs**: Convert input specs to OpenVINO `parameter` nodes via `parameterize_inputs()`
2. **Build model graph**: Call model with parameters to build computation graph
3. **Create results**: Wrap outputs in `ov.result` nodes
4. **Create OpenVINO Model**: `ov.Model(results, parameters)`
5. **Set dynamic shapes**: Apply `PartialShape` with dynamic dimensions from original input signature

**Sources:** [keras/src/export/openvino.py:68-111]()

The `parameterize_inputs()` function recursively handles nested structures:

```python
def parameterize_inputs(inputs, prefix=""):
    if isinstance(inputs, (list, tuple)):
        return [parameterize_inputs(e, f"{prefix}{i}") for i, e in enumerate(inputs)]
    elif isinstance(inputs, dict):
        return {k: parameterize_inputs(v, k) for k, v in inputs.items()}
    elif isinstance(inputs, OpenVINOKerasTensor):
        param = ov_opset.parameter(shape=ov_shape, dtype=ov_type)
        param.set_friendly_name(prefix)
        return OpenVINOKerasTensor(param.output(0))
```

**Sources:** [keras/src/export/openvino.py:71-86]()

### TensorFlow/JAX Backend Export

For TensorFlow and JAX backends:

1. Convert input signature to `tf.TensorSpec`
2. Create concrete function via `get_concrete_fn()`
3. Use `ov.convert_model(concrete_fn)` to convert TensorFlow graph to OpenVINO IR
4. Apply input names via `set_names()`

**Sources:** [keras/src/export/openvino.py:113-117]()

### PyTorch Backend Export

For PyTorch backend:

1. Convert specs to sample tensors with `convert_spec_to_tensor(replace_none_number=1)`
2. Trace model with `torch.jit.trace(model, sample_inputs)`
3. Convert traced model with `ov.convert_model(traced)`
4. Apply input names via `set_names()`

**Sources:** [keras/src/export/openvino.py:118-132]()

### Name Preservation

The `set_names()` and `collect_names()` functions ensure that input tensor names from the original signature are preserved in the OpenVINO model:

```python
def collect_names(structure):
    if isinstance(structure, dict):
        for k, v in structure.items():
            yield k
    elif isinstance(structure, (list, tuple)):
        for v in structure:
            yield from collect_names(v)
    else:
        yield structure.name if hasattr(structure, "name") else "input"
```

**Sources:** [keras/src/export/openvino.py:145-166]()

## Common Export Patterns

### Multi-Format Export Workflow

```mermaid
graph LR
    Train["Train Model<br/>(any backend)"]
    
    subgraph "Export Artifacts"
        SavedModel2["SavedModel<br/>TF Serving"]
        ONNX2["ONNX<br/>Cross-platform"]
        LiteRT2["LiteRT<br/>Mobile/Edge"]
        OpenVINO2["OpenVINO<br/>Intel HW"]
    end
    
    subgraph "Deployment Targets"
        TFServing2["TensorFlow Serving"]
        ONNXRuntime2["ONNX Runtime"]
        TFLiteRuntime2["TFLite Runtime"]
        OVRuntime2["OpenVINO Runtime"]
    end
    
    Train --> SavedModel2
    Train --> ONNX2
    Train --> LiteRT2
    Train --> OpenVINO2
    
    SavedModel2 --> TFServing2
    ONNX2 --> ONNXRuntime2
    LiteRT2 --> TFLiteRuntime2
    OpenVINO2 --> OVRuntime2
```

A single trained model can be exported to multiple formats for different deployment scenarios:

```python
# Train model
model = keras.Sequential([...])
model.compile(...)
model.fit(x, y)

# Export to multiple formats
model.export("serving/model", format="saved_model")       # TF Serving
model.export("inference/model.onnx", format="onnx")       # ONNX Runtime
model.export("mobile/model.tflite", format="litert")      # Mobile devices
model.export("intel/model.xml", format="openvino")        # Intel hardware
```

**Sources:** [keras/src/export/saved_model.py:1-10](), [keras/src/export/__init__.py:1-8]()

### Input Signature Specifications

Input signatures can be specified in multiple formats:

| Format | Example | Use Case |
|--------|---------|----------|
| `keras.InputSpec` | `InputSpec(shape=(None, 224, 224, 3), dtype="float32")` | Recommended for Keras |
| `tf.TensorSpec` | `tf.TensorSpec((None, 224, 224, 3), dtype=tf.float32)` | TensorFlow integration |
| `backend.KerasTensor` | `backend.KerasTensor((None, 224, 224, 3), "float32")` | Backend-agnostic |
| Backend tensor | Actual tensor from model input | Direct from model |

**Sources:** [keras/src/export/export_utils.py:82-102]()

### Structured Input Models

Models with structured inputs (multiple inputs, dictionary inputs) are supported:

```python
# Dictionary inputs
model = keras.Model(inputs={"x": input1, "y": input2}, outputs=output)
model.export(
    filepath,
    format="onnx",
    input_signature=[{
        "x": keras.InputSpec(shape=(None, 10), dtype="float32"),
        "y": keras.InputSpec(shape=(None, 5), dtype="float32"),
    }]
)

# Multiple positional inputs
class MultiInputModel(keras.Model):
    def call(self, x, y):
        return x + y

model = MultiInputModel()
model.export(
    filepath,
    input_signature=[
        keras.InputSpec(shape=(None, 10), dtype="float32"),
        keras.InputSpec(shape=(None, 10), dtype="float32"),
    ]
)
```

**Sources:** [keras/src/export/saved_model_test.py:182-243](), [keras/src/export/onnx_test.py:129-177]()

### Backend Compatibility Matrix

| Format | TensorFlow | JAX | PyTorch | OpenVINO | NumPy |
|--------|-----------|-----|---------|----------|-------|
| SavedModel | ✓ | ✓ | ✓ | ✗ | ✗ |
| ONNX | ✓ | ✓ | ✓ | ✗ | ✗ |
| LiteRT | ✓ | ✗ | ✗ | ✗ | ✗ |
| OpenVINO | ✓ | ✓ | ✓ | ✓ | ✗ |

**Notes:**
- PyTorch backend does not support dynamic shapes in ONNX export
- JAX backend requires specific `jax2tf_kwargs` for ONNX and OpenVINO export
- LiteRT export only available with TensorFlow backend

**Sources:** [keras/src/export/onnx.py:46-47](), [keras/src/export/litert.py:1-32](), [keras/src/export/saved_model.py:110-114]()

### Testing and Validation

Export functionality is extensively tested across backends:

| Test File | Coverage |
|-----------|----------|
| `saved_model_test.py` | ExportArchive API, endpoints, input structures, JAX kwargs |
| `onnx_test.py` | ONNX export, opset versions, input names, multi-input models |
| `litert_test.py` | LiteRT conversion, optimization, multi-input/output, batch resizing |
| `openvino_test.py` | OpenVINO IR generation, input structures, multi-backend support |

**Sources:** [keras/src/export/saved_model_test.py:1-750](), [keras/src/export/onnx_test.py:1-307](), [keras/src/export/litert_test.py:1-550](), [keras/src/export/openvino_test.py:1-250]()

---

