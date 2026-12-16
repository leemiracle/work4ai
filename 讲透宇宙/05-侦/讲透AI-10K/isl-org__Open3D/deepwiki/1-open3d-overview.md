<!-- source: DeepWiki mcp.deepwiki.com · repo isl-org/Open3D · page 1 Open3D Overview · fetched 2026-11-19 -->

# Open3D Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/0-build-issue-report.yml](.github/ISSUE_TEMPLATE/0-build-issue-report.yml)
- [.github/ISSUE_TEMPLATE/1-bug-report.yml](.github/ISSUE_TEMPLATE/1-bug-report.yml)
- [3rdparty/filament/filament_build.cmake](3rdparty/filament/filament_build.cmake)
- [3rdparty/filament/filament_download.cmake](3rdparty/filament/filament_download.cmake)
- [3rdparty/openblas/openblas.cmake](3rdparty/openblas/openblas.cmake)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [cpp/open3d/ml/pytorch/CMakeLists.txt](cpp/open3d/ml/pytorch/CMakeLists.txt)
- [cpp/open3d/ml/tensorflow/CMakeLists.txt](cpp/open3d/ml/tensorflow/CMakeLists.txt)
- [cpp/open3d/visualization/rendering/filament/FilamentEngine.cpp](cpp/open3d/visualization/rendering/filament/FilamentEngine.cpp)
- [cpp/open3d/visualization/rendering/filament/FilamentEngine.h](cpp/open3d/visualization/rendering/filament/FilamentEngine.h)
- [cpp/pybind/make_python_package.cmake](cpp/pybind/make_python_package.cmake)
- [docs/arm.rst](docs/arm.rst)
- [docs/builddocs.rst](docs/builddocs.rst)
- [docs/compilation.rst](docs/compilation.rst)
- [docs/conf.py](docs/conf.py)
- [docs/getting_started.in.rst](docs/getting_started.in.rst)
- [docs/index.rst](docs/index.rst)
- [docs/introduction.rst](docs/introduction.rst)
- [docs/make_docs.py](docs/make_docs.py)
- [docs/release.md](docs/release.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/sycl.rst](docs/sycl.rst)
- [docs/tutorial/visualization/tensorboard_plugin.rst](docs/tutorial/visualization/tensorboard_plugin.rst)
- [python/README.rst](python/README.rst)
- [python/open3d/__init__.py](python/open3d/__init__.py)
- [python/pyproject.toml](python/pyproject.toml)
- [python/requirements_jupyter_build.txt](python/requirements_jupyter_build.txt)
- [python/requirements_jupyter_install.txt](python/requirements_jupyter_install.txt)
- [python/requirements_test.txt](python/requirements_test.txt)
- [python/setup.py](python/setup.py)
- [util/install_deps_ubuntu.sh](util/install_deps_ubuntu.sh)

</details>



## Purpose and Scope

This document provides a high-level overview of the Open3D library architecture, its major components, and how they fit together. Open3D is an open-source library for 3D data processing that supports both C++ and Python interfaces with capabilities including geometry processing, visualization, scene reconstruction, and machine learning operations with GPU acceleration.

For detailed information about specific subsystems, see:
- Build system and CI/CD: [Build System & CI/CD](#2)
- Core tensor system and device management: [Core Architecture](#3)
- Geometry processing: [Geometry Processing](#4)
- Visualization: [Visualization & Rendering](#5)
- I/O operations: [Input/Output](#6)
- Python bindings: [Python Interface](#7)

---

## What is Open3D?

Open3D is a modern library for 3D data processing that provides:

| Feature Category | Capabilities |
|-----------------|--------------|
| **Data Structures** | Point clouds, triangle meshes, voxel grids, images, RGBD images |
| **Algorithms** | Surface reconstruction, registration, nearest neighbor search, raycasting |
| **Visualization** | Interactive 3D viewer, GUI widgets, physically-based rendering (PBR) |
| **ML Support** | PyTorch and TensorFlow operators for 3D deep learning |
| **Device Support** | CPU, CUDA (GPU), SYCL (cross-platform GPU) |
| **Language APIs** | C++ and Python with pybind11 bindings |
| **Platforms** | Ubuntu 20.04+, macOS 10.15+, Windows 10+, ARM64 Linux/macOS |

**Sources:** [README.md:21-41](), [python/README.rst:23-34]()

---

## Package Structure and Entry Points

Open3D is distributed as Python wheels via PyPI and as C++ binary packages via GitHub releases. The package structure bridges Python and C++ through pybind11 bindings with automatic device selection.

### Python Package Layout

```mermaid
graph TB
    subgraph "Python Package Root"
        INIT["open3d/__init__.py<br/>Package initialization<br/>Device selection"]
        SETUP["setup.py<br/>setuptools configuration"]
        
        subgraph "Platform-specific Bindings"
            CPU["open3d/cpu/pybind*.so<br/>CPU backend module"]
            CUDA["open3d/cuda/pybind*.so<br/>CUDA backend module"]
        end
        
        subgraph "Pure Python Modules"
            VIS["open3d/visualization/<br/>High-level visualization API"]
            ML["open3d/ml/<br/>Machine learning utilities"]
            TOOLS["open3d/tools/cli.py<br/>Command-line interface"]
        end
        
        subgraph "C++ Compiled Modules"
            TORCH["open3d_torch_ops.so<br/>PyTorch operations"]
            TF["open3d_tf_ops.so<br/>TensorFlow operations"]
        end
    end
    
    INIT --> CPU
    INIT --> CUDA
    INIT --> VIS
    INIT --> ML
    SETUP --> INIT
```

**Diagram: Open3D Python package structure with device-specific bindings**

At runtime, `open3d/__init__.py` performs device detection and loads either the CPU or CUDA backend. The selection logic checks `_build_config["BUILD_CUDA_MODULE"]` and queries available CUDA devices using `open3d_core_cuda_device_count()`.

**Sources:** [python/open3d/__init__.py:1-215](), [python/setup.py:16-197](), [cpp/pybind/make_python_package.cmake:1-142]()

---

## High-Level System Architecture

The following diagram shows how Open3D's major subsystems interact, mapping to actual code locations:

```mermaid
graph TB
    subgraph "Build System"
        CMAKE["CMakeLists.txt<br/>Root build configuration"]
        DEPS["3rdparty/find_dependencies.cmake<br/>External library management"]
        CI["github/workflows/*.yml<br/>CI/CD pipelines"]
    end
    
    subgraph "C++ Core Library"
        CORE["cpp/open3d/core/<br/>Tensor, Device, Blob"]
        GEOM_LEGACY["cpp/open3d/geometry/<br/>PointCloud, TriangleMesh<br/>std::vector-based"]
        GEOM_TENSOR["cpp/open3d/t/geometry/<br/>PointCloud, TriangleMesh<br/>Tensor-based"]
        IO["cpp/open3d/io/<br/>cpp/open3d/t/io/<br/>File format handlers"]
    end
    
    subgraph "Rendering System"
        FILAMENT["cpp/open3d/visualization/rendering/filament/<br/>FilamentEngine, FilamentScene"]
        GUI["cpp/open3d/visualization/gui/<br/>Application, Window, Widgets"]
        VIS_LEGACY["cpp/open3d/visualization/<br/>Visualizer classes"]
    end
    
    subgraph "Python Bindings"
        PYBIND_CORE["cpp/pybind/core/<br/>Tensor bindings"]
        PYBIND_GEOM["cpp/pybind/geometry/<br/>Geometry bindings"]
        PYBIND_VIS["cpp/pybind/visualization/<br/>Visualizer bindings"]
        PY_INIT["python/open3d/__init__.py<br/>Device selection logic"]
    end
    
    subgraph "ML Operations"
        TORCH_OPS["cpp/open3d/ml/pytorch/<br/>open3d_torch_ops"]
        TF_OPS["cpp/open3d/ml/tensorflow/<br/>open3d_tf_ops"]
    end
    
    CMAKE --> CORE
    CMAKE --> GEOM_LEGACY
    CMAKE --> GEOM_TENSOR
    CMAKE --> FILAMENT
    CMAKE --> PYBIND_CORE
    
    CORE --> GEOM_TENSOR
    GEOM_TENSOR --> IO
    
    FILAMENT --> GUI
    FILAMENT --> VIS_LEGACY
    
    PYBIND_CORE --> PY_INIT
    PYBIND_GEOM --> PY_INIT
    PYBIND_VIS --> PY_INIT
    
    CORE --> TORCH_OPS
    CORE --> TF_OPS
    
    DEPS --> FILAMENT
```

**Diagram: Open3D system architecture with code location mappings**

**Sources:** [CHANGELOG.md:1-124](), [docs/compilation.rst:1-443](), [CMakeLists.txt (root)]()

---

## Core Data Structures and Evolution

Open3D has evolved from legacy `std::vector`-based geometry classes to modern tensor-based classes that support device-agnostic computation. Both APIs coexist for backward compatibility.

### Legacy vs. Tensor-Based Geometry

```mermaid
graph LR
    subgraph "Legacy Geometry (open3d.geometry)"
        GEOM3D["Geometry3D<br/>Base class"]
        PC_L["PointCloud<br/>std::vector&lt;Eigen::Vector3d&gt; points<br/>std::vector&lt;Eigen::Vector3d&gt; colors"]
        TM_L["TriangleMesh<br/>std::vector&lt;Eigen::Vector3d&gt; vertices<br/>std::vector&lt;Eigen::Vector3i&gt; triangles"]
        GEOM3D --> PC_L
        GEOM3D --> TM_L
    end
    
    subgraph "Tensor Geometry (open3d.t.geometry)"
        TENSOR["core::Tensor<br/>Device-agnostic arrays"]
        TMAP["TensorMap<br/>Flexible attribute container"]
        GEOM_T["Geometry<br/>Base class"]
        PC_T["PointCloud<br/>TensorMap attribute maps<br/>positions, colors, normals"]
        TM_T["TriangleMesh<br/>TensorMap vertex/triangle attrs"]
        
        TENSOR --> TMAP
        TMAP --> GEOM_T
        GEOM_T --> PC_T
        GEOM_T --> TM_T
    end
    
    PC_L -.."conversion functions".-> PC_T
    TM_L -.."conversion functions".-> TM_T
```

**Diagram: Evolution from legacy to tensor-based geometry classes**

### Core Tensor System Components

The tensor system provides the foundation for device-agnostic computation:

| Component | Location | Purpose |
|-----------|----------|---------|
| `core::Tensor` | `cpp/open3d/core/Tensor.h` | Multi-dimensional array abstraction |
| `core::Device` | `cpp/open3d/core/Device.h` | Device specification (CPU/CUDA/SYCL) |
| `core::Dtype` | `cpp/open3d/core/Dtype.h` | Data type system |
| `core::Blob` | `cpp/open3d/core/Blob.h` | Memory management |
| `core::TensorMap` | `cpp/open3d/core/TensorMap.h` | Named tensor dictionary |

The tensor-based geometry classes (`open3d.t.geometry`) use `TensorMap` to store attributes like positions, colors, and normals, enabling flexible attribute management and GPU acceleration.

**Sources:** [python/open3d/__init__.py:99-110](), [docs/make_docs.py:199-258]()

---

## Device Support and Backend Selection

Open3D supports multiple computational backends through a unified device abstraction layer:

```mermaid
graph TB
    subgraph "Python Entry Point"
        USER["import open3d as o3d"]
        INIT["open3d/__init__.py"]
    end
    
    subgraph "Build Configuration"
        BUILD_CFG["_build_config.py<br/>BUILD_CUDA_MODULE flag<br/>BUILD_SYCL_MODULE flag"]
    end
    
    subgraph "Runtime Device Detection"
        CHECK_CUDA["Check CUDA availability<br/>open3d_core_cuda_device_count()"]
        SELECT["Device selection logic"]
    end
    
    subgraph "Backend Loading"
        CPU_PYBIND["open3d/cpu/pybind*.so<br/>CPU backend"]
        CUDA_PYBIND["open3d/cuda/pybind*.so<br/>CUDA backend"]
    end
    
    subgraph "Exposed Modules"
        CORE["open3d.core"]
        GEOM["open3d.geometry"]
        T_GEOM["open3d.t"]
        VIS["open3d.visualization"]
    end
    
    USER --> INIT
    INIT --> BUILD_CFG
    BUILD_CFG --> CHECK_CUDA
    CHECK_CUDA --> SELECT
    SELECT -->|"CUDA available"| CUDA_PYBIND
    SELECT -->|"CPU only"| CPU_PYBIND
    CPU_PYBIND --> CORE
    CUDA_PYBIND --> CORE
    CORE --> GEOM
    CORE --> T_GEOM
    CORE --> VIS
```

**Diagram: Device backend selection flow in Python initialization**

### Device Selection Logic

The device selection in [python/open3d/__init__.py:33-98]() follows this precedence:

1. Check if `BUILD_CUDA_MODULE` is enabled at build time
2. Load CPU bindings first (for symbol resolution)
3. Check CUDA device availability via `open3d_core_cuda_device_count()`
4. Load CUDA bindings if devices are available
5. Fall back to CPU if CUDA unavailable
6. Set `__DEVICE_API__` to `"cuda"` or `"cpu"`

### Supported Device Types

| Device Type | Build Flag | Runtime Detection | Wheel Variant |
|-------------|-----------|-------------------|---------------|
| CPU | Default | Always available | `open3d` or `open3d-cpu` |
| CUDA | `BUILD_CUDA_MODULE=ON` | `nvidia-smi` check | `open3d` (includes CUDA) |
| SYCL | `BUILD_SYCL_MODULE=ON` | `sycl-ls` check | `open3d-xpu` |

**Sources:** [python/open3d/__init__.py:33-111](), [python/setup.py:155-167](), [docs/sycl.rst:1-140]()

---

## Rendering and Visualization Architecture

Open3D's visualization system is built on Google's Filament rendering engine, providing physically-based rendering across multiple graphics APIs:

```mermaid
graph TB
    subgraph "High-Level Python API"
        DRAW["open3d.visualization.draw()<br/>Simple visualization entry"]
        O3DVIS["O3DVisualizer<br/>Full-featured GUI window"]
    end
    
    subgraph "GUI Layer (cpp/open3d/visualization/gui/)"
        APP["Application<br/>Singleton, event loop"]
        WINDOW["Window<br/>OS window management"]
        WIDGETS["Widget hierarchy<br/>Button, Slider, Label, etc."]
        SCENEWIDGET["SceneWidget<br/>3D rendering widget"]
    end
    
    subgraph "Scene Management (cpp/open3d/visualization/rendering/)"
        SCENE["Open3DScene<br/>High-level scene API"]
        FILAMENT_SCENE["FilamentScene<br/>Low-level Filament wrapper"]
        RESOURCE_MGR["FilamentResourceManager<br/>Materials, textures, buffers"]
    end
    
    subgraph "Filament Backend"
        FILAMENT_ENGINE["FilamentEngine<br/>cpp/open3d/visualization/rendering/filament/FilamentEngine.cpp<br/>Singleton engine instance"]
        BACKEND_SEL["Backend selection:<br/>OpenGL / Vulkan / Metal"]
    end
    
    subgraph "External Dependency"
        FILAMENT_LIB["Filament library<br/>3rdparty/filament/<br/>Pre-built or built from source"]
    end
    
    DRAW --> O3DVIS
    O3DVIS --> SCENEWIDGET
    SCENEWIDGET --> SCENE
    SCENE --> FILAMENT_SCENE
    FILAMENT_SCENE --> RESOURCE_MGR
    FILAMENT_SCENE --> FILAMENT_ENGINE
    FILAMENT_ENGINE --> BACKEND_SEL
    BACKEND_SEL --> FILAMENT_LIB
    
    APP --> WINDOW
    WINDOW --> WIDGETS
    WINDOW --> SCENEWIDGET
```

**Diagram: Visualization system architecture from Python API to Filament backend**

### Filament Engine Configuration

The `EngineInstance` class in [cpp/open3d/visualization/rendering/filament/FilamentEngine.cpp:24-113]() manages the Filament engine as a singleton. Backend selection is controlled by:

- `EngineInstance::SelectBackend(RenderingType)` - Set before first use
- `RenderingType` enum: `kDefault`, `kOpenGL`, `kVulkan`, `kMetal`
- Runtime backend query via `engine_->getBackend()`

The Filament library is either pre-built (downloaded from GitHub) or built from source, configured in [3rdparty/filament/filament_download.cmake:1-75]() and [3rdparty/filament/filament_build.cmake:1-78]().

**Sources:** [cpp/open3d/visualization/rendering/filament/FilamentEngine.cpp:1-113](), [cpp/open3d/visualization/rendering/filament/FilamentEngine.h:1-62](), [3rdparty/filament/filament_download.cmake:1-75]()

---

## Build System and Distribution

Open3D uses CMake as its build system with extensive CI/CD automation for multi-platform distribution:

### Build Configuration

```mermaid
graph TB
    subgraph "CMake Configuration"
        ROOT_CMAKE["CMakeLists.txt<br/>Root build file"]
        FIND_DEPS["3rdparty/find_dependencies.cmake<br/>External library discovery"]
        MAKE_PYTHON["cpp/pybind/make_python_package.cmake<br/>Python wheel generation"]
    end
    
    subgraph "Third-Party Dependencies"
        FILAMENT["Filament<br/>Rendering engine"]
        EIGEN["Eigen<br/>Linear algebra"]
        PYBIND["pybind11<br/>Python bindings"]
        EMBREE["Embree<br/>Ray tracing"]
        TBB["TBB<br/>Threading"]
        OPENBLAS["OpenBLAS<br/>BLAS/LAPACK"]
    end
    
    subgraph "Build Targets"
        CPP_LIB["Open3D C++ library<br/>libOpen3D.so/dylib/dll"]
        PYTHON_MOD["Python modules<br/>open3d/cpu/pybind*.so<br/>open3d/cuda/pybind*.so"]
        TORCH_OPS["open3d_torch_ops<br/>PyTorch operators"]
        TF_OPS["open3d_tf_ops<br/>TensorFlow operators"]
        VIEWER["Open3D Viewer<br/>Standalone application"]
    end
    
    subgraph "Distribution Artifacts"
        WHEELS["Python wheels<br/>open3d-*.whl<br/>open3d-cpu-*.whl<br/>open3d-xpu-*.whl"]
        CPP_PKG["C++ packages<br/>open3d-devel-*.tar.xz"]
        VIEWER_APP["Viewer application<br/>Platform-specific bundles"]
    end
    
    ROOT_CMAKE --> FIND_DEPS
    FIND_DEPS --> FILAMENT
    FIND_DEPS --> EIGEN
    FIND_DEPS --> PYBIND
    FIND_DEPS --> EMBREE
    FIND_DEPS --> TBB
    FIND_DEPS --> OPENBLAS
    
    ROOT_CMAKE --> CPP_LIB
    ROOT_CMAKE --> PYTHON_MOD
    ROOT_CMAKE --> TORCH_OPS
    ROOT_CMAKE --> TF_OPS
    ROOT_CMAKE --> VIEWER
    
    PYTHON_MOD --> WHEELS
    CPP_LIB --> CPP_PKG
    VIEWER --> VIEWER_APP
```

**Diagram: CMake build system and artifact generation**

### Build Options

Key CMake options control feature sets:

| Option | Description | Default |
|--------|-------------|---------|
| `BUILD_PYTHON_MODULE` | Build Python bindings | ON |
| `BUILD_CUDA_MODULE` | Enable CUDA support | OFF |
| `BUILD_SYCL_MODULE` | Enable SYCL support | OFF |
| `BUILD_GUI` | Build GUI and visualization | ON |
| `BUILD_PYTORCH_OPS` | Build PyTorch operators | OFF |
| `BUILD_TENSORFLOW_OPS` | Build TensorFlow operators | OFF |
| `BUILD_FILAMENT_FROM_SOURCE` | Build Filament instead of downloading | OFF |
| `BUNDLE_OPEN3D_ML` | Include Open3D-ML in Python package | OFF |

**Sources:** [docs/compilation.rst:1-443](), [cpp/pybind/make_python_package.cmake:1-142](), [util/install_deps_ubuntu.sh:1-78]()

---

## Machine Learning Integration

Open3D provides custom operators for PyTorch and TensorFlow, enabling 3D deep learning workflows:

### ML Operations Architecture

```mermaid
graph TB
    subgraph "Python ML Frameworks"
        TORCH["PyTorch"]
        TF["TensorFlow"]
    end
    
    subgraph "Open3D ML Ops (C++)"
        TORCH_OPS_DIR["cpp/open3d/ml/pytorch/<br/>open3d_torch_ops.so"]
        TF_OPS_DIR["cpp/open3d/ml/tensorflow/<br/>open3d_tf_ops.so"]
        
        subgraph "Operator Categories"
            CONV["Continuous/Sparse Convolution<br/>ContinuousConv, SparseConv"]
            SEARCH["Spatial Search<br/>KnnSearch, RadiusSearch, FixedRadiusSearch"]
            POINTNET["PointNet Ops<br/>BallQuery, Sampling, Interpolate"]
            MISC["Misc Ops<br/>Voxelize, BuildSpatialHashTable"]
        end
    end
    
    subgraph "Core Implementations"
        CPU_IMPL["CPU kernels<br/>*.cpp files"]
        CUDA_IMPL["CUDA kernels<br/>*.cu files"]
    end
    
    subgraph "Python API"
        ML3D["open3d.ml.torch<br/>open3d.ml.tf<br/>High-level Python wrappers"]
    end
    
    TORCH --> TORCH_OPS_DIR
    TF --> TF_OPS_DIR
    
    TORCH_OPS_DIR --> CONV
    TORCH_OPS_DIR --> SEARCH
    TORCH_OPS_DIR --> POINTNET
    TORCH_OPS_DIR --> MISC
    
    TF_OPS_DIR --> CONV
    TF_OPS_DIR --> SEARCH
    TF_OPS_DIR --> POINTNET
    TF_OPS_DIR --> MISC
    
    CONV --> CPU_IMPL
    CONV --> CUDA_IMPL
    SEARCH --> CPU_IMPL
    SEARCH --> CUDA_IMPL
    
    TORCH_OPS_DIR -.-> ML3D
    TF_OPS_DIR -.-> ML3D
```

**Diagram: Machine learning operations integration with PyTorch and TensorFlow**

### Building ML Operations

The ML operations are built separately from the main Open3D library:

- PyTorch ops: Configured in [cpp/open3d/ml/pytorch/CMakeLists.txt:1-202]()
- TensorFlow ops: Configured in [cpp/open3d/ml/tensorflow/CMakeLists.txt:1-209]()
- Build with: `cmake -DBUILD_PYTORCH_OPS=ON -DBUILD_TENSORFLOW_OPS=ON -DBUILD_CUDA_MODULE=ON`
- Output structure: `open3d/{cpu,cuda}/open3d_{torch,tf}_ops.so`

The operators are exposed through Python when `open3d.ml.torch` or `open3d.ml.tf` modules are imported, as configured in [python/open3d/__init__.py:102-105]().

**Sources:** [cpp/open3d/ml/pytorch/CMakeLists.txt:1-202](), [cpp/open3d/ml/tensorflow/CMakeLists.txt:1-209](), [docs/compilation.rst:241-310]()

---

## Platform Support and Distribution

Open3D supports multiple platforms with pre-built binaries distributed via PyPI and GitHub:

### Supported Platforms

| Platform | Architecture | Python Versions | Distribution Method |
|----------|-------------|-----------------|---------------------|
| Ubuntu 22.04+ | x86_64 | 3.10-3.14 | PyPI: `pip install open3d` |
| Ubuntu 22.04+ | x86_64 (CPU-only) | 3.10-3.14 | PyPI: `pip install open3d-cpu` |
| Ubuntu 22.04+ | x86_64 (SYCL) | 3.10-3.14 | PyPI: `pip install open3d-xpu` |
| macOS 10.15+ | x86_64, arm64 | 3.10-3.14 | PyPI: `pip install open3d` |
| Windows 10+ | x86_64 | 3.10-3.14 | PyPI: `pip install open3d` |
| Ubuntu 20.04+ | arm64 | 3.10-3.14 | Manual build (Docker) |
| macOS 12+ | arm64 | 3.10-3.14 | Manual build |

### Wheel Variants

Open3D produces different wheel variants based on capabilities:

1. **Standard wheel** (`open3d`): Includes CUDA support on Linux/Windows
2. **CPU-only wheel** (`open3d-cpu`): Smaller size, x86_64 Linux only
3. **SYCL wheel** (`open3d-xpu`): Cross-platform GPU support via SYCL

Wheel naming is controlled in [python/setup.py:154-167](), which appends suffixes based on build flags `BUILD_CUDA_MODULE` and `BUILD_SYCL_MODULE`.

**Sources:** [docs/getting_started.in.rst:1-271](), [python/setup.py:154-167](), [docs/arm.rst:1-191](), [docs/sycl.rst:1-140]()

---

## Documentation System

Open3D's documentation is built using Sphinx for Python/main docs and Doxygen for C++ API docs:

### Documentation Build Pipeline

```mermaid
graph LR
    subgraph "Source Content"
        RST["*.rst files<br/>docs/*.rst"]
        MD["*.md files<br/>Markdown content"]
        JUPYTER["*.ipynb<br/>Jupyter notebooks<br/>docs/jupyter/"]
        CPP_HEADERS["C++ headers<br/>cpp/open3d/**/*.h"]
    end
    
    subgraph "Build Scripts"
        MAKE_DOCS["docs/make_docs.py<br/>Build orchestration"]
        DOXYGEN_CFG["docs/Doxyfile.in<br/>Doxygen configuration"]
    end
    
    subgraph "Generators"
        PY_API_GEN["PyAPIDocsBuilder<br/>Generate *.rst from modules"]
        JUPYTER_EXEC["JupyterDocsBuilder<br/>Execute notebooks"]
        SPHINX["sphinx-build<br/>HTML generation"]
        DOXYGEN["doxygen<br/>C++ API docs"]
    end
    
    subgraph "Output"
        HTML["docs/_out/html/<br/>Documentation website"]
        CPP_API["docs/_out/html/cpp_api/<br/>C++ API docs"]
    end
    
    MAKE_DOCS --> PY_API_GEN
    MAKE_DOCS --> JUPYTER_EXEC
    MAKE_DOCS --> SPHINX
    MAKE_DOCS --> DOXYGEN
    
    RST --> SPHINX
    MD --> SPHINX
    JUPYTER --> JUPYTER_EXEC
    JUPYTER_EXEC --> SPHINX
    PY_API_GEN --> SPHINX
    
    CPP_HEADERS --> DOXYGEN
    DOXYGEN_CFG --> DOXYGEN
    
    SPHINX --> HTML
    DOXYGEN --> CPP_API
```

**Diagram: Documentation generation pipeline**

The main build script [docs/make_docs.py:1-718]() orchestrates:

1. Python API docs generation from imported modules (lines 51-259)
2. Jupyter notebook execution and conversion (lines 470-584)
3. Sphinx HTML generation with parallel build support (lines 360-443)
4. Doxygen C++ API docs generation (lines 445-468)

Documentation dependencies are specified in [docs/requirements.txt:1-14]().

**Sources:** [docs/make_docs.py:1-718](), [docs/builddocs.rst:1-118](), [docs/conf.py:1-301]()

---

## Summary

Open3D is a comprehensive 3D data processing library with the following key characteristics:

1. **Dual Architecture**: Legacy `std::vector`-based and modern tensor-based geometry classes coexist
2. **Device Abstraction**: Unified API across CPU, CUDA, and SYCL backends with runtime device selection
3. **Modular Build**: CMake-based build system with optional features (GUI, ML ops, CUDA)
4. **Multi-Platform**: Pre-built wheels for Linux, macOS, Windows (x86_64) and ARM64 support
5. **Rendering**: Filament-based physically-based rendering with OpenGL/Vulkan/Metal backends
6. **ML Integration**: Custom PyTorch and TensorFlow operators for 3D deep learning
7. **Python-First**: pybind11 bindings with automatic backend loading and device selection

For detailed information about specific subsystems, refer to the linked subsystem pages in the table of contents.

**Sources:** [README.md:1-144](), [CHANGELOG.md:1-124](), [python/open3d/__init__.py:1-215]()

---

