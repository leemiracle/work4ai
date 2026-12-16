<!-- source: DeepWiki mcp.deepwiki.com · repo facebookincubator/AITemplate · page 3 FX2AIT: PyTorch to AITemplate · fetched 2026-11-17 -->

# FX2AIT: PyTorch to AITemplate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fx2ait/fx2ait/acc_tracer/acc_ops.py](fx2ait/fx2ait/acc_tracer/acc_ops.py)
- [fx2ait/fx2ait/ait_splitter.py](fx2ait/fx2ait/ait_splitter.py)
- [fx2ait/fx2ait/converters/ait_converters.py](fx2ait/fx2ait/converters/ait_converters.py)
- [fx2ait/fx2ait/converters/utils.py](fx2ait/fx2ait/converters/utils.py)
- [fx2ait/fx2ait/csrc/AITModel.cpp](fx2ait/fx2ait/csrc/AITModel.cpp)
- [fx2ait/fx2ait/csrc/AITModel.h](fx2ait/fx2ait/csrc/AITModel.h)
- [fx2ait/fx2ait/csrc/AITModelImpl.cpp](fx2ait/fx2ait/csrc/AITModelImpl.cpp)
- [fx2ait/fx2ait/csrc/AITModelImpl.h](fx2ait/fx2ait/csrc/AITModelImpl.h)
- [fx2ait/fx2ait/lower/lower.py](fx2ait/fx2ait/lower/lower.py)
- [fx2ait/fx2ait/test/converters/test_ait_index_select.py](fx2ait/fx2ait/test/converters/test_ait_index_select.py)
- [fx2ait/fx2ait/test/converters/test_ait_square.py](fx2ait/fx2ait/test/converters/test_ait_square.py)
- [fx2ait/fx2ait/test/test_ait_splitter.py](fx2ait/fx2ait/test/test_ait_splitter.py)
- [fx2ait/fx2ait/test/test_fx2ait.py](fx2ait/fx2ait/test/test_fx2ait.py)
- [fx2ait/fx2ait/tools/ait_minimizer.py](fx2ait/fx2ait/tools/ait_minimizer.py)
- [fx2ait/fx2ait/tools/common_aten2ait.py](fx2ait/fx2ait/tools/common_aten2ait.py)
- [fx2ait/fx2ait/tools/common_fx2ait.py](fx2ait/fx2ait/tools/common_fx2ait.py)
- [python/aitemplate/backend/backend_spec.py](python/aitemplate/backend/backend_spec.py)
- [python/aitemplate/backend/cuda/elementwise/custom_math.cuh](python/aitemplate/backend/cuda/elementwise/custom_math.cuh)
- [python/aitemplate/compiler/ops/common/epilogue.py](python/aitemplate/compiler/ops/common/epilogue.py)
- [python/aitemplate/compiler/ops/common/math.py](python/aitemplate/compiler/ops/common/math.py)
- [python/aitemplate/compiler/public/__init__.py](python/aitemplate/compiler/public/__init__.py)
- [python/aitemplate/frontend/nn/activation.py](python/aitemplate/frontend/nn/activation.py)
- [tests/unittest/ops/test_activation.py](tests/unittest/ops/test_activation.py)
- [tests/unittest/ops/test_nn_gelu.py](tests/unittest/ops/test_nn_gelu.py)

</details>



FX2AIT is a system for converting PyTorch models to AITemplate (AIT) for accelerated inference. It bridges PyTorch's dynamic graph system with AITemplate's optimized inference engine by leveraging PyTorch's FX graph capture and transforming operations to AIT's IR.

## Overview

The FX2AIT system provides a pipeline to convert PyTorch models to AITemplate, allowing users to benefit from AITemplate's performance optimizations while maintaining the flexibility of PyTorch for model development. The system supports:

- Converting PyTorch models to AITemplate format
- Splitting models to run partially on AITemplate and partially on PyTorch
- Dynamic shape input support
- Optimized operation conversion with specialized backends

```mermaid
flowchart LR
    PyTorchModel["PyTorch Model"] --> FXTracer["FX Tracer"]
    FXTracer --> FXGraph["FX Graph"]
    FXGraph --> FX2AIT["FX2AIT Converter"]
    FX2AIT --> AITGraph["AITemplate Graph"]
    AITGraph --> AITCompiler["AIT Compiler"]
    AITCompiler --> AITModule["AITModule"]
    AITModule --> Inference["Accelerated Inference"]
```

Sources:
- [fx2ait/fx2ait/fx2ait.py]()
- [fx2ait/fx2ait/ait_module.py]()

## Architecture Overview

FX2AIT consists of several key components that work together to convert PyTorch models to AITemplate:

```mermaid
flowchart TD
    subgraph "PyTorch Domain"
        PyTorch["PyTorch Model"]
        AccTracer["ACC Tracer"]
        FXGraph["FX Graph"]
    end
    
    subgraph "FX2AIT Bridge"
        AITSplitter["AIT Splitter"]
        AITInterpreter["AIT Interpreter"]
        Converters["AIT Converters"]
    end
    
    subgraph "AITemplate Domain"
        TensorSpec["Tensor Specifications"]
        AITGraph["AITemplate IR"]
        AITCompiler["AIT Compiler"]
        LibPath["Compiled Library"]
    end
    
    subgraph "Runtime"
        AITModule["AIT Module"]
        PyTorchExec["PyTorch Execution"]
        AITExec["AIT Execution"]
    end
    
    PyTorch --> AccTracer
    AccTracer --> FXGraph
    FXGraph --> AITSplitter
    AITSplitter -- "AIT-compatible ops" --> AITInterpreter
    AITSplitter -- "Non-AIT-compatible ops" --> PyTorchExec
    AITInterpreter --> Converters
    AITInterpreter --> TensorSpec
    Converters --> AITGraph
    TensorSpec --> AITGraph
    AITGraph --> AITCompiler
    AITCompiler --> LibPath
    LibPath --> AITModule
    AITModule --> AITExec
    PyTorchExec --> CompositeMod["Composite Model"]
    AITExec --> CompositeMod
```

Sources:
- [fx2ait/fx2ait/fx2ait.py]()
- [fx2ait/fx2ait/ait_splitter.py]()
- [fx2ait/fx2ait/converters/ait_converters.py]()
- [fx2ait/fx2ait/ait_module.py]()

## Conversion Process

### 1. Model Tracing with ACC Tracer

The conversion starts with tracing the PyTorch model using the ACC (Accelerated) tracer, which captures the computational graph into a PyTorch FX graph.

```python
# Example tracing process
from fx2ait.acc_tracer import acc_tracer
traced_model = acc_tracer.trace(pytorch_model, example_inputs)
```

The ACC tracer captures PyTorch operations and normalizes them to a standardized set of accelerator-compatible operations, which facilitates the conversion to AITemplate.

Sources:
- [fx2ait/fx2ait/tools/common_fx2ait.py:132-137]()
- [fx2ait/fx2ait/acc_tracer/acc_ops.py]()

### 2. Model Splitting via AITSplitter

For models with operations not fully supported by AITemplate, AITSplitter divides the model into sub-graphs that can be executed by AITemplate and those that must remain in PyTorch.

```mermaid
flowchart TB
    FXGraph["FX Graph Model"]
    AITSplitter["AITSplitter"]
    
    FXGraph --> AITSplitter
    
    AITSplitter --> OpSupport["Create Operator Support"]
    OpSupport --> CheckNodes["Check Node Support"]
    CheckNodes --> SplitNodes["Split Graph"]
    
    SplitNodes --> AitParts["AITemplate-compatible Parts"]
    SplitNodes --> PyTorchParts["PyTorch-only Parts"]
    
    AitParts --> AITLower["Lower to AITemplate"]
    PyTorchParts --> KeepFX["Keep as FX Module"]
    
    AITLower --> Composite["Composite Model"]
    KeepFX --> Composite
```

The AITSplitter uses an operator support system to determine which operations can be executed by AITemplate:

```python
# Example operator support creation
operator_support = create_ait_operator_support(
    op_lowering_disallow_list=None,
    allow_int_inputs=False
)
```

Sources:
- [fx2ait/fx2ait/ait_splitter.py:66-108]()
- [fx2ait/fx2ait/ait_splitter.py:165-225]()
- [fx2ait/fx2ait/test/test_ait_splitter.py:30-108]()

### 3. FX to AIT Conversion with AITInterpreter

The AITInterpreter takes the FX graph and converts operations to their AITemplate equivalents:

```mermaid
flowchart LR
    FXNode["FX Node"] --> NodeTarget["Get Node Target"]
    NodeTarget --> FindConverter["Find AIT Converter"]
    FindConverter --> ApplyConverter["Apply Converter"]
    ApplyConverter --> AITOp["AITemplate Op"]
    AITOp --> AITGraph["AITemplate Graph"]
    
    subgraph "Converter Registry"
        FuncEnum["AIT Function Enum"]
        OpConverters["Operation Converters"]
        UtilFunctions["Utility Functions"]
    end
    
    FindConverter -.-> OpConverters
    ApplyConverter -.-> UtilFunctions
    AITOp -.-> FuncEnum
```

The conversion process maps PyTorch operations to AITemplate operations using a registry of converters:

```python
# Example converter registration
@ait_converter(acc_ops.sigmoid)
def acc_ops_sigmoid(target, args, kwargs, name):
    input_val = kwargs["input"]
    return elementwise(FuncEnum.SIGMOID)(input_val)
```

Sources:
- [fx2ait/fx2ait/converters/ait_converters.py:103-113]()
- [fx2ait/fx2ait/converters/converter_registry.py]()
- [fx2ait/fx2ait/fx2ait.py]()

### 4. Tensor Specifications

To handle dynamic shapes and proper data type conversion, FX2AIT uses a TensorSpec system:

```mermaid
classDiagram
    class TensorSpec {
        +shape: List[int]
        +dtype: str
        +is_dynamic: bool
        +create_inputs_from_specs()
        +from_input_list_with_batch_size()
        +from_two_input_lists()
    }
    
    TensorSpec --> DynamicProfile : uses
    
    class DynamicProfile {
        +strategy: DynamicProfileStrategy
        +profile_dynamic_dims()
    }
```

Sources:
- [fx2ait/fx2ait/tensor_spec.py]()
- [fx2ait/fx2ait/tools/common_fx2ait.py:247-282]()

## AITModule and Runtime

The AITModule provides a PyTorch-compatible interface to the compiled AITemplate model, allowing seamless integration with PyTorch workflows:

```mermaid
classDiagram
    class AITModule {
        +forward(inputs)
        +__call__(inputs)
    }
    
    class AITModel {
        +forward(inputs)
        +serialize()
        +deserialize()
    }
    
    class AITModelImpl {
        -handle_: void*
        -model_handle_: AITemplateModelHandle
        -input_names_: vector~string~
        -output_names_: vector~string~
        +forward(inputs)
        +processInputs()
        +processOutputs()
        +allocateOutputs()
    }
    
    AITModule --> AITModel : contains
    AITModel --> AITModelImpl : implements
```

The AITModule wraps a compiled AITemplate model and handles input/output tensor conversions:

```python
# Example AITModule creation
ait_module = AITModule(
    torch.classes.fb.AITModel(
        lib_path,
        input_names,
        output_names,
        torch.float16,  # input_dtype
        torch.float,    # output_dtype
        1,              # num_runtimes
        False,          # use_cuda_graph
    ),
    interpreter_result
)
```

Sources:
- [fx2ait/fx2ait/ait_module.py]()
- [fx2ait/fx2ait/csrc/AITModelImpl.cpp:132-225]()
- [fx2ait/fx2ait/csrc/AITModelImpl.cpp:297-381]()

## Operation Converters

The heart of FX2AIT is its operation converters, which map PyTorch operations to their AITemplate equivalents. The converter system uses a registry pattern to organize converters for different operations:

```mermaid
flowchart TD
    ConverterRegistry["Converter Registry"]
    
    subgraph "Element-wise Operations"
        Add["add"]
        Mul["mul"]
        Div["div"]
        Sub["sub"]
        Relu["relu"]
        Sigmoid["sigmoid"]
        Tanh["tanh"]
    end
    
    subgraph "Reduction Operations"
        Sum["sum"]
        Mean["mean"]
        Max["max"]
        Min["min"]
    end
    
    subgraph "Transform Operations"
        Reshape["reshape"]
        Permute["permute"]
        Squeeze["squeeze"]
        Unsqueeze["unsqueeze"]
    end
    
    subgraph "Tensor Operations"
        Cat["cat"]
        Stack["stack"]
        MatMul["matmul"]
        BMM["bmm"]
    end
    
    ConverterRegistry --> Add
    ConverterRegistry --> Mul
    ConverterRegistry --> Div
    ConverterRegistry --> Sub
    ConverterRegistry --> Relu
    ConverterRegistry --> Sigmoid
    ConverterRegistry --> Tanh
    
    ConverterRegistry --> Sum
    ConverterRegistry --> Mean
    ConverterRegistry --> Max
    ConverterRegistry --> Min
    
    ConverterRegistry --> Reshape
    ConverterRegistry --> Permute
    ConverterRegistry --> Squeeze
    ConverterRegistry --> Unsqueeze
    
    ConverterRegistry --> Cat
    ConverterRegistry --> Stack
    ConverterRegistry --> MatMul
    ConverterRegistry --> BMM
```

Converter functions handle the mapping between PyTorch operations and AITemplate operations, with utilities for common patterns:

```python
# Example converter utility functions
def create_binary_op(op_type, args, kwargs, name):
    lhs = kwargs["input"]
    rhs = kwargs["other"]
    return elementwise(op_type)(lhs, rhs)

def create_reduce_op(op_type, args, kwargs, name):
    input_val = kwargs["input"]
    dims = kwargs.get("dim", None)
    # Convert and apply reduction operation
    # ...
```

Sources:
- [fx2ait/fx2ait/converters/ait_converters.py]()
- [fx2ait/fx2ait/converters/utils.py:44-77]()
- [fx2ait/fx2ait/acc_tracer/acc_ops.py]()

## Using FX2AIT

### Basic Usage

To convert a PyTorch model to AITemplate using FX2AIT:

1. Trace the PyTorch model using acc_tracer
2. Initialize the AITInterpreter with the traced model and input specifications
3. Run the interpreter to get the compiled AITemplate model
4. Create an AITModule to use the model in PyTorch

```python
from fx2ait.acc_tracer import acc_tracer
from fx2ait.fx2ait import AITInterpreter
from fx2ait.ait_module import AITModule

# 1. Trace the model
traced_model = acc_tracer.trace(model, example_inputs)

# 2. Initialize AITInterpreter
interp = AITInterpreter(traced_model, example_inputs, "/tmp", "model_name")

# 3. Run the interpreter
interp_result = interp.run()

# 4. Create AITModule
ait_module = AITModule(
    torch.classes.fb.AITModel(
        interp_result.engine.lib_path,
        interp_result.input_names,
        interp_result.output_names,
        torch.float16,
        torch.float,
        1,
        False
    ),
    interp_result
)

# Use the module
output = ait_module(*inputs)
```

Sources:
- [fx2ait/fx2ait/tools/common_fx2ait.py:102-169]()
- [fx2ait/fx2ait/test/test_fx2ait.py:36-62]()

### Using AITSplitter for Partial Conversion

For models with operations not supported by AITemplate, the AITSplitter can be used to convert only compatible parts:

```python
from fx2ait.ait_splitter import AITSplitter, AITSplitterSettings, create_ait_operator_support

# Create splitter settings
settings = AITSplitterSettings(min_acc_module_size=10)

# Create operator support
operator_support = create_ait_operator_support()

# Create splitter
splitter = AITSplitter(
    traced_model,
    example_inputs,
    operator_support,
    settings
)

# Generate split results
split_results = splitter.generate_split_results()

# Get the split module
split_module = split_results.split_module
```

Sources:
- [fx2ait/fx2ait/ait_splitter.py:165-202]()
- [fx2ait/fx2ait/test/test_ait_splitter.py:30-108]()

### Testing and Benchmarking

FX2AIT provides utilities for testing and benchmarking converted models:

```python
from fx2ait.tools.common_fx2ait import AITTestCase, benchmark_function

# Testing with AITTestCase
class MyTestCase(AITTestCase):
    def test_model(self):
        model = MyModel().cuda().half()
        inputs = [torch.randn(5, 3).half().cuda()]
        self.run_test(model, inputs, expected_ops={acc_ops.linear, acc_ops.relu})

# Benchmarking
result = benchmark_function(
    name="my_model",
    iters=100,
    mod=model,
    inputs=inputs,
    precision=LowerPrecision.FP16
)
print(result)
```

Sources:
- [fx2ait/fx2ait/tools/common_fx2ait.py:96-245]()
- [fx2ait/fx2ait/tools/common_fx2ait.py:406-525]()

## Supported Operations

FX2AIT supports a wide range of PyTorch operations, mapping them to equivalent AITemplate operations:

| Category | PyTorch Operations | AITemplate Operations |
|----------|-------------------|------------------------|
| Element-wise | add, sub, mul, div, relu, sigmoid, tanh, abs, exp, log | elementwise (FuncEnum) |
| Reduction | sum, mean, max, min | reduce_sum, reduce_mean, reduce_max, reduce_min |
| Linear | linear, matmul, bmm | gemm_rcr, gemm_rrr, bmm_rcr, bmm_rrr |
| Convolution | conv2d, conv3d | conv2d, conv3d |
| Shape Operations | reshape, permute, squeeze, unsqueeze, flatten | reshape, permute, squeeze, unsqueeze, flatten |
| Tensor Operations | cat, stack, chunk, split | concatenate, tuple_construct, chunk, split |
| Normalization | layer_norm, group_norm | layernorm, group_norm |
| Pooling | max_pool2d, avg_pool2d | max_pool2d, avg_pool2d |
| Activation | gelu, silu, softmax, leaky_relu, hardtanh | FuncEnum operations |

Sources:
- [fx2ait/fx2ait/converters/ait_converters.py]()
- [python/aitemplate/compiler/public/__init__.py:16-93]()
- [python/aitemplate/compiler/ops/common/epilogue.py:34-70]()

## Conclusion

FX2AIT provides a powerful bridge between PyTorch and AITemplate, allowing developers to leverage AITemplate's optimized backends while maintaining the ease of use of PyTorch for model development. By converting PyTorch models to AITemplate format, users can achieve significant performance improvements for inference workloads on supported hardware.

The system supports both full model conversion and partial conversion through model splitting, accommodating a wide range of model architectures and operation types. With its extensive operation converter registry and tensor specification system, FX2AIT is capable of handling complex models with dynamic shapes.

---

