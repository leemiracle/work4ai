<!-- source: DeepWiki mcp.deepwiki.com · repo NervanaSystems/ngraph · page 7 Testing and Development Tools · fetched 2026-11-17 -->

# Testing and Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/src/ngraph/impl/__init__.py](python/src/ngraph/impl/__init__.py)
- [python/src/ngraph/runtime.py](python/src/ngraph/runtime.py)
- [python/src/pyngraph/function.cpp](python/src/pyngraph/function.cpp)
- [python/src/pyngraph/node.cpp](python/src/pyngraph/node.cpp)
- [python/src/pyngraph/runtime/backend.cpp](python/src/pyngraph/runtime/backend.cpp)
- [python/src/pyngraph/runtime/executable.cpp](python/src/pyngraph/runtime/executable.cpp)
- [src/ngraph/builder/reshape.cpp](src/ngraph/builder/reshape.cpp)
- [src/ngraph/frontend/onnx_import/op/hardmax.cpp](src/ngraph/frontend/onnx_import/op/hardmax.cpp)
- [src/ngraph/runtime/cpu/unit_test.manifest](src/ngraph/runtime/cpu/unit_test.manifest)
- [src/ngraph/runtime/gcpu/unit_test.manifest](src/ngraph/runtime/gcpu/unit_test.manifest)
- [src/ngraph/runtime/interpreter/unit_test.manifest](src/ngraph/runtime/interpreter/unit_test.manifest)
- [test/models/onnx/flatten.prototxt](test/models/onnx/flatten.prototxt)
- [test/onnx/onnx_import.in.cpp](test/onnx/onnx_import.in.cpp)
- [test/onnx/onnx_import_dyn_shapes.in.cpp](test/onnx/onnx_import_dyn_shapes.in.cpp)
- [test/onnx/onnx_import_reshape.in.cpp](test/onnx/onnx_import_reshape.in.cpp)
- [test/util/test_case.cpp](test/util/test_case.cpp)
- [test/util/test_case.hpp](test/util/test_case.hpp)

</details>



This document covers the comprehensive testing infrastructure and development tools used in nGraph. It explains the test execution framework, backend validation systems, and tools for model testing and debugging. For information about the build system infrastructure, see [Build and Infrastructure](#6). For details about specific backend implementations being tested, see [Backend and Execution](#5).

## Testing Infrastructure Overview

The nGraph testing system is built around a multi-layered architecture that supports testing across different backends, data types, and execution modes. The core framework provides unified interfaces for test execution while allowing backend-specific customizations and exclusions.

```mermaid
graph TB
    subgraph "Test Execution Layer"
        TestCase["NgraphTestCase"]
        TestRunner["Test Runner"]
        Manifest["Test Manifests"]
    end
    
    subgraph "Test Content Layer"
        ONNXTests["ONNX Import Tests"]
        UnitTests["Unit Tests"]
        DynShapeTests["Dynamic Shape Tests"]
        BackendTests["Backend-Specific Tests"]
    end
    
    subgraph "Backend Validation Layer"
        CPUBackend["CPU Backend Tests"]
        InterpreterBackend["Interpreter Tests"]
        GCPUBackend["GCPU Tests"]
        MLIRBackend["MLIR Tests"]
    end
    
    subgraph "Infrastructure Layer"
        Backends["Runtime Backends"]
        Functions["nGraph Functions"]
        Tensors["Tensor Operations"]
    end
    
    TestCase --> TestRunner
    Manifest --> TestRunner
    
    ONNXTests --> TestCase
    UnitTests --> TestCase
    DynShapeTests --> TestCase
    BackendTests --> TestCase
    
    CPUBackend --> BackendTests
    InterpreterBackend --> BackendTests
    GCPUBackend --> BackendTests
    MLIRBackend --> BackendTests
    
    TestRunner --> Backends
    TestCase --> Functions
    TestCase --> Tensors
    
    style TestCase fill:#e1f5fe
    style ONNXTests fill:#f3e5f5
    style CPUBackend fill:#e8f5e8
```

**Testing Architecture Overview**

Sources: [test/util/test_case.hpp:41-295](), [test/onnx/onnx_import.in.cpp:1-100](), [src/ngraph/runtime/cpu/unit_test.manifest:1-215]()

## Core Testing Framework

### NgraphTestCase Class

The `NgraphTestCase` class serves as the primary testing interface, providing a unified way to execute nGraph functions with various inputs and validate outputs across different backends.

```mermaid
graph LR
    subgraph "Test Setup"
        Function["Function Input"]
        Backend["Backend Selection"]
        Mode["BackendMode"]
    end
    
    subgraph "NgraphTestCase"
        Constructor["NgraphTestCase()"]
        AddInput["add_input()"]
        AddOutput["add_expected_output()"]
        Run["run()"]
        Compare["compare_values()"]
    end
    
    subgraph "Execution"
        Executable["Executable"]
        Tensors["Input/Output Tensors"]
        Results["Test Results"]
    end
    
    Function --> Constructor
    Backend --> Constructor
    Mode --> Constructor
    
    Constructor --> AddInput
    AddInput --> AddOutput
    AddOutput --> Run
    Run --> Compare
    
    Run --> Executable
    Executable --> Tensors
    Tensors --> Results
    Compare --> Results
```

**NgraphTestCase Execution Flow**

The testing framework supports both static and dynamic execution modes through the `BackendMode` enumeration:

- **STATIC**: Uses fixed shapes known at compile time
- **DYNAMIC**: Supports runtime shape determination for dynamic graphs

Key methods include:
- `add_input<T>()`: Adds typed input data with shape validation
- `add_expected_output<T>()`: Defines expected results for comparison
- `run()`: Executes the test and validates outputs with configurable tolerance
- `dump_results()`: Debug utility for printing expected vs actual values

Sources: [test/util/test_case.hpp:41-295](), [test/util/test_case.cpp:22-114]()

### Test Data Management

The framework provides flexible input/output management supporting multiple data types and shapes:

```mermaid
graph TB
    subgraph "Input Management"
        AddInputShape["add_input(shape, values)"]
        AddInputAuto["add_input(values)"]
        AddInputFile["add_input_from_file()"]
        AddMultiple["add_multiple_inputs()"]
    end
    
    subgraph "Type System"
        TypeMap["Value Comparators Map"]
        FloatComp["Float Comparator"]
        IntComp["Integer Comparator"]
        ClassComp["Class Comparator"]
    end
    
    subgraph "Output Validation"
        AddExpected["add_expected_output()"]
        ShapeCheck["Shape Validation"]
        ValueCheck["Value Comparison"]
        ToleranceCheck["Tolerance Checking"]
    end
    
    AddInputShape --> TypeMap
    AddInputAuto --> TypeMap
    AddInputFile --> TypeMap
    AddMultiple --> TypeMap
    
    TypeMap --> FloatComp
    TypeMap --> IntComp
    TypeMap --> ClassComp
    
    AddExpected --> ShapeCheck
    ShapeCheck --> ValueCheck
    ValueCheck --> ToleranceCheck
```

**Test Data Type Support Matrix**

| Element Type | Comparator | Special Handling |
|--------------|------------|------------------|
| `f16`, `bf16` | Class-based | Cast to double for comparison |
| `f32`, `f64` | Floating-point | Tolerance-based comparison |
| `i8`, `i16`, `i32`, `i64` | Integer | Exact match |
| `u8`, `u16`, `u32`, `u64` | Integer | Exact match |
| `boolean` | Character | Exact match |

Sources: [test/util/test_case.hpp:258-281](), [test/util/test_case.cpp:193-252]()

## ONNX Model Testing

### Template-Based Test Generation

The ONNX testing system uses template files that are processed to generate backend-specific tests. This allows the same test logic to be applied across multiple execution engines.

```mermaid
graph LR
    subgraph "Template System"
        Template["onnx_import.in.cpp"]
        Variables["${BACKEND_NAME}"]
        Manifest["${MANIFEST}"]
    end
    
    subgraph "Generated Tests"
        CPUTests["CPU_onnx_import.cpp"]
        InterpreterTests["INTERPRETER_onnx_import.cpp"]
        MLIRTests["MLIR_onnx_import.cpp"]
    end
    
    subgraph "Test Categories"
        CoreTests["Core ONNX Tests"]
        OperatorTests["Operator Tests"]
        DynamicTests["Dynamic Shape Tests"]
        ModelTests["Model Import Tests"]
    end
    
    Template --> CPUTests
    Template --> InterpreterTests
    Template --> MLIRTests
    
    Variables --> Template
    Manifest --> Template
    
    CPUTests --> CoreTests
    CPUTests --> OperatorTests
    InterpreterTests --> DynamicTests
    MLIRTests --> ModelTests
```

**ONNX Template Test Generation**

The template system includes several test categories:

**Core Tests**: Basic functionality like model import, output names validation, and custom operator registration
**Operator Tests**: Comprehensive coverage of ONNX operators including `Add`, `Softmax`, `MatMul`, `Reshape`, etc.
**Dynamic Shape Tests**: Tests specifically for models with dynamic input shapes
**Model Validation**: End-to-end model import and execution validation

Sources: [test/onnx/onnx_import.in.cpp:59-440](), [test/onnx/onnx_import_dyn_shapes.in.cpp:45-190]()

### Dynamic Shape Testing

Dynamic shape testing validates nGraph's ability to handle models with runtime-determined shapes:

```mermaid
graph TB
    subgraph "Dynamic Shape Test Setup"
        DynModel["Dynamic Shape Model"]
        TestCase["NgraphTestCase"]
        DynMode["BackendMode::DYNAMIC"]
    end
    
    subgraph "Shape Validation"
        PartialShape["PartialShape Input"]
        ShapeInference["Shape Inference"]
        RuntimeShape["Runtime Shape Resolution"]
    end
    
    subgraph "Execution Modes"
        StaticExec["Static Execution"]
        DynamicExec["Dynamic Execution"]
        ValidateCall["call_with_validate()"]
    end
    
    DynModel --> TestCase
    DynMode --> TestCase
    
    TestCase --> PartialShape
    PartialShape --> ShapeInference
    ShapeInference --> RuntimeShape
    
    RuntimeShape --> StaticExec
    RuntimeShape --> DynamicExec
    DynamicExec --> ValidateCall
```

**Dynamic Shape Test Framework**

Key dynamic shape test patterns:
- Models with `{?, 2}` partial shapes for batch dimension flexibility
- Rank-dynamic inputs with fully unknown shapes
- Mixed static/dynamic dimension testing
- Cross-backend validation of dynamic behavior

Sources: [test/onnx/onnx_import_dyn_shapes.in.cpp:45-190](), [test/util/test_case.hpp:33-39]()

## Backend Testing and Manifests

### Test Exclusion System

Each backend maintains a manifest file listing tests that should be excluded due to unsupported features, known issues, or platform-specific limitations.

```mermaid
graph TB
    subgraph "Manifest Structure"
        CPUManifest["cpu/unit_test.manifest"]
        InterpreterManifest["interpreter/unit_test.manifest"]
        GCPUManifest["gcpu/unit_test.manifest"]
    end
    
    subgraph "Exclusion Categories"
        NotImplemented["Not Implemented"]
        PlatformIssues["Platform Issues"]
        DataTypeSupport["Data Type Limitations"]
        DynamicShapeIssues["Dynamic Shape Issues"]
    end
    
    subgraph "Test Categories"
        CoreOps["Core Operations"]
        ONNXOps["ONNX Operations"]
        BackendSpecific["Backend-Specific"]
        FusionOps["Fusion Operations"]
    end
    
    CPUManifest --> NotImplemented
    InterpreterManifest --> PlatformIssues
    GCPUManifest --> DataTypeSupport
    
    NotImplemented --> CoreOps
    PlatformIssues --> ONNXOps
    DataTypeSupport --> BackendSpecific
    DynamicShapeIssues --> FusionOps
```

**Backend Test Exclusion Categories**

Common exclusion patterns across backends:

**CPU Backend Exclusions**:
- Shape operations (`shape_of_*`)
- Floating-point precision issues (`max_3d_to_scalar_int32`)
- ONNX dynamic operations (`onnx_top_k_opset_10`)
- Data type limitations (`clamp_float16_*`, `clamp_bfloat16_*`)

**Interpreter Backend Exclusions**:
- Dynamic shape operations
- Backend-specific optimizations
- Operations requiring evaluation (`non_zero_*`)

**GCPU Backend Exclusions**:
- Limited operation set
- Quantization operations
- Complex data type operations

Sources: [src/ngraph/runtime/cpu/unit_test.manifest:1-215](), [src/ngraph/runtime/interpreter/unit_test.manifest:1-164](), [src/ngraph/runtime/gcpu/unit_test.manifest:1-17]()

### Backend-Specific Test Categories

```mermaid
graph LR
    subgraph "CPU Backend Tests"
        CPUCore["Core Operations"]
        CPUFusion["Fusion Passes"]
        CPUMLIR["MLIR Integration"]
        CPUCodegen["Code Generation"]
    end
    
    subgraph "Interpreter Backend Tests"
        InterpCore["Reference Implementation"]
        InterpDynamic["Dynamic Shapes"]
        InterpONNX["ONNX Validation"]
    end
    
    subgraph "Test Infrastructure"
        TestManifest["Test Manifests"]
        TestExecution["Test Execution"]
        ResultValidation["Result Validation"]
    end
    
    CPUCore --> TestManifest
    CPUFusion --> TestManifest
    InterpCore --> TestManifest
    InterpDynamic --> TestManifest
    
    TestManifest --> TestExecution
    TestExecution --> ResultValidation
```

**Backend Test Organization**

The manifest system organizes tests by:
- **Operation categories**: Core math, shape manipulation, data movement
- **Backend capabilities**: Static vs dynamic shape support
- **Data type support**: FP16, BF16, integer types
- **Platform limitations**: CI build vs local execution differences

Sources: [src/ngraph/runtime/cpu/unit_test.manifest:6-68](), [src/ngraph/runtime/interpreter/unit_test.manifest:73-160]()

## Python Testing Integration

### Runtime Testing Support

The Python bindings provide comprehensive testing support through the runtime system:

```mermaid
graph TB
    subgraph "Python Test Interface"
        Runtime["ngraph.runtime()"]
        Computation["Computation"]
        BackendMode["BackendMode Enum"]
    end
    
    subgraph "Function Creation"
        PyFunction["Function"]
        PyNode["Node"]
        Parameters["Parameters"]
        Results["Results"]
    end
    
    subgraph "Execution Support"
        StaticBackend["Static Backend"]
        DynamicBackend["Dynamic Backend"]
        TensorManagement["Tensor Management"]
        Validation["Shape/Type Validation"]
    end
    
    Runtime --> Computation
    BackendMode --> Runtime
    
    PyFunction --> Computation
    PyNode --> PyFunction
    Parameters --> PyFunction
    Results --> PyFunction
    
    Computation --> StaticBackend
    Computation --> DynamicBackend
    StaticBackend --> TensorManagement
    DynamicBackend --> TensorManagement
    TensorManagement --> Validation
```

**Python Testing Components**

Key Python testing capabilities:
- **Backend abstraction**: `Backend.create()` and `Backend.create_dynamic()`
- **Function wrapping**: Conversion between Python and C++ function representations
- **Dynamic tensor support**: `create_dynamic_tensor()` for runtime shape determination
- **Type system integration**: Automatic NumPy to nGraph type conversion

Sources: [python/src/ngraph/runtime.py:38-169](), [python/src/pyngraph/runtime/backend.cpp:27-63]()

### Test Execution Patterns

```mermaid
graph LR
    subgraph "Test Data Setup"
        InputData["NumPy Arrays"]
        ExpectedOutput["Expected Results"]
        ShapeInfo["Shape Information"]
    end
    
    subgraph "Execution"
        CreateTensors["create_tensor()"]
        WriteData["write() to tensors"]
        CallFunction["executable.call()"]
        ReadResults["read() from tensors"]
    end
    
    subgraph "Validation"
        TypeConversion["Type Conversion"]
        ShapeValidation["Shape Validation"]
        ValueComparison["Value Comparison"]
    end
    
    InputData --> CreateTensors
    ShapeInfo --> CreateTensors
    CreateTensors --> WriteData
    WriteData --> CallFunction
    CallFunction --> ReadResults
    
    ReadResults --> TypeConversion
    ExpectedOutput --> ShapeValidation
    TypeConversion --> ValueComparison
```

**Python Test Execution Flow**

The Python testing framework handles:
- **Automatic type conversion**: Between NumPy dtypes and nGraph element types
- **Shape validation**: Ensuring input compatibility with function parameters
- **Memory management**: Efficient tensor creation and data transfer
- **Error handling**: Comprehensive validation with descriptive error messages

Sources: [python/src/ngraph/runtime.py:107-169](), [python/src/pyngraph/function.cpp:29-109]()

---

