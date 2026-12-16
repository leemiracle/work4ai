<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · extra page XPU Operation Support · fetched 2026-11-19 -->

# XPU Operation Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddle/fluid/framework/ir/fc_fuse_pass.cc](paddle/fluid/framework/ir/fc_fuse_pass.cc)
- [paddle/fluid/pybind/reader_py.cc](paddle/fluid/pybind/reader_py.cc)
- [paddle/phi/backends/xpu/xpu3_op_list.cc](paddle/phi/backends/xpu/xpu3_op_list.cc)
- [paddle/phi/kernels/xpu/activation_grad_kernel.cc](paddle/phi/kernels/xpu/activation_grad_kernel.cc)
- [paddle/phi/kernels/xpu/activation_kernel.cc](paddle/phi/kernels/xpu/activation_kernel.cc)
- [paddle/phi/kernels/xpu/stack_grad_kernel.cc](paddle/phi/kernels/xpu/stack_grad_kernel.cc)
- [python/paddle/_typing/device_like.py](python/paddle/_typing/device_like.py)
- [python/paddle/base/reader.py](python/paddle/base/reader.py)
- [python/paddle/io/dataloader/dataloader_iter.py](python/paddle/io/dataloader/dataloader_iter.py)
- [python/paddle/io/reader.py](python/paddle/io/reader.py)
- [test/ir/pir/test_if_api.py](test/ir/pir/test_if_api.py)
- [test/legacy_test/test_pool_max_op.py](test/legacy_test/test_pool_max_op.py)
- [test/legacy_test/test_py_reader_combination.py](test/legacy_test/test_py_reader_combination.py)
- [test/xpu/test_activation_op_xpu.py](test/xpu/test_activation_op_xpu.py)
- [test/xpu/test_stack_op_xpu.py](test/xpu/test_stack_op_xpu.py)

</details>



## Purpose and Scope

This document describes the operation support for Baidu Kunlun XPU3 accelerators in PaddlePaddle, including the comprehensive operation registry, kernel implementations, and data type support. For information about XPU build configuration and dependencies, see [XPU Build Configuration](#7.2.1). For general backend architecture concepts, see [Backend Architecture](#7.1).

The XPU operation support encompasses:
- A centralized registry of XPU3-supported operations and their data types
- Kernel implementations organized in the `phi` library
- Testing infrastructure for validating operations across data types
- Support for multiple precision modes (FP32, FP16, BF16, and integer types)

---

## XPU3 Operation Registry

### Operation List Structure

PaddlePaddle maintains a comprehensive registry of all operations supported on XPU3 hardware through the `get_kl3_ops()` function. This function returns an `XPUOpMap` that maps operation names to sets of supported data types.

```mermaid
graph TB
    subgraph "Operation Registry System"
        GetKL3["get_kl3_ops()"]
        XPUOpMap["XPUOpMap<br/>(static map)"]
        XPUKernelSet["XPUKernelSet<br/>(per operation)"]
    end
    
    subgraph "Data Type Support"
        FP32["phi::DataType::FLOAT32"]
        FP16["phi::DataType::FLOAT16"]
        BF16["phi::DataType::BFLOAT16"]
        INT32["phi::DataType::INT32"]
        INT64["phi::DataType::INT64"]
        BOOL["phi::DataType::BOOL"]
    end
    
    subgraph "Example Operations"
        Relu["relu"]
        Sigmoid["sigmoid"]
        Matmul["matmul"]
        Conv2d["conv2d"]
    end
    
    GetKL3 --> XPUOpMap
    XPUOpMap --> Relu
    XPUOpMap --> Sigmoid
    XPUOpMap --> Matmul
    XPUOpMap --> Conv2d
    
    Relu --> XPUKernelSet
    XPUKernelSet --> FP32
    XPUKernelSet --> FP16
    XPUKernelSet --> BF16
```

**Sources:** [paddle/phi/backends/xpu/xpu3_op_list.cc:1-100]()

### Registry Implementation

The registry is implemented as a static map initialized with all supported operations. Each operation maps to an `XPUKernelSet` containing the supported data types:

| Operation Type | Example Operations | Typical Data Type Support |
|----------------|-------------------|---------------------------|
| Activation Functions | `relu`, `sigmoid`, `tanh`, `gelu`, `silu` | FP32, FP16, BF16 |
| Element-wise Operations | `elementwise_add`, `elementwise_mul`, `elementwise_div` | FP32, FP16, BF16, INT32, INT64 |
| Matrix Operations | `matmul`, `bmm`, `addmm` | FP32, FP16, BF16 |
| Convolution Operations | `conv2d`, `conv3d`, `depthwise_conv2d` | FP32, FP16, BF16 |
| Reduction Operations | `reduce_sum`, `reduce_mean`, `reduce_max` | FP32, FP16, BF16 |
| Communication Operations | `all_reduce`, `all_gather`, `broadcast` | FP32, FP16, BF16, INT32, INT64 |

The registry is queried at runtime to determine if an operation can execute on XPU hardware with a specific data type.

**Sources:** [paddle/phi/backends/xpu/xpu3_op_list.cc:22-1900]()

---

## Kernel Implementation Architecture

### Directory Structure and Organization

XPU kernels are organized within the `phi` library under device-specific directories:

```mermaid
graph LR
    PhiKernels["paddle/phi/kernels/"]
    XPUDir["xpu/"]
    Kernels["activation_kernel.cc<br/>activation_grad_kernel.cc<br/>matmul_kernel.cc<br/>conv_kernel.cc<br/>..."]
    
    PhiKernels --> XPUDir
    XPUDir --> Kernels
```

Each kernel file typically contains:
1. Forward operation implementations
2. Gradient operation implementations (in separate `*_grad_kernel.cc` files)
3. Kernel registration macros
4. XPU-specific optimizations

**Sources:** [paddle/phi/kernels/xpu/activation_kernel.cc:1-30](), [paddle/phi/kernels/xpu/activation_grad_kernel.cc:1-30]()

### Functor Pattern for Kernels

XPU kernels utilize a functor pattern to encapsulate operation logic, enabling code reuse and template-based generation:

```mermaid
graph TB
    subgraph "Kernel Implementation Pattern"
        BaseFunctor["funcs::BaseActivationFunctor<T>"]
        SpecificFunctor["XPUReluFunctor<T><br/>XPUSigmoidFunctor<T><br/>XPUTanhFunctor<T>"]
        ImplFunc["ActivationXPUImpl<T, Context, Functor>"]
        KernelFunc["ReluKernel<T, Context><br/>SigmoidKernel<T, Context>"]
    end
    
    subgraph "Registration"
        RegMacro["PD_REGISTER_KERNEL"]
        KernelRegistry["Kernel Registry"]
    end
    
    BaseFunctor --> SpecificFunctor
    SpecificFunctor --> ImplFunc
    ImplFunc --> KernelFunc
    KernelFunc --> RegMacro
    RegMacro --> KernelRegistry
```

The functor pattern provides several advantages:
- **Type safety**: Template-based implementation ensures type correctness
- **Code reuse**: Common logic is shared across operations
- **Attribute handling**: Functors can carry operation-specific attributes
- **Testing**: Functors can be unit-tested independently

**Sources:** [paddle/phi/kernels/xpu/activation_kernel.cc:24-69](), [paddle/phi/kernels/xpu/activation_grad_kernel.cc:23-152]()

### XPU API Integration

XPU kernels call into the XDNN (XPU Deep Neural Network) library through wrapper functions:

```mermaid
graph LR
    subgraph "Paddle Kernel Layer"
        KernelFunc["ReluKernel<T>"]
        Functor["XPUReluFunctor<T>"]
    end
    
    subgraph "XPU Type Handling"
        XPUTypeTrait["XPUTypeTrait<T>::Type"]
        TypeCast["reinterpret_cast<XPUType*>"]
    end
    
    subgraph "XDNN Library"
        XPUContext["xpu::Context*"]
        XDNNFunc["xpu::relu<XPUType>"]
        EnforceSuccess["PADDLE_ENFORCE_XDNN_SUCCESS"]
    end
    
    KernelFunc --> Functor
    Functor --> XPUTypeTrait
    XPUTypeTrait --> TypeCast
    TypeCast --> XDNNFunc
    XDNNFunc --> XPUContext
    XDNNFunc --> EnforceSuccess
```

Key components:
- **`XPUTypeTrait`**: Maps Paddle data types to XPU library types
- **`dev_ctx.x_context()`**: Provides the XPU execution context
- **`PADDLE_ENFORCE_XDNN_SUCCESS`**: Validates XDNN API return codes
- **Type casting**: Ensures proper type alignment between Paddle and XDNN

**Sources:** [paddle/phi/kernels/xpu/activation_kernel.cc:86-115](), [paddle/phi/kernels/xpu/activation_kernel.cc:314-327]()

---

## Data Type Support System

### XPUType Trait Mapping

The `XPUTypeTrait` system maps Paddle's internal data types to XPU library types:

| Paddle Type | XPU Type | Use Cases |
|-------------|----------|-----------|
| `float` | `float` | Standard FP32 operations |
| `phi::float16` | `float16` | Mixed precision training |
| `phi::bfloat16` | `bfloat16` | Memory-efficient training |
| `int32_t` | `int32_t` | Indexing, integer operations |
| `int64_t` | `int64_t` | Large tensor dimensions |
| `bool` | `bool` | Logical operations |

**Sources:** [paddle/phi/kernels/xpu/activation_kernel.cc:168-177]()

### Operation-Specific Data Type Support

Different operations support different subsets of data types based on hardware capabilities and operation semantics:

```mermaid
graph TB
    subgraph "Comprehensive Support"
        FullOps["relu, sigmoid, tanh<br/>elementwise_add, elementwise_mul"]
        FullTypes["FP32 + FP16 + BF16"]
    end
    
    subgraph "Limited Support"
        LimitedOps["floor, reciprocal, mish"]
        LimitedTypes["FP32 only"]
    end
    
    subgraph "Integer Support"
        IntOps["cast, concat, gather<br/>index operations"]
        IntTypes["FP32 + FP16 + BF16 + INT32 + INT64 + BOOL"]
    end
    
    FullOps --> FullTypes
    LimitedOps --> LimitedTypes
    IntOps --> IntTypes
```

### BFloat16 Special Handling

BFloat16 operations require special attention for certain operations:

- **Activation functions with LUT**: Some operations like `silu` use lookup tables (LUT) for optimization, but this is disabled for BF16
- **Fast implementations**: Operations may have "fast" variants (e.g., `fast_silu`) that are only used for non-BF16 types
- **Conditional compilation**: BF16 support is conditionally compiled based on XPU version

**Sources:** [paddle/phi/kernels/xpu/activation_kernel.cc:358-376](), [paddle/phi/kernels/xpu/activation_grad_kernel.cc:392-409]()

---

## Activation Kernel Implementation Details

### Forward Kernel Example: ReLU

The ReLU activation demonstrates the standard kernel implementation pattern:

```mermaid
graph TB
    subgraph "Forward Pass"
        Input["Input DenseTensor"]
        ReluKernel["ReluKernel<T, Context>"]
        Functor["XPUReluFunctor<T>"]
        AllocOutput["dev_ctx.Alloc<T>(out)"]
        CallXDNN["xpu::relu<XPUType>"]
        Output["Output DenseTensor"]
    end
    
    Input --> ReluKernel
    ReluKernel --> Functor
    Functor --> AllocOutput
    AllocOutput --> CallXDNN
    CallXDNN --> Output
```

Implementation steps:
1. **Memory allocation**: `dev_ctx.template Alloc<T>(out)` allocates output tensor
2. **Type conversion**: Input/output pointers are cast to `XPUType*`
3. **XDNN call**: `xpu::relu(context, x_data, y_data, numel, nullptr, nullptr)`
4. **Error checking**: `PADDLE_ENFORCE_XDNN_SUCCESS(r, "relu")`

**Sources:** [paddle/phi/kernels/xpu/activation_kernel.cc:314-327](), [paddle/phi/kernels/xpu/activation_kernel.cc:659-665]()

### Gradient Kernel Example: ReLU Gradient

The gradient implementation follows a similar pattern but operates on gradients:

```mermaid
graph TB
    subgraph "Backward Pass"
        DOut["Gradient Output<br/>(dout)"]
        Out["Forward Output<br/>(out)"]
        ReluGradKernel["ReluGradKernel<T>"]
        Functor["XPUReluGradFunctor<T>"]
        CallGrad["xpu::relu_grad<XPUType>"]
        DX["Gradient Input<br/>(dx)"]
    end
    
    DOut --> ReluGradKernel
    Out --> ReluGradKernel
    ReluGradKernel --> Functor
    Functor --> CallGrad
    CallGrad --> DX
```

Key differences from forward pass:
- **Multiple inputs**: Requires both forward output and gradient output
- **Gradient computation**: Uses `xpu::relu_grad` instead of `xpu::relu`
- **Lambda functions**: Some gradients use lambda wrappers for flexibility

**Sources:** [paddle/phi/kernels/xpu/activation_grad_kernel.cc:340-360]()

### Activation Operations with Attributes

Some activation functions require additional parameters (attributes):

```mermaid
graph TB
    subgraph "Attribute Handling"
        Kernel["LeakyReluKernel"]
        Functor["XPULeakyReluFunctor"]
        GetAttrs["functor.GetAttrs()"]
        SetAlpha["attrs[0].second = alpha"]
        XDNNCall["xpu::leaky_relu<XPUType><br/>(ctx, x, y, n, alpha)"]
    end
    
    Kernel --> Functor
    Functor --> GetAttrs
    GetAttrs --> SetAlpha
    SetAlpha --> XDNNCall
```

Operations with attributes:
- **`leaky_relu`**: `alpha` parameter
- **`hard_sigmoid`**: `slope` and `offset` parameters
- **`softplus`**: `beta` and `threshold` parameters
- **`mish`**: `threshold` parameter

**Sources:** [paddle/phi/kernels/xpu/activation_kernel.cc:193-207](), [paddle/phi/kernels/xpu/activation_kernel.cc:608-614]()

### Kernel Registration Macros

Kernels are registered using macros that specify supported data types:

| Macro Pattern | Purpose | Example |
|---------------|---------|---------|
| `DEFINE_XPU_ACTIVATION_KERNEL` | Register simple activation | `DEFINE_XPU_ACTIVATION_KERNEL(Exp, XPUExpFunctor)` |
| `DEFINE_XPU_ACTIVATION_KERNEL_WITH_ONE_ATTRS` | Register with single attribute | `DEFINE_XPU_ACTIVATION_KERNEL_WITH_ONE_ATTRS(LeakyRelu, XPULeakyReluFunctor, alpha)` |
| `PD_REGISTER_KERNEL` | Final registration with types | `PD_REGISTER_KERNEL(relu, XPU, ALL_LAYOUT, phi::ReluKernel, float, phi::float16, phi::bfloat16)` |

**Sources:** [paddle/phi/kernels/xpu/activation_kernel.cc:38-84](), [paddle/phi/kernels/xpu/activation_kernel.cc:659-778]()

---

## Testing Infrastructure

### XPU Test Organization

XPU operations are tested using a specialized testing framework that validates operations across multiple data types:

```mermaid
graph TB
    subgraph "Test Framework"
        XPUOpTestWrapper["XPUOpTestWrapper"]
        TestClass["TestActivationOPBase"]
        OpTest["XPUOpTest"]
    end
    
    subgraph "Test Creation"
        GetTypes["get_xpu_op_support_types('op_name')"]
        CreateClass["create_test_class(globals(), Wrapper, stype)"]
        GeneratedTests["Test_op_XPU_float<br/>Test_op_XPU_float16<br/>Test_op_XPU_bfloat16"]
    end
    
    subgraph "Test Execution"
        CheckOutput["test_check_output()"]
        CheckGrad["test_check_grad()"]
        XPUPlace["paddle.XPUPlace(0)"]
    end
    
    XPUOpTestWrapper --> TestClass
    TestClass --> OpTest
    GetTypes --> CreateClass
    CreateClass --> GeneratedTests
    GeneratedTests --> CheckOutput
    GeneratedTests --> CheckGrad
    CheckOutput --> XPUPlace
    CheckGrad --> XPUPlace
```

### Test Case Structure

Each XPU operation test follows a standard pattern:

1. **Wrapper definition**: Defines the operation name and test behavior
2. **Base test class**: Implements common test logic
3. **Test variants**: Specialized tests for different shapes, attributes, or edge cases
4. **Type generation**: Automatically generates tests for all supported data types

**Sources:** [test/xpu/test_activation_op_xpu.py:45-71](), [test/xpu/test_activation_op_xpu.py:98-101]()

### Data Type Testing Pattern

Tests are automatically generated for each supported data type:

```mermaid
graph LR
    subgraph "Type Support Query"
        OpName["'silu'"]
        GetSupport["get_xpu_op_support_types('silu')"]
        TypeList["['float32', 'float16', 'bfloat16']"]
    end
    
    subgraph "Test Generation"
        ForEach["for stype in support_types"]
        CreateTest["create_test_class(globals(), XPUTestSiluOP, stype)"]
    end
    
    subgraph "Generated Classes"
        Test1["TestXPU_silu_float32"]
        Test2["TestXPU_silu_float16"]
        Test3["TestXPU_silu_bfloat16"]
    end
    
    OpName --> GetSupport
    GetSupport --> TypeList
    TypeList --> ForEach
    ForEach --> CreateTest
    CreateTest --> Test1
    CreateTest --> Test2
    CreateTest --> Test3
```

**Sources:** [test/xpu/test_activation_op_xpu.py:293-295]()

### Special Test Cases

Tests include specialized scenarios:

- **Zero-dimensional tensors**: `TestSilu_ZeroDim` with `shape = []`
- **Large shapes**: `@check_run_big_shape_test()` decorator for large tensor tests
- **LUT optimization**: `TestSilu_LUT` with environment variable `XPU_PADDLE_ACT_LUT=1`
- **Attribute variations**: Multiple test classes with different attribute values
- **BFloat16 conversion**: Special handling for BF16 using `convert_float_to_uint16` and `convert_uint16_to_float`

**Sources:** [test/xpu/test_activation_op_xpu.py:228-240](), [test/xpu/test_activation_op_xpu.py:241-245]()

### Gradient Testing

Gradient correctness is validated through automatic differentiation checks:

```python
def test_check_grad(self):
    self.check_grad_with_place(self.place, ['X'], 'Out')
```

This validates that the backward pass produces correct gradients by comparing against numerical gradients. For operations with special gradient handling (like `floor`), gradient checks may be disabled.

**Sources:** [test/xpu/test_activation_op_xpu.py:69-70](), [test/xpu/test_activation_op_xpu.py:136-137]()

---

## Operation Categories and Examples

### Comprehensive Operation Catalog

The XPU3 operation registry includes operations across multiple categories:

| Category | Count | Examples |
|----------|-------|----------|
| Activation Functions | 25+ | `relu`, `sigmoid`, `tanh`, `gelu`, `silu`, `swish`, `mish` |
| Element-wise Operations | 15+ | `add`, `sub`, `mul`, `div`, `max`, `min`, `pow`, `mod` |
| Matrix Operations | 10+ | `matmul`, `bmm`, `addmm`, `fc_xpu` |
| Convolution Operations | 12+ | `conv2d`, `conv3d`, `depthwise_conv2d`, `conv2d_transpose` |
| Pooling Operations | 8+ | `pool2d`, `pool3d`, `adaptive_pool2d` |
| Normalization Operations | 6+ | `batch_norm`, `layer_norm`, `fast_layernorm_xpu` |
| Reduction Operations | 12+ | `reduce_sum`, `reduce_mean`, `reduce_max`, `cumsum` |
| Manipulation Operations | 20+ | `concat`, `split`, `gather`, `scatter`, `stack`, `reshape` |
| Communication Operations | 10+ | `all_reduce`, `all_gather`, `broadcast`, `reduce_scatter` |

**Sources:** [paddle/phi/backends/xpu/xpu3_op_list.cc:22-1900]()

### XPU-Specific Fused Operations

XPU provides specialized fused operations for improved performance:

- **`fc_xpu`**: Fused fully connected layer (matrix multiply + bias add + activation)
- **`conv2d_xpu`**: Optimized convolution for XPU
- **`fast_layernorm_xpu`**: High-performance layer normalization
- **`fused_multi_transformer_xpu`**: Fused transformer layer operations
- **`add_layernorm_xpu`**: Fused residual connection + layer normalization
- **`bn_act_xpu`**: Fused batch normalization + activation
- **`embedding_with_eltwise_add_xpu`**: Fused embedding lookup + element-wise addition

These fused operations reduce memory bandwidth requirements and improve computational efficiency by eliminating intermediate tensor allocations.

**Sources:** [paddle/phi/backends/xpu/xpu3_op_list.cc:567-573](), [paddle/phi/backends/xpu/xpu3_op_list.cc:733-734]()

---

