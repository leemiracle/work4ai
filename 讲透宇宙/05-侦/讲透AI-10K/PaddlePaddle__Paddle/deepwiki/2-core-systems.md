<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · page 2 Core Systems · fetched 2026-11-19 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/binary_infer_sym.cc](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/binary_infer_sym.cc)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/binary_infer_sym.h](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/binary_infer_sym.h)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/element_wise_binary.cc](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/element_wise_binary.cc)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/element_wise_binary.h](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/element_wise_binary.h)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/multiary_infer_sym.cc](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/multiary_infer_sym.cc)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/multiary_infer_sym.h](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/multiary_infer_sym.h)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/nullary_infer_sym.cc](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/nullary_infer_sym.cc)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/nullary_infer_sym.h](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/nullary_infer_sym.h)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/same_operands_result.cc](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/same_operands_result.cc)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/same_operands_result.h](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/same_operands_result.h)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/unary_infer_sym.cc](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/unary_infer_sym.cc)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/unary_infer_sym.h](paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/unary_infer_sym.h)
- [paddle/fluid/pybind/eager_math_op_patch.cc](paddle/fluid/pybind/eager_math_op_patch.cc)
- [paddle/fluid/pybind/exception.h](paddle/fluid/pybind/exception.h)
- [paddle/phi/ops/yaml/ops.yaml](paddle/phi/ops/yaml/ops.yaml)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/paddle/__init__.py](python/paddle/__init__.py)
- [python/paddle/base/dygraph/math_op_patch.py](python/paddle/base/dygraph/math_op_patch.py)
- [python/paddle/base/dygraph/tensor_patch_methods.py](python/paddle/base/dygraph/tensor_patch_methods.py)
- [python/paddle/base/layers/math_op_patch.py](python/paddle/base/layers/math_op_patch.py)
- [python/paddle/linalg.py](python/paddle/linalg.py)
- [python/paddle/pir/math_op_patch.py](python/paddle/pir/math_op_patch.py)
- [python/paddle/tensor/__init__.py](python/paddle/tensor/__init__.py)
- [python/paddle/tensor/creation.py](python/paddle/tensor/creation.py)
- [python/paddle/tensor/linalg.py](python/paddle/tensor/linalg.py)
- [python/paddle/tensor/logic.py](python/paddle/tensor/logic.py)
- [python/paddle/tensor/manipulation.py](python/paddle/tensor/manipulation.py)
- [python/paddle/tensor/math.py](python/paddle/tensor/math.py)
- [python/paddle/tensor/random.py](python/paddle/tensor/random.py)
- [python/paddle/tensor/search.py](python/paddle/tensor/search.py)
- [python/paddle/tensor/tensor.prototype.pyi](python/paddle/tensor/tensor.prototype.pyi)
- [python/paddle/tensor/to_string.py](python/paddle/tensor/to_string.py)
- [python/paddle/utils/decorator_utils.py](python/paddle/utils/decorator_utils.py)
- [test/dygraph_to_static/test_tensor_attr_consistency.py](test/dygraph_to_static/test_tensor_attr_consistency.py)
- [test/ir/pir/cinn/symbolic/test_infer_sym_shape_binary_op.py](test/ir/pir/cinn/symbolic/test_infer_sym_shape_binary_op.py)
- [test/ir/pir/cinn/symbolic/test_infer_sym_shape_multinary_op.py](test/ir/pir/cinn/symbolic/test_infer_sym_shape_multinary_op.py)
- [test/ir/pir/cinn/symbolic/test_infer_sym_shape_nullary_op.py](test/ir/pir/cinn/symbolic/test_infer_sym_shape_nullary_op.py)
- [test/ir/pir/cinn/symbolic/test_infer_sym_shape_unary_op.py](test/ir/pir/cinn/symbolic/test_infer_sym_shape_unary_op.py)
- [test/ir/pir/cinn/symbolic/test_infer_sym_shape_utils.py](test/ir/pir/cinn/symbolic/test_infer_sym_shape_utils.py)
- [test/legacy_test/test_eager_tensor.py](test/legacy_test/test_eager_tensor.py)
- [test/legacy_test/test_empty_op.py](test/legacy_test/test_empty_op.py)
- [test/legacy_test/test_math_op_patch.py](test/legacy_test/test_math_op_patch.py)
- [test/legacy_test/test_math_op_patch_pir.py](test/legacy_test/test_math_op_patch_pir.py)
- [test/legacy_test/test_math_op_patch_var_base.py](test/legacy_test/test_math_op_patch_var_base.py)
- [test/legacy_test/test_tensor_requires_grad.py](test/legacy_test/test_tensor_requires_grad.py)
- [tools/gen_tensor_stub.py](tools/gen_tensor_stub.py)

</details>



## Purpose and Scope

This document introduces the three fundamental systems that form the architectural foundation of PaddlePaddle: the **Operator System**, **Tensor System**, and **Program Intermediate Representation (PIR)**. These systems provide the abstractions and infrastructure necessary for defining operations, managing multi-dimensional data, and representing computation graphs.

For information about automatic differentiation built on these systems, see [Automatic Differentiation](#3). For execution modes and runtime behavior, see [Execution Modes](#4). For distributed training features, see [Distributed Training](#5).

## Overview of Core Systems

PaddlePaddle's architecture is built on three interdependent core systems:

1. **Operator System** ([2.1](#2.1)): Defines the operations (ops) that can be performed, including their semantics, inputs, outputs, and backend implementations.

2. **Tensor System** ([2.2](#2.2)): Provides the data abstraction for multi-dimensional arrays, exposing Python APIs that users interact with and C++ implementations for efficient computation.

3. **PIR - Program Intermediate Representation** ([2.3](#2.3)): Represents computation graphs in an intermediate form suitable for optimization, transformation, and execution across different backends.

These systems work together to enable the framework's functionality: users create and manipulate Tensors through Python APIs, these operations are represented as PIR operations, and the Operator System provides the implementation details and kernel dispatch logic.

## System Architecture and Interactions

```mermaid
graph TB
    subgraph "Python API Layer"
        PaddleTensor["paddle.Tensor"]
        TensorOps["Tensor Operations<br/>manipulation.py<br/>math.py<br/>creation.py"]
    end
    
    subgraph "Operator System"
        OpsYAML["ops.yaml<br/>Operator Definitions"]
        CodeGen["Code Generation<br/>op_gen.py<br/>eager_gen.py"]
        InferMeta["InferMeta Functions<br/>unary.cc<br/>binary.cc<br/>multiary.cc"]
        InferSymShape["InferSymbolicShape<br/>unary_infer_sym.cc<br/>binary_infer_sym.cc"]
    end
    
    subgraph "PIR System"
        PIRProgram["pir::Program"]
        PIROperation["pir::Operation"]
        PIRValue["pir::Value"]
        Dialect["paddle::dialect<br/>pd_op namespace"]
    end
    
    subgraph "Execution and Kernels"
        EagerExecution["Eager Execution<br/>eager_method.cc<br/>_C_ops"]
        KernelFactory["KernelFactory<br/>Kernel Registry"]
        PhiKernels["phi::Kernel<br/>CPU/GPU/XPU"]
    end
    
    subgraph "C++ Tensor Layer"
        DenseTensor["phi::DenseTensor"]
        TensorBase["phi::TensorBase"]
    end
    
    PaddleTensor --> TensorOps
    TensorOps --> EagerExecution
    TensorOps --> PIROperation
    
    OpsYAML --> CodeGen
    CodeGen --> EagerExecution
    CodeGen --> Dialect
    
    PIROperation --> InferMeta
    PIROperation --> InferSymShape
    
    PIRProgram --> PIROperation
    PIROperation --> PIRValue
    
    EagerExecution --> KernelFactory
    KernelFactory --> PhiKernels
    
    PhiKernels --> DenseTensor
    DenseTensor --> TensorBase
    
    PIRValue --> DenseTensor
    PaddleTensor --> DenseTensor
```

**Diagram: Core Systems Architecture and Data Flow**

This diagram shows how user-facing Python APIs connect to the underlying operator definitions, PIR representation, and execution infrastructure. Operations flow from Python through either eager execution or PIR compilation paths, ultimately dispatching to hardware-specific kernels.

**Sources:**
- [python/paddle/__init__.py:1-700]()
- [python/paddle/tensor/manipulation.py:1-100]()
- [paddle/phi/ops/yaml/ops.yaml:1-100]()
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/unary_infer_sym.cc:1-50]()

## Operator Definition and Registration Flow

```mermaid
graph LR
    subgraph "Definition Phase"
        OpsYAML["ops.yaml<br/>Line 10-100<br/>op: abs, add, matmul..."]
        BackwardYAML["backward.yaml<br/>Gradient definitions"]
    end
    
    subgraph "Code Generation"
        OpGenPy["op_gen.py<br/>YAML parser"]
        EagerGen["eager_gen.py<br/>Generates C++ code"]
        OpInfoGen["op_info_gen.py<br/>Generates metadata"]
    end
    
    subgraph "Generated C++ Code"
        PdOpNamespace["paddle::dialect::*Op<br/>pd_op.h/pd_op.cc"]
        EagerAPI["eager/api/<br/>Generated forward funcs"]
        COps["_C_ops module<br/>Python extension"]
    end
    
    subgraph "Runtime Registration"
        OpRegistry["Operation Registry<br/>pir::IrContext"]
        KernelRegistry["KernelFactory<br/>Backend-specific kernels"]
    end
    
    OpsYAML --> OpGenPy
    BackwardYAML --> OpGenPy
    OpGenPy --> EagerGen
    OpGenPy --> OpInfoGen
    
    EagerGen --> PdOpNamespace
    EagerGen --> EagerAPI
    EagerGen --> COps
    
    PdOpNamespace --> OpRegistry
    EagerAPI --> COps
    
    COps --> KernelRegistry
```

**Diagram: From Operator Definition to Runtime Registration**

This diagram illustrates the complete pipeline from YAML-based operator definitions to runtime-available operations. The `ops.yaml` file serves as the single source of truth, from which code generators create both PIR operations and eager execution APIs.

**Sources:**
- [paddle/phi/ops/yaml/ops.yaml:1-296]()
- [python/paddle/tensor/manipulation.py:217-301]() (cast operation example)
- [python/paddle/tensor/math.py:1-133]()

## Tensor System Components

```mermaid
graph TB
    subgraph "Python Layer"
        UserCode["User Code<br/>import paddle<br/>x = paddle.Tensor()"]
        TensorClass["paddle.Tensor<br/>__init__.py:114-171"]
        TensorMethods["Tensor Methods<br/>tensor_patch_methods.py<br/>math_op_patch.py"]
    end
    
    subgraph "Binding Layer"
        PyBind["PyBind11 Bindings<br/>eager_math_op_patch.cc"]
        EagerTensor["core.eager.Tensor<br/>C++ Tensor object"]
    end
    
    subgraph "C++ Implementation"
        PhiDenseTensor["phi::DenseTensor<br/>Multi-dimensional data"]
        TensorMeta["TensorMeta<br/>shape, dtype, layout"]
        Allocation["Allocation<br/>Memory management"]
    end
    
    subgraph "Device Support"
        CPUPlace["CPUPlace"]
        GPUPlace["CUDAPlace"]
        XPUPlace["XPUPlace"]
        CustomPlace["CustomPlace"]
    end
    
    UserCode --> TensorClass
    TensorClass --> TensorMethods
    TensorMethods --> PyBind
    PyBind --> EagerTensor
    
    EagerTensor --> PhiDenseTensor
    PhiDenseTensor --> TensorMeta
    PhiDenseTensor --> Allocation
    
    Allocation --> CPUPlace
    Allocation --> GPUPlace
    Allocation --> XPUPlace
    Allocation --> CustomPlace
```

**Diagram: Tensor System Layers**

The Tensor system provides a unified abstraction across Python and C++ layers. Python `paddle.Tensor` objects wrap C++ `phi::DenseTensor` objects, which manage the actual data storage and metadata across different hardware backends.

**Sources:**
- [python/paddle/__init__.py:111-171]() (Tensor class definition)
- [python/paddle/base/dygraph/tensor_patch_methods.py:1-100]()
- [python/paddle/pir/math_op_patch.py:1-50]()

## PIR Program Structure

```mermaid
graph TB
    subgraph "PIR Core Classes"
        PIRProgram["pir::Program<br/>Top-level container"]
        PIRBlock["pir::Block<br/>Basic block with ops"]
        PIROperation["pir::Operation<br/>Single operation"]
        PIRValue["pir::Value<br/>SSA value"]
        PIRType["pir::Type<br/>Type system"]
    end
    
    subgraph "Operation Attributes"
        OpInfo["OpInfo<br/>Operation metadata"]
        Attributes["Attributes<br/>pir::StrAttribute<br/>pir::Int32Attribute<br/>pir::ArrayAttribute"]
        Operands["Operands<br/>Input values"]
        Results["Results<br/>Output values"]
    end
    
    subgraph "Dialect Operations"
        PdDialect["paddle::dialect<br/>pd_op namespace"]
        AbsOp["AbsOp<br/>ops.yaml:10-22"]
        AddOp["AddOp<br/>Element-wise addition"]
        MatmulOp["MatmulOp<br/>Matrix multiplication"]
    end
    
    subgraph "Interfaces"
        InferSymShape["InferSymbolicShapeInterface<br/>Dynamic shape analysis"]
        LayoutTransform["LayoutTransformationInterface<br/>Layout conversion"]
        ElementWise["UnaryElementWiseTrait<br/>BinaryElementWiseTrait"]
    end
    
    PIRProgram --> PIRBlock
    PIRBlock --> PIROperation
    PIROperation --> PIRValue
    PIROperation --> PIRType
    
    PIROperation --> OpInfo
    PIROperation --> Attributes
    PIROperation --> Operands
    PIROperation --> Results
    
    PdDialect --> AbsOp
    PdDialect --> AddOp
    PdDialect --> MatmulOp
    
    AbsOp --> InferSymShape
    AbsOp --> LayoutTransform
    AbsOp --> ElementWise
    
    PIRValue --> PIRType
```

**Diagram: PIR Program Representation Structure**

PIR uses a hierarchical structure where Programs contain Blocks, Blocks contain Operations, and Operations produce and consume Values. Each operation is defined in a dialect (like `paddle::dialect`) and can implement various interfaces for optimization and transformation.

**Sources:**
- [paddle/phi/ops/yaml/ops.yaml:10-23]() (abs operation definition)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/unary_infer_sym.cc:1-50]()
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/same_operands_result.h:1-50]()

## Shape Inference System

Shape inference is a critical component that determines output tensor shapes from input shapes and operation attributes. PaddlePaddle supports both static and symbolic (dynamic) shape inference.

```mermaid
graph LR
    subgraph "Shape Inference APIs"
        InferMetaFunc["InferMeta Functions<br/>unary.cc<br/>binary.cc<br/>multiary.cc"]
        InferSymbolic["InferSymbolicShape<br/>Interface methods"]
    end
    
    subgraph "Shape Representation"
        TensorShape["TensorShapeOrDataDimExprs<br/>Concrete shape"]
        SymbolicShape["symbol::DimExpr<br/>Symbolic dimensions"]
        ShapeConstraints["ConstraintsManager<br/>Shape relationships"]
    end
    
    subgraph "Analysis Context"
        InferContext["InferSymbolicShapeContext<br/>Shape analysis state"]
        ShapeAnalysis["ShapeConstraintIRAnalysis<br/>Global shape info"]
    end
    
    subgraph "Example Operations"
        UnaryOps["Unary: abs, relu, tanh<br/>unary_infer_sym.cc"]
        BinaryOps["Binary: add, matmul<br/>binary_infer_sym.cc"]
        MultiaryOps["Multiary: concat, stack<br/>multiary_infer_sym.cc"]
    end
    
    InferMetaFunc --> TensorShape
    InferSymbolic --> SymbolicShape
    
    SymbolicShape --> ShapeConstraints
    TensorShape --> ShapeConstraints
    
    InferContext --> ShapeAnalysis
    ShapeConstraints --> ShapeAnalysis
    
    UnaryOps --> InferSymbolic
    BinaryOps --> InferSymbolic
    MultiaryOps --> InferSymbolic
```

**Diagram: Shape Inference Architecture**

The shape inference system operates at two levels: `InferMeta` for static shape inference and `InferSymbolicShape` for dynamic shapes. Symbolic shapes use `symbol::DimExpr` to represent dimensions that may not be known at compile time.

**Sources:**
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/unary_infer_sym.cc:1-276]()
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/binary_infer_sym.cc:1-196]()
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/multiary_infer_sym.cc:1-333]()

## Operator Definition Structure

Each operator in PaddlePaddle is defined in `ops.yaml` with a specific schema that includes inputs, outputs, kernel information, and metadata functions.

### Example: Abs Operation

```yaml
- op : abs
  args : (Tensor x)
  output : Tensor(out)
  infer_meta :
    func : RealAndImagInferMeta
    spmd_rule : ElementwiseUnaryInferSpmd
  kernel :
    func : abs
    data_type : x
  inplace: (x -> out)
  backward : abs_grad
  interfaces : paddle::dialect::InferSymbolicShapeInterface, paddle::dialect::LayoutTransformationInterface
  traits: pir::UnaryElementWiseTrait
```

**Key Components:**

| Component | Purpose | Example Value |
|-----------|---------|---------------|
| `op` | Operation name | `abs` |
| `args` | Input tensors and attributes | `(Tensor x)` |
| `output` | Output tensors | `Tensor(out)` |
| `infer_meta` | Shape/type inference function | `RealAndImagInferMeta` |
| `kernel` | Backend implementation function | `abs` |
| `inplace` | In-place optimization mapping | `(x -> out)` |
| `backward` | Gradient operation | `abs_grad` |
| `interfaces` | PIR interfaces implemented | `InferSymbolicShapeInterface` |
| `traits` | Operation properties | `UnaryElementWiseTrait` |

**Sources:**
- [paddle/phi/ops/yaml/ops.yaml:10-22]()
- [paddle/phi/ops/yaml/ops.yaml:920-933]() (cast operation)

## Tensor API Organization

The Python Tensor API is organized into multiple modules, each providing specific functionality:

### Tensor Creation
- Location: [python/paddle/tensor/creation.py]()
- Functions: `zeros`, `ones`, `full`, `arange`, `linspace`, `eye`, `empty`
- Creates new tensors with specific values or patterns

### Tensor Manipulation
- Location: [python/paddle/tensor/manipulation.py]()
- Functions: `reshape`, `transpose`, `concat`, `split`, `squeeze`, `unsqueeze`, `cast`, `slice`
- Transforms tensor shapes and layouts

### Tensor Math Operations
- Location: [python/paddle/tensor/math.py]()
- Functions: `add`, `subtract`, `multiply`, `divide`, `matmul`, `sum`, `mean`, `abs`, `sin`, `cos`
- Mathematical operations on tensors

### Linear Algebra
- Location: [python/paddle/tensor/linalg.py]()
- Functions: `matmul`, `bmm`, `dot`, `norm`, `cholesky`, `svd`, `eig`
- Advanced linear algebra operations

**Sources:**
- [python/paddle/tensor/__init__.py:1-180]()
- [python/paddle/tensor/creation.py:1-100]()
- [python/paddle/tensor/manipulation.py:1-100]()
- [python/paddle/tensor/math.py:1-133]()
- [python/paddle/tensor/linalg.py:1-100]()

## Integration: From Python API to Kernel Execution

The following table shows how a user operation flows through the core systems:

| Stage | Component | Code Entity | Purpose |
|-------|-----------|-------------|---------|
| 1. User API | Python Tensor method | `paddle.Tensor.abs()` | User-facing interface |
| 2. Python Binding | PyBind wrapper | `_C_ops.abs()` | Bridge to C++ |
| 3. Eager Execution | Generated C++ code | `eager_method.cc` | Dynamic graph execution |
| 4. Kernel Dispatch | Kernel factory | `KernelFactory::SelectKernel()` | Backend selection |
| 5. Kernel Execution | Backend kernel | `phi::kernels::abs_kernel()` | Hardware computation |
| 6. PIR (Alternative) | IR operation | `paddle::dialect::AbsOp` | Static graph representation |

### Code Flow Example: abs() Operation

```mermaid
sequenceDiagram
    participant User as User Code
    participant Tensor as paddle.Tensor
    participant COps as _C_ops
    participant Eager as eager_method.cc
    participant Factory as KernelFactory
    participant Kernel as phi::kernels
    participant Device as Hardware
    
    User->>Tensor: x.abs()
    Tensor->>COps: _C_ops.abs(x)
    COps->>Eager: eager_api::abs()
    Eager->>Factory: SelectKernel("abs", KernelKey)
    Factory->>Kernel: abs_kernel()
    Kernel->>Device: Execute on CPU/GPU/XPU
    Device->>Kernel: Return result
    Kernel->>Eager: phi::DenseTensor
    Eager->>COps: core.eager.Tensor
    COps->>Tensor: paddle.Tensor
    Tensor->>User: Result tensor
```

**Diagram: End-to-End Execution Flow for abs() Operation**

This sequence diagram shows the complete execution path from Python user code through the operator system to hardware execution and back.

**Sources:**
- [python/paddle/tensor/math.py:76-122]() (abs import)
- [paddle/phi/ops/yaml/ops.yaml:10-22]() (abs operation definition)
- [paddle/fluid/pir/dialect/operator/interface/infer_symbolic_shape/same_operands_result.cc:34]()

## Relationship to Other Systems

The core systems provide the foundation for higher-level features:

- **Automatic Differentiation** ([3](#3)): Uses operator backward definitions from `ops.yaml` and constructs gradient computation graphs using PIR operations
- **Execution Modes** ([4](#4)): Eager mode uses direct kernel dispatch, while static/JIT modes compile to optimized PIR programs
- **Distributed Training** ([5](#5)): Extends operators with SPMD rules (defined in `ops.yaml`) and uses PIR passes for program partitioning
- **Inference Optimization** ([6](#6)): Applies PIR transformation passes to optimize programs, including operator fusion and precision conversion
- **Hardware Backends** ([7](#7)): Kernel implementations in `phi::kernels` support different hardware through the operator system's kernel registration

**Sources:**
- [paddle/phi/ops/yaml/ops.yaml:1-296]() (operator definitions with backward, spmd_rule)
- [python/paddle/__init__.py:1-700]() (API organization)

---

