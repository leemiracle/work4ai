<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · extra page TensorRT Operator Converters · fetched 2026-11-19 -->

# TensorRT Operator Converters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddle/fluid/inference/tensorrt/plugin/pool3d_op_plugin.cu](paddle/fluid/inference/tensorrt/plugin/pool3d_op_plugin.cu)
- [paddle/fluid/inference/tensorrt/plugin/pool3d_op_plugin.h](paddle/fluid/inference/tensorrt/plugin/pool3d_op_plugin.h)
- [paddle/fluid/pir/transforms/tensorrt/trt_op_marker_pass.cc](paddle/fluid/pir/transforms/tensorrt/trt_op_marker_pass.cc)
- [python/paddle/tensorrt/__init__.py](python/paddle/tensorrt/__init__.py)
- [python/paddle/tensorrt/converter.py](python/paddle/tensorrt/converter.py)
- [python/paddle/tensorrt/converter_utils.py](python/paddle/tensorrt/converter_utils.py)
- [python/paddle/tensorrt/export.py](python/paddle/tensorrt/export.py)
- [python/paddle/tensorrt/impls/activation.py](python/paddle/tensorrt/impls/activation.py)
- [python/paddle/tensorrt/impls/common.py](python/paddle/tensorrt/impls/common.py)
- [python/paddle/tensorrt/impls/conv.py](python/paddle/tensorrt/impls/conv.py)
- [python/paddle/tensorrt/impls/creation.py](python/paddle/tensorrt/impls/creation.py)
- [python/paddle/tensorrt/impls/linalg.py](python/paddle/tensorrt/impls/linalg.py)
- [python/paddle/tensorrt/impls/manipulation.py](python/paddle/tensorrt/impls/manipulation.py)
- [python/paddle/tensorrt/impls/math.py](python/paddle/tensorrt/impls/math.py)
- [python/paddle/tensorrt/impls/norm.py](python/paddle/tensorrt/impls/norm.py)
- [python/paddle/tensorrt/impls/ops.py](python/paddle/tensorrt/impls/ops.py)
- [python/paddle/tensorrt/impls/others.py](python/paddle/tensorrt/impls/others.py)
- [python/paddle/tensorrt/impls/pooling.py](python/paddle/tensorrt/impls/pooling.py)
- [python/paddle/tensorrt/impls/search.py](python/paddle/tensorrt/impls/search.py)
- [python/paddle/tensorrt/util.py](python/paddle/tensorrt/util.py)
- [test/tensorrt/CMakeLists.txt](test/tensorrt/CMakeLists.txt)
- [test/tensorrt/get_program.py](test/tensorrt/get_program.py)
- [test/tensorrt/tensorrt_test_base.py](test/tensorrt/tensorrt_test_base.py)
- [test/tensorrt/test_converter_activation.py](test/tensorrt/test_converter_activation.py)
- [test/tensorrt/test_converter_attribute.py](test/tensorrt/test_converter_attribute.py)
- [test/tensorrt/test_converter_common.py](test/tensorrt/test_converter_common.py)
- [test/tensorrt/test_converter_conv.py](test/tensorrt/test_converter_conv.py)
- [test/tensorrt/test_converter_creation.py](test/tensorrt/test_converter_creation.py)
- [test/tensorrt/test_converter_input.py](test/tensorrt/test_converter_input.py)
- [test/tensorrt/test_converter_manipulation.py](test/tensorrt/test_converter_manipulation.py)
- [test/tensorrt/test_converter_math.py](test/tensorrt/test_converter_math.py)
- [test/tensorrt/test_converter_model_bert.py](test/tensorrt/test_converter_model_bert.py)
- [test/tensorrt/test_converter_model_dummy.py](test/tensorrt/test_converter_model_dummy.py)
- [test/tensorrt/test_converter_model_resnet50.py](test/tensorrt/test_converter_model_resnet50.py)
- [test/tensorrt/test_converter_norm.py](test/tensorrt/test_converter_norm.py)
- [test/tensorrt/test_converter_ops.py](test/tensorrt/test_converter_ops.py)
- [test/tensorrt/test_converter_others.py](test/tensorrt/test_converter_others.py)
- [test/tensorrt/test_converter_pooling.py](test/tensorrt/test_converter_pooling.py)
- [test/tensorrt/test_converter_search.py](test/tensorrt/test_converter_search.py)
- [test/tensorrt/test_export.py](test/tensorrt/test_export.py)

</details>



## Purpose and Scope

This document describes the operator converter system that translates PaddlePaddle operations to TensorRT layers. Each converter is responsible for mapping a specific PaddlePaddle operation (e.g., `pd_op.matmul`, `pd_op.conv2d`) to equivalent TensorRT layer(s) with appropriate configuration. The converters handle type conversions, dynamic shapes, precision modes, and attribute mappings.

For information about TensorRT subgraph extraction and partitioning, see [TensorRT Subgraph Extraction](#6.3.1). For the overall TensorRT integration architecture, see [TensorRT Integration](#6.3).

## Converter Architecture

The conversion system follows a registry-based pattern where each converter function is registered for specific PaddlePaddle operation names and TensorRT version constraints. The `PaddleToTensorRTConverter` orchestrates the conversion process by iterating through operations in a PIR program and dispatching to the appropriate converter.

### Conversion Flow

```mermaid
graph TB
    Program["pir::Program<br/>(PIR Operations)"]
    Converter["PaddleToTensorRTConverter"]
    Registry["converter_registry"]
    
    Program --> Converter
    Converter --> ConvertMethod["convert(network, paddle_op, inputs)"]
    ConvertMethod --> Registry
    Registry --> GetConverter["get(op_name, trt_version)"]
    GetConverter --> ConverterFunc["Converter Function"]
    
    ConverterFunc --> CreateLayer["Create TensorRT Layer(s)"]
    CreateLayer --> SetAttrs["Set Layer Attributes"]
    SetAttrs --> MapIO["Map Inputs/Outputs"]
    MapIO --> TRTLayer["trt.ITensor"]
    
    TRTLayer --> Network["trt.INetworkDefinition"]
    
    subgraph "Converter Function Details"
        ConverterFunc
        CreateLayer
        SetAttrs
        MapIO
    end
    
    subgraph "Input Processing"
        GetInputs["inputs: list[trt.ITensor | trt.Weights]"]
        GetAttrs["paddle_op.attrs()"]
        GetInputs --> ConverterFunc
        GetAttrs --> ConverterFunc
    end
```

**Diagram: PaddlePaddle Operation to TensorRT Layer Conversion Flow**

Sources: [python/paddle/tensorrt/converter.py:597-612]()

### Main Converter Class

The `PaddleToTensorRTConverter` class manages the conversion process:

```mermaid
graph LR
    Init["__init__(paddle_program, scope, trt_config)"]
    FindIO["find_graph_inputs_outputs(group_op)"]
    ConvertSubgraph["convert_subgraph_to_trt(program, group_op)"]
    Convert["convert(network, paddle_op, inputs)"]
    
    Init --> Setup["Setup:<br/>- scope<br/>- constant_manager<br/>- refit_manager<br/>- input_info"]
    
    ConvertSubgraph --> CreateNetwork["builder.create_network()"]
    CreateNetwork --> ProcessInputs["Process Inputs:<br/>- Parameters → trt.Weights<br/>- Constants → trt.Constant<br/>- Data → network.add_input()"]
    ProcessInputs --> ConvertOps["For each operation:<br/>call convert()"]
    ConvertOps --> SetProfile["Set Optimization Profile:<br/>min/opt/max shapes"]
    SetProfile --> BuildEngine["builder.build_serialized_network()"]
    
    Convert --> LookupConverter["converter_registry.get(op_name, trt_version)"]
    LookupConverter --> CallConverter["converter_func(network, paddle_op, inputs)"]
```

**Diagram: PaddleToTensorRTConverter Class Structure**

Sources: [python/paddle/tensorrt/converter.py:72-93](), [python/paddle/tensorrt/converter.py:131-595](), [python/paddle/tensorrt/converter.py:597-612]()

## Converter Registration System

Converters are registered using the `@converter_registry.register()` decorator, which associates a converter function with an operation name and optional TensorRT version constraint.

### Registration Pattern

```mermaid
graph TB
    Decorator["@converter_registry.register()"]
    OpName["op_name: str<br/>(e.g., 'pd_op.matmul')"]
    Version["trt_version: str<br/>(e.g., 'trt_version_ge=8.0')"]
    
    Decorator --> OpName
    Decorator --> Version
    Decorator --> ConverterFunc["def converter_function(network, paddle_op, inputs)"]
    
    ConverterFunc --> Registry["Stored in converter_registry"]
    
    Registry --> Lookup["Runtime Lookup:<br/>get(op_name, current_trt_version)"]
    Lookup --> Execute["Execute converter function"]
    
    subgraph "Converter Function Signature"
        Network["network: trt.INetworkDefinition"]
        PaddleOp["paddle_op: pir.Operation"]
        Inputs["inputs: list[trt.ITensor | trt.Weights]"]
        Returns["returns: trt.ITensor | tuple[trt.ITensor]"]
        
        Network --> ConverterFunc
        PaddleOp --> ConverterFunc
        Inputs --> ConverterFunc
        ConverterFunc --> Returns
    end
```

**Diagram: Converter Registration and Dispatch Mechanism**

Sources: [python/paddle/tensorrt/impls/activation.py:41-49](), [python/paddle/tensorrt/impls/math.py:43-48]()

### Version-Specific Registration

Converters can specify minimum TensorRT version requirements:

| Version String | Meaning | Example |
|----------------|---------|---------|
| `"trt_version_ge=8.0"` | TensorRT >= 8.0 | Basic operations |
| `"trt_version_ge=8.2"` | TensorRT >= 8.2 | Advanced features |
| `"trt_version_ge=8.6"` | TensorRT >= 8.6 | LayerNorm plugin |
| `"trt_version_ge=10.0"` | TensorRT >= 10.0 | INT64 support |

Sources: [python/paddle/tensorrt/converter.py:597-607]()

## Converter Implementation Patterns

### Basic Converter Pattern

A typical converter follows this structure:

1. Extract inputs from the `inputs` list
2. Extract attributes from `paddle_op.attrs()`
3. Create TensorRT layer(s) using `network.add_*()` methods
4. Set layer attributes
5. Set layer name using `set_layer_name(layer, paddle_op)`
6. Return output tensor(s)

**Example - ReLU Activation:**

```mermaid
graph LR
    Input["inputs[0]: trt.ITensor"]
    Attrs["paddle_op.attrs() (none for ReLU)"]
    
    Input --> AddLayer["network.add_activation(inputs[0], trt.ActivationType.RELU)"]
    AddLayer --> SetName["set_layer_name(layer, paddle_op)"]
    SetName --> Output["layer.get_output(0)"]
```

Sources: [python/paddle/tensorrt/impls/activation.py:41-49]()

### Elementwise Operation Pattern

Elementwise operations require broadcasting and type handling:

```mermaid
graph TB
    Input1["inputs[0]: trt.ITensor | trt.Weights"]
    Input2["inputs[1]: trt.ITensor | trt.Weights"]
    
    Input1 --> CheckType1["Convert trt.Weights to trt.ITensor if needed"]
    Input2 --> CheckType2["Convert trt.Weights to trt.ITensor if needed"]
    
    CheckType1 --> Broadcast["broadcast(network, input1, input2, ...)"]
    CheckType2 --> Broadcast
    
    Broadcast --> AddElementwise["network.add_elementwise(lhs, rhs, op_type)"]
    AddElementwise --> SetName["set_layer_name(layer, paddle_op)"]
    SetName --> Precision["support_fp32_mix_precision(op_name, layer)"]
    Precision --> Output["layer.get_output(0)"]
```

Sources: [python/paddle/tensorrt/converter_utils.py:152-179](), [python/paddle/tensorrt/impls/math.py:43-48]()

### Shape-Dependent Operation Pattern

Operations involving dynamic shapes use shape tensors:

```mermaid
graph TB
    Input["inputs[0]: trt.ITensor"]
    
    Input --> GetShape["trt_shape(network, input)"]
    GetShape --> ShapeTensor["shape_tensor: trt.ITensor (1D)"]
    
    ShapeTensor --> Extract["get_shape_tensor_element(network, shape_tensor, index)"]
    Extract --> Element["element_tensor: trt.ITensor (scalar)"]
    
    Element --> Compute["Perform shape computations:<br/>- trt_sum()<br/>- trt_prod()<br/>- trt_concat()"]
    Compute --> NewShape["new_shape_tensor: trt.ITensor"]
    
    NewShape --> Reshape["shuffle_layer.set_input(1, new_shape_tensor)"]
    Reshape --> Output["shuffle_layer.get_output(0)"]
```

Sources: [python/paddle/tensorrt/converter_utils.py:311-330](), [python/paddle/tensorrt/impls/manipulation.py:50-84]()

## Operator Converter Categories

Converters are organized by operation category into separate implementation files:

### Category Organization

```mermaid
graph TB
    ImplsRoot["python/paddle/tensorrt/impls/"]
    
    ImplsRoot --> Activation["activation.py<br/>Activation Functions"]
    ImplsRoot --> Math["math.py<br/>Mathematical Operations"]
    ImplsRoot --> Manipulation["manipulation.py<br/>Tensor Manipulation"]
    ImplsRoot --> Creation["creation.py<br/>Tensor Creation"]
    ImplsRoot --> Conv["conv.py<br/>Convolution Operations"]
    ImplsRoot --> Norm["norm.py<br/>Normalization Layers"]
    ImplsRoot --> Pooling["pooling.py<br/>Pooling Operations"]
    ImplsRoot --> Linalg["linalg.py<br/>Linear Algebra"]
    ImplsRoot --> Search["search.py<br/>Search Operations"]
    ImplsRoot --> Logic["logic.py<br/>Logical Operations"]
    ImplsRoot --> Common["common.py<br/>Common Operations"]
    ImplsRoot --> Others["others.py<br/>Miscellaneous"]
    
    Activation --> ActOps["- relu, relu6<br/>- tanh, sigmoid<br/>- gelu, silu, swish<br/>- elu, selu, celu<br/>- leaky_relu, prelu<br/>- softmax, logsigmoid<br/>- hardsigmoid, hardswish"]
    
    Math --> MathOps["- add, subtract, multiply, divide<br/>- pow, remainder<br/>- max, min, sum, mean<br/>- any, all<br/>- clip, scale<br/>- cumsum"]
    
    Manipulation --> ManipOps["- reshape, flatten<br/>- concat, split<br/>- squeeze, unsqueeze<br/>- expand, expand_as<br/>- slice, gather, gather_nd<br/>- transpose, cast"]
    
    Creation --> CreateOps["- full, full_int_array<br/>- assign, assign_value<br/>- arange, meshgrid<br/>- linspace"]
```

**Diagram: Operator Converter Categories and Files**

Sources: [python/paddle/tensorrt/converter.py:29-46]()

### Activation Converters

| Operation | TensorRT Layer Type | Special Handling |
|-----------|-------------------|------------------|
| `pd_op.relu` | `trt.ActivationType.RELU` | None |
| `pd_op.relu6` | `trt.ActivationType.CLIP` | alpha=0.0, beta=6.0 |
| `pd_op.gelu` | Composition | Approximate or exact formula |
| `pd_op.softmax` | `network.add_softmax()` | Axis handling, 0/1-dim support |
| `pd_op.prelu` | `network.add_parametric_relu()` | Weight tensor reshaping |

Sources: [python/paddle/tensorrt/impls/activation.py:32-49](), [python/paddle/tensorrt/impls/activation.py:67-73](), [python/paddle/tensorrt/impls/activation.py:129-261](), [python/paddle/tensorrt/impls/activation.py:76-126](), [python/paddle/tensorrt/impls/activation.py:489-556]()

### Mathematical Converters

| Operation | Implementation | Notes |
|-----------|---------------|-------|
| `pd_op.add` | `trt.ElementWiseOperation.SUM` | Broadcasting handled |
| `pd_op.multiply` | `trt.ElementWiseOperation.PROD` | Broadcasting handled |
| `pd_op.divide` | `trt.ElementWiseOperation.DIV` | Broadcasting handled |
| `pd_op.max` | `trt.ReduceOperation.MAX` | Reduction operation |
| `pd_op.clip` | Composition | Min and max operations |

Sources: [python/paddle/tensorrt/impls/math.py:43-48](), [python/paddle/tensorrt/impls/math.py:195-199](), [python/paddle/tensorrt/impls/math.py:181-185](), [python/paddle/tensorrt/impls/math.py:155-178](), [python/paddle/tensorrt/impls/math.py:202-257]()

### Manipulation Converters

| Operation | Implementation | Key Features |
|-----------|---------------|--------------|
| `pd_op.reshape` | `network.add_shuffle()` | Dynamic shape support via shape tensor |
| `pd_op.concat` | `network.add_concatenation()` | Multiple inputs, axis handling |
| `pd_op.slice` | `network.add_slice()` | Start/end/stride tensors for dynamic |
| `pd_op.gather` | `network.add_gather()` | Index tensor support |
| `pd_op.transpose` | `network.add_shuffle()` | Permutation validation |

Sources: [python/paddle/tensorrt/impls/manipulation.py:50-84](), [python/paddle/tensorrt/impls/manipulation.py:202-215](), [python/paddle/tensorrt/impls/manipulation.py:437-623](), [python/paddle/tensorrt/impls/manipulation.py:87-101](), [python/paddle/tensorrt/impls/manipulation.py:820-916]()

### Convolution Converters

Convolution operations are handled by specialized converter functions that support various configurations:

```mermaid
graph TB
    ConvInput["Input Tensor + Filter Weights"]
    
    ConvInput --> ExtractParams["Extract Parameters:<br/>- kernel_shape<br/>- strides<br/>- paddings<br/>- dilations<br/>- groups"]
    
    ExtractParams --> CheckType{"Conv Type?"}
    
    CheckType --> Conv2D["pd_op.conv2d<br/>network.add_convolution_nd()"]
    CheckType --> Conv3D["pd_op.conv3d<br/>network.add_convolution_nd()"]
    CheckType --> ConvTranspose["pd_op.conv2d_transpose<br/>network.add_deconvolution_nd()"]
    CheckType --> DepthwiseConv["pd_op.depthwise_conv2d<br/>network.add_convolution_nd()<br/>with groups"]
    
    Conv2D --> SetAttrs["Set Attributes:<br/>- stride_nd<br/>- pre_padding<br/>- post_padding<br/>- dilation_nd<br/>- num_groups"]
    Conv3D --> SetAttrs
    ConvTranspose --> SetAttrs
    DepthwiseConv --> SetAttrs
    
    SetAttrs --> Refit{"Refit Mode?"}
    Refit -->|Yes| RecordMapping["refit_manager.set_mapping()"]
    Refit -->|No| Output["Output Tensor"]
    RecordMapping --> Output
```

**Diagram: Convolution Converter Flow**

Sources: [python/paddle/tensorrt/converter_utils.py:590-743](), [python/paddle/tensorrt/converter_utils.py:745-802]()

### Normalization Converters

| Operation | Implementation | TensorRT Version |
|-----------|---------------|------------------|
| `pd_op.layer_norm` | Plugin-based | >= 8.6 |
| `pd_op.batch_norm` | `network.add_normalization()` | >= 8.5 |
| `pd_op.group_norm` | Plugin-based | >= 8.0 |

Sources: [python/paddle/tensorrt/impls/norm.py:47-146](), [python/paddle/tensorrt/impls/norm.py:149-220](), [python/paddle/tensorrt/impls/norm.py:223-272]()

## Utility Functions for Conversion

The `converter_utils.py` module provides reusable functions for common conversion tasks:

### Shape Manipulation Utilities

| Function | Purpose | Usage |
|----------|---------|-------|
| `trt_shape(network, input)` | Get shape of tensor | Returns 1D shape tensor, handles TRT10 int64→int32 cast |
| `trt_reshape(network, input, new_shape, is_shape_tensor)` | Reshape tensor | Supports both static and dynamic shapes |
| `trt_concat(network, inputs, axis)` | Concatenate tensors | Used for building shape tensors |
| `trt_expand(network, input, rank, shape_tensor, shape_rank)` | Broadcast tensor | Expands to target shape |
| `get_shape_tensor_element(network, x, index)` | Extract shape element | Gets specific dimension value |
| `resize_to_1d(network, shape_tensor)` | Flatten shape tensor | Ensures 1D shape for TRT APIs |

Sources: [python/paddle/tensorrt/converter_utils.py:311-330](), [python/paddle/tensorrt/converter_utils.py:333-344](), [python/paddle/tensorrt/converter_utils.py:295-300](), [python/paddle/tensorrt/converter_utils.py:224-291](), [python/paddle/tensorrt/converter_utils.py:364-376](), [python/paddle/tensorrt/converter_utils.py:348-360]()

### Elementwise Operation Utilities

| Function | Purpose |
|----------|---------|
| `trt_sum(network, a, b)` | Element-wise addition |
| `trt_sub(network, a, b)` | Element-wise subtraction |
| `trt_prod(network, a, b)` | Element-wise multiplication |
| `trt_div(network, a, b)` | Element-wise division |
| `trt_max(network, a, b)` | Element-wise maximum |
| `trt_min(network, a, b)` | Element-wise minimum |
| `trt_pow(network, a, b)` | Element-wise power |
| `trt_equal(network, a, b)` | Element-wise equality |
| `broadcast(network, a, b, ...)` | Broadcast tensors to same rank |

Sources: [python/paddle/tensorrt/converter_utils.py:385-447]()

### Layer Configuration Utilities

| Function | Purpose |
|----------|---------|
| `set_layer_name(layer, paddle_op)` | Set TRT layer name from PaddleOp |
| `add_1D_constant_layer(network, data, dtype, is_scalar)` | Create constant tensor |
| `add_constant_layer(network, data, shape, dtype)` | Create ND constant tensor |
| `fill_constant_layer(network, shape_tensor, rank, data, dtype)` | Create constant with dynamic shape |
| `cast_tensor(network, input_tensor, dtype)` | Type conversion |
| `weight_to_tensor(network, value, trt_input, op_name)` | Convert trt.Weights to trt.ITensor |

Sources: [python/paddle/tensorrt/converter_utils.py:804-836](), [python/paddle/tensorrt/converter_utils.py:183-192](), [python/paddle/tensorrt/converter_utils.py:196-201](), [python/paddle/tensorrt/converter_utils.py:205-221](), [python/paddle/tensorrt/converter_utils.py:449-453](), [python/paddle/tensorrt/util.py:302-325]()

## Type and Precision Handling

### Data Type Mapping

The converter system maps PaddlePaddle data types to TensorRT data types:

```mermaid
graph LR
    PDTypes["PaddlePaddle Types"]
    TRTTypes["TensorRT Types"]
    
    PDTypes --> FLOAT32["FLOAT32"]
    PDTypes --> FLOAT16["FLOAT16"]
    PDTypes --> INT32["INT32"]
    PDTypes --> INT64["INT64"]
    PDTypes --> INT8["INT8"]
    PDTypes --> BOOL["BOOL"]
    
    FLOAT32 --> TRT_FP32["trt.float32"]
    FLOAT16 --> TRT_FP16["trt.float16"]
    INT32 --> TRT_INT32["trt.int32"]
    INT64 --> TRT_INT64{"TRT >= 10.0 ?"}
    INT8 --> TRT_INT8["trt.int8"]
    BOOL --> TRT_BOOL["trt.bool"]
    
    TRT_INT64 -->|Yes| INT64_Native["trt.int64"]
    TRT_INT64 -->|No| INT64_Compat["trt.int32 (fallback)"]
    
    TRT_FP32 --> TRTTypes
    TRT_FP16 --> TRTTypes
    TRT_INT32 --> TRTTypes
    INT64_Native --> TRTTypes
    INT64_Compat --> TRTTypes
    TRT_INT8 --> TRTTypes
    TRT_BOOL --> TRTTypes
```

**Diagram: Data Type Mapping Between PaddlePaddle and TensorRT**

Sources: [python/paddle/tensorrt/util.py:44-61]()

### Precision Mode Support

The converter system supports multiple precision modes configured via `TensorRTConfig`:

| Precision Mode | TensorRT Flag | Notes |
|----------------|---------------|-------|
| `FP32` | Default | Full 32-bit precision |
| `FP16` | `trt.BuilderFlag.FP16` | Half precision, hardware check |
| `BF16` | `trt.BuilderFlag.BF16` | Brain float16, TRT >= 9.0 |
| `INT8` | `trt.BuilderFlag.INT8` | 8-bit quantization |

**Mixed Precision Operations:**

Some operations can be forced to run in FP32 even when the global precision mode is FP16/INT8. This is controlled through:
- `TensorRTConfig.ops_run_float` - List of operations to run in FP32
- `support_fp32_mix_precision(op_name, layer)` - Utility function that checks and applies FP32 constraint

Sources: [python/paddle/tensorrt/converter.py:475-510](), [python/paddle/tensorrt/util.py:243-266]()

### Cast Converter

The cast operation converter handles type conversions between PaddlePaddle and TensorRT types:

| PaddlePaddle dtype | TensorRT dtype | Special Handling |
|-------------------|----------------|------------------|
| `1` (bool) | `trt.bool` | Direct mapping |
| `7` (int32) | `trt.int32` | Direct mapping |
| `9` (int64) | `trt.int32` | Compatibility cast |
| `10` (float32) | `trt.float32` | Direct mapping |
| `11` (float64) | `trt.float32` | Downcast |
| `15` (float16) | `trt.float16` | Direct mapping |

Sources: [python/paddle/tensorrt/impls/manipulation.py:408-434]()

## Dynamic Shape Support

The converter system fully supports dynamic shapes where tensor dimensions can vary at runtime. This is essential for batch size variations and variable-length inputs.

### Shape Tensor Operations

Dynamic shapes are handled through shape tensors (1D int32 tensors containing dimension values):

```mermaid
graph TB
    DynamicInput["Dynamic Input Tensor<br/>shape: [-1, 3, -1, -1]"]
    
    DynamicInput --> ShapeLayer["network.add_shape(input)"]
    ShapeLayer --> ShapeTensor["shape_tensor<br/>[batch, 3, height, width]"]
    
    ShapeTensor --> Extract["Extract Dimensions:<br/>get_shape_tensor_element()"]
    Extract --> Dim0["batch_dim"]
    Extract --> Dim2["height_dim"]
    Extract --> Dim3["width_dim"]
    
    Dim0 --> Compute["Compute New Shape:<br/>- trt_sum()<br/>- trt_prod()<br/>- trt_concat()"]
    Dim2 --> Compute
    Dim3 --> Compute
    
    Compute --> NewShape["new_shape_tensor"]
    NewShape --> Apply["shuffle_layer.set_input(1, new_shape_tensor)"]
    Apply --> DynamicOutput["Dynamic Output Tensor"]
```

**Diagram: Dynamic Shape Processing with Shape Tensors**

Sources: [python/paddle/tensorrt/converter_utils.py:311-330](), [python/paddle/tensorrt/converter_utils.py:364-376]()

### Min/Opt/Max Shape Profiles

TensorRT requires optimization profiles specifying the minimum, optimal, and maximum shapes for each dynamic input:

```mermaid
graph LR
    InputConfig["Input Configuration"]
    
    InputConfig --> MinShape["min_input_shape<br/>[1, 3, 224, 224]"]
    InputConfig --> OptShape["optim_input_shape<br/>[4, 3, 224, 224]"]
    InputConfig --> MaxShape["max_input_shape<br/>[8, 3, 224, 224]"]
    
    MinShape --> Profile["profile.set_shape(input_name,<br/>min, opt, max)"]
    OptShape --> Profile
    MaxShape --> Profile
    
    Profile --> BuildEngine["Build TensorRT Engine<br/>with optimization profile"]
    
    BuildEngine --> Runtime["Runtime:<br/>Input shape must be in<br/>[min_shape, max_shape]"]
```

**Diagram: TensorRT Optimization Profile Configuration**

Sources: [python/paddle/tensorrt/converter.py:319-404]()

### Shape Tensor vs Execution Tensor

TensorRT distinguishes between two types of tensors:

| Tensor Type | Purpose | Example Operations |
|-------------|---------|-------------------|
| **Execution Tensor** | Regular data tensors | Conv2D input, MatMul operands |
| **Shape Tensor** | Contains shape/dimension values | Output of `network.add_shape()`, indices for slice |

Shape tensors enable dynamic shape computations:
- Must be 1D int32 tensors
- Values computed at runtime based on input shapes
- Used with `set_input()` methods to configure layers dynamically

Sources: [python/paddle/tensorrt/converter_utils.py:311-376](), [python/paddle/tensorrt/converter.py:350-397]()

## Converter Input Processing

Converters receive inputs in three possible forms that must be handled appropriately:

### Input Type Handling

```mermaid
graph TB
    Inputs["inputs: list"]
    
    Inputs --> CheckType{"Input Type?"}
    
    CheckType --> ITensor["trt.ITensor<br/>(Execution Tensor)"]
    CheckType --> Weights["trt.Weights<br/>(Constant Weights)"]
    CheckType --> List["list[trt.ITensor]<br/>(Multiple Inputs)"]
    
    ITensor --> DirectUse["Use directly in<br/>network.add_*()"]
    
    Weights --> NeedTensor{"Need as ITensor?"}
    NeedTensor -->|Yes| Convert["weight_to_tensor()"]
    NeedTensor -->|No| ConstLayer["network.add_constant()"]
    
    Convert --> ITensorOut["trt.ITensor"]
    ConstLayer --> ITensorOut
    
    List --> ForEach["Process each element"]
    ForEach --> Combine["Combine as needed<br/>(e.g., concatenation)"]
    
    ITensorOut --> DirectUse
    Combine --> DirectUse
```

**Diagram: Converter Input Type Processing**

Sources: [python/paddle/tensorrt/converter.py:241-291](), [python/paddle/tensorrt/util.py:302-325]()

### Constant Value Extraction

For operations that need constant attribute values (not shape-dependent), use `get_input_constant_value()`:

```python
# Extract constant axis value from input or attribute
axis = get_input_constant_value(paddle_op, inputs, 1)
if axis is not None:
    axis = int(axis[0])  # Use constant value
else:
    axis_tensor = inputs[1]  # Use dynamic tensor
```

Sources: [python/paddle/tensorrt/converter_utils.py:1028-1049]()

## Special Converter Patterns

### Plugin-Based Converters

Some operations require TensorRT plugins for implementation:

```mermaid
graph TB
    PluginOp["Operation Requiring Plugin<br/>(e.g., layer_norm, group_norm)"]
    
    PluginOp --> CreateFields["Create Plugin Fields:<br/>trt.PluginFieldCollection"]
    CreateFields --> AddField1["Add field: epsilon"]
    CreateFields --> AddField2["Add field: axis"]
    CreateFields --> AddField3["Add field: weights"]
    
    AddField1 --> GetPlugin["get_trt_plugin(plugin_name,<br/>field_collection, version)"]
    AddField2 --> GetPlugin
    AddField3 --> GetPlugin
    
    GetPlugin --> AddLayer["network.add_plugin_v2(inputs, plugin)"]
    AddLayer --> Output["layer.get_output(0)"]
```

**Diagram: Plugin-Based Converter Pattern**

Sources: [python/paddle/tensorrt/converter_utils.py:131-143](), [python/paddle/tensorrt/impls/norm.py:47-146]()

### Composite Operations

Complex operations may be implemented as compositions of multiple TensorRT layers:

**Example: GELU Activation**

The GELU activation function is implemented using a composition of layers rather than a single TensorRT layer:

```
gelu(x) ≈ 0.5 * x * (1 + tanh(√(2/π) * (x + 0.044715 * x³)))  # approximate
      or
gelu(x) = 0.5 * x * (1 + erf(x / √2))                          # exact
```

This requires multiple layers: power, multiply, add, tanh/erf operations.

Sources: [python/paddle/tensorrt/impls/activation.py:129-261]()

### Refit Support

Some converters support weight refit, allowing engine weights to be updated without rebuilding:

```mermaid
graph LR
    Conv["Convolution Operation"]
    
    Conv --> CheckRefit{"refit_params_path?"}
    
    CheckRefit -->|Yes| AddConstant["network.add_constant()<br/>for filter weights"]
    CheckRefit -->|No| UseWeights["Pass trt.Weights directly"]
    
    AddConstant --> RecordName["constant_layer.name = param_name"]
    RecordName --> RecordMapping["refit_manager.set_mapping(<br/>param_name, trt_name, RefitRole.KERNEL)"]
    
    RecordMapping --> ConvLayer["network.add_convolution_nd()"]
    UseWeights --> ConvLayer
    
    ConvLayer --> Output["Output Tensor"]
```

**Diagram: Refit-Enabled Converter Pattern**

Sources: [python/paddle/tensorrt/converter_utils.py:735-741](), [python/paddle/tensorrt/converter.py:182-197]()

## Testing Infrastructure

The converter system includes comprehensive testing:

### Test Organization

| Test File | Coverage |
|-----------|----------|
| `test_converter_activation.py` | Activation converters |
| `test_converter_math.py` | Mathematical operations |
| `test_converter_manipulation.py` | Tensor manipulation |
| `test_converter_conv.py` | Convolution operations |
| `test_converter_norm.py` | Normalization layers |
| `test_converter_pooling.py` | Pooling operations |
| `test_converter_search.py` | Search operations |
| `test_converter_common.py` | Common operations |
| `test_converter_model_*.py` | End-to-end model tests |

Sources: [test/tensorrt/CMakeLists.txt:1-35]()

### Test Base Class Pattern

Tests inherit from `TensorRTBaseTest` which provides:
- `create_fake_program()` - Generates PIR program from Python API
- `run_program()` - Executes program with feed data
- `check_trt_result()` - Compares PaddlePaddle and TensorRT outputs

Sources: [test/tensorrt/tensorrt_test_base.py:36-308]()

---

