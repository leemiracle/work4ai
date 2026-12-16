<!-- source: DeepWiki mcp.deepwiki.com · repo facebookincubator/AITemplate · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/env.rst](docs/source/reference/env.rst)
- [fx2ait/fx2ait/acc_tracer/acc_ops.py](fx2ait/fx2ait/acc_tracer/acc_ops.py)
- [fx2ait/fx2ait/converters/ait_converters.py](fx2ait/fx2ait/converters/ait_converters.py)
- [fx2ait/fx2ait/converters/utils.py](fx2ait/fx2ait/converters/utils.py)
- [fx2ait/fx2ait/test/converters/test_ait_index_select.py](fx2ait/fx2ait/test/converters/test_ait_index_select.py)
- [fx2ait/fx2ait/test/converters/test_ait_square.py](fx2ait/fx2ait/test/converters/test_ait_square.py)
- [python/aitemplate/_libinfo.py](python/aitemplate/_libinfo.py)
- [python/aitemplate/backend/backend_spec.py](python/aitemplate/backend/backend_spec.py)
- [python/aitemplate/backend/builder.py](python/aitemplate/backend/builder.py)
- [python/aitemplate/backend/codegen.py](python/aitemplate/backend/codegen.py)
- [python/aitemplate/backend/cuda/elementwise/custom_math.cuh](python/aitemplate/backend/cuda/elementwise/custom_math.cuh)
- [python/aitemplate/backend/cuda/target_def.py](python/aitemplate/backend/cuda/target_def.py)
- [python/aitemplate/backend/main_templates.py](python/aitemplate/backend/main_templates.py)
- [python/aitemplate/backend/profiler_runner.py](python/aitemplate/backend/profiler_runner.py)
- [python/aitemplate/backend/rocm/target_def.py](python/aitemplate/backend/rocm/target_def.py)
- [python/aitemplate/backend/target.py](python/aitemplate/backend/target.py)
- [python/aitemplate/compiler/base.py](python/aitemplate/compiler/base.py)
- [python/aitemplate/compiler/compiler.py](python/aitemplate/compiler/compiler.py)
- [python/aitemplate/compiler/model.py](python/aitemplate/compiler/model.py)
- [python/aitemplate/compiler/ops/common/epilogue.py](python/aitemplate/compiler/ops/common/epilogue.py)
- [python/aitemplate/compiler/ops/common/math.py](python/aitemplate/compiler/ops/common/math.py)
- [python/aitemplate/compiler/public/__init__.py](python/aitemplate/compiler/public/__init__.py)
- [python/aitemplate/compiler/transform/constant_folding.py](python/aitemplate/compiler/transform/constant_folding.py)
- [python/aitemplate/compiler/transform/name_graph.py](python/aitemplate/compiler/transform/name_graph.py)
- [python/aitemplate/compiler/transform/profile.py](python/aitemplate/compiler/transform/profile.py)
- [python/aitemplate/frontend/nn/activation.py](python/aitemplate/frontend/nn/activation.py)
- [python/aitemplate/utils/__init__.py](python/aitemplate/utils/__init__.py)
- [python/aitemplate/utils/debug_settings.py](python/aitemplate/utils/debug_settings.py)
- [python/aitemplate/utils/environ.py](python/aitemplate/utils/environ.py)
- [python/aitemplate/utils/import_path.py](python/aitemplate/utils/import_path.py)
- [python/aitemplate/utils/misc.py](python/aitemplate/utils/misc.py)
- [static/csrc/model_container.cpp](static/csrc/model_container.cpp)
- [static/csrc/model_interface.cpp](static/csrc/model_interface.cpp)
- [static/include/model_container.h](static/include/model_container.h)
- [static/include/model_interface.h](static/include/model_interface.h)
- [tests/unittest/backend/test_model_api.py](tests/unittest/backend/test_model_api.py)
- [tests/unittest/compiler/test_symbolic.py](tests/unittest/compiler/test_symbolic.py)
- [tests/unittest/ops/test_activation.py](tests/unittest/ops/test_activation.py)
- [tests/unittest/ops/test_nn_gelu.py](tests/unittest/ops/test_nn_gelu.py)

</details>



AITemplate (AIT) is a unified, Python-based framework for generating high-performance tensor operation code to accelerate AI model inference. It enables efficient deployment of deep learning models by generating optimized C++/CUDA/HIP code from tensor computation graphs, providing significant performance improvements over generic frameworks while maintaining flexibility. This page provides a high-level overview of AITemplate's architecture, core concepts, and compilation pipeline.

## Purpose and Key Features

AITemplate creates highly optimized code for AI model inference with the following key features:

- **Hardware-specific optimization**: Generates specialized code for NVIDIA GPUs (via CUDA) and AMD GPUs (via ROCm)
- **Dynamic shape support**: Handles variable input dimensions through symbolic shape tracking
- **Graph-level optimizations**: Performs operator fusion, constant folding, and memory planning
- **Kernel auto-tuning**: Profiles and selects the optimal kernel implementation for specific hardware and input specifications
- **PyTorch integration**: Seamless conversion from PyTorch models via FX2AIT
- **Unified backend abstractions**: Common interface for different hardware targets

Sources: 
- [python/aitemplate/compiler/compiler.py:148-356](python/aitemplate/compiler/compiler.py:148-356)
- [python/aitemplate/backend/cuda/target_def.py:51-266](python/aitemplate/backend/cuda/target_def.py:51-266)
- [python/aitemplate/compiler/public/__init__.py:15-94](python/aitemplate/compiler/public/__init__.py:15-94)

## High-Level Architecture

```mermaid
flowchart TB
    subgraph "User Model"
        PyTorch["PyTorch Model"]
    end

    subgraph "FX2AIT"
        FXConverter["FX2AIT Converter"]
        OpConverters["Operator Converters"]
    end

    subgraph "AITemplate Compiler"
        IRGraph["AIT Tensor IR"]
        GraphOpt["Graph Optimization"]
        MemPlanner["Memory Planning"]
        Profiler["Kernel Profiler"]
    end

    subgraph "Backend"
        CodeGen["Code Generation"]
        CUDA["CUDA Backend"]
        ROCM["ROCm Backend"]
        BuildSys["Build System"]
    end

    subgraph "Runtime"
        CompiledLib["Compiled .so Library"]
        ModelAPI["Model API"]
    end

    PyTorch --> FXConverter
    FXConverter --> OpConverters
    OpConverters --> IRGraph
    IRGraph --> GraphOpt
    GraphOpt --> Profiler
    Profiler --> MemPlanner
    MemPlanner --> CodeGen
    CodeGen --> CUDA
    CodeGen --> ROCM
    CUDA --> BuildSys
    ROCM --> BuildSys
    BuildSys --> CompiledLib
    CompiledLib --> ModelAPI

    classDef primary fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef secondary fill:#f6f6f6,stroke:#666,stroke-width:1px;
    
    class PyTorch,FXConverter,IRGraph,CodeGen,CompiledLib primary;
    class OpConverters,GraphOpt,Profiler,MemPlanner,CUDA,ROCM,BuildSys,ModelAPI secondary;
```

Sources:
- [python/aitemplate/compiler/compiler.py:148-356](python/aitemplate/compiler/compiler.py:148-356)
- [fx2ait/fx2ait/converters/ait_converters.py:16-102](fx2ait/fx2ait/converters/ait_converters.py:16-102)
- [python/aitemplate/backend/codegen.py:73-131](python/aitemplate/backend/codegen.py:73-131)

## Core Components

### Tensor and Operator System

AITemplate's fundamental abstractions are Tensors and Operators, which form a computation graph:

```mermaid
classDiagram
    Node <|-- IntVar
    Node <|-- Tensor
    Node <|-- Operator
    IntVar <|-- IntImm
    IntVar <|-- JaggedIntVar
    
    class Node {
        +_attrs: Dict
        +pseudo_code(): str
    }
    
    class IntVar {
        +values: List[int]
        +name: str
        +symbolic_value: sympy.Basic
        +lower_bound(): int
        +upper_bound(): int
    }
    
    class IntImm {
        +value(): int
    }
    
    class JaggedIntVar {
        +batch_dim: IntVar
        +jagged_dims: List[JaggedDim]
        +total_length: IntVar
    }
    
    class Tensor {
        +shape: List[IntVar]
        +dtype: str
        +src_ops: Set[Operator]
        +dst_ops: Set[Operator]
        +is_input: bool
        +is_output: bool
    }
    
    class Operator {
        +__call__()
        +_infer_shapes()
        +gen_function()
        +profile()
    }
```

**Key concepts:**

- **Node**: Base class for all graph components with attributes and pseudo-code generation
- **Tensor**: Represents data with shape, dtype, and connections to operators
- **Operator**: Represents a computation that transforms input tensors to output tensors
- **IntVar/IntImm**: Dynamic and static dimension definitions for shapes
- **JaggedIntVar**: Special IntVar for representing jagged tensor dimensions

Sources:
- [python/aitemplate/compiler/base.py:47-637](python/aitemplate/compiler/base.py:47-637)
- [python/aitemplate/compiler/ops/common/epilogue.py:15-23](python/aitemplate/compiler/ops/common/epilogue.py:15-23)

### Compilation Pipeline

The compilation process transforms a model from PyTorch to an optimized binary:

```mermaid
flowchart LR
    PyTorch["PyTorch Model"] --> FX["FX Graph"]
    FX --> FX2AIT["FX2AIT Conversion"]
    FX2AIT --> AITGraph["AIT Tensor IR"]
    AITGraph --> TopoSort["Topological Sort"]
    TopoSort --> BindConst["Bind Constants"]
    BindConst --> RemoveUnused["Remove Unused Ops"]
    RemoveUnused --> RemoveNoOps["Remove No-Ops"]
    RemoveNoOps --> NameGraph["Name Graph"]
    NameGraph --> OptimizeGraph["Optimize Graph"]
    OptimizeGraph --> Profile["Profile Kernels"]
    Profile --> ConstFolding["Constant Folding"]
    ConstFolding --> MemPlanning["Memory Planning"]
    MemPlanning --> CodeGen["Code Generation"]
    CodeGen --> Compile["External Compiler"]
    Compile --> SharedLib["Shared Library (.so)"]
    
    classDef primary fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef secondary fill:#f6f6f6,stroke:#666,stroke-width:1px;
    
    class PyTorch,FX,AITGraph,OptimizeGraph,Profile,CodeGen,SharedLib primary;
    class FX2AIT,TopoSort,BindConst,RemoveUnused,RemoveNoOps,NameGraph,ConstFolding,MemPlanning,Compile secondary;
```

**Compiler passes:**

1. **Topological Sort**: Orders operations for execution
2. **Bind Constants**: Attaches constant values to the graph
3. **Remove Unused Ops**: Eliminates dead code
4. **Name Graph**: Assigns unique names to tensors and operators
5. **Optimize Graph**: Performs operator fusion and other optimizations
6. **Profile Kernels**: Finds optimal implementations for each operation
7. **Constant Folding**: Pre-computes constant portions of the graph
8. **Memory Planning**: Allocates memory for tensors with minimal footprint
9. **Code Generation**: Produces C++/CUDA/HIP code for the model

Sources:
- [python/aitemplate/compiler/compiler.py:148-356](python/aitemplate/compiler/compiler.py:148-356)
- [python/aitemplate/backend/codegen.py:73-131](python/aitemplate/backend/codegen.py:73-131)
- [python/aitemplate/compiler/transform/constant_folding.py:1-13](python/aitemplate/compiler/transform/constant_folding.py:1-13)
- [python/aitemplate/compiler/transform/profile.py:1-35](python/aitemplate/compiler/transform/profile.py:1-35)

### Hardware Targets

AITemplate abstracts hardware differences through Target classes:

```mermaid
classDiagram
    class Target {
        +_operators: Dict
        +template_path: str
        +dev_select_flag(): str
        +compile_cmd(): str
        +src_extension(): str
        +get_include_directories(): List[str]
    }
    
    Target <|-- CUDA
    Target <|-- FBCUDA
    Target <|-- ROCM
    
    class CUDA {
        +arch: str
        +cuda_version: str
        +cc(): str
        +_build_include_directories(): List[str]
        +_build_compile_options(): str
    }
    
    class FBCUDA {
        +_build_include_directories_from_sourcetree(): List[str]
    }
    
    class ROCM {
        +arch: str
        +_build_include_directories(): List[str]
        +_build_compile_options(): str
    }
```

**Target responsibilities:**

- Define compilation settings for specific hardware
- Provide compiler command construction
- Specify include directories and compiler flags
- Handle device selection and profiling cache

Sources:
- [python/aitemplate/backend/target.py:15-41](python/aitemplate/backend/target.py:15-41)
- [python/aitemplate/backend/cuda/target_def.py:51-266](python/aitemplate/backend/cuda/target_def.py:51-266)
- [python/aitemplate/backend/rocm/target_def.py:1-9](python/aitemplate/backend/rocm/target_def.py:1-9)

### Environment Control

AITemplate uses environment variables to control codegen, profiling, and optimization:

| Category | Environment Variable | Purpose |
|----------|---------------------|---------|
| Codegen | AIT_COMPILER_OPT | Controls compiler optimization level ("-O3" by default) |
| Codegen | AIT_NDEBUG | When "1", compiles with NDEBUG to disable assertions |
| Codegen | AIT_RECOMPILE | When "0", skips recompilation and reuses existing binaries |
| Codegen | AIT_USE_FAST_MATH | Enables fast math operations (approximations) when "1" |
| Profiling | CACHE_DIR | Directory for profiling cache (default "~/.aitemplate") |
| Profiling | FORCE_PROFILE | Forces profiling regardless of other settings when "1" |
| Profiling | FLUSH_PROFILE_CACHE | When "1", clears and recreates the profiling cache |
| Hardware | CUDA_VISIBLE_DEVICES | Controls which NVIDIA GPUs are visible |
| Hardware | HIP_VISIBLE_DEVICES | Controls which AMD GPUs are visible |
| Multistream | AIT_MULTISTREAM_MODE | Enables multistream execution modes |
| Multistream | AIT_MULTISTREAM_EXTRA_STREAMS | Number of additional CUDA/HIP streams to use |

Sources:
- [docs/source/reference/env.rst:1-40](docs/source/reference/env.rst:1-40)
- [python/aitemplate/utils/environ.py:15-105](python/aitemplate/utils/environ.py:15-105)

### FX2AIT Integration

FX2AIT converts PyTorch models to AITemplate by mapping PyTorch operations to AITemplate operations:

```mermaid
flowchart LR
    subgraph "PyTorch Model"
        FXGraph["FX Graph"]
        FXNode["FX Node"]
    end
    
    subgraph "FX2AIT"
        AccOpsTracer["Accelerated Ops Tracer"]
        Converters["Op Converters Registry"]
        AitInterpreter["AIT Interpreter"]
    end
    
    subgraph "AITemplate"
        AitTensor["AIT Tensor"]
        AitOps["AIT Operations"]
        AitGraph["AIT Graph"]
    end
    
    FXGraph --> AccOpsTracer
    FXNode --> Converters
    Converters --> AitOps
    AitOps --> AitTensor
    AitInterpreter --> AitGraph
    AccOpsTracer --> AitInterpreter
    
    classDef primary fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef secondary fill:#f6f6f6,stroke:#666,stroke-width:1px;
    
    class FXGraph,FXNode,AitTensor,AitGraph primary;
    class AccOpsTracer,Converters,AitInterpreter,AitOps secondary;
```

**Key components:**

- **AccOpsTracer**: Creates an FX graph with AITemplate-compatible operations
- **Converter Registry**: Maps PyTorch operations to AITemplate operations
- **AIT Interpreter**: Executes the conversion from FX nodes to AITemplate graph
- **Operator Converters**: Individual functions that handle specific operations

Sources:
- [fx2ait/fx2ait/converters/ait_converters.py:15-102](fx2ait/fx2ait/converters/ait_converters.py:15-102)
- [fx2ait/fx2ait/acc_tracer/acc_ops.py:15-34](fx2ait/fx2ait/acc_tracer/acc_ops.py:15-34)
- [fx2ait/fx2ait/converters/utils.py:15-32](fx2ait/fx2ait/converters/utils.py:15-32)

### Runtime System

The runtime system manages compiled models and their execution:

```mermaid
classDiagram
    class Model {
        +Run(inputs, outputs): void
        +RunWithTensors(inputs, outputs): void
        +SetConstant(name, tensor): void
        +GetOutputShape(idx): List[int]
        +Profile(iterations, filename): void
    }
    
    class ModelContainer {
        -models_: List~ModelBase~
        -constants_: Map~string, void*~
        -owned_constants_: List~ConstantInfo~
        -constant_folding_: ConstantFolder*
        +SetConstant(name, tensor): void
        +GetModel(): ModelBase*
    }
    
    class ModelBase {
        #blob_: DeviceBuffer
        #global_workspace_: uint8_t*
        #unique_workspace_: uint8_t*
        #RunImpl(stream): void
        #SetUpInputsOutputs(): void
        +Run(inputs, outputs): void
    }
    
    class AITemplateAllocatorKind {
        <<enumeration>>
        DEFAULT
        CUDA
        UNKNOWN
    }

    ModelContainer --> Model : implements
    ModelContainer --> "1..N" ModelBase : contains
    Model ..> AITemplateAllocatorKind : uses
```

**Runtime components:**

- **Model**: Public API for running inference and managing constants
- **ModelContainer**: Internal implementation that manages resources
- **ModelBase**: Base class for concrete model implementations
- **Runtime memory management**: Handles device memory allocation and copying

Sources:
- [python/aitemplate/compiler/model.py:15-25](python/aitemplate/compiler/model.py:15-25)
- [static/include/model_interface.h:1-10](static/include/model_interface.h:1-10)
- [static/include/model_container.h:1-5](static/include/model_container.h:1-5)
- [static/csrc/model_container.cpp:1-13](static/csrc/model_container.cpp:1-13)

## Code Generation System

The code generation system produces optimized C++/CUDA/HIP code from the AITemplate IR:

```mermaid
flowchart TB
    subgraph "Frontend"
        AITGraph["AIT Graph"]
        Tensors["Tensors"]
        Operators["Operators"]
    end
    
    subgraph "Code Generation"
        ModelGen["Model Container Generator"]
        FuncGen["Function Generator"]
        ProfGen["Profiler Generator"]
    end
    
    subgraph "Output"
        MainCPP["main.cpp"]
        FuncCPP["function.cpp"]
        ProfCPP["profiler.cpp"]
        Templates["Jinja2 Templates"]
    end
    
    subgraph "Build"
        BuildSys["Builder"]
        CompileCmd["Compile Commands"]
        NVCC["NVCC/HIPCC"]
    end
    
    AITGraph --> Tensors
    AITGraph --> Operators
    Tensors --> ModelGen
    Operators --> FuncGen
    Operators --> ProfGen
    
    ModelGen --> MainCPP
    FuncGen --> FuncCPP
    ProfGen --> ProfCPP
    
    Templates --> ModelGen
    Templates --> FuncGen
    Templates --> ProfGen
    
    MainCPP --> BuildSys
    FuncCPP --> BuildSys
    ProfCPP --> BuildSys
    
    BuildSys --> CompileCmd
    CompileCmd --> NVCC
    
    classDef primary fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef secondary fill:#f6f6f6,stroke:#666,stroke-width:1px;
    
    class AITGraph,ModelGen,FuncGen,MainCPP,FuncCPP,BuildSys primary;
    class Tensors,Operators,ProfGen,ProfCPP,Templates,CompileCmd,NVCC secondary;
```

**Code generation components:**

- **ModelContainerGenerator**: Creates the C++ model container class
- **Function Generator**: Generates operator implementation C++ functions
- **Profiler Generator**: Creates profiling code for kernel selection
- **Templates**: Jinja2 templates for generating structured code
- **Builder**: Compiles generated code into a shared library
- **Output C++**: Main container, function implementations, and profilers

Sources:
- [python/aitemplate/backend/codegen.py:73-131](python/aitemplate/backend/codegen.py:73-131)
- [python/aitemplate/backend/main_templates.py:15-323](python/aitemplate/backend/main_templates.py:15-323)
- [python/aitemplate/backend/builder.py:15-50](python/aitemplate/backend/builder.py:15-50)

## Public API

AITemplate provides a clean public API for model compilation and elementwise operations:

```python
# Compile a model
compiled_model = compile_model(
    tensor=output_tensor,        # AIT tensor representing the model output
    target=detect_target(),      # Hardware target (CUDA/ROCm)
    workdir="./tmp",             # Working directory for generated code
    test_name="my_model",        # Name for the model
    dynamic_profiling_strategy=DynamicProfileStrategy.MAX  # Profiling strategy
)

# Run inference
input_data = torch.randn(1, 3, 224, 224, dtype=torch.float16).cuda()
output = torch.empty([1, 1000], dtype=torch.float16).cuda()
compiled_model.run_with_tensors([input_data], [output])
```

Common operations exposed through the public API:

| Category | Operations |
|----------|------------|
| Elementwise | add, mul, div, tanh, sigmoid, relu, etc. |
| GEMM | gemm_rcr, gemm_rrr, bmm_rcr, bmm_rrr |
| Reduction | reduce_max, reduce_mean, reduce_min, reduce_sum |
| View | flatten, reshape, squeeze, unsqueeze |
| Convolution | conv2d, conv3d, transposed_conv2d |
| Memory | concatenate, split, permute, dynamic_slice |

Sources:
- [python/aitemplate/compiler/public/__init__.py:15-94](python/aitemplate/compiler/public/__init__.py:15-94)
- [python/aitemplate/compiler/compiler.py:148-356](python/aitemplate/compiler/compiler.py:148-356)

## Conclusion

AITemplate provides a powerful framework for accelerating AI model inference through:

1. **Tensor IR**: A flexible intermediate representation for tensor computations
2. **Graph optimizations**: Fusion, constant folding, and memory planning
3. **Auto-tuning**: Profile-driven selection of optimal kernels
4. **Hardware specialization**: Optimized code generation for specific targets
5. **PyTorch integration**: Seamless conversion from PyTorch models

Through these components, AITemplate enables significantly faster inference for deep learning models while maintaining support for dynamic shapes and complex operations.

---

