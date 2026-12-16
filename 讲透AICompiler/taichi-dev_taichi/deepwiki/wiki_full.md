# Page: Overview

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

# Page: Installation and Getting Started

# Installation and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [c_api/tests/c_api_behavior_test.cpp](c_api/tests/c_api_behavior_test.cpp)
- [cmake/PythonNumpyPybind11.cmake](cmake/PythonNumpyPybind11.cmake)
- [cmake/TaichiCore.cmake](cmake/TaichiCore.cmake)
- [misc/appveyor_filter.py](misc/appveyor_filter.py)
- [misc/generate_ir_design_doc.py](misc/generate_ir_design_doc.py)
- [misc/make_changelog.py](misc/make_changelog.py)
- [python/taichi/tools/np2ply.py](python/taichi/tools/np2ply.py)
- [python/taichi/tools/video.py](python/taichi/tools/video.py)
- [setup.py](setup.py)
- [taichi/rhi/cuda/cuda_profiler.cpp](taichi/rhi/cuda/cuda_profiler.cpp)

</details>



This page covers the installation of Taichi and initial setup for development. It explains the different installation methods, system requirements, and provides guidance for getting your first Taichi program running. For information about Taichi's overall architecture, see [System Architecture](#1.2). For details about building and contributing to Taichi itself, see [Build System](#7.1).

## Prerequisites and System Requirements

Taichi supports multiple operating systems and compute backends with specific version requirements.

### Operating Systems
- **Windows** - Full support with all backends
- **Linux** - Full support with all backends  
- **macOS** - Limited backend support (Metal only, no CUDA/OpenGL)

### Python Requirements
- **Python versions**: 3.9, 3.10, 3.11 (64-bit only)
- **Package manager**: pip (recommended) or conda

### Compute Backends
Different backends have varying availability across platforms:

| Backend | Windows | Linux | macOS | Requirements |
|---------|---------|-------|-------|--------------|
| CPU (LLVM) | ✓ | ✓ | ✓ | x64/ARM CPUs |
| CUDA | ✓ | ✓ | ✗ | NVIDIA GPU with CUDA support |
| Vulkan | ✓ | ✓ | ✓ | Vulkan-compatible GPU |
| OpenGL | ✓ | ✓ | ✗ | OpenGL 4.3+ |
| Metal | ✗ | ✗ | ✓ | Apple GPU (M1/M2 or Intel with Metal) |
| WebAssembly | ✓ | ✓ | ✓ | Experimental |

Sources: [README.md:52-64](), [cmake/TaichiCore.cmake:35-53]()

## Installation Methods

Taichi provides two primary installation approaches: pre-built packages via pip and building from source.

```mermaid
flowchart TD
    START["User wants to install Taichi"]
    
    DECISION{"Development needs?"}
    START --> DECISION
    
    DECISION -->|"Just using Taichi"| PIP_INSTALL["pip install taichi"]
    DECISION -->|"Contributing/experimental"| SOURCE_BUILD["Build from source"]
    
    PIP_INSTALL --> STABLE["Stable release"]
    PIP_INSTALL --> NIGHTLY["Nightly builds"]
    
    STABLE --> VERIFY["Verify installation"]
    NIGHTLY --> VERIFY
    SOURCE_BUILD --> CMAKE_BUILD["CMake + Python build"]
    CMAKE_BUILD --> VERIFY
    
    VERIFY --> FIRST_PROGRAM["Run first program"]
```

### Package Installation (Recommended)

The simplest installation method uses Python's package installer:

```bash
pip install --upgrade taichi
```

For bleeding-edge features, nightly packages are available:

```bash
pip install -i https://pypi.taichi.graphics/simple/ taichi-nightly
```

**Note**: Nightly packages are experimental and may contain bugs or breaking changes.

Sources: [README.md:66-76](), [setup.py:214-246]()

### Building from Source

Building from source is required for:
- Contributing to Taichi development
- Using experimental features not in releases
- Custom backend configurations
- Platform-specific optimizations

```mermaid
flowchart LR
    subgraph "Source Build Process"
        CLONE["git clone taichi"]
        SETUP["python setup.py develop"]
        CMAKE["CMake configuration"]
        COMPILE["C++ compilation"]
        INSTALL["Python package installation"]
        
        CLONE --> SETUP
        SETUP --> CMAKE
        CMAKE --> COMPILE
        COMPILE --> INSTALL
    end
    
    subgraph "Build Configuration"
        ENV_VARS["Environment Variables<br/>DEBUG, TAICHI_CMAKE_ARGS"]
        BACKEND_OPTS["Backend Options<br/>TI_WITH_CUDA, TI_WITH_VULKAN"]
        PLATFORM_OPTS["Platform Options<br/>Visual Studio, Ninja, Xcode"]
    end
    
    ENV_VARS --> CMAKE
    BACKEND_OPTS --> CMAKE  
    PLATFORM_OPTS --> CMAKE
```

The build system uses `scikit-build` to integrate CMake with Python packaging:

```bash
git clone https://github.com/taichi-dev/taichi.git
cd taichi
python setup.py develop
```

#### Build Configuration Options

Key environment variables control the build process:

| Variable | Values | Purpose |
|----------|--------|---------|
| `DEBUG` | `0`, `1`, `ON` | Debug build configuration |
| `RELWITHDEBINFO` | `0`, `1`, `ON` | Release with debug info |
| `TAICHI_CMAKE_ARGS` | CMake flags | Additional CMake arguments |
| `BUILD_NUM_THREADS` | Integer | Parallel build threads |

Platform-specific build generators:

| Platform | Generator | Environment Variable |
|----------|-----------|---------------------|
| Windows | Visual Studio 17 2022 | `TAICHI_USE_MSBUILD=1` |
| Windows | Ninja (default) | - |
| macOS | Xcode | `TAICHI_USE_XCODE=1` |
| Linux | Ninja/Make | - |

Sources: [setup.py:110-162](), [CMakeLists.txt:5-18]()

## Backend Configuration

Taichi's build system supports configurable backends through CMake options:

```mermaid
graph TB
    subgraph "Core Build Configuration"
        CORE["TaichiCore.cmake"]
        CMAKE_MAIN["CMakeLists.txt"]
    end
    
    subgraph "Backend Options"
        LLVM["TI_WITH_LLVM<br/>CPU, CUDA, AMDGPU, DX12"]
        GRAPHICS["Graphics Backends<br/>TI_WITH_VULKAN<br/>TI_WITH_OPENGL<br/>TI_WITH_METAL<br/>TI_WITH_DX11"]
        FEATURES["Additional Features<br/>TI_WITH_GGUI<br/>TI_WITH_C_API"]
    end
    
    subgraph "Platform Validation"
        PLATFORM_CHECK["Platform compatibility checks"]
        BACKEND_DISABLE["Unsupported backend disabling"]
    end
    
    CORE --> LLVM
    CORE --> GRAPHICS
    CORE --> FEATURES
    
    LLVM --> PLATFORM_CHECK
    GRAPHICS --> PLATFORM_CHECK
    PLATFORM_CHECK --> BACKEND_DISABLE
```

Major backend configuration flags:

- `TI_WITH_LLVM=ON` - Enables LLVM-based backends (CPU, CUDA, AMDGPU, DX12)
- `TI_WITH_VULKAN=ON` - Vulkan graphics backend
- `TI_WITH_CUDA=ON` - NVIDIA CUDA support (requires LLVM)
- `TI_WITH_METAL=ON` - Apple Metal support (macOS only)
- `TI_WITH_OPENGL=ON` - OpenGL support (not available on macOS)

Sources: [cmake/TaichiCore.cmake:1-76](), [CMakeLists.txt:125-201]()

## Installation Verification

After installation, verify Taichi is working correctly:

### Basic Import Test
```python
import taichi as ti
print(f"Taichi version: {ti.__version__}")
```

### Backend Availability Check
```python
import taichi as ti

# Test different architectures
for arch in [ti.cpu, ti.gpu, ti.cuda, ti.vulkan]:
    try:
        ti.init(arch=arch)
        print(f"{arch} backend: Available")
        ti.reset()
    except:
        print(f"{arch} backend: Not available")
```

### Gallery Demo
Taichi includes a demo gallery accessible via command line:

```bash
ti gallery
```

This launches interactive examples showcasing Taichi's capabilities.

Sources: [README.md:12-15](), [README.md:78-122]()

## First Program Example

Here's a complete first program demonstrating Taichi's core concepts:

```python
import taichi as ti

# Initialize Taichi with GPU backend
ti.init(arch=ti.gpu)

# Define problem size
n = 320
pixels = ti.field(dtype=float, shape=(n * 2, n))

@ti.func
def complex_sqr(z):
    return ti.Vector([z[0]**2 - z[1]**2, z[1] * z[0] * 2])

@ti.kernel
def paint(t: float):
    for i, j in pixels:  # Parallelized over all pixels
        c = ti.Vector([-0.8, ti.cos(t) * 0.2])
        z = ti.Vector([i / n - 1, j / n - 0.5]) * 2
        iterations = 0
        while z.norm() < 20 and iterations < 50:
            z = complex_sqr(z) + c
            iterations += 1
        pixels[i, j] = 1 - iterations * 0.02

# Create GUI and run simulation
gui = ti.GUI("Julia Set", res=(n * 2, n))

for i in range(1000000):
    paint(i * 0.03)
    gui.set_image(pixels)
    gui.show()
```

This program demonstrates:
- **Initialization**: `ti.init(arch=ti.gpu)` selects compute backend
- **Data structures**: `ti.field()` creates GPU-accessible arrays
- **Compute kernels**: `@ti.kernel` decorator for parallel execution
- **Functions**: `@ti.func` for reusable GPU code
- **Visualization**: `ti.GUI` for real-time display

Sources: [README.md:82-116]()

## Package Structure and Components

A successful Taichi installation includes several key components:

```mermaid
graph TB
    subgraph "Python Package: taichi"
        LANG["taichi.lang<br/>Python frontend"]
        CORE["taichi._lib.core<br/>C++ backend (taichi_python)"]
        RUNTIME["taichi._lib.runtime<br/>LLVM bitcode files"]
        TOOLS["taichi.tools<br/>Utilities (VideoManager, PLYWriter)"]
        UI["taichi.ui<br/>Graphics and GUI"]
    end
    
    subgraph "Native Libraries"
        TAICHI_CORE["libtaichi_core<br/>Core C++ library"]
        BACKEND_LIBS["Backend-specific<br/>CUDA, Vulkan, etc."]
        EXTERNAL_DEPS["External dependencies<br/>LLVM, SPIRV-Tools"]
    end
    
    subgraph "Runtime Assets"
        LLVM_BC["LLVM bitcode<br/>slim_libdevice.10.bc"]
        AMDGPU_BC["AMDGPU bitcode<br/>*.bc files"]
        SPIRV_TOOLS["SPIRV-Tools<br/>Shader compilation"]
    end
    
    LANG --> CORE
    CORE --> TAICHI_CORE
    TAICHI_CORE --> BACKEND_LIBS
    TAICHI_CORE --> EXTERNAL_DEPS
    RUNTIME --> LLVM_BC
    RUNTIME --> AMDGPU_BC
    TOOLS --> CORE
    UI --> CORE
```

Key installation locations:
- **Python package**: `site-packages/taichi/`
- **C++ libraries**: `taichi/_lib/core/`
- **Runtime files**: `taichi/_lib/runtime/`
- **Assets**: `taichi/assets/`

Sources: [setup.py:52-59](), [cmake/TaichiCore.cmake:354-427](), [setup.py:230-232]()

## Development Environment Setup

For Taichi development or advanced usage, additional setup may be required:

### Code Signing (Apple Silicon)
On Apple M1/M2 systems, development builds require code signing:

```bash
# Automatic signing during build
python setup.py develop
```

The build system automatically signs shared libraries on Apple Silicon systems.

### CMake Integration
For C++ development or custom builds:

```bash
# Manual CMake configuration
mkdir build && cd build
cmake .. -DTI_WITH_CUDA=ON -DTI_WITH_VULKAN=ON
make -j8
```

### Environment Variables
Useful development environment variables:

- `TI_LOG_LEVEL` - Controls logging verbosity
- `TI_ARCH` - Default backend architecture
- `TI_ENABLE_PROFILER` - Enable kernel profiling

Sources: [setup.py:188-204](), [CMakeLists.txt:59-62]()

## Troubleshooting Common Issues

### Permission Issues (Linux/macOS)
Use `--user` flag for user-local installation:
```bash
pip install --user taichi
```

### Backend Not Available
Verify hardware support and driver installation:
- **CUDA**: Check NVIDIA driver and CUDA toolkit
- **Vulkan**: Verify Vulkan runtime installation
- **Metal**: Available only on macOS with supported hardware

### Build Failures
Common build issues:
- **Missing dependencies**: Install CMake 3.17+, C++17 compiler
- **Memory issues**: Reduce parallel build threads: `BUILD_NUM_THREADS=4`
- **Submodule issues**: Ensure git submodules are updated

### Version Conflicts
Clean previous installations:
```bash
pip uninstall taichi taichi-nightly
pip install taichi
```

Sources: [README.md:124-127](), [CMakeLists.txt:11-12]()

---

# Page: System Architecture

# System Architecture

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
- [python/taichi/lang/__init__.py](python/taichi/lang/__init__.py)
- [python/taichi/lang/ast/ast_transformer.py](python/taichi/lang/ast/ast_transformer.py)
- [python/taichi/lang/common_ops.py](python/taichi/lang/common_ops.py)
- [python/taichi/lang/expr.py](python/taichi/lang/expr.py)
- [python/taichi/lang/impl.py](python/taichi/lang/impl.py)
- [python/taichi/lang/kernel_arguments.py](python/taichi/lang/kernel_arguments.py)
- [python/taichi/lang/kernel_impl.py](python/taichi/lang/kernel_impl.py)
- [python/taichi/lang/matrix.py](python/taichi/lang/matrix.py)
- [python/taichi/lang/ops.py](python/taichi/lang/ops.py)
- [python/taichi/lang/snode.py](python/taichi/lang/snode.py)
- [python/taichi/lang/struct.py](python/taichi/lang/struct.py)
- [python/taichi/lang/util.py](python/taichi/lang/util.py)
- [taichi/rhi/cuda/cuda_profiler.cpp](taichi/rhi/cuda/cuda_profiler.cpp)
- [tests/python/test_basics.py](tests/python/test_basics.py)
- [tests/python/test_custom_struct.py](tests/python/test_custom_struct.py)
- [tests/python/test_element_wise.py](tests/python/test_element_wise.py)
- [tests/python/test_linalg.py](tests/python/test_linalg.py)
- [tests/python/test_scalar_op.py](tests/python/test_scalar_op.py)
- [tests/python/test_ssa.py](tests/python/test_ssa.py)
- [tests/python/test_struct.py](tests/python/test_struct.py)

</details>



This document provides a high-level overview of Taichi's layered architecture from Python frontend to backend execution. It focuses on the key system components and their interactions as implemented in the codebase.

## 1. Overall Architecture Overview

```mermaid
graph TB
    subgraph "User Interface Layer"
        PY_API["Python API<br/>ti.kernel, ti.field, ti.math"]
        PY_BUILD["Python Build System<br/>setup.py, pip install"]
    end
    
    subgraph "Frontend Processing"
        AST_TRANSFORM["AST Transformation<br/>@ti.kernel/@ti.func processing"]
        PY_BINDINGS["Python-C++ Bindings<br/>export_lang.cpp"]
    end
    
    subgraph "IR & Compilation Pipeline"
        FRONTEND_IR["Frontend IR<br/>High-level representation"]
        CORE_IR["Core IR<br/>SSA form statements"]
        TRANSFORMS["IR Transformations<br/>optimize, lower, typecheck"]
    end
    
    subgraph "Execution Runtime"
        PROGRAM["Program Context<br/>Backend orchestration"]
        BACKENDS["Backend Implementations<br/>LLVM, CUDA, Vulkan, etc."]
    end
    
    subgraph "Core Infrastructure"
        BUILD_SYS["Build System<br/>CMake, C++ compilation"]
        CI_CD["CI/CD Pipeline<br/>Testing, releases"]
    end
    
    PY_API --> AST_TRANSFORM
    AST_TRANSFORM --> PY_BINDINGS
    PY_BINDINGS --> FRONTEND_IR
    
    FRONTEND_IR --> CORE_IR
    CORE_IR --> TRANSFORMS
    TRANSFORMS --> PROGRAM
    
    PROGRAM --> BACKENDS
    
    BUILD_SYS --> PY_BUILD
    BUILD_SYS --> PY_BINDINGS
    BUILD_SYS --> PROGRAM
    BUILD_SYS --> BACKENDS
    
    CI_CD --> BUILD_SYS
```

Taichi's architecture consists of four main layers:

1. **User Interface Layer**: Python APIs and build system for user interaction
2. **Frontend Processing**: AST transformation and Python-C++ binding layer  
3. **IR & Compilation Pipeline**: Intermediate representation and optimization
4. **Execution Runtime**: Program management and backend code generation
5. **Core Infrastructure**: Build system and development tooling

Sources: [README.md:17-41](), [CMakeLists.txt:1-243](), [python/taichi/lang/impl.py:321-502]()

## 2. Data Flow Through Compilation Pipeline

```mermaid
graph LR
    subgraph "Python User Code"
        USER_KERNEL["@ti.kernel def compute()"]
        USER_FIELD["ti.field, ti.Matrix.field"]
        USER_MATH["ti.math operations"]
    end
    
    subgraph "Python Frontend"
        IMPL["taichi.lang.impl<br/>PyTaichi runtime"]
        EXPR_SYSTEM["Expression System<br/>Matrix, Expr, Struct"]
        KERNEL_IMPL["Kernel Implementation<br/>JIT compilation"]
    end
    
    subgraph "AST Processing"
        AST_PARSER["AST Transformer<br/>Python → Taichi AST"]
        TYPE_CHECK["Type Checking<br/>Argument validation"]
    end
    
    subgraph "IR Pipeline"
        FRONTEND_IR["Frontend IR<br/>Tree-like structure"]
        LOWER_AST["lower_ast transform"]
        CORE_IR["Core IR<br/>SSA statements"]
        IR_PASSES["IR Optimization Passes<br/>constant_fold, type_check, etc."]
    end
    
    subgraph "Backend Compilation"
        LLVM_CODEGEN["LLVM CodeGen"]
        SPIRV_CODEGEN["SPIRV CodeGen"]
        BACKEND_SPECIFIC["Backend-Specific<br/>CUDA, CPU, Vulkan, etc."]
    end
    
    subgraph "Runtime Execution"
        PROGRAM_CTX["Program Context"]
        BACKEND_RUNTIME["Backend Runtime"]
        DEVICE["Target Device<br/>CPU/GPU"]
    end
    
    USER_KERNEL --> IMPL
    USER_FIELD --> EXPR_SYSTEM
    USER_MATH --> EXPR_SYSTEM
    
    IMPL --> AST_PARSER
    EXPR_SYSTEM --> AST_PARSER
    
    AST_PARSER --> TYPE_CHECK
    TYPE_CHECK --> FRONTEND_IR
    
    FRONTEND_IR --> LOWER_AST
    LOWER_AST --> CORE_IR
    CORE_IR --> IR_PASSES
    
    IR_PASSES --> LLVM_CODEGEN
    IR_PASSES --> SPIRV_CODEGEN
    
    LLVM_CODEGEN --> BACKEND_SPECIFIC
    SPIRV_CODEGEN --> BACKEND_SPECIFIC
    
    BACKEND_SPECIFIC --> PROGRAM_CTX
    PROGRAM_CTX --> BACKEND_RUNTIME
    BACKEND_RUNTIME --> DEVICE
```

### 2.1 PyTaichi Runtime System

The `PyTaichi` class in [python/taichi/lang/impl.py:321-502]() serves as the central runtime manager:

- `materialized`: Tracks whether the root FieldsBuilder has been finalized
- `prog`: Core Program instance from C++ backend  
- `kernels`: List of compiled kernel functions
- `compiling_callable`: Current kernel/function being compiled

### 2.2 Expression and Matrix System

The expression system includes several key classes:

- `Expr` in [python/taichi/lang/expr.py:13-84](): Wraps C++ expressions with Python operations
- `Matrix` in [python/taichi/lang/matrix.py:204-813](): 2D arrays with mathematical operations
- `Struct` in [python/taichi/lang/struct.py:22-280](): Dictionary-like data structures

### 2.3 Kernel Implementation

The `Kernel` class in [python/taichi/lang/kernel_impl.py:533-1044]() handles:

- Template argument processing via `TaichiCallableTemplateMapper`
- AST transformation through `_get_tree_and_ctx()`
- Compilation caching in `compiled_kernels`
- Launch parameter extraction and validation

Sources: [python/taichi/lang/impl.py:321-502](), [python/taichi/lang/matrix.py:204-813](), [python/taichi/lang/kernel_impl.py:533-1044]()

## 3. Backend Architecture and Runtime Systems

```mermaid
graph TD
    subgraph "Program Management"
        PROGRAM_MAIN["Program<br/>Main execution context"]
        PROGRAM_IMPL["ProgramImpl<br/>Backend abstraction"]
    end
    
    subgraph "Backend Implementations"
        LLVM_BACKEND["LlvmProgramImpl<br/>CPU, CUDA, AMDGPU, DX12"]
        GFX_BACKEND["GfxProgramImpl<br/>Vulkan, OpenGL, Metal, DX11"]
    end
    
    subgraph "Code Generation"
        LLVM_CODEGEN["LLVM CodeGen Pipeline"]
        SPIRV_CODEGEN["SPIRV CodeGen Pipeline"]
        SIMT_OPS["SIMT Operations<br/>warp, block, subgroup"]
    end
    
    subgraph "Data Structures"
        SPARSE_DS["Sparse Data Structures<br/>dynamic, pointer SNodes"]
        DENSE_DS["Dense Data Structures<br/>ti.field, ti.ndarray"]
        MEMORY_MGR["Memory Management<br/>UnifiedAllocator"]
    end
    
    subgraph "Runtime Services"
        KERNEL_EXEC["Kernel Execution"]
        MEMORY_SYNC["Memory Synchronization"]
        DEVICE_MGR["Device Management"]
    end
    
    subgraph "External Interfaces"
        C_API["C API<br/>taichi_c_api"]
        AOT_MODULE["AOT Compilation"]
        PYTHON_NDARRAY["Python NDArray Interface"]
    end
    
    PROGRAM_MAIN --> PROGRAM_IMPL
    PROGRAM_IMPL --> LLVM_BACKEND
    PROGRAM_IMPL --> GFX_BACKEND
    
    LLVM_BACKEND --> LLVM_CODEGEN
    GFX_BACKEND --> SPIRV_CODEGEN
    
    LLVM_CODEGEN --> SIMT_OPS
    SPIRV_CODEGEN --> SIMT_OPS
    
    PROGRAM_IMPL --> SPARSE_DS
    PROGRAM_IMPL --> DENSE_DS
    PROGRAM_IMPL --> MEMORY_MGR
    
    LLVM_BACKEND --> KERNEL_EXEC
    GFX_BACKEND --> KERNEL_EXEC
    
    KERNEL_EXEC --> MEMORY_SYNC
    KERNEL_EXEC --> DEVICE_MGR
    
    MEMORY_SYNC --> SPARSE_DS
    MEMORY_SYNC --> DENSE_DS
    
    PROGRAM_MAIN --> C_API
    PROGRAM_MAIN --> AOT_MODULE
    PROGRAM_MAIN --> PYTHON_NDARRAY
```

### 3.1 Program Implementation Structure

The Program system provides a unified interface across different backends:

- `Program`: Main execution context accessible from Python
- `ProgramImpl`: Abstract base class for backend implementations  
- `LlvmProgramImpl`: Handles LLVM-based backends (CPU, CUDA, AMDGPU, DX12)
- `GfxProgramImpl`: Handles graphics API backends (Vulkan, OpenGL, Metal, DX11)

### 3.2 Data Structure Systems

Taichi supports both dense and sparse data structures:

- **Dense structures**: `ti.field()` and `ti.ndarray()` for regular arrays
- **Sparse structures**: SNode hierarchy with dynamic/pointer nodes for sparse computation
- **Memory management**: Unified allocator system for device memory handling

### 3.3 SIMT Programming Support

The `ti.simt` module provides fine-grained GPU programming:

- `ti.simt.warp`: CUDA warp-level operations
- `ti.simt.block`: Thread block operations  
- `ti.simt.subgroup`: Vulkan/OpenGL subgroup operations

Sources: [python/taichi/lang/impl.py:386-502](), [python/taichi/lang/snode.py:10-284](), [cmake/TaichiCore.cmake:93-435]()

## 4. Build, Test, and Development Infrastructure

```mermaid
graph TB
    subgraph "Core Build System"
        CMAKE_CORE["CMakeLists.txt<br/>Core configuration"]
        CMAKE_FLAGS["TaichiCore.cmake<br/>Backend configuration"] 
        CMAKE_PYTHON["Python integration"]
    end
    
    subgraph "Python Packaging"
        SETUP_PY["setup.py<br/>Python package build"]
        SKBUILD["scikit-build<br/>CMake integration"]
        WHEEL_BUILD["Wheel generation"]
    end
    
    subgraph "CI/CD Pipeline"
        GH_WORKFLOWS["GitHub Workflows<br/>testing.yml, release.yml"]
        MATRIX_BUILD["Matrix Builds<br/>Multiple platforms"]
        TEST_EXEC["Test Execution<br/>run_tests.py"]
    end
    
    subgraph "External Dependencies"
        LLVM["LLVM"]
        VULKAN["Vulkan SDK"]
        CUDA["CUDA Toolkit"]
        SPIRV_TOOLS["SPIRV-Tools"]
        EIGEN["Eigen"]
        GLFW["GLFW"]
    end
    
    CMAKE_CORE --> CMAKE_FLAGS
    CMAKE_FLAGS --> CMAKE_PYTHON
    
    CMAKE_PYTHON --> SETUP_PY
    SETUP_PY --> SKBUILD
    SKBUILD --> WHEEL_BUILD
    
    GH_WORKFLOWS --> MATRIX_BUILD
    MATRIX_BUILD --> TEST_EXEC
    
    CMAKE_FLAGS --> LLVM
    CMAKE_FLAGS --> VULKAN
    CMAKE_FLAGS --> CUDA
    CMAKE_FLAGS --> SPIRV_TOOLS
    CMAKE_FLAGS --> EIGEN
    CMAKE_FLAGS --> GLFW
    
    WHEEL_BUILD --> GH_WORKFLOWS
```

### 4.1 CMake Build Configuration

The build system is configured through several CMake files:

| Component | File | Purpose |
|-----------|------|---------|
| Core Build | [CMakeLists.txt:1-243]() | Main project configuration |
| Backend Config | [cmake/TaichiCore.cmake:1-435]() | Backend-specific compilation flags |
| Dependencies | [.gitmodules:1-64]() | External library submodules |

Key backend configuration flags in [cmake/TaichiCore.cmake:2-11]():

```cmake
option(TI_WITH_LLVM "Build with LLVM backends" ON)
option(TI_WITH_METAL "Build with the Metal backend" ON)
option(TI_WITH_CUDA "Build with the CUDA backend" ON)
option(TI_WITH_VULKAN "Build with the Vulkan backend" OFF)
option(TI_WITH_OPENGL "Build with the OpenGL backend" ON)
```

### 4.2 Python Package Integration

The Python packaging system integrates CMake with Python:

- [CMakeLists.txt:117-119](): Python binding configuration
- Setup process uses scikit-build for CMake-Python integration
- Wheel generation for distribution via PyPI

### 4.3 Testing Infrastructure 

Testing spans both C++ and Python:

- C++ tests using GoogleTest framework
- Python tests in `tests/python/` directory
- CI/CD through GitHub Actions workflows
- Multi-platform testing matrix

Sources: [CMakeLists.txt:1-243](), [cmake/TaichiCore.cmake:1-435](), [.gitmodules:1-64]()

## 5. Core Language Implementation

```mermaid
classDiagram
    class PyTaichi {
        -bool materialized
        -Program prog 
        -list kernels
        -list global_vars
        +materialize()
        +create_program()
        +clear()
    }
    
    class Expr {
        -_ti_core.Expr ptr
        -bool ptr_type_checked
        +__init__(args, dtype)
        +is_tensor()
        +get_shape()
    }
    
    class Matrix {
        -np.ndarray entries
        -int n, m
        -bool is_host_access
        +__init__(arr, dt)
        +to_list()
        +transpose()
        +norm()
    }
    
    class SNode {
        -_ti_core.SNode ptr
        +dense(axes, dimensions)
        +pointer(axes, dimensions) 
        +place(*args, offset)
        +parent(n)
    }
    
    class ASTTransformer {
        +build_Name(ctx, node)
        +build_Assign(ctx, node)
        +build_Call(ctx, node)
        +build_Subscript(ctx, node)
    }
    
    PyTaichi --> Expr : creates
    PyTaichi --> Matrix : manages
    PyTaichi --> SNode : contains
    ASTTransformer --> Expr : produces
    SNode --> Matrix : stores
```

### 5.1 Expression System

The `Expr` class in [python/taichi/lang/expr.py:13-84]() wraps C++ expressions:

- `ptr`: C++ `Expr` object containing the actual expression
- `ptr_type_checked`: Optimization flag to avoid repeated type checking
- Supports tensor operations through `is_tensor()` and `get_shape()`

### 5.2 Matrix and Vector Operations

The `Matrix` class in [python/taichi/lang/matrix.py:204-813]() provides linear algebra:

- Supports both host access (`SNodeHostAccess`, `NdarrayHostAccess`) and kernel operations
- Implements swizzling patterns (`.x`, `.y`, `.xyz`, etc.) through `_gen_swizzles` decorator
- Mathematical operations: `transpose()`, `norm()`, `inverse()`, `determinant()`

### 5.3 SNode Data Structure System  

The `SNode` class in [python/taichi/lang/snode.py:10-284]() manages hierarchical data:

| SNode Type | Purpose | Implementation |
|------------|---------|----------------|
| `dense` | Regular dense arrays | [python/taichi/lang/snode.py:26-38]() |
| `pointer` | Sparse pointer arrays | [python/taichi/lang/snode.py:40-54]() |
| `dynamic` | Dynamic arrays | [python/taichi/lang/snode.py:65-81]() |
| `bitmasked` | Bitmasked sparse | [python/taichi/lang/snode.py:83-97]() |

### 5.4 AST Transformation Process

The `ASTTransformer` in [python/taichi/lang/ast/ast_transformer.py:69-1029]() converts Python to Taichi IR:

- `build_Name()`: Variable resolution and scoping
- `build_Assign()`: Assignment with type inference and static analysis
- `build_Call()`: Function calls, including built-in replacements
- `build_Subscript()`: Array/field indexing with validation

Sources: [python/taichi/lang/expr.py:13-84](), [python/taichi/lang/matrix.py:204-813](), [python/taichi/lang/snode.py:10-284]()

## 6. Example: System Integration

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant PyTaichi as "PyTaichi Runtime"
    participant AST as "ASTTransformer"
    participant Kernel as "Kernel Class"
    participant Program as "Program Context"
    participant Backend as "Backend Runtime"
    
    User->>PyTaichi: ti.init(arch=ti.cuda)
    PyTaichi->>Program: create_program()
    
    User->>PyTaichi: x = ti.field(ti.f32, 100)
    PyTaichi->>PyTaichi: create SNode hierarchy
    
    User->>Kernel: @ti.kernel def compute()
    Kernel->>AST: transform_tree(ast, ctx)
    AST->>Kernel: Frontend IR
    
    User->>Kernel: compute() # first call
    Kernel->>Kernel: compile kernel
    Kernel->>Program: register compiled kernel
    Program->>Backend: execute on device
    Backend->>Program: return results
    Program->>User: synchronized data
```

### 6.1 Initialization Flow

When `ti.init(arch=ti.cuda)` is called:

1. `PyTaichi` instance is created in [python/taichi/lang/impl.py:502-506]()
2. Backend selection occurs based on `arch` parameter  
3. `Program` context is created to manage the execution environment

### 6.2 Field Creation and SNode Hierarchy

Field creation via `ti.field(ti.f32, shape=100)`:

1. `create_field_member()` in [python/taichi/lang/impl.py:657-709]() creates the core field
2. `_create_snode()` in [python/taichi/lang/impl.py:644-653]() builds the SNode hierarchy
3. Field is registered with the global runtime system

### 6.3 Kernel Compilation and Execution

When a kernel is decorated with `@ti.kernel` and called:

1. `Kernel.__call__()` in [python/taichi/lang/kernel_impl.py:774-848]() processes arguments
2. `TaichiCallableTemplateMapper` in [python/taichi/lang/kernel_impl.py:376-516]() handles template instantiation  
3. `ASTTransformer` converts Python AST to Taichi IR
4. Compilation pipeline optimizes and generates backend code
5. Compiled kernel is cached and executed on target device

### 6.4 Data Synchronization

Results flow back through:

1. Backend runtime completes execution
2. `Program.synchronize()` ensures device-host consistency
3. Python-accessible data updated through field access methods

Sources: [python/taichi/lang/impl.py:386-709](), [python/taichi/lang/kernel_impl.py:376-848](), [python/taichi/lang/ast/ast_transformer.py:69-1029]()

## 7. Data Flow Through the System

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Python as "Python Frontend"
    participant AST as "AST Transformer"
    participant IR as "IR System"
    participant Compiler as "Compilation Pipeline"
    participant Backend as "Backend"
    participant Runtime as "Runtime System"
    
    User->>Python: Write @ti.kernel function
    Python->>AST: Parse Python code
    AST->>IR: Transform to Frontend IR
    IR->>Compiler: Compile and optimize
    Compiler->>Backend: Generate backend code
    Backend->>Runtime: Load compiled kernel
    User->>Runtime: Call kernel
    Runtime->>Backend: Execute kernel
    Backend->>Runtime: Return results
    Runtime->>User: Return to Python
```

To better understand how all components work together, let's trace the flow of a Taichi program from user code to execution:

### 7.1 User Code Definition

```python
import taichi as ti
ti.init(arch=ti.cuda)

x = ti.field(ti.f32, shape=100)

@ti.kernel
def compute():
    for i in range(100):
        x[i] = i * 2
```

### 7.2 System Processing Steps

1. **Initialization**: `ti.init()` creates a `Program` instance and configures the target architecture
2. **Field Definition**: `ti.field()` creates a field and its SNode structure
3. **Kernel Definition**: `@ti.kernel` transforms a Python function into a Taichi kernel
4. **AST Transformation**: When the kernel is called, its AST is transformed to Taichi Frontend IR
5. **IR Optimization**: The IR goes through the compilation pipeline:
   - Type checking
   - AST lowering
   - Simplification
   - Offloading
   - Access lowering
6. **Code Generation**: The optimized IR is translated to the target backend code (e.g., CUDA PTX for NVIDIA GPUs)
7. **Execution**: The compiled kernel is executed on the target device
8. **Result Access**: Results are made available to Python code through synchronized memory

This flow enables Taichi to provide high-performance computing with a simple Python interface, hiding the complexity of parallel programming and hardware-specific optimization.

Sources: [python/taichi/lang/impl.py](https://github.com/taichi-dev/taichi), [python/taichi/lang/kernel_impl.py](https://github.com/taichi-dev/taichi), [taichi/transforms/compile_to_offloads.cpp](https://github.com/taichi-dev/taichi)

## 8. Conclusion

Taichi's architecture is designed to bridge the gap between ease of programming (through its Python frontend) and high-performance computing (through its optimized compilation pipeline and multiple backends). The system consists of:

1. A Python frontend for user interaction
2. An IR system for program representation and analysis
3. A comprehensive compilation pipeline with multiple optimization passes
4. Multiple backends targeting different hardware architectures
5. A runtime system for program execution and memory management

This modular design allows Taichi to:
- Support multiple hardware architectures without changing user code
- Optimize programs for specific hardware features
- Provide a simple programming interface for complex parallel computations
- Enable high-performance computing from Python

For more details on specific components, please refer to the documentation for the relevant wiki pages:
- For frontend details, see [Core Language Features](#2)
- For compilation details, see [Compilation Pipeline](#4)
- For backend details, see [Backend Systems](#5)
- For the runtime system, see [Program Execution](#3)

---

# Page: Core Language Features

# Core Language Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/taichi/__init__.py](python/taichi/__init__.py)
- [python/taichi/examples/simulation/mandelbrot_zoom.py](python/taichi/examples/simulation/mandelbrot_zoom.py)
- [python/taichi/lang/__init__.py](python/taichi/lang/__init__.py)
- [python/taichi/lang/ast/ast_transformer.py](python/taichi/lang/ast/ast_transformer.py)
- [python/taichi/lang/common_ops.py](python/taichi/lang/common_ops.py)
- [python/taichi/lang/expr.py](python/taichi/lang/expr.py)
- [python/taichi/lang/impl.py](python/taichi/lang/impl.py)
- [python/taichi/lang/kernel_arguments.py](python/taichi/lang/kernel_arguments.py)
- [python/taichi/lang/kernel_impl.py](python/taichi/lang/kernel_impl.py)
- [python/taichi/lang/matrix.py](python/taichi/lang/matrix.py)
- [python/taichi/lang/misc.py](python/taichi/lang/misc.py)
- [python/taichi/lang/ops.py](python/taichi/lang/ops.py)
- [python/taichi/lang/snode.py](python/taichi/lang/snode.py)
- [python/taichi/lang/struct.py](python/taichi/lang/struct.py)
- [python/taichi/lang/util.py](python/taichi/lang/util.py)
- [python/taichi/math/__init__.py](python/taichi/math/__init__.py)
- [python/taichi/math/_complex.py](python/taichi/math/_complex.py)
- [python/taichi/math/mathimpl.py](python/taichi/math/mathimpl.py)
- [taichi/inc/unary_op.inc.h](taichi/inc/unary_op.inc.h)
- [taichi/ir/expression_ops.h](taichi/ir/expression_ops.h)
- [tests/python/test_api.py](tests/python/test_api.py)
- [tests/python/test_basics.py](tests/python/test_basics.py)
- [tests/python/test_custom_struct.py](tests/python/test_custom_struct.py)
- [tests/python/test_element_wise.py](tests/python/test_element_wise.py)
- [tests/python/test_linalg.py](tests/python/test_linalg.py)
- [tests/python/test_math_module.py](tests/python/test_math_module.py)
- [tests/python/test_scalar_op.py](tests/python/test_scalar_op.py)
- [tests/python/test_ssa.py](tests/python/test_ssa.py)
- [tests/python/test_struct.py](tests/python/test_struct.py)
- [tests/python/test_unary_ops.py](tests/python/test_unary_ops.py)
- [tests/python/test_vector_swizzle.py](tests/python/test_vector_swizzle.py)

</details>



This document provides comprehensive coverage of Taichi's user-facing programming constructs and data types. It explains the fundamental language elements that developers use to write Taichi programs, including data types, expressions, mathematical operations, and control flow constructs.

## Programming Model Overview

Taichi uses a hybrid Python-embedded approach where users write Python code with special decorators to define computations that are compiled and executed efficiently on various hardware targets.

**Core Language Elements Overview**

```mermaid
flowchart TD
    subgraph "Data Types"
        PrimitiveTypes["Primitive Types<br/>i32, f32, u64, etc."]
        CompoundTypes["Compound Types<br/>Matrix, Vector, Struct"]
        FieldTypes["Storage Types<br/>Field, Ndarray"]
    end
    
    subgraph "Programming Constructs"
        Kernels["@ti.kernel<br/>Entry Points"]
        Functions["@ti.func<br/>Reusable Functions"]
        ControlFlow["Control Flow<br/>for, while, if"]
    end
    
    subgraph "Operations"
        Expressions["Expr<br/>Expression System"]
        MathOps["Mathematical Ops<br/>ti.math, ti.linalg"]
        TaichiOps["TaichiOperations<br/>Operator Overloading"]
    end
    
    subgraph "Execution Model"
        PythonScope["Python Scope<br/>Host Code"]
        TaichiScope["Taichi Scope<br/>Device Code"]
    end
    
    PrimitiveTypes --> Expressions
    CompoundTypes --> Expressions
    Expressions --> TaichiOps
    TaichiOps --> MathOps
    
    Kernels --> TaichiScope
    Functions --> TaichiScope
    ControlFlow --> TaichiScope
    
    PythonScope --> Kernels
    TaichiScope --> PythonScope
```

Sources: [python/taichi/lang/__init__.py:1-49](), [python/taichi/__init__.py:1-36](), [python/taichi/lang/impl.py:321-502]()

## Data Types

Taichi provides a comprehensive type system supporting both primitive and compound types, designed for high-performance numerical computation.

### Primitive Types

Taichi supports several categories of primitive data types, all available directly from the top-level `taichi` module:

| Category | Types | Description | Aliases |
|----------|-------|-------------|---------|
| Signed integers | `i8`, `i16`, `i32`, `i64` | 8, 16, 32, and 64-bit signed integers | `int8`, `int16`, `int32`, `int64` |
| Unsigned integers | `u1`, `u8`, `u16`, `u32`, `u64` | 1, 8, 16, 32, and 64-bit unsigned integers | `uint1`, `uint8`, `uint16`, `uint32`, `uint64` |
| Floating-point | `f16`, `f32`, `f64` | 16, 32, and 64-bit floating-point numbers | `float16`, `float32`, `float64` |

**Default Type Configuration**

The runtime maintains default types for integers and floating-point numbers, configured via `ti.init()`:

```python
ti.init(default_fp=ti.f32, default_ip=ti.i32)
```

The `PyTaichi` runtime class manages these defaults:

```python
# From PyTaichi.__init__()
self.default_fp = f32
self.default_ip = i32  
self.default_up = u32
```

Sources: [python/taichi/__init__.py:10-11](), [python/taichi/lang/impl.py:333-384](), [python/taichi/types/primitive_types.py]()

### Matrix and Vector Types

The `Matrix` class provides 2D rectangular arrays with scalar entries, while `Vector` is a specialized single-column matrix:

**Matrix Class Structure**

```mermaid
classDiagram
    class Matrix {
        +n: int
        +m: int
        +ndim: int
        +entries: ndarray
        +__init__(arr, dt)
        +cast(dtype)
        +transpose()
        +inverse()
        +determinant()
        +norm()
        +normalized()
    }
    
    class Vector {
        +cross(other)
        +dot(other)
        +normalized()
    }
    
    class TaichiOperations {
        +__add__(other)
        +__mul__(other)
        +__matmul__(other)
        +__getitem__(key)
    }
    
    Matrix --|> TaichiOperations
    Vector --|> Matrix
```

**Key Matrix Operations:**
- Element access: `matrix[i, j]` or `vector[i]`
- Matrix multiplication: `A @ B` 
- Element-wise operations: `A + B`, `A * B`
- Linear algebra: `A.transpose()`, `A.inverse()`, `A.determinant()`
- Vector operations: `v.norm()`, `v.normalized()`, `v.cross(w)`

**Static Construction Methods:**
- `ti.Matrix.zero(dt, n, m)` - Zero-filled matrix
- `ti.Matrix.one(dt, n, m)` - One-filled matrix  
- `ti.Matrix.identity(dt, n)` - Identity matrix
- `ti.Matrix.unit(n, i, dt)` - Unit vector

Sources: [python/taichi/lang/matrix.py:204-797](), [python/taichi/lang/common_ops.py:7-227]()

### Struct Types

The `Struct` class provides dictionary-like data structures for organizing related data:

**Struct Features:**
- Dictionary-like member access: `struct.member` or `struct['member']`
- Support for nested structures and methods
- Conversion to/from Python dictionaries
- Field creation for arrays of structs

**Basic Usage:**
```python
# Creating a struct
point = ti.Struct(x=1.0, y=2.0, z=3.0)

# Accessing members  
pos_x = point.x
point['y'] = 4.0

# Nested structs
sphere = ti.Struct(center=point, radius=1.0)
```

**Struct Implementation:**

```mermaid
classDiagram
    class Struct {
        -__entries: dict
        -__methods: dict
        +keys: list
        +items: dict_items
        +__init__(*args, **kwargs)
        +__getitem__(key)
        +__setitem__(key, value)
        +to_dict()
    }
    
    class StructType {
        +members: dict
        +methods: dict
        +field(shape, layout)
        +from_taichi_object(obj)
    }
    
    Struct --> StructType : "creates type"
```

Sources: [python/taichi/lang/struct.py:22-228](), [python/taichi/lang/struct.py:229-500]()

### Template and Reference Types

Taichi provides special type annotations for advanced use cases:

**Template Types:**
- `ti.template()` - For generic programming, allows any type to be passed
- Used for kernel parameters that can accept different types
- Enables compile-time specialization

**Reference Types:**
- `ti.types.RefType` - Creates references to memory locations
- Enables pass-by-reference semantics in functions
- Useful for functions that modify their arguments

Sources: [python/taichi/lang/kernel_impl.py:216-217](), [python/taichi/types/primitive_types.py]()

## Expressions and Operations

### Expression System

The `Expr` class represents all expressions in Taichi, serving as a wrapper around C++ expression objects with automatic type checking:

**Expression Class Architecture**

```mermaid
classDiagram
    class Expr {
        +ptr: C++Expr
        +dbg_info: DebugInfo
        +ptr_type_checked: bool
        +__init__(args, dbg_info, dtype)
        +is_tensor(): bool
        +is_struct(): bool
        +get_shape(): tuple
    }
    
    class TaichiOperations {
        +__add__(other)
        +__sub__(other)
        +__mul__(other)
        +__truediv__(other)
        +__eq__(other)
        +__lt__(other)
        +__and__(other)
    }
    
    class make_constant_expr {
        +make_constant_expr(val, dtype)
        +_check_in_range(npty, val)
        +_clamp_unsigned_to_range(npty, val)
    }
    
    Expr --|> TaichiOperations
    Expr --> make_constant_expr : "uses for constants"
```

**Expression Construction:**
- Constants: `Expr(42)`, `Expr(3.14)`
- From variables: `Expr(field[i, j])`
- From operations: `Expr(a + b)` 
- Matrix expressions: `Expr(matrix.to_list())`

Sources: [python/taichi/lang/expr.py:12-83](), [python/taichi/lang/expr.py:102-131]()

### Operator System

Taichi implements a comprehensive operator system through the `TaichiOperations` base class and specific operation functions:

**Operator Categories**

| Category | Operators | Implementation |
|----------|-----------|----------------|
| Arithmetic | `+`, `-`, `*`, `/`, `//`, `%`, `**` | `ops.add`, `ops.sub`, `ops.mul`, etc. |
| Comparison | `==`, `!=`, `<`, `>`, `<=`, `>=` | `ops.cmp_eq`, `ops.cmp_lt`, etc. |
| Bitwise | `&`, `\|`, `^`, `<<`, `>>`, `~` | `ops.bit_and`, `ops.bit_or`, etc. |
| Assignment | `+=`, `-=`, `*=`, `/=` | `ops.atomic_add`, writeback operations |

**Operation Implementation Pattern:**

```mermaid
flowchart LR
    UserCode["a + b"]
    TaichiOps["TaichiOperations.__add__"]
    OpFunction["ops.add(a, b)"]
    BinaryOp["_binary_operation"]
    CppExpr["C++ expression creation"]
    
    UserCode --> TaichiOps
    TaichiOps --> OpFunction  
    OpFunction --> BinaryOp
    BinaryOp --> CppExpr
```

**Special Operations:**
- `ti.cast(obj, dtype)` - Explicit type conversion
- `ti.bit_cast(obj, dtype)` - Bitwise reinterpretation
- Atomic operations: `ti.atomic_add`, `ti.atomic_max`, etc.
- Mathematical functions: `ti.sin`, `ti.cos`, `ti.sqrt`, etc.

Sources: [python/taichi/lang/common_ops.py:7-227](), [python/taichi/lang/ops.py:48-1050]()

### Mathematical Operations

Taichi provides extensive mathematical operations through the `ti.math` module and built-in functions:

**Core Math Functions:**

```mermaid
mindmap
  root)Math Operations(
    Basic
      sin, cos, tan
      asin, acos, atan2
      exp, log, sqrt
      abs, floor, ceil, round
    Advanced
      pow, rsqrt, frexp
      degrees, radians
      clamp, mix, step
    Vector/Matrix
      cross, dot
      normalize, length
      determinant, inverse
      transpose, trace
    Constants
      pi, e, inf, nan
```

**Vector and Matrix Operations:**
- Vector creation: `ti.math.vec2`, `ti.math.vec3`, `ti.math.vec4`
- Matrix creation: `ti.math.mat2`, `ti.math.mat3`, `ti.math.mat4`
- Cross product: `v1.cross(v2)`  
- Dot product: `v1.dot(v2)`
- Matrix multiplication: `A @ B` or `ti.math.matmul(A, B)`

**Type-Generic Operations:**
Many operations work element-wise on both scalars and compound types:
```python
# Works with scalars
result = ti.sin(0.5)

# Works with vectors/matrices  
vec_result = ti.sin(ti.math.vec3(0.1, 0.2, 0.3))
```

Sources: [python/taichi/math/mathimpl.py:1-635](), [python/taichi/lang/ops.py:175-1050]()

## Programming Constructs

### Kernels and Functions

Taichi provides three types of callable constructs for organizing code:

**Function Types and Their Uses**

```mermaid
flowchart TD
    subgraph "Callable Types"
        Kernel["@ti.kernel<br/>Entry Points"]
        Function["@ti.func<br/>Inlined Functions"] 
        RealFunction["@ti.real_func<br/>Compiled Functions"]
        PyFunction["@ti.pyfunc<br/>Hybrid Functions"]
    end
    
    subgraph "Execution Context"
        PythonScope["Python Scope<br/>Host execution"]
        TaichiScope["Taichi Scope<br/>Device execution"]
    end
    
    subgraph "Compilation"
        JITCompile["JIT Compilation"]
        Inline["Function Inlining"]
        Template["Template Instantiation"]
    end
    
    PythonScope --> Kernel
    Kernel --> TaichiScope
    TaichiScope --> Function
    TaichiScope --> RealFunction
    
    Kernel --> JITCompile
    Function --> Inline
    RealFunction --> JITCompile
    PyFunction --> Template
```

**@ti.kernel - Entry Points:**
- Called from Python scope
- Can have arguments and return values
- JIT compiled per argument signature
- Cannot be called from other kernels

**@ti.func - Inlined Functions:**
- Only callable within Taichi scope
- Always inlined at call site
- No function call overhead
- Support template parameters

**@ti.real_func - Compiled Functions:**
- Generate actual function calls
- Support recursion and function pointers
- Higher compilation overhead
- Cannot be used in gradient computation

**@ti.pyfunc - Hybrid Functions:**
- Can be called from both Python and Taichi scope
- Executes as Python when called from Python
- Gets compiled when called from Taichi scope

Sources: [python/taichi/lang/kernel_impl.py:54-93](), [python/taichi/lang/kernel_impl.py:200-374]()

### Kernel and Function Implementation

**Kernel Class Structure:**

```mermaid
classDiagram
    class Kernel {
        +func: function
        +kernel_counter: int
        +autodiff_mode: AutodiffMode
        +arguments: list
        +template_slot_locations: list
        +compiled_kernels: dict
        +__call__(*args, **kwargs)
        +extract_arguments()
    }
    
    class Func {
        +func: function
        +func_id: int
        +compiled: dict
        +is_real_function: bool
        +arguments: list
        +taichi_functions: dict
        +__call__(*args, **kwargs)
        +do_compile(key, args, arg_features)
    }
    
    class TaichiCallableTemplateMapper {
        +arguments: list
        +template_slot_locations: list
        +mapping: dict
        +lookup(args)
        +extract_arg(arg, anno, arg_name)
    }
    
    Kernel --> TaichiCallableTemplateMapper : "uses for templating"
    Func --> TaichiCallableTemplateMapper : "uses for templating"
```

**Argument Processing:**
Both kernels and functions support typed arguments with template specialization:

```python
# Template arguments use ti.template()
@ti.kernel
def process_field(field: ti.template(), multiplier: ti.f32):
    for I in ti.grouped(field):
        field[I] *= multiplier

# Typed arguments  
@ti.kernel  
def compute(n: ti.i32, dt: ti.f32) -> ti.f32:
    result = 0.0
    for i in range(n):
        result += dt * i
    return result
```

Sources: [python/taichi/lang/kernel_impl.py:533-861](), [python/taichi/lang/kernel_impl.py:376-516]()

## Control Flow

Taichi supports standard control flow constructs with some specialized extensions for parallel programming.

### Conditional Statements

Standard Python if-elif-else statements work within Taichi kernels and functions:

```python
@ti.kernel
def conditional_example(x: ti.f32) -> ti.f32:
    if x > 0:
        result = ti.sqrt(x)
    elif x == 0:
        result = 0.0
    else:
        result = -ti.sqrt(-x)
    return result
```

**Static Conditionals:**
For compile-time branching, use `ti.static()`:

```python
@ti.kernel
def static_conditional():
    if ti.static(some_compile_time_constant):
        # This branch is eliminated at compile time if condition is False
        expensive_computation()
```

### Loop Constructs

Taichi provides several loop types optimized for different use cases:

**Loop Types and Usage**

```mermaid
flowchart TD
    subgraph "Loop Types"
        RangeFor["Range Loops<br/>for i in range(n)"]
        NdrangeFor["Ndrange Loops<br/>for i, j in ti.ndrange(n, m)"]
        FieldFor["Field Loops<br/>for i, j in field"]
        GroupedFor["Grouped Loops<br/>for I in ti.grouped(field)"]
        WhileLoop["While Loops<br/>while condition"]
    end
    
    subgraph "Execution Model"
        Serial["Serial Execution"]
        Parallel["Parallel Execution"]
        StructFor["Struct-for Optimization"]
    end
    
    subgraph "Iteration Pattern"
        Linear["Linear Iteration"]
        MultiDim["Multi-dimensional"]
        Sparse["Sparse Iteration"]
    end
    
    RangeFor --> Parallel
    NdrangeFor --> Parallel
    FieldFor --> StructFor
    GroupedFor --> StructFor
    WhileLoop --> Serial
    
    RangeFor --> Linear
    NdrangeFor --> MultiDim
    FieldFor --> Sparse
    GroupedFor --> Sparse
```

**1. Range Loops - Serial/Parallel Iteration:**
```python
# Serial execution
for i in range(n):
    # Sequential execution
    
# Parallel execution (automatic)
@ti.kernel
def parallel_range():
    for i in range(1000):  # Automatically parallelized
        result[i] = compute(i)
```

**2. Ndrange Loops - Multi-dimensional Parallel:**
```python
# 2D iteration
for i, j in ti.ndrange(width, height):
    image[i, j] = process_pixel(i, j)

# 3D iteration with different bounds  
for i, j, k in ti.ndrange((0, nx), (0, ny), (0, nz)):
    field[i, j, k] = compute_3d(i, j, k)
```

**3. Field Loops - Struct-for Optimization:**
```python
# Iterate over active elements in field
for i, j in field:
    field[i, j] += 1.0

# Grouped access for convenience
for I in ti.grouped(field):
    field[I] *= 2.0
```

**4. Loop Configuration:**
Advanced loops support configuration options:

```python
@ti.kernel
def configured_loop():
    for i in range(n):
        ti.loop_config(serialize=True)  # Force serial execution
        # Loop body
```

Sources: [python/taichi/lang/ast/ast_transformer.py:1047-1180](), [python/taichi/lang/_ndrange.py](), [python/taichi/lang/impl.py:121-137]()

### Advanced Control Flow

**Break and Continue:**
Supported within loops with some restrictions:

```python
@ti.kernel
def break_continue_example():
    for i in range(100):
        if i % 2 == 0:
            continue
        if i > 50:
            break
        process(i)
```

**Static Control Flow:**
For compile-time control flow using `ti.static()`:

```python
@ti.kernel  
def static_unroll():
    for i in ti.static(range(4)):  # Unrolled at compile time
        # Loop body duplicated 4 times
        process_component(i)
```

**Assertions:**
Runtime and compile-time assertions:

```python
@ti.kernel
def with_assertions(x: ti.f32):
    ti.static_assert(x > 0, "x must be positive")  # Compile-time
    assert x < 100, "x too large"  # Runtime
```

Sources: [python/taichi/lang/ast/ast_transformer.py:967-1046](), [python/taichi/lang/impl.py:520-553]()

## Scoping and Execution Model

Taichi operates with two distinct execution contexts, each with different capabilities and restrictions.

### Python Scope vs Taichi Scope

**Scope Distinction and Interactions**

```mermaid
flowchart TB
    subgraph "Python Scope - Host Execution"
        PythonCode["Python Code<br/>Regular Python"]
        LibraryImports["Library Imports<br/>numpy, matplotlib, etc."]
        FieldCreation["Field Creation<br/>ti.field(), ti.ndarray()"]
        KernelCall["Kernel Invocation<br/>kernel()"]
        DataVis["Data Visualization<br/>field.to_numpy()"]
    end
    
    subgraph "Taichi Scope - Device Execution"  
        KernelCode["@ti.kernel<br/>Entry Point"]
        FuncCode["@ti.func<br/>Helper Functions"]
        FieldAccess["Field Access<br/>field[i, j]"]
        ParallelLoops["Parallel Loops<br/>for i in range(n)"]
        MathOps["Math Operations<br/>ti.sin(), ti.cos()"]
    end
    
    subgraph "Runtime System"
        PyTaichiRuntime["PyTaichi Runtime<br/>impl.get_runtime()"]
        CompilationCache["Compilation Cache<br/>compiled_kernels"]
        TypeSystem["Type System<br/>expr_init(), type checking"]
    end
    
    PythonCode --> FieldCreation
    FieldCreation --> PyTaichiRuntime
    PythonCode --> KernelCall
    KernelCall --> KernelCode
    
    KernelCode --> FuncCode
    KernelCode --> FieldAccess
    KernelCode --> ParallelLoops
    KernelCode --> MathOps
    
    KernelCode --> CompilationCache
    FuncCode --> TypeSystem
    
    KernelCode --> DataVis
    DataVis --> PythonCode
```

**Python Scope Characteristics:**
- Full Python language support
- Library imports and standard Python operations
- Field and ndarray creation/initialization
- Kernel invocation and data visualization
- No performance optimization or compilation

**Taichi Scope Characteristics:**
- JIT compiled for target hardware
- Restricted Python subset
- Parallel execution by default
- Type checking and optimization
- No arbitrary Python function calls

**Scope Detection and Enforcement:**

The runtime tracks the current execution context:

```python
class PyTaichi:
    def __init__(self):
        self.inside_kernel = False
        self.compiling_callable = None
        # Other initialization...

def inside_kernel():
    return pytaichi.inside_kernel
```

Functions enforce scope restrictions:

```python
def __call__(self, *args, **kwargs):
    if not impl.inside_kernel():
        if not self.pyfunc:
            raise TaichiSyntaxError("Taichi functions cannot be called from Python-scope.")
        return self.func(*args)
    # Handle Taichi scope execution...
```

Sources: [python/taichi/lang/impl.py:321-556](), [python/taichi/lang/kernel_impl.py:222-251]()

### Variable Initialization and Expression Handling

**Expression Initialization System:**

The `expr_init()` function handles initialization of variables and expressions in Taichi scope:

```python
@taichi_scope  
def expr_init(rhs):
    if rhs is None:
        return Expr(get_runtime().compiling_callable.ast_builder()
                   .expr_alloca(_ti_core.DebugInfo(get_runtime().get_current_src_info())))
    if isinstance(rhs, Matrix) and (hasattr(rhs, "_DIM")):
        return Matrix(*rhs.to_list(), ndim=rhs.ndim)
    if isinstance(rhs, Matrix):
        return make_matrix(rhs.to_list())
    # Handle other types...
    return Expr(get_runtime().compiling_callable.ast_builder()
               .expr_var(Expr(rhs).ptr, _ti_core.DebugInfo(get_runtime().get_current_src_info())))
```

**Special Scope Functions:**
- `ti.static()` - Forces compile-time evaluation
- `ti.static_print()` - Compile-time printing  
- `ti.static_assert()` - Compile-time assertions

These functions enable metaprogramming within the Taichi scope:

```python
@ti.kernel
def metaprogramming_example():
    ti.static_print("This prints at compile time")
    
    for i in ti.static(range(4)):  # Unrolled loop
        process_component(i)
        
    ti.static_assert(BUFFER_SIZE > 0, "Buffer size must be positive")
```

Sources: [python/taichi/lang/impl.py:74-118](), [python/taichi/lang/impl.py:520-553]()

## AST Transformation and Code Analysis

### AST Processing Pipeline

Taichi processes Python code through a sophisticated AST transformation system that converts Python syntax into Taichi's internal representation:

**AST Transformation Flow**

```mermaid
flowchart TD
    subgraph "Python AST Processing"
        PythonAST["Python AST<br/>ast.parse()"]
        ASTTransformer["ASTTransformer<br/>AST visitor pattern"]
        BuilderContext["BuilderContext<br/>Variable scoping"]
    end
    
    subgraph "Node Processing"
        BuildName["build_Name<br/>Variable resolution"]
        BuildCall["build_Call<br/>Function calls"] 
        BuildAssign["build_Assign<br/>Variable assignment"]
        BuildSubscript["build_Subscript<br/>Array indexing"]
        BuildFor["build_For<br/>Loop constructs"]
    end
    
    subgraph "Expression Generation"
        ExprCreation["Expr creation<br/>C++ expression objects"]
        TypeChecking["Type checking<br/>Runtime type validation"]
        IRGeneration["IR generation<br/>Frontend IR nodes"]
    end
    
    PythonAST --> ASTTransformer
    ASTTransformer --> BuilderContext
    
    ASTTransformer --> BuildName
    ASTTransformer --> BuildCall
    ASTTransformer --> BuildAssign
    ASTTransformer --> BuildSubscript
    ASTTransformer --> BuildFor
    
    BuildName --> ExprCreation
    BuildCall --> ExprCreation
    BuildAssign --> ExprCreation
    BuildSubscript --> IRGeneration
    BuildFor --> IRGeneration
    
    ExprCreation --> TypeChecking
    TypeChecking --> IRGeneration
```

**Key AST Node Handlers:**

The `ASTTransformer` class provides static methods for handling different AST node types:

```python
class ASTTransformer(Builder):
    @staticmethod  
    def build_Name(ctx, node):
        # Variable name resolution
        node.ptr = ctx.get_var_by_name(node.id)
        
    @staticmethod
    def build_Call(ctx, node):
        # Function call processing
        # Handles ti.func calls, built-ins, type conversions
        
    @staticmethod  
    def build_Assign(ctx, node):
        # Assignment statement processing
        # Supports tuple unpacking, static assignment
        
    @staticmethod
    def build_Subscript(ctx, node):
        # Array/field indexing
        # Handles field[i,j], matrix[i], slicing
```

**Variable Scoping and Context:**

The transformation process maintains variable scopes and context information:

```python
class ASTTransformerContext:
    def __init__(self, excluded_parameters=(), is_kernel=True, 
                 func=None, arg_features=None, global_vars=None):
        self.excluded_parameters = excluded_parameters
        self.is_kernel = is_kernel
        self.func = func
        self.global_vars = global_vars or {}
        # Scoping and variable management...
```

Sources: [python/taichi/lang/ast/ast_transformer.py:69-1300](), [python/taichi/lang/ast/ast_transformer_utils.py]()

## Summary

Taichi's core language features provide a powerful and flexible foundation for high-performance numerical computation. The language seamlessly integrates with Python while enabling efficient compilation to various hardware targets. Key features include:

1. A rich type system with primitive and compound types
2. Expression and operator system with static type checking
3. Kernels and functions for code organization and reuse
4. Control flow constructs like if statements and loops
5. A sophisticated compilation pipeline that transforms Python code to efficient machine code

These features enable Taichi to combine the ease of use of Python with the performance of low-level languages, making it suitable for a wide range of applications in computer graphics, scientific computing, and machine learning.

Sources: [python/taichi/lang/impl.py](), [python/taichi/lang/kernel_impl.py](), [taichi/ir/frontend_ir.h](), [taichi/transforms/compile_to_offloads.cpp]()

---

# Page: Fields and Data Structures

# Fields and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/taichi/_snode/fields_builder.py](python/taichi/_snode/fields_builder.py)
- [python/taichi/lang/__init__.py](python/taichi/lang/__init__.py)
- [python/taichi/lang/ast/ast_transformer.py](python/taichi/lang/ast/ast_transformer.py)
- [python/taichi/lang/common_ops.py](python/taichi/lang/common_ops.py)
- [python/taichi/lang/expr.py](python/taichi/lang/expr.py)
- [python/taichi/lang/impl.py](python/taichi/lang/impl.py)
- [python/taichi/lang/kernel_arguments.py](python/taichi/lang/kernel_arguments.py)
- [python/taichi/lang/kernel_impl.py](python/taichi/lang/kernel_impl.py)
- [python/taichi/lang/matrix.py](python/taichi/lang/matrix.py)
- [python/taichi/lang/ops.py](python/taichi/lang/ops.py)
- [python/taichi/lang/snode.py](python/taichi/lang/snode.py)
- [python/taichi/lang/struct.py](python/taichi/lang/struct.py)
- [python/taichi/lang/util.py](python/taichi/lang/util.py)
- [taichi/analysis/bls_analyzer.cpp](taichi/analysis/bls_analyzer.cpp)
- [taichi/analysis/bls_analyzer.h](taichi/analysis/bls_analyzer.h)
- [taichi/analysis/value_diff.cpp](taichi/analysis/value_diff.cpp)
- [taichi/codegen/llvm/struct_llvm.cpp](taichi/codegen/llvm/struct_llvm.cpp)
- [taichi/ir/snode.cpp](taichi/ir/snode.cpp)
- [taichi/ir/snode.h](taichi/ir/snode.h)
- [taichi/ir/type_utils.cpp](taichi/ir/type_utils.cpp)
- [taichi/ir/type_utils.h](taichi/ir/type_utils.h)
- [taichi/program/snode_expr_utils.cpp](taichi/program/snode_expr_utils.cpp)
- [taichi/program/snode_expr_utils.h](taichi/program/snode_expr_utils.h)
- [taichi/struct/struct.cpp](taichi/struct/struct.cpp)
- [taichi/struct/struct.h](taichi/struct/struct.h)
- [taichi/transforms/insert_scratch_pad.cpp](taichi/transforms/insert_scratch_pad.cpp)
- [tests/cpp/analysis/bls_analyzer_test.cpp](tests/cpp/analysis/bls_analyzer_test.cpp)
- [tests/cpp/analysis/value_diff_test.cpp](tests/cpp/analysis/value_diff_test.cpp)
- [tests/cpp/codegen/refine_coordinates_test.cpp](tests/cpp/codegen/refine_coordinates_test.cpp)
- [tests/cpp/struct/fake_struct_compiler.h](tests/cpp/struct/fake_struct_compiler.h)
- [tests/cpp/transforms/make_block_local_test.cpp](tests/cpp/transforms/make_block_local_test.cpp)
- [tests/cpp/transforms/scalar_pointer_lowerer_test.cpp](tests/cpp/transforms/scalar_pointer_lowerer_test.cpp)
- [tests/python/test_basics.py](tests/python/test_basics.py)
- [tests/python/test_custom_struct.py](tests/python/test_custom_struct.py)
- [tests/python/test_element_wise.py](tests/python/test_element_wise.py)
- [tests/python/test_linalg.py](tests/python/test_linalg.py)
- [tests/python/test_print.py](tests/python/test_print.py)
- [tests/python/test_scalar_op.py](tests/python/test_scalar_op.py)
- [tests/python/test_ssa.py](tests/python/test_ssa.py)
- [tests/python/test_struct.py](tests/python/test_struct.py)

</details>



This page documents Taichi's field system and data structures, which are the primary mechanisms for storing and manipulating data in Taichi programs. Fields are Taichi's abstraction for arrays that can be accessed by Taichi kernels, while data structures like matrices and structs provide higher-level organization of data.

For information about NDArrays, which provide interoperability with external array libraries like NumPy, see [NDArrays](#2.2). For information about sparse data structures, see [Sparse Data Structures](#2.3).

## Field Basics

A field in Taichi is an N-dimensional array that can be accessed by Taichi kernels. Fields are created using the `ti.field()` function, which takes a data type and optionally a shape.

```python
# Create a 2D field of 32-bit floats with shape (128, 128)
x = ti.field(ti.f32, shape=(128, 128))

# Create a field without specifying shape (must be placed later)
y = ti.field(ti.f32)
ti.root.dense(ti.i, 128).dense(ti.j, 128).place(y)
```

Fields can be accessed in Taichi kernels using indexing syntax:

```python
@ti.kernel
def fill():
    for i, j in x:  # Iterate over all elements in x
        x[i, j] = i + j
```

Sources: [python/taichi/lang/impl.py:769-814](python/taichi/lang/impl.py:769-814), [python/taichi/lang/impl.py:713-768](python/taichi/lang/impl.py:713-768)

## Field Memory Layout

### SNode Tree

Fields in Taichi are organized in a hierarchical tree structure called the SNode tree (Structural Node tree). Each SNode represents a level in the hierarchy and defines how data is laid out in memory.

```mermaid
graph TD
    subgraph "SNode Tree"
        Root["Root SNode"]
        Dense1["Dense SNode (i)"]
        Dense2["Dense SNode (j)"]
        Field["Field Data"]
        
        Root --> Dense1
        Dense1 --> Dense2
        Dense2 --> Field
    end
```

The SNode tree is constructed using the `ti.root` object, which is the root of the tree. Various types of SNodes can be added to the tree to define the memory layout:

- `dense`: Contiguous memory layout
- `pointer`: Dynamic sparse storage
- `dynamic`: Dynamic array with variable length
- `bitmasked`: Memory-efficient sparse storage with bit masks

Sources: [python/taichi/lang/snode.py:10-332](python/taichi/lang/snode.py:10-332), [taichi/ir/snode.h:59-332](taichi/ir/snode.h:59-332), [taichi/ir/snode.cpp:14-125](taichi/ir/snode.cpp:14-125)

### Field Placement

Fields are placed in the SNode tree using the `place()` method:

```python
# Place a single field
ti.root.dense(ti.i, 128).place(x)

# Place multiple fields together (Array of Structures layout)
ti.root.dense(ti.i, 128).place(x, y)

# Place fields in different parts of the tree (Structure of Arrays layout)
ti.root.dense(ti.i, 128).place(x)
ti.root.dense(ti.i, 128).place(y)
```

Sources: [python/taichi/lang/snode.py:114-143](python/taichi/lang/snode.py:114-143), [python/taichi/lang/impl.py:642-768](python/taichi/lang/impl.py:642-768)

## Field Creation and Placement Process

The following diagram illustrates the process of creating and placing a field in Taichi:

```mermaid
sequenceDiagram
    participant User
    participant Field as "ti.field()"
    participant Root as "ti.root"
    participant SNode as "SNode Tree"
    participant Runtime as "Taichi Runtime"
    
    User->>Field: Create field with dtype
    Field->>Runtime: Register field
    User->>Root: Define layout with dense/pointer/etc.
    Root->>SNode: Create SNode structure
    User->>SNode: place(field)
    SNode->>Runtime: Allocate memory for field
    Runtime->>Field: Set field shape and layout
```

Sources: [python/taichi/lang/impl.py:713-768](python/taichi/lang/impl.py:713-768), [python/taichi/lang/snode.py:114-143](python/taichi/lang/snode.py:114-143), [python/taichi/_snode/fields_builder.py:14-100](python/taichi/_snode/fields_builder.py:14-100)

## Matrix and Vector Fields

Taichi supports matrix and vector fields, which are fields of matrix or vector elements. These are created using the `ti.Matrix.field()` or `ti.Vector.field()` functions:

```python
# Create a 2D field of 3x3 matrices
mat_field = ti.Matrix.field(3, 3, dtype=ti.f32, shape=(128, 128))

# Create a 2D field of 3D vectors
vec_field = ti.Vector.field(3, dtype=ti.f32, shape=(128, 128))
```

Matrix and vector fields can be accessed and manipulated in Taichi kernels:

```python
@ti.kernel
def compute():
    for i, j in mat_field:
        mat_field[i, j] = ti.Matrix([[i, i+1, i+2], 
                                     [j, j+1, j+2], 
                                     [i+j, i+j+1, i+j+2]])
        vec_field[i, j] = ti.Vector([i, j, i+j])
```

Sources: [python/taichi/lang/matrix.py:816-893](python/taichi/lang/matrix.py:816-893), [python/taichi/lang/matrix.py:206-813](python/taichi/lang/matrix.py:206-813)

### Matrix Field Implementation

Matrix fields are implemented as a collection of scalar fields, one for each element of the matrix:

```mermaid
graph TD
    subgraph "Matrix Field Implementation"
        MatField["Matrix Field"]
        ScalarField1["Scalar Field [0,0]"]
        ScalarField2["Scalar Field [0,1]"]
        ScalarField3["Scalar Field [1,0]"]
        ScalarField4["Scalar Field [1,1]"]
        
        MatField --> ScalarField1
        MatField --> ScalarField2
        MatField --> ScalarField3
        MatField --> ScalarField4
    end
```

Sources: [python/taichi/lang/matrix.py:816-893](python/taichi/lang/matrix.py:816-893), [python/taichi/lang/field.py:1-100](python/taichi/lang/field.py:1-100)

## Struct Fields

Taichi also supports struct fields, which are fields of custom struct elements. Structs are defined using the `ti.Struct` class and struct fields are created using the `ti.Struct.field()` function:

```python
# Define a struct type
vec3 = ti.types.vector(3, ti.f32)
sphere_type = {"center": vec3, "radius": float}

# Create a field of structs
spheres = ti.Struct.field(sphere_type, shape=(128,))
```

Struct fields can be accessed and manipulated in Taichi kernels:

```python
@ti.kernel
def init_spheres():
    for i in spheres:
        spheres[i].center = ti.Vector([i, i, i])
        spheres[i].radius = i * 0.1
```

Sources: [python/taichi/lang/struct.py:22-228](python/taichi/lang/struct.py:22-228), [python/taichi/lang/struct.py:229-400](python/taichi/lang/struct.py:229-400)

### Struct Field Implementation

Struct fields are implemented as a collection of fields, one for each member of the struct:

```mermaid
graph TD
    subgraph "Struct Field Implementation"
        StructField["Struct Field"]
        MemberField1["Member Field 'center'"]
        MemberField2["Member Field 'radius'"]
        
        StructField --> MemberField1
        StructField --> MemberField2
    end
```

Sources: [python/taichi/lang/struct.py:229-400](python/taichi/lang/struct.py:229-400)

## Field Operations

Fields support various operations in Taichi kernels:

### Element Access

```python
# Access a single element
x[i, j] = 1.0

# Access a matrix element
mat_field[i, j][0, 1] = 2.0

# Access a struct member
spheres[i].radius = 1.0
```

Sources: [python/taichi/lang/impl.py:187-306](python/taichi/lang/impl.py:187-306)

### Iteration

```python
# Iterate over all elements in a field
for i, j in x:
    x[i, j] = i + j

# Iterate over a subset of elements
for i, j in ti.ndrange(10, 20):
    x[i, j] = i + j
```

Sources: [python/taichi/lang/kernel_impl.py:1-100](python/taichi/lang/kernel_impl.py:1-100), [python/taichi/lang/ast/ast_transformer.py:121-180](python/taichi/lang/ast/ast_transformer.py:121-180)

### Atomic Operations

```python
# Atomic add
x[i, j] += 1.0

# Atomic max
ti.atomic_max(x[i, j], 10.0)
```

Sources: [python/taichi/lang/ops.py:1-100](python/taichi/lang/ops.py:1-100), [python/taichi/lang/common_ops.py:117-130](python/taichi/lang/common_ops.py:117-130)

## Field Metadata and Runtime Management

Fields are managed by the Taichi runtime, which keeps track of their metadata and memory allocation. The following diagram illustrates the relationship between fields, SNodes, and the runtime:

```mermaid
graph TD
    subgraph "Taichi Runtime"
        Program["Program"]
        FieldsBuilder["FieldsBuilder"]
        SNodeTree["SNode Tree"]
        Memory["Memory Allocator"]
    end
    
    subgraph "User Code"
        Field["Field"]
        MatrixField["Matrix Field"]
        StructField["Struct Field"]
    end
    
    Field --> FieldsBuilder
    MatrixField --> FieldsBuilder
    StructField --> FieldsBuilder
    
    FieldsBuilder --> SNodeTree
    SNodeTree --> Memory
    Program --> FieldsBuilder
    Program --> SNodeTree
    Program --> Memory
```

Sources: [python/taichi/lang/impl.py:321-500](python/taichi/lang/impl.py:321-500), [python/taichi/_snode/fields_builder.py:14-100](python/taichi/_snode/fields_builder.py:14-100)

## Field Gradients for Automatic Differentiation

Fields can be created with gradient fields for automatic differentiation by setting the `needs_grad` parameter to `True`:

```python
# Create a field with gradient
x = ti.field(ti.f32, shape=(128, 128), needs_grad=True)

# Access the gradient field
x_grad = x.grad
```

The gradient field has the same shape and layout as the original field and is automatically updated during gradient computation.

Sources: [python/taichi/lang/impl.py:676-707](python/taichi/lang/impl.py:676-707), [python/taichi/lang/snode.py:145-159](python/taichi/lang/snode.py:145-159)

## Field Memory Layout Options

### Array of Structures (AOS) vs. Structure of Arrays (SOA)

Taichi supports both Array of Structures (AOS) and Structure of Arrays (SOA) memory layouts:

```python
# AOS layout: x and y are interleaved in memory
ti.root.dense(ti.i, 128).place(x, y)

# SOA layout: x and y are stored separately
ti.root.dense(ti.i, 128).place(x)
ti.root.dense(ti.i, 128).place(y)
```

The choice of layout can significantly impact performance depending on the access patterns of your kernels.

Sources: [python/taichi/lang/snode.py:114-143](python/taichi/lang/snode.py:114-143), [python/taichi/lang/matrix.py:816-893](python/taichi/lang/matrix.py:816-893)

### Custom Memory Layout with SNode Tree

The SNode tree allows for complex memory layouts beyond simple dense arrays:

```python
# Hierarchical layout: 8x8 blocks of 16x16 elements
ti.root.dense(ti.ij, (8, 8)).dense(ti.ij, (16, 16)).place(x)

# Sparse layout with dynamic allocation
ti.root.pointer(ti.ij, (8, 8)).dense(ti.ij, (16, 16)).place(x)
```

Sources: [python/taichi/lang/snode.py:26-54](python/taichi/lang/snode.py:26-54), [taichi/ir/snode.cpp:37-125](taichi/ir/snode.cpp:37-125)

## Field Type System

Taichi's type system supports various primitive types and compound types for fields:

### Primitive Types

- Integer types: `ti.i8`, `ti.i16`, `ti.i32`, `ti.i64`, `ti.u8`, `ti.u16`, `ti.u32`, `ti.u64`
- Floating-point types: `ti.f16`, `ti.f32`, `ti.f64`
- Boolean type: `ti.u1`

### Compound Types

- Vector types: `ti.types.vector(n, dtype)`
- Matrix types: `ti.types.matrix(n, m, dtype)`
- Struct types: Custom structures defined with `ti.Struct`

Sources: [python/taichi/types/primitive_types.py:1-100](python/taichi/types/primitive_types.py:1-100), [taichi/ir/type_utils.h:1-50](taichi/ir/type_utils.h:1-50), [taichi/ir/type_utils.cpp:5-20](taichi/ir/type_utils.cpp:5-20)

## Field Examples

### Basic Field Example

```python
import taichi as ti
ti.init()

# Create a 2D field
x = ti.field(ti.f32, shape=(128, 128))

@ti.kernel
def fill():
    for i, j in x:
        x[i, j] = i * j

fill()
print(x[10, 20])  # Output: 200.0
```

### Matrix Field Example

```python
import taichi as ti
ti.init()

# Create a field of 3x3 matrices
mat = ti.Matrix.field(3, 3, dtype=ti.f32, shape=(10, 10))

@ti.kernel
def compute():
    for i, j in mat:
        for k in ti.static(range(3)):
            for l in ti.static(range(3)):
                mat[i, j][k, l] = i + j + k + l

compute()
print(mat[2, 3])  # Output: a 3x3 matrix
```

### Struct Field Example

```python
import taichi as ti
ti.init()

# Define a struct type
vec3 = ti.types.vector(3, ti.f32)
sphere_type = {"center": vec3, "radius": float}

# Create a field of structs
spheres = ti.Struct.field(sphere_type, shape=10)

@ti.kernel
def init():
    for i in spheres:
        spheres[i].center = ti.Vector([i, i, i])
        spheres[i].radius = i * 0.1

init()
print(spheres[5].center)  # Output: [5.0, 5.0, 5.0]
print(spheres[5].radius)  # Output: 0.5
```

Sources: [tests/python/test_linalg.py:11-29](tests/python/test_linalg.py:11-29), [tests/python/test_struct.py:7-44](tests/python/test_struct.py:7-44), [tests/python/test_custom_struct.py:9-36](tests/python/test_custom_struct.py:9-36)

## Summary

Taichi's field system provides a flexible and powerful way to define and manipulate data in Taichi programs. Fields can be of various types, including primitive types, matrices, vectors, and custom structs. The SNode tree allows for complex memory layouts, including dense, sparse, and hierarchical structures. Fields can be accessed and manipulated in Taichi kernels using familiar indexing syntax, and they support various operations such as element access, iteration, and atomic operations.

---

# Page: NDArrays

# NDArrays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/taichi/_kernels.py](python/taichi/_kernels.py)
- [python/taichi/lang/_ndarray.py](python/taichi/lang/_ndarray.py)
- [python/taichi/lang/field.py](python/taichi/lang/field.py)
- [taichi/program/ndarray.cpp](taichi/program/ndarray.cpp)
- [taichi/program/ndarray.h](taichi/program/ndarray.h)
- [tests/python/test_field.py](tests/python/test_field.py)
- [tests/python/test_ndarray.py](tests/python/test_ndarray.py)

</details>



NDArrays provide Taichi's interface for external array integration and memory interoperability with libraries like NumPy and PyTorch. They represent dense, multi-dimensional arrays that can be efficiently passed between Python and Taichi kernels without going through Taichi's SNode-based field system.

For information about Taichi's primary data structures that use SNodes for memory layout and sparse operations, see [Fields and Data Structures](#2.1). For sparse and dynamic data structures, see [Sparse Data Structures](#2.3).

## Overview and Design

NDArrays serve as Taichi's bridge to external array ecosystems, providing zero-copy interoperability with NumPy arrays and GPU memory. Unlike Fields, which are built on Taichi's SNode tree system and support advanced features like sparsity and hierarchical layouts, NDArrays are simpler dense array containers optimized for external integration.

```mermaid
graph TB
    subgraph "External Libraries"
        NumPy["numpy.ndarray"]
        PyTorch["torch.tensor"]
        ExternalMem["External GPU Memory"]
    end
    
    subgraph "Taichi NDArrays"
        ScalarNdarray["ScalarNdarray"]
        VectorNdarray["VectorNdarray"] 
        MatrixNdarray["MatrixNdarray"]
    end
    
    subgraph "Taichi Kernels"
        KernelArgs["@ti.kernel arguments"]
        KernelOps["Kernel operations"]
    end
    
    subgraph "Device Memory"
        DeviceAlloc["DeviceAllocation"]
        HostAccess["Host Access"]
    end
    
    NumPy --> ScalarNdarray
    PyTorch --> ScalarNdarray
    ExternalMem --> ScalarNdarray
    
    ScalarNdarray --> KernelArgs
    VectorNdarray --> KernelArgs
    MatrixNdarray --> KernelArgs
    
    KernelArgs --> KernelOps
    
    ScalarNdarray --> DeviceAlloc
    VectorNdarray --> DeviceAlloc
    MatrixNdarray --> DeviceAlloc
    
    DeviceAlloc --> HostAccess
```

Sources: [python/taichi/lang/_ndarray.py:12-28](), [taichi/program/ndarray.h:16-48](), [tests/python/test_ndarray.py:33-93]()

## NDArray Creation

### Scalar NDArrays

Scalar NDArrays contain primitive data types and are created using `ti.ndarray()`:

```python
# Create scalar ndarray
arr = ti.ndarray(ti.f32, shape=(1024, 768))
arr = ti.ndarray(dtype=ti.i32, shape=100)
```

The `ScalarNdarray` class handles scalar elements with properties `dtype`, `shape`, and `element_shape` (which returns empty tuple for scalars).

### Vector and Matrix NDArrays

Vector and Matrix NDArrays contain compound elements:

```python
# Vector ndarray - each element is a 3D vector
vec_arr = ti.Vector.ndarray(3, ti.f32, shape=(512, 256))

# Matrix ndarray - each element is a 2x3 matrix
mat_arr = ti.Matrix.ndarray(2, 3, ti.f32, shape=(128, 64))
```

These use specialized subclasses `VectorNdarray` and `MatrixNdarray` that extend the base `Ndarray` functionality with vector/matrix-specific operations.

Sources: [python/taichi/lang/_ndarray.py:237-244](), [tests/python/test_ndarray.py:52-92]()

## Memory Layout and External Integration

### Array-of-Structures Layout

NDArrays use Array-of-Structures (AOS) layout by default, where compound elements are stored contiguously:

```mermaid
graph LR
    subgraph "Memory Layout Concepts"
        AOS["AOS Layout<br/>(Array of Structures)"]
        TotalShape["total_shape()"]
        ElementShape["element_shape()"]
    end
    
    subgraph "External Interop"
        ToNumPy["to_numpy()"]
        FromNumPy["from_numpy()"]
        NumpyShape["numpy array shape"]
    end
    
    subgraph "Implementation Details"
        HostAccessor["NdarrayHostAccessor"]
        DeviceMemory["Device Memory"]
        Staging["Staging Buffers"]
    end
    
    AOS --> TotalShape
    ElementShape --> TotalShape
    TotalShape --> NumpyShape
    
    ToNumPy --> NumpyShape
    FromNumPy --> NumpyShape
    
    HostAccessor --> DeviceMemory
    DeviceMemory --> Staging
```

Sources: [taichi/program/ndarray.cpp:42-51](), [python/taichi/lang/_ndarray.py:84-95]()

### NumPy Interoperability

NDArrays provide seamless NumPy integration through `to_numpy()` and `from_numpy()` methods:

```python
# Convert to NumPy
np_array = ndarray.to_numpy()

# Load from NumPy  
ndarray.from_numpy(np_array)
```

The conversion process uses helper kernels defined in `_kernels.py` for efficient data transfer between Taichi and external arrays.

### Device Memory Management

The C++ `Ndarray` class manages device memory through `DeviceAllocation` objects, supporting both Taichi-managed and external memory:

```mermaid
graph TB
    subgraph "C++ Ndarray Class"
        CppNdarray["taichi::lang::Ndarray"]
        DeviceAlloc["DeviceAllocation ndarray_alloc_"]
        DataType["DataType dtype"]
        Shape["std::vector<int> shape"]
    end
    
    subgraph "Memory Management"
        ProgManaged["Program-managed<br/>Constructor 1"]
        ExternalMem["External memory<br/>Constructor 2"]
        ElementSize["element_size_"]
        TotalElements["nelement_"]
    end
    
    subgraph "Access Methods"
        ReadWrite["read()/write()"]
        TypedRead["read_int()/read_float()"]
        StagingBuffer["Staging buffers"]
    end
    
    CppNdarray --> DeviceAlloc
    CppNdarray --> DataType
    CppNdarray --> Shape
    
    ProgManaged --> DeviceAlloc
    ExternalMem --> DeviceAlloc
    
    DeviceAlloc --> ReadWrite
    ReadWrite --> StagingBuffer
    TypedRead --> ReadWrite
    
    ElementSize --> TotalElements
```

Sources: [taichi/program/ndarray.cpp:26-63](), [taichi/program/ndarray.h:22-48]()

## Kernel Integration

### Type Annotations

NDArrays are passed to kernels using `ti.types.ndarray()` annotations:

```python
@ti.kernel
def process_array(arr: ti.types.ndarray()):
    for i in arr:
        arr[i] = arr[i] * 2

@ti.kernel  
def typed_kernel(arr: ti.types.ndarray(dtype=ti.f32, ndim=2)):
    for i, j in arr:
        arr[i, j] = i + j
```

The type system validates element types, shapes, and dimensionality at kernel launch time.

### Boundary Handling

NDArrays support boundary condition specifications for out-of-bounds access:

```python
@ti.kernel
def clamp_access(arr: ti.types.ndarray(boundary="clamp")):
    # Out-of-bounds indices are clamped to valid range
    return arr[idx]  # Safe even if idx is out of bounds
```

### Struct-for Iteration

NDArrays support efficient iteration patterns in kernels:

```python
@ti.kernel
def iterate_ndarray(arr: ti.types.ndarray()):
    for I in ti.grouped(arr):
        # I is a vector containing all indices
        arr[I] = compute_value(I)
```

Sources: [tests/python/test_ndarray.py:123-137](), [tests/python/test_ndarray.py:1066-1103]()

## Implementation Architecture

### Python Class Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        BaseNdarray["Ndarray<br/>(Abstract Base)"]
        HostAccessor["NdarrayHostAccessor"]
        HostAccess["NdarrayHostAccess"]
    end
    
    subgraph "Concrete Implementations"
        ScalarNdarray["ScalarNdarray"]
        VectorNdarray["VectorNdarray"]
        MatrixNdarray["MatrixNdarray"]
    end
    
    subgraph "Core Operations"
        FillOp["fill()"]
        CopyOp["copy_from()"]
        NumpyOps["to_numpy()/from_numpy()"]
        DeepCopy["__deepcopy__()"]
    end
    
    subgraph "Helper Kernels"
        FillKernel["fill_ndarray()"]
        CopyKernel["ndarray_to_ndarray()"]
        NumpyKernels["ext_arr_to_ndarray()"]
    end
    
    BaseNdarray --> ScalarNdarray
    BaseNdarray --> VectorNdarray  
    BaseNdarray --> MatrixNdarray
    
    BaseNdarray --> HostAccessor
    HostAccessor --> HostAccess
    
    ScalarNdarray --> FillOp
    FillOp --> FillKernel
    
    ScalarNdarray --> CopyOp
    CopyOp --> CopyKernel
    
    ScalarNdarray --> NumpyOps
    NumpyOps --> NumpyKernels
```

Sources: [python/taichi/lang/_ndarray.py:12-202](), [python/taichi/_kernels.py:29-38]()

### Memory Access Patterns

The system uses different access patterns depending on the context:

1. **Python Scope Access**: Uses `NdarrayHostAccessor` with staging buffers for single-element access
2. **Kernel Access**: Direct device memory access through compiled kernel code  
3. **Bulk Operations**: Helper kernels for efficient batch operations like fill and copy

### Data Transfer Kernels

Helper kernels in `_kernels.py` handle bulk data operations:

- `fill_ndarray()`: Fill entire ndarray with scalar value
- `ndarray_to_ndarray()`: Copy between ndarrays
- `ext_arr_to_ndarray()`: Load from external arrays
- `ndarray_to_ext_arr()`: Export to external arrays

These kernels are optimized for different memory layouts and element types.

Sources: [python/taichi/_kernels.py:29-181](), [python/taichi/lang/_ndarray.py:182-185]()

## Type System Integration

NDArrays integrate with Taichi's type system through `NdarrayTypeMetadata`, which captures element type, shape, and gradient information for kernel compilation and type checking.

The system supports generic type annotations like `ti.types.ndarray(dtype=ti.types.vector())` that match multiple concrete types, enabling flexible kernel signatures while maintaining type safety.

Sources: [tests/python/test_ndarray.py:979-1016](), [python/taichi/lang/_ndarray.py:29-30]()

---

# Page: Sparse Data Structures

# Sparse Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/taichi/lang/__init__.py](python/taichi/lang/__init__.py)
- [python/taichi/lang/ast/ast_transformer.py](python/taichi/lang/ast/ast_transformer.py)
- [python/taichi/lang/common_ops.py](python/taichi/lang/common_ops.py)
- [python/taichi/lang/expr.py](python/taichi/lang/expr.py)
- [python/taichi/lang/impl.py](python/taichi/lang/impl.py)
- [python/taichi/lang/kernel_arguments.py](python/taichi/lang/kernel_arguments.py)
- [python/taichi/lang/kernel_impl.py](python/taichi/lang/kernel_impl.py)
- [python/taichi/lang/matrix.py](python/taichi/lang/matrix.py)
- [python/taichi/lang/ops.py](python/taichi/lang/ops.py)
- [python/taichi/lang/snode.py](python/taichi/lang/snode.py)
- [python/taichi/lang/struct.py](python/taichi/lang/struct.py)
- [python/taichi/lang/util.py](python/taichi/lang/util.py)
- [taichi/transforms/scalar_pointer_lowerer.cpp](taichi/transforms/scalar_pointer_lowerer.cpp)
- [taichi/transforms/utils.cpp](taichi/transforms/utils.cpp)
- [taichi/transforms/utils.h](taichi/transforms/utils.h)
- [tests/python/test_basics.py](tests/python/test_basics.py)
- [tests/python/test_custom_struct.py](tests/python/test_custom_struct.py)
- [tests/python/test_dynamic.py](tests/python/test_dynamic.py)
- [tests/python/test_element_wise.py](tests/python/test_element_wise.py)
- [tests/python/test_internal_func.py](tests/python/test_internal_func.py)
- [tests/python/test_linalg.py](tests/python/test_linalg.py)
- [tests/python/test_scalar_op.py](tests/python/test_scalar_op.py)
- [tests/python/test_sparse_activate.py](tests/python/test_sparse_activate.py)
- [tests/python/test_sparse_basics.py](tests/python/test_sparse_basics.py)
- [tests/python/test_sparse_deactivate.py](tests/python/test_sparse_deactivate.py)
- [tests/python/test_sparse_parallel.py](tests/python/test_sparse_parallel.py)
- [tests/python/test_ssa.py](tests/python/test_ssa.py)
- [tests/python/test_struct.py](tests/python/test_struct.py)
- [tests/python/test_struct_for_dynamic.py](tests/python/test_struct_for_dynamic.py)

</details>



This document covers Taichi's sparse data structures, which enable efficient memory usage and dynamic allocation for computational fields. Sparse data structures in Taichi include pointer SNodes, dynamic SNodes, and bitmasked SNodes that automatically manage memory allocation and support operations like activation, deactivation, and dynamic growth.

For information about basic field data structures, see [Fields and Data Structures](#2.1). For advanced memory management concepts, see [Memory Management](#3.2).

## Overview

Taichi's sparse data structures are built on the SNode (Structural Node) system, which provides hierarchical memory layouts with on-demand allocation. These structures are essential for simulations where data sparsity is common, such as fluid simulations, sparse grids, or adaptive mesh refinement.

```mermaid
graph TD
    SNode["SNode Base Class"] --> Pointer["pointer()"]
    SNode --> Dynamic["dynamic()"]
    SNode --> Bitmasked["bitmasked()"]
    
    Pointer --> PointerMem["On-demand block allocation"]
    Dynamic --> DynamicMem["Growable containers"]
    Bitmasked --> BitMem["Bitmask-based activation"]
    
    PointerMem --> Ops["append(), deactivate(), is_active()"]
    DynamicMem --> Ops
    BitMem --> Ops
```

Sources: [python/taichi/lang/snode.py:10-332](), [tests/python/test_sparse_basics.py:1-121]()

## SNode Architecture for Sparse Data

The sparse data structure system is built around the `SNode` class, which provides methods to create different types of sparse containers. Each sparse SNode type has specific characteristics and use cases.

```mermaid
graph LR
    Root["ti.root"] --> Dense1["dense(ti.i, n)"]
    Root --> Pointer1["pointer(ti.i, n)"]
    Root --> Dynamic1["dynamic(ti.i, n, chunk_size)"]
    
    Dense1 --> Pointer2["pointer(ti.j, m)"]
    Pointer1 --> Dense2["dense(ti.i, m)"]
    Dynamic1 --> Place1["place(field)"]
    
    Pointer2 --> Place2["place(field)"]
    Dense2 --> Place3["place(field)"]
```

Sources: [python/taichi/lang/snode.py:26-112](), [python/taichi/lang/impl.py:586-642]()

## Pointer SNodes

Pointer SNodes provide sparse memory allocation through a pointer-based structure. They allocate memory blocks only when accessed, making them ideal for sparse grids with irregular access patterns.

### Creating Pointer SNodes

The `pointer()` method creates a pointer SNode that allocates child blocks on-demand:

```python
# Basic pointer SNode
ti.root.pointer(ti.i, 128).dense(ti.i, 128).place(field)

# Multi-level pointer structure  
ti.root.pointer(ti.i, n).pointer(ti.i, n).dense(ti.i, n).place(field)
```

### Memory Allocation Behavior

Pointer SNodes allocate entire blocks when any element within the block is accessed. The block size is determined by the child SNode dimensions.

```mermaid
graph TD
    Access["field[i] = value"] --> Check{"Is block allocated?"}
    Check -->|No| Allocate["Allocate entire block"]
    Check -->|Yes| Write["Write to existing block"]
    Allocate --> Write
    Write --> BlockActive["Block becomes active"]
```

Sources: [python/taichi/lang/snode.py:40-54](), [tests/python/test_sparse_basics.py:8-28]()

### Activation and Deactivation

Pointer SNodes support explicit activation checking and deactivation:

```python
# Check if a block is active
@ti.kernel  
def check_active():
    if ti.is_active(pointer_snode, [i]):
        # Block is allocated
        pass

# Deactivate a block
@ti.kernel
def deactivate_block():
    ti.deactivate(pointer_snode, [i])
```

Sources: [python/taichi/lang/snode.py:286-304](), [tests/python/test_sparse_deactivate.py:5-108]()

## Dynamic SNodes

Dynamic SNodes provide growable containers similar to `std::vector` in C++. They support append operations and automatically manage memory allocation as elements are added.

### Creating Dynamic SNodes

The `dynamic()` method creates a dynamic SNode with a specified capacity and optional chunk size:

```python
# Basic dynamic SNode
ti.root.dynamic(ti.i, capacity, chunk_size).place(field)

# Nested dynamic structure
ti.root.dense(ti.i, n).dynamic(ti.j, capacity, chunk_size).place(field)
```

### Dynamic Operations

Dynamic SNodes support several key operations for managing growable data:

```mermaid
graph LR
    Append["ti.append(snode, indices, value)"] --> GrowMem["Allocate new chunk if needed"]
    Length["ti.length(snode, indices)"] --> GetSize["Return current size"]
    Deactivate["ti.deactivate_dynamic(snode)"] --> ClearAll["Clear all chunks"]
    
    GrowMem --> UpdateSize["Update container size"]
    GetSize --> ReturnInt["Return int value"]
    ClearAll --> ResetSize["Reset size to 0"]
```

Sources: [python/taichi/lang/snode.py:65-81](), [tests/python/test_dynamic.py:67-86]()

### Append Operation

The `append()` function adds elements to dynamic SNodes and returns the index where the element was stored:

```python
@ti.kernel
def append_elements():
    for i in range(n):
        # Append returns the index where element was stored
        idx = ti.append(dynamic_snode, [], value)
        # Can use idx to access other related arrays
        other_field[idx] = related_value
```

Sources: [python/taichi/lang/snode.py:371-387](), [tests/python/test_dynamic.py:113-136]()

## Bitmasked SNodes

Bitmasked SNodes use bitmasks to track which elements are active, providing a memory-efficient sparse representation for data with moderate sparsity.

### Creating Bitmasked SNodes

The `bitmasked()` method creates a bitmasked SNode:

```python
# Bitmasked SNode
ti.root.bitmasked(ti.ij, (64, 64)).place(field)
```

Bitmasked SNodes automatically manage activation through a bitmask, reducing memory overhead compared to pointer SNodes for certain access patterns.

Sources: [python/taichi/lang/snode.py:83-97]()

## Memory Management and Operations

Sparse data structures provide several operations for managing memory and querying structure state.

### Activation Management

```mermaid
graph TD
    Write["field[i] = value"] --> Activate["Automatically activate"]
    Explicit["ti.activate(snode, i)"] --> Activate
    Activate --> SetBit["Set active bit/pointer"]
    
    Deactivate["ti.deactivate(snode, i)"] --> ClearBit["Clear active bit/pointer"]
    ClearBit --> FreeMemory["May free memory"]
```

### Length and Size Queries

Dynamic SNodes provide length queries to determine current container size:

```python
@ti.kernel
def get_lengths():
    for i in range(n):
        # Get length of dynamic container at index i
        size = ti.length(dynamic_snode, [i])
```

Sources: [python/taichi/lang/snode.py:389-413](), [tests/python/test_dynamic.py:89-111]()

## Usage Patterns

### Sparse Grid Simulation

```python
# Sparse grid for fluid simulation
density = ti.field(ti.f32)
velocity = ti.Vector.field(2, ti.f32)

# Use pointer SNodes for sparse allocation
grid = ti.root.pointer(ti.ij, 64).dense(ti.ij, 8)
grid.place(density, velocity)

@ti.kernel
def simulate():
    # Only active blocks are processed
    for i, j in density:
        # Simulation logic here
        pass
```

### Particle System with Dynamic Growth

```python
# Particle system with dynamic arrays
particles = ti.Struct.field({
    'pos': ti.math.vec3,
    'vel': ti.math.vec3
})

# Dynamic containers for particles
ti.root.dense(ti.i, num_buckets).dynamic(ti.j, max_particles).place(particles)

@ti.kernel  
def add_particle(bucket: ti.i32, pos: ti.math.vec3, vel: ti.math.vec3):
    # Add particle to bucket
    ti.append(particles.parent(), [bucket], 
              ti.Struct(pos=pos, vel=vel))
```

Sources: [tests/python/test_dynamic.py:44-65](), [tests/python/test_sparse_basics.py:30-75]()

### Hierarchical Sparse Structures

Multi-level sparse structures combine different SNode types for complex memory layouts:

```python
# Multi-level sparse structure
field = ti.field(ti.f32)

# Coarse level: pointer for large-scale sparsity  
# Fine level: dense for local coherence
ti.root.pointer(ti.ij, 32).dense(ti.ij, 16).place(field)
```

This pattern is useful for hierarchical simulations where sparsity exists at multiple scales.

Sources: [tests/python/test_sparse_basics.py:77-105](), [python/taichi/lang/snode.py:186-198]()

---

# Page: Kernels and Functions

# Kernels and Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/taichi/lang/__init__.py](python/taichi/lang/__init__.py)
- [python/taichi/lang/ast/__init__.py](python/taichi/lang/ast/__init__.py)
- [python/taichi/lang/ast/ast_transformer.py](python/taichi/lang/ast/ast_transformer.py)
- [python/taichi/lang/ast/ast_transformer_utils.py](python/taichi/lang/ast/ast_transformer_utils.py)
- [python/taichi/lang/ast/transform.py](python/taichi/lang/ast/transform.py)
- [python/taichi/lang/common_ops.py](python/taichi/lang/common_ops.py)
- [python/taichi/lang/exception.py](python/taichi/lang/exception.py)
- [python/taichi/lang/expr.py](python/taichi/lang/expr.py)
- [python/taichi/lang/impl.py](python/taichi/lang/impl.py)
- [python/taichi/lang/kernel_arguments.py](python/taichi/lang/kernel_arguments.py)
- [python/taichi/lang/kernel_impl.py](python/taichi/lang/kernel_impl.py)
- [python/taichi/lang/matrix.py](python/taichi/lang/matrix.py)
- [python/taichi/lang/ops.py](python/taichi/lang/ops.py)
- [python/taichi/lang/snode.py](python/taichi/lang/snode.py)
- [python/taichi/lang/struct.py](python/taichi/lang/struct.py)
- [python/taichi/lang/util.py](python/taichi/lang/util.py)
- [tests/python/test_argument.py](tests/python/test_argument.py)
- [tests/python/test_basics.py](tests/python/test_basics.py)
- [tests/python/test_custom_struct.py](tests/python/test_custom_struct.py)
- [tests/python/test_element_wise.py](tests/python/test_element_wise.py)
- [tests/python/test_exception.py](tests/python/test_exception.py)
- [tests/python/test_grouped.py](tests/python/test_grouped.py)
- [tests/python/test_linalg.py](tests/python/test_linalg.py)
- [tests/python/test_name_error.py](tests/python/test_name_error.py)
- [tests/python/test_native_functions.py](tests/python/test_native_functions.py)
- [tests/python/test_numpy.py](tests/python/test_numpy.py)
- [tests/python/test_oop.py](tests/python/test_oop.py)
- [tests/python/test_return.py](tests/python/test_return.py)
- [tests/python/test_scalar_op.py](tests/python/test_scalar_op.py)
- [tests/python/test_ssa.py](tests/python/test_ssa.py)
- [tests/python/test_struct.py](tests/python/test_struct.py)
- [tests/python/test_syntax_errors.py](tests/python/test_syntax_errors.py)

</details>



This document explains the two key building blocks in Taichi programming: kernels and functions. Kernels serve as the entry points from Python to Taichi's compiled computation, while functions enable code reuse within Taichi scope. Understanding the differences between these constructs is essential for writing efficient Taichi programs.

For information about kernel arguments specifically, see [Kernel Compilation](#4.3).

## Overview of the Kernel-Function System

**Kernel-Function System Architecture**
```mermaid
flowchart TB
    subgraph "Python Scope"
        PythonCode["Python Code"]
        KernelCall["kernel()"]
    end
    
    subgraph "Decorator Layer"
        func_decorator["func()"]
        real_func_decorator["real_func()"]
        pyfunc_decorator["pyfunc()"] 
        kernel_decorator["@ti.kernel"]
    end
    
    subgraph "Core Classes"
        Func["Func class"]
        Kernel["Kernel class"]
        PyTaichi["PyTaichi runtime"]
    end
    
    subgraph "Compilation Pipeline"
        get_tree_ctx["_get_tree_and_ctx()"]
        ASTTransformer["ASTTransformer"]
        TemplateMapper["TaichiCallableTemplateMapper"]
        compiled_kernels["compiled_kernels cache"]
    end

    PythonCode --> KernelCall
    KernelCall --> kernel_decorator
    kernel_decorator --> Kernel
    
    func_decorator --> Func
    real_func_decorator --> Func
    pyfunc_decorator --> Func
    
    Kernel --> get_tree_ctx
    Func --> get_tree_ctx
    
    get_tree_ctx --> ASTTransformer
    Kernel --> TemplateMapper
    Func --> TemplateMapper
    
    ASTTransformer --> compiled_kernels
    TemplateMapper --> compiled_kernels
    
    PyTaichi --> Kernel
    PyTaichi --> Func
```

Sources: [python/taichi/lang/kernel_impl.py:54-92](), [python/taichi/lang/kernel_impl.py:200-374](), [python/taichi/lang/kernel_impl.py:533-609](), [python/taichi/lang/impl.py:321-502]()

## Kernels

Kernels are the primary way to execute Taichi code. They serve as boundaries between Python and Taichi scopes, performing the following functions:

1. Act as entry points from Python scope to Taichi scope
2. Support parallel execution
3. Return computed values back to Python
4. Manage data flow between Python variables and Taichi fields/arrays

### Defining a Kernel

Kernels are defined using the `@ti.kernel` decorator, which creates a `Kernel` instance:

```python
@ti.kernel
def compute(x: ti.f32, n: ti.i32) -> ti.f32:
    result = 0.0
    for i in range(n):
        result += x * i
    return result
```

The `@ti.kernel` decorator:
- Creates a `Kernel` object with `autodiff_mode` parameter
- Extracts function arguments using `extract_arguments()`
- Registers the kernel with `impl.get_runtime().kernels`
- Sets up template slot locations for generic parameters

Sources: [python/taichi/lang/kernel_impl.py:533-561](), [python/taichi/lang/kernel_impl.py:571-609]()

### Kernel Constraints

Kernels have several important constraints:

1. **Argument Types**: All arguments must be explicitly type-annotated with Taichi types
2. **No Default Arguments**: Default values for parameters are not supported
3. **Return Type Annotation**: If a kernel returns values, its return type must be explicitly annotated
4. **Calling Context**: Kernels can only be called from Python scope, not from within Taichi scope
5. **No Keyword Arguments**: All arguments must be passed by position

```mermaid
flowchart LR
    subgraph "Python Scope"
        KernelCall["Kernel Call"]
    end

    subgraph "Kernel Definition"
        Parameters["Parameters\n(Type Annotated)"]
        Body["Kernel Body\n(Taichi Scope)"]
        Return["Return Value\n(Type Annotated)"]
    end

    KernelCall -->|"Compile & Execute"| Parameters
    Parameters --> Body
    Body --> Return
    Return -->|"Return to Python"| KernelCall
```

Sources: [python/taichi/lang/kernel_impl.py:574-605](), [python/taichi/lang/impl.py:385-470]()

## Functions

Taichi functions enable code reuse within Taichi scope. They are inlined at compile time, unlike traditional functions that use a call stack.

### Defining a Function

Functions are defined using the `@ti.func` decorator, which wraps a `Func` instance:

```python
@ti.func
def add(x, y):
    return x + y

@ti.kernel
def compute():
    a = 1.0
    b = 2.0
    c = add(a, b)  # Function call within a kernel
```

The `func()` decorator:
- Creates a `Func` object with `is_real_function=False`
- Detects if function is inside a class using `_inside_class()`
- Returns a wrapped callable with `_is_taichi_function` attribute
- Functions are inlined during AST transformation via `transform_tree()`

Sources: [python/taichi/lang/kernel_impl.py:54-88](), [python/taichi/lang/kernel_impl.py:200-252]()

### Function Constraints

Functions have several important constraints:

1. **Scope**: Functions can only be called from Taichi scope (inside kernels or other functions)
2. **Inlining**: They are inlined at compile time (no overhead from function calls)
3. **Type Annotation**: Type annotations are optional for arguments
4. **Return Values**: Can return values but don't require return type annotations

```mermaid
flowchart TD
    subgraph "Taichi Scope"
        Kernel["@ti.kernel"]
        Function1["@ti.func"]
        Function2["@ti.func"]
    end
    
    Kernel -->|"inline call"| Function1
    Function1 -->|"inline call"| Function2
    Function2 -->|"inlined return"| Function1
    Function1 -->|"inlined return"| Kernel
    
    style Kernel stroke-width:3px;
    style Function1 stroke-width:3px;
    style Function2 stroke-width:3px;
```

Sources: [python/taichi/lang/kernel_impl.py:200-252]()

## Function Variants

Taichi provides multiple function variants for different use cases.

### Real Functions

Real functions (`@ti.real_func`) are compiled as separate callable functions using `Func` with `is_real_function=True`:

```python
@ti.real_func
def complex_operation(x: ti.f32, y: ti.f32) -> ti.f32:
    # Complex computation here
    return result
```

Key implementation details:
- Must have explicit type annotations for all arguments and return values
- Uses `TaichiCallableTemplateMapper.lookup()` for template instantiation
- Compiled separately via `do_compile()` method with `FunctionKey`
- Stored in `taichi_functions` dictionary with instance IDs
- Cannot be used in gradient kernels (autodiff mode check)
- Function calls use `func_call_rvalue()` with `insert_func_call()`

Sources: [python/taichi/lang/kernel_impl.py:91-92](), [python/taichi/lang/kernel_impl.py:229-240](), [python/taichi/lang/kernel_impl.py:253-316]()

### Python Functions

Python functions (`@ti.pyfunc`) use `Func` with `_pyfunc=True` flag:

```python
@ti.pyfunc
def utility_function(x):
    # This can be called from both Python and Taichi scope
    return x * 2
```

Implementation behavior:
- When called from Python scope: executes `self.func(*args)` directly
- When called from Taichi scope: uses `transform_tree()` for compilation
- Scope detection via `impl.inside_kernel()` check
- No type annotation requirements for Python-scope calls
- Decorated function gets `_is_taichi_function` and `_is_real_function` attributes

Sources: [python/taichi/lang/kernel_impl.py:95-120](), [python/taichi/lang/kernel_impl.py:222-252]()

## Argument Processing and Type Management

### Argument Processing Pipeline

**Argument Processing Flow**
```mermaid
flowchart LR
    subgraph "Input Processing"
        args_kwargs["(*args, **kwargs)"]
        process_args["_process_args()"]
        processed_args["processed args list"]
    end
    
    subgraph "Template Mapping" 
        template_mapper["TaichiCallableTemplateMapper"]
        extract_arg["extract_arg()"]
        type_key["argument type key"]
    end
    
    subgraph "Kernel Declaration"
        decl_scalar["decl_scalar_arg()"]
        decl_matrix["decl_matrix_arg()"] 
        decl_ndarray["decl_ndarray_arg()"]
        kernel_args["KernelArgument objects"]
    end

    args_kwargs --> process_args
    process_args --> processed_args
    processed_args --> template_mapper
    template_mapper --> extract_arg
    extract_arg --> type_key
    
    processed_args --> decl_scalar
    processed_args --> decl_matrix
    processed_args --> decl_ndarray
    decl_scalar --> kernel_args
    decl_matrix --> kernel_args
    decl_ndarray --> kernel_args
```

### Argument Type Annotation Requirements

Kernels require explicit type annotations processed by `extract_arguments()`:

```python
@ti.kernel
def process_data(x: ti.f32, n: ti.i32):
    # Arguments become KernelArgument objects
    # x -> KernelArgument(ti.f32, "x", inspect.Parameter.empty)
    # n -> KernelArgument(ti.i32, "n", inspect.Parameter.empty)
```

Functions handle type annotations through `Func.extract_arguments()`:

```python
@ti.func
def add(a: ti.f32, b: ti.f32) -> ti.f32:
    return a + b
    # return_type stored as tuple: (ti.f32,)
```

Real functions enforce type annotation requirements:

```python
@ti.real_func
def multiply(a: ti.i32, b: ti.i32) -> ti.i32:
    # Raises TaichiSyntaxError if annotations missing
    return a * b
```

Sources: [python/taichi/lang/kernel_impl.py:163-197](), [python/taichi/lang/kernel_impl.py:318-373](), [python/taichi/lang/kernel_arguments.py:16-21](), [python/taichi/lang/kernel_arguments.py:49-156]()

## Compilation and Execution Flow

**Kernel Compilation Pipeline**
```mermaid
sequenceDiagram
    participant Python as "Python Program"
    participant Kernel as "Kernel.__call__()"
    participant TemplateMapper as "TaichiCallableTemplateMapper"
    participant TreeCtx as "_get_tree_and_ctx()"
    participant ASTTransformer as "ASTTransformer"
    participant Program as "Program.create_kernel()"
    participant Runtime as "PyTaichi.materialize()"
    
    Python->>Kernel: "kernel(*args)"
    Kernel->>TemplateMapper: "mapper.lookup(args)"
    TemplateMapper->>Kernel: "instance_id, arg_features"
    
    alt First call with these types
        Kernel->>TreeCtx: "ast.parse(), ASTTransformerContext"
        TreeCtx->>ASTTransformer: "transform_tree(tree, ctx)"
        ASTTransformer->>Program: "prog.create_kernel(key)"
        Program->>Kernel: "compiled kernel"
        Kernel->>Kernel: "compiled_kernels[key] = kernel"
    else Already compiled
        Kernel->>Kernel: "retrieve from compiled_kernels"
    end
    
    Kernel->>Runtime: "materialize(), synchronize()"
    Runtime->>Python: "return results"
```

Key compilation components:
- `TaichiCallableTemplateMapper.lookup()` handles argument type specialization
- `_get_tree_and_ctx()` extracts AST and creates transformation context
- `ASTTransformerContext` manages compilation state and variable scopes
- `compiled_kernels` dictionary caches compiled kernels by argument types
- `PyTaichi.materialize()` finalizes field layouts before execution

Sources: [python/taichi/lang/kernel_impl.py:647-862](), [python/taichi/lang/kernel_impl.py:123-161](), [python/taichi/lang/kernel_impl.py:376-516](), [python/taichi/lang/impl.py:470-485]()

## Practical Differences Between Kernels and Functions

Here's a summary of the key differences between kernels and functions:

| Feature | Kernel (@ti.kernel) | Function (@ti.func) | Real Function (@ti.real_func) | Python Function (@ti.pyfunc) |
|---------|--------------------|--------------------|----------------------------|---------------------------|
| Callable from | Python scope only | Taichi scope only | Taichi scope only | Both Python and Taichi scope |
| Argument types | Must be annotated | Optional annotation | Must be annotated | Optional annotation |
| Default arguments | Not supported | Not supported | Not supported | Not supported in Taichi scope |
| Return type | Must be annotated if returning | Optional annotation | Must be annotated | Optional annotation |
| Implementation class | `Kernel` | `Func` with `is_real_function=False` | `Func` with `is_real_function=True` | `Func` with `_pyfunc=True` |
| Compilation method | `TaichiCallableTemplateMapper` | `transform_tree()` inlining | `do_compile()` + `FunctionKey` | Context-dependent |
| Storage | `compiled_kernels` dict | Inlined at call site | `taichi_functions` dict | N/A |
| Parallelization | Supported via `range`/struct-for | N/A (inlined) | N/A | N/A |
| Autodiff support | Yes | Yes | No (mode check) | Yes in Taichi scope |

Sources: [python/taichi/lang/kernel_impl.py:54-120](), [python/taichi/lang/kernel_impl.py:200-316](), [python/taichi/lang/kernel_impl.py:533-609]()

## Notes on Object-Oriented Programming

For class methods, Taichi provides special handling to make OOP work with kernels and functions:

```python
@ti.data_oriented
class MyClass:
    def __init__(self, n):
        self.field = ti.field(ti.f32, shape=n)
        
    @ti.kernel
    def compute(self):
        # 'self' is automatically handled
        for i in self.field:
            self.field[i] = i
            
    @ti.func
    def helper(self, i):
        return i * 2
```

The `@ti.data_oriented` decorator enables special processing of self arguments in kernels and functions.

Sources: [python/taichi/lang/kernel_impl.py:77-81](), [tests/python/test_oop.py:8-396]()

## Best Practices

1. **Use functions for code reuse**: Break complex computations into reusable functions 
2. **Consider real functions** for complex, frequently called operations
3. **Type annotate all kernel arguments**: Required for compilation and helps catch errors
4. **Return values from kernels** instead of relying on side effects when possible
5. **Use `@ti.pyfunc` for utility functions** that need to be called from both Python and Taichi scopes

Sources: [tests/python/test_linalg.py:199-221](), [tests/python/test_return.py:21-62](), [tests/python/test_oop.py:8-41]()

## Common Errors and Solutions

1. **Missing type annotations**: All kernel arguments must have Taichi type annotations
2. **Calling kernels from Taichi scope**: Kernels can only be called from Python scope
3. **Using default arguments**: Kernels and functions don't support default argument values
4. **Using keyword arguments in kernels**: All arguments must be passed by position
5. **Return type mismatch**: Return types must match the type annotation in kernels

Example of proper kernel definition:

```python
@ti.kernel
def compute(x: ti.types.ndarray(), scale: ti.f32) -> ti.f32:
    result = 0.0
    for i in x:
        result += x[i] * scale
    return result
```

Sources: [tests/python/test_syntax_errors.py:7-132](), [tests/python/test_argument.py:7-35](), [tests/python/test_return.py:12-19]()

---

# Page: Mathematical Operations

# Mathematical Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/taichi/__init__.py](python/taichi/__init__.py)
- [python/taichi/examples/simulation/mandelbrot_zoom.py](python/taichi/examples/simulation/mandelbrot_zoom.py)
- [python/taichi/lang/__init__.py](python/taichi/lang/__init__.py)
- [python/taichi/lang/ast/ast_transformer.py](python/taichi/lang/ast/ast_transformer.py)
- [python/taichi/lang/common_ops.py](python/taichi/lang/common_ops.py)
- [python/taichi/lang/expr.py](python/taichi/lang/expr.py)
- [python/taichi/lang/impl.py](python/taichi/lang/impl.py)
- [python/taichi/lang/kernel_arguments.py](python/taichi/lang/kernel_arguments.py)
- [python/taichi/lang/kernel_impl.py](python/taichi/lang/kernel_impl.py)
- [python/taichi/lang/matrix.py](python/taichi/lang/matrix.py)
- [python/taichi/lang/misc.py](python/taichi/lang/misc.py)
- [python/taichi/lang/ops.py](python/taichi/lang/ops.py)
- [python/taichi/lang/snode.py](python/taichi/lang/snode.py)
- [python/taichi/lang/struct.py](python/taichi/lang/struct.py)
- [python/taichi/lang/util.py](python/taichi/lang/util.py)
- [python/taichi/math/__init__.py](python/taichi/math/__init__.py)
- [python/taichi/math/_complex.py](python/taichi/math/_complex.py)
- [python/taichi/math/mathimpl.py](python/taichi/math/mathimpl.py)
- [taichi/inc/unary_op.inc.h](taichi/inc/unary_op.inc.h)
- [taichi/ir/expression_ops.h](taichi/ir/expression_ops.h)
- [tests/python/test_api.py](tests/python/test_api.py)
- [tests/python/test_basics.py](tests/python/test_basics.py)
- [tests/python/test_custom_struct.py](tests/python/test_custom_struct.py)
- [tests/python/test_element_wise.py](tests/python/test_element_wise.py)
- [tests/python/test_linalg.py](tests/python/test_linalg.py)
- [tests/python/test_math_module.py](tests/python/test_math_module.py)
- [tests/python/test_scalar_op.py](tests/python/test_scalar_op.py)
- [tests/python/test_ssa.py](tests/python/test_ssa.py)
- [tests/python/test_struct.py](tests/python/test_struct.py)
- [tests/python/test_unary_ops.py](tests/python/test_unary_ops.py)
- [tests/python/test_vector_swizzle.py](tests/python/test_vector_swizzle.py)

</details>



This document covers Taichi's mathematical operation system, including basic arithmetic, elementary math functions, matrix/vector operations, and the advanced math module. These operations form the computational foundation for numerical kernels and can be used both in Taichi scope (within kernels and functions) and Python scope (for host-side computations).

For information about data types used with mathematical operations, see [Core Language Features](#2). For matrix and vector data structures, see [Fields and Data Structures](#2.1).

## Mathematical Operations Architecture

Taichi's mathematical operations are organized in a layered architecture that provides both low-level primitive operations and high-level mathematical utilities.

```mermaid
graph TD
    subgraph "User API Layer"
        USER_CODE["User Kernel Code"]
        PYTHON_API["Python API Calls"]
    end
    
    subgraph "Mathematical Operations Interface"
        TAICHI_OPS["TaichiOperations Base Class"]
        MATH_MODULE["ti.math Module"]
        BASIC_OPS["Basic Operations (ti.sin, ti.cos, etc.)"]
    end
    
    subgraph "Expression System"
        EXPR["Expr Class"]
        MATRIX["Matrix Class"]
        UNARY_OPS["_unary_operation"]
        BINARY_OPS["_binary_operation"]
        TERNARY_OPS["_ternary_operation"]
    end
    
    subgraph "Core IR Generation"
        TI_CORE["_ti_core Operations"]
        EXPR_BUILDERS["Expression Builders"]
        AST_BUILDER["AST Builder"]
    end
    
    USER_CODE --> TAICHI_OPS
    USER_CODE --> MATH_MODULE
    USER_CODE --> BASIC_OPS
    PYTHON_API --> BASIC_OPS
    
    TAICHI_OPS --> UNARY_OPS
    TAICHI_OPS --> BINARY_OPS
    BASIC_OPS --> UNARY_OPS
    BASIC_OPS --> BINARY_OPS
    MATH_MODULE --> BASIC_OPS
    
    UNARY_OPS --> EXPR
    BINARY_OPS --> EXPR
    TERNARY_OPS --> EXPR
    
    EXPR --> TI_CORE
    MATRIX --> TI_CORE
    
    TI_CORE --> EXPR_BUILDERS
    EXPR_BUILDERS --> AST_BUILDER
```

Sources: [python/taichi/lang/ops.py:1-100](), [python/taichi/lang/common_ops.py:1-50](), [python/taichi/math/mathimpl.py:1-50]()

## Basic Arithmetic Operations

Basic arithmetic operations are provided through operator overloading in the `TaichiOperations` base class, which is inherited by both `Expr` and `Matrix` classes.

### Operator Overloading

The `TaichiOperations` class provides standard Python operators for mathematical expressions:

| Operator | Method | Description |
|----------|---------|------------|
| `+` | `__add__`, `__radd__` | Addition |
| `-` | `__sub__`, `__rsub__` | Subtraction |
| `*` | `__mul__`, `__rmul__` | Multiplication |
| `/` | `__truediv__`, `__rtruediv__` | Division |
| `//` | `__floordiv__`, `__rfloordiv__` | Floor division |
| `%` | `__mod__`, `__rmod__` | Modulo |
| `**` | `__pow__`, `__rpow__` | Power |
| `==`, `!=`, `<`, `<=`, `>`, `>=` | Comparison operators | Element-wise comparison |

### Bitwise Operations

| Operator | Method | Description |
|----------|---------|------------|
| `&` | `__and__`, `__rand__` | Bitwise AND |
| `\|` | `__or__`, `__ror__` | Bitwise OR |
| `^` | `__xor__`, `__rxor__` | Bitwise XOR |
| `<<` | `__lshift__`, `__rlshift__` | Left shift |
| `>>` | `__rshift__`, `__rrshift__` | Right shift |

Sources: [python/taichi/lang/common_ops.py:7-109]()

## Elementary Math Functions

Elementary math functions are implemented in the `ops` module and follow a consistent pattern for both scalar and element-wise matrix operations.

### Function Implementation Pattern

```mermaid
graph LR
    subgraph "Function Call"
        FUNC_CALL["ti.sin(x)"]
    end
    
    subgraph "Operation Dispatcher"
        UNARY_OP["_unary_operation"]
        TAICHI_OP["_ti_core.expr_sin"]
        PYTHON_OP["np.sin"]
    end
    
    subgraph "Expression Types"
        TAICHI_EXPR["Taichi Expr"]
        MATRIX_EXPR["Matrix"]
        PYTHON_VAL["Python Value"]
    end
    
    subgraph "Result"
        EXPR_RESULT["Expr Result"]
        MATRIX_RESULT["Matrix Result"]
        PYTHON_RESULT["Python Result"]
    end
    
    FUNC_CALL --> UNARY_OP
    UNARY_OP --> TAICHI_OP
    UNARY_OP --> PYTHON_OP
    
    TAICHI_EXPR --> EXPR_RESULT
    MATRIX_EXPR --> MATRIX_RESULT
    PYTHON_VAL --> PYTHON_RESULT
```

### Available Elementary Functions

#### Trigonometric Functions
- `sin(x)`, `cos(x)`, `tan(x)` - Basic trigonometric functions
- `asin(x)`, `acos(x)` - Inverse trigonometric functions  
- `atan2(y, x)` - Two-argument arctangent

#### Exponential and Logarithmic Functions
- `exp(x)` - Exponential function (e^x)
- `log(x)` - Natural logarithm
- `pow(x, y)` - Power function (x^y)

#### Root and Power Functions
- `sqrt(x)` - Square root
- `rsqrt(x)` - Reciprocal square root (1/sqrt(x))

#### Rounding Functions
- `floor(x, dtype=None)` - Floor function
- `ceil(x, dtype=None)` - Ceiling function
- `round(x, dtype=None)` - Round to nearest integer

#### Other Functions
- `abs(x)` - Absolute value
- `min(x, y)`, `max(x, y)` - Minimum and maximum
- `tanh(x)` - Hyperbolic tangent

Sources: [python/taichi/lang/ops.py:175-600]()

## Matrix and Vector Operations

Matrix and vector operations are implemented as methods of the `Matrix` class and provide linear algebra functionality.

### Core Matrix Operations

```mermaid
graph TD
    subgraph "Matrix Class Methods"
        DOT["dot(other)"]
        CROSS["cross(other)"]
        NORM["norm(eps=0)"]
        NORMALIZED["normalized(eps=0)"]
        TRANSPOSE["transpose()"]
        INVERSE["inverse()"]
        DETERMINANT["determinant()"]
        TRACE["trace()"]
    end
    
    subgraph "Matrix Creation"
        ZERO["Matrix.zero(dt, n, m)"]
        ONE["Matrix.one(dt, n, m)"]
        IDENTITY["Matrix.identity(dt, n)"]
        UNIT["Matrix.unit(n, i, dt)"]
        DIAG["Matrix.diag(dim, val)"]
    end
    
    subgraph "Aggregation Operations"
        SUM["sum()"]
        MAX["max()"]
        MIN["min()"]
        ANY["any()"]
        ALL["all()"]
    end
    
    subgraph "Implementation"
        MATRIX_OPS["matrix_ops module"]
    end
    
    DOT --> MATRIX_OPS
    CROSS --> MATRIX_OPS
    NORM --> MATRIX_OPS
    NORMALIZED --> MATRIX_OPS
    TRANSPOSE --> MATRIX_OPS
    INVERSE --> MATRIX_OPS
    DETERMINANT --> MATRIX_OPS
    TRACE --> MATRIX_OPS
    
    ZERO --> MATRIX_OPS
    ONE --> MATRIX_OPS
    IDENTITY --> MATRIX_OPS
    UNIT --> MATRIX_OPS
    DIAG --> MATRIX_OPS
    
    SUM --> MATRIX_OPS
    MAX --> MATRIX_OPS
    MIN --> MATRIX_OPS
    ANY --> MATRIX_OPS
    ALL --> MATRIX_OPS
```

### Vector-Specific Operations

#### Dot Product
- `dot(other)` - Computes dot product between two vectors
- Returns scalar value for vectors, element-wise for matrices

#### Cross Product  
- `cross(other)` - Computes cross product
- Supports 3D vectors (returns 3D vector) and 2D vectors (returns scalar)

#### Norms and Normalization
- `norm(eps=0)` - Euclidean norm (L2 norm)
- `norm_sqr()` - Squared norm (avoids sqrt computation)
- `norm_inv(eps=0)` - Reciprocal of norm
- `normalized(eps=0)` - Unit vector in same direction

#### Matrix-Specific Operations
- `transpose()` - Matrix transpose
- `inverse()` - Matrix inverse (up to 4×4 matrices)
- `determinant()` - Matrix determinant (up to 4×4 matrices)
- `trace()` - Sum of diagonal elements

Sources: [python/taichi/lang/matrix.py:441-677]()

## Advanced Math Module (ti.math)

The `ti.math` module provides GLSL-inspired mathematical functions and convenient type aliases for common vector and matrix types.

### Type Aliases

#### Vector Types
```python
vec2 = vector(2, default_fp)  # 2D float vector
vec3 = vector(3, default_fp)  # 3D float vector  
vec4 = vector(4, default_fp)  # 4D float vector
ivec2, ivec3, ivec4          # Integer vectors
uvec2, uvec3, uvec4          # Unsigned integer vectors
```

#### Matrix Types
```python
mat2 = matrix(2, 2, default_fp)  # 2×2 float matrix
mat3 = matrix(3, 3, default_fp)  # 3×3 float matrix
mat4 = matrix(4, 4, default_fp)  # 4×4 float matrix
```

### GLSL-Style Functions

#### Interpolation and Clamping
- `mix(x, y, a)` - Linear interpolation: `x * (1-a) + y * a`
- `clamp(x, min_val, max_val)` - Clamp value to range
- `step(edge, x)` - Step function (0 if x < edge, 1 otherwise)
- `smoothstep(edge0, edge1, x)` - Smooth interpolation

#### Geometric Functions
- `length(x)` - Vector length (same as `norm`)
- `distance(p0, p1)` - Distance between two points
- `normalize(x)` - Normalize vector (same as `normalized`)
- `dot(x, y)` - Dot product
- `cross(x, y)` - Cross product
- `reflect(I, N)` - Reflection vector
- `refract(I, N, eta)` - Refraction vector

#### Transformation Utilities
- `degrees(radians)` - Convert radians to degrees
- `radians(degrees)` - Convert degrees to radians
- `rotation2d(angle)` - 2D rotation matrix
- `rotation3d(axis, angle)` - 3D rotation matrix around axis

Sources: [python/taichi/math/mathimpl.py:54-500]()

## Implementation Details

### Expression Operation Dispatch

The mathematical operations system uses a three-tier dispatch mechanism to handle different input types:

```mermaid
graph TD
    subgraph "Input Type Detection"
        INPUT["Input Value"]
        IS_TAICHI["is_taichi_expr(a)"]
        IS_MATRIX["isinstance(a, Matrix)"]
        IS_FIELD["isinstance(a, Field)"]
    end
    
    subgraph "Operation Selection"
        TAICHI_PATH["Taichi Expression Path"]
        MATRIX_PATH["Matrix/NumPy Path"] 
        PYTHON_PATH["Pure Python Path"]
        FIELD_ERROR["Return NotImplemented"]
    end
    
    subgraph "Core Implementation"
        CORE_OP["_ti_core operation"]
        NUMPY_OP["NumPy operation"]
        PYTHON_OP["Python operation"]
    end
    
    INPUT --> IS_TAICHI
    INPUT --> IS_MATRIX
    INPUT --> IS_FIELD
    
    IS_TAICHI --> TAICHI_PATH
    IS_MATRIX --> MATRIX_PATH
    IS_FIELD --> FIELD_ERROR
    
    TAICHI_PATH --> CORE_OP
    MATRIX_PATH --> NUMPY_OP
    PYTHON_PATH --> PYTHON_OP
```

### Type Casting and Conversion

Mathematical operations support automatic type promotion and explicit casting:

- `cast(obj, dtype)` - Explicit type conversion with value transformation
- `bit_cast(obj, dtype)` - Reinterpret bits without value change (requires same precision)

### Error Handling

Operations handle various error conditions:
- Domain errors (e.g., `sqrt` of negative numbers)
- Type mismatches between operands
- Unsupported operations on certain backends
- Matrix dimension mismatches

Sources: [python/taichi/lang/ops.py:112-154](), [python/taichi/lang/ops.py:48-110]()

---

# Page: SIMT Programming Model

# SIMT Programming Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/taichi/lang/simt/__init__.py](python/taichi/lang/simt/__init__.py)
- [python/taichi/lang/simt/block.py](python/taichi/lang/simt/block.py)
- [python/taichi/lang/simt/grid.py](python/taichi/lang/simt/grid.py)
- [python/taichi/lang/simt/subgroup.py](python/taichi/lang/simt/subgroup.py)
- [python/taichi/lang/simt/warp.py](python/taichi/lang/simt/warp.py)
- [taichi/inc/internal_ops.inc.h](taichi/inc/internal_ops.inc.h)
- [taichi/ir/type_system.cpp](taichi/ir/type_system.cpp)
- [tests/python/test_shared_array.py](tests/python/test_shared_array.py)
- [tests/python/test_simt.py](tests/python/test_simt.py)

</details>



## Introduction

The SIMT (Single Instruction, Multiple Threads) Programming Model in Taichi provides access to low-level GPU programming features for performance-critical applications. This model enables fine-grained control over thread execution, synchronization, and communication in GPU-accelerated code. This page documents Taichi's SIMT abstraction layer that provides a uniform interface across different GPU backends.

For information about general kernel programming, see [Kernels and Functions](#2.3).

Sources: [python/taichi/lang/simt/__init__.py:1-3]()

## Hierarchical Thread Organization

Taichi's SIMT model follows a three-level hierarchy similar to CUDA's execution model:

```mermaid
graph TD
    subgraph "Grid"
        B1["Block 1"]
        B2["Block 2"]
        B3["Block N"]
        B1 --- B2 --- B3
    end
    
    subgraph "Block 1 Detail"
        W1["Warp 1"]
        W2["Warp 2"]
        W3["Warp M"]
        W1 --- W2 --- W3
    end
    
    subgraph "Warp 1 Detail"
        T1["Thread 0"]
        T2["Thread 1"]
        T3["..."]
        T4["Thread 31"]
        T1 --- T2 --- T3 --- T4
    end
    
    B1 ==> W1
```

- **Thread**: The basic unit of execution 
- **Warp**: A group of threads (typically 32) that execute the same instruction in lockstep
- **Block**: A collection of warps that can synchronize and share memory
- **Grid**: A collection of blocks that execute the same kernel

Sources: [python/taichi/lang/simt/warp.py:1-94](), [python/taichi/lang/simt/block.py:1-92](), [python/taichi/lang/simt/grid.py:1-5]()

## SIMT Module Organization

Taichi's SIMT functionality is organized into Python modules that expose low-level GPU operations:

```mermaid
graph TD
    SIMT["ti.simt.__init__"] --> WarpMod["warp.py"]
    SIMT --> BlockMod["block.py"] 
    SIMT --> GridMod["grid.py"]
    SIMT --> SubgroupMod["subgroup.py"]
    
    WarpMod --> WarpFuncs["all_nonzero()<br/>any_nonzero()<br/>ballot()<br/>shfl_sync_i32()<br/>match_any()<br/>sync()"]
    
    BlockMod --> BlockFuncs["sync()<br/>SharedArray class<br/>thread_idx()<br/>mem_sync()"]
    
    GridMod --> GridFuncs["memfence()"]
    
    SubgroupMod --> SubgroupFuncs["barrier()<br/>elect()<br/>reduce_add()<br/>shuffle()<br/>broadcast()"]
    
    WarpFuncs --> InternalOps["impl.call_internal()<br/>cuda_all_sync_i32<br/>cuda_ballot_i32<br/>warp_barrier"]
    BlockFuncs --> InternalOps2["impl.call_internal()<br/>block_barrier<br/>workgroupBarrier"]
    SubgroupFuncs --> InternalOps3["impl.call_internal()<br/>subgroupAdd<br/>subgroupBarrier"]
```

Sources: [python/taichi/lang/simt/__init__.py:1-3](), [python/taichi/lang/simt/warp.py:78-94](), [python/taichi/lang/simt/block.py:66-92](), [python/taichi/lang/simt/grid.py:1-5](), [python/taichi/lang/simt/subgroup.py:156-189]()

## Thread Configuration

To effectively use the SIMT model, you must first configure your kernel's thread organization using `ti.loop_config`:

```python
@ti.kernel
def my_kernel():
    ti.loop_config(block_dim=32)
    for i in range(1024):
        # Each iteration runs on a separate thread
        # Threads are organized into blocks of 32 threads each
```

The `block_dim` parameter specifies the number of threads per block. For CUDA, typical values are 32, 64, 128, 256, 512, or 1024, depending on the computation requirements.

Sources: [tests/python/test_simt.py:15-17](), [tests/python/test_simt.py:44-46]()

## Warp-Level Operations

Warps are groups of threads (typically 32 on CUDA) that execute in lockstep. Taichi provides various warp-level operations through the `ti.simt.warp` namespace.

### Thread Voting

Thread voting operations allow threads within a warp to make collective decisions:

| Function | Description |
|----------|-------------|
| `warp.all_nonzero(mask, predicate)` | Returns 1 if all threads in the warp have non-zero `predicate` |
| `warp.any_nonzero(mask, predicate)` | Returns 1 if any thread in the warp has non-zero `predicate` |
| `warp.unique(mask, predicate)` | Returns 1 if exactly one thread in the warp has non-zero `predicate` |
| `warp.ballot(predicate)` | Returns a bit mask of all threads in the warp for which `predicate` is non-zero |

Example:
```python
result = ti.simt.warp.all_nonzero(0xFFFFFFFF, value)  # 0xFFFFFFFF includes all threads
```

The `mask` parameter (typically set to `0xFFFFFFFF` for CUDA) specifies which threads participate in the operation.

Sources: [python/taichi/lang/simt/warp.py:4-17](), [tests/python/test_simt.py:10-35](), [tests/python/test_simt.py:66-91]()

### Data Shuffling

Shuffle operations allow threads to directly read values from other threads within the same warp:

| Function | Description |
|----------|-------------|
| `warp.shfl_sync_i32(mask, val, offset)` | Thread reads `val` from thread at lane `offset` (32-bit int) |
| `warp.shfl_sync_f32(mask, val, offset)` | Thread reads `val` from thread at lane `offset` (32-bit float) |
| `warp.shfl_up_i32(mask, val, offset)` | Thread reads `val` from thread at lane `threadIdx - offset` |
| `warp.shfl_down_i32(mask, val, offset)` | Thread reads `val` from thread at lane `threadIdx + offset` |
| `warp.shfl_xor_i32(mask, val, offset)` | Thread reads `val` from thread at lane `threadIdx ^ offset` |

Example:
```python
# All threads in a warp get the value from thread 0
value = ti.simt.warp.shfl_sync_i32(0xFFFFFFFF, my_value, 0)
```

Sources: [python/taichi/lang/simt/warp.py:20-51](), [tests/python/test_simt.py:211-246](), [tests/python/test_simt.py:278-316]()

### Additional Warp Operations

| Function | Description |
|----------|-------------|
| `warp.match_any(mask, value)` | Returns mask of threads with the same value (Volta+ GPUs only) |
| `warp.match_all(mask, value)` | Returns mask if all threads have the same value (Volta+ GPUs only) |
| `warp.active_mask()` | Returns mask of active threads in the warp |
| `warp.sync(mask)` | Synchronizes threads specified in the mask |

Sources: [python/taichi/lang/simt/warp.py:54-75](), [tests/python/test_simt.py:357-429]()

## Block-Level Operations

Blocks are collections of threads that can synchronize with each other and share memory. Taichi provides block-level operations through the `ti.simt.block` namespace.

### Synchronization

Block-level synchronization ensures all threads in a block reach the same point before proceeding:

```python
ti.simt.block.sync()  # Wait for all threads in the block to reach this point
```

Additional synchronization functions include:

| Function | Description |
|----------|-------------|
| `block.sync_all_nonzero(predicate)` | Sync and return 1 if all threads have non-zero `predicate` |
| `block.sync_any_nonzero(predicate)` | Sync and return 1 if any thread has non-zero `predicate` |
| `block.sync_count_nonzero(predicate)` | Sync and return count of threads with non-zero `predicate` |
| `block.mem_sync()` | Synchronize and ensure memory operations are visible |

Sources: [python/taichi/lang/simt/block.py:11-47](), [tests/python/test_simt.py:38-63](), [tests/python/test_simt.py:94-150]()

### Thread Indexing

To identify a thread's position within a block or grid:

| Function | Description |
|----------|-------------|
| `block.thread_idx()` | Returns the thread's index within its block |
| `block.global_thread_idx()` | Returns the thread's global index |

Sources: [python/taichi/lang/simt/block.py:50-63]()

### Shared Memory

The `SharedArray` class provides block-level shared memory that can be accessed by all threads within a block:

```mermaid
graph TD
    subgraph "SharedArray Implementation"
        Constructor["SharedArray.__init__(shape, dtype)"]
        Subscript["SharedArray.subscript(*indices)"]
        Proxy["shared_array_proxy"]
        ASTBuilder["ast_builder.expr_subscript()"]
    end
    
    subgraph "Block Threads"
        T1["Thread 0"]
        T2["Thread 1"]
        TN["Thread N"]
    end
    
    Constructor --> Proxy
    Subscript --> ASTBuilder
    T1 <--> Subscript
    T2 <--> Subscript
    TN <--> Subscript
```

The `SharedArray` class implementation:

| Method | Function | Implementation |
|--------|----------|----------------|
| `__init__` | Initialize shared array | `impl.expr_init_shared_array(shape, dtype)` |
| `subscript` | Access array elements | `ast_builder.expr_subscript()` with `shared_array_proxy` |
| Shape validation | Ensure valid dimensions | Accepts `int` or `tuple` of `int` values |
| Type support | Handle matrix types | Converts `MatrixType` to `tensor_type` |

Example usage:

```python
# From test_shared_array.py pattern
shared = ti.simt.block.SharedArray((128,), ti.f32)
shared[tid] = value  # Calls subscript() method internally
ti.simt.block.sync()
result = shared[tid]  # Another subscript() call
```

SharedArray supports primitive types (`ti.f32`, `ti.i32`), vector types (`ti.math.vec3`), and tensor types through the `MatrixType` conversion mechanism.

Sources: [python/taichi/lang/simt/block.py:66-92](), [tests/python/test_shared_array.py:118-184]()

## Grid-Level Operations

Grid operations apply across all blocks and are provided through the `ti.simt.grid` namespace:

| Function | Description |
|----------|-------------|
| `grid.memfence()` | Ensures memory operations are visible to all threads across blocks |

Note that grid-level operations are more limited compared to warp and block operations due to the lack of synchronization mechanisms across blocks.

Sources: [python/taichi/lang/simt/grid.py:1-5](), [tests/python/test_simt.py:472-496]()

## Subgroup Operations (Vulkan)

Subgroups are Vulkan's equivalent to CUDA's warps. Taichi provides subgroup operations through the `ti.simt.subgroup` namespace, primarily for the Vulkan backend:

| Category | Functions |
|----------|-----------|
| Synchronization | `barrier()`, `memory_barrier()` |
| Thread operations | `elect()`, `group_size()`, `invocation_id()` |
| Data movement | `broadcast()`, `shuffle()`, `shuffle_up()`, `shuffle_down()` |
| Reductions | `reduce_add()`, `reduce_mul()`, `reduce_min()`, `reduce_max()`, `reduce_and()`, `reduce_or()`, `reduce_xor()` |
| Inclusive scans | `inclusive_add()`, `inclusive_mul()`, `inclusive_min()`, `inclusive_max()`, `inclusive_and()`, `inclusive_or()`, `inclusive_xor()` |

Sources: [python/taichi/lang/simt/subgroup.py:1-189](), [tests/python/test_simt.py:499-556]()

## Backend Compatibility

The SIMT features have different levels of support across Taichi's backends:

| Feature | CUDA | Vulkan | Metal | OpenGL | AMDGPU |
|---------|------|--------|-------|--------|--------|
| Warp operations | ✓ | ✓ (as subgroup) | Limited | Limited | ✓ |
| Block operations | ✓ | ✓ (as workgroup) | ✓ | ✓ | ✓ |
| Shared memory | ✓ | ✓ | ✓ | ✓ | ✓ |
| Grid operations | ✓ | Limited | Limited | Limited | Limited |

Some features, like `match_any` and `match_all`, are only available on specific GPU architectures (CUDA compute capability 7.0+).

Sources: [python/taichi/lang/simt/warp.py:54-67](), [python/taichi/lang/simt/block.py:7-17](), [tests/python/test_simt.py:357-388]()

## Example: Parallel Reduction

Here's a complete example showing how to implement a parallel reduction using SIMT features:

```python
@ti.kernel
def parallel_reduction(arr: ti.types.ndarray(), result: ti.types.ndarray()):
    ti.loop_config(block_dim=256)
    for i in range(arr.shape[0]):
        tid = i % 256
        block_id = i // 256
        
        # Create shared memory for this block
        shared = ti.simt.block.SharedArray((256,), ti.f32)
        
        # Load data into shared memory
        if i < arr.shape[0]:
            shared[tid] = arr[i]
        else:
            shared[tid] = 0
            
        ti.simt.block.sync()
        
        # Perform reduction in shared memory
        s = 128
        while s > 0:
            if tid < s and tid + s < 256:
                shared[tid] += shared[tid + s]
            ti.simt.block.sync()
            s //= 2
            
        # Write result for this block
        if tid == 0:
            result[block_id] = shared[0]
```

This example shows how to use shared memory and block synchronization to implement an efficient parallel reduction algorithm.

Sources: [tests/python/test_shared_array.py:9-58](), [tests/python/test_simt.py:432-448]()

## Best Practices

1. **Choose appropriate block sizes**: Block sizes of 32, 64, 128, 256, or 512 threads are typically most efficient.

2. **Minimize thread divergence**: When threads in a warp take different execution paths, performance suffers.

3. **Use shared memory efficiently**: Shared memory is limited (typically 48KB per block); use it for frequently accessed data.

4. **Balance synchronization**: Thread synchronization is expensive; minimize sync points while ensuring correctness.

5. **Memory coalescing**: Organize memory access patterns so threads in the same warp access adjacent memory locations.

6. **Backend awareness**: Different backends (CUDA, Vulkan, etc.) have different limitations and optimal usage patterns.

Sources: [tests/python/test_simt.py:10-496](), [tests/python/test_shared_array.py:9-186]()

---

# Page: Program Execution

# Program Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [taichi/program/kernel.cpp](taichi/program/kernel.cpp)
- [taichi/program/kernel.h](taichi/program/kernel.h)
- [taichi/program/program.cpp](taichi/program/program.cpp)
- [taichi/program/program.h](taichi/program/program.h)
- [taichi/program/program_impl.h](taichi/program/program_impl.h)
- [taichi/runtime/llvm/llvm_context.cpp](taichi/runtime/llvm/llvm_context.cpp)
- [taichi/runtime/llvm/llvm_context.h](taichi/runtime/llvm/llvm_context.h)
- [taichi/runtime/program_impls/gfx/gfx_program.cpp](taichi/runtime/program_impls/gfx/gfx_program.cpp)
- [taichi/runtime/program_impls/gfx/gfx_program.h](taichi/runtime/program_impls/gfx/gfx_program.h)
- [taichi/runtime/program_impls/llvm/llvm_program.h](taichi/runtime/program_impls/llvm/llvm_program.h)

</details>



This document covers how Taichi programs are initialized, executed, and managed at runtime. It explains the core execution context provided by the `Program` class, backend selection, and the coordination between compilation and runtime execution systems.

For details about the lifecycle of specific program components, see [Program and Kernel Lifecycle](#3.1). For information about memory allocation and data management during execution, see [Memory Management](#3.2).

## Overview

Taichi program execution is orchestrated by the `Program` class, which serves as the central execution context. The `Program` manages backend selection, kernel compilation, SNode tree materialization, and runtime coordination across different compute targets.

```mermaid
graph TB
    subgraph "User Interface"
        Python["Python Frontend<br/>ti.init(), @ti.kernel"]
    end
    
    subgraph "Program Context"
        Program["Program<br/>Central execution context"]
        CompileConfig["CompileConfig<br/>Backend selection & options"]
    end
    
    subgraph "Backend Abstraction"
        ProgramImpl["ProgramImpl<br/>Backend interface"]
        LlvmProgram["LlvmProgramImpl<br/>LLVM backends"]
        GfxProgram["GfxProgramImpl<br/>Graphics API backends"]
    end
    
    subgraph "Execution Services"
        KernelCompMgr["KernelCompilationManager<br/>Compilation coordination"]
        KernelLauncher["KernelLauncher<br/>Execution coordination"]
        Runtime["Backend Runtime<br/>Device management"]
    end
    
    Python --> Program
    Program --> CompileConfig
    Program --> ProgramImpl
    
    ProgramImpl --> LlvmProgram
    ProgramImpl --> GfxProgram
    
    LlvmProgram --> KernelCompMgr
    LlvmProgram --> KernelLauncher
    GfxProgram --> KernelCompMgr
    GfxProgram --> KernelLauncher
    
    KernelCompMgr --> Runtime
    KernelLauncher --> Runtime
```

Sources: [taichi/program/program.h:49-350](), [taichi/program/program_impl.h:28-184]()

## Program Initialization

The `Program` class initializes based on the desired architecture, automatically selecting and configuring the appropriate backend implementation.

```mermaid
graph LR
    subgraph "Program Constructor"
        ArchSelect["Architecture Selection<br/>desired_arch parameter"]
        ConfigSetup["CompileConfig Setup<br/>config.fit()"]
        BackendInit["Backend Initialization<br/>program_impl_ creation"]
    end
    
    subgraph "Backend Selection Logic"
        LLVM_Check{"arch_uses_llvm()?"}
        Metal_Check{"arch == Arch::metal?"}
        Vulkan_Check{"arch == Arch::vulkan?"}
        Other_Check{"Other graphics APIs"}
    end
    
    subgraph "Backend Implementations"
        LlvmProgramImpl["LlvmProgramImpl<br/>CPU, CUDA, AMDGPU, DX12"]
        MetalProgramImpl["MetalProgramImpl<br/>Metal backend"]
        VulkanProgramImpl["VulkanProgramImpl<br/>Vulkan backend"]
        OpenGLProgramImpl["OpenglProgramImpl<br/>OpenGL/GLES backend"]
    end
    
    ArchSelect --> ConfigSetup
    ConfigSetup --> BackendInit
    BackendInit --> LLVM_Check
    
    LLVM_Check -->|Yes| LlvmProgramImpl
    LLVM_Check -->|No| Metal_Check
    Metal_Check -->|Yes| MetalProgramImpl
    Metal_Check -->|No| Vulkan_Check
    Vulkan_Check -->|Yes| VulkanProgramImpl
    Vulkan_Check -->|No| Other_Check
    Other_Check --> OpenGLProgramImpl
```

Sources: [taichi/program/program.cpp:53-161](), [taichi/program/program.cpp:80-133]()

## Backend Architecture

The program execution system uses a polymorphic backend architecture where `ProgramImpl` defines the interface and backend-specific implementations handle execution details.

| Backend Type | Implementation Class | Supported Architectures | Key Features |
|--------------|---------------------|------------------------|--------------|
| LLVM-based | `LlvmProgramImpl` | CPU, CUDA, AMDGPU, DX12 | Native code generation, LLVM optimization |
| Graphics API | `GfxProgramImpl` | Vulkan, OpenGL, Metal, DX11 | SPIR-V compilation, graphics pipeline |

```mermaid
graph TB
    subgraph "ProgramImpl Interface"
        MaterializeRuntime["materialize_runtime()<br/>Initialize backend runtime"]
        CompileSNodeTree["compile_snode_tree_types()<br/>Compile data structures"]
        MaterializeSNodeTree["materialize_snode_tree()<br/>Allocate runtime memory"]
        MakeKernelCompiler["make_kernel_compiler()<br/>Create compilation pipeline"]
        MakeKernelLauncher["make_kernel_launcher()<br/>Create execution pipeline"]
    end
    
    subgraph "LlvmProgramImpl"
        LlvmRuntime["LlvmRuntimeExecutor<br/>LLVM execution engine"]
        LlvmContext["TaichiLLVMContext<br/>LLVM compilation context"]
        LlvmCompiler["llvm::KernelCompiler<br/>LLVM code generation"]
    end
    
    subgraph "GfxProgramImpl"
        GfxRuntime["gfx::GfxRuntime<br/>Graphics API runtime"]
        SNodeTreeMgr["gfx::SNodeTreeManager<br/>Data structure management"]
        SpirvCompiler["spirv::KernelCompiler<br/>SPIR-V code generation"]
    end
    
    MaterializeRuntime --> LlvmRuntime
    MaterializeRuntime --> GfxRuntime
    
    CompileSNodeTree --> LlvmContext
    CompileSNodeTree --> SNodeTreeMgr
    
    MakeKernelCompiler --> LlvmCompiler
    MakeKernelCompiler --> SpirvCompiler
```

Sources: [taichi/program/program_impl.h:28-184](), [taichi/runtime/program_impls/llvm/llvm_program.h:37-281](), [taichi/runtime/program_impls/gfx/gfx_program.h:9-96]()

## Kernel Compilation and Execution Flow

Program execution involves a multi-stage process from kernel definition to execution on the target device.

```mermaid
graph TD
    subgraph "Kernel Definition"
        UserKernel["@ti.kernel<br/>User-defined function"]
        KernelClass["Kernel class<br/>Callable representation"]
    end
    
    subgraph "Compilation Pipeline"
        CompileKernel["Program::compile_kernel()<br/>Trigger compilation"]
        KernelCompMgr["KernelCompilationManager<br/>load_or_compile()"]
        CompiledData["CompiledKernelData<br/>Backend-specific artifact"]
    end
    
    subgraph "Execution Pipeline"
        LaunchContext["LaunchContextBuilder<br/>Argument preparation"]
        LaunchKernel["Program::launch_kernel()<br/>Trigger execution"]
        KernelLauncher["KernelLauncher<br/>Device execution"]
    end
    
    subgraph "Backend Runtime"
        Device["Device<br/>Compute/Graphics device"]
        CommandList["CommandList<br/>GPU commands"]
    end
    
    UserKernel --> KernelClass
    KernelClass --> CompileKernel
    CompileKernel --> KernelCompMgr
    KernelCompMgr --> CompiledData
    
    CompiledData --> LaunchContext
    LaunchContext --> LaunchKernel
    LaunchKernel --> KernelLauncher
    KernelLauncher --> Device
    Device --> CommandList
```

Sources: [taichi/program/program.cpp:178-196](), [taichi/program/kernel.h:17-66](), [taichi/program/program_impl.h:166-183]()

## Runtime Materialization

Before kernels can execute, the program must materialize its runtime environment, which includes allocating result buffers and initializing backend-specific resources.

```mermaid
graph LR
    subgraph "Runtime Initialization"
        MaterializeCall["Program::materialize_runtime()"]
        ProgramImplCall["program_impl_->materialize_runtime()"]
    end
    
    subgraph "Backend-Specific Setup"
        ResultBuffer["result_buffer allocation<br/>For runtime queries"]
        Profiler["KernelProfilerBase setup<br/>Performance monitoring"]
        DeviceInit["Device initialization<br/>Compute/Graphics context"]
    end
    
    subgraph "Data Structure Setup"
        SNodeTrees["SNode tree materialization<br/>Field memory allocation"]
        TypeCompilation["Type compilation<br/>Backend-specific layouts"]
    end
    
    MaterializeCall --> ProgramImplCall
    ProgramImplCall --> ResultBuffer
    ProgramImplCall --> Profiler
    ProgramImplCall --> DeviceInit
    
    DeviceInit --> SNodeTrees
    DeviceInit --> TypeCompilation
```

Sources: [taichi/program/program.cpp:198-200](), [taichi/program/program_impl.h:41-42]()

## Program Lifecycle Management

The `Program` class manages its entire lifecycle from initialization to finalization, ensuring proper resource cleanup.

| Phase | Operations | Key Methods |
|-------|------------|-------------|
| Initialization | Backend selection, device setup | `Program::Program()` |
| Runtime Setup | Memory allocation, type compilation | `materialize_runtime()` |
| Execution | Kernel compilation and launching | `compile_kernel()`, `launch_kernel()` |
| Synchronization | Device synchronization, result fetching | `synchronize()`, `fetch_result()` |
| Finalization | Resource cleanup, cache dumping | `finalize()` |

```mermaid
graph TD
    subgraph "Program Lifecycle"
        Init["Program Construction<br/>Backend initialization"]
        Runtime["Runtime Materialization<br/>Device and memory setup"]
        Execute["Execution Phase<br/>Kernel compilation & launch"]
        Sync["Synchronization<br/>Device sync & result fetch"]
        Finalize["Finalization<br/>Resource cleanup"]
    end
    
    subgraph "State Management"
        InstanceCounter["num_instances_<br/>Global instance tracking"]
        FinalizedFlag["finalized_<br/>Cleanup state"]
        CompilationTime["total_compilation_time_<br/>Performance tracking"]
    end
    
    Init --> Runtime
    Runtime --> Execute
    Execute --> Sync
    Sync --> Execute
    Execute --> Finalize
    
    Init --> InstanceCounter
    Finalize --> FinalizedFlag
    Execute --> CompilationTime
```

Sources: [taichi/program/program.cpp:334-357](), [taichi/program/program.h:342-344]()

---

# Page: Program and Kernel Lifecycle

# Program and Kernel Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/taichi/lang/__init__.py](python/taichi/lang/__init__.py)
- [python/taichi/lang/ast/ast_transformer.py](python/taichi/lang/ast/ast_transformer.py)
- [python/taichi/lang/common_ops.py](python/taichi/lang/common_ops.py)
- [python/taichi/lang/expr.py](python/taichi/lang/expr.py)
- [python/taichi/lang/impl.py](python/taichi/lang/impl.py)
- [python/taichi/lang/kernel_arguments.py](python/taichi/lang/kernel_arguments.py)
- [python/taichi/lang/kernel_impl.py](python/taichi/lang/kernel_impl.py)
- [python/taichi/lang/matrix.py](python/taichi/lang/matrix.py)
- [python/taichi/lang/ops.py](python/taichi/lang/ops.py)
- [python/taichi/lang/snode.py](python/taichi/lang/snode.py)
- [python/taichi/lang/struct.py](python/taichi/lang/struct.py)
- [python/taichi/lang/util.py](python/taichi/lang/util.py)
- [taichi/program/kernel.cpp](taichi/program/kernel.cpp)
- [taichi/program/kernel.h](taichi/program/kernel.h)
- [taichi/program/program.cpp](taichi/program/program.cpp)
- [taichi/program/program.h](taichi/program/program.h)
- [taichi/program/program_impl.h](taichi/program/program_impl.h)
- [taichi/runtime/llvm/llvm_context.cpp](taichi/runtime/llvm/llvm_context.cpp)
- [taichi/runtime/llvm/llvm_context.h](taichi/runtime/llvm/llvm_context.h)
- [taichi/runtime/program_impls/gfx/gfx_program.cpp](taichi/runtime/program_impls/gfx/gfx_program.cpp)
- [taichi/runtime/program_impls/gfx/gfx_program.h](taichi/runtime/program_impls/gfx/gfx_program.h)
- [taichi/runtime/program_impls/llvm/llvm_program.h](taichi/runtime/program_impls/llvm/llvm_program.h)
- [tests/python/test_basics.py](tests/python/test_basics.py)
- [tests/python/test_custom_struct.py](tests/python/test_custom_struct.py)
- [tests/python/test_element_wise.py](tests/python/test_element_wise.py)
- [tests/python/test_linalg.py](tests/python/test_linalg.py)
- [tests/python/test_scalar_op.py](tests/python/test_scalar_op.py)
- [tests/python/test_ssa.py](tests/python/test_ssa.py)
- [tests/python/test_struct.py](tests/python/test_struct.py)

</details>



This document explains how Taichi programs and kernels are created, compiled, and executed. It covers the lifecycle of the core execution components in Taichi from initialization to finalization.

For information about the compilation pipeline and IR transformation, see [Compilation Pipeline](#4).

## Overview

Taichi's execution model revolves around two primary components:

1. **Program**: The global context that manages resources, compilation, and execution
2. **Kernel**: Taichi functions decorated with `@ti.kernel` that are JIT-compiled and executed

The lifecycle encompasses how these components are created, how they interact with each other, and how they are eventually destroyed when a Taichi application terminates.

```mermaid
graph TD
    subgraph "Program Lifecycle"
        INIT["Program Initialization
        ti.init()"]
        MATERIALIZE["Program Materialization
        Allocate fields"]
        COMPILE["Kernel Compilation
        JIT compilation"]
        EXECUTE["Kernel Execution
        Launch kernels"]
        SYNC["Synchronization
        ti.sync()"]
        FINALIZE["Program Finalization
        ti.reset()"]
        
        INIT --> MATERIALIZE
        MATERIALIZE --> COMPILE
        COMPILE --> EXECUTE
        EXECUTE --> SYNC
        SYNC --> EXECUTE
        SYNC --> FINALIZE
    end
```

Sources: [python/taichi/lang/impl.py:322-496](), [taichi/program/program.cpp:52-131](), [taichi/program/program.cpp:334-357]()

## Program Initialization

A Taichi program is initialized when `ti.init()` is called. This creates a `PyTaichi` instance in Python and a corresponding `Program` instance in C++.

```mermaid
sequenceDiagram
    participant User
    participant PyTaichi as "PyTaichi (Python)"
    participant Program as "Program (C++)"
    participant ProgramImpl as "ProgramImpl (C++)"
    
    User->>PyTaichi: ti.init(arch=...)
    PyTaichi->>PyTaichi: create_program()
    PyTaichi->>Program: new Program(arch)
    Program->>ProgramImpl: create backend-specific impl
    
    alt arch uses LLVM
        Program->>ProgramImpl: new LlvmProgramImpl()
    else arch is vulkan
        Program->>ProgramImpl: new VulkanProgramImpl()
    else arch is metal
        Program->>ProgramImpl: new MetalProgramImpl()
    else arch is opengl/gles
        Program->>ProgramImpl: new OpenglProgramImpl()
    else arch is dx11
        Program->>ProgramImpl: new Dx11ProgramImpl()
    else arch is dx12
        Program->>ProgramImpl: new Dx12ProgramImpl()
    end
    
    Program-->>PyTaichi: return
    PyTaichi-->>User: return
```

Sources: [python/taichi/lang/impl.py:386-389](). [taichi/program/program.cpp:52-131]()

The `Program` class is the central execution context in Taichi. It manages:

1. Compilation configuration
2. Backend-specific implementation (ProgramImpl)
3. SNode trees (data structures)
4. Kernels and functions
5. Memory allocations
6. Device interfaces

The `PyTaichi` class is the Python-side counterpart that manages:

1. Global variables and fields
2. Gradient variables
3. Matrix fields
4. Runtime state (inside_kernel, compiling_callable)
5. Default data types

Sources: [python/taichi/lang/impl.py:321-496](). [taichi/program/program.h:49-350]()

## Field Materialization

After initialization, fields are typically defined and then materialized. Materialization happens automatically before the first kernel launch or when `ti.root.finalize()` is called.

```mermaid
sequenceDiagram
    participant User
    participant PyTaichi as "PyTaichi"
    participant Program as "Program"
    
    User->>PyTaichi: Define fields (ti.field())
    PyTaichi->>PyTaichi: Register fields
    
    User->>PyTaichi: First kernel launch
    PyTaichi->>PyTaichi: materialize()
    PyTaichi->>PyTaichi: materialize_root_fb()
    PyTaichi->>PyTaichi: _check_field_not_placed()
    PyTaichi->>PyTaichi: _check_gradient_field_not_placed()
    PyTaichi->>PyTaichi: _check_matrix_field_member_shape()
    PyTaichi->>Program: add_snode_tree()
    Program->>Program: materialize_snode_tree()
```

Sources: [python/taichi/lang/impl.py:470-484](). [taichi/program/program.cpp:238-255]()

## Kernel Definition and Compilation

Kernels in Taichi are defined using the `@ti.kernel` decorator. When a kernel is defined, it's registered with the `PyTaichi` instance but not immediately compiled.

```mermaid
graph TD
    subgraph "Kernel Definition"
        DECORATE["@ti.kernel decorator"]
        FUNC["Python function"]
        KERNEL_OBJ["Kernel object"]
        
        DECORATE -->|"Wraps"| FUNC
        FUNC -->|"Creates"| KERNEL_OBJ
        KERNEL_OBJ -->|"Registered with"| PYTAICHI["PyTaichi.kernels"]
    end
    
    subgraph "Kernel Compilation (JIT)"
        FIRST_CALL["First kernel call"]
        AST_TRANSFORM["AST transformation"]
        COMPILE["Compile kernel"]
        CACHE["Cache compiled kernel"]
        
        FIRST_CALL --> AST_TRANSFORM
        AST_TRANSFORM --> COMPILE
        COMPILE --> CACHE
    end
    
    KERNEL_OBJ --> FIRST_CALL
```

Sources: [python/taichi/lang/kernel_impl.py:533-567](). [python/taichi/lang/ast/ast_transformer.py:69-971]()

When a kernel is first called:

1. The Python AST is transformed into Taichi IR
2. The kernel is compiled for the target architecture
3. The compiled kernel is cached for future calls

```python
@ti.kernel
def compute(x: ti.i32) -> ti.i32:
    return x * x

# First call: AST transformation, compilation
result = compute(5)  

# Subsequent calls: use cached compiled kernel
result = compute(10)
```

Sources: [python/taichi/lang/kernel_impl.py:117-188](). [taichi/program/program.cpp:178-188]()

## Kernel Execution

When a kernel is called, Taichi:

1. Processes the arguments
2. Retrieves or compiles the kernel
3. Creates a launch context with the arguments
4. Launches the kernel on the target device
5. Retrieves the results if any

```mermaid
sequenceDiagram
    participant User
    participant Kernel as "Kernel"
    participant Program as "Program"
    participant KernelLauncher as "KernelLauncher"
    
    User->>Kernel: Call kernel with arguments
    Kernel->>Kernel: Process arguments
    Kernel->>Program: compile_kernel() if needed
    Kernel->>Kernel: make_launch_context()
    Kernel->>Program: launch_kernel()
    Program->>KernelLauncher: launch_kernel()
    KernelLauncher->>KernelLauncher: Execute on device
    KernelLauncher-->>Program: Return
    Program-->>Kernel: Return
    Kernel-->>User: Return results
```

Sources: [python/taichi/lang/kernel_impl.py:117-188](). [taichi/program/program.cpp:190-196]()

## Synchronization

Taichi operations are asynchronous by default. The `ti.sync()` function ensures all pending operations are completed before continuing.

```mermaid
sequenceDiagram
    participant User
    participant PyTaichi as "PyTaichi"
    participant Program as "Program"
    participant ProgramImpl as "ProgramImpl"
    
    User->>PyTaichi: ti.sync()
    PyTaichi->>PyTaichi: materialize()
    PyTaichi->>Program: synchronize()
    Program->>ProgramImpl: synchronize()
    ProgramImpl-->>Program: Return
    Program-->>PyTaichi: Return
    PyTaichi-->>User: Return
```

Sources: [python/taichi/lang/impl.py:497-500](). [taichi/program/program.cpp:261-263]()

## Program Finalization

When a Taichi program is no longer needed, it should be finalized to release resources. This happens automatically when `ti.reset()` is called or when the Python process exits.

```mermaid
sequenceDiagram
    participant User
    participant PyTaichi as "PyTaichi"
    participant Program as "Program"
    participant ProgramImpl as "ProgramImpl"
    
    User->>PyTaichi: ti.reset()
    PyTaichi->>Program: finalize()
    Program->>Program: synchronize()
    Program->>ProgramImpl: finalize()
    Program->>Program: Reset state
    Program-->>PyTaichi: Return
    PyTaichi->>PyTaichi: clear()
    PyTaichi-->>User: Return
```

Sources: [python/taichi/lang/impl.py:509-517](). [taichi/program/program.cpp:334-357]()

## Kernel Arguments and Return Values

Taichi kernels support various types of arguments and return values:

| Type | Description | Example |
|------|-------------|---------|
| Primitive types | Basic data types | `ti.i32`, `ti.f32` |
| Matrix/Vector | Matrix and vector types | `ti.Matrix`, `ti.Vector` |
| Struct | Custom struct types | `ti.Struct` |
| Ndarray | External arrays | `ti.types.ndarray()` |
| Template | Type-agnostic parameters | `ti.template()` |
| Texture | GPU textures | `ti.types.texture()` |

Arguments are processed when a kernel is called:

```mermaid
graph TD
    subgraph "Kernel Argument Processing"
        CALL["Kernel call"]
        PROCESS["Process arguments"]
        VALIDATE["Validate types"]
        CONVERT["Convert to Taichi types"]
        LAUNCH["Launch kernel"]
        
        CALL --> PROCESS
        PROCESS --> VALIDATE
        VALIDATE --> CONVERT
        CONVERT --> LAUNCH
    end
```

Sources: [python/taichi/lang/kernel_impl.py:163-197](). [python/taichi/lang/kernel_arguments.py:49-144]()

## Function vs. Kernel

Taichi distinguishes between kernels (`@ti.kernel`) and functions (`@ti.func`):

| Feature | Kernel | Function |
|---------|--------|----------|
| Can be called from Python | Yes | No |
| Can be called from Taichi scope | No | Yes |
| Supports return values | Yes | Yes |
| JIT compiled | Yes | Yes |
| Supports parallel execution | Yes | No |
| Requires type annotations | Yes | No |

Functions are inlined into kernels during compilation, while kernels are compiled as separate units.

```mermaid
graph TD
    subgraph "Kernel vs Function"
        KERNEL["@ti.kernel"]
        FUNC["@ti.func"]
        PYTHON["Python Scope"]
        TAICHI["Taichi Scope"]
        
        PYTHON -->|"Can call"| KERNEL
        KERNEL -->|"Can call"| FUNC
        FUNC -->|"Can call"| FUNC
        TAICHI -->|"Cannot call"| KERNEL
        TAICHI -->|"Can call"| FUNC
    end
```

Sources: [python/taichi/lang/kernel_impl.py:54-88](). [python/taichi/lang/kernel_impl.py:200-317]()

## Real Functions

Taichi also supports "real functions" with the `@ti.real_func` decorator. Unlike regular functions that are inlined, real functions are compiled as separate units and can be called from kernels.

```mermaid
graph TD
    subgraph "Real Function Compilation"
        REAL_FUNC["@ti.real_func"]
        COMPILE["Compile as separate unit"]
        CALL["Call from kernel"]
        
        REAL_FUNC --> COMPILE
        COMPILE --> CALL
    end
```

Sources: [python/taichi/lang/kernel_impl.py:91-93](). [python/taichi/lang/kernel_impl.py:230-239]()

## Backend-Specific Implementation

The `Program` class delegates most of its functionality to a backend-specific `ProgramImpl` class. This allows Taichi to support multiple backends (CPU, CUDA, Vulkan, Metal, etc.) with a unified interface.

```mermaid
graph TD
    subgraph "Program Implementation Hierarchy"
        PROGRAM["Program"]
        PROGRAM_IMPL["ProgramImpl (Abstract)"]
        LLVM_IMPL["LlvmProgramImpl"]
        VULKAN_IMPL["VulkanProgramImpl"]
        METAL_IMPL["MetalProgramImpl"]
        OPENGL_IMPL["OpenglProgramImpl"]
        DX11_IMPL["Dx11ProgramImpl"]
        DX12_IMPL["Dx12ProgramImpl"]
        
        PROGRAM -->|"Contains"| PROGRAM_IMPL
        PROGRAM_IMPL -->|"Inherited by"| LLVM_IMPL
        PROGRAM_IMPL -->|"Inherited by"| VULKAN_IMPL
        PROGRAM_IMPL -->|"Inherited by"| METAL_IMPL
        PROGRAM_IMPL -->|"Inherited by"| OPENGL_IMPL
        PROGRAM_IMPL -->|"Inherited by"| DX11_IMPL
        PROGRAM_IMPL -->|"Inherited by"| DX12_IMPL
    end
```

Sources: [taichi/program/program.cpp:76-133](). [taichi/program/program_impl.h:28-249]()

## Complete Lifecycle Diagram

The following diagram shows the complete lifecycle of a Taichi program and its kernels:

```mermaid
sequenceDiagram
    participant User
    participant PyTaichi
    participant Program
    participant ProgramImpl
    participant Kernel
    
    User->>PyTaichi: ti.init(arch=...)
    PyTaichi->>Program: new Program(arch)
    Program->>ProgramImpl: Create backend-specific impl
    
    User->>PyTaichi: Define fields
    
    User->>PyTaichi: Define kernel (@ti.kernel)
    PyTaichi->>PyTaichi: Register kernel
    
    User->>Kernel: Call kernel
    Kernel->>PyTaichi: materialize() (first call)
    PyTaichi->>Program: materialize_runtime()
    
    Kernel->>Program: compile_kernel()
    Program->>ProgramImpl: get_kernel_compilation_manager()
    
    Kernel->>Kernel: make_launch_context()
    Kernel->>Program: launch_kernel()
    Program->>ProgramImpl: get_kernel_launcher().launch_kernel()
    
    User->>PyTaichi: ti.sync()
    PyTaichi->>Program: synchronize()
    Program->>ProgramImpl: synchronize()
    
    User->>PyTaichi: ti.reset()
    PyTaichi->>Program: finalize()
    Program->>ProgramImpl: finalize()
```

Sources: [python/taichi/lang/impl.py:321-517](). [taichi/program/program.cpp:52-357]()

## Summary

The Taichi program and kernel lifecycle involves several key stages:

1. **Initialization**: Creating the program context and backend-specific implementation
2. **Field Definition**: Defining fields and data structures
3. **Materialization**: Allocating memory for fields and data structures
4. **Kernel Definition**: Defining kernels with the `@ti.kernel` decorator
5. **Compilation**: JIT-compiling kernels when they are first called
6. **Execution**: Launching kernels with arguments
7. **Synchronization**: Ensuring all operations are completed
8. **Finalization**: Releasing resources when the program is no longer needed

Understanding this lifecycle is essential for writing efficient Taichi programs and debugging issues related to program execution.

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [taichi/program/kernel.cpp](taichi/program/kernel.cpp)
- [taichi/program/kernel.h](taichi/program/kernel.h)
- [taichi/program/program.cpp](taichi/program/program.cpp)
- [taichi/program/program.h](taichi/program/program.h)
- [taichi/program/program_impl.h](taichi/program/program_impl.h)
- [taichi/runtime/llvm/llvm_context.cpp](taichi/runtime/llvm/llvm_context.cpp)
- [taichi/runtime/llvm/llvm_context.h](taichi/runtime/llvm/llvm_context.h)
- [taichi/runtime/program_impls/gfx/gfx_program.cpp](taichi/runtime/program_impls/gfx/gfx_program.cpp)
- [taichi/runtime/program_impls/gfx/gfx_program.h](taichi/runtime/program_impls/gfx/gfx_program.h)
- [taichi/runtime/program_impls/llvm/llvm_program.h](taichi/runtime/program_impls/llvm/llvm_program.h)
- [taichi/transforms/scalar_pointer_lowerer.cpp](taichi/transforms/scalar_pointer_lowerer.cpp)
- [taichi/transforms/utils.cpp](taichi/transforms/utils.cpp)
- [taichi/transforms/utils.h](taichi/transforms/utils.h)
- [tests/python/test_dynamic.py](tests/python/test_dynamic.py)
- [tests/python/test_internal_func.py](tests/python/test_internal_func.py)
- [tests/python/test_sparse_activate.py](tests/python/test_sparse_activate.py)
- [tests/python/test_sparse_basics.py](tests/python/test_sparse_basics.py)
- [tests/python/test_sparse_deactivate.py](tests/python/test_sparse_deactivate.py)
- [tests/python/test_sparse_parallel.py](tests/python/test_sparse_parallel.py)
- [tests/python/test_struct_for_dynamic.py](tests/python/test_struct_for_dynamic.py)

</details>



This document covers Taichi's memory management system, which handles allocation, deallocation, and synchronization of memory for fields, SNode trees, and ndarrays across different backends. For information about SNode data structures, see [Sparse Data Structures](#2.3).

## Overview

Taichi's memory management system is responsible for:

1. Allocating memory for SNode trees (hierarchical data structures)
2. Managing dynamic memory for sparse computation
3. Handling device memory allocation for ndarrays and textures
4. Synchronizing memory between host and device
5. Cleaning up resources when they are no longer needed

The memory management system is designed to work across multiple backends (CPU, CUDA, Vulkan, etc.) with a unified interface.

Sources: [taichi/program/program.h:244-248](), [taichi/program/program.h:276-280]()

## Memory Management Architecture

```mermaid
graph TD
    subgraph "User Code"
        USER["User Python Code"]
    end

    subgraph "Program Interface"
        PROGRAM["Program"]
        PROGRAM_IMPL["ProgramImpl"]
    end

    subgraph "Memory Management"
        SNODE_TREE["SNodeTree"]
        RUNTIME_EXEC["LlvmRuntimeExecutor"]
        DEVICE_ALLOC["DeviceAllocation"]
        NDARRAY["Ndarray"]
        ARGPACK["ArgPack"]
        TEXTURE["Texture"]
    end

    subgraph "Backend-Specific"
        LLVM_IMPL["LlvmProgramImpl"]
        GFX_IMPL["GfxProgramImpl"]
        SNODE_TREE_MGR["SNodeTreeManager"]
    end

    USER --> PROGRAM
    PROGRAM --> PROGRAM_IMPL
    PROGRAM_IMPL --> LLVM_IMPL
    PROGRAM_IMPL --> GFX_IMPL
    
    LLVM_IMPL --> RUNTIME_EXEC
    GFX_IMPL --> SNODE_TREE_MGR
    
    PROGRAM --> SNODE_TREE
    PROGRAM --> NDARRAY
    PROGRAM --> ARGPACK
    PROGRAM --> TEXTURE
    
    NDARRAY --> DEVICE_ALLOC
    ARGPACK --> DEVICE_ALLOC
    TEXTURE --> DEVICE_ALLOC
    
    RUNTIME_EXEC --> DEVICE_ALLOC
    SNODE_TREE_MGR --> DEVICE_ALLOC
```

Sources: [taichi/program/program.h:324-349](), [taichi/runtime/program_impls/llvm/llvm_program.h:124-127](), [taichi/runtime/program_impls/gfx/gfx_program.h:44-51]()

## SNode Tree Memory Management

SNode trees are hierarchical data structures that represent fields in Taichi. The memory for SNode trees is managed through the following process:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Program as "Program"
    participant ProgramImpl as "ProgramImpl"
    participant SNodeTree as "SNodeTree"
    
    User->>Program: add_snode_tree(root, compile_only)
    Program->>Program: allocate_snode_tree_id()
    Program->>ProgramImpl: compile_snode_tree_types(tree)
    alt compile_only == false
        Program->>ProgramImpl: materialize_snode_tree(tree, result_buffer)
    end
    Program->>Program: Store SNodeTree
    Program-->>User: Return SNodeTree pointer
    
    User->>Program: destroy_snode_tree(tree)
    Program->>Program: Remove cached RW accessors
    Program->>ProgramImpl: destroy_snode_tree(tree)
    Program->>Program: free_snode_tree_ids_.push(tree->id())
```

Sources: [taichi/program/program.cpp:214-255](), [taichi/program/program.cpp:238-236]()

### SNode Tree Allocation

When a field is created in Taichi, an SNode tree is constructed and memory is allocated for it:

1. `Program::add_snode_tree()` is called to add a new SNode tree
2. A unique ID is allocated for the tree using `allocate_snode_tree_id()`
3. `compile_snode_tree_types()` compiles the SNode tree structure
4. `materialize_snode_tree()` allocates memory for the tree
5. The SNode tree is stored in the `snode_trees_` vector

Sources: [taichi/program/program.cpp:238-255](), [taichi/program/program.h:334-336]()

### SNode Tree Deallocation

When an SNode tree is no longer needed, it is destroyed:

1. `Program::destroy_snode_tree()` is called
2. Cached read/write accessors for the tree are removed
3. `ProgramImpl::destroy_snode_tree()` frees the memory
4. The tree ID is pushed back to `free_snode_tree_ids_` for reuse

Sources: [taichi/program/program.cpp:214-236](), [taichi/program/program.h:336]()

## Dynamic Memory Management

Taichi supports dynamic memory allocation for sparse computation through pointer and dynamic SNodes.

```mermaid
graph TD
    subgraph "SNode Types"
        DENSE["Dense SNode"]
        POINTER["Pointer SNode"]
        DYNAMIC["Dynamic SNode"]
        PLACE["Place SNode"]
    end
    
    subgraph "Memory Operations"
        ACTIVATE["ti.activate(snode, indices)"]
        DEACTIVATE["ti.deactivate(snode, indices)"]
        APPEND["ti.append(snode, indices, val)"]
        LENGTH["ti.length(snode, indices)"]
    end
    
    subgraph "Internal Management"
        LIST_MGR["ListManager"]
        NODE_MGR["NodeManager"]
    end
    
    DENSE --> POINTER
    DENSE --> DYNAMIC
    POINTER --> PLACE
    DYNAMIC --> PLACE
    
    ACTIVATE --> POINTER
    DEACTIVATE --> POINTER
    APPEND --> DYNAMIC
    LENGTH --> DYNAMIC
    
    POINTER --> NODE_MGR
    DYNAMIC --> LIST_MGR
```

Sources: [tests/python/test_dynamic.py:9-23](), [tests/python/test_sparse_deactivate.py:6-36](), [tests/python/test_sparse_activate.py:6-31]()

### Pointer SNodes

Pointer SNodes provide sparse storage by allocating memory only for active blocks:

- Memory is allocated when a block is accessed or explicitly activated
- `ti.activate(snode, indices)` activates a block at the specified indices
- `ti.deactivate(snode, indices)` deactivates a block, freeing its memory
- `ti.is_active(snode, indices)` checks if a block is active

Sources: [tests/python/test_sparse_basics.py:7-105](), [tests/python/test_sparse_deactivate.py:6-36]()

### Dynamic SNodes

Dynamic SNodes provide variable-length arrays:

- `ti.append(snode, indices, val)` appends a value to a dynamic SNode
- `ti.length(snode, indices)` returns the current length of a dynamic SNode
- Memory is automatically managed as elements are added

Sources: [tests/python/test_dynamic.py:67-110](), [tests/python/test_struct_for_dynamic.py:9-50]()

## Ndarray Memory Management

Ndarrays are external arrays that can be used for interoperability with other libraries like NumPy.

```mermaid
graph TD
    subgraph "Ndarray Creation"
        CREATE["Program::create_ndarray()"]
        ALLOC["allocate_memory_on_device()"]
        FILL["fill_ndarray_fast_u32()"]
    end
    
    subgraph "Ndarray Lifecycle"
        STORE["ndarrays_[ndarray] = std::move(arr)"]
        DELETE["Program::delete_ndarray()"]
        CHECK["used_in_kernel()"]
        ERASE["ndarrays_.erase(ndarray)"]
    end
    
    CREATE --> ALLOC
    CREATE --> FILL
    CREATE --> STORE
    
    DELETE --> CHECK
    CHECK -->|"No pending kernels"| ERASE
```

Sources: [taichi/program/program.cpp:376-400](), [taichi/program/program.cpp:410-426]()

### Ndarray Allocation

When an ndarray is created:

1. `Program::create_ndarray()` is called with the data type, shape, and layout
2. Memory is allocated on the device using `allocate_memory_on_device()`
3. If `zero_fill` is true, the memory is filled with zeros
4. The ndarray is stored in the `ndarrays_` map

Sources: [taichi/program/program.cpp:376-400]()

### Ndarray Deallocation

When an ndarray is no longer needed:

1. `Program::delete_ndarray()` is called
2. The system checks if the ndarray is used in any pending kernels
3. If not, the ndarray is removed from the `ndarrays_` map, which frees its memory

Sources: [taichi/program/program.cpp:410-426]()

## Memory Synchronization

Memory synchronization is necessary to ensure data consistency between the host and device:

```mermaid
graph TD
    subgraph "Synchronization Methods"
        SYNC["Program::synchronize()"]
        FLUSH["Program::flush()"]
    end
    
    subgraph "Backend Implementation"
        IMPL_SYNC["ProgramImpl::synchronize()"]
        IMPL_FLUSH["ProgramImpl::flush()"]
    end
    
    subgraph "Backend-Specific"
        LLVM_SYNC["LlvmRuntimeExecutor::synchronize()"]
        GFX_SYNC["GfxRuntime::synchronize()"]
    end
    
    SYNC --> IMPL_SYNC
    FLUSH --> IMPL_FLUSH
    
    IMPL_SYNC --> LLVM_SYNC
    IMPL_SYNC --> GFX_SYNC
    IMPL_FLUSH --> LLVM_SYNC
    IMPL_FLUSH --> GFX_SYNC
```

Sources: [taichi/program/program.cpp:261-267](), [taichi/program/program_impl.h:62-69]()

### Synchronization Methods

- `Program::synchronize()` blocks until all pending operations are complete
- `Program::flush()` submits all pending operations but may not block
- These methods ensure that memory operations are visible to both host and device

Sources: [taichi/program/program.cpp:261-267](), [taichi/program/program_impl.h:62-69]()

## Backend-Specific Memory Management

Different backends have different memory management implementations:

### LLVM Backend

For CPU, CUDA, and AMDGPU:

- Uses `LlvmRuntimeExecutor` to manage memory
- Allocates memory directly on the device
- Provides direct pointer access to memory

Sources: [taichi/runtime/program_impls/llvm/llvm_program.h:124-127](), [taichi/runtime/program_impls/llvm/llvm_program.h:114-116]()

### Graphics Backends

For Vulkan, Metal, OpenGL, etc.:

- Uses `GfxRuntime` and `SNodeTreeManager` to manage memory
- Allocates memory through graphics APIs
- May require explicit memory transfers

Sources: [taichi/runtime/program_impls/gfx/gfx_program.h:44-51](), [taichi/runtime/program_impls/gfx/gfx_program.h:92-95]()

## Memory Profiling

Taichi provides memory profiling capabilities to help users understand memory usage:

```mermaid
graph TD
    subgraph "Memory Profiling"
        PROFILE["Program::print_memory_profiler_info()"]
        IMPL_PROFILE["ProgramImpl::print_memory_profiler_info()"]
        LLVM_PROFILE["LlvmRuntimeExecutor::print_memory_profiler_info()"]
    end
    
    PROFILE --> IMPL_PROFILE
    IMPL_PROFILE --> LLVM_PROFILE
```

Sources: [taichi/program/program.cpp:367-369](), [taichi/program/program_impl.h:134-139]()

## Program Finalization

When a Taichi program is finalized, all memory resources are cleaned up:

```mermaid
sequenceDiagram
    participant Program
    participant ProgramImpl
    participant HostMemoryPool
    
    Program->>Program: finalize()
    Program->>Program: synchronize()
    Program->>ProgramImpl: finalize()
    Program->>Program: Reset counters and config
    Program->>HostMemoryPool: reset()
```

Sources: [taichi/program/program.cpp:334-357]()

During finalization:

1. `Program::finalize()` is called
2. All pending operations are synchronized
3. Backend-specific finalization is performed
4. Counters and configuration are reset
5. The host memory pool is reset

Sources: [taichi/program/program.cpp:334-357]()

## Memory Management in Different Backends

The memory management system is designed to work across different backends with a unified interface:

| Backend | Memory Allocation | Memory Synchronization | Dynamic Memory Support |
|---------|-------------------|------------------------|------------------------|
| CPU     | Direct allocation | Minimal synchronization | Full support |
| CUDA    | CUDA device memory | CUDA synchronization | Full support |
| AMDGPU  | AMDGPU device memory | AMDGPU synchronization | Full support |
| Vulkan  | Vulkan buffers | Vulkan barriers | Limited support |
| Metal   | Metal buffers | Metal command buffers | Limited support |
| OpenGL  | OpenGL buffers | OpenGL fences | Limited support |
| DirectX | DirectX buffers | DirectX fences | Limited support |

Sources: [taichi/program/program.cpp:52-133](), [taichi/runtime/program_impls/gfx/gfx_program.h:14-18]()

## Memory Layout and Data Alignment

Taichi ensures proper memory layout and alignment for different backends:

```mermaid
graph TD
    subgraph "Memory Layout"
        LAYOUT["Data Layout"]
        STRUCT_LAYOUT["Struct Layout"]
        ARGPACK_LAYOUT["ArgPack Layout"]
    end
    
    subgraph "Backend-Specific Layout"
        LLVM_LAYOUT["LLVM Data Layout"]
        GFX_LAYOUT["Graphics API Layout"]
    end
    
    subgraph "Layout Methods"
        GET_LAYOUT["get_kernel_return_data_layout()"]
        GET_ARG_LAYOUT["get_kernel_argument_data_layout()"]
        GET_STRUCT_LAYOUT["get_struct_type_with_data_layout()"]
    end
    
    LAYOUT --> LLVM_LAYOUT
    LAYOUT --> GFX_LAYOUT
    
    STRUCT_LAYOUT --> GET_STRUCT_LAYOUT
    ARGPACK_LAYOUT --> GET_LAYOUT
    ARGPACK_LAYOUT --> GET_ARG_LAYOUT
```

Sources: [taichi/runtime/llvm/llvm_context.cpp:744-765](), [taichi/program/program.h:217-229](), [taichi/program/program.h:152-158]()

## Conclusion

Taichi's memory management system provides a unified interface for managing memory across different backends, supporting both dense and sparse computations. It handles allocation, deallocation, and synchronization of memory for fields, SNode trees, and ndarrays, allowing users to focus on their computational tasks without worrying about the details of memory management.

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [taichi/inc/statements.inc.h](taichi/inc/statements.inc.h)
- [taichi/ir/expr.cpp](taichi/ir/expr.cpp)
- [taichi/ir/expr.h](taichi/ir/expr.h)
- [taichi/ir/expression.h](taichi/ir/expression.h)
- [taichi/ir/frontend_ir.cpp](taichi/ir/frontend_ir.cpp)
- [taichi/ir/frontend_ir.h](taichi/ir/frontend_ir.h)
- [taichi/ir/ir.cpp](taichi/ir/ir.cpp)
- [taichi/ir/ir.h](taichi/ir/ir.h)
- [taichi/ir/statements.cpp](taichi/ir/statements.cpp)
- [taichi/ir/statements.h](taichi/ir/statements.h)
- [taichi/ir/transforms.h](taichi/ir/transforms.h)
- [taichi/program/compile_config.cpp](taichi/program/compile_config.cpp)
- [taichi/program/compile_config.h](taichi/program/compile_config.h)
- [taichi/python/export_lang.cpp](taichi/python/export_lang.cpp)
- [taichi/transforms/compile_to_offloads.cpp](taichi/transforms/compile_to_offloads.cpp)
- [taichi/transforms/ir_printer.cpp](taichi/transforms/ir_printer.cpp)
- [taichi/transforms/lower_ast.cpp](taichi/transforms/lower_ast.cpp)
- [taichi/transforms/offload.cpp](taichi/transforms/offload.cpp)
- [taichi/transforms/scalarize.cpp](taichi/transforms/scalarize.cpp)
- [taichi/transforms/simplify.cpp](taichi/transforms/simplify.cpp)
- [taichi/transforms/type_check.cpp](taichi/transforms/type_check.cpp)
- [tests/cpp/ir/frontend_type_inference_test.cpp](tests/cpp/ir/frontend_type_inference_test.cpp)
- [tests/cpp/transforms/half2_vectorization_test.cpp](tests/cpp/transforms/half2_vectorization_test.cpp)
- [tests/cpp/transforms/scalarize_test.cpp](tests/cpp/transforms/scalarize_test.cpp)
- [tests/python/test_get_external_tensor_shape.py](tests/python/test_get_external_tensor_shape.py)
- [tests/python/test_matrix.py](tests/python/test_matrix.py)
- [tests/python/test_mpm88.py](tests/python/test_mpm88.py)
- [tests/python/test_type_check.py](tests/python/test_type_check.py)

</details>



This document explains the compilation pipeline in Taichi, which transforms Python code into executable kernels for various backends. The pipeline consists of multiple stages that progressively lower high-level Taichi code into optimized, device-specific code.

For information about specific backend implementations, see [Backend Systems](#5).

## Overview of the Compilation Process

Taichi's compilation pipeline transforms Python code decorated with `@ti.kernel` into optimized code that can run on various hardware backends. The process involves several key stages:

```mermaid
flowchart TD
    subgraph "Python Code"
        PY["Python with @ti.kernel"]
    end

    subgraph "Frontend IR"
        AST["Python AST"]
        FIR["Frontend IR"]
    end

    subgraph "Core IR"
        CIR["Core IR (SSA Form)"]
        OPT["IR Optimization Passes"]
    end

    subgraph "Backend-Specific"
        OFF["Offloaded Tasks"]
        LLVM["LLVM IR (CPU/CUDA)"]
        SPIRV["SPIRV (Vulkan/Metal)"]
        EXE["Executable Code"]
    end

    PY --> AST
    AST --> FIR
    FIR --> CIR
    CIR --> OPT
    OPT --> OFF
    OFF --> LLVM
    OFF --> SPIRV
    LLVM --> EXE
    SPIRV --> EXE
```

Sources: [taichi/transforms/compile_to_offloads.cpp:16-334](), [taichi/ir/frontend_ir.cpp:1-855](), [taichi/python/export_lang.cpp:1-100]()

## Frontend Processing

When a Taichi kernel is invoked, the Python code is first processed by the frontend:

1. **AST Transformation**: The Python AST is captured and transformed into Taichi's frontend IR
2. **Type Checking**: Types are inferred and checked for consistency
3. **Frontend IR Construction**: A tree-like structure representing the program is built

```mermaid
flowchart LR
    subgraph "Python Code"
        PY_KERNEL["@ti.kernel def func()"]
    end

    subgraph "AST Processing"
        PY_AST["Python AST"]
        TRANSFORM["AST Transformer"]
    end

    subgraph "Frontend IR"
        FIR_STMTS["Frontend Statements
        - FrontendForStmt
        - FrontendIfStmt
        - FrontendAssignStmt"]
        FIR_EXPRS["Frontend Expressions
        - BinaryOpExpression
        - UnaryOpExpression
        - FieldExpression"]
    end

    PY_KERNEL --> PY_AST
    PY_AST --> TRANSFORM
    TRANSFORM --> FIR_STMTS
    TRANSFORM --> FIR_EXPRS
```

Sources: [taichi/ir/frontend_ir.h:15-768](), [taichi/python/export_lang.cpp:298-351]()

### Frontend IR

The Frontend IR consists of high-level statements and expressions that closely mirror the structure of the original Python code. Key components include:

- **Statements**: `FrontendForStmt`, `FrontendIfStmt`, `FrontendAssignStmt`, etc.
- **Expressions**: `BinaryOpExpression`, `UnaryOpExpression`, `FieldExpression`, etc.

Frontend IR nodes contain type information and debug information from the original Python code.

Sources: [taichi/ir/frontend_ir.h:36-768](), [taichi/ir/frontend_ir.cpp:26-855]()

## IR Lowering

The Frontend IR is then lowered to Core IR, which is in Static Single Assignment (SSA) form:

```mermaid
flowchart TD
    subgraph "Frontend IR"
        FIR["Frontend IR Tree"]
    end

    subgraph "Lowering Process"
        LOWER["lower_ast Transform"]
        TYPE_CHECK["frontend_type_check"]
    end

    subgraph "Core IR"
        SSA["SSA Form Statements"]
        ALLOCA["AllocaStmt"]
        BINARY["BinaryOpStmt"]
        UNARY["UnaryOpStmt"]
        GLOBAL["GlobalPtrStmt"]
        STORE["GlobalStoreStmt"]
        LOAD["GlobalLoadStmt"]
    end

    FIR --> TYPE_CHECK
    TYPE_CHECK --> LOWER
    LOWER --> SSA
    SSA --> ALLOCA
    SSA --> BINARY
    SSA --> UNARY
    SSA --> GLOBAL
    SSA --> STORE
    SSA --> LOAD
```

Sources: [taichi/transforms/lower_ast.cpp:31-656](), [taichi/transforms/compile_to_offloads.cpp:42-46](), [taichi/ir/statements.h:19-1000]()

### Core IR Structure

The Core IR is a flat list of statements in SSA form. Key statement types include:

- **AllocaStmt**: Allocates local variables
- **BinaryOpStmt/UnaryOpStmt**: Arithmetic and logical operations
- **GlobalPtrStmt**: Pointers to global data (fields)
- **GlobalLoadStmt/GlobalStoreStmt**: Memory operations
- **IfStmt/WhileStmt**: Control flow

Sources: [taichi/ir/statements.h:19-650](), [taichi/ir/ir.h:227-1000]()

## Type Checking and Inference

Taichi performs type checking and inference throughout the compilation pipeline:

1. **Frontend Type Checking**: Initial type inference during AST transformation
2. **Core IR Type Checking**: Rigorous type checking after lowering
3. **Type Promotion**: Automatic promotion of types in binary operations

```mermaid
flowchart LR
    subgraph "Type Checking Phases"
        FTC["Frontend Type Check"]
        CTC["Core IR Type Check"]
    end

    subgraph "Type Operations"
        INFER["Type Inference"]
        PROMOTE["Type Promotion"]
        CAST["Implicit/Explicit Casting"]
    end

    FTC --> INFER
    INFER --> PROMOTE
    PROMOTE --> CAST
    CAST --> CTC
```

Sources: [taichi/transforms/type_check.cpp:17-500](), [taichi/ir/frontend_ir.cpp:163-289](), [taichi/ir/frontend_ir.cpp:350-441]()

### Type Promotion Rules

Taichi follows specific rules for type promotion in binary operations:

- Integer + Float → Float
- Different precision levels are promoted to the higher precision
- Tensor operations follow element-wise promotion rules

Sources: [taichi/transforms/type_check.cpp:290-387](), [taichi/ir/frontend_ir.cpp:350-441]()

## IR Optimization Passes

After lowering, the Core IR undergoes multiple optimization passes:

```mermaid
flowchart TD
    subgraph "Core IR"
        IR["Initial Core IR"]
    end

    subgraph "Optimization Passes"
        CONST_FOLD["Constant Folding"]
        CSE["Common Subexpression Elimination"]
        SIMPLIFY["Algebraic Simplification"]
        LOOP_OPT["Loop Optimization"]
        VECTORIZE["Vectorization"]
    end

    subgraph "Optimized IR"
        OPT_IR["Optimized Core IR"]
    end

    IR --> CONST_FOLD
    CONST_FOLD --> CSE
    CSE --> SIMPLIFY
    SIMPLIFY --> LOOP_OPT
    LOOP_OPT --> VECTORIZE
    VECTORIZE --> OPT_IR
```

Sources: [taichi/transforms/compile_to_offloads.cpp:82-151](), [taichi/transforms/simplify.cpp:18-100](), [taichi/transforms/constant_fold.cpp]()

### Key Optimization Passes

- **Constant Folding**: Evaluates constant expressions at compile time
- **Common Subexpression Elimination**: Eliminates redundant computations
- **Algebraic Simplification**: Simplifies mathematical expressions
- **Loop Optimization**: Includes loop invariant code motion
- **Vectorization**: Transforms scalar operations into vector operations

Sources: [taichi/transforms/compile_to_offloads.cpp:82-151](), [taichi/transforms/simplify.cpp:18-100]()

## Offloading

The optimized IR is then transformed into offloaded tasks that can be executed on the target device:

```mermaid
flowchart TD
    subgraph "Optimized IR"
        OPT_IR["Optimized Core IR"]
    end

    subgraph "Offloading"
        OFFLOAD["Offload Transform"]
        TASK_SERIAL["Serial Tasks"]
        TASK_RANGE["Range-For Tasks"]
        TASK_STRUCT["Struct-For Tasks"]
    end

    subgraph "Backend Preparation"
        LOWER_ACCESS["Lower Access"]
        DEMOTE_ATOMIC["Demote Atomics"]
        THREAD_LOCAL["Make Thread Local"]
        BLOCK_LOCAL["Make Block Local"]
    end

    OPT_IR --> OFFLOAD
    OFFLOAD --> TASK_SERIAL
    OFFLOAD --> TASK_RANGE
    OFFLOAD --> TASK_STRUCT
    
    TASK_SERIAL --> LOWER_ACCESS
    TASK_RANGE --> LOWER_ACCESS
    TASK_STRUCT --> LOWER_ACCESS
    
    LOWER_ACCESS --> DEMOTE_ATOMIC
    DEMOTE_ATOMIC --> THREAD_LOCAL
    THREAD_LOCAL --> BLOCK_LOCAL
```

Sources: [taichi/transforms/offload.cpp:67-171](), [taichi/transforms/compile_to_offloads.cpp:139-151](), [taichi/transforms/compile_to_offloads.cpp:154-312]()

### Offloaded Task Types

- **Serial Tasks**: Sequential code blocks
- **Range-For Tasks**: Parallel loops over ranges
- **Struct-For Tasks**: Parallel loops over structured data (fields)

Each task type has specific properties that determine how it's executed on the target device.

Sources: [taichi/transforms/offload.cpp:67-171](), [taichi/ir/statements.h:1000-1100]()

## Backend Code Generation

The final stage is backend-specific code generation:

```mermaid
flowchart TD
    subgraph "Offloaded Tasks"
        TASKS["Offloaded Tasks"]
    end

    subgraph "Backend Selection"
        BACKEND["Backend Dispatcher"]
    end

    subgraph "LLVM-based Backends"
        LLVM_GEN["LLVM IR Generation"]
        CPU["CPU Codegen"]
        CUDA["CUDA Codegen"]
        AMDGPU["AMDGPU Codegen"]
    end

    subgraph "Graphics API Backends"
        SPIRV_GEN["SPIRV Generation"]
        VULKAN["Vulkan Codegen"]
        METAL["Metal Codegen"]
        OPENGL["OpenGL Codegen"]
    end

    TASKS --> BACKEND
    BACKEND --> LLVM_GEN
    BACKEND --> SPIRV_GEN
    
    LLVM_GEN --> CPU
    LLVM_GEN --> CUDA
    LLVM_GEN --> AMDGPU
    
    SPIRV_GEN --> VULKAN
    SPIRV_GEN --> METAL
    SPIRV_GEN --> OPENGL
```

Sources: [taichi/transforms/compile_to_offloads.cpp:314-334](), [taichi/program/compile_config.h:8-100]()

### Compilation Configuration

The compilation process is guided by the `CompileConfig` class, which contains various options:

| Option | Description |
|--------|-------------|
| `arch` | Target architecture (CPU, CUDA, Vulkan, etc.) |
| `debug` | Enable debug mode |
| `print_ir` | Print IR during compilation |
| `opt_level` | Optimization level |
| `advanced_optimization` | Enable advanced optimizations |
| `real_matrix_scalarize` | Scalarize matrix operations |
| `default_fp` | Default floating-point type |
| `default_ip` | Default integer type |

Sources: [taichi/program/compile_config.h:8-100](), [taichi/program/compile_config.cpp:9-40]()

## Complete Compilation Pipeline

The following diagram shows the complete compilation pipeline from Python code to executable code:

```mermaid
flowchart TD
    subgraph "Python Frontend"
        PY_CODE["Python Code with @ti.kernel"]
        AST_TRANS["AST Transformation"]
        FRONTEND_IR["Frontend IR"]
    end

    subgraph "IR Processing"
        LOWER_AST["Lower AST"]
        CORE_IR["Core IR (SSA Form)"]
        TYPE_CHECK["Type Checking"]
        SIMPLIFY1["Simplify I"]
        AUTO_DIFF["Auto Differentiation (Optional)"]
        SIMPLIFY2["Simplify II"]
        OFFLOAD["Offload to Tasks"]
        SIMPLIFY3["Simplify III"]
    end

    subgraph "Backend Preparation"
        DEMOTE["Demote Operations"]
        LOWER_ACCESS["Lower Access"]
        THREAD_LOCAL["Make Thread Local"]
        BLOCK_LOCAL["Make Block Local"]
        SCALARIZE["Scalarize"]
        FINAL_CHECK["Final Type Check"]
    end

    subgraph "Backend Compilation"
        BACKEND_SELECT["Backend Selection"]
        LLVM_CODEGEN["LLVM Codegen"]
        SPIRV_CODEGEN["SPIRV Codegen"]
        EXECUTABLE["Executable Code"]
    end

    PY_CODE --> AST_TRANS
    AST_TRANS --> FRONTEND_IR
    FRONTEND_IR --> LOWER_AST
    LOWER_AST --> CORE_IR
    CORE_IR --> TYPE_CHECK
    TYPE_CHECK --> SIMPLIFY1
    SIMPLIFY1 --> AUTO_DIFF
    AUTO_DIFF --> SIMPLIFY2
    SIMPLIFY2 --> OFFLOAD
    OFFLOAD --> SIMPLIFY3
    
    SIMPLIFY3 --> DEMOTE
    DEMOTE --> LOWER_ACCESS
    LOWER_ACCESS --> THREAD_LOCAL
    THREAD_LOCAL --> BLOCK_LOCAL
    BLOCK_LOCAL --> SCALARIZE
    SCALARIZE --> FINAL_CHECK
    
    FINAL_CHECK --> BACKEND_SELECT
    BACKEND_SELECT --> LLVM_CODEGEN
    BACKEND_SELECT --> SPIRV_CODEGEN
    LLVM_CODEGEN --> EXECUTABLE
    SPIRV_CODEGEN --> EXECUTABLE
```

Sources: [taichi/transforms/compile_to_offloads.cpp:16-334](), [taichi/transforms/offload.cpp:67-171]()

## Key Components and Their Roles

| Component | Role |
|-----------|------|
| `ASTBuilder` | Constructs Frontend IR from Python AST |
| `FrontendIR` | High-level representation close to Python |
| `CoreIR` | SSA-form statements for optimization |
| `TypeCheck` | Ensures type correctness |
| `Simplify` | Performs algebraic simplifications |
| `Offloader` | Transforms IR into device-specific tasks |
| `CompileConfig` | Controls compilation options |

Sources: [taichi/python/export_lang.cpp:298-351](), [taichi/ir/frontend_ir.h:15-768](), [taichi/transforms/type_check.cpp:17-500](), [taichi/transforms/simplify.cpp:18-100](), [taichi/transforms/offload.cpp:67-171](), [taichi/program/compile_config.h:8-100]()

## Conclusion

Taichi's compilation pipeline transforms high-level Python code into optimized, device-specific executable code through a series of well-defined stages. This multi-stage approach allows Taichi to support multiple backends while providing high-performance computing capabilities with a simple Python interface.

The pipeline's flexibility enables various optimizations and transformations that would be difficult to achieve with direct code generation, making Taichi suitable for a wide range of computational tasks across different hardware platforms.

---

# Page: AST Transformation

# AST Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/taichi/lang/ast/__init__.py](python/taichi/lang/ast/__init__.py)
- [python/taichi/lang/ast/ast_transformer_utils.py](python/taichi/lang/ast/ast_transformer_utils.py)
- [python/taichi/lang/ast/transform.py](python/taichi/lang/ast/transform.py)
- [python/taichi/lang/exception.py](python/taichi/lang/exception.py)
- [taichi/inc/statements.inc.h](taichi/inc/statements.inc.h)
- [taichi/ir/expr.cpp](taichi/ir/expr.cpp)
- [taichi/ir/expr.h](taichi/ir/expr.h)
- [taichi/ir/expression.h](taichi/ir/expression.h)
- [taichi/ir/frontend_ir.cpp](taichi/ir/frontend_ir.cpp)
- [taichi/ir/frontend_ir.h](taichi/ir/frontend_ir.h)
- [taichi/ir/ir.cpp](taichi/ir/ir.cpp)
- [taichi/ir/ir.h](taichi/ir/ir.h)
- [taichi/ir/statements.cpp](taichi/ir/statements.cpp)
- [taichi/ir/statements.h](taichi/ir/statements.h)
- [taichi/ir/transforms.h](taichi/ir/transforms.h)
- [taichi/program/compile_config.cpp](taichi/program/compile_config.cpp)
- [taichi/program/compile_config.h](taichi/program/compile_config.h)
- [taichi/python/export_lang.cpp](taichi/python/export_lang.cpp)
- [taichi/transforms/compile_to_offloads.cpp](taichi/transforms/compile_to_offloads.cpp)
- [taichi/transforms/ir_printer.cpp](taichi/transforms/ir_printer.cpp)
- [taichi/transforms/lower_ast.cpp](taichi/transforms/lower_ast.cpp)
- [taichi/transforms/offload.cpp](taichi/transforms/offload.cpp)
- [taichi/transforms/scalarize.cpp](taichi/transforms/scalarize.cpp)
- [taichi/transforms/simplify.cpp](taichi/transforms/simplify.cpp)
- [taichi/transforms/type_check.cpp](taichi/transforms/type_check.cpp)
- [tests/cpp/ir/frontend_type_inference_test.cpp](tests/cpp/ir/frontend_type_inference_test.cpp)
- [tests/cpp/transforms/half2_vectorization_test.cpp](tests/cpp/transforms/half2_vectorization_test.cpp)
- [tests/cpp/transforms/scalarize_test.cpp](tests/cpp/transforms/scalarize_test.cpp)
- [tests/python/test_argument.py](tests/python/test_argument.py)
- [tests/python/test_exception.py](tests/python/test_exception.py)
- [tests/python/test_get_external_tensor_shape.py](tests/python/test_get_external_tensor_shape.py)
- [tests/python/test_grouped.py](tests/python/test_grouped.py)
- [tests/python/test_matrix.py](tests/python/test_matrix.py)
- [tests/python/test_mpm88.py](tests/python/test_mpm88.py)
- [tests/python/test_name_error.py](tests/python/test_name_error.py)
- [tests/python/test_native_functions.py](tests/python/test_native_functions.py)
- [tests/python/test_numpy.py](tests/python/test_numpy.py)
- [tests/python/test_oop.py](tests/python/test_oop.py)
- [tests/python/test_return.py](tests/python/test_return.py)
- [tests/python/test_syntax_errors.py](tests/python/test_syntax_errors.py)
- [tests/python/test_type_check.py](tests/python/test_type_check.py)

</details>



## Introduction and Purpose

AST Transformation converts Python code decorated with `@ti.kernel` or `@ti.func` into Taichi's Frontend IR (Intermediate Representation). This process bridges Python syntax to Taichi's internal type system and control flow semantics.

The transformation pipeline consists of:
- **Python AST → Frontend IR**: Convert Python AST nodes to `FrontendExprStmt`, `FrontendIfStmt`, `FrontendForStmt`, etc.
- **Type Checking**: Validate data types and enforce Taichi type system rules
- **Syntax Validation**: Check Taichi-specific constraints (control flow, variable scoping)
- **IR Lowering**: Transform Frontend IR to Core IR via `LowerAST` pass

The output Frontend IR is later lowered to Core IR statements in the `lower_ast` transform pass.

Sources: [taichi/ir/frontend_ir.h:1-15](), [taichi/transforms/lower_ast.cpp:28-31](), [taichi/transforms/compile_to_offloads.cpp:42-46]()

## Transformation Process Overview

AST Transformation Pipeline

```mermaid
flowchart TD
    PyCode["Python Code\n@ti.kernel/@ti.func"] --> PyAST["Python AST"]
    PyAST --> ASTBuilder["ASTBuilder\n(Python)"]
    ASTBuilder --> FrontendIR["Frontend IR\n(C++)"]
    FrontendIR --> TypeCheck["frontend_type_check\npass"]
    TypeCheck --> LowerAST["lower_ast\npass"]
    LowerAST --> CoreIR["Core IR\n(SSA form)"]
    
    subgraph "Frontend IR Classes"
        FExpr["FrontendExprStmt"]
        FIf["FrontendIfStmt"] 
        FFor["FrontendForStmt"]
        FAssign["FrontendAssignStmt"]
        FAlloca["FrontendAllocaStmt"]
    end
    
    subgraph "Expression Classes"
        BinOp["BinaryOpExpression"]
        UnaryOp["UnaryOpExpression"]
        Index["IndexExpression"]
        ArgLoad["ArgLoadExpression"]
    end
    
    ASTBuilder --> FExpr
    ASTBuilder --> FIf
    ASTBuilder --> FFor
    ASTBuilder --> FAssign
    ASTBuilder --> FAlloca
    
    FExpr --> BinOp
    FExpr --> UnaryOp
    FExpr --> Index
    FExpr --> ArgLoad
```

Core Transformation Steps

```mermaid
flowchart LR
    Input["Python AST\nNodes"] --> Parse["ASTTransformer\ntraverse()"]
    Parse --> Build["build_X()\nmethods"]
    Build --> Validate["Syntax\nValidation"]
    Validate --> CreateIR["Create Frontend\nIR Objects"]
    CreateIR --> TypeInfer["Type Inference\ntype_check()"]
    TypeInfer --> Output["Frontend IR\nStatements"]
    
    subgraph "Validation Rules"
        Scope["Variable Scoping"]
        Control["Control Flow"]
        Static["Static Context"]
    end
    
    Validate --> Scope
    Validate --> Control  
    Validate --> Static
```

Sources: [taichi/ir/frontend_ir.h:36-333](), [taichi/transforms/lower_ast.cpp:31-52](), [taichi/transforms/compile_to_offloads.cpp:43-44](), [taichi/transforms/type_check.cpp:16-38]()

## Key Components

### Frontend IR Statement Classes

Frontend IR represents Taichi's high-level intermediate representation before lowering to Core IR:

Frontend IR Statement Hierarchy

```mermaid
classDiagram
    class Stmt {
        <<abstract>>
        +ret_type: DataType
        +dbg_info: DebugInfo
        +accept(IRVisitor)
    }
    
    class FrontendExprStmt {
        +val: Expr
    }
    
    class FrontendAssignStmt {
        +lhs: Expr
        +rhs: Expr
    }
    
    class FrontendIfStmt {
        +condition: Expr
        +true_statements: Block
        +false_statements: Block
    }
    
    class FrontendForStmt {
        +snode: SNode*
        +external_tensor: Expr
        +begin: Expr
        +end: Expr
        +body: Block
        +loop_var_ids: vector[Identifier]
    }
    
    class FrontendAllocaStmt {
        +ident: Identifier
        +is_shared: bool
    }
    
    Stmt <|-- FrontendExprStmt
    Stmt <|-- FrontendAssignStmt
    Stmt <|-- FrontendIfStmt
    Stmt <|-- FrontendForStmt
    Stmt <|-- FrontendAllocaStmt
```

Expression Classes for Frontend IR

```mermaid
classDiagram
    class Expression {
        <<abstract>>
        +ret_type: DataType
        +type_check(CompileConfig)
        +flatten(FlattenContext)
    }
    
    class BinaryOpExpression {
        +type: BinaryOpType
        +lhs: Expr
        +rhs: Expr
    }
    
    class UnaryOpExpression {
        +type: UnaryOpType
        +operand: Expr
        +cast_type: DataType
    }
    
    class IndexExpression {
        +var: Expr
        +indices_group: vector[ExprGroup]
        +is_global(): bool
        +is_local(): bool
    }
    
    class ArgLoadExpression {
        +arg_id: vector[int]
        +dt: DataType
        +is_ptr: bool
        +create_load: bool
    }
    
    Expression <|-- BinaryOpExpression
    Expression <|-- UnaryOpExpression
    Expression <|-- IndexExpression
    Expression <|-- ArgLoadExpression
```

Sources: [taichi/ir/frontend_ir.h:66-333](), [taichi/ir/frontend_ir.h:439-785](), [taichi/ir/frontend_ir.cpp:26-41]()

### ASTBuilder and Python Integration

The Python AST transformation uses the `ASTBuilder` class from C++ bindings:

```mermaid
classDiagram
    class ASTBuilder {
        +make_id_expr()
        +create_kernel_exprgroup_return()
        +begin_frontend_if()
        +begin_frontend_range_for()
        +begin_frontend_struct_for_on_snode()
        +expr_assign()
        +expr_alloca()
        +insert_expr_stmt()
        +create_assert_stmt()
    }
    
    class Program {
        +create_kernel()
        +create_function()
        +make_id_expr()
    }
    
    Program --> ASTBuilder : provides
```

Sources: [taichi/python/export_lang.cpp:298-351](), [taichi/python/export_lang.cpp:408-414]()

### Type Checking System

The `TypeCheck` visitor validates and infers types for Frontend IR:

Type Checking Process

```mermaid
flowchart LR
    FrontendIR["Frontend IR\nStatements"] --> TypeChecker["TypeCheck\nIRVisitor"]
    TypeChecker --> TypeInfer["Type Inference"]
    TypeChecker --> TypeCast["Insert Type Casts"]
    TypeChecker --> Validate["Validate Operations"]
    
    subgraph "Type Rules"
        Promotion["Type Promotion"]
        Casting["Implicit Casting"]
        TensorOps["Tensor Operations"]
        BinaryOps["Binary Op Types"]
    end
    
    TypeInfer --> Promotion
    TypeCast --> Casting
    Validate --> TensorOps
    Validate --> BinaryOps
```

Key type checking methods from `TypeCheck` class:

| Statement Type | Method | Purpose |
|----------------|--------|---------|
| `GlobalLoadStmt` | `visit(GlobalLoadStmt*)` | Set return type from pointer type |
| `BinaryOpStmt` | `visit(BinaryOpStmt*)` | Type promotion and operator validation |
| `UnaryOpStmt` | `visit(UnaryOpStmt*)` | Cast operations and type inference |
| `AtomicOpStmt` | `visit(AtomicOpStmt*)` | Validate atomic operation types |
| `LocalStoreStmt` | `visit(LocalStoreStmt*)` | Type checking for local assignments |

Sources: [taichi/transforms/type_check.cpp:17-38](), [taichi/transforms/type_check.cpp:72-126](), [taichi/transforms/type_check.cpp:289-387]()

### LowerAST Transform Pass

The `LowerAST` class converts Frontend IR to Core IR (SSA form):

```mermaid
classDiagram
    class LowerAST {
        <<IRVisitor>>
        +visit(FrontendAllocaStmt*)
        +visit(FrontendFuncCallStmt*)
        +visit(FrontendIfStmt*)
        +visit(FrontendForStmt*)
        +visit(FrontendAssignStmt*)
        +visit(FrontendWhileStmt*)
        +visit(FrontendReturnStmt*)
        -capturing_loop_: Stmt*
        -current_block_: Block*
        -make_flatten_ctx(): FlattenContext
    }
    
    class FlattenContext {
        +current_block: Block*
        +stmts: VecStatement
        +push_back<T>(): T*
    }
    
    LowerAST --> FlattenContext : uses
```

Sources: [taichi/transforms/lower_ast.cpp:31-52](), [taichi/transforms/lower_ast.cpp:66-83](), [taichi/transforms/lower_ast.cpp:148-170]()

## Frontend IR to Core IR Transformation

### Expression Flattening

Frontend IR expressions are flattened to Core IR statements via the `flatten()` method:

Expression Flattening Process

```mermaid
flowchart TD
    BinExpr["BinaryOpExpression\nlhs + rhs"] --> FlattenLHS["flatten_rvalue(lhs)"]
    BinExpr --> FlattenRHS["flatten_rvalue(rhs)"]
    FlattenLHS --> LHSStmt["Stmt* lhs_stmt"]
    FlattenRHS --> RHSStmt["Stmt* rhs_stmt"]
    LHSStmt --> CreateBinOp["BinaryOpStmt(op, lhs_stmt, rhs_stmt)"]
    RHSStmt --> CreateBinOp
    CreateBinOp --> CoreIR["Core IR Statement"]
    
    subgraph "FlattenContext"
        CurrentBlock["current_block"]
        StmtVector["stmts vector"]
        PushBack["push_back<T>()"]
    end
    
    CreateBinOp --> CurrentBlock
    CurrentBlock --> StmtVector
    StmtVector --> PushBack
```

Key flattening transformations:

| Frontend IR | Core IR | Transformation |
|-------------|---------|----------------|
| `BinaryOpExpression` | `BinaryOpStmt` | Flatten operands, create statement |
| `UnaryOpExpression` | `UnaryOpStmt` | Flatten operand, handle casts |
| `IndexExpression` | `GlobalPtrStmt` or `MatrixPtrStmt` | Based on global vs local access |
| `ArgLoadExpression` | `ArgLoadStmt` | Direct conversion with type info |

Sources: [taichi/ir/frontend_ir.cpp:295-305](), [taichi/ir/frontend_ir.cpp:443-484](), [taichi/ir/frontend_ir.cpp:656-777]()

### Control Flow Lowering

Frontend control flow statements are lowered to Core IR blocks:

```mermaid
flowchart LR
    FIf["FrontendIfStmt"] --> IfStmt["IfStmt"]
    FFor["FrontendForStmt"] --> RangeFor["RangeForStmt"]
    FFor --> StructFor["StructForStmt"] 
    FWhile["FrontendWhileStmt"] --> WhileStmt["WhileStmt"]
    
    subgraph "Block Management"
        TrueBlock["true_statements"]
        FalseBlock["false_statements"]
        LoopBody["loop body"]
    end
    
    IfStmt --> TrueBlock
    IfStmt --> FalseBlock
    RangeFor --> LoopBody
    StructFor --> LoopBody
    WhileStmt --> LoopBody
```

Sources: [taichi/transforms/lower_ast.cpp:102-118](), [taichi/transforms/lower_ast.cpp:178-274](), [taichi/transforms/lower_ast.cpp:276-324]()

### Loop Type Transformation

Different loop constructs are transformed to specific Frontend IR patterns:

Loop Transformation Mapping

```mermaid
flowchart TD
    RangeLoop["for i in range(n)"] --> FrontendFor1["FrontendForStmt\n(begin, end)"]
    StructLoop["for i in field"] --> FrontendFor2["FrontendForStmt\n(snode)"]
    ExternalLoop["for i in ndarray"] --> FrontendFor3["FrontendForStmt\n(external_tensor)"]
    MeshLoop["for i in mesh.verts"] --> MeshForStmt["MeshForStmt\n(mesh, element_type)"]
    
    subgraph "ForLoopConfig"
        BitVec["is_bit_vectorized"]
        NumThreads["num_cpu_threads"]
        Serialized["strictly_serialized"]
        BlockDim["block_dim"]
        MemOpt["mem_access_opt"]
    end
    
    FrontendFor1 --> BitVec
    FrontendFor2 --> NumThreads
    FrontendFor3 --> Serialized
    MeshForStmt --> BlockDim
    MeshForStmt --> MemOpt
```

Loop configuration from `FrontendForStmt` constructor:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `is_bit_vectorized` | `bool` | Enable bit-level vectorization |
| `num_cpu_threads` | `int` | CPU parallelization threads |
| `strictly_serialized` | `bool` | Force sequential execution |
| `block_dim` | `int` | GPU block dimension |
| `mem_access_opt` | `MemoryAccessOptions` | Memory access optimization flags |

Sources: [taichi/ir/frontend_ir.h:196-252](), [taichi/ir/frontend_ir.cpp:66-106](), [taichi/ir/frontend_ir.cpp:125-140]()

### Type System and Validation

The type checking system enforces Taichi's type constraints during Frontend IR processing:

Type Validation Pipeline

```mermaid
flowchart LR
    TypeCheck["frontend_type_check\npass"] --> ValidateExpr["Expression\ntype_check()"]
    ValidateExpr --> TypePromotion["Type Promotion\npromoted_type()"]
    TypePromotion --> InsertCasts["Insert Type Casts\ninsert_type_cast_before()"]
    InsertCasts --> ValidateOps["Validate Operations"]
    
    subgraph "Type Rules"
        BinaryOps["Binary operations:\npromotion rules"]
        UnaryOps["Unary operations:\ncast validation"]
        TensorOps["Tensor operations:\nshape checking"]
        AtomicOps["Atomic operations:\ntype compatibility"]
    end
    
    ValidateOps --> BinaryOps
    ValidateOps --> UnaryOps
    ValidateOps --> TensorOps
    ValidateOps --> AtomicOps
```

Key type checking functions:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `type_check_store()` | Validate store operations | Cast value to destination type |
| `insert_type_cast_before()` | Insert implicit casts | Create `UnaryOpStmt` with `cast_value` |
| `promoted_type()` | Type promotion rules | Handle integer/float promotion hierarchy |
| `unify_binop_operands()` | Tensor broadcasting | Convert scalar to tensor for mixed operations |

Sources: [taichi/transforms/type_check.cpp:21-33](), [taichi/transforms/type_check.cpp:234-288](), [taichi/ir/frontend_ir.cpp:338-441]()

## Error Handling and Validation

The compilation pipeline provides error reporting at multiple stages with source code context:

Error Handling Architecture

```mermaid
classDiagram
    class ErrorEmitter {
        <<template>>
        +ErrorEmitter(ExceptionType, node, message)
    }
    
    class TaichiTypeError {
        <<Exception>>
    }
    
    class TaichiSyntaxError {
        <<Exception>>
    }
    
    class TaichiRuntimeError {
        <<Exception>>
    }
    
    class TaichiAssertionError {
        <<Exception>>
    }
    
    class TaichiIndexError {
        <<Exception>>
    }
    
    ErrorEmitter --> TaichiTypeError
    ErrorEmitter --> TaichiSyntaxError
    ErrorEmitter --> TaichiRuntimeError
    ErrorEmitter --> TaichiAssertionError
    ErrorEmitter --> TaichiIndexError
```

Error validation points in the pipeline:

| Validation Stage | Error Types | Examples |
|------------------|-------------|----------|
| Python AST parsing | `TaichiSyntaxError` | Invalid loop constructs, unsupported statements |
| Frontend IR type checking | `TaichiTypeError` | Type mismatches, invalid operations |
| Expression validation | `TaichiTypeError` | Tensor shape mismatches, invalid casts |
| Index validation | `TaichiIndexError` | Field index count mismatch |
| Runtime validation | `TaichiRuntimeError` | SNode access errors |

Error reporting includes:
- Source location via `DebugInfo` struct
- Stack trace with Python and C++ context
- Detailed type information for type errors
- Suggested fixes for common issues

Sources: [taichi/python/export_lang.cpp:56-65](), [taichi/common/exceptions.h](), [taichi/ir/frontend_ir.cpp:12-20](), [taichi/transforms/type_check.cpp:135-156]()

## AST to Frontend IR Examples

### Binary Operation Transformation

Python binary operation to Frontend IR:

```python
# Python code
c = a + b
```

Frontend IR transformation process:

```mermaid
flowchart TD
    PyBinOp["Python BinOp\nop=Add, left=a, right=b"] --> CreateExpr["BinaryOpExpression\n(BinaryOpType::add, lhs, rhs)"]
    CreateExpr --> TypeCheck["type_check()\nValidate operand types"]
    TypeCheck --> Flatten["flatten(FlattenContext)\nCreate Core IR"]
    Flatten --> BinOpStmt["BinaryOpStmt\n(add, lhs_stmt, rhs_stmt)"]
    
    subgraph "Type Validation"
        CheckTypes["Check lhs.ret_type\nand rhs.ret_type"]
        Promote["Type promotion\nif needed"]
        InsertCast["Insert UnaryOpStmt\nfor type casting"]
    end
    
    TypeCheck --> CheckTypes
    CheckTypes --> Promote
    Promote --> InsertCast
```

Sources: [taichi/ir/frontend_ir.cpp:350-441](), [taichi/ir/frontend_ir.cpp:443-484](), [taichi/transforms/type_check.cpp:289-387]()

### Matrix Field Access Transformation

Matrix field indexing transformation:

```python
# Python code  
val = matrix_field[i, j][0, 1]
```

Frontend IR representation:

```mermaid
flowchart TD
    PySubscript["Python Subscript\nmatrix_field[i,j][0,1]"] --> IndexExpr1["IndexExpression\nvar=matrix_field, indices=[i,j]"]
    IndexExpr1 --> IndexExpr2["IndexExpression\nvar=IndexExpr1, indices=[0,1]"]
    IndexExpr2 --> CheckGlobal["is_global()?\nmatrix_field check"]
    CheckGlobal --> CreatePtr["make_matrix_field_access()\nMatrixOfGlobalPtrStmt"]
    CreatePtr --> MatrixPtr["MatrixPtrStmt\noffset calculation"]
    
    subgraph "Access Pattern"
        Global["Global Access\nMatrixOfGlobalPtrStmt"]
        Local["Local Access\nMatrixPtrStmt"]
        Tensor["Tensor Access\nmake_tensor_access()"]
    end
    
    CheckGlobal --> Global
    CheckGlobal --> Local
    CheckGlobal --> Tensor
```

Sources: [taichi/ir/frontend_ir.cpp:825-855](), [taichi/ir/frontend_ir.cpp:671-691](), [taichi/ir/frontend_ir.cpp:752-778]()

## Compilation Pipeline Integration

### Frontend IR in the Overall Pipeline

AST Transformation fits into the larger compilation pipeline:

Complete Compilation Pipeline

```mermaid
flowchart TD
    PyCode["Python Code\n@ti.kernel"] --> PyAST["Python AST"]
    PyAST --> FrontendIR["Frontend IR"]
    FrontendIR --> FrontendTypeCheck["frontend_type_check\npass"]
    FrontendTypeCheck --> LowerAST["lower_ast\npass"]
    LowerAST --> CoreIR["Core IR\n(SSA form)"]
    CoreIR --> TypeCheck["type_check\npass"]
    TypeCheck --> Optimize["Optimization\nPasses"]
    Optimize --> Offload["offload\npass"]
    Offload --> CodeGen["Backend\nCode Generation"]
    
    subgraph "compile_to_offloads"
        FrontendTypeCheck
        LowerAST
        TypeCheck
        Optimize
        Offload
    end
    
    subgraph "Backend Selection"
        LLVM["LLVM Backend"]
        SPIRV["SPIRV Backend"]
        CUDA["CUDA Backend"]
    end
    
    CodeGen --> LLVM
    CodeGen --> SPIRV  
    CodeGen --> CUDA
```

Key transformation passes that operate on Frontend IR:

| Pass | Purpose | Input | Output |
|------|---------|-------|--------|
| `frontend_type_check` | Type validation for Frontend IR | Frontend IR | Frontend IR (typed) |
| `lower_ast` | Convert to Core IR | Frontend IR | Core IR statements |
| `type_check` | Core IR type validation | Core IR | Core IR (validated) |
| `offload` | Create offloaded tasks | Core IR | Offloaded tasks |

Sources: [taichi/transforms/compile_to_offloads.cpp:16-27](), [taichi/transforms/compile_to_offloads.cpp:42-46](), [taichi/transforms/offload.cpp:69-171]()

### Memory Management and Performance

Frontend IR statements use several optimization strategies:

| Optimization | Implementation | Benefits |
|--------------|----------------|----------|
| Expression flattening | `flatten()` methods | Convert tree to linear statements |
| Type promotion | `promoted_type()` | Minimize casting overhead |
| Tensor broadcasting | `unify_binop_operands()` | Efficient mixed operations |
| Memory access flags | `MemoryAccessOptions` | Optimize memory patterns |

Sources: [taichi/ir/frontend_ir.cpp:307-336](), [taichi/ir/ir.h:40-74](), [taichi/transforms/type_check.cpp:361-373]()

## Conclusion

AST transformation is a foundational step in Taichi's compilation pipeline that bridges Python code and Taichi's internal representation. Through careful analysis of Python AST nodes, the transformer applies Taichi-specific rules and semantics to generate valid Taichi IR. This process enables Taichi to provide a Python-like syntax while allowing high-performance computing across different hardware backends.

The transformed IR then proceeds to the next compilation phases for optimization and code generation. For information about these subsequent steps, see [IR Optimization](#4.2) and [Kernel Compilation](#4.3).

---

# Page: IR Optimization

# IR Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [taichi/inc/statements.inc.h](taichi/inc/statements.inc.h)
- [taichi/ir/expr.cpp](taichi/ir/expr.cpp)
- [taichi/ir/expr.h](taichi/ir/expr.h)
- [taichi/ir/expression.h](taichi/ir/expression.h)
- [taichi/ir/frontend_ir.cpp](taichi/ir/frontend_ir.cpp)
- [taichi/ir/frontend_ir.h](taichi/ir/frontend_ir.h)
- [taichi/ir/ir.cpp](taichi/ir/ir.cpp)
- [taichi/ir/ir.h](taichi/ir/ir.h)
- [taichi/ir/statements.cpp](taichi/ir/statements.cpp)
- [taichi/ir/statements.h](taichi/ir/statements.h)
- [taichi/ir/transforms.h](taichi/ir/transforms.h)
- [taichi/ir/type.cpp](taichi/ir/type.cpp)
- [taichi/ir/type.h](taichi/ir/type.h)
- [taichi/ir/type_factory.cpp](taichi/ir/type_factory.cpp)
- [taichi/ir/type_factory.h](taichi/ir/type_factory.h)
- [taichi/program/compile_config.cpp](taichi/program/compile_config.cpp)
- [taichi/program/compile_config.h](taichi/program/compile_config.h)
- [taichi/python/export_lang.cpp](taichi/python/export_lang.cpp)
- [taichi/transforms/alg_simp.cpp](taichi/transforms/alg_simp.cpp)
- [taichi/transforms/check_out_of_bound.cpp](taichi/transforms/check_out_of_bound.cpp)
- [taichi/transforms/compile_to_offloads.cpp](taichi/transforms/compile_to_offloads.cpp)
- [taichi/transforms/constant_fold.cpp](taichi/transforms/constant_fold.cpp)
- [taichi/transforms/ir_printer.cpp](taichi/transforms/ir_printer.cpp)
- [taichi/transforms/lower_ast.cpp](taichi/transforms/lower_ast.cpp)
- [taichi/transforms/offload.cpp](taichi/transforms/offload.cpp)
- [taichi/transforms/scalarize.cpp](taichi/transforms/scalarize.cpp)
- [taichi/transforms/simplify.cpp](taichi/transforms/simplify.cpp)
- [taichi/transforms/type_check.cpp](taichi/transforms/type_check.cpp)
- [tests/cpp/ir/frontend_type_inference_test.cpp](tests/cpp/ir/frontend_type_inference_test.cpp)
- [tests/cpp/transforms/half2_vectorization_test.cpp](tests/cpp/transforms/half2_vectorization_test.cpp)
- [tests/cpp/transforms/scalarize_test.cpp](tests/cpp/transforms/scalarize_test.cpp)
- [tests/python/test_get_external_tensor_shape.py](tests/python/test_get_external_tensor_shape.py)
- [tests/python/test_matrix.py](tests/python/test_matrix.py)
- [tests/python/test_mpm88.py](tests/python/test_mpm88.py)
- [tests/python/test_type_check.py](tests/python/test_type_check.py)

</details>



The IR Optimization stage is responsible for transforming Taichi's intermediate representation (IR) into a more efficient form. This document covers the various analysis and optimization passes applied to the IR after it's generated from the AST but before it's passed to backend-specific code generation. For information about how IR is initially created, see [AST Transformation](#4.1). For details on how optimized IR is compiled to different backends, see [Kernel Compilation](#4.3).

IR optimization in Taichi consists of multiple passes that transform the IR to improve performance, reduce memory usage, and enable more efficient execution on various hardware targets. These optimizations are applied in a specific sequence as part of the compilation pipeline.

## Overview of IR Optimization

IR optimization in Taichi is implemented as a series of passes that analyze and transform the program to eliminate redundancies, remove dead code, and improve memory access patterns. Many of these optimizations are based on control flow graph (CFG) analysis, while others operate directly on the IR structure.

```mermaid
flowchart TB
    subgraph "IR Optimization Pipeline"
        direction TB
        frontend_type_check["frontend_type_check()"]
        lower_ast["lower_ast()"]
        type_check["type_check()"]
        constant_fold["constant_fold()"]
        alg_simp["alg_simp()"]
        simplify["simplify()"]
        cfg_opt["cfg_optimization()"]
        loop_invariant["loop_invariant_code_motion()"]
        
        frontend_type_check --> lower_ast
        lower_ast --> type_check
        type_check --> constant_fold
        constant_fold --> alg_simp
        alg_simp --> simplify
        simplify --> cfg_opt
        cfg_opt --> loop_invariant
    end

    ir_input["Frontend IR"] --> frontend_type_check
    loop_invariant --> ir_output["Optimized IR"]
```

The optimization pipeline includes type checking, constant folding, algebraic simplification, control flow optimizations, and more. These passes are orchestrated by the `compile_to_offloads` function in the compilation pipeline.

Sources: [taichi/transforms/compile_to_offloads.cpp:16-152](), [taichi/transforms/ir_printer.cpp:1-100]()

## Compilation Pipeline and IR Optimization

The IR optimization process is integrated into Taichi's compilation pipeline, which transforms Python code into efficient executable code. The main function that orchestrates this process is `compile_to_offloads` in the `irpass` namespace.

```mermaid
flowchart TD
    subgraph "Compilation Pipeline"
        direction TB
        ast["AST"] --> frontend_ir["Frontend IR"]
        frontend_ir --> lower_ast["Lower AST"]
        lower_ast --> type_check["Type Check"]
        type_check --> bit_vectorize["Bit Loop Vectorize"]
        bit_vectorize --> lower_matrix["Lower Matrix Ptr"]
        lower_matrix --> full_simplify1["Full Simplify I"]
        full_simplify1 --> handle_boundary["Handle External Ptr Boundary"]
        handle_boundary --> autodiff["Auto Differentiation (if enabled)"]
        autodiff --> bound_check["Bound Check (if enabled)"]
        bound_check --> flag_access["Flag Access"]
        flag_access --> full_simplify2["Full Simplify II"]
        full_simplify2 --> offload["Offload"]
        offload --> full_simplify3["Full Simplify III"]
    end
    
    frontend_ir --> ir_output["Optimized IR"]
```

The `full_simplify` function is a key component that applies multiple optimization passes in sequence, including constant folding, algebraic simplification, and control flow optimizations.

Sources: [taichi/transforms/compile_to_offloads.cpp:16-152](), [taichi/transforms/simplify.cpp:1-50]()

## Type Checking and Type Inference

Before optimization passes can be applied, Taichi performs type checking and inference to ensure type correctness and to provide type information for later optimizations.

```mermaid
classDiagram
    class TypeCheck {
        -CompileConfig config_
        +visit(AllocaStmt*)
        +visit(LocalLoadStmt*)
        +visit(LocalStoreStmt*)
        +visit(GlobalLoadStmt*)
        +visit(GlobalStoreStmt*)
        +visit(BinaryOpStmt*)
        +visit(UnaryOpStmt*)
        +visit(TernaryOpStmt*)
        +insert_type_cast_before(Stmt*, Stmt*, DataType)
        +cast(Stmt*&, DataType)
    }
    
    class IRVisitor {
        +visit(Stmt*)
        +visit(Block*)
    }
    
    IRVisitor <|-- TypeCheck
```

The `TypeCheck` visitor traverses the IR and:
1. Infers types for statements with unknown types
2. Inserts type casts when necessary for type compatibility
3. Validates type correctness for operations
4. Promotes types according to Taichi's type promotion rules

Type checking is essential for ensuring program correctness and enabling optimizations that depend on type information.

Sources: [taichi/transforms/type_check.cpp:17-605](), [taichi/ir/frontend_ir.cpp:208-289]()

## Core Optimization Passes

Taichi applies several key optimization passes to improve the performance of compiled code. These passes are orchestrated by the `full_simplify` function, which applies them in a specific sequence.

```mermaid
flowchart TD
    subgraph "full_simplify()"
        direction TB
        constant_fold["constant_fold()"] --> 
        alg_simp["alg_simp()"] --> 
        simplify["simplify()"] --> 
        cfg_optimization["cfg_optimization()"] --> 
        extract_constant["extract_constant()"] --> 
        unreachable_code["unreachable_code_elimination()"] --> 
        loop_invariant["loop_invariant_code_motion()"] --> 
        die["die()"]
    end
    
    ir_input["IR"] --> constant_fold
    die --> ir_output["Optimized IR"]
```

Each of these passes focuses on different aspects of optimization:

1. **Constant Folding**: Evaluates constant expressions at compile time
2. **Algebraic Simplification**: Simplifies mathematical expressions
3. **Simplify**: Performs common subexpression elimination and other simplifications
4. **CFG Optimization**: Applies control flow graph-based optimizations
5. **Extract Constant**: Moves constants out of loops
6. **Unreachable Code Elimination**: Removes code that can never be executed
7. **Loop Invariant Code Motion**: Moves loop-invariant code outside loops
8. **Die**: Eliminates dead instructions

Sources: [taichi/transforms/simplify.cpp:1-50](), [taichi/transforms/transforms.h:54-56]()

### Constant Folding

Constant folding evaluates constant expressions at compile time, reducing runtime computation. This optimization is implemented in the `ConstantFold` class, which traverses the IR and replaces constant expressions with their computed values.

```mermaid
flowchart LR
    subgraph "Before Constant Folding"
        direction TB
        b1["x = 2 + 3"] --> b2["y = x * 4"]
    end
    
    subgraph "After Constant Folding"
        direction TB
        a1["x = 5"] --> a2["y = 20"]
    end
```

The constant folding pass handles various operations including:
- Arithmetic operations (+, -, *, /, %)
- Bitwise operations (&, |, ^, <<, >>)
- Logical operations (and, or, not)
- Comparison operations (==, !=, <, >, <=, >=)
- Ternary operations (select)

It also handles special cases like division by zero and overflow checking.

Sources: [taichi/transforms/constant_fold.cpp:28-1000](), [taichi/transforms/constant_fold.h:13-30]()

### Algebraic Simplification

Algebraic simplification transforms mathematical expressions into equivalent but more efficient forms. This optimization is implemented in the `AlgSimp` class, which applies algebraic identities and simplification rules.

```mermaid
flowchart LR
    subgraph "Before Algebraic Simplification"
        direction TB
        b1["x = a * 0"] --> b2["y = b + 0"] --> b3["z = c * 1"]
    end
    
    subgraph "After Algebraic Simplification"
        direction TB
        a1["x = 0"] --> a2["y = b"] --> a3["z = c"]
    end
```

The algebraic simplification pass handles various simplifications including:
- Multiplication by 0 → 0
- Addition with 0 → original value
- Multiplication by 1 → original value
- Division by 1 → original value
- Bitwise operations with constants
- Strength reduction (replacing expensive operations with cheaper ones)
- Simplifying boolean expressions

This pass significantly reduces the computational complexity of expressions.

Sources: [taichi/transforms/alg_simp.cpp:12-1000](), [taichi/transforms/transforms.h:46]()

### Control Flow Graph Optimization

Control flow graph (CFG) optimization is a key component of Taichi's optimization pipeline. It builds a control flow graph representation of the program and applies various optimizations based on this representation.

```mermaid
classDiagram
    class ControlFlowGraph {
        +vector~CFGNode~ nodes
        +int start_node
        +int final_node
        +reaching_definition_analysis()
        +live_variable_analysis()
        +simplify_graph()
        +store_to_load_forwarding()
        +dead_store_elimination()
    }
    
    class CFGNode {
        +Block* block
        +int begin_location
        +int end_location
        +bool is_parallel_executed
        +vector~CFGNode*~ prev
        +vector~CFGNode*~ next
        +set~Stmt*~ reach_gen
        +set~Stmt*~ reach_kill
        +set~Stmt*~ live_gen
        +set~Stmt*~ live_kill
    }
    
    ControlFlowGraph o-- CFGNode
```

The CFG optimization pass includes several sub-optimizations:
1. **Store-to-Load Forwarding**: Replaces loads with the value from a previous store to the same address
2. **Dead Store Elimination**: Removes stores that are never read or are overwritten
3. **Unreachable Code Elimination**: Removes code that can never be executed
4. **Common Subexpression Elimination**: Eliminates redundant computations

These optimizations work together to reduce memory operations and computational overhead.

Sources: [taichi/ir/control_flow_graph.h:19-187](), [taichi/transforms/cfg_optimization.cpp:10-100]()

### Store-to-Load Forwarding and Dead Store Elimination

Store-to-load forwarding and dead store elimination are two key optimizations implemented as part of the CFG optimization pass.

```mermaid
flowchart LR
    subgraph "Before Optimization"
        direction TB
        b1["store x, 10"] --> b2["y = compute()"] --> b3["z = load x"] --> b4["store x, 20"] --> b5["w = load x"]
    end
    
    subgraph "After Store-to-Load Forwarding"
        direction TB
        a1["store x, 10"] --> a2["y = compute()"] --> a3["z = 10"] --> a4["store x, 20"] --> a5["w = 20"]
    end
    
    subgraph "After Dead Store Elimination"
        direction TB
        c1["y = compute()"] --> c2["z = 10"] --> c3["store x, 20"] --> c4["w = 20"]
    end
```

Store-to-load forwarding replaces load operations with the value from a previous store when it's safe to do so. This optimization reduces memory accesses and enables further optimizations.

Dead store elimination removes store operations that write values that are never read or are overwritten before being read. This optimization reduces memory writes and can eliminate unnecessary computations.

Both optimizations rely on reaching definition analysis and live variable analysis to determine which stores reach which loads and which variables are live at each program point.

Sources: [taichi/ir/control_flow_graph.cpp:406-517](), [taichi/ir/control_flow_graph.cpp:696-904]()

### Loop Invariant Code Motion

Loop invariant code motion (LICM) is an optimization that moves computations that don't change within a loop to outside the loop, reducing redundant calculations.

```mermaid
flowchart LR
    subgraph "Before LICM"
        direction TB
        b1["for i in range(n):"] --> b2["  x = expensive_global_load()"] --> b3["  y = x + i"] --> b4["  result[i] = y"]
    end
    
    subgraph "After LICM"
        direction TB
        a1["x = expensive_global_load()"] --> a2["for i in range(n):"] --> a3["  y = x + i"] --> a4["  result[i] = y"]
    end
```

The LICM pass in Taichi identifies expressions that:
1. Don't depend on loop variables
2. Have no side effects
3. Are guaranteed to execute (not in conditional branches)

It then hoists these expressions out of the loop, computing them only once instead of on every iteration. This optimization is particularly effective for expensive operations like global memory loads or complex calculations.

Sources: [taichi/transforms/loop_invariant_code_motion.cpp:10-200](), [taichi/transforms/cache_loop_invariant_global_vars.cpp:6-267]()

### Demote Operations

The demote operations pass converts complex operations into simpler ones when possible, making them easier to optimize and execute efficiently on various hardware targets.

```mermaid
flowchart LR
    subgraph "Demote Atomics"
        direction TB
        b1["atomic_add(x, 1)"] --> a1["v = load x"] --> a2["v = v + 1"] --> a3["store x, v"]
    end
    
    subgraph "Demote Dense Struct-Fors"
        direction TB
        b2["for i, j in x:"] --> b3["  x[i, j] = i + j"]
        b3 --> a4["for idx in range(n):"] --> a5["  i = idx / m"] --> a6["  j = idx % m"] --> a7["  x[i, j] = i + j"]
    end
```

Key operation demotions include:

1. **Demote Atomics**: Converts atomic operations to regular load-compute-store sequences when atomicity isn't required, such as for thread-local variables or in serial execution regions.

2. **Demote Dense Struct-Fors**: Converts struct-for loops on dense SNodes to range-for loops, enabling better vectorization and parallelization.

3. **Demote Mesh Statements**: Transforms mesh-related operations into more primitive operations that can be executed on standard hardware.

These demotions simplify the IR and enable further optimizations by the backend-specific code generators.

Sources: [taichi/transforms/demote_atomics.cpp:13-246](), [taichi/transforms/demote_dense_struct_fors.cpp:13-140](), [taichi/transforms/demote_operations.cpp:10-100]()

### Matrix-Related Optimizations

Taichi provides several optimizations specifically for matrix operations, which are common in numerical and graphics applications.

```mermaid
flowchart TD
    subgraph "Matrix Optimization Pipeline"
        direction TB
        lower_matrix_ptr["lower_matrix_ptr()"] --> 
        scalarize["scalarize()"] --> 
        real_matrix_scalarize["real_matrix_scalarize (config option)"] -->
        half2_vectorization["half2_vectorization (config option)"]
    end
    
    matrix_ir["Matrix IR"] --> lower_matrix_ptr
    half2_vectorization --> optimized_ir["Optimized IR"]
```

Key matrix optimizations include:

1. **Lower Matrix Ptr**: Transforms high-level matrix pointer operations into element-wise operations, eliminating `MatrixOfMatrixPtrStmt` and `MatrixOfGlobalPtrStmt` nodes.

2. **Scalarize**: Breaks down matrix operations into scalar operations, which can be more efficiently executed on hardware that doesn't natively support matrix operations.

3. **Real Matrix Scalarize**: When enabled, applies scalarization to real-valued matrices, which can improve performance on some hardware.

4. **Half2 Vectorization**: For CUDA targets, enables vectorization of half-precision floating-point operations, which can significantly improve performance on NVIDIA GPUs with half-precision support.

These optimizations balance between high-level matrix abstractions and efficient low-level execution.

Sources: [taichi/transforms/scalarize.cpp:16-1000](), [taichi/transforms/lower_matrix_ptr.cpp:10-200](), [taichi/program/compile_config.h:42-43]()

### Bit-Level and Quantization Optimizations

Taichi provides specialized optimizations for bit-level operations and quantized types, which are important for memory-efficient representations and computations.

```mermaid
flowchart LR
    subgraph "Bit-Level Optimizations"
        direction TB
        bit_vectorize["bit_loop_vectorize()"] -->
        optimize_bit_struct["optimize_bit_struct_stores()"] -->
        quant_opt_store_fusion["quant_opt_store_fusion (config option)"] -->
        quant_opt_atomic_demotion["quant_opt_atomic_demotion (config option)"]
    end
    
    bit_ir["Bit-Level IR"] --> bit_vectorize
    quant_opt_atomic_demotion --> optimized_ir["Optimized IR"]
```

Key bit-level optimizations include:

1. **Bit Loop Vectorize**: Vectorizes bit-level operations in loops, enabling more efficient execution on SIMD hardware.

2. **Optimize Bit Struct Stores**: Enhances operations on bit structs used in quantized types by:
   - Creating efficient bit struct store operations from get-child/store sequences
   - Merging consecutive bit struct stores to the same address
   - Demoting atomic bit struct stores when atomicity is not needed

3. **Quantization Optimizations**: When enabled via configuration options, applies specialized optimizations for quantized types, including store fusion and atomic demotion.

These optimizations are particularly important for applications that use quantized types to reduce memory usage and improve performance.

Sources: [taichi/transforms/optimize_bit_struct_stores.cpp:9-252](), [taichi/transforms/bit_loop_vectorize.cpp:10-200](), [taichi/program/compile_config.h:77-78]()

## Configuration Options for IR Optimization

Taichi provides numerous configuration options to control the IR optimization process, allowing users to fine-tune the compilation for specific needs.

```mermaid
classDiagram
    class CompileConfig {
        +Arch arch
        +bool debug
        +bool cfg_optimization
        +bool simplify_before_lower_access
        +bool simplify_after_lower_access
        +bool advanced_optimization
        +bool constant_folding
        +bool fast_math
        +bool real_matrix_scalarize
        +bool force_scalarize_matrix
        +bool half2_vectorization
        +bool quant_opt_store_fusion
        +bool quant_opt_atomic_demotion
        +int opt_level
    }
```

Key configuration options that affect IR optimization include:

1. **opt_level**: Controls the overall optimization level (0-3)
2. **cfg_optimization**: Enables/disables control flow graph optimizations
3. **simplify_before_lower_access**: Applies simplification passes before lowering memory accesses
4. **simplify_after_lower_access**: Applies simplification passes after lowering memory accesses
5. **advanced_optimization**: Enables more aggressive optimizations that might be unsafe in some cases
6. **constant_folding**: Enables/disables constant folding
7. **fast_math**: Enables fast math optimizations that may sacrifice some precision
8. **real_matrix_scalarize**: Controls whether real-valued matrices are scalarized
9. **force_scalarize_matrix**: Forces all matrices to be scalarized
10. **half2_vectorization**: Enables half-precision vectorization for CUDA targets

These options allow users to balance between compilation speed, optimization level, and numerical precision.

Sources: [taichi/program/compile_config.h:8-259](), [taichi/program/compile_config.cpp:9-50]()

## IR Optimization in Action: A Complete Example

To illustrate how IR optimizations work in practice, let's trace the transformation of a simple Taichi program through the optimization pipeline.

Consider this simple Taichi kernel:

```python
@ti.kernel
def simple_kernel():
    x = 2 + 3  # Constant folding opportunity
    y = 0      # Dead store opportunity
    y = x * 4  # Algebraic simplification opportunity (x is 5)
    z = 0
    for i in range(10):  # Loop with invariant code
        z = z + x        # x is loop-invariant
    return z
```

```mermaid
flowchart TD
    subgraph "Original IR"
        direction TB
        o1["x = 2 + 3"] --> o2["y = 0"] --> o3["y = x * 4"] --> o4["z = 0"] --> o5["for i in range(10):"] --> o6["  z = z + x"]
    end
    
    subgraph "After Constant Folding"
        direction TB
        c1["x = 5"] --> c2["y = 0"] --> c3["y = x * 4"] --> c4["z = 0"] --> c5["for i in range(10):"] --> c6["  z = z + x"]
    end
    
    subgraph "After Algebraic Simplification"
        direction TB
        a1["x = 5"] --> a2["y = 0"] --> a3["y = 20"] --> a4["z = 0"] --> a5["for i in range(10):"] --> a6["  z = z + 5"]
    end
    
    subgraph "After Dead Store Elimination"
        direction TB
        d1["x = 5"] --> d2["y = 20"] --> d3["z = 0"] --> d4["for i in range(10):"] --> d5["  z = z + 5"]
    end
    
    subgraph "After Loop Invariant Analysis"
        direction TB
        l1["x = 5"] --> l2["y = 20"] --> l3["z = 0"] --> l4["z = z + 5 * 10"] --> l5["// Loop eliminated"]
    end
    
    subgraph "Final Optimized IR"
        direction TB
        f1["x = 5"] --> f2["y = 20"] --> f3["z = 0"] --> f4["z = 50"] --> f5["return z"]
    end
```

This example demonstrates several key optimizations:
1. **Constant Folding**: `2 + 3` is evaluated to `5` at compile time
2. **Algebraic Simplification**: `5 * 4` is simplified to `20`
3. **Dead Store Elimination**: The first assignment to `y` is eliminated
4. **Loop Invariant Analysis**: The loop is recognized as computing `z + 5 * 10`
5. **Loop Elimination**: The entire loop is replaced with its final result

The final optimized code is much more efficient than the original, with constant expressions evaluated at compile time and unnecessary operations eliminated.

Sources: [taichi/transforms/compile_to_offloads.cpp:82-86](), [taichi/transforms/constant_fold.cpp:28-100](), [taichi/transforms/alg_simp.cpp:12-100](), [taichi/ir/control_flow_graph.cpp:696-904](), [taichi/transforms/loop_invariant_code_motion.cpp:10-100]()

---

With this comprehensive overview of IR optimization in Taichi, developers can better understand how their code is transformed for efficient execution. The various analysis and optimization passes work together to eliminate redundancies, improve memory access patterns, and enable efficient parallel execution on different hardware targets.

---

# Page: Kernel Compilation

# Kernel Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [taichi/codegen/amdgpu/codegen_amdgpu.cpp](taichi/codegen/amdgpu/codegen_amdgpu.cpp)
- [taichi/codegen/amdgpu/codegen_amdgpu.h](taichi/codegen/amdgpu/codegen_amdgpu.h)
- [taichi/codegen/codegen.cpp](taichi/codegen/codegen.cpp)
- [taichi/codegen/codegen.h](taichi/codegen/codegen.h)
- [taichi/codegen/cpu/codegen_cpu.cpp](taichi/codegen/cpu/codegen_cpu.cpp)
- [taichi/codegen/cpu/codegen_cpu.h](taichi/codegen/cpu/codegen_cpu.h)
- [taichi/codegen/cuda/codegen_cuda.cpp](taichi/codegen/cuda/codegen_cuda.cpp)
- [taichi/codegen/cuda/codegen_cuda.h](taichi/codegen/cuda/codegen_cuda.h)
- [taichi/codegen/dx12/codegen_dx12.cpp](taichi/codegen/dx12/codegen_dx12.cpp)
- [taichi/codegen/dx12/codegen_dx12.h](taichi/codegen/dx12/codegen_dx12.h)
- [taichi/codegen/llvm/codegen_llvm.cpp](taichi/codegen/llvm/codegen_llvm.cpp)
- [taichi/codegen/llvm/codegen_llvm.h](taichi/codegen/llvm/codegen_llvm.h)
- [taichi/codegen/llvm/codegen_llvm_quant.cpp](taichi/codegen/llvm/codegen_llvm_quant.cpp)
- [taichi/codegen/llvm/llvm_codegen_utils.cpp](taichi/codegen/llvm/llvm_codegen_utils.cpp)
- [taichi/codegen/llvm/llvm_codegen_utils.h](taichi/codegen/llvm/llvm_codegen_utils.h)
- [taichi/inc/statements.inc.h](taichi/inc/statements.inc.h)
- [taichi/ir/expr.cpp](taichi/ir/expr.cpp)
- [taichi/ir/expr.h](taichi/ir/expr.h)
- [taichi/ir/expression.h](taichi/ir/expression.h)
- [taichi/ir/frontend_ir.cpp](taichi/ir/frontend_ir.cpp)
- [taichi/ir/frontend_ir.h](taichi/ir/frontend_ir.h)
- [taichi/ir/ir.cpp](taichi/ir/ir.cpp)
- [taichi/ir/ir.h](taichi/ir/ir.h)
- [taichi/ir/statements.cpp](taichi/ir/statements.cpp)
- [taichi/ir/statements.h](taichi/ir/statements.h)
- [taichi/ir/transforms.h](taichi/ir/transforms.h)
- [taichi/program/compile_config.cpp](taichi/program/compile_config.cpp)
- [taichi/program/compile_config.h](taichi/program/compile_config.h)
- [taichi/python/export_lang.cpp](taichi/python/export_lang.cpp)
- [taichi/transforms/compile_to_offloads.cpp](taichi/transforms/compile_to_offloads.cpp)
- [taichi/transforms/ir_printer.cpp](taichi/transforms/ir_printer.cpp)
- [taichi/transforms/lower_ast.cpp](taichi/transforms/lower_ast.cpp)
- [taichi/transforms/offload.cpp](taichi/transforms/offload.cpp)
- [taichi/transforms/scalarize.cpp](taichi/transforms/scalarize.cpp)
- [taichi/transforms/simplify.cpp](taichi/transforms/simplify.cpp)
- [taichi/transforms/type_check.cpp](taichi/transforms/type_check.cpp)
- [tests/cpp/ir/frontend_type_inference_test.cpp](tests/cpp/ir/frontend_type_inference_test.cpp)
- [tests/cpp/llvm/is_same_type_test.cpp](tests/cpp/llvm/is_same_type_test.cpp)
- [tests/cpp/transforms/half2_vectorization_test.cpp](tests/cpp/transforms/half2_vectorization_test.cpp)
- [tests/cpp/transforms/scalarize_test.cpp](tests/cpp/transforms/scalarize_test.cpp)
- [tests/python/test_get_external_tensor_shape.py](tests/python/test_get_external_tensor_shape.py)
- [tests/python/test_matrix.py](tests/python/test_matrix.py)
- [tests/python/test_mpm88.py](tests/python/test_mpm88.py)
- [tests/python/test_type_check.py](tests/python/test_type_check.py)

</details>



This page explains how Taichi kernels are compiled into executable code for different hardware backends. This process transforms high-level Taichi IR (Intermediate Representation) into optimized, platform-specific code that can run on various devices including CPUs, GPUs, and other accelerators. For information about the AST transformation process that happens before kernel compilation, see [AST Transformation](#4.1).

## Overview of Kernel Compilation Process

The kernel compilation in Taichi follows a multi-stage process, transforming high-level Taichi code into hardware-specific executable code. This process involves several key components working together to generate efficient code for the target backend.

```mermaid
flowchart TD
    subgraph "Input"
        KernelIR["Taichi Kernel IR"]
    end

    subgraph "Compilation Pipeline"
        CompileToOffloads["compile_to_offloads\nBreak kernel into offloaded tasks"]
        OffloadToExecutable["offload_to_executable\nLower global access, optimize"]
        
        KernelIR --> CompileToOffloads
        CompileToOffloads --> OffloadToExecutable
        
        subgraph "Backend-specific Codegen"
            KCodeGen["KernelCodeGen\nBase class for all backends"]
            LLVM["LLVM-based\nBackends"]
            SPIRV["SPIRV-based\nBackends"]
            
            KCodeGen --> |"CPU/CUDA/AMDGPU"| LLVM
            KCodeGen --> |"Vulkan/Metal/DX12"| SPIRV
            
            subgraph "LLVM Pipeline"
                TaskCodeGenLLVM["TaskCodeGenLLVM"]
                TaskCPU["TaskCodeGenCPU"]
                TaskCUDA["TaskCodeGenCUDA"]
                TaskAMDGPU["TaskCodeGenAMDGPU"]
                
                TaskCodeGenLLVM --> TaskCPU
                TaskCodeGenLLVM --> TaskCUDA
                TaskCodeGenLLVM --> TaskAMDGPU
            end
            
            subgraph "SPIRV Pipeline"
                SPIRVCodegen["SPIRV Codegen"]
            end
            
            LLVM --> TaskCodeGenLLVM
            SPIRV --> SPIRVCodegen
        end
        
        OffloadToExecutable --> KCodeGen
    end
    
    subgraph "Output"
        LLVMModule["LLVM Module/Native Code"]
        SPIRVBinary["SPIRV Binary"]
    end
    
    TaskCPU --> LLVMModule
    TaskCUDA --> LLVMModule
    TaskAMDGPU --> LLVMModule
    SPIRVCodegen --> SPIRVBinary
```

Sources: 
- [taichi/transforms/compile_to_offloads.cpp:16-334]()
- [taichi/codegen/codegen.h]()
- [taichi/codegen/codegen.cpp]()
- [taichi/codegen/llvm/codegen_llvm.h]()
- [taichi/codegen/spirv/spirv_codegen.cpp]()

## Compilation Pipeline

The compilation of a Taichi kernel happens in multiple stages, starting from the frontend IR and ending with backend-specific executable code.

### From Frontend IR to Offloaded Tasks

The first major stage in kernel compilation is transforming the frontend IR into a series of offloaded tasks. This is handled by the `compile_to_offloads` function in the `irpass` namespace.

```mermaid
flowchart TD
    subgraph "Frontend IR"
        FrontendIR["Frontend IR\n(AST-like structure)"]
    end
    
    subgraph "compile_to_offloads"
        LowerAST["lower_ast\nTransform to SSA form"]
        TypeCheck["type_check\nVerify and infer types"]
        Simplify["full_simplify\nOptimize IR"]
        Offload["offload\nBreak into device tasks"]
    end
    
    FrontendIR --> LowerAST
    LowerAST --> TypeCheck
    TypeCheck --> Simplify
    Simplify --> Offload
    
    subgraph "Offloaded IR"
        OffloadedStmts["OffloadedStmt nodes\n(serial, range_for, struct_for)"]
    end
    
    Offload --> OffloadedStmts
```

Sources:
- [taichi/transforms/compile_to_offloads.cpp:16-152]()
- [taichi/transforms/lower_ast.cpp:31-1000]()
- [taichi/transforms/type_check.cpp:17-600]()
- [taichi/transforms/offload.cpp:67-171]()

### From Offloaded Tasks to Executable IR

After breaking the kernel into offloaded tasks, the next stage is to prepare these tasks for backend-specific code generation. This is handled by the `offload_to_executable` function.

```mermaid
flowchart TD
    subgraph "Offloaded IR"
        OffloadedStmts["OffloadedStmt nodes"]
    end
    
    subgraph "offload_to_executable"
        DemoteAtomics["demote_atomics\nSimplify atomic operations"]
        LowerAccess["lower_access\nTransform field access"]
        MakeThreadLocal["make_thread_local\nOptimize for threading"]
        MakeBlockLocal["make_block_local\nOptimize for GPU blocks"]
        DemoteOps["demote_operations\nLower complex operations"]
        Scalarize["scalarize\nHandle matrix operations"]
        FinalTypeCheck["type_check\nFinal type verification"]
    end
    
    OffloadedStmts --> DemoteAtomics
    DemoteAtomics --> LowerAccess
    LowerAccess --> MakeThreadLocal
    MakeThreadLocal --> MakeBlockLocal
    MakeBlockLocal --> DemoteOps
    DemoteOps --> Scalarize
    Scalarize --> FinalTypeCheck
    
    subgraph "Backend-Ready IR"
        ExecutableIR["IR ready for backend codegen"]
    end
    
    FinalTypeCheck --> ExecutableIR
```

Sources:
- [taichi/transforms/compile_to_offloads.cpp:154-312]()
- [taichi/transforms/lower_access.cpp]()
- [taichi/transforms/make_thread_local.cpp]()
- [taichi/transforms/make_block_local.cpp]()
- [taichi/transforms/scalarize.cpp:15-100]()

### Kernel Compilation Entry Point

The final stage of compilation begins with the `KernelCodeGen` class, which is the base class for all backend-specific code generators. When a Taichi kernel needs to be compiled, the `create` static method of `KernelCodeGen` is called to instantiate the appropriate backend-specific code generator based on the target architecture.

```mermaid
classDiagram
    class KernelCodeGen {
        +Program* prog
        +Kernel* kernel
        +IRNode* ir
        +CompileConfig compile_config_
        +create(CompileConfig, Kernel*, IRNode*, TaichiLLVMContext&)
        +compile_kernel_to_module()
    }
    
    class KernelCodeGenCPU {
        +compile_task()
        +optimize_module()
    }
    
    class KernelCodeGenCUDA {
        +compile_task()
        +optimize_module()
    }
    
    class KernelCodeGenAMDGPU {
        +compile_task()
        +optimize_module()
    }
    
    class KernelCodeGenDX12 {
        +compile_task()
        +optimize_module()
    }
    
    KernelCodeGen <|-- KernelCodeGenCPU
    KernelCodeGen <|-- KernelCodeGenCUDA
    KernelCodeGen <|-- KernelCodeGenAMDGPU
    KernelCodeGen <|-- KernelCodeGenDX12
```

Sources:
- [taichi/codegen/codegen.h:37-85]()
- [taichi/codegen/codegen.cpp:30-74]()
- [taichi/codegen/cpu/codegen_cpu.h:12-36]()
- [taichi/codegen/cuda/codegen_cuda.h:10-24]()

## LLVM-based Backend Compilation

For LLVM-based backends (CPU, CUDA, AMDGPU), the compilation follows a standardized process implemented in the `TaskCodeGenLLVM` class with backend-specific optimizations.

### LLVM Compilation Pipeline

```mermaid
flowchart TD
    IR["Executable IR"] --> CompileKernel["compile_kernel_to_module()"]
    CompileKernel --> ExtractTasks["Extract Offloaded Tasks"]
    
    subgraph "Per Task Compilation"
        ExtractTasks --> CompileTask["compile_task()"]
        CompileTask --> TaskCodeGen["TaskCodeGenLLVM\nBackend-specific implementation"]
        TaskCodeGen --> GenerateCode["Generate LLVM IR"]
        GenerateCode --> EmitHeaders["Emit Headers"]
        EmitHeaders --> Optimize["Backend-specific Optimization"]
    end
    
    Optimize --> LinkModules["Link Compiled Tasks"]
    LinkModules --> FinalOptimize["Perform Final Optimization"]
    FinalOptimize --> CompiledModule["LLVM Compiled Kernel"]
```

The main steps in LLVM-based compilation are:

1. The kernel is broken down into offloaded tasks
2. Each task is compiled independently using the appropriate `TaskCodeGenLLVM` subclass
3. Tasks are linked together with runtime modules to form a complete kernel
4. Backend-specific optimizations are applied
5. The final module is generated for execution

Sources:
- [taichi/codegen/codegen.cpp:77-102]()
- [taichi/codegen/llvm/codegen_llvm.h:33-437]()
- [taichi/codegen/llvm/codegen_llvm.cpp:313-337]() 

### Task Code Generation

The actual code generation for each offloaded task is handled by backend-specific implementations of `TaskCodeGenLLVM`. This class implements the visitor pattern to traverse the IR and generate LLVM code for each statement type.

```mermaid
classDiagram
    class TaskCodeGenLLVM {
        +CompileConfig compile_config
        +Kernel* kernel
        +IRNode* ir
        +visit(Block*)
        +visit(AllocaStmt*)
        +visit(UnaryOpStmt*)
        +visit(BinaryOpStmt*)
        +visit(OffloadedStmt*)
        +create_offload_range_for(OffloadedStmt*)
        +run_compilation()
    }
    
    class TaskCodeGenCPU {
        +create_offload_range_for(OffloadedStmt*)
        +create_offload_mesh_for(OffloadedStmt*)
        +get_spmd_info()
    }
    
    class TaskCodeGenCUDA {
        +create_offload_range_for(OffloadedStmt*)
        +create_print(std::string, DataType, llvm::Value*)
        +emit_extra_unary(UnaryOpStmt*)
        +get_spmd_info()
    }
    
    TaskCodeGenLLVM <|-- TaskCodeGenCPU
    TaskCodeGenLLVM <|-- TaskCodeGenCUDA
```

Each backend implementation handles architecture-specific features:

- **CPU**: Serial execution with multi-threading support
- **CUDA**: GPU execution with thread blocks and shared memory
- **AMDGPU**: Similar to CUDA but with AMDGPU-specific intrinsics

Sources:
- [taichi/codegen/llvm/codegen_llvm.h:33-437]()
- [taichi/codegen/llvm/codegen_llvm.cpp:118-226]() 
- [taichi/codegen/cpu/codegen_cpu.cpp:26-220]()
- [taichi/codegen/cuda/codegen_cuda.cpp:38-198]()

## SPIRV Backend Compilation

For SPIRV-based backends (Vulkan, Metal, DirectX12), the compilation process is different from LLVM-based backends.

### SPIRV Compilation Pipeline

```mermaid
flowchart TD
    ExecutableIR["Executable IR"] --> TaskIR["Extract Task IR"]
    TaskIR --> TaskCodegen["TaskCodegen\n(SPIRV)"]
    
    TaskCodegen --> InitHeader["Initialize Header"]
    InitHeader --> GenKernelFunc["Generate Kernel Function"]
    
    GenKernelFunc --> TaskType{{"Task Type?"}}
    TaskType -->|"Serial"| GenSerial["Generate Serial Kernel"]
    TaskType -->|"Range For"| GenRangeFor["Generate Range For Kernel"]
    TaskType -->|"Struct For"| GenStructFor["Generate Struct For Kernel"]
    
    GenSerial --> EmitHeaders["Emit Headers"]
    GenRangeFor --> EmitHeaders
    GenStructFor --> EmitHeaders
    
    EmitHeaders --> Finalize["Finalize SPIRV Code"]
    Finalize --> SPIRVBinary["SPIRV Binary"]
```

Key aspects of SPIRV compilation:

1. The SPIRV IR builder constructs SPIRV instructions directly
2. Device capabilities are checked and appropriate SPIRV features are enabled
3. Different kernel types (serial, range_for, struct_for) have specialized code generation
4. The final SPIRV binary is produced along with task attributes for runtime execution

Sources:
- [taichi/codegen/spirv/spirv_codegen.cpp:70-156]()
- [taichi/codegen/spirv/spirv_ir_builder.cpp:130-147]()
- [taichi/codegen/spirv/spirv_ir_builder.h:148-586]()

## Kernel Execution Context and Buffer Management

Taichi kernels require a runtime context for execution, including argument buffers, return value buffers, and other device-specific resources.

### Kernel Context Structure

```mermaid
flowchart TD
    subgraph "Host Side"
        LC["LaunchContextBuilder"] --> |"prepares"| ArgBuf["Argument Buffer"]
        LC --> |"allocates"| RetBuf["Return Buffer"]
        LC --> |"manages"| ExternalArr["External Arrays"]
    end
    
    subgraph "Device Side"
        ArgBuf --> |"copied to"| DeviceArgBuf["Device Argument Buffer"]
        RetBuf --> |"received from"| DeviceRetBuf["Device Return Buffer"]
        ExternalArr --> |"transferred to"| DeviceArrays["Device Arrays/Textures"]
    end
    
    subgraph "Kernel Execution"
        DeviceArgBuf --> |"accessed by"| Kernel["Compiled Kernel"]
        Kernel --> |"writes to"| DeviceRetBuf
        Kernel --> |"reads/writes"| DeviceArrays
    end
```

The interaction between host and device is handled through various buffer mechanisms:

1. **Argument Buffers**: Contain kernel parameter values
2. **Return Buffers**: Store the results of kernel execution
3. **Array/Texture Buffers**: Manage device memory for arrays and textures
4. **Global Temporary Buffers**: Provide scratch space for kernel execution

Sources:
- [taichi/program/launch_context_builder.h:12-187]()
- [taichi/program/launch_context_builder.cpp:20-58]()
- [taichi/runtime/gfx/runtime.cpp:29-205]()

## Compilation Configuration and Target Architectures

Taichi's compilation process is guided by a `CompileConfig` object that contains various settings affecting how kernels are compiled. These settings include optimization levels, debug options, and architecture-specific parameters.

### CompileConfig Key Parameters

| Category | Parameters | Description |
|----------|------------|-------------|
| **General** | `arch`, `debug`, `opt_level` | Target architecture, debug mode, optimization level |
| **IR Printing** | `print_ir`, `print_kernel_llvm_ir` | Controls IR printing at different stages |
| **Optimization** | `advanced_optimization`, `constant_folding`, `fast_math` | Controls optimization passes |
| **Memory** | `make_thread_local`, `make_block_local` | Memory optimization options |
| **GPU** | `default_gpu_block_dim`, `gpu_max_reg` | GPU-specific parameters |
| **Data Types** | `default_fp`, `default_ip` | Default floating-point and integer types |

Sources:
- [taichi/program/compile_config.h:8-118]()
- [taichi/program/compile_config.cpp:9-50]()

### Target Architecture Support

Taichi supports various target architectures, each with its own compilation strategy:

| Backend | Base Technology | Key Features | Compilation Strategy |
|---------|----------------|--------------|---------------------|
| CPU     | LLVM           | Multi-threading, vectorization | Direct LLVM IR generation, CPU-specific optimizations |
| CUDA    | LLVM + NVPTX   | Thread blocks, shared memory, CUDA intrinsics | LLVM IR with CUDA intrinsics, PTX generation |
| AMDGPU  | LLVM + AMDGPU  | Thread blocks, shared memory, AMDGPU intrinsics | LLVM IR with AMDGPU intrinsics |
| Vulkan/Metal | SPIRV     | Compute shaders, buffer bindings | SPIRV binary generation with device capabilities |
| DirectX12 | LLVM + DXIL  | Compute shaders, HLSL features | LLVM IR with DirectX intrinsics, DXIL generation |

Sources:
- [taichi/codegen/codegen.cpp:36-74]()
- [taichi/codegen/llvm/codegen_llvm.h:73-80]()
- [taichi/codegen/spirv/spirv_ir_builder.cpp:29-77]()

## IR Transformation Passes

During the compilation process, Taichi applies various transformation passes to optimize and prepare the IR for code generation. These passes are organized in the `irpass` namespace.

### Key IR Passes

```mermaid
flowchart TD
    subgraph "Analysis Passes"
        CFG["Control Flow Graph Analysis"]
        LiveVar["Live Variable Analysis"]
        LoopInvariant["Loop Invariant Analysis"]
        AccessAnalysis["Access Pattern Analysis"]
    end
    
    subgraph "Optimization Passes"
        ConstFold["constant_fold\nEvaluate constant expressions"]
        AlgSimp["alg_simp\nAlgebraic simplifications"]
        CSE["common_subexpression_elimination"]
        LICM["loop_invariant_code_motion"]
        SimplifyPass["simplify\nCombines multiple optimizations"]
    end
    
    subgraph "Lowering Passes"
        LowerAST["lower_ast\nTransform AST to SSA"]
        LowerAccess["lower_access\nTransform field access"]
        Scalarize["scalarize\nHandle matrix operations"]
        DemoteOps["demote_operations\nLower complex operations"]
    end
    
    subgraph "Parallelization Passes"
        Vectorize["bit_loop_vectorize"]
        MakeThreadLocal["make_thread_local"]
        MakeBlockLocal["make_block_local"]
        Offload["offload\nBreak into device tasks"]
    end
    
    LowerAST --> SimplifyPass
    SimplifyPass --> LowerAccess
    LowerAccess --> Vectorize
    Vectorize --> MakeThreadLocal
    MakeThreadLocal --> MakeBlockLocal
    MakeBlockLocal --> Scalarize
    Scalarize --> DemoteOps
    
    CFG -.-> SimplifyPass
    LiveVar -.-> LICM
    LoopInvariant -.-> LICM
    AccessAnalysis -.-> MakeBlockLocal
```

Sources:
- [taichi/ir/transforms.h:30-413]()
- [taichi/transforms/simplify.cpp:18-70]()
- [taichi/transforms/constant_fold.cpp]()
- [taichi/transforms/lower_access.cpp]()
- [taichi/transforms/make_block_local.cpp]()

### Kernel Attributes and Task Attributes

Kernels and tasks carry attributes that guide the compilation and execution process:

```mermaid
classDiagram
    class TaichiKernelAttributes {
        +KernelContextAttributes ctx_attribs
        +std::vector<TaskAttributes> tasks_attribs
        +std::string name
    }
    
    class KernelContextAttributes {
        +std::unordered_map args()
        +std::unordered_map rets()
        +size_t args_bytes()
        +size_t rets_bytes()
    }
    
    class TaskAttributes {
        +std::string name
        +int advisory_total_num_threads
        +OffloadedTaskType task_type
        +std::vector<BufferBind> buffer_binds
    }
    
    class BufferBind {
        +BufferInfo buffer
        +int binding
        +std::string debug_string()
    }
    
    TaichiKernelAttributes *-- KernelContextAttributes
    TaichiKernelAttributes *-- "1..*" TaskAttributes
    TaskAttributes *-- "0..*" BufferBind
```

Task attributes specify how tasks should be executed on the target device, including:

1. Thread block dimensions
2. Buffer bindings
3. Task type (serial, range_for, struct_for)
4. Memory requirements

Sources:
- [taichi/codegen/spirv/kernel_utils.h:22-72]()
- [taichi/codegen/spirv/kernel_utils.cpp:52-111]()
- [taichi/runtime/gfx/runtime.h:35-76]()

## Runtime Compilation and Execution

The final stage connects the compiled kernels with the runtime system for execution:

```mermaid
flowchart TD
    Kernel["Taichi Kernel"] --> KernelCompile["Kernel Compilation"]
    KernelCompile --> BackendModule["Backend-specific Module"]
    
    subgraph "GfxRuntime"
        CompiledKernel["CompiledTaichiKernel"] --> Pipelines["Device Pipelines"]
        Buffers["Device Buffers"] --> Pipelines
    end
    
    BackendModule --> |"register_taichi_kernel()"| CompiledKernel
    
    LaunchContext["LaunchContextBuilder"] --> |"sets arguments"| KernelLaunch["launch_kernel()"]
    CompiledKernel --> KernelLaunch
    
    KernelLaunch --> HostDevice["Host-Device Data Transfer"]
    HostDevice --> TaskExecution["Task Execution on Device"]
    TaskExecution --> Results["Results Transfer Back"]
```

The runtime system handles:

1. Loading the compiled kernel
2. Preparing device resources (buffers, pipelines)
3. Transferring data between host and device
4. Executing the kernel on the target device
5. Retrieving results back to the host

Sources:
- [taichi/runtime/gfx/runtime.h:78-196]()
- [taichi/runtime/gfx/runtime.cpp:216-365]()

## Conclusion

Kernel compilation in Taichi is a sophisticated process that transforms high-level Taichi IR into optimized, platform-specific code for a variety of target architectures. The system provides a unified interface through the `KernelCodeGen` class while allowing specialized backends to generate highly optimized code for their respective architectures.

The flexibility of this compilation system enables Taichi to support a wide range of hardware platforms while providing excellent performance through backend-specific optimizations. For developers extending Taichi to new architectures, understanding this process is essential for creating efficient compilation pipelines.

---

# Page: Backend Systems

# Backend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [taichi/codegen/amdgpu/codegen_amdgpu.cpp](taichi/codegen/amdgpu/codegen_amdgpu.cpp)
- [taichi/codegen/amdgpu/codegen_amdgpu.h](taichi/codegen/amdgpu/codegen_amdgpu.h)
- [taichi/codegen/codegen.cpp](taichi/codegen/codegen.cpp)
- [taichi/codegen/codegen.h](taichi/codegen/codegen.h)
- [taichi/codegen/cpu/codegen_cpu.cpp](taichi/codegen/cpu/codegen_cpu.cpp)
- [taichi/codegen/cpu/codegen_cpu.h](taichi/codegen/cpu/codegen_cpu.h)
- [taichi/codegen/cuda/codegen_cuda.cpp](taichi/codegen/cuda/codegen_cuda.cpp)
- [taichi/codegen/cuda/codegen_cuda.h](taichi/codegen/cuda/codegen_cuda.h)
- [taichi/codegen/dx12/codegen_dx12.cpp](taichi/codegen/dx12/codegen_dx12.cpp)
- [taichi/codegen/dx12/codegen_dx12.h](taichi/codegen/dx12/codegen_dx12.h)
- [taichi/codegen/llvm/codegen_llvm.cpp](taichi/codegen/llvm/codegen_llvm.cpp)
- [taichi/codegen/llvm/codegen_llvm.h](taichi/codegen/llvm/codegen_llvm.h)
- [taichi/codegen/llvm/codegen_llvm_quant.cpp](taichi/codegen/llvm/codegen_llvm_quant.cpp)
- [taichi/codegen/llvm/llvm_codegen_utils.cpp](taichi/codegen/llvm/llvm_codegen_utils.cpp)
- [taichi/codegen/llvm/llvm_codegen_utils.h](taichi/codegen/llvm/llvm_codegen_utils.h)
- [taichi/program/kernel.cpp](taichi/program/kernel.cpp)
- [taichi/program/kernel.h](taichi/program/kernel.h)
- [taichi/program/program.cpp](taichi/program/program.cpp)
- [taichi/program/program.h](taichi/program/program.h)
- [taichi/program/program_impl.h](taichi/program/program_impl.h)
- [taichi/runtime/llvm/llvm_context.cpp](taichi/runtime/llvm/llvm_context.cpp)
- [taichi/runtime/llvm/llvm_context.h](taichi/runtime/llvm/llvm_context.h)
- [taichi/runtime/program_impls/gfx/gfx_program.cpp](taichi/runtime/program_impls/gfx/gfx_program.cpp)
- [taichi/runtime/program_impls/gfx/gfx_program.h](taichi/runtime/program_impls/gfx/gfx_program.h)
- [taichi/runtime/program_impls/llvm/llvm_program.h](taichi/runtime/program_impls/llvm/llvm_program.h)
- [tests/cpp/llvm/is_same_type_test.cpp](tests/cpp/llvm/is_same_type_test.cpp)

</details>



This page provides an overview of Taichi's backend systems, which are responsible for code generation, optimization, and execution on various hardware targets. Taichi supports multiple backends including CPU, CUDA, Metal, OpenGL, Vulkan, DirectX 11/12, and AMDGPU, enabling cross-platform portability of Taichi programs.

For information about the overall compilation pipeline, see [Compilation Pipeline](#4).

## Backend Architecture Overview

Taichi's backend architecture is designed around a common LLVM-based infrastructure with specialized implementations for different hardware targets. Most backends leverage LLVM for code generation and optimization.

```mermaid
flowchart TD
    User["User Taichi Program"] --> PythonFrontend["Python Frontend"]
    PythonFrontend --> IRGen["Taichi IR Generation"]
    IRGen --> Transformer["IR Transformation"]
    Transformer --> CodeGen["Code Generation"]
    
    CodeGen --> LLVM["LLVM Infrastructure"]
    
    LLVM --> CPU["CPU Backend"]
    LLVM --> CUDA["CUDA Backend"]
    LLVM --> AMDGPU["AMDGPU Backend"]
    LLVM --> DX12["DirectX 12 Backend"]
    
    CodeGen --> SPIRV["SPIRV Codegen"]
    
    SPIRV --> Metal["Metal Backend"]
    SPIRV --> OpenGL["OpenGL Backend"]
    SPIRV --> Vulkan["Vulkan Backend"]
    SPIRV --> DX11["DirectX 11 Backend"]
    
    CPU --> NativeExecution["Native CPU Execution"]
    CUDA --> NvidiaGPU["NVIDIA GPU Execution"]
    AMDGPU --> AMDGPU_Exec["AMD GPU Execution"]
    DX12 --> DX12_Exec["DirectX 12 Execution"]
    
    Metal --> Apple["Apple GPU Execution"]
    OpenGL --> GL_Exec["OpenGL Execution"]
    Vulkan --> VK_Exec["Vulkan Execution"]
    DX11 --> DX11_Exec["DirectX 11 Execution"]
```

Sources: [taichi/codegen/codegen.cpp:37-74](), [taichi/program/program.cpp:53-133]()

## Backend Configuration

Backends in Taichi are configured during the build process using CMake options. Each backend can be enabled or disabled independently.

```mermaid
graph TD
    subgraph "Backend Configuration"
        TI_WITH_LLVM["TI_WITH_LLVM (Base LLVM system)"]
        TI_WITH_CUDA["TI_WITH_CUDA (NVIDIA GPUs)"]
        TI_WITH_METAL["TI_WITH_METAL (Apple GPUs)"]
        TI_WITH_OPENGL["TI_WITH_OPENGL (OpenGL)"]
        TI_WITH_VULKAN["TI_WITH_VULKAN (Vulkan)"]
        TI_WITH_DX11["TI_WITH_DX11 (DirectX 11)"]
        TI_WITH_DX12["TI_WITH_DX12 (DirectX 12)"]
        TI_WITH_AMDGPU["TI_WITH_AMDGPU (AMD GPUs)"]
    end
    
    TI_WITH_LLVM --> LLVM_ENABLED
    
    LLVM_ENABLED --> |"Enabled"| LLVM_BACKENDS
    LLVM_ENABLED --> |"Disabled"| NO_LLVM["No LLVM-based backends"]
    
    LLVM_BACKENDS --> TI_WITH_CUDA
    LLVM_BACKENDS --> TI_WITH_DX12
    LLVM_BACKENDS --> TI_WITH_AMDGPU
    
    TI_WITH_METAL --> |"Only on macOS"| METAL_BACKEND
    TI_WITH_OPENGL --> OPENGL_BACKEND
    TI_WITH_VULKAN --> VULKAN_BACKEND
    TI_WITH_DX11 --> DX11_BACKEND
```

The following table shows backend compatibility across platforms:

| Backend | Windows | macOS | Linux | Android | iOS |
|---------|---------|-------|-------|---------|-----|
| CPU     | ✅      | ✅    | ✅    | ✅      | ✅  |
| CUDA    | ✅      | ❌    | ✅    | ✅      | ❌  |
| Metal   | ❌      | ✅    | ❌    | ❌      | ✅  |
| OpenGL  | ✅      | ❌    | ✅    | ✅      | ❌  |
| Vulkan  | ✅      | ✅*   | ✅    | ✅      | ✅* |
| DX11    | ✅      | ❌    | ❌    | ❌      | ❌  |
| DX12    | ✅      | ❌    | ❌    | ❌      | ❌  |
| AMDGPU  | ✅      | ❌    | ✅    | ❌      | ❌  |

*: Through MoltenVK

Sources: [cmake/TaichiCore.cmake:1-76](), [README.md:45-64]()

## LLVM Backend Infrastructure

The LLVM backend infrastructure serves as the foundation for most Taichi backends. It provides a common set of utilities for converting Taichi IR to LLVM IR, which can then be further transformed into target-specific code.

```mermaid
classDiagram
    class KernelCodeGen {
        +compile_task()
        +compile_kernel_to_module()
        +optimize_module()
    }
    
    class TaskCodeGenLLVM {
        +run_compilation()
        +emit_to_module()
        +visit(IRNode*)
        #create_offload_range_for()*
        #create_offload_mesh_for()*
    }
    
    class TaskCodeGenCPU {
        +create_offload_range_for()
        +create_offload_mesh_for()
    }
    
    class TaskCodeGenCUDA {
        +create_offload_range_for()
        +create_print()
        +emit_extra_unary()
    }
    
    class TaskCodeGenAMDGPU {
        +create_offload_range_for()
        +emit_extra_unary()
    }
    
    class TaskCodeGenDX12 {
        +create_offload_range_for()
        +create_offload_mesh_for()
    }
    
    KernelCodeGen <|-- KernelCodeGenCPU
    KernelCodeGen <|-- KernelCodeGenCUDA
    KernelCodeGen <|-- KernelCodeGenDX12
    KernelCodeGen <|-- KernelCodeGenAMDGPU
    
    TaskCodeGenLLVM <|-- TaskCodeGenCPU
    TaskCodeGenLLVM <|-- TaskCodeGenCUDA
    TaskCodeGenLLVM <|-- TaskCodeGenAMDGPU
    TaskCodeGenLLVM <|-- TaskCodeGenDX12
```

The `TaskCodeGenLLVM` class is the base class for LLVM-based backend implementations. It handles:

1. Translation of Taichi IR nodes to LLVM IR
2. Generation of kernels and functions
3. Common optimization passes
4. Memory management and allocation
5. Runtime function binding

Backend-specific subclasses override methods to provide specialized functionality for different hardware targets.

Sources: [taichi/codegen/llvm/codegen_llvm.h:32-437](), [taichi/codegen/codegen.h:15-37]()

## Program and Backend Implementation

Taichi's backend system is built around the `Program` class and its backend-specific implementations. The `Program` class serves as the main interface for kernel compilation and execution, while the actual implementation details are delegated to backend-specific `ProgramImpl` classes.

```mermaid
classDiagram
    class Program {
        +compile_kernel()
        +launch_kernel()
        +materialize_runtime()
        +synchronize()
        +flush()
        -ProgramImpl* program_impl_
    }
    
    class ProgramImpl {
        +materialize_runtime()*
        +compile_snode_tree_types()*
        +materialize_snode_tree()*
        +destroy_snode_tree()*
        +synchronize()*
        +flush()
        +make_aot_module_builder()*
        #make_kernel_compiler()*
        #make_kernel_launcher()*
    }
    
    class LlvmProgramImpl {
        +materialize_runtime()
        +compile_snode_tree_types()
        +materialize_snode_tree()
        +destroy_snode_tree()
        +synchronize()
        +make_aot_module_builder()
        -LlvmRuntimeExecutor* runtime_exec_
    }
    
    class GfxProgramImpl {
        +compile_snode_tree_types()
        +materialize_snode_tree()
        +destroy_snode_tree()
        +synchronize()
        +make_aot_module_builder()
        -GfxRuntime* runtime_
    }
    
    Program o-- ProgramImpl
    ProgramImpl <|-- LlvmProgramImpl
    ProgramImpl <|-- GfxProgramImpl
```

The `Program` class delegates most operations to its `program_impl_` member, which is an instance of a backend-specific implementation of `ProgramImpl`. This design allows for a clean separation between the common interface and backend-specific details.

Sources: [taichi/program/program.h:49-350](), [taichi/program/program_impl.h:28-184](), [taichi/runtime/program_impls/llvm/llvm_program.h:37-284](), [taichi/runtime/program_impls/gfx/gfx_program.h:9-96]()

## Compilation Flow

The compilation flow in Taichi follows a multi-stage process that transforms Python code into executable code for various backends. The process involves several key components:

```mermaid
flowchart TD
    Kernel["Kernel Definition"] --> KernelCompilation["Kernel Compilation"]
    KernelCompilation --> CompiledKernelData["CompiledKernelData"]
    CompiledKernelData --> KernelLauncher["Kernel Launcher"]
    KernelLauncher --> Execution["Execution on Target Device"]
    
    subgraph "Compilation Process"
        KernelCompilation --> IRTransform["IR Transformation"]
        IRTransform --> CodeGen["Code Generation"]
        CodeGen --> BackendSpecific["Backend-Specific Compilation"]
    end
    
    subgraph "Backend-Specific"
        BackendSpecific --> LLVM["LLVM-based Backends"]
        BackendSpecific --> SPIRV["SPIRV-based Backends"]
        
        LLVM --> CPU["CPU"]
        LLVM --> CUDA["CUDA"]
        LLVM --> AMDGPU["AMDGPU"]
        LLVM --> DX12["DirectX 12"]
        
        SPIRV --> Metal["Metal"]
        SPIRV --> Vulkan["Vulkan"]
        SPIRV --> OpenGL["OpenGL"]
        SPIRV --> DX11["DirectX 11"]
    end
```

The compilation process is managed by the `KernelCompilationManager` which is responsible for compiling kernels and caching the results. The `KernelLauncher` then takes the compiled kernel data and launches it on the target device.

Sources: [taichi/program/program.cpp:178-193](), [taichi/codegen/codegen.cpp:37-102](), [taichi/program/program_impl.h:166-169]()

## LLVM-based Backends

Taichi's LLVM-based backends are implemented through the `LlvmProgramImpl` class, which extends the base `ProgramImpl` class. These backends leverage LLVM for code generation and optimization, targeting different hardware platforms.

```mermaid
flowchart TD
    Program["Program"] --> LlvmProgramImpl["LlvmProgramImpl"]
    LlvmProgramImpl --> LlvmRuntimeExecutor["LlvmRuntimeExecutor"]
    LlvmRuntimeExecutor --> TaichiLLVMContext["TaichiLLVMContext"]
    LlvmRuntimeExecutor --> JITSession["JITSession"]
    
    LlvmProgramImpl --> KernelCompilationManager["KernelCompilationManager"]
    KernelCompilationManager --> KernelCompiler["KernelCompiler"]
    
    LlvmProgramImpl --> KernelLauncher["KernelLauncher"]
    
    subgraph "Backend-Specific Components"
        LlvmRuntimeExecutor --> CPURuntime["CPU Runtime"]
        LlvmRuntimeExecutor --> CUDARuntime["CUDA Runtime"]
        LlvmRuntimeExecutor --> AMDGPURuntime["AMDGPU Runtime"]
        LlvmRuntimeExecutor --> DX12Runtime["DX12 Runtime"]
    end
    
    subgraph "Code Generation"
        KernelCompiler --> TaskCodeGenLLVM["TaskCodeGenLLVM"]
        TaskCodeGenLLVM --> TaskCodeGenCPU["TaskCodeGenCPU"]
        TaskCodeGenLLVM --> TaskCodeGenCUDA["TaskCodeGenCUDA"]
        TaskCodeGenLLVM --> TaskCodeGenAMDGPU["TaskCodeGenAMDGPU"]
        TaskCodeGenLLVM --> TaskCodeGenDX12["TaskCodeGenDX12"]
    end
```

The `LlvmProgramImpl` class manages the lifecycle of LLVM-based backends, including:

1. Compilation of SNode tree types
2. Materialization of SNode trees in runtime
3. Kernel compilation and execution
4. Memory management
5. Device synchronization

Each backend-specific implementation (CPU, CUDA, AMDGPU, DX12) extends the base LLVM infrastructure with target-specific optimizations and runtime components.

Sources: [taichi/runtime/program_impls/llvm/llvm_program.h:37-284](), [taichi/runtime/llvm/llvm_context.h:26-164](), [taichi/codegen/llvm/codegen_llvm.h:32-437]()

## Graphics API-based Backends

In addition to LLVM-based backends, Taichi also supports graphics API-based backends through the `GfxProgramImpl` class. These backends use SPIRV as an intermediate representation and target various graphics APIs.

```mermaid
flowchart TD
    Program["Program"] --> GfxProgramImpl["GfxProgramImpl"]
    GfxProgramImpl --> GfxRuntime["GfxRuntime"]
    GfxProgramImpl --> SNodeTreeManager["SNodeTreeManager"]
    
    GfxProgramImpl --> KernelCompilationManager["KernelCompilationManager"]
    KernelCompilationManager --> SPIRVCompiler["SPIRV Kernel Compiler"]
    
    GfxProgramImpl --> KernelLauncher["GfxKernelLauncher"]
    
    subgraph "Graphics API Backends"
        GfxRuntime --> MetalRuntime["Metal Runtime"]
        GfxRuntime --> VulkanRuntime["Vulkan Runtime"]
        GfxRuntime --> OpenGLRuntime["OpenGL Runtime"]
        GfxRuntime --> DX11Runtime["DirectX 11 Runtime"]
    end
    
    subgraph "Device Abstraction"
        GfxRuntime --> Device["Device"]
        Device --> Stream["Stream"]
        Stream --> CommandList["CommandList"]
    end
```

The graphics API-based backends share a common infrastructure through the `GfxProgramImpl` class, which provides:

1. SPIRV code generation
2. SNode tree management
3. Kernel compilation and execution
4. Device abstraction through the RHI (Rendering Hardware Interface)

Each graphics API backend (Metal, Vulkan, OpenGL, DirectX 11) implements the necessary components to interface with the respective graphics API.

Sources: [taichi/runtime/program_impls/gfx/gfx_program.h:9-96](), [taichi/runtime/program_impls/gfx/gfx_program.cpp:12-83]()

## Kernel Compilation and Execution

Taichi's kernel compilation and execution process is managed by the `KernelCompilationManager` and `KernelLauncher` components, which are part of each backend implementation.

```mermaid
sequenceDiagram
    participant Program
    participant KernelCompilationManager
    participant KernelCompiler
    participant KernelLauncher
    participant Device
    
    Program->>KernelCompilationManager: compile_kernel()
    KernelCompilationManager->>KernelCompilationManager: load_or_compile()
    KernelCompilationManager->>KernelCompiler: compile()
    KernelCompiler-->>KernelCompilationManager: CompiledKernelData
    KernelCompilationManager-->>Program: CompiledKernelData
    
    Program->>KernelLauncher: launch_kernel(CompiledKernelData)
    KernelLauncher->>Device: create_command_list()
    KernelLauncher->>Device: bind_resources()
    KernelLauncher->>Device: dispatch_compute()
    KernelLauncher->>Device: submit_command_list()
    Device-->>KernelLauncher: execution_complete
    KernelLauncher-->>Program: execution_complete
```

The kernel compilation process involves:

1. The `Program` requests kernel compilation from the `KernelCompilationManager`
2. The `KernelCompilationManager` checks if the kernel is already compiled and cached
3. If not, it uses the `KernelCompiler` to compile the kernel
4. The compiled kernel data is returned to the `Program`

The kernel execution process involves:

1. The `Program` requests kernel execution from the `KernelLauncher`
2. The `KernelLauncher` creates a command list on the target device
3. It binds the necessary resources (memory, arguments, etc.)
4. It dispatches the compute operation
5. It submits the command list for execution
6. The execution completes and control returns to the `Program`

Sources: [taichi/program/program.cpp:178-193](), [taichi/program/program_impl.h:166-169](), [taichi/codegen/codegen.cpp:77-102]()

## Conclusion

Taichi's backend systems provide a flexible and powerful foundation for targeting multiple hardware platforms. By abstracting the details of code generation and optimization behind a common interface, Taichi enables portable high-performance computing across CPUs and various GPU architectures.

For more detailed information about specific backends, refer to:
- [CPU/LLVM Backend](#5.1)
- [GPU Backends](#5.2)

---

# Page: CPU and LLVM Backend

# CPU and LLVM Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [taichi/codegen/amdgpu/codegen_amdgpu.cpp](taichi/codegen/amdgpu/codegen_amdgpu.cpp)
- [taichi/codegen/amdgpu/codegen_amdgpu.h](taichi/codegen/amdgpu/codegen_amdgpu.h)
- [taichi/codegen/codegen.cpp](taichi/codegen/codegen.cpp)
- [taichi/codegen/codegen.h](taichi/codegen/codegen.h)
- [taichi/codegen/cpu/codegen_cpu.cpp](taichi/codegen/cpu/codegen_cpu.cpp)
- [taichi/codegen/cpu/codegen_cpu.h](taichi/codegen/cpu/codegen_cpu.h)
- [taichi/codegen/cuda/codegen_cuda.cpp](taichi/codegen/cuda/codegen_cuda.cpp)
- [taichi/codegen/cuda/codegen_cuda.h](taichi/codegen/cuda/codegen_cuda.h)
- [taichi/codegen/dx12/codegen_dx12.cpp](taichi/codegen/dx12/codegen_dx12.cpp)
- [taichi/codegen/dx12/codegen_dx12.h](taichi/codegen/dx12/codegen_dx12.h)
- [taichi/codegen/llvm/codegen_llvm.cpp](taichi/codegen/llvm/codegen_llvm.cpp)
- [taichi/codegen/llvm/codegen_llvm.h](taichi/codegen/llvm/codegen_llvm.h)
- [taichi/codegen/llvm/codegen_llvm_quant.cpp](taichi/codegen/llvm/codegen_llvm_quant.cpp)
- [taichi/codegen/llvm/llvm_codegen_utils.cpp](taichi/codegen/llvm/llvm_codegen_utils.cpp)
- [taichi/codegen/llvm/llvm_codegen_utils.h](taichi/codegen/llvm/llvm_codegen_utils.h)
- [taichi/transforms/demote_dense_struct_fors.cpp](taichi/transforms/demote_dense_struct_fors.cpp)
- [tests/cpp/llvm/is_same_type_test.cpp](tests/cpp/llvm/is_same_type_test.cpp)
- [tests/python/test_loops.py](tests/python/test_loops.py)
- [tests/python/test_struct_for.py](tests/python/test_struct_for.py)

</details>



The CPU and LLVM Backend is Taichi's primary codegen system for executing Taichi programs on CPU architectures. It translates Taichi's intermediate representation (IR) into optimized machine code for CPUs using the LLVM compiler infrastructure. This backend serves as the foundation for all LLVM-based codegen in Taichi, including the GPU backends (CUDA, AMDGPU, DX12) which build upon this architecture with additional device-specific features. For information about GPU-specific backends, see [Graphics API Backends](#5.2).

## Architecture Overview

The CPU and LLVM Backend consists of several key components organized in a hierarchical structure:

### LLVM Backend Class Hierarchy

```mermaid
classDiagram
    class "KernelCodeGen" {
        +compile_kernel_to_module()
        +compile_task()
        +optimize_module()
    }
    
    class "KernelCodeGenCPU" {
        +compile_task()
        +optimize_module()
    }
    
    class "KernelCodeGenCUDA" {
        +compile_task()
    }
    
    class "KernelCodeGenAMDGPU" {
        +compile_task()
    }
    
    class "KernelCodeGenDX12" {
        +compile_task()
        +compile()
    }
    
    class "TaskCodeGenLLVM" {
        +visit(Stmt*)
        +create_naive_range_for()
        +emit_extra_unary()
        +run_compilation()
    }
    
    class "TaskCodeGenCPU" {
        +create_offload_range_for()
        +create_offload_mesh_for()
        +get_spmd_info()
    }
    
    class "TaskCodeGenCUDA" {
        +create_offload_range_for()
        +emit_extra_unary()
        +get_spmd_info()
    }
    
    KernelCodeGen <|-- KernelCodeGenCPU
    KernelCodeGen <|-- KernelCodeGenCUDA
    KernelCodeGen <|-- KernelCodeGenAMDGPU
    KernelCodeGen <|-- KernelCodeGenDX12
    
    TaskCodeGenLLVM <|-- TaskCodeGenCPU
    TaskCodeGenLLVM <|-- TaskCodeGenCUDA
    
    KernelCodeGenCPU --> TaskCodeGenCPU : creates
    KernelCodeGenCUDA --> TaskCodeGenCUDA : creates
    KernelCodeGenAMDGPU --> "TaskCodeGenAMDGPU" : creates
    KernelCodeGenDX12 --> "TaskCodeGenLLVMDX12" : creates
```

The architecture follows a separation between kernel-level and task-level code generation:

1. **KernelCodeGen** - Base class for kernel-level code generation that manages the overall compilation process
2. **KernelCodeGenCPU/CUDA/AMDGPU/DX12** - Architecture-specific implementations of kernel code generation
3. **TaskCodeGenLLVM** - Base class for task-level code generation using LLVM
4. **TaskCodeGenCPU/CUDA/etc.** - Architecture-specific implementations of task code generation

Sources: [taichi/codegen/codegen.h:37-85](), [taichi/codegen/cpu/codegen_cpu.h:12-32](), [taichi/codegen/llvm/codegen_llvm.h:32-436](), [taichi/codegen/cuda/codegen_cuda.h:10-29](), [taichi/codegen/amdgpu/codegen_amdgpu.h:10-30](), [taichi/codegen/dx12/codegen_dx12.h:13-36]()

## Compilation Pipeline

The LLVM Backend follows a multi-stage compilation pipeline to translate Taichi IR into optimized machine code:

### LLVM Compilation Flow

```mermaid
flowchart TD
    A["Taichi Kernel (IR)"] --> B["Offloaded Tasks"]
    B --> C["LLVM IR Generation\n(TaskCodeGenLLVM)"]
    C --> D["LLVM Module per Task"]
    D --> E["Link Modules\n(Runtime + Tasks)"]
    E --> F["LLVM Optimization Passes"]
    F --> G["Machine Code\nGeneration"]
    G --> H["Executable Kernel"]
```

1. **IR to Tasks**: A Taichi kernel is decomposed into offloaded tasks
2. **Task Compilation**: Each task is compiled independently using the appropriate `TaskCodeGen` subclass
3. **Module Linking**: The compiled tasks are linked with runtime modules 
4. **Optimization**: LLVM optimization passes are applied to the combined module
5. **Machine Code**: The optimized LLVM IR is compiled to native machine code

The compilation process begins in `KernelCodeGen::compile_kernel_to_module()` which coordinates the compilation of all tasks in a kernel:

```cpp
LLVMCompiledKernel KernelCodeGen::compile_kernel_to_module() {
  auto block = dynamic_cast<Block *>(ir);
  auto &worker = get_llvm_program(kernel->program)->compilation_workers;
  TI_ASSERT(block);

  auto &offloads = block->statements;
  std::vector<std::unique_ptr<LLVMCompiledTask>> data(offloads.size());
  for (int i = 0; i < offloads.size(); i++) {
    auto compile_func = [&, i] {
      tlctx_.fetch_this_thread_struct_module();
      auto offload = irpass::analysis::clone(offloads[i].get());
      irpass::re_id(offload.get());

      Block blk;
      blk.insert(std::move(offload));
      auto new_data = this->compile_task(i, compile_config_, nullptr, &blk);
      data[i] = std::make_unique<LLVMCompiledTask>(std::move(new_data));
    };
    worker.enqueue(compile_func);
  }
  worker.flush();

  auto llvm_compiled_kernel = tlctx_.link_compiled_tasks(std::move(data));
  optimize_module(llvm_compiled_kernel.module.get());
  return llvm_compiled_kernel;
}
```

Sources: [taichi/codegen/codegen.cpp:77-102](), [taichi/codegen/cpu/codegen_cpu.cpp:232-253]()

## LLVM IR Generation

At the core of the LLVM backend is the IR generation process handled by `TaskCodeGenLLVM` and its architecture-specific subclasses. These classes implement the visitor pattern to traverse the Taichi IR and translate each statement into corresponding LLVM IR.

### Statement Processing

The IR visitor traverses different types of statements in the Taichi IR and generates appropriate LLVM IR:

```mermaid
flowchart LR
    IR["Taichi IR"] --> Visitor["TaskCodeGenLLVM Visitor"]
    
    Visitor --> AllocaStmt["AllocaStmt\n(Memory Allocation)"]
    Visitor --> BinaryOpStmt["BinaryOpStmt\n(Binary Operations)"]
    Visitor --> UnaryOpStmt["UnaryOpStmt\n(Unary Operations)"]
    Visitor --> LoopStmt["Loop Statements\n(RangeFor, StructFor)"]
    Visitor --> OffloadedStmt["OffloadedStmt\n(Task Offloading)"]
    Visitor --> AtomicStmt["AtomicOpStmt\n(Atomic Operations)"]
    Visitor --> GlobalLoadStmt["GlobalLoadStmt\n(Memory Load)"]
    Visitor --> GlobalStoreStmt["GlobalStoreStmt\n(Memory Store)"]
    
    AllocaStmt --> LLVMIR["LLVM IR"]
    BinaryOpStmt --> LLVMIR
    UnaryOpStmt --> LLVMIR
    LoopStmt --> LLVMIR
    OffloadedStmt --> LLVMIR
    AtomicStmt --> LLVMIR
    GlobalLoadStmt --> LLVMIR
    GlobalStoreStmt --> LLVMIR
```

For example, when processing an `AllocaStmt`, the visitor creates an LLVM `alloca` instruction:

```cpp
void TaskCodeGenLLVM::visit(AllocaStmt *stmt) {
  auto alloca_type = stmt->ret_type.ptr_removed();
  if (alloca_type->is<TensorType>()) {
    auto tensor_type = alloca_type->cast<TensorType>();
    auto type = tlctx->get_data_type(tensor_type);
    if (stmt->is_shared) {
      auto base = new llvm::GlobalVariable(
          *module, type, false, llvm::GlobalValue::ExternalLinkage, nullptr,
          fmt::format("shared_array_{}", stmt->id), nullptr,
          llvm::GlobalVariable::NotThreadLocal, 3 /*addrspace=shared*/);
      base->setAlignment(llvm::MaybeAlign(8));
      auto ptr_type = llvm::PointerType::get(type, 0);
      llvm_val[stmt] = builder->CreatePointerCast(base, ptr_type);
    } else {
      llvm_val[stmt] = create_entry_block_alloca(type);
    }
  } else {
    llvm_val[stmt] = create_entry_block_alloca(alloca_type);
    // initialize as zero if element is not a pointer
    if (!alloca_type->is<PointerType>())
      builder->CreateStore(tlctx->get_constant(alloca_type, 0), llvm_val[stmt]);
  }
}
```

For a `BinaryOpStmt`, it generates the appropriate LLVM binary operation based on the operand types:

```cpp
void TaskCodeGenLLVM::visit(BinaryOpStmt *stmt) {
  auto op = stmt->op_type;
  auto ret_type = stmt->ret_type;

  if (op == BinaryOpType::add) {
    if (is_real(stmt->ret_type.get_element_type())) {
      llvm_val[stmt] =
          builder->CreateFAdd(llvm_val[stmt->lhs], llvm_val[stmt->rhs]);
    } else {
      llvm_val[stmt] =
          builder->CreateAdd(llvm_val[stmt->lhs], llvm_val[stmt->rhs]);
    }
  }
  // ... other operations
}
```

Sources: [taichi/codegen/llvm/codegen_llvm.cpp:127-149](), [taichi/codegen/llvm/codegen_llvm.cpp:569-867](), [taichi/codegen/llvm/codegen_llvm.cpp:362-542]()

### Function Creation

The LLVM backend creates LLVM functions for various components of a Taichi program:

1. **Task Functions**: Created for each offloaded task
2. **Kernel Functions**: Created as wrappers around task functions
3. **Auxiliary Functions**: Created for prologues, epilogues, etc.

The `FunctionCreationGuard` class manages the creation and finalization of LLVM functions:

```mermaid
flowchart TD
    A["FunctionCreationGuard Constructor"] --> B["Create Function Type"]
    B --> C["Create LLVM Function"]
    C --> D["Set up Basic Blocks\n(allocs, entry, final)"]
    D --> E["Set Builder Insert Point"]
    
    F["FunctionCreationGuard Destructor"] --> G["Create Branch to Final Block"]
    G --> H["Create Return Void"]
    H --> I["Restore Original Function Context"]
    I --> J["Verify Function"]
```

The implementation in `FunctionCreationGuard` handles the setup and teardown of function creation:

```cpp
FunctionCreationGuard::FunctionCreationGuard(
    TaskCodeGenLLVM *mb,
    std::vector<llvm::Type *> arguments,
    const std::string &func_name)
    : mb(mb) {
  // Create the loop body function
  auto body_function_type = llvm::FunctionType::get(
      llvm::Type::getVoidTy(*mb->llvm_context), arguments, false);

  body = llvm::Function::Create(body_function_type,
                              llvm::Function::InternalLinkage, func_name,
                              mb->module.get());
  old_func = mb->func;
  // emit into loop body function
  mb->func = body;

  allocas = llvm::BasicBlock::Create(*mb->llvm_context, "allocs", body);
  old_entry = mb->entry_block;
  mb->entry_block = allocas;

  final = llvm::BasicBlock::Create(*mb->llvm_context, "final", body);
  old_final = mb->final_block;
  mb->final_block = final;

  entry = llvm::BasicBlock::Create(*mb->llvm_context, "entry", mb->func);

  ip = mb->builder->saveIP();
  mb->builder->SetInsertPoint(entry);

  auto body_bb =
      llvm::BasicBlock::Create(*mb->llvm_context, "function_body", mb->func);
  mb->builder->CreateBr(body_bb);
  mb->builder->SetInsertPoint(body_bb);
}
```

Sources: [taichi/codegen/llvm/codegen_llvm.cpp:24-76]()

## Backend-Specific Features

The LLVM backend includes features specific to different architectures. Here we focus on the CPU implementation, while other backends (CUDA, AMDGPU, DX12) extend this with their own specializations.

### Parallel Range For Implementation

Each backend implements the `create_offload_range_for` method to parallelize range-based loops according to the target architecture:

#### CPU Implementation

```cpp
void TaskCodeGenCPU::create_offload_range_for(OffloadedStmt *stmt) {
  int step = 1;

  // In parallel for-loops reversing the order doesn't make sense.
  // However, we may need to support serial offloaded range for's in the
  // future, so it still makes sense to reverse the order here.
  if (stmt->reversed) {
    step = -1;
  }

  auto *tls_prologue = create_xlogue(stmt->tls_prologue);

  // The loop body
  llvm::Function *body;
  {
    auto guard = get_function_creation_guard(
        {llvm::PointerType::get(get_runtime_type("RuntimeContext"), 0),
         llvm::Type::getInt8PtrTy(*llvm_context),
         tlctx->get_data_type<int>()});

    auto loop_var = create_entry_block_alloca(PrimitiveType::i32);
    loop_vars_llvm[stmt].push_back(loop_var);
    builder->CreateStore(get_arg(2), loop_var);
    stmt->body->accept(this);

    body = guard.body;
  }

  llvm::Value *epilogue = create_xlogue(stmt->tls_epilogue);

  auto [begin, end] = get_range_for_bounds(stmt);

  call("cpu_parallel_range_for", get_arg(0),
       tlctx->get_constant(stmt->num_cpu_threads), begin, end,
       tlctx->get_constant(step), tlctx->get_constant(stmt->block_dim),
       tls_prologue, body, epilogue, tlctx->get_constant(stmt->tls_size));
}
```

#### CUDA Implementation

```cpp
void TaskCodeGenCUDA::create_offload_range_for(OffloadedStmt *stmt) {
  auto tls_prologue = create_xlogue(stmt->tls_prologue);

  llvm::Function *body;
  {
    auto guard = get_function_creation_guard(
        {llvm::PointerType::get(get_runtime_type("RuntimeContext"), 0),
         get_tls_buffer_type(), tlctx->get_data_type<int>()});

    auto loop_var = create_entry_block_alloca(PrimitiveType::i32);
    loop_vars_llvm[stmt].push_back(loop_var);
    builder->CreateStore(get_arg(2), loop_var);
    stmt->body->accept(this);

    body = guard.body;
  }

  auto epilogue = create_xlogue(stmt->tls_epilogue);

  auto [begin, end] = get_range_for_bounds(stmt);
  call("gpu_parallel_range_for", get_arg(0), begin, end, tls_prologue, body,
       epilogue, tlctx->get_constant(stmt->tls_size));
}
```

These implementations show how the same high-level construct (a range-based for loop) is implemented differently on CPU and GPU architectures.

Sources: [taichi/codegen/cpu/codegen_cpu.cpp:39-75](), [taichi/codegen/cuda/codegen_cuda.cpp:473-495]()

### Thread Synchronization and SPMD Model

Each backend implements the SPMD (Single Program, Multiple Data) model differently based on the target architecture's threading capabilities:

```mermaid
flowchart LR
    A["get_spmd_info()"] --> B{"Backend Type"}
    B -->|"CPU"| C["thread_idx = 0\nblock_dim = 1"]
    B -->|"CUDA"| D["thread_idx = nvvm_read_ptx_sreg_tid_x\nblock_dim = nvvm_read_ptx_sreg_ntid_x"]
    B -->|"DX12"| E["thread_idx = dx_thread_id_in_group\nblock_dim = 64"]
    C --> F["Return SPMD Info"]
    D --> F
    E --> F
```

#### CPU Implementation

```cpp
std::tuple<llvm::Value *, llvm::Value *> TaskCodeGenCPU::get_spmd_info() {
  auto thread_idx = tlctx->get_constant(0);
  auto block_dim = tlctx->get_constant(1);
  return std::make_tuple(thread_idx, block_dim);
}
```

#### CUDA Implementation

```cpp
std::tuple<llvm::Value *, llvm::Value *> TaskCodeGenCUDA::get_spmd_info() {
  auto thread_idx =
      builder->CreateIntrinsic(Intrinsic::nvvm_read_ptx_sreg_tid_x, {}, {});
  auto block_dim = builder->CreateIntrinsic(
      Intrinsic::nvvm_read_ptx_sreg_ntid_x, {}, {});
  return std::make_tuple(thread_idx, block_dim);
}
```

These implementations show how the CPU backend doesn't use GPU-style thread blocks, while the CUDA backend leverages NVIDIA's thread hierarchy.

Sources: [taichi/codegen/cpu/codegen_cpu.cpp:215-219](), [taichi/codegen/cuda/codegen_cuda.cpp:769-774](), [taichi/codegen/dx12/codegen_dx12.cpp:200-204]()

## Optimization

The LLVM backend applies several optimization passes to generate efficient code. The CPU backend's `optimize_module` method in `KernelCodeGenCPU` provides a comprehensive example of these optimizations:

### CPU Optimization Pipeline

```mermaid
flowchart TD
    Module["LLVM Module"] --> TargetConfig["Target Machine Configuration"]
    TargetConfig --> FunctionPasses["Function Optimization Passes"]
    TargetConfig --> ModulePasses["Module Optimization Passes"]
    
    FunctionPasses --> OptFunction["Per-Function Optimizations"]
    ModulePasses --> SpecialPasses["Special Optimization Passes"]
    
    SpecialPasses --> LoopReduce["Loop Strength Reduction"]
    SpecialPasses --> IndVars["Induction Variable Simplification"]
    SpecialPasses --> GEPOpt["Separate Const Offset from GEP"]
    SpecialPasses --> CSE["Early Common Subexpression Elimination"]
    
    OptFunction --> OptimizedModule["Optimized LLVM Module"]
    LoopReduce --> OptimizedModule
    IndVars --> OptimizedModule
    GEPOpt --> OptimizedModule
    CSE --> OptimizedModule
```

The CPU backend's optimization process includes:

```cpp
void KernelCodeGenCPU::optimize_module(llvm::Module *module) {
  // ... target machine setup ...

  llvm::legacy::FunctionPassManager function_pass_manager(module);
  llvm::legacy::PassManager module_pass_manager;

  // ... target info setup ...

  llvm::PassManagerBuilder b;
  b.OptLevel = 3;  // Aggressive optimization
  b.Inliner = llvm::createFunctionInliningPass(b.OptLevel, 0, false);
  b.LoopVectorize = true;
  b.SLPVectorize = true;

  target_machine->adjustPassManager(b);

  b.populateFunctionPassManager(function_pass_manager);
  b.populateModulePassManager(module_pass_manager);

  // Run function passes
  function_pass_manager.doInitialization();
  for (llvm::Module::iterator i = module->begin(); i != module->end(); i++)
    function_pass_manager.run(*i);
  function_pass_manager.doFinalization();

  // Special optimization passes for GetElementPointer
  module_pass_manager.add(llvm::createLoopStrengthReducePass());
  module_pass_manager.add(llvm::createIndVarSimplifyPass());
  module_pass_manager.add(llvm::createSeparateConstOffsetFromGEPPass(false));
  module_pass_manager.add(llvm::createEarlyCSEPass(true));

  // Run module passes
  module_pass_manager.run(*module);
}
```

Key optimization passes include:
- Function inlining
- Loop vectorization
- SLP vectorization
- Loop strength reduction
- GetElementPointer optimizations
- Early CSE (Common Subexpression Elimination)

The optimization level is set to aggressive (O3) to maximize performance.

Sources: [taichi/codegen/cpu/codegen_cpu.cpp:243-351]()

## LLVM Type System and Utilities

The LLVM backend includes utilities for handling LLVM types and operations:

### Type Handling and Compatibility

The backend includes utilities for managing LLVM types, particularly for ensuring type compatibility when linking modules:

```mermaid
flowchart TD
    A["is_same_type(Type *a, Type *b)"] --> B{"a == b?"}
    B -->|"Yes"| C["Return true"]
    B -->|"No"| D{"Both pointer types?"}
    D -->|"No"| E["Return false"]
    D -->|"Yes"| F["Check element types"]
    F --> G{"Both function types?"}
    G -->|"No"| H["Check type names"]
    G -->|"Yes"| I["Check return and param types"]
    I --> H
    H --> J{"Names match exactly?"}
    J -->|"Yes"| C
    J -->|"No"| K{"One name is prefix\nof other with '.' suffix?"}
    K -->|"Yes"| C
    K -->|"No"| L["Return false"]
```

The implementation handles various type compatibility scenarios:

```cpp
bool is_same_type(llvm::Type *a, llvm::Type *b) {
  if (a == b) {
    return true;
  }
  if (a->isPointerTy() != b->isPointerTy()) {
    return false;
  }
  if (a->isPointerTy()) {
    return is_same_type(a->getPointerElementType(), b->getPointerElementType());
  }
  if (a->isFunctionTy() != b->isFunctionTy()) {
    return false;
  }
  if (a->isFunctionTy()) {
    auto req_func = llvm::cast<llvm::FunctionType>(a);
    auto prov_func = llvm::cast<llvm::FunctionType>(b);
    if (!is_same_type(req_func->getReturnType(), prov_func->getReturnType())) {
      return false;
    }
    if (req_func->getNumParams() != prov_func->getNumParams()) {
      return false;
    }
    for (int j = 0; j < req_func->getNumParams(); j++) {
      if (!is_same_type(req_func->getParamType(j),
                        prov_func->getParamType(j))) {
        return false;
      }
    }
    return true;
  }

  // Check for renamed types (e.g., "Type" vs "Type.0")
  auto a_name = type_name(a);
  auto b_name = type_name(b);
  // ... (name comparison logic)
}
```

This is essential for handling types across module boundaries, especially when types get renamed during module linking.

Sources: [taichi/codegen/llvm/llvm_codegen_utils.cpp:24-101](), [tests/cpp/llvm/is_same_type_test.cpp:6-34]()

### Runtime Integration

The LLVM backend integrates with Taichi's runtime system through a set of utility functions and classes:

#### Runtime Access Functions

```cpp
llvm::Value *TaskCodeGenLLVM::get_runtime() {
  // Get the LLVM runtime context
  return call("Context_get_runtime", get_context());
}

llvm::Value *TaskCodeGenLLVM::get_context() {
  // Get the first argument of the current function
  return func->arg_begin();
}
```

#### RuntimeObject Class

The `RuntimeObject` class provides a convenient interface for interacting with runtime objects:

```cpp
class RuntimeObject {
public:
  std::string cls_name;
  llvm::Value *ptr{nullptr};
  LLVMModuleBuilder *mb{nullptr};
  llvm::Type *type{nullptr};
  llvm::IRBuilder<> *builder{nullptr};

  RuntimeObject(const std::string &cls_name,
                LLVMModuleBuilder *mb,
                llvm::IRBuilder<> *builder,
                llvm::Value *init = nullptr)
      : cls_name(cls_name), mb(mb), builder(builder) {
    type = mb->get_runtime_type(cls_name);
    if (init == nullptr) {
      ptr = mb->create_entry_block_alloca(type);
    } else {
      ptr = builder->CreateBitCast(init, llvm::PointerType::get(type, 0));
    }
  }

  // Methods to get/set fields and call methods
  llvm::Value *get(const std::string &field) {
    return call(fmt::format("get_{}", field));
  }

  void set(const std::string &field, llvm::Value *val) {
    call(fmt::format("set_{}", field), val);
  }

  template <typename... Args>
  llvm::Value *call(const std::string &func_name, Args &&...args) {
    auto func = get_func(func_name);
    auto arglist = std::vector<llvm::Value *>({ptr, args...});
    check_func_call_signature(func->getFunctionType(), func->getName(), arglist,
                              builder);
    return builder->CreateCall(func, std::move(arglist));
  }
  // ...
};
```

These utilities allow generated code to access Taichi's runtime system for memory allocation, synchronization, and other operations.

Sources: [taichi/codegen/llvm/codegen_llvm.cpp:100-120](), [taichi/codegen/llvm/llvm_codegen_utils.h:167-220]()

## Code Generation Patterns

The LLVM backend implements specific code generation patterns for various Taichi constructs. The base implementation in `TaskCodeGenLLVM` handles common patterns, while architecture-specific subclasses override or extend these patterns as needed.

### Struct For to Range For Conversion

One important optimization is the conversion of dense struct-for loops to more efficient range-for loops:

```mermaid
flowchart TD
    A["OffloadedStmt\n(struct_for)"] --> B{"Is SNode path\nall dense?"}
    B -->|"No"| C["Keep as struct_for"]
    B -->|"Yes"| D["Convert to range_for"]
    D --> E["Calculate total elements"]
    E --> F["Set begin=0, end=total_n"]
    F --> G["Create loop index mapping"]
    G --> H["Replace loop indices\nin body"]
    H --> I["Change task_type\nto range_for"]
```

This transformation is implemented in `irpass::demote_dense_struct_fors`:

```cpp
void convert_to_range_for(OffloadedStmt *offloaded) {
  TI_ASSERT(offloaded->task_type == TaskType::struct_for);

  std::vector<SNode *> snodes;
  auto *snode = offloaded->snode;
  int64 total_n = 1;
  std::array<int, taichi_max_num_indices> total_shape;
  total_shape.fill(1);
  while (snode->type != SNodeType::root) {
    snodes.push_back(snode);
    for (int j = 0; j < taichi_max_num_indices; j++) {
      total_shape[j] *= snode->extractors[j].shape;
    }
    total_n *= snode->num_cells_per_container;
    snode = snode->parent;
  }
  
  // Set range_for bounds
  offloaded->const_begin = true;
  offloaded->const_end = true;
  offloaded->begin_value = 0;
  offloaded->end_value = total_n;
  
  // ... (index mapping logic)
  
  offloaded->task_type = TaskType::range_for;
}
```

This optimization significantly improves performance for dense data structures by avoiding the overhead of struct-for traversal.

### Backend-Specific Operation Implementations

Different backends implement operations differently based on the target architecture:

#### CPU vs CUDA Unary Operations

```cpp
// CPU implementation
void TaskCodeGenLLVM::emit_extra_unary(UnaryOpStmt *stmt) {
  // ... 
  UNARY_STD(abs)
  UNARY_STD(exp)
  UNARY_STD(log)
  // ...
}

// CUDA implementation
void TaskCodeGenCUDA::emit_extra_unary(UnaryOpStmt *stmt) {
  // ...
  if (op == UnaryOpType::abs) {
    if (input_taichi_type->is_primitive(PrimitiveTypeID::f32)) {
      llvm_val[stmt] = call("__nv_fabsf", input);
    } else if (input_taichi_type->is_primitive(PrimitiveTypeID::f64)) {
      llvm_val[stmt] = call("__nv_fabs", input);
    }
    // ...
  }
  // ...
}
```

The CPU implementation uses standard library functions, while the CUDA implementation uses NVIDIA's libdevice functions.

Sources: [taichi/transforms/demote_dense_struct_fors.cpp:13-118](), [taichi/codegen/llvm/codegen_llvm.cpp:362-542](), [taichi/codegen/cuda/codegen_cuda.cpp:211-354](), [tests/python/test_struct_for.py:5-314]()

## Conclusion

The CPU/LLVM Backend provides a robust foundation for executing Taichi programs on CPU architectures. It translates Taichi IR into optimized machine code through LLVM, applying CPU-specific optimizations and execution patterns. As the base for all LLVM-based backends in Taichi, it defines the core code generation patterns that other backends extend with device-specific features. This backend enables efficient execution of Taichi programs across a wide range of CPU architectures while maintaining the high-level programming model that Taichi provides.

---

# Page: Graphics API Backends

# Graphics API Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [taichi/codegen/spirv/kernel_utils.cpp](taichi/codegen/spirv/kernel_utils.cpp)
- [taichi/codegen/spirv/kernel_utils.h](taichi/codegen/spirv/kernel_utils.h)
- [taichi/codegen/spirv/spirv_codegen.cpp](taichi/codegen/spirv/spirv_codegen.cpp)
- [taichi/codegen/spirv/spirv_ir_builder.cpp](taichi/codegen/spirv/spirv_ir_builder.cpp)
- [taichi/codegen/spirv/spirv_ir_builder.h](taichi/codegen/spirv/spirv_ir_builder.h)
- [taichi/program/callable.cpp](taichi/program/callable.cpp)
- [taichi/program/callable.h](taichi/program/callable.h)
- [taichi/program/launch_context_builder.cpp](taichi/program/launch_context_builder.cpp)
- [taichi/program/launch_context_builder.h](taichi/program/launch_context_builder.h)
- [taichi/runtime/gfx/runtime.cpp](taichi/runtime/gfx/runtime.cpp)
- [taichi/runtime/gfx/runtime.h](taichi/runtime/gfx/runtime.h)

</details>



This page documents the graphics API backends in Taichi and how they are implemented. This covers the SPIRV-based code generation and runtime systems for Vulkan, Metal, OpenGL, and DirectX backends. For information about the CPU/LLVM backend, see [CPU/LLVM Backend](#5.1).

## Overview of Graphics API Backends

Taichi supports multiple graphics API backends that enable the same Taichi code to run efficiently on various GPU architectures. These backends use SPIRV as an intermediate representation and are distinct from the LLVM-based backends (CPU, CUDA, AMDGPU). Each graphics backend consists of a code generator that translates Taichi IR to SPIRV code and a runtime system that manages memory allocation, kernel execution, and synchronization between the host and device.

```mermaid
flowchart TB
    subgraph "Taichi Program"
        TaichiCode["Taichi Python Code"]
        TaichiIR["Taichi IR"]
    end
    
    subgraph "Graphics API Backend Systems"
        SPIRVCodeGen["SPIRV Code Generation"]
        GfxRuntime["Graphics Runtime System"]
    end
    
    subgraph "Target Hardware"
        Vulkan["Vulkan"]
        Metal["Metal (Apple)"]
        OpenGL["OpenGL"]
        DirectX["DirectX"]
    end
    
    TaichiCode --> TaichiIR
    TaichiIR --> SPIRVCodeGen
    SPIRVCodeGen --> Vulkan
    SPIRVCodeGen --> Metal
    SPIRVCodeGen --> OpenGL
    SPIRVCodeGen --> DirectX
    
    GfxRuntime --> Vulkan
    GfxRuntime --> Metal
    GfxRuntime --> OpenGL
    GfxRuntime --> DirectX
```

Sources: `taichi/codegen/spirv/spirv_codegen.cpp`, `taichi/codegen/spirv/spirv_ir_builder.cpp`, `taichi/runtime/gfx/runtime.cpp`

## Graphics API Backend Architecture

The graphics API backends share a common architecture with backend-specific implementations:

```mermaid
flowchart TD
    subgraph "Graphics API Backend Architecture"
        direction TB
        
        subgraph "SPIRV Code Generation"
            TaskCodegen["TaskCodegen"]
            IRBuilder["SPIRV IRBuilder"]
            KernelUtils["Kernel Utilities"]
        end
        
        subgraph "GFX Runtime System"
            CompiledKernel["CompiledTaichiKernel"]
            ContextBlitter["HostDeviceContextBlitter"]
            BufferManagement["Buffer Management"]
        end
        
        subgraph "Device Capability Management"
            CapConfig["DeviceCapabilityConfig"]
            FeatureDetection["Feature Detection"]
        end
        
        TaskCodegen --> IRBuilder
        KernelUtils --> TaskCodegen
        
        TaskCodegen --> CompiledKernel
        CompiledKernel --> ContextBlitter
        BufferManagement --> CompiledKernel
        
        CapConfig --> IRBuilder
        FeatureDetection --> CapConfig
    end
```

Sources: `taichi/runtime/gfx/runtime.cpp`, `taichi/codegen/spirv/spirv_codegen.cpp`, `taichi/codegen/spirv/spirv_ir_builder.cpp`

### Buffer Types and Management

Graphics API backends in Taichi manage various types of buffers for different purposes:

| Buffer Type    | Description                                     | Use Case                                   |
|----------------|-------------------------------------------------|--------------------------------------------|
| Root           | Stores SNode trees data                         | Main field data storage                    |
| GlobalTmps     | Temporary storage for computations              | Intermediate computation results           |
| Args           | Kernel input arguments                          | Pass data from host to device              |
| Rets           | Kernel return values                            | Return data from device to host            |
| ListGen        | Used for list generation                        | For sparse computation                     |
| ExtArr         | External arrays (e.g., NumPy arrays)            | Interface with external data               |
| ArgPack        | Packed arguments                                | Group multiple arguments together          |

These buffer types are defined in the `TaskAttributes::BufferType` enum in `kernel_utils.h` and are used throughout the graphics backend implementation to manage different types of memory.

Sources: `taichi/codegen/spirv/kernel_utils.h:23-31`, `taichi/runtime/gfx/runtime.h:21-24`

## SPIRV Code Generation

SPIRV is the key intermediate representation used by all graphics API backends (Vulkan, Metal, OpenGL, and DirectX). The SPIRV code generation system consists of:

```mermaid
flowchart TD
    subgraph "SPIRV Code Generation System"
        SPIRVCodegen["SPIRVCodegen"]
        TaskCodegen["TaskCodegen"]
        IRBuilder["IRBuilder"]
        KernelUtils["KernelContextAttributes"]
        
        TaichiIR["Taichi IR"] --> SPIRVCodegen
        SPIRVCodegen --> TaskCodegen
        TaskCodegen --> IRBuilder
        KernelUtils --> TaskCodegen
        
        IRBuilder --> SPIRVBinary["SPIRV Binary"]
        
        subgraph "Device Capabilities"
            FloatCaps["spirv_has_float16/64"]
            IntCaps["spirv_has_int8/16/64"]
            AtomicCaps["spirv_has_atomic_float_*"]
            PhysicalStorageCaps["spirv_has_physical_storage_buffer"]
            NonSemanticCaps["spirv_has_non_semantic_info"]
        end
        
        DeviceCaps["DeviceCapabilityConfig"] --> IRBuilder
        FloatCaps --> DeviceCaps
        IntCaps --> DeviceCaps
        AtomicCaps --> DeviceCaps
        PhysicalStorageCaps --> DeviceCaps
        NonSemanticCaps --> DeviceCaps
    end
```

The SPIRV code generation adapts to different device capabilities through the `DeviceCapabilityConfig` which defines supported features like:

- Float types (16-bit, 32-bit, 64-bit)
- Integer types (8-bit, 16-bit, 32-bit, 64-bit)
- Atomic operations (float add, float min/max)
- Physical storage buffer support
- Debug printf support via non-semantic info

The `IRBuilder` class in `spirv_ir_builder.cpp` initializes the SPIRV module with the appropriate capabilities and extensions based on the device capabilities.

Sources: `taichi/codegen/spirv/spirv_codegen.cpp:22-156`, `taichi/codegen/spirv/spirv_ir_builder.cpp:11-129`, `taichi/codegen/spirv/spirv_ir_builder.h:222-590`

### SPIRV Code Generation Process

The SPIRV code generation process translates Taichi IR statements to SPIRV instructions through the following steps:

1. **Initialization**: The `IRBuilder` initializes the SPIRV header with required capabilities and extensions based on the device capabilities.
   ```cpp
   void IRBuilder::init_header() {
     // Add capabilities based on device support
     if (caps_->get(cap::spirv_has_float16)) {
       ib_.begin(spv::OpCapability).add(spv::CapabilityFloat16).commit(&header_);
     }
     // Add extensions
     ib_.begin(spv::OpExtension)
         .add("SPV_KHR_storage_buffer_storage_class")
         .commit(&header_);
     // Initialize memory model
     ib_.begin(spv::OpMemoryModel)
         .add_seq(spv::AddressingModelLogical, spv::MemoryModelGLSL450)
         .commit(&entry_);
   }
   ```

2. **Type Declaration**: The system declares primitive types, pointer types, and struct types needed for the kernel.
   ```cpp
   void IRBuilder::init_pre_defs() {
     t_bool_ = declare_primitive_type(get_data_type<bool>());
     t_int32_ = declare_primitive_type(get_data_type<int32>());
     t_uint32_ = declare_primitive_type(get_data_type<uint32>());
     t_fp32_ = declare_primitive_type(get_data_type<float32>());
     // Declare void and function types
     t_void_.id = id_counter_++;
     ib_.begin(spv::OpTypeVoid).add(t_void_).commit(&global_);
     t_void_func_.id = id_counter_++;
     ib_.begin(spv::OpTypeFunction)
         .add_seq(t_void_func_, t_void_)
         .commit(&global_);
   }
   ```

3. **IR Translation**: The `TaskCodegen` class visits each Taichi IR statement and translates it to SPIRV instructions:
   - `AllocaStmt` → `OpVariable` for local variables
   - `GlobalLoadStmt`/`GlobalStoreStmt` → Memory access operations
   - `BinaryOpStmt` → Arithmetic operations
   - `IfStmt`/`WhileStmt` → Control flow
   - `AtomicStmt` → Atomic operations

4. **Buffer Binding**: The system sets up buffer bindings for root buffers, arguments, return values, and temporary storage.

5. **Finalization**: The `IRBuilder::finalize()` method assembles all sections of the SPIRV module and produces the final binary.

The `TaskCodegen` class in `spirv_codegen.cpp` contains visitor methods for different Taichi IR statements, converting them to SPIRV instructions through the `IRBuilder`.

Sources: `taichi/codegen/spirv/spirv_codegen.cpp:70-156`, `taichi/codegen/spirv/spirv_ir_builder.cpp:11-129`, `taichi/codegen/spirv/spirv_ir_builder.cpp:149-147`

## GFX Runtime System

The GFX Runtime manages the execution of Taichi kernels on graphics API backends:

```mermaid
flowchart TD
    subgraph "GFX Runtime System"
        CompiledKernel["CompiledTaichiKernel"]
        GfxRuntime["GfxRuntime"]
        ContextBlitter["HostDeviceContextBlitter"]
        
        subgraph "Memory Management"
            RootBuffers["root_buffers_"]
            GlobalTmpsBuffer["global_tmps_buffer_"]
            ListgenBuffer["listgen_buffer_"]
            ContextBuffers["ctx_buffers_"]
        end
        
        subgraph "Execution"
            TaskAttributes["TaskAttributes"]
            PipelineExec["Pipeline Execution"]
            CommandList["current_cmdlist_"]
        end
        
        CompiledKernel --> TaskAttributes
        GfxRuntime --> CompiledKernel
        GfxRuntime --> ContextBlitter
        GfxRuntime --> RootBuffers
        GfxRuntime --> GlobalTmpsBuffer
        GfxRuntime --> ListgenBuffer
        GfxRuntime --> ContextBuffers
        GfxRuntime --> CommandList
        
        ContextBlitter --> HostToDevice["host_to_device()"]
        ContextBlitter --> DeviceToHost["device_to_host()"]
        
        TaskAttributes --> PipelineExec
        PipelineExec --> CommandList
    end
```

The `GfxRuntime` class in `runtime.cpp` handles:

- **Kernel Registration**: The `register_taichi_kernel` method registers a compiled Taichi kernel with the runtime system.
- **Buffer Management**: The runtime manages several types of buffers:
  - `root_buffers_`: Store SNode tree data
  - `global_tmps_buffer_`: Temporary storage for computations (1MB by default)
  - `listgen_buffer_`: Used for sparse data structures (32MB by default)
  - `ctx_buffers_`: Store kernel arguments and return values
- **Kernel Execution**: The `launch_kernel` method executes a kernel by:
  1. Allocating buffers for arguments and return values
  2. Setting up buffer bindings
  3. Transferring data from host to device
  4. Executing the kernel pipelines
  5. Transferring results back to host
- **Synchronization**: The `synchronize` and `flush` methods ensure all pending operations are completed.

The `HostDeviceContextBlitter` class handles data transfer between host and device memory, including arguments, return values, and external arrays.

Sources: `taichi/runtime/gfx/runtime.cpp:277-594`, `taichi/runtime/gfx/runtime.h:78-173`

### Kernel Launch Process

When a Taichi kernel is launched on a graphics API backend, the following process occurs:

1. **Kernel Registration**: The kernel is registered with the runtime system through `GfxRuntime::register_taichi_kernel`, which creates a `CompiledTaichiKernel` object containing:
   - Kernel attributes (`TaichiKernelAttributes`)
   - Task attributes for each offloaded task
   - SPIRV binaries for each task
   - References to buffers (root, global temps, listgen)

2. **Launch Context Building**: A `LaunchContextBuilder` is created to manage kernel arguments and return values:
   ```cpp
   LaunchContextBuilder ctx(kernel);
   ctx.set_arg_float({0}, 1.0f);
   ctx.set_arg_ndarray({1}, my_ndarray);
   ```

3. **Memory Allocation**: When `GfxRuntime::launch_kernel` is called, it allocates device memory for:
   - Arguments buffer (`args_buffer`)
   - Return values buffer (`ret_buffer`)
   - External arrays if needed

4. **Host-to-Device Transfer**: The `HostDeviceContextBlitter::host_to_device` method transfers arguments from host to device:
   ```cpp
   void host_to_device(const std::unordered_map<std::vector<int>, DeviceAllocation>& ext_arrays,
                      const std::unordered_map<std::vector<int>, size_t>& ext_arr_size,
                      const std::unordered_map<std::vector<int>, const ArgPack*>& argpacks) {
     // Map device memory
     void* device_base{nullptr};
     device_->map(*device_args_buffer_, &device_base);
     
     // Copy argument data
     std::memcpy(device_base, host_ctx_.get_context().arg_buffer, ctx_attribs_->args_bytes());
     
     // Unmap device memory
     device_->unmap(*device_args_buffer_);
   }
   ```

5. **Kernel Execution**: The kernel is executed through a series of pipeline dispatches:
   ```cpp
   for (int i = 0; i < task_attribs.size(); ++i) {
     const auto& attribs = task_attribs[i];
     auto vp = ti_kernel->get_pipeline(i);
     
     // Bind resources
     current_cmdlist_->bind_pipeline(vp);
     current_cmdlist_->bind_shader_resources(bindings.get());
     
     // Dispatch compute shader
     current_cmdlist_->dispatch(group_x);
   }
   ```

6. **Device-to-Host Transfer**: After execution, the `HostDeviceContextBlitter::device_to_host` method transfers results back to the host:
   ```cpp
   bool device_to_host(CommandList* cmdlist,
                      const std::unordered_map<std::vector<int>, DeviceAllocation>& ext_arrays,
                      const std::unordered_map<std::vector<int>, size_t>& ext_arr_size) {
     // Submit commands and wait if needed
     device_->get_compute_stream()->submit_synced(cmdlist);
     
     // Map device memory
     void* device_base{nullptr};
     device_->map(*device_ret_buffer_, &device_base);
     
     // Copy result data
     void* ctx_result_buffer = host_ctx_.get_context().result_buffer;
     std::memcpy(ctx_result_buffer, device_base, ctx_attribs_->rets_bytes());
     
     // Unmap device memory
     device_->unmap(*device_ret_buffer_);
     
     return true;
   }
   ```

This process ensures efficient execution of Taichi kernels on graphics API backends while managing data transfer between host and device memory.

Sources: `taichi/runtime/gfx/runtime.cpp:353-594`, `taichi/program/launch_context_builder.cpp:20-405`

## Device Capabilities and Feature Detection

Graphics API backends need to adapt to different hardware capabilities. The `DeviceCapabilityConfig` class provides a unified way to query and configure device capabilities:

```mermaid
flowchart TD
    subgraph "Device Capability System"
        DeviceCapabilityConfig["DeviceCapabilityConfig"]
        
        subgraph "SPIRV Capabilities"
            SPIRVVersion["spirv_version"]
            FloatTypes["spirv_has_float16/64"]
            IntTypes["spirv_has_int8/16/64"]
            AtomicOps["spirv_has_atomic_float_*"]
            PhysicalStorage["spirv_has_physical_storage_buffer"]
            VariablePtr["spirv_has_variable_ptr"]
            NonSemanticInfo["spirv_has_non_semantic_info"]
        end
        
        subgraph "Graphics API Features"
            ComputeShaders["compute_shader"]
            SubgroupOps["subgroup_*"]
            ImageFormats["image_format_*"]
            RWTextures["rw_texture_*"]
        end
        
        SPIRVVersion --> DeviceCapabilityConfig
        FloatTypes --> DeviceCapabilityConfig
        IntTypes --> DeviceCapabilityConfig
        AtomicOps --> DeviceCapabilityConfig
        PhysicalStorage --> DeviceCapabilityConfig
        VariablePtr --> DeviceCapabilityConfig
        NonSemanticInfo --> DeviceCapabilityConfig
        
        ComputeShaders --> DeviceCapabilityConfig
        SubgroupOps --> DeviceCapabilityConfig
        ImageFormats --> DeviceCapabilityConfig
        RWTextures --> DeviceCapabilityConfig
        
        DeviceCapabilityConfig --> IRBuilder["IRBuilder"]
        DeviceCapabilityConfig --> TaskCodegen["TaskCodegen"]
    end
```

The `IRBuilder` class in `spirv_ir_builder.cpp` uses these capabilities to:

1. **Initialize SPIRV Header**: Add appropriate capabilities and extensions
   ```cpp
   void IRBuilder::init_header() {
     // Add capabilities based on device support
     if (caps_->get(cap::spirv_has_float16)) {
       ib_.begin(spv::OpCapability).add(spv::CapabilityFloat16).commit(&header_);
     }
     if (caps_->get(cap::spirv_has_int8)) {
       ib_.begin(spv::OpCapability).add(spv::CapabilityInt8).commit(&header_);
     }
     // Add extensions
     if (caps_->get(cap::spirv_has_physical_storage_buffer)) {
       ib_.begin(spv::OpExtension)
           .add("SPV_KHR_physical_storage_buffer")
           .commit(&header_);
     }
   }
   ```

2. **Declare Types**: Only declare types supported by the device
   ```cpp
   SType IRBuilder::get_primitive_type(const DataType &dt) const {
     if (dt->is_primitive(PrimitiveTypeID::f16)) {
       if (!caps_->get(cap::spirv_has_float16))
         TI_ERROR("Type {} not supported.", dt->to_string());
       return t_fp16_;
     }
   }
   ```

3. **Generate Code**: Use alternative code paths based on capabilities
   ```cpp
   if (caps_->get(cap::spirv_has_physical_storage_buffer)) {
     // Use physical storage buffer addressing
     spirv::Value addr_ptr = ir_->make_access_chain(
         ir_->get_pointer_type(ir_->u64_type(), spv::StorageClassUniform),
         get_buffer_value(BufferType::Args, PrimitiveType::i32), indices);
   } else {
     // Use logical addressing
     ir_->register_value(stmt->raw_name(), linear_offset);
   }
   ```

This capability-based approach allows Taichi to generate optimal code for each target platform while maintaining a unified codebase.

Sources: `taichi/codegen/spirv/spirv_ir_builder.cpp:11-129`, `taichi/codegen/spirv/spirv_codegen.cpp:777-796`, `taichi/rhi/device.h`

## Buffer and Texture Management

Graphics API backends support both buffer and texture resources for data storage and access:

### Buffer Management

The `GfxRuntime` class manages several types of buffers:

```mermaid
flowchart LR
    subgraph "Buffer Management in GfxRuntime"
        RootBuffers["root_buffers_\n(SNode data)"]
        GlobalTmpsBuffer["global_tmps_buffer_\n(1MB temporary storage)"]
        ListgenBuffer["listgen_buffer_\n(32MB for sparse data)"]
        ContextBuffers["ctx_buffers_\n(args/returns)"]
        
        GfxRuntime["GfxRuntime"] --> RootBuffers
        GfxRuntime --> GlobalTmpsBuffer
        GfxRuntime --> ListgenBuffer
        GfxRuntime --> ContextBuffers
        
        RootBuffers --> DeviceAllocation["DeviceAllocation"]
        GlobalTmpsBuffer --> DeviceAllocation
        ListgenBuffer --> DeviceAllocation
        ContextBuffers --> DeviceAllocation
        
        DeviceAllocation --> Device["Device API"]
    end
```

Buffer initialization happens in the `init_nonroot_buffers` method:

```cpp
void GfxRuntime::init_nonroot_buffers() {
  // Global temporary buffer (1MB)
  auto [gtmp_buffer, res_gtmp] = device_->allocate_memory_unique(
      {kGtmpBufferSize, /*host_write=*/false, /*host_read=*/false,
       /*export_sharing=*/false, AllocUsage::Storage});
  TI_ASSERT_INFO(res_gtmp == RhiResult::success, "Failed to allocate global tmp buffer");
  global_tmps_buffer_ = std::move(gtmp_buffer);

  // List generation buffer (32MB)
  auto [listgen_buffer, res_listgen] = device_->allocate_memory_unique(
      {kListGenBufferSize, /*host_write=*/false, /*host_read=*/false,
       /*export_sharing=*/false, AllocUsage::Storage});
  TI_ASSERT_INFO(res_listgen == RhiResult::success, "Failed to allocate listgen buffer");
  listgen_buffer_ = std::move(listgen_buffer);
}
```

### Texture Support

Graphics API backends also support textures for image data:

```mermaid
flowchart TD
    subgraph "Texture Support"
        CreateImage["create_image()"]
        TrackImage["track_image()"]
        TransitionImage["transition_image()"]
        
        subgraph "Texture Types"
            SampledTexture["Sampled Texture\n(read-only)"]
            RWTexture["RW Texture\n(read-write)"]
        end
        
        subgraph "Image Layouts"
            ShaderRead["ImageLayout::shader_read"]
            ShaderReadWrite["ImageLayout::shader_read_write"]
            TransferSrc["ImageLayout::transfer_src"]
            TransferDst["ImageLayout::transfer_dst"]
        end
        
        CreateImage --> TrackImage
        TrackImage --> TransitionImage
        
        LaunchKernel["launch_kernel()"] --> TextureBind["texture_binds"]
        TextureBind --> SampledTexture
        TextureBind --> RWTexture
        
        SampledTexture --> ShaderRead
        RWTexture --> ShaderReadWrite
        TransitionImage --> TransferSrc
        TransitionImage --> TransferDst
    end
```

The `GfxRuntime` provides methods for texture management:

```cpp
DeviceAllocation GfxRuntime::create_image(const ImageParams &params) {
  GraphicsDevice *gfx_device = dynamic_cast<GraphicsDevice *>(device_);
  TI_ERROR_IF(gfx_device == nullptr,
              "Image can only be created on a graphics device");
  DeviceAllocation image = gfx_device->create_image(params);
  track_image(image, ImageLayout::undefined);
  last_image_layouts_.at(image.alloc_id) = params.initial_layout;
  return image;
}

void GfxRuntime::transition_image(DeviceAllocation image, ImageLayout layout) {
  ImageLayout &last_layout = last_image_layouts_.at(image.alloc_id);
  ensure_current_cmdlist();
  current_cmdlist_->image_transition(image, last_layout, layout);
  last_layout = layout;
}
```

When launching a kernel, textures are bound to the appropriate binding points:

```cpp
for (auto &bind : attribs.texture_binds) {
  DeviceAllocation texture = textures.at(bind.arg_id);
  if (bind.is_storage) {
    transition_image(texture, ImageLayout::shader_read_write);
    bindings->rw_image(bind.binding, texture, 0);
  } else {
    transition_image(texture, ImageLayout::shader_read);
    bindings->image(bind.binding, texture, {});
  }
}
```

This texture support enables efficient image processing and rendering in Taichi programs.

Sources: `taichi/runtime/gfx/runtime.cpp:602-635`, `taichi/runtime/gfx/runtime.cpp:529-540`, `taichi/program/launch_context_builder.cpp:290-306`

## Graphics API Backend-specific Details

The graphics API backends share the SPIRV code generation infrastructure but have backend-specific implementations in the runtime system:

### Vulkan Backend

The Vulkan backend uses SPIRV directly and provides:

| Feature                    | Description                                      | Implementation Details                              |
|----------------------------|--------------------------------------------------|-----------------------------------------------------|
| Compute Shaders            | Main execution model                             | Uses `VK_SHADER_STAGE_COMPUTE_BIT`                  |
| Storage Buffers            | Buffer storage and access                        | Uses `VK_DESCRIPTOR_TYPE_STORAGE_BUFFER`            |
| Uniform Buffers            | Constant data access                             | Uses `VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER`            |
| Storage Images             | Image access for compute                         | Uses `VK_DESCRIPTOR_TYPE_STORAGE_IMAGE`             |
| Sampled Images             | Texture sampling                                 | Uses `VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER`    |
| Physical Storage Buffer    | Direct pointer addressing                        | Uses `VK_KHR_buffer_device_address` extension       |

### Metal Backend

The Metal backend translates SPIRV to Metal Shading Language (MSL) and provides:

| Feature                    | Description                                      | Implementation Details                              |
|----------------------------|--------------------------------------------------|-----------------------------------------------------|
| Compute Kernels            | Main execution model                             | Uses Metal compute kernels                          |
| Device Buffers             | Buffer storage and access                        | Uses `MTLBuffer` with appropriate access patterns   |
| Textures                   | Image access and sampling                        | Uses `MTLTexture` with appropriate usage flags      |
| Threadgroup Memory         | Fast on-chip memory                              | Uses `threadgroup` memory qualifier                 |

### OpenGL Backend

The OpenGL backend translates SPIRV to GLSL and provides:

| Feature                    | Description                                      | Implementation Details                              |
|----------------------------|--------------------------------------------------|-----------------------------------------------------|
| Compute Shaders            | Main execution model                             | Uses `GL_COMPUTE_SHADER`                            |
| Shader Storage Buffers     | Buffer storage and access                        | Uses `GL_SHADER_STORAGE_BUFFER`                     |
| Uniform Buffers            | Constant data access                             | Uses `GL_UNIFORM_BUFFER`                            |
| Image Load/Store           | Image access for compute                         | Uses image load/store operations                    |
| Shared Variables           | Fast on-chip memory                              | Uses `shared` storage qualifier                     |

### DirectX Backend

The DirectX backend translates SPIRV to HLSL and provides:

| Feature                    | Description                                      | Implementation Details                              |
|----------------------------|--------------------------------------------------|-----------------------------------------------------|
| Compute Shaders            | Main execution model                             | Uses Direct3D compute shaders                       |
| Buffer Resources           | Buffer storage and access                        | Uses structured buffers and byte address buffers    |
| Texture Resources          | Image access and sampling                        | Uses texture resources with appropriate formats     |
| Groupshared Memory         | Fast on-chip memory                              | Uses `groupshared` storage class                    |

Each backend implements the same abstract interface but uses different underlying graphics APIs, allowing Taichi code to run on a wide range of hardware platforms.

Sources: `taichi/codegen/spirv/spirv_ir_builder.cpp:73-117`, `taichi/runtime/gfx/runtime.cpp`, `taichi/rhi/vulkan/vulkan_device.cpp`, `taichi/rhi/metal/metal_device.mm`, `taichi/rhi/dx/dx_device.cpp`

## Kernel Context and Data Transfer

The graphics API backends handle kernel context management and data transfer between host and device:

```mermaid
flowchart LR
    subgraph "Host Memory"
        LaunchContextBuilder["LaunchContextBuilder"]
        ArgBuffer["arg_buffer_\n(kernel arguments)"]
        ResultBuffer["result_buffer_\n(kernel returns)"]
        ArrayPtrs["array_ptrs\n(external arrays)"]
    end
    
    subgraph "Device Memory"
        DeviceArgsBuffer["Device Args Buffer"]
        DeviceRetsBuffer["Device Rets Buffer"]
        DeviceArrays["Device Arrays"]
        RootBuffers["Root Buffers"]
        GlobalTmps["Global Tmps Buffer"]
    end
    
    LaunchContextBuilder --> ArgBuffer
    LaunchContextBuilder --> ResultBuffer
    LaunchContextBuilder --> ArrayPtrs
    
    ContextBlitter["HostDeviceContextBlitter"] --> host_to_device["host_to_device()"]
    ContextBlitter --> device_to_host["device_to_host()"]
    
    ArgBuffer --> host_to_device
    ArrayPtrs --> host_to_device
    host_to_device --> DeviceArgsBuffer
    host_to_device --> DeviceArrays
    
    DeviceRetsBuffer --> device_to_host
    DeviceArrays --> device_to_host
    device_to_host --> ResultBuffer
    device_to_host --> ArrayPtrs
    
    DeviceArgsBuffer --> KernelExecution["Kernel Execution"]
    DeviceRetsBuffer <-- KernelExecution
    DeviceArrays <--> KernelExecution
    RootBuffers <--> KernelExecution
    GlobalTmps <--> KernelExecution
```

### Launch Context Builder

The `LaunchContextBuilder` class manages kernel arguments and return values on the host side:

```cpp
LaunchContextBuilder::LaunchContextBuilder(CallableBase *kernel)
    : kernel_(kernel),
      owned_ctx_(std::make_unique<RuntimeContext>()),
      ctx_(owned_ctx_.get()),
      arg_buffer_(std::make_unique<char[]>(kernel->args_size)),
      result_buffer_(std::make_unique<char[]>(kernel->ret_size)),
      ret_type_(kernel->ret_type),
      arg_buffer_size(kernel->args_size),
      args_type(kernel->args_type),
      result_buffer_size(kernel->ret_size) {
  ctx_->result_buffer = (uint64 *)result_buffer_.get();
  ctx_->arg_buffer = arg_buffer_.get();
}
```

It provides methods to set arguments of different types:
- `set_arg_float`, `set_arg_int`, `set_arg_uint` for scalar values
- `set_arg_ndarray` for Ndarray objects
- `set_arg_texture` for Texture objects
- `set_arg_argpack` for ArgPack objects

### Host-Device Context Blitter

The `HostDeviceContextBlitter` class handles data transfer between host and device memory:

```cpp
class HostDeviceContextBlitter {
 public:
  HostDeviceContextBlitter(const KernelContextAttributes *ctx_attribs,
                         LaunchContextBuilder &host_ctx,
                         Device *device,
                         DeviceAllocation *device_args_buffer,
                         DeviceAllocation *device_ret_buffer)
      : ctx_attribs_(ctx_attribs),
        host_ctx_(host_ctx),
        device_args_buffer_(device_args_buffer),
        device_ret_buffer_(device_ret_buffer),
        device_(device) {
  }

  void host_to_device(
      const std::unordered_map<std::vector<int>,
                             DeviceAllocation,
                             hashing::Hasher<std::vector<int>>> &ext_arrays,
      const std::unordered_map<std::vector<int>,
                             size_t,
                             hashing::Hasher<std::vector<int>>> &ext_arr_size,
      const std::unordered_map<std::vector<int>,
                             const ArgPack *,
                             hashing::Hasher<std::vector<int>>> &argpacks);

  bool device_to_host(
      CommandList *cmdlist,
      const std::unordered_map<std::vector<int>,
                             DeviceAllocation,
                             hashing::Hasher<std::vector<int>>> &ext_arrays,
      const std::unordered_map<std::vector<int>,
                             size_t,
                             hashing::Hasher<std::vector<int>>>
          &ext_arr_size);
};
```

The `host_to_device` method transfers:
- Kernel arguments from host to device
- External array data if needed
- Physical device addresses for NDArrays if supported

The `device_to_host` method transfers:
- Kernel return values from device to host
- Modified external array data if needed

This system ensures efficient data transfer between host and device memory while supporting various types of kernel arguments and return values.

Sources: `taichi/runtime/gfx/runtime.cpp:29-213`, `taichi/program/launch_context_builder.cpp:20-405`, `taichi/program/launch_context_builder.h:12-141`

## Conclusion

Taichi's GPU backends enable the same Taichi code to run efficiently on various GPU architectures through:

1. A backend-specific code generation process that translates Taichi IR to GPU code
2. A runtime system that manages memory, execution, and synchronization
3. Abstractions for the SIMT programming model that provide access to GPU-specific features
4. Efficient data transfer mechanisms between host and device

This architecture allows Taichi programs to be portable across different GPU platforms while still leveraging hardware-specific optimizations.

Sources: All files referenced throughout this document

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/taichi/ad/_ad.py](python/taichi/ad/_ad.py)
- [python/taichi/aot/module.py](python/taichi/aot/module.py)
- [python/taichi/aot/utils.py](python/taichi/aot/utils.py)
- [python/taichi/graph/_graph.py](python/taichi/graph/_graph.py)
- [python/taichi/types/compound_types.py](python/taichi/types/compound_types.py)
- [python/taichi/types/ndarray_type.py](python/taichi/types/ndarray_type.py)
- [taichi/aot/graph_data.cpp](taichi/aot/graph_data.cpp)
- [taichi/aot/graph_data.h](taichi/aot/graph_data.h)
- [taichi/aot/module_data.h](taichi/aot/module_data.h)
- [taichi/program/graph_builder.cpp](taichi/program/graph_builder.cpp)
- [taichi/program/graph_builder.h](taichi/program/graph_builder.h)
- [taichi/transforms/auto_diff.cpp](taichi/transforms/auto_diff.cpp)
- [taichi/transforms/reverse_segments.cpp](taichi/transforms/reverse_segments.cpp)
- [tests/cpp/program/graph_test.cpp](tests/cpp/program/graph_test.cpp)
- [tests/python/test_ad_atomic_fwd.py](tests/python/test_ad_atomic_fwd.py)
- [tests/python/test_ad_basics_fwd.py](tests/python/test_ad_basics_fwd.py)
- [tests/python/test_ad_for.py](tests/python/test_ad_for.py)
- [tests/python/test_ad_for_fwd.py](tests/python/test_ad_for_fwd.py)
- [tests/python/test_ad_global_data_access_rule_checker.py](tests/python/test_ad_global_data_access_rule_checker.py)
- [tests/python/test_ad_if_fwd.py](tests/python/test_ad_if_fwd.py)
- [tests/python/test_ad_ndarray.py](tests/python/test_ad_ndarray.py)
- [tests/python/test_aot.py](tests/python/test_aot.py)
- [tests/python/test_deprecation.py](tests/python/test_deprecation.py)
- [tests/python/test_function.py](tests/python/test_function.py)
- [tests/python/test_graph.py](tests/python/test_graph.py)

</details>



This page documents advanced features in the Taichi programming language that extend its core functionality. These features enable sophisticated programming paradigms, deployment options, and specialized computational techniques. For information about core language features like fields and kernels, see [Core Language Features](#2).

## Automatic Differentiation

Taichi provides a robust automatic differentiation (AD) system that enables differentiable programming for applications like physical simulation, machine learning, and optimization. The AD system supports both reverse-mode (backward) and forward-mode differentiation.

```mermaid
graph TD
    subgraph "User Interface"
        UserCode["User Code"] --> Tape["ti.ad.Tape Context Manager"]
        UserCode --> FwdMode["ti.ad.FwdMode Context Manager"]
    end
    
    subgraph "AD Modes"
        Tape --> ReverseModeAD["Reverse-mode AD"]
        FwdMode --> ForwardModeAD["Forward-mode AD"]
    end
    
    subgraph "Reverse-mode Components"
        ReverseModeAD --> AdStack["AD Stack"]
        ReverseModeAD --> GradientClear["clear_all_gradients()"]
        ReverseModeAD --> KernelCapture["target_tape.insert()"]
        ReverseModeAD --> GradientEval["tape.grad()"]
    end
    
    subgraph "Forward-mode Components"
        ForwardModeAD --> DualNumbers["Dual Numbers"]
        ForwardModeAD --> SeedValues["param.dual[None] = seed"]
        ForwardModeAD --> ForwardProp["AutodiffMode.FORWARD"]
    end
    
    subgraph "IR Transformation"
        AdStack --> ReplaceLocalVarWithStacks["ReplaceLocalVarWithStacks"]
        AdStack --> PromoteSSA["PromoteSSA2LocalVar"]
        ReverseModeAD --> IBs["IdentifyIndependentBlocks"]
        IBs --> MakeAdjoint["MakeAdjoint"]
    end
    
    subgraph "Runtime Features"
        GradientEval --> ReverseOrder["Execute Kernels in Reverse Order"]
        GradientEval --> GradKernels["Call func.grad()"]
        ReverseModeAD --> GradReplaced["grad_replaced/grad_for"]
        ReverseModeAD --> GradChecker["GradChecker"]
        ReverseModeAD --> Validation["Validation Mode"]
    end
```

### Reverse-mode Differentiation

Reverse-mode AD (also known as backpropagation) is implemented using the `Tape` context manager, which tracks operations and computes gradients by propagating derivatives backward from outputs to inputs.

```python
with ti.ad.Tape(loss=loss_field):
    forward_kernel()
# Gradients are automatically computed when exiting the context
```

The `Tape` context manager:
1. Clears existing gradients when entered
2. Captures all kernel calls within its scope
3. Sets the loss gradient to 1.0
4. Executes captured kernels' gradient functions in reverse order when exited

For validation and debugging, you can use gradient checking:

```python
with ti.ad.Tape(loss=loss_field, grad_check=[field1, field2]):
    forward_kernel()
```

The implementation identifies independent blocks (IBs) in the code - regions where AD transformations can be safely applied. It then transforms these blocks by replacing local variables with AD stacks to track intermediate values needed for gradient computation.

Sources: 
- [python/taichi/ad/_ad.py:139-276](python/taichi/ad/_ad.py:139-276)
- [taichi/transforms/auto_diff.cpp:225-333](taichi/transforms/auto_diff.cpp:225-333)

### Forward-mode Differentiation

Forward-mode AD propagates derivatives forward from inputs to outputs using dual numbers. It's implemented with the `FwdMode` context manager:

```python
with ti.ad.FwdMode(loss=output_field, param=input_field, seed=[1.0, 0.0, 0.0]):
    forward_kernel()
# Derivatives are stored in output_field.dual
```

The `FwdMode` context manager:
1. Takes a loss (output), a parameter (input), and a seed vector
2. Sets the seed values to the parameter's dual components
3. Executes forward kernels with `AutodiffMode.FORWARD`
4. Stores derivative values in the loss field's dual components

Forward-mode AD is particularly efficient when there are many outputs and few inputs. It works by augmenting each variable with a "dual" component that tracks the derivative information during computation.

Sources:
- [python/taichi/ad/_ad.py:418-507](python/taichi/ad/_ad.py:418-507)
- [tests/python/test_ad_basics_fwd.py:1-48](tests/python/test_ad_basics_fwd.py:1-48)
- [tests/python/test_ad_for_fwd.py:6-141](tests/python/test_ad_for_fwd.py:6-141)

### Custom Gradients

Taichi allows defining custom gradients for functions using `grad_replaced` and `grad_for` decorators:

```python
@ti.ad.grad_replaced
def custom_function(x):
    kernel_function(x)

@ti.ad.grad_for(custom_function)
def custom_function_grad(x):
    gradient_kernel(x)
```

You can also skip gradient calculation for certain functions using the `no_grad` decorator:

```python
@ti.ad.no_grad
def non_differentiable_function(x):
    kernel_function(x)
```

These decorators provide fine-grained control over the differentiation process, allowing you to optimize or customize gradient computation for specific operations.

Sources:
- [python/taichi/ad/_ad.py:302-416](python/taichi/ad/_ad.py:302-416)

### Implementation Details

The automatic differentiation implementation involves several key components:

1. **Independent Blocks (IBs)** - Regions of code where AD transformations are applied
2. **AD Stack** - Manages the stack of intermediate values for gradient calculation
3. **SSA to Local Variables** - Transforms Static Single Assignment to local variables
4. **MakeAdjoint** - Generates the adjoint (gradient) version of a block
5. **Segment Reversal** - Reverses the execution order of segments for backward AD

```mermaid
flowchart LR
    subgraph "AD Compilation Pipeline"
        direction TB
        IR["Taichi IR"] --> IB["IdentifyIndependentBlocks"]
        IB --> PSV["PromoteSSA2LocalVar"]
        PSV --> RLVS["ReplaceLocalVarWithStacks"]
        RLVS --> ROL["ReverseOuterLoops"]
        ROL --> MA["MakeAdjoint"]
    end
    
    subgraph "AD Runtime"
        direction TB
        Tape["ti.ad.Tape"] --> KC["target_tape.insert()"]
        KC --> RE["Reverse Execution"]
        RE --> GC["func.grad() calls"]
    end
    
    IR -.- Tape
    MA -.- GC
```

The AD system supports various operations including:

| Operation Type | Examples | Implementation |
|----------------|----------|----------------|
| Mathematical Functions | sin, cos, exp, log, sqrt | UnaryOpStmt transformations |
| Basic Arithmetic | add, sub, mul, div | BinaryOpStmt transformations |
| Control Flow | if statements, for loops | Control flow preservation |
| Tensor Operations | matrix operations | Element-wise differentiation |
| Non-linear Operations | abs, tanh, pow | Special gradient rules |

Sources:
- [taichi/transforms/auto_diff.cpp:40-1158](taichi/transforms/auto_diff.cpp:40-1158)
- [taichi/transforms/reverse_segments.cpp:11-84](taichi/transforms/reverse_segments.cpp:11-84)
- [tests/python/test_ad_ndarray.py:15-179](tests/python/test_ad_ndarray.py:15-179)

## Ahead-of-Time Compilation

Ahead-of-Time (AOT) compilation allows Taichi programs to be compiled once and deployed without the Python environment, enabling efficient deployment on various platforms.

```mermaid
graph TD
    subgraph "AOT Module Creation"
        UserCode["User Code"] --> |"1. Define"| TaichiKernels["Taichi Kernels"]
        TaichiKernels --> |"2. Add to"| Module["ti.aot.Module"]
        Module --> |"3. Save/Archive"| Artifacts["AOT Artifacts"]
    end
    
    subgraph "AOT Artifacts"
        MetadataJSON["metadata.json"] 
        KernelFiles["Kernel Files (.bc, .metal, .spv)"]
        FieldJSON["Field Metadata"]
        TCM["TCM Archive (.tcm)"]
    end
    
    Artifacts --> MetadataJSON
    Artifacts --> KernelFiles
    Artifacts --> FieldJSON
    Artifacts --> TCM
    
    subgraph "Module Components"
        AddField["m.add_field()"]
        AddKernel["m.add_kernel()"]
        AddKernelTemplate["m.add_kernel_template()"]
        AddGraph["m.add_graph()"]
        Save["m.save()"]
        Archive["m.archive()"]
    end
    
    Module --> AddField
    Module --> AddKernel
    Module --> AddKernelTemplate
    Module --> AddGraph
    Module --> Save
    Module --> Archive
    
    subgraph "Graph Integration"
        GraphBuilder["ti.graph.GraphBuilder"]
        GraphCompile["graph.compile()"]
        GraphCompile --> AddGraph
    end
```

Sources:
- [python/taichi/aot/module.py:66-252](python/taichi/aot/module.py:66-252)
- [tests/python/test_aot.py:15-98](tests/python/test_aot.py:15-98)

### Creating and Saving AOT Modules

To create and save an AOT module:

```python
# Create AOT module
m = ti.aot.Module()

# Add fields
m.add_field("density", density_field)

# Add kernels
m.add_kernel(initialize_kernel)
m.add_kernel(simulation_kernel)

# Save to directory
m.save('/path/to/output')
```

The saved module contains all necessary information for runtime execution, including:

1. Kernel implementations for the target architecture
2. Field metadata (type, shape, etc.)
3. Metadata about parameters and their types

The module can be initialized with specific device capabilities:

```python
# Create module with specific capabilities
m = ti.aot.Module(caps=[ti.DeviceCapability.spirv_has_float16])
```

Sources:
- [python/taichi/aot/module.py:66-228](python/taichi/aot/module.py:66-228)
- [tests/python/test_aot.py:15-98](tests/python/test_aot.py:15-98)
- [tests/python/test_aot.py:612-637](tests/python/test_aot.py:612-637)

### Template Kernel Support

AOT modules can include template kernels with different instantiations:

```python
@ti.kernel
def template_kernel(x: ti.template()):
    # Kernel implementation using template parameter x

with m.add_kernel_template(template_kernel) as kt:
    kt.instantiate(x=field1)
    kt.instantiate(x=field2)
```

This allows a single kernel to be specialized for different parameter types. The template instantiation process generates specialized kernel variants at compile time, which are then included in the AOT module.

The `KernelTemplate` class handles the instantiation process by:
1. Generating a unique key for each template parameter combination
2. Ensuring the kernel is compiled with the specific parameters
3. Adding the compiled kernel to the AOT module

Sources:
- [python/taichi/aot/module.py:20-65](python/taichi/aot/module.py:20-65)
- [python/taichi/aot/module.py:182-215](python/taichi/aot/module.py:182-215)
- [tests/python/test_aot.py:100-117](tests/python/test_aot.py:100-117)

### Archiving AOT Modules

For easier distribution, AOT modules can be archived into a single `.tcm` file:

```python
m = ti.aot.Module()
# Add kernels and fields
m.archive('/path/to/output.tcm')
```

The TCM archive contains all module artifacts in a compressed format along with version information. The archive process:

1. Creates a temporary directory
2. Saves the module to the temporary directory
3. Packages all files into a zip archive with the `.tcm` extension
4. Includes version information for compatibility checking

This makes distribution and deployment of Taichi programs much simpler, especially for embedded systems or applications where file management is important.

Sources:
- [python/taichi/aot/module.py:229-252](python/taichi/aot/module.py:229-252)
- [tests/python/test_aot.py:533-560](tests/python/test_aot.py:533-560)

### Integration with Computation Graphs

AOT modules can include computation graphs for optimized kernel execution:

```python
# Create a graph
g_builder = ti.graph.GraphBuilder()
g_builder.dispatch(kernel1, arg1, arg2)
g_builder.dispatch(kernel2, arg1, arg3)
graph = g_builder.compile()

# Add graph to AOT module
m = ti.aot.Module()
m.add_graph("my_graph", graph)
m.save('/path/to/output')
```

This enables efficient execution of multiple kernels with data dependencies. The graph system provides several advantages:

1. Optimized execution order based on data dependencies
2. Reduced overhead between kernel calls
3. Better memory management across multiple kernels
4. Simplified deployment of complex kernel sequences

Sources:
- [python/taichi/aot/module.py:178-180](python/taichi/aot/module.py:178-180)
- [tests/python/test_aot.py:563-585](tests/python/test_aot.py:563-585)
- [tests/python/test_graph.py:15-45](tests/python/test_graph.py:15-45)

## Computation Graph System

The computation graph system provides a way to organize and optimize the execution of multiple Taichi kernels, especially useful for complex applications with data dependencies.

```mermaid
flowchart TD
    subgraph "Graph Builder API"
        GraphBuilder["ti.graph.GraphBuilder"]
        Sequential["builder.create_sequential()"]
        Dispatch["builder.dispatch(kernel, *args)"]
        Append["builder.append(node)"]
        Compile["builder.compile()"]
    end
    
    subgraph "Node Types"
        DispatchNode["Dispatch Node"]
        SequentialNode["Sequential Node"]
    end
    
    subgraph "Argument System"
        ScalarArg["ArgKind.SCALAR"]
        MatrixArg["ArgKind.MATRIX"]
        NdarrayArg["ArgKind.NDARRAY"]
        TextureArg["ArgKind.TEXTURE"]
        RWTextureArg["ArgKind.RWTEXTURE"]
    end
    
    subgraph "Graph Execution"
        GraphRun["graph.run(args_dict)"]
        JitRun["jit_run()"]
        RuntimeContext["init_runtime_context()"]
        AOTIntegration["CompiledGraph"]
    end
    
    GraphBuilder --> Sequential
    GraphBuilder --> Dispatch
    Sequential --> SequentialNode
    Dispatch --> DispatchNode
    Sequential --> Append
    SequentialNode --> Append
    
    Dispatch --> |"Uses"| ScalarArg
    Dispatch --> |"Uses"| MatrixArg
    Dispatch --> |"Uses"| NdarrayArg
    Dispatch --> |"Uses"| TextureArg
    Dispatch --> |"Uses"| RWTextureArg
    
    GraphBuilder --> Compile
    Compile --> GraphRun
    GraphRun --> JitRun
    JitRun --> RuntimeContext
    Compile --> AOTIntegration
```

Sources:
- [python/taichi/graph/_graph.py:37-90](python/taichi/graph/_graph.py:37-90)
- [taichi/program/graph_builder.h:13-74](taichi/program/graph_builder.h:13-74)
- [taichi/program/graph_builder.cpp:6-37](taichi/program/graph_builder.cpp:6-37)

### Graph Construction

A computation graph is built using the `GraphBuilder` class:

```python
# Create a graph builder
builder = ti.graph.GraphBuilder()

# Dispatch kernels with symbolic arguments
builder.dispatch(kernel1, arg1, arg2)
builder.dispatch(kernel2, arg3)

# Compile the graph
graph = builder.compile()

# Run the graph with concrete arguments
graph.run({"arg1": value1, "arg2": value2, "arg3": value3})
```

Graphs can also include sequential nodes for executing kernels in order:

```python
# Create a sequential node
seq = builder.create_sequential()
seq.dispatch(kernel1, arg1)
seq.dispatch(kernel2, arg2)

# Add sequential node to graph
builder.append(seq)
```

The graph construction process involves:
1. Creating symbolic arguments that represent inputs/outputs
2. Dispatching kernels with these symbolic arguments
3. Organizing kernels into sequential execution groups if needed
4. Compiling the graph into an executable form
5. Running the graph with concrete argument values

Sources:
- [python/taichi/graph/_graph.py:37-90](python/taichi/graph/_graph.py:37-90)
- [taichi/program/graph_builder.h:13-74](taichi/program/graph_builder.h:13-74)
- [taichi/aot/graph_data.cpp:13-45](taichi/aot/graph_data.cpp:13-45)

### Graph Arguments

The graph system supports several types of arguments through the `Arg` class:

| Argument Kind | Description | Example |
|---------------|-------------|---------|
| `ArgKind.SCALAR` | Primitive types (int, float) | `ti.graph.Arg(ti.graph.ArgKind.SCALAR, "x", ti.f32)` |
| `ArgKind.MATRIX` | Matrix/Vector types | `ti.graph.Arg(ti.graph.ArgKind.MATRIX, "mat", ti.types.matrix(3, 3, ti.f32))` |
| `ArgKind.NDARRAY` | N-dimensional arrays | `ti.graph.Arg(ti.graph.ArgKind.NDARRAY, "arr", ti.f32, ndim=2)` |
| `ArgKind.TEXTURE` | Read-only textures | `ti.graph.Arg(ti.graph.ArgKind.TEXTURE, "tex", ndim=2)` |
| `ArgKind.RWTEXTURE` | Read-write textures | `ti.graph.Arg(ti.graph.ArgKind.RWTEXTURE, "tex", ndim=2, fmt=ti.Format.r32f)` |

Arguments are first defined symbolically when building the graph, then bound to concrete values when running the graph. The argument system handles type checking and validation to ensure compatibility between symbolic arguments and runtime values.

```mermaid
flowchart TD
    subgraph "Symbolic Arguments"
        ArgCreation["ti.graph.Arg()"]
        ArgKind["ArgKind Enum"]
        ArgName["Argument Name"]
        ArgType["Data Type"]
        ArgDims["Dimensions/Shape"]
    end
    
    subgraph "Runtime Values"
        ScalarValue["int/float Values"]
        MatrixValue["ti.Matrix Values"]
        NdarrayValue["ti.ndarray Values"]
        TextureValue["ti.Texture Values"]
    end
    
    subgraph "Binding Process"
        GraphRun["graph.run(args_dict)"]
        TypeCheck["Type Checking"]
        ShapeCheck["Shape Validation"]
        BindArgs["Bind Arguments to Kernel"]
    end
    
    ArgCreation --> ArgKind
    ArgCreation --> ArgName
    ArgCreation --> ArgType
    ArgCreation --> ArgDims
    
    GraphRun --> TypeCheck
    TypeCheck --> ShapeCheck
    ShapeCheck --> BindArgs
    
    ScalarValue --> GraphRun
    MatrixValue --> GraphRun
    NdarrayValue --> GraphRun
    TextureValue --> GraphRun
```

Sources:
- [python/taichi/graph/_graph.py:92-264](python/taichi/graph/_graph.py:92-264)
- [taichi/aot/graph_data.h:24-134](taichi/aot/graph_data.h:24-134)
- [taichi/aot/graph_data.cpp:42-143](taichi/aot/graph_data.cpp:42-143)

### Graph Execution and Integration

When a graph is executed with `graph.run()`, the system:

1. Binds concrete arguments to the symbolic arguments
2. Launches kernels in the specified order
3. Handles data dependencies between kernels

The execution process involves:

```python
# Create and compile a graph
builder = ti.graph.GraphBuilder()
builder.dispatch(kernel, arg)
graph = builder.compile()

# Run the graph with concrete arguments
graph.run({"arg": value})

# Add to AOT module for deployment
m = ti.aot.Module()
m.add_graph("my_graph", graph)
m.save('/path/to/output')
```

The `CompiledGraph` class manages the execution of dispatches, handling the runtime context initialization and kernel launching. It supports both JIT (Just-In-Time) execution for development and AOT (Ahead-Of-Time) execution for deployment.

Sources:
- [taichi/aot/graph_data.cpp:13-143](taichi/aot/graph_data.cpp:13-143)
- [tests/cpp/program/graph_test.cpp:17-45](tests/cpp/program/graph_test.cpp:17-45)
- [python/taichi/aot/utils.py:30-122](python/taichi/aot/utils.py:30-122)

## Template Programming

Taichi supports template programming through several mechanisms that enable generic, reusable code.

```mermaid
flowchart TD
    subgraph "Template System"
        TemplateParam["ti.template() Parameter"]
        KernelTemplate["@ti.kernel with Templates"]
        FuncTemplate["@ti.func with Templates"]
        RealFunc["@ti.real_func"]
    end
    
    subgraph "Template Parameter Types"
        Fields["ti.field Parameters"]
        Matrices["ti.Matrix Parameters"]
        Structs["ti.types.struct Parameters"]
        Ndarrays["ti.ndarray Parameters"]
    end
    
    subgraph "Real Function Features"
        Recursion["Recursive Function Calls"]
        ReturnTypes["Multiple Return Statements"]
        RefParams["Reference Parameters (ti.ref)"]
        ControlFlow["Control Flow (if/for/while)"]
    end
    
    TemplateParam --> KernelTemplate
    TemplateParam --> FuncTemplate
    
    KernelTemplate --> Fields
    KernelTemplate --> Matrices
    KernelTemplate --> Structs
    KernelTemplate --> Ndarrays
    
    RealFunc --> Recursion
    RealFunc --> ReturnTypes
    RealFunc --> RefParams
    RealFunc --> ControlFlow
```

Sources:
- [tests/python/test_function.py:66-130](tests/python/test_function.py:66-130)
- [python/taichi/types/compound_types.py:8-88](python/taichi/types/compound_types.py:8-88)

### Kernel Templates

Kernel templates allow parameters with undetermined types that are resolved at compile time:

```python
@ti.kernel
def generic_kernel(x: ti.template(), factor: ti.f32):
    for i in range(10):
        x[i] *= factor
```

This kernel can be called with different field types:

```python
float_field = ti.field(ti.f32, shape=10)
int_field = ti.field(ti.i32, shape=10)

generic_kernel(float_field, 1.5)  # Works with float field
generic_kernel(int_field, 2.0)    # Works with int field
```

Templates are particularly useful for creating reusable, generic algorithms. The template system works by:

1. Marking parameters with `ti.template()` annotation
2. Deferring type checking until kernel invocation
3. Generating specialized kernel implementations for each unique parameter type combination
4. Caching compiled kernels for reuse with the same parameter types

Sources:
- [tests/python/test_function.py:66-130](tests/python/test_function.py:66-130)
- [tests/python/test_graph.py:400-430](tests/python/test_graph.py:400-430)

### Real Functions

Taichi provides `ti.real_func` for defining functions that can:
- Return values (unlike `ti.func`)
- Support recursion
- Have multiple return statements

```python
@ti.real_func
def factorial(n: ti.i32) -> ti.i32:
    if n <= 1:
        return 1
    return n * factorial(n - 1)

@ti.kernel
def compute():
    result = factorial(5)  # Returns 120
```

Real functions support:
- Type-annotated parameters and return values
- Recursion with proper stack management
- Multiple return statements in control flow
- Reference parameters (`ti.ref()`)
- Break and continue statements in loops

Real functions differ from regular functions (`ti.func`) in that they:
1. Are not inlined at the call site
2. Can have return statements anywhere in the function body
3. Support recursive calls
4. Require explicit type annotations for parameters and return values

Sources:
- [tests/python/test_function.py:7-324](tests/python/test_function.py:7-324)
- [tests/python/test_function.py:218-324](tests/python/test_function.py:218-324)
- [tests/python/test_deprecation.py:98-120](tests/python/test_deprecation.py:98-120)

### Function Templates

Function templates (`ti.func`) can also use the `ti.template()` annotation:

```python
@ti.func
def process_field(x: ti.template()):
    for i in x:
        x[i] += 1
        
@ti.kernel
def main():
    field1 = ti.field(ti.f32, shape=10)
    field2 = ti.field(ti.i32, shape=8)
    process_field(field1)  # Works with field1
    process_field(field2)  # Works with field2
```

Unlike real functions, template functions are inlined at their call sites and cannot have return statements outside control flow. The template system also supports:

- Matrix and vector parameters
- Struct parameters
- Ndarray parameters with type checking

```python
@ti.func
def test_func(a: ti.template()):
    a.id = 0
    a.val = 1.0
    a.center = ti.Vector([0.0, 0.0, 0.0])
    
@ti.func
def test_ndarray(a: ti.types.ndarray(ndim=1)):
    a[0] = [100, 100, 100]
```

Sources:
- [tests/python/test_function.py:69-130](tests/python/test_function.py:69-130)
- [tests/python/test_function.py:366-429](tests/python/test_function.py:366-429)
- [tests/python/test_graph.py:400-430](tests/python/test_graph.py:400-430)

## Summary

Taichi's advanced features significantly expand its capabilities beyond basic computation:

1. **Automatic Differentiation** provides powerful tools for gradient-based optimization, machine learning, and physics simulation with both forward and reverse modes.

2. **Ahead-of-Time Compilation** enables deployment of Taichi programs without Python dependencies, crucial for production environments and mobile devices.

3. **Computation Graph System** offers a way to organize and optimize multiple kernel executions with data dependencies, enhancing performance for complex applications.

4. **Template Programming** enables generic, reusable code through template parameters, real functions, and recursive capabilities.

These advanced features make Taichi suitable for diverse applications from machine learning to physical simulation, game development, and high-performance computing.

---

# Page: Ahead-of-Time Compilation

# Ahead-of-Time Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/taichi/aot/module.py](python/taichi/aot/module.py)
- [python/taichi/aot/utils.py](python/taichi/aot/utils.py)
- [python/taichi/graph/_graph.py](python/taichi/graph/_graph.py)
- [python/taichi/types/compound_types.py](python/taichi/types/compound_types.py)
- [python/taichi/types/ndarray_type.py](python/taichi/types/ndarray_type.py)
- [taichi/aot/graph_data.cpp](taichi/aot/graph_data.cpp)
- [taichi/aot/graph_data.h](taichi/aot/graph_data.h)
- [taichi/aot/module_data.h](taichi/aot/module_data.h)
- [taichi/program/graph_builder.cpp](taichi/program/graph_builder.cpp)
- [taichi/program/graph_builder.h](taichi/program/graph_builder.h)
- [tests/cpp/program/graph_test.cpp](tests/cpp/program/graph_test.cpp)
- [tests/python/test_aot.py](tests/python/test_aot.py)
- [tests/python/test_deprecation.py](tests/python/test_deprecation.py)
- [tests/python/test_function.py](tests/python/test_function.py)
- [tests/python/test_graph.py](tests/python/test_graph.py)

</details>



Taichi's Ahead-of-Time (AOT) compilation system enables developers to compile Taichi code in advance, then deploy it to run without the Python environment. This is particularly useful for deploying Taichi applications to production environments, mobile platforms, or embedding them in larger applications where the Python runtime might not be available or desirable.

## Overview

```mermaid
graph TD
    subgraph "Development Environment"
        PyCode["Python Taichi Code"]
        AOTModule["ti.aot.Module"]
        GraphBuilder["ti.graph.GraphBuilder"]
    end
    
    subgraph "Compilation Process"
        PyCode --> AOTModule
        PyCode --> GraphBuilder --> CompiledGraph["Compiled Graph"]
        CompiledGraph --> AOTModule
        AOTModule --> ModuleBuilder["AOT Module Builder"]
        ModuleBuilder --> FinalModule["Compiled Module/Archive"]
    end
    
    subgraph "Deployment Environment"
        FinalModule --> Runtime["Runtime System"]
        Runtime --> DeployedApp["Deployed Application"]
    end
```

The AOT compilation process separates the development phase from the execution phase. During development, Taichi kernels and computational graphs are defined and compiled into an AOT module. This module can then be saved or archived for later use in a deployment environment without Python.

Sources: [python/taichi/aot/module.py:66-87](), [python/taichi/graph/_graph.py:47-66]()

## Core Components

```mermaid
classDiagram
    class Module {
        +__init__(arch, caps)
        +add_field(name, field)
        +add_kernel(kernel_fn, template_args, name)
        +add_kernel_template(kernel_fn)
        +add_graph(name, graph)
        +save(filepath)
        +archive(filepath)
    }
    
    class KernelTemplate {
        +instantiate(**kwargs)
    }
    
    class GraphBuilder {
        +dispatch(kernel_fn, *args)
        +create_sequential()
        +append(node)
        +compile()
    }
    
    class Graph {
        +run(args)
    }
    
    Module --> KernelTemplate : uses
    Module ..> Graph : adds
    GraphBuilder --> Graph : creates
```

- **Module**: The main interface for AOT compilation that manages field and kernel compilation
- **KernelTemplate**: Handles template-based kernel instantiation with different parameters
- **GraphBuilder**: Constructs computational graphs for more complex execution patterns
- **Graph**: Represents a compiled computational graph that can be executed at runtime

Sources: [python/taichi/aot/module.py:66-253](), [python/taichi/graph/_graph.py:47-92]()

## Using the AOT Module

### Creating an AOT Module

```python
import taichi as ti

# Initialize Taichi with the target architecture
ti.init(arch=ti.cuda)

# Create an AOT module for the current architecture
m = ti.aot.Module()

# Alternatively, create an AOT module with specific device capabilities
m = ti.aot.Module(caps=[ti.DeviceCapability.spirv_has_float16])
```

Currently, AOT modules can only be compiled for the same architecture that is initialized with `ti.init()`. If you specify a different architecture, it will revert to the current one with a warning.

Sources: [python/taichi/aot/module.py:86-110]()

### Adding Fields

Fields must be added to the AOT module if they are used by kernels:

```python
# Define a field
x = ti.field(ti.f32, shape=(128, 128))

# Add the field to the AOT module
m.add_field("x", x)
```

Both scalar fields and matrix fields are supported. Each field added to the module must have a unique name.

Sources: [python/taichi/aot/module.py:113-148]()

### Adding Kernels

Kernels can be added directly to the AOT module:

```python
@ti.kernel
def compute(x: ti.template()):
    for i, j in x:
        x[i, j] = i + j

# Add the kernel to the AOT module
m.add_kernel(compute)
```

If your kernel takes template arguments, you can provide them during compilation:

```python
# Template arguments can be specified when adding the kernel
m.add_kernel(compute, template_args={"x": my_field})
```

Sources: [python/taichi/aot/module.py:150-176]()

### Working with Kernel Templates

For kernels with template parameters, you can use the `add_kernel_template` context manager to instantiate multiple versions:

```python
@ti.kernel
def template_kernel(a: ti.template(), value: ti.i32):
    for i in a:
        a[i] = value

# Add multiple instantiations of the same kernel template
with m.add_kernel_template(template_kernel) as kt:
    kt.instantiate(a=field1, value=42)
    kt.instantiate(a=field2, value=10)
```

This allows you to compile different versions of the same kernel for different field types or parameters.

Sources: [python/taichi/aot/module.py:20-64](), [python/taichi/aot/module.py:183-216]()

### Working with Computational Graphs

Computational graphs provide a way to define more complex data flow patterns:

```python
# Define symbolic arguments for the graph
sym_x = ti.graph.Arg(ti.graph.ArgKind.NDARRAY, "x", ti.f32, ndim=2)
sym_y = ti.graph.Arg(ti.graph.ArgKind.NDARRAY, "y", ti.f32, ndim=2)

# Create a graph builder
builder = ti.graph.GraphBuilder()

# Dispatch kernels to the graph
builder.dispatch(compute_kernel, sym_x)
builder.dispatch(post_process_kernel, sym_x, sym_y)

# Compile the graph
graph = builder.compile()

# Add the compiled graph to the AOT module
m.add_graph("my_computation", graph)
```

Graphs can also include sequential execution patterns using the `create_sequential` method, which ensures specific execution ordering.

Sources: [python/taichi/graph/_graph.py:47-66](), [python/taichi/aot/module.py:178-180]()

## Saving and Archiving AOT Modules

### Saving to a Directory

To save the compiled AOT module to a directory:

```python
# Save to a directory
m.save("/path/to/output_dir")
```

This will create a directory structure containing the compiled kernels, metadata, and other necessary files.

Sources: [python/taichi/aot/module.py:217-228]()

### Creating an Archive

To package all AOT artifacts into a single archive file:

```python
# Create a .tcm archive
m.archive("/path/to/output.tcm")
```

This creates a `.tcm` (Taichi Compiled Module) file that contains all necessary components for deployment.

Sources: [python/taichi/aot/module.py:229-252]()

## Metadata and Serialization

When an AOT module is saved, several files are generated:

1. **Compiled kernel files**: Contains the actual compiled code for each kernel
2. **metadata.json**: Contains information about the module's fields, kernels, and device capabilities
3. **__content__**: Lists the contents of the AOT module
4. **__version__**: Contains the Taichi version used to compile the module

The metadata.json file is particularly important as it contains the information needed to execute the compiled kernels:

```mermaid
graph TD
    Metadata["metadata.json"] --> Kernels["Kernels Information"]
    Metadata --> Fields["Fields Information"]
    Metadata --> DevCaps["Device Capabilities"]
    Metadata --> BufferInfo["Buffer Information"]
    
    Kernels --> Tasks["Tasks (Offloaded Kernels)"]
    Kernels --> Args["Kernel Arguments"]
    
    Tasks --> BufferBinds["Buffer Bindings"]
    Tasks --> TextureBinds["Texture Bindings"]
    
    Fields --> FieldData["Field Data (shape, type, etc.)"]
```

Sources: [taichi/aot/module_data.h:12-139]()

## Supported Argument Types

The AOT compilation system supports various argument types:

| Argument Type | Description | Construction in Graphs |
|---------------|-------------|------------------------|
| Scalar | Basic numeric types (i32, f32, etc.) | `ti.graph.Arg(ti.graph.ArgKind.SCALAR, "name", dtype)` |
| Ndarray | Multi-dimensional arrays | `ti.graph.Arg(ti.graph.ArgKind.NDARRAY, "name", dtype, ndim)` |
| Matrix | Vector/matrix types | `ti.graph.Arg(ti.graph.ArgKind.MATRIX, "name", ti.types.matrix(n, m, dtype))` |
| Texture | Read-only textures | `ti.graph.Arg(ti.graph.ArgKind.TEXTURE, "name", ndim=2)` |
| RWTexture | Read-write textures | `ti.graph.Arg(ti.graph.ArgKind.RWTEXTURE, "name", ndim=2, fmt=ti.Format.r32f)` |

Sources: [python/taichi/graph/_graph.py:93-262](), [taichi/aot/graph_data.h:24-102]()

## Runtime Execution of Compiled Graphs

Compiled graphs can be executed directly within Python using the `run` method:

```python
# Create ndarrays for input/output
x = ti.ndarray(ti.f32, shape=(128, 128))
y = ti.ndarray(ti.f32, shape=(128, 128))

# Run the compiled graph
graph.run({"x": x, "y": y})
```

This dispatches the graph's kernels with the specified arguments. The runtime system handles matching argument types and dimensions with the expected values from the graph definition.

Sources: [python/taichi/graph/_graph.py:68-90](), [taichi/aot/graph_data.cpp:13-39]()

## Device Capabilities

When creating an AOT module, you can specify required device capabilities:

```python
# Create a module with specific device capabilities
m = ti.aot.Module(
    ti.vulkan,
    caps=[
        ti.DeviceCapability.spirv_has_float16,
        ti.DeviceCapability.spirv_has_atomic_float16_minmax,
    ]
)
```

These capabilities are stored in the metadata and checked when the module is loaded, ensuring compatibility with the target device.

Sources: [tests/python/test_aot.py:614-637]()

## Example: Complete AOT Workflow

Here's a complete example demonstrating the AOT compilation workflow:

```python
import taichi as ti

# Initialize Taichi
ti.init(arch=ti.cuda)

# Define fields
x = ti.field(ti.f32, shape=(128, 128))
y = ti.field(ti.f32, shape=(128, 128))

# Define a kernel
@ti.kernel
def compute(scale: ti.f32):
    for i, j in x:
        y[i, j] = x[i, j] * scale

# Create an AOT module
m = ti.aot.Module()

# Add fields and kernel
m.add_field("x", x)
m.add_field("y", y)
m.add_kernel(compute)

# Save the module
m.save("./my_aot_module")

# Alternatively, create a graph
builder = ti.graph.GraphBuilder()
sym_x = ti.graph.Arg(ti.graph.ArgKind.NDARRAY, "x", ti.f32, ndim=2)
sym_y = ti.graph.Arg(ti.graph.ArgKind.NDARRAY, "y", ti.f32, ndim=2)
sym_scale = ti.graph.Arg(ti.graph.ArgKind.SCALAR, "scale", ti.f32)

# Dispatch the kernel to the graph
builder.dispatch(compute, sym_scale)

# Compile the graph
graph = builder.compile()

# Add the graph to the module
m.add_graph("compute_graph", graph)

# Archive the module
m.archive("./my_aot_module.tcm")
```

## Limitations and Considerations

1. **Architecture compatibility**: Currently, AOT modules must be compiled and executed on the same architecture type (e.g., CUDA, Metal, Vulkan).

2. **Sparse data structures**: AOT compilation currently only supports dense fields. Attempting to add non-dense fields will result in an error.

3. **Memory management**: The runtime is responsible for allocating and managing memory for fields and temporary buffers.

4. **Version compatibility**: The AOT module contains version information to ensure compatibility with the runtime.

Sources: [tests/python/test_aot.py:120-133](), [python/taichi/aot/module.py:95-103]()

## Conclusion

Ahead-of-Time compilation in Taichi provides a powerful way to separate the development and deployment phases of your application. By compiling Taichi code in advance, you can deploy it to environments without Python or integrate it into larger applications. The system supports a wide range of data types and computational patterns, making it flexible enough for most real-world applications.

The AOT module system, combined with the computational graph API, allows you to define complex workflows that can be optimized and executed efficiently in production environments.

---

# Page: Automatic Differentiation

# Automatic Differentiation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/taichi/ad/_ad.py](python/taichi/ad/_ad.py)
- [taichi/transforms/auto_diff.cpp](taichi/transforms/auto_diff.cpp)
- [taichi/transforms/reverse_segments.cpp](taichi/transforms/reverse_segments.cpp)
- [tests/python/test_ad_atomic_fwd.py](tests/python/test_ad_atomic_fwd.py)
- [tests/python/test_ad_basics_fwd.py](tests/python/test_ad_basics_fwd.py)
- [tests/python/test_ad_for.py](tests/python/test_ad_for.py)
- [tests/python/test_ad_for_fwd.py](tests/python/test_ad_for_fwd.py)
- [tests/python/test_ad_global_data_access_rule_checker.py](tests/python/test_ad_global_data_access_rule_checker.py)
- [tests/python/test_ad_if_fwd.py](tests/python/test_ad_if_fwd.py)
- [tests/python/test_ad_ndarray.py](tests/python/test_ad_ndarray.py)

</details>



Automatic Differentiation (AD) in Taichi enables the automatic computation of gradients, which is essential for optimization problems, machine learning, and physics simulations. This document explains how Taichi implements both reverse-mode and forward-mode automatic differentiation, their underlying mechanisms, and how to use them in your code.

## Overview

Taichi's AD system transforms programs to automatically compute gradients of specified outputs with respect to inputs. It supports two primary modes of operation:

```mermaid
flowchart TB
    subgraph "Taichi AD System"
        direction LR
        RevMode["Reverse Mode (Tape)"]
        FwdMode["Forward Mode (FwdMode)"]
        RevMode --> GradCompute["Gradient Computation"]
        FwdMode --> GradCompute
    end
    
    User["User Code"] --> TaichiProgram["Taichi Program"]
    TaichiProgram --> RevMode
    TaichiProgram --> FwdMode
    GradCompute --> GradResults["Gradient Results"]
```

Sources: [python/taichi/ad/_ad.py:139-276](), [python/taichi/ad/_ad.py:418-518]()

### Reverse Mode vs Forward Mode

```mermaid
flowchart LR
    subgraph "Reverse Mode (ti.ad.Tape)"
        direction TB
        Forward["Forward Pass"] --> Store["Store Computation History"]
        Store --> Backward["Backward Pass"]
        Backward --> Gradients["∂Loss/∂Inputs"]
    end
    
    subgraph "Forward Mode (ti.ad.FwdMode)"
        direction TB
        FwdComputation["Computation"] --> DualValues["Dual Value Computation"]
        DualValues --> DirectionalDerivs["Directional Derivatives"]
    end
```

1. **Reverse Mode** (`ti.ad.Tape`):
   - Computes gradients of one scalar output with respect to many inputs efficiently
   - Better for deep learning and optimization where you have one loss and many parameters
   - Records computation during the forward pass to calculate gradients backward

2. **Forward Mode** (`ti.ad.FwdMode`):
   - Computes directional derivatives of many outputs with respect to one input
   - Better for calculating Jacobian-vector products
   - Computes derivatives during the forward computation using dual numbers

Sources: [python/taichi/ad/_ad.py:139-276](), [python/taichi/ad/_ad.py:418-518]()

## Core Concepts

### Independent Blocks

A fundamental concept in Taichi's AD implementation is Independent Blocks (IBs). These are code blocks (typically loop bodies) where:

1. Iterations are independent of previous iterations
2. Iterations are independent of outer scopes
3. No local load/store operations to allocas outside the block

```mermaid
flowchart TD
    subgraph "Independent Block Identification"
        Code["Taichi IR Block"] --> IBIdentifier["IdentifyIndependentBlocks"]
        IBIdentifier --> IBJudger["IndependentBlocksJudger"]
        IBJudger --> IBCleaner["DuplicateIndependentBlocksCleaner"]
        IBCleaner --> IBs["Independent Blocks Set"]
    end
    
    subgraph "Block Types"
        IB1["Smallest IB: Inner loops with no global reads/writes"]
        IB2["Regular IB: No dependencies on outer scope"]
        NonIB["Non-IB: Has dependencies on outer scope"]
    end
    
    IBs --> MakeAdjoint["MakeAdjoint Transformation"]
```

The system uses these blocks to determine how to apply AD transformations:
- For reverse mode (adjoint calculation): IBs are processed in place
- For outer loops: Loop orders are reversed

Sources: [taichi/transforms/auto_diff.cpp:226-333](), [taichi/transforms/auto_diff.cpp:38-178]()

### AD Stacks

To handle local variables during reverse-mode AD, Taichi uses AD stacks:

```mermaid
flowchart LR
    subgraph "Forward Pass"
        LocalVar["Local Variable"] --> AdStackAllocaStmt["AdStackAllocaStmt"]
        AdStackAllocaStmt --> AdStackPushStmt["AdStackPushStmt"]
    end
    
    subgraph "Backward Pass"
        AdStackLoadTopStmt["AdStackLoadTopStmt"] --> GradComputation["Gradient Computation"]
    end
    
    AdStackPushStmt --- Storage["Stack Storage"] --- AdStackLoadTopStmt
```

These stacks save values during forward computation that are needed during the backward pass, especially important for:
- Local variables modified inside loops
- Non-linear operations that require intermediate values
- Variables used in control flow statements

The `AdStackAllocaJudger` class determines which variables need stacks by analyzing their usage patterns.

Sources: [taichi/transforms/auto_diff.cpp:407-521](), [taichi/transforms/auto_diff.cpp:699-910]()

## Using Reverse Mode AD (Tape)

The `Tape` class provides a context manager for reverse-mode AD:

```python
x = ti.field(float, shape=N, needs_grad=True)
loss = ti.field(float, shape=(), needs_grad=True)

@ti.kernel
def compute_loss():
    for i in x:
        loss[None] += x[i] ** 2

with ti.ad.Tape(loss=loss):
    compute_loss()
    
# After this, x.grad contains the gradient of loss with respect to x
```

The `Tape` context:
1. Clears gradients when entered
2. Captures kernel calls within the context
3. Computes gradients by running adjoint kernels in reverse order
4. Sets loss.grad to 1.0 to start backpropagation

Sources: [python/taichi/ad/_ad.py:139-276]()

### Implementation Flow

```mermaid
flowchart TD
    subgraph "Reverse Mode AD Implementation"
        direction TB
        TapeEnter["Tape.__enter__"] --> ClearGrads["clear_all_gradients()"]
        ClearGrads --> TapeInsert["Tape.insert captures kernels"]
        TapeInsert --> TapeExit["Tape.__exit__"]
        TapeExit --> GradCalc["Tape.grad()"]
        GradCalc --> SetLossGrad["loss.grad.fill(1.0)"]
        SetLossGrad --> ReverseCall["Call func.grad(*args) in reverse order"]
    end
    
    subgraph "Kernel Gradient Generation"
        IdentifyIBs["IdentifyIndependentBlocks"] --> MakeAdjoint["MakeAdjoint"]
        MakeAdjoint --> RevOuterLoops["ReverseOuterLoops"]
        RevOuterLoops --> SSA2Local["PromoteSSA2LocalVar"]
        SSA2Local --> ReplaceStacks["ReplaceLocalVarWithStacks"]
    end
    
    TapeInsert -.- IdentifyIBs
```

The transformation process:
1. Identify independent blocks in the kernel
2. Generate adjoint code for each independent block
3. Reverse the order of outer loops
4. Promote SSA variables to local variables
5. Replace local variables with AD stack operations

Sources: [taichi/transforms/auto_diff.cpp:1159-1617](), [python/taichi/ad/_ad.py:139-276](), [taichi/transforms/auto_diff.cpp:226-333]()

## Using Forward Mode AD (FwdMode)

The `FwdMode` class provides forward-mode AD:

```python
x = ti.field(float, shape=N, needs_dual=True)
y = ti.field(float, shape=(), needs_dual=True)

@ti.kernel
def compute_y():
    for i in x:
        y[None] += x[i] ** 2

# Seed specifies the direction for directional derivative
with ti.ad.FwdMode(loss=y, param=x, seed=[1.0 for _ in range(N)]):
    compute_y()
    
# After this, y.dual contains the directional derivative
```

The `FwdMode` context:
1. Sets seed values for the parameters' dual parts
2. Transforms kernels to compute dual values during forward computation 
3. Computes directional derivatives based on the seed

```mermaid
flowchart TD
    subgraph "Forward Mode AD Implementation"
        direction TB
        FwdModeEnter["FwdMode.__enter__"] --> ClearDuals["clear_all_gradients(SNodeGradType.DUAL)"]
        ClearDuals --> SetSeed["Set param.dual = seed"]
        SetSeed --> FwdModeInsert["FwdMode.insert captures kernels"]
        FwdModeInsert --> SetAutoMode["Set kernel.autodiff_mode = AutodiffMode.FORWARD"]
        SetAutoMode --> KernelExec["Execute kernels with dual computation"]
        KernelExec --> FwdModeExit["FwdMode.__exit__"]
        FwdModeExit --> ClearSeed["clear_seed()"]
        ClearSeed --> RecoverKernels["recover_kernels()"]
    end
```

Forward mode AD works by:
1. Allocating dual fields for all variables that need derivatives
2. Setting the seed values in the parameter's dual field
3. Computing both primal and dual values simultaneously during execution
4. Storing directional derivatives in the loss's dual field

Sources: [python/taichi/ad/_ad.py:418-518](), [tests/python/test_ad_basics_fwd.py]()

## Customizing Gradient Computation

Taichi provides decorators to customize gradient computation:

### 1. `grad_replaced` and `grad_for`

These decorators allow defining custom gradient functions:

```python
@ti.ad.grad_replaced
def custom_func(x):
    # Forward computation
    some_kernel(x)

@ti.ad.grad_for(custom_func)
def custom_func_grad(x):
    # Custom gradient implementation
    compute_grad(x)
```

The `grad_replaced` decorator:
1. Marks a function to use a custom gradient implementation
2. Captures the function call in the Tape context
3. Sets `func.grad` to the custom gradient function

The `grad_for` decorator:
1. Associates a custom gradient function with a primal function
2. Verifies that the primal function is decorated with `grad_replaced`
3. Sets the primal function's `grad` attribute to the decorated function

### 2. `no_grad`

Skips gradient computation for a function:

```python
@ti.ad.no_grad
def preprocessing(x):
    # This function won't have gradients calculated
    process(x)
```

The `no_grad` decorator:
1. Marks a function to be excluded from gradient computation
2. Still captures the function call in the Tape context
3. Sets `func.grad` to an empty placeholder function

Sources: [python/taichi/ad/_ad.py:302-376](), [python/taichi/ad/_ad.py:378-415]()

## Implementation Details

### Independent Block Analysis

```mermaid
flowchart TD
    subgraph "Independent Block Analysis Flow"
        direction TB
        Code["IR Block"] --> IdentifyIB["IdentifyIndependentBlocks::run"]
        IdentifyIB --> VisitLoop["visit_loop_body"]
        VisitLoop --> IBJudger["IndependentBlocksJudger::run"]
        IBJudger --> IBMetaData["IndependentBlockMetaData"]
        IBMetaData --> IBCheck{{"is_ib?"}}
        IBCheck -->|Yes| SmallestCheck{{"is_smallest_ib?"}}
        IBCheck -->|No| ParentIB["Add parent_block to IBs"]
        
        SmallestCheck -->|Yes| MarkSmallest["Add to independent_blocks_"]
        SmallestCheck -->|No| MarkIB["current_ib_ = block"]
        
        MarkIB --> RecursiveAnalysis["block->accept(this)"]
        MarkSmallest --> SortIBs["Sort IBs by depth"]
        RecursiveAnalysis --> SortIBs
        ParentIB --> SortIBs
        SortIBs --> CleanupIB["DuplicateIndependentBlocksCleaner::run"]
        CleanupIB --> FinalIBs["Final Independent Blocks Set"]
    end
```

The `IdentifyIndependentBlocks` class analyzes the IR to find blocks that can be processed independently:
1. Traverses the IR tree to find loop bodies
2. Uses `IndependentBlocksJudger` to determine if a block is an independent block
3. Classifies blocks as "smallest IB" if they have no global operations or are innermost loops
4. Sorts IBs by depth and removes duplicates with `DuplicateIndependentBlocksCleaner`

Sources: [taichi/transforms/auto_diff.cpp:238-333](), [taichi/transforms/auto_diff.cpp:59-178](), [taichi/transforms/auto_diff.cpp:182-223]()

### MakeAdjoint Transformation

```mermaid
flowchart TD
    subgraph "MakeAdjoint Transformation"
        direction TB
        IR["IR Block"] --> FindIBs["IdentifyIndependentBlocks::run"]
        FindIBs --> IBs["Independent Blocks Set"]
        IBs --> ReverseLoops["ReverseOuterLoops::run"]
        ReverseLoops --> ForEachIB["For each Independent Block"]
        ForEachIB --> PromoteVars["PromoteSSA2LocalVar::run"]
        PromoteVars --> ReplaceVars["ReplaceLocalVarWithStacks::run"]
        ReplaceVars --> RegulateStmts["RegulateTensorTypedStatements::run"]
        RegulateStmts --> TransformedIR["Transformed IR with Adjoint Code"]
    end
    
    subgraph "Statement Transformation"
        UnaryOp["UnaryOpStmt"] --> AdjointUnary["Generate adjoint for unary op"]
        BinaryOp["BinaryOpStmt"] --> AdjointBinary["Generate adjoint for binary op"]
        AtomicOp["AtomicOpStmt"] --> AdjointAtomic["Generate adjoint for atomic op"]
        GlobalLoad["GlobalLoadStmt"] --> AdjointLoad["Generate adjoint for global load"]
        GlobalStore["GlobalStoreStmt"] --> AdjointStore["Generate adjoint for global store"]
    end
```

The `MakeAdjoint` class transforms each independent block to compute gradients:
1. Processes each statement in the block
2. Generates adjoint code for mathematical operations
3. Handles special cases for control flow and non-linear operations
4. Uses AD stacks to store intermediate values needed for gradient computation

Sources: [taichi/transforms/auto_diff.cpp:1160-1617](), [taichi/transforms/auto_diff.cpp:950-1158]()

### AD Stack Implementation

```mermaid
flowchart LR
    subgraph "Forward Pass with AD Stacks"
        AllocaStmt["AllocaStmt"] --> AdStackAllocaStmt["AdStackAllocaStmt"]
        LocalVar["Local Variable"] --> LocalStoreStmt["LocalStoreStmt"]
        LocalStoreStmt --> AdStackPushStmt["AdStackPushStmt"]
        AdStackPushStmt --> Stack["AD Stack Storage"]
    end
    
    subgraph "Backward Pass with AD Stacks"
        Stack --> AdStackLoadTopStmt["AdStackLoadTopStmt"]
        AdStackLoadTopStmt --> GradCompute["Compute Gradient"]
        GradCompute --> UpdateGrad["Update Gradient Variables"]
    end
```

The `ReplaceLocalVarWithStacks` class transforms local variable operations to use AD stacks:
1. Identifies which variables need stacks using `AdStackAllocaJudger`
2. Replaces `AllocaStmt` with `AdStackAllocaStmt`
3. Replaces `LocalStoreStmt` with `AdStackPushStmt`
4. Replaces `LocalLoadStmt` with `AdStackLoadTopStmt`
5. Handles special cases for tensor-typed variables

Sources: [taichi/transforms/auto_diff.cpp:407-521](), [taichi/transforms/auto_diff.cpp:699-910]()

## Validation and Debugging

### Gradient Checking

The `Tape` can perform gradient checking to validate that analytical gradients match numerical approximations:

```python
# Enable gradient checking for x
with ti.ad.Tape(loss=loss, grad_check=[x]):
    compute_loss()
```

The checker:
1. Computes analytical gradients using AD
2. Approximates gradients numerically using finite differences
3. Compares the results and raises errors if they don't match

Sources: [python/taichi/ad/_ad.py:24-108]()

### Global Data Access Rule Validation

When using `validation=True`, Taichi checks the global data access rule during AD:

```python
with ti.ad.Tape(loss=loss, validation=True):
    compute_loss()
```

This ensures that global data accesses follow patterns that allow correct gradient computation.

Sources: [tests/python/test_ad_global_data_access_rule_checker.py]()

## Limitations and Best Practices

- Ensure fields that need gradients have `needs_grad=True`
- Be cautious with control flow that depends on intermediate results
- For complex operations, consider using custom gradients
- Use validation and gradient checking for debugging
- For kernels with large for-loops, you may need to adjust `ad_stack_size`

## Examples

The system has been tested with various computational patterns:

- Basic operations (add, multiply, etc.)
- Complex control flow with if statements
- Nested loops with complex dependencies
- Reduction operations
- Local variable modifications within loops

Sources: [tests/python/test_ad_basics_fwd.py](), [tests/python/test_ad_if_fwd.py](), [tests/python/test_ad_for.py](), [tests/python/test_ad_ndarray.py]()

---

# Page: Graphical User Interface

# Graphical User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [taichi/python/export_visual.cpp](taichi/python/export_visual.cpp)

</details>



This document provides a technical overview of Taichi's built-in GUI system (`ti.GUI`), which enables visualization of simulation results, interactive debugging, and creation of simple user interfaces. The GUI system offers lightweight rendering capabilities and basic UI controls without requiring external dependencies.

For information about visualization using external libraries or advanced graphics programming, see [Advanced Features](#6).

## 1. GUI System Architecture

Taichi's GUI system consists of several core components that work together to provide visualization and interaction capabilities.

### GUI System Class Diagram

```mermaid
classDiagram
    class "GUI" {
        Canvas* canvas
        std::string window_name
        Vector2 cursor_pos
        std::vector<KeyEvent> key_events
        std::vector<std::unique_ptr<float>> widget_values
        bool should_close
        +update()
        +screenshot(std::string)
        +get_canvas() Canvas*
        +has_key_event() bool
        +get_key_event_head() KeyEvent
        +pop_key_event_head()
        +get_cursor_pos() Vector2
    }
    
    class "Canvas" {
        Image img
        +clear(uint32)
        +rect(Vector2, Vector2)
        +path(Vector2, Vector2) Line&
        +path_single(Vector2[], int, float, int)
        +paths_batched(Vector2[], int, float, int)
        +circle(Vector2) Circle&
        +circle_single(Vector2, float, int)
        +circles_batched(Vector2[], float[], int[], int)
        +text(Vector2, std::string)
    }
    
    class "Line" {
        +finish()
        +radius(float) Line&
        +color(int) Line&
        +close() Line&
    }
    
    class "Circle" {
        +finish()
        +radius(float) Circle&
        +color(int) Circle&
    }
    
    class "KeyEvent" {
        Type type
        std::string key
        Vector2 pos
        Vector2 delta
    }
    
    "GUI" --> "Canvas" : contains
    "Canvas" --> "Line" : creates
    "Canvas" --> "Circle" : creates
    "GUI" --> "KeyEvent" : manages
```

The GUI system consists of the following main classes:
- **GUI**: Manages the window, event handling, and widgets
- **Canvas**: Provides drawing operations for shapes and text
- **Line** and **Circle**: Represent drawable geometric primitives
- **KeyEvent**: Encapsulates mouse and keyboard input events

Sources: [taichi/python/export_visual.cpp:13-110]()

## 2. Creating and Managing a GUI Window

### 2.1 Basic Window Creation

Creating a GUI window in Taichi is straightforward. The basic process involves initializing a `GUI` object with appropriate parameters and then using its canvas for drawing operations.

### GUI Initialization and Usage Flow

```mermaid
sequenceDiagram
    participant "User Code" as UC
    participant "GUI" as GUI
    participant "Canvas" as Canvas
    
    UC->>GUI: "GUI(title, res=(width, height))"
    GUI->>Canvas: "Initialize canvas"
    UC->>GUI: "get_canvas()"
    GUI-->>UC: "Canvas reference"
    UC->>Canvas: "Drawing operations"
    UC->>GUI: "update()"
    GUI->>Canvas: "Render canvas to window"
```

#### Example Usage:

```python
import taichi as ti
ti.init()

gui = ti.GUI("Window Title", res=(640, 480))
canvas = gui.get_canvas()

while not gui.should_close:
    # Draw on canvas here
    gui.update()
```

The `GUI` constructor takes the following parameters:
- `name`: Window title (string)
- `res`: Resolution as tuple (width, height)
- Optional parameters for fullscreen, vsync, and other window properties

Sources: [taichi/python/export_visual.cpp:27-32](), [taichi/python/export_visual.cpp:84]()

### 2.2 Window Properties and Controls

The GUI class provides several properties and methods to control the window behavior:

- `window_name`: The title of the window
- `should_close`: Boolean flag to indicate if the window should close
- `frame_delta_limit`: Controls frame rate by limiting the time between frames
- `screenshot(filename)`: Captures the current window contents as an image

Sources: [taichi/python/export_visual.cpp:29-30](), [taichi/python/export_visual.cpp:44](), [taichi/python/export_visual.cpp:83]()

## 3. Drawing Operations

### 3.1 Canvas and Drawing Primitives

The `Canvas` class provides methods for drawing various geometric primitives and text. The system supports both individual shape drawing and batched drawing for better performance.

### Canvas Drawing API

```mermaid
flowchart TD
    subgraph "Canvas_Drawing_API"
        clear["clear(color)"] --> primitives["Drawing_Primitives"]
        primitives --> single["Single_Element_Drawing"]
        primitives --> batched["Batched_Drawing"]
        
        single --> rect["rect(start, end)"]
        single --> path["path(start, end)"]
        single --> circle["circle(pos)"]
        single --> text["text(pos, content)"]
        single --> path_single["path_single(vertices[], count, radius, color)"]
        single --> circle_single["circle_single(pos, radius, color)"]
        single --> triangle_single["triangle_single(a, b, c, color)"]
        
        batched --> paths_batched["paths_batched(vertices[], count, radius, color)"]
        batched --> triangles_batched["triangles_batched(vertices[], count, color)"]
        batched --> circles_batched["circles_batched(centers[], radii[], colors[], count)"]
    end
```

#### Drawing Primitives:

- **Lines**: Created with `canvas.path(start, end)`, customizable with `radius()` and `color()`
- **Circles**: Created with `canvas.circle(center)`, customizable with `radius()` and `color()`
- **Rectangles**: Created with `canvas.rect(min_corner, max_corner)`
- **Text**: Rendered with `canvas.text(pos, content)`
- **Triangles**: Created with `canvas.triangle_single(a, b, c, color)`

Each primitive has both single-element and batched drawing methods for efficiency.

Sources: [taichi/python/export_visual.cpp:85-99](), [taichi/python/export_visual.cpp:100-110]()

### 3.2 Batched Drawing

For better performance when drawing many shapes, the Canvas class provides batched drawing methods:

- `paths_batched(vertices)`: Draw multiple lines at once
- `triangles_batched(vertices)`: Draw multiple triangles at once
- `circles_batched(data)`: Draw multiple circles at once

Sources: [taichi/python/export_visual.cpp:92-95]()

## 4. Event Handling

The GUI system provides event handling for keyboard and mouse input through the `KeyEvent` class.

### Event Handling System

```mermaid
flowchart LR
    subgraph "KeyEvent_Types"
        move["KeyEvent.EType.Move"]
        press["KeyEvent.EType.Press"]
        release["KeyEvent.EType.Release"]
    end
    
    subgraph "KeyEvent_Structure"
        type["type: Type"]
        key["key: std::string"]
        pos["pos: Vector2"]
        delta["delta: Vector2"]
    end
    
    subgraph "GUI_Event_Methods"
        has_event["has_key_event()"]
        wait_event["wait_key_event()"]
        get_head["get_key_event_head()"]
        pop_head["pop_key_event_head()"]
        get_pos["get_cursor_pos()"]
    end
    
    KeyEvent["KeyEvent"] --> type
    KeyEvent --> key
    KeyEvent --> pos
    KeyEvent --> delta
    
    KeyEvent --> move
    KeyEvent --> press
    KeyEvent --> release
    
    GUI["GUI"] --> has_event
    GUI --> wait_event
    GUI --> get_head
    GUI --> pop_head
    GUI --> get_pos
```

### 4.1 Key Event Structure

A `KeyEvent` contains the following information:
- `type`: The type of event (move, press, release)
- `key`: The key that was pressed (for keyboard events)
- `pos`: The position of the cursor
- `delta`: The movement delta for move events

### 4.2 Event Handling Methods

The `GUI` class provides several methods for handling events:
- `has_key_event()`: Checks if there are any events in the queue
- `wait_key_event()`: Waits for an event
- `get_key_event_head()`: Gets the oldest event without removing it
- `pop_key_event_head()`: Gets and removes the oldest event
- `get_cursor_pos()`: Gets the current cursor position

#### Example Event Loop:

```python
while not gui.should_close:
    if gui.has_key_event():
        e = gui.get_key_event_head()
        if e.key == 'Escape':
            gui.should_close = True
        gui.pop_key_event_head()
        
    # Draw operations
    gui.update()
```

Sources: [taichi/python/export_visual.cpp:18-26](), [taichi/python/export_visual.cpp:78-82]()

## 5. Widget System

The GUI system includes basic widgets for creating interactive interfaces. Widgets are managed through the `GUI` class and provide a way to create controls like sliders, labels, and buttons.

### Widget System Architecture

```mermaid
flowchart TD
    subgraph "GUI_Widget_System"
        widget_values["widget_values: std::vector<std::unique_ptr<float>>"]
    end
    
    subgraph "Widget_Types"
        slider["Slider"]
        label["Label"]
        button["Button"]
    end
    
    subgraph "Widget_Methods"
        make_slider["make_slider(text, init_value, minimum, maximum, step)"]
        make_label["make_label(text, init_value)"]
        make_button["make_button(text, event_name)"]
        get_value["get_widget_value(widget_id)"]
        set_value["set_widget_value(widget_id, value)"]
    end
    
    GUI["GUI"] --> widget_values
    GUI --> make_slider
    GUI --> make_label
    GUI --> make_button
    GUI --> get_value
    GUI --> set_value
    
    make_slider --> slider
    make_label --> label
    make_button --> button
    
    slider --> widget_values
    label --> widget_values
    
    widget_values --> get_value
    widget_values --> set_value
```

### 5.1 Available Widgets

- **Sliders**: Created with `gui.make_slider(text, init_value, min, max, step)`
- **Labels**: Created with `gui.make_label(text, value)`
- **Buttons**: Created with `gui.make_button(text, event_name)`

Each widget creation method returns a widget ID that can be used to access or modify the widget later.

### 5.2 Widget Values

Widget values can be retrieved and modified using:
- `gui.get_widget_value(widget_id)`: Gets the current value of a widget
- `gui.set_widget_value(widget_id, value)`: Sets the value of a widget

#### Example Widget Usage:

```python
# Create a slider widget
slider_id = gui.make_slider('Speed', 0.5, 0.0, 1.0, 0.01)

# Create a label widget
label_id = gui.make_label('Frame', 0)

# Create a button
gui.make_button('Reset', 'reset')

# Later, update widget values
gui.set_widget_value(label_id, frame_count)
speed = gui.get_widget_value(slider_id)
```

Sources: [taichi/python/export_visual.cpp:45-76]()

## 6. Image I/O

Taichi provides functionality for reading and writing images for visualization and result saving.

### Image I/O System

```mermaid
flowchart LR
    subgraph "Image_IO_Functions"
        imread["imread(filename, comp)"]
        imwrite["imwrite(filename, ptr, resx, resy, comp)"]
        imfree["imfree(ptr)"]
    end
    
    subgraph "GUI_Image_Methods"
        set_img["set_img(ptr)"]
        get_img["get_img(ptr)"]
        screenshot["screenshot(filename)"]
    end
    
    subgraph "Supported_Formats"
        png["PNG"]
        bmp["BMP"]
        jpg["JPG"]
    end
    
    imread --> png
    imread --> bmp
    imread --> jpg
    
    imwrite --> png
    imwrite --> bmp
    imwrite --> jpg
    
    GUI["GUI"] --> set_img
    GUI --> get_img
    GUI --> screenshot
    
    screenshot --> imwrite
```

### 6.1 Image Reading and Writing

The image I/O functions are exposed through the Taichi API:

- `ti.imwrite(filename, ptr, resx, resy, comp)`: Writes image data to a file
- `ti.imread(filename, comp)`: Reads an image file into memory
- `ti.imfree(ptr)`: Frees memory allocated by image loading (internal use)

The `GUI` class provides methods for working with images:
- `gui.set_img(ptr)`: Sets the GUI canvas image from a memory pointer
- `gui.get_img(ptr)`: Gets the GUI canvas image to a memory pointer
- `gui.screenshot(filename)`: Captures the current window contents as an image

### 6.2 Supported Image Formats

- **PNG**: Supports 1, 3, or 4 channels (grayscale, RGB, RGBA)
- **BMP**: Supports 1 or 3 channels (grayscale, RGB)
- **JPG**: Supports 1 or 3 channels (grayscale, RGB) with lossy compression

Sources: [taichi/python/export_visual.cpp:32-44](), [taichi/python/export_visual.cpp:111-113]()

## 7. Integration with Taichi Fields

The GUI system seamlessly integrates with Taichi fields and arrays, allowing direct visualization of simulation data.

### Field Visualization Flow

```mermaid
sequenceDiagram
    participant "Taichi Field" as Field
    participant "NumPy Array" as NumPy
    participant "GUI" as GUI
    participant "Canvas" as Canvas
    
    Field->>NumPy: "to_numpy()"
    NumPy->>GUI: "set_image(img)"
    GUI->>Canvas: "Update canvas.img"
    GUI->>GUI: "update()"
    GUI->>Canvas: "Render to window"
```

### 7.1 Visualizing Taichi Fields

Taichi fields can be visualized by:
1. Converting fields to numpy arrays if necessary
2. Setting the image data on the canvas
3. Updating the GUI to display the data

```python
import taichi as ti
import numpy as np

ti.init()

n = 512
pixels = ti.field(dtype=ti.f32, shape=(n, n))

# Initialize a GUI with the same resolution as the field
gui = ti.GUI("Field Visualization", res=(n, n))

@ti.kernel
def paint():
    for i, j in pixels:
        pixels[i, j] = ti.sin(0.1 * i) * ti.sin(0.1 * j)

while not gui.should_close:
    paint()
    
    # Convert field to numpy array and set as GUI image
    img = pixels.to_numpy()
    gui.set_image(img)
    gui.update()
```

The `set_image` method internally uses the `set_img` method to transfer data from the numpy array to the GUI canvas.

Sources: [taichi/python/export_visual.cpp:32-43]()

## 8. Performance Considerations

For optimal GUI performance, consider these guidelines:

### Performance Optimization Techniques

```mermaid
flowchart TD
    subgraph "GUI_Performance_Optimizations"
        batched["Use batched drawing APIs"]
        resolution["Optimize resolution"]
        state_changes["Minimize state changes"]
        update_freq["Control update frequency"]
        data_types["Use appropriate data types"]
    end
    
    batched --> paths_batched["paths_batched()"]
    batched --> triangles_batched["triangles_batched()"]
    batched --> circles_batched["circles_batched()"]
    
    resolution --> res_param["GUI(res=(width, height))"]
    
    state_changes --> color_once["Set color once for multiple shapes"]
    state_changes --> radius_once["Set radius once for multiple shapes"]
    
    update_freq --> frame_delta["frame_delta_limit"]
    
    data_types --> numpy_types["Match numpy dtypes with GUI expectations"]
```

1. **Use batched drawing** for multiple shapes of the same type instead of drawing them individually
   - `canvas.paths_batched()` instead of multiple `canvas.path()`
   - `canvas.triangles_batched()` instead of multiple `canvas.triangle_single()`
   - `canvas.circles_batched()` instead of multiple `canvas.circle()`

2. **Reduce resolution** when high-resolution visualization is not necessary
   - Set appropriate `res` parameter in GUI constructor

3. **Minimize state changes** (like changing colors or radius) between drawing operations
   - Group drawing operations by color and radius

4. **Update the GUI at an appropriate frequency**, not necessarily every program step
   - Use `frame_delta_limit` to control frame rate

5. **Use appropriate data types** when transferring data between Taichi fields and the GUI
   - Ensure numpy arrays have the correct dtype for GUI consumption

Sources: [taichi/python/export_visual.cpp:29](), [taichi/python/export_visual.cpp:91-96]()

## 9. Limitations

The Taichi GUI system has some limitations to be aware of:

1. It's designed for visualization and simple UI, not for high-performance graphics or complex interfaces
2. Widget customization is limited compared to dedicated UI libraries
3. Text rendering capabilities are basic
4. 3D visualization is not directly supported

For more advanced visualization needs, consider integrating with specialized libraries like matplotlib, pyqtgraph, or other external visualization tools.

Sources: [taichi/python/export_visual.cpp:12-110]()

---

# Page: Template Programming

# Template Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/python/test_immediate_layout.py](tests/python/test_immediate_layout.py)
- [tests/python/test_kernel_templates.py](tests/python/test_kernel_templates.py)

</details>



## Purpose and Scope

Template Programming in Taichi allows you to write generic, reusable kernels and functions that can operate on different data types and structures. This enables more flexible code with less duplication. This document explains the template mechanism in Taichi, how to define and use template parameters in kernels and functions, and best practices for effective template programming.

For information about kernel functions in general, see [Kernels and Functions](#2.4).

## What is Template Programming?

Template programming in Taichi provides a way to write kernels and functions that aren't bound to specific data types or structures at definition time. Instead, the actual types are determined when the kernel or function is called. This is similar to templates in C++ or generics in other languages.

```mermaid
flowchart LR
    TemplateKernel["Template Kernel Definition"] --> Instantiation["Template Instantiation\n(at runtime)"]
    Instantiation --> Instance1["Specialized Instance\n(for fields of type ti.i32)"]
    Instantiation --> Instance2["Specialized Instance\n(for fields of type ti.f32)"]
```

Sources: [tests/python/test_kernel_templates.py:4-34]()

## Basic Template Syntax

### Kernel Templates

To create a template kernel, use the `ti.template()` type annotation for parameters that should be templated:

```mermaid
flowchart TD
    subgraph "Template Kernel Definition"
        direction LR
        KernelDef["@ti.kernel\ndef operation(a: ti.template(), b: ti.template()):\n    # kernel body"]
    end
    
    subgraph "Usage with Different Types"
        direction LR
        Call1["operation(int_field, 1)"]
        Call2["operation(float_field, 2.0)"]
    end
    
    KernelDef --> Call1
    KernelDef --> Call2
```

Sources: [tests/python/test_kernel_templates.py:14-17]()

### Function Templates

Similarly, functions can use templates with the `@ti.func` decorator:

```mermaid
flowchart TD
    subgraph "Template Function Definition"
        direction LR
        FuncDef["@ti.func\ndef sample(x: ti.template(), I):\n    return x[I]"]
    end
    
    subgraph "Usage in Kernels"
        direction LR
        Kernel["@ti.kernel\ndef process():\n    for I in ti.grouped(b):\n        b[I] = sample(a, I)"]
    end
    
    FuncDef --> Kernel
```

Sources: [tests/python/test_kernel_templates.py:109-121]()

## Template Parameters

Template parameters can represent various Taichi constructs:

| Parameter Type | Description | Example Usage |
|----------------|-------------|--------------|
| Fields | Any Taichi field regardless of dimension or type | `a: ti.template()` where `a` can be any field |
| Indices | Field indices or dimensions | `l: ti.template()` for indexing into a list of fields |
| Scalar Values | Numeric values of different types | `b: ti.template()` where `b` can be an int, float, etc. |

Sources: [tests/python/test_kernel_templates.py:14-34](), [tests/python/test_kernel_templates.py:78-80]()

## Examples

### Simple Field Operation Template

The following example shows a template kernel that increments every element in a field by a specified value:

```mermaid
flowchart LR
    subgraph "Template Definition"
        Inc["@ti.kernel\ndef inc(a: ti.template(), b: ti.template()):\n    for i in a:\n        a[i] += b"]
    end
    
    subgraph "Template Usage"
        Call1["inc(x, 1)\n# x is ti.field(ti.i32)"]
        Call2["inc(y, 2)\n# y is ti.field(ti.f32)"]
    end
    
    Inc --> Call1
    Inc --> Call2
```

In this example, the same kernel works with both integer and float fields, demonstrating the flexibility of templates.

Sources: [tests/python/test_kernel_templates.py:14-24]()

### Mixed Template and Regular Parameters

Templates can be combined with regular typed parameters:

```mermaid
flowchart LR
    subgraph "Mixed Parameter Template"
        Inc2["@ti.kernel\ndef inc2(z: ti.i32, a: ti.template(), b: ti.i32):\n    for i in a:\n        a[i] += b + z"]
    end
    
    subgraph "Usage"
        Call["inc2(10, x, 1)"]
    end
    
    Inc2 --> Call
```

Here, `z` and `b` have fixed types (`ti.i32`), while `a` is a template parameter that can accept different field types.

Sources: [tests/python/test_kernel_templates.py:26-34]()

### Function Templates for Field Access

Templates are particularly useful for creating helper functions that work with different field types:

```mermaid
flowchart TD
    subgraph "Template Function"
        SampleFunc["@ti.func\ndef sample(x: ti.template(), I):\n    return x[I]"]
    end
    
    subgraph "Kernel Using Template Function"
        AToBKernel["@ti.kernel\ndef aTob():\n    for I in ti.grouped(b):\n        b[I] = sample(a, I)"]
    end
    
    SampleFunc --> AToBKernel
```

This allows for more modular code, where the same access pattern can be reused across different field types.

Sources: [tests/python/test_kernel_templates.py:109-129]()

### Multi-dimensional Field Templates

Templates work with multi-dimensional fields as well:

```mermaid
flowchart TD
    subgraph "Multi-dimensional Template"
        SampleFunc["@ti.func\ndef sample(x: ti.template(), l: ti.template(), I):\n    return x[l][I]"]
    end
    
    subgraph "Usage with Field Array"
        AToBKernel["@ti.kernel\ndef aTob(l: ti.template()):\n    for I in ti.grouped(b[l]):\n        b[l][I] = sample(a, l, I)"]
    end
    
    SampleFunc --> AToBKernel
```

This example shows how templates can be used with arrays of fields, selecting a specific field by index.

Sources: [tests/python/test_kernel_templates.py:78-99]()

## Advanced Template Usage

### Templates with Automatic Differentiation

Template kernels can be used with Taichi's automatic differentiation system:

```mermaid
flowchart TB
    subgraph "Template Kernels"
        Double["@ti.kernel\ndef double(a: ti.template(), b: ti.template()):\n    for i in range(16):\n        b[i] = a[i] * 2 + 1"]
    end
    
    subgraph "AD Usage"
        Tape["with ti.ad.Tape(loss):\n    double(x, y)\n    double(y, z)\n    compute_loss()"]
    end
    
    Double --> Tape
    Tape --> Grad["x.grad computation"]
```

This example shows how template kernels can participate in gradient computation chains, allowing for flexible differentiable programming.

Sources: [tests/python/test_kernel_templates.py:36-68]()

### Templates with Different Field Dimensions

Templates can handle fields with different dimensions seamlessly:

```mermaid
flowchart LR
    subgraph "Template Kernel"
        Op["@ti.kernel\ndef operation(field: ti.template()):\n    for I in ti.grouped(field):\n        # Process field[I]"]
    end
    
    subgraph "Different Dimensions"
        Field1D["1D field"]
        Field2D["2D field"]
        Field3D["3D field"]
    end
    
    Op --> Field1D
    Op --> Field2D
    Op --> Field3D
```

By using `ti.grouped` with template fields, the same kernel can work with fields of any dimension.

Sources: [tests/python/test_kernel_templates.py:82-90]()

## Best Practices

### When to Use Templates

- **Reusable operations**: Create generic operations that work with multiple field types
- **Library development**: Build reusable components for different applications
- **Code reduction**: Avoid duplicating similar kernels with different types

### Limitations

- Template instantiation occurs at runtime, which can add overhead for the first call
- Type errors with templates may only be detected at runtime
- Overuse of templates can make code harder to understand

### Tips for Effective Template Use

- Document expected template parameter types and constraints
- Use descriptive parameter names to hint at their expected roles
- Combine templates with regular typed parameters when parts of the kernel need fixed types
- Test template kernels with all intended parameter types to ensure compatibility

## Conclusion

Template programming in Taichi provides a powerful mechanism for creating reusable, generic code. By leveraging templates, you can write kernels and functions that work across different data types and structures, reducing code duplication and increasing flexibility. This is particularly valuable for library developers and for applications that need to perform similar operations on different types of data.

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/ghstack_land.yml](.github/workflows/ghstack_land.yml)
- [.github/workflows/initiator.yaml](.github/workflows/initiator.yaml)
- [.github/workflows/perf.yml](.github/workflows/perf.yml)
- [.github/workflows/pull_request.yml](.github/workflows/pull_request.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/scripts/aot-demo.sh](.github/workflows/scripts/aot-demo.sh)
- [.github/workflows/scripts/common-utils.ps1](.github/workflows/scripts/common-utils.ps1)
- [.github/workflows/scripts/common-utils.sh](.github/workflows/scripts/common-utils.sh)
- [.github/workflows/scripts/ghstack-perm-check.py](.github/workflows/scripts/ghstack-perm-check.py)
- [.github/workflows/scripts/ti_build/llvm.py](.github/workflows/scripts/ti_build/llvm.py)
- [.github/workflows/scripts/ti_build/vulkan.py](.github/workflows/scripts/ti_build/vulkan.py)
- [.github/workflows/scripts/unix_test.sh](.github/workflows/scripts/unix_test.sh)
- [.github/workflows/scripts/win_test.ps1](.github/workflows/scripts/win_test.ps1)
- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [c_api/tests/c_api_behavior_test.cpp](c_api/tests/c_api_behavior_test.cpp)
- [ci/Dockerfile.tpl](ci/Dockerfile.tpl)
- [ci/assets/dot-android.tgz](ci/assets/dot-android.tgz)
- [ci/fix-ci-image-version](ci/fix-ci-image-version)
- [cmake/TaichiCore.cmake](cmake/TaichiCore.cmake)
- [cpp_examples/rhi_examples/shaders/2_triangle.vert.spv.h](cpp_examples/rhi_examples/shaders/2_triangle.vert.spv.h)
- [misc/make_changelog.py](misc/make_changelog.py)
- [requirements_test.txt](requirements_test.txt)
- [taichi/analysis/gather_dynamically_indexed_pointers.cpp](taichi/analysis/gather_dynamically_indexed_pointers.cpp)
- [taichi/rhi/cuda/cuda_profiler.cpp](taichi/rhi/cuda/cuda_profiler.cpp)
- [taichi/transforms/cache_loop_invariant_global_vars.cpp](taichi/transforms/cache_loop_invariant_global_vars.cpp)
- [taichi/transforms/loop_invariant_detector.h](taichi/transforms/loop_invariant_detector.h)
- [tests/python/conftest.py](tests/python/conftest.py)
- [tests/python/test_cache_loop_invariant.py](tests/python/test_cache_loop_invariant.py)
- [tests/run_tests.py](tests/run_tests.py)

</details>



This page outlines the process and requirements for contributing to the Taichi programming language. It covers setting up a development environment, building from source, running tests, and the overall contribution workflow. For information about specific language features, please refer to [Core Language Features](#2).

## Development Environment Setup

Before contributing to Taichi, you'll need to set up your development environment.

```mermaid
flowchart LR
    git["Clone Repository"] --> submodules["Initialize Submodules"]
    submodules --> deps["Install Dependencies"]
    deps --> buildenv["Setup Build Environment"] 
    buildenv --> build["Build from Source"]
    build --> test["Run Tests"]
```

### Prerequisites

- Git
- Python 3.9 or above
- C++17 compatible compiler (Clang recommended)
- CMake 3.17+
- LLVM 10.0 or newer (for CPU and CUDA backends)
- GPU drivers (optional, for corresponding GPU backends)

### Getting the Source Code

```bash
# Clone the repository
git clone https://github.com/taichi-dev/taichi.git
cd taichi

# Initialize the submodules
git submodule update --init --recursive
```

### Installing Development Dependencies

Taichi uses several Python packages for development:

```bash
# Install development dependencies
pip install -r requirements_test.txt
```

The requirements file includes packages for building, testing, and code quality tools like `pytest`, `pytest-xdist`, `pytest-rerunfailures`, `numpy`, and other dependencies needed for testing.

Sources: [requirements_test.txt:1-19]()

## Building Taichi from Source

Taichi uses CMake as its build system, with Python's `setup.py` as the entry point.

```mermaid
flowchart TB
    subgraph "Build Process"
        setuppy["setup.py"] --> skbuild["scikit-build"]
        skbuild --> cmake["CMakeLists.txt"]
        cmake --> taichicore["TaichiCore.cmake"]
        taichicore --> compiler["C++ Compiler"]
        compiler --> libs["Native Libraries"]
        libs --> wheel["Python Wheel"]
    end
    
    subgraph "Backend Options"
        llvm["TI_WITH_LLVM"]
        cuda["TI_WITH_CUDA"]
        metal["TI_WITH_METAL"]
        opengl["TI_WITH_OPENGL"]
        vulkan["TI_WITH_VULKAN"]
        dx11["TI_WITH_DX11"]
        dx12["TI_WITH_DX12"]
        amdgpu["TI_WITH_AMDGPU"]
    end
    
    taichicore --> llvm & cuda & metal & opengl & vulkan & dx11 & dx12 & amdgpu
```

### Basic Build

```bash
# Build Taichi in development mode
python setup.py develop
```

For CI environments, you can use the build scripts:

```bash
# For Linux/macOS
.github/workflows/scripts/build.py

# For Windows
.github\workflows\scripts\build.py
```

### Build Options

You can customize the build with environment variables:

| Environment Variable | Description | Default |
|----------------------|-------------|---------|
| `PY` | Python version to build for | Current Python version |
| `TAICHI_CMAKE_ARGS` | Additional CMake arguments | - |
| `TI_WITH_LLVM` | Build with LLVM backends | ON |
| `TI_WITH_CUDA` | Build with CUDA backend | ON |
| `TI_WITH_METAL` | Build with Metal backend | ON (macOS only) |
| `TI_WITH_OPENGL` | Build with OpenGL backend | ON |
| `TI_WITH_VULKAN` | Build with Vulkan backend | OFF |
| `TI_WITH_DX11` | Build with DirectX 11 backend | OFF |
| `TI_WITH_DX12` | Build with DirectX 12 backend | OFF |
| `TI_WITH_AMDGPU` | Build with AMDGPU backend | OFF |
| `TI_WITH_C_API` | Build with C API | ON |
| `TI_WITH_BACKTRACE` | Build with backtrace support | OFF |
| `TI_WITH_LTO` | Enable Link Time Optimization | OFF |

Sources: [CMakeLists.txt:1-243](), [cmake/TaichiCore.cmake:1-438](), [.github/workflows/scripts/build.py]()

## Project Structure

```mermaid
flowchart TB
    subgraph "Python Layer"
        pyinterface["Python Interface"]
        examples["Examples"]
        pytests["Python Tests"]
    end
    
    subgraph "C++ Core"
        taichicore["Taichi Core"]
        language["Language Core"]
        ir["IR System"]
        transforms["IR Transforms"]
        analysis["Analysis"]
        codegen["Code Generation"]
    end
    
    subgraph "Backends"
        llvm["LLVM Program Impl"]
        cpu["CPU Codegen"]
        cuda["CUDA Codegen"]
        spirv["SPIRV Codegen"]
        gfx["GFX Program Impl"]
        metal["Metal Program Impl"]
        opengl["OpenGL Program Impl"]
        vulkan["Vulkan Program Impl"]
        dx["DX Program Impl"]
        dx12["DX12 Program Impl"]
        amdgpu["AMDGPU Codegen"]
    end
    
    subgraph "Runtime"
        rhi["RHI (Device API)"]
        compilation["Compilation Manager"]
        aot["AOT System"]
    end
    
    pyinterface --> taichicore
    taichicore --> language
    language --> ir
    ir --> transforms
    ir --> analysis
    transforms --> codegen
    codegen --> llvm & spirv
    llvm --> cpu & cuda & amdgpu & dx12
    spirv --> gfx
    gfx --> metal & opengl & vulkan & dx
    taichicore --> rhi
    taichicore --> compilation
    taichicore --> aot
```

Taichi's codebase is organized into several key components:

- **Python Interface**: Located in `python/taichi/` directory, provides the Python API
- **C++ Core**: Located in `taichi/` directory, implements the compiler and runtime
  - `taichi/ir/`: IR system definitions
  - `taichi/transforms/`: IR transformation passes
  - `taichi/analysis/`: IR analysis passes
  - `taichi/codegen/`: Code generation for different backends
  - `taichi/runtime/`: Runtime implementations
  - `taichi/rhi/`: Rendering Hardware Interface (Device API)
  - `taichi/aot/`: Ahead-of-Time compilation system
- **Backends**: Implementations for different architectures
  - LLVM-based: CPU, CUDA, AMDGPU, DX12
  - SPIRV-based: Vulkan, OpenGL, Metal, DirectX 11
- **Tests**: Python tests in `tests/python/` and C++ tests in `tests/cpp/`
- **Examples**: Example programs in `python/taichi/examples/`

Sources: [taichi/ir/](), [taichi/transforms/](), [taichi/analysis/](), [taichi/codegen/](), [taichi/runtime/](), [taichi/rhi/](), [taichi/aot/]()

## Testing Framework

```mermaid
flowchart TB
    subgraph "Test Types"
        python["Python Tests"]
        cpp["C++ Tests"]
        arch["Architecture-specific Tests"]
        docs["Documentation Tests"]
    end
    
    subgraph "Test Runner"
        runtests["tests/run_tests.py"]
        pytest["pytest"]
        xdist["pytest-xdist"]
        rerun["pytest-rerunfailures"]
    end
    
    subgraph "CI System"
        workflows["GitHub Workflows"]
        testing[".github/workflows/testing.yml"]
        release[".github/workflows/release.yml"]
        perf[".github/workflows/perf.yml"]
    end
    
    python --> runtests
    cpp --> runtests
    arch --> runtests
    docs --> runtests
    runtests --> pytest
    pytest --> xdist
    pytest --> rerun
    pytest --> workflows
    workflows --> testing
    workflows --> release
    workflows --> perf
```

### Running Tests

Taichi uses `pytest` for testing both Python and C++ code. The test runner is `tests/run_tests.py`.

```bash
# Run all Python tests
python tests/run_tests.py

# Run C++ tests
python tests/run_tests.py --cpp

# Run tests on a specific architecture
python tests/run_tests.py -a cuda

# Run tests with specific markers
python tests/run_tests.py -m "not torch"

# Run tests with multiple threads
python tests/run_tests.py -t4

# Run tests with verbose output
python tests/run_tests.py -v

# Rerun failed tests
python tests/run_tests.py -r 3
```

### Writing Tests

- Python tests should be placed in `tests/python/` with a `test_` prefix
- C++ tests should be placed in `tests/cpp/`
- Use the `@test_utils.test()` decorator with appropriate parameters
- Special markers:
  - `run_in_serial`: Tests that need to be run serially
  - `torch`: Tests that require PyTorch
  - `paddle`: Tests that require PaddlePaddle
  - `sm70`: Tests specific to NVIDIA SM70+ architectures

Sources: [tests/run_tests.py:1-287](), [tests/python/conftest.py:1-70](), [.github/workflows/scripts/unix_test.sh:1-130](), [.github/workflows/scripts/win_test.ps1:1-106]()

## CI/CD Pipeline

Taichi uses GitHub Actions for continuous integration and delivery.

```mermaid
flowchart TB
    pr["Pull Request"] --> check_files["Check Modified Files"]
    check_files --> workflows["GitHub Workflows"]
    
    workflows --> staticcheck["Static Analyzer Check"]
    workflows --> gpu_linux["GPU Linux Tests"]
    workflows --> amdgpu_linux["AMDGPU Linux Tests"]
    workflows --> windows["Windows Tests"]
    workflows --> m1["Apple M1 Tests"]
    workflows --> docs["Documentation Tests"]
    workflows --> aot["AOT Compatibility Tests"]
    
    subgraph "Test Matrix"
        cpuarch["CPU Architectures"]
        gpuarch["GPU Architectures (CUDA, Vulkan, OpenGL)"]
        amdgpu["AMDGPU"]
        dx["DirectX 11/12"]
        metal["Metal"]
        pyver["Python Versions (3.9-3.13)"]
        markers["Test Markers (sm70, etc.)"]
    end
    
    gpu_linux & amdgpu_linux & windows & m1 --> cpuarch & gpuarch & amdgpu & dx & metal & pyver & markers
    
    push["Push to master/rc"] --> release["Release Workflow"]
    release --> build_linux["Build Linux Wheels"]
    release --> build_windows["Build Windows Wheels"]
    release --> build_m1["Build M1 Wheels"]
    release --> upload["Upload to PyPI"]
    upload --> create_release["Create GitHub Release"]
```

The CI system automatically:

1. Checks if modified files require CI testing
2. Runs static analysis (clang-tidy) on code changes
3. Builds Taichi on multiple platforms (Linux, Windows, macOS, M1)
4. Tests with different Python versions (3.9-3.13)
5. Tests on different architectures (CPU, CUDA, Vulkan, OpenGL, AMDGPU, Metal, DirectX)
6. Tests AOT compatibility
7. Builds and uploads release packages to PyPI
8. Creates GitHub releases with changelogs

Sources: [.github/workflows/testing.yml:1-938](), [.github/workflows/release.yml:1-380](), [.github/workflows/perf.yml:1-93](), [.github/workflows/build.yaml:1-270]()

## Contribution Workflow

```mermaid
flowchart LR
    fork["Fork Repository"] --> clone["Clone Locally"]
    clone --> branch["Create Branch"]
    branch --> dev["Development"]
    dev --> test["Run Tests"]
    test --> pr["Create PR"]
    pr --> title_check["PR Title Check"]
    title_check --> review["Code Review"]
    review --> ci["CI Tests Pass"]
    ci --> merge["Merge"]
```

### Contribution Guidelines

1. **Fork and Clone**: Fork the Taichi repository and clone it locally
2. **Create a Branch**: Create a feature branch for your changes
3. **Development**:
   - Follow the [coding style guidelines](https://docs.taichi-lang.org/)
   - Write tests for new features
   - Document your code
4. **Testing**: Run relevant tests to verify your changes
5. **Pull Request**:
   - Submit a PR with a clear description of the changes
   - Use proper PR title format (see below)
   - Include test results
   - Reference any related issues
6. **Code Review**: Address feedback from reviewers
7. **Merge**: Once approved and CI passes, your PR will be merged

### PR Title Format

PR titles are checked automatically and should follow this format:

```
[tag1][tag2] Short description of the change
```

Common tags include:

- `[Metal]`: Changes to Metal backend
- `[CUDA]`: Changes to CUDA backend
- `[AMDGPU]`: Changes to AMDGPU backend
- `[lang]`: Language feature changes
- `[ir]`: IR system changes
- `[transform]`: IR transformation changes
- `[ci]`: CI pipeline changes
- `[doc]`: Documentation updates
- `[release]`: Release-related changes

These tags are used to automatically generate changelogs for releases.

Sources: [README.md:140-146](), [misc/make_changelog.py:1-117](), [.github/workflows/pull_request.yml:1-31]()

## Common Development Tasks

### Debugging

- Use `ti.init(debug=True)` to enable debug mode
- Set `TI_LOG_LEVEL=debug` for verbose logging
- Use C++ debuggers (GDB, LLDB, Visual Studio) for backend issues

### Profiling

- Use the `Timer` class for performance measurements
- Profile specific kernels with `ti.profiler.kernel_profiler_enable()`

Sources: [taichi/system/timer.cpp:1-236]()

### Writing Documentation

- Inline documentation uses standard Python docstrings
- External documentation is maintained at [docs.taichi-lang.org](https://docs.taichi-lang.org/)

## Additional Resources

- [Taichi Documentation](https://docs.taichi-lang.org/)
- [GitHub Issues](https://github.com/taichi-dev/taichi/issues)
- [Discord Server](https://discord.gg/f25GRdXRfg)
- [GitHub Discussions](https://github.com/taichi-dev/taichi/discussions)
- [Examples Repository](https://github.com/taichi-dev/taichi/tree/master/python/taichi/examples)

Sources: [README.md:129-186]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [c_api/tests/c_api_behavior_test.cpp](c_api/tests/c_api_behavior_test.cpp)
- [cmake/TaichiCAPI.cmake](cmake/TaichiCAPI.cmake)
- [cmake/TaichiCAPITests.cmake](cmake/TaichiCAPITests.cmake)
- [cmake/TaichiCXXFlags.cmake](cmake/TaichiCXXFlags.cmake)
- [cmake/TaichiCore.cmake](cmake/TaichiCore.cmake)
- [cmake/TaichiExamples.cmake](cmake/TaichiExamples.cmake)
- [cmake/TaichiTests.cmake](cmake/TaichiTests.cmake)
- [cpp_examples/aot_save.cpp](cpp_examples/aot_save.cpp)
- [cpp_examples/autograd.cpp](cpp_examples/autograd.cpp)
- [cpp_examples/run_snode.cpp](cpp_examples/run_snode.cpp)
- [misc/make_changelog.py](misc/make_changelog.py)
- [taichi/rhi/common/unified_allocator.cpp](taichi/rhi/common/unified_allocator.cpp)
- [taichi/rhi/common/unified_allocator.h](taichi/rhi/common/unified_allocator.h)
- [taichi/rhi/cuda/cuda_profiler.cpp](taichi/rhi/cuda/cuda_profiler.cpp)
- [taichi/system/timer.cpp](taichi/system/timer.cpp)
- [tests/cpp/aot/dx12/aot_save_load_test.cpp](tests/cpp/aot/dx12/aot_save_load_test.cpp)
- [tests/cpp/ir/ir_builder_test.cpp](tests/cpp/ir/ir_builder_test.cpp)
- [tests/cpp/ir/ndarray_kernel.cpp](tests/cpp/ir/ndarray_kernel.cpp)
- [tests/cpp/rhi/common/host_memory_pool_test.cpp](tests/cpp/rhi/common/host_memory_pool_test.cpp)
- [tests/cpp/transforms/inlining_test.cpp](tests/cpp/transforms/inlining_test.cpp)

</details>



This page explains Taichi's build system, which is responsible for compiling and packaging the Taichi programming language across different platforms and with various backend options. For information about testing and continuous integration, see [Testing and CI/CD](#7.2).

## Overview of the Build System

Taichi uses CMake as its build system. The build system handles compilation for multiple platforms (Windows, Linux, macOS), supports various backends (CUDA, Metal, OpenGL, Vulkan, etc.), and manages dependencies through Git submodules.

```mermaid
graph TD
    subgraph "Build System Structure"
        RootCMake["CMakeLists.txt"] --> Utils["cmake/utils.cmake"]
        RootCMake --> CXXFlags["cmake/TaichiCXXFlags.cmake"]
        RootCMake --> Core["cmake/TaichiCore.cmake"]
        RootCMake --> PythonBindings["cmake/PythonNumpyPybind11.cmake"]
        RootCMake --> CAPI["cmake/TaichiCAPI.cmake"]
        RootCMake --> Tests["cmake/TaichiTests.cmake"]
        RootCMake --> Examples["cmake/TaichiExamples.cmake"]
    end
    
    subgraph "Backend Configurations"
        Core --> LLVM["LLVM Backend"]
        Core --> CUDA["CUDA Backend"]
        Core --> Metal["Metal Backend"]
        Core --> OpenGL["OpenGL Backend"]
        Core --> Vulkan["Vulkan Backend"]
        Core --> AMDGPU["AMDGPU Backend"]
        Core --> DirectX["DirectX Backends"]
    end
    
    subgraph "External Dependencies"
        RootCMake --> GitModules["Git Submodules"]
        GitModules --> SPIRV["SPIRV Tools/Headers"]
        GitModules --> ImGUI["ImGUI"]
        GitModules --> GLFW["GLFW"]
        GitModules --> GLAD["GLAD"]
        GitModules --> Eigen["Eigen"]
    end
```

Sources: [CMakeLists.txt:5-137](), [cmake/TaichiCore.cmake:1-142](), [.gitmodules:1-76]()

## Build Prerequisites

Before building Taichi from source, you need:

1. **CMake** (version 3.17 or newer)
2. **C++ Compiler** with C++17 support:
   - On Windows: MSVC or Clang
   - On Linux: Clang (recommended) or GCC
   - On macOS: Clang
3. **Python** (version 3.6-3.10, 64-bit only) if building with Python bindings
4. **Backend-specific dependencies**:
   - LLVM (version 10 or newer) for the CPU and CUDA backends
   - CUDA toolkit (if building with CUDA support)
   - Vulkan SDK (if building with Vulkan support)

Sources: [CMakeLists.txt:5-22](), [README.md:43-64]()

## Build Configuration Options

Taichi's build system offers numerous configuration options to customize the build. The main options are:

| Option | Description | Default |
|--------|-------------|---------|
| `TI_WITH_LLVM` | Build with LLVM backends | ON |
| `TI_WITH_CUDA` | Build with CUDA backend | ON |
| `TI_WITH_METAL` | Build with Metal backend | ON (macOS only) |
| `TI_WITH_OPENGL` | Build with OpenGL backend | ON |
| `TI_WITH_VULKAN` | Build with Vulkan backend | OFF |
| `TI_WITH_DX11` | Build with DirectX 11 backend | OFF |
| `TI_WITH_DX12` | Build with DirectX 12 backend | OFF |
| `TI_WITH_AMDGPU` | Build with AMDGPU backend | OFF |
| `TI_WITH_PYTHON` | Build with Python language binding | ON |
| `TI_WITH_C_API` | Build Taichi runtime C-API library | ON |
| `TI_BUILD_TESTS` | Build the C++ tests | OFF |
| `TI_WITH_BACKTRACE` | Use backward-cpp for stack traces | OFF |
| `TI_WITH_LTO` | Enable Link Time Optimization | OFF |
| `USE_LLD` | Use LLVM's LLD linker | OFF |
| `USE_MOLD` | Use the Mold linker | OFF |
| `TI_WITH_GGUI` | Build with GGUI (Graphics GUI) | OFF |

Sources: [cmake/TaichiCore.cmake:1-11](), [CMakeLists.txt:69-74](), [CMakeLists.txt:132-137](), [CMakeLists.txt:206-207]()

## Build Process Flow

The build process follows these steps when building Taichi from source:

```mermaid
flowchart TD
    Start["User invokes setup.py"] --> CMakeInit["CMake Initialization"]
    CMakeInit --> VersionDetect["Version Detection"]
    VersionDetect --> CompilerConfig["Compiler Configuration"]
    CompilerConfig --> PlatformDetect["Platform Detection"]
    PlatformDetect --> BackendConfig["Backend Configuration"]
    BackendConfig --> CoreBuild["Build Core Library (taichi_core)"]
    CoreBuild --> PythonBinding["Build Python Bindings (taichi_python)"]
    PythonBinding --> InstallFiles["Install Files"]
    
    subgraph "Backend Configuration"
        BackendConfig --> LLVM["LLVM Backend Setup"]
        BackendConfig --> CUDA["CUDA Backend Setup"]
        BackendConfig --> Metal["Metal Backend Setup"]
        BackendConfig --> OpenGL["OpenGL Backend Setup"]
        BackendConfig --> Vulkan["Vulkan Backend Setup"]
        BackendConfig --> AMDGPU["AMDGPU Backend Setup"]
        BackendConfig --> DX["DirectX Backends Setup"]
    end
```

Sources: [CMakeLists.txt:20-45](), [CMakeLists.txt:136-148](), [cmake/TaichiCore.cmake:136-142]()

## Platform-Specific Configurations

### Windows
- Supported compilers: MSVC and Clang
- Special handling for MSVC runtime libraries
- DirectX backends only available on Windows
- Additional debugging options available with `TI_GENERATE_PDB`
- C++17 conformance flags for MSVC: `/Zc:__cplusplus /Zc:inline /std:c++17`

### macOS
- Metal backend is only available on macOS
- CUDA and OpenGL backends are not supported on macOS
- Special configurations for Apple Silicon (arm64)
- Requires Foundation and Metal frameworks

### Linux
- Recommended compiler is Clang
- Requires X11 and pthread libraries
- Special linking options for compatibility with different glibc versions
- Symbol wrapping for math functions to ensure compatibility

Sources: [cmake/TaichiCXXFlags.cmake:39-114](), [cmake/TaichiCore.cmake:25-64](), [cmake/TaichiCore.cmake:305-336]()

## Building Taichi from Source

To build Taichi from source:

1. **Clone the repository with submodules**:
   ```bash
   git clone https://github.com/taichi-dev/taichi.git --recursive
   cd taichi
   ```

2. **Use Python's setup.py script** (recommended approach):
   ```bash
   pip install -e .
   ```

   This uses the setup.py script which internally configures and invokes CMake with appropriate options.

3. **For manual CMake build**:
   ```bash
   mkdir build
   cd build
   cmake ..
   cmake --build . -j 8
   ```

   Note that manual CMake builds may cause issues. The recommended approach is to use setup.py.

Sources: [README.md:125-127](), [CMakeLists.txt:11-13]()

## Compiler and Linker Configuration

Taichi's build system configures compiler and linker settings to optimize performance and ensure compatibility across platforms:

```mermaid
graph TD
    subgraph "Compiler Configuration"
        CXXFlags["TaichiCXXFlags.cmake"] --> CXXStandard["C++17 Standard"]
        CXXFlags --> ArchDetection["Architecture Detection<br/>(x64, ARM, etc.)"]
        CXXFlags --> CompilerWarnings["Warning Configuration"]
        CXXFlags --> OptimizationFlags["Optimization Flags"]
    end
    
    subgraph "Linker Configuration"
        LinkerOptions["CMakeLists.txt"] --> LLD["LLD Linker Option"]
        LinkerOptions --> Mold["Mold Linker Option"]
        LinkerOptions --> LTO["Link Time Optimization"]
        LinkerOptions --> PIC["Position Independent Code"]
    end
    
    subgraph "Platform-Specific"
        PlatformConfig["Platform Detection"] --> WindowsFlags["Windows-specific Flags"]
        PlatformConfig --> LinuxFlags["Linux-specific Flags"]
        PlatformConfig --> MacOSFlags["macOS-specific Flags"]
    end
```

Key compiler and linker configurations include:

1. **C++ Standard**: C++17 is required and enforced via `CMAKE_CXX_STANDARD`
2. **Position Independent Code**: Enabled globally with `CMAKE_POSITION_INDEPENDENT_CODE`
3. **Compiler Flags**: 
   - Platform-specific flags in TaichiCXXFlags.cmake
   - Architecture-specific optimizations (e.g., `-march=nehalem` for x86_64)
   - Warning controls and error handling
4. **Linker Options**: 
   - Support for different linkers including LLD (`-fuse-ld=lld`) and Mold (`-fuse-ld=mold`)
   - Symbol visibility control with `-fvisibility=hidden`
   - Static linking options for distributable binaries

Sources: [cmake/TaichiCXXFlags.cmake:1-164](), [CMakeLists.txt:20-22](), [CMakeLists.txt:64-102](), [cmake/TaichiCore.cmake:13-22]()

## Key Build Targets

The main targets that are built by the system are:

```mermaid
flowchart TD
    subgraph "Main Build Targets"
        CoreLib["taichi_core<br/>(Object Library)"]
        PythonLib["taichi_python<br/>(Shared Library)"]
        CAPI["taichi_c_api<br/>(Shared Library)"]
        Tests["taichi_cpp_tests<br/>(Executable)"]
        CAPITests["taichi_c_api_tests<br/>(Executable)"]
        Examples["cpp_examples_*<br/>(Executables)"]
    end
    
    subgraph "Backend Libraries"
        CoreLib --> LLVM_Runtime["llvm_runtime"]
        CoreLib --> LLVM_Codegen["llvm_codegen"]
        CoreLib --> CPU_Runtime["cpu_runtime"]
        CoreLib --> CPU_Codegen["cpu_codegen"]
        
        LLVM_Runtime -.-> CUDA_Runtime["cuda_runtime"]
        LLVM_Codegen -.-> CUDA_Codegen["cuda_codegen"]
        
        LLVM_Runtime -.-> AMDGPU_Runtime["amdgpu_runtime"]
        LLVM_Codegen -.-> AMDGPU_Codegen["amdgpu_codegen"]
        
        CoreLib --> SPIRV_Codegen["spirv_codegen"]
        CoreLib --> GFX_Runtime["gfx_runtime"]
        
        GFX_Runtime -.-> Metal_Impl["metal_program_impl"]
        GFX_Runtime -.-> OpenGL_Impl["opengl_program_impl"]
        GFX_Runtime -.-> Vulkan_Impl["vulkan_program_impl"]
        GFX_Runtime -.-> DX_Impl["dx_program_impl"]
        
        LLVM_Runtime -.-> DX12_Runtime["dx12_runtime"]
        LLVM_Codegen -.-> DX12_Codegen["dx12_codegen"]
    end
    
    PythonLib --> CoreLib
    CAPI --> CoreLib
    Tests --> CoreLib
    CAPITests --> CAPI
    Examples --> CoreLib
    
    style CUDA_Runtime stroke-dasharray: 5 5
    style CUDA_Codegen stroke-dasharray: 5 5
    style AMDGPU_Runtime stroke-dasharray: 5 5
    style AMDGPU_Codegen stroke-dasharray: 5 5
    style Metal_Impl stroke-dasharray: 5 5
    style OpenGL_Impl stroke-dasharray: 5 5
    style Vulkan_Impl stroke-dasharray: 5 5
    style DX_Impl stroke-dasharray: 5 5
    style DX12_Runtime stroke-dasharray: 5 5
    style DX12_Codegen stroke-dasharray: 5 5
```

The build system creates the following key targets:

1. **taichi_core**: The core Taichi library as an object library containing the main functionality
2. **taichi_python**: Python bindings wrapped around taichi_core (when `TI_WITH_PYTHON=ON`)
3. **Backend-specific libraries**: Libraries for each enabled backend (LLVM, CUDA, Metal, etc.)
4. **taichi_c_api**: C-API library for AOT (Ahead-of-Time) compilation (when `TI_WITH_C_API=ON`)
5. **Test executables**: 
   - taichi_cpp_tests: C++ unit tests (when `TI_BUILD_TESTS=ON`)
   - taichi_c_api_tests: C-API tests (when `TI_BUILD_TESTS=ON` and `TI_WITH_C_API=ON`)
6. **Example executables**: Simple C++ examples like run_snode, autograd, aot_save

Dashed lines in the diagram indicate optional components that are only built when the corresponding backend is enabled.

Sources: [cmake/TaichiCore.cmake:136-142](), [cmake/TaichiCore.cmake:354-427](), [cmake/TaichiTests.cmake:1-120](), [cmake/TaichiCAPI.cmake:1-223](), [cmake/TaichiExamples.cmake:1-49]()

## External Dependencies

Taichi relies on several external dependencies that are managed as Git submodules:

```mermaid
graph TD
    subgraph "External Dependencies"
        Git["Git Submodules"] --> Graphics["Graphics Libraries"]
        Git --> Shader["Shader Processing"]
        Git --> Math["Math Libraries"]
        Git --> Utility["Utility Libraries"]
        Git --> Debug["Debugging Tools"]
    end
    
    subgraph "Graphics Libraries"
        Graphics --> GLFW["GLFW<br/>Window Management"]
        Graphics --> GLAD["GLAD<br/>OpenGL Loading"]
        Graphics --> ImGUI["ImGUI<br/>UI Framework"]
        Graphics --> Vulkan["Vulkan-Headers<br/>Vulkan API"]
        Graphics --> DX["DirectX-Headers<br/>DirectX API"]
    end
    
    subgraph "Shader Processing"
        Shader --> SPIRV_Tools["SPIRV-Tools<br/>Shader Validation"]
        Shader --> SPIRV_Headers["SPIRV-Headers<br/>Shader Format"]
        Shader --> SPIRV_Cross["SPIRV-Cross<br/>Shader Translation"]
        Shader --> SPIRV_Reflect["SPIRV-Reflect<br/>Shader Reflection"]
    end
    
    subgraph "Math Libraries"
        Math --> Eigen["Eigen<br/>Linear Algebra"]
        Math --> GLM["GLM<br/>Graphics Math"]
        Math --> FP16["FP16<br/>Half-precision"]
    end
    
    subgraph "Utility Libraries"
        Utility --> Volk["Volk<br/>Vulkan Meta-loader"]
        Utility --> VMA["VulkanMemoryAllocator<br/>Memory Management"]
        Utility --> PicoSHA2["PicoSHA2<br/>Hashing"]
        Utility --> Spdlog["Spdlog<br/>Logging"]
    end
    
    subgraph "Debugging Tools"
        Debug --> Backward["backward_cpp<br/>Stack Traces"]
        Debug --> GoogleTest["GoogleTest<br/>Testing Framework"]
    end
```

The `.gitmodules` file lists all the submodules used by the project. The build system automatically configures and builds these dependencies as needed. Key dependencies include:

1. **Shader Processing**:
   - SPIRV-Tools, SPIRV-Headers: For shader validation and compilation
   - SPIRV-Cross: For translating SPIR-V to other shader languages
   - SPIRV-Reflect: For shader reflection capabilities

2. **Graphics Libraries**:
   - GLFW: Cross-platform window management
   - GLAD: OpenGL loading library
   - ImGUI: Immediate-mode GUI library
   - Vulkan-Headers, DirectX-Headers: Graphics API headers

3. **Math Libraries**:
   - Eigen: Template library for linear algebra
   - GLM: Mathematics library for graphics
   - FP16: Half-precision floating point conversion

4. **Utility Libraries**:
   - Volk: Meta-loader for Vulkan
   - VulkanMemoryAllocator: Memory management for Vulkan
   - Spdlog: Fast logging library
   - PicoSHA2: Lightweight SHA-256 implementation

5. **Debugging Tools**:
   - backward_cpp: Stack trace generation (when `TI_WITH_BACKTRACE=ON`)
   - GoogleTest: Testing framework (when `TI_BUILD_TESTS=ON`)

Sources: [.gitmodules:1-76](), [CMakeLists.txt:121-136](), [cmake/TaichiCore.cmake:287-302]()

## Common Build Issues and Troubleshooting

1. **Missing dependencies**: Ensure all submodules are initialized with `git submodule update --init --recursive`
2. **Compiler compatibility**: Make sure you're using a supported compiler version
   - On Linux, Clang is recommended over GCC
   - On Windows, both MSVC and Clang are supported
3. **LLVM issues**: Verify you have a compatible LLVM version (10.0 or newer)
   - Set `LLVM_DIR` environment variable if LLVM is installed in a non-standard location
   - LLVM version < 10 is not supported and will cause a fatal error
4. **Backend-specific problems**: Each backend has its own requirements
   - CUDA requires CUDA toolkit and NVIDIA GPU
   - Vulkan requires Vulkan SDK
   - OpenGL requires OpenGL 4.3+ support
5. **Platform limitations**: Some backends are not available on certain platforms
   - Metal is macOS-only
   - CUDA and OpenGL are not supported on macOS
   - AMDGPU is not supported on Windows or macOS
   - DirectX backends are Windows-only

Sources: [CMakeLists.txt:11-13](), [cmake/TaichiCore.cmake:25-64](), [cmake/TaichiCore.cmake:149-159]()

## Integration with CI/CD

The build system integrates with CI/CD workflows through GitHub Actions:

```mermaid
graph TD
    subgraph "CI/CD Workflows"
        Testing["testing.yml<br/>Continuous Integration"] --> Matrix["Matrix Builds<br/>Multiple Platforms"]
        Testing --> UnitTests["Test Execution<br/>run_tests.py"]
        
        Release["release.yml<br/>Release Builds"] --> OfficialRelease["Official PyPI Release"]
        Release --> NightlyRelease["Nightly Builds<br/>Self-hosted PyPI"]
    end
    
    subgraph "Build Variants"
        Matrix --> Windows["Windows Builds"]
        Matrix --> Linux["Linux Builds"]
        Matrix --> MacOS["macOS Builds"]
        
        Windows --> MSVC["MSVC Compiler"]
        Windows --> WinClang["Clang on Windows"]
        
        Linux --> LinuxClang["Clang on Linux"]
        Linux --> GCC["GCC (Limited Support)"]
        
        MacOS --> IntelMac["Intel macOS"]
        MacOS --> AppleSilicon["Apple Silicon (arm64)"]
    end
    
    subgraph "Release Process"
        OfficialRelease --> Versioning["Version Extraction<br/>from version.txt"]
        OfficialRelease --> Changelog["Changelog Generation<br/>make_changelog.py"]
        OfficialRelease --> WheelBuild["Wheel Building<br/>setup.py"]
        
        NightlyRelease --> CustomPyPI["Custom PyPI Server<br/>pypi.taichi.graphics"]
    end
```

Key aspects of the CI/CD integration:

1. **Automated Testing**:
   - The `testing.yml` workflow runs tests on multiple platforms
   - Tests are executed using the `run_tests.py` script
   - Matrix builds test different combinations of OS, compiler, and backends

2. **Release Builds**:
   - The `release.yml` workflow handles official releases and nightly builds
   - Version information is extracted from `version.txt`
   - Changelog is generated using `make_changelog.py`

3. **Package Distribution**:
   - Official releases are published to PyPI
   - Nightly builds are published to a self-hosted PyPI server at `pypi.taichi.graphics`
   - Wheels are built for multiple platforms with different backend combinations

The CI/CD system ensures that Taichi is continuously tested across different platforms and configurations, maintaining compatibility and stability.

Sources: [README.md:6-10](), [README.md:72-76](), [misc/make_changelog.py:1-117]()

## Conclusion

Taichi's build system provides a flexible and powerful way to compile the language for various platforms and with different backend options. By understanding the build system, you can customize the build process to suit your needs, enable specific backends, and troubleshoot common issues.

---

# Page: Testing and CI/CD

## Pull Request Management

Taichi includes workflows for managing pull requests:

### PR Title Checks

The PR title check workflow ensures that pull request titles follow the project's conventions:

```mermaid
flowchart TD
    PREvent["PR opened, synchronized,\nreopened, or edited"] --> TitleCheck["Check PR Title Format"]
    TitleCheck -->|"Valid format"| Success["Success"]
    TitleCheck -->|"Invalid format"| Failure["Failure"]
```

Sources:
- [.github/workflows/pull_request.yml:1-31]()

### ghstack Landing

The ghstack landing workflow is used to land stacked pull requests:

```mermaid
flowchart TD
    Trigger["Repository Dispatch\n(land-command)"] --> CheckPermissions["Check Permissions"]
    CheckPermissions --> CheckCIStatus["Check CI Status"]
    CheckCIStatus -->|"All checks pass"| LandPR["Land PR using ghstack"]
    CheckCIStatus -->|"Checks failing"| FailWithComment["Fail with Comment"]
```

Sources:
- [.github/workflows/ghstack_land.yml:1-49]()
## Continuous Deployment

In addition to the main testing and release workflows, Taichi has additional workflows for continuous deployment:

### Build Workflow

The build workflow (`build.yaml`) is used to build Taichi wheels for different platforms and Python versions:

```mermaid
flowchart TD
    Trigger["Workflow Call or\nManual Dispatch"] --> BuildID["Generate Build ID"]
    BuildID --> ParallelBuilds["Parallel Build Jobs"]
    
    subgraph "Build Jobs"
        MacOS["macOS-x86 Build"]
        Linux["Linux Build"]
        AMDGPU["AMDGPU Build"]
        Windows["Windows Build"]
        M1["M1 Build"]
        iOS["iOS C-API Build"]
    end
    
    ParallelBuilds --> BuildJobs["Execute Build Jobs"]
    BuildJobs --> UploadArtifacts["Upload Artifacts to\nS3-compatible Storage"]
```

Sources:
- [.github/workflows/build.yaml:1-354]()

### Workflow Initiator

The workflow initiator (`initiator.yaml`) is used to trigger builds on pushes to master or release branches:

```mermaid
flowchart TD
    Trigger["Push to master or rc-*"] --> Preparation["Preparation Job"]
    Preparation --> BuildID["Generate Build ID"]
    BuildID --> BuildWorkflow["Trigger Build Workflow"]
    BuildWorkflow --> SaveMetadata["Save Build Metadata"]
```

Sources:
- [.github/workflows/initiator.yaml:1-76]()
## Performance Monitoring

Taichi includes a performance monitoring workflow that runs benchmarks to track performance over time:

```mermaid
flowchart TD
    Trigger["Push to master, manual trigger,\nor benchmark command"] --> BuildJob["Performance Monitoring Job"]
    BuildJob --> PrepareEnv["Prepare Environment"]
    PrepareEnv --> BuildTaichi["Build Taichi Wheel"]
    BuildTaichi --> SetupGPU["Setup GPU\n(Pin memory/core frequencies)"]
    SetupGPU --> RunBenchmarks["Run Benchmarks"]
    RunBenchmarks --> UploadResults["Upload Results to\nBenchmark Database"]
```

The performance monitoring system helps detect performance regressions and track improvements over time.

Sources:
- [.github/workflows/perf.yml:1-89]()
# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/ghstack_land.yml](.github/workflows/ghstack_land.yml)
- [.github/workflows/initiator.yaml](.github/workflows/initiator.yaml)
- [.github/workflows/perf.yml](.github/workflows/perf.yml)
- [.github/workflows/pull_request.yml](.github/workflows/pull_request.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/scripts/aot-demo.sh](.github/workflows/scripts/aot-demo.sh)
- [.github/workflows/scripts/common-utils.ps1](.github/workflows/scripts/common-utils.ps1)
- [.github/workflows/scripts/common-utils.sh](.github/workflows/scripts/common-utils.sh)
- [.github/workflows/scripts/ghstack-perm-check.py](.github/workflows/scripts/ghstack-perm-check.py)
- [.github/workflows/scripts/ti_build/llvm.py](.github/workflows/scripts/ti_build/llvm.py)
- [.github/workflows/scripts/ti_build/vulkan.py](.github/workflows/scripts/ti_build/vulkan.py)
- [.github/workflows/scripts/unix_test.sh](.github/workflows/scripts/unix_test.sh)
- [.github/workflows/scripts/win_test.ps1](.github/workflows/scripts/win_test.ps1)
- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [ci/Dockerfile.tpl](ci/Dockerfile.tpl)
- [ci/assets/dot-android.tgz](ci/assets/dot-android.tgz)
- [ci/fix-ci-image-version](ci/fix-ci-image-version)
- [cpp_examples/rhi_examples/shaders/2_triangle.vert.spv.h](cpp_examples/rhi_examples/shaders/2_triangle.vert.spv.h)
- [requirements_test.txt](requirements_test.txt)
- [taichi/analysis/gather_dynamically_indexed_pointers.cpp](taichi/analysis/gather_dynamically_indexed_pointers.cpp)
- [taichi/transforms/cache_loop_invariant_global_vars.cpp](taichi/transforms/cache_loop_invariant_global_vars.cpp)
- [taichi/transforms/loop_invariant_detector.h](taichi/transforms/loop_invariant_detector.h)
- [tests/python/conftest.py](tests/python/conftest.py)
- [tests/python/test_cache_loop_invariant.py](tests/python/test_cache_loop_invariant.py)
- [tests/run_tests.py](tests/run_tests.py)

</details>



This page documents the testing framework and Continuous Integration/Continuous Deployment (CI/CD) pipeline used in the Taichi project. It covers how tests are written and executed, how the test runner works, and how the CI/CD system automates building, testing, and releasing Taichi.

## Overview

Taichi uses a comprehensive testing infrastructure to ensure code quality and prevent regressions. This infrastructure consists of:

1. A pytest-based testing framework for both Python and C++ tests
2. A custom test runner for orchestrating test execution
3. A CI/CD pipeline implemented with GitHub Actions
4. A release automation system for publishing packages to PyPI

```mermaid
graph TD
    subgraph "Local Development"
        Developer["Developer"] -->|"Writes Tests"| TestCases["Test Cases"]
        TestCases -->|"Run Locally"| TestRunner["Test Runner\n(run_tests.py)"]
        TestRunner -->|"Reports"| Results["Test Results"]
        Results -->|"Feedback"| Developer
    end
    
    subgraph "CI/CD Process"
        Developer -->|"Push/PR"| GitHub["GitHub Repository"]
        GitHub -->|"Triggers"| CIWorkflow["CI Workflow\n(testing.yml)"]
        CIWorkflow -->|"Runs tests on\nmultiple platforms"| BuildJobs["Build & Test Jobs"]
        BuildJobs -->|"Report status"| PRChecks["PR Checks"]
        
        Schedule["Daily Schedule\nor Manual Trigger"] -->|"Triggers"| ReleaseWorkflow["Release Workflow\n(release.yml)"]
        ReleaseWorkflow -->|"Build, test,\npublish"| PyPI["PyPI Repository"]
    end
```

Sources:
- [.github/workflows/testing.yml:1-938]()
- [.github/workflows/release.yml:1-374]()
- [tests/run_tests.py:1-287]()

## Test Framework

Taichi's test framework is built on pytest with custom extensions to support multiple backends and parallelized test execution.

### Test Organization

Tests are organized into two main categories:
1. **Python Tests**: Located in `tests/python/`
2. **C++ Tests**: Located in `tests/cpp/`

Both types of tests are discovered and executed through the same unified test runner, `run_tests.py`.

```mermaid
flowchart TD
    RunTests["run_tests.py"] --> PyTest["pytest"]
    
    PyTest --> Python["Python Tests"]
    PyTest --> CPP["C++ Tests"]
    
    subgraph "Test Selection"
        Python -->|"-k parameter"| KeywordFilter["Keyword Filter"]
        Python -->|"-m parameter"| MarkerFilter["Marker Filter"]
        Python -->|"-a parameter"| ArchFilter["Architecture Filter"]
        
        CPP -->|"-k parameter"| CppKeywordFilter["Keyword Filter"]
        CPP -->|"-m parameter"| CppMarkerFilter["Marker Filter"]
    end
    
    subgraph "Test Execution"
        KeywordFilter --> Parallel["Parallel Tests"]
        MarkerFilter --> Parallel
        ArchFilter --> Parallel
        
        KeywordFilter --> Serial["Serial Tests"]
        MarkerFilter --> Serial
        ArchFilter --> Serial
        
        CppKeywordFilter --> CppTests["C++ Tests"]
        CppMarkerFilter --> CppTests
    end
```

Sources:
- [tests/run_tests.py:10-81]()
- [tests/run_tests.py:84-148]()
- [tests/python/conftest.py:1-70]()

### Backend-Specific Testing

Taichi supports multiple backends (CPU, CUDA, Vulkan, Metal, etc.), and the test framework allows running tests on specific backends using the `-a` option:

```mermaid
flowchart TD
    TestRunner["run_tests.py"] -->|"-a cpu"| CPUTests["CPU Tests"]
    TestRunner -->|"-a cuda"| CUDATests["CUDA Tests"]
    TestRunner -->|"-a vulkan"| VulkanTests["Vulkan Tests"]
    TestRunner -->|"-a metal"| MetalTests["Metal Tests"]
    TestRunner -->|"-a opengl"| OpenGLTests["OpenGL Tests"]
    TestRunner -->|"-a gles"| GLESTests["GLES Tests"]
    TestRunner -->|"-a amdgpu"| AMDGPUTests["AMDGPU Tests"]
    
    subgraph "Environment Setup"
        CPUTests --> CPUEnv["ti.init(arch=ti.cpu)"]
        CUDATests --> CUDAEnv["ti.init(arch=ti.cuda)"]
        VulkanTests --> VulkanEnv["ti.init(arch=ti.vulkan)"]
        MetalTests --> MetalEnv["ti.init(arch=ti.metal)"]
        OpenGLTests --> OpenGLEnv["ti.init(arch=ti.opengl)"]
        GLESTests --> GLESEnv["ti.init(arch=ti.gles)"]
        AMDGPUTests --> AMDGPUEnv["ti.init(arch=ti.amdgpu)"]
    end
```

Sources:
- [.github/workflows/scripts/unix_test.sh:91-129]()
- [.github/workflows/scripts/win_test.ps1:56-81]()
- [tests/run_tests.py:192-234]()

## Running Tests Locally

### Test Runner

The `run_tests.py` script is the main entry point for running tests. It provides a range of command-line options to customize test execution:

| Option | Description |
|--------|-------------|
| `-c`, `--cpp` | Run C++ tests only |
| `-s`, `--show` | Show test output |
| `-v`, `--verbose` | Run with verbose output |
| `-r`, `--rerun` | Rerun failed tests |
| `-k`, `--keys` | Filter tests by keywords |
| `-m`, `--marks` | Filter tests by markers |
| `-f`, `--failed-first` | Run previously failed tests first |
| `-x`, `--fail-fast` | Exit on first test failure |
| `-C`, `--coverage` | Record test coverage |
| `-t`, `--threads` | Number of threads for parallel testing |
| `-a`, `--arch` | Select backend(s) to run tests on |
| `-n`, `--exclusive` | Exclude specified architectures |
| `--with-offline-cache` | Run tests with offline cache |
| `-T`, `--timeout` | Set test timeout (in seconds) |

Example usage:
```bash
# Run all Python tests on the CUDA backend
python tests/run_tests.py -a cuda

# Run specific C++ tests related to "sparse"
python tests/run_tests.py --cpp -k sparse

# Run tests with 4 parallel processes on CPU
python tests/run_tests.py -t 4 -a cpu
```

Sources:
- [tests/run_tests.py:84-222]()
- [requirements_test.txt:1-19]()

### Test Parallelization and Resource Management

The test runner manages parallel execution of tests while controlling resource consumption. It uses a customized version of pytest-xdist that can detect test failures and appropriately retire workers. For example, CUDA tests are run with limited GPU memory to prevent out-of-memory errors:

```mermaid
flowchart TD
    Runner["run_tests.py"] -->|"Determine Parallelism"| ParallelConfig["Configure Parallelism\nbased on resources"]
    ParallelConfig -->|"Memory-intensive\nor GPU tests"| LimitedParallel["Limited Parallelism\n(e.g., 8 for CUDA)"]
    ParallelConfig -->|"CPU-only tests"| MaxParallel["Maximum Parallelism\n(based on CPU cores)"]
    
    LimitedParallel --> PyTestXDist["pytest-xdist\n(worksteal)"]
    MaxParallel --> PyTestXDist
    
    subgraph "Resource Management"
        PyTestXDist -->|"CUDA_ERROR_OUT_OF_MEMORY"| RetireWorker["Retire Worker\n(without layoff)"]
        PyTestXDist -->|"Other Error"| LayoffWorker["Retire Worker\n(with layoff)"]
    end
```

Sources:
- [tests/python/conftest.py:45-69]()
- [.github/workflows/scripts/unix_test.sh:91-126]()
- [.github/workflows/scripts/win_test.ps1:56-81]()

## CI/CD Pipeline

Taichi uses GitHub Actions for its CI/CD pipeline, with separate workflows for testing and releasing.

### Testing Workflow

The main testing workflow (`testing.yml`) is triggered on:
- Pull requests (opened, synchronized, reopened)
- Pushes to `master` and `rc-*` branches
- Daily scheduled runs

```mermaid
flowchart TD
    Trigger["PR, Push, or Schedule"] --> Concurrency["Concurrency Setup\n(Cancel in-progress)"]
    Concurrency --> ShowEnviron["Show Environment\nVariables"]
    ShowEnviron --> CheckFiles["Check Modified Files"]
    
    CheckFiles -->|"No code changes\n(only docs, etc.)"| Skip["Skip Tests"]
    CheckFiles -->|"Code changes"| StaticAnalysis["Static Analysis\n(clang-tidy)"]
    
    StaticAnalysis --> ParallelJobs["Parallel Build & Test Jobs"]
    
    subgraph "Build & Test Jobs"
        GPU["Linux GPU\n(sm70 and others)"]
        AMDGPU["Linux AMDGPU"]
        Windows["Windows\n(sm70 and others)"]
        M1["Apple M1"]
        iOSCAPI["iOS C-API"]
        Docs["Documentation"]
        AOT["AOT on GPU"]
    end
    
    ParallelJobs --> Jobs["Execute Jobs"]
    Jobs --> UploadArtifacts["Upload Artifacts\n(on failure)"]
```

Sources:
- [.github/workflows/testing.yml:1-24]()
- [.github/workflows/testing.yml:26-86]()
- [.github/workflows/testing.yml:186-937]()

### Build and Test Process

Each build and test job follows a similar pattern:

```mermaid
flowchart TD
    Checkout["Checkout Code"] --> PrepareEnv["Prepare Environment\n(cache, proxies, etc.)"]
    PrepareEnv --> Build["Build & Install\n(build.py)"]
    Build --> Test["Run Tests\n(unix_test.sh/win_test.ps1)"]
    
    Test --> CPPTests["C++ Tests"]
    Test --> PythonTests["Python Tests"]
    Test --> ReleaseTests["Release Tests\n(if enabled)"]
    
    subgraph "Python Tests"
        PythonTests --> Backend1["Backend 1\n(e.g., CPU)"]
        PythonTests --> Backend2["Backend 2\n(e.g., CUDA)"]
        PythonTests --> BackendN["Backend N\n(e.g., Vulkan)"]
        
        Backend1 --> Parallelism1["Parallel Tests"]
        Backend1 --> Serial1["Serial Tests"]
        
        Backend2 --> Parallelism2["Parallel Tests"]
        Backend2 --> Serial2["Serial Tests"]
    end
    
    Test -->|"Failure"| SaveArtifacts["Save Wheel &\nBad Captures"]
```

Sources:
- [.github/workflows/testing.yml:186-263]()
- [.github/workflows/scripts/unix_test.sh:1-129]()
- [.github/workflows/scripts/win_test.ps1:1-106]()

### Release Workflow

The release workflow (`release.yml`) is triggered either on a schedule (daily for nightly builds) or manually with a version parameter:

```mermaid
flowchart TD
    Trigger["Manual or Schedule"] --> AddVersion["Add Version to Database\n(production release only)"]
    AddVersion --> MatrixPrep["Matrix Preparation\n(Python versions)"]
    
    MatrixPrep --> LinuxBuild["Linux Builds\n(multiple Python versions)"]
    MatrixPrep --> M1Build["M1 Builds\n(multiple Python versions)"]
    MatrixPrep --> WindowsBuild["Windows Builds\n(multiple Python versions)"]
    
    LinuxBuild & M1Build & WindowsBuild --> DownloadArtifacts["Download All Artifacts"]
    DownloadArtifacts --> UploadPyPI["Upload to PyPI"]
    
    UploadPyPI -->|"Production Release"| CreateRelease["Create GitHub Release\n(with changelog)"]
```

Sources:
- [.github/workflows/release.yml:1-28]()
- [.github/workflows/release.yml:31-71]()
- [.github/workflows/release.yml:66-302]()
- [.github/workflows/release.yml:302-374]()

## Writing Tests

### Python Tests

Python tests use pytest with Taichi's custom fixtures and decorators:

```python
# Import test utilities
import taichi as ti
from tests import test_utils

# Use the @test decorator to handle different backends
@test_utils.test(arch=[ti.cuda, ti.cpu])
def test_my_feature():
    # Test implementation
    assert ti.init() is not None
```

Key test components:
- The `@test_utils.test` decorator initializes Taichi with the appropriate backend(s)
- The `wanted_arch` fixture in `conftest.py` sets up the appropriate architecture
- Tests can use markers like `@pytest.mark.run_in_serial` to indicate they need exclusive resources

Sources:
- [tests/python/conftest.py:15-36]()
- [tests/python/test_cache_loop_invariant.py:1-27]()

### Test Markers

Taichi uses pytest markers to categorize tests:

| Marker | Purpose |
|--------|---------|
| `run_in_serial` | Tests that should not run in parallel |
| `sm70` | Tests specific to NVIDIA Compute Capability 7.0 GPUs |
| `torch` | Tests that involve PyTorch integration |
| `paddle` | Tests that involve PaddlePaddle integration |

Sources:
- [.github/workflows/testing.yml:347-356]()
- [.github/workflows/scripts/unix_test.sh:76-79]()
- [tests/python/conftest.py:18-31]()

## Special Testing Scenarios

### AOT (Ahead-of-Time) Tests

The CI pipeline includes specific jobs for testing Ahead-of-Time compilation functionality:

```mermaid
flowchart TD
    AOTJob["AOT Test Job"] --> PrepareEnv["Prepare Environment"]
    PrepareEnv --> BuildTaichi["Build Taichi"]
    BuildTaichi --> InstallWheel["Install Wheel"]
    InstallWheel --> CheckCAPI["Check C-API Export Symbols"]
    CheckCAPI --> BuildHeadlessDemos["Build & Run C-API Headless Demos"]
    BuildHeadlessDemos --> CompatTest["Run Compatibility Tests"]
```

Sources:
- [.github/workflows/testing.yml:846-937]()
- [.github/workflows/scripts/aot-demo.sh:151-197]()

### Documentation Testing

The CI pipeline includes a job specifically for testing documentation:

```mermaid
flowchart TD
    DocsJob["Documentation Test Job"] --> CheckModifiedDocs["Check Modified Markdown Files"]
    CheckModifiedDocs -->|"Uncovered docs"| Fail["Fail (Add to cover-in-ci.lst)"]
    CheckModifiedDocs -->|"All covered"| Build["Build & Install"]
    Build --> RunTests["Run Documentation Tests"]
```

Sources:
- [.github/workflows/testing.yml:528-596]()

## Platform-Specific Considerations

Taichi's test system supports multiple platforms with specific optimizations:

| Platform | Special Considerations |
|----------|------------------------|
| Linux GPU | Uses CUDA and Vulkan, runs tests in Docker containers |
| Linux AMDGPU | Uses ROCm for AMD GPU testing |
| Windows | Uses Visual Studio for building |
| Apple M1 | Uses arm64 architecture, includes Metal backend tests |
| iOS | Builds static C-API library for iOS |

Sources:
- [.github/workflows/testing.yml:186-263]() (Linux GPU)
- [.github/workflows/testing.yml:273-339]() (AMDGPU)
- [.github/workflows/testing.yml:342-421]() (Windows)
- [.github/workflows/testing.yml:423-497]() (Apple M1)
- [.github/workflows/testing.yml:500-526]() (iOS C-API)

## Caching and Optimization

The CI/CD pipeline uses several optimization techniques to speed up builds:

```mermaid
flowchart TD
    PrepareEnv["Prepare Environment"] --> BuildCache["Setup Build Cache"]
    BuildCache --> GitCache["Git Cache"]
    BuildCache --> PipCache["PIP Cache"]
    BuildCache --> CompilerCache["Compiler Cache\n(sccache/ccache)"]
    
    Build["Build Taichi"] --> CompilerCache
    Build --> GitCache
    
    PipCache --> InstallDependencies["Install Dependencies"]
```

Sources:
- [.github/workflows/scripts/common-utils.sh:67-88]()
- [.github/workflows/scripts/common-utils.ps1:163-190]()

The testing system also supports an offline cache feature that can be tested specifically:

```bash
python tests/run_tests.py --with-offline-cache --rerun-with-offline-cache 2
```

Sources:
- [tests/run_tests.py:216-266]()

---

# Page: C API

# C API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [c_api/tests/c_api_behavior_test.cpp](c_api/tests/c_api_behavior_test.cpp)
- [cmake/TaichiCAPI.cmake](cmake/TaichiCAPI.cmake)
- [cmake/TaichiCAPITests.cmake](cmake/TaichiCAPITests.cmake)
- [cmake/TaichiCXXFlags.cmake](cmake/TaichiCXXFlags.cmake)
- [cmake/TaichiCore.cmake](cmake/TaichiCore.cmake)
- [cmake/TaichiExamples.cmake](cmake/TaichiExamples.cmake)
- [cmake/TaichiTests.cmake](cmake/TaichiTests.cmake)
- [cpp_examples/aot_save.cpp](cpp_examples/aot_save.cpp)
- [cpp_examples/autograd.cpp](cpp_examples/autograd.cpp)
- [cpp_examples/run_snode.cpp](cpp_examples/run_snode.cpp)
- [misc/make_changelog.py](misc/make_changelog.py)
- [taichi/rhi/common/unified_allocator.cpp](taichi/rhi/common/unified_allocator.cpp)
- [taichi/rhi/common/unified_allocator.h](taichi/rhi/common/unified_allocator.h)
- [taichi/rhi/cuda/cuda_profiler.cpp](taichi/rhi/cuda/cuda_profiler.cpp)
- [taichi/system/timer.cpp](taichi/system/timer.cpp)
- [tests/cpp/aot/dx12/aot_save_load_test.cpp](tests/cpp/aot/dx12/aot_save_load_test.cpp)
- [tests/cpp/ir/ir_builder_test.cpp](tests/cpp/ir/ir_builder_test.cpp)
- [tests/cpp/ir/ndarray_kernel.cpp](tests/cpp/ir/ndarray_kernel.cpp)
- [tests/cpp/rhi/common/host_memory_pool_test.cpp](tests/cpp/rhi/common/host_memory_pool_test.cpp)
- [tests/cpp/transforms/inlining_test.cpp](tests/cpp/transforms/inlining_test.cpp)

</details>



The Taichi C API provides a C-compatible interface for integrating Taichi's high-performance computing capabilities into external applications. This API allows developers to use Taichi's computational power without requiring Python, making it suitable for embedding in other languages, applications, or platforms.

## Purpose and Scope

This document covers the C API's architecture, usage patterns, and implementation details. The C API is primarily designed for:

1. Ahead-of-Time (AOT) deployment of Taichi programs
2. Integration with other programming languages and environments
3. Embedding Taichi in applications where Python cannot be used

For information about Python API usage, see [Core Language Features](#2).

## Overview

The Taichi C API provides a thin C-compatible layer over Taichi's core functionality, exposing key features through a set of functions and data structures. It is designed to be minimal yet complete, allowing developers to leverage Taichi's computational capabilities from C/C++ and other languages that support C bindings.

```mermaid
graph TD
    subgraph "External Application"
        APP["Application Code"]
    end
    
    subgraph "Taichi C API Layer"
        CAPI["C API Functions<br/>taichi_*.h"]
        IMPL["C API Implementation<br/>taichi_*_impl.cpp"]
    end
    
    subgraph "Taichi Core"
        CORE["Taichi Core Library"]
        RUNTIME["Runtime System"]
        BACKENDS["Backend Implementations<br/>(LLVM, Vulkan, etc.)"]
    end
    
    APP --> CAPI
    CAPI --> IMPL
    IMPL --> CORE
    CORE --> RUNTIME
    RUNTIME --> BACKENDS
```

Sources: [c_api/include/taichi/taichi.h](), [c_api/include/taichi/taichi_core.h](), [c_api/src/taichi_core_impl.cpp](), [cmake/TaichiCAPI.cmake:1-223]()

## API Structure

The C API is organized into several header files, each focusing on a specific aspect of Taichi's functionality:

| Header File | Purpose |
|-------------|---------|
| `taichi_platform.h` | Platform-specific definitions and macros |
| `taichi_core.h` | Core functionality and common data structures |
| `taichi.h` | Main API entry point that includes all other headers |
| `taichi_cpu.h` | CPU backend specific functionality |
| `taichi_cuda.h` | CUDA backend specific functionality (when available) |
| `taichi_vulkan.h` | Vulkan backend specific functionality (when available) |
| `taichi_opengl.h` | OpenGL backend specific functionality (when available) |
| `taichi_metal.h` | Metal backend specific functionality (when available) |

Sources: [cmake/TaichiCAPI.cmake:20-57]()

## Build Configuration

The C API can be built as either a shared library or a static library, controlled by CMake options:

- `TI_WITH_C_API`: Enables building the C API (default: ON)
- `TI_WITH_STATIC_C_API`: Builds a static C API library (default: OFF, macOS only)

```mermaid
flowchart TD
    subgraph "CMake Configuration"
        CMAKE["CMakeLists.txt"]
        CAPI_CMAKE["TaichiCAPI.cmake"]
    end
    
    subgraph "Build Targets"
        SHARED["Shared Library<br/>libtaichi_c_api.so/.dylib/.dll"]
        STATIC["Static Library<br/>libtaichi_c_api.a (macOS only)"]
    end
    
    CMAKE --> CAPI_CMAKE
    CAPI_CMAKE --> SHARED
    CAPI_CMAKE --> STATIC
    
    SHARED -.-> INSTALL["Install to c_api/lib"]
    STATIC -.-> INSTALL
```

Sources: [CMakeLists.txt:206-221](), [cmake/TaichiCAPI.cmake:1-223]()

## Core Components

### Runtime

The runtime (`TiRuntime`) is the central component of the C API, representing a Taichi execution environment for a specific backend (CPU, CUDA, Vulkan, etc.).

```c
TiRuntime ti_create_runtime(TiArch arch, uint32_t device_index);
void ti_destroy_runtime(TiRuntime runtime);
```

Sources: [c_api/tests/c_api_behavior_test.cpp:11-26]()

### Memory Management

The C API provides functions for allocating and managing memory on the device:

```c
TiMemory ti_allocate_memory(TiRuntime runtime, const TiMemoryAllocateInfo *allocate_info);
void ti_free_memory(TiRuntime runtime, TiMemory memory);
void *ti_map_memory(TiRuntime runtime, TiMemory memory);
void ti_unmap_memory(TiRuntime runtime, TiMemory memory);
```

Sources: [c_api/tests/c_api_behavior_test.cpp:95-237]()

### AOT Module Loading

The C API supports loading and executing Ahead-of-Time (AOT) compiled Taichi modules:

```c
TiAotModule ti_load_aot_module(TiRuntime runtime, const char *module_path);
void ti_destroy_aot_module(TiAotModule module);
TiComputeGraph ti_get_aot_module_compute_graph(TiAotModule module, const char *name);
```

Sources: [c_api/tests/c_api_behavior_test.cpp:387-504]()

## Architecture

The C API follows a handle-based design pattern, where opaque handles represent Taichi objects. This approach provides a clean separation between the API and implementation while maintaining type safety.

```mermaid
classDiagram
    class "TiRuntime" {
        <<handle>>
    }
    
    class "TiMemory" {
        <<handle>>
    }
    
    class "TiImage" {
        <<handle>>
    }
    
    class "TiAotModule" {
        <<handle>>
    }
    
    class "TiComputeGraph" {
        <<handle>>
    }
    
    class "TiKernel" {
        <<handle>>
    }
    
    TiRuntime --> TiMemory : allocates
    TiRuntime --> TiImage : allocates
    TiRuntime --> TiAotModule : loads
    TiAotModule --> TiComputeGraph : contains
    TiAotModule --> TiKernel : contains
```

Sources: [c_api/include/taichi/taichi_core.h]()

## Implementation Details

The C API implementation is organized into several source files, each handling a specific backend or functionality:

1. `taichi_core_impl.cpp`: Core functionality implementation
2. `taichi_llvm_impl.cpp`: LLVM-based backends (CPU, CUDA)
3. `taichi_gfx_impl.cpp`: Graphics API backends (Vulkan, OpenGL, Metal)
4. Backend-specific implementations:
   - `taichi_vulkan_impl.cpp`
   - `taichi_opengl_impl.cpp`
   - `taichi_metal_impl.mm`

The implementation uses a technique to avoid exporting third-party symbols from the shared library:

```mermaid
flowchart TD
    subgraph "C API Implementation"
        CORE_IMPL["taichi_core_impl.cpp"]
        LLVM_IMPL["taichi_llvm_impl.cpp"]
        GFX_IMPL["taichi_gfx_impl.cpp"]
        BACKEND_IMPL["Backend-specific implementations"]
    end
    
    subgraph "Symbol Visibility Control"
        LINUX["Linux: --version-script"]
        MAC["macOS: -exported_symbols_list"]
        WIN["Windows: .def file (implicit)"]
    end
    
    CORE_IMPL --> LINUX
    CORE_IMPL --> MAC
    CORE_IMPL --> WIN
    
    LLVM_IMPL --> CORE_IMPL
    GFX_IMPL --> CORE_IMPL
    BACKEND_IMPL --> GFX_IMPL
```

Sources: [cmake/TaichiCAPI.cmake:80-91]()

## Memory Model

The C API uses a unified memory allocator to manage memory across different backends:

```mermaid
flowchart TD
    subgraph "Memory Allocation"
        ALLOCATE["ti_allocate_memory()"]
        MAP["ti_map_memory()"]
        UNMAP["ti_unmap_memory()"]
        FREE["ti_free_memory()"]
    end
    
    subgraph "Internal Memory Management"
        UNIFIED["UnifiedAllocator"]
        HOST_POOL["HostMemoryPool"]
    end
    
    ALLOCATE --> UNIFIED
    MAP --> UNIFIED
    UNMAP --> UNIFIED
    FREE --> UNIFIED
    
    UNIFIED --> HOST_POOL
```

Sources: [taichi/rhi/common/unified_allocator.h:1-42](), [taichi/rhi/common/unified_allocator.cpp:1-112](), [tests/cpp/rhi/common/host_memory_pool_test.cpp:1-38]()

## Error Handling

The C API uses a global error state mechanism to report errors. Each function returns a status code or a handle, and detailed error information can be retrieved using error query functions:

```c
TiError ti_get_last_error(const char **message);
```

Sources: [c_api/tests/c_api_behavior_test.cpp:11-504]()

## C++ Wrapper

In addition to the C API, Taichi provides a C++ wrapper that offers a more idiomatic C++ interface while still maintaining compatibility with the C API:

```mermaid
flowchart TD
    subgraph "C++ Application"
        CPP_APP["Application Code"]
    end
    
    subgraph "C++ Wrapper"
        CPP_WRAPPER["taichi.hpp"]
        CPP_CLASSES["C++ Classes<br/>(Runtime, Memory, AotModule, etc.)"]
    end
    
    subgraph "C API"
        C_API["C API Functions"]
    end
    
    CPP_APP --> CPP_CLASSES
    CPP_CLASSES --> CPP_WRAPPER
    CPP_WRAPPER --> C_API
```

Sources: [cmake/TaichiCAPI.cmake:135-141]()

## Installation

The C API is installed as part of the Taichi package, with headers and libraries placed in appropriate directories:

```
<install_prefix>/
├── c_api/
│   ├── include/
│   │   └── taichi/
│   │       ├── taichi.h
│   │       ├── taichi_core.h
│   │       ├── taichi_platform.h
│   │       ├── taichi_cpu.h
│   │       ├── taichi_cuda.h
│   │       ├── ...
│   │       └── cpp/
│   │           └── taichi.hpp
│   ├── lib/
│   │   └── libtaichi_c_api.so/.dylib/.dll
│   └── runtime/
│       └── (LLVM bitcode files)
└── taichi/
    └── lib/
        └── cmake/
            └── taichi/
                ├── TaichiConfig.cmake
                ├── TaichiConfigVersion.cmake
                └── TaichiTargets.cmake
```

Sources: [cmake/TaichiCAPI.cmake:117-195]()

## Testing

The C API includes a comprehensive test suite to ensure functionality and compatibility:

```mermaid
flowchart TD
    subgraph "C API Tests"
        BEHAVIOR["c_api_behavior_test.cpp<br/>Tests error handling and edge cases"]
        INTERFACE["c_api_interface_test.cpp<br/>Tests normal API usage"]
        UTILS["c_api_test_utils.cpp<br/>Common test utilities"]
    end
    
    subgraph "Test Framework"
        GTEST["Google Test Framework"]
        FIXTURE["Test Fixtures"]
    end
    
    BEHAVIOR --> UTILS
    INTERFACE --> UTILS
    UTILS --> FIXTURE
    FIXTURE --> GTEST
```

Sources: [cmake/TaichiCAPITests.cmake:1-93](), [c_api/tests/c_api_behavior_test.cpp:1-504]()

## Usage Example

Here's a simplified example of using the C API to load and execute an AOT module:

```c
// Initialize a Taichi runtime
TiRuntime runtime = ti_create_runtime(TI_ARCH_VULKAN, 0);

// Load an AOT module
TiAotModule module = ti_load_aot_module(runtime, "path/to/module");

// Get a compute graph from the module
TiComputeGraph graph = ti_get_aot_module_compute_graph(module, "graph_name");

// Allocate memory for inputs/outputs
TiMemoryAllocateInfo alloc_info = {
    .size = 1024,
    .usage = TI_MEMORY_USAGE_STORAGE_BIT
};
TiMemory memory = ti_allocate_memory(runtime, &alloc_info);

// Map memory for CPU access
void *ptr = ti_map_memory(runtime, memory);
// ... write data to ptr ...
ti_unmap_memory(runtime, memory);

// Set graph inputs and run
ti_launch_compute_graph(runtime, graph, /* args */);

// Clean up
ti_destroy_aot_module(module);
ti_free_memory(runtime, memory);
ti_destroy_runtime(runtime);
```

Sources: [c_api/tests/c_api_behavior_test.cpp:387-504]()

## Conclusion

The Taichi C API provides a powerful interface for integrating Taichi's computational capabilities into external applications. By offering a C-compatible layer over Taichi's core functionality, it enables developers to leverage Taichi's performance benefits in a wide range of environments beyond Python.