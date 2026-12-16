<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/TRELLIS.2 · extra page Eigen Integration · fetched 2026-11-19 -->

# Eigen Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the integration of the Eigen linear algebra library into TRELLIS.2 via Git submodule. Eigen provides C++ template-based mathematical operations that may be utilized by the O-Voxel package for efficient matrix and vector computations. For information about the O-Voxel package that depends on Eigen, see [O-Voxel Package](#4.2.1). For details on other high-performance backends, see [High-Performance Backends](#4.2).

---

## Overview

**Eigen** is a C++ template library for linear algebra operations including matrices, vectors, numerical solvers, and related algorithms. It is header-only, meaning it requires no separate compilation or linking steps—templates are instantiated at compile time directly in the consuming code.

In TRELLIS.2, Eigen serves as a potential mathematical backend for the O-Voxel package, providing optimized implementations for:

- Matrix and vector operations
- Linear system solving
- Eigenvalue decomposition
- Geometric transformations
- SIMD-optimized computations

The library is integrated as a third-party dependency specifically for the O-Voxel component, which handles mesh-to-O-Voxel conversion and may require efficient linear algebra operations for geometric processing tasks.

**Sources:** [.gitmodules:1-4](), [README.md:1-224]()

---

## Integration Architecture

```mermaid
graph TB
    subgraph "TRELLIS.2 Repository"
        ROOT["Repository Root<br/>(microsoft/TRELLIS.2)"]
        GITMODULES[".gitmodules<br/>Submodule Configuration"]
        
        subgraph "O-Voxel Package"
            OVOXEL_ROOT["o-voxel/<br/>Package Root"]
            THIRD_PARTY["o-voxel/third_party/<br/>External Dependencies"]
            EIGEN_DIR["o-voxel/third_party/eigen/<br/>Eigen Submodule"]
        end
    end
    
    subgraph "External Repository"
        EIGEN_UPSTREAM["gitlab.com/libeigen/eigen<br/>Upstream Eigen Repository"]
    end
    
    ROOT --> GITMODULES
    ROOT --> OVOXEL_ROOT
    OVOXEL_ROOT --> THIRD_PARTY
    THIRD_PARTY --> EIGEN_DIR
    
    GITMODULES -.Defines.-> EIGEN_DIR
    EIGEN_DIR -.Cloned from.-> EIGEN_UPSTREAM
    
    style EIGEN_DIR fill:#f9f9f9
    style EIGEN_UPSTREAM fill:#f0f0f0
```

**Diagram: Eigen Submodule Structure**

The integration follows a standard Git submodule pattern where Eigen is nested within the O-Voxel package's third-party directory structure. This design isolates the dependency to the specific package that requires it rather than placing it at the repository root.

**Sources:** [.gitmodules:1-4]()

---

## Submodule Configuration

The Eigen library is managed as a Git submodule with the following configuration:

| Property | Value |
|----------|-------|
| **Submodule Path** | `o-voxel/third_party/eigen` |
| **Remote URL** | `https://gitlab.com/libeigen/eigen.git` |
| **Configuration File** | `.gitmodules` |

### Submodule Definition

The submodule is defined in [.gitmodules:1-4]():

```
[submodule "o-voxel/third_party/eigen"]
	path = o-voxel/third_party/eigen
	url = https://gitlab.com/libeigen/eigen.git
```

This configuration enables Git to track a specific commit of the Eigen repository within the TRELLIS.2 codebase, ensuring consistent versions across development environments.

**Sources:** [.gitmodules:1-4]()

---

## Dependency Relationship

```mermaid
graph TB
    subgraph "TRELLIS.2 Component Hierarchy"
        PIPELINE["Trellis2ImageTo3DPipeline<br/>(trellis2.pipelines)"]
        
        subgraph "High-Performance Backends"
            OVOXEL["o-voxel Package<br/>Mesh ↔ O-Voxel Conversion"]
            CUMESH["CuMesh<br/>CUDA Mesh Utilities"]
            FLEXGEMM["FlexGEMM<br/>Sparse Convolution"]
        end
        
        subgraph "Linear Algebra Layer"
            EIGEN["Eigen<br/>C++ Template Library"]
        end
        
        subgraph "Framework Layer"
            CUDA["CUDA Toolkit 12.4"]
            PYTORCH["PyTorch 2.6.0"]
        end
    end
    
    PIPELINE --> OVOXEL
    OVOXEL -.May use.-> EIGEN
    OVOXEL --> CUMESH
    CUMESH --> CUDA
    CUMESH --> PYTORCH
    FLEXGEMM --> CUDA
    
    style EIGEN fill:#f9f9f9
    style OVOXEL fill:#fff4e1
```

**Diagram: Eigen in the Dependency Hierarchy**

Eigen sits at the linear algebra layer, positioned as an optional or conditional dependency for the O-Voxel package. The dotted line indicates that the dependency relationship may be indirect or activated only for certain operations within the O-Voxel codebase.

**Sources:** [.gitmodules:1-4](), [README.md:193-198]()

---

## Installation and Setup

### Cloning with Submodules

When cloning the TRELLIS.2 repository, the `--recursive` flag ensures that Eigen and other submodules are automatically initialized and cloned:

```sh
git clone -b main https://github.com/microsoft/TRELLIS.2.git --recursive
```

This command fetches both the main repository and all registered submodules, including Eigen at `o-voxel/third_party/eigen`.

### Manual Submodule Initialization

If the repository was cloned without the `--recursive` flag, submodules can be initialized manually:

```sh
cd TRELLIS.2
git submodule update --init --recursive
```

This command traverses the `.gitmodules` configuration and clones the Eigen repository into the appropriate path.

**Sources:** [README.md:67-71](), [.gitmodules:1-4]()

---

## Build Integration

### Header-Only Library

Eigen is a header-only library, which means:

- No separate compilation or linking step is required
- C++ source files include Eigen headers directly
- Templates are instantiated at compile time
- No runtime library dependencies are created

### Typical Include Pattern

C++ code in the O-Voxel package that uses Eigen would typically include headers with paths like:

```cpp
#include <Eigen/Core>
#include <Eigen/Dense>
#include <Eigen/Sparse>
#include <Eigen/Geometry>
```

The exact headers included depend on the specific mathematical operations required.

### Compiler Configuration

Build systems (e.g., CMake, setuptools with C++ extensions) must be configured to include the Eigen directory in the header search path:

- **Include Directory**: `o-voxel/third_party/eigen`
- **Preprocessor Definitions**: May require specific Eigen configuration macros
- **Optimization Flags**: Eigen benefits from compiler optimizations like `-O3` and SIMD flags

**Sources:** [README.md:193-198]()

---

## Usage Context in O-Voxel

```mermaid
graph LR
    subgraph "O-Voxel Operations"
        MESH_INPUT["Textured Mesh<br/>Vertices, Faces, UVs"]
        CONVERSION["Geometric Processing<br/>Transform, Project, Interpolate"]
        OVOXEL_OUTPUT["O-Voxel Structure<br/>Sparse Voxel Grid"]
    end
    
    subgraph "Mathematical Operations (Potential Eigen Usage)"
        MATRIX["Matrix Operations<br/>Transformations"]
        VECTOR["Vector Operations<br/>Normals, Directions"]
        SOLVE["Linear Systems<br/>UV Unwrapping, Projection"]
    end
    
    MESH_INPUT --> CONVERSION
    CONVERSION --> MATRIX
    CONVERSION --> VECTOR
    CONVERSION --> SOLVE
    MATRIX --> OVOXEL_OUTPUT
    VECTOR --> OVOXEL_OUTPUT
    SOLVE --> OVOXEL_OUTPUT
    
    style CONVERSION fill:#fff4e1
```

**Diagram: Potential Eigen Usage in O-Voxel Conversion Pipeline**

The O-Voxel package performs bidirectional conversion between textured meshes and the O-Voxel sparse voxel representation. Linear algebra operations that may utilize Eigen include:

| Operation Category | Potential Use Cases |
|--------------------|---------------------|
| **Geometric Transformations** | Applying rotation, scaling, translation matrices to vertices |
| **Normal Calculations** | Computing face and vertex normals via cross products |
| **Coordinate Projections** | Projecting 3D points onto voxel grid coordinates |
| **UV Unwrapping** | Solving for optimal texture coordinate mappings |
| **Attribute Interpolation** | Barycentric coordinate calculations for voxel sampling |

The actual usage of Eigen in the O-Voxel codebase is marked as optional in the system architecture, suggesting that these operations may have alternative implementations or that Eigen is used only for specific optimized paths.

**Sources:** [README.md:41-43](), [README.md:193-194]()

---

## Version Management

### Commit Tracking

Git submodules track a specific commit hash of the upstream repository. The TRELLIS.2 repository maintains a reference to a particular version of Eigen, ensuring:

- **Reproducibility**: All developers and CI systems use the same Eigen version
- **Stability**: Changes in upstream Eigen do not automatically affect the build
- **Controlled Updates**: Eigen version updates require explicit commits to TRELLIS.2

### Updating Eigen

To update Eigen to a newer version:

```sh
cd o-voxel/third_party/eigen
git fetch origin
git checkout <desired-tag-or-commit>
cd ../../..
git add o-voxel/third_party/eigen
git commit -m "Update Eigen to <version>"
```

This workflow allows controlled adoption of newer Eigen releases while maintaining build stability.

**Sources:** [.gitmodules:1-4]()

---

## Relationship to Other Dependencies

Eigen operates independently from other TRELLIS.2 dependencies:

```mermaid
graph TB
    subgraph "C++ Ecosystem"
        EIGEN["Eigen<br/>Header-Only C++"]
        CUDA_CPP["CUDA C++ Code<br/>in CuMesh, O-Voxel"]
    end
    
    subgraph "Python/PyTorch Ecosystem"
        PYTORCH["PyTorch<br/>Python + C++ Extensions"]
        NUMPY["NumPy Arrays"]
        TORCH_TENSOR["torch.Tensor"]
    end
    
    EIGEN -.Used by.-> CUDA_CPP
    CUDA_CPP --> PYTORCH
    PYTORCH --> TORCH_TENSOR
    TORCH_TENSOR -.Interop.-> NUMPY
    
    style EIGEN fill:#f9f9f9
```

**Diagram: Eigen in the Multi-Language Stack**

Key characteristics:

- **Language Boundary**: Eigen operates in the C++ domain, while most TRELLIS.2 code is Python-based
- **No Direct PyTorch Integration**: Eigen matrices and PyTorch tensors exist in separate memory spaces
- **CUDA Interoperability**: Eigen can be used alongside CUDA code in the same C++ compilation units
- **Zero Python Dependency**: Eigen requires no Python interpreter or bindings to function

This separation means Eigen is used exclusively in the lower-level C++ components (O-Voxel, potentially CuMesh) and does not appear in the Python API surface.

**Sources:** [README.md:56-100](), [.gitmodules:1-4]()

---

## Performance Characteristics

### Advantages of Eigen

| Aspect | Benefit |
|--------|---------|
| **Zero Runtime Overhead** | Header-only design eliminates library loading time |
| **Compile-Time Optimization** | Template metaprogramming enables aggressive inlining and specialization |
| **SIMD Vectorization** | Automatic use of SSE, AVX, AVX2, AVX512 instructions when available |
| **Expression Templates** | Lazy evaluation eliminates temporary objects in complex expressions |
| **Cache Efficiency** | Optimized memory access patterns for modern CPU architectures |

### Integration with CUDA

In the context of CUDA-based packages like CuMesh and O-Voxel:

- Eigen can be used for CPU-side preprocessing before GPU transfers
- Small matrices/vectors (e.g., transformation matrices) can be computed on CPU with Eigen
- GPU memory transfers remain managed by CUDA/PyTorch, not Eigen
- Eigen does not have direct CUDA kernel integration (pure CPU library)

**Sources:** [README.md:193-198]()

---

## Build System Considerations

### No Direct User Installation Required

Unlike packages that require explicit installation via `setup.sh` flags (e.g., `--o-voxel`, `--cumesh`, `--flexgemm`), Eigen does not have a dedicated installation flag in the setup script. This suggests:

- Eigen is automatically available once submodules are initialized
- No compilation step is required (header-only)
- Build configuration for O-Voxel handles Eigen header paths internally

### Compiler Requirements

C++ code using Eigen typically requires:

- **C++11 or later**: Modern C++ standard for template features
- **Optimization**: `-O2` or `-O3` flags for performance
- **Architecture Flags**: `-march=native` to enable SIMD instructions
- **No Runtime Linking**: No `-l` flags needed (header-only)

**Sources:** [README.md:84-100]()

---

## Summary Table

| Property | Value |
|----------|-------|
| **Library Name** | Eigen |
| **Type** | C++ Template Library (Header-Only) |
| **Primary Use** | Linear Algebra Operations |
| **Integration Method** | Git Submodule |
| **Location** | `o-voxel/third_party/eigen` |
| **Upstream Repository** | `https://gitlab.com/libeigen/eigen.git` |
| **Primary Consumer** | O-Voxel Package |
| **Dependency Type** | Optional/Indirect (Based on Architecture Diagrams) |
| **User Installation** | Automatic via `git clone --recursive` |
| **Build Requirement** | Include path configuration only |
| **Runtime Dependency** | None (Header-Only) |
| **Language** | C++ |
| **Python Visibility** | None (C++ Backend Only) |

**Sources:** [.gitmodules:1-4](), [README.md:67-71](), [README.md:193-198]()

---

