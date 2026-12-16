<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/torch-mlir · page 5 End-to-End Testing · fetched 2026-11-17 -->

# End-to-End Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/request_permissions.yml](.github/ISSUE_TEMPLATE/request_permissions.yml)
- [build_tools/write_env_file.sh](build_tools/write_env_file.sh)
- [docs/adding_an_e2e_test.md](docs/adding_an_e2e_test.md)
- [docs/code_owners.md](docs/code_owners.md)
- [docs/development.md](docs/development.md)
- [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td](include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td)
- [lib/Conversion/TorchToLinalg/TorchToLinalg.cpp](lib/Conversion/TorchToLinalg/TorchToLinalg.cpp)
- [lib/Conversion/TorchToLinalg/Uncategorized.cpp](lib/Conversion/TorchToLinalg/Uncategorized.cpp)
- [lib/Dialect/Torch/IR/TorchOps.cpp](lib/Dialect/Torch/IR/TorchOps.cpp)
- [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp](lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp)
- [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp](lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp)
- [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp](lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp)
- [lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp](lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp)
- [projects/pt1/e2e_testing/xfail_sets.py](projects/pt1/e2e_testing/xfail_sets.py)
- [projects/pt1/python/torch_mlir/dynamo.py](projects/pt1/python/torch_mlir/dynamo.py)
- [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py](projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py)
- [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py](projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py)
- [projects/pt1/python/torch_mlir_e2e_test/linalg_on_tensors_backends/refbackend.py](projects/pt1/python/torch_mlir_e2e_test/linalg_on_tensors_backends/refbackend.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/diagonal.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/diagonal.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/elementwise.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/elementwise.py)
- [python/torch_mlir/extras/fx_decomp_util.py](python/torch_mlir/extras/fx_decomp_util.py)
- [python/torch_mlir/extras/fx_importer.py](python/torch_mlir/extras/fx_importer.py)
- [python/torch_mlir/fx.py](python/torch_mlir/fx.py)
- [pytorch-hash.txt](pytorch-hash.txt)
- [pytorch-requirements.txt](pytorch-requirements.txt)
- [test/Conversion/TorchOnnxToTorch/ops/if.mlir](test/Conversion/TorchOnnxToTorch/ops/if.mlir)
- [test/Dialect/Torch/canonicalize.mlir](test/Dialect/Torch/canonicalize.mlir)
- [test/Dialect/Torch/decompose-complex-ops.mlir](test/Dialect/Torch/decompose-complex-ops.mlir)
- [test/Dialect/Torch/maximize-value-semantics.mlir](test/Dialect/Torch/maximize-value-semantics.mlir)
- [test/python/fx_importer/basic_test.py](test/python/fx_importer/basic_test.py)
- [test/python/fx_importer/custom_op_test.py](test/python/fx_importer/custom_op_test.py)
- [test/python/fx_importer/symbolic_shape_expr_test.py](test/python/fx_importer/symbolic_shape_expr_test.py)
- [test/python/fx_importer/v2.3/mutation_import.py](test/python/fx_importer/v2.3/mutation_import.py)
- [test/python/fx_importer/v2.3/types_test.py](test/python/fx_importer/v2.3/types_test.py)
- [torchvision-requirements.txt](torchvision-requirements.txt)

</details>



## Purpose and Scope

The End-to-End Testing system in torch-mlir provides comprehensive validation of the entire compilation pipeline from PyTorch models to various backend targets. This system ensures that PyTorch operations can be successfully imported, transformed through the Torch dialect, and converted to backend-specific representations while maintaining correctness.

This page covers the test infrastructure, test case management, execution workflows, and backend validation strategies. For information about the core Torch dialect operations being tested, see [Torch Dialect](#2.1). For details about backend conversion implementations, see [Conversion Pipelines](#4).

## System Architecture

The end-to-end testing system validates the complete torch-mlir pipeline across multiple dimensions:

```mermaid
graph TD
    subgraph "Test Input Sources"
        A["PyTorch Test Models"]
        B["Annotated Test Cases"]
        C["Reference Implementations"]
    end
    
    subgraph "Test Execution Engine"
        D["torch_mlir_e2e_test"]
        E["TestUtils"]
        F["Test Registry"]
    end
    
    subgraph "Expected Failure Management"
        G["xfail_sets.py"]
        H["LINALG_XFAIL_SET"]
        I["TORCHDYNAMO_XFAIL_SET"]
        J["FX_IMPORTER_XFAIL_SET"]
        K["FX_IMPORTER_STABLEHLO_XFAIL_SET"]
    end
    
    subgraph "Backend Validation"
        L["Linalg Backend Tests"]
        M["TOSA Backend Tests"]
        N["StableHLO Backend Tests"]
        O["RefBackend Tests"]
    end
    
    subgraph "Test Results"
        P["Pass/Fail Status"]
        Q["Performance Metrics"]
        R["Coverage Analysis"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    G --> H
    G --> I
    G --> J
    G --> K
    H --> L
    I --> L
    J --> L
    K --> N
    L --> P
    M --> P
    N --> P
    O --> P
    P --> Q
    P --> R
```

**Test Architecture Overview**

Sources: [projects/pt1/e2e_testing/xfail_sets.py:1-44](), [projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py:1-20]()

## Test Case Management

### Expected Failure Sets

The testing system uses a sophisticated expected failure tracking mechanism through `xfail_sets.py`. This allows the system to maintain comprehensive test coverage while acknowledging known limitations across different backends and configurations.

```mermaid
graph LR
    subgraph "Configuration Sets"
        A["LINALG_XFAIL_SET"]
        B["TORCHDYNAMO_XFAIL_SET"]
        C["FX_IMPORTER_XFAIL_SET"]
        D["FX_IMPORTER_STABLEHLO_XFAIL_SET"]
        E["LINALG_CRASHING_SET"]
        F["TORCHDYNAMO_CRASHING_SET"]
    end
    
    subgraph "Test Categories"
        G["Unsupported Operations"]
        H["Dynamic Shape Issues"]
        I["Type Conversion Problems"]
        J["Backend Limitations"]
        K["Import Path Failures"]
    end
    
    A --> G
    A --> H
    B --> I
    B --> K
    C --> G
    C --> J
    D --> H
    D --> J
    E --> I
    F --> K
```

**Expected Failure Management System**

The main categories of expected failures include:

- **Linalg Backend Issues**: Operations like `InterpolateDynamicModule_sizes_bilinear` fail due to unsupported `aten.upsample_[mode/dims].vec` operations
- **TorchDynamo Limitations**: Data-dependent operations and certain scalar conversions that TorchDynamo cannot trace
- **FX Importer Restrictions**: Complex operations requiring symbolic shape expressions or advanced mutation handling
- **Backend-Specific Failures**: Operations that work in one backend but not others due to implementation differences

Sources: [projects/pt1/e2e_testing/xfail_sets.py:18-44](), [projects/pt1/e2e_testing/xfail_sets.py:92-350]()

### Test Case Structure

Test cases follow a standardized pattern using decorators and annotations:

```mermaid
graph TD
    subgraph "Test Case Definition"
        A["torch.nn.Module"]
        B["@export decorator"]
        C["@annotate_args decorator"]
        D["forward method"]
    end
    
    subgraph "Registration System"
        E["@register_test_case"]
        F["module_factory"]
        G["TestUtils"]
    end
    
    subgraph "Execution Context"
        H["Input Generation"]
        I["Reference Computation"]
        J["Backend Compilation"]
        K["Result Validation"]
    end
    
    A --> B
    B --> C
    C --> D
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
```

**Test Case Registration and Execution Flow**

Sources: [projects/pt1/python/torch_mlir_e2e_test/test_suite/elementwise.py:22-40](), [projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py:40-60]()

## Test Execution Pipeline

### Frontend Import Testing

The system validates multiple import paths from PyTorch to the Torch dialect:

```mermaid
graph LR
    subgraph "Import Pathways"
        A["torch.export.ExportedProgram"]
        B["torch.fx.GraphModule"]
        C["TorchScript"]
        D["ONNX Models"]
    end
    
    subgraph "Import Infrastructure"
        E["FxImporter"]
        F["JIT IR Importer"]
        G["ONNX Importer"]
    end
    
    subgraph "Validation Points"
        H["Import Success"]
        I["Type Preservation"]
        J["Shape Inference"]
        K["Operation Mapping"]
    end
    
    A --> E
    B --> E
    C --> F
    D --> G
    E --> H
    F --> H
    G --> H
    H --> I
    I --> J
    J --> K
```

**Import Validation Architecture**

The testing validates that each import path correctly:
- Preserves PyTorch operation semantics
- Maintains tensor shapes and types
- Handles dynamic shapes appropriately
- Maps operations to correct Torch dialect ops

Sources: [projects/pt1/e2e_testing/xfail_sets.py:401-523](), [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:271-292]()

### Backend Conversion Testing

Each backend conversion path has dedicated test validation:

```mermaid
graph TD
    subgraph "Torch Dialect Operations"
        A["Generated Torch Ops"]
        B["DecomposeComplexOps"]
        C["MaximizeValueSemantics"]
        D["LowerToBackendContract"]
    end
    
    subgraph "Backend Conversions"
        E["TorchToLinalg"]
        F["TorchToTosa"]
        G["TorchToStablehlo"]
        H["RefBackend"]
    end
    
    subgraph "Backend Contracts"
        I["Linalg-on-Tensors"]
        J["TOSA Operations"]
        K["StableHLO Operations"]
        L["RefBackend Runtime"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    D --> G
    D --> H
    E --> I
    F --> J
    G --> K
    H --> L
```

**Backend Conversion Validation Pipeline**

The system tests each conversion by:
- Ensuring all operations can be lowered to the target backend
- Validating numerical correctness against reference implementations
- Checking performance characteristics where applicable
- Verifying backend contract compliance

Sources: [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:32-35](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp:38-150]()

## Test Infrastructure Components

### Core Testing Utilities

The `torch_mlir_e2e_test` framework provides essential testing infrastructure:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| `TestUtils` | Random tensor generation, test data utilities | Framework modules |
| `@register_test_case` | Test registration and discovery | Test suite modules |
| `@annotate_args` | Type and shape annotation for test inputs | Individual test files |
| `@export` | Marks methods for compilation | Test module definitions |

### Abstract Interpretation Library

The testing system relies heavily on generated shape and dtype functions:

```mermaid
graph LR
    subgraph "Code Generation"
        A["abstract_interp_lib_gen.py"]
        B["torch_ods_gen.py"]
    end
    
    subgraph "Generated Artifacts"
        C["AbstractInterpLibrary.cpp"]
        D["GeneratedTorchOps.td"]
    end
    
    subgraph "Runtime Validation"
        E["Shape Functions"]
        F["Dtype Functions"]
        G["Type Inference"]
    end
    
    A --> C
    B --> D
    C --> E
    C --> F
    D --> G
```

**Abstract Interpretation Testing Pipeline**

The generated functions ensure that:
- Shape transformations are correctly computed
- Dtype promotions follow PyTorch rules
- Type inference handles edge cases properly

Sources: [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:1-20](), [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp:15-25]()

## Backend-Specific Testing

### TOSA Backend Validation

TOSA backend testing focuses on verifying the conversion of Torch operations to TOSA's tensor operator set:

```mermaid
graph TD
    subgraph "TOSA Test Categories"
        A["ConvertAtenUnaryOp"]
        B["ConvertAtenBinaryOp"]
        C["ConvertAtenAddSubOp"]
        D["Quantization Support"]
    end
    
    subgraph "Validation Aspects"
        E["Operation Mapping"]
        F["Type Conversion"]
        G["Shape Broadcast"]
        H["Numerical Accuracy"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
```

**TOSA Backend Test Structure**

TOSA tests validate:
- Correct mapping from Torch operations to TOSA operations
- Proper handling of broadcasting and type conversions
- Support for both floating-point and quantized operations
- Compliance with TOSA specification requirements

Sources: [lib/Conversion/TorchToTosa/TorchToTosa.cpp:42-150](), [test/Conversion/TorchToTosa/basic.mlir:1-50]()

### Linalg Backend Validation

The Linalg backend tests ensure operations can be lowered to Linalg-on-tensors:

- **Decomposition Testing**: Verifies complex operations are properly decomposed
- **Value Semantics**: Ensures non-value tensors are converted to value tensors
- **Shape Analysis**: Validates dynamic shape handling throughout the pipeline
- **Operation Coverage**: Tests comprehensive operation support

Sources: [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp:27-100](), [projects/pt1/e2e_testing/xfail_sets.py:18-44]()

## Test Result Analysis

The testing system provides detailed feedback on:

- **Pass/Fail Status**: Clear indication of which tests pass or fail for each backend
- **Performance Metrics**: Compilation time and runtime performance data
- **Coverage Analysis**: Understanding of which operations and code paths are tested
- **Regression Detection**: Identification of newly failing tests in CI/CD

The expected failure sets allow the project to maintain comprehensive test coverage while providing transparency about known limitations and work-in-progress areas.

Sources: [projects/pt1/e2e_testing/xfail_sets.py:13-16](), [test/Conversion/TorchToTosa/torch-backend-to-tosa-backend-pipeline.mlir:1-30]()

---

