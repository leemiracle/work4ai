# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/aitemplate/_libinfo.py](python/aitemplate/_libinfo.py)
- [python/aitemplate/backend/codegen.py](python/aitemplate/backend/codegen.py)
- [python/aitemplate/backend/main_templates.py](python/aitemplate/backend/main_templates.py)
- [python/aitemplate/backend/profiler_runner.py](python/aitemplate/backend/profiler_runner.py)
- [python/aitemplate/compiler/base.py](python/aitemplate/compiler/base.py)
- [python/aitemplate/compiler/compiler.py](python/aitemplate/compiler/compiler.py)
- [python/aitemplate/compiler/model.py](python/aitemplate/compiler/model.py)
- [python/aitemplate/compiler/transform/constant_folding.py](python/aitemplate/compiler/transform/constant_folding.py)
- [python/aitemplate/compiler/transform/name_graph.py](python/aitemplate/compiler/transform/name_graph.py)
- [python/aitemplate/compiler/transform/profile.py](python/aitemplate/compiler/transform/profile.py)
- [static/csrc/model_container.cpp](static/csrc/model_container.cpp)
- [static/csrc/model_interface.cpp](static/csrc/model_interface.cpp)
- [static/include/model_container.h](static/include/model_container.h)
- [static/include/model_interface.h](static/include/model_interface.h)
- [tests/unittest/backend/test_model_api.py](tests/unittest/backend/test_model_api.py)
- [tests/unittest/compiler/test_symbolic.py](tests/unittest/compiler/test_symbolic.py)

</details>



AITemplate (AIT) is a Python framework for AI model inference acceleration that generates high-performance tensor operation code for multiple hardware targets. This document covers the fundamental components, compilation pipeline, and runtime system of AITemplate, explaining how these elements work together to transform AI models into optimized executables.

For information about converting PyTorch models to AITemplate format, see [FX2AIT: PyTorch to AITemplate](#3).

## Fundamental Data Structures

AITemplate's core architecture is built around several key abstractions that represent a computational graph:

```mermaid
classDiagram
    class Node {
        +_attrs: Dict
        +pseudo_code()
    }
    
    class IntVar {
        +values: List[int]
        +symbolic_value
        +lower_bound()
        +upper_bound()
    }
    
    class IntImm {
        +value: int
    }
    
    class JaggedIntVar {
        +batch_dim: IntVar
        +jagged_dims: List[JaggedDim]
        +total_length: IntVar
        +offsets_type: str
    }
    
    class JaggedDim {
        +min_value: IntVar
        +max_value: IntVar
        +offsets: Tensor
    }
    
    class Tensor {
        +shape: List[IntVar]
        +dtype: str
        +src_ops: Set[Operator]
        +dst_ops: Set[Operator]
        +is_input: bool
        +is_output: bool
        +is_view_of: Tensor
        +is_param: bool
    }
    
    class Operator {
        +inputs: List[Tensor]
        +outputs: List[Tensor]
        +_infer_shapes()
        +gen_function()
        +profile()
    }
    
    Node <|-- IntVar
    Node <|-- Tensor
    Node <|-- Operator
    IntVar <|-- IntImm
    IntVar <|-- JaggedIntVar
    
    Tensor --> IntVar : shape contains
    Tensor --> Operator : references via src_ops/dst_ops
    Operator --> Tensor : produces and consumes
    JaggedIntVar --> JaggedDim : contains
```

### Node

`Node` is the abstract base class for all major components in AITemplate. It provides a container for attributes via the `_attrs` dictionary, which stores metadata such as names, relationships, and properties specific to subclasses.

Sources: [python/aitemplate/compiler/base.py:48-86]()

### IntVar and IntImm

AITemplate handles dynamic dimensions through two key classes:

- `IntVar`: Represents a dynamic dimension with a range of possible values
- `IntImm`: A special case of `IntVar` for static dimensions with a single value

These classes enable the system to reason about tensor shapes that may change at runtime, supporting both compile-time optimizations and run-time shape inference.

Sources: [python/aitemplate/compiler/base.py:89-376](), [tests/unittest/compiler/test_symbolic.py:26-42]()

### Tensor

The `Tensor` class represents a multi-dimensional array with attributes including:

- Shape: A list of `IntVar`/`IntImm` dimensions
- Data type: Specified as a string (e.g., "float16")
- Connectivity: References to source and destination operators
- Input/output flags: Indicates graph boundaries
- View relationships: Links to original tensors for views

Tensors form the nodes of the computation graph and store data that flows between operations.

Sources: [python/aitemplate/compiler/base.py:733-989]()

### Operator

The `Operator` class defines the operations that transform tensors. Key capabilities include:

- Shape inference: Determining output shapes from inputs
- Code generation: Producing C++ implementations
- Profiling: Measuring and selecting efficient implementations

Operators form the edges of the computation graph, defining transformations between tensors.

Sources: [python/aitemplate/compiler/base.py:1026-1229]()

## Compilation Pipeline

AITemplate uses a multi-stage compilation process to transform computational graphs into optimized code:

```mermaid
flowchart LR
    Input["Input Graph"] --> Topological["Topological Sort"]
    Topological --> BindConst["Bind Constants"]
    BindConst --> RemoveNoOps["Remove No-Ops"]
    RemoveNoOps --> NameGraph["Name Graph"]
    NameGraph --> MarkParam["Mark Parameter Tensors"]
    MarkParam --> OptimizeGraph["Optimize Graph"]
    OptimizeGraph --> MarkViews["Mark Special Views"]
    MarkViews --> RefineGraph["Refine Graph"]
    RefineGraph --> Profiling["Operation Profiling"]
    Profiling --> ConstFolding["Constant Folding"]
    ConstFolding --> MemPlanning["Memory Planning"]
    MemPlanning --> CodeGen["Code Generation"]
    CodeGen --> BuildLib["Build Library"]
    
    subgraph "Graph Optimization"
        OptimizeGraph
    end
    
    subgraph "Code Generation"
        CodeGen --> FunctionSrc["Generate Function Sources"]
        CodeGen --> ModelSrc["Generate Model Container"]
    end
```

### Graph Transformation Passes

AITemplate applies a series of transformations to optimize the computation graph:

1. **Topological Sort**: Arranges nodes in execution order
2. **Bind Constants**: Associates constant values with tensors
3. **Remove Unused Ops/No-Ops**: Eliminates unnecessary operations
4. **Name Graph**: Assigns unique C-compatible names to tensors and operators
5. **Optimize Graph**: Applies fusion and other optimizations
6. **Mark Special Views**: Identifies tensor views for memory optimization
7. **Refine Graph**: Finalizes the optimized graph structure

Sources: [python/aitemplate/compiler/compiler.py:149-312](), [python/aitemplate/compiler/transform/name_graph.py:64-150]()

### Profiling System

The profiling system selects the most efficient implementation for each operation by measuring the performance of different kernel variants:

1. Generates profiler code for each operation
2. Compiles and executes profilers on target hardware
3. Records execution times for each variant
4. Selects the best-performing implementation

This approach allows AITemplate to make empirical, data-driven decisions about code generation.

Sources: [python/aitemplate/compiler/transform/profile.py:55-130](), [python/aitemplate/backend/profiler_runner.py:151-227]()

### Constant Folding

Constant folding evaluates operations with constant inputs at compile time:

1. Extracts a subgraph of operations with only constant inputs
2. Compiles and executes this subgraph
3. Replaces the evaluated operations with their results in the main graph

This optimization reduces runtime computation by pre-computing constant expressions.

Sources: [python/aitemplate/compiler/transform/constant_folding.py:125-317]()

### Memory Planning

Memory planning optimizes memory usage by:

1. Analyzing tensor lifetimes across the computation graph
2. Allocating overlapping memory regions for tensors with non-overlapping lifetimes
3. Planning workspace memory for temporary buffers

This minimizes memory footprint while ensuring correctness.

Sources: [python/aitemplate/compiler/compiler.py:304-308]()

## Code Generation

AITemplate generates C++ code from the optimized computation graph in several components:

```mermaid
flowchart TD
    Graph["Optimized Graph"] --> GenFunctions["Generate Function Sources"]
    Graph --> GenModelCont["Generate Model Container"]
    
    GenFunctions --> FunctionSrcs["Function Source Files"]
    GenModelCont --> ModelHeader["Model Container Header"]
    
    FunctionSrcs --> CompileEngine["Compilation Engine"]
    ModelHeader --> CompileEngine
    
    CompileEngine --> CompiledLib["Compiled Library (.so)"]
    
    subgraph "Generated Code Structure"
        CompiledLib --> ModelClass["Model Class"]
        CompiledLib --> ModelContainer["ModelContainer Class"]
        CompiledLib --> Interface["C API Interface"]
        
        ModelContainer --> ModelPool["Model Instance Pool"]
        ModelContainer --> ConstantMgmt["Constant Management"]
        
        ModelClass --> RunImpl["Run Implementation"]
        ModelClass --> MemoryMgmt["Memory Management"]
    end
```

### Function Source Generation

For each operation in the graph, AITemplate generates C++ implementation code:

1. Calls `gen_function()` on each operator
2. Writes function sources to separate files
3. Maps tensor names to memory locations
4. Handles inputs/outputs and internal state

Sources: [python/aitemplate/backend/codegen.py:95-129]()

### Model Container Generation

The Model Container orchestrates execution and memory management:

1. Declares tensor variables and their dimensions
2. Sets up input/output bindings
3. Sequences operation function calls
4. Manages constant data
5. Handles synchronization and streams

Sources: [python/aitemplate/backend/codegen.py:324-422](), [python/aitemplate/backend/main_templates.py:21-318]()

## Runtime Architecture

The AITemplate runtime consists of a C++ implementation with Python bindings:

```mermaid
flowchart TD
    PyAPI["Python API"] --> ModelClass["Model Class"]
    ModelClass --> ModelContainer["ModelContainer"]
    ModelContainer --> Runtime["AIT Runtime"]
    
    PyAPI --> Compile["compile_model()"]
    Compile --> GeneratedCode["Generated Code"]
    GeneratedCode --> SharedLib["Shared Library (.so)"]
    
    subgraph "Runtime Execution"
        ModelContainer --> Models["Model Instances"]
        ModelContainer --> Constants["Constants Buffer"]
        ModelContainer --> FoldConst["Constant Folder"]
        
        Models --> MemoryMgmt["Memory Management"]
        Models --> Execution["Kernel Execution"]
        Models --> Synchronization["Stream Synchronization"]
    end
    
    subgraph "Python Interface"
        ModelClass --> RunWithTensors["Run with Tensors"]
        ModelClass --> SetConstant["Set Constants"]
        ModelClass --> Profile["Profile Execution"]
    end
```

### ModelContainer and Model Classes

The runtime is organized into two primary classes:

1. **ModelContainer**: Manages a pool of Model instances and constant memory
   - Handles concurrency through multiple Model instances
   - Manages constant data and double buffering
   - Provides API for setting constants and running inference

2. **Model**: Performs actual inference operations
   - Manages memory for intermediate tensors
   - Executes operation kernels in sequence
   - Handles stream synchronization

Sources: [static/include/model_container.h:154-203](), [static/csrc/model_container.cpp:43-104](), [python/aitemplate/backend/main_templates.py:53-117]()

### Memory Management

AITemplate uses a layered approach to memory management:

1. **Model Blob**: Contiguous memory for all internal tensors
2. **Workspace**: Temporary memory for operations
3. **Constants**: Shared memory for constant tensors
4. **External Memory**: User-provided memory for inputs and outputs

Double buffering enables concurrent execution and constant updates.

Sources: [python/aitemplate/backend/codegen.py:425-452](), [static/csrc/model_container.cpp:211-223]()

### Execution Model

The runtime execution model supports:

1. **Synchronous Execution**: Blocks until completion
2. **Asynchronous Execution**: Returns immediately, synchronizes later
3. **Stream Customization**: Runs on user-provided CUDA/HIP streams
4. **Graph Mode**: Optional CUDA graph capture for improved performance
5. **Multi-threaded Execution**: Parallel inference across multiple models

Sources: [static/include/model_interface.h:195-214](), [python/aitemplate/compiler/model.py:460-483]()

## Integration with Python

AITemplate provides a Python interface through the `Model` class:

1. **Construction**: Loads compiled model from shared library
2. **Execution**: Runs inference with PyTorch tensors
3. **Profiling**: Measures per-operation performance
4. **Constants**: Sets and manages constant tensors

The Python interface uses ctypes to interact with the C++ implementation.

Sources: [python/aitemplate/compiler/model.py:173-201](), [python/aitemplate/compiler/model.py:460-483]()

## Conclusion

AITemplate's core architecture is designed around the principles of:

1. **Flexibility**: Supporting dynamic shapes and multiple hardware targets
2. **Performance**: Empirical profiling and specialized code generation
3. **Memory Efficiency**: Careful planning and buffer reuse
4. **Usability**: Integration with popular frameworks like PyTorch

This architecture enables efficient inference for complex AI models across different hardware backends.

---

# Page: Tensor and Operator System

# Tensor and Operator System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/aitemplate/backend/codegen.py](python/aitemplate/backend/codegen.py)
- [python/aitemplate/backend/main_templates.py](python/aitemplate/backend/main_templates.py)
- [python/aitemplate/compiler/base.py](python/aitemplate/compiler/base.py)
- [python/aitemplate/compiler/model.py](python/aitemplate/compiler/model.py)
- [python/aitemplate/compiler/transform/constant_folding.py](python/aitemplate/compiler/transform/constant_folding.py)
- [static/csrc/model_container.cpp](static/csrc/model_container.cpp)
- [static/csrc/model_interface.cpp](static/csrc/model_interface.cpp)
- [static/include/model_container.h](static/include/model_container.h)
- [static/include/model_interface.h](static/include/model_interface.h)
- [tests/unittest/backend/test_model_api.py](tests/unittest/backend/test_model_api.py)

</details>



This document explains the foundational abstractions that form AITemplate's computational graph representation system. It covers how tensors (data) and operators (computations) are defined, connected, and managed within the framework. For information about the graph optimization system that transforms these structures, see [Graph Optimizations](#6).

## Core Abstractions

AITemplate's core computational representation is built on a hierarchical structure of classes, with a common `Node` base class for all computational graph elements.

```mermaid
classDiagram
    class Node {
        +_attrs: Dict
        +pseudo_code(with_shape: bool)
    }
    
    class IntVar {
        +values: List[int]
        +symbolic_value: sympy.Basic
        +lower_bound()
        +upper_bound()
    }
    
    class IntImm {
        +value: int
    }
    
    class Tensor {
        +shape: List[IntVar]
        +dtype: str
        +src_ops: Set[Operator]
        +dst_ops: Set[Operator]
        +is_input: bool
        +is_output: bool
        +is_view_of: Tensor
    }
    
    class Operator {
        +inputs: List[Tensor]
        +outputs: List[Tensor]
        +_infer_shapes()
        +gen_function()
    }
    
    Node <|-- IntVar
    Node <|-- Tensor
    Node <|-- Operator
    IntVar <|-- IntImm
    
    Tensor --> IntVar : shape contains
    Tensor --> Operator : references via src_ops/dst_ops
    Operator --> Tensor : produces and consumes
```

Sources: [python/aitemplate/compiler/base.py:47-86](), [python/aitemplate/compiler/base.py:89-166](), [python/aitemplate/compiler/base.py:324-376](), [python/aitemplate/compiler/base.py:733-989]()

## The Node Class

`Node` serves as the base class for all computational graph elements with common functionality.

| Method/Attribute | Description |
|-----------------|-------------|
| `_attrs` | Dictionary storing all attributes of a node |
| `__str__` | Returns string representation of the node |
| `pseudo_code` | Generates pseudo code representation of the node |

Sources: [python/aitemplate/compiler/base.py:47-86]()

## Tensor Representation

Tensors represent data within the computational graph, including inputs, outputs, intermediate values, and constants.

### Key Tensor Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `shape` | List[IntVar] | Dimensions of the tensor |
| `dtype` | str | Data type (e.g., "float16", "int32") |
| `src_ops` | Set[Operator] | Source operators that produce this tensor |
| `dst_ops` | Set[Operator] | Destination operators that consume this tensor |
| `is_input` | bool | Whether this tensor is a model input |
| `is_output` | bool | Whether this tensor is a model output |
| `is_view_of` | Tensor | Reference to original tensor if this is a view |
| `offset` | int | Memory offset used in memory planning |
| `data` | _ConstantTensorData | Data bound to constant tensors |

### Tensor Shapes and Dynamic Dimensions

Tensor shapes can include both static dimensions (`IntImm`) and dynamic dimensions (`IntVar`):

```mermaid
flowchart TD
    subgraph "Tensor Shape System"
        Tensor["Tensor"] --> Shape["shape: List[IntVar]"]
        Shape --> Static["IntImm (static dimension)"]
        Shape --> Dynamic["IntVar (dynamic dimension)"]
        
        Dynamic --> Range["values: possible dimension values"]
        Dynamic --> SymValue["symbolic_value: for symbolic math"]
        
        Static --> FixedValue["value: fixed dimension size"]
    end
```

Sources: [python/aitemplate/compiler/base.py:89-166](), [python/aitemplate/compiler/base.py:324-376](), [python/aitemplate/compiler/base.py:733-989]()

### IntVar and IntImm

* **IntVar**: Represents a dynamic dimension with a range of possible values
  ```python
  batch_size = IntVar([1, 32], name="batch_size")  # Can be any value from 1 to 32
  ```

* **IntImm**: Represents a static dimension with a fixed value
  ```python
  channels = IntImm(3, name="channels")  # Fixed at 3
  ```

Both classes support arithmetic operations (add, subtract, multiply, divide) that preserve their dynamic or static nature.

Sources: [python/aitemplate/compiler/base.py:89-323]()

### Constant Tensor Data

Constant tensors (like weights) have an additional `data` attribute bound to them through one of the following data wrapper classes:

```mermaid
classDiagram
    class _ConstantTensorData {
        +dtype: str
        +to_bytes()
        +size()
    }
    
    class _HostConstantTensorData {
        +data: bytes
    }
    
    class _TorchConstantTensorData {
        +tensor: torch.Tensor
    }
    
    class _NumpyConstantTensorData {
        +arr: numpy.ndarray
    }
    
    _ConstantTensorData <|-- _HostConstantTensorData
    _ConstantTensorData <|-- _TorchConstantTensorData
    _ConstantTensorData <|-- _NumpyConstantTensorData
```

Sources: [python/aitemplate/compiler/base.py:630-731]()

### Specialized Tensor Types

* **IntVarTensor**: Special tensor representing a single IntVar/IntImm as a tensor
* **JaggedIntVar** and **JaggedDim**: Support for jagged tensors where dimensions can vary within a batch

Sources: [python/aitemplate/compiler/base.py:379-591](), [python/aitemplate/compiler/base.py:1012-1068]()

## Operator System

Operators define computational nodes in the graph. Each operator consumes input tensors and produces output tensors.

### Key Operator Characteristics

* Takes one or more tensors as inputs
* Produces one or more tensors as outputs
* Infers output shapes based on input shapes
* Generates backend-specific code for the operation

```mermaid
flowchart LR
    subgraph "Operator Execution Flow"
        Inputs["Input Tensors"] --> Op["Operator"]
        Op --> ShapeInference["_infer_shapes()"]
        ShapeInference --> Outputs["Output Tensors"]
        Op --> CodeGen["gen_function()"]
        CodeGen --> RuntimeCode["Backend-specific Code"]
    end
```

When an operator is executed during definition time, it:
1. Creates output tensors
2. Sets itself as a source op (`src_ops`) for those output tensors
3. Registers itself as a destination op (`dst_ops`) for input tensors

Sources: [python/aitemplate/compiler/base.py:47-86]()

## Computational Graph Structure

The AITemplate computational graph is a directed acyclic graph (DAG) where:
* Tensors are nodes/vertices
* Operators form the connections between tensors

```mermaid
flowchart LR
    In1["Input Tensor 1"] --> Op1["Conv2D Operator"]
    In2["Weight Tensor"] --> Op1
    Op1 --> Feat["Feature Tensor"]
    Feat --> Op2["ReLU Operator"]
    Op2 --> Out["Output Tensor"]
    
    classDef tensor fill:white,stroke:black;
    classDef operator fill:lightgrey,stroke:black;
    
    class In1,In2,Feat,Out tensor;
    class Op1,Op2 operator;
```

The bidirectional references between tensors and operators (through `src_ops`, `dst_ops`, `inputs`, and `outputs`) allow the graph to be traversed in either direction, enabling various graph analyses and transformations.

Sources: [python/aitemplate/compiler/base.py:733-989]()

## Memory Planning and Compilation

During compilation, tensors are assigned memory offsets within a single contiguous buffer:

```mermaid
flowchart TD
    subgraph "Memory Planning"
        MP["Memory Planner"] --> |assigns| Offsets["Tensor Offsets"]
        Offsets --> |used by| CodeGen["Code Generator"]
        CodeGen --> ModelContainer["Generated Model Container"]
    end
```

The `offset` attribute is set on each tensor during memory planning, determining where in the buffer that tensor's data will reside at runtime.

Sources: [python/aitemplate/backend/codegen.py:425-434]()

## Code Generation Integration

The tensor and operator system integrates with code generation through:

```mermaid
flowchart TD
    subgraph "Compilation Pipeline"
        Tensor["Tensors"] --> GraphOps["Graph Optimizations"]
        GraphOps --> MemPlan["Memory Planning"]
        MemPlan --> CodeGen["Code Generation"]
        
        Op["Operators"] --> |implement| GenFunc["gen_function()"]
        GenFunc --> |generates| OpCode["Operation Code"]
        OpCode --> CodeGen
        
        CodeGen --> |produces| MainCU["Model Implementation"]
        MainCU --> |compiled to| Lib["Shared Library"]
    end
```

For each operator, the `gen_function()` method generates backend-specific code (CUDA or ROCm) that implements the operation, which is then assembled into the model's implementation.

Sources: [python/aitemplate/backend/codegen.py:95-129](), [python/aitemplate/backend/main_templates.py:21-318]()

## Runtime Model and Container

At runtime, tensors and operators are represented through a compiled model implementation accessed via the Model and ModelContainer classes:

```mermaid
flowchart TD
    subgraph "Runtime System"
        MC["ModelContainer"] --> |manages| M["Model"]
        MC --> |manages| CF["ConstantFolder"]
        
        Inputs["Input Tensors"] --> M
        Constants["Constants"] --> M
        M --> Outputs["Output Tensors"]
        
        MC --> |exposes| API["C++/Python API"]
    end
```

The Model class owns memory for:
* Intermediate tensors
* Dynamic dimensions
* Workspace for operators

The ModelContainer manages:
* Constants (weights)
* Model instances for concurrent execution
* Constant folding

Sources: [python/aitemplate/compiler/model.py:173-730](), [static/csrc/model_container.cpp:43-195](), [static/include/model_interface.h:74-311]()

## Constant Folding

The tensor and operator system supports constant folding—a process that pre-computes parts of the graph that depend only on constants:

```mermaid
flowchart LR
    subgraph "Constant Folding"
        Constants["Constant Tensors"] --> Extract["Extract Foldable Subgraph"]
        Extract --> Compile["Compile Subgraph"]
        Compile --> Execute["Execute at Load Time"]
        Execute --> Replace["Replace with Computed Results"]
    end
```

This optimization replaces operations on constants with their pre-computed results, improving runtime performance.

Sources: [python/aitemplate/compiler/transform/constant_folding.py:126-211](), [python/aitemplate/compiler/transform/constant_folding.py:282-317]()

## Common Usage Patterns

### Creating a Simple Tensor and Operator Graph

```python
# Create input tensor
input_tensor = Tensor(shape=[1, 28, 28], dtype="float16", name="input", is_input=True)

# Create weight tensor
weight = Tensor(shape=[128, 28, 28], dtype="float16", name="weight")

# Apply operator to create output tensor
output = matmul_op(input_tensor, weight)
output._attrs["name"] = "output"
output._attrs["is_output"] = True
```

### Working with Dynamic Dimensions

```python
# Create dynamic dimension
batch_size = IntVar([1, 32], name="batch_size")

# Use in tensor shape
input_tensor = Tensor(
    shape=[batch_size, 28, 28],  # First dimension is dynamic
    dtype="float16",
    name="input",
    is_input=True
)
```

### Binding Constant Data

```python
# Create constant tensor
weight = Tensor(shape=[128, 28, 28], dtype="float16", name="weight")

# Create and bind data
import torch
weight_data = torch.randn((128, 28, 28)).half()
from aitemplate.compiler.base import _TorchConstantTensorData
weight._bind_data(_TorchConstantTensorData(weight_data))
```

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/aitemplate/_libinfo.py](python/aitemplate/_libinfo.py)
- [python/aitemplate/backend/cuda/view_ops/view_ops.py](python/aitemplate/backend/cuda/view_ops/view_ops.py)
- [python/aitemplate/backend/profiler_runner.py](python/aitemplate/backend/profiler_runner.py)
- [python/aitemplate/compiler/compiler.py](python/aitemplate/compiler/compiler.py)
- [python/aitemplate/compiler/transform/__init__.py](python/aitemplate/compiler/transform/__init__.py)
- [python/aitemplate/compiler/transform/fuse_expand_bmm.py](python/aitemplate/compiler/transform/fuse_expand_bmm.py)
- [python/aitemplate/compiler/transform/name_graph.py](python/aitemplate/compiler/transform/name_graph.py)
- [python/aitemplate/compiler/transform/optimize_graph.py](python/aitemplate/compiler/transform/optimize_graph.py)
- [python/aitemplate/compiler/transform/profile.py](python/aitemplate/compiler/transform/profile.py)
- [python/aitemplate/compiler/transform/remove_no_ops.py](python/aitemplate/compiler/transform/remove_no_ops.py)
- [python/aitemplate/compiler/transform/transform_permutations.py](python/aitemplate/compiler/transform/transform_permutations.py)
- [tests/unittest/compiler/test_eliminate_permutations.py](tests/unittest/compiler/test_eliminate_permutations.py)
- [tests/unittest/compiler/test_fuse_expand_bmm.py](tests/unittest/compiler/test_fuse_expand_bmm.py)
- [tests/unittest/compiler/test_remove_no_op_dynamic_slices.py](tests/unittest/compiler/test_remove_no_op_dynamic_slices.py)
- [tests/unittest/compiler/test_remove_no_op_splits.py](tests/unittest/compiler/test_remove_no_op_splits.py)
- [tests/unittest/compiler/test_symbolic.py](tests/unittest/compiler/test_symbolic.py)

</details>



The AITemplate Compilation Pipeline is a critical component that transforms tensor computation graphs into highly optimized executable code for target hardware. This pipeline takes AITemplate's intermediate representation and applies a series of transformations, optimizations, and code generation steps to produce efficient inference implementations.

## Pipeline Overview

```mermaid
flowchart TD
    subgraph "Input"
        Tensor["Tensor / List[Tensor]"]
    end

    subgraph "Graph Construction"
        Toposort["Topological Sort"]
        ValidateOutputs["Validate Output Tensors"]
        BindConstants["Bind Constants"]
        RemoveUnused["Remove Unused Ops"]
        RemoveNoOps["Remove No-Ops"]
        NameGraph["Name Graph"]
    end

    subgraph "Graph Optimization"
        OptimizeGraph["Optimize Graph\n- Fusion Passes\n- Permutation Elimination\n- Memory Transformations"]
        RefineGraph["Refine Graph"]
    end

    subgraph "Profiling & Planning"
        Profile["Profile Operations"]
        ConstantFolding["Constant Folding"]
        MemoryPlanning["Memory Planning"]
    end

    subgraph "Code Generation"
        GenFunction["Generate Function Code"]
        GenLibrary["Generate Library Code"]
        Compilation["External Compilation"]
        SharedLib["Shared Library (.so)"]
    end

    subgraph "Output"
        Model["AITemplate Model"]
    end

    Tensor --> Toposort
    Toposort --> ValidateOutputs
    ValidateOutputs --> BindConstants
    BindConstants --> RemoveUnused
    RemoveUnused --> RemoveNoOps
    RemoveNoOps --> NameGraph
    NameGraph --> OptimizeGraph
    OptimizeGraph --> RefineGraph
    RefineGraph --> Profile
    Profile --> ConstantFolding
    ConstantFolding --> MemoryPlanning
    MemoryPlanning --> GenFunction
    GenFunction --> GenLibrary
    GenLibrary --> Compilation
    Compilation --> SharedLib
    SharedLib --> Model
```

Sources: [python/aitemplate/compiler/compiler.py:149-355]()

## Compilation Process

The compilation process transforms a tensor computation graph into an optimized executable module. The main entry point for this process is the `compile_model` function, which accepts input tensors, a target hardware specification, and various compilation options.

### 1. Graph Construction and Pre-processing

The first phase of the pipeline prepares the computation graph for optimization:

```mermaid
classDiagram
    class CompileModel {
        +tensor: Tensor|List[Tensor]
        +target: backend.target.Target
        +workdir: str
        +test_name: str
        +profile_devs: List[int]
        +dynamic_profiling_strategy: DynamicProfileStrategy
        +do_optimize_graph: bool
        +compile() Model
    }

    class TopoSort {
        +transform.toposort(tensor) List[Tensor]
    }

    class ValidateArgs {
        +_validate_tensor_args(sorted_graph, output_tensors)
    }

    class BindConstants {
        +transform.bind_constants(graph, constants)
    }

    class RemoveOps {
        +transform.remove_unused_ops(graph)
        +transform.remove_no_ops(graph)
    }

    class NameGraph {
        +transform.name_graph(graph)
        +transform.dedup_symbolic_name(graph)
    }

    CompileModel --> TopoSort: "1. Sort graph"
    TopoSort --> ValidateArgs: "2. Validate outputs"
    ValidateArgs --> BindConstants: "3. Bind constants"
    BindConstants --> RemoveOps: "4. Remove redundant ops"
    RemoveOps --> NameGraph: "5. Name graph elements"
```

Sources: [python/aitemplate/compiler/compiler.py:227-258](), [python/aitemplate/compiler/transform/name_graph.py:40-151]()

#### Topological Sort

The compilation begins by creating a topologically sorted graph from the input tensors, ensuring operations are ordered based on their dependencies.

```python
graph = compiler.transform.toposort(tensor)
```

#### Input/Output Validation

The pipeline validates that the provided output tensors are valid and ensures that all reachable outputs are included in the compilation:

```python
output_tensors = [tensor] if isinstance(tensor, Tensor) else tensor
_validate_tensor_args(graph, output_tensors)
```

#### Binding Constants

Constants are integrated into the graph, preparing them for potential folding later:

```python
compiler.transform.bind_constants(graph, constants)
```

#### Removing Unused and No-Op Operations

The pipeline eliminates operations that aren't connected to any outputs and removes operations that don't affect results:

```python
compiler.transform.remove_unused_ops(graph)
compiler.transform.remove_no_ops(graph)
```

No-op removal handles various cases including identity operations, no-op concats, redundant slices, and unnecessary reshape operations.

Sources: [python/aitemplate/compiler/transform/remove_no_ops.py:40-362]()

#### Naming the Graph

Unique names are assigned to operations and tensors, facilitating code generation and debugging:

```python
compiler.transform.name_graph(graph)
compiler.transform.dedup_symbolic_name(graph)
```

The `name_graph` function assigns valid C variable names to tensors and operators, while `dedup_symbolic_name` ensures dimensions with identical symbolic values share the same name.

Sources: [python/aitemplate/compiler/transform/name_graph.py:64-207]()

### 2. Graph Optimization

The core optimization phase applies multiple passes to transform the graph for better performance:

```mermaid
flowchart TD
    subgraph "Optimization Passes Order"
        A["RemoveElementwiseNoOps"] --> B["DedupMakeJaggedOps"]
        B --> C["FusePermuteBmmAndGemm"]
        C --> D["FuseBmmPermute"]
        D --> E["FuseExpandBmm"]
        E --> F["TransformOddAlignment"]
        F --> G["FuseConvElementwise"]
        G --> H["FuseSingleSourceParallelGemms"]
        H --> I["FuseMmElementwise"]
        I --> J["FuseMmReshapePermute"]
        J --> K["MoveViewOpBeforeConcat"]
        K --> L["MergeViewOps"]
        L --> M["TransformMemoryOps"]
        M --> N["FuseOps"]
        N --> O["FuseElementwise"]
        O --> P["FuseParallelGemms"]
        P --> Q["FuseGroupOps"]
        Q --> R["TransformSpecialOps"]
        R --> S["ApplyPadding"]
        S --> T["SplitLargeOps"]
        T --> U["TransformPermuteToReshape"]
        U --> V["EliminatePermutations"]
        V --> W["FuseDuplicateFusedElementwise"]
    end
```

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:102-152]()

The optimization process is executed through the `optimize_graph` function, which applies a sequence of transformation passes:

```python
graph = compiler.transform.optimize_graph(graph, test_dir, optimize=do_optimize_graph)
```

Key optimization passes include:

#### Operation Fusion

Multiple fusion passes combine operations to reduce memory access and improve performance:

- **Fuse Elementwise Operations**: Groups compatible elementwise operations.
- **Fuse Matrix Multiplication with Elementwise**: Combines GEMM operations with subsequent elementwise operations.
- **Fuse Convolution with Elementwise**: Combines convolution operations with subsequent elementwise operations.
- **Fuse Parallel Matrix Multiplications**: Combines matrix multiplications that can be executed together.

#### Permutation Optimizations

- **Eliminate Permutations**: Removes redundant permutation operations.
- **Transform Permute to Reshape**: Converts permutations to reshapes when possible.

#### Memory Optimizations

- **Transform Memory Operations**: Optimizes memory layout and access patterns.
- **Apply Padding**: Adds padding to improve memory alignment and access efficiency.

The optimization passes are executed in a specific order to ensure maximum benefit, with each pass potentially enabling opportunities for subsequent passes.

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:70-160](), [python/aitemplate/compiler/transform/transform_permutations.py:90-136](), [python/aitemplate/compiler/transform/fuse_expand_bmm.py:77-126]()

### 3. Profiling and Memory Planning

After optimization, the pipeline profiles operations to select optimal implementations and plans memory allocation:

```mermaid
flowchart LR
    subgraph "Profiling and Planning"
        A["Generate Profilers"] --> B["Compile Profilers"]
        B --> C["Select Operations\nto Profile"]
        C --> D["Run Profilers"]
        D --> E["Select Best\nImplementations"]
        E --> F["Constant Folding"]
        F --> G["Memory Planning"]
    end
```

Sources: [python/aitemplate/compiler/transform/profile.py:55-130](), [python/aitemplate/backend/profiler_runner.py:48-358]()

#### Operation Profiling

The profiling stage measures the performance of different implementations for each operation on the target hardware:

```python
compiler.transform.profile(
    graph,
    profile_dir,
    profile_devs,
    dynamic_profiling_strategy,
    profile_timeout,
)
```

Profiling involves:

1. Generating profiler code for each operation
2. Compiling profilers
3. Running profilers on specified devices
4. Storing the best implementation path in each operation's attributes

The `ProfilerRunner` class handles running profilers across multiple GPUs in parallel, collecting execution times and workspace requirements.

Sources: [python/aitemplate/compiler/transform/profile.py:55-130](), [python/aitemplate/backend/profiler_runner.py:251-358]()

#### Constant Folding

Operations with constant inputs are pre-computed at compile time:

```python
graph, constant_folding_file_pairs, constant_folding_inputs = compiler.transform.constant_folding(graph, workdir, test_name)
```

#### Memory Planning

Memory planning allocates memory for tensors, managing workspace requirements and buffer reuse:

```python
max_blob, max_constant_blob, workspace = compiler.transform.memory_planning(graph)
```

This phase also marks isolated integer variables that aren't present in input shapes, which affects code generation.

Sources: [python/aitemplate/compiler/compiler.py:286-311]()

### 4. Code Generation and Compilation

The final phase generates backend-specific code and compiles it into a shared library:

```mermaid
flowchart TD
    A["Generate Function\nSource Files"] --> B["Generate Library\nSource Files"]
    B --> C["External Compilation\n(nvcc/hipcc)"]
    C --> D["Shared Library (.so)"]
    D --> E["AITemplate Model"]
```

Sources: [python/aitemplate/compiler/compiler.py:313-347]()

#### Code Generation

The backend code generation system creates source files for operations and the main library:

```python
file_pairs = backend.codegen.gen_function_src(graph, workdir, test_name)
main_pairs = backend.codegen.gen_library_src(
    graph,
    max_blob,
    max_constant_blob,
    workspace,
    workdir,
    output_tensors,
    test_name,
    additional_unbound_constants=constant_folding_inputs,
    debug_settings=debug_settings,
)
```

This includes generating the necessary code for each operation based on the selected implementation path from profiling.

#### External Compilation

The generated source code is compiled using the appropriate external compiler (e.g., NVCC for CUDA or HIPCC for ROCm):

```python
compile_engine = backend.builder.get_compile_engine()
compile_engine.make(file_pairs, dll_name, workdir, test_name, debug_settings)
```

#### Model Creation

Finally, the compiled shared library is wrapped in an AITemplate Model object, which provides the runtime interface:

```python
module = Model(os.path.join(workdir, test_name, dll_name), num_runtimes, allocator_kind)
```

Sources: [python/aitemplate/compiler/compiler.py:351-355]()

## Key Optimization Details

### No-Op Removal

The remove_no_ops pass eliminates various types of operations that don't change the computation result:

- **Identity Operations**: Operations that just pass through the input tensor
- **No-Op Concatenations**: Concatenations with a single input or with empty tensors
- **No-Op Dynamic Slices**: Slices that cover the entire input tensor
- **No-Op Splits**: Split operations that don't actually divide the tensor
- **No-Op Expands**: Expand operations that don't expand any dimensions

```python
# Example of removing identity operations
if op._attrs["op"] == "identity":
    transform_utils.remove_single_tensor_op_from_sorted_graph(op)
```

Sources: [python/aitemplate/compiler/transform/remove_no_ops.py:44-63]()

### Permutation Elimination

The eliminate_permutations pass identifies and removes consecutive permutations that cancel each other out:

```python
# Check if permutations cancel each other
p1 = get_permutation(cur_op)
p2 = get_permutation(next_op)
if np.all(np.array(p1)[p2] == np.arange(0, len(p1))):
    # Permutations cancel out, can be removed
```

This optimization can significantly reduce computation and memory traffic, as permutation operations often have high overhead.

Sources: [python/aitemplate/compiler/transform/transform_permutations.py:90-136]()

### Fusion of Expand and BMM

The fuse_expand_bmm pass optimizes patterns where tensors are expanded before batch matrix multiplication:

```python
# Pattern: expand(t0, [B, M, N]) -> bmm(expanded, t1)
# Optimized: bmm(t0, t1) with broadcasting
```

This leverages the broadcasting capabilities of the BMM operation, avoiding the explicit expand operation.

Sources: [python/aitemplate/compiler/transform/fuse_expand_bmm.py:77-126]()

## Conclusion

The AITemplate Compilation Pipeline transforms tensor computation graphs into optimized executable code through a systematic process of graph transformation, profiling, and code generation. By applying sophisticated optimization techniques, the pipeline produces highly efficient implementations for specific hardware targets, enabling fast AI model inference.

For more details on the graph optimization techniques, refer to [Graph Optimizations](#6).

---

# Page: Graph Visualization and Debugging

# Graph Visualization and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/tutorial/how_to_visualize.rst](docs/source/tutorial/how_to_visualize.rst)
- [docs/static/ait_model.html](docs/static/ait_model.html)
- [python/aitemplate/compiler/transform/memory_planning.py](python/aitemplate/compiler/transform/memory_planning.py)
- [python/aitemplate/utils/graph_utils.py](python/aitemplate/utils/graph_utils.py)
- [python/aitemplate/utils/json_utils.py](python/aitemplate/utils/json_utils.py)
- [python/aitemplate/utils/serialization/ait_program.py](python/aitemplate/utils/serialization/ait_program.py)
- [python/aitemplate/utils/serialization/serdes_code.py](python/aitemplate/utils/serialization/serdes_code.py)
- [python/aitemplate/utils/visualization/plot.py](python/aitemplate/utils/visualization/plot.py)
- [python/aitemplate/utils/visualization/pydot.py](python/aitemplate/utils/visualization/pydot.py)
- [python/aitemplate/utils/visualization/web_template.py](python/aitemplate/utils/visualization/web_template.py)
- [static/include/model.h](static/include/model.h)

</details>



This page describes AITemplate's tools for visualizing computation graphs and debugging model execution. These tools help developers understand model structure, diagnose performance issues, and verify correct graph transformations. For information about the graph optimization pipeline, see [Graph Optimizations](#6).

## Overview

AITemplate provides several utilities to visualize and debug computation graphs:

1. **Graph Visualization**: Convert AITemplate graphs to interactive HTML or static image formats
2. **Execution Time Profiling**: Analyze operation execution times and highlight performance bottlenecks
3. **Graph Dumping**: Export graph structures as text, JSON, or pseudo-code for debugging
4. **Memory Planning Visualization**: Understand how memory is allocated to tensors during execution

```mermaid
flowchart TD
    subgraph "Visualization and Debugging Tools"
        VisTools["Graph Visualization Tools"] --> PlotGraph["plot_graph()"]
        VisTools --> DumpGraph["dump_graph_debug_str_to_file()"]
        
        DebugTools["Debugging Tools"] --> TrackTimings["track_graph_timings()"]
        DebugTools --> GraphStr["sorted_graph_debug_str()"]
        DebugTools --> GraphJSON["sorted_graph_debug_json()"]
        DebugTools --> PseudoCode["sorted_graph_pseudo_code()"]
    end
    
    subgraph "Input Graph"
        SrcModel["AITemplate Model"]
        Tensors["Output Tensors"]
    end
    
    subgraph "Output Formats"
        HTML["Interactive HTML"]
        DOT["Graphviz DOT"]
        PNG["PNG/SVG/PDF Images"]
        DebugTxt["Debug Text File"]
        JSONFormat["JSON Format"]
    end
    
    SrcModel --> Tensors
    Tensors --> PlotGraph
    Tensors --> DumpGraph
    Tensors --> TrackTimings
    Tensors --> GraphStr
    Tensors --> GraphJSON
    Tensors --> PseudoCode
    
    PlotGraph --> HTML
    PlotGraph --> DOT
    PlotGraph --> PNG
    DumpGraph --> DebugTxt
    DumpGraph --> HTML
    GraphStr --> DebugTxt
    GraphJSON --> JSONFormat
    PseudoCode --> DebugTxt
```

Sources: [python/aitemplate/utils/visualization/plot.py:14-317](), [python/aitemplate/utils/graph_utils.py:29-113]()

## Graph Visualization

AITemplate provides the `plot_graph()` function which creates visual representations of computation graphs as interactive HTML or static images. The visualization shows tensors, operations, and the connections between them.

### Basic Usage

```python
from aitemplate.utils.visualization import plot_graph

# Generate HTML visualization
plot_graph(output_tensor, file_path="model_graph.html")

# Generate SVG image
plot_graph(output_tensor, file_path="model_graph.svg")
```

The function accepts either a single output tensor or a list of output tensors, and generates a visual representation of the computation graph that produced those tensors.

### Visualization Components

```mermaid
classDiagram
    class plot_graph {
        +tensors: Tensor or List[Tensor]
        +file_path: str
        +file_with_time_profiles: Optional[str]
    }
    
    class GraphElement {
        +Node
        +Edge
    }
    
    class Node {
        +TensorNode
        +OperatorNode
    }
    
    class TensorNode {
        +shape
        +is_view_of
        +is_input
        +is_output
        +is_param
        +dtype
    }
    
    class OperatorNode {
        +op_type
        +attributes
        +execution_time
    }
    
    plot_graph --> GraphElement: generates
    GraphElement <|-- Node
    GraphElement <|-- Edge
    Node <|-- TensorNode
    Node <|-- OperatorNode
```

Sources: [python/aitemplate/utils/visualization/plot.py:119-317]()

### Color Coding and Visualization Elements

The visualization uses different colors and shapes to distinguish different types of elements:

| Element Type | Shape | Color | Description |
|--------------|-------|-------|-------------|
| Tensor | Note | Light Sky Blue | Standard intermediate tensor |
| View Tensor | Note | Plum | Tensor that is a view of another tensor |
| Output Tensor | Note | Violet Red | Final output tensor of the model |
| Parameter Tensor | Note | Gray | Weights, biases, or other parameters |
| Operation | Folder | Medium Purple | Computation operation |

When performance profiling information is provided, operations are highlighted with different colors and widths based on their execution time:

| Performance Bracket | Color | Line Width | Visual Effect |
|--------------------|-------|------------|---------------|
| >95th percentile | Maroon | 9 | Thick border |
| >90th percentile | Magenta | 6 | Medium-thick border |
| >70th percentile | Medium Orchid | 3 | Slightly thicker border |
| <70th percentile | Medium Purple | 1 | Standard border |

Sources: [python/aitemplate/utils/visualization/plot.py:35-118]()

### Interactive HTML Visualization

The HTML visualization provides interactive features:

- **Node Details**: Click on any node to view detailed attributes
- **Search**: Search for specific nodes by name
- **Hover Information**: Hover over nodes to see summary details
- **Visual Highlights**: Operations with longer execution times are visually emphasized

The interactive HTML is particularly useful for large models where being able to search and navigate the graph is essential.

```mermaid
flowchart TB
    subgraph HTML["HTML Visualization Components"]
        NavBar["Navigation Bar"] 
        SearchBox["Search Box"]
        GraphViz["Graphviz Diagram"]
        Modals["Detail Modals"]
        Popover["Node Popovers"]
    end
    
    User --> SearchBox
    SearchBox --> GraphViz: "Highlights Selected Node"
    User --> GraphViz: "Clicks Node"
    GraphViz --> Modals: "Shows Detailed Information"
    User --> GraphViz: "Hovers Over Node"
    GraphViz --> Popover: "Shows Quick Information"
```

Sources: [python/aitemplate/utils/visualization/web_template.py:15-381](), [docs/static/ait_model.html:1-772]()

## Performance Profiling and Analysis

AITemplate provides tools to analyze the execution time of operations in the graph. This helps identify performance bottlenecks and optimize critical parts of the model.

### Tracking Graph Timings

The `track_graph_timings()` function analyzes operation execution times from a profile file:

```python
from aitemplate.utils.graph_utils import track_graph_timings

# Generate timing statistics
timing_stats = track_graph_timings(sorted_graph, "profile_results.json")

# Use timing information in visualization
plot_graph(sorted_graph, "model_with_timing.html", "profile_results.json")
```

The profiling visualization highlights operations based on their execution time, making it easy to identify bottlenecks.

### Timing Analysis Components

```mermaid
classDiagram
    class ProfiledTimeStatistics {
        +op_durations: Dict[Operator, float]
        +op_parallel_trackers: Dict[Operator, TimestampTracking]
        +op_sequential_trackers: Dict[Operator, TimestampTracking]
        +tensor_parallel_trackers: Dict[Tensor, TimestampTracking]
        +tensor_sequential_trackers: Dict[Tensor, TimestampTracking]
        +duration_p70: float
        +duration_p90: float
        +duration_p95: float
        +duration_max: float
        +total_duration: float
    }
    
    class TimestampTracking {
        +execution_order: int
        +execution_start: float
        +duration: float
        +execution_end: float
    }
    
    ProfiledTimeStatistics --> "many" TimestampTracking: contains
```

Sources: [python/aitemplate/utils/graph_utils.py:116-155](), [python/aitemplate/utils/graph_utils.py:183-436]()

## Graph Debugging Tools

AITemplate provides several tools to dump graph information for debugging purposes. These tools help developers understand the graph structure, diagnose issues, and verify graph transformations.

### Dumping Graph Information

The `dump_graph_debug_str_to_file()` function generates various debug outputs for a graph:

```python
from aitemplate.utils.graph_utils import dump_graph_debug_str_to_file

# Dump graph debug information to files
dump_graph_debug_str_to_file(tensors, "debug_output", "model_name")
```

This function generates several files:
- `model_name_graph.txt`: Detailed text representation of the graph
- `model_name_graph.json`: JSON representation of the graph
- `model_name_pseudo_code.txt`: Pseudo-code for the graph operations
- `model_name_graph_vis.html`: Visual representation of the graph

### Individual Debug Functions

AITemplate also provides individual functions for specific debug output formats:

```mermaid
flowchart TD
    Tensors["AITemplate Tensors"] --> GetSortedOps["get_sorted_ops()"]
    GetSortedOps --> SortedOps["Sorted Operations"]
    
    Tensors --> DebugStr["sorted_graph_debug_str()"]
    Tensors --> DebugJSON["sorted_graph_debug_json()"]
    Tensors --> PseudoCode["sorted_graph_pseudo_code()"]
    
    DebugStr --> TextOutput["Text Output"]
    DebugJSON --> JSONOutput["JSON Output"]
    PseudoCode --> CodeOutput["Pseudo-Code Output"]
```

Sources: [python/aitemplate/utils/graph_utils.py:29-84](), [python/aitemplate/utils/graph_utils.py:95-113]()

## Serialization and Deserialization

AITemplate provides utilities to serialize and deserialize model graphs, which can be useful for debugging and testing. 

### Dumping Model as Python Code

The `dump_program()` function in `serdes_code.py` can convert an AITemplate model graph to an executable Python program:

```python
from aitemplate.utils.serialization.serdes_code import dump_program

# Generate Python code for the model
dump_program(output_tensor, "model_code.py")
```

This creates a Python file that instantiates the same graph when executed, making it easier to extract specific subgraphs for debugging or to share minimal reproducible examples.

```mermaid
flowchart TD
    Original["Original AIT Model"] --> DumpProgram["dump_program()"]
    DumpProgram --> PythonCode["Python Code File"]
    PythonCode --> GetProgram["get_program()"]
    GetProgram --> Reconstructed["Reconstructed AIT Model"]
```

Sources: [python/aitemplate/utils/serialization/serdes_code.py:15-417](), [python/aitemplate/utils/serialization/ait_program.py:15-92]()

## Memory Planning Visualization

AITemplate performs memory planning to optimize memory usage during model execution. The memory planning algorithms can be visualized to understand how tensors are laid out in memory.

### Memory Planning Algorithms

AITemplate supports different memory planning strategies:

1. **Greedy-by-size**: Optimized algorithm that minimizes memory footprint
2. **Simple Multistream**: Planning for parallel execution on multiple streams
3. **Naive**: Simple linear allocation (less optimized)

```mermaid
flowchart TD
    Graph["AITemplate Graph"] --> MemoryPlanning["memory_planning()"]
    MemoryPlanning --> GreedyBySize["greedy_by_size_memory_planning()"]
    MemoryPlanning --> SimpleMultistream["simple_multistream_memory_planning()"]
    MemoryPlanning --> Naive["naive_memory_planning()"]
    
    GreedyBySize --> TensorUsage["_make_tensor_usage_records()"]
    SimpleMultistream --> TensorUsageMulti["_make_tensor_usage_records_simple_multistream()"]
    
    TensorUsage --> GreedyAlgo["_greedy_by_size_memory_planning()"]
    TensorUsageMulti --> GreedyAlgo
    
    GreedyAlgo --> Result["Memory Layout:
    - max_blob: size needed for activations
    - constant_offset: size needed for constants
    - workspace: size needed for scratch memory"]
```

Sources: [python/aitemplate/compiler/transform/memory_planning.py:15-467]()

## Example Usage in a Tutorial

The AITemplate documentation includes a tutorial on how to visualize a model graph:

```python
# Define an AITemplate model
output_tensor = gen_ait_model()

# Apply optimizations
graph = apply_optimizations(output_tensor)

# Generate visualization
plot_graph(graph, file_path="ait_model.html")
```

This visualization helps developers understand model structure and verify that transformations are applied correctly.

Sources: [docs/source/tutorial/how_to_visualize.rst:1-86]()

## Summary

AITemplate provides comprehensive tools for visualizing and debugging computation graphs. These tools help developers:

1. **Understand model structure** through interactive visualizations
2. **Identify performance bottlenecks** with profiling and timing analysis
3. **Debug model issues** with detailed graph information
4. **Verify graph transformations** applied during optimization
5. **Optimize memory usage** with visualizable memory planning

Used together, these tools provide powerful capabilities for developing and optimizing AI models with AITemplate.

---

# Page: FX2AIT: PyTorch to AITemplate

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

# Page: Operator Conversion

# Operator Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fx2ait/fx2ait/acc_tracer/acc_ops.py](fx2ait/fx2ait/acc_tracer/acc_ops.py)
- [fx2ait/fx2ait/converters/ait_converters.py](fx2ait/fx2ait/converters/ait_converters.py)
- [fx2ait/fx2ait/converters/utils.py](fx2ait/fx2ait/converters/utils.py)
- [fx2ait/fx2ait/test/converters/test_ait_index_select.py](fx2ait/fx2ait/test/converters/test_ait_index_select.py)
- [fx2ait/fx2ait/test/converters/test_ait_square.py](fx2ait/fx2ait/test/converters/test_ait_square.py)
- [python/aitemplate/backend/backend_spec.py](python/aitemplate/backend/backend_spec.py)
- [python/aitemplate/backend/cuda/elementwise/custom_math.cuh](python/aitemplate/backend/cuda/elementwise/custom_math.cuh)
- [python/aitemplate/compiler/ops/common/epilogue.py](python/aitemplate/compiler/ops/common/epilogue.py)
- [python/aitemplate/compiler/ops/common/math.py](python/aitemplate/compiler/ops/common/math.py)
- [python/aitemplate/compiler/public/__init__.py](python/aitemplate/compiler/public/__init__.py)
- [python/aitemplate/frontend/nn/activation.py](python/aitemplate/frontend/nn/activation.py)
- [tests/unittest/ops/test_activation.py](tests/unittest/ops/test_activation.py)
- [tests/unittest/ops/test_nn_gelu.py](tests/unittest/ops/test_nn_gelu.py)

</details>



This page explains how PyTorch operations are converted to AITemplate (AIT) operations within the FX2AIT conversion system. It details the architecture of the operator conversion system, how converters are registered and implemented, and how to extend the system with custom converters.

For information about general PyTorch to AITemplate conversion, see [FX2AIT: PyTorch to AITemplate](#3). For details on tensor specification handling, see [Tensor Specifications](#3.2).

## Conversion Architecture Overview

The operator conversion system in AITemplate is responsible for transforming PyTorch operations in an FX graph into equivalent AIT operations. It works as a part of the broader FX2AIT conversion pipeline.

```mermaid
flowchart TD
    subgraph "AITemplate Operator Conversion"
        AccOps["acc_ops\n(Accelerator Operations)"] --> |@ait_converter| AitConverters["Converter Functions"]
        AitConverters --> |Transformation| AitOps["AITemplate Operations"]
        AitOps --> |Backend Mapping| BackendImpl["Backend-Specific Implementation"]
    end

    subgraph "FX2AIT Pipeline"
        PyTorchModel["PyTorch Model"] --> FXTracer["FX Graph Tracer"]
        FXTracer --> FXGraph["FX Graph"]
        FXGraph --> Normalizer["Normalizer"]
        Normalizer --> AccGraph["Accelerated Ops Graph"]
        AccGraph --> ConverterInterpreter["Converter Interpreter"]
        ConverterInterpreter --> AccOps
    end
```

Sources: [fx2ait/fx2ait/converters/ait_converters.py:1-113](). [fx2ait/fx2ait/acc_tracer/acc_ops.py:15-34]()

## Key Components

### 1. acc_ops: Accelerator Operations

`acc_ops` (accelerator operations) are normalized operations derived from PyTorch operations during the FX tracing process. These operations act as an intermediate representation that is then converted to AITemplate operations.

```mermaid
classDiagram
    class acc_ops {
        +sigmoid(input)
        +add(input, other)
        +mul(input, other)
        +matmul(input, other)
        +linear(input, weight, bias)
        +softmax(input, dim)
        +relu(input)
        +...()
    }
```

Sources: [fx2ait/fx2ait/acc_tracer/acc_ops.py:34-100]()

### 2. Converter Registry

Converters are registered using the `@ait_converter` decorator, which associates each converter function with a specific `acc_ops` operation.

```mermaid
flowchart LR
    Operation["acc_ops.operation"] --> |"@ait_converter"| ConverterFunc["converter_function"]
    ConverterFunc --> |"returns"| AITOps["AITemplate operation"]
```

Sources: [fx2ait/fx2ait/converters/ait_converters.py:103-113]()

### 3. Converter Functions

Each converter function follows a standard signature and is responsible for transforming an `acc_ops` operation into its AITemplate equivalent:

```
@ait_converter(acc_ops.operation)
def acc_ops_operation(
    target: Target,
    args: Tuple[Argument, ...],
    kwargs: Dict[str, Argument],
    name: str
) -> ConverterOutput:
    # Conversion implementation
    return ait_operation(...)
```

Sources: [fx2ait/fx2ait/converters/ait_converters.py:103-113](). [fx2ait/fx2ait/converters/ait_converters.py:114-146]()

### 4. AITemplate Operations

AITemplate operations are typically created using factory functions from the `aitemplate.compiler.public` module, configured with appropriate arguments derived from the PyTorch operation.

Sources: [python/aitemplate/compiler/public/__init__.py:15-93]()

## Conversion Patterns

### 1. Elementwise Operations

Most unary and binary elementwise operations follow a similar conversion pattern:

```mermaid
flowchart TD
    AccUnaryOp["acc_ops.unary_op(input)"] --> |converter| AitElementwise["elementwise(FuncEnum.UNARY_OP)(input)"]
    AccBinaryOp["acc_ops.binary_op(input, other)"] --> |converter| AitBinaryElementwise["elementwise(FuncEnum.BINARY_OP)(input, other)"]
```

Examples of elementwise operations include:
- Unary: sigmoid, tanh, relu, abs, exp, log
- Binary: add, subtract, multiply, divide

Sources: [fx2ait/fx2ait/converters/ait_converters.py:103-205](). [python/aitemplate/compiler/ops/common/epilogue.py:34-70]()

### 2. Reduction Operations

Reduction operations like sum, mean, max, and min are converted using a specialized helper function:

```mermaid
flowchart TD
    AccReduceOp["acc_ops.reduce_op(input, dim, keepdim)"] --> |create_reduce_op| AitReduceOp["reduce_op(dim=dim, keepdim=keepdim)(input)"]
```

Sources: [fx2ait/fx2ait/converters/ait_converters.py:261-298](). [fx2ait/fx2ait/converters/utils.py:44-64]()

### 3. Matrix Operations

Matrix operations like matmul and linear have specialized converters that handle different tensor shapes and configurations:

```mermaid
flowchart TD
    AccLinear["acc_ops.linear(input, weight, bias)"] --> |converter| GemmRcr["gemm_rcr()(input, weight)"]
    GemmRcr --> |if bias| AddBias["elementwise(FuncEnum.ADD)(result, bias)"]
    
    AccMatmul["acc_ops.matmul(input, other)"] --> ShapeCheck{Check shapes}
    ShapeCheck --> |2D| GemmRrr["gemm_rrr()(input, other)"]
    ShapeCheck --> |3D| BmmRrr["bmm_rrr()(input, other)"]
    ShapeCheck --> |4D| Reshape4D["reshape + bmm_rrr + reshape"]
```

Sources: [fx2ait/fx2ait/converters/ait_converters.py:302-320](). [fx2ait/fx2ait/converters/ait_converters.py:1097-1160]()

### 4. Tensor Manipulation Operations

Operations that alter tensor shape or organization (reshape, permute, cat, etc.) have specialized converters:

```mermaid
flowchart TD
    AccReshape["acc_ops.reshape(input, shape)"] --> |converter| AitReshape["reshape()(input, shape)"]
    AccPermute["acc_ops.permute(input, permutation)"] --> |converter| AitPermute["permute()(input, permutation)"]
    AccCat["acc_ops.cat(tensors, dim)"] --> |converter| AitConcatenate["concatenate()(tensors, dim=dim)"]
```

Sources: [fx2ait/fx2ait/converters/ait_converters.py:392-434](). [fx2ait/fx2ait/converters/ait_converters.py:806-819]()

## Function Enumeration and Backend Mapping

AITemplate uses a `FuncEnum` enumeration to identify different operation types, which are then mapped to backend-specific functions based on data type:

```mermaid
flowchart LR
    FuncEnum["FuncEnum.OPERATION"]
    DataType["Tensor Data Type\n(half, half2, float, etc.)"]
    
    FuncEnum --> BackendMapping["Backend Function Mapping"]
    DataType --> BackendMapping
    
    BackendMapping --> BackendFunc["Backend-Specific\nFunction Implementation"]
```

Example mappings for different data types:

| Operation | half | half2 | bfloat16 | float |
|-----------|------|-------|----------|-------|
| ADD | __hadd | __hadd2 | __hadd | __fadd_rn |
| SIGMOID | hsigmoid_custom | h2sigmoid_custom | hsigmoid_custom | fsigmoid_custom |
| TANH | fast_tanh | fast_tanh | fast_tanh | tanh |
| RELU | relu | relu | relu | relu |

Sources: [python/aitemplate/compiler/ops/common/epilogue.py:34-70](). [python/aitemplate/backend/backend_spec.py:119-344]()

## Example Converter Implementation

Here's a breakdown of how a typical converter works, using the sigmoid converter as an example:

```mermaid
flowchart TD
    FXGraph["FX Graph\n(PyTorch sigmoid)"] --> |"traced as"| AccOp["acc_ops.sigmoid(input)"]
    AccOp --> |"@ait_converter"| SigmoidConverter["acc_ops_sigmoid function"]
    SigmoidConverter --> |"creates"| AitElementwise["elementwise(FuncEnum.SIGMOID)(input)"]
    AitElementwise --> |"mapped to backend"| BackendFunc["Backend sigmoid function\n(hsigmoid_custom, fsigmoid_custom, etc.)"]
```

The converter function:
1. Extracts the input tensor from kwargs
2. Verifies that it's an AITTensor
3. Creates and returns an AITemplate elementwise operation with the SIGMOID function enum

Sources: [fx2ait/fx2ait/converters/ait_converters.py:103-113]()

## Custom Operation Converters

Some operations require more complex conversion logic. For example, converting `torch.nn.functional.silu` requires creating a sigmoid operation followed by multiplication:

```mermaid
flowchart TD
    AccSilu["acc_ops.silu(input)"] --> SiluConverter["silu converter function"]
    SiluConverter --> |"creates"| SigmoidNode["sigmoid(input)"]
    SigmoidNode --> |"creates"| MulNode["mul(sigmoid_result, input)"]
```

Sources: [fx2ait/fx2ait/acc_tracer/acc_ops.py:938-953]()

## Operation Support and Extension

AITemplate supports a wide range of PyTorch operations, but not all PyTorch operations have direct equivalents. The system can be extended by:

1. Registering new `acc_ops` operations with `@register_acc_op`
2. Creating new converter functions with `@ait_converter`
3. Implementing new operation types in the backend

The current list of supported operations is defined in `FuncEnum`, which includes arithmetic, trigonometric, activation, and other mathematical functions.

Sources: [python/aitemplate/compiler/ops/common/epilogue.py:34-70](). [python/aitemplate/compiler/ops/common/math.py:15-131]()

## Layout Transformation

A key aspect of operation conversion is handling layout differences between PyTorch and AITemplate:

```mermaid
flowchart LR
    PyTorchNCHW["PyTorch NCHW Layout\n(batch, channels, height, width)"] --> |"ait_nchw2nhwc"| AitNHWC["AITemplate NHWC Layout\n(batch, height, width, channels)"]
    AitNHWC --> |"conversion operations"| AitNHWCResult["AITemplate Result\n(NHWC Layout)"]
    AitNHWCResult --> |"ait_nhwc2nchw"| PyTorchNCHWResult["PyTorch NCHW Result"]
```

This transformation is particularly important for operations like convolutions and pooling.

Sources: [fx2ait/fx2ait/converters/utils.py:188-233]()

## Performance Considerations

The operator conversion system aims to optimize performance by:

1. Efficiently mapping operations to hardware-specific implementations
2. Fusing operations where possible (handled by separate fusion passes)
3. Using vectorized datatypes (half2, bfloat16_2) when applicable
4. Reusing existing code paths for similar operations

Sources: [python/aitemplate/backend/backend_spec.py:346-367](). [python/aitemplate/backend/cuda/elementwise/custom_math.cuh:15-250]()

---

# Page: Tensor Specifications

# Tensor Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fx2ait/fx2ait/ait_module.py](fx2ait/fx2ait/ait_module.py)
- [fx2ait/fx2ait/find_batch_size_dim.py](fx2ait/fx2ait/find_batch_size_dim.py)
- [fx2ait/fx2ait/fx2ait.py](fx2ait/fx2ait/fx2ait.py)
- [fx2ait/fx2ait/lower/lower_settings.py](fx2ait/fx2ait/lower/lower_settings.py)
- [fx2ait/fx2ait/tensor_spec.py](fx2ait/fx2ait/tensor_spec.py)
- [fx2ait/fx2ait/test/test_tensor_spec.py](fx2ait/fx2ait/test/test_tensor_spec.py)

</details>



This page documents the tensor specification system used in AITemplate's FX2AIT conversion process. Tensor specifications define how PyTorch tensors are represented in AITemplate's intermediate representation, particularly focusing on tensor shapes, data types, and handling of dynamic dimensions. Tensor specs play a critical role in the conversion pipeline described in [FX2AIT: PyTorch to AITemplate](#3) and are utilized by the [Operator Conversion](#3.1) system.

## Purpose and Role in AITemplate

The tensor specification system provides a bridge between PyTorch's tensor representation and AITemplate's tensor representation, handling the conversion of tensor metadata such as shapes and data types. It specifically addresses:

1. Dynamic dimension handling - Creating specifications that can accommodate variable-sized dimensions
2. Batch size detection - Intelligently determining which dimension corresponds to the batch size
3. Tensor conversion - Transforming between PyTorch and AITemplate tensor formats
4. Jagged tensor support - Special handling for variable-length sequence data

```mermaid
flowchart LR
    PyTorchTensor["PyTorch Tensor"] --> FX2AIT["FX2AIT Conversion"]
    FX2AIT --> TensorSpecs["TensorSpec Objects"]
    TensorSpecs --> AITInterpreter["AIT Interpreter"]
    AITInterpreter --> AITTensor["AITemplate Tensors"]
    
    subgraph "Tensor Specification System"
        TensorSpecs
        BatchSizeDetection["Batch Size Detection"]
        DynamicDims["Dynamic Dimensions"]
        JaggedTensorHandling["Jagged Tensor Handling"]
    end
    
    TensorSpecs --> BatchSizeDetection
    TensorSpecs --> DynamicDims
    TensorSpecs --> JaggedTensorHandling
```

Sources: [fx2ait/fx2ait/tensor_spec.py:26-46](). [fx2ait/fx2ait/fx2ait.py:56-71]()

## TensorSpec Class

The fundamental class of the tensor specification system is `TensorSpec`, which encapsulates information about a tensor's shape and data type. It bridges the gap between PyTorch's tensor representation and AITemplate's expected input format.

```mermaid
classDiagram
    class TensorSpec {
        +shape: List[IntVar]
        +dtype: torch.dtype
        +__init__(shape, dtype)
        +__eq__(other)
        +__str__()
        +from_two_input_lists()
        +from_input_list_with_batch_size()
        +from_input_list_with_batch_size_jagged_tensor()
        +find_batch_size_dim()
        +to_random_tensor()
    }
    
    class IntVar {
        +values: List[int]
        +name: str
    }
    
    class IntImm {
        +value: int
    }
    
    TensorSpec -- IntVar : contains
    IntVar <|-- IntImm
```

The `TensorSpec` class stores:
- `shape`: A list of AITemplate `IntVar` objects representing tensor dimensions
- `dtype`: The PyTorch data type of the tensor

Sources: [fx2ait/fx2ait/tensor_spec.py:26-46]()

## Dynamic Dimension Handling

A critical feature of AITemplate is supporting dynamic tensor dimensions, particularly to handle variable batch sizes. The `TensorSpec` class provides several factory methods for creating tensor specifications with dynamic dimensions.

### Creating Specifications from Two Input Lists

The `from_two_input_lists` method compares two sets of inputs and identifies dynamic dimensions by detecting differences in shape values:

```mermaid
flowchart TD
    Inputs1["Inputs with Min Dynamic Dim Values"] --> Compare["Compare Dimensions"]
    Inputs2["Inputs with Max Dynamic Dim Values"] --> Compare
    Compare --> Match{"Dimensions Match?"}
    Match -- "Yes" --> CreateIntImm["Create IntImm(value)"]
    Match -- "No" --> CreateIntVar["Create IntVar([min, max], name)"]
    CreateIntImm --> BuildShape["Build Shape List"]  
    CreateIntVar --> BuildShape
    BuildShape --> CreateTensorSpec["Create TensorSpec(shape, dtype)"]
```

This method assumes:
1. Two lists of inputs have the same structure but differ at dynamic dimensions
2. The difference in values represents the min/max range for that dimension

Sources: [fx2ait/fx2ait/tensor_spec.py:51-97](), [fx2ait/fx2ait/test/test_tensor_spec.py:24-62]()

### Other Dynamic Dimension Utilities

Additional methods help create tensor specifications with dynamic dimensions:

- `gen_int_var_min_max`: Creates appropriate `IntVar` or `IntImm` based on min/max values
- `create_spec_from_shapes`: Creates specs directly from lists of min/max shape values
- `create_spec_from_int_vars`: Creates specs from pre-constructed `IntVar` objects

Sources: [fx2ait/fx2ait/tensor_spec.py:163-206]()

## Batch Size Detection and Handling

The system includes intelligent batch size detection to automatically identify which dimension in a tensor corresponds to the batch size.

### Batch Size Dimension Detection

The `find_batch_size_dim` function analyzes tensor shapes and identifies the most likely batch dimension:

```mermaid
flowchart TD
    Inputs["Input Tensors"] --> CheckUniform{"All first dims same?"}
    CheckUniform -- "Yes" --> UseFirstDim["Use first dimension"]
    CheckUniform -- "No" --> AnalyzeDims["Count dimension frequency and position"]
    AnalyzeDims --> SortByFrequency["Sort dimensions by frequency"]
    SortByFrequency --> Check1{"Most frequent is 1?"}
    Check1 -- "Yes and can_dim_value_one_be_dynamic=False" --> UseSecondMostFrequent["Use second most frequent"]
    Check1 -- "No or can_dim_value_one_be_dynamic=True" --> UseMostFrequent["Use most frequent dimension"]
    UseFirstDim --> AssignPerTensor["Assign batch dim for each tensor"]
    UseSecondMostFrequent --> AssignPerTensor
    UseMostFrequent --> AssignPerTensor
```

The detection algorithm:
1. Checks if all tensors have the same first dimension
2. Otherwise, counts frequency of each dimension value
3. Selects the most frequent dimension value as the batch size
4. Considers position (leftmost is preferred) when frequencies tie

Sources: [fx2ait/fx2ait/find_batch_size_dim.py:20-90]()

### Creating Specifications with Dynamic Batch Size

The `from_input_list_with_batch_size` method uses the detected batch dimension to create specifications with dynamic batch sizes:

```python
# Example usage:
inputs = [torch.empty([10, 3, 4]), torch.empty([10, 6])]
specs = TensorSpec.from_input_list_with_batch_size(inputs, max_batch_size=32)
# Results in:
# specs[0] = TensorSpec([IntVar([1, 32], "batch_size"), IntImm(3), IntImm(4)], torch.float32)
# specs[1] = TensorSpec([IntVar([1, 32], "batch_size"), IntImm(6)], torch.float32)
```

This method is particularly useful for recommendation models and other networks with variable batch sizes.

Sources: [fx2ait/fx2ait/tensor_spec.py:242-263](), [fx2ait/fx2ait/test/test_tensor_spec.py:64-180]()

## Jagged Tensor Support

Jagged tensors (tensors with variable-length sequences) require special handling during conversion. The system includes dedicated methods for creating specifications for jagged tensors.

```mermaid
flowchart TD
    Inputs["Input Tensors"] --> IdentifyJagged["Identify Jagged Tensors"]
    IdentifyJagged --> IdentifyOffsets["Identify Offsets Tensors"]
    IdentifyOffsets --> InferMaxSeqLen["Infer Max Sequence Length"]
    InferMaxSeqLen --> CreateSpecs["Create Tensor Specs"]
    
    subgraph "Jagged Tensor Handling"
        IdentifyJagged
        IdentifyOffsets
        InferMaxSeqLen
        CreateSpecs
    end
    
    CreateSpecs --> JaggedTensorSpec["Jagged Tensor Spec with dynamic dim:[0, batch_size*max_seq_len]"]
    CreateSpecs --> OffsetsTensorSpec["Offsets Tensor Spec with dynamic dim:[2, batch_size+1]"]
    CreateSpecs --> RegularTensorSpec["Regular Tensor Specs"]
```

The system provides:
- `from_input_list_with_batch_size_jagged_tensor`: Creates specs for jagged tensors with dynamic batch sizes
- `_get_max_seq_lens_from_offsets`: Infers maximum sequence length from offset tensors
- `try_getting_jagged_tensor_map`: Maps jagged tensors to their corresponding offset tensors

Jagged tensors are identified by their dimensions and corresponding offset tensors, allowing the system to create appropriate specifications with correct dynamic dimension ranges.

Sources: [fx2ait/fx2ait/tensor_spec.py:266-471]()

## Integration with AITemplate

The `TensorSpec` system integrates with AITemplate through the `AITInterpreter`, which uses tensor specifications to create AITemplate tensors during model conversion.

```mermaid
flowchart LR
    PyTorchModel["PyTorch Model"] --> FXSplitter["FX Graph Splitter"]
    FXSplitter --> AITSection["AIT-Compatible Subgraph"]
    AITSection --> SampleInputs["Sample Inputs"]
    SampleInputs --> TensorSpecs["TensorSpec Creation"]
    TensorSpecs --> AITInterpreter["AITInterpreter"]
    AITInterpreter --> AITTensors["AITemplate Tensors"]
    AITTensors --> AITCompilation["AIT Compilation"]
    
    style TensorSpecs stroke-width:3px
```

When initializing the `AITInterpreter`, tensor specifications are provided to define the shapes and types of the model's inputs:

```python
interpreter = AITInterpreter(
    module=fx_module,
    input_specs=input_specs,  # List of TensorSpec objects
    ...
)
```

During interpretation, the `AITInterpreter` uses these specifications to create AITemplate tensor objects with the appropriate shapes and data types, which are then passed to the AITemplate compiler.

Sources: [fx2ait/fx2ait/fx2ait.py:56-71](), [fx2ait/fx2ait/fx2ait.py:130-134](), [fx2ait/fx2ait/fx2ait.py:304-344]()

## Configuration Options

The tensor specification system can be configured through the `LowerSettings` class, which includes options affecting how tensor specifications are created:

| Setting | Description | Default |
|---------|-------------|---------|
| `max_batch_size` | Maximum batch size for dynamic dimensions | 2048 |
| `precision` | Precision for tensor data types (FP16, FP32, INT8) | FP16 |
| `allow_int_inputs` | Whether to allow integer input tensors | False |
| `additional_inputs` | Additional inputs for determining batch dimension ranges | None |

These settings influence how tensor specifications are created and used during the conversion process.

Sources: [fx2ait/fx2ait/lower/lower_settings.py:31-98]()

## Test Utilities

The `TensorSpec` class includes utility methods for testing and validation:

- `to_random_tensor`: Creates a random PyTorch tensor with the shape defined by the specification
- `to_specific_tensor`: Creates a PyTorch tensor filled with a specific value
- `create_inputs_from_specs`: Creates a list of random or specific tensors from specifications

These utilities are useful for testing models with different input shapes and validating the tensor specification system.

Sources: [fx2ait/fx2ait/tensor_spec.py:208-239]()

## Summary

The tensor specification system plays a critical role in the FX2AIT conversion process, providing a flexible and robust mechanism for handling tensor shapes and data types. Its key strengths include:

1. Support for dynamic dimensions, particularly batch sizes
2. Intelligent batch dimension detection
3. Special handling for jagged tensors
4. Seamless integration with AITemplate's compiler

By providing these capabilities, the system enables efficient conversion of PyTorch models to AITemplate, facilitating high-performance model inference on supported hardware.

---

# Page: Graph Splitting and AITModule

# Graph Splitting and AITModule

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fx2ait/fx2ait/ait_splitter.py](fx2ait/fx2ait/ait_splitter.py)
- [fx2ait/fx2ait/csrc/AITModel.cpp](fx2ait/fx2ait/csrc/AITModel.cpp)
- [fx2ait/fx2ait/csrc/AITModel.h](fx2ait/fx2ait/csrc/AITModel.h)
- [fx2ait/fx2ait/csrc/AITModelImpl.cpp](fx2ait/fx2ait/csrc/AITModelImpl.cpp)
- [fx2ait/fx2ait/csrc/AITModelImpl.h](fx2ait/fx2ait/csrc/AITModelImpl.h)
- [fx2ait/fx2ait/lower/lower.py](fx2ait/fx2ait/lower/lower.py)
- [fx2ait/fx2ait/test/test_ait_splitter.py](fx2ait/fx2ait/test/test_ait_splitter.py)
- [fx2ait/fx2ait/test/test_fx2ait.py](fx2ait/fx2ait/test/test_fx2ait.py)
- [fx2ait/fx2ait/tools/ait_minimizer.py](fx2ait/fx2ait/tools/ait_minimizer.py)
- [fx2ait/fx2ait/tools/common_aten2ait.py](fx2ait/fx2ait/tools/common_aten2ait.py)
- [fx2ait/fx2ait/tools/common_fx2ait.py](fx2ait/fx2ait/tools/common_fx2ait.py)

</details>



## Purpose and Scope

This document explains how AITemplate splits PyTorch computation graphs to identify AITemplate-compatible operations and how it creates executable modules (AITModules) from these operations. It covers the graph splitting mechanism, module conversion process, and execution flow that enables efficient model execution across PyTorch and AITemplate backends.

For information about the overall AITemplate architecture, see [Overview](#1). For details about the PyTorch to AITemplate conversion process, see [FX2AIT: PyTorch to AITemplate](#3).

## Graph Splitting Overview

AITemplate uses graph splitting to partition PyTorch models into sections that can be accelerated using AITemplate's specialized kernels and sections that need to remain in PyTorch. This process enables selective optimization of portions of the model that can benefit from AITemplate's performance optimizations.

```mermaid
flowchart TD
    PyModel["PyTorch Model"] --> FXTracer["FX Tracer"]
    FXTracer --> AccOps["Accelerated Ops Graph"]
    AccOps --> Splitter["AITSplitter"]
    
    Splitter --> Compatible["AITemplate Compatible Ops"]
    Splitter --> Incompatible["Non-Compatible Ops"]
    
    Compatible --> Interpreter["AITInterpreter"]
    Interpreter --> AitCompiler["AIT Compiler"]
    AitCompiler --> AitLib["Compiled Library"]
    
    AitLib --> AitMod["AITModule"]
    Incompatible --> PyMod["PyTorch Module"]
    
    AitMod --> CompositeMod["Composite Model"]
    PyMod --> CompositeMod
```

Sources: [fx2ait/fx2ait/ait_splitter.py:165-227](), [fx2ait/fx2ait/tools/common_fx2ait.py:96-245]()

## The AITSplitter

The AITSplitter is responsible for analyzing a PyTorch FX graph and identifying which operations can be executed by AITemplate and which need to remain in PyTorch.

### Operation Support Identification

AITSplitter uses an `OperatorSupportBase` instance to determine which operations can be supported by AITemplate:

```mermaid
classDiagram
    class OperatorSupportBase {
        +is_node_supported(submodules, node) bool
    }
    
    class AITOperatorSupport {
        -support_dict: Dict
        +is_node_supported(submodules, node) bool
    }
    
    class AITSplitter {
        -operator_support: OperatorSupportBase
        -settings: AITSplitterSettings
        +generate_split_results() SplitResult
        +node_support_preview()
        -_lower_model_to_backend(mod, inputs)
    }
    
    class AITSplitterSettings {
        +min_acc_module_size: int
        +exclude_support_node_name: Set
        +allow_int_inputs: bool
        +debug_operator_range: Tuple
        +max_acc_splits: int
    }
    
    OperatorSupportBase <|-- AITOperatorSupport
    AITSplitter --> OperatorSupportBase: uses
    AITSplitter --> AITSplitterSettings: uses
```

Sources: [fx2ait/fx2ait/ait_splitter.py:42-108](), [fx2ait/fx2ait/ait_splitter.py:128-162]()

The support for operations is determined by:

1. Checking if there's a registered AITemplate converter for the operation
2. Validating input data types (float16, float32, etc.)
3. Ensuring operations aren't in the exclusion list
4. Verifying the operation won't trigger unnecessary copies

### Splitting Configuration

The `AITSplitterSettings` class controls the splitting behavior:

| Setting | Purpose | Default |
|---------|---------|---------|
| `min_acc_module_size` | Minimum number of operations for acceleration | 10 |
| `exclude_support_node_name` | Specific nodes to exclude from AITemplate | empty set |
| `allow_int_inputs` | Whether to allow integer inputs | false |
| `debug_operator_range` | Range of nodes for debugging | None |
| `max_acc_splits` | Maximum number of AITemplate sections | -1 (unlimited) |

Sources: [fx2ait/fx2ait/ait_splitter.py:111-126](), [fx2ait/fx2ait/test/test_ait_splitter.py:31-311]()

## AITModule Architecture

AITModule is a PyTorch module wrapper around the compiled AITemplate model, allowing seamless integration with PyTorch workflows.

```mermaid
classDiagram
    class AITModule {
        +AITModel engine
        +AITInterpreterResult interp_result
        +forward(*args, **kwargs)
        +profile(inputs, filename, num_iters)
        +create_ait_module_wrapper() static
    }
    
    class AITModel {
        +AITModelImpl impl
        +forward(inputs)
        +profile(inputs, filename, num_iters)
        +serialize()
        +deserialize()
        +register_library_name_to_path_map() static
    }
    
    class AITModelImpl {
        -shared_library_handle
        -model_handle
        -input_names
        -output_names
        +forward(inputs)
        +processInputs()
        +allocateOutputs()
        +processOutputs()
    }
    
    AITModule --> AITModel: contains
    AITModel --> AITModelImpl: contains
```

Sources: [fx2ait/fx2ait/test/test_fx2ait.py:31-115](), [fx2ait/fx2ait/csrc/AITModel.h:22-77](), [fx2ait/fx2ait/csrc/AITModelImpl.h:44-205]()

### AITModel C++ Implementation

The AITModel is implemented in C++ and exposed to Python via PyTorch's custom class mechanism. It handles:

1. Loading the compiled AITemplate library
2. Managing input/output tensors and data types
3. Executing the AITemplate model
4. Serialization for saving/loading models

The implementation uses PyTorch's CUDA allocator to ensure memory compatibility between PyTorch and AITemplate.

Sources: [fx2ait/fx2ait/csrc/AITModelImpl.cpp:132-481](), [fx2ait/fx2ait/csrc/AITModel.cpp:19-119]()

## Execution Flow

The execution flow in a split model involves several key steps:

```mermaid
sequenceDiagram
    participant PyTorch as "Python Frontend"
    participant SplitModule as "Split Module"
    participant AITModule as "AITModule" 
    participant AITModelImpl as "AITModelImpl (C++)"
    participant CompiledLib as "Compiled AITemplate Library"
    
    PyTorch->>SplitModule: forward(inputs)
    
    alt PyTorch Execution Parts
        SplitModule->>SplitModule: Execute PyTorch operations
    end
    
    alt AITemplate Execution Parts
        SplitModule->>AITModule: forward(ait_inputs)
        AITModule->>AITModelImpl: forward(inputs)
        AITModelImpl->>AITModelImpl: processInputs(inputs)
        Note right of AITModelImpl: Convert tensors to AITemplate format
        AITModelImpl->>CompiledLib: Execute kernel
        CompiledLib-->>AITModelImpl: raw_outputs
        AITModelImpl->>AITModelImpl: processOutputs(output_storage)
        Note right of AITModelImpl: Convert outputs to PyTorch tensors
        AITModelImpl-->>AITModule: outputs
        AITModule-->>SplitModule: outputs
    end
    
    SplitModule-->>PyTorch: final_outputs
```

Sources: [fx2ait/fx2ait/csrc/AITModelImpl.cpp:379-481](), [fx2ait/fx2ait/ait_splitter.py:201-224]()

### Input/Output Processing

The transition between PyTorch and AITemplate involves several conversion steps:

1. **Input Processing**: 
   - Apply data type conversion if needed (e.g., to FP16)
   - Ensure contiguous memory layout
   - Convert to AITemplate data structures

2. **Output Processing**:
   - Allocate output tensors using PyTorch's allocator
   - Set appropriate shapes and data types
   - Convert outputs back to PyTorch tensors

Sources: [fx2ait/fx2ait/csrc/AITModelImpl.cpp:298-377](), [fx2ait/fx2ait/csrc/AITModelImpl.cpp:379-425]()

## Using Graph Splitting in Practice

To use graph splitting in AITemplate, you typically follow these steps:

```mermaid
flowchart TD
    PyModel["PyTorch Model"] --> Tracer["acc_tracer.trace()"]
    Tracer --> TracedModel["Traced FX GraphModule"]
    TracedModel --> AITSplitter["AITSplitter(...)"]
    AITSplitter --> SplitResults["generate_split_results()"]
    SplitResults --> LowerFunc["AITLowerer.lower_func()"]
    LowerFunc --> CompositeModel["Composite Model"]
```

The `AITLowerer` class provides a high-level interface for this process:

```python
# Example workflow (simplified)
lowerer = AitLowerer.create(lower_settings)
composite_model = lowerer(pytorch_model, inputs)
```

Sources: [fx2ait/fx2ait/lower/lower.py:144-245](), [fx2ait/fx2ait/tools/common_fx2ait.py:102-184]()

### Practical Considerations

When using graph splitting, consider:

1. **Minimum submodule size**: Set `min_acc_module_size` to avoid accelerating tiny operations that don't benefit from AITemplate
2. **Data types**: AITemplate works best with FP16 tensors
3. **Operation support**: Some PyTorch operations don't have AITemplate equivalents
4. **Memory management**: Transfers between PyTorch and AITemplate can impact performance

Sources: [fx2ait/fx2ait/lower/lower.py:97-108](), [fx2ait/fx2ait/tools/common_fx2ait.py:102-184]()

## Advanced Features

### Serialization Support

AITModule supports serialization through PyTorch's scripting and saving mechanisms:

```python
# Example serialization
scripted_module = torch.jit.trace(ait_module, example_inputs)
torch.jit.save(scripted_module, "model.pt")

# Load saved model
AITModel.register_library_name_to_path_map({"lib_name.so": "/path/to/lib.so"})
loaded_module = torch.jit.load("model.pt")
```

Sources: [fx2ait/fx2ait/test/test_fx2ait.py:36-91](), [fx2ait/fx2ait/csrc/AITModel.cpp:59-118]()

### Constant Management

AITModule supports updating model constants (weights) without recompilation:

```python
# Update weights in-place
weights = {
    "layer1_weight": torch.ones(3, 4).cuda().half(),
    "layer1_bias": torch.zeros(4).cuda().half(),
}
ait_module.engine.update_constants_with_weights(weights)
ait_module.engine.swap_constants()
```

Sources: [fx2ait/fx2ait/csrc/AITModelImpl.cpp:594-666](), [fx2ait/fx2ait/test/test_fx2ait.py:94-105]()

### Profiling Support

AITModule includes built-in profiling capabilities to analyze performance:

```python
# Profile model execution
ait_module.profile(example_inputs, "profile_results.json", num_iters=100)
```

Sources: [fx2ait/fx2ait/csrc/AITModelImpl.cpp:483-533](), [fx2ait/fx2ait/csrc/AITModelImpl.h:63-66]()

## Conclusion

Graph splitting and AITModule are core components of the AITemplate framework that enable efficient execution of PyTorch models by identifying acceleratable subgraphs and compiling them to optimized GPU code. This system allows models to use AITemplate for performance-critical operations while maintaining compatibility with PyTorch's flexible ecosystem.

---

# Page: Backend System

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/env.rst](docs/source/reference/env.rst)
- [python/aitemplate/backend/builder.py](python/aitemplate/backend/builder.py)
- [python/aitemplate/backend/cuda/groupnorm/groupnorm_common.py](python/aitemplate/backend/cuda/groupnorm/groupnorm_common.py)
- [python/aitemplate/backend/cuda/groupnorm/groupnorm_kernel.cuh](python/aitemplate/backend/cuda/groupnorm/groupnorm_kernel.cuh)
- [python/aitemplate/backend/cuda/groupnorm/layer_norm.cuh](python/aitemplate/backend/cuda/groupnorm/layer_norm.cuh)
- [python/aitemplate/backend/cuda/layernorm_sigmoid_mul/layer_norm.cuh](python/aitemplate/backend/cuda/layernorm_sigmoid_mul/layer_norm.cuh)
- [python/aitemplate/backend/cuda/target_def.py](python/aitemplate/backend/cuda/target_def.py)
- [python/aitemplate/backend/cuda/tensor/concatenate_fast.cuh](python/aitemplate/backend/cuda/tensor/concatenate_fast.cuh)
- [python/aitemplate/backend/rocm/target_def.py](python/aitemplate/backend/rocm/target_def.py)
- [python/aitemplate/backend/target.py](python/aitemplate/backend/target.py)
- [python/aitemplate/utils/__init__.py](python/aitemplate/utils/__init__.py)
- [python/aitemplate/utils/debug_settings.py](python/aitemplate/utils/debug_settings.py)
- [python/aitemplate/utils/environ.py](python/aitemplate/utils/environ.py)
- [python/aitemplate/utils/import_path.py](python/aitemplate/utils/import_path.py)
- [python/aitemplate/utils/misc.py](python/aitemplate/utils/misc.py)
- [static/csrc/standalone.cpp](static/csrc/standalone.cpp)
- [static/include/cuda_device_functions.h](static/include/cuda_device_functions.h)
- [static/include/kernels/debug_string.h](static/include/kernels/debug_string.h)
- [static/include/kernels/kat_printf.h](static/include/kernels/kat_printf.h)
- [static/include/rocm_device_functions.h](static/include/rocm_device_functions.h)
- [tests/unittest/ops/test_groupnorm.py](tests/unittest/ops/test_groupnorm.py)

</details>



The Backend System in AITemplate provides hardware-specific implementations for code generation, compilation, and execution on different GPU architectures. This page details the architecture, components, and interfaces that enable AITemplate to target multiple hardware platforms efficiently.

For information about specific operations implemented in backends, see [Operations](#5).

## Architecture Overview

The Backend System abstracts hardware-specific details through a `Target` interface that defines the capabilities and compilation process for each supported hardware platform. Currently, AITemplate supports two backends:

1. **CUDA** - For NVIDIA GPUs
2. **ROCm** - For AMD GPUs 

The Backend System translates the AITemplate IR into optimized hardware-specific code, handles the compilation process, and provides runtime utilities for execution.

```mermaid
flowchart TB
    subgraph "Backend System"
        Target["Target Interface"]
        CUDA["CUDA Backend"]
        ROCm["ROCm Backend"]
        Builder["Builder"]
        
        Target --> CUDA
        Target --> ROCm
        CUDA --> Builder
        ROCm --> Builder
        Builder --> CompiledLib["Compiled Library (.so)"]
    end
    
    AITemplateIR["AITemplate IR"] --> Target
    CompiledLib --> Runtime["AIT Runtime"]
    
    classDef interface fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef implementation fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class Target interface;
    class CUDA,ROCm implementation;
```

Sources:
- [python/aitemplate/backend/target.py]()
- [python/aitemplate/backend/cuda/target_def.py]()
- [python/aitemplate/backend/rocm/target_def.py]()
- [python/aitemplate/backend/builder.py]()

## Target Interface

The `Target` class serves as the base abstraction for all backend implementations, defining a common interface for hardware-specific code generation and compilation.

```mermaid
classDiagram
    class Target {
        +__init__(static_files_path)
        +__enter__()
        +__exit__()
        +current() static
        +template_path()
        +name()
        +cc()
        +compile_cmd(executable)
        +binary_compile_cmd()
        +src_extension()
        +dev_select_flag()
        +select_minimal_algo()
        +get_profile_cache()
        +query_profile_cache()
        +in_ci_env()
    }
    
    Target <|-- CUDA
    Target <|-- ROCM
    
    class CUDA {
        +_target_type = 1
        +_template_path
        +_arch
        +_compile_options
        +__enter__()
        +compile_cmd()
    }
    
    class ROCM {
        +_target_type = 2
        +_template_path
        +_arch
        +_compile_options
        +__enter__()
        +compile_cmd()
    }
```

The `Target` class implements a context manager pattern using `__enter__` and `__exit__` methods. When a target is activated within a context, it becomes the "current" target, accessible via the static `Target.current()` method.

Key methods of the Target interface include:

- **compile_cmd**: Generate compilation commands for the specific hardware
- **src_extension**: Provide the appropriate file extension for source files
- **dev_select_flag**: Control which device is used (e.g., `CUDA_VISIBLE_DEVICES`)
- **query_profile_cache**: Access cached kernel profiling results

Sources:
- [python/aitemplate/backend/target.py:54-514]()

## CUDA Backend

The CUDA Backend targets NVIDIA GPUs, providing specialized code generation and compilation for CUDA hardware. The CUDA backend is implemented in the `CUDA` class, which inherits from the `Target` base class.

```mermaid
flowchart TB
    subgraph "CUDA Backend"
        CUDATarget["CUDA Target"]
        TemplateFiles["CUTLASS Templates"]
        CompileOptions["Compiler Options"]
        ProfileCache["Profile Cache"]
        
        CUDATarget --> TemplateFiles
        CUDATarget --> CompileOptions
        CUDATarget --> ProfileCache
        CompileOptions --> NVCCCmd["NVCC Command"]
    end
    
    AITemplatePasses["AITemplate Graph Optimizations"] --> CUDATarget
    CUDATarget --> CUDALib["CUDA Library (.so)"]
```

### Key features of the CUDA backend:

1. **Architecture-specific compilation**: Supports different NVIDIA compute capabilities (e.g., SM80, SM90)
2. **CUTLASS integration**: Leverages NVIDIA's CUTLASS library for optimized tensor operations
3. **Customizable compilation options**: Exposes various compilation flags including optimization levels, fast math, and debug options

### CUDA backend initialization:

```python
# Create a CUDA target for SM80 architecture
cuda_target = CUDA(template_path=CUTLASS_PATH, arch="80")
```

The CUDA backend handles:
- Compiling source with appropriate flags for the GPU architecture
- Selecting optimized implementations of operations
- Managing host and device memory

Sources:
- [python/aitemplate/backend/cuda/target_def.py:51-242]()
- [python/aitemplate/backend/cuda/target_def.py:288-288]()
- [python/aitemplate/utils/environ.py:46-77]()

## ROCm Backend

The ROCm Backend targets AMD GPUs, providing specialized code generation and compilation for AMD hardware architectures. The ROCm backend is implemented in the `ROCM` class, which inherits from the `Target` base class.

```mermaid
flowchart TB
    subgraph "ROCm Backend"
        ROCMTarget["ROCM Target"]
        TemplateFiles["Composable Kernel Templates"]
        CompileOptions["Compiler Options"]
        ProfileCache["Profile Cache"]
        
        ROCMTarget --> TemplateFiles
        ROCMTarget --> CompileOptions
        ROCMTarget --> ProfileCache
        CompileOptions --> HIPCCCmd["HIPCC Command"]
    end
    
    AITemplatePasses["AITemplate Graph Optimizations"] --> ROCMTarget
    ROCMTarget --> ROCMLib["ROCm Library (.so)"]
```

### Key features of the ROCm backend:

1. **Architecture-specific compilation**: Supports different AMD architectures (e.g., GFX908, GFX90a)
2. **Composable Kernel integration**: Leverages AMD's Composable Kernel library for optimized tensor operations
3. **HIP programming model**: Utilizes the HIP programming model for AMD GPUs

### ROCm backend initialization:

```python
# Create a ROCm target for GFX908 architecture
rocm_target = ROCM(template_path=COMPOSABLE_KERNEL_PATH, arch="GFX908")
```

Sources:
- [python/aitemplate/backend/rocm/target_def.py:45-237]()
- [python/aitemplate/backend/rocm/target_def.py:350-351]()

## Builder System

The Builder system handles the compilation process, managing the generation of executable code from source files produced by the backends. It supports parallel compilation to speed up the build process.

```mermaid
flowchart TB
    subgraph "Builder System"
        BuilderClass["Builder Class"]
        TaskRunner["Task Runner"]
        Makefile["Makefile Generation"]
        BuildCache["Build Cache"]
        
        BuilderClass --> TaskRunner
        BuilderClass --> Makefile
        BuilderClass --> BuildCache
        
        TaskRunner --> CompileTasks["Parallel Compilation Tasks"]
        CompileTasks --> ObjectFiles["Object Files (.obj)"]
        ObjectFiles --> SharedLib["Shared Library (.so)"]
    end
    
    SourceFiles["Generated Source Files"] --> BuilderClass
    CudaBackend["CUDA Backend"] --> BuilderClass
    RocmBackend["ROCm Backend"] --> BuilderClass
```

The Builder system handles:

1. **Source compilation**: Compiles generated source code into object files
2. **Linking**: Creates shared libraries from object files
3. **Profiler execution**: Builds and runs kernel profilers to select optimal implementations
4. **Build caching**: Optimizes rebuild time by caching build artifacts

The Builder leverages the Target interface to determine the appropriate compilation commands for each platform, making it backend-agnostic.

```python
# Create a builder with 8 parallel jobs
builder = Builder(n_jobs=8, timeout=180)

# Build object files
builder.build_objs(file_pairs, cc_cmd)

# Build shared library
builder.build_so(target, objs)
```

Sources:
- [python/aitemplate/backend/builder.py:235-806]()
- [python/aitemplate/utils/environ.py:89-130]()

## Compilation Process

The compilation process translates AITemplate operations into hardware-specific code and compiles them into a shared library. The process involves several steps:

```mermaid
sequenceDiagram
    participant Compiler as AITemplate Compiler
    participant Target as Target Backend
    participant Builder as Builder System
    participant HW as Hardware Compiler (nvcc/hipcc)
    
    Compiler->>Target: Generate source code
    Target->>Target: Apply target-specific optimizations
    Target->>Builder: Source files with compilation options
    Builder->>Builder: Generate Makefile/build scripts
    Builder->>HW: Invoke compiler (parallel)
    HW->>Builder: Compiled objects
    Builder->>HW: Link objects
    HW->>Builder: Shared library
    Builder->>Compiler: Compiled model
```

### Key components in the compilation process:

1. **Compilation flags**: Target-specific compilation options that control optimization level, architecture, and features
2. **Build parallelism**: Parallel compilation to speed up build time
3. **Caching**: Support for caching previously built artifacts
4. **Profiler integration**: Building and running profilers to select optimal kernel implementations

Environment variables control various aspects of the compilation process, including:

| Environment Variable | Description | Default |
|----------------------|-------------|---------|
| `NUM_BUILDERS` | Number of parallel compilation jobs | Number of CPUs |
| `AIT_COMPILER_OPT` | Compiler optimization level | `-O3` |
| `AIT_CUDA_DEBUG_LEVEL` | CUDA debug information level | `0` (no debug info) |
| `AIT_NVCC_CCBIN` | NVCC host compiler path | (system default) |
| `AIT_USE_FAST_MATH` | Enable fast math operations | `1` (enabled) |
| `AIT_BUILD_CACHE_DIR` | Directory for caching build artifacts | Not set (disabled) |

Sources:
- [python/aitemplate/backend/builder.py:311-390]()
- [python/aitemplate/utils/environ.py:27-46]()
- [docs/source/reference/env.rst:9-43]()

## Device Functions

The backend system provides unified device functions that abstract hardware-specific operations, allowing the same code to work across different hardware platforms. These functions are implemented in platform-specific header files.

```mermaid
flowchart LR
    subgraph "Device Functions"
        CommonInterface["Common Interface"]
        CUDAImpl["CUDA Implementation"]
        ROCmImpl["ROCm Implementation"]
        
        CommonInterface --> CUDAImpl
        CommonInterface --> ROCmImpl
    end
    
    subgraph "Device Operations"
        MemoryOps["Memory Operations"]
        StreamOps["Stream Operations"]
        GraphOps["CUDA Graph Operations"]
        EventOps["Event Operations"]
    end
    
    CommonInterface --> MemoryOps
    CommonInterface --> StreamOps
    CommonInterface --> GraphOps
    CommonInterface --> EventOps
    
    AitRuntimeCode["AIT Runtime Code"] --- CommonInterface
```

The device functions include:

1. **Memory operations**: Allocation, deallocation, and copy operations for device memory
2. **Stream operations**: Creation, synchronization, and management of asynchronous execution streams
3. **CUDA Graph operations**: For capturing and replaying sequences of operations (CUDA only)
4. **Event operations**: For timing and synchronization

### Common interface in both backends:

```cpp
// Memory operations
DeviceError DeviceMalloc(Handle* dst, size_t size);
DeviceError DeviceMallocHost(Handle* dst, size_t size);
DeviceError FreeDeviceMemory(Handle src);
DeviceError CopyToDevice(Handle dst, const void* src, size_t size, StreamType stream);

// Stream operations
DeviceError StreamCreate(StreamType* stream, bool non_blocking);
DeviceError StreamSynchronize(StreamType stream);
DeviceError StreamDestroy(StreamType stream);

// Event operations
DeviceError CreateEvent(EventType* event, bool measure_time);
DeviceError EventRecord(EventType event, StreamType stream);
DeviceError EventSynchronize(EventType event);
```

These functions are mapped to their backend-specific implementations (CUDA or ROCm) at compile time.

Sources:
- [static/include/cuda_device_functions.h:34-425]()
- [static/include/rocm_device_functions.h:31-338]()

## Profile Caching System

The Backend System includes a profiling and caching mechanism that helps select the optimal implementation for each operation on specific hardware.

```mermaid
flowchart TD
    subgraph "Profiling System"
        ProfilerGen["Profiler Generator"]
        ProfileExec["Profiler Execution"]
        Cache["Profile Cache DB"]
        
        ProfilerGen --> ProfileExec
        ProfileExec --> Cache
        Cache --> QueryCache["Cache Query"]
    end
    
    Operator["Operator (GEMM, Conv, etc.)"] --> ProfilerGen
    QueryCache --> KernelSelect["Kernel Selection"]
    KernelSelect --> CodeGen["Code Generation"]
```

The profiling process:

1. **Generate profilers**: Creates small executables to benchmark different kernel implementations
2. **Run profilers**: Executes the profilers to measure performance
3. **Cache results**: Stores the optimal implementation in a cache database
4. **Query cache**: Selects the best implementation based on cached results

Environment variables control profiling behavior:

| Environment Variable | Description | Default |
|----------------------|-------------|---------|
| `CACHE_DIR` | Directory for profile cache | `~/.aitemplate` |
| `FLUSH_PROFILE_CACHE` | Force recreate the cache | `0` (disabled) |
| `DISABLE_PROFILER_CODEGEN` | Skip profiler generation | `0` (disabled) |
| `FORCE_PROFILE` | Always run profiling | `0` (disabled) |

Sources:
- [python/aitemplate/backend/target.py:299-421]()
- [docs/source/reference/env.rst:44-61]()

## Backend Extension

AITemplate's Backend System is designed to be extensible, allowing for new hardware targets to be added. To create a new backend, developers must:

1. Create a new class that inherits from the `Target` base class
2. Implement required methods such as `compile_cmd`, `src_extension`, etc.
3. Register the backend using the registry system

```python
# Example of registering a new backend
@registry.reg("new_backend.create_target")
def create_target(template_path, arch, **kwargs):
    return NewBackend(template_path=template_path, arch=arch, **kwargs)
```

Sources:
- [python/aitemplate/backend/cuda/target_def.py:613-615]()
- [python/aitemplate/backend/rocm/target_def.py:349-351]()

## Environment Variable Configuration

The Backend System's behavior can be customized through various environment variables that control compilation, optimization, and profiling. These variables provide fine-grained control over the build process without requiring code changes.

| Category | Environment Variable | Description |
|----------|----------------------|-------------|
| **Compilation** | `NUM_BUILDERS` | Number of parallel compilation jobs |
| | `AIT_COMPILER_OPT` | Compiler optimization level |
| | `AIT_NVCC_CCBIN` | NVCC host compiler path |
| | `AIT_CUDA_DEBUG_LEVEL` | Level of debug info (0-2) |
| | `AIT_ENABLE_PTXAS_INFO` | Enable verbose PTXAS output |
| **Optimization** | `AIT_USE_FAST_MATH` | Enable fast math operations |
| | `AIT_USE_TANH_FOR_SIGMOID` | Use tanh to approximate sigmoid |
| | `AIT_ENABLE_CUDA_LTO` | Enable Link Time Optimization |
| **Profiling** | `CACHE_DIR` | Profile cache directory |
| | `FLUSH_PROFILE_CACHE` | Force recreate the cache |
| | `FORCE_PROFILE` | Always run profiling |
| **Advanced** | `AIT_TIME_COMPILATION` | Time each compilation command |
| | `AIT_MULTISTREAM_MODE` | Enable multi-stream execution |
| | `AIT_ENABLE_STANDALONE` | Generate standalone executables |

Sources:
- [docs/source/reference/env.rst:9-79]()
- [python/aitemplate/utils/environ.py:27-304]()

## Debug Support

The Backend System includes features to help debug model execution and performance:

1. **Device property inspection**: Functions to query and display hardware capabilities
2. **Profiler annotations**: Support for inserting NVTX/ROCTx ranges for profiler visualization
3. **Standalone executable generation**: Creates executables that can run without Python

```mermaid
flowchart LR
    subgraph "Debug Facilities"
        PropertyInspection["Hardware Property Inspection"]
        ProfilerAnnotation["Profiler Annotations"]
        StandaloneExe["Standalone Executable Generation"]
        NanInfChecking["NaN/Inf Checking"]
    end
    
    DeviceCode["Device Code"] --> PropertyInspection
    ModelExecution["Model Execution"] --> ProfilerAnnotation
    BuildSystem["Build System"] --> StandaloneExe
    RuntimeChecks["Runtime Checks"] --> NanInfChecking
```

The `AITDebugSettings` class controls various debug options:

```python
debug_settings = AITDebugSettings(
    check_all_nan_and_inf=True,  # Check for NaN/Inf values
    check_all_outputs=True,      # Print tensor values
    gen_profiler_annotation=True, # Add profiler annotations
    gen_standalone=True          # Generate standalone executable
)
```

The standalone executable feature allows running and debugging models without Python dependencies.

Sources:
- [static/include/cuda_device_functions.h:87-228]()
- [static/include/rocm_device_functions.h:90-164]()
- [python/aitemplate/utils/debug_settings.py:15-47]()
- [static/csrc/standalone.cpp:17-29]()

---

# Page: CUDA and ROCm Target Definitions

# CUDA and ROCm Target Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [docker/Dockerfile.cuda](docker/Dockerfile.cuda)
- [docs/source/reference/env.rst](docs/source/reference/env.rst)
- [fx2ait/fx2ait/__init__.py](fx2ait/fx2ait/__init__.py)
- [fx2ait/fx2ait/example/benchmark_utils.py](fx2ait/fx2ait/example/benchmark_utils.py)
- [fx2ait/fx2ait/extension.py](fx2ait/fx2ait/extension.py)
- [fx2ait/setup.py](fx2ait/setup.py)
- [python/aitemplate/backend/builder.py](python/aitemplate/backend/builder.py)
- [python/aitemplate/backend/cuda/target_def.py](python/aitemplate/backend/cuda/target_def.py)
- [python/aitemplate/backend/rocm/target_def.py](python/aitemplate/backend/rocm/target_def.py)
- [python/aitemplate/backend/target.py](python/aitemplate/backend/target.py)
- [python/aitemplate/testing/detect_target.py](python/aitemplate/testing/detect_target.py)
- [python/aitemplate/utils/__init__.py](python/aitemplate/utils/__init__.py)
- [python/aitemplate/utils/debug_settings.py](python/aitemplate/utils/debug_settings.py)
- [python/aitemplate/utils/environ.py](python/aitemplate/utils/environ.py)
- [python/aitemplate/utils/import_path.py](python/aitemplate/utils/import_path.py)
- [python/aitemplate/utils/misc.py](python/aitemplate/utils/misc.py)

</details>



## Introduction

The AITemplate framework provides hardware-specific implementations through target definitions that abstract the differences between NVIDIA (CUDA) and AMD (ROCm) GPU architectures. Target definitions specify how code generation, compilation, and profiling should be performed for each hardware platform. This document describes the CUDA and ROCm target classes, their implementation details, and configurations available for optimizing performance on different GPU architectures.

For information about the general backend architecture, see [Backend System](#4), and for information about the compilation process, see [Builder and Compilation Process](#4.2).

## Target Architecture Overview

Targets in AITemplate provide a hardware abstraction layer that enables the framework to generate optimized code for different GPU architectures. Each target implements platform-specific compilation commands, profiling mechanisms, and optimization techniques.

```mermaid
classDiagram
    class Target {
        +_target_type: int
        +_template_path: str
        +_profile_cache: ProfileCacheDB
        +template_path()
        +cc()
        +compile_cmd()
        +binary_compile_cmd()
        +src_extension()
        +dev_select_flag()
        +__enter__()
        +__exit__()
        +current()$
    }
    
    class CUDA {
        +_arch: str
        +_cuda_version: str
        +get_include_directories()
        +get_host_compiler_options()
        +get_device_compiler_options()
        +_build_compile_options()
        +select_minimal_algo()
    }
    
    class ROCM {
        +_arch: str
        +get_include_directories()
        +_get_ck_paths()
        +_build_compile_options()
        +select_minimal_algo()
    }
    
    class TargetType {
        +cuda: int
        +rocm: int
    }
    
    class ProfileCacheDB {
        +query_gemm()
        +query_conv()
        +insert_gemm()
        +insert_conv()
    }
    
    Target <|-- CUDA
    Target <|-- ROCM
    Target --> ProfileCacheDB
    Target --> TargetType
```

Sources: [python/aitemplate/backend/target.py:45-527](), [python/aitemplate/backend/cuda/target_def.py:48-73](), [python/aitemplate/backend/rocm/target_def.py:44-95]()

## Target Base Class

The `Target` base class provides common functionality for all platform-specific implementations. It acts as a context manager that becomes the "current target" when entered, allowing operations like code generation, compilation, and profiling to use the appropriate platform-specific implementation.

```mermaid
flowchart TD
    subgraph "Target Context Management"
        A["Create Target (CUDA/ROCM)"] --> B["Enter Target Context"]
        B --> C["Set as CURRENT_TARGET"]
        C --> D["Load profile cache"]
        D --> E["Generate code using target-specific settings"]
        E --> F["Compile code using target's compile commands"]
        F --> G["Exit Target Context"]
        G --> H["Clean up resources"]
    end
```

Key features of the Target base class:

- **Context manager** - Manages the "current target" global state
- **Profile caching** - Loads and queries cached profiling results
- **Resource management** - Handles initialization and cleanup of resources
- **Common utilities** - Provides shared functionality for all targets

Sources: [python/aitemplate/backend/target.py:54-108](), [python/aitemplate/backend/target.py:290-348]()

## CUDA Target Implementation

The CUDA target provides NVIDIA GPU-specific implementations for code generation and compilation. It supports different NVIDIA GPU architectures through the `arch` parameter, which specifies the compute capability (e.g., "80" for Ampere, "90" for Hopper).

```mermaid
flowchart LR
    subgraph "CUDA Target Configuration"
        arch["GPU Architecture<br>(80/90/etc)"] --> cuda["CUDA Target"]
        cutlass["CUTLASS Library<br>Integration"] --> cuda
        cuda_version["CUDA Version"] --> cuda
        cuda --> compiler["Build NVCC<br>Compile Options"]
        compiler --> include["Include<br>Directories"]
        compiler --> host_opts["Host Compiler<br>Options"]
        compiler --> device_opts["Device Compiler<br>Options"]
        cuda --> operators["CUTLASS<br>Operators"]
    end
```

### CUDA Target Properties

| Property | Description | Default/Example |
|----------|-------------|-----------------|
| Architecture | NVIDIA GPU architecture code | "80" (Ampere), "90" (Hopper) |
| CUDA Version | CUDA toolkit version | "11.4.2" |
| Template Path | Path to CUTLASS library | `CUTLASS_PATH` |
| Include Paths | CUTLASS and AIT include directories | Various paths to CUTLASS and attention code |
| Fast Math | Use fast math approximations | Controlled by `AIT_USE_FAST_MATH` |
| Debug Level | CUDA debug information level | Controlled by `AIT_CUDA_DEBUG_LEVEL` |

Sources: [python/aitemplate/backend/cuda/target_def.py:51-285](), [python/aitemplate/utils/environ.py:40-56](), [python/aitemplate/utils/environ.py:270-286]()

### CUDA Target Initialization

The CUDA target is initialized with:

1. GPU architecture (e.g., "80" for Ampere)
2. Path to CUTLASS templates
3. Optional CUDA version (defaults based on architecture)
4. Additional configuration options

```python
# Example (not actual code)
cuda_target = CUDA(arch="80", cuda_version="11.4.2")
```

Sources: [python/aitemplate/backend/cuda/target_def.py:54-84](), [python/aitemplate/backend/target.py:517-520]()

### CUDA Compiler Options

The CUDA target builds compiler options by combining:

1. Include directories from CUTLASS and AIT
2. Host compiler options (e.g., `-fPIC`, `-Wconversion`)
3. Device compiler options (e.g., `--use_fast_math`, `-O3`)
4. NVCC-specific options (e.g., `-gencode=arch=compute_80,code=sm_80`)

Sources: [python/aitemplate/backend/cuda/target_def.py:86-216]()

## ROCm Target Implementation

The ROCm target provides AMD GPU-specific implementations for code generation and compilation. It supports different AMD GPU architectures through the `arch` parameter, which specifies the GPU architecture (e.g., "gfx908", "gfx90a").

```mermaid
flowchart LR
    subgraph "ROCm Target Configuration"
        arch["GPU Architecture<br>(gfx908/gfx90a)"] --> rocm["ROCm Target"]
        ck["Composable Kernel<br>Library Integration"] --> rocm
        rocm --> compiler["Build HIPCC<br>Compile Options"]
        compiler --> include["Include<br>Directories"]
        compiler --> host_opts["Host Compiler<br>Options"]
        compiler --> device_opts["Device Compiler<br>Options"]
        rocm --> operators["CK<br>Operators"]
    end
```

### ROCm Target Properties

| Property | Description | Default/Example |
|----------|-------------|-----------------|
| Architecture | AMD GPU architecture code | "gfx908", "gfx90a" |
| Template Path | Path to Composable Kernel library | `COMPOSABLE_KERNEL_PATH` |
| Include Paths | CK and AIT include directories | Various paths to CK code |
| ROCm Path | Path to ROCm installation | "/opt/rocm" or `ROCM_PATH` env var |

Sources: [python/aitemplate/backend/rocm/target_def.py:44-143]()

### ROCm Target Initialization

The ROCm target is initialized with:

1. GPU architecture (e.g., "gfx908")
2. Path to Composable Kernel templates
3. Additional configuration options

```python
# Example (not actual code)
rocm_target = ROCM(arch="gfx90a")
```

Sources: [python/aitemplate/backend/rocm/target_def.py:54-77](), [python/aitemplate/backend/target.py:523-526]()

### ROCm Compiler Options

The ROCm target builds compiler options by combining:

1. Include directories from CK and AIT
2. Architecture-specific flags (e.g., `-DCK_AMD_GPU_GFX908`, `--offload-arch=gfx908`)
3. Compiler-specific options (e.g., `-fPIC`, `-std=c++17`)
4. ROCm library links (e.g., `-lrocrand`)

Sources: [python/aitemplate/backend/rocm/target_def.py:100-145]()

## Target Detection and Selection

AITemplate can automatically detect the available hardware and select the appropriate target using the `detect_target` function.

```mermaid
flowchart TD
    start["detect_target()"] --> check_flag{"Environment<br>flag set?"}
    check_flag -->|Yes| use_flag["Use specified target"]
    check_flag -->|No| try_cuda["Try CUDA detection"]
    try_cuda --> cuda_found{"CUDA GPU<br>found?"}
    cuda_found -->|Yes| create_cuda["Create CUDA target<br>with detected arch"]
    cuda_found -->|No| try_rocm["Try ROCm detection"]
    try_rocm --> rocm_found{"ROCm GPU<br>found?"}
    rocm_found -->|Yes| create_rocm["Create ROCm target<br>with detected arch"]
    rocm_found -->|No| error["Raise error:<br>Unsupported platform"]
```

The detection process:

1. Checks for existing flags/cached detection
2. Attempts to detect NVIDIA GPUs using CUDA API or `nvidia-smi`
3. If no NVIDIA GPU is found, attempts to detect AMD GPUs using `rocminfo`
4. Returns the appropriate target based on detection

Sources: [python/aitemplate/testing/detect_target.py:34-133]()

## Environment Configuration

AITemplate uses environment variables to control the behavior of targets and the compilation process.

### Key Environment Variables for CUDA

| Variable | Description | Default |
|----------|-------------|---------|
| `AIT_COMPILER_OPT` | Compiler optimization level | "-O3" |
| `AIT_USE_FAST_MATH` | Enable fast math operations | "1" (enabled) |
| `AIT_CUDA_DEBUG_LEVEL` | CUDA debug information level | "0" (no debug info) |
| `AIT_ENABLE_CUDA_LTO` | Enable Link Time Optimization | "0" (disabled) |
| `AIT_ENABLE_PTXAS_INFO` | Keep intermediate files and generate verbose logs | "0" (disabled) |
| `AIT_NVCC_CCBIN` | NVCC host compiler path | "" (system default) |
| `AIT_USE_TANH_FOR_SIGMOID` | Use tanh to approximate sigmoid | "0" (disabled) |
| `CUDA_VISIBLE_DEVICES` | Select which NVIDIA GPUs to use | (all available) |

Sources: [python/aitemplate/utils/environ.py:27-94](), [python/aitemplate/utils/environ.py:156-174](), [python/aitemplate/utils/environ.py:254-286]()

### Key Environment Variables for ROCm

| Variable | Description | Default |
|----------|-------------|---------|
| `AIT_COMPILER_OPT` | Compiler optimization level | "-O3" |
| `ROCM_PATH` | Path to ROCm installation | "/opt/rocm" |
| `HIP_VISIBLE_DEVICES` | Select which AMD GPUs to use | (all available) |

Sources: [python/aitemplate/backend/rocm/target_def.py:87-88](), [python/aitemplate/utils/environ.py:27-37]()

## Target Usage

Targets in AITemplate are typically used as context managers:

```python
# Example (not actual code)
with CUDA(arch="80") as target:
    # Generate code using CUDA-specific settings
    # Compile the code
    # Profile if needed
```

Within the target context:

1. The target is set as the current target
2. Profile cache is loaded
3. Code generation and compilation use target-specific settings
4. On exit, resources are cleaned up

Sources: [python/aitemplate/backend/target.py:75-96]()

## Architecture-Specific Optimizations

Both CUDA and ROCm targets provide architecture-specific optimizations:

### CUDA Architecture Mappings

| Architecture | GPU Series | Default CUDA Version |
|--------------|------------|----------------------|
| "80" | Ampere (A100, A10G, RTX 30xx) | 11.4.2 |
| "90" | Hopper (H100, H800) | 12.0.0 |
| "75" | Turing (T4, Quadro T2000) | (not set) |
| "70" | Volta (V100) | (not set) |

Sources: [python/aitemplate/backend/cuda/target_def.py:54-84](), [python/aitemplate/testing/detect_target.py:43-47]()

### ROCm Architecture Mappings

| Architecture | GPU Series |
|--------------|------------|
| "gfx908" | MI100 |
| "gfx90a" | MI200 series (MI210, MI250) |

Sources: [python/aitemplate/backend/rocm/target_def.py:54-77](), [python/aitemplate/testing/detect_target.py:92-94]()

## Advanced Features

### Profiler Caching

Both CUDA and ROCm targets use profiling caches to store and retrieve the optimal algorithms for various operations. This avoids repeated profiling of the same operations:

```mermaid
flowchart TD
    op["Operation<br>(e.g., GEMM, Conv)"] --> query["Query profile cache"]
    query --> found{"Cache hit?"}
    found -->|Yes| use_cached["Use cached<br>optimal algorithm"]
    found -->|No| profile["Profile different<br>algorithm options"]
    profile --> store["Store result<br>in profile cache"]
    store --> use_profiled["Use profiled<br>optimal algorithm"]
```

Sources: [python/aitemplate/backend/target.py:290-423]()

### Algorithm Selection

When profiling is disabled (e.g., in CI environments), both CUDA and ROCm targets provide methods to select a "minimal" algorithm from a list of available algorithms:

- `select_minimal_algo`: Selects the algorithm with minimal configuration parameters
- For CUDA: Selects based on tile sizes
- For ROCm: Selects based on algorithm parameters in the name

Sources: [python/aitemplate/backend/cuda/target_def.py:274-285](), [python/aitemplate/backend/rocm/target_def.py:216-236]()

## Summary

The CUDA and ROCm target definitions in AITemplate provide a hardware abstraction layer that enables the framework to generate optimized code for different GPU architectures. By implementing target-specific compilation commands, profiling mechanisms, and optimization techniques, AITemplate can deliver high-performance inference across a variety of hardware platforms.

---

# Page: Builder and Compilation Process

# Builder and Compilation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/reference/env.rst](docs/source/reference/env.rst)
- [python/aitemplate/_libinfo.py](python/aitemplate/_libinfo.py)
- [python/aitemplate/backend/builder.py](python/aitemplate/backend/builder.py)
- [python/aitemplate/backend/cuda/target_def.py](python/aitemplate/backend/cuda/target_def.py)
- [python/aitemplate/backend/profiler_runner.py](python/aitemplate/backend/profiler_runner.py)
- [python/aitemplate/backend/rocm/target_def.py](python/aitemplate/backend/rocm/target_def.py)
- [python/aitemplate/backend/target.py](python/aitemplate/backend/target.py)
- [python/aitemplate/compiler/compiler.py](python/aitemplate/compiler/compiler.py)
- [python/aitemplate/compiler/transform/name_graph.py](python/aitemplate/compiler/transform/name_graph.py)
- [python/aitemplate/compiler/transform/profile.py](python/aitemplate/compiler/transform/profile.py)
- [python/aitemplate/utils/__init__.py](python/aitemplate/utils/__init__.py)
- [python/aitemplate/utils/debug_settings.py](python/aitemplate/utils/debug_settings.py)
- [python/aitemplate/utils/environ.py](python/aitemplate/utils/environ.py)
- [python/aitemplate/utils/import_path.py](python/aitemplate/utils/import_path.py)
- [python/aitemplate/utils/misc.py](python/aitemplate/utils/misc.py)
- [tests/unittest/compiler/test_symbolic.py](tests/unittest/compiler/test_symbolic.py)

</details>



This page explains how AITemplate compiles model graphs into optimized native code for target hardware (CUDA/ROCm). The builder system is responsible for generating, profiling, and compiling code to produce a shared library (.so file) that can be loaded at runtime. For information about the general compilation pipeline, see [Compilation Pipeline](#2.2), and for backend target definitions, see [CUDA and ROCm Target Definitions](#4.1).

## Overview of the Compilation Process

AITemplate's compilation process transforms a computational graph into optimized, hardware-specific code through several stages. This process bridges the gap between the tensor operations defined in Python and the highly optimized CUDA or ROCm kernels that run on the target hardware.

```mermaid
flowchart TB
    subgraph "Graph Processing"
        GraphOpt["Graph Optimization"]
        NameGraph["Name Graph"]
        RemoveNoOps["Remove No-Ops"]
        BindConstants["Bind Constants"]
    end
    
    subgraph "Backend Compilation"
        CodeGen["Code Generation"]
        Profiling["Kernel Profiling"]
        MemPlanning["Memory Planning"]
        Builder["Builder"]
        Compilable["External Compiler (nvcc/hipcc)"]
    end
    
    subgraph "Output"
        SharedLib["Shared Library (.so)"]
        Model["Model Runtime"]
    end
    
    TensorGraph["Tensor Graph"] --> GraphOpt
    GraphOpt --> NameGraph
    NameGraph --> RemoveNoOps
    RemoveNoOps --> BindConstants
    BindConstants --> Profiling
    Profiling --> MemPlanning
    MemPlanning --> CodeGen
    CodeGen --> Builder
    Builder --> Compilable
    Compilable --> SharedLib
    SharedLib --> Model
```

Sources: [python/aitemplate/compiler/compiler.py:149-355](), [python/aitemplate/backend/builder.py:284-390]()

## The Target System

The Target system defines how to compile code for specific hardware backends. AITemplate supports two primary targets:

1. **CUDA**: For NVIDIA GPUs
2. **ROCm**: For AMD GPUs

The Target class provides information necessary for compilation, including:
- Compiler paths and flags
- Include directories
- Profiling mechanism
- Device-specific optimizations

```mermaid
classDiagram
    class Target {
        +_target_type: int
        +_template_path: str
        +_cache_path: str
        +_profile_cache: ProfileCacheDB
        +__enter__()
        +__exit__()
        +current() static
        +cc()
        +compile_cmd()
        +binary_compile_cmd()
        +compile_options()
        +src_extension()
        +dev_select_flag()
        +get_profile_cache_path()
    }
    
    class CUDA {
        +_arch: str
        +_cuda_version: str
        +_build_compile_options()
        +_build_include_directories()
        +_build_nvcc_compiler_options()
        +_build_gnu_host_compiler_options()
        +compile_cmd()
    }
    
    class ROCM {
        +_arch: str
        +_pkg_path()
        +_get_ck_paths()
        +_build_compile_options()
        +compile_cmd()
    }
    
    Target <|-- CUDA
    Target <|-- ROCM
```

Sources: [python/aitemplate/backend/target.py:47-527](), [python/aitemplate/backend/cuda/target_def.py:51-278](), [python/aitemplate/backend/rocm/target_def.py:45-237]()

### Target Configuration

Each target type has specific compiler configurations:

**CUDA Target:**
- Uses NVCC compiler with appropriate flags for the GPU architecture
- Configures CUTLASS library paths for matrix operations
- Sets up appropriate CUDA compiler flags

**ROCm Target:**
- Uses HIPCC compiler for AMD GPUs 
- Configures Composable Kernel (CK) library paths
- Sets up AMD-specific compiler flags

Both target types implement methods that inform the builder about:
- Which compiler to use (`cc()`)
- What compiler flags to use (`compile_options()`)
- How to compile code (`compile_cmd()`)
- Which environment variable controls device selection (`dev_select_flag()`)

Sources: [python/aitemplate/backend/cuda/target_def.py:54-196](), [python/aitemplate/backend/rocm/target_def.py:54-146]()

## The Builder System

The Builder system is responsible for compiling the generated source code files into binary objects and linking them to create the final shared library.

```mermaid
flowchart TD
    subgraph "Builder Process"
        FilePairs["Source & Object File Pairs"] --> BuildObjs["Build Objects"]
        BuildObjs --> LinkSO["Link Shared Library"]
    end
    
    subgraph "Compiler Execution"
        BuildObjs --> MakefileGen["Generate Makefile"]
        MakefileGen --> RunMake["Run make"]
        RunMake --> BuildCache["Check/Update Build Cache"]
    end
    
    subgraph "Runner"
        RunMake --> ParallelCompile["Parallel Compilation Tasks"]
        ParallelCompile --> ProcessResults["Process Results"]
    end
    
    LinkSO --> OutputSO["Final .so Library"]
```

Sources: [python/aitemplate/backend/builder.py:284-513]()

### Builder Class

The Builder class provides methods to:

1. Compile individual source files into object files
2. Link object files into a shared library
3. Generate makefiles for the compilation process
4. Combine and optimize profiler sources to reduce compilation time

The builder supports parallel compilation by using multiple CPU cores, controlled by the `NUM_BUILDERS` environment variable.

Sources: [python/aitemplate/backend/builder.py:285-346]()

### Compilation Tasks

The Builder executes compilation tasks in parallel using a Runner that:

1. Creates a task for each source file to be compiled
2. Runs the compilation commands with appropriate environment variables
3. Collects the results and handles any errors

```mermaid
classDiagram
    class Builder {
        +_runner: Runner
        +_n_jobs: int
        +_timeout: int
        +build_objs()
        +build_so()
        +gen_makefile()
        +_combine_profiler_sources()
    }
    
    class Runner {
        +_devices: List[int]
        +_timeout: int
        +_queue: List[Task]
        +push()
        +pull()
        +join()
    }
    
    class Task {
        +_idx: Union[int, str]
        +_cmd: str
        +_proc: subprocess.Popen
        +_failed: bool
        +_stdout: str
        +_stderr: str
    }
    
    Builder --> Runner : uses
    Runner --> Task : manages
```

Sources: [python/aitemplate/backend/builder.py:236-281]()

### Makefile Generation

The Builder can generate a makefile that:

1. Defines compilation rules for source files
2. Sets up compiler flags based on the target
3. Defines linking rules for the final shared library
4. Optionally sets up standalone executable generation

```mermaid
flowchart LR
    GenMakefile["Generate Makefile"] --> ObjRules["Object Compilation Rules"]
    GenMakefile --> SORule["Shared Library Rule"]
    GenMakefile --> StandaloneRule["Standalone Executable Rule (Optional)"]
    GenMakefile --> CleanRules["Clean Rules"]
```

Sources: [python/aitemplate/backend/builder.py:391-509]()

## Compilation Process in AITemplate

The `compile_model` function in AITemplate orchestrates the entire compilation process, from the tensor graph to the final shared library.

```mermaid
flowchart TD
    Input["Tensor Graph Input"] --> Toposort["Topological Sort"]
    Toposort --> BindConstants["Bind Constants"]
    BindConstants --> RemoveUnused["Remove Unused Ops"]
    RemoveUnused --> RemoveNoOps["Remove No-Ops"]
    RemoveNoOps --> NameGraph["Name Graph"]
    NameGraph --> OptimizeGraph["Optimize Graph"]
    OptimizeGraph --> MarkViews["Mark Special Views"]
    MarkViews --> RefineGraph["Refine Graph"]
    RefineGraph --> Profile["Profile Operations"]
    Profile --> ConstantFolding["Constant Folding"]
    ConstantFolding --> MemoryPlanning["Memory Planning"]
    MemoryPlanning --> CodeGen["Generate Code"]
    CodeGen --> Compile["Compile (Builder)"]
    Compile --> Model["AITemplate Model"]
```

Sources: [python/aitemplate/compiler/compiler.py:149-355]()

### Key Compilation Steps

1. **Graph Transformation**: The graph is topologically sorted, constants are bound, and unnecessary operations are removed.

2. **Graph Naming**: All tensors and operations in the graph are given unique names that will be used in the generated code.

3. **Graph Optimization**: The graph undergoes various optimizations, such as operator fusion and memory planning.

4. **Profiling**: Operations are profiled to select the most efficient implementation for the target hardware.

5. **Code Generation**: C++/CUDA/HIP code is generated for the optimized graph.

6. **Compilation**: The generated code is compiled into a shared library using the Builder.

Sources: [python/aitemplate/compiler/compiler.py:226-284](), [python/aitemplate/compiler/transform/name_graph.py:64-151]()

### Profiling

Profiling is a critical step that selects the optimal kernel implementation for each operation based on performance measurements. This is handled by:

```mermaid
flowchart TD
    BuildProfilers["Build Profilers"] --> CompileProfilers["Compile Profilers"]
    CompileProfilers --> RunProfilers["Run Profilers"]
    RunProfilers --> ProfilerRunner["Profiler Runner"]
    ProfilerRunner --> MeasureTiming["Measure Execution Time"]
    MeasureTiming --> SelectBest["Select Best Implementation"]
    SelectBest --> UpdateCache["Update Profile Cache"]
```

Sources: [python/aitemplate/compiler/transform/profile.py:55-130](), [python/aitemplate/backend/profiler_runner.py:153-358]()

## Configuring the Builder and Compilation Process

The builder and compilation process can be configured through various environment variables:

| Environment Variable | Description | Default |
|---------------------|-------------|---------|
| `NUM_BUILDERS` | Number of parallel build jobs | CPU count |
| `AIT_RECOMPILE` | Whether to recompile or reuse previous builds | "1" (always recompile) |
| `AIT_COMPILER_OPT` | Compiler optimization level | "-O3" |
| `AIT_NVCC_CCBIN` | NVCC host compiler path | "" |
| `AIT_TIME_COMPILATION` | Time each compilation command | "0" |
| `AIT_CUDA_DEBUG_LEVEL` | Level of debug info for CUDA | "0" |
| `AIT_ENABLE_PTXAS_INFO` | Enable verbose PTXAS output | "0" |
| `AIT_BUILD_CACHE_DIR` | Cache directory for build artifacts | None |
| `AIT_USE_CMAKE_COMPILATION` | Use CMake instead of make | "0" |
| `AIT_ENABLE_STANDALONE` | Generate standalone test executables | "0" |

Sources: [docs/source/reference/env.rst:1-78](), [python/aitemplate/utils/environ.py:27-293]()

## Build Process Implementation

Below is a detailed diagram showing how the builder interacts with external compilers:

```mermaid
sequenceDiagram
    participant CM as compile_model
    participant BE as backend.builder
    participant TG as Target
    participant Runner
    participant EC as External Compiler (nvcc/hipcc)
    
    CM->>+BE: make(file_pairs, dll_name, workdir, test_name)
    BE->>BE: gen_makefile(file_pairs, dll_name, workdir, test_name)
    BE->>TG: get cc(), compile_options()
    TG-->>BE: Returns compiler info
    BE->>Runner: push build tasks
    
    loop For each source file
        Runner->>EC: Compile source to object
        EC-->>Runner: Return compilation result
    end
    
    Runner->>EC: Link objects to shared library
    EC-->>Runner: Return linking result
    Runner-->>BE: All tasks completed
    BE-->>-CM: Return compilation status
```

Sources: [python/aitemplate/backend/builder.py:311-389](), [python/aitemplate/compiler/compiler.py:342-349]()

## Handling Different Build Systems

AITemplate supports different build systems through environment variables:

1. **Default (Make)**: Uses `make` with a generated Makefile
2. **CMake**: Can be enabled with `AIT_USE_CMAKE_COMPILATION=1`

The Builder generates the appropriate build files and executes the build commands based on the selected system.

## Performance Optimizations

Several optimizations are implemented in the builder system:

1. **Parallel Compilation**: Multiple source files are compiled in parallel
2. **Build Caching**: Compilation results can be cached to avoid recompilation
3. **Profiler Source Combining**: Multiple profiler sources can be combined to reduce compilation time

Sources: [python/aitemplate/backend/builder.py:531-698]()

## Troubleshooting and Debugging

The Builder system provides several debugging capabilities:

1. **Verbose Compilation**: Enable with `AIT_ENABLE_PTXAS_INFO=1`
2. **CUDA Debug Information**: Configure with `AIT_CUDA_DEBUG_LEVEL`
3. **Compilation Timing**: Enable with `AIT_TIME_COMPILATION=1`

When compilation fails, the builder provides detailed error output, including the command that failed and relevant source code snippets.

Sources: [python/aitemplate/utils/environ.py:271-286](), [python/aitemplate/backend/builder.py:69-146]()

## Summary

The Builder and Compilation Process in AITemplate transforms tensor operations from a computational graph into highly optimized code for various hardware targets. Through a combination of graph optimizations, performance profiling, and efficient code generation, AITemplate produces highly efficient implementations of AI models. The build system leverages parallel compilation and caching to speed up the build process, while providing extensive configuration options to adapt to different environments and use cases.

---

# Page: Operations

# Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/aitemplate/backend/common/elementwise_common.py](python/aitemplate/backend/common/elementwise_common.py)
- [python/aitemplate/backend/cuda/gemm_epilogue_vistor/common_dual_gemm.py](python/aitemplate/backend/cuda/gemm_epilogue_vistor/common_dual_gemm.py)
- [python/aitemplate/backend/cuda/gemm_special/__init__.py](python/aitemplate/backend/cuda/gemm_special/__init__.py)
- [python/aitemplate/backend/cuda/gemm_special/batched_dense_vec_jagged_2d_mul.py](python/aitemplate/backend/cuda/gemm_special/batched_dense_vec_jagged_2d_mul.py)
- [python/aitemplate/backend/cuda/gemm_universal/bmm_common.py](python/aitemplate/backend/cuda/gemm_universal/bmm_common.py)
- [python/aitemplate/backend/cuda/gemm_universal/common.py](python/aitemplate/backend/cuda/gemm_universal/common.py)
- [python/aitemplate/backend/cuda/gemm_universal/common_bias_broadcast.py](python/aitemplate/backend/cuda/gemm_universal/common_bias_broadcast.py)
- [python/aitemplate/backend/cuda/gemm_universal/gemm_rcr_bias_elementwise.py](python/aitemplate/backend/cuda/gemm_universal/gemm_rcr_bias_elementwise.py)
- [python/aitemplate/backend/cuda/softmax/softmax.cuh](python/aitemplate/backend/cuda/softmax/softmax.cuh)
- [python/aitemplate/backend/cuda/softmax/softmax.py](python/aitemplate/backend/cuda/softmax/softmax.py)
- [python/aitemplate/backend/cuda/view_ops/make_jagged.py](python/aitemplate/backend/cuda/view_ops/make_jagged.py)
- [python/aitemplate/compiler/ops/common/view_ops.py](python/aitemplate/compiler/ops/common/view_ops.py)
- [python/aitemplate/compiler/ops/gemm_special/__init__.py](python/aitemplate/compiler/ops/gemm_special/__init__.py)
- [python/aitemplate/compiler/ops/gemm_special/batched_dense_vec_jagged_2d_mul.py](python/aitemplate/compiler/ops/gemm_special/batched_dense_vec_jagged_2d_mul.py)
- [python/aitemplate/compiler/ops/softmax/softmax.py](python/aitemplate/compiler/ops/softmax/softmax.py)
- [python/aitemplate/testing/jagged_utils.py](python/aitemplate/testing/jagged_utils.py)
- [tests/unittest/ops/test_batched_dense_vec_jagged_2d_mul.py](tests/unittest/ops/test_batched_dense_vec_jagged_2d_mul.py)
- [tests/unittest/ops/test_gemm_bias_broadcast.py](tests/unittest/ops/test_gemm_bias_broadcast.py)
- [tests/unittest/ops/test_gemm_no_tf32.py](tests/unittest/ops/test_gemm_no_tf32.py)
- [tests/unittest/ops/test_jagged_elementwise.py](tests/unittest/ops/test_jagged_elementwise.py)
- [tests/unittest/ops/test_make_jagged.py](tests/unittest/ops/test_make_jagged.py)
- [tests/unittest/ops/test_softmax.py](tests/unittest/ops/test_softmax.py)

</details>



This page provides an overview of the core operations available in AITemplate, their implementations, and the mechanisms for operation specialization and optimization. Operations (or "ops") are the computational building blocks in AITemplate that transform input tensors into output tensors according to specific mathematical functions.

## Core Operation Types

AITemplate supports a variety of operations commonly found in deep learning models. These are implemented with highly optimized backend-specific code to deliver excellent performance on target hardware.

```mermaid
flowchart TD
    subgraph "AITemplate Operations"
        Matrix["Matrix Operations"]
        Elementwise["Elementwise Operations"]
        Reduction["Reduction Operations"]
        View["View Operations"]
        Special["Specialized Operations"]
    end

    Matrix --> GEMM["GEMM (Matrix Multiplication)"]
    Matrix --> BMM["Batched Matrix Multiplication"]
    Matrix --> GEMMBias["GEMM with Bias"]

    Elementwise --> Binary["Binary Operations\n(add, mul, div, etc)"]
    Elementwise --> Unary["Unary Operations\n(sigmoid, relu, tanh, etc)"]
    Elementwise --> Fused["Fused Elementwise Operations"]

    Reduction --> Softmax["Softmax"]
    Reduction --> Sum["Sum/Mean Reduction"]

    View --> Reshape["Reshape/Flatten"]
    View --> JaggedTensor["Jagged Tensor Operations"]

    Special --> Attention["Attention Mechanisms"]
    Special --> TransformerBlocks["Transformer Blocks"]
```

Sources:
- [python/aitemplate/backend/cuda/gemm_universal/common.py](python/aitemplate/backend/cuda/gemm_universal/common.py)
- [python/aitemplate/backend/common/elementwise_common.py](python/aitemplate/backend/common/elementwise_common.py)
- [python/aitemplate/backend/cuda/softmax/softmax.py](python/aitemplate/backend/cuda/softmax/softmax.py)
- [python/aitemplate/compiler/ops/softmax/softmax.py](python/aitemplate/compiler/ops/softmax/softmax.py)
- [python/aitemplate/compiler/ops/common/view_ops.py](python/aitemplate/compiler/ops/common/view_ops.py)

## Operation Implementation Structure

AITemplate's operations are implemented through a multi-layered architecture that allows for hardware-specific optimizations while maintaining a consistent API.

```mermaid
classDiagram
    class Operator {
        +_attrs: Dict
        +__call__()
        +_set_depth()
        +_infer_shapes()
    }

    class softmax {
        +__init__()
        +_infer_shapes()
        +__call__(x, dim)
        +profile()
    }

    class elementwise {
        +func_enum: FuncEnum
        +__call__()
    }

    class fused_elementwise {
        +elementwise_ops: List[elementwise]
        +__call__()
    }

    class make_jagged {
        +__call__()
        +batch_dim
        +jagged_dims
    }

    Operator <|-- softmax
    Operator <|-- elementwise
    Operator <|-- fused_elementwise
    Operator <|-- make_jagged

    softmax --> "Backend\nImplementation"
    elementwise --> "Backend\nImplementation"
    fused_elementwise --> "Backend\nImplementation"
    make_jagged --> "Backend\nImplementation"

    class "Backend\nImplementation" {
        +gen_function()
        +func_decl()
        +func_call()
    }
```

Sources:
- [python/aitemplate/compiler/ops/softmax/softmax.py](python/aitemplate/compiler/ops/softmax/softmax.py)
- [python/aitemplate/backend/cuda/softmax/softmax.py](python/aitemplate/backend/cuda/softmax/softmax.py)
- [python/aitemplate/backend/common/elementwise_common.py](python/aitemplate/backend/common/elementwise_common.py)

## Matrix Multiplication (GEMM)

General Matrix Multiplication (GEMM) is one of the most fundamental operations in deep learning. AITemplate implements highly optimized GEMM operations for different matrix layouts and provides specialized versions for common use cases.

### GEMM Variants

- **gemm_rrr**: GEMM with row-major inputs and row-major output
- **gemm_rcr**: GEMM with row-major first input, column-major second input, and row-major output
- **gemm_rcr_bias**: GEMM with bias addition
- **gemm_rcr_bias_relu**: GEMM with bias addition followed by ReLU
- **gemm_rcr_bias_sigmoid_mul**: GEMM with bias, followed by sigmoid and multiplication
- **bmm_xxx**: Batched variants of the above operations

AITemplate's GEMM implementation leverages CUTLASS (CUDA Templates for Linear Algebra Subroutines) for high performance on NVIDIA GPUs.

```mermaid
flowchart TD
    Input1["Input Tensor A"] --> LayoutTransform1["Layout\nTransformation"]
    Input2["Input Tensor B"] --> LayoutTransform2["Layout\nTransformation"]
    LayoutTransform1 --> GEMM["GEMM Kernel"]
    LayoutTransform2 --> GEMM
    GEMM --> Output["Base Output"]
    
    subgraph "Optional Epilogue Operations"
        BiasAdd["Bias Addition"]
        Activation["Activation\n(ReLU, Sigmoid, etc.)"]
        ElementwiseOp["Elementwise Operation\n(+, *, etc)"]
    end
    
    Output --> BiasAdd
    BiasAdd --> Activation
    Activation --> ElementwiseOp
    ElementwiseOp --> FinalOutput["Final Output"]
```

Sources:
- [python/aitemplate/backend/cuda/gemm_universal/common.py](python/aitemplate/backend/cuda/gemm_universal/common.py)
- [python/aitemplate/backend/cuda/gemm_universal/common_bias_broadcast.py](python/aitemplate/backend/cuda/gemm_universal/common_bias_broadcast.py)
- [python/aitemplate/backend/cuda/gemm_universal/bmm_common.py](python/aitemplate/backend/cuda/gemm_universal/bmm_common.py)
- [python/aitemplate/backend/cuda/gemm_universal/gemm_rcr_bias_elementwise.py](python/aitemplate/backend/cuda/gemm_universal/gemm_rcr_bias_elementwise.py)

## Elementwise Operations

Elementwise operations apply a function to each element of a tensor independently. AITemplate supports a variety of elementwise operations and can fuse multiple operations for better performance.

### Supported Elementwise Operations

- **Unary operations**: `relu`, `sigmoid`, `tanh`, etc.
- **Binary operations**: `add`, `mul`, `div`, `sub`, etc.
- **Fused operations**: Combinations of the above

```mermaid
flowchart TD
    Input["Input Tensor(s)"] --> FusedKernel["Fused Elementwise Kernel"]
    FusedKernel --> |"Single GPU Kernel Call"| Output["Output Tensor"]
    
    subgraph "Internal Kernel Fusion"
        Op1["Operation 1\n(e.g., add)"]
        Op2["Operation 2\n(e.g., sigmoid)"]
        Op3["Operation 3\n(e.g., mul)"]
        
        Op1 --> Op2 --> Op3
    end
```

AITemplate can fuse multiple elementwise operations into a single GPU kernel, which reduces memory bandwidth usage and improves performance.

Sources:
- [python/aitemplate/backend/common/elementwise_common.py](python/aitemplate/backend/common/elementwise_common.py)
- [tests/unittest/ops/test_gemm_bias_broadcast.py](tests/unittest/ops/test_gemm_bias_broadcast.py)

## Softmax Operation

Softmax is a crucial operation that converts a vector of values into a probability distribution. AITemplate implements several optimized versions of softmax for different input shapes and sizes.

### Softmax Implementation

The softmax implementation in AITemplate chooses between different kernel implementations based on the size of the input tensor:

1. **Small K**: For small dimensions, uses vectorized load/store for better memory throughput
2. **Medium K**: Uses a hybrid approach with warp-level parallelism
3. **Large K**: Uses block-level reduction algorithms to handle large dimensions

```mermaid
flowchart TD
    Input["Input Tensor"] --> DimCheck{"Check Dimension Size"}
    DimCheck -->|"Small (K <= 32)"| SmallK["Small K Kernel\nVectorized Load/Store"]
    DimCheck -->|"Medium (K <= 1408)"| MediumK["Medium K Kernel\nWarp Reduction"]
    DimCheck -->|"Large (K > 1408)"| LargeK["Large K Kernel\nBlock Reduction"]
    
    SmallK --> MaxReduce1["Find Max Value"]
    MediumK --> MaxReduce2["Find Max Value"]
    LargeK --> MaxReduce3["Find Max Value"]
    
    MaxReduce1 --> ExpSubtract1["Exp(x - max)"]
    MaxReduce2 --> ExpSubtract2["Exp(x - max)"]
    MaxReduce3 --> ExpSubtract3["Exp(x - max)"]
    
    ExpSubtract1 --> SumReduce1["Sum Reduction"]
    ExpSubtract2 --> SumReduce2["Sum Reduction"]
    ExpSubtract3 --> SumReduce3["Sum Reduction"]
    
    SumReduce1 --> Normalize1["Normalize by Sum"]
    SumReduce2 --> Normalize2["Normalize by Sum"]
    SumReduce3 --> Normalize3["Normalize by Sum"]
    
    Normalize1 --> Output["Output Tensor"]
    Normalize2 --> Output
    Normalize3 --> Output
```

The softmax implementation also includes optimizations for different hardware capabilities, ensuring the best performance on each platform.

Sources:
- [python/aitemplate/backend/cuda/softmax/softmax.py](python/aitemplate/backend/cuda/softmax/softmax.py)
- [python/aitemplate/backend/cuda/softmax/softmax.cuh](python/aitemplate/backend/cuda/softmax/softmax.cuh)
- [python/aitemplate/compiler/ops/softmax/softmax.py](python/aitemplate/compiler/ops/softmax/softmax.py)
- [tests/unittest/ops/test_softmax.py](tests/unittest/ops/test_softmax.py)

## Jagged Tensor Operations

AITemplate supports operations on jagged tensors, which are tensors with non-uniform dimensions along specific axes. These are useful for efficiently processing variable-length sequences.

### Make Jagged Operation

The `make_jagged` operation converts a dense tensor into a jagged tensor by using offset tensors to define the irregular dimensions.

```mermaid
flowchart LR
    Dense["Dense Tensor\n[total_length, D1, D2...]"] --> MakeJagged["make_jagged\nOperation"]
    Offsets1["Offsets Tensor 1\n[batch_size+1]"] --> MakeJagged
    Offsets2["Offsets Tensor 2\n[total_length_1+1]"] --> MakeJagged
    
    MakeJagged --> Jagged["Jagged Tensor\nWith shape[0] = JaggedIntVar"]
    
    subgraph "Jagged Tensor Index Space"
        BatchDim["Batch Dimension"]
        JaggedDim1["Jagged Dimension 1"]
        JaggedDim2["Jagged Dimension 2"]
        InnerDims["Inner Dense Dimensions"]
        
        BatchDim --> JaggedDim1 --> JaggedDim2 --> InnerDims
    end
```

AITemplate also provides operations that can work directly on jagged tensors, such as:

- **Elementwise operations**: Performing operations between jagged tensors or between jagged and dense tensors
- **Specialized GEMM operations**: Matrix multiplication involving jagged tensors

Sources:
- [python/aitemplate/backend/cuda/view_ops/make_jagged.py](python/aitemplate/backend/cuda/view_ops/make_jagged.py)
- [python/aitemplate/compiler/ops/common/view_ops.py](python/aitemplate/compiler/ops/common/view_ops.py)
- [tests/unittest/ops/test_make_jagged.py](tests/unittest/ops/test_make_jagged.py)
- [tests/unittest/ops/test_jagged_elementwise.py](tests/unittest/ops/test_jagged_elementwise.py)
- [python/aitemplate/compiler/ops/gemm_special/batched_dense_vec_jagged_2d_mul.py](python/aitemplate/compiler/ops/gemm_special/batched_dense_vec_jagged_2d_mul.py)

## Operation Specialization and Optimization

AITemplate employs various strategies to optimize operations for different hardware and input configurations.

### Profiling-Based Selection

For operations with multiple potential implementations, AITemplate includes a profiler that measures the performance of each implementation and selects the fastest one for a given input configuration.

```mermaid
flowchart TD
    Model["AITemplate Model"] --> Graph["Computational Graph"]
    Graph --> OpProfiles["Operation Profiling"]
    
    OpProfiles --> KernelA["Kernel Implementation A"]
    OpProfiles --> KernelB["Kernel Implementation B"]
    OpProfiles --> KernelC["Kernel Implementation C"]
    
    KernelA --> |"Runtime: 1.2ms"| Selection
    KernelB --> |"Runtime: 0.8ms"| Selection
    KernelC --> |"Runtime: 1.5ms"| Selection
    
    Selection["Select Fastest Implementation"] --> CachedResult["Cache Result for Future Use"]
    CachedResult --> CompiledModel["Optimized Compiled Model"]
```

### Operation Fusion

AITemplate can fuse multiple operations together to reduce memory bandwidth usage and improve performance. Common fusion patterns include:

- GEMM + Bias + Activation
- Multiple elementwise operations
- Specialized operations for common patterns in deep learning models

## Adding New Operations

To extend AITemplate with new operations, you need to implement both the frontend operation class and the backend-specific implementation.

1. **Create a new operation class**: Extend the `Operator` class and implement methods like `__call__` and `_infer_shapes`
2. **Register backend implementations**: Implement and register functions for each target backend
3. **Add profiling support**: Implement profiling capabilities for performance optimization
4. **Add tests**: Create unit tests to verify the operation's correctness

Sources:
- [python/aitemplate/compiler/ops/softmax/softmax.py](python/aitemplate/compiler/ops/softmax/softmax.py)
- [python/aitemplate/backend/cuda/softmax/softmax.py](python/aitemplate/backend/cuda/softmax/softmax.py)

## Operation Registration and Execution Flow

```mermaid
flowchart TD
    PyTorch["PyTorch Model"] --> FX["FX Graph Tracer"]
    FX --> FX2AIT["FX2AIT Converter"]
    
    FX2AIT --> |"Creates"| AITOps["AITemplate Operations"]
    AITOps --> |"Build"| CompGraph["Computational Graph"]
    
    CompGraph --> GraphOpt["Graph Optimization\n(Fusion, etc.)"]
    GraphOpt --> Profiling["Operation Profiling"]
    
    Profiling --> BackendImpl["Backend-specific\nImplementation"]
    BackendImpl --> CodeGen["Code Generation"]
    CodeGen --> Compile["Compile to Shared Library"]
    
    Compile --> Runtime["AIT Runtime"]
    Runtime --> ModelExecution["Model Execution"]
```

Sources:
- [python/aitemplate/backend/cuda/gemm_universal/common.py](python/aitemplate/backend/cuda/gemm_universal/common.py)
- [python/aitemplate/backend/cuda/softmax/softmax.py](python/aitemplate/backend/cuda/softmax/softmax.py)
- [python/aitemplate/compiler/ops/softmax/softmax.py](python/aitemplate/compiler/ops/softmax/softmax.py)

## Advanced Operation Types

In addition to the core operations, AITemplate also supports specialized operations for specific use cases.

### Specialized GEMM Operations

- **batched_dense_vec_jagged_2d_mul**: Multiplies a batched dense vector with a batched jagged matrix
- **bmm_rcr_n1**: Specialized batched matrix multiplication where the second dimension is 1
- **gemm_rrr_small_nk**: Optimized GEMM for small N and K dimensions

### View Operations

- **reshape**: Reshapes a tensor to a new shape
- **flatten**: Flattens a tensor to a 2D shape
- **make_jagged**: Converts a dense tensor to a jagged tensor

Sources:
- [python/aitemplate/compiler/ops/gemm_special/batched_dense_vec_jagged_2d_mul.py](python/aitemplate/compiler/ops/gemm_special/batched_dense_vec_jagged_2d_mul.py)
- [python/aitemplate/backend/cuda/gemm_special/batched_dense_vec_jagged_2d_mul.py](python/aitemplate/backend/cuda/gemm_special/batched_dense_vec_jagged_2d_mul.py)
- [python/aitemplate/compiler/ops/common/view_ops.py](python/aitemplate/compiler/ops/common/view_ops.py)
- [python/aitemplate/backend/cuda/view_ops/make_jagged.py](python/aitemplate/backend/cuda/view_ops/make_jagged.py)

## Data Types and Hardware Support

AITemplate's operations support various data types, with optimizations specific to each hardware target:

| Data Type | CUDA Support | ROCm Support |
|-----------|--------------|--------------|
| float16   | Full         | Full         |
| float32   | Full         | Full         |
| bfloat16  | SM80+        | Limited      |
| int32     | Limited      | Limited      |

For NVIDIA GPUs, TF32 acceleration is available for float32 operations on Ampere (SM80+) architectures, but can be disabled for higher precision using the `no_tf32` flag.

Sources:
- [python/aitemplate/backend/cuda/gemm_universal/common.py:226-235](python/aitemplate/backend/cuda/gemm_universal/common.py)
- [tests/unittest/ops/test_gemm_no_tf32.py](tests/unittest/ops/test_gemm_no_tf32.py)
- [tests/unittest/ops/test_softmax.py:50-53](tests/unittest/ops/test_softmax.py)

---

# Page: Matrix Multiplication (GEMM)

# Matrix Multiplication (GEMM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/aitemplate/backend/cuda/gemm_epilogue_vistor/common_dual_gemm.py](python/aitemplate/backend/cuda/gemm_epilogue_vistor/common_dual_gemm.py)
- [python/aitemplate/backend/cuda/gemm_universal/bmm_common.py](python/aitemplate/backend/cuda/gemm_universal/bmm_common.py)
- [python/aitemplate/backend/cuda/gemm_universal/common.py](python/aitemplate/backend/cuda/gemm_universal/common.py)
- [python/aitemplate/backend/cuda/gemm_universal/common_bias_broadcast.py](python/aitemplate/backend/cuda/gemm_universal/common_bias_broadcast.py)
- [python/aitemplate/backend/cuda/gemm_universal/gemm_rcr_bias_elementwise.py](python/aitemplate/backend/cuda/gemm_universal/gemm_rcr_bias_elementwise.py)
- [tests/unittest/ops/test_gemm_bias_broadcast.py](tests/unittest/ops/test_gemm_bias_broadcast.py)
- [tests/unittest/ops/test_gemm_no_tf32.py](tests/unittest/ops/test_gemm_no_tf32.py)

</details>



Matrix Multiplication (GEMM) is a fundamental operation in deep learning and one of the core computational building blocks in AITemplate. This document covers the GEMM implementation in AITemplate, including its architecture, supported variants, and relationship to the NVIDIA CUTLASS library.

## Introduction to GEMM

GEMM stands for General Matrix Multiplication, which computes:

```
C = α × A × B + β × C
```

Where:
- A is an M×K matrix
- B is a K×N matrix
- C is an M×N matrix
- α and β are scalar values

In AITemplate, GEMM operations are highly optimized for GPU execution using NVIDIA's CUTLASS (CUDA Templates for Linear Algebra Subroutines) library. The framework generates specialized CUDA kernels for different matrix layouts, data types, and additional operations like bias addition and activation functions.

Sources:
- [python/aitemplate/backend/cuda/gemm_universal/common.py:15-17]()
- [python/aitemplate/backend/cuda/gemm_universal/common_bias_broadcast.py:15-18]()

## GEMM Architecture in AITemplate

### Overall Architecture

```mermaid
flowchart TD
    subgraph "GEMM Operations"
        BasicGEMM["Basic GEMM (A×B)"]
        GEMMBias["GEMM with Bias"]
        GEMMEpilogues["GEMM with Epilogues\n(Activations, Elementwise Ops)"]
        BatchedGEMM["Batched GEMM (BMM)"]
        DualGEMM["Dual GEMM"]
    end

    subgraph "CUTLASS Integration"
        CutlassInst["CUTLASS Instance Selection"]
        CutlassLayout["Layout Handling"]
        CutlassOpt["Optimizations"]
        CutlassProfiling["Kernel Profiling"]
    end

    subgraph "Code Generation"
        TemplateRendering["Template Rendering"]
        KernelGen["Kernel Generation"]
        InstantiationGen["Instance Generation"]
        ProblemArgs["Problem Arguments Generation"]
    end

    BasicGEMM --> CutlassInst
    GEMMBias --> CutlassInst
    GEMMEpilogues --> CutlassInst
    BatchedGEMM --> CutlassInst
    DualGEMM --> CutlassInst
    
    CutlassInst --> TemplateRendering
    CutlassLayout --> TemplateRendering
    CutlassOpt --> TemplateRendering
    
    TemplateRendering --> KernelGen
    TemplateRendering --> InstantiationGen
    TemplateRendering --> ProblemArgs
    
    KernelGen --> CompiledLib["Compiled Library"]
    InstantiationGen --> CompiledLib
    ProblemArgs --> CompiledLib
    
    CutlassProfiling --> OptSelection["Optimal Kernel Selection"]
    OptSelection --> CompiledLib
```

Sources:
- [python/aitemplate/backend/cuda/gemm_universal/common.py:39-150]()
- [python/aitemplate/backend/cuda/gemm_universal/common.py:639-766]()

### GEMM Code Generation Pipeline

```mermaid
flowchart LR
    subgraph "Input"
        FuncAttrs["Function Attributes"]
        TensorShapes["Tensor Shapes"]
        DataTypes["Data Types"]
        Layout["Matrix Layout"]
    end

    subgraph "CUTLASS Selection"
        OpInstance["CUTLASS Operation Instance"]
        FilterOps["Filter Compatible Ops"]
        ExtractConfig["Extract Configuration"]
    end

    subgraph "Code Generation"
        ProblemSize["Problem Size Calculation"]
        AddrCalculator["Address Calculation"]
        InstanceTemplate["Instance Template"]
        ExecTemplate["Execution Template"]
    end

    subgraph "Output"
        CudaKernel["Generated CUDA Kernel"]
        Profiler["Profiler Code"]
    end

    FuncAttrs --> FilterOps
    TensorShapes --> ProblemSize
    DataTypes --> ExtractConfig
    Layout --> ExtractConfig

    FilterOps --> OpInstance
    OpInstance --> ExtractConfig
    ExtractConfig --> InstanceTemplate

    ProblemSize --> ExecTemplate
    AddrCalculator --> ExecTemplate
    InstanceTemplate --> CudaKernel
    ExecTemplate --> CudaKernel

    OpInstance --> Profiler
    ProblemSize --> Profiler
    AddrCalculator --> Profiler
```

Sources:
- [python/aitemplate/backend/cuda/gemm_universal/common.py:780-862]()
- [python/aitemplate/backend/cuda/gemm_universal/common.py:987-1005]()

## GEMM Variants in AITemplate

AITemplate supports several GEMM variants to handle different use cases:

### Basic GEMM Layouts

AITemplate supports different memory layouts for GEMM operations:

- **RRR**: Row-major A, Row-major B, Row-major C
- **RCR**: Row-major A, Column-major B, Row-major C
- **RRC**: Row-major A, Row-major B, Column-major C
- **CCC**: Column-major A, Column-major B, Column-major C

The layout designation refers to how matrices are stored in memory and affects performance based on memory access patterns.

### Batched Matrix Multiplication (BMM)

BMM extends GEMM to operate on batches of matrices, computing multiple matrix multiplications in parallel. It's used for processing batches of inputs in neural networks.

```mermaid
flowchart LR
    A["Input Tensor A\n[B, M, K]"] 
    B["Input Tensor B\n[B, K, N]"]
    BMM["Batch Matrix\nMultiplication"]
    C["Output Tensor C\n[B, M, N]"]
    
    A --> BMM
    B --> BMM
    BMM --> C
```

Sources:
- [python/aitemplate/backend/cuda/gemm_universal/bmm_common.py:15-17]()
- [python/aitemplate/backend/cuda/gemm_universal/bmm_common.py:200-227]()

### GEMM with Bias and Elementwise Operations

AITemplate extends GEMM with various epilogue operations, which are operations applied after the basic matrix multiplication:

```mermaid
flowchart TD
    A["Input A\n[M, K]"]
    B["Input B\n[N, K]"]
    Bias["Bias\n[N]"]
    D0["Tensor D0\n[M, N]"]
    D1["Tensor D1\n[M, N]"]
    
    GEMM["GEMM\nC = A×B"]
    Add1["Add Bias\nC = C+bias"]
    UnaryOp1["UnaryOp1\n(Identity, Sigmoid, etc.)"]
    BinaryOp1["BinaryOp1\n(Add, Multiply, etc.)"]
    BinaryOp2["BinaryOp2\n(Add, Multiply, etc.)"]
    UnaryOp2["UnaryOp2\n(Identity, ReLU, Tanh, etc.)"]
    
    A --> GEMM
    B --> GEMM
    GEMM --> Add1
    Bias --> Add1
    Add1 --> UnaryOp1
    UnaryOp1 --> BinaryOp1
    D0 --> BinaryOp1
    BinaryOp1 --> BinaryOp2
    D1 --> BinaryOp2
    BinaryOp2 --> UnaryOp2
    UnaryOp2 --> Output["Output\n[M, N]"]
```

Examples of supported combinations include:
- GEMM + Bias + Add
- GEMM + Bias + Add + ReLU
- GEMM + Bias + Add + Add + ReLU
- GEMM + Bias + Multiply
- GEMM + Bias + Sigmoid + Multiply
- GEMM + Bias + Multiply + Tanh

Sources:
- [python/aitemplate/backend/cuda/gemm_universal/common_bias_broadcast.py:15-18]()
- [python/aitemplate/backend/cuda/gemm_universal/gemm_rcr_bias_elementwise.py:15-18]()
- [python/aitemplate/backend/cuda/gemm_universal/gemm_rcr_bias_elementwise.py:34-52]()

### Dual GEMM

Dual GEMM performs two matrix multiplications with the same first input and then combines the results:

```mermaid
flowchart LR
    X["Input X"]
    B0["Weight B0"]
    B1["Weight B1"]
    C0["Tensor C0"]
    C1["Tensor C1"]
    
    GEMM0["GEMM0\nD0 = X×B0"]
    GEMM1["GEMM1\nD1 = X×B1"]
    Epilogue0["Epilogue0\n(with C0)"]
    Epilogue1["Epilogue1\n(with C1)"]
    ElementWise["ElementWise Op\n(D0, D1)"]
    
    X --> GEMM0
    X --> GEMM1
    B0 --> GEMM0
    B1 --> GEMM1
    GEMM0 --> Epilogue0
    GEMM1 --> Epilogue1
    C0 --> Epilogue0
    C1 --> Epilogue1
    Epilogue0 --> ElementWise
    Epilogue1 --> ElementWise
    ElementWise --> Output["Output"]
```

Sources:
- [python/aitemplate/backend/cuda/gemm_epilogue_vistor/common_dual_gemm.py:15-20]()

## Implementation Details

### CUTLASS Integration and Code Generation

AITemplate uses NVIDIA's CUTLASS library to generate optimized GEMM kernels. The key steps in this process are:

1. **Instance Selection**: Choose appropriate CUTLASS GEMM instances based on problem parameters
2. **Problem Args Generation**: Generate arguments for the CUTLASS kernel
3. **Template Rendering**: Render C++ templates for the kernel
4. **Code Compilation**: Compile the generated code into efficient GPU kernels

The `common.py` file provides the foundation for this code generation process, with templates for different parts of the kernel:

- Instance templates define the CUTLASS operation to use
- Problem args templates define how to set up arguments for the CUTLASS kernel
- Execution templates define how to invoke the kernel

Sources:
- [python/aitemplate/backend/cuda/gemm_universal/common.py:118-135]()
- [python/aitemplate/backend/cuda/gemm_universal/common.py:227-261]()
- [python/aitemplate/backend/cuda/gemm_universal/common.py:639-766]()

### Memory Layout and Alignment

Memory alignment is crucial for GEMM performance. AITemplate handles this by:

1. Analyzing tensor access patterns
2. Determining optimal alignment values
3. Updating CUTLASS GEMM instances with these alignment values

```python
def get_tensor_accessor_alignments(func_attrs):
    """Infer the A, B, and epilogue alignments from the respective TAs."""
    input_accessors = func_attrs["input_accessors"]
    a_alignment = tensor_accessor_codegen.find_max_alignment_for_accessor(
        input_accessors[0]
    )
    b_alignment = tensor_accessor_codegen.find_max_alignment_for_accessor(
        input_accessors[1]
    )
    output_accessor = func_attrs["output_accessors"][0]
    epilogue_alignment = tensor_accessor_codegen.find_max_alignment_for_accessor(
        output_accessor
    )

    # if the last dim is dynamic, force align=1
    if not isinstance(output_accessor.original_shapes[-1], IntImm):
        epilogue_alignment = 1

    return a_alignment, b_alignment, epilogue_alignment
```

Sources:
- [python/aitemplate/backend/cuda/gemm_universal/common.py:666-685]()
- [python/aitemplate/backend/cuda/gemm_universal/common.py:692-734]()

### TF32 Support and Precision Control

AITemplate supports controlling precision using TF32 (Tensor Float 32), a format introduced in NVIDIA Ampere GPUs. TF32 provides a balance between FP32 precision and FP16 performance.

You can disable TF32 for higher precision:

```python
target = detect_target(no_tf32=True)  # Disable tf32 for accuracy
```

Sources:
- [tests/unittest/ops/test_gemm_no_tf32.py:43-44]()
- [python/aitemplate/backend/cuda/gemm_epilogue_vistor/common_dual_gemm.py:205-225]()

### SM90 Support (NVIDIA Hopper)

AITemplate includes support for NVIDIA's newer SM90 architecture (Hopper), which introduces features like Tensor Memory Accelerator (TMA). The code includes special handling for SM90-specific features:

```python
def _replace_epilogue_cutlass_3x(
    op_def,
    unary_op1,
    binary_op1,
    binary_op2,
    unary_op2,
):
    # Replace standard epilogue with SM90-specific TMA epilogue
    # ...
```

Sources:
- [python/aitemplate/backend/cuda/gemm_universal/common_bias_broadcast.py:445-518]()
- [tests/unittest/ops/test_gemm_bias_broadcast.py:488-549]()

## Profiling and Performance Tuning

AITemplate generates profiler code to benchmark different GEMM kernel configurations:

```mermaid
flowchart TD
    ProblemDef["Define Problem\n(Shapes, Types)"]
    GenProfiles["Generate Profiler\nfor Multiple Configs"]
    CompileProfiles["Compile Profilers"]
    RunProfiles["Run Benchmarks"]
    SelectBest["Select Best Config"]
    
    ProblemDef --> GenProfiles
    GenProfiles --> CompileProfiles
    CompileProfiles --> RunProfiles
    RunProfiles --> SelectBest
    SelectBest --> FinalKernel["Optimized Kernel"]
```

The profiler measures execution time for different kernel configurations and selects the most efficient one for the given problem size.

Sources:
- [python/aitemplate/backend/cuda/gemm_universal/common.py:385-618]()
- [python/aitemplate/backend/cuda/gemm_universal/common_bias_broadcast.py:598-768]()

## Common Use Cases

The GEMM operation is a fundamental building block for many neural network layers:

1. **Fully Connected Layers**: A direct application of GEMM (often with bias)
2. **Linear Projections in Attention Mechanisms**: Used in transformer models
3. **Convolution (when transformed)**: Convolutions can be expressed as GEMM operations

As seen in the test cases, common usages include:

- GEMM with bias addition: `gemm_rcr_bias_add`
- GEMM with bias and ReLU activation: `gemm_rcr_bias_add_relu`
- GEMM with bias, multiplication and tanh: `gemm_rcr_bias_mul_tanh`
- GEMM with bias, sigmoid, and multiplication: `gemm_rcr_bias_sigmoid_mul`

Sources:
- [tests/unittest/ops/test_gemm_bias_broadcast.py:76-460]()

---

# Page: Elementwise and Fused Operations

# Elementwise and Fused Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/aitemplate/backend/common/elementwise_common.py](python/aitemplate/backend/common/elementwise_common.py)
- [python/aitemplate/backend/cuda/gemm_special/__init__.py](python/aitemplate/backend/cuda/gemm_special/__init__.py)
- [python/aitemplate/backend/cuda/gemm_special/batched_dense_vec_jagged_2d_mul.py](python/aitemplate/backend/cuda/gemm_special/batched_dense_vec_jagged_2d_mul.py)
- [python/aitemplate/backend/cuda/view_ops/make_jagged.py](python/aitemplate/backend/cuda/view_ops/make_jagged.py)
- [python/aitemplate/compiler/ops/common/elementwise.py](python/aitemplate/compiler/ops/common/elementwise.py)
- [python/aitemplate/compiler/ops/common/fused_elementwise.py](python/aitemplate/compiler/ops/common/fused_elementwise.py)
- [python/aitemplate/compiler/ops/common/int_elementwise.py](python/aitemplate/compiler/ops/common/int_elementwise.py)
- [python/aitemplate/compiler/ops/common/view_ops.py](python/aitemplate/compiler/ops/common/view_ops.py)
- [python/aitemplate/compiler/ops/gemm_special/__init__.py](python/aitemplate/compiler/ops/gemm_special/__init__.py)
- [python/aitemplate/compiler/ops/gemm_special/batched_dense_vec_jagged_2d_mul.py](python/aitemplate/compiler/ops/gemm_special/batched_dense_vec_jagged_2d_mul.py)
- [python/aitemplate/compiler/ops/groupnorm/groupnorm.py](python/aitemplate/compiler/ops/groupnorm/groupnorm.py)
- [python/aitemplate/compiler/ops/layernorm/group_layernorm.py](python/aitemplate/compiler/ops/layernorm/group_layernorm.py)
- [python/aitemplate/compiler/ops/layernorm/layernorm.py](python/aitemplate/compiler/ops/layernorm/layernorm.py)
- [python/aitemplate/compiler/ops/layernorm/layernorm_sigmoid_mul.py](python/aitemplate/compiler/ops/layernorm/layernorm_sigmoid_mul.py)
- [python/aitemplate/compiler/transform/fuse_ops.py](python/aitemplate/compiler/transform/fuse_ops.py)
- [python/aitemplate/testing/jagged_utils.py](python/aitemplate/testing/jagged_utils.py)
- [tests/unittest/compiler/test_fuse_ops.py](tests/unittest/compiler/test_fuse_ops.py)
- [tests/unittest/compiler/test_fused_elementwise_singleton.py](tests/unittest/compiler/test_fused_elementwise_singleton.py)
- [tests/unittest/compiler/test_op_common_elementwise.py](tests/unittest/compiler/test_op_common_elementwise.py)
- [tests/unittest/ops/test_batched_dense_vec_jagged_2d_mul.py](tests/unittest/ops/test_batched_dense_vec_jagged_2d_mul.py)
- [tests/unittest/ops/test_fused_elementwise.py](tests/unittest/ops/test_fused_elementwise.py)
- [tests/unittest/ops/test_jagged_elementwise.py](tests/unittest/ops/test_jagged_elementwise.py)
- [tests/unittest/ops/test_make_jagged.py](tests/unittest/ops/test_make_jagged.py)

</details>



This document explains the system components for elementwise operations and operation fusion in AITemplate. Elementwise operations apply functions to tensor elements individually, while fusion combines multiple operations to improve performance. For information about matrix multiplication operations, see [Matrix Multiplication (GEMM)](#5.1), and for reduction operations, see [Reduction Operations](#5.3).

## 1. Overview of Elementwise Operations

Elementwise operations in AITemplate apply functions to each element of a tensor independently. These operations include unary functions (like `sin`, `tanh`, `abs`), binary functions (like `add`, `mul`, `div`), and ternary functions.

### 1.1 Architecture

```mermaid
flowchart TD
    subgraph "Elementwise System"
        ElementwiseOp["elementwise Operator"]
        FusedElementwiseOp["fused_elementwise Operator"]
        ElementwiseFunc["Elementwise Functions (FuncEnum)"]
        FuseTransform["Fusion Transform"]
        CodeGen["Elementwise Common Codegen"]
        
        ElementwiseOp --> ElementwiseFunc
        ElementwiseOp --> FuseTransform
        FuseTransform --> FusedElementwiseOp
        FusedElementwiseOp --> CodeGen
        ElementwiseOp --> CodeGen
    end

    subgraph "Tensor Operations"
        TensorA["Tensor A"]
        TensorB["Tensor B"]
        TensorOut["Output Tensor"]
        
        TensorA --> ElementwiseOp
        TensorB --> ElementwiseOp
        ElementwiseOp --> TensorOut
        
        TensorA --> FusedElementwiseOp
        TensorB --> FusedElementwiseOp
        FusedElementwiseOp --> TensorOut
    end
```

Sources: 
- [python/aitemplate/compiler/ops/common/elementwise.py:165-295](python/aitemplate/compiler/ops/common/elementwise.py:165-295)
- [python/aitemplate/compiler/ops/common/fused_elementwise.py:39-128](python/aitemplate/compiler/ops/common/fused_elementwise.py:39-128)
- [python/aitemplate/compiler/ops/common/epilogue.py](python/aitemplate/compiler/ops/common/epilogue.py)

## 2. The Elementwise Operator

The `elementwise` operator is defined in the `elementwise.py` file and provides the foundation for all element-wise operations in AITemplate.

### 2.1 Supported Functions

AITemplate supports a wide range of elementwise functions through the `FuncEnum` enumeration. Some of the key functions include:

| Category | Examples |
|----------|----------|
| **Unary** | ABS, RELU, SIGMOID, TANH, EXP, LOG, SQRT, GELU |
| **Binary** | ADD, SUB, MUL, DIV, MIN, MAX, POW |
| **Type Conversion** | CAS (cast) |
| **Logical** | EQUAL, GREATER_THAN, LESS_THAN, AND, OR, NOT |

Sources:
- [python/aitemplate/compiler/ops/common/epilogue.py](python/aitemplate/compiler/ops/common/epilogue.py)
- [tests/unittest/ops/test_fused_elementwise.py:281-285](tests/unittest/ops/test_fused_elementwise.py:281-285)

### 2.2 Shape Inference and Broadcasting

Elementwise operations support broadcasting, allowing operations between tensors of different but compatible shapes. The shape inference logic follows rules similar to NumPy/PyTorch:

```mermaid
flowchart TD
    Start["Start Shape Inference"] --> CheckCompatible["Check Shape Compatibility"]
    CheckCompatible --> HasJagged{"Has Jagged Tensors?"}
    
    HasJagged -->|Yes| JaggedInfer["Infer Jagged Shape"]
    HasJagged -->|No| DenseInfer["Infer Dense Shape"]
    
    JaggedInfer --> DenseBroadcast{"Mixed with Dense?"}
    DenseBroadcast -->|Yes| MixedInfer["Broadcast Dense with Jagged"]
    DenseBroadcast -->|No| JaggedBroadcast["Broadcast Jagged Tensors"]
    
    DenseInfer --> OutputShape["Return Output Shape"]
    MixedInfer --> OutputShape
    JaggedBroadcast --> OutputShape
```

Sources:
- [python/aitemplate/compiler/ops/common/elementwise.py:180-210](python/aitemplate/compiler/ops/common/elementwise.py:180-210)
- [python/aitemplate/compiler/ops/common/elementwise.py:68-126](python/aitemplate/compiler/ops/common/elementwise.py:68-126)

### 2.3 Type Promotion

AITemplate also supports limited type promotion for handling operations between tensors of different data types:

- Boolean tensors can be cast to match numeric tensor types when used together
- Constant numbers are implicitly typed to match tensor operands
- Explicit type conversions are handled via the `cast` operation

Source:
- [python/aitemplate/compiler/ops/common/elementwise.py:212-281](python/aitemplate/compiler/ops/common/elementwise.py:212-281)

## 3. Fused Elementwise Operations

Operation fusion is a critical optimization in AITemplate that combines multiple elementwise operations into a single kernel to reduce memory bandwidth requirements and improve performance.

### 3.1 The Fusion Process

```mermaid
flowchart TD
    Graph["Computational Graph"] --> FindCandidates["Find Fusible Operations"]
    FindCandidates --> Partition["Partition by Output Shape"]
    Partition --> CreateFused["Create Fused Operators"]
    CreateFused --> OptimizedGraph["Optimized Graph"]
    
    subgraph "Fusion Criteria"
        FC1["Same Output Shape"]
        FC2["Pure Elementwise"]
        FC3["No External Outputs"]
        FC4["No Dependency Cycles"]
    end
    
    FC1 -.-> FindCandidates
    FC2 -.-> FindCandidates
    FC3 -.-> FindCandidates
    FC4 -.-> FindCandidates
```

Sources:
- [python/aitemplate/compiler/transform/fuse_ops.py:80-140](python/aitemplate/compiler/transform/fuse_ops.py:80-140)
- [python/aitemplate/compiler/transform/fuse_ops.py:152-232](python/aitemplate/compiler/transform/fuse_ops.py:152-232)

### 3.2 Fusion Operation Identification

AITemplate identifies fusible operations by analyzing the computational graph:

1. Start with elementwise operations
2. Filter out operations that:
   - Have outputs that are graph outputs
   - Have outputs that feed into non-elementwise operations
   - Create cycles in the dependency graph
3. Group fusible operations by output shape
4. Create fused operators for each group

Source:
- [python/aitemplate/compiler/transform/fuse_ops.py:310-337](python/aitemplate/compiler/transform/fuse_ops.py:310-337)

### 3.3 The Fused Elementwise Operator

The `fused_elementwise` operator combines multiple elementwise operations into a single operation:

```mermaid
classDiagram
    class fused_elementwise {
        +op: "fused_elementwise"
        +elementwise_ops: List[elementwise]
        +inputs: List[Tensor]
        +outputs: List[Tensor]
        +original_inputs: List[Tensor]
        +original_outputs: List[Tensor]
        +__init__(elementwise_ops, inputs, outputs)
        +gen_function()
    }
    
    class elementwise {
        +op: "elementwise"
        +func: FuncEnum
        +inputs: List[Tensor]
        +outputs: List[Tensor]
        +__call__()
    }
    
    fused_elementwise -- elementwise : contains
```

Sources:
- [python/aitemplate/compiler/ops/common/fused_elementwise.py:39-128](python/aitemplate/compiler/ops/common/fused_elementwise.py:39-128)
- [tests/unittest/ops/test_fused_elementwise.py:93-109](tests/unittest/ops/test_fused_elementwise.py:93-109)

## 4. Implementation Details

### 4.1 Code Generation

AITemplate generates optimized CUDA/ROCm kernels for elementwise and fused elementwise operations. The code generation strategy includes:

1. Determining appropriate data types for vectorized memory access
2. Handling special cases like broadcasting
3. Generating efficient memory access patterns
4. Combining multiple operations into a single kernel

Source:
- [python/aitemplate/backend/common/elementwise_common.py:347-542](python/aitemplate/backend/common/elementwise_common.py:347-542)

### 4.2 Kernel Structure

Generated kernels follow this general structure:

```mermaid
flowchart TD
    KernelStart["Kernel Start"] --> ComputeIdx["Compute Index"]
    ComputeIdx --> ReadInputs["Read Input Values"]
    ReadInputs --> ComputeOps["Compute Operations"]
    ComputeOps --> WriteOutputs["Write Output Values"]
    WriteOutputs --> KernelEnd["Kernel End"]
    
    subgraph "Inputs Processing"
        ReadScalar["Read Scalar Values"]
        ReadVector["Read Vectorized Values"]
        Broadcast["Apply Broadcasting"]
    end
    
    ReadInputs --> ReadScalar
    ReadInputs --> ReadVector
    ReadInputs --> Broadcast
    
    subgraph "Operations"
        Op1["Operation 1"]
        Op2["Operation 2"]
        OpN["Operation N"]
    end
    
    ComputeOps --> Op1
    Op1 --> Op2
    Op2 --> OpN
```

Sources:
- [python/aitemplate/backend/common/elementwise_common.py:201-218](python/aitemplate/backend/common/elementwise_common.py:201-218)
- [python/aitemplate/backend/common/elementwise_common.py:70-97](python/aitemplate/backend/common/elementwise_common.py:70-97)

### 4.3 Vectorization

AITemplate uses vectorized memory access to maximize memory throughput:

1. Determines maximum alignment based on tensor shapes and access patterns
2. Uses vectorized load/store operations (like float4, float2) when possible
3. Handles special cases for broadcasting and unaligned memory

Source:
- [python/aitemplate/backend/common/elementwise_common.py:538-706](python/aitemplate/backend/common/elementwise_common.py:538-706)

## 5. Jagged Tensor Support

AITemplate supports elementwise operations on jagged tensors - tensors with non-uniform dimensions, often used in NLP and graph applications.

### 5.1 Jagged Tensor Representation

Jagged tensors in AITemplate are represented using:

1. A dense tensor with shape `[total_length, D1, ..., Dm]`
2. Offset tensors that define the structure of jagged dimensions
3. `JaggedIntVar` class to represent the variable first dimension

```mermaid
flowchart TD
    subgraph "Jagged Tensor Structure"
        JaggedTensor["Jagged Tensor"]
        DenseTensor["Dense Data [total_length, D1, ..., Dm]"]
        OffsetTensor1["Offsets Layer 1"]
        OffsetTensor2["Offsets Layer 2"]
        JaggedIntVar["JaggedIntVar(batch_dim, jagged_dims)"]
        
        JaggedTensor --> DenseTensor
        JaggedTensor --> OffsetTensor1
        JaggedTensor --> OffsetTensor2
        JaggedTensor --> JaggedIntVar
    end
```

Sources:
- [python/aitemplate/backend/cuda/view_ops/make_jagged.py:15-32](python/aitemplate/backend/cuda/view_ops/make_jagged.py:15-32)
- [tests/unittest/ops/test_make_jagged.py:65-86](tests/unittest/ops/test_make_jagged.py:65-86)

### 5.2 Mixed Jagged/Dense Operations

AITemplate supports elementwise operations between jagged and dense tensors, requiring special handling for index calculations:

```mermaid
flowchart TB
    Start["Start Operation"] --> CheckTypes{"Mixed Types?"}
    
    CheckTypes -->|"Yes (Jagged+Dense)"| MixedOp["Use Mixed Indexing"]
    CheckTypes -->|"No (All Dense)"| DenseOp["Use Dense Indexing"]
    CheckTypes -->|"No (All Jagged)"| JaggedOp["Use Jagged Indexing"]
    
    MixedOp --> DetermineIndexing{"Use Jagged Space?"}
    DetermineIndexing -->|Yes| JaggedIdx["Compute Dense Index from Jagged Index"]
    DetermineIndexing -->|No| DenseIdx["Compute Jagged Index from Dense Index"]
    
    JaggedIdx --> GenerateKernel["Generate Kernel"]
    DenseIdx --> GenerateKernel
    DenseOp --> GenerateKernel
    JaggedOp --> GenerateKernel
```

Sources:
- [python/aitemplate/compiler/ops/common/elementwise.py:126-163](python/aitemplate/compiler/ops/common/elementwise.py:126-163)
- [python/aitemplate/backend/common/elementwise_common.py:118-165](python/aitemplate/backend/common/elementwise_common.py:118-165)
- [python/aitemplate/backend/common/elementwise_common.py:742-780](python/aitemplate/backend/common/elementwise_common.py:742-780)

## 6. Performance and Applications

### 6.1 Performance Optimization Techniques

AITemplate implements several optimization techniques for elementwise operations:

1. **Operation Fusion**: Reducing memory bandwidth requirements
2. **Vectorized Memory Access**: Maximizing memory throughput
3. **Optimized Broadcasting**: Efficiently handling different tensor shapes
4. **FP32 Accumulation Option**: Improving precision while maintaining performance

Example of FP32 accumulation:

```
// When elementwise_use_fp32_acc=True
half2 input_val = *reinterpret_cast<const half2*>(input);
float2 tmp_val = __half22float2(input_val);  // Convert to float for computation
// Operations performed in float precision
float2 result = operation(tmp_val);
*output = __float22half2_rn(result);  // Convert back to half
```

Sources:
- [tests/unittest/ops/test_fused_elementwise.py:210-218](tests/unittest/ops/test_fused_elementwise.py:210-218)
- [python/aitemplate/backend/common/elementwise_common.py:474-503](python/aitemplate/backend/common/elementwise_common.py:474-503)

### 6.2 Common Applications

Elementwise and fused operations are used extensively throughout AITemplate, particularly in:

1. **Activation Functions**: RELU, SIGMOID, TANH, GELU
2. **Normalization**: Layer Norm with SIGMOID and MUL (SiLU/Swish)
3. **Tensor Arithmetic**: Element-wise addition, multiplication
4. **Residual Connections**: ADD operations in residual blocks

Notable complex fusion patterns include:

- LayerNorm + Sigmoid + Mul (SiLU/Swish activation)
- GroupNorm + Sigmoid + Mul 
- Sign + Abs + Add + Log + Mul (quantization operations)

Sources:
- [python/aitemplate/compiler/transform/fuse_ops.py:373-445](python/aitemplate/compiler/transform/fuse_ops.py:373-445)
- [tests/unittest/ops/test_fused_elementwise.py:219-285](tests/unittest/ops/test_fused_elementwise.py:219-285)
- [tests/unittest/compiler/test_fuse_ops.py:26-85](tests/unittest/compiler/test_fuse_ops.py:26-85)

## 7. Usage Examples

### 7.1 Basic Elementwise Operations

```python
# Element-wise addition
X = Tensor(shape=[batch_size, seq_len, hidden_dim], dtype="float16")
Y = Tensor(shape=[batch_size, seq_len, hidden_dim], dtype="float16")
Z = X + Y  # Uses elementwise(FuncEnum.ADD)

# Element-wise activation
activated = ops.tanh(Z)  # Uses elementwise(FuncEnum.TANH)
```

### 7.2 Operator Overloading

AITemplate provides operator overloading for common elementwise operations:

```python
# These expressions use operator overloading
result = X + Y          # Addition
result = X - Y          # Subtraction  
result = X * Y          # Multiplication
result = X / Y          # Division
result = -X             # Negation
result = 2.5 * X + 1.0  # Complex expression
```

Sources:
- [tests/unittest/ops/test_fused_elementwise.py:591-637](tests/unittest/ops/test_fused_elementwise.py:591-637)

### 7.3 Clamp Operation

```python
# Clamp (min=MIN_VAL, max=MAX_VAL)
clamped = ops.clamp()(X, min_val, max_val)

# Clamp min only
clamped_min = ops.clamp()(X, min_val, None)

# Clamp max only
clamped_max = ops.clamp()(X, None, max_val)
```

Sources:
- [python/aitemplate/compiler/ops/common/elementwise.py:298-329](python/aitemplate/compiler/ops/common/elementwise.py:298-329)
- [tests/unittest/ops/test_fused_elementwise.py:528-574](tests/unittest/ops/test_fused_elementwise.py:528-574)

## 8. Conclusion

AITemplate's elementwise and fused operations system provides a flexible and efficient framework for element-wise tensor computations. The system balances usability with performance through automatic fusion, vectorization, and support for specialized tensor formats like jagged tensors. These operations form the building blocks for more complex neural network operations and are critical for achieving high performance in AI workloads.

---

# Page: Reduction Operations

# Reduction Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fx2ait/fx2ait/test/converters/test_ait_reduce.py](fx2ait/fx2ait/test/converters/test_ait_reduce.py)
- [python/aitemplate/backend/cuda/reduce/__init__.py](python/aitemplate/backend/cuda/reduce/__init__.py)
- [python/aitemplate/backend/cuda/reduce/reduce_3d.py](python/aitemplate/backend/cuda/reduce/reduce_3d.py)
- [python/aitemplate/backend/cuda/reduce/reduce_common.py](python/aitemplate/backend/cuda/reduce/reduce_common.py)
- [python/aitemplate/backend/cuda/reduce/reduce_common_slim_tensor.py](python/aitemplate/backend/cuda/reduce/reduce_common_slim_tensor.py)
- [python/aitemplate/backend/cuda/reduce/reduce_max.py](python/aitemplate/backend/cuda/reduce/reduce_max.py)
- [python/aitemplate/backend/cuda/reduce/reduce_min.py](python/aitemplate/backend/cuda/reduce/reduce_min.py)
- [python/aitemplate/backend/cuda/reduce/reduce_small_axis.py](python/aitemplate/backend/cuda/reduce/reduce_small_axis.py)
- [python/aitemplate/backend/cuda/reduce/var.py](python/aitemplate/backend/cuda/reduce/var.py)
- [python/aitemplate/compiler/ops/reduce/__init__.py](python/aitemplate/compiler/ops/reduce/__init__.py)
- [python/aitemplate/compiler/ops/reduce/reduce_common.py](python/aitemplate/compiler/ops/reduce/reduce_common.py)
- [tests/unittest/ops/test_norm.py](tests/unittest/ops/test_norm.py)
- [tests/unittest/ops/test_reduce.py](tests/unittest/ops/test_reduce.py)
- [tests/unittest/ops/test_var.py](tests/unittest/ops/test_var.py)

</details>



This page documents the reduction operations in AITemplate, which are operators that compute a result by aggregating values across one or more dimensions of an input tensor. Examples include operations like sum, mean, maximum, and minimum value computations.

## Overview of Reduction Operations

Reduction operations are fundamental tensor manipulations that reduce the dimensionality of a tensor by applying an aggregation function along specified axes. In AITemplate, these operations are implemented with optimized CUDA kernels that handle various tensor shapes, data types, and reduction patterns efficiently.

```mermaid
flowchart TD
    InputTensor["Input Tensor (N-dimensional)"] --> |"reduce along dimension(s)"| ReduceOp
    ReduceOp --> |"result"| ReducedTensor["Output Tensor (N-k dimensional)"]
    
    subgraph "Supported Reduction Operations"
        ReduceOp["Reduction Operation"] --- ReduceSum["reduce_sum"]
        ReduceOp --- ReduceMean["reduce_mean"]
        ReduceOp --- ReduceMax["reduce_max"]
        ReduceOp --- ReduceMin["reduce_min"]
        ReduceOp --- Var["var"]
        ReduceOp --- VectorNorm["vector_norm"]
    end
    
    subgraph "Control Parameters"
        Dims["Reduction Dimensions"] --> ReduceOp
        Keepdim["Keep Dimensions?"] --> ReduceOp
        OutputType["Output Data Type"] --> ReduceOp
    end
```

Sources:
- [python/aitemplate/compiler/ops/reduce/__init__.py:15-34]()
- [python/aitemplate/backend/cuda/reduce/__init__.py:15-39]()

## Reduction Operations Architecture

The reduction operations in AITemplate follow a layered architecture, with frontend operators that define the interface and backend implementations that provide the actual computation logic.

```mermaid
classDiagram
    class Operator {
        +__call__()
        +_infer_shapes()
        +gen_function()
    }
    
    class reduce_base {
        +dim: int[]
        +keepdim: bool
        +dtype: str
        +__call__(Tensor)
        +_infer_shapes(Tensor)
        +_compute_workspace_size()
    }
    
    class reduce_sum {
    }
    
    class reduce_mean {
    }
    
    class reduce_max {
    }
    
    class reduce_min {
    }
    
    class var {
        +unbiased: bool
    }
    
    class vector_norm {
        +ord_kind: int
    }
    
    Operator <|-- reduce_base
    reduce_base <|-- reduce_sum
    reduce_base <|-- reduce_mean
    reduce_base <|-- reduce_max
    reduce_base <|-- reduce_min
    reduce_base <|-- var
    reduce_base <|-- vector_norm
    
    reduce_sum --> "CUDA Backend" : code generation
    reduce_mean --> "CUDA Backend" : code generation
    reduce_max --> "CUDA Backend" : code generation
    reduce_min --> "CUDA Backend" : code generation
    var --> "CUDA Backend" : code generation
    vector_norm --> "CUDA Backend" : code generation
    
    namespace "CUDA Backend" {
        class reduce_common {
            +gen_function()
            +gen_function_decl()
            +gen_function_call()
        }
        
        class reduce_3d {
            +gen_function()
            +gen_function_decl()
            +gen_function_call()
        }
        
        class reduce_small_axis {
            +get_exec_cond_and_kernel()
        }
        
        class reduce_common_slim_tensor {
            +meets_special_kernel_conditions()
            +get_special_exec_cond_and_kernel()
        }
    }
```

Sources:
- [python/aitemplate/compiler/ops/reduce/reduce_common.py:38-304]()
- [python/aitemplate/backend/cuda/reduce/reduce_common.py:15-286]()
- [python/aitemplate/backend/cuda/reduce/reduce_3d.py:15-804]()
- [python/aitemplate/backend/cuda/reduce/reduce_small_axis.py:15-463]()
- [python/aitemplate/backend/cuda/reduce/reduce_common_slim_tensor.py:15-242]()

### Common Interface: `reduce_base`

All reduction operations inherit from the `reduce_base` class, which defines the common interface and behavior. This includes:

1. Handling of reduction dimensions (`dim`)
2. Option to keep or remove the reduced dimensions (`keepdim`)
3. Optional specification of output data type (`dtype`)
4. Shape inference for the output tensor
5. Workspace memory calculation for CUDA kernels

Sources:
- [python/aitemplate/compiler/ops/reduce/reduce_common.py:38-297]()

### Backend Implementation Specialization

The backend CUDA implementation uses a strategy pattern to select the most efficient kernel based on the input tensor characteristics:

```mermaid
flowchart TD
    Tensor["Input Tensor"] --> Analyze["Analyze Tensor \n & Reduction Axes"]
    
    Analyze --> IsLastDim{"Is reduction \n on last dim?"}
    IsLastDim -->|"Yes"| Reduce3D["Use reduce_3d"]
    IsLastDim -->|"No"| ReduceCommon["Use reduce_common"]
    
    Reduce3D --> SmallAxis{"Small reduction \n axis?"}
    SmallAxis -->|"Yes"| ReduceSmallAxis["Use reduce_small_axis"]
    SmallAxis -->|"No"| StandardReduce3D["Standard reduce_3d"]
    
    ReduceCommon --> SlimTensor{"Meets slim tensor \n conditions?"}
    SlimTensor -->|"Yes"| ReduceSlim["Use reduce_common_slim_tensor"]
    SlimTensor -->|"No"| StandardReduceCommon["Standard reduce_common"]
```

Sources:
- [python/aitemplate/backend/cuda/reduce/reduce_max.py:31-43]()
- [python/aitemplate/backend/cuda/reduce/reduce_min.py:31-43]()
- [python/aitemplate/backend/cuda/reduce/reduce_common_slim_tensor.py:149-197]()
- [python/aitemplate/backend/cuda/reduce/reduce_small_axis.py:373-463]()

## Key Reduction Implementation Types

AITemplate provides several specialized reduction implementations for different scenarios:

### 1. Standard Reductions via CUTLASS

For general reductions, AITemplate uses NVIDIA's CUTLASS library to efficiently perform the reduction operation. This handles various tensor shapes and reduction dimensions.

Sources:
- [python/aitemplate/backend/cuda/reduce/reduce_common.py:63-151]()

### 2. 3D Tensor Reductions

For reductions along the last dimension, a specialized implementation for 3D tensors is used, which can take advantage of better memory access patterns.

Sources:
- [python/aitemplate/backend/cuda/reduce/reduce_3d.py:63-760]()

### 3. Small Axis Reductions

When reducing across a small axis (currently defined as dimensions ≤ 128), a specialized kernel is used that's optimized for small reduction dimensions.

Sources:
- [python/aitemplate/backend/cuda/reduce/reduce_small_axis.py:27-235]()

### 4. Slim Tensor Reductions

For tensors with specific shapes (rank-3 with reduction on dimension 1), a "slim tensor" implementation is used which provides better performance for these shapes.

Sources:
- [python/aitemplate/backend/cuda/reduce/reduce_common_slim_tensor.py:57-145]()

## Supported Reduction Operations

AITemplate supports the following reduction operations:

| Operation | Description | Implementation Notes |
|-----------|-------------|---------------------|
| `reduce_sum` | Sum elements along specified dimensions | Uses CUTLASS addition operator |
| `reduce_mean` | Calculate mean along specified dimensions | Sum divided by count of elements |
| `reduce_max` | Find maximum value along specified dimensions | Uses CUTLASS maximum operator |
| `reduce_min` | Find minimum value along specified dimensions | Uses CUTLASS minimum operator |
| `var` | Compute variance along specified dimensions | Uses Welford's online algorithm |
| `vector_norm` | Compute vector norm along specified dimensions | L2 norm (Euclidean distance) is commonly used |

Sources:
- [tests/unittest/ops/test_reduce.py:31-976]()
- [python/aitemplate/backend/cuda/reduce/var.py:16-331]()
- [tests/unittest/ops/test_var.py:30-260]()
- [tests/unittest/ops/test_norm.py:27-344]()

## Common Usage Patterns

Here's an example of how reduction operations are typically used in AITemplate:

```python
# Create an input tensor
X = Tensor(shape=[batch_size, seq_len, hidden_dim], dtype="float16")

# Sum along the sequence length dimension (dim=1)
Y = ops.reduce_sum(dim=1, keepdim=True)(X)

# Mean along the hidden dimension with a different output type
Z = ops.reduce_mean(dim=-1, keepdim=False, dtype="float32")(X)

# Find maximum value along batch dimension
M = ops.reduce_max(dim=0)(X)
```

The parameters for reduction operations are:
- `dim`: Dimension(s) to reduce along (integer or list of integers)
- `keepdim`: Whether to keep the reduced dimensions as size 1 (boolean)
- `dtype`: Output data type (optional)

Sources:
- [tests/unittest/ops/test_reduce.py:119-257]()
- [tests/unittest/ops/test_reduce.py:280-442]()
- [fx2ait/fx2ait/test/converters/test_ait_reduce.py:22-181]()

## Performance Optimization Details

AITemplate employs several techniques to optimize reduction operations:

### Workspace Memory Calculation

Some reduction kernels require workspace memory, which is calculated based on the tensor shape and reduction dimension. This workspace is used for intermediate results during the reduction.

Sources:
- [python/aitemplate/compiler/ops/reduce/reduce_common.py:96-244]()

### Vector Loading/Storing

The reduction kernels use vectorized memory access patterns when possible to improve memory throughput:

```mermaid
flowchart LR
    subgraph "Vectorized Memory Access"
        Load["Load blocks of data \n using vector types"] --> Reduce["Reduce within \n vectors"]
        Reduce --> Combine["Combine vector \n results"]
        Combine --> Store["Store result using \n vector types"]
    end
    
    subgraph "Vector Types"
        uint4["uint4 (16 bytes)"]
        uint2["uint2 (8 bytes)"]
        unsigned["unsigned (4 bytes)"]
        half_t["half_t (2 bytes)"]
    end
```

Sources:
- [python/aitemplate/backend/cuda/reduce/reduce_small_axis.py:254-369]()
- [python/aitemplate/backend/cuda/reduce/reduce_common_slim_tensor.py:28-54]()

### Special Case for Variance

The variance reduction uses Welford's online algorithm for better numerical stability:

```mermaid
flowchart TD
    Input["Input elements"] --> |"For each element"| Update["Update running statistics"]
    Update --> Mean["Update mean"]
    Update --> M2["Update M2 (sum of squared differences)"]
    M2 --> |"Final step"| Variance["Compute variance = M2 / count"]
    
    subgraph "Welford's Algorithm"
        Mean
        M2
        Variance
    end
```

Sources:
- [python/aitemplate/backend/cuda/reduce/var.py:16-332]()

## Compatibility and Limitations

1. Multiple reduction axes: While the interface supports multiple reduction axes, the current implementation only supports reducing along a single axis at a time.

2. ROCm Support: Some operations (like `float32` reductions) are not supported in the ROCm backend.

3. Dynamic shapes: The implementation supports dynamic tensor shapes, but some specialized kernels (like `reduce_small_axis`) require static reduction dimensions.

Sources:
- [python/aitemplate/compiler/ops/reduce/reduce_common.py:248-254]()
- [tests/unittest/ops/test_reduce.py:31-32]()
- [tests/unittest/ops/test_reduce.py:812-813]()

---

# Page: Softmax

# Softmax

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/aitemplate/backend/cuda/softmax/softmax.cuh](python/aitemplate/backend/cuda/softmax/softmax.cuh)
- [python/aitemplate/backend/cuda/softmax/softmax.py](python/aitemplate/backend/cuda/softmax/softmax.py)
- [python/aitemplate/compiler/ops/softmax/softmax.py](python/aitemplate/compiler/ops/softmax/softmax.py)
- [tests/unittest/ops/test_softmax.py](tests/unittest/ops/test_softmax.py)

</details>



This page documents the Softmax operation in AITemplate. Softmax is a function that converts a vector of real numbers into a probability distribution, which is commonly used in neural networks for multi-class classification tasks. This document covers the implementation details, kernel strategies, and usage of AITemplate's softmax operator.

## Overview

The Softmax operation normalizes an input tensor such that each element in the output tensor is within the range [0,1] and all elements along the specified dimension sum to 1. In AITemplate, the softmax operator is implemented with highly optimized CUDA kernels to maximize performance across different GPU architectures.

The mathematical definition of softmax is:

```
softmax(x_i) = exp(x_i) / Σ_j exp(x_j)
```

Where the sum is computed along the specified dimension.

Sources: [python/aitemplate/compiler/ops/softmax/softmax.py:59-77]()

## API and Usage

The softmax operator in AITemplate is defined in the `aitemplate.compiler.ops` module and can be used as follows:

```python
from aitemplate.compiler import ops
from aitemplate.frontend import Tensor

# Create input tensor
x = Tensor(shape=[batch_size, sequence_length], dtype="float16")

# Apply softmax along the sequence dimension (dim=1)
y = ops.softmax()(x, dim=1)
```

### Parameters

- `x`: Input tensor to apply softmax to
- `dim`: Dimension along which to apply softmax (default: None, but must be explicitly provided)

### Constraints

- The input tensor must have rank >= 2
- The dimension specified by `dim` must be valid for the input tensor
- For efficient kernel execution, all dimensions after the reduction dimension must be static (IntImm)

Sources: [python/aitemplate/compiler/ops/softmax/softmax.py:187-221](), [python/aitemplate/compiler/ops/softmax/softmax.py:89-105]()

## Implementation Architecture

AITemplate's softmax implementation consists of three main components:

1. **Frontend Operator**: Defines the operator interface and tensor shape inference
2. **Backend Implementation**: Provides target-specific code generation
3. **CUDA Kernels**: Highly optimized CUDA kernels for different tensor shapes and data types

## Softmax Implementation Flow

```mermaid
flowchart TD
    Input["Input Tensor"] --> Operator["Softmax Operator"]
    Operator --> ShapeInference["Shape Inference"]
    ShapeInference --> CodeGen["Code Generation"]
    CodeGen --> KernelSelection["Kernel Selection"]
    
    subgraph "Backend Implementation"
        KernelSelection --> SmallK["Small K Optimized Kernels"]
        KernelSelection --> VectorizedK["Vectorized Kernels (K2/K4/K8)"]
        KernelSelection --> LargeK["Large K Kernels"]
        KernelSelection --> GeneralCase["General Case Kernel"]
    end
    
    SmallK --> Output["Output Tensor"]
    VectorizedK --> Output
    LargeK --> Output
    GeneralCase --> Output
```

Sources: [python/aitemplate/backend/cuda/softmax/softmax.py:36-122](), [python/aitemplate/backend/cuda/softmax/softmax.cuh:195-316]()

## Kernel Selection Strategy

The AITemplate softmax implementation uses different kernel strategies based on the tensor shape, data type, and reduction dimension. The selection logic is encapsulated in the `softmax_gen_function` function in the CUDA backend.

```mermaid
flowchart TB
    Start["Softmax Input"] --> Inner["Check Inner Size"]
    
    Inner -->|"inner_size == 1"| ReductionDim["Check Reduction Dimension Size"]
    Inner -->|"inner_size > 1"| GeneralKernel["Use General Softmax Kernel"]
    
    ReductionDim -->|"K ≤ 32 and K % 4 == 0 or K ≤ 8"| SmallK["Use Small K Kernel"]
    ReductionDim -->|"K % 8 == 0"| K8["Check K/8 Range"]
    ReductionDim -->|"K % 4 == 0"| K4["Check K/4 Range"]
    ReductionDim -->|"K % 2 == 0"| K2["Check K/2 Range"]
    ReductionDim -->|"K is odd"| K1["Check K Range"]
    
    K8 -->|"K/8 ≤ 32"| K8Small["Use K8 Small Kernel"]
    K8 -->|"32 < K/8 ≤ 480"| K8Middle["Use K8 Middle Kernel"]
    K8 -->|"K/8 > 480"| K8Block["Use K8 Block Kernel"]
    
    K4 -->|"K/4 ≤ 32"| K4Small["Use K4 Small Kernel"]
    K4 -->|"32 < K/4 ≤ 480"| K4Middle["Use K4 Middle Kernel"]
    K4 -->|"K/4 > 480"| K4Block["Use K4 Block Kernel"]
    
    K2 -->|"K/2 ≤ 32"| K2Small["Use K2 Small Kernel"]
    K2 -->|"32 < K/2 ≤ 576"| K2Middle["Use K2 Middle Kernel"]
    K2 -->|"K/2 > 576"| K2Block["Use K2 Block Kernel"]
    
    K1 -->|"K ≤ 32"| K1Small["Use K1 Small Kernel"]
    K1 -->|"32 < K ≤ 1408"| K1Middle["Use K1 Middle Kernel"]
    K1 -->|"K > 1408"| K1Block["Use K1 Block Kernel"]
    
    GeneralKernel --> ComputeThreads["Compute Dimension & Inner Threads"]
```

Sources: [python/aitemplate/backend/cuda/softmax/softmax.py:55-120]()

## Key Kernel Implementations

AITemplate provides several specialized softmax kernels optimized for different tensor shapes and data types:

### 1. Small K Kernels

These kernels are optimized for small reduction dimensions (K ≤ 32). Each thread processes a tile of multiple rows, with each row having K elements. This approach maximizes GPU occupancy for small K values.

### 2. Vectorized Memory Access Kernels

For K values divisible by 2, 4, or a multiple of 8, AITemplate uses vectorized memory access kernels (K2, K4, K8) to improve memory throughput. These kernels use CUDA's vector types (float2, float4, etc.) to load and store data more efficiently.

### 3. Block Reduction Kernels

For large K values, the implementation uses block-level reduction to efficiently compute max values and sums across the reduction dimension.

### 4. General Case Kernel

For tensors with inner dimensions (dimensions after the reduction dimension), AITemplate uses a general-purpose kernel that handles arbitrary tensor shapes.

### 5. Fallback Kernel

If the selected kernel fails due to insufficient shared memory, a fallback kernel `softmaxBlockNocache` is used, which doesn't cache intermediate results in shared memory.

Sources: [python/aitemplate/backend/cuda/softmax/softmax.cuh:204-318](), [python/aitemplate/backend/cuda/softmax/softmax.cuh:324-368](), [python/aitemplate/backend/cuda/softmax/softmax.cuh:387-448](), [python/aitemplate/backend/cuda/softmax/softmax.cuh:450-515](), [python/aitemplate/backend/cuda/softmax/softmax.cuh:856-961]()

## Softmax Implementation Details

The fundamental algorithm for all softmax kernels follows the same pattern:

1. For each row, find the maximum value along the reduction dimension
2. Subtract the maximum value from each element and compute exp(element - max)
3. Sum the exp values along the reduction dimension
4. Divide each exp value by the sum to get the final softmax output

This approach ensures numerical stability by preventing overflow when computing exponentials.

## Data Types and Vectorization

AITemplate's softmax implementation supports multiple data types:
- float16 (half precision)
- bfloat16 (brain floating point)
- float32 (single precision)

For efficient memory access, the implementation uses vectorized loads and stores when possible:

| Data Type | Vector Types         |
|-----------|----------------------|
| float16   | float, float2, float4 |
| bfloat16  | float, float2, float4 |
| float32   | float2, float4, float8 |

The use of vectorized memory access significantly improves performance on memory-bound operations like softmax.

Sources: [python/aitemplate/backend/cuda/softmax/softmax.cuh:627-648]()

## Profiling and Auto-tuning

AITemplate includes a profiling system for softmax that measures the performance of different kernel implementations and selects the best one for a given tensor shape and data type.

```mermaid
flowchart LR
    Input["Input Shape & Data Type"] --> ExtractPath["Extract Execution Path"]
    ExtractPath --> QueryCache["Query Profile Cache"]
    QueryCache -->|"Cache Hit"| CachedAlgo["Use Cached Algorithm"]
    QueryCache -->|"Cache Miss"| ProfileKernels["Profile Kernel Implementations"]
    ProfileKernels --> SelectBest["Select Best Algorithm"]
    SelectBest --> UpdateCache["Update Profile Cache"]
    UpdateCache --> BestAlgo["Best Algorithm"]
    CachedAlgo --> BestAlgo
```

The profiling system accounts for:
- Input tensor shape and data type
- Reduction dimension
- GPU architecture and capabilities

Sources: [python/aitemplate/compiler/ops/softmax/softmax.py:311-354](), [python/aitemplate/compiler/ops/softmax/softmax.py:244-309]()

## Performance Considerations

The performance of the softmax operation depends on several factors:

1. **Reduction Dimension Size**: Different kernels are optimized for different K values
2. **Data Type**: float16 and bfloat16 offer better memory throughput than float32
3. **GPU Architecture**: Some optimizations (like bfloat16) are only available on newer architectures

For optimal performance:
- Use float16 or bfloat16 (on capable hardware) instead of float32 when possible
- Be aware that reduction on different dimensions may have different performance characteristics
- For large batch sizes, consider using the specialized kernels that process multiple rows per thread

## Relation to Other Components

The softmax operator is commonly used in various neural network architectures, particularly in:

- Attention mechanisms (see [Attention and Transformer Blocks](#5.6))
- Output layers of classification networks
- Normalization operations

## Unit Testing

AITemplate includes comprehensive unit tests for the softmax operator, covering various tensor shapes, data types, and edge cases:

- Different reduction dimensions
- Dynamic batch sizes
- Various data types (float16, float32, bfloat16)
- Different tensor shapes (odd/even sizes, small/large dimensions)
- Edge cases like empty tensors and zero batch size

Sources: [tests/unittest/ops/test_softmax.py:40-226](), [tests/unittest/ops/test_softmax.py:92-208]()

## Conclusion

AITemplate's softmax implementation provides highly optimized CUDA kernels for different tensor shapes and data types. The implementation uses various optimization techniques like vectorized memory access, shared memory optimization, and kernel specialization to maximize performance on GPU hardware.

---

# Page: Jagged Tensor Operations

# Jagged Tensor Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/aitemplate/backend/common/elementwise_common.py](python/aitemplate/backend/common/elementwise_common.py)
- [python/aitemplate/backend/cuda/gemm_special/__init__.py](python/aitemplate/backend/cuda/gemm_special/__init__.py)
- [python/aitemplate/backend/cuda/gemm_special/batched_dense_vec_jagged_2d_mul.py](python/aitemplate/backend/cuda/gemm_special/batched_dense_vec_jagged_2d_mul.py)
- [python/aitemplate/backend/cuda/view_ops/make_jagged.py](python/aitemplate/backend/cuda/view_ops/make_jagged.py)
- [python/aitemplate/compiler/ops/common/view_ops.py](python/aitemplate/compiler/ops/common/view_ops.py)
- [python/aitemplate/compiler/ops/gemm_special/__init__.py](python/aitemplate/compiler/ops/gemm_special/__init__.py)
- [python/aitemplate/compiler/ops/gemm_special/batched_dense_vec_jagged_2d_mul.py](python/aitemplate/compiler/ops/gemm_special/batched_dense_vec_jagged_2d_mul.py)
- [python/aitemplate/testing/jagged_utils.py](python/aitemplate/testing/jagged_utils.py)
- [tests/unittest/ops/test_batched_dense_vec_jagged_2d_mul.py](tests/unittest/ops/test_batched_dense_vec_jagged_2d_mul.py)
- [tests/unittest/ops/test_jagged_elementwise.py](tests/unittest/ops/test_jagged_elementwise.py)
- [tests/unittest/ops/test_make_jagged.py](tests/unittest/ops/test_make_jagged.py)

</details>



This document describes the jagged tensor operations in AITemplate, which enable working with variable-length sequences efficiently without requiring padding to a fixed length. Jagged tensors are particularly useful for NLP, speech processing, and other domains where inputs naturally have different lengths.

## Introduction to Jagged Tensors

Jagged tensors in AITemplate represent data structures where one or more dimensions have variable sizes across elements. Unlike regular tensors, which require padding shorter sequences to match the longest sequence's length, jagged tensors store only the actual data, making operations more memory-efficient and computationally optimal.

```mermaid
flowchart LR
    subgraph "Regular Tensor (with padding)"
        direction TB
        A1["[5, 2, 3, 4]"] 
        A2["[1, 3, 0, 0]"]
        A3["[9, 8, 7, 0]"]
    end

    subgraph "Jagged Tensor (compact)"
        direction TB
        B1["[5, 2, 3, 4]"] 
        B2["[1, 3]"]
        B3["[9, 8, 7]"]
    end
```

Sources: [python/aitemplate/compiler/base.py], [python/aitemplate/compiler/ops/common/view_ops.py]

## Jagged Tensor Representation

Jagged tensors in AITemplate are represented using a special `JaggedIntVar` as their first dimension, which encodes both the batch dimension and jagged dimensions. The actual data is stored compactly in a regular tensor.

```mermaid
classDiagram
    class IntVar {
        +name: str
        +values: List[int]
        +symbolic_value
    }
    
    class JaggedIntVar {
        +_attrs["batch_dim"]: IntVar
        +_attrs["jagged_dims"]: List[JaggedDim]
        +offsets_var_name(): str
        +offsets_struct_type(): str
        +offsets_type(): str
        +get_max_dense_shape(): List[IntVar]
    }
    
    class JaggedDim {
        +_attrs["min_value"]: IntVar|IntImm
        +_attrs["max_value"]: IntVar|IntImm
        +_attrs["offsets"]: Tensor
        +min_value()
        +max_value()
        +offsets()
    }
    
    IntVar <|-- JaggedIntVar
    JaggedIntVar --> JaggedDim : contains
```

The key components are:
- **batch_dim**: Represents the batch size (number of sequences)
- **jagged_dims**: List of `JaggedDim` objects representing variable-length dimensions
- **Offsets tensors**: Rank-1 tensors that mark where each sequence begins and ends

Sources: [python/aitemplate/compiler/base.py], [python/aitemplate/compiler/ops/common/view_ops.py:629-775]

### Offsets Representation

Offsets are crucial for jagged tensor operations. For a single jagged dimension, an offsets tensor has shape `[batch_size + 1]`, where:

```
offsets[i] = starting index for the i-th batch item
offsets[i+1] = ending index (exclusive) for the i-th batch item
```

For multiple jagged dimensions, each dimension has its own offsets tensor, forming a hierarchical structure.

```mermaid
flowchart TD
    subgraph "Offsets Example"
        direction LR
        O["Offsets: [0, 3, 5, 8]"]
        B0["Batch[0]"] --- S0["Sequence length = 3"]
        B1["Batch[1]"] --- S1["Sequence length = 2"]
        B2["Batch[2]"] --- S2["Sequence length = 3"]
    end
    
    subgraph "Storage Layout"
        direction TB
        D["Dense data: [Element0, Element1, ..., Element7]"]
        I0["Batch[0]: Elements[0:3]"]
        I1["Batch[1]: Elements[3:5]"]
        I2["Batch[2]: Elements[5:8]"]
    end
    
    O --> D
```

Sources: [python/aitemplate/backend/cuda/view_ops/make_jagged.py:41-190], [python/aitemplate/testing/jagged_utils.py:25-53]

## Creating Jagged Tensors

Jagged tensors are created using the `make_jagged` operation, which is the only supported way to create a jagged tensor in AITemplate.

```mermaid
flowchart LR
    Source["Source Tensor\n[total_length, D1, ..., Dm]"] --> MakeJagged
    Offsets["Offset Tensors\n[List of rank-1 tensors]"] --> MakeJagged
    BatchDim["Batch Dimension\n(IntVar)"] --> MakeJagged
    JaggedDims["Jagged Dimensions\n(List[JaggedDim])"] --> MakeJagged
    
    MakeJagged["make_jagged\nOperation"] --> JaggedTensor["Jagged Tensor\n[JaggedIntVar, D1, ..., Dm]"]
    
    style MakeJagged fill:#f9f,stroke:#333,stroke-width:2px
```

The `make_jagged` operation takes:
1. A source tensor containing the data with shape `[total_length, ...]`
2. A list of offset tensors that define the jagged structure
3. Configuration including the batch dimension and jagged dimensions metadata

The resulting jagged tensor is a view of the original source tensor, with the first dimension replaced by a `JaggedIntVar`.

Sources: [python/aitemplate/compiler/ops/common/view_ops.py:629-775], [tests/unittest/ops/test_make_jagged.py:78-94]

### Example

```python
# Create a jagged tensor with a single jagged dimension
batch_dim = IntVar(values=[1, 128], name="batch_size")
jagged_dim = JaggedDim(min_value=0, max_value=10)

source = Tensor(
    shape=[IntVar(values=[1, 1024]), IntImm(value=128)],
    dtype="float16",
    is_input=True
)

offsets = Tensor(
    shape=[IntVar(values=[1, 129])],  # [batch_size + 1]
    dtype="int32",
    is_input=True
)

jagged_tensor = ops.make_jagged(
    batch_dim=batch_dim,
    jagged_dims=[jagged_dim]
)(source, [offsets])
```

Sources: [tests/unittest/ops/test_make_jagged.py:67-82]

## Operations on Jagged Tensors

AITemplate supports various operations on jagged tensors:

### 1. Elementwise Operations

Jagged tensors support elementwise operations like addition, multiplication, etc. These operations handle the jagged nature of the tensors automatically.

```mermaid
flowchart LR
    subgraph "Supported Configurations"
        direction TB
        JD["Jagged + Dense"] --> E
        JJ["Jagged + Jagged"] --> E
    end
    
    E["Elementwise\nOperations"] --> R["Result\n(Jagged Tensor)"]
```

AITemplate's backend includes special handling for elementwise operations when jagged tensors are involved. The implementation handles two major indexing scenarios:

1. **Dense Index Space**: Maps a dense index to a jagged index
2. **Jagged Index Space**: Maps a jagged index to a dense index (using binary search)

Sources: [python/aitemplate/backend/common/elementwise_common.py:81-119, 120-166], [tests/unittest/ops/test_jagged_elementwise.py:34-138]

### Jagged + Dense Elementwise Operations

When performing operations between jagged and dense tensors, the dense tensor's shape must be broadcastable to the maximum shape the jagged tensor could take.

Example of adding a jagged tensor and a dense tensor:

```python
# Create a jagged tensor (as shown earlier)
jagged_tensor = ops.make_jagged(
    batch_dim=batch_dim,
    jagged_dims=[jagged_dim]
)(source, [offsets])

# Create a dense tensor with compatible dimensions
dense_tensor = Tensor(
    shape=[batch_dim, IntImm(value=10), IntImm(value=128)],
    dtype="float16",
    is_input=True
)

# Perform elementwise addition
result = ops.elementwise(FuncEnum.ADD)(jagged_tensor, dense_tensor)
```

The resulting tensor is also a jagged tensor with the same structure as the input jagged tensor.

Sources: [tests/unittest/ops/test_jagged_elementwise.py:35-138]

### Jagged + Jagged Elementwise Operations

Elementwise operations can also be performed between two jagged tensors with the same jagged structure:

```python
# Create two jagged tensors
jagged_tensor1 = ops.make_jagged(
    batch_dim=batch_dim,
    jagged_dims=[jagged_dim]
)(source1, [offsets])

jagged_tensor2 = ops.make_jagged(
    batch_dim=batch_dim,
    jagged_dims=[jagged_dim]
)(source2, [offsets])

# Perform elementwise addition
result = ops.elementwise(FuncEnum.ADD)(jagged_tensor1, jagged_tensor2)
```

Sources: [tests/unittest/ops/test_jagged_elementwise.py:254-369]

### 2. Specialized Matrix Operations

AITemplate provides a specialized operation for efficient batched vector-matrix multiplication with jagged matrices:

#### batched_dense_vec_jagged_2d_mul

This operation multiplies a batch of dense vectors against a batch of jagged matrices:

```mermaid
flowchart LR
    V["Dense Vectors\n[B, H, N]"] --> M
    J["Jagged Matrices\n[JaggedIntVar, H, D]"] --> M
    M["batched_dense_vec_jagged_2d_mul"] --> R["Result\n[B, H, D]"]
```

This operation is useful for efficiently implementing attention mechanisms and similar computations with variable sequence lengths.

Sources: [python/aitemplate/compiler/ops/gemm_special/batched_dense_vec_jagged_2d_mul.py:29-116], [python/aitemplate/backend/cuda/gemm_special/batched_dense_vec_jagged_2d_mul.py:29-116]

Example:

```python
# Create a dense tensor of vectors
vectors = Tensor(
    shape=[batch_dim, IntImm(H), IntImm(N)],
    dtype="float16",
    is_input=True
)

# Create a jagged tensor of matrices
matrices = ops.make_jagged(
    batch_dim=batch_dim,
    jagged_dims=[JaggedDim(min_value=0, max_value=N)]
)(source, [offsets])

# Multiply vectors and matrices
result = ops.batched_dense_vec_jagged_2d_mul()(vectors, matrices)
```

Sources: [tests/unittest/ops/test_batched_dense_vec_jagged_2d_mul.py:46-114]

## Internal Implementation Details

### Mixed Jagged/Dense Indexing

For elementwise operations involving both jagged and dense tensors, AITemplate implements specialized indexing logic to handle the mapping between jagged and dense tensor indices.

```mermaid
flowchart LR
    subgraph "Indexing Strategies"
        direction TB
        DS["Dense Space Indexing"] --> D2J["dense_idx → jagged_idx"]
        JS["Jagged Space Indexing"] --> J2D["jagged_idx → dense_idx"]
    end
    
    DS --> JDE["Jagged/Dense\nElementwise Operations"]
    JS --> JDE
```

The choice between dense space indexing and jagged space indexing can be configured and impacts performance for different workloads.

Sources: [python/aitemplate/backend/common/elementwise_common.py:742-780, 81-119, 120-166]

### Offset Validation

The `make_jagged` operation includes validation to ensure offsets are valid:

1. Checks that offsets start with 0
2. Verifies that offsets are monotonically increasing
3. Validates that sequence lengths are within the min/max bounds of the jagged dimensions
4. Ensures the last offset value matches the total length dimension

This validation happens at runtime for each execution of a model with jagged tensors.

Sources: [python/aitemplate/backend/cuda/view_ops/make_jagged.py:50-137]

### Optimization: Deduplication of make_jagged Operations

AITemplate includes an optimization that deduplicates `make_jagged` operations. If multiple operations attempt to create jagged tensors with the same structure from the same source tensors, they will be merged into a single operation.

```mermaid
flowchart TD
    S1["Source1"] --> MJ1["make_jagged"]
    S2["Source2"] --> MJ2["make_jagged"]
    S3["Source3"] --> MJ3["make_jagged"]
    S4["Source4"] --> MJ4["make_jagged"]
    
    MJ1 --> J1["Jagged1"]
    MJ2 --> J2["Jagged2"]
    MJ3 --> J3["Jagged3"]
    MJ4 --> J4["Jagged4"]
    
    S1 --> MJO["Optimized\nmake_jagged"]
    S2 --> MJO
    S3 --> MJO
    S4 --> MJO
    
    MJO --> J1O["Jagged1"]
    MJO --> J2O["Jagged2"]
    MJO --> J3O["Jagged3"]
    MJO --> J4O["Jagged4"]
    
    style MJO fill:#f9f,stroke:#333,stroke-width:2px
```

This optimization reduces memory usage and computational overhead by creating the jagged tensor views only once.

Sources: [tests/unittest/ops/test_make_jagged.py:342-494]

## Performance Considerations

When working with jagged tensors, consider the following:

1. **Load Factor**: The ratio of actual elements to the maximum size has a significant impact on performance benefits
2. **Indexing Strategy**: For mixed jagged/dense operations, the choice between jagged space and dense space indexing affects performance
3. **Number of Jagged Dimensions**: More jagged dimensions increase the complexity of index calculations

Sources: [tests/unittest/ops/test_jagged_elementwise.py:431-535]

## Summary

Jagged tensor operations in AITemplate provide an efficient way to handle variable-length sequences without the overhead of padding. Key components include:

1. **JaggedIntVar**: Special dimension type representing batched variable-length sequences
2. **make_jagged**: Operation to create jagged tensor views
3. **Elementwise operations**: Support for operations between jagged tensors and dense tensors
4. **Specialized matrix operations**: Efficient implementation of common operations like vector-matrix multiplication

These operations enable more efficient implementations of models handling variable-length sequences like transformers, RNNs, and attention mechanisms.

Sources: [python/aitemplate/compiler/ops/common/view_ops.py:629-775], [python/aitemplate/backend/common/elementwise_common.py], [python/aitemplate/compiler/ops/gemm_special/batched_dense_vec_jagged_2d_mul.py]

---

# Page: Attention and Transformer Blocks

# Attention and Transformer Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/aitemplate/backend/cuda/pool2d/max_pool2d.py](python/aitemplate/backend/cuda/pool2d/max_pool2d.py)
- [python/aitemplate/frontend/nn/batch_norm.py](python/aitemplate/frontend/nn/batch_norm.py)
- [python/aitemplate/frontend/nn/conv3d.py](python/aitemplate/frontend/nn/conv3d.py)
- [python/aitemplate/frontend/nn/multiscale_attention.py](python/aitemplate/frontend/nn/multiscale_attention.py)
- [tests/unittest/ops/test_batch_norm.py](tests/unittest/ops/test_batch_norm.py)

</details>



This document describes the implementation of attention mechanisms and transformer blocks in AITemplate, focusing on the `MultiScaleAttention` and `MultiScaleBlock` classes. These components are critical for implementing efficient transformer-based architectures, particularly for vision models like MViT (Multiscale Vision Transformers).

## Overview

AITemplate provides specialized implementations of attention mechanisms that support multiscale processing, which is particularly useful for vision transformers where feature maps at different scales need to be processed efficiently. The attention mechanisms in AITemplate focus on optimizing memory usage and computational efficiency while maintaining model accuracy.

```mermaid
flowchart TD
    subgraph "Attention Architecture"
        Input["Input Tensor"] --> Norm1["Normalization"]
        Norm1 --> MSA["MultiScaleAttention"]
        MSA --> Drop1["DropPath"]
        Drop1 --> Add1["+ Residual"]
        Input --> Pool["Pool Skip Connection"] --> Add1
        Add1 --> Norm2["Normalization"]
        Norm2 --> MLP["MLP Block"]
        MLP --> Drop2["DropPath"]
        Add1 --> ProjectionOpt["Optional Projection"] --> Add2["+ Residual"]
        Drop2 --> Add2
        Add2 --> Output["Output Tensor"]
    end
```

Sources: [python/aitemplate/frontend/nn/multiscale_attention.py:581-753]()

## MultiScaleAttention

The `MultiScaleAttention` class implements a flexible attention mechanism that optionally supports pooling either before or after QKV projections. This allows models to process inputs at multiple spatial scales, which is particularly important for vision transformers that need to capture both local and global features.

### Architecture

```mermaid
flowchart TD
    Input["Input Tensor"] --> QKV{"QKV Projection Mode"}
    QKV -->|"pool_first=True"| Pool1["Pool Input"]
    QKV -->|"pool_first=False"| QKVProj["QKV Projection"]
    
    Pool1 --> QKVProj2["QKV Projection"]
    QKVProj --> PoolQKV["Pool Q, K, V"]
    
    QKVProj2 --> ATT1["Attention Operation"]
    PoolQKV --> ATT2["Attention Operation"]
    
    ATT1 --> ResPool{"residual_pool?"}
    ATT2 --> ResPool
    
    ResPool -->|"True"| AddQ["+ Q"]
    ResPool -->|"False"| Proj["Projection"]
    
    AddQ --> Proj
    Proj --> Output["Output Tensor"]
```

Sources: [python/aitemplate/frontend/nn/multiscale_attention.py:246-578]()

### Key Components

1. **QKV Projection**: The class supports two modes for QKV projection:
   - Combined projection: A single linear layer that projects the input to Q, K, and V
   - Separate projections: Individual linear layers for Q, K, and V

2. **Pooling Mechanisms**: The attention implementation supports different pooling strategies:
   - Convolution-based pooling (learnable)
   - Support for average and max pooling (though not fully implemented yet)
   - Options to apply pooling before or after QKV projection

3. **Attention Computation**: Uses an efficient memory attention implementation (`ops.mem_eff_attention`) to compute the attention scores

### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `dim` | Input feature dimension |
| `num_heads` | Number of attention heads |
| `qkv_bias` | Whether to include bias in QKV projection |
| `kernel_q/kv` | Pooling kernel size for Q and K/V |
| `stride_q/kv` | Pooling stride for Q and K/V |
| `pool_mode` | Pooling mode (`conv`, `avg`, `max`) |
| `pool_first` | Whether to pool before QKV projection |
| `residual_pool` | Whether to use a residual connection for pooled features |

Sources: [python/aitemplate/frontend/nn/multiscale_attention.py:273-341]()

### Forward Pass Flow

The forward pass of the `MultiScaleAttention` follows these steps:

1. Optionally reshape and permute input based on the pooling strategy
2. Apply pooling to Q, K, V tensors using the `_qkv_pool` method
3. Compute attention using the memory-efficient attention operation
4. Apply optional residual connection if `residual_pool` is enabled
5. Apply final projection to produce the output

Sources: [python/aitemplate/frontend/nn/multiscale_attention.py:525-578]()

## MultiScaleBlock

The `MultiScaleBlock` implements a complete transformer block that combines the `MultiScaleAttention` with normalization layers and an MLP layer. It follows the general structure of a transformer block but with added support for multiscale processing.

```mermaid
classDiagram
    class MultiScaleBlock {
        +norm1: LayerNorm/BatchNorm1d
        +attn: MultiScaleAttention
        +drop_path: DropPath
        +norm2: LayerNorm/BatchNorm1d
        +mlp: Mlp
        +proj: Linear/Identity
        +pool_skip: MaxPool3d/None
        +forward(x, t_shape, h_shape, w_shape)
    }
    
    class MultiScaleAttention {
        +q/k/v: Linear
        +qkv: Linear
        +proj: Linear
        +pool_q/k/v: Conv3d
        +forward(x, thw_shape)
    }
    
    class Mlp {
        +fc1: Linear
        +act: GELU
        +fc2: Linear
        +dropout: Dropout
        +forward(x)
    }
    
    MultiScaleBlock --> MultiScaleAttention : contains
    MultiScaleBlock --> Mlp : contains
```

Sources: [python/aitemplate/frontend/nn/multiscale_attention.py:581-753](), [python/aitemplate/frontend/nn/multiscale_attention.py:73-150]()

### Key Components

1. **Normalization Layers**: Support for both `LayerNorm` and `BatchNorm1d` depending on the configuration

2. **Attention Module**: Uses `MultiScaleAttention` for the core attention computation

3. **MLP Block**: Consists of two linear layers with GELU activation in between, following the standard transformer design

4. **Skip Connections**: Uses skip connections around both the attention and MLP blocks, with optional projection when dimensions change

5. **Optional Pooling**: Supports pooling in the skip connection path

### Forward Pass Flow

The forward pass of `MultiScaleBlock` follows these steps:

1. Apply normalization to the input
2. Pass through the attention module
3. Apply skip connection with optional pooling
4. Apply second normalization
5. Pass through the MLP block
6. Apply second skip connection with optional projection
7. Return the output and the new shape

Sources: [python/aitemplate/frontend/nn/multiscale_attention.py:726-753]()

## Supporting Components

### _AttentionPool

The `_AttentionPool` class implements pooling functionality for attention operations. It allows for:

1. Applying a pooling operation to a flattened input
2. Handling classifier tokens separately (when `has_cls_embed` is true)
3. Applying normalization before or after pooling

```mermaid
flowchart LR
    Input["Input Tensor"] --> HasPool{"has_pool?"}
    HasPool -->|"True"| Reshape1["Reshape for Pooling"]
    HasPool -->|"False"| Output["Return Unchanged"]
    
    Reshape1 --> NormBefore{"norm_before_pool?"}
    NormBefore -->|"True"| Norm1["Apply Norm"]
    NormBefore -->|"False"| Pool["Apply Pool"]
    
    Norm1 --> GELU["Apply GELU"] --> Pool
    Pool --> Reshape2["Reshape After Pool"]
    
    Reshape2 --> NormAfter{"has_norm && !norm_before_pool?"}
    NormAfter -->|"True"| Norm2["Apply Norm"]
    NormAfter -->|"False"| Output
    
    Norm2 --> Output
```

Sources: [python/aitemplate/frontend/nn/multiscale_attention.py:152-243]()

### Mlp (Multilayer Perceptron)

The `Mlp` class implements a standard MLP block used in transformer architectures:

1. First linear layer to project from input dimension to hidden dimension
2. Activation function (typically GELU)
3. Optional dropout
4. Second linear layer to project from hidden dimension to output dimension
5. Optional dropout

Sources: [python/aitemplate/frontend/nn/multiscale_attention.py:73-150]()

## Batch Normalization Support

AITemplate provides batch normalization implementations that can be used with the attention components. The framework supports 1D, 2D, and 3D batch normalization through the following classes:
- `BatchNorm1d`
- `BatchNorm2d`
- `BatchNorm3d`

These are used in the `MultiScaleAttention` and `MultiScaleBlock` implementations when normalization is required after pooling operations.

Sources: [python/aitemplate/frontend/nn/batch_norm.py:79-150]()

## Usage Example

The following is a conceptual example of how to use the `MultiScaleBlock` in a transformer model:

```python
# Initialize a MultiScaleBlock
block = MultiScaleBlock(
    dim=256,              # Input dimension
    dim_out=256,          # Output dimension
    num_heads=8,          # Number of attention heads
    seq_len=1024,         # Maximum sequence length
    mlp_ratio=4.0,        # MLP hidden dimension ratio
    qkv_bias=False,       # Whether to include bias in QKV
    kernel_q=(1, 1, 1),   # Pooling kernel for Q
    kernel_kv=(1, 1, 1),  # Pooling kernel for K/V
    stride_q=(1, 1, 1),   # Pooling stride for Q
    stride_kv=(1, 1, 1),  # Pooling stride for K/V
    pool_mode="conv",     # Pooling mode
    has_cls_embed=False,  # Whether input contains class token
)

# Apply the block to an input tensor with shape info
output, new_shape = block(x, t_shape=4, h_shape=14, w_shape=14)
```

## Implementation Notes

1. **Performance Optimizations**:
   - The implementation uses memory-efficient attention operations
   - Pooling is used strategically to reduce computational complexity
   - The implementation supports operation fusion patterns used elsewhere in AITemplate

2. **Limitations**:
   - The current implementation doesn't fully support class tokens (`has_cls_embed=True`) for pooling operations
   - Average and max pooling modes are not fully implemented
   - Dropout is implemented but disabled in practice (requires rate > 0.0)

Sources: [python/aitemplate/frontend/nn/multiscale_attention.py:352-376](), [python/aitemplate/frontend/nn/multiscale_attention.py:139-147]()

---

# Page: Graph Optimizations

# Graph Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/aitemplate/backend/cuda/view_ops/view_ops.py](python/aitemplate/backend/cuda/view_ops/view_ops.py)
- [python/aitemplate/compiler/ops/common/elementwise.py](python/aitemplate/compiler/ops/common/elementwise.py)
- [python/aitemplate/compiler/ops/common/fused_elementwise.py](python/aitemplate/compiler/ops/common/fused_elementwise.py)
- [python/aitemplate/compiler/ops/common/int_elementwise.py](python/aitemplate/compiler/ops/common/int_elementwise.py)
- [python/aitemplate/compiler/ops/groupnorm/groupnorm.py](python/aitemplate/compiler/ops/groupnorm/groupnorm.py)
- [python/aitemplate/compiler/ops/layernorm/group_layernorm.py](python/aitemplate/compiler/ops/layernorm/group_layernorm.py)
- [python/aitemplate/compiler/ops/layernorm/layernorm.py](python/aitemplate/compiler/ops/layernorm/layernorm.py)
- [python/aitemplate/compiler/ops/layernorm/layernorm_sigmoid_mul.py](python/aitemplate/compiler/ops/layernorm/layernorm_sigmoid_mul.py)
- [python/aitemplate/compiler/transform/__init__.py](python/aitemplate/compiler/transform/__init__.py)
- [python/aitemplate/compiler/transform/fuse_expand_bmm.py](python/aitemplate/compiler/transform/fuse_expand_bmm.py)
- [python/aitemplate/compiler/transform/fuse_ops.py](python/aitemplate/compiler/transform/fuse_ops.py)
- [python/aitemplate/compiler/transform/optimize_graph.py](python/aitemplate/compiler/transform/optimize_graph.py)
- [python/aitemplate/compiler/transform/remove_no_ops.py](python/aitemplate/compiler/transform/remove_no_ops.py)
- [python/aitemplate/compiler/transform/transform_permutations.py](python/aitemplate/compiler/transform/transform_permutations.py)
- [tests/unittest/compiler/test_eliminate_permutations.py](tests/unittest/compiler/test_eliminate_permutations.py)
- [tests/unittest/compiler/test_fuse_expand_bmm.py](tests/unittest/compiler/test_fuse_expand_bmm.py)
- [tests/unittest/compiler/test_fuse_ops.py](tests/unittest/compiler/test_fuse_ops.py)
- [tests/unittest/compiler/test_fused_elementwise_singleton.py](tests/unittest/compiler/test_fused_elementwise_singleton.py)
- [tests/unittest/compiler/test_op_common_elementwise.py](tests/unittest/compiler/test_op_common_elementwise.py)
- [tests/unittest/compiler/test_remove_no_op_dynamic_slices.py](tests/unittest/compiler/test_remove_no_op_dynamic_slices.py)
- [tests/unittest/compiler/test_remove_no_op_splits.py](tests/unittest/compiler/test_remove_no_op_splits.py)
- [tests/unittest/ops/test_fused_elementwise.py](tests/unittest/ops/test_fused_elementwise.py)

</details>



Graph optimizations are transformations applied to the AITemplate computational graph to improve performance while preserving correctness. These optimizations occur during the compilation phase after graph conversion from PyTorch and before kernel profiling and code generation. By restructuring operations, removing redundancies, and fusing compatible operations, AITemplate can generate more efficient code for target hardware.

For information about the full compilation pipeline, see [Compilation Pipeline](#2.2). For details on kernel selection and profiling, see [Operation Profiling](#2.2).

```mermaid
flowchart TB
    subgraph "Graph Optimization System"
        direction TB
        AGraph["Input Graph"] --> RemoveNoOps["Remove No-Ops"]
        RemoveNoOps --> FuseOps["Operator Fusion"]
        FuseOps --> |Multiple passes| FuseGroups["Fuse Grouped Operators"]
        FuseGroups --> ElimPermutations["Eliminate Permutations"]
        ElimPermutations --> Padding["Apply Padding"]
        Padding --> SplitLargeOps["Split Large Operations"]
        SplitLargeOps --> TransformPermutes["Transform Permutations"]
        TransformPermutes --> OptGraph["Optimized Graph"]
    end
```

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:71-160](). [python/aitemplate/compiler/transform/remove_no_ops.py:15-31]().

## Optimization Pipeline

AITemplate's optimization pipeline is implemented in the `optimize_graph` function, which applies a sequence of graph transformations. The order of these transformations is carefully designed to maximize optimization opportunities and ensure correctness.

```mermaid
flowchart LR
    InputGraph["Sorted Graph"] --> RemoveNoOps[("remove_elementwise_no_ops")]
    RemoveNoOps --> DedupMakeJagged[("dedup_make_jagged_ops")]
    DedupMakeJagged --> FusePermuteBMM[("fuse_permute_bmm_and_gemm")]
    
    FusePermuteBMM --> FuseBmmPermute[("fuse_bmm_permute")]
    FuseBmmPermute --> FuseExpandBmm[("fuse_expand_bmm")]
    FuseExpandBmm --> TransformOddAlign[("transform_odd_alignment")]
    
    TransformOddAlign --> FuseConv[("fuse_conv_elementwise")]
    FuseConv --> FuseParallelGemms[("fuse_single_source_parallel_gemms")]
    FuseParallelGemms --> FuseMM[("fuse_mm_elementwise")]
    
    FuseMM --> MoveViewOps[("move_view_op_before_concat")]
    MoveViewOps --> MergeViewOps[("merge_view_ops")]
    MergeViewOps --> TransformMemOps[("transform_memory_ops")]
    
    TransformMemOps --> FuseOps[("fuse_ops")]
    FuseOps --> FuseElementwise[("fuse_elementwise")]
    FuseElementwise --> FuseParallel[("fuse_parallel_gemms")]
    
    FuseParallel --> FuseGroup[("fuse_group_ops")]
    FuseGroup --> TransformSpecial[("transform_special_ops")]
    TransformSpecial --> ApplyPadding[("apply_padding")]
    
    ApplyPadding --> SplitLarge[("split_large_ops")]
    SplitLarge --> TransformPermute[("transform_permute_to_reshape")]
    TransformPermute --> EliminatePermute[("eliminate_permutations")]
    
    EliminatePermute --> FuseDuplicateFused[("fuse_duplicate_fused_elementwise")]
    FuseDuplicateFused --> OptimizedGraph["Optimized Graph"]
```

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:103-141](). [python/aitemplate/compiler/transform/__init__.py:15-51]().

The optimization pipeline has two modes:
1. **Full optimization mode**: Applies all optimization passes to maximize performance
2. **Minimal optimization mode**: Applies only essential transformations for correctness, used when debugging or when optimization is not desired

```python
# For minimal optimization, only these passes are applied
if not optimize:
    funcs = [
        process_singleton_elementwise,
        apply_padding,
        split_large_slice_scatter_ops,
        split_large_concat_ops,
        split_large_split_ops,
    ]
```

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:143-152]().

## Removing No-Op Operations

No-op removal is a crucial optimization that identifies and eliminates operations that don't functionally change tensor values. This reduces computational overhead and simplifies the graph.

The `remove_no_ops` function applies several specialized passes to remove different types of no-ops:

```mermaid
flowchart TD
    subgraph "No-Op Removal Passes"
        RemoveID["_remove_id_ops\nRemoves identity operations"]
        RemoveNoOpConcat["_remove_no_op_concats\nRemoves concat ops that don't change tensors"]
        RemoveNoOpSlice["_remove_no_op_dynamic_slices\nRemoves slice ops that return full tensor"]
        RemoveNoOpSplits["_remove_no_op_splits\nRemoves split ops that return single tensor"]
        RemoveNoOpExpands["_remove_no_op_expands\nRemoves expand ops that don't expand anything"]
        FuseExpandElem["_fuse_expand_elementwise\nRemoves expand before elementwise where broadcasting works"]
    end
    
    Input["Input Graph"] --> RemoveID
    RemoveID --> RemoveNoOpConcat
    RemoveNoOpConcat --> RemoveNoOpSlice
    RemoveNoOpSlice --> RemoveNoOpSplits
    RemoveNoOpSplits --> RemoveNoOpExpands
    RemoveNoOpExpands --> FuseExpandElem
    FuseExpandElem --> Output["Optimized Graph"]
```

Sources: [python/aitemplate/compiler/transform/remove_no_ops.py:340-363](). [python/aitemplate/compiler/transform/remove_no_ops.py:354-359]().

### Example No-Op Patterns

The following patterns are examples of operations that can be eliminated:

1. **Identity operations**:
   ```
   Y = Identity(X) → Replace Y with X
   ```

2. **No-op concatenations**:
   ```
   Y = Concat([X]) → Replace Y with X
   Y = Concat([empty, X, empty]) → Replace Y with X
   ```

3. **No-op dynamic slices**:
   ```
   Y = X[:] → Replace Y with X
   ```

4. **No-op split operations**:
   ```
   [Y] = Split(X, split_size=X.shape[dim], dim) → Replace Y with X
   ```

5. **No-op expand operations**:
   ```
   Y = Expand(X, [-1, -1, -1]) → Replace Y with X
   ```

6. **Expand before elementwise**:
   ```
   Y = Add(Expand(X, shape), Z) → Y = Add(X, Z) (If broadcasting handles the shape difference)
   ```

Sources: [python/aitemplate/compiler/transform/remove_no_ops.py:44-339](). [tests/unittest/compiler/test_remove_no_op_dynamic_slices.py:35-153](). [tests/unittest/compiler/test_remove_no_op_splits.py:34-169]().

## Operator Fusion

Operator fusion combines multiple operations into single fused operations that can be executed more efficiently. This reduces memory transfers and increases computational throughput.

### Elementwise Fusion

The `fuse_elementwise` function identifies chains of compatible elementwise operations that can be combined.

```mermaid
flowchart TD
    subgraph "Elementwise Fusion Process"
        FindEl["Find fusable elementwise ops\n(_find_fusable_elementwise_ops)"]
        Partition["Partition by output shape\n(_partition_subgraphs)"]
        Collect["Collect inputs/outputs\n(_collect_info)"]
        CreateFused["Create fused operators\n(_create_fuse_ops)"]
    end
    
    Graph["Input Graph"] --> FindEl
    FindEl --> Partition
    Partition --> Collect
    Collect --> CreateFused
    CreateFused --> FusedGraph["Fused Graph"]
```

Sources: [python/aitemplate/compiler/transform/fuse_ops.py:310-337](). [python/aitemplate/compiler/transform/fuse_ops.py:80-107]().

The fusion algorithm works by:

1. Identifying groups of elementwise operations that can be fused
2. Partitioning operations by output shape to ensure fusion compatibility
3. Determining inputs and outputs for each fused operation
4. Creating new `fused_elementwise` operations

Elementwise operations can be fused when:
- Operations are connected in a chain
- Intermediate tensors are not model outputs
- Intermediate tensors are not used by non-elementwise operations

Sources: [python/aitemplate/compiler/ops/common/fused_elementwise.py:39-126](). [tests/unittest/ops/test_fused_elementwise.py:50-219]().

### Specialized Fusion Patterns

AITemplate implements several specialized fusion patterns for common operation sequences:

```mermaid
flowchart LR
    subgraph "Specialized Fusion Patterns"
        direction TB
        LayerNormSig["layernorm + sigmoid + mul\n→ layernorm_sigmoid_mul"]
        ExpandBMM["expand + bmm\n→ bmm with broadcasting"]
        PermuteBMM["permute + bmm\n→ specialized bmm"]
        ConvElem["conv + elementwise\n→ fused conv"]
        MMElem["matmul + elementwise\n→ fused matmul"]
    end
```

Sources: [python/aitemplate/compiler/transform/fuse_expand_bmm.py:15-126](). [python/aitemplate/compiler/transform/fuse_ops.py:380-445](). [tests/unittest/compiler/test_fuse_expand_bmm.py:17-445]().

### Group Operator Fusion

Some operation patterns involving multiple operations with compatible shapes can be fused into specialized group operations. For example:

- Multiple `layernorm` operations with the same batch dimensions can be fused into a `group_layernorm`
- A `groupnorm + sigmoid + mul` pattern can be fused into a `group_norm_swish`

Sources: [python/aitemplate/compiler/ops/layernorm/group_layernorm.py:29-166](). [python/aitemplate/compiler/ops/layernorm/layernorm_sigmoid_mul.py:18-110](). [tests/unittest/compiler/test_fuse_ops.py:26-91]().

## Permutation Optimizations

Permutation operations (`permute`, `permute021`, etc.) rearrange tensor dimensions but don't change tensor values. AITemplate implements several optimizations to reduce the cost of permutations.

### Permutation Elimination

The `eliminate_permutations` function identifies and removes redundant permutation operations:

```mermaid
flowchart LR
    subgraph "Permutation Elimination"
        P1["Permutation 1\nDims: [0,2,1]"] --> T1["Temporary Tensor"]
        T1 --> P2["Permutation 2\nDims: [0,2,1]"]
        P2 --> T2["Output Tensor"]
    end
    
    subgraph "After Elimination"
        P1_opt["Permutation 1\nDims: [0,2,1]"] --> T2_opt["Output Tensor"]
    end
    
    Original["Original Subgraph"] --> Eliminated["Eliminated Permutations"]
```

When two permutations are applied in sequence and they cancel each other out (the second permutation is the inverse of the first), both permutations can be removed.

Sources: [python/aitemplate/compiler/transform/transform_permutations.py:90-136](). [tests/unittest/compiler/test_eliminate_permutations.py:31-314]().

### Fusing Permutations with Matrix Operations

Operations like `fuse_permute_bmm_and_gemm` and `fuse_bmm_permute` identify patterns where permutations can be fused with matrix multiplication operations to avoid the explicit permutation.

For example, a `permute + bmm` pattern can be transformed into a specialized BMM operation that handles the permutation internally, which can be more efficient.

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:106-107](). [tests/unittest/compiler/test_eliminate_permutations.py:31-314]().

### Transforming Permutations to Reshapes

In some cases, permutation operations can be replaced with reshape operations, which may be more efficient depending on the hardware.

```mermaid
flowchart LR
    subgraph "Permutation Transformation"
        direction TB
        Permute["Permute"] -->|"Eligible patterns"| Reshape["Reshape"]
        Permute -->|"Non-eligible patterns"| RemainsPermute["Remains Permute"]
    end
```

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:135]().

## Memory Operation Transformations

AITemplate applies various transformations to optimize operations that affect memory layout and access patterns.

### View Operation Transformations

Operations like `reshape`, `flatten`, and `squeeze` change tensor shapes without changing the underlying data. AITemplate optimizes these operations by:

1. Moving view operations before concatenation operations when possible
2. Merging multiple consecutive view operations
3. Transforming view operations to more efficient patterns

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:115-116](). [python/aitemplate/backend/cuda/view_ops/view_ops.py:93-198]().

### Padding Optimizations

The `apply_padding` transformation adds padding to tensor dimensions to improve memory access patterns and alignment, which can significantly improve performance on GPUs.

```mermaid
flowchart LR
    subgraph "Padding Transformation"
        direction TB
        UnalignedTensor["Tensor with\nunaligned dimensions"] --> PaddingOp["Apply Padding"]
        PaddingOp --> AlignedTensor["Tensor with\naligned dimensions"]
    end
```

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:127]().

### Splitting Large Operations

Large operations like `concat`, `split`, and `slice_scatter` may exceed hardware limitations. AITemplate splits these operations into smaller ones:

```mermaid
flowchart LR
    subgraph "Operation Splitting"
        direction TB
        LargeOp["Large Operation\n(e.g., concat with many inputs)"] --> Split["Split into smaller operations"]
        Split --> SmallOp1["Small Operation 1"]
        Split --> SmallOp2["Small Operation 2"]
        Split --> SmallOpN["Small Operation N"]
    end
```

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:132-134]().

## Performance Impact

Graph optimizations in AITemplate can significantly improve performance:

1. **Reduced Memory Transfers**: Operator fusion reduces intermediate tensors, decreasing memory bandwidth usage.
2. **Better Hardware Utilization**: Optimizations like padding and alignment improve memory access patterns.
3. **Lower Computational Overhead**: Eliminating no-ops and redundant permutations reduces unnecessary computation.
4. **Specialized Kernels**: Fused operations can use specialized, highly optimized kernels.

For operations that occur in sequence in deep learning models (like elementwise operations in activation functions), fusion can reduce execution time by 2-3x by eliminating memory round-trips.

## Implementation Details

### Optimization Control

The main entry point `optimize_graph` accepts an `optimize` parameter that controls the level of optimization:

```python
def optimize_graph(
    sorted_graph: List[Tensor], workdir: str, optimize=True
) -> List[Tensor]:
```

When `optimize=False`, only essential passes for correctness are applied.

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:71-73]().

### Debugging Support

Graph optimizations include debugging support for analyzing transformation effects:

```python
graph_utils.dump_graph_debug_str_to_file(
    sorted_graph, workdir, f"{i:02}-{func.__name__}"
)
```

This generates debug files showing the graph state after each transformation pass.

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:156-158]().

### Tensor Type Handling

Some optimizations handle different tensor types specially, such as:
- Jagged tensors (tensors with variable-length dimensions)
- Constant tensor values
- Boolean tensors with type promotion

Sources: [python/aitemplate/compiler/ops/common/elementwise.py:33-144](). [tests/unittest/compiler/test_op_common_elementwise.py:43-98]().

---

# Page: Graph Transformation Pipeline

# Graph Transformation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/aitemplate/backend/cuda/view_ops/view_ops.py](python/aitemplate/backend/cuda/view_ops/view_ops.py)
- [python/aitemplate/compiler/transform/__init__.py](python/aitemplate/compiler/transform/__init__.py)
- [python/aitemplate/compiler/transform/fuse_expand_bmm.py](python/aitemplate/compiler/transform/fuse_expand_bmm.py)
- [python/aitemplate/compiler/transform/optimize_graph.py](python/aitemplate/compiler/transform/optimize_graph.py)
- [python/aitemplate/compiler/transform/remove_no_ops.py](python/aitemplate/compiler/transform/remove_no_ops.py)
- [python/aitemplate/compiler/transform/transform_permutations.py](python/aitemplate/compiler/transform/transform_permutations.py)
- [tests/unittest/compiler/test_eliminate_permutations.py](tests/unittest/compiler/test_eliminate_permutations.py)
- [tests/unittest/compiler/test_fuse_expand_bmm.py](tests/unittest/compiler/test_fuse_expand_bmm.py)
- [tests/unittest/compiler/test_remove_no_op_dynamic_slices.py](tests/unittest/compiler/test_remove_no_op_dynamic_slices.py)
- [tests/unittest/compiler/test_remove_no_op_splits.py](tests/unittest/compiler/test_remove_no_op_splits.py)

</details>



The Graph Transformation Pipeline is a critical component in AITemplate's optimization process, responsible for applying a series of transformations to computational graphs to enhance performance. These transformations include operation fusion, removal of unnecessary operations, layout transformations, and memory optimizations. This document explains how the pipeline works, the sequence of transformations, and the rationale behind them.

For information about specific operator fusion techniques, see [Operator Fusion](#6.2). For constant folding, see [Constant Folding](#6.3).

## Overview of the Graph Transformation Pipeline

The Graph Transformation Pipeline takes an AITemplate graph (a topologically sorted list of tensors) and applies various optimizations to improve execution efficiency. This pipeline is typically executed during the compilation phase, before the profiling and code generation stages.

```mermaid
flowchart TD
    subgraph "Graph Transformation Pipeline"
        direction TB
        input["Input Graph"] --> remove_no_ops["Remove No-Ops"]
        remove_no_ops --> fusion_passes["Operation Fusion Passes"]
        fusion_passes --> elim_perm["Eliminate Permutations"]
        elim_perm --> apply_padding["Apply Padding"]
        apply_padding --> split_ops["Split Large Operations"]
        split_ops --> transform_mem["Transform Memory Ops"]
        transform_mem --> output["Optimized Graph"]
    
        subgraph "Fusion Passes"
            fuse_permute_bmm["Fuse Permute & BMM"]
            fuse_bmm_permute["Fuse BMM & Permute"]
            fuse_expand_bmm["Fuse Expand & BMM"]
            fuse_conv_elem["Fuse Conv & Elementwise"]
            fuse_mm_elem["Fuse MM & Elementwise"]
            fuse_elementwise["Fuse Elementwise Ops"]
        end
    end

    input_tensor["Tensor List"] --> input
    output --> optimized["Optimized Tensor List"]
```

Sources: 
- [python/aitemplate/compiler/transform/optimize_graph.py:68-101]()
- [python/aitemplate/compiler/transform/__init__.py:15-51]()

## Pipeline Architecture

The Graph Transformation Pipeline is implemented in the `optimize_graph` function, which takes a sorted graph and applies a sequence of transformations. Each transformation takes the graph as input and returns a modified graph. The transformations are applied in a specific order to ensure dependencies are properly resolved.

```mermaid
classDiagram
    class optimize_graph {
        +List[Tensor] sorted_graph
        +str workdir
        +bool optimize
        +List[Tensor] return
    }
    
    class GraphTransform {
        +List[Tensor] transform(List[Tensor], str)
        +List[Tensor] return
    }
    
    optimize_graph *-- GraphTransform : applies sequence of
    
    GraphTransform <|-- remove_no_ops
    GraphTransform <|-- fuse_permute_bmm_and_gemm
    GraphTransform <|-- fuse_bmm_permute
    GraphTransform <|-- fuse_expand_bmm
    GraphTransform <|-- transform_odd_alignment
    GraphTransform <|-- fuse_conv_elementwise
    GraphTransform <|-- fuse_single_source_parallel_gemms
    GraphTransform <|-- fuse_mm_elementwise
    GraphTransform <|-- fuse_mm_reshape_permute
    GraphTransform <|-- move_view_op_before_concat
    GraphTransform <|-- merge_view_ops
    GraphTransform <|-- transform_memory_ops
    GraphTransform <|-- fuse_ops
    GraphTransform <|-- fuse_elementwise
    GraphTransform <|-- fuse_parallel_gemms
    GraphTransform <|-- fuse_group_ops
    GraphTransform <|-- transform_special_ops
    GraphTransform <|-- apply_padding
    GraphTransform <|-- transform_strided_ops
    GraphTransform <|-- split_large_slice_scatter_ops
    GraphTransform <|-- split_large_concat_ops
    GraphTransform <|-- split_large_split_ops
    GraphTransform <|-- transform_permute_to_reshape
    GraphTransform <|-- eliminate_permutations
    GraphTransform <|-- fuse_duplicate_fused_elementwise
```

Sources:
- [python/aitemplate/compiler/transform/optimize_graph.py:71-160]()

## Transformation Sequence

The Graph Transformation Pipeline applies transformations in a specific sequence. The order is crucial as some transformations may create opportunities for others, while some transformations must be applied before others to ensure correct behavior.

Here's the transformation sequence defined in the `optimize_graph` function:

| # | Transformation | Purpose |
|---|---------------|---------|
| 1 | `remove_elementwise_no_ops` | Remove elementwise operations that have no effect |
| 2 | `dedup_make_jagged_ops` | Deduplicate operations for jagged tensors |
| 3 | `fuse_permute_bmm_and_gemm` | Fuse permutation and BMM/GEMM operations |
| 4 | `fuse_bmm_permute` | Fuse BMM and permutation operations |
| 5 | `fuse_expand_bmm` | Fuse expand and BMM operations |
| 6 | `transform_odd_alignment` | Transform operations with odd alignment |
| 7 | `fuse_conv_elementwise` | Fuse convolution and elementwise operations |
| 8 | `fuse_single_source_parallel_gemms` | Fuse parallel GEMM operations with single source |
| 9 | `fuse_mm_elementwise` | Fuse matrix multiplication and elementwise operations |
| 10 | `fuse_mm_reshape_permute` | Fuse matrix multiplication, reshape, and permute operations |
| 11 | `move_view_op_before_concat` | Move view operations before concatenation |
| 12 | `merge_view_ops` | Merge view operations |
| 13 | `transform_memory_ops` | Transform memory operations |
| 14 | `fuse_ops` | Fuse operations (general) |
| 15 | `fuse_elementwise` | Fuse elementwise operations |
| 16 | `fuse_parallel_gemms` | Fuse parallel GEMM operations |
| 17 | `fuse_group_ops` | Fuse operations into groups |
| 18 | `transform_special_ops` | Transform special operations |
| 19 | `apply_padding` | Apply padding for better hardware utilization |
| 20 | `move_view_op_before_concat` | Move view operations before concatenation (again, for new concats) |
| 21 | `transform_memory_ops` | Transform memory operations (again) |
| 22 | `transform_strided_ops` | Transform strided operations |
| 23 | `split_large_slice_scatter_ops` | Split large slice-scatter operations |
| 24 | `split_large_concat_ops` | Split large concatenation operations |
| 25 | `split_large_split_ops` | Split large split operations |
| 26 | `transform_permute_to_reshape` | Transform permutation to reshape where possible |
| 27 | `transform_memory_ops` | Transform memory operations (again) |
| 28 | `eliminate_permutations` | Eliminate unnecessary permutations |
| 29 | `fuse_duplicate_fused_elementwise` | Fuse duplicate fused elementwise operations |

Sources:
- [python/aitemplate/compiler/transform/optimize_graph.py:103-141]()

## No-Op Elimination

A crucial part of the Graph Transformation Pipeline is the removal of "no-op" operations - operations that perform no actual computation and can be safely eliminated. This is handled by the `remove_no_ops` function, which applies several passes to identify and remove different types of no-ops.

```mermaid
flowchart LR
    input["Input Graph"] --> id["Remove Identity Ops"]
    id --> concat["Remove No-Op Concats"]
    concat --> slices["Remove No-Op Dynamic Slices"]
    slices --> splits["Remove No-Op Splits"]
    splits --> expands["Remove No-Op Expands"]
    expands --> exp_elem["Fuse Expand & Elementwise"]
    exp_elem --> output["Cleaned Graph"]
```

The following no-op types are identified and removed:

1. **Identity Operations**: Operations that simply pass through their input
2. **No-Op Concatenations**: Concatenations of a single tensor or concatenations with empty tensors
3. **No-Op Dynamic Slices**: Slices that select the entire input tensor
4. **No-Op Splits**: Splits that produce a single output identical to the input
5. **No-Op Expands**: Expand operations that don't actually expand any dimensions
6. **Expand before Elementwise**: Expand operations before elementwise operations where broadcasting can handle the expansion

Sources:
- [python/aitemplate/compiler/transform/remove_no_ops.py:15-363]()
- [tests/unittest/compiler/test_remove_no_op_dynamic_slices.py:15-153]()
- [tests/unittest/compiler/test_remove_no_op_splits.py:15-169]()

## Key Transformation: Permutation Elimination

The `eliminate_permutations` transformation identifies and removes redundant permutation operations. This is particularly important because permutations can be expensive, especially on hardware where memory access patterns significantly impact performance.

```mermaid
flowchart TD
    input["Input Graph"] --> find_perm["Find Permutation A"]
    find_perm --> check_dst["Check Destination Ops"]
    check_dst --> next_perm{"Is next op a\npermutation B?"}
    next_perm -- Yes --> check_cancel{"Do A and B cancel out?"}
    next_perm -- No --> continue["Continue to Next Tensor"]
    check_cancel -- Yes --> remove["Remove Both Permutations"]
    check_cancel -- No --> continue
    remove --> continue
    continue --> more{"More tensors?"}
    more -- Yes --> find_perm
    more -- No --> output["Optimized Graph"]
```

The transformation works by identifying pairs of permutation operations that cancel each other out. For instance, if a permutation with dimensions `[0, 2, 1]` is followed by another permutation with dimensions `[0, 2, 1]`, they cancel out and both can be removed.

However, there are cases where permutations should not be eliminated:
- When either permutation is an input or output tensor
- When permutations have reshaped or strided tensor accessors

Sources:
- [python/aitemplate/compiler/transform/transform_permutations.py:15-137]()
- [tests/unittest/compiler/test_eliminate_permutations.py:15-311]()

## Key Transformation: Fuse Expand BMM

The `fuse_expand_bmm` transformation fuses expand operations with batch matrix multiplication (BMM) operations. This is possible because BMM operations inherently support broadcasting, making the explicit expand operation unnecessary.

```mermaid
flowchart LR
    subgraph "Before Fusion"
        direction TB
        t0["Tensor(1, M, N)"] --> expand["Expand(B, M, N)"]
        expand --> bmm["BMM"]
        t1["Tensor(B, N, K)"] --> bmm
        bmm --> output1["Output(B, M, K)"]
    end

    subgraph "After Fusion"
        direction TB
        t0_2["Tensor(1, M, N)"] --> bmm_2["BMM\n(with broadcasting)"]
        t1_2["Tensor(B, N, K)"] --> bmm_2
        bmm_2 --> output2["Output(B, M, K)"]
    end
```

The transformation identifies expand operations that feed into BMM operations and replaces them with a direct connection between the unexpanded tensor and the BMM operation. This reduces memory usage and computation.

Sources:
- [python/aitemplate/compiler/transform/fuse_expand_bmm.py:15-127]()
- [tests/unittest/compiler/test_fuse_expand_bmm.py:15-755]()

## Debugging the Transformation Pipeline

The Graph Transformation Pipeline includes debugging capabilities to help visualize the transformations being applied. After each transformation, a debug string representation of the graph is dumped to a file in the working directory.

```mermaid
flowchart LR
    funcs["Transformation Functions"] --> loop["For each function"]
    loop --> apply["Apply Transformation"]
    apply --> dump["Dump Graph Debug String"]
    dump --> next["Continue to Next Transformation"]
    next --> loop
```

The debug strings are named with a prefix indicating the order of application and the name of the transformation function, for example: `01-fuse_permute_bmm_and_gemm`. This allows developers to track how the graph evolves through the transformation pipeline.

Sources:
- [python/aitemplate/compiler/transform/optimize_graph.py:154-158]()

## Non-Optimized Path

In some cases, full optimization may not be desired. The `optimize_graph` function includes a parameter `optimize` that controls whether to apply the full sequence of transformations or a minimal set required for correctness.

When `optimize` is set to `False`, only the following transformations are applied:

1. `process_singleton_elementwise`: Convert elementwise operations to singleton fused_elementwise operations
2. `apply_padding`: Apply padding (necessary for execution)
3. `split_large_slice_scatter_ops`: Split large slice-scatter operations
4. `split_large_concat_ops`: Split large concatenation operations
5. `split_large_split_ops`: Split large split operations

This reduced set of transformations ensures that the model is executable without applying performance optimizations that might make debugging more difficult.

Sources:
- [python/aitemplate/compiler/transform/optimize_graph.py:143-152]()

## View Operation Transformations

The pipeline includes several transformations related to "view" operations (reshape, flatten, squeeze, unsqueeze). These operations don't affect the underlying data, only how it's interpreted.

Key transformations include:

1. `move_view_op_before_concat`: Move view operations before concatenation for better optimization opportunities
2. `merge_view_ops`: Merge consecutive view operations into a single operation
3. `transform_memory_ops`: Transform memory-related operations like reshape and permutation

View operations in AITemplate are backed by the CUDA backend, which generates code to compute output shapes based on input shapes.

Sources:
- [python/aitemplate/backend/cuda/view_ops/view_ops.py:15-246]()

## Conclusion

The Graph Transformation Pipeline is a powerful mechanism for optimizing AITemplate computational graphs. By applying a carefully ordered sequence of transformations, it eliminates redundant operations, fuses compatible operations, and restructures the graph for better performance on target hardware.

The transformations are organized to exploit hardware capabilities, eliminate inefficiencies, and maximize throughput. The debug facilities make it possible to understand how each transformation affects the graph, aiding in development and troubleshooting.

For complex models, these optimizations can lead to significant performance improvements without requiring manual intervention from the model developer.

---

# Page: Operator Fusion

# Operator Fusion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/aitemplate/backend/cuda/view_ops/view_ops.py](python/aitemplate/backend/cuda/view_ops/view_ops.py)
- [python/aitemplate/compiler/ops/common/elementwise.py](python/aitemplate/compiler/ops/common/elementwise.py)
- [python/aitemplate/compiler/ops/common/fused_elementwise.py](python/aitemplate/compiler/ops/common/fused_elementwise.py)
- [python/aitemplate/compiler/ops/common/int_elementwise.py](python/aitemplate/compiler/ops/common/int_elementwise.py)
- [python/aitemplate/compiler/ops/groupnorm/groupnorm.py](python/aitemplate/compiler/ops/groupnorm/groupnorm.py)
- [python/aitemplate/compiler/ops/layernorm/group_layernorm.py](python/aitemplate/compiler/ops/layernorm/group_layernorm.py)
- [python/aitemplate/compiler/ops/layernorm/layernorm.py](python/aitemplate/compiler/ops/layernorm/layernorm.py)
- [python/aitemplate/compiler/ops/layernorm/layernorm_sigmoid_mul.py](python/aitemplate/compiler/ops/layernorm/layernorm_sigmoid_mul.py)
- [python/aitemplate/compiler/transform/__init__.py](python/aitemplate/compiler/transform/__init__.py)
- [python/aitemplate/compiler/transform/fuse_expand_bmm.py](python/aitemplate/compiler/transform/fuse_expand_bmm.py)
- [python/aitemplate/compiler/transform/fuse_ops.py](python/aitemplate/compiler/transform/fuse_ops.py)
- [python/aitemplate/compiler/transform/optimize_graph.py](python/aitemplate/compiler/transform/optimize_graph.py)
- [python/aitemplate/compiler/transform/remove_no_ops.py](python/aitemplate/compiler/transform/remove_no_ops.py)
- [python/aitemplate/compiler/transform/transform_permutations.py](python/aitemplate/compiler/transform/transform_permutations.py)
- [tests/unittest/compiler/test_eliminate_permutations.py](tests/unittest/compiler/test_eliminate_permutations.py)
- [tests/unittest/compiler/test_fuse_expand_bmm.py](tests/unittest/compiler/test_fuse_expand_bmm.py)
- [tests/unittest/compiler/test_fuse_ops.py](tests/unittest/compiler/test_fuse_ops.py)
- [tests/unittest/compiler/test_fused_elementwise_singleton.py](tests/unittest/compiler/test_fused_elementwise_singleton.py)
- [tests/unittest/compiler/test_op_common_elementwise.py](tests/unittest/compiler/test_op_common_elementwise.py)
- [tests/unittest/compiler/test_remove_no_op_dynamic_slices.py](tests/unittest/compiler/test_remove_no_op_dynamic_slices.py)
- [tests/unittest/compiler/test_remove_no_op_splits.py](tests/unittest/compiler/test_remove_no_op_splits.py)
- [tests/unittest/ops/test_fused_elementwise.py](tests/unittest/ops/test_fused_elementwise.py)

</details>



Operator Fusion is a critical graph optimization technique in AITemplate that combines multiple operations into a single operation to improve inference performance. This transformation reduces memory access overhead, minimizes kernel launch overhead, and enhances cache utilization.

For information about other graph optimizations like constant folding, see [Graph Optimization Pipeline](#6.1) or [No-Op Removal](#6.4).

## Overview of Operator Fusion

AITemplate applies operator fusion as part of its graph optimization pipeline to transform the computational graph into a more efficient form. Fusion identifies operations that can be combined without changing the mathematical output, and merges them to generate streamlined code.

**Fusion in the Optimization Pipeline:**

```mermaid
flowchart LR
    Graph["Input Graph"] --> Clean["Remove No-Ops"]
    Clean --> Fusion["Operator Fusion"]
    Fusion --> MoreOpt["Other Optimizations"]
    MoreOpt --> CodeGen["Code Generation"]

    subgraph "Fusion Types"
        FE["Elementwise\nFusion"]
        FP["Permutation\nElimination"]
        FMM["Matrix Multiplication\nFusion"]
        FLN["Layer Normalization\nFusion"]
    end

    Fusion -.-> FE
    Fusion -.-> FP
    Fusion -.-> FMM
    Fusion -.-> FLN
```

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:71-160](python/aitemplate/compiler/transform/optimize_graph.py:71-160)

## Types of Operator Fusion

AITemplate implements several specialized fusion patterns to address common operation sequences in deep learning models.

### 1. Elementwise Fusion

Elementwise fusion combines multiple elementwise operations (like add, multiply, activation functions) into a single kernel. This is one of the most common and effective fusion patterns.

```mermaid
flowchart LR
    X("Input") --> Add["Add"]
    Y("Constant") --> Add
    Add --> Tanh["Tanh()"]
    Tanh --> Output("Output")
    
    subgraph "After Fusion"
        X2("Input") --> FusedOp["Fused\nAdd+Tanh"]
        Y2("Constant") --> FusedOp
        FusedOp --> Output2("Output")
    end
```

**Example transformation:** 
```
X3 = X1 + X2  
X4 = tanh(X3)
```
becomes a single fused operation.

Sources: [python/aitemplate/compiler/transform/fuse_ops.py:310-337](python/aitemplate/compiler/transform/fuse_ops.py:310-337), [tests/unittest/ops/test_fused_elementwise.py:182-219](tests/unittest/ops/test_fused_elementwise.py:182-219)

### 2. Permutation Elimination

This specific fusion pattern identifies and removes redundant permutation operations, particularly when permutations cancel each other out.

```mermaid
flowchart LR
    X("Input") --> P1["Permute (0,2,1)"]
    P1 --> P2["Permute (0,2,1)"]
    P2 --> Output("Output")
    
    subgraph "After Optimization"
        X2("Input") --> Output2("Output")
    end
```

This optimization recognizes that consecutive permutations with complementary patterns (like permuting to a new arrangement then permuting back) can be removed entirely.

Sources: [python/aitemplate/compiler/transform/transform_permutations.py:90-136](python/aitemplate/compiler/transform/transform_permutations.py:90-136), [tests/unittest/compiler/test_eliminate_permutations.py:32-101](tests/unittest/compiler/test_eliminate_permutations.py:32-101)

### 3. Specialized Fusion Patterns

AITemplate includes various specialized fusion patterns for common deep learning operation sequences:

- **Matrix Multiplication + Elementwise**: Fuses matrix multiplication with subsequent elementwise operations
- **Expand + BMM**: Fuses tensor expansion with batch matrix multiplication
- **Convolution + Elementwise**: Fuses convolution with subsequent elementwise operations
- **Layer Normalization + Sigmoid + Multiply**: Fuses layer normalization with activation and multiplication

```mermaid
flowchart LR
    subgraph "Before Fusion"
        X1("Input") --> LN["LayerNorm"]
        LN --> Sigmoid["Sigmoid"]
        Sigmoid --> Mul["Multiply"]
        X1 --> Mul
        Mul --> Output("Output")
    end
    
    subgraph "After Fusion"
        X2("Input") --> FusedOp["LayerNorm_Sigmoid_Mul"]
        FusedOp --> Output2("Output")
    end
```

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:102-141](python/aitemplate/compiler/transform/optimize_graph.py:102-141), [python/aitemplate/compiler/ops/layernorm/layernorm_sigmoid_mul.py:28-109](python/aitemplate/compiler/ops/layernorm/layernorm_sigmoid_mul.py:28-109)

## Fusion Detection and Implementation

The fusion process in AITemplate involves several key steps:

### Fusion Detection Algorithms

```mermaid
flowchart TB
    Start["Find Fusable Operations"] --> FindFusable["For each operation\nidentify fusable neighbors"]
    FindFusable --> GroupOps["Group operations\nusing disjoint sets"]
    GroupOps --> Partition["Partition subgraphs\nby output shape"]
    Partition --> Create["Create fused operators"]
    
    subgraph "Fusability Criteria"
        Producer["Producer Operation"]
        Consumer["Consumer Operation"]
        Producer -- "Is parent of" --> Consumer
        Producer -- "Same output shape" --> Consumer
        Producer -- "Output not used elsewhere" --> Consumer
    end
```

For elementwise operations, fusion detection works by:

1. Starting with an operation node in the graph
2. Finding other elementwise operations that can be fused with it
3. Ensuring the fusion won't create cycles in the graph
4. Checking that operations have compatible shapes and don't produce outputs needed elsewhere

Sources: [python/aitemplate/compiler/transform/fuse_ops.py:80-140](python/aitemplate/compiler/transform/fuse_ops.py:80-140)

### Creating Fused Operators

Once fusable operation groups are identified, AITemplate:

1. Partitions operations into subgraphs based on output shape
2. Collects inputs and outputs for each subgraph
3. Updates tensor references in the graph
4. Creates new fused operator instances

```mermaid
flowchart TB
    IdentifyGroups["Identify Operation Groups"] --> CollectInfo["Collect Input/Output Information"]
    CollectInfo --> CreateOps["Create Fused Operators"]
    CreateOps --> UpdateGraph["Update Graph References"]
    
    subgraph "Implementation Details"
        Partition["Partition by\noutput shape"]
        IdentifyIO["Identify external inputs\nand outputs"]
        CreateFusedOp["Create fused_elementwise\noperator"]
        UpdateTensors["Update tensor references"]
    end
    
    CollectInfo -.-> Partition
    CollectInfo -.-> IdentifyIO
    CreateOps -.-> CreateFusedOp
    UpdateGraph -.-> UpdateTensors
```

Sources: [python/aitemplate/compiler/transform/fuse_ops.py:235-290](python/aitemplate/compiler/transform/fuse_ops.py:235-290), [python/aitemplate/compiler/ops/common/fused_elementwise.py:39-127](python/aitemplate/compiler/ops/common/fused_elementwise.py:39-127)

## Implementation of Operator Fusion in AITemplate

AITemplate implements operator fusion through a series of transformation passes in the compilation pipeline:

```mermaid
classDiagram
    class OptimizeGraph {
        +optimize_graph(sorted_graph, workdir, optimize)
    }
    
    class FuseOps {
        +fuse_ops(sorted_graph, workdir)
        +fuse_elementwise(sorted_graph, workdir)
        -_find_fusable_elementwise_ops(op)
        -_partition_subgraphs(ops)
        -_get_inputs_outputs(partitioned_ops, all_ops)
        -_create_fuse_ops(info_list)
    }
    
    class FusedElementwise {
        +__init__(elementwise_ops, inputs, outputs)
        +gen_function()
        -_update_inputs_outputs(inputs, outputs)
        -_check_output_shape()
    }
    
    class SpecializedFusions {
        +fuse_expand_bmm(sorted_graph, workdir)
        +fuse_conv_elementwise(sorted_graph, workdir)
        +fuse_mm_elementwise(sorted_graph, workdir)
        +fuse_permute_bmm_and_gemm(sorted_graph, workdir)
    }
    
    OptimizeGraph --> FuseOps : calls
    OptimizeGraph --> SpecializedFusions : calls
    FuseOps --> FusedElementwise : creates
```

Key implementation features:

1. **SimpleDisjointSet**: Used to group operations that can be fused together without creating cycles
2. **FusedElementwiseInfo**: Contains information about partitioned operations, inputs, and outputs
3. **Pattern-Specific Fusion**: Specialized functions detect specific patterns like layernorm+sigmoid+mul

Sources: [python/aitemplate/compiler/transform/__init__.py:15-51](python/aitemplate/compiler/transform/__init__.py:15-51), [python/aitemplate/compiler/transform/fuse_ops.py:142-233](python/aitemplate/compiler/transform/fuse_ops.py:142-233)

## Specialized Fusion Example: Expand + BMM

A concrete example of specialized fusion is the `fuse_expand_bmm` pattern, which optimizes:

```
t0 = tensor([1, M, N])  
x0 = expand(t0, [B, M, N])  
x1 = bmm(x0, t1)
```

into:

```
x1 = bmm(t0, t1)
```

This leverages the batch matrix multiplication's built-in broadcasting capabilities to achieve the same mathematical result with less overhead.

```mermaid
flowchart LR
    T0["t0[1, M, N]"] --> Expand["expand()"]
    Expand --> BMM["bmm()"]
    T1["t1[B, N, K]"] --> BMM
    BMM --> Output["Output[B, M, K]"]
    
    subgraph "After Fusion"
        T0_2["t0[1, M, N]"] --> BMM_2["bmm()"]
        T1_2["t1[B, N, K]"] --> BMM_2
        BMM_2 --> Output_2["Output[B, M, K]"]
    end
```

Sources: [python/aitemplate/compiler/transform/fuse_expand_bmm.py:15-126](python/aitemplate/compiler/transform/fuse_expand_bmm.py:15-126), [tests/unittest/compiler/test_fuse_expand_bmm.py:163-217](tests/unittest/compiler/test_fuse_expand_bmm.py:163-217)

## Performance Benefits

Operator fusion provides several performance advantages:

| Benefit | Description |
|---------|-------------|
| Reduced Memory Traffic | Intermediate results stay in registers or shared memory instead of going to global memory |
| Fewer Kernel Launches | Combining operations reduces the overhead of launching multiple GPU kernels |
| Better Register Usage | Fused kernels can reuse data already in registers |
| Improved Cache Utilization | Better temporal locality of data access patterns |
| Compiler Optimizations | More opportunities for low-level optimizations when operations are combined |

Tests on common models like Stable Diffusion show significant speedups from operator fusion, particularly for element-wise heavy workloads.

Sources: [tests/unittest/ops/test_fused_elementwise.py:220-285](tests/unittest/ops/test_fused_elementwise.py:220-285)

## Limitations and Considerations

Not all operations can be fused. Limitations include:

1. **Output Tensors**: Operations producing output tensors (results needed outside the model) can't be fused
2. **Multiple Consumers**: Operations whose outputs are used by multiple other operations can't be fused unless all consumers are part of the same fusion group
3. **Cycle Prevention**: Fusion must not create cycles in the computational graph
4. **Shape Compatibility**: Operations must have compatible shapes for fusion
5. **Specialized Hardware Support**: Some fusion patterns may only be supported on specific hardware targets

Sources: [python/aitemplate/compiler/transform/fuse_ops.py:80-127](python/aitemplate/compiler/transform/fuse_ops.py:80-127)

## Summary

Operator fusion is a key optimization in AITemplate that significantly improves inference performance by combining multiple operations. The system implements both generic fusion patterns (like elementwise fusion) and specialized patterns for common deep learning operation sequences.

The architecture is flexible, allowing new fusion patterns to be added as they are identified. The fusion process is integrated into the overall graph optimization pipeline that transforms the computational graph before code generation.

---

# Page: Constant Folding

# Constant Folding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/aitemplate/_libinfo.py](python/aitemplate/_libinfo.py)
- [python/aitemplate/backend/codegen.py](python/aitemplate/backend/codegen.py)
- [python/aitemplate/backend/main_templates.py](python/aitemplate/backend/main_templates.py)
- [python/aitemplate/backend/profiler_runner.py](python/aitemplate/backend/profiler_runner.py)
- [python/aitemplate/compiler/base.py](python/aitemplate/compiler/base.py)
- [python/aitemplate/compiler/compiler.py](python/aitemplate/compiler/compiler.py)
- [python/aitemplate/compiler/model.py](python/aitemplate/compiler/model.py)
- [python/aitemplate/compiler/transform/constant_folding.py](python/aitemplate/compiler/transform/constant_folding.py)
- [python/aitemplate/compiler/transform/name_graph.py](python/aitemplate/compiler/transform/name_graph.py)
- [python/aitemplate/compiler/transform/profile.py](python/aitemplate/compiler/transform/profile.py)
- [static/csrc/model_container.cpp](static/csrc/model_container.cpp)
- [static/csrc/model_interface.cpp](static/csrc/model_interface.cpp)
- [static/include/model_container.h](static/include/model_container.h)
- [static/include/model_interface.h](static/include/model_interface.h)
- [tests/unittest/backend/test_model_api.py](tests/unittest/backend/test_model_api.py)
- [tests/unittest/compiler/test_symbolic.py](tests/unittest/compiler/test_symbolic.py)

</details>



Constant folding is an optimization technique in AITemplate that evaluates operations with constant inputs at compile time instead of runtime. This process significantly improves inference performance by pre-computing parts of the computational graph that depend only on constant values (such as weights and fixed parameters).

For information about other graph optimizations in AITemplate, see [Graph Transformation Pipeline](#6.1) and [Operator Fusion](#6.2).

## Overview of Constant Folding

Constant folding identifies subgraphs in the model where all inputs are constants or can be derived from constants. Instead of executing these operations at inference time, AITemplate evaluates them during compilation and replaces them with their results, reducing the computational work during model execution.

```mermaid
flowchart TD
    subgraph "Constant Folding Process"
        A["Original Graph with\nConstant Operations"] --> B["Identify Foldable\nSubgraph"]
        B --> C["Extract Subgraph"]
        C --> D["Compile Constant\nFolder Model"]
        D --> E["Execute Folder\nat Model Initialization"]
        E --> F["Replace Operations\nwith Computed Constants"]
        F --> G["Optimized Graph"]
    end
```

Sources: [python/aitemplate/compiler/transform/constant_folding.py:282-318](python/aitemplate/compiler/transform/constant_folding.py:282-318), [python/aitemplate/compiler/compiler.py:287-297](python/aitemplate/compiler/compiler.py:287-297)

## Identifying Foldable Operations

A tensor or operation is considered "foldable" in AITemplate if:
- It has bound data (a constant value is already known), or
- All of its input tensors are foldable

AITemplate traces dependencies through the graph to find all operations that meet these criteria, creating a complete subgraph that can be evaluated at compile time.

```mermaid
flowchart LR
    subgraph "Foldable vs Non-Foldable"
        A1["Constant\nTensor"] -->|"has data"| B1["✓ Foldable"]
        A2["Input\nTensor"] --> B2["✗ Not Foldable"]
        A3["Op with All\nFoldable Inputs"] --> B3["✓ Foldable"]
        A4["Op with Any\nNon-Foldable Input"] --> B4["✗ Not Foldable"]
    end
```

Sources: [python/aitemplate/compiler/transform/constant_folding.py:125-185](python/aitemplate/compiler/transform/constant_folding.py:125-185)

## Constant Folding Implementation

### Extraction of Foldable Subgraph

The constant folding process begins by identifying which operations in the model can be constant-folded. The implementation uses a topological traversal of the computation graph to find all operations whose inputs are either constants or can be derived from constants.

```mermaid
flowchart TD
    subgraph "Foldable Subgraph Extraction"
        A["Traverse Graph\nTopologically"] --> B["Check Each Tensor"]
        B --> C{"Has Bound\nData?"}
        C -->|"Yes"| D["Mark as Foldable"]
        C -->|"No"| E{"All Inputs\nFoldable?"}
        E -->|"Yes"| D
        E -->|"No"| F["Not Foldable"]
        D --> G["Add to\nFoldable Subgraph"]
    end
```

Sources: [python/aitemplate/compiler/transform/constant_folding.py:125-211](python/aitemplate/compiler/transform/constant_folding.py:125-211)

### Creating the Constant Folder Model

Once foldable operations are identified, AITemplate creates a separate compilation unit called the "ConstantFolder" model. This special model has its own memory planning and code generation process:

1. Extract the foldable subgraph
2. Apply memory planning to the subgraph
3. Generate code for the ConstantFolder model
4. Compile this model alongside the main model

```mermaid
classDiagram
    class ConstantFolder {
        +Create()
        +Run()
        +SetConstant()
        +SetOutput()
    }
    
    class ModelContainer {
        +FoldConstants()
        +bound_constant_name_to_idx_
        +constant_folding_outputs_offsets_
    }
    
    ModelContainer --> ConstantFolder: contains
```

Sources: [python/aitemplate/compiler/transform/constant_folding.py:214-279](python/aitemplate/compiler/transform/constant_folding.py:214-279), [static/csrc/model_container.h:34-112](static/csrc/model_container.h:34-112)

### Execution During Model Initialization

At model initialization time (or when a model container is created), the ConstantFolder model automatically executes to compute all constant values. These values are then stored in a constants buffer that's accessible to the main model.

```mermaid
sequenceDiagram
    participant User
    participant ModelContainer
    participant ConstantFolder
    
    User->>ModelContainer: Create
    ModelContainer->>ConstantFolder: Create
    User->>ModelContainer: SetConstants
    ModelContainer->>ConstantFolder: SetConstant
    User->>ModelContainer: Run
    ModelContainer->>ConstantFolder: FoldConstants
    ConstantFolder->>ModelContainer: Computed Constants
    ModelContainer->>User: Run Model with Folded Constants
```

Sources: [static/csrc/model_container.cpp:80-104](static/csrc/model_container.cpp:80-104), [static/csrc/model_container.cpp:240-248](static/csrc/model_container.cpp:240-248)

## Constant Representation in AITemplate

Constants in AITemplate are represented by tensors with the `data` attribute set. There are several types of constant data representations for different sources:

| Type | Description | Source |
|------|-------------|--------|
| `_HostConstantTensorData` | Constants stored in host memory | Created manually or through constant folding |
| `_TorchConstantTensorData` | Constants from PyTorch tensors | Imported from PyTorch models |
| `_NumpyConstantTensorData` | Constants from NumPy arrays | Imported from NumPy |

Sources: [python/aitemplate/compiler/base.py:630-731](python/aitemplate/compiler/base.py:630-731)

## Compilation Pipeline Integration

Constant folding is integrated into the AITemplate compilation pipeline as a specific pass after profiling and before memory planning. This placement ensures that:

1. Operations are profiled before being folded (so we know their characteristics)
2. Memory planning happens after constant folding (to account for the changed graph structure)

```mermaid
flowchart TD
    subgraph "AITemplate Compilation Pipeline"
        A["Input Graph"] --> B["Bind Constants"]
        B --> C["Remove No-Ops"]
        C --> D["Name Graph"]
        D --> E["Optimize Graph"]
        E --> F["Profile"]
        F --> G["Constant Folding"]
        G --> H["Memory Planning"]
        H --> I["Code Generation"]
        I --> J["Output Model"]
    end
```

Sources: [python/aitemplate/compiler/compiler.py:226-296](python/aitemplate/compiler/compiler.py:226-296)

## Runtime Support for Constant Folding

The AITemplate runtime provides support for constant folding through the ModelContainer class. This class:

1. Owns the ConstantFolder model
2. Manages the constants buffer
3. Provides APIs for setting constants
4. Handles when and how constant folding occurs

```mermaid
flowchart TD
    subgraph "Runtime Constant Folding"
        A["Create Model Container"] --> B["Set Required Constants"]
        B --> C["Run Model (First Time)"]
        C --> D["FoldConstants Called Automatically"]
        D --> E["ConstantFolder Executes"]
        E --> F["Main Model Uses Folded Constants"]
        F --> G["Inference Complete"]
    end
```

Sources: [static/csrc/model_container.cpp:97-128](static/csrc/model_container.cpp:97-128), [static/include/model_container.h:137-152](static/include/model_container.h:137-152)

## Memory Management for Constants

AITemplate carefully manages memory for constants to ensure efficient usage of GPU memory:

1. Bound constants (known at compile time) are stored directly in the constants buffer
2. Constants computed by the ConstantFolder are stored in the same buffer at specific offsets
3. Double buffering support allows for updating constants while a model is running

```mermaid
classDiagram
    class ModelContainerBase {
        +constants_primary_
        +constants_secondary_
        +use_constants_primary_buffer_
        +bound_constant_offsets_
        +constant_folding_outputs_offsets_
    }
    
    class BufferState {
        <<enumeration>>
        CLEAN
        CONSTANTS_UPDATED
        CONSTANTS_FOLDED
    }
    
    ModelContainerBase --> BufferState: tracks
```

Sources: [static/include/model_container.h:33-112](static/include/model_container.h:33-112), [static/csrc/model_container.cpp:436-445](static/csrc/model_container.cpp:436-445)

## Limitations and Skip Mechanisms

Some tensors may need to be excluded from constant folding. AITemplate provides a mechanism to skip constant folding for specific tensors:

1. Tensors marked with `is_input=True` are never folded
2. Tensors can be explicitly marked with `skip_constant_folding=True` to exclude them

This is useful for cases where:
- A tensor's value should remain dynamic at runtime
- The operation is more efficient to execute at runtime than to store the result

Sources: [python/aitemplate/compiler/transform/constant_folding.py:146-148](python/aitemplate/compiler/transform/constant_folding.py:146-148), [python/aitemplate/compiler/base.py:786-804](python/aitemplate/compiler/base.py:786-804)

## Constant Folding API

The ConstantFolder acts as a separate model with its own API to:
1. Set constants required for the folding process
2. Execute the constant folding operations 
3. Provide the folded outputs to the main model

```mermaid
classDiagram
    class ConstantFolder {
        +SetConstant(name, tensor)
        +SetOutput(ptr, output_idx)
        +Run(stream)
    }
    
    class ModelContainer {
        +SetConstant(name, tensor)
        +FoldConstants(stream, sync)
        +FoldConstantsInDoubleBuffer(stream, sync)
        +SwapConstants()
    }
    
    ModelContainer --> ConstantFolder: uses
```

Sources: [static/include/model_interface.h:286-297](static/include/model_interface.h:286-297), [static/csrc/model_container.cpp:568-636](static/csrc/model_container.cpp:568-636)

## Performance Implications

Constant folding provides several performance benefits:

1. **Reduced Computation**: Folded operations don't need to execute during inference
2. **Memory Locality**: Constants can be placed in memory to optimize access patterns
3. **Operation Reduction**: Entire subgraphs can be replaced with simple memory accesses
4. **Further Optimization Opportunities**: After constant folding, more optimization passes like operator fusion may become applicable

Sources: [python/aitemplate/compiler/compiler.py:293-296](python/aitemplate/compiler/compiler.py:293-296)

---

# Page: No-Op Removal

# No-Op Removal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/aitemplate/backend/common/concatenate_common.py](python/aitemplate/backend/common/concatenate_common.py)
- [python/aitemplate/backend/cuda/tensor/concatenate_fast.py](python/aitemplate/backend/cuda/tensor/concatenate_fast.py)
- [python/aitemplate/backend/cuda/view_ops/view_ops.py](python/aitemplate/backend/cuda/view_ops/view_ops.py)
- [python/aitemplate/compiler/ops/tensor/concatenate.py](python/aitemplate/compiler/ops/tensor/concatenate.py)
- [python/aitemplate/compiler/transform/__init__.py](python/aitemplate/compiler/transform/__init__.py)
- [python/aitemplate/compiler/transform/fuse_expand_bmm.py](python/aitemplate/compiler/transform/fuse_expand_bmm.py)
- [python/aitemplate/compiler/transform/optimize_graph.py](python/aitemplate/compiler/transform/optimize_graph.py)
- [python/aitemplate/compiler/transform/remove_no_ops.py](python/aitemplate/compiler/transform/remove_no_ops.py)
- [python/aitemplate/compiler/transform/transform_merge_view_ops.py](python/aitemplate/compiler/transform/transform_merge_view_ops.py)
- [python/aitemplate/compiler/transform/transform_permutations.py](python/aitemplate/compiler/transform/transform_permutations.py)
- [python/aitemplate/utils/shape_utils.py](python/aitemplate/utils/shape_utils.py)
- [tests/unittest/compiler/test_eliminate_permutations.py](tests/unittest/compiler/test_eliminate_permutations.py)
- [tests/unittest/compiler/test_fuse_expand_bmm.py](tests/unittest/compiler/test_fuse_expand_bmm.py)
- [tests/unittest/compiler/test_merge_view_ops.py](tests/unittest/compiler/test_merge_view_ops.py)
- [tests/unittest/compiler/test_remove_no_op_concats.py](tests/unittest/compiler/test_remove_no_op_concats.py)
- [tests/unittest/compiler/test_remove_no_op_dynamic_slices.py](tests/unittest/compiler/test_remove_no_op_dynamic_slices.py)
- [tests/unittest/compiler/test_remove_no_op_splits.py](tests/unittest/compiler/test_remove_no_op_splits.py)
- [tests/unittest/ops/test_concatenate.py](tests/unittest/ops/test_concatenate.py)
- [tests/unittest/ops/test_size_getitem_ops.py](tests/unittest/ops/test_size_getitem_ops.py)

</details>



No-Op Removal is a graph optimization pass in AITemplate that eliminates unnecessary operations from the computational graph without changing the semantics of the program. These operations, if left in the graph, would consume memory and computational resources without contributing to the final output. This page describes the types of no-ops that can be removed and how the No-Op Removal pass works within the AITemplate compilation pipeline.

For information about other graph optimizations, see [Graph Optimizations](#6) and [Graph Transformation Pipeline](#6.1).

## Architecture

No-Op Removal is an early step in the AITemplate compilation pipeline. It's typically run before other optimizations like operator fusion to ensure that unnecessary operations are eliminated first, which can simplify subsequent optimization passes.

```mermaid
flowchart TD
    subgraph "AITemplate Compilation Pipeline"
        A["Input Model Graph"] --> B["Remove No-Ops"]
        B --> C["Dedup Make Jagged Ops"]
        C --> D["Fuse Operations"]
        D --> E["Transform Memory Ops"]
        E --> F["Apply Padding"]
        F --> G["Code Generation"]
        G --> H["Optimized Model"]
    end
```

The No-Op Removal pass examines the computational graph and identifies operations that can be safely removed without affecting the final output. It's designed to be run multiple times throughout the optimization process as other transformations might introduce new no-ops.

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:102-105](
), [python/aitemplate/compiler/transform/remove_no_ops.py:353-363]()

## Types of No-Ops

AITemplate's No-Op Removal pass handles several types of unnecessary operations:

```mermaid
flowchart LR
    A["remove_no_ops"] --> B["_remove_id_ops"]
    A --> C["_remove_no_op_concats"]
    A --> D["_remove_no_op_dynamic_slices"]
    A --> E["_remove_no_op_splits"]
    A --> F["_remove_no_op_expands"]
    A --> G["_fuse_expand_elementwise"]
    
    B --> H["Identity Operations"]
    C --> I["Concatenations with\nsingle input"]
    D --> J["Slices that take\nentire tensor"]
    E --> K["Splits that don't\nactually split"]
    F --> L["Expands that don't\nactually expand"]
    G --> M["Expands before\nelementwise operations"]
```

Sources: [python/aitemplate/compiler/transform/remove_no_ops.py:353-363]()

### Identity Operations

Identity operations simply pass through their input unchanged. They're often remnants from model conversion or leftover from other optimizations. The `_remove_id_ops` function identifies and removes these operations, connecting the input tensor directly to the consumers of the identity operation's output.

```mermaid
flowchart LR
    subgraph "Before Removal"
        A1["Tensor X"] --> B1["Identity Op"] --> C1["Tensor Y"] --> D1["Consumer Op"]
    end
    
    subgraph "After Removal"
        A2["Tensor X"] --> D2["Consumer Op"]
    end
```

Sources: [python/aitemplate/compiler/transform/remove_no_ops.py:44-63]()

### No-Op Concatenations

Concatenation operations that combine tensors along a specified dimension become no-ops in two cases:
1. When there's only a single input tensor
2. When there's only one non-empty input tensor and the rest are empty

In both cases, the concatenation doesn't change the data and can be safely removed.

```mermaid
flowchart LR
    subgraph "Before Removal (Single Input)"
        A1["Tensor X"] --> B1["Concatenate Op"] --> C1["Tensor Y"] --> D1["Consumer Op"]
    end
    
    subgraph "After Removal"
        A2["Tensor X"] --> D2["Consumer Op"]
    end
```

The function also handles cases where some inputs are empty tensors, ensuring that only the non-empty input is preserved.

Sources: [python/aitemplate/compiler/transform/remove_no_ops.py:66-117](), [tests/unittest/compiler/test_remove_no_op_concats.py:52-162]()

### No-Op Dynamic Slices

Slice operations that select the entire input tensor are no-ops. This happens when the start indices are zeros (or None) and the end indices are the tensor dimensions (or None). For example, operations like `x[:]` or `x[0:length, 0:width]` just return the original tensor.

```mermaid
flowchart LR
    subgraph "Before Removal"
        A1["Tensor X"] --> B1["Slice Op\n(entire tensor)"] --> C1["Tensor Y"] --> D1["Consumer Op"]
    end
    
    subgraph "After Removal"
        A2["Tensor X"] --> D2["Consumer Op"]
    end
```

This optimization handles both static and dynamic slicing operations, checking if the slice operation actually extracts a subset of the tensor.

Sources: [python/aitemplate/compiler/transform/remove_no_ops.py:120-155](), [tests/unittest/compiler/test_remove_no_op_dynamic_slices.py:31-153]()

### No-Op Splits

Split operations that don't actually split the tensor into multiple parts are also no-ops. This happens when:
1. The `split_size_or_sections` is equal to the full dimension size
2. The `split_size_or_sections` is a singleton list containing the full dimension size

In these cases, the split operation simply returns the original tensor wrapped in a list, which is unnecessary.

```mermaid
flowchart LR
    subgraph "Before Removal"
        A1["Tensor X"] --> B1["Split Op\n(no actual split)"] --> C1["Tensor Y[0]"] --> D1["Consumer Op"]
    end
    
    subgraph "After Removal"
        A2["Tensor X"] --> D2["Consumer Op"]
    end
```

Sources: [python/aitemplate/compiler/transform/remove_no_ops.py:158-210](), [tests/unittest/compiler/test_remove_no_op_splits.py:29-169]()

### No-Op Expands

Expand operations that don't actually expand any dimensions of the tensor are no-ops. This happens when all dimension values in the expand operation are either -1 (which means "keep as is") or equal to the current dimension size.

```mermaid
flowchart LR
    subgraph "Before Removal"
        A1["Tensor X\n[1, 2, 3]"] --> B1["Expand Op\n([-1, -1, -1])"] --> C1["Tensor Y\n[1, 2, 3]"] --> D1["Consumer Op"]
    end
    
    subgraph "After Removal"
        A2["Tensor X\n[1, 2, 3]"] --> D2["Consumer Op"]
    end
```

The optimization identifies these cases by checking the `dim_types` attribute of the expand operation, which indicates whether each dimension is being expanded or kept as is.

Sources: [python/aitemplate/compiler/transform/remove_no_ops.py:213-255]()

### Fusing Expand with Elementwise

This is a specialized optimization that eliminates expand operations when they appear before elementwise operations. Since elementwise operations have built-in broadcasting capability, the explicit expand is often unnecessary.

```mermaid
flowchart LR
    subgraph "Before Fusion"
        A1["Tensor X\n[1, 2, 3]"] --> B1["Expand Op\n([3, 2, 3])"] --> C1["Elementwise Op\n(with Tensor Y[3, 2, 3])"] --> D1["Result"]
    end
    
    subgraph "After Fusion"
        A2["Tensor X\n[1, 2, 3]"] --> C2["Elementwise Op\n(with Tensor Y[3, 2, 3])"] --> D2["Result"]
    end
```

This optimization identifies cases where broadcasting in elementwise operations can handle the non-expanded tensor directly, making the expand operation redundant.

Sources: [python/aitemplate/compiler/transform/remove_no_ops.py:259-337]()

## Implementation Details

The No-Op Removal pass is implemented as a series of specialized functions, each targeting a specific type of no-op. The main function `remove_no_ops` orchestrates these specialized functions:

```python
def remove_no_ops(sorted_graph: List[Tensor]) -> List[Tensor]:
    """Remove no-ops from the graph.

    Parameters
    ----------
    sorted_graph : List[Tensor]
        Input graph

    Returns
    -------
    List[Tensor]
        Graph after remove no-ops
    """
    passes = [
        _remove_id_ops,
        _remove_no_op_concats,
        _remove_no_op_dynamic_slices,
        _remove_no_op_splits,
        _remove_no_op_expands,
        _fuse_expand_elementwise,
    ]
    for f_pass in passes:
        sorted_graph = f_pass(sorted_graph)
    return sorted_graph
```

The function is executed as part of the optimization pipeline in `optimize_graph`. It's typically the first operation in the pipeline to ensure that unnecessary operations are removed before other optimizations are applied.

Sources: [python/aitemplate/compiler/transform/remove_no_ops.py:340-363](), [python/aitemplate/compiler/transform/optimize_graph.py:102-105]()

### General Approach to Removing No-Ops

Each no-op removal function follows a similar pattern:

1. Iterate through the operations in the sorted graph
2. Identify operations that match the no-op criteria
3. Replace references to the no-op's output with references to its input
4. Remove the no-op and its output tensor from the graph
5. Ensure the graph remains properly connected after the removal

For example, the implementation of `_remove_id_ops` first identifies identity operations, and then for each one, it replaces the identity operation with a direct connection from its input to its outputs, effectively bypassing the identity operation:

```python
def _remove_id_ops(sorted_graph: List[Tensor]) -> List[Tensor]:
    """Remove identity ops."""
    ops = graph_utils.get_sorted_ops(sorted_graph)
    for op in ops:
        if op._attrs["op"] != "identity":
            continue

        inputs = op._attrs["inputs"]
        assert len(inputs) == 1, "identity must only have 1 input"

        outputs = op._attrs["outputs"]
        identity_output = outputs[0]
        assert len(inputs) == 1, "identity must only have 1 output"

        # skip a very special case where id takes an input and produces an output
        if identity_output._attrs["is_output"] and inputs[0]._attrs["is_input"]:
            continue

        transform_utils.remove_single_tensor_op_from_sorted_graph(op)
    return transform_utils.sanitize_sorted_graph(sorted_graph)
```

Sources: [python/aitemplate/compiler/transform/remove_no_ops.py:44-63]()

## Integration with Other Optimizations

The No-Op Removal pass works in conjunction with other optimization passes in AITemplate. It's particularly important for the following reasons:

1. **Simplifies the Graph**: By removing unnecessary operations, it makes the graph simpler and more efficient.
2. **Enables Other Optimizations**: Some optimizations may be more effective on a cleaner graph without no-ops.
3. **Reduces Memory and Computation**: Eliminating no-ops directly reduces memory usage and computational requirements.

The No-Op Removal pass is executed first in the optimization pipeline, followed by other transformations like operator fusion, permutation elimination, and memory operation transformations. This ensures that the simplest optimizations are applied first before more complex ones.

```mermaid
flowchart TD
    A["Input Graph"] --> B["remove_elementwise_no_ops"]
    B --> C["dedup_make_jagged_ops"]
    C --> D["fuse_permute_bmm_and_gemm"]
    D --> E["fuse_bmm_permute"]
    E --> F["fuse_expand_bmm"]
    F --> G["transform_odd_alignment"]
    G --> H["More Transformations..."]
    H --> I["Optimized Graph"]
```

Sources: [python/aitemplate/compiler/transform/optimize_graph.py:102-141]()

## Practical Benefits

The No-Op Removal pass provides several practical benefits for AI model deployment:

1. **Reduced Model Size**: Removing unnecessary operations can significantly reduce the size of the compiled model.
2. **Improved Inference Performance**: Less operations means faster inference time.
3. **Lower Memory Footprint**: Fewer operations and intermediate tensors means less memory usage during inference.
4. **Cleaner Generated Code**: The generated code is cleaner and easier to understand without no-ops.

For large models with many operations, the No-Op Removal pass can make a substantial difference in both model size and inference performance.

## Special Considerations

When working with AITemplate and the No-Op Removal pass, there are a few important considerations:

1. **Model Outputs**: No-ops that produce model outputs won't be removed, even if they're redundant. This ensures that the expected output tensors are still available.
2. **Manual Optimization**: If you're manually constructing an AITemplate graph, try to avoid introducing no-ops in the first place for more efficient compilation.
3. **Post-Optimization Validation**: Always validate that your model produces the correct outputs after optimization, as optimization passes can sometimes reveal bugs in the model implementation.

## Summary

The No-Op Removal pass is a fundamental optimization in AITemplate that eliminates unnecessary operations from the computational graph. By removing identity operations, no-op concatenations, no-op slices, no-op splits, and no-op expands, it helps create a more efficient and streamlined graph for inference. This optimization is applied early in the compilation pipeline to ensure that subsequent optimizations work on a clean and efficient graph.

Sources: [python/aitemplate/compiler/transform/remove_no_ops.py:15-31](), [python/aitemplate/compiler/transform/optimize_graph.py:102-105]()

---

# Page: Applications and Examples

# Applications and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/05_stable_diffusion/scripts/compile.py](examples/05_stable_diffusion/scripts/compile.py)
- [examples/05_stable_diffusion/scripts/demo.py](examples/05_stable_diffusion/scripts/demo.py)
- [examples/05_stable_diffusion/scripts/demo_img2img.py](examples/05_stable_diffusion/scripts/demo_img2img.py)
- [examples/05_stable_diffusion/scripts/download_pipeline.py](examples/05_stable_diffusion/scripts/download_pipeline.py)
- [examples/05_stable_diffusion/src/benchmark.py](examples/05_stable_diffusion/src/benchmark.py)
- [examples/05_stable_diffusion/src/compile_lib/compile_clip.py](examples/05_stable_diffusion/src/compile_lib/compile_clip.py)
- [examples/05_stable_diffusion/src/compile_lib/compile_unet.py](examples/05_stable_diffusion/src/compile_lib/compile_unet.py)
- [examples/05_stable_diffusion/src/compile_lib/compile_vae.py](examples/05_stable_diffusion/src/compile_lib/compile_vae.py)
- [examples/05_stable_diffusion/src/compile_lib/util.py](examples/05_stable_diffusion/src/compile_lib/util.py)
- [examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py](examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py)
- [examples/05_stable_diffusion/src/pipeline_stable_diffusion_img2img_ait.py](examples/05_stable_diffusion/src/pipeline_stable_diffusion_img2img_ait.py)
- [python/aitemplate/testing/test_utils.py](python/aitemplate/testing/test_utils.py)
- [tests/unittest/ops/test_conv3d_profiler_cache.py](tests/unittest/ops/test_conv3d_profiler_cache.py)
- [tests/unittest/ops/test_conv_profiler_cache.py](tests/unittest/ops/test_conv_profiler_cache.py)
- [tests/unittest/ops/test_gemm_profiler_cache.py](tests/unittest/ops/test_gemm_profiler_cache.py)

</details>



This page documents the practical applications of AITemplate and provides examples of how to use the framework effectively. It covers ready-to-use examples, benchmarking tools, and testing utilities. For information about the core architecture and components of AITemplate, see [Core Architecture](#2).

## Stable Diffusion Optimization

AITemplate provides a comprehensive example of optimizing Stable Diffusion for inference. This serves as both a practical application and a demonstration of AITemplate's capabilities with complex AI models.

### Overview

The Stable Diffusion example demonstrates how to convert and optimize a complete diffusion model pipeline from PyTorch to AITemplate for significantly faster inference.

```mermaid
flowchart TD
    subgraph "AITemplate Stable Diffusion Pipeline"
        SD_PyTorch["PyTorch Stable Diffusion"] --> Download["Download Pipeline"]
        Download --> Compile["Compile Components"]
        
        subgraph "Component Compilation"
            Compile --> CompileClip["Compile CLIP Text Encoder"]
            Compile --> CompileUNet["Compile UNet"]
            Compile --> CompileVAE["Compile VAE"]
        end
        
        CompileClip --> Runtime["Optimized Runtime"]
        CompileUNet --> Runtime
        CompileVAE --> Runtime
        
        Runtime --> InferenceAPIs["Inference APIs"]
        InferenceAPIs --> TextToImage["Text-to-Image"]
        InferenceAPIs --> ImageToImage["Image-to-Image"]
    end
    
    subgraph "Performance Benchmarking"
        Runtime --> Benchmark["Benchmark Utilities"]
        Benchmark --> ComponentBenchmark["Component-wise Benchmarking"]
        Benchmark --> E2EBenchmark["End-to-End Benchmarking"]
    end
```

Sources: [examples/05_stable_diffusion/scripts/download_pipeline.py](), [examples/05_stable_diffusion/scripts/compile.py](), [examples/05_stable_diffusion/src/benchmark.py]()

### Implementation Components

The Stable Diffusion example consists of three main components, each compiled separately and then integrated into a unified pipeline:

1. **CLIP Text Encoder**: Processes text prompts into embeddings that guide image generation
2. **UNet Denoiser**: The core component that performs the iterative denoising process
3. **VAE (Variational Autoencoder)**: Decodes latent representations into final images

These components are compiled from PyTorch models into optimized AITemplate runtime modules.

```mermaid
classDiagram
    class StableDiffusionAITPipeline {
        +vae
        +text_encoder
        +tokenizer
        +unet
        +scheduler
        +clip_ait_exe
        +unet_ait_exe
        +vae_ait_exe
        +init_ait_module()
        +unet_inference()
        +clip_inference()
        +vae_inference()
        +__call__()
    }
    
    class Compilation {
        +compile_clip()
        +compile_unet()
        +compile_vae()
    }
    
    class ModelImplementation {
        +CLIPTextTransformer
        +UNet2DConditionModel
        +AutoencoderKL
    }
    
    StableDiffusionAITPipeline --> Compilation : uses
    Compilation --> ModelImplementation : compiles
```

Sources: [examples/05_stable_diffusion/src/compile_lib/compile_clip.py](), [examples/05_stable_diffusion/src/compile_lib/compile_unet.py](), [examples/05_stable_diffusion/src/compile_lib/compile_vae.py]()

### Compilation Process

The compilation process converts each component from PyTorch to AITemplate:

1. **Download the model weights**:
   ```
   python scripts/download_pipeline.py --model-name "stabilityai/stable-diffusion-2-1-base"
   ```

2. **Compile the components**:
   ```
   python scripts/compile.py --local-dir "./tmp/diffusers-pipeline/stabilityai/stable-diffusion-v2"
   ```

This compilation transforms the PyTorch operators into optimized CUDA/ROCm kernels based on the target hardware.

The compilation flow for each component follows a similar pattern:
1. Mapping PyTorch model parameters to AITemplate
2. Creating AITemplate tensor representations
3. Constructing the computation graph
4. Compiling with optimizations for the target hardware

Sources: [examples/05_stable_diffusion/scripts/compile.py:30-96]()

### Inference Pipeline

AITemplate provides two versions of the Stable Diffusion pipeline:

1. **Text-to-Image Pipeline**: Generates images from text prompts
   ```
   python scripts/demo.py --prompt "A vision of paradise, Unreal Engine" --width 512 --height 512
   ```

2. **Image-to-Image Pipeline**: Transforms existing images based on a text prompt
   ```
   python scripts/demo_img2img.py --prompt "A fantasy landscape, trending on artstation"
   ```

The workflow for inference is:
1. Encode text prompt with compiled CLIP module
2. Initialize random latents or encode input image to latent space
3. Iteratively denoise using compiled UNet module
4. Decode final latents to image using compiled VAE module

Sources: [examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py:71-423](), [examples/05_stable_diffusion/src/pipeline_stable_diffusion_img2img_ait.py:52-408]()

### Implementation Details

The pipeline implementation pattern shows how AITemplate modules integrate with PyTorch:

```python
# Initialize AITemplate modules
self.clip_ait_exe = self.init_ait_module(model_name="CLIPTextModel", workdir=workdir)
self.unet_ait_exe = self.init_ait_module(model_name="UNet2DConditionModel", workdir=workdir)
self.vae_ait_exe = self.init_ait_module(model_name="AutoencoderKL", workdir=workdir)
```

Each module is run using a similar pattern:
1. Convert PyTorch tensors to AITemplate expected format (typically with permuted dimensions)
2. Execute the AITemplate module
3. Convert results back to the PyTorch expected format

This approach allows the AITemplate-optimized components to seamlessly integrate with the PyTorch ecosystem.

Sources: [examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py:101-170]()

## Testing and Benchmarking Utilities

AITemplate provides comprehensive utilities for testing and benchmarking models, enabling quick verification and performance assessment.

### Benchmarking Tools

AITemplate includes utilities for benchmarking both individual components and complete pipelines.

```mermaid
flowchart LR
    subgraph "Benchmarking System"
        PT[/"PyTorch Model"/] --> PTProfiler["benchmark_torch_function()"]
        AIT[/"AITemplate Model"/] --> AITProfiler["benchmark_with_tensors()"]
        
        PTProfiler --> Compare["Performance Comparison"]
        AITProfiler --> Compare
        
        subgraph "Components Benchmarking"
            CompBench["Component Benchmarks"]
            CompBench --> BenchUNet["benchmark_unet()"]
            CompBench --> BenchClip["benchmark_clip()"]
            CompBench --> BenchVAE["benchmark_vae()"]
        end
        
        subgraph "E2E Benchmarking"
            E2EBench["Pipeline Benchmarks"]
        end
    end
```

Sources: [examples/05_stable_diffusion/src/benchmark.py](), [python/aitemplate/testing/test_utils.py:308-364]()

The benchmarking utilities support:

1. **Component-wise benchmarking**: Measure performance of individual AITemplate modules
   ```python
   # Benchmark CLIP example
   benchmark_clip(pipe.text_encoder, batch_size=batch_size, benchmark_pt=True)
   ```

2. **End-to-end benchmarking**: Measure complete pipeline performance
   ```python
   # E2E benchmarking of Stable Diffusion
   t = benchmark_torch_function(10, pipe, prompt, height=height, width=width)
   ```

3. **Comparative benchmarking**: Compare AITemplate vs. PyTorch performance

Sources: [examples/05_stable_diffusion/src/benchmark.py:48-261](), [examples/05_stable_diffusion/scripts/demo.py:38-60]()

### Profiler Caching System

AITemplate implements a profiler caching system to accelerate compilation by reusing profiling results from previous runs.

```mermaid
flowchart TB
    subgraph "Profiler Caching System"
        CompileStart["Start Compilation"] --> CacheCheck{"Check Cache"}
        CacheCheck -->|"Cache Miss"| RunProfiler["Run Profilers"]
        CacheCheck -->|"Cache Hit"| LoadCache["Load from Cache"]
        
        RunProfiler --> StoreCache["Store in Cache"]
        StoreCache --> Continue["Continue Compilation"]
        LoadCache --> Continue
        
        subgraph "Cache Types"
            CacheTypes["Operation-specific Caches"]
            CacheTypes --> GemmCache["GEMM Cache"]
            CacheTypes --> ConvCache["Conv2D Cache"]
            CacheTypes --> Conv3DCache["Conv3D Cache"]
        end
    end
```

Sources: [tests/unittest/ops/test_gemm_profiler_cache.py](), [tests/unittest/ops/test_conv_profiler_cache.py](), [tests/unittest/ops/test_conv3d_profiler_cache.py]()

The profiler cache accelerates compilation by:
1. Storing profiling results in a database
2. Checking if identical operations were profiled previously
3. Reusing profiling results when possible
4. Supporting versioning to handle cache invalidation

This system significantly reduces compilation time for repeated operations and models.

Sources: [tests/unittest/ops/test_gemm_profiler_cache.py:89-111](), [tests/unittest/ops/test_conv_profiler_cache.py:89-111]()

### Testing Utilities

AITemplate provides utilities for creating test tensors, verifying model results, and benchmarking transformed models.

```mermaid
flowchart LR
    subgraph "Testing Utilities"
        TensorUtils["Tensor Generation"]
        TensorUtils --> RandomTensor["get_random_torch_tensor()"]
        TensorUtils --> EmptyTensor["get_torch_empty_tensor()"]
        TensorUtils --> ZerosTensor["get_torch_zeros_tensor()"]
        
        VerifyUtils["Verification Utilities"]
        VerifyUtils --> HasOp["has_op()"]
        VerifyUtils --> GraphHasOp["graph_has_op()"]
        VerifyUtils --> CountOps["count_ops()"]
        
        BenchUtils["Benchmark Utilities"]
        BenchUtils --> BenchmarkModule["benchmark_module()"]
    end
```

Sources: [python/aitemplate/testing/test_utils.py:184-247](), [python/aitemplate/testing/test_utils.py:308-364]()

Key utilities include:

1. **Tensor generation**: Functions to create tensors with various patterns
   ```python
   input_tensor = get_random_torch_tensor(shape=[1, 3, 224, 224], dtype="float16")
   ```

2. **Graph verification**: Utilities to inspect compiled graphs
   ```python
   has_fused_ops = graph_has_op(graph, "fused_elementwise")
   ```

3. **Benchmarking helpers**: Functions to benchmark and compare models
   ```python
   benchmark_module("resnet50", inputs, outputs, pt_model, ait_model, iters=100)
   ```

These utilities streamline testing and benchmarking during AITemplate development and usage.

Sources: [python/aitemplate/testing/test_utils.py:184-247](), [python/aitemplate/testing/test_utils.py:207-216]()

## Example Applications

Beyond Stable Diffusion, AITemplate can optimize a variety of deep learning models:

| Model Type | Description | Key Features |
|------------|-------------|--------------|
| Vision Models | CNN architectures like ResNet, EfficientNet | Optimized convolutions, fusion patterns |
| Transformers | Attention-based models like BERT, ViT | Optimized attention kernels, fused operations |
| Generative Models | Diffusion models, VAEs, GANs | Complex pipeline optimization |
| Custom Models | Domain-specific architectures | Support for specialized operations |

### Integration Patterns

AITemplate supports several integration patterns:

1. **Complete model replacement**: Replace PyTorch model entirely with AITemplate
2. **Hybrid execution**: Run performance-critical parts in AITemplate, rest in PyTorch
3. **Component optimization**: Optimize specific components like attention blocks

These patterns allow flexible integration based on application requirements and bottlenecks.

## Getting Started with Examples

To start using AITemplate with the provided examples:

1. **Clone the repository**:
   ```
   git clone https://github.com/facebookincubator/AITemplate.git
   cd AITemplate
   ```

2. **Install dependencies**:
   ```
   pip install -e .
   ```

3. **Run the Stable Diffusion example**:
   ```
   cd examples/05_stable_diffusion
   python scripts/download_pipeline.py
   python scripts/compile.py
   python scripts/demo.py --prompt "Your prompt here"
   ```

By exploring these examples, you can learn how to apply AITemplate to your own models and workloads for significant performance improvements.

---

# Page: Stable Diffusion Optimization

# Stable Diffusion Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/05_stable_diffusion/scripts/compile.py](examples/05_stable_diffusion/scripts/compile.py)
- [examples/05_stable_diffusion/scripts/demo.py](examples/05_stable_diffusion/scripts/demo.py)
- [examples/05_stable_diffusion/scripts/demo_img2img.py](examples/05_stable_diffusion/scripts/demo_img2img.py)
- [examples/05_stable_diffusion/scripts/download_pipeline.py](examples/05_stable_diffusion/scripts/download_pipeline.py)
- [examples/05_stable_diffusion/src/benchmark.py](examples/05_stable_diffusion/src/benchmark.py)
- [examples/05_stable_diffusion/src/compile_lib/compile_clip.py](examples/05_stable_diffusion/src/compile_lib/compile_clip.py)
- [examples/05_stable_diffusion/src/compile_lib/compile_unet.py](examples/05_stable_diffusion/src/compile_lib/compile_unet.py)
- [examples/05_stable_diffusion/src/compile_lib/compile_vae.py](examples/05_stable_diffusion/src/compile_lib/compile_vae.py)
- [examples/05_stable_diffusion/src/compile_lib/util.py](examples/05_stable_diffusion/src/compile_lib/util.py)
- [examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py](examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py)
- [examples/05_stable_diffusion/src/pipeline_stable_diffusion_img2img_ait.py](examples/05_stable_diffusion/src/pipeline_stable_diffusion_img2img_ait.py)

</details>



This document explains how AITemplate optimizes Stable Diffusion models for faster inference. It covers the compilation process of Stable Diffusion components, integration with the AITemplate backend, and specific optimizations applied to achieve high-performance text-to-image generation. For general information about graph optimizations in AITemplate, see [Graph Optimizations](#6) and [Operator Fusion](#6.2).

## 1. Stable Diffusion Architecture in AITemplate

Stable Diffusion is a text-to-image diffusion model that consists of three main neural network components, all of which are optimized with AITemplate:

```mermaid
flowchart TD
    subgraph "Stable Diffusion Pipeline"
        TextInput["Text Prompt"]
        InitLatent["Initial Latent Noise"]
        Image["Output Image"]
        
        TextInput --> CLIPTokenizer
        CLIPTokenizer --> CLIPTextModel
        CLIPTextModel --> TextEmbeddings["Text Embeddings"]
        
        InitLatent --> DiffusionLoop
        TextEmbeddings --> DiffusionLoop
        
        DiffusionLoop --> RefinedLatent["Refined Latent"]
        RefinedLatent --> VAEDecoder
        VAEDecoder --> Image
        
        subgraph "Denoising Loop"
            DiffusionLoop["For each timestep t"]
            UNet["UNet Prediction"]
            NoiseRemoval["Scheduler Step"]
            
            DiffusionLoop --> UNet
            UNet --> NoiseRemoval
            NoiseRemoval --"Feedback"--> DiffusionLoop
        end
    end
```

Sources: [examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py:100-109](), [examples/05_stable_diffusion/scripts/compile.py:64-95]()

### 1.1 Key Components

Each of the three neural networks in Stable Diffusion is compiled separately with AITemplate:

1. **CLIP Text Encoder**: Processes text prompts into embeddings that guide the image generation
2. **UNet Conditional Model**: The core diffusion network that iteratively refines latent representations
3. **VAE Decoder**: Converts the final latent representation into an RGB image

```mermaid
classDiagram
    class StableDiffusionAITPipeline {
        +vae: AutoencoderKL
        +text_encoder: CLIPTextModel
        +tokenizer: CLIPTokenizer
        +unet: UNet2DConditionModel
        +scheduler: SchedulerMixin
        +clip_ait_exe: AITemplateModel
        +unet_ait_exe: AITemplateModel
        +vae_ait_exe: AITemplateModel
        +clip_inference()
        +unet_inference()
        +vae_inference()
        +__call__()
    }
    
    class AITemplateModel {
        +run_with_tensors()
        +get_output_name_to_index_map()
        +get_output_maximum_shape()
    }
    
    StableDiffusionAITPipeline --> AITemplateModel
```

Sources: [examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py:44-423](), [examples/05_stable_diffusion/scripts/compile.py:42-96]()

## 2. Compilation Process

The compilation converts PyTorch models to optimized AITemplate models:

```mermaid
flowchart TB
    subgraph "Compilation Pipeline"
        direction TB
        PT["PyTorch Models"]
        AIT["AITemplate Models"]
        
        PT --> ModelAnalysis["Model Analysis"]
        ModelAnalysis --> ParamMapping["Parameter Mapping"]
        ParamMapping --> AITModeling["AITemplate Modeling"]
        AITModeling --> GraphOpt["Graph Optimization"]
        GraphOpt --> CodeGen["Code Generation"]
        CodeGen --> Compilation["Backend Compilation"]
        Compilation --> AIT
    end
    
    subgraph "Compiled Components"
        CLIP["CLIPTextModel"]
        UNet["UNet2DConditionModel"]
        VAE["AutoencoderKL"]
    end
    
    AIT --> CLIP
    AIT --> UNet
    AIT --> VAE
```

Sources: [examples/05_stable_diffusion/scripts/compile.py:42-96](), [examples/05_stable_diffusion/src/compile_lib/compile_clip.py:44-87](), [examples/05_stable_diffusion/src/compile_lib/compile_unet.py:51-99](), [examples/05_stable_diffusion/src/compile_lib/compile_vae.py:119-184]()

### 2.1 Model Download and Preparation

Before compilation, the Stable Diffusion model needs to be downloaded from Hugging Face:

```mermaid
flowchart LR
    Start["Start"] --> Download["Download SD Model"]
    Download --> Prepare["Prepare Pipeline Files"]
    Prepare --> Compile["Compile Components"]
    Compile --> Done["Done"]
```

Sources: [examples/05_stable_diffusion/scripts/download_pipeline.py:15-48](), [examples/05_stable_diffusion/scripts/compile.py:32-43]()

### 2.2 CLIP Text Encoder Compilation

The CLIP Text Encoder processes text prompts into embedding vectors:

```mermaid
flowchart TD
    subgraph "CLIP Compilation"
        direction TB
        PT_CLIP["PyTorch CLIP Model"]
        PT_CLIP --> MapParams["Map Parameters"]
        MapParams --> AIT_CLIP["AITemplate CLIP Model"]
        
        Input1["Input Tokens"] --> AIT_CLIP
        Input2["Position IDs"] --> AIT_CLIP
        AIT_CLIP --> TextEmbeddings["Text Embeddings"]
        
        MapParams --> ParamDict["Parameters Dictionary"]
    end
```

Sources: [examples/05_stable_diffusion/src/compile_lib/compile_clip.py:24-42](), [examples/05_stable_diffusion/src/compile_lib/compile_clip.py:45-87](), [examples/05_stable_diffusion/scripts/compile.py:64-75]()

The parameter mapping function reorganizes PyTorch parameter names to match AITemplate's expected format:

```python
# Example parameter mapping for CLIP
def map_clip_params(pt_mod):
    params_ait = {}
    pt_params = dict(pt_mod.named_parameters())
    for key, arr in pt_params.items():
        name = key.replace("text_model.", "")
        ait_name = name.replace(".", "_")
        if name.endswith("out_proj.weight"):
            ait_name = ait_name.replace("out_proj", "proj")
        # ... [other mappings]
        params_ait[ait_name] = arr
    return params_ait
```

Sources: [examples/05_stable_diffusion/src/compile_lib/compile_clip.py:24-42]()

### 2.3 UNet Conditional Model Compilation

The UNet model is the most compute-intensive component in Stable Diffusion:

```mermaid
flowchart TD
    subgraph "UNet Compilation"
        direction TB
        PT_UNet["PyTorch UNet Model"]
        PT_UNet --> MapParams["Map Parameters"]
        MapParams --> AIT_UNet["AITemplate UNet Model"]
        
        Input1["Latent Input"] --> AIT_UNet
        Input2["Timestep"] --> AIT_UNet
        Input3["Text Embeddings"] --> AIT_UNet
        AIT_UNet --> NoisePrediction["Noise Prediction"]
        
        MapParams --> ParamDict["Parameters Dictionary"]
    end
```

Sources: [examples/05_stable_diffusion/src/compile_lib/compile_unet.py:27-48](), [examples/05_stable_diffusion/src/compile_lib/compile_unet.py:51-99](), [examples/05_stable_diffusion/scripts/compile.py:76-87]()

Special handling is required for UNet parameters, including tensor shape transformation and parameter splitting:

```python
# Example parameter mapping for UNet
def map_unet_params(pt_mod, dim):
    pt_params = dict(pt_mod.named_parameters())
    params_ait = {}
    for key, arr in pt_params.items():
        if len(arr.shape) == 4:
            # Reshape convolution weights for more efficient memory access
            arr = arr.permute((0, 2, 3, 1)).contiguous()
        elif key.endswith("ff.net.0.proj.weight"):
            # Split fused parameters for compatibility with AITemplate
            w1, w2 = arr.chunk(2, dim=0)
            params_ait[key.replace(".", "_")] = w1
            params_ait[key.replace(".", "_").replace("proj", "gate")] = w2
            continue
        # ... [other mappings]
        params_ait[key.replace(".", "_")] = arr
    return params_ait
```

Sources: [examples/05_stable_diffusion/src/compile_lib/compile_unet.py:27-48]()

### 2.4 VAE Decoder Compilation

The VAE decoder converts the final latent representation to an RGB image:

```mermaid
flowchart TD
    subgraph "VAE Compilation"
        direction TB
        PT_VAE["PyTorch VAE Model"]
        PT_VAE --> MapParams["Map Parameters"]
        MapParams --> AIT_VAE["AITemplate VAE Model"]
        
        Input["Latent Input"] --> AIT_VAE
        AIT_VAE --> DecodedImage["Decoded Image"]
        
        MapParams --> ParamDict["Parameters Dictionary"]
    end
```

Sources: [examples/05_stable_diffusion/src/compile_lib/compile_vae.py:29-116](), [examples/05_stable_diffusion/src/compile_lib/compile_vae.py:119-184](), [examples/05_stable_diffusion/scripts/compile.py:88-96]()

## 3. Optimized Inference Pipeline

The optimized pipeline replaces PyTorch modules with AITemplate modules:

```mermaid
flowchart TB
    subgraph "Stable Diffusion AIT Pipeline"
        direction TB
        UserPrompt["User Prompt"] --> Tokenize["Tokenize Text"]
        Tokenize --> AIT_CLIP["AIT CLIP Inference"]
        AIT_CLIP --> TextEmbeddings["Text Embeddings"]
        
        InitNoise["Initial Noise"] --> DenoisingLoop
        TextEmbeddings --> DenoisingLoop
        
        subgraph "Denoising Loop"
            DenoisingLoop["For each timestep"]
            AIT_UNet["AIT UNet Inference"]
            SchedulerStep["Scheduler Step"]
            
            DenoisingLoop --> AIT_UNet
            AIT_UNet --> SchedulerStep
            SchedulerStep --"Feedback"--> DenoisingLoop
        end
        
        DenoisingLoop --> FinalLatent["Final Latent"]
        FinalLatent --> AIT_VAE["AIT VAE Inference"]
        AIT_VAE --> OutputImage["Output Image"]
    end
```

Sources: [examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py:44-423]()

### 3.1 Pipeline Integration

The `StableDiffusionAITPipeline` class inherits from the Hugging Face `StableDiffusionPipeline` but replaces the PyTorch modules with AITemplate modules:

| Component | Original (PyTorch) | Optimized (AITemplate) |
|-----------|-------------------|------------------------|
| CLIP | PyTorch execution | AITemplate module execution |
| UNet | PyTorch execution | AITemplate module execution |
| VAE | PyTorch execution | AITemplate module execution |
| Tokenizer | Hugging Face Tokenizer | Hugging Face Tokenizer (unchanged) |
| Scheduler | Hugging Face Scheduler | Hugging Face Scheduler (unchanged) |

Sources: [examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py:44-170]()

### 3.2 CLIP Inference

The optimized CLIP inference function prepares inputs, runs the AITemplate module, and returns text embeddings:

```mermaid
flowchart LR
    subgraph "CLIP Inference"
        Tokens["Input Tokens"] --> InputPrep["Input Preparation"]
        InputPrep --> AITModule["AIT CLIP Module"]
        AITModule --> Embeddings["Text Embeddings"]
    end
```

Sources: [examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py:142-157]()

### 3.3 UNet Inference

The UNet inference function handles the most compute-intensive part of Stable Diffusion:

```mermaid
flowchart LR
    subgraph "UNet Inference"
        Latents["Latent Input"] --> InputPrep["Input Preparation"]
        Timesteps["Timesteps"] --> InputPrep
        Embeddings["Text Embeddings"] --> InputPrep
        InputPrep --> AITModule["AIT UNet Module"]
        AITModule --> NoisePred["Noise Prediction"]
    end
```

Sources: [examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py:121-140]()

### 3.4 VAE Inference

The VAE decoder converts the final latent representation to an RGB image:

```mermaid
flowchart LR
    subgraph "VAE Inference"
        Latents["Latent Input"] --> InputPrep["Input Preparation"]
        InputPrep --> AITModule["AIT VAE Module"]
        AITModule --> Image["Decoded Image"]
    end
```

Sources: [examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py:159-170]()

## 4. Memory Layout Optimization

AITemplate applies memory layout transformations to optimize data movement between computation steps:

1. **Tensor Permutation**: Convolution tensors are permuted from NCHW (PyTorch) to NHWC format for better memory access patterns in GPU kernels
2. **Contiguous Memory**: Tensors are made contiguous to avoid unnecessary copies during kernel execution

```python
# Example of memory layout transformation for UNet inference
latent_model_input.permute((0, 2, 3, 1)).contiguous().cuda().half()
```

Sources: [examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py:125-129](), [examples/05_stable_diffusion/src/compile_lib/compile_unet.py:31-33]()

## 5. Performance and Benchmarking

AITemplate provides benchmarking utilities to measure the performance of each component and the entire pipeline:

```mermaid
flowchart TD
    subgraph "Benchmarking System"
        direction LR
        Model["SD Models"]
        Model --> CLIPBench["CLIP Benchmark"]
        Model --> UNetBench["UNet Benchmark"]
        Model --> VAEBench["VAE Benchmark"]
        Model --> E2EBench["End-to-End Benchmark"]
        
        CLIPBench --> Results["Performance Results"]
        UNetBench --> Results
        VAEBench --> Results
        E2EBench --> Results
    end
```

Sources: [examples/05_stable_diffusion/src/benchmark.py:48-311](), [examples/05_stable_diffusion/scripts/demo.py:29-66]()

### 5.1 Individual Component Benchmarks

Each component (CLIP, UNet, VAE) can be benchmarked separately to identify performance bottlenecks:

```python
# Example benchmark call for UNet
benchmark_unet(
    pipe.unet,
    batch_size=batch_size * 2,
    benchmark_pt=benchmark_pt,
    verify=verify,
    hidden_dim=pipe.text_encoder.config.hidden_size,
)
```

Sources: [examples/05_stable_diffusion/src/benchmark.py:48-121](), [examples/05_stable_diffusion/src/benchmark.py:293-299]()

### 5.2 End-to-End Pipeline Benchmark

The entire pipeline can be benchmarked to measure the overall performance:

```python
# End-to-end benchmark
t = benchmark_torch_function(10, pipe, prompt, height=height, width=width)
print(f"sd e2e: width={width}, height={height}, batchsize={batch}, latency={t} ms")
```

Sources: [examples/05_stable_diffusion/scripts/demo.py:55-60]()

## 6. Image-to-Image Variant

AITemplate also optimizes Stable Diffusion image-to-image generation:

```mermaid
flowchart LR
    subgraph "Image-to-Image Pipeline"
        InitImage["Initial Image"] --> VAEEncode["VAE Encode"]
        VAEEncode --> InitLatent["Initial Latent"]
        UserPrompt["User Prompt"] --> CLIP["AIT CLIP"]
        CLIP --> TextEmbed["Text Embeddings"]
        
        InitLatent --> DenoisingLoop["Denoising Loop"]
        TextEmbed --> DenoisingLoop
        DenoisingLoop --> FinalLatent["Final Latent"]
        FinalLatent --> VAEDecode["AIT VAE Decode"]
        VAEDecode --> OutputImage["Output Image"]
    end
```

Sources: [examples/05_stable_diffusion/src/pipeline_stable_diffusion_img2img_ait.py:52-409](), [examples/05_stable_diffusion/scripts/demo_img2img.py:44-66]()

## 7. Usage

### 7.1 Compilation Steps

To use AITemplate for Stable Diffusion, follow these steps:

1. Download the model:
   ```bash
   python scripts/download_pipeline.py
   ```

2. Compile the model components:
   ```bash
   python scripts/compile.py --width 512 --height 512 --batch-size 1
   ```

3. Run the demo:
   ```bash
   python scripts/demo.py --prompt "Your prompt here"
   ```

Sources: [examples/05_stable_diffusion/scripts/download_pipeline.py:38-44](), [examples/05_stable_diffusion/scripts/compile.py:42-96](), [examples/05_stable_diffusion/scripts/demo.py:43-62]()

### 7.2 Custom Pipeline Usage

After compilation, use the optimized pipeline in your code:

```python
from src.pipeline_stable_diffusion_ait import StableDiffusionAITPipeline

pipe = StableDiffusionAITPipeline.from_pretrained(
    "path/to/model",
    revision="fp16",
    torch_dtype=torch.float16,
).to("cuda")

with torch.autocast("cuda"):
    images = pipe("A vision of paradise", height=512, width=512).images
```

Sources: [examples/05_stable_diffusion/scripts/demo.py:43-62]()

## 8. Conclusion

AITemplate significantly accelerates Stable Diffusion inference by:

1. Compiling each component (CLIP, UNet, VAE) into optimized GPU kernels
2. Optimizing memory layouts for efficient data movement
3. Using AITemplate's graph optimization capabilities to fuse operations
4. Providing a drop-in replacement for the Hugging Face Diffusers pipeline

These optimizations result in faster inference while maintaining image quality, enabling more responsive text-to-image generation applications.

Sources: [examples/05_stable_diffusion/src/pipeline_stable_diffusion_ait.py:44-423](), [examples/05_stable_diffusion/scripts/compile.py:42-96]()

---

# Page: Testing and Profiling

# Testing and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/aitemplate/testing/test_utils.py](python/aitemplate/testing/test_utils.py)
- [tests/unittest/ops/test_conv3d_profiler_cache.py](tests/unittest/ops/test_conv3d_profiler_cache.py)
- [tests/unittest/ops/test_conv_profiler_cache.py](tests/unittest/ops/test_conv_profiler_cache.py)
- [tests/unittest/ops/test_gemm_profiler_cache.py](tests/unittest/ops/test_gemm_profiler_cache.py)

</details>



This document details the testing utilities and profiling methodologies in AITemplate (AIT). It covers how to test AIT models, benchmark performance, and leverage the profiling subsystem that selects optimal kernel implementations for operations during compilation.

## Overview of Testing and Profiling in AITemplate

AITemplate provides robust facilities for testing model correctness and benchmarking performance. Additionally, it includes a sophisticated profiling system that automatically selects the most efficient implementations for operations during the compilation process.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        TestUtils["Test Utilities"]
        EnvSetup["Environment Setup"]
        TensorGen["Tensor Generation"]
        Validation["Output Validation"]
        Benchmarking["Benchmarking"]
    end

    subgraph "Profiling System"
        ProfilePass["Profiling Pass"]
        KernelProfiling["Kernel Implementation Profiling"]
        CacheDB["Profiler Cache Database"]
        OptimalSelection["Optimal Kernel Selection"]
    end

    TestUtils --> EnvSetup
    TestUtils --> TensorGen
    TestUtils --> Validation
    TestUtils --> Benchmarking
    
    ProfilePass --> KernelProfiling
    KernelProfiling --> OptimalSelection
    KernelProfiling <--> CacheDB
    
    TensorGen --> KernelProfiling
    OptimalSelection --> Validation
```

Sources: [python/aitemplate/testing/test_utils.py:15-122]()

## Testing Utilities

AITemplate provides a collection of utilities to facilitate testing of models and operators. These utilities help in creating test tensors, validating outputs, and filtering tests based on hardware compatibility.

### Test Environment Detection

The framework automatically detects the target hardware environment and filters tests to run only those compatible with the current hardware.

```mermaid
flowchart LR
    TargetDetection["detect_target()"] --> EnvironmentDetection["_get_test_env()"]
    EnvironmentDetection --> TestFilter["filter_test_cases_by_test_env()"]
    
    subgraph "Test Environments"
        CUDA_LESS_THAN_SM80["CUDA < SM80"]
        CUDA_SM80["CUDA SM80"]
        CUDA_SM90["CUDA SM90"]
        ROCM["ROCM"]
    end
    
    TestFilter --> CUDA_LESS_THAN_SM80
    TestFilter --> CUDA_SM80
    TestFilter --> CUDA_SM90
    TestFilter --> ROCM
```

Sources: [python/aitemplate/testing/test_utils.py:38-158]()

### Tensor Generation Utilities

AITemplate provides functions to generate test tensors with different properties:

| Function | Description |
|----------|-------------|
| `get_random_torch_tensor` | Creates a random tensor with specified shape and data type |
| `get_torch_empty_tensor` | Creates an uninitialized tensor |
| `get_torch_zeros_tensor` | Creates a tensor filled with zeros |
| `get_torch_full_tensor` | Creates a tensor filled with a specified value |
| `gen_input_tensor` | Creates an AITemplate input tensor |

Sources: [python/aitemplate/testing/test_utils.py:181-237]()

### Graph Analysis Utilities

Several utilities help analyze compiled computational graphs:

| Function | Description |
|----------|-------------|
| `has_op` | Checks if a specific operator exists in a list of operators |
| `graph_has_op` | Checks if a specific operator exists in a graph |
| `count_ops` | Counts occurrences of a specific operator |
| `get_src_op` | Gets the source operator of a tensor |
| `get_src_op_name` | Gets the name of the source operator |

Sources: [python/aitemplate/testing/test_utils.py:207-252]()

## Benchmarking

AITemplate provides utilities to benchmark both AITemplate models and PyTorch modules, allowing for performance comparisons.

### Benchmarking AITemplate vs. PyTorch

The `benchmark_module` function benchmarks an AITemplate module against a PyTorch module with the same inputs:

```mermaid
flowchart LR
    Inputs["Input tensors"] --> PtModel["PyTorch Model"]
    Inputs --> AitModel["AITemplate Model"]
    
    PtModel --> PtWarmup["PyTorch Warmup"]
    PtWarmup --> PtBenchmark["PyTorch Benchmark"]
    PtBenchmark --> PtTime["PyTorch Time"]
    
    AitModel --> AitWarmup["AIT Warmup"]
    AitWarmup --> AitBenchmark["AIT Benchmark"]
    AitBenchmark --> AitTime["AIT Time"]
    
    PtTime --> Results["Results Comparison"]
    AitTime --> Results
```

Sources: [python/aitemplate/testing/test_utils.py:323-364]()

## Profiling System

AITemplate uses profiling to select the optimal implementation for operations during compilation. The profiling system measures the performance of different kernel implementations and selects the fastest one.

### Profile Caching

To avoid redundant profiling, AITemplate implements a profile caching system that stores profiling results in a database.

```mermaid
flowchart TD
    Compilation["Compilation Process"] --> CheckCache["Check Profiler Cache"]
    CheckCache -- "Cache Hit" --> UseCache["Use Cached Result"]
    CheckCache -- "Cache Miss" --> RunProfiler["Run Profiler"]
    RunProfiler --> StoreCache["Store in Cache"]
    StoreCache --> UseResults["Use Profiler Results"]
    UseCache --> UseResults
    UseResults --> CodeGeneration["Code Generation"]
```

Sources: [tests/unittest/ops/test_conv_profiler_cache.py:32-175](), [tests/unittest/ops/test_gemm_profiler_cache.py:31-219](), [tests/unittest/ops/test_conv3d_profiler_cache.py:32-253]()

### Profiler Cache Database

The profiler cache is stored in a database with separate tables for different operation types (GEMM, Conv2D, Conv3D) and hardware targets. Each table is versioned to handle cache compatibility across AITemplate versions.

| Operation Type | Cache Table | Versions |
|----------------|-------------|----------|
| GEMM | `{target}_gemm_{version}` | Configurable |
| Conv2D | `{target}_conv_{version}` | Configurable |
| Conv3D | `{target}_conv3d_{version}` | Configurable |

Sources: [tests/unittest/ops/test_conv_profiler_cache.py:112-175](), [tests/unittest/ops/test_gemm_profiler_cache.py:113-175](), [tests/unittest/ops/test_conv3d_profiler_cache.py:123-185]()

## Environment Variables for Testing and Profiling

AITemplate's testing and profiling behavior can be controlled through environment variables:

| Environment Variable | Description |
|----------------------|-------------|
| `CACHE_DIR` | Directory for profiler cache database |
| `AIT_FORCE_PROFILER_CACHE` | When set to "1", forces use of cached profiling results |
| `TRICK_CI_ENV` | Used in CI environments to modify profiling behavior |

Sources: [python/aitemplate/testing/test_utils.py:161-178](), [tests/unittest/ops/test_conv_profiler_cache.py:79-87](), [tests/unittest/ops/test_gemm_profiler_cache.py:79-87](), [tests/unittest/ops/test_conv3d_profiler_cache.py:90-98]()

## Integration with the Compilation Pipeline

The profiling system is an integral part of AITemplate's compilation pipeline, occurring after graph optimization and before code generation.

```mermaid
flowchart LR
    InputModel["Input Model"] --> GraphOpt["Graph Optimization"]
    GraphOpt --> Profiling["Operation Profiling"]
    Profiling --> MemPlanning["Memory Planning"]
    MemPlanning --> CodeGen["Code Generation"]
    
    subgraph "Profiling Process"
        ProfilingPass["Profiling Pass"]
        KernelCandidates["Kernel Candidates"]
        ProfilingMeasurement["Performance Measurement"]
        CacheCheck["Cache Check"]
        CacheStore["Cache Store"]
    end
    
    Profiling --> ProfilingPass
    ProfilingPass --> CacheCheck
    CacheCheck -- "Cache Miss" --> KernelCandidates
    KernelCandidates --> ProfilingMeasurement
    ProfilingMeasurement --> CacheStore
    CacheStore --> MemPlanning
    CacheCheck -- "Cache Hit" --> MemPlanning
```

Sources: [tests/unittest/ops/test_conv_profiler_cache.py:62-70](), [tests/unittest/ops/test_gemm_profiler_cache.py:62-70](), [tests/unittest/ops/test_conv3d_profiler_cache.py:69-81]()

## Static vs. Dynamic Profiling

AITemplate supports both static shapes, where tensor dimensions are known at compile time, and dynamic shapes, where dimensions can vary within a specified range.

### Static Shape Profiling

For models with static shapes, profiling results are fully cacheable and reusable across runs with identical shapes.

### Dynamic Shape Profiling

For models with dynamic shapes, AITemplate uses a strategy-based approach:

1. **HINTS Strategy**: Profiles at specified hint values within the dynamic range
2. **MAX Strategy**: Profiles at the maximum values in the dynamic range
3. **MIN Strategy**: Profiles at the minimum values in the dynamic range

For dynamic models, profiling may need to be repeated even with caching, as seen in the test cases.

Sources: [tests/unittest/ops/test_conv_profiler_cache.py:220-242](), [tests/unittest/ops/test_conv3d_profiler_cache.py:231-253]()

## Best Practices for Testing and Profiling

1. **Enable Caching**: Use the profiler cache to avoid redundant profiling during development.
2. **Choose Appropriate Dynamic Profiling Strategy**: Select the strategy that best matches your expected input distributions.
3. **Benchmark Against PyTorch**: Use the benchmarking utilities to compare performance against PyTorch implementations.
4. **Filter Tests by Environment**: Utilize the test filtering utilities to run only tests compatible with your hardware.
5. **Check for Operator Fusion**: Use the graph analysis utilities to verify that expected operator fusion is occurring.

Sources: [python/aitemplate/testing/test_utils.py:124-158](), [python/aitemplate/testing/test_utils.py:323-364]()