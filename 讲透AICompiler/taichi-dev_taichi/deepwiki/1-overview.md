<!-- source: DeepWiki mcp.deepwiki.com · repo taichi-dev/taichi · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [c_api/tests/c_api_behavior_test.cpp](c_api/tests/c_api_behavior_test.cpp)
- [cmake/TaichiCore.cmake](cmake/TaichiCore.cmake)
- [misc/make_changelog.py](misc/make_changelog.py)
- [taichi/rhi/cuda/cuda_profiler.cpp](taichi/rhi/cuda/cuda_profiler.cpp)

</details>



This document provides a comprehensive overview of the Taichi programming language system, covering its architecture, core components, and key features. Taichi is an open-source, imperative, parallel programming language designed for high-performance numerical computation, embedded in Python with just-in-time (JIT) compilation capabilities.

For detailed information about specific language features like kernels and fields, see [Core Language Features](#2). For backend-specific implementation details, see [Backend Systems](#5). For build and development workflows, see [Development and Contribution](#7).

## What is Taichi

Taichi Lang is a domain-specific programming language that enables developers to write high-performance numerical computation code using Python-like syntax. The language automatically compiles compute-intensive code to native GPU or CPU instructions using JIT compiler frameworks including LLVM and SPIRV.

Key characteristics include:
- **Python Integration**: Shares syntax with Python and integrates with NumPy and PyTorch ecosystems
- **Performance**: JIT compilation delivers native performance on both CPU and GPU targets  
- **Portability**: Write-once, run-anywhere across multiple compute backends
- **Flexibility**: Generic data containers (SNodes) support complex memory layouts and sparse computation

The language targets applications in real-time physical simulation, numerical computation, artificial intelligence, computer graphics, and general-purpose computing.

Sources: [README.md:17-41]()

## High-Level Architecture

Taichi follows a layered architecture that transforms Python code through multiple compilation stages before executing on target hardware.

### System Architecture Overview

```mermaid
graph TB
    subgraph "User Interface"
        PY_API[PythonAPI]
        PY_SYNTAX["@ti.kernel/@ti.func<br/>ti.field, ti.math"]
    end
    
    subgraph "Frontend Processing"
        AST_TRANSFORM[ASTTransformer]
        TYPE_CHECK[TypeChecker]
        PY_BINDINGS[PythonBindings]
    end
    
    subgraph "IR Pipeline"
        FRONTEND_IR[FrontendIR]
        CORE_IR[CoreIR] 
        IR_PASSES[IRTransforms]
    end
    
    subgraph "Code Generation"
        LLVM_CODEGEN[LlvmCodeGen]
        SPIRV_CODEGEN[SpirvCodeGen]
    end
    
    subgraph "Runtime Execution"
        PROGRAM[ProgramImpl]
        BACKENDS[Backend<br/>CPU/CUDA/Vulkan/etc]
        DEVICE[TargetDevice]
    end
    
    PY_API --> AST_TRANSFORM
    PY_SYNTAX --> AST_TRANSFORM
    AST_TRANSFORM --> TYPE_CHECK
    TYPE_CHECK --> PY_BINDINGS
    PY_BINDINGS --> FRONTEND_IR
    
    FRONTEND_IR --> CORE_IR
    CORE_IR --> IR_PASSES
    IR_PASSES --> LLVM_CODEGEN
    IR_PASSES --> SPIRV_CODEGEN
    
    LLVM_CODEGEN --> PROGRAM
    SPIRV_CODEGEN --> PROGRAM
    PROGRAM --> BACKENDS
    BACKENDS --> DEVICE
```

Sources: [README.md:17-41](), [CMakeLists.txt:1-243](), [cmake/TaichiCore.cmake:77-439]()

### Data Flow Through Compilation Pipeline

```mermaid
graph LR
    subgraph "Python Source"
        USER_CODE["@ti.kernel def compute():<br/>  for i in field:<br/>    field[i] = value"]
    end
    
    subgraph "taichi/python"
        LANG_IMPL[lang.impl]
        KERNEL_IMPL[KernelImpl] 
        EXPR_SYSTEM[ExpressionSystem]
    end
    
    subgraph "taichi/transforms"
        AST_PARSER[ast_transformer.py]
        LOWER_AST[lower_ast.cpp]
        TYPE_CHECK_PASS[type_check.cpp]
    end
    
    subgraph "taichi/ir"
        FRONTEND_IR_NODE[frontend_ir.h]
        CORE_IR_NODE[ir.h]
        STMT_NODES[statements.h]
    end
    
    subgraph "taichi/codegen"
        LLVM_GEN[llvm/codegen_llvm.cpp]
        SPIRV_GEN[spirv/spirv_codegen.cpp]
    end
    
    subgraph "taichi/runtime"
        PROGRAM_IMPL[program_impls/]
        BACKEND_RUNTIME[llvm/cuda/gfx/]
    end
    
    USER_CODE --> LANG_IMPL
    LANG_IMPL --> KERNEL_IMPL
    KERNEL_IMPL --> AST_PARSER
    
    AST_PARSER --> LOWER_AST
    LOWER_AST --> TYPE_CHECK_PASS
    TYPE_CHECK_PASS --> FRONTEND_IR_NODE
    
    FRONTEND_IR_NODE --> CORE_IR_NODE
    CORE_IR_NODE --> STMT_NODES
    
    STMT_NODES --> LLVM_GEN
    STMT_NODES --> SPIRV_GEN
    
    LLVM_GEN --> PROGRAM_IMPL
    SPIRV_GEN --> PROGRAM_IMPL
    PROGRAM_IMPL --> BACKEND_RUNTIME
```

Sources: [cmake/TaichiCore.cmake:77-91](), [taichi/rhi/cuda/cuda_profiler.cpp:1-373]()

## Core Components

### Language Runtime System

The `Program` class serves as the central orchestrator for Taichi execution, managing backend selection, memory allocation, and kernel compilation. The system supports multiple program implementations through the `ProgramImpl` interface.

| Component | Location | Purpose |
|-----------|----------|---------|
| `Program` | `taichi/program/` | Main execution context and backend abstraction |
| `LlvmProgramImpl` | `taichi/runtime/program_impls/llvm/` | LLVM-based backends (CPU, CUDA, AMDGPU, DX12) |
| `GfxProgramImpl` | `taichi/runtime/program_impls/gfx/` | Graphics API backends (Vulkan, OpenGL, Metal, DX11) |

### Memory and Data Management

Taichi provides multiple data structure abstractions for different use cases:

- **Fields**: Multi-dimensional arrays with configurable memory layouts via SNode trees
- **NDArrays**: External array integration for NumPy/PyTorch interoperability  
- **Sparse Data Structures**: Dynamic allocation with activation/deactivation mechanisms

### Compilation Infrastructure

The compilation pipeline transforms Python AST through multiple intermediate representations:

1. **Frontend IR**: Tree-like structure preserving high-level semantics
2. **Core IR**: SSA-form statements suitable for optimization
3. **Backend IR**: Target-specific representations (LLVM IR, SPIRV)

Sources: [cmake/TaichiCore.cmake:136-427]()

## Backend Support Matrix

Taichi supports multiple compute backends through a unified programming interface:

| Backend | Code Generation | Target Platforms | Status |
|---------|----------------|------------------|--------|
| CPU | LLVM | x64, ARM64 | Stable |
| CUDA | LLVM + PTX | NVIDIA GPUs | Stable |
| Vulkan | SPIRV | Cross-platform GPUs | Stable |
| Metal | SPIRV + MSL | Apple GPUs | Stable |
| OpenGL | SPIRV + GLSL | Cross-platform GPUs | Stable |
| AMDGPU | LLVM + HSA | AMD GPUs | Experimental |
| DirectX | LLVM/SPIRV | Windows GPUs | Experimental |

Backend selection is controlled through CMake options and runtime configuration:

```cpp
// Backend configuration flags from cmake/TaichiCore.cmake
TI_WITH_LLVM    // LLVM-based backends
TI_WITH_CUDA    // NVIDIA CUDA support  
TI_WITH_VULKAN  // Vulkan graphics API
TI_WITH_METAL   // Apple Metal support
TI_WITH_OPENGL  // OpenGL support
TI_WITH_AMDGPU  // AMD GPU support
TI_WITH_DX11    // DirectX 11 support
TI_WITH_DX12    // DirectX 12 support
```

Sources: [cmake/TaichiCore.cmake:1-12](), [cmake/TaichiCore.cmake:35-75]()

## Key Features

### Just-In-Time Compilation

Taichi uses JIT compilation to automatically optimize and parallelize Python code marked with decorators:

- `@ti.kernel`: Compiles functions for parallel execution on target device
- `@ti.func`: Inlines functions within kernels for performance
- `@ti.real_func`: Real functions with recursion support

### Automatic Parallelization  

Loop constructs are automatically parallelized across available compute units:

```python
@ti.kernel
def compute():
    for i in field:  # Automatically parallelized
        field[i] = some_computation(i)
```

### Cross-Platform Portability

Single source code runs across multiple backends without modification. Backend selection happens at runtime through `ti.init(arch=ti.gpu)` or similar configuration.

### Advanced Memory Management

SNode trees provide flexible memory layouts supporting:
- Dense and sparse data structures
- Hierarchical spatial data organization  
- Memory pooling and dynamic allocation
- Cache-friendly data access patterns

Sources: [README.md:35-41](), [c_api/tests/c_api_behavior_test.cpp:11-505]()

## Build and Development Infrastructure

### Build System Architecture

```mermaid
graph TB
    subgraph "Core Build"
        CMAKE_ROOT[CMakeLists.txt]
        TAICHI_CORE[cmake/TaichiCore.cmake]
        CXX_FLAGS[cmake/TaichiCXXFlags.cmake]
    end
    
    subgraph "Python Integration"  
        SETUP_PY[setup.py]
        PYBIND11[PythonNumpyPybind11.cmake]
        PYTHON_BINDINGS[taichi/python/]
    end
    
    subgraph "External Dependencies"
        LLVM_DEPS[LLVM]
        SPIRV_DEPS[SPIRV-Tools/Headers/Cross]
        VULKAN_DEPS[Vulkan-Headers/VMA]
        OTHER_DEPS[glad/glfw/imgui/eigen]
    end
    
    subgraph "Testing Infrastructure"
        GTEST[googletest]
        CPP_TESTS[TaichiTests.cmake] 
        CAPI_TESTS[TaichiCAPITests.cmake]
    end
    
    CMAKE_ROOT --> TAICHI_CORE
    TAICHI_CORE --> CXX_FLAGS
    CMAKE_ROOT --> SETUP_PY
    SETUP_PY --> PYBIND11
    PYBIND11 --> PYTHON_BINDINGS
    
    TAICHI_CORE --> LLVM_DEPS
    TAICHI_CORE --> SPIRV_DEPS  
    TAICHI_CORE --> VULKAN_DEPS
    TAICHI_CORE --> OTHER_DEPS
    
    CMAKE_ROOT --> GTEST
    GTEST --> CPP_TESTS
    CPP_TESTS --> CAPI_TESTS
```

The build system uses CMake with scikit-build for Python integration, supporting:

- Cross-platform compilation (Windows, Linux, macOS)
- Optional backend selection via CMake flags
- Automated dependency management for external libraries
- Comprehensive testing infrastructure

Sources: [CMakeLists.txt:1-243](), [cmake/TaichiCore.cmake:1-439](), [.gitmodules:1-76]()

## Installation and Usage

Taichi can be installed via pip for end users or built from source for development:

```bash
# Production installation
pip install taichi

# Development installation  
git clone https://github.com/taichi-dev/taichi
cd taichi
python setup.py develop
```

Basic usage follows Python conventions with Taichi-specific decorators:

```python
import taichi as ti

ti.init(arch=ti.gpu)  # Backend selection

# Data structure definition
pixels = ti.field(dtype=float, shape=(512, 512))

# Parallel computation kernel
@ti.kernel  
def compute():
    for i, j in pixels:
        pixels[i, j] = some_computation(i, j)

# Execution
compute()
```

Sources: [README.md:66-76](), [README.md:82-116]()

---

