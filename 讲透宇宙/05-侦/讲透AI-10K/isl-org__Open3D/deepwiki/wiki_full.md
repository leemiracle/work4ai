# Page: Open3D Overview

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

# Page: Build System & CI/CD

# Build System & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/ubuntu-cuda.yml](.github/workflows/ubuntu-cuda.yml)
- [.github/workflows/ubuntu-openblas.yml](.github/workflows/ubuntu-openblas.yml)
- [.github/workflows/ubuntu-sycl.yml](.github/workflows/ubuntu-sycl.yml)
- [.github/workflows/ubuntu-wheel.yml](.github/workflows/ubuntu-wheel.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/vtk_packages.yml](.github/workflows/vtk_packages.yml)
- [.github/workflows/webrtc.yml](.github/workflows/webrtc.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [3rdparty/find_dependencies.cmake](3rdparty/find_dependencies.cmake)
- [CMakeLists.txt](CMakeLists.txt)
- [cpp/pybind/CMakeLists.txt](cpp/pybind/CMakeLists.txt)
- [docker/Dockerfile.ci](docker/Dockerfile.ci)
- [docker/Dockerfile.wheel](docker/Dockerfile.wheel)
- [docker/docker_build.sh](docker/docker_build.sh)
- [docker/docker_test.sh](docker/docker_test.sh)
- [util/ci_utils.sh](util/ci_utils.sh)

</details>



## Purpose and Scope

This page documents Open3D's build infrastructure, continuous integration workflows, and distribution pipeline. It covers:

- **CMake build system**: Configuration, options, and compilation orchestration
- **CI/CD workflows**: Automated building, testing, and packaging across platforms
- **Docker integration**: Reproducible build environments
- **Third-party dependency management**: External library integration
- **Python package building**: Wheel generation and multi-backend distribution

For Python package initialization and device selection, see [Package Initialization & Device Selection](#7.1). For C++ library linking and installation, see [CMake Configuration](#2.1).

---

## Build System Architecture

### Root CMake Configuration

The root [CMakeLists.txt:1-605]() orchestrates the entire build process. It defines build options, configures compilers, detects platforms, and coordinates all subsystems.

**Key Build Options:**

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_SHARED_LIBS` | OFF | Build shared libraries instead of static |
| `BUILD_PYTHON_MODULE` | ON | Build Python bindings |
| `BUILD_CUDA_MODULE` | OFF | Enable CUDA support |
| `BUILD_SYCL_MODULE` | OFF | Enable SYCL (Intel oneAPI) support |
| `BUILD_ISPC_MODULE` | ON* | Enable ISPC acceleration (*except ARM) |
| `BUILD_GUI` | ON | Build GUI components with Filament |
| `BUILD_WEBRTC` | ON* | Build WebRTC visualizer (*platform-dependent) |
| `BUILD_TENSORFLOW_OPS` | OFF | Build TensorFlow operations |
| `BUILD_PYTORCH_OPS` | OFF | Build PyTorch operations |
| `DEVELOPER_BUILD` | ON | Include git commit hash in version |

Platform detection occurs at [CMakeLists.txt:10-32](), setting flags like `LINUX_AARCH64` and `APPLE_AARCH64` that influence subsequent configuration decisions.

**Version Management:**

Version information is parsed from [cpp/open3d/version.txt]() at [CMakeLists.txt:249-271](), with the format:
```
OPEN3D_VERSION = MAJOR.MINOR.PATCH[+commit_hash]
```

When `DEVELOPER_BUILD=ON`, the git commit hash is appended to enable development tracking.

**Compiler Configuration:**

[CMakeLists.txt:397-452]() handles CUDA compiler setup, including:
- MSVC compatibility workarounds for CUDA 11.7-12.4 with MSVC ≥1940
- Architecture selection: native detection or common architectures for release
- Minimum CUDA version: 11.5+ required

Sources: [CMakeLists.txt:1-605]()

### CMake Build Flow

```mermaid
graph TB
    Start["CMakeLists.txt"]
    
    Start --> VersionParse["Parse version.txt<br/>Set OPEN3D_VERSION"]
    Start --> Options["Process build options<br/>BUILD_CUDA_MODULE<br/>BUILD_PYTHON_MODULE<br/>etc."]
    Start --> Platform["Platform detection<br/>LINUX_AARCH64<br/>APPLE_AARCH64<br/>CMAKE_OSX_DEPLOYMENT_TARGET"]
    
    VersionParse --> DevBuild{"DEVELOPER_BUILD?"}
    DevBuild -->|ON| GitHash["Append git commit hash"]
    DevBuild -->|OFF| ReleaseVer["Release version only"]
    
    Options --> CUDA{"BUILD_CUDA_MODULE?"}
    CUDA -->|ON| CUDASetup["Enable CUDA language<br/>Set CMAKE_CUDA_ARCHITECTURES<br/>Find CUDAToolkit"]
    
    Options --> ISPC{"BUILD_ISPC_MODULE?"}
    ISPC -->|ON| ISPCSetup["Fetch ISPC compiler<br/>Set instruction sets<br/>Enable ISPC language"]
    
    Platform --> FindDeps["3rdparty/find_dependencies.cmake"]
    FindDeps --> DepResolve["Resolve dependencies:<br/>Eigen, Filament, Embree<br/>pybind11, GLFW, GLEW<br/>etc."]
    
    DepResolve --> BuildCore["Build cpp/open3d library"]
    BuildCore --> BuildPython{"BUILD_PYTHON_MODULE?"}
    BuildPython -->|ON| Pybind["Build cpp/pybind module"]
    
    BuildCore --> Examples["Build examples"]
    
    Pybind --> PythonPackage["Python package target<br/>make python-package<br/>make pip-package"]
    
    BuildCore --> Install["Install targets<br/>Headers, libraries<br/>CMake config files"]
    
    style Start fill:#e1f5ff
    style FindDeps fill:#ffe1e1
    style BuildCore fill:#fff4e1
    style Pybind fill:#e1ffe1
```

Sources: [CMakeLists.txt:1-605]()

---

## Third-party Dependency Management

### Dependency Resolution System

The [3rdparty/find_dependencies.cmake:1-1700]() file implements a sophisticated dependency management system with multiple resolution strategies:

**Resolution Functions:**

1. **`open3d_build_3rdparty_library()`** [3rdparty/find_dependencies.cmake:74-159]()
   - Builds dependencies from source in `3rdparty/` directory
   - Creates CMake targets with proper include paths and visibility
   - Options: `PUBLIC`, `HEADER`, `INCLUDE_ALL`, `VISIBLE`

2. **`open3d_find_package_3rdparty_library()`** [3rdparty/find_dependencies.cmake:276-344]()
   - Uses `find_package()` for system-installed dependencies
   - Fallback when `USE_SYSTEM_*=ON` options are set
   - Creates interface targets wrapping system libraries

3. **`open3d_import_3rdparty_library()`** [3rdparty/find_dependencies.cmake:400-482]()
   - Imports pre-built libraries from ExternalProject builds
   - Handles library installation and renaming (e.g., `libOpen3D_${name}.a`)
   - Symbol hiding via `-Wl,--exclude-libs` on Linux or `-load_hidden` on macOS

**ExternalProject Arguments:**

[3rdparty/find_dependencies.cmake:163-193]() defines common CMake arguments for external projects:
- Compiler settings propagated from parent
- Release-only builds for dependencies (ignored by multi-config generators)
- Position-independent code enforced
- Symbol visibility control

**Dependency Categories:**

The system tracks dependencies in separate lists [3rdparty/find_dependencies.cmake:16-35]():

| List | Description |
|------|-------------|
| `Open3D_3RDPARTY_PUBLIC_TARGETS_FROM_CUSTOM` | Built from source, part of public API |
| `Open3D_3RDPARTY_PUBLIC_TARGETS_FROM_SYSTEM` | System-installed, part of public API |
| `Open3D_3RDPARTY_HEADER_TARGETS_FROM_CUSTOM` | Headers public, library linked privately |
| `Open3D_3RDPARTY_PRIVATE_TARGETS_FROM_CUSTOM` | Internal use only |
| `Open3D_3RDPARTY_EXTERNAL_MODULES` | Modules required by `find_package()` in config |

Sources: [3rdparty/find_dependencies.cmake:1-1700]()

### Key Dependencies

```mermaid
graph TB
    subgraph "Required Dependencies"
        Threads["Threads<br/>(pthreads)"]
        Eigen["Eigen3<br/>(Linear algebra)"]
    end
    
    subgraph "Rendering Stack"
        Filament["Filament<br/>(Rendering engine)"]
        GLFW["GLFW<br/>(Window creation)"]
        GLEW["GLEW<br/>(OpenGL loader)"]
        GUI{"BUILD_GUI?"}
        GUI -->|ON| Filament
        GUI -->|ON| GLFW
        GUI -->|ON| GLEW
    end
    
    subgraph "Acceleration"
        CUDA{"BUILD_CUDA_MODULE?"}
        CUDA -->|ON| CUDAToolkit["CUDAToolkit<br/>(CUDA runtime)"]
        CUDA -->|ON| Cutlass["Cutlass<br/>(CUDA templates)"]
        CUDA -->|ON| CUB["CUB<br/>(CUDA utilities)"]
        
        ISPC{"BUILD_ISPC_MODULE?"}
        ISPC -->|ON| ISPCCompiler["ISPC Compiler<br/>(CPU SIMD)"]
        
        SYCL{"BUILD_SYCL_MODULE?"}
        SYCL -->|ON| IntelLLVM["Intel oneAPI<br/>(SYCL compiler)"]
    end
    
    subgraph "Algorithms"
        NanoFlann["NanoFlann<br/>(KNN search)"]
        Embree["Embree<br/>(Ray tracing)"]
        Assimp["Assimp<br/>(Mesh import)"]
    end
    
    subgraph "I/O & Utilities"
        JPEG["libjpeg-turbo"]
        PNG["libpng"]
        jsoncpp["jsoncpp"]
        liblzf["liblzf<br/>(Compression)"]
    end
    
    subgraph "ML Frameworks"
        MLOPS{"BUILD_*_OPS?"}
        MLOPS -->|TensorFlow| TF["TensorFlow"]
        MLOPS -->|PyTorch| Torch["PyTorch"]
    end
    
    subgraph "Python Bindings"
        pybind11["pybind11"]
        BUILD_PYTHON{"BUILD_PYTHON_MODULE?"}
        BUILD_PYTHON -->|ON| pybind11
    end
    
    style Threads fill:#e1f5ff
    style Eigen fill:#e1f5ff
    style Filament fill:#ffe1e1
    style CUDAToolkit fill:#fff4e1
```

Sources: [3rdparty/find_dependencies.cmake:492-1700]()

### System vs Custom Dependencies

Each dependency has a `USE_SYSTEM_*` option [CMakeLists.txt:86-143]() that controls resolution:

```cmake
if(USE_SYSTEM_EIGEN3)
    open3d_find_package_3rdparty_library(3rdparty_eigen3
        PUBLIC
        PACKAGE Eigen3
        TARGETS Eigen3::Eigen
    )
else()
    include(${Open3D_3RDPARTY_DIR}/eigen/eigen.cmake)
    open3d_import_3rdparty_library(3rdparty_eigen3
        PUBLIC
        INCLUDE_DIRS ${EIGEN_INCLUDE_DIRS}
        DEPENDS ext_eigen
    )
endif()
```

Platform-specific defaults [CMakeLists.txt:86-135]():
- ARM64: `USE_BLAS=ON` (required), `BUILD_FILAMENT_FROM_SOURCE=ON`
- macOS: `USE_SYSTEM_CURL=ON`, `PREFER_OSX_HOMEBREW=ON`

Sources: [3rdparty/find_dependencies.cmake:588-631](), [CMakeLists.txt:86-143]()

---

## CI/CD Pipeline Architecture

### Workflow Overview

Open3D uses GitHub Actions for CI/CD across multiple platforms and configurations. Workflows are defined in `.github/workflows/`:

**Primary Workflows:**

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `ubuntu.yml` | PR, main push | CPU builds (static/shared, with/without ML) |
| `ubuntu-wheel.yml` | PR, main push | CUDA Python wheels for Ubuntu |
| `ubuntu-cuda.yml` | PR, main push | CUDA builds on GCE GPU VMs |
| `ubuntu-sycl.yml` | PR, main push | Intel oneAPI SYCL builds |
| `ubuntu-openblas.yml` | PR, main push | OpenBLAS wheels (AMD64/ARM64) |
| `windows.yml` | PR, main push | Windows builds (static/shared, CUDA/CPU) |
| `macos.yml` | PR, main push | macOS ARM64 builds and wheels |
| `documentation.yml` | PR, main push | Sphinx documentation and Jupyter notebooks |
| `style.yml` | PR, main push | Code style enforcement (clang-format, yapf) |

All workflows use `concurrency` groups [e.g., windows.yml:25-27]() to cancel outdated runs when new commits are pushed.

### Workflow Trigger and Matrix Pattern

```mermaid
graph TB
    Trigger["GitHub Event<br/>push to main<br/>pull_request<br/>workflow_dispatch"]
    
    Trigger --> Matrix["Matrix Strategy<br/>Multiple configurations"]
    
    Matrix --> Build1["Build Job 1<br/>e.g., Ubuntu static"]
    Matrix --> Build2["Build Job 2<br/>e.g., Ubuntu shared+ML"]
    Matrix --> Build3["Build Job 3<br/>e.g., Python 3.10"]
    Matrix --> Build4["Build Job 4<br/>e.g., Python 3.11"]
    
    Build1 --> Test1["Test Job 1<br/>C++ unit tests<br/>Python tests"]
    Build2 --> Test2["Test Job 2<br/>C++ unit tests<br/>Python tests"]
    Build3 --> TestWheel1["Test Wheel 1<br/>Install & import<br/>Run pytest"]
    Build4 --> TestWheel2["Test Wheel 2<br/>Install & import<br/>Run pytest"]
    
    Test1 --> Artifact1["Upload Artifacts<br/>Packages, logs"]
    Test2 --> Artifact2["Upload Artifacts<br/>Packages, logs"]
    TestWheel1 --> Artifact3["Upload Artifacts<br/>Wheels"]
    TestWheel2 --> Artifact4["Upload Artifacts<br/>Wheels"]
    
    Artifact1 --> MainCheck{"On main branch?"}
    Artifact2 --> MainCheck
    Artifact3 --> MainCheck
    Artifact4 --> MainCheck
    
    MainCheck -->|Yes| Release["Upload to<br/>main-devel release"]
    MainCheck -->|No| Skip["Skip upload"]
    
    style Trigger fill:#e1f5ff
    style Matrix fill:#ffe1e1
    style MainCheck fill:#fff4e1
    style Release fill:#e1ffe1
```

Sources: [.github/workflows/windows.yml:1-438](), [.github/workflows/ubuntu.yml:1-90](), [.github/workflows/macos.yml:1-277]()

### Build Matrix Examples

**Windows Matrix** [.github/workflows/windows.yml:42-56]():
```yaml
matrix:
  BUILD_SHARED_LIBS: [ON, OFF]
  STATIC_RUNTIME: [ON, OFF]
  BUILD_CUDA_MODULE: [ON, OFF]
  CONFIG: [Release, Debug]
  exclude:
    - BUILD_SHARED_LIBS: ON
      STATIC_RUNTIME: ON
    - BUILD_CUDA_MODULE: ON
      CONFIG: Debug  # Known issue
```

**Python Version Matrix** (conditional on branch):
```yaml
matrix:
  python_version: ['3.10', '3.11', '3.12', '3.13', '3.14']
  is_main:
    - ${{ github.ref == 'refs/heads/main' }}
  exclude:
    - is_main: false
      python_version: '3.10'  # Only test latest on PRs
```

This pattern appears in [windows.yml:262-273](), [macos.yml:129-140](), [ubuntu-wheel.yml:36-47]().

### Environment Variables and Secrets

**Common Environment Variables:**

| Variable | Source | Purpose |
|----------|--------|---------|
| `DEVELOPER_BUILD` | Workflow input/default | Controls version string format |
| `BUILD_CUDA_MODULE` | Matrix/env | Enable CUDA compilation |
| `NPROC` | Static/computed | Parallel build job count |
| `PIP_VER` | Static | Pin pip version for reproducibility |
| `CUDA_VERSION` | Static | CUDA toolkit version to install |
| `CMAKE_BUILD_TYPE` | Static | Build configuration (Release/Debug) |

**GCE GPU CI Secrets** [ubuntu-cuda.yml:22-25]():
- `GCE_GPU_CI_SA`: Service account for GCE authentication
- `GCE_PROJECT`: GCP project ID
- `GCE_SA_KEY_GPU_CI`: Service account key JSON

GPU-accelerated tests run on Google Compute Engine VMs with Tesla T4 GPUs, created dynamically [ubuntu-cuda.yml:89-128]().

Sources: [.github/workflows/windows.yml:29-36](), [.github/workflows/ubuntu-cuda.yml:20-44]()

---

## Docker-based Build System

### Docker Image Variants

Open3D uses multiple Dockerfiles for different purposes:

| Dockerfile | Base Image | Purpose |
|------------|------------|---------|
| `Dockerfile.ci` | `nvidia/cuda:*` or `ubuntu:*` | CI builds and tests |
| `Dockerfile.wheel` | `nvidia/cuda:12.6.3-cudnn` | CUDA Python wheels |
| `Dockerfile.openblas` | `ubuntu:22.04` or `arm64v8/ubuntu:22.04` | CPU-only wheels (AMD64/ARM64) |
| `Dockerfile.docs` | `ubuntu:22.04` | Documentation generation |

All images use `SHELL ["/bin/bash", "-c"]` for bash-specific features.

### docker_build.sh Options

[docker/docker_build.sh:21-76]() provides a flat list of build configurations:

**Example configurations:**
```bash
# CPU-only Ubuntu builds
./docker_build.sh cpu-static              # Static libraries, no ML
./docker_build.sh cpu-shared-ml           # Shared libraries with TensorFlow/PyTorch

# CUDA builds (for CI)
./docker_build.sh 2-jammy                 # CUDA, Ubuntu 22.04, basic
./docker_build.sh 3-ml-shared-jammy       # CUDA + ML ops, shared libs

# Python wheels
./docker_build.sh cuda_wheel_py312_dev    # CUDA wheel, Python 3.12, dev mode
./docker_build.sh openblas-arm64-py312    # OpenBLAS wheel, ARM64, Python 3.12
```

### Docker Build Flow

```mermaid
graph TB
    Script["docker_build.sh OPTION"]
    
    Script --> ParseOption["Parse option string<br/>Extract: platform, python_version,<br/>developer_build, ml_ops"]
    
    ParseOption --> SetEnv["Set environment variables:<br/>DOCKER_TAG<br/>BASE_IMAGE<br/>BUILD_CUDA_MODULE<br/>PYTHON_VERSION<br/>etc."]
    
    SetEnv --> DockerBuild["docker build with args:<br/>--build-arg BASE_IMAGE<br/>--build-arg DEVELOPER_BUILD<br/>--build-arg CMAKE_VERSION<br/>etc."]
    
    DockerBuild --> Dockerfile{"Which Dockerfile?"}
    
    Dockerfile -->|Wheel| WheelSteps["Dockerfile.wheel:<br/>1. Install pyenv + Python<br/>2. Install CMake<br/>3. Download ccache from GCS<br/>4. Clone Open3D-ML<br/>5. Install system deps<br/>6. Install Python deps<br/>7. Build pip wheel"]
    
    Dockerfile -->|CI| CISteps["Dockerfile.ci:<br/>1. Install pyenv + Python<br/>2. Install CMake<br/>3. Download ccache from GCS<br/>4. Clone Open3D-ML<br/>5. Install system deps<br/>6. Install Python deps<br/>7. Build library + tests<br/>8. Install pip package<br/>9. Package artifacts"]
    
    Dockerfile -->|OpenBLAS| OpenBLASSteps["Dockerfile.openblas:<br/>1. Install Miniconda<br/>2. Create conda env<br/>3. Install CMake<br/>4. Install build deps<br/>5. Build pip wheel"]
    
    WheelSteps --> CopyArtifacts["docker run to copy artifacts:<br/>- *.whl files<br/>- ccache archive"]
    CISteps --> CopyArtifacts
    OpenBLASSteps --> CopyArtifacts
    
    CopyArtifacts --> HostArtifacts["Artifacts on host filesystem"]
    
    style Script fill:#e1f5ff
    style DockerBuild fill:#ffe1e1
    style CopyArtifacts fill:#fff4e1
```

Sources: [docker/docker_build.sh:1-415](), [docker/Dockerfile.ci:1-231](), [docker/Dockerfile.wheel:1-151]()

### ccache Management

To accelerate rebuilds, Docker images download and upload ccache archives to Google Cloud Storage [docker/Dockerfile.ci:117-135]():

```dockerfile
# Download ccache
RUN ccache --version \
 && CCACHE_DIR=$(ccache -p | grep cache_dir | grep -oE "[^ ]+$") \
 && cd $(dirname ${CCACHE_DIR}) \
 && wget -q https://storage.googleapis.com/open3d-ci-cache/${CCACHE_TAR_NAME}.tar.xz \
 && tar -xf ${CCACHE_TAR_NAME}.tar.xz \
 && ccache -M 4G \
 && ccache -s
```

After build, ccache is compressed and uploaded [docker/Dockerfile.ci:220-225]():
```dockerfile
RUN CCACHE_DIR=$(ccache -p | grep cache_dir | grep -oE "[^ ]+$") \
 && cd $(dirname ${CCACHE_DIR}) \
 && tar -caf /${CCACHE_TAR_NAME}.tar.xz $(basename ${CCACHE_DIR})
```

Uploads to GCS occur in CI workflows [ubuntu-wheel.yml:118-121](), [ubuntu-cuda.yml:176-182]().

Sources: [docker/Dockerfile.ci:117-135](), [docker/Dockerfile.ci:220-225]()

### docker_test.sh

[docker/docker_test.sh:1-254]() runs tests inside Docker containers:

**Test sequence** [docker/docker_test.sh:101-247]():
1. C++ unit tests: `./bin/tests --gtest_shuffle`
2. Python unit tests: `pytest python/test`
3. Command-line tool tests: `open3d -h`, etc.
4. Linking test: Build example against installed Open3D
5. Uninstall test: `make uninstall` and verify cleanup

GPU tests require `--gpus all` flag [docker/docker_test.sh:119-122]():
```bash
docker_run="docker run --cpus ${NPROC}"
if [ "${BUILD_CUDA_MODULE}" == "ON" ]; then
    docker_run="${docker_run} --gpus all"
fi
```

Sources: [docker/docker_test.sh:1-254]()

---

## Python Package Building

### Build Targets and Process

Python packaging is orchestrated by [cpp/pybind/CMakeLists.txt:1-278]().

**Key Targets:**

| Target | Command | Output |
|--------|---------|--------|
| `pybind` | (automatic) | `pybind.so`/`pybind.pyd` compiled module |
| `python-package` | `make python-package` | Staged package in `lib/python_package/` |
| `pip-package` | `make pip-package` | Wheel in `lib/python_package/pip_package/` |
| `install-pip-package` | `make install-pip-package` | Installed to current Python env |

**Build Flow:**

```mermaid
graph TB
    PyBind["pybind target<br/>pybind11_add_module(pybind)"]
    
    PyBind --> CompileModule["Compile C++ bindings:<br/>open3d_pybind.cpp<br/>geometry/*.cpp<br/>io/*.cpp<br/>visualization/*.cpp<br/>etc."]
    
    CompileModule --> OutputDir["Output to:<br/>lib/Python/cpu/pybind.so<br/>or lib/Python/cuda/pybind.so"]
    
    OutputDir --> BuildConfig["Generate _build_config.py<br/>from _build_config.py.in"]
    
    BuildConfig --> MLOps{"ML Ops enabled?"}
    
    MLOps -->|TensorFlow| TFOps["Generate TF ops.py<br/>from ops.py.in<br/>Target: open3d_tf_ops"]
    MLOps -->|PyTorch| TorchOps["Generate PyTorch ops.py<br/>and return_types.py<br/>Target: open3d_torch_ops"]
    MLOps -->|None| SkipML["Skip ML ops"]
    
    TFOps --> PythonPackage["python-package target<br/>Copy files to lib/python_package/"]
    TorchOps --> PythonPackage
    SkipML --> PythonPackage
    
    PythonPackage --> CopySteps["Copy steps:<br/>1. Pure Python code from python/<br/>2. Compiled pybind module<br/>3. Generated _build_config.py<br/>4. ML ops if enabled<br/>5. GUI resources if enabled<br/>6. Extra libraries (TBB, libc++)"]
    
    CopySteps --> PipPackage["pip-package target<br/>python setup.py bdist_wheel"]
    
    PipPackage --> Wheel["Output:<br/>open3d-X.Y.Z-cpXY-platform.whl"]
    
    style PyBind fill:#e1f5ff
    style PythonPackage fill:#ffe1e1
    style Wheel fill:#e1ffe1
```

Sources: [cpp/pybind/CMakeLists.txt:1-278]()

### Multi-backend Wheel Generation

When `BUILD_CUDA_MODULE=ON`, the CI generates two wheels [util/ci_utils.sh:183-233]():

1. **CPU wheel** (`open3d_cpu-*.whl`):
   - Built first with `BUILD_CUDA_MODULE=OFF`
   - Smaller size, works everywhere
   - Moved aside temporarily

2. **Full wheel** (`open3d-*.whl`):
   - Rebuild with `BUILD_CUDA_MODULE=ON`
   - Replaces compiled files from CPU build
   - Includes CUDA kernels and libraries
   - CPU wheel restored to package directory

Build script excerpt [util/ci_utils.sh:204-227]():
```bash
cmake -DBUILD_CUDA_MODULE=OFF "${cmakeOptions[@]}" ..
make pip-package
mv lib/python_package/pip_package/open3d*.whl .  # save CPU wheel

if [ "$BUILD_CUDA_MODULE" == ON ]; then
    # Remove CPU compiled files
    rm -r bin lib/Release/*.a lib/_build_config.py cpp lib/ml
    
    cmake -DBUILD_CUDA_MODULE=ON -DBUILD_COMMON_CUDA_ARCHS=ON "${cmakeOptions[@]}" ..
    make pip-package
    
    mv open3d*.whl lib/python_package/pip_package/  # restore CPU wheel
fi
```

Sources: [util/ci_utils.sh:139-234]()

### Generated Python Files

**_build_config.py** [cpp/pybind/_build_config.py.in]():
```python
BUILD_CUDA_MODULE = "@BUILD_CUDA_MODULE@"
CUDA_VERSION = "@CUDAToolkit_VERSION@"
BUILD_PYTORCH_OPS = "@BUILD_PYTORCH_OPS@"
Pytorch_VERSION = "@Pytorch_VERSION@"
BUILD_TENSORFLOW_OPS = "@BUILD_TENSORFLOW_OPS@"
Tensorflow_VERSION = "@Tensorflow_VERSION@"
BUILD_GUI = "@BUILD_GUI@"
# ... etc.
```

Generated at configure time [cpp/pybind/CMakeLists.txt:211-216]() and used by Python code for runtime feature detection.

**ML ops wrappers**:
- TensorFlow: [cpp/pybind/CMakeLists.txt:154-161]() generates `ops.py` from template
- PyTorch: [cpp/pybind/CMakeLists.txt:169-175]() generates `ops.py` and `return_types.py`

Sources: [cpp/pybind/CMakeLists.txt:152-183](), [cpp/pybind/CMakeLists.txt:211-216]()

### Wheel Testing

[util/ci_utils.sh:236-283]() defines `test_wheel()` function used across CI:

```bash
test_wheel() {
    wheel_path="$1"
    python -m venv open3d_test.venv
    source open3d_test.venv/bin/activate
    
    python -m pip install "$wheel_path"
    python -c "import open3d; print('Installed:', open3d)"
    python -c "import open3d; print('CUDA available: ', open3d.core.cuda.is_available())"
    
    # Test ML ops if built
    if python -c "import sys, open3d; sys.exit(not open3d._build_config['BUILD_PYTORCH_OPS'])"; then
        python -m pip install -r "$OPEN3D_ML_ROOT/requirements-torch.txt"
        python -c "import open3d.ml.torch; print('PyTorch Ops loaded:', open3d.ml.torch._loaded)"
    fi
    # ... similar for TensorFlow
    
    deactivate
}
```

Used in workflows like [ubuntu-wheel.yml:169-179](), [macos.yml:266-276](), [windows.yml:401-423]().

Sources: [util/ci_utils.sh:236-283]()

---

## Platform-specific Build Configurations

### Windows Builds

[.github/workflows/windows.yml:1-438]() handles Windows compilation with Visual Studio 2022.

**CUDA Installation** [windows.yml:62-93]():
- Downloads CUDA network installer from NVIDIA
- Installs specific packages: `nvcc`, `visual_studio_integration`, `cublas`, etc.
- Sets `CUDA_PATH` environment variables

**MSVC Configuration:**
- Multi-config generator: `Visual Studio 17 2022 -A x64`
- Runtime library: `MultiThreaded$<$<CONFIG:Debug>:Debug>[DLL]` [CMakeLists.txt:514-517]()
- Large object support: `/bigobj /Ob2` for MSVC [CMakeLists.txt:500-511]()

**PyTorch Compatibility Issue** [windows.yml:56]():
```yaml
BUILD_PYTORCH_OPS: ${{ ( matrix.BUILD_CUDA_MODULE == 'ON' || matrix.CONFIG == 'Debug' ) && 'OFF' || 'ON' }}
```
PyTorch ops disabled in Debug mode and with CUDA due to DLL initialization errors.

Sources: [.github/workflows/windows.yml:1-438](), [CMakeLists.txt:489-518]()

### macOS Builds

[.github/workflows/macos.yml:1-277]() uses `macos-14` (Apple Silicon ARM64).

**Platform-specific Settings:**
- Deployment target: macOS 11.0 for ARM64, 10.15 for x86_64 [CMakeLists.txt:19-32]()
- `BUILD_FILAMENT_FROM_SOURCE=ON` for ARM64 [util/ci_utils.sh:145-150]()
- `USE_BLAS=ON` (OpenBLAS instead of MKL) [CMakeLists.txt:86-90]()

**ccache Strategy** [macos.yml:47-59]():
```yaml
- name: Setup cache
  uses: actions/cache@v4
  with:
    path: ~/.ccache
    key: ${{ runner.os }}-${{ runner.arch }}-ccache-${{ github.sha }}
    restore-keys: |
      ${{ runner.os }}-${{ runner.arch }}-ccache
```

**ML Framework Limitations** [macos.yml:143-146]():
- TensorFlow only supports Python 3.9-3.12 on macOS-14 ARM64
- PyTorch only supports Python 3.9-3.13 (3.14 requires PyTorch ≥2.9)
- Both disabled on macOS-13 x86_64

Sources: [.github/workflows/macos.yml:1-277](), [CMakeLists.txt:19-32]()

### Ubuntu CUDA Builds

[.github/workflows/ubuntu-cuda.yml:1-191]() runs GPU tests on GCE VMs.

**VM Provisioning** [ubuntu-cuda.yml:89-128]():
- Machine type: `n1-standard-8` (GCE requirement for GPU)
- GPU: 2x `nvidia-tesla-t4`
- Maintenance policy: `TERMINATE` (required for GPU VMs)
- Boot disk: 128GB SSD
- Image family: `ubuntu-os-docker-gpu-2004-lts`
- Tries multiple zones until successful: `us-west1-a`, `us-central1-a`, `europe-west2-b`, etc.

**Auto-cleanup Script** [ubuntu-cuda.yml:120]():
VM includes `metadata-from-file=startup-script=./util/gcloud_auto_clean.sh` to automatically delete itself after a timeout, preventing runaway costs.

**Docker Run on GCE** [ubuntu-cuda.yml:170-174]():
```bash
gcloud compute ssh "${INSTANCE_NAME}" \
  --zone="${GCE_ZONE}" \
  --command="sudo Open3D/docker/docker_test.sh ${CI_CONFIG}"
```

Sources: [.github/workflows/ubuntu-cuda.yml:1-191]()

### Ubuntu SYCL Builds

[.github/workflows/ubuntu-sycl.yml:1-93]() uses Intel oneAPI for SYCL support.

**Compiler Requirements** [CMakeLists.txt:288-301]():
```cmake
if (BUILD_SYCL_MODULE AND NOT CMAKE_CXX_COMPILER_ID MATCHES "IntelLLVM")
    message(FATAL_ERROR "BUILD_SYCL_MODULE requires IntelLLVM (DPC++) compiler")
endif()
if (BUILD_SYCL_MODULE AND (NOT UNIX OR APPLE))
    message(FATAL_ERROR "Open3D SYCL support is only available on Linux")
endif()
if(BUILD_SYCL_MODULE AND NOT GLIBCXX_USE_CXX11_ABI)
    message(FATAL_ERROR "BUILD_SYCL_MODULE=ON requires GLIBCXX_USE_CXX11_ABI=ON")
endif()
```

**Incompatibilities** [CMakeLists.txt:73-75]():
- `BUILD_ISPC_MODULE` forced OFF
- `BUILD_CUDA_MODULE` forced OFF
- Cannot be enabled simultaneously

Docker build sets compiler [docker/Dockerfile.ci:180-188]():
```dockerfile
if [ "${BUILD_SYCL_MODULE}" = "ON" ]; then
    export CMAKE_CXX_COMPILER=icpx
    export CMAKE_C_COMPILER=icx
    export BUILD_ISPC_MODULE=OFF
else
    export CMAKE_CXX_COMPILER=g++
    export CMAKE_C_COMPILER=gcc
    export BUILD_ISPC_MODULE=ON
fi
```

Sources: [.github/workflows/ubuntu-sycl.yml:1-93](), [CMakeLists.txt:288-301](), [docker/Dockerfile.ci:180-188]()

---

## Release and Artifact Management

### Artifact Upload Strategy

All workflows use `actions/upload-artifact@v4` to preserve build outputs:

**Artifact Types:**

| Artifact | Pattern | Workflow |
|----------|---------|----------|
| Development packages | `open3d-devel-*.tar.xz` | ubuntu.yml, ubuntu-cuda.yml |
| Python wheels | `open3d-*.whl`, `open3d_cpu-*.whl` | *-wheel.yml, windows.yml, macos.yml |
| Viewer application | `open3d-*-app-*.zip`, `*.deb` | windows.yml, ubuntu.yml, macos.yml |
| Documentation | `open3d-*-docs.tar.gz` | documentation.yml |
| ccache archives | `*-ccache.tar.xz` | (internal, uploaded to GCS) |

**Conditional Upload** pattern [windows.yml:167-173]():
```yaml
- name: Upload Package
  if: ${{ matrix.BUILD_SHARED_LIBS == 'ON' && matrix.BUILD_CUDA_MODULE == 'OFF' }}
  uses: actions/upload-artifact@v4
  with:
    name: ${{ env.DEVEL_PKG_NAME }}
    path: ${{ env.BUILD_DIR }}/package/${{ env.DEVEL_PKG_NAME }}
```

Sources: Multiple workflow files

### Devel Release Updates

On pushes to `main` branch, artifacts are uploaded to the `main-devel` GitHub release [ubuntu.yml:79-89]():

```yaml
- name: Update devel release
  if: ${{ github.ref == 'refs/heads/main' }}
  env:
    GH_TOKEN: ${{ github.token }}
  run: |
    gh release upload main-devel open3d-devel-*.tar.xz --clobber
    gh release view main-devel
```

The `--clobber` flag replaces existing files with the same name, ensuring the latest builds are always available at a stable URL.

**Release Upload Pattern:**
1. Check if on main branch: `if: ${{ github.ref == 'refs/heads/main' }}`
2. Upload artifacts: `gh release upload main-devel $ARTIFACT --clobber`
3. Verify upload: `gh release view main-devel`

This pattern appears in all major workflows: [ubuntu.yml:79-89](), [windows.yml:175-181](), [macos.yml:103-109](), [ubuntu-wheel.yml:98-105](), etc.

Sources: [.github/workflows/ubuntu.yml:79-89](), [.github/workflows/windows.yml:175-181]()

### Package Versioning

Package names include version information [Open3DPackaging.cmake]():

**Format:**
```
open3d-{version}-{platform}-{arch}[-{variant}].{ext}

Examples:
- open3d-0.18.0+abc1234-devel-linux-x86_64.tar.xz
- open3d-0.18.0-cp312-cp312-win_amd64.whl
- open3d_cpu-0.18.0-cp312-cp312-manylinux_2_27_x86_64.whl
```

Version extraction [windows.yml:206]():
```powershell
$Env:OPEN3D_VERSION_FULL = (Select-String -Path "C:/Open3D/build/CMakeCache.txt" -Pattern "OPEN3D_VERSION_FULL").Line.Split('=')[1]
```

Sources: [.github/workflows/windows.yml:201-210]()

### ccache Upload to GCS

After successful main branch builds, ccache archives are uploaded to Google Cloud Storage [ubuntu-wheel.yml:118-121]():

```bash
if [[ "$GITHUB_REF" == "refs/heads/main" ]]; then
    gsutil cp ${GITHUB_WORKSPACE}/${CCACHE_TAR_NAME}.tar.xz gs://open3d-ci-cache/
fi
```

Bucket: `gs://open3d-ci-cache/`

File naming convention [docker/docker_build.sh:179]():
- `open3d-ubuntu-2204-cuda-ci-ccache.tar.xz`
- `open3d-ci-2-jammy.tar.xz`
- `open3d-ci-3-ml-shared-jammy.tar.xz`

Downloaded at the start of Docker builds [docker/Dockerfile.ci:131](), providing ~2x speedup for incremental builds.

Sources: [.github/workflows/ubuntu-wheel.yml:118-121](), [docker/Dockerfile.ci:117-135]()

---

## Style Enforcement

[.github/workflows/style.yml:1-64]() enforces code formatting standards.

**Tools:**
- **C++/CUDA**: clang-format
- **Python**: yapf
- **Jupyter notebooks**: nbformat

**Behavior:**

| Event | Action |
|-------|--------|
| Pull Request (from main repo) | Apply formatting and auto-commit |
| Pull Request (from fork) | Check only, fail if changes needed |
| Push to main | Check only, fail if not formatted |

Implementation [style.yml:34-63]():
```yaml
- name: Apply style formatting
  if: github.event_name == 'pull_request'
  run: python util/check_style.py --apply

- name: Commit and push changes
  if: github.event_name == 'pull_request' && 
      github.event.pull_request.head.repo.full_name == github.repository
  run: |
    git config --global user.name 'github-actions[bot]'
    git add -u
    if ! git diff --staged --quiet; then
      git commit -m "Apply automatic code formatting"
      git push
    fi

- name: Check for formatting changes from fork
  if: github.event_name == 'pull_request' && 
      github.event.pull_request.head.repo.full_name != github.repository
  run: |
    if ! git diff --staged --quiet; then
      echo "::error::This PR requires formatting changes but is from a fork."
      exit 1
    fi
```

**Manual Usage:**
```bash
make check-style        # Check only (requires Python in venv)
make apply-style        # Apply fixes
make check-cpp-style    # C++ only, works outside venv
make apply-cpp-style    # Apply C++ fixes
```

Sources: [.github/workflows/style.yml:1-64](), [CMakeLists.txt:569-602]()

---

## Build Utilities and Scripts

### ci_utils.sh Functions

[util/ci_utils.sh:1-455]() provides reusable shell functions for CI and local builds.

**Key Functions:**

| Function | Purpose | Lines |
|----------|---------|-------|
| `install_python_dependencies()` | Install Python packages, handle CUDA/ML variants | [40-99]() |
| `build_all()` | Configure and build Open3D C++ library | [101-137]() |
| `build_pip_package()` | Build Python wheels (CPU + CUDA) | [139-234]() |
| `test_wheel()` | Install wheel in venv and verify import | [236-283]() |
| `run_python_tests()` | Run pytest with appropriate filters | [286-299]() |
| `run_cpp_unit_tests()` | Run Google Test C++ suite | [302-308]() |
| `test_cpp_example()` | Build and run example against installed Open3D | [312-337]() |
| `install_docs_dependencies()` | Install Sphinx, Doxygen, and doc tooling | [340-374]() |
| `build_docs()` | Build documentation with two passes | [377-442]() |
| `maximize_ubuntu_github_actions_build_space()` | Free up disk space on GitHub runners | [444-454]() |

**Python Dependency Management** [ci_utils.sh:40-99]():

Handles CUDA vs CPU variants:
```bash
if [[ "with-cuda" =~ ^($options)$ ]]; then
    TF_ARCH_NAME=tensorflow
    CUDA_VER=$(nvcc --version | grep "release " | cut -c33-37 | sed 's|[^0-9]||g')
    TORCH_GLNX="torch==${TORCH_VER}+cu${CUDA_VER}"
else
    TF_ARCH_NAME=tensorflow-cpu
    TORCH_GLNX="torch==${TORCH_VER}+cpu"
fi
```

Sources: [util/ci_utils.sh:1-455]()

### Specialized Build Workflows

**Documentation Build** [.github/workflows/documentation.yml:1-67]():

Two-pass build strategy [util/ci_utils.sh:377-442]():
1. **Headless pass**: `ENABLE_HEADLESS_RENDERING=ON`, `BUILD_GUI=OFF`
   - Executes Jupyter notebooks with OSMesa
2. **GUI pass**: `ENABLE_HEADLESS_RENDERING=OFF`, `BUILD_GUI=ON`
   - Generates API docs for visualization modules
   - Runs Sphinx and Doxygen

**WebRTC Build** [.github/workflows/webrtc.yml:1-176]():

Builds WebRTC library from Chromium source for gui module:
- Checks out specific WebRTC commit (default: April 2021)
- Uses `depot_tools` for dependency management
- Generates CMake-compatible packages
- Separate builds for Unix (Ubuntu, macOS) and Windows

**VTK Packages** [.github/workflows/vtk_packages.yml:1-117]():

Builds VTK wheels for optional VTK integration:
- Linux, Windows (dllrt and staticrt), macOS
- Used when `USE_SYSTEM_VTK=OFF` and `BUILD_VTK_FROM_SOURCE=ON`

Sources: [.github/workflows/documentation.yml:1-67](), [.github/workflows/webrtc.yml:1-176](), [.github/workflows/vtk_packages.yml:1-117]()

---

## Summary

Open3D's build system integrates:

1. **CMake** for cross-platform C++ compilation with extensive customization via build options
2. **GitHub Actions** workflows providing CI/CD across Windows, macOS, and Ubuntu with matrix builds
3. **Docker** for reproducible builds with multiple image variants and ccache acceleration
4. **Third-party dependency management** with flexible resolution (system vs custom) and symbol hiding
5. **Python packaging** with multi-backend wheels (CPU/CUDA) and comprehensive testing
6. **Release automation** uploading artifacts to GitHub releases and GCS for public distribution

The system supports diverse configurations: static/shared libraries, CPU/CUDA/SYCL backends, ML framework integration, and multiple Python versions, while maintaining build reproducibility through Docker and dependency pinning.

Sources: [CMakeLists.txt:1-605](), [3rdparty/find_dependencies.cmake:1-1700](), [util/ci_utils.sh:1-455](), [docker/docker_build.sh:1-415](), [.github/workflows/*]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/ubuntu-cuda.yml](.github/workflows/ubuntu-cuda.yml)
- [.github/workflows/ubuntu-openblas.yml](.github/workflows/ubuntu-openblas.yml)
- [.github/workflows/ubuntu-sycl.yml](.github/workflows/ubuntu-sycl.yml)
- [.github/workflows/ubuntu-wheel.yml](.github/workflows/ubuntu-wheel.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/vtk_packages.yml](.github/workflows/vtk_packages.yml)
- [.github/workflows/webrtc.yml](.github/workflows/webrtc.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.gitignore](.gitignore)
- [3rdparty/find_dependencies.cmake](3rdparty/find_dependencies.cmake)
- [CMakeLists.txt](CMakeLists.txt)
- [cpp/pybind/CMakeLists.txt](cpp/pybind/CMakeLists.txt)
- [docker/Dockerfile.ci](docker/Dockerfile.ci)
- [docker/Dockerfile.wheel](docker/Dockerfile.wheel)
- [docker/docker_build.sh](docker/docker_build.sh)
- [docker/docker_test.sh](docker/docker_test.sh)
- [util/ci_utils.sh](util/ci_utils.sh)

</details>



## Purpose and Scope

This document explains the CMake build system structure for Open3D, including build options, platform-specific configuration, version management, and third-party dependency integration. It covers how the root [CMakeLists.txt]() orchestrates the compilation process and how build options affect the final binaries.

For information about CI/CD workflows that invoke CMake, see [CI/CD Workflows](#2.2). For details on third-party dependencies themselves, see [Third-party Dependencies](#2.4).

---

## CMakeLists.txt Structure

The root [CMakeLists.txt:1-605]() is the primary configuration file that defines the entire build process. It follows a hierarchical structure:

```mermaid
graph TB
    ROOT["CMakeLists.txt<br/>(Root)"]
    ROOT --> PLATFORM["Platform Detection<br/>Lines 10-32"]
    ROOT --> OPTIONS["Build Options<br/>Lines 36-148"]
    ROOT --> VERSION["Version Management<br/>Lines 248-271"]
    ROOT --> VALIDATION["Option Validation<br/>Lines 208-246"]
    ROOT --> DEPS["3rdparty/find_dependencies.cmake<br/>Lines 553"]
    ROOT --> SUBDIRS["Subdirectories"]
    
    SUBDIRS --> CPP["cpp/<br/>Open3D C++ library"]
    SUBDIRS --> EXAMPLES["examples/<br/>Example programs"]
    SUBDIRS --> DOCS["docs/<br/>Documentation"]
    
    PLATFORM --> ARM_CHECK["ARM Detection<br/>LINUX_AARCH64<br/>APPLE_AARCH64"]
    PLATFORM --> OSX_VERSION["macOS Deployment Target<br/>10.15 or 11.0"]
    
    OPTIONS --> CORE_OPTS["Core Options"]
    OPTIONS --> THIRD_PARTY_OPTS["Third-party Options"]
    OPTIONS --> ML_OPTS["ML Options"]
    
    CORE_OPTS --> BUILD_SHARED_LIBS["BUILD_SHARED_LIBS"]
    CORE_OPTS --> BUILD_CUDA_MODULE["BUILD_CUDA_MODULE"]
    CORE_OPTS --> BUILD_GUI["BUILD_GUI"]
    CORE_OPTS --> BUILD_PYTHON_MODULE["BUILD_PYTHON_MODULE"]
```

**Diagram: CMake Configuration File Structure**

Sources: [CMakeLists.txt:1-605]()

---

## Build Options

Open3D provides extensive build configuration through CMake options. These are defined using `option()` commands and can be overridden via `-D` flags during CMake invocation.

### Core Build Options

| Option | Default | Description | Lines |
|--------|---------|-------------|-------|
| `BUILD_SHARED_LIBS` | `OFF` | Build shared libraries instead of static | [37]() |
| `BUILD_EXAMPLES` | `ON` | Build example programs | [38]() |
| `BUILD_UNIT_TESTS` | `OFF` | Build C++ unit tests | [39]() |
| `BUILD_BENCHMARKS` | `OFF` | Build micro benchmarks | [40]() |
| `BUILD_PYTHON_MODULE` | `ON` | Build Python bindings | [41]() |
| `BUILD_CUDA_MODULE` | `OFF` | Enable CUDA support | [42]() |
| `BUILD_ISPC_MODULE` | `ON`/`OFF`* | Enable ISPC acceleration | [51-54]() |
| `BUILD_GUI` | `ON` | Build GUI components | [56]() |
| `WITH_OPENMP` | `ON` | Enable OpenMP multi-threading | [57]() |
| `BUILD_SYCL_MODULE` | `OFF` | Build with Intel oneAPI SYCL | [65]() |

\* `BUILD_ISPC_MODULE` defaults to `OFF` on ARM architectures

### Machine Learning Options

| Option | Default | Description | Lines |
|--------|---------|-------------|-------|
| `BUILD_TENSORFLOW_OPS` | `OFF` | Build TensorFlow operators | [146]() |
| `BUILD_PYTORCH_OPS` | `OFF` | Build PyTorch operators | [147]() |
| `BUNDLE_OPEN3D_ML` | `OFF` | Include Open3D-ML in wheel | [148]() |

### Third-party Library Options

All third-party libraries can use system-installed versions via `USE_SYSTEM_*` options. Examples include:

- `USE_SYSTEM_EIGEN3`: Use system Eigen3 instead of bundled version [103]()
- `USE_SYSTEM_GLFW`: Use system GLFW instead of building from source [108]()
- `USE_SYSTEM_ASSIMP`: Use system Assimp library [96]()

Sources: [CMakeLists.txt:36-148]()

---

## Platform-Specific Configuration

CMake automatically detects the target platform and applies appropriate settings:

```mermaid
graph TB
    DETECT["Platform Detection"]
    DETECT --> LINUX{"Linux?"}
    DETECT --> MACOS{"macOS?"}
    DETECT --> WINDOWS{"Windows?"}
    
    LINUX -->|"x86_64"| LINUX_X64["Standard x86_64 Build"]
    LINUX -->|"aarch64"| LINUX_ARM["ARM64 Configuration"]
    
    LINUX_ARM --> ARM_SETTINGS["• BUILD_FILAMENT_FROM_SOURCE=ON<br/>• USE_BLAS=ON<br/>• BUILD_ISPC_MODULE=OFF"]
    
    MACOS -->|"x86_64"| MAC_X64["Deployment Target: 10.15"]
    MACOS -->|"arm64"| MAC_ARM["Deployment Target: 11.0<br/>APPLE_AARCH64=TRUE"]
    
    WINDOWS --> WIN_SETTINGS["• WINVER=0x0A00 (Windows 10)<br/>• CMAKE_WINDOWS_EXPORT_ALL_SYMBOLS=ON<br/>• /bigobj flag for MSVC"]
```

**Diagram: Platform-Specific Configuration Logic**

### ARM Architecture Detection

[CMakeLists.txt:10-18]() detects ARM architecture on Linux:

```cmake
if(UNIX AND NOT APPLE)
    execute_process(COMMAND uname -m
        OUTPUT_VARIABLE PROCESSOR_ARCH
        OUTPUT_STRIP_TRAILING_WHITESPACE
    )
    if(PROCESSOR_ARCH STREQUAL "aarch64")
        set(LINUX_AARCH64 TRUE)
    endif()
endif()
```

### macOS Deployment Target

[CMakeLists.txt:19-32]() sets minimum macOS version based on architecture:
- ARM64 (Apple Silicon): macOS 11.0
- x86_64 (Intel): macOS 10.15

### Windows Configuration

[CMakeLists.txt:489-518]() applies Windows-specific settings:
- `WINVER=0x0A00`: Minimum Windows 10 support
- `/bigobj`: Support for large object files (>65535 members)
- `/Ob2`: Enable function inlining
- `/Zc:inline`: Remove unreferenced code

Sources: [CMakeLists.txt:10-32](), [CMakeLists.txt:489-518]()

---

## Version Management

Open3D uses a two-part version system: base version + development hash.

```mermaid
graph LR
    VERSION_FILE["cpp/open3d/version.txt"]
    VERSION_FILE --> PARSE["Parse VERSION_MAJOR<br/>VERSION_MINOR<br/>VERSION_PATCH"]
    
    PARSE --> DEVELOPER_CHECK{"DEVELOPER_BUILD?"}
    
    DEVELOPER_CHECK -->|"ON"| GIT_HASH["git log --pretty=format:%h -n 1"]
    DEVELOPER_CHECK -->|"OFF"| NO_HASH["No hash suffix"]
    
    GIT_HASH --> DEV_VERSION["OPEN3D_VERSION_FULL<br/>e.g., 0.18.0+a1b2c3d"]
    NO_HASH --> RELEASE_VERSION["OPEN3D_VERSION_FULL<br/>e.g., 0.18.0"]
    
    DEV_VERSION --> OUTPUT["Set in CMake cache"]
    RELEASE_VERSION --> OUTPUT
```

**Diagram: Version Number Construction**

The version is constructed in [CMakeLists.txt:248-271]():

1. **Parse base version** from [cpp/open3d/version.txt]()
2. **Check DEVELOPER_BUILD** flag [256-262]()
3. **Append git hash** if in developer mode: `+{git_short_hash}`
4. **Set variables**:
   - `OPEN3D_VERSION`: Base version (e.g., `0.18.0`)
   - `OPEN3D_VERSION_FULL`: Full version with hash (e.g., `0.18.0+a1b2c3d`)
   - `OPEN3D_ABI_VERSION`: Major.Minor for SOVERSION [270-271]()

Sources: [CMakeLists.txt:248-271]()

---

## CUDA Configuration

CUDA support is optional and controlled by `BUILD_CUDA_MODULE`. When enabled, CMake performs extensive architecture detection:

```mermaid
graph TB
    CUDA_OPTION["BUILD_CUDA_MODULE=ON"]
    CUDA_OPTION --> MSVC_CHECK{"MSVC?"}
    
    MSVC_CHECK -->|"Yes"| CUDATOOLKIT_FIND["find_package(CUDAToolkit)"]
    CUDATOOLKIT_FIND --> MSVC_VERSION_CHECK{"MSVC >= 1940<br/>CUDA < 12.5?"}
    MSVC_VERSION_CHECK -->|"Yes"| WORKAROUND["Set CMAKE_CUDA_FLAGS:<br/>--allow-unsupported-compiler<br/>-D_ALLOW_COMPILER_AND_STL_VERSION_MISMATCH"]
    
    MSVC_CHECK -->|"No"| ARCH_CHECK{"CMAKE_CUDA_ARCHITECTURES<br/>specified?"}
    MSVC_VERSION_CHECK -->|"No"| ARCH_CHECK
    WORKAROUND --> ARCH_CHECK
    
    ARCH_CHECK -->|"Yes"| USE_USER_ARCH["Use user-provided architectures"]
    ARCH_CHECK -->|"No"| COMMON_CHECK{"BUILD_COMMON_CUDA_ARCHS?"}
    
    COMMON_CHECK -->|"ON"| COMMON_ARCHS["Build for common GPU architectures:<br/>• CUDA 11.8+: 75 80 86 89 90<br/>• CUDA 11.1+: 70 75 80 86<br/>• CUDA 11.0+: 60 70 72 75 80"]
    COMMON_CHECK -->|"OFF"| NVIDIA_SMI["Run nvidia-smi"]
    
    NVIDIA_SMI --> DETECT_GPU{"GPU detected?"}
    DETECT_GPU -->|"Yes"| NATIVE_ARCH["CMAKE_CUDA_ARCHITECTURES=native"]
    DETECT_GPU -->|"No"| CMAKE_DEFAULT["Use CMake default"]
    
    USE_USER_ARCH --> ENABLE["enable_language(CUDA)"]
    COMMON_ARCHS --> ENABLE
    NATIVE_ARCH --> ENABLE
    CMAKE_DEFAULT --> ENABLE
```

**Diagram: CUDA Architecture Selection Logic**

### MSVC Compatibility Handling

[CMakeLists.txt:398-412]() handles CUDA compatibility issues with newer MSVC versions. For MSVC 1940+ with CUDA < 12.5, it sets workaround flags.

### Architecture Selection

[CMakeLists.txt:414-446]() implements three-tier architecture selection:

1. **User-provided**: Use `CMAKE_CUDA_ARCHITECTURES` if specified
2. **Common architectures** (`BUILD_COMMON_CUDA_ARCHS=ON`): Build for multiple generations
   - CUDA 11.8+: Turing, Ampere, Ada Lovelace, Hopper (75, 80, 86, 89, 90)
   - CUDA 11.1+: Volta, Turing, Ampere (70, 75, 80, 86)
3. **Native detection**: Query local GPU via `nvidia-smi`

Sources: [CMakeLists.txt:396-452]()

---

## ISPC Configuration

Intel ISPC (Implicit SPMD Program Compiler) provides CPU vectorization. Configuration is handled by [cmake/Open3DISPC.cmake]() (included at [CMakeLists.txt:455]()).

```mermaid
graph TB
    ISPC_OPTION["BUILD_ISPC_MODULE"]
    ISPC_OPTION --> PLATFORM_CHECK{"Platform check"}
    
    PLATFORM_CHECK -->|"ARM64"| DISABLED["Disabled on ARM<br/>(Lines 52-54)"]
    PLATFORM_CHECK -->|"x86_64"| FETCH["open3d_fetch_ispc_compiler()"]
    
    FETCH --> ISA_SELECT["open3d_make_ispc_instruction_sets()"]
    ISA_SELECT --> COMMON_CHECK{"BUILD_COMMON_ISPC_ISAS?"}
    
    COMMON_CHECK -->|"ON"| COMMON_ISAS["Common ISAs:<br/>sse4, avx2, avx512skx"]
    COMMON_CHECK -->|"OFF"| NATIVE_ISA["Native ISA detection"]
    
    COMMON_ISAS --> ENABLE["open3d_ispc_enable_language(ISPC)"]
    NATIVE_ISA --> ENABLE
```

**Diagram: ISPC Configuration Flow**

ISPC is automatically disabled on ARM architectures [CMakeLists.txt:51-54]() because it doesn't support ARM. On x86_64, instruction set selection follows:

- **Release mode** (`BUILD_COMMON_ISPC_ISAS=ON`): Build for SSE4, AVX2, AVX512
- **Development mode**: Detect and use native CPU features

Sources: [CMakeLists.txt:455-486]()

---

## Third-Party Dependency System

The [3rdparty/find_dependencies.cmake]() file defines a sophisticated system for managing external libraries with three integration methods:

```mermaid
graph TB
    START["Dependency Required"]
    START --> SYSTEM_CHECK{"USE_SYSTEM_*<br/>option?"}
    
    SYSTEM_CHECK -->|"ON"| FIND_SYSTEM["Try system package"]
    SYSTEM_CHECK -->|"OFF"| BUILD_CUSTOM["Build from source"]
    
    FIND_SYSTEM --> PKG_METHOD{"Detection Method"}
    PKG_METHOD --> FIND_PKG["open3d_find_package_3rdparty_library<br/>(Lines 241-344)"]
    PKG_METHOD --> PKG_CONFIG["open3d_pkg_config_3rdparty_library<br/>(Lines 195-239)"]
    
    FIND_PKG --> FOUND1{"Found?"}
    PKG_CONFIG --> FOUND1
    
    FOUND1 -->|"Yes"| SYSTEM_TARGET["Create INTERFACE target<br/>Link to system library"]
    FOUND1 -->|"No"| BUILD_CUSTOM
    
    BUILD_CUSTOM --> BUILD_METHOD{"Build Method"}
    BUILD_METHOD --> SIMPLE["open3d_build_3rdparty_library<br/>(Lines 39-159)"]
    BUILD_METHOD --> EXTERNAL["ExternalProject_Add<br/>+ open3d_import_3rdparty_library<br/>(Lines 400-482)"]
    
    SIMPLE --> STATIC_LIB["Create STATIC/INTERFACE target<br/>Build in-tree"]
    EXTERNAL --> IMPORT_LIB["Import pre-built library"]
    
    SYSTEM_TARGET --> REGISTER["Register in Open3D_3RDPARTY_*_TARGETS"]
    STATIC_LIB --> REGISTER
    IMPORT_LIB --> REGISTER
```

**Diagram: Third-Party Dependency Integration Methods**

### Function Categories

#### 1. `open3d_build_3rdparty_library`

For simple header-only or source-based libraries built directly in the CMake tree. Example usage [3rdparty/find_dependencies.cmake:809-813]():

```cmake
open3d_build_3rdparty_library(3rdparty_liblzf DIRECTORY liblzf
    SOURCES
        liblzf/lzf_c.c
        liblzf/lzf_d.c
)
```

#### 2. `open3d_find_package_3rdparty_library`

Uses CMake's `find_package()` to locate system-installed libraries. Example [3rdparty/find_dependencies.cmake:588-593]():

```cmake
open3d_find_package_3rdparty_library(3rdparty_eigen3
    PUBLIC
    PACKAGE Eigen3
    TARGETS Eigen3::Eigen
)
```

#### 3. `open3d_import_3rdparty_library`

For libraries built via `ExternalProject_Add` in subdirectories. Example [3rdparty/find_dependencies.cmake:511-516]():

```cmake
open3d_import_3rdparty_library(3rdparty_assimp
    INCLUDE_DIRS ${ASSIMP_INCLUDE_DIR}
    LIB_DIR      ${ASSIMP_LIB_DIR}
    LIBRARIES    ${ASSIMP_LIBRARIES}
    DEPENDS      ext_assimp
)
```

### Visibility Control

[3rdparty/find_dependencies.cmake:44-52]() defines three visibility levels:

| Keyword | Description | Installation | Usage |
|---------|-------------|--------------|-------|
| `PUBLIC` | Part of public API | Headers + library installed | Eigen3, pybind11 |
| `HEADER` | Headers in public API, library private | Headers installed only | GLEW, GLFW |
| (none) | Fully private | Not installed (static builds) | Most dependencies |

The `HIDDEN` option [3rdparty/find_dependencies.cmake:379]() prevents symbol export on platforms supporting linker visibility control.

Sources: [3rdparty/find_dependencies.cmake:1-553]()

---

## CMake Invocation Patterns

Different build configurations use different CMake option combinations. Here are the patterns used in CI/CD:

### Standard Developer Build

```bash
cmake \
  -DDEVELOPER_BUILD=ON \
  -DBUILD_SHARED_LIBS=OFF \
  -DCMAKE_BUILD_TYPE=Release \
  -DBUILD_LIBREALSENSE=ON \
  -DBUILD_CUDA_MODULE=OFF \
  -DBUILD_UNIT_TESTS=ON \
  -DBUILD_BENCHMARKS=ON
```

**Source**: [util/ci_utils.sh:109-123]()

### Python Wheel Build

```bash
cmake \
  -DBUILD_SHARED_LIBS=OFF \
  -DDEVELOPER_BUILD=ON \
  -DBUILD_COMMON_ISPC_ISAS=ON \
  -DBUILD_AZURE_KINECT=ON \
  -DBUILD_LIBREALSENSE=ON \
  -DBUILD_TENSORFLOW_OPS=ON \
  -DBUILD_PYTORCH_OPS=ON \
  -DBUILD_FILAMENT_FROM_SOURCE=OFF \
  -DBUILD_JUPYTER_EXTENSION=OFF \
  -DBUILD_WEBRTC=OFF
```

**Source**: [util/ci_utils.sh:187-201]()

### CUDA Wheel Build

```bash
cmake \
  -DBUILD_CUDA_MODULE=ON \
  -DBUILD_COMMON_CUDA_ARCHS=ON \
  -DBUILD_PYTORCH_OPS=ON \
  -DBUILD_TENSORFLOW_OPS=OFF
```

**Source**: [docker/Dockerfile.wheel:135-138](), [docker/docker_build.sh:204-205]()

### Shared Library with ML Ops

```bash
cmake \
  -DBUILD_SHARED_LIBS=ON \
  -DBUILD_CUDA_MODULE=ON \
  -DBUILD_TENSORFLOW_OPS=ON \
  -DBUILD_PYTORCH_OPS=ON \
  -DGLIBCXX_USE_CXX11_ABI=ON
```

**Source**: [docker/Dockerfile.ci:191-203](), [docker/docker_build.sh:281-288]()

Sources: [util/ci_utils.sh:101-137](), [docker/docker_build.sh:177-227](), [docker/Dockerfile.ci:179-216]()

---

## Build Output Directories

CMake generates build artifacts in predictable locations controlled by [CMakeLists.txt:367-373]():

| Variable | Default Path | Contents |
|----------|--------------|----------|
| `CMAKE_ARCHIVE_OUTPUT_DIRECTORY` | `build/lib/$<CONFIG>` | Static libraries (`.a`, `.lib`) |
| `CMAKE_LIBRARY_OUTPUT_DIRECTORY` | `build/lib/$<CONFIG>` | Shared libraries (`.so`, `.dylib`) |
| `CMAKE_RUNTIME_OUTPUT_DIRECTORY` | `build/bin` | Executables, DLLs |

Python bindings are placed in `build/lib/python_package/` during the `python-package` target build [cpp/pybind/CMakeLists.txt:76-77]().

Sources: [CMakeLists.txt:367-373](), [cpp/pybind/CMakeLists.txt:76-77]()

---

## Configuration Summary

CMake prints a configuration summary after the configuration phase via `open3d_print_configuration_summary()` [CMakeLists.txt:604-605](), which is defined in [cmake/Open3DPrintConfigurationSummary.cmake](). This displays:

- Enabled/disabled features
- Detected compilers and versions
- Third-party library sources (system vs. bundled)
- Python version and paths
- CUDA/ISPC/SYCL status

This summary helps verify that CMake detected all intended options correctly before building.

Sources: [CMakeLists.txt:604-605]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/ubuntu-cuda.yml](.github/workflows/ubuntu-cuda.yml)
- [.github/workflows/ubuntu-openblas.yml](.github/workflows/ubuntu-openblas.yml)
- [.github/workflows/ubuntu-sycl.yml](.github/workflows/ubuntu-sycl.yml)
- [.github/workflows/ubuntu-wheel.yml](.github/workflows/ubuntu-wheel.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/vtk_packages.yml](.github/workflows/vtk_packages.yml)
- [.github/workflows/webrtc.yml](.github/workflows/webrtc.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [3rdparty/find_dependencies.cmake](3rdparty/find_dependencies.cmake)
- [CMakeLists.txt](CMakeLists.txt)
- [cpp/pybind/CMakeLists.txt](cpp/pybind/CMakeLists.txt)
- [docker/Dockerfile.ci](docker/Dockerfile.ci)
- [docker/Dockerfile.wheel](docker/Dockerfile.wheel)
- [docker/docker_build.sh](docker/docker_build.sh)
- [docker/docker_test.sh](docker/docker_test.sh)
- [util/ci_utils.sh](util/ci_utils.sh)

</details>



This page documents the CI/CD infrastructure that automates building, testing, and packaging Open3D across multiple platforms and configurations. The system uses GitHub Actions for orchestration and Docker for reproducible builds.

For information about the CMake build configuration, see [CMake Configuration](#2.1). For Docker integration details, see [Docker Integration](#2.3). For release artifact creation, see [Open3D Packaging](#2).

---

## Overview

The CI/CD system is implemented through GitHub Actions workflows located in [.github/workflows/]() and Docker build scripts in [docker/](). The system supports:

- **Multi-platform builds**: Windows, macOS (x86_64/ARM64), Ubuntu
- **Multiple Python versions**: 3.10, 3.11, 3.12, 3.13, 3.14
- **Hardware acceleration**: CPU-only, CUDA, SYCL/oneAPI
- **Build configurations**: Static/shared libraries, debug/release modes
- **ML framework integration**: PyTorch and TensorFlow operators
- **Package formats**: Python wheels, C++ development packages, Debian packages, viewer applications

**Sources:** [.github/workflows/](), [docker/docker_build.sh:1-605](), [util/ci_utils.sh:1-454]()

---

## CI/CD Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["push to main"]
        PR["pull_request"]
        DISPATCH["workflow_dispatch"]
    end

    subgraph "GitHub Actions Workflows"
        WINDOWS[".github/workflows/windows.yml"]
        MACOS[".github/workflows/macos.yml"]
        UBUNTU[".github/workflows/ubuntu.yml"]
        UBUNTU_WHEEL[".github/workflows/ubuntu-wheel.yml"]
        UBUNTU_CUDA[".github/workflows/ubuntu-cuda.yml"]
        UBUNTU_SYCL[".github/workflows/ubuntu-sycl.yml"]
        UBUNTU_OPENBLAS[".github/workflows/ubuntu-openblas.yml"]
        DOCS[".github/workflows/documentation.yml"]
        STYLE[".github/workflows/style.yml"]
    end

    subgraph "Docker Infrastructure"
        DOCKER_BUILD["docker/docker_build.sh"]
        DOCKER_TEST["docker/docker_test.sh"]
        DOCKERFILE_CI["docker/Dockerfile.ci"]
        DOCKERFILE_WHEEL["docker/Dockerfile.wheel"]
        DOCKERFILE_OPENBLAS["docker/Dockerfile.openblas"]
    end

    subgraph "Build Utilities"
        CI_UTILS["util/ci_utils.sh"]
        CMAKE["CMakeLists.txt"]
    end

    subgraph "Build Matrix"
        MATRIX_OS["OS: Windows/macOS/Ubuntu"]
        MATRIX_PY["Python: 3.10-3.14"]
        MATRIX_BACKEND["Backend: CPU/CUDA/SYCL"]
        MATRIX_CONFIG["Config: Debug/Release"]
        MATRIX_LIBS["Libs: Shared/Static"]
    end

    subgraph "Artifacts"
        WHEELS["Python Wheels"]
        DEVEL_PKG["C++ Devel Packages"]
        VIEWER_APP["Viewer Application"]
        DOCS_TAR["Documentation"]
    end

    subgraph "Distribution"
        GH_ARTIFACTS["GitHub Artifacts"]
        MAIN_DEVEL["main-devel Release"]
        GCS_CACHE["GCS ccache Bucket"]
    end

    PUSH --> WINDOWS & MACOS & UBUNTU & UBUNTU_WHEEL & UBUNTU_CUDA & DOCS
    PR --> WINDOWS & MACOS & UBUNTU & UBUNTU_WHEEL & UBUNTU_CUDA & DOCS & STYLE
    DISPATCH --> WINDOWS & MACOS & UBUNTU_WHEEL & UBUNTU_CUDA & UBUNTU_SYCL & DOCS

    WINDOWS --> MATRIX_OS & MATRIX_PY & MATRIX_CONFIG & MATRIX_LIBS
    MACOS --> MATRIX_OS & MATRIX_PY
    UBUNTU --> DOCKER_BUILD & MATRIX_LIBS
    UBUNTU_WHEEL --> DOCKER_BUILD & MATRIX_PY
    UBUNTU_CUDA --> DOCKER_BUILD
    UBUNTU_SYCL --> DOCKER_BUILD
    UBUNTU_OPENBLAS --> DOCKER_BUILD & MATRIX_PY

    DOCKER_BUILD --> DOCKERFILE_CI & DOCKERFILE_WHEEL & DOCKERFILE_OPENBLAS
    DOCKER_BUILD --> CI_UTILS
    DOCKER_TEST --> CI_UTILS

    CI_UTILS --> CMAKE

    MATRIX_OS & MATRIX_PY & MATRIX_BACKEND & MATRIX_CONFIG & MATRIX_LIBS --> WHEELS & DEVEL_PKG & VIEWER_APP
    DOCS --> DOCS_TAR

    WHEELS & DEVEL_PKG & VIEWER_APP & DOCS_TAR --> GH_ARTIFACTS
    WHEELS & DEVEL_PKG & VIEWER_APP & DOCS_TAR --> MAIN_DEVEL
    UBUNTU_WHEEL --> GCS_CACHE
```

**Sources:** [.github/workflows/windows.yml:1-438](), [.github/workflows/macos.yml:1-277](), [.github/workflows/ubuntu.yml:1-90](), [docker/docker_build.sh:1-605]()

---

## Platform-Specific Workflows

### Windows Workflow

The `windows.yml` workflow builds and tests Open3D on Windows using native Visual Studio builds.

**Workflow File:** [.github/workflows/windows.yml]()

**Build Matrix:**
- `BUILD_SHARED_LIBS`: ON, OFF
- `STATIC_RUNTIME`: ON, OFF (excluded when BUILD_SHARED_LIBS=ON)
- `BUILD_CUDA_MODULE`: ON, OFF
- `CONFIG`: Release, Debug

**Key Environment Variables:**
- `SRC_DIR`: D:\a\open3d\open3d
- `BUILD_DIR`: C:\Open3D\build
- `CUDA_VERSION`: 12.6.0
- `NPROC`: 6

```mermaid
graph LR
    subgraph "Windows Workflow Jobs"
        WINDOWS_JOB["windows job"]
        BUILD_WHEEL_JOB["build-wheel job"]
        TEST_WHEEL_JOB["test-wheel job"]
    end

    subgraph "Windows Job Steps"
        INSTALL_CUDA["Install CUDA<br/>(if BUILD_CUDA_MODULE=ON)"]
        CHECKOUT["Checkout source"]
        SETUP_PY["Setup Python 3.12"]
        CHECKOUT_ML["Checkout Open3D-ML"]
        INSTALL_TORCH["Install PyTorch"]
        CONFIG["CMake config<br/>(Visual Studio 17 2022)"]
        BUILD["CMake build<br/>(--parallel 6)"]
        PACKAGE["CPack package<br/>(if BUILD_SHARED_LIBS=ON)"]
        VIEWER["Build Open3DViewer<br/>(if static)"]
        TEST_CPP["Run C++ unit tests"]
        TEST_LINK["Test linking example"]
        INSTALL_PIP["Install pip package"]
    end

    subgraph "Artifacts"
        DEVEL_PKG_WIN["open3d-devel-*.zip"]
        VIEWER_WIN["open3d-app-windows-amd64"]
        WHEEL_WIN["open3d-*.whl"]
    end

    WINDOWS_JOB --> INSTALL_CUDA --> CHECKOUT --> SETUP_PY --> CHECKOUT_ML
    CHECKOUT_ML --> INSTALL_TORCH --> CONFIG --> BUILD
    BUILD --> PACKAGE --> TEST_CPP --> TEST_LINK --> INSTALL_PIP
    BUILD --> VIEWER

    PACKAGE --> DEVEL_PKG_WIN
    VIEWER --> VIEWER_WIN
    BUILD_WHEEL_JOB --> WHEEL_WIN
    WHEEL_WIN --> TEST_WHEEL_JOB
```

**Build Commands:**
```cmake
cmake -G "Visual Studio 17 2022" -A x64 \
  -DDEVELOPER_BUILD=$DEVELOPER_BUILD \
  -DBUILD_SHARED_LIBS=$BUILD_SHARED_LIBS \
  -DSTATIC_WINDOWS_RUNTIME=$STATIC_RUNTIME \
  -DBUILD_CUDA_MODULE=$BUILD_CUDA_MODULE \
  -DBUILD_PYTORCH_OPS=$BUILD_PYTORCH_OPS
```

**Sources:** [.github/workflows/windows.yml:37-252](), [.github/workflows/windows.yml:253-438]()

---

### macOS Workflow

The `macos.yml` workflow builds Open3D on macOS with ARM64 support.

**Workflow File:** [.github/workflows/macos.yml]()

**Build Matrix:**
- `os`: macos-14 (Apple Silicon)
- `CONFIG`: ON (shared libs), OFF (static libs)
- `python_version`: 3.10-3.14

**Key Features:**
- ccache integration for faster rebuilds ([.github/workflows/macos.yml:48-59]())
- Homebrew dependencies (ccache, pkg-config, gcc for gfortran)
- TensorFlow and PyTorch ops (only for macos-14 with shared libs)

**Build Process:**

```mermaid
graph TB
    subgraph "macOS Build Job"
        SETUP_CACHE["Setup ccache<br/>(~/.ccache)"]
        SETUP_PY["Setup Python 3.12"]
        INSTALL_DEPS["brew install<br/>ccache pkg-config gcc"]
        RUN_CI["util/run_ci.sh"]
        BUILD_VIEWER["Build Open3DViewer<br/>(if static)"]
    end

    subgraph "util/run_ci.sh Functions"
        INSTALL_PY_DEPS["install_python_dependencies()"]
        BUILD_ALL["build_all()"]
        RUN_CPP_TESTS["run_cpp_unit_tests()"]
        TEST_CPP_EX["test_cpp_example()"]
    end

    subgraph "Artifacts"
        DEVEL_PKG_MAC["open3d-devel-*.tar.xz"]
        VIEWER_MAC["open3d-*-app-macosx-*.zip"]
    end

    SETUP_CACHE --> SETUP_PY --> INSTALL_DEPS --> RUN_CI
    RUN_CI --> INSTALL_PY_DEPS --> BUILD_ALL --> RUN_CPP_TESTS --> TEST_CPP_EX
    BUILD_ALL --> DEVEL_PKG_MAC
    BUILD_VIEWER --> VIEWER_MAC
```

**Sources:** [.github/workflows/macos.yml:28-118](), [util/ci_utils.sh:40-137]()

---

### Ubuntu Workflow

The `ubuntu.yml` workflow uses Docker for reproducible Ubuntu builds.

**Workflow File:** [.github/workflows/ubuntu.yml]()

**Build Matrix:**
- `BUILD_SHARED_LIBS`: ON, OFF

**Docker Configurations:**
- `cpu-static`: Static libs, no ML ops
- `cpu-static-release`: Static libs, release mode, no ML ops
- `cpu-shared-ml`: Shared libs with TensorFlow and PyTorch ops
- `cpu-shared-ml-release`: Shared libs with ML ops, release mode

**Workflow Steps:**

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant DBuild as docker_build.sh
    participant DTest as docker_test.sh
    participant Docker as Docker Image
    participant GCS as GCS Cache

    GHA->>GHA: maximize_ubuntu_github_actions_build_space()
    GHA->>DBuild: docker/docker_build.sh cpu-static
    DBuild->>Docker: docker build -t open3d-ci:cpu-static
    Docker->>Docker: Install dependencies
    Docker->>Docker: Build Open3D
    Docker->>Docker: Run tests
    Docker->>Docker: Create packages
    Docker-->>DBuild: Package artifacts
    DBuild-->>GHA: open3d-devel-*.tar.xz

    GHA->>DTest: docker/docker_test.sh cpu-static
    DTest->>Docker: docker run open3d-ci:cpu-static
    Docker->>Docker: Run C++ unit tests
    Docker->>Docker: Run Python unit tests
    Docker->>Docker: Test linking
    Docker-->>DTest: Test results

    GHA->>GHA: Upload to GitHub Artifacts
    alt main branch
        GHA->>GCS: Upload to main-devel release
    end
```

**Sources:** [.github/workflows/ubuntu.yml:1-90](), [docker/docker_build.sh:229-264](), [docker/docker_test.sh:101-206]()

---

## Docker Build System

The Docker build system provides isolated, reproducible build environments. The `docker_build.sh` script orchestrates building various Docker images for different configurations.

### Docker Build Script Structure

**Script:** [docker/docker_build.sh]()

**Major Build Functions:**

| Function | Purpose | Dockerfile |
|----------|---------|------------|
| `openblas_build()` | Build OpenBLAS wheels for AMD64/ARM64 | Dockerfile.openblas |
| `cuda_wheel_build()` | Build CUDA-enabled Python wheels | Dockerfile.wheel |
| `ci_build()` | Build CI images for testing | Dockerfile.ci |

**Build Configurations:**

```mermaid
graph TB
    subgraph "docker_build.sh Entry Points"
        OPENBLAS_AMD64["openblas-amd64-py3XX-dev/release"]
        OPENBLAS_ARM64["openblas-arm64-py3XX-dev/release"]
        CUDA_WHEEL["cuda_wheel_py3XX_dev/release"]
        CI_CPU["cpu-static/cpu-shared-ml"]
        CI_CUDA["2-jammy/3-ml-shared-jammy/5-ml-noble"]
        CI_SYCL["sycl-shared/sycl-static"]
    end

    subgraph "Export Environment Functions"
        EXPORT_OPENBLAS["openblas_export_env()"]
        EXPORT_2_JAMMY["2-jammy_export_env()"]
        EXPORT_3_JAMMY["3-ml-shared-jammy_export_env()"]
        EXPORT_5_NOBLE["5-ml-noble_export_env()"]
        EXPORT_SYCL["sycl-shared/static_export_env()"]
    end

    subgraph "Build Functions"
        BUILD_OPENBLAS["openblas_build()"]
        BUILD_CUDA["cuda_wheel_build()"]
        BUILD_CI["ci_build()"]
    end

    subgraph "Dockerfiles"
        DF_OPENBLAS["docker/Dockerfile.openblas"]
        DF_WHEEL["docker/Dockerfile.wheel"]
        DF_CI["docker/Dockerfile.ci"]
    end

    OPENBLAS_AMD64 & OPENBLAS_ARM64 --> EXPORT_OPENBLAS --> BUILD_OPENBLAS --> DF_OPENBLAS
    CUDA_WHEEL --> BUILD_CUDA --> DF_WHEEL
    CI_CPU --> BUILD_CI --> DF_CI
    CI_CUDA --> EXPORT_2_JAMMY & EXPORT_3_JAMMY & EXPORT_5_NOBLE --> BUILD_CI
    CI_SYCL --> EXPORT_SYCL --> BUILD_CI
```

**Sources:** [docker/docker_build.sh:78-605]()

---

### Dockerfile.ci

The `Dockerfile.ci` builds a complete development and testing environment.

**Key Build Arguments:**
- `BASE_IMAGE`: Base Docker image (ubuntu:22.04, nvidia/cuda:12.6.3-devel, intel/oneapi-basekit)
- `DEVELOPER_BUILD`: ON/OFF for developer vs release builds
- `PYTHON_VERSION`: Python version to install via pyenv
- `BUILD_SHARED_LIBS`, `BUILD_CUDA_MODULE`, `BUILD_TENSORFLOW_OPS`, `BUILD_PYTORCH_OPS`
- `BUILD_SYCL_MODULE`: Enable SYCL/oneAPI support
- `CCACHE_TAR_NAME`: ccache archive name for caching

**Build Stages:**

```mermaid
graph TB
    BASE["FROM BASE_IMAGE"]
    DEPS_BASIC["Install basic dependencies<br/>(git, wget, build-essential)"]
    PYENV["Install pyenv<br/>and Python $PYTHON_VERSION"]
    CMAKE_INST["Install CMake<br/>($CMAKE_VERSION)"]
    CCACHE_DL["Download ccache<br/>from GCS bucket"]
    OPEN3D_ML["Clone Open3D-ML"]
    COPY_SRC["COPY source code"]
    DEPS_CPP["Install C++ dependencies<br/>(util/install_deps_ubuntu.sh)"]
    DEPS_PY["Install Python dependencies<br/>(ci_utils.sh)"]
    DEPS_JUPYTER["Install Node.js and yarn"]
    BUILD["CMake configure and build"]
    INSTALL["Install pip package"]
    PACKAGE["Create packages"]
    CCACHE_SAVE["Compress and save ccache"]

    BASE --> DEPS_BASIC --> PYENV --> CMAKE_INST --> CCACHE_DL
    CCACHE_DL --> OPEN3D_ML --> COPY_SRC --> DEPS_CPP --> DEPS_PY --> DEPS_JUPYTER
    DEPS_JUPYTER --> BUILD --> INSTALL --> PACKAGE --> CCACHE_SAVE
```

**CMake Configuration ([docker/Dockerfile.ci:191-208]()):**
```cmake
cmake -DBUILD_SHARED_LIBS=${BUILD_SHARED_LIBS} \
      -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_CXX_COMPILER=${CMAKE_CXX_COMPILER} \
      -DCMAKE_C_COMPILER=${CMAKE_C_COMPILER} \
      -DBUILD_SYCL_MODULE=${BUILD_SYCL_MODULE} \
      -DBUILD_ISPC_MODULE=${BUILD_ISPC_MODULE} \
      -DDEVELOPER_BUILD=${DEVELOPER_BUILD} \
      -DBUILD_LIBREALSENSE=ON \
      -DBUILD_CUDA_MODULE=${BUILD_CUDA_MODULE} \
      -DBUILD_COMMON_CUDA_ARCHS=ON \
      -DBUILD_TENSORFLOW_OPS=${BUILD_TENSORFLOW_OPS} \
      -DBUILD_PYTORCH_OPS=${BUILD_PYTORCH_OPS} \
      -DBUILD_UNIT_TESTS=ON \
      -DBUILD_BENCHMARKS=ON
```

**Sources:** [docker/Dockerfile.ci:1-231]()

---

### Dockerfile.wheel

The `Dockerfile.wheel` is optimized for building Python wheels with CUDA support.

**Key Features:**
- Based on `nvidia/cuda:12.6.3-cudnn-devel-ubuntu22.04`
- pyenv for Python version management
- ccache integration with GCS bucket
- Builds both CUDA and CPU-only wheels
- Azure Kinect and Jupyter extension support

**Build Process ([docker/Dockerfile.wheel:135-139]()):**
```bash
build_pip_package build_azure_kinect build_jupyter
```

This calls [util/ci_utils.sh:139-234]() which:
1. Configures CMake for CPU-only build
2. Runs `make pip-package` to create CPU wheel
3. Saves CPU wheel
4. Reconfigures for CUDA build
5. Runs `make pip-package` to create CUDA wheel

**Sources:** [docker/Dockerfile.wheel:1-151]()

---

## Build and Test Pipeline

### Build Process

The build process is managed by functions in `util/ci_utils.sh`:

**Function: `build_all()` ([util/ci_utils.sh:101-137]())**

```mermaid
graph TB
    START["build_all()"]
    MKDIR["mkdir -p build && cd build"]
    CMAKE_CONFIG["cmake with options"]
    MAKE["make -j$NPROC"]
    INSTALL["make install"]
    PACKAGE["make package<br/>(if BUILD_SHARED_LIBS=ON)"]
    PIP_INSTALL["make install-pip-package"]

    START --> MKDIR --> CMAKE_CONFIG --> MAKE
    MAKE --> INSTALL --> PACKAGE --> PIP_INSTALL
```

**CMake Options ([util/ci_utils.sh:109-123]()):**
- `-DDEVELOPER_BUILD=$DEVELOPER_BUILD`
- `-DBUILD_SHARED_LIBS=$BUILD_SHARED_LIBS`
- `-DCMAKE_BUILD_TYPE=Release`
- `-DBUILD_LIBREALSENSE=ON`
- `-DBUILD_CUDA_MODULE=$BUILD_CUDA_MODULE`
- `-DBUILD_COMMON_CUDA_ARCHS=ON`
- `-DBUILD_COMMON_ISPC_ISAS=ON`
- `-DBUILD_TENSORFLOW_OPS=$BUILD_TENSORFLOW_OPS`
- `-DBUILD_PYTORCH_OPS=$BUILD_PYTORCH_OPS`
- `-DCMAKE_INSTALL_PREFIX=$OPEN3D_INSTALL_DIR`
- `-DBUILD_UNIT_TESTS=ON`
- `-DBUILD_BENCHMARKS=ON`

**Sources:** [util/ci_utils.sh:101-137]()

---

### Python Wheel Building

**Function: `build_pip_package()` ([util/ci_utils.sh:139-234]())**

This function builds both CPU-only and full (CUDA-enabled) Python wheels.

**Build Stages:**

| Stage | Configuration | Output |
|-------|---------------|--------|
| 1. CPU Build | `BUILD_CUDA_MODULE=OFF` | `open3d-*-cp3XX-*.whl` (CPU-only) |
| 2. CUDA Build | `BUILD_CUDA_MODULE=ON` | `open3d-*-cp3XX-*.whl` (full) |

**Additional Options:**
- `BUILD_AZURE_KINECT`: ON/OFF
- `BUILD_JUPYTER_EXTENSION`: ON/OFF
- `BUILD_WEBRTC`: ON/OFF (required for Jupyter)
- `BUNDLE_OPEN3D_ML`: ON/OFF

**Build Commands ([util/ci_utils.sh:204-231]()):**
```bash
# CPU wheel
cmake -DBUILD_CUDA_MODULE=OFF "${cmakeOptions[@]}" ..
make -j$NPROC pip-package
mv lib/python_package/pip_package/open3d*.whl .

# CUDA wheel (if enabled)
cmake -DBUILD_CUDA_MODULE=ON -DBUILD_COMMON_CUDA_ARCHS=ON "${cmakeOptions[@]}" ..
make -j$NPROC pip-package
```

**Sources:** [util/ci_utils.sh:139-234]()

---

### Testing Infrastructure

**C++ Unit Tests:**

Function: `run_cpp_unit_tests()` ([util/ci_utils.sh:302-308]())

```bash
./bin/tests --gtest_shuffle --gtest_filter=-*Reduce*Sum*
```

**Python Unit Tests:**

Function: `run_python_tests()` ([util/ci_utils.sh:286-299]())

```bash
python -m pytest python/test/ [--ignore python/test/ml_ops/]
```

**Wheel Testing:**

Function: `test_wheel()` ([util/ci_utils.sh:238-283]())

```mermaid
graph TB
    CREATE_VENV["Create virtual environment"]
    INSTALL_WHEEL["pip install wheel_path"]
    IMPORT_TEST["Test import open3d"]
    CUDA_TEST["Test CUDA availability"]
    TORCH_TEST["Test PyTorch ops<br/>(if available)"]
    TF_TEST["Test TensorFlow ops<br/>(if available)"]
    INTEROP_TEST["Test TF/Torch interop"]

    CREATE_VENV --> INSTALL_WHEEL --> IMPORT_TEST --> CUDA_TEST
    CUDA_TEST --> TORCH_TEST & TF_TEST --> INTEROP_TEST
```

**Sources:** [util/ci_utils.sh:238-308](), [docker/docker_test.sh:101-206]()

---

## Artifact Management

### Artifact Types

| Artifact Type | Filename Pattern | Generated By |
|---------------|------------------|--------------|
| Python Wheels | `open3d-*.whl`, `open3d_cpu-*.whl` | pip-package target |
| C++ Devel Package | `open3d-devel-*.tar.xz` | package target |
| Windows Devel Package | `open3d-devel-*.zip` | package target |
| Viewer App (Linux) | `open3d-viewer-*-Linux.deb` | package-Open3DViewer-deb |
| Viewer App (Windows) | `open3d-*-app-windows-amd64.zip` | Open3DViewer target |
| Viewer App (macOS) | `open3d-*-app-macosx-*.zip` | Open3DViewer target |
| Documentation | `open3d-*-docs.tar.gz` | Documentation workflow |

**Sources:** [.github/workflows/ubuntu.yml:65-89](), [.github/workflows/windows.yml:167-211](), [.github/workflows/macos.yml:96-117]()

---

### GitHub Artifacts Upload

All workflows use `actions/upload-artifact@v4` to store build artifacts.

**Example from windows.yml ([.github/workflows/windows.yml:167-173]()):**
```yaml
- name: Upload Package
  uses: actions/upload-artifact@v4
  with:
    name: ${{ env.DEVEL_PKG_NAME }}
    path: ${{ env.BUILD_DIR }}/package/${{ env.DEVEL_PKG_NAME }}
    if-no-files-found: error
```

**Sources:** [.github/workflows/windows.yml:167-173](), [.github/workflows/ubuntu-wheel.yml:90-97]()

---

### main-devel Release

When builds are triggered from the `main` branch, artifacts are automatically uploaded to the `main-devel` GitHub release using the GitHub CLI.

**Upload Pattern:**

```yaml
- name: Update devel release
  if: ${{ github.ref == 'refs/heads/main' }}
  env:
    GH_TOKEN: ${{ github.token }}
  run: |
    gh release upload main-devel <artifact-path> --clobber
    gh release view main-devel
```

**Artifacts Published to main-devel:**
- All Python wheels (CUDA, CPU-only, SYCL)
- C++ development packages (Linux, Windows, macOS)
- Viewer applications (all platforms)
- Documentation archives

**Sources:** [.github/workflows/windows.yml:175-181](), [.github/workflows/ubuntu.yml:79-89](), [.github/workflows/ubuntu-wheel.yml:98-105]()

---

### ccache Cloud Storage

To speed up subsequent builds, ccache archives are stored in Google Cloud Storage (GCS).

**Upload Process:**

```mermaid
graph LR
    BUILD["Docker build completes"]
    COMPRESS["Compress ccache<br/>tar -caf ccache.tar.xz"]
    EXTRACT["Extract from container<br/>docker run -v"]
    UPLOAD["Upload to GCS<br/>gsutil cp"]

    BUILD --> COMPRESS --> EXTRACT --> UPLOAD
```

**GCS Bucket:** `gs://open3d-ci-cache/`

**ccache Names:**
- `open3d-ubuntu-2204-cuda-ci-ccache.tar.xz`
- `open3d-ci-2-jammy.tar.xz`
- `open3d-ci-3-ml-shared-jammy.tar.xz`
- `open3d-ci-sycl.tar.gz`

**Sources:** [docker/Dockerfile.ci:220-229](), [.github/workflows/ubuntu-wheel.yml:118-122](), [.github/workflows/ubuntu-cuda.yml:176-182]()

---

## Build Matrix Strategies

### Python Version Matrix

Most workflows that build Python wheels use a matrix strategy to build for multiple Python versions.

**Matrix Configuration Example ([.github/workflows/ubuntu-wheel.yml:35-47]()):**

```yaml
matrix:
  python_version: ['3.10', '3.11', '3.12', '3.13', '3.14']
  is_main:
    - ${{ github.ref == 'refs/heads/main' }}
  exclude:
    - is_main: false
      python_version: '3.10'
    - is_main: false
      python_version: '3.11'
    # ... etc
```

This matrix builds all Python versions on `main`, but only Python 3.14 on PRs (for faster feedback).

**Sources:** [.github/workflows/ubuntu-wheel.yml:28-47](), [.github/workflows/windows.yml:261-274](), [.github/workflows/macos.yml:127-140]()

---

### Configuration Matrix

The Windows workflow uses a comprehensive matrix to test multiple build configurations.

**Windows Matrix ([.github/workflows/windows.yml:44-53]()):**

```yaml
matrix:
  BUILD_SHARED_LIBS: [ON, OFF]
  STATIC_RUNTIME: [ON, OFF]
  BUILD_CUDA_MODULE: [ON, OFF]
  CONFIG: [Release, Debug]
  exclude:
    - BUILD_SHARED_LIBS: ON
      STATIC_RUNTIME: ON
    - BUILD_CUDA_MODULE: ON
      CONFIG: Debug
```

This generates combinations like:
- Shared libs + Dynamic runtime + Release
- Static libs + Static runtime + Release
- Static libs + Dynamic runtime + Debug
- etc.

**Sources:** [.github/workflows/windows.yml:42-53]()

---

## Style Checking Workflow

The `style.yml` workflow enforces code formatting standards.

**Workflow File:** [.github/workflows/style.yml]()

**Style Tools:**
- Python: yapf (via `python/requirements_style.txt`)
- C++/CUDA: clang-format
- Jupyter notebooks: nbformat

**Behavior:**

| Event Type | Action |
|------------|--------|
| Pull Request | Automatically apply formatting and commit |
| Push to main | Check formatting (fail if incorrect) |

**Script:** [util/check_style.py]()

**Auto-commit Process ([.github/workflows/style.yml:42-53]()):**

```bash
python util/check_style.py --apply
git add -u
if ! git diff --staged --quiet; then
  git commit -m "Apply automatic code formatting"
  git push
fi
```

**Sources:** [.github/workflows/style.yml:1-64]()

---

## Special Workflows

### Documentation Building

**Workflow:** [.github/workflows/documentation.yml]()

The documentation workflow builds the complete Open3D documentation including C++ API docs (Doxygen) and Python API docs (Sphinx).

**Build Process:**

```mermaid
graph TB
    BASE["ubuntu:22.04 base"]
    DOCKER_BUILD["docker build<br/>-f docker/Dockerfile.docs"]
    
    subgraph "Documentation Dockerfile Steps"
        INSTALL_DEPS["Install dependencies<br/>(util/install_deps_ubuntu.sh)"]
        INSTALL_PY_DEPS["Install Python deps<br/>(requirements.txt, requirements_jupyter_build.txt)"]
        BUILD_HEADLESS["Build with ENABLE_HEADLESS_RENDERING=ON<br/>(for Jupyter notebooks)"]
        EXEC_NOTEBOOKS["Execute Jupyter notebooks<br/>(docs/make_docs.py --execute_notebooks)"]
        BUILD_GUI["Build with BUILD_GUI=ON<br/>(for visualization docs)"]
        GEN_DOCS["Generate documentation<br/>(Sphinx + Doxygen)"]
    end

    ARTIFACTS["open3d-${GITHUB_SHA}-docs.tar.gz"]

    BASE --> DOCKER_BUILD --> INSTALL_DEPS --> INSTALL_PY_DEPS
    INSTALL_PY_DEPS --> BUILD_HEADLESS --> EXEC_NOTEBOOKS
    EXEC_NOTEBOOKS --> BUILD_GUI --> GEN_DOCS --> ARTIFACTS
```

**Documentation Commands ([util/ci_utils.sh:378-442]()):**
```bash
# First build: headless for Jupyter
cmake -DENABLE_HEADLESS_RENDERING=ON -DBUILD_GUI=OFF -DBUILD_WEBRTC=OFF ...
python make_docs.py --execute_notebooks=always --py_api_rst=never

# Second build: GUI for visualization docs
cmake -DENABLE_HEADLESS_RENDERING=OFF -DBUILD_GUI=ON -DBUILD_WEBRTC=ON ...
python make_docs.py --py_api_rst=always --execute_notebooks=never --sphinx --doxygen
```

**Sources:** [.github/workflows/documentation.yml:1-67](), [util/ci_utils.sh:378-442]()

---

### CUDA CI on GCE

The `ubuntu-cuda.yml` workflow runs on Google Compute Engine instances with GPU support.

**Workflow File:** [.github/workflows/ubuntu-cuda.yml]()

**Process:**

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant GCE as Google Compute Engine
    participant Docker as Docker Container
    participant GCS as GCS Bucket

    GHA->>GHA: Package source code<br/>(tar -czvf Open3D.tar.gz)
    GHA->>GCE: Create VM instance<br/>(gcloud compute instances create)
    Note over GCE: n1-standard-8<br/>2x nvidia-tesla-t4<br/>128GB SSD
    GHA->>GCE: Copy source code<br/>(gcloud compute scp)
    GHA->>GCE: Build Docker image<br/>(docker_build.sh)
    GCE->>Docker: docker build
    Docker->>Docker: Build Open3D with CUDA
    Docker->>Docker: Run tests with GPU
    Docker-->>GCE: Packages and ccache
    GCE->>GHA: Copy packages<br/>(gcloud compute scp)
    GCE->>GCS: Upload ccache<br/>(gsutil cp)
    GHA->>GCE: Delete VM instance
```

**Retry Logic for VM Creation ([.github/workflows/ubuntu-cuda.yml:89-128]()):**

The workflow tries to create a VM in multiple zones sequentially until successful:
- us-west1-a, us-west1-b
- us-central1-a, us-central1-b, us-central1-f
- us-east1-c, us-east1-d, us-east4-b
- southamerica-east1-c
- europe-west2-b, europe-west3-b, europe-west4-b, europe-west4-c, europe-west2-a
- asia-southeast1-b, asia-southeast1-c
- australia-southeast1-a

**Sources:** [.github/workflows/ubuntu-cuda.yml:46-190]()

---

### WebRTC Building

The `webrtc.yml` workflow builds WebRTC libraries from source for GUI support.

**Workflow File:** [.github/workflows/webrtc.yml]()

**Build Platforms:**
- Ubuntu 22.04
- macOS 13
- Windows 2022

**Build Steps:**

```mermaid
graph TB
    DEPS["Install dependencies<br/>(Ubuntu only)"]
    DEPOT["Clone depot_tools<br/>(specific commit)"]
    FETCH["fetch webrtc"]
    CHECKOUT["Checkout specific commit"]
    SYNC["gclient sync"]
    PATCH["Apply CMake patches<br/>(CMakeLists.txt, webrtc_common.cmake)"]
    BUILD_REL["Build Release"]
    BUILD_DBG["Build Debug<br/>(Windows only)"]
    PACKAGE["Package webrtc_*.tar.gz"]

    DEPS --> DEPOT --> FETCH --> CHECKOUT --> SYNC --> PATCH
    PATCH --> BUILD_REL --> PACKAGE
    PATCH --> BUILD_DBG --> PACKAGE
```

**Default Commits:**
- WebRTC: `60e674842ebae283cc6b2627f4b6f2f8186f3317`
- Depot Tools: `e1a98941d3ab10549be6d82d0686bb0fb91ec903`

**Sources:** [.github/workflows/webrtc.yml:1-176](), [3rdparty/webrtc/webrtc_build.sh]()

---

## Concurrency Control

All workflows use GitHub Actions concurrency groups to prevent multiple runs of the same workflow on the same PR or branch.

**Concurrency Configuration:**

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}
  cancel-in-progress: true
```

This ensures:
- Each PR has at most one active workflow run
- New pushes to a PR cancel previous runs
- `main` branch builds run independently

**Sources:** [.github/workflows/windows.yml:25-27](), [.github/workflows/ubuntu.yml:17-19]()

---

## Environment Variables and Secrets

### Common Environment Variables

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `DEVELOPER_BUILD` | Enable developer mode with commit hash | ON/OFF |
| `BUILD_CUDA_MODULE` | Enable CUDA support | ON/OFF |
| `BUILD_PYTORCH_OPS` | Build PyTorch operators | ON/OFF |
| `BUILD_TENSORFLOW_OPS` | Build TensorFlow operators | ON/OFF |
| `NPROC` | Number of parallel build jobs | 4-6 |
| `OPEN3D_ML_ROOT` | Path to Open3D-ML repository | /root/Open3D-ML |
| `CCACHE_TAR_NAME` | ccache archive name | open3d-ubuntu-2204-cuda-ci-ccache |

**Sources:** [util/ci_utils.sh:6-25](), [docker/Dockerfile.ci:43-54]()

---

### GitHub Secrets

| Secret | Usage |
|--------|-------|
| `GCE_PROJECT` | Google Cloud project ID for GPU CI |
| `GCE_SA_KEY_GPU_CI` | Service account key for GCE |
| `GCE_GPU_CI_SA` | Service account email |

**Sources:** [.github/workflows/ubuntu-cuda.yml:80-84]()

---

## Conditional Build Features

### ML Framework Support

PyTorch and TensorFlow operators are conditionally built based on:

**Python Version Compatibility:**
- PyTorch 2.7: Python 3.10-3.13
- PyTorch 2.9+: Python 3.14
- TensorFlow 2.19: Python 3.9-3.12

**Configuration Logic ([.github/workflows/macos.yml:143-146]()):**

```yaml
env:
  BUILD_TENSORFLOW_OPS: ${{ ( matrix.python_version >= '3.13' || matrix.os == 'macos-13' ) && 'OFF' || 'ON' }}
  BUILD_PYTORCH_OPS: ${{ ( matrix.python_version >= '3.14' || matrix.os == 'macos-13' ) && 'OFF' || 'ON' }}
```

**Sources:** [.github/workflows/windows.yml:276-277](), [.github/workflows/macos.yml:143-146](), [.github/workflows/ubuntu-wheel.yml:53]()

---

### Platform-Specific Features

**WebRTC Support:**

Only built on Windows (static + static runtime) and certain configurations:

```yaml
env:
  BUILD_WEBRTC: ${{ ( matrix.BUILD_SHARED_LIBS == 'OFF' && matrix.STATIC_RUNTIME == 'ON' ) && 'ON' || 'OFF' }}
```

**Azure Kinect:**

Built on Windows and Ubuntu CUDA wheels, but not on all platforms.

**ISPC Module:**

Disabled on ARM64 platforms ([CMakeLists.txt:50-54]()):

```cmake
if(NOT LINUX_AARCH64 AND NOT APPLE_AARCH64)
    option(BUILD_ISPC_MODULE "Build the ISPC module" ON)
else()
    option(BUILD_ISPC_MODULE "Build the ISPC module" OFF)
endif()
```

**Sources:** [.github/workflows/windows.yml:55](), [CMakeLists.txt:50-54]()

---

## Performance Optimizations

### ccache Integration

ccache significantly speeds up rebuilds by caching compilation results.

**Setup ([docker/Dockerfile.ci:118-135]()):**
```bash
ccache -M 4G  # Set size limit
gsutil cp gs://open3d-ci-cache/${CCACHE_TAR_NAME}.tar.xz .
tar -xf ${CCACHE_TAR_NAME}.tar.xz
```

**Save ([docker/Dockerfile.ci:220-225]()):**
```bash
ccache -s  # Show statistics
tar -caf /${CCACHE_TAR_NAME}.tar.xz ccache
```

**Sources:** [docker/Dockerfile.ci:118-135](), [docker/Dockerfile.ci:220-229]()

---

### Build Space Optimization

**Ubuntu GitHub Actions:**

Function: `maximize_ubuntu_github_actions_build_space()` ([util/ci_utils.sh:444-454]())

```bash
sudo rm -rf /usr/share/dotnet           # ~17GB
sudo rm -rf /usr/local/lib/android      # ~11GB
sudo rm -rf /opt/ghc                    # ~2.7GB
sudo rm -rf /opt/hostedtoolcache/CodeQL # ~5.4GB
sudo docker image prune --all --force   # ~4.5GB
```

This frees ~53GB on Ubuntu runners.

**Sources:** [util/ci_utils.sh:444-454](), [.github/workflows/ubuntu.yml:39-42]()

---

### Parallel Builds

Build parallelism is controlled by the `NPROC` environment variable:

```bash
NPROC=${NPROC:-$(getconf _NPROCESSORS_ONLN)}
NPROC=$((NPROC + 2))  # Add 2 extra jobs
make -j$NPROC
```

**Platform Defaults:**
- Windows: 6 cores
- macOS: 4 cores
- Ubuntu Docker: `$(nproc) + 2`

**Sources:** [util/ci_utils.sh:13-14](), [.github/workflows/windows.yml:34]()

---

# Page: Docker Integration

# Docker Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/ubuntu-cuda.yml](.github/workflows/ubuntu-cuda.yml)
- [.github/workflows/ubuntu-openblas.yml](.github/workflows/ubuntu-openblas.yml)
- [.github/workflows/ubuntu-sycl.yml](.github/workflows/ubuntu-sycl.yml)
- [.github/workflows/ubuntu-wheel.yml](.github/workflows/ubuntu-wheel.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/vtk_packages.yml](.github/workflows/vtk_packages.yml)
- [.github/workflows/webrtc.yml](.github/workflows/webrtc.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [3rdparty/find_dependencies.cmake](3rdparty/find_dependencies.cmake)
- [CMakeLists.txt](CMakeLists.txt)
- [cpp/pybind/CMakeLists.txt](cpp/pybind/CMakeLists.txt)
- [docker/Dockerfile.ci](docker/Dockerfile.ci)
- [docker/Dockerfile.wheel](docker/Dockerfile.wheel)
- [docker/docker_build.sh](docker/docker_build.sh)
- [docker/docker_test.sh](docker/docker_test.sh)
- [docs/_static/docker/Dockerfile](docs/_static/docker/Dockerfile)
- [util/ci_utils.sh](util/ci_utils.sh)

</details>



This page documents the Docker integration in Open3D, which provides containerized environments for building, testing, and running Open3D in various configurations. For information about the general build system, see [Build System & CI/CD](#2) and for CI/CD workflows specifically, see [CI/CD Workflows](#2.2).

## Overview

Open3D's Docker integration serves several key purposes:

1. **Development environments**: Provides consistent environments for developing Open3D
2. **CI/CD pipelines**: Enables automated testing across various configurations
3. **Artifact building**: Streamlines creation of Python wheels and C++ packages
4. **Cross-platform support**: Facilitates building for different architectures (x86_64, ARM64)
5. **Headless rendering**: Supports rendering without a display for server environments

Sources: [docker/docker_build.sh:1-70](), [docker/docker_test.sh:1-20](), [.github/workflows/ubuntu.yml:1-20]()

## Docker Configuration Architecture

The Docker integration consists of several key components that work together to provide a flexible and extensible containerization system.

**Docker Configuration Architecture**
```mermaid
graph TD
    subgraph "Entry Points"
        docker_build["docker_build.sh"]
        docker_test["docker_test.sh"]
    end
    
    subgraph "Dockerfiles"
        dockerfile_ci["Dockerfile.ci"]
        dockerfile_wheel["Dockerfile.wheel"]
        dockerfile_openblas["Dockerfile.openblas"]
        dockerfile_docs["Dockerfile.docs"]
    end
    
    subgraph "Build Types"
        openblas["OpenBLAS Builds<br>(AMD64/ARM64)"]
        cpu["CPU Builds<br>(static/shared)"]
        ml["ML Builds<br>(PyTorch/TensorFlow)"]
        cuda["CUDA Builds"]
        sycl["SYCL Builds<br>(oneAPI)"]
        docs["Documentation"]
    end
    
    docker_build --> dockerfile_ci
    docker_build --> dockerfile_wheel
    docker_build --> dockerfile_openblas
    
    dockerfile_ci --> cpu
    dockerfile_ci --> ml
    dockerfile_ci --> cuda
    dockerfile_ci --> sycl
    
    dockerfile_wheel --> cuda
    
    dockerfile_openblas --> openblas
    
    dockerfile_docs --> docs
```

Sources: [docker/docker_build.sh:1-232](), [docker/docker_test.sh:1-96](), [docker/Dockerfile.ci:1-232](), [docker/Dockerfile.wheel:1-130](), [docs/_static/docker/Dockerfile:1-65](), [.github/workflows/documentation.yml:39-47]()

## Build Script

The `docker_build.sh` script is the main entry point for building Docker images with different configurations. It provides a unified interface for building various types of Docker images for different purposes.

**Docker Build Process**
```mermaid
sequenceDiagram
    participant User
    participant docker_build as "docker_build.sh"
    participant Docker as "Docker Engine"
    
    User->>docker_build: "./docker_build.sh <config>"
    Note over docker_build: Parse configuration
    docker_build->>docker_build: Set environment variables
    docker_build->>docker_build: Select build function
    
    alt OpenBLAS Configuration
        docker_build->>Docker: "docker build -f Dockerfile.openblas ..."
    else CI Configuration
        docker_build->>Docker: "docker build -f Dockerfile.ci ..."
    else CUDA Wheel Configuration
        docker_build->>Docker: "docker build -f Dockerfile.wheel ..."
    end
    
    Docker-->>docker_build: Image built successfully
    docker_build->>docker_build: Copy artifacts from container
    docker_build-->>User: Artifacts available locally
```

The script accepts various configuration arguments that determine which type of Docker image to build:

| Configuration Type | Examples | Purpose |
|-------------------|----------|---------|
| OpenBLAS | `openblas-amd64-py310-dev`, `openblas-arm64-py312` | Build wheels with OpenBLAS for x86_64 or ARM64 |
| CPU | `cpu-static`, `cpu-shared-ml` | CI/Development for CPU-only builds |
| SYCL | `sycl-shared`, `sycl-static` | Intel oneAPI SYCL GPU acceleration |
| CUDA CI | `2-jammy`, `3-ml-shared-jammy`, `5-ml-noble` | CUDA-enabled CI environments |
| CUDA Wheel | `cuda_wheel_py310_dev`, `cuda_wheel_py312` | Build CUDA-enabled Python wheels |

Sources: [docker/docker_build.sh:94-166](), [docker/docker_build.sh:167-215](), [docker/docker_build.sh:216-313](), [docker/docker_build.sh:14-70]()

## Test Script

The `docker_test.sh` script complements the build script by providing a way to test the Docker images created by `docker_build.sh`. It ensures that the built images function correctly before they are used for development or CI/CD.

**Docker Test Process**
```mermaid
sequenceDiagram
    participant User
    participant docker_test as "docker_test.sh"
    participant Docker as "Docker Engine"
    participant Container as "Open3D Container"
    
    User->>docker_test: "./docker_test.sh <config>"
    Note over docker_test: Parse configuration
    docker_test->>docker_test: Set environment variables
    
    docker_test->>Docker: "docker run open3d-ci:<config>"
    Docker->>Container: Create and start container
    
    Container->>Container: Run test scripts
    alt OpenBLAS Tests
        Container->>Container: Import Open3D and run tests
    else CI Configuration Tests
        Container->>Container: Build Open3D and run unit tests
    end
    
    Container-->>Docker: Test results
    Docker-->>docker_test: Container exit code
    docker_test-->>User: Test status
```

The test script supports the same configuration options as the build script, ensuring that each build configuration can be properly tested. It runs various tests depending on the configuration, including:

- C++ unit tests with GTest
- Python unit tests with pytest
- Import tests for Python modules
- Linking tests for C++ applications
- GPU functionality tests when applicable

Sources: [docker/docker_test.sh:97-129](), [docker/docker_test.sh:130-250](), [docker/docker_test.sh:14-53]()

## CI/CD Integration

Docker is a cornerstone of Open3D's CI/CD pipelines, with multiple GitHub Actions workflows utilizing Docker to build and test Open3D in various configurations.

**CI/CD Docker Integration**
```mermaid
graph TD
    subgraph "GitHub Actions Workflows"
        ubuntu["ubuntu.yml"]
        ubuntu_cuda["ubuntu-cuda.yml"]
        ubuntu_wheel["ubuntu-wheel.yml"]
        ubuntu_openblas["ubuntu-openblas.yml"]
        ubuntu_sycl["ubuntu-sycl.yml"]
        docs["documentation.yml"]
    end
    
    subgraph "Docker Scripts"
        docker_build["docker_build.sh"]
        docker_test["docker_test.sh"]
    end
    
    subgraph "Execution Environments"
        github_runner["GitHub Runner"]
        gcp_vm["Google Cloud VM<br>(for GPU/ARM64)"]
    end
    
    subgraph "Artifacts"
        packages["C++ Packages<br>(.tar.xz, .deb)"]
        wheels["Python Wheels<br>(.whl)"]
        test_results["Test Results"]
        docs_output["Documentation<br>(.tar.gz)"]
    end
    
    ubuntu --> docker_build
    ubuntu --> docker_test
    ubuntu_cuda --> docker_build
    ubuntu_cuda --> docker_test
    ubuntu_wheel --> docker_build
    ubuntu_openblas --> docker_build
    ubuntu_openblas --> docker_test
    ubuntu_sycl --> docker_build
    ubuntu_sycl --> docker_test
    docs --> docker_build
    
    ubuntu --> github_runner
    ubuntu_wheel --> github_runner
    ubuntu_sycl --> github_runner
    docs --> github_runner
    
    ubuntu_cuda --> gcp_vm
    ubuntu_openblas --> gcp_vm
    
    docker_build --> packages
    docker_build --> wheels
    docker_test --> test_results
    docker_build --> docs_output
```

The CI/CD workflows use Docker to ensure consistent build environments and to handle complex dependencies. Each workflow is designed for a specific purpose:

- `ubuntu.yml`: Basic CPU builds and tests
- `ubuntu-cuda.yml`: CUDA-enabled builds and tests on Google Cloud VMs with GPUs
- `ubuntu-wheel.yml`: Builds Python wheels with CUDA support
- `ubuntu-openblas.yml`: Builds for different architectures (x86_64, ARM64)
- `ubuntu-sycl.yml`: Intel oneAPI SYCL builds for Intel GPUs
- `documentation.yml`: Builds documentation in a headless environment

Sources: [.github/workflows/ubuntu.yml:38-89](), [.github/workflows/ubuntu-cuda.yml:46-191](), [.github/workflows/ubuntu-wheel.yml:60-116](), [.github/workflows/ubuntu-openblas.yml:32-93](), [.github/workflows/ubuntu-sycl.yml:41-92](), [.github/workflows/documentation.yml:39-66]()

## Build Configurations

Here's a detailed breakdown of the main Docker build configurations available:

### CPU Builds

These builds are primarily used for CI/CD testing and development environments without GPU acceleration.

| Configuration | Description | Use Case |
|---------------|-------------|----------|
| `cpu-static` | Static libraries with CPU support | CI testing, development |
| `cpu-static-release` | Release mode with static libraries | Release testing |
| `cpu-shared-ml` | ML support with shared libraries | ML development and testing |
| `cpu-shared-ml-release` | Release mode ML with shared libraries | Release ML testing |

Sources: [docker/docker_build.sh:46-50](), [.github/workflows/ubuntu.yml:43-53]()

### CUDA Builds

CUDA builds enable GPU acceleration using NVIDIA GPUs. They are used for CI/CD testing, development, and building Python wheels with CUDA support.

| Configuration | Description | Use Case |
|---------------|-------------|----------|
| `2-jammy` | CUDA development environment on Ubuntu 22.04 | CI testing, development |
| `3-ml-shared-jammy` | ML with CUDA, shared libraries on Ubuntu 22.04 | ML development and testing |
| `5-ml-noble` | ML with CUDA on Ubuntu 24.04 (Noble) | CI testing, development |
| `cuda_wheel_py310_dev` to `cuda_wheel_py313_dev` | CUDA wheels for Python 3.10-3.13 (dev) | Building Python wheels |
| `cuda_wheel_py310` to `cuda_wheel_py313` | CUDA wheels for Python 3.10-3.13 (release) | Building Python wheels |

Sources: [docker/docker_build.sh:56-69](), [.github/workflows/ubuntu-cuda.yml:56-58](), [.github/workflows/ubuntu-wheel.yml:62-80]()

### OpenBLAS Builds

OpenBLAS builds are used to create Python wheels for different architectures, with optimized BLAS operations.

| Configuration | Description | Use Case |
|---------------|-------------|----------|
| `openblas-amd64-py310-dev` to `openblas-amd64-py313-dev` | OpenBLAS for x86_64, Python 3.10-3.13 (dev) | Building Python wheels |
| `openblas-amd64-py310` to `openblas-amd64-py313` | OpenBLAS for x86_64, Python 3.10-3.13 (release) | Building Python wheels |
| `openblas-arm64-py310-dev` to `openblas-arm64-py313-dev` | OpenBLAS for ARM64, Python 3.10-3.13 (dev) | Building Python wheels |
| `openblas-arm64-py310` to `openblas-arm64-py313` | OpenBLAS for ARM64, Python 3.10-3.13 (release) | Building Python wheels |

Sources: [docker/docker_build.sh:26-45](), [.github/workflows/ubuntu-openblas.yml:32-35](), [.github/workflows/ubuntu-openblas.yml:44-45]()

### SYCL Builds

SYCL builds enable GPU acceleration using Intel GPUs through the oneAPI toolkit.

| Configuration | Description | Use Case |
|---------------|-------------|----------|
| `sycl-shared` | SYCL with shared libraries | Intel GPU development and testing |
| `sycl-static` | SYCL with static libraries | Intel GPU development and testing |

Sources: [docker/docker_build.sh:52-53](), [.github/workflows/ubuntu-sycl.yml:43-46]()

## Python Package Integration

The Docker integration plays a crucial role in building Python packages, especially for platforms with complex dependencies like CUDA and for cross-platform support (ARM64).

**Python Package Build Process**
```mermaid
graph TD
    subgraph "Docker Environment"
        docker_build["docker_build.sh"]
        dockerfile["Dockerfile.wheel or<br>Dockerfile.openblas"]
        container["Docker Container"]
    end
    
    subgraph "Build Process"
        cmake["CMake Configure"]
        python_package["python-package Target"]
        pip_package["pip-package Target"]
    end
    
    subgraph "Output"
        wheel["Python Wheel (.whl)"]
        cpu_wheel["CPU-only Wheel<br>(open3d-cpu-*.whl)"]
    end
    
    docker_build --> dockerfile
    dockerfile --> container
    
    container --> cmake
    cmake --> python_package
    python_package --> pip_package
    pip_package --> wheel
    pip_package --> cpu_wheel
    
    wheel --> host["Host Filesystem"]
    cpu_wheel --> host
```

The Python package build process includes several important steps:

1. The Docker container sets up the build environment with all necessary dependencies
2. CMake configures the build with appropriate options (CUDA, OpenBLAS, etc.)
3. The `python-package` CMake target creates the Python package structure
4. The `pip-package` CMake target builds the wheel file
5. For CUDA builds, both a full-featured wheel and a CPU-only wheel are created
6. The wheel files are copied from the container to the host

The build process is controlled by several CMake options that determine which features are included in the wheel:

- `BUILD_CUDA_MODULE`: Enables CUDA support
- `BUILD_PYTORCH_OPS`: Includes PyTorch operators
- `BUILD_TENSORFLOW_OPS`: Includes TensorFlow operators
- `BUILD_SYCL_MODULE`: Enables Intel oneAPI SYCL support
- `BUNDLE_OPEN3D_ML`: Includes Open3D-ML in the wheel

Sources: [cpp/pybind/CMakeLists.txt:131-247](), [python/setup.py:57-167](), [cpp/pybind/CMakeLists.txt:248-277](), [docker/Dockerfile.wheel:125-130]()

## Headless Rendering

Docker containers can be configured for headless rendering, which is essential for running Open3D in environments without a display, such as CI/CD servers or cloud environments.

**Headless Rendering Configuration**
```mermaid
graph TD
    subgraph "CMake Configuration"
        enable_headless["ENABLE_HEADLESS_RENDERING=ON"]
        build_gui["BUILD_GUI=OFF"]
        glew["USE_SYSTEM_GLEW=OFF"]
        glfw["USE_SYSTEM_GLFW=OFF"]
    end
    
    subgraph "Rendering Backend"
        osmesa["OSMesa"]
        filament["Filament"]
        glew_custom["Custom GLEW Build"]
        glfw_custom["Custom GLFW Build"]
    end
    
    subgraph "Applications"
        headless_vis["Headless Visualization"]
        docs_build["Documentation Building"]
        ci_tests["CI Tests"]
    end
    
    enable_headless --> build_gui
    enable_headless --> glew
    enable_headless --> glfw
    
    enable_headless --> osmesa
    build_gui --> filament
    glew --> glew_custom
    glfw --> glfw_custom
    
    osmesa --> headless_vis
    filament --> headless_vis
    
    headless_vis --> docs_build
    headless_vis --> ci_tests
```

This is controlled through the `ENABLE_HEADLESS_RENDERING` CMake option, which is passed to the Docker container during the build process. When enabled, Open3D uses OSMesa for off-screen rendering instead of requiring a physical GPU or display.

The headless rendering configuration has several important implications:

1. It automatically disables the GUI (`BUILD_GUI=OFF`) since GUI requires a display
2. It forces the use of custom GLEW and GLFW builds that support headless operation
3. It's particularly useful for documentation building, which requires rendering examples
4. It allows CI/CD pipelines to run visualization tests without a physical display

Sources: [CMakeLists.txt:59-60](), [CMakeLists.txt:218-230](), [.github/workflows/documentation.yml:39-47](), [docker/Dockerfile.ci:397-403]()

## Using Docker for Development

To use Docker for Open3D development:

1. Clone the Open3D repository
2. Choose an appropriate configuration (e.g., `cpu-static`, `cuda_wheel_py310_dev`)
3. Build the Docker image using `./docker/docker_build.sh <configuration>`
4. Run the Docker container and mount your local Open3D directory for development

For example, to build a Docker image for CPU development with static libraries:

```bash
git clone https://github.com/isl-org/Open3D.git
cd Open3D
./docker/docker_build.sh cpu-static
docker run -it --rm -v $(pwd):/root/Open3D open3d-ci:cpu-static
```

For CUDA development, you'll need to pass the `--gpus all` flag to Docker:

```bash
./docker/docker_build.sh 2-jammy
docker run -it --rm --gpus all -v $(pwd):/root/Open3D open3d-ci:2-jammy
```

For SYCL development with Intel GPUs, you'll need to pass the `--device=/dev/dri` flag:

```bash
./docker/docker_build.sh sycl-shared
docker run -it --rm --device=/dev/dri -v $(pwd):/root/Open3D open3d-ci:sycl-shared
```

Sources: [docker/docker_test.sh:97-129](), [docker/docker_test.sh:313-338](), [util/ci_utils.sh:101-137]()

## Environment Variables and Build Options

The Docker integration respects several environment variables and build options that control the build process:

| Variable | Description | Default |
|----------|-------------|---------|
| `DEVELOPER_BUILD` | Whether to build in developer mode | `ON` |
| `BUILD_SHARED_LIBS` | Whether to build shared libraries | Depends on configuration |
| `BUILD_CUDA_MODULE` | Whether to build CUDA support | Depends on configuration |
| `BUILD_TENSORFLOW_OPS` | Whether to build TensorFlow ops | Depends on configuration |
| `BUILD_PYTORCH_OPS` | Whether to build PyTorch ops | Depends on configuration |
| `BUILD_SYCL_MODULE` | Whether to build SYCL support | Depends on configuration |
| `GLIBCXX_USE_CXX11_ABI` | Whether to use the C++11 ABI | `ON` for most builds |
| `BUILD_WEBRTC` | Whether to build WebRTC support | Depends on configuration |
| `BUILD_JUPYTER_EXTENSION` | Whether to build Jupyter extension | Depends on configuration |
| `NPROC` | Number of processes to use for building | Number of CPU cores + 2 |

These variables can be customized when running the Docker build script or through GitHub Actions workflow inputs. For GitHub Actions workflows, many of these options can be set directly in the workflow dispatch inputs.

**Build Options Flow**
```mermaid
graph TD
    subgraph "Input Sources"
        workflow_inputs["GitHub Actions<br>Workflow Inputs"]
        command_line["Command Line<br>Arguments"]
        env_vars["Environment<br>Variables"]
    end
    
    subgraph "Docker Build System"
        docker_build["docker_build.sh"]
        dockerfile["Dockerfile"]
        docker_args["Docker Build Args"]
    end
    
    subgraph "CMake Build System"
        cmake_options["CMake Options"]
        build_targets["Build Targets"]
    end
    
    workflow_inputs --> env_vars
    command_line --> docker_build
    env_vars --> docker_build
    
    docker_build --> docker_args
    docker_args --> dockerfile
    
    dockerfile --> cmake_options
    cmake_options --> build_targets
```

Sources: [util/ci_utils.sh:8-26](), [docker/docker_build.sh:9-32](), [docker/Dockerfile.ci:9-55](), [.github/workflows/ubuntu.yml:10-14](), [.github/workflows/ubuntu-cuda.yml:10-14]()

## Conclusion

The Docker integration in Open3D provides a robust and flexible system for building, testing, and running Open3D in various configurations. It enables consistent development environments, automated CI/CD pipelines, and streamlined artifact building across different platforms and architectures.

Sources: [.github/workflows/ubuntu.yml:25-103](), [docker/docker_build.sh:1-100](), [docker/docker_test.sh:1-100]()

---

# Page: Third-party Dependencies

# Third-party Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/ubuntu-cuda.yml](.github/workflows/ubuntu-cuda.yml)
- [.github/workflows/ubuntu-openblas.yml](.github/workflows/ubuntu-openblas.yml)
- [.github/workflows/ubuntu-sycl.yml](.github/workflows/ubuntu-sycl.yml)
- [.github/workflows/ubuntu-wheel.yml](.github/workflows/ubuntu-wheel.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/vtk_packages.yml](.github/workflows/vtk_packages.yml)
- [.github/workflows/webrtc.yml](.github/workflows/webrtc.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [3rdparty/README.md](3rdparty/README.md)
- [3rdparty/assimp/assimp.cmake](3rdparty/assimp/assimp.cmake)
- [3rdparty/civetweb/civetweb.cmake](3rdparty/civetweb/civetweb.cmake)
- [3rdparty/curl/curl.cmake](3rdparty/curl/curl.cmake)
- [3rdparty/find_dependencies.cmake](3rdparty/find_dependencies.cmake)
- [3rdparty/fmt/fmt.cmake](3rdparty/fmt/fmt.cmake)
- [3rdparty/googletest/googletest.cmake](3rdparty/googletest/googletest.cmake)
- [3rdparty/imgui/imgui.cmake](3rdparty/imgui/imgui.cmake)
- [3rdparty/libjpeg-turbo/libjpeg-turbo.cmake](3rdparty/libjpeg-turbo/libjpeg-turbo.cmake)
- [3rdparty/libpng/libpng.cmake](3rdparty/libpng/libpng.cmake)
- [3rdparty/librealsense/fix_mac_apple_silicon_build.patch](3rdparty/librealsense/fix_mac_apple_silicon_build.patch)
- [3rdparty/librealsense/librealsense.cmake](3rdparty/librealsense/librealsense.cmake)
- [3rdparty/librealsense/libusb-CMakeLists.txt](3rdparty/librealsense/libusb-CMakeLists.txt)
- [3rdparty/qhull/LICENSE](3rdparty/qhull/LICENSE)
- [3rdparty/qhull/qhull.cmake](3rdparty/qhull/qhull.cmake)
- [3rdparty/zeromq/zeromq_build.cmake](3rdparty/zeromq/zeromq_build.cmake)
- [3rdparty/zlib/zlib.cmake](3rdparty/zlib/zlib.cmake)
- [CMakeLists.txt](CMakeLists.txt)
- [cpp/open3d/geometry/Qhull.cpp](cpp/open3d/geometry/Qhull.cpp)
- [cpp/pybind/CMakeLists.txt](cpp/pybind/CMakeLists.txt)
- [docker/Dockerfile.ci](docker/Dockerfile.ci)
- [docker/Dockerfile.wheel](docker/Dockerfile.wheel)
- [docker/docker_build.sh](docker/docker_build.sh)
- [docker/docker_test.sh](docker/docker_test.sh)
- [util/ci_utils.sh](util/ci_utils.sh)

</details>



## Purpose and Scope

This document describes Open3D's third-party dependency management system, which controls how external libraries are integrated, built, and linked into Open3D. It covers the CMake-based dependency resolution framework, build configuration options, and the organization of over 30 third-party libraries used throughout the project.

For information about the overall CMake build configuration, see [CMake Configuration](#2.1). For details on how dependencies are used within Docker-based CI/CD builds, see [Docker Integration](#2.3).

**Sources:** [CMakeLists.txt:1-605](), [3rdparty/find_dependencies.cmake:1-1800](), [3rdparty/README.md:1-200]()

---

## Dependency Management Philosophy

Open3D **prefers building third-party dependencies from source** rather than detecting pre-installed system dependencies. This approach provides:

- **Reproducibility**: Identical builds across different machines and CI environments
- **Version control**: Pinned dependency versions ensure compatibility
- **Build configuration**: Customized compile flags and options (e.g., static linking, symbol visibility)
- **ABI compatibility**: Consistent C++ ABI settings across all dependencies

The system provides `USE_SYSTEM_*` CMake options for advanced users who prefer system-installed libraries, with automatic fallback to building from source if system packages are not found.

**Sources:** [3rdparty/README.md:1-50](), [CMakeLists.txt:86-145]()

---

## CMake Configuration System

### Build Options Overview

Open3D defines CMake options that control dependency resolution for each third-party library:

| Option Pattern | Purpose | Example |
|----------------|---------|---------|
| `USE_SYSTEM_<NAME>` | Use pre-installed system library | `USE_SYSTEM_EIGEN3` |
| `USE_BLAS` | Use OpenBLAS/LAPACK instead of MKL | Required on ARM |
| `BUILD_<NAME>_FROM_SOURCE` | Force building from source | `BUILD_FILAMENT_FROM_SOURCE` |
| `BUILD_<FEATURE>` | Enable optional features | `BUILD_LIBREALSENSE`, `BUILD_WEBRTC` |

```mermaid
graph TB
    CMakeOptions["CMake Options<br/>(CMakeLists.txt:86-145)"]
    FindDeps["find_dependencies.cmake<br/>Dependency Resolution"]
    SystemCheck{System library<br/>available?}
    BuildSource["Build from source<br/>ExternalProject_Add"]
    UseSystem["Use system library<br/>find_package()"]
    Targets["CMake Targets<br/>Open3D::3rdparty_*"]
    
    CMakeOptions --> FindDeps
    FindDeps --> SystemCheck
    SystemCheck -->|"USE_SYSTEM_*=ON"| UseSystem
    SystemCheck -->|"Not found or OFF"| BuildSource
    UseSystem --> Targets
    BuildSource --> Targets
```

**Diagram: Dependency resolution workflow**

**Sources:** [CMakeLists.txt:86-145](), [3rdparty/find_dependencies.cmake:1-50]()

### Key Configuration Variables

The root `CMakeLists.txt` defines critical variables:

- `OPEN3D_THIRD_PARTY_DOWNLOAD_DIR`: Cache directory for downloaded dependency sources (default: `3rdparty_downloads/`)
- `FILAMENT_PRECOMPILED_ROOT`: Path to precompiled Filament binaries (optional)
- `OPEN3D_3RDPARTY_DIR`: Location of dependency CMake scripts (`3rdparty/`)

**Sources:** [CMakeLists.txt:187-195]()

---

## Dependency Management Functions

The file [3rdparty/find_dependencies.cmake:1-553]() provides four core functions for integrating third-party libraries:

### Function: `open3d_build_3rdparty_library`

Builds a third-party library from source code located in the `3rdparty/` directory.

**Signature:**
```cmake
open3d_build_3rdparty_library(
    <name>
    [PUBLIC | HEADER]
    [VISIBLE]
    [INCLUDE_ALL]
    DIRECTORY <dir>
    [INCLUDE_DIRS <dir>...]
    [SOURCES <src>...]
    [LIBS <target>...]
    [DEPENDS <target>...]
)
```

**Key Parameters:**
- `PUBLIC`: Library is part of Open3D's public API (installed and exported)
- `HEADER`: Only headers are public; library is linked privately
- `VISIBLE`: Symbols are visible outside Open3D (for exception handling across boundaries)
- `INCLUDE_ALL`: Install all files in include directories (default: `*.h`, `*.hpp` only)

**Example Usage:**
```cmake
open3d_build_3rdparty_library(3rdparty_glew DIRECTORY glew
    HEADER
    SOURCES src/glew.c
    INCLUDE_DIRS include/
)
```

**Sources:** [3rdparty/find_dependencies.cmake:39-159]()

### Function: `open3d_find_package_3rdparty_library`

Creates an interface library for a system-installed dependency using CMake's `find_package()`.

**Signature:**
```cmake
open3d_find_package_3rdparty_library(
    <name>
    [PUBLIC | HEADER]
    [REQUIRED | QUIET]
    PACKAGE <pkg>
    [VERSION <ver>]
    [PACKAGE_VERSION_VAR <var>]
    [TARGETS <target>...]
    [INCLUDE_DIRS <var>...]
    [LIBRARIES <var>...]
    [PATHS <path>...]
    [DEPENDS <target>...]
)
```

**Example Usage:**
```cmake
open3d_find_package_3rdparty_library(3rdparty_eigen3
    PUBLIC
    PACKAGE Eigen3
    TARGETS Eigen3::Eigen
)
```

**Sources:** [3rdparty/find_dependencies.cmake:241-344]()

### Function: `open3d_import_3rdparty_library`

Imports a library that was built by an ExternalProject into Open3D's build system.

**Signature:**
```cmake
open3d_import_3rdparty_library(
    <name>
    [PUBLIC | HEADER]
    [HIDDEN | GROUPED]
    [INCLUDE_ALL]
    [INCLUDE_DIRS <dir>...]
    [LIBRARIES <lib>...]
    [LIB_DIR <dir>]
    [DEPENDS <target>...]
)
```

**Key Parameters:**
- `HIDDEN`: Hide library symbols from Open3D clients (Linux/macOS only via linker flags)
- `GROUPED`: Use `--start-group`/`--end-group` linker flags (resolves circular dependencies)

**Example Usage:**
```cmake
open3d_import_3rdparty_library(3rdparty_assimp
    INCLUDE_DIRS ${ASSIMP_INCLUDE_DIR}
    LIB_DIR ${ASSIMP_LIB_DIR}
    LIBRARIES ${ASSIMP_LIBRARIES}
    DEPENDS ext_assimp
)
```

**Sources:** [3rdparty/find_dependencies.cmake:363-482]()

### Function: `open3d_pkg_config_3rdparty_library`

Creates an interface library using `pkg-config` for system dependencies (Linux-specific).

**Example Usage:**
```cmake
open3d_pkg_config_3rdparty_library(3rdparty_glew
    HEADER
    SEARCH_ARGS glew
)
```

**Sources:** [3rdparty/find_dependencies.cmake:195-239]()

---

## Dependency Categories and Visibility

Open3D organizes dependencies into four categories based on their visibility in the public API:

```mermaid
graph LR
    subgraph "Dependency Categories"
        PUBLIC["PUBLIC<br/>Open3D_3RDPARTY_PUBLIC_TARGETS"]
        HEADER["HEADER<br/>Open3D_3RDPARTY_HEADER_TARGETS"]
        PRIVATE["PRIVATE<br/>Open3D_3RDPARTY_PRIVATE_TARGETS"]
    end
    
    subgraph "Source"
        CUSTOM["FROM_CUSTOM<br/>Built from source"]
        SYSTEM["FROM_SYSTEM<br/>System-installed"]
    end
    
    PUBLIC --> CUSTOM
    PUBLIC --> SYSTEM
    HEADER --> CUSTOM
    HEADER --> SYSTEM
    PRIVATE --> CUSTOM
    PRIVATE --> SYSTEM
    
    subgraph "Examples"
        EigenPublic["Eigen3<br/>PUBLIC"]
        GlewHeader["GLEW<br/>HEADER"]
        AssimpPrivate["assimp<br/>PRIVATE"]
    end
```

**Diagram: Dependency category taxonomy**

### Category Definitions

| Category | Installed | Linked | Use Case | Example |
|----------|-----------|--------|----------|---------|
| **PUBLIC** | Yes | Public | Types/functions exposed in Open3D's public API | `Eigen3::Eigen` |
| **HEADER** | Headers only | Private | Types in headers, but implementation is internal | `GLEW::GLEW`, `glfw` |
| **PRIVATE** | No | Private | Internal implementation details only | `assimp`, `jsoncpp`, `liblzf` |

**Sources:** [3rdparty/find_dependencies.cmake:6-35]()

### Symbol Visibility Controls

Open3D employs strict symbol visibility controls to prevent third-party library symbols from leaking into client code:

**For `open3d_build_3rdparty_library` (lines 110-116):**
```cmake
if(NOT arg_PUBLIC AND NOT arg_HEADER AND NOT arg_VISIBLE)
    set_target_properties(${name} PROPERTIES
        C_VISIBILITY_PRESET hidden
        CXX_VISIBILITY_PRESET hidden
        CUDA_VISIBILITY_PRESET hidden
        VISIBILITY_INLINES_HIDDEN ON
    )
endif()
```

**For `open3d_import_3rdparty_library` with HIDDEN flag (lines 462-469):**
- **AppleClang**: Uses `-load_hidden` linker flag
- **GNU**: Uses `--exclude-libs` linker flag to hide specific static library symbols

The variable `OPEN3D_HIDDEN_3RDPARTY_LINK_OPTIONS` accumulates linker flags for hiding symbols.

**Sources:** [3rdparty/find_dependencies.cmake:346-469]()

---

## ExternalProject Integration

Open3D uses CMake's `ExternalProject_Add` to build dependencies from source. Each dependency has a dedicated CMake script in `3rdparty/<name>/<name>.cmake`.

```mermaid
graph TB
    ExtProject["ExternalProject_Add<br/>ext_<name>"]
    Download["Download Phase<br/>URL/GIT_REPOSITORY"]
    Cache["OPEN3D_THIRD_PARTY_DOWNLOAD_DIR<br/>3rdparty_downloads/"]
    Patch["Patch Phase<br/>Apply fixes"]
    Configure["Configure Phase<br/>CMAKE_ARGS"]
    Build["Build Phase<br/>cmake --build"]
    Install["Install Phase<br/>INSTALL_DIR"]
    Import["open3d_import_3rdparty_library"]
    
    ExtProject --> Download
    Download --> Cache
    Download --> Patch
    Patch --> Configure
    Configure --> Build
    Build --> Install
    Install --> Import
```

**Diagram: ExternalProject build workflow**

### Standard CMake Arguments

The file [3rdparty/find_dependencies.cmake:162-193]() defines two sets of CMake arguments forwarded to all ExternalProjects:

**`ExternalProject_CMAKE_ARGS` (public symbols):**
```cmake
set(ExternalProject_CMAKE_ARGS
    -DCMAKE_C_COMPILER=${CMAKE_C_COMPILER}
    -DCMAKE_CXX_COMPILER=${CMAKE_CXX_COMPILER}
    -DCMAKE_CUDA_COMPILER=${CMAKE_CUDA_COMPILER}
    -DCMAKE_BUILD_TYPE=Release
    -DCMAKE_POSITION_INDEPENDENT_CODE=ON
    -DCMAKE_MSVC_RUNTIME_LIBRARY=${CMAKE_MSVC_RUNTIME_LIBRARY}
    ...
)
```

**`ExternalProject_CMAKE_ARGS_hidden` (hidden symbols):**
Extends the above with additional visibility flags:
```cmake
set(ExternalProject_CMAKE_ARGS_hidden
    ${ExternalProject_CMAKE_ARGS}
    -DCMAKE_POLICY_DEFAULT_CMP0063:STRING=NEW
    -DCMAKE_CXX_VISIBILITY_PRESET=hidden
    -DCMAKE_CUDA_VISIBILITY_PRESET=hidden
    -DCMAKE_C_VISIBILITY_PRESET=hidden
    -DCMAKE_VISIBILITY_INLINES_HIDDEN=ON
)
```

**Sources:** [3rdparty/find_dependencies.cmake:162-193]()

### Download Caching

To avoid repeated downloads during development and CI builds:

```cmake
set(OPEN3D_THIRD_PARTY_DOWNLOAD_DIR 
    "${CMAKE_CURRENT_SOURCE_DIR}/3rdparty_downloads"
    CACHE PATH "Third-party download directory for caching.")
```

Each ExternalProject specifies:
```cmake
ExternalProject_Add(ext_<name>
    URL <url>
    URL_HASH SHA256:<hash>
    DOWNLOAD_DIR "${OPEN3D_THIRD_PARTY_DOWNLOAD_DIR}/<name>"
    ...
)
```

**Sources:** [CMakeLists.txt:187-193](), [3rdparty/assimp/assimp.cmake:17-23]()

---

## Major Third-Party Libraries

Open3D integrates over 30 third-party libraries organized by functional category:

### Core Mathematics and Data Structures

```mermaid
graph LR
    Eigen["Eigen3<br/>eigen.cmake<br/>Linear algebra"]
    Fmt["fmt<br/>fmt.cmake<br/>String formatting"]
    Nanoflann["nanoflann<br/>nanoflann.cmake<br/>KNN search"]
    Qhull["qhull<br/>qhull.cmake<br/>Convex hull"]
    
    Eigen --> |PUBLIC| Open3D
    Fmt --> |PRIVATE| Open3D
    Nanoflann --> |PRIVATE| Open3D
    Qhull --> |PRIVATE| Open3D
```

**Diagram: Core library dependencies**

| Library | Version | Purpose | Category |
|---------|---------|---------|----------|
| **Eigen3** | System/source | Linear algebra, matrix operations | PUBLIC |
| **fmt** | 10.2.1 | Fast string formatting | PRIVATE |
| **nanoflann** | 1.5.0+ | K-nearest neighbors search | PRIVATE |
| **qhull** | < 8.0.0 | Convex hull computation | PRIVATE |

**Sources:** [3rdparty/find_dependencies.cmake:587-631](), [3rdparty/fmt/fmt.cmake:1-30](), [3rdparty/qhull/qhull.cmake:1-20]()

### Rendering and GUI

```mermaid
graph TB
    Filament["Filament<br/>filament.cmake<br/>Rendering engine"]
    GLEW["GLEW<br/>glew.cmake<br/>OpenGL loader"]
    GLFW["GLFW<br/>glfw.cmake<br/>Window/input"]
    ImGui["ImGui<br/>imgui.cmake<br/>GUI widgets"]
    
    Filament --> |PRIVATE| Open3D
    GLEW --> |HEADER| Open3D
    GLFW --> |HEADER| Open3D
    ImGui --> |PRIVATE| Open3D
    
    GLFW --> X11
    GLFW --> Cocoa
    GLFW --> Win32
```

**Diagram: Rendering stack dependencies**

| Library | Configuration | Purpose | Category |
|---------|---------------|---------|----------|
| **Filament** | Precompiled or source | Physically-based rendering engine | PRIVATE |
| **GLEW** | Built from source | OpenGL extension wrangler | HEADER |
| **GLFW** | Built from source | Cross-platform window management | HEADER |
| **ImGui** | v1.88 | Immediate-mode GUI | PRIVATE |

**Special cases:**
- **Filament**: Can use precompiled binaries via `FILAMENT_PRECOMPILED_ROOT` or build from source (required on ARM: `BUILD_FILAMENT_FROM_SOURCE=ON`)
- **GLEW**: Headless rendering mode (`ENABLE_HEADLESS_RENDERING=ON`) compiles with `GLEW_OSMESA` definition
- **GLFW**: Platform-specific linking (X11 on Linux, Cocoa frameworks on macOS, gdi32 on Windows)

**Sources:** [3rdparty/find_dependencies.cmake:633-734](), [CMakeLists.txt:195-230]()

### Input/Output and File Formats

```mermaid
graph LR
    Assimp["assimp<br/>assimp.cmake<br/>3D model importer"]
    PNG["libpng<br/>libpng.cmake<br/>PNG images"]
    JPEG["libjpeg-turbo<br/>libjpeg-turbo.cmake<br/>JPEG images"]
    Zlib["zlib<br/>zlib.cmake<br/>Compression"]
    
    Assimp --> Zlib
    PNG --> Zlib
    
    Assimp --> |PRIVATE| Open3D
    PNG --> |PRIVATE| Open3D
    JPEG --> |PRIVATE| Open3D
    Zlib --> |PRIVATE| Open3D
```

**Diagram: I/O library dependency chain**

| Library | Version | Purpose | Notes |
|---------|---------|---------|-------|
| **assimp** | v5.4.2 | Import 40+ 3D file formats | Links to zlib |
| **libjpeg-turbo** | 2.1.5.1 | Fast JPEG encoding/decoding | Uses SIMD (NASM) |
| **libpng** | 1.6.49 | PNG image support | Depends on zlib |
| **zlib** | 1.3.1 | Compression library | Patched for unzip |

**Build notes:**
- **libjpeg-turbo**: Detects NASM assembler for SIMD optimizations (`WITH_SIMD=ON/OFF`)
- **assimp**: Requires CMake 3.22+ (specified in root CMakeLists.txt)
- Both use static linking with customized output names on MSVC

**Sources:** [3rdparty/assimp/assimp.cmake:1-47](), [3rdparty/libjpeg-turbo/libjpeg-turbo.cmake:1-82](), [3rdparty/libpng/libpng.cmake:1-35](), [3rdparty/zlib/zlib.cmake:1-40]()

### Machine Learning and CUDA

```mermaid
graph TB
    CUDA["CUDA Toolkit<br/>CUDAToolkit<br/>GPU computing"]
    CUB["CUB<br/>cub.cmake<br/>CUDA primitives"]
    Cutlass["CUTLASS<br/>cutlass.cmake<br/>CUDA templates"]
    
    CUDA --> CUB
    CUDA --> Cutlass
    
    TF["TensorFlow Ops<br/>BUILD_TENSORFLOW_OPS"]
    PyTorch["PyTorch Ops<br/>BUILD_PYTORCH_OPS"]
    
    CUDA --> TF
    CUDA --> PyTorch
    
    CUB --> |"CUDA < 11.0"| Open3D
    Cutlass --> |PRIVATE| Open3D
```

**Diagram: ML framework integration**

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| **CUDAToolkit** | `find_package(CUDAToolkit)` | CUDA runtime and libraries |
| **CUB** | Built if CUDA < 11.0 | CUDA Unbound (included in CUDA 11.0+) |
| **CUTLASS** | System or source | CUDA Templates for Linear Algebra Subroutines |

**CUDA architecture configuration** [CMakeLists.txt:414-446]():
- `BUILD_COMMON_CUDA_ARCHS=ON`: Builds for common architectures (release mode)
  - CUDA 11.8+: `75-real 80-real 86-real 89-real 90` (Turing, Ampere, Ada, Hopper)
  - CUDA 11.1-11.7: `70-real 75-real 80-real 86`
- `BUILD_COMMON_CUDA_ARCHS=OFF`: Uses `native` if GPU detected, otherwise CMake default

**Sources:** [3rdparty/find_dependencies.cmake:487-579](), [CMakeLists.txt:396-452]()

### Sensor Integration

```mermaid
graph LR
    RealSense["librealsense<br/>librealsense.cmake<br/>Intel RealSense"]
    Kinect["Azure Kinect SDK<br/>k4a.cmake<br/>Azure Kinect"]
    USB["libusb<br/>Custom build<br/>USB communication"]
    
    RealSense --> USB
    RealSense --> CUDA
    
    RealSense --> |"BUILD_LIBREALSENSE=ON"| Open3D
    Kinect --> |"BUILD_AZURE_KINECT=ON"| Open3D
```

**Diagram: Sensor SDK dependencies**

| Library | Version | Features | Platform Notes |
|---------|---------|----------|----------------|
| **librealsense** | v2.54.2 | RGBD cameras, L515, SR300 | Linux/Windows/macOS, CUDA optional |
| **Azure Kinect SDK** | System | Azure Kinect DK | Windows/Linux only |

**librealsense build customizations** [3rdparty/librealsense/librealsense.cmake:1-80]():
- Patches applied: `fix-cudacrt.patch`, `fix_mac_apple_silicon_build.patch`, `fix-include-chrono.patch`
- Custom libusb build via patched CMakeLists [3rdparty/librealsense/libusb-CMakeLists.txt:1-100]()
- macOS: Disables OpenMP and hardware monitoring (`BUILD_WITH_OPENMP=OFF`, `HWM_OVER_XU=OFF`)
- Windows: Respects `STATIC_WINDOWS_RUNTIME` setting

**Sources:** [3rdparty/librealsense/librealsense.cmake:1-80](), [3rdparty/find_dependencies.cmake:825-869]()

### Networking and WebRTC

```mermaid
graph TB
    WebRTC["WebRTC<br/>webrtc.cmake<br/>Real-time communication"]
    ZeroMQ["ZeroMQ<br/>zeromq_build.cmake<br/>Message queue"]
    Civetweb["civetweb<br/>civetweb.cmake<br/>Embedded web server"]
    Curl["curl<br/>curl.cmake<br/>HTTP client"]
    OpenSSL["BoringSSL<br/>openssl.cmake<br/>TLS/SSL"]
    
    WebRTC --> |"BUILD_WEBRTC=ON"| Jupyter
    Jupyter --> |"BUILD_JUPYTER_EXTENSION=ON"| Open3D
    
    Civetweb --> OpenSSL
    Curl --> OpenSSL
    ZeroMQ --> OpenSSL
    
    Civetweb --> |PRIVATE| Open3D
    Curl --> |PRIVATE| Open3D
    ZeroMQ --> |PRIVATE| Open3D
```

**Diagram: Network library dependencies**

| Library | Purpose | Build Method |
|---------|---------|--------------|
| **WebRTC** | Video streaming for Jupyter notebooks | Precompiled binaries from Google depot_tools |
| **ZeroMQ** | Inter-process messaging | ExternalProject with custom patches |
| **civetweb** | Lightweight HTTP server | v1.16, OpenSSL 1.1 API |
| **curl** | HTTP client library | v8.14.1, BoringSSL backend |
| **BoringSSL** | Google's OpenSSL fork | Required by curl and civetweb |

**WebRTC special handling:**
- Built via separate workflow [.github/workflows/webrtc.yml:1-200]()
- Requires `BUILD_GUI=ON` (hard dependency)
- Precompiled binaries cached for faster CI builds
- Platform-specific: Not supported on ARM Linux

**Sources:** [3rdparty/find_dependencies.cmake:1114-1250](), [3rdparty/curl/curl.cmake:1-70](), [3rdparty/civetweb/civetweb.cmake:1-40](), [.github/workflows/webrtc.yml:1-200]()

### Testing and Utilities

```mermaid
graph LR
    GTest["googletest<br/>googletest.cmake<br/>Unit testing"]
    Threads["Threads::Threads<br/>POSIX threads"]
    Dirent["dirent<br/>Windows only<br/>POSIX directory API"]
    TritriIntersect["tritriintersect<br/>Möller algorithm<br/>Triangle-triangle intersection"]
    Liblzf["liblzf<br/>Fast compression"]
    Jsoncpp["jsoncpp<br/>JSON parsing"]
    
    GTest --> |"BUILD_UNIT_TESTS=ON"| Open3D
    Threads --> |REQUIRED| Open3D
    Dirent --> |"WIN32 only"| Open3D
```

**Diagram: Testing and utility libraries**

| Library | Version | Purpose | Category |
|---------|---------|---------|----------|
| **googletest** | v1.16.0 | C++ unit testing framework | Test only |
| **Threads** | System | POSIX threads (pthreads) | PRIVATE |
| **dirent** | Custom | POSIX directory API for Windows | PRIVATE (Windows) |
| **jsoncpp** | System/source | JSON parsing | PRIVATE |
| **liblzf** | Custom build | Fast LZF compression | PRIVATE |

**Threading special handling** [CMakeLists.txt:379-394]():
- Prefers `-pthread` flag over `-lpthread` via `THREADS_PREFER_PTHREAD_FLAG=TRUE`
- Custom patching for CUDA: Converts `-pthread` to `-Xcompiler -pthread`
- ISPC: Disables `-pthread` flag entirely

**Sources:** [3rdparty/find_dependencies.cmake:492-497](), [3rdparty/find_dependencies.cmake:581-823](), [3rdparty/googletest/googletest.cmake:1-17](), [CMakeLists.txt:379-394]()

---

## Build System Integration

### Docker Build Environment

Open3D uses Docker for reproducible cross-platform builds. The [docker/docker_build.sh:1-500]() script orchestrates all build configurations:

```mermaid
graph TB
    BuildScript["docker_build.sh<br/>Build orchestration"]
    
    subgraph "Build Configurations"
        OpenBLAS["OpenBLAS builds<br/>AMD64/ARM64<br/>Python 3.10-3.14"]
        CPU["CPU CI builds<br/>Static/Shared<br/>With/without ML"]
        CUDA["CUDA wheel builds<br/>Ubuntu 22.04<br/>CUDA 12.6.3"]
        SYCL["SYCL builds<br/>Intel oneAPI<br/>Shared/Static"]
    end
    
    subgraph "Dockerfiles"
        DFOpenBLAS["Dockerfile.openblas"]
        DFCI["Dockerfile.ci"]
        DFWheel["Dockerfile.wheel"]
    end
    
    BuildScript --> OpenBLAS
    BuildScript --> CPU
    BuildScript --> CUDA
    BuildScript --> SYCL
    
    OpenBLAS --> DFOpenBLAS
    CPU --> DFCI
    CUDA --> DFWheel
    SYCL --> DFCI
```

**Diagram: Docker build matrix**

### Dependency Installation in Docker

Each Dockerfile installs dependencies systematically:

**[docker/Dockerfile.ci:67-90]() - Base dependencies:**
```dockerfile
RUN apt-get update && apt-get install -y \
    git wget curl build-essential ccache pkg-config \
    zlib1g zlib1g-dev libssl-dev libbz2-dev \
    libreadline-dev libsqlite3-dev libncursesw5-dev \
    xz-utils tk-dev libxml2-dev libxmlsec1-dev \
    libffi-dev liblzma-dev ca-certificates
```

**[docker/Dockerfile.ci:110-115]() - CMake installation:**
```dockerfile
ENV PATH=/opt/${CMAKE_VERSION}/bin:${PATH}
RUN CMAKE_VERSION_NUMBERS=$(echo "${CMAKE_VERSION}" | cut -d"-" -f2) \
 && wget -q https://github.com/Kitware/CMake/releases/download/v${CMAKE_VERSION_NUMBERS}/${CMAKE_VERSION}.tar.gz \
 && tar -C /opt -xf ${CMAKE_VERSION}.tar.gz
```

**[docker/Dockerfile.ci:147-153]() - Open3D C++ dependencies:**
```dockerfile
RUN if [[ "$(uname -m)" = "x86_64" ]] ; then \
        ./util/install_deps_ubuntu.sh assume-yes no-filament-deps ; \
    else \
        ./util/install_deps_ubuntu.sh assume-yes ; \
    fi
```

**Sources:** [docker/Dockerfile.ci:1-231](), [docker/Dockerfile.wheel:1-150](), [docker/docker_build.sh:1-500]()

### Ccache Integration

Open3D uses ccache extensively to speed up CI builds:

**[docker/Dockerfile.ci:117-135]() - Ccache setup:**
```dockerfile
RUN CCACHE_DIR=$(ccache -p | grep cache_dir | grep -oE "[^ ]+$") \
 && CCACHE_DIR_NAME=$(basename ${CCACHE_DIR}) \
 && CCACHE_DIR_PARENT=$(dirname ${CCACHE_DIR}) \
 && mkdir -p ${CCACHE_DIR_PARENT} \
 && cd ${CCACHE_DIR_PARENT} \
 && (wget -q https://storage.googleapis.com/open3d-ci-cache/${CCACHE_TAR_NAME}.tar.xz || true) \
 && if [ -f ${CCACHE_TAR_NAME}.tar.?z ]; then tar -xf ${CCACHE_TAR_NAME}.tar.?z; fi \
 && ccache -M 4G
```

**Ccache workflow:**
1. Download cached ccache from Google Cloud Storage bucket `open3d-ci-cache`
2. Use during build (`ccache` is in PATH via CMake's `CMAKE_C_COMPILER_LAUNCHER`)
3. After build, compress and upload back to GCS [docker/Dockerfile.ci:220-225]()

**Sources:** [docker/Dockerfile.ci:117-135](), [docker/Dockerfile.ci:220-229](), [CMakeLists.txt:174-182]()

### CI/CD Workflows

GitHub Actions workflows demonstrate dependency usage across platforms:

**Ubuntu workflows:**
- [.github/workflows/ubuntu.yml:1-90]() - Static/shared CPU builds
- [.github/workflows/ubuntu-wheel.yml:1-193]() - CUDA wheel builds
- [.github/workflows/ubuntu-cuda.yml:1-191]() - CUDA CI on GCE with T4 GPUs
- [.github/workflows/ubuntu-sycl.yml:1-80]() - Intel SYCL builds
- [.github/workflows/ubuntu-openblas.yml:1-96]() - ARM64 OpenBLAS wheels

**Other platforms:**
- [.github/workflows/windows.yml:1-438]() - MSVC builds with CUDA support
- [.github/workflows/macos.yml:1-277]() - macOS builds (x86_64 and ARM64)

**Special workflows:**
- [.github/workflows/webrtc.yml:1-200]() - WebRTC library compilation
- [.github/workflows/vtk_packages.yml:1-150]() - VTK package creation

**Sources:** [.github/workflows/ubuntu.yml:1-90](), [.github/workflows/windows.yml:1-438](), [.github/workflows/macos.yml:1-277]()

### Platform-Specific Considerations

**ARM64 (Linux/macOS):**
- Requires `USE_BLAS=ON` (OpenBLAS instead of MKL) [CMakeLists.txt:86-95]()
- Must build Filament from source: `BUILD_FILAMENT_FROM_SOURCE=ON` [CMakeLists.txt:126-135]()
- ISPC disabled by default: `BUILD_ISPC_MODULE=OFF` [CMakeLists.txt:50-54]()

**Windows:**
- Runtime library selection via `STATIC_WINDOWS_RUNTIME` [CMakeLists.txt:60-64]()
- Special CUDA compiler flags for MSVC 1940+ with CUDA < 12.5 [CMakeLists.txt:398-412]()
- Uses `dirent` header-only library for POSIX directory API [3rdparty/find_dependencies.cmake:581-585]()

**macOS:**
- Homebrew preferred over system frameworks: `PREFER_OSX_HOMEBREW=ON` [CMakeLists.txt:137-200]()
- Minimum deployment target: 10.15 (x86_64), 11.0 (ARM64) [CMakeLists.txt:19-32]()
- Special libomp handling for PyTorch compatibility [cpp/pybind/CMakeLists.txt:109-129]()

**Sources:** [CMakeLists.txt:10-246](), [cpp/pybind/CMakeLists.txt:109-129]()

---

## Summary

Open3D's third-party dependency management system provides:

1. **Reproducible builds** through controlled dependency versions and ExternalProject-based compilation
2. **Flexible configuration** via `USE_SYSTEM_*` options with automatic fallbacks
3. **Symbol visibility control** to prevent API pollution and reduce binary size
4. **Cross-platform support** with platform-specific optimizations and workarounds
5. **CI/CD integration** using Docker and ccache for efficient cloud builds
6. **Organized categorization** (PUBLIC/HEADER/PRIVATE) that clearly defines API boundaries

The system manages over 30 libraries spanning mathematics, rendering, I/O, ML frameworks, sensors, networking, and testing utilities, all coordinated through [3rdparty/find_dependencies.cmake:1-1800]() and individual per-library CMake scripts.

**Sources:** [3rdparty/find_dependencies.cmake:1-1800](), [CMakeLists.txt:1-605](), [3rdparty/README.md:1-200]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/2-questions.yml](.github/ISSUE_TEMPLATE/2-questions.yml)
- [.github/ISSUE_TEMPLATE/3-feature-request.yml](.github/ISSUE_TEMPLATE/3-feature-request.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.gitignore](.gitignore)
- [cpp/open3d/version.txt](cpp/open3d/version.txt)
- [docs/_templates/sidebar/variant-selector.html](docs/_templates/sidebar/variant-selector.html)
- [docs/versions.js](docs/versions.js)
- [python/requirements.txt](python/requirements.txt)
- [python/requirements_build.txt](python/requirements_build.txt)
- [python/requirements_style.txt](python/requirements_style.txt)
- [python/test/ml_ops/particle_network_tf.py](python/test/ml_ops/particle_network_tf.py)
- [python/test/ml_ops/test_tf_training_graph_mode.py](python/test/ml_ops/test_tf_training_graph_mode.py)
- [util/check_cpp_style.cmake](util/check_cpp_style.cmake)
- [util/check_style.py](util/check_style.py)

</details>



This document describes the development environment setup for Open3D, including code style enforcement tools, IDE configurations, and developer workflow requirements. This covers the tooling and processes that ensure code quality and consistency across the codebase.

For information about the build system configuration, see [CMake Configuration](#2.1). For CI/CD workflows and automated testing, see [CI/CD Workflows](#2.2).

## Code Style Enforcement System

Open3D maintains strict code formatting standards through automated style checking and formatting tools. The system supports C++, Python, and Jupyter notebook formatting with parallel processing capabilities.

### Style Checking Architecture

```mermaid
graph TB
    subgraph "Style Enforcement Entry Points"
        CheckStylePy["check_style.py<br/>Main Python script<br/>Multi-language support"]
        CheckCppStyleCmake["check_cpp_style.cmake<br/>CMake-only C++ checking<br/>No Python dependencies"]
        CIWorkflow["CI/CD Workflows<br/>Automated style checks<br/>Pre-commit validation"]
    end
    
    subgraph "Language-Specific Formatters"
        CppFormatter["CppFormatter class<br/>clang-format integration<br/>Header validation"]
        PythonFormatter["PythonFormatter class<br/>yapf integration<br/>License header checks"]
        JupyterFormatter["JupyterFormatter class<br/>Notebook cell formatting<br/>nbformat integration"]
    end
    
    subgraph "External Tools"
        ClangFormat["clang-format<br/>C++/CUDA style tool<br/>Version detection"]
        Yapf["yapf<br/>Python code formatter<br/>Style configuration"]
        Nbformat["nbformat<br/>Jupyter notebook handler<br/>Cell processing"]
    end
    
    subgraph "Configuration Files"
        StyleYapf[".style.yapf<br/>Python style config<br/>Project-wide settings"]
        ClangFormatConfig[".clang-format<br/>C++ style rules<br/>LLVM-based config"]
        RequirementsStyle["requirements_style.txt<br/>Tool version pinning<br/>Reproducible builds"]
    end
    
    CheckStylePy --> CppFormatter
    CheckStylePy --> PythonFormatter
    CheckStylePy --> JupyterFormatter
    CheckCppStyleCmake --> ClangFormat
    
    CppFormatter --> ClangFormat
    PythonFormatter --> Yapf
    JupyterFormatter --> Nbformat
    
    CppFormatter --> ClangFormatConfig
    PythonFormatter --> StyleYapf
    PythonFormatter --> RequirementsStyle
    JupyterFormatter --> StyleYapf
    
    CIWorkflow --> CheckStylePy
    CIWorkflow --> CheckCppStyleCmake
```

**Sources:** [util/check_style.py:1-412](), [util/check_cpp_style.cmake:1-88](), [python/requirements_style.txt:1-4]()

### Style Checking Implementation

The style enforcement system is implemented through three main formatter classes, each handling different file types with parallel processing support:

```mermaid
graph TB
    subgraph "CppFormatter Class Methods"
        CheckStyleCpp["_check_style()<br/>Style validation<br/>Header verification"]
        ApplyStyleCpp["_apply_style()<br/>In-place formatting<br/>clang-format execution"]
        RunCpp["run()<br/>Parallel processing<br/>Results aggregation"]
    end
    
    subgraph "PythonFormatter Class Methods"
        CheckStylePy["_check_style()<br/>yapf validation<br/>License header check"]
        ApplyStylePy["_apply_style()<br/>yapf formatting<br/>In-place modification"]
        RunPy["run()<br/>Multiprocessing pool<br/>Error collection"]
    end
    
    subgraph "JupyterFormatter Class Methods"
        CheckApplyJupyter["_check_or_apply_style()<br/>Unified check/apply<br/>Cell-by-cell processing"]
        RunJupyter["run()<br/>Notebook validation<br/>nbformat integration"]
    end
    
    subgraph "File Discovery System"
        GlobFiles["_glob_files()<br/>Recursive file search<br/>Extension filtering"]
        FilterFiles["_filter_files()<br/>Ignored pattern removal<br/>Exclusion handling"]
        FindClangFormat["_find_clang_format()<br/>Binary location<br/>Version parsing"]
    end
    
    subgraph "Configuration Constants"
        PythonFormatDirs["PYTHON_FORMAT_DIRS<br/>['examples', 'docs', 'python', 'util']"]
        CppFormatDirs["CPP_FORMAT_DIRS<br/>['cpp', 'examples', 'docs/_static']"]
        JupyterFormatDirs["JUPYTER_FORMAT_DIRS<br/>['examples']"]
    end
    
    RunCpp --> CheckStyleCpp
    RunCpp --> ApplyStyleCpp
    RunPy --> CheckStylePy
    RunPy --> ApplyStylePy
    RunJupyter --> CheckApplyJupyter
    
    GlobFiles --> PythonFormatDirs
    GlobFiles --> CppFormatDirs
    GlobFiles --> JupyterFormatDirs
    
    RunCpp --> FindClangFormat
    RunPy --> GlobFiles
    RunJupyter --> FilterFiles
```

**Sources:** [util/check_style.py:40-264](), [util/check_style.py:266-323](), [util/check_style.py:18-34]()

## Development Tools and Dependencies

### Dependency Management Structure

Open3D maintains separate requirements files for different development stages:

| Requirements File | Purpose | Key Dependencies |
|-------------------|---------|------------------|
| `python/requirements.txt` | Runtime dependencies | `numpy>=1.18.0`, `dash>=2.6.0`, `nbformat>=5.7.0` |
| `python/requirements_build.txt` | Build-time tools | `setuptools>=67.3.2`, `wheel==0.45.*`, `yapf==0.43.*` |
| `python/requirements_style.txt` | Style enforcement | `clang-format==18.*`, `yapf==0.43.*`, `nbformat==5.10.*` |

**Sources:** [python/requirements.txt:1-7](), [python/requirements_build.txt:1-4](), [python/requirements_style.txt:1-4]()

### Required Style Tools

The development environment requires specific versions of formatting tools to ensure consistent results across different machines and CI environments:

| Tool | Version | Purpose | Configuration |
|------|---------|---------|---------------|
| `clang-format` | 18.* | C++/CUDA formatting | `.clang-format` file |
| `yapf` | 0.43.* | Python formatting | `.style.yapf` file |
| `nbformat` | 5.10.* | Jupyter notebook processing | Built-in validation |

**Sources:** [python/requirements_style.txt:1-4]()
</thinking>

### Version Management

Open3D version information is maintained in a centralized text file that is read during the build process:

```
OPEN3D_VERSION_MAJOR 0
OPEN3D_VERSION_MINOR 19
OPEN3D_VERSION_PATCH 0
```

This version file at [cpp/open3d/version.txt:1-3]() is parsed by the CMake build system to generate version constants in `Open3DConfig.h`. The version information is used across:

- CMake configuration and package generation
- Python package metadata (`setup.py`)
- Documentation version selector ([docs/versions.js:1-82]())
- C++ compile-time constants

**Sources:** [cpp/open3d/version.txt:1-3](), [docs/versions.js:1-82]()

### Standard File Headers

All source files must include standardized license headers. The system automatically validates and can apply these headers:

```cpp
// C++/CUDA Standard Header
// ----------------------------------------------------------------------------
// -                        Open3D: www.open3d.org                            -
// ----------------------------------------------------------------------------
// Copyright (c) 2018-2024 www.open3d.org
// SPDX-License-Identifier: MIT
// ----------------------------------------------------------------------------
```

```python
# Python Standard Header
# ----------------------------------------------------------------------------
# -                        Open3D: www.open3d.org                            -
# ----------------------------------------------------------------------------
# Copyright (c) 2018-2024 www.open3d.org
# SPDX-License-Identifier: MIT
# ----------------------------------------------------------------------------
```

**Sources:** [util/check_style.py:42-48](), [util/check_style.py:124-130]()

## Development Workflow Integration

### GitHub Issue Templates

The repository includes structured issue templates to guide contributors:

| Template File | Type | Purpose |
|---------------|------|---------|
| `2-questions.yml` | Question | Usage questions and implementation guidance |
| `3-feature-request.yml` | Enhancement | New feature proposals with references |
| `config.yml` | Links | Documentation and Discord community links |

Each template enforces checklist requirements:
- Search for similar existing issues
- Test with latest development wheel
- Check both release and latest documentation

**Sources:** [.github/ISSUE_TEMPLATE/2-questions.yml:1-27](), [.github/ISSUE_TEMPLATE/3-feature-request.yml:1-36](), [.github/ISSUE_TEMPLATE/config.yml:1-8]()

### Version Control Configuration

The `.gitignore` file is configured to exclude development artifacts and build outputs while preserving essential configuration:

```mermaid
graph TB
    subgraph "Ignored Development Files"
        BuildArtifacts["Build Artifacts<br/>build*/, cmake-build-*/<br/>*.pyc, __pycache__/"]
        IDEFiles["IDE Configuration<br/>.vs/, .vscode/, .idea/<br/>.clangd/, .ccls-cache/"]
        ToolOutputs["Tool Outputs<br/>compile_commands.json<br/>doxygen/, node_modules/"]
    end
    
    subgraph "Ignored Generated Files"
        CMakeGenerated["CMake Generated<br/>Open3D.h, Open3DConfig.h<br/>Shader.h, setup.py"]
        DocGenerated["Documentation<br/>docs/_out/, docs/_build/<br/>Tutorial outputs"]
        ExampleData["Example Resources<br/>Test datasets<br/>Generated outputs"]
    end
    
    subgraph "Preserved Files"
        SourceCode["Source Code<br/>cpp/, python/, examples/<br/>All .cpp, .h, .py files"]
        ConfigFiles["Configuration<br/>.clang-format, .style.yapf<br/>CMakeLists.txt, setup.py"]
        Documentation["Documentation Source<br/>docs/ source files<br/>README, LICENSE"]
    end
    
    BuildArtifacts -.-> SourceCode
    IDEFiles -.-> ConfigFiles
    ToolOutputs -.-> Documentation
    CMakeGenerated -.-> SourceCode
    DocGenerated -.-> Documentation
    ExampleData -.-> SourceCode
```

**Sources:** [.gitignore:1-94]()

### Parallel Processing Configuration

The style checking system uses `multiprocessing.Pool` to handle large codebases efficiently:

```mermaid
graph TB
    Main["main() function<br/>[check_style.py:325]"]
    Parser["argparse.ArgumentParser<br/>--apply, --no_parallel, --verbose<br/>[check_style.py:326-348]"]
    
    Main --> Parser
    Parser --> FindTools
    
    subgraph "Tool Detection"
        FindTools["_find_clang_format()<br/>shutil.which('clang-format')<br/>Version parsing<br/>[check_style.py:293-316]"]
        YapfImport["import yapf<br/>yapf.__version__<br/>[check_style.py:36]"]
    end
    
    FindTools --> CreateFormatters
    YapfImport --> CreateFormatters
    
    subgraph "Formatter Instantiation"
        CreateFormatters["Formatter Creation<br/>[check_style.py:364-369]"]
        CppFormatter["CppFormatter<br/>clang_format_bin parameter<br/>[check_style.py:50-52]"]
        PythonFormatter["PythonFormatter<br/>style_config parameter<br/>[check_style.py:132-134]"]
        JupyterFormatter["JupyterFormatter<br/>style_config parameter<br/>[check_style.py:195-197]"]
    end
    
    CreateFormatters --> CppFormatter
    CreateFormatters --> PythonFormatter
    CreateFormatters --> JupyterFormatter
    
    subgraph "Parallel Execution"
        RunMethod["formatter.run(apply, no_parallel, verbose)<br/>[check_style.py:373-386]"]
        PoolCreation["multiprocessing.Pool(cpu_count())<br/>[check_style.py:100]"]
        MapCall["pool.map(partial(_check_style), file_paths)<br/>[check_style.py:101-104]"]
    end
    
    CppFormatter --> RunMethod
    PythonFormatter --> RunMethod
    JupyterFormatter --> RunMethod
    
    RunMethod --> PoolCreation
    PoolCreation --> MapCall
    
    subgraph "Worker Functions"
        CheckStyle["_check_style(file_path, tool_config)<br/>Returns (is_valid_style, is_valid_header)<br/>[check_style.py:55-78]"]
        ApplyStyle["_apply_style(file_path, tool_config)<br/>In-place file modification<br/>[check_style.py:81-88]"]
    end
    
    MapCall --> CheckStyle
    CheckStyle --> ApplyStyle
```

**Sources:** [util/check_style.py:90-119](), [util/check_style.py:161-190](), [util/check_style.py:236-263](), [util/check_style.py:325-411]()

## IDE Configuration Support

### Supported Development Environments

The codebase supports multiple IDE configurations through standardized formatting and project files:

| IDE/Editor | Configuration | Features |
|------------|---------------|----------|
| Visual Studio | `CMakeSettings.json` | Windows development, IntelliSense |
| VS Code | `.vscode/` directory | Multi-platform, extensions |
| CLion/IntelliJ | `.idea/` directory | CMake integration, debugging |
| clangd | `compile_commands.json` | Language server, code completion |
| ccls | `.ccls-cache/` | Alternative language server |

**Sources:** [.gitignore:35-49]()

### Code Completion and Analysis

The build system generates `compile_commands.json` for language server integration, providing:

- Accurate code completion
- Real-time error detection  
- Symbol navigation
- Refactoring support

**Sources:** [.gitignore:58]()

## Style Checking Commands

### Command-Line Interface

The style checking system provides a comprehensive command-line interface:

```bash
# Check all files for style compliance
python util/check_style.py

# Apply style fixes automatically  
python util/check_style.py --apply

# Run without parallel processing
python util/check_style.py --no_parallel

# Verbose output with file names
python util/check_style.py --verbose --apply
```

### CMake Integration

For environments without Python dependencies, CMake-only style checking is available:

```bash
# Check C++/CUDA style only
cmake -DPROJECT_SOURCE_DIR=/path/to/open3d \
      -P util/check_cpp_style.cmake

# Apply C++/CUDA style fixes
cmake -DPROJECT_SOURCE_DIR=/path/to/open3d \
      -DAPPLY=ON \
      -P util/check_cpp_style.cmake
```

**Sources:** [util/check_style.py:325-348](), [util/check_cpp_style.cmake:10-14]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/open3d/core/CMakeLists.txt](cpp/open3d/core/CMakeLists.txt)
- [cpp/open3d/core/EigenConverter.cpp](cpp/open3d/core/EigenConverter.cpp)
- [cpp/open3d/core/EigenConverter.h](cpp/open3d/core/EigenConverter.h)
- [cpp/open3d/core/Tensor.cpp](cpp/open3d/core/Tensor.cpp)
- [cpp/open3d/core/Tensor.h](cpp/open3d/core/Tensor.h)
- [cpp/pybind/core/core.cpp](cpp/pybind/core/core.cpp)
- [cpp/pybind/core/core.h](cpp/pybind/core/core.h)
- [cpp/pybind/core/size_vector.cpp](cpp/pybind/core/size_vector.cpp)
- [cpp/pybind/core/tensor.cpp](cpp/pybind/core/tensor.cpp)
- [cpp/pybind/pipelines/color_map/color_map.cpp](cpp/pybind/pipelines/color_map/color_map.cpp)
- [cpp/tests/core/EigenConverter.cpp](cpp/tests/core/EigenConverter.cpp)
- [cpp/tests/core/Tensor.cpp](cpp/tests/core/Tensor.cpp)
- [cpp/tests/t/geometry/LineSet.cpp](cpp/tests/t/geometry/LineSet.cpp)
- [python/test/core/test_core.py](python/test/core/test_core.py)

</details>



The core architecture provides the foundational data structures and systems for Open3D. It centers around the `core::Tensor` class, which provides device-agnostic multi-dimensional array operations, and the supporting infrastructure for memory management, device abstraction, and data type handling.

## Overview

Open3D's core architecture is built around four primary components: `core::Tensor` for data storage and operations, `core::Device` for hardware abstraction, `core::Dtype` for type information, and `core::Blob` for memory management. These components work together to enable efficient computation across CPU, CUDA, and SYCL devices.

**Core Architecture Components**

```mermaid
graph TB
    subgraph "Memory Management"
        Blob["core::Blob<br/>shared_ptr, deleter"]
        MemMgr["core::MemoryManager<br/>Malloc/Free/Memcpy"]
        MemCPU["MemoryManagerCPU"]
        MemCUDA["MemoryManagerCUDA"]
        MemSYCL["MemoryManagerSYCL"]
    end

    subgraph "Tensor System"
        Tensor["core::Tensor<br/>shape, strides, data_ptr,<br/>dtype, blob"]
        SizeVector["core::SizeVector<br/>shape, strides"]
        Dtype["core::Dtype<br/>Float32, Int64, etc."]
        Device["core::Device<br/>CPU, CUDA, SYCL"]
    end

    subgraph "Operations"
        UnaryEW["kernel::UnaryEW<br/>Sqrt, Exp, Sin, Cos"]
        BinaryEW["kernel::BinaryEW<br/>Add, Sub, Mul, Div"]
        Reduction["kernel::Reduction<br/>Sum, Mean, Min, Max"]
        IndexOps["kernel::IndexGet<br/>kernel::IndexSet"]
        LinAlg["linalg::Matmul<br/>linalg::SVD, linalg::Inverse"]
    end

    Blob --> MemMgr
    MemMgr --> MemCPU
    MemMgr --> MemCUDA
    MemMgr --> MemSYCL
    
    Tensor --> Blob
    Tensor --> SizeVector
    Tensor --> Dtype
    Tensor --> Device
    
    Tensor --> UnaryEW
    Tensor --> BinaryEW
    Tensor --> Reduction
    Tensor --> IndexOps
    Tensor --> LinAlg
    
    Device --> MemMgr
```

Sources:
- [cpp/open3d/core/Tensor.h:30-105](). `Tensor` class with member variables `shape_`, `strides_`, `data_ptr_`, `dtype_`, `blob_`.
- [cpp/open3d/core/Blob.h](). `Blob` class for reference-counted memory management.
- [cpp/open3d/core/Device.h](). `Device` class with `DeviceType` enum (CPU, CUDA, SYCL).
- [cpp/open3d/core/Dtype.h](). `Dtype` class for type information.
- [cpp/open3d/core/MemoryManager.h](). `MemoryManager` static interface for device memory operations.
- [cpp/open3d/core/CMakeLists.txt:1-166](). Build structure showing core module organization.

## Key Components

### Tensor Class

The `core::Tensor` class is the foundational data structure, representing multi-dimensional arrays with shape, strides, data type, and device information. Each tensor holds a `shared_ptr<Blob>` for memory management.

**Tensor Class Structure**

```mermaid
classDiagram
    class Tensor {
        -SizeVector shape_
        -SizeVector strides_
        -void* data_ptr_
        -Dtype dtype_
        -shared_ptr~Blob~ blob_
        +Tensor(shape, dtype, device)
        +Tensor(init_vals, shape, dtype, device)
        +Empty(shape, dtype, device)$ Tensor
        +Zeros(shape, dtype, device)$ Tensor
        +Ones(shape, dtype, device)$ Tensor
        +Arange(start, stop, step, dtype, device)$ Tensor
        +To(device, copy) Tensor
        +To(dtype, copy) Tensor
        +Contiguous() Tensor
        +Clone() Tensor
        +Reshape(dst_shape) Tensor
        +View(dst_shape) Tensor
        +Flatten(start_dim, end_dim) Tensor
        +Slice(dim, start, stop, step) Tensor
        +GetItem(TensorKey) Tensor
        +SetItem(TensorKey, value) Tensor
        +IndexGet(index_tensors) Tensor
        +IndexSet(index_tensors, src) void
        +Add(other) Tensor
        +Mul(other) Tensor
        +Sum(dims, keepdim) Tensor
        +NumElements() int64_t
        +GetShape() SizeVector
        +GetStrides() SizeVector
        +GetDtype() Dtype
        +GetDevice() Device
        +GetDataPtr() void*
    }
    
    class Blob {
        -Device device_
        -void* data_ptr_
        -Deleter deleter_
        +Blob(size, device)
        +GetDevice() Device
        +GetDataPtr() void*
    }
    
    class SizeVector {
        +vector~int64_t~
        +NumElements() int64_t
        +ToString() string
    }
    
    class Dtype {
        +DtypeCode code
        +int64_t byte_size
        +ToString() string
        +ByteSize() int64_t
    }
    
    class Device {
        +DeviceType type
        +int id
        +ToString() string
        +IsCPU() bool
        +IsCUDA() bool
        +IsSYCL() bool
    }
    
    Tensor --> Blob : "blob_"
    Tensor --> SizeVector : "shape_, strides_"
    Tensor --> Dtype : "dtype_"
    Tensor --> Device : "via blob_"
```

Sources:
- [cpp/open3d/core/Tensor.h:32-105](). `Tensor` member variables: `shape_`, `strides_`, `data_ptr_`, `dtype_`, `blob_`.
- [cpp/open3d/core/Tensor.h:36-173](). `Tensor` constructors including empty, with initial values, and wrapping external memory.
- [cpp/open3d/core/Tensor.h:241-320](). Static factory methods: `Empty()`, `Zeros()`, `Ones()`, `Arange()`.
- [cpp/open3d/core/Tensor.h:500-524](). Type and device conversion methods: `To()`, `Clone()`, `Contiguous()`.
- [cpp/open3d/core/Tensor.h:436-498](). Shape manipulation methods: `Reshape()`, `View()`, `Flatten()`.
- [cpp/open3d/core/Tensor.h:542-576](). Indexing methods: `Slice()`, `GetItem()`, `SetItem()`, `IndexGet()`, `IndexSet()`.
- [cpp/open3d/core/Tensor.cpp:399-421](). Factory method implementations.

### Device Abstraction

The `core::Device` class provides hardware abstraction with a `DeviceType` enum (CPU, CUDA, SYCL) and device ID. The `MemoryManager` provides a static interface that dispatches to device-specific implementations.

**Device and Memory Management Architecture**

```mermaid
classDiagram
    class Device {
        +enum DeviceType
        -DeviceType device_type_
        -int device_id_
        +Device(string)
        +Device(DeviceType, int)
        +GetType() DeviceType
        +GetID() int
        +ToString() string
        +IsCPU() bool
        +IsCUDA() bool
        +IsSYCL() bool
    }
    
    class DeviceType {
        <<enumeration>>
        CPU
        CUDA
        SYCL
    }
    
    class MemoryManager {
        <<static interface>>
        +Malloc(size, device)$ void*
        +Free(ptr, device)$ void
        +Memcpy(dst_ptr, dst_dev, src_ptr, src_dev, size)$ void
        +MemcpyFromHost(dst_ptr, dst_dev, host_ptr, size)$ void
        +MemcpyToHost(host_ptr, src_ptr, src_dev, size)$ void
    }
    
    class MemoryManagerCPU {
        <<CPU implementation>>
        +Malloc(size)$ void*
        +Free(ptr)$ void
        +Memcpy(dst, src, size)$ void
    }
    
    class MemoryManagerCUDA {
        <<CUDA implementation>>
        +Malloc(size, device_id)$ void*
        +Free(ptr, device_id)$ void
        +Memcpy(dst_ptr, dst_id, src_ptr, src_id, size)$ void
    }
    
    class MemoryManagerSYCL {
        <<SYCL implementation>>
        +Malloc(size, device_id)$ void*
        +Free(ptr, device_id)$ void
        +Memcpy(dst_ptr, dst_id, src_ptr, src_id, size)$ void
    }
    
    Device --> DeviceType : "device_type_"
    MemoryManager ..> MemoryManagerCPU : "dispatches to"
    MemoryManager ..> MemoryManagerCUDA : "dispatches to"
    MemoryManager ..> MemoryManagerSYCL : "dispatches to"
```

Sources:
- [cpp/open3d/core/Device.h](). `Device` class with `DeviceType` enum and member variables.
- [cpp/open3d/core/MemoryManager.h](). `MemoryManager` static interface with `Malloc()`, `Free()`, `Memcpy()` methods.
- [cpp/open3d/core/MemoryManagerCPU.h](). CPU implementation using `std::malloc` and `std::free`.
- [cpp/open3d/core/MemoryManagerCUDA.h](). CUDA implementation using `cudaMalloc` and `cudaFree`.
- [cpp/open3d/core/MemoryManagerSYCL.h](). SYCL implementation using `sycl::malloc_device`.
- [cpp/open3d/core/CMakeLists.txt:9-14](). CPU memory manager source files.
- [cpp/open3d/core/CMakeLists.txt:112-114](). CUDA memory manager conditional compilation.

### Data Types

The `core::Dtype` class represents data types with predefined instances like `Float32`, `Int64`, `Bool`. The `core::Scalar` class wraps a single value with type information for operations.

**Data Type System**

```mermaid
classDiagram
    class Dtype {
        +enum DtypeCode
        -DtypeCode dtype_code_
        -int64_t byte_size_
        -string name_
        +Float32$ Dtype
        +Float64$ Dtype
        +Int8$ Dtype
        +Int16$ Dtype
        +Int32$ Dtype
        +Int64$ Dtype
        +UInt8$ Dtype
        +UInt16$ Dtype
        +UInt32$ Dtype
        +UInt64$ Dtype
        +Bool$ Dtype
        +FromType~T~()$ Dtype
        +ByteSize() int64_t
        +ToString() string
        +IsFloat() bool
        +IsInt() bool
        +IsUInt() bool
        +IsBool() bool
        +IsObject() bool
    }
    
    class DtypeCode {
        <<enumeration>>
        Float
        Int
        UInt
        Bool
        Object
        Undefined
    }
    
    class Scalar {
        -Dtype dtype_
        -ScalarValue value_
        +Scalar(T val)
        +To~T~() T
        +Equal(other) bool
        +GetDtype() Dtype
        +IsFloat() bool
        +IsInt() bool
        +IsUInt() bool
        +IsBool() bool
    }
    
    Dtype --> DtypeCode : "dtype_code_"
    Scalar --> Dtype : "dtype_"
```

The `Dtype` class provides static instances accessed as `core::Float32`, `core::Int64`, etc. The `FromType<T>()` template method infers the `Dtype` from C++ types.

Sources:
- [cpp/open3d/core/Dtype.h](). `Dtype` class with static instances and `DtypeCode` enum.
- [cpp/open3d/core/Dtype.cpp](). Static `Dtype` instance definitions and implementations.
- [cpp/open3d/core/Scalar.h](). `Scalar` class with union for different value types.
- [cpp/open3d/core/Tensor.cpp:43-113](). `DtypeToDLDataTypeCode()` and `DLDataTypeToDtype()` conversion functions.

### Blob and Memory Ownership

The `core::Blob` class provides reference-counted memory management using `std::shared_ptr`. Each `Blob` holds a device, data pointer, and a custom deleter function.

**Blob Memory Management**

```mermaid
classDiagram
    class Blob {
        -Device device_
        -void* data_ptr_
        -Deleter deleter_
        +Blob(size, device)
        +Blob(device, data_ptr, deleter)
        +GetDevice() Device
        +GetDataPtr() void*
    }
    
    class Deleter {
        <<function>>
        void(void* data_ptr)
    }
    
    class Tensor {
        -shared_ptr~Blob~ blob_
        -void* data_ptr_
        +Clone() Tensor
        +View(shape) Tensor
    }
    
    Blob --> Deleter : "deleter_"
    Tensor --> Blob : "blob_ (shared)"
    
    note for Tensor "Multiple tensors can share\nthe same blob_ (views),\nbut have different data_ptr_\n(pointing into blob)"
```

**Memory Sharing Patterns:**
- **Clone**: Creates new `Blob` with copied data
- **View/Slice**: Shares same `Blob`, different `data_ptr_` offset
- **Reshape**: Shares same `Blob` if possible, otherwise copies

Sources:
- [cpp/open3d/core/Blob.h](). `Blob` class with `device_`, `data_ptr_`, `deleter_` members.
- [cpp/open3d/core/Tensor.h:95-104](). `Tensor` constructor with `blob` parameter.
- [cpp/open3d/core/Tensor.h:162-173](). Tensor wrapper constructor with no-op deleter.
- [cpp/open3d/core/Tensor.cpp:501-502](). `Clone()` method creates new blob.
- [cpp/open3d/core/Tensor.cpp:720-736](). `View()` method shares blob with different strides.

## Tensor Operations

Tensor operations are implemented in the `core::kernel` and `core::linalg` namespaces, with device-specific implementations for CPU, CUDA, and SYCL.

**Tensor Operation Dispatch**

```mermaid
graph TB
    subgraph "High-Level Operations"
        TensorAdd["Tensor::Add()"]
        TensorMul["Tensor::Mul()"]
        TensorSum["Tensor::Sum()"]
        TensorMatmul["Tensor::Matmul()"]
        TensorSqrt["Tensor::Sqrt()"]
    end
    
    subgraph "Kernel Dispatchers"
        BinaryEW["kernel::BinaryEW"]
        UnaryEW["kernel::UnaryEW"]
        Reduction["kernel::Reduction"]
        Matmul["linalg::Matmul"]
        IndexGet["kernel::IndexGet"]
    end
    
    subgraph "CPU Implementations"
        BinaryEWCPU["kernel::BinaryEWCPU"]
        UnaryEWCPU["kernel::UnaryEWCPU"]
        ReductionCPU["kernel::ReductionCPU"]
        MatmulCPU["linalg::MatmulCPU"]
    end
    
    subgraph "CUDA Implementations"
        BinaryEWCUDA["kernel::BinaryEWCUDA.cu"]
        UnaryEWCUDA["kernel::UnaryEWCUDA.cu"]
        ReductionCUDA["kernel::ReductionCUDA.cu"]
        MatmulCUDA["linalg::MatmulCUDA"]
    end
    
    subgraph "SYCL Implementations"
        BinaryEWSYCL["kernel::BinaryEWSYCL"]
        UnaryEWSYCL["kernel::UnaryEWSYCL"]
        ReductionSYCL["kernel::ReductionSYCL"]
        MatmulSYCL["linalg::MatmulSYCL"]
    end
    
    TensorAdd --> BinaryEW
    TensorMul --> BinaryEW
    TensorSqrt --> UnaryEW
    TensorSum --> Reduction
    TensorMatmul --> Matmul
    
    BinaryEW --> BinaryEWCPU
    BinaryEW --> BinaryEWCUDA
    BinaryEW --> BinaryEWSYCL
    
    UnaryEW --> UnaryEWCPU
    UnaryEW --> UnaryEWCUDA
    UnaryEW --> UnaryEWSYCL
    
    Reduction --> ReductionCPU
    Reduction --> ReductionCUDA
    Reduction --> ReductionSYCL
    
    Matmul --> MatmulCPU
    Matmul --> MatmulCUDA
    Matmul --> MatmulSYCL
```

**Operation Categories:**
| Category | Functions | Implementation Files |
|----------|-----------|---------------------|
| **Unary Element-wise** | `Sqrt()`, `Sin()`, `Cos()`, `Exp()`, `Abs()`, `Neg()` | `kernel/UnaryEW[CPU/CUDA/SYCL]` |
| **Binary Element-wise** | `Add()`, `Sub()`, `Mul()`, `Div()`, `LogicalAnd()`, `LogicalOr()` | `kernel/BinaryEW[CPU/CUDA/SYCL]` |
| **Reduction** | `Sum()`, `Mean()`, `Min()`, `Max()`, `ArgMin()`, `ArgMax()` | `kernel/Reduction[CPU/CUDA/SYCL]` |
| **Linear Algebra** | `Matmul()`, `Det()`, `Inverse()`, `SVD()`, `Solve()`, `LU()` | `linalg/*[CPU/CUDA/SYCL]` |
| **Indexing** | `IndexGet()`, `IndexSet()`, `GetItem()`, `SetItem()`, `Slice()` | `kernel/IndexGetSet[CPU/CUDA/SYCL]` |

Sources:
- [cpp/open3d/core/Tensor.h:630-724](). Tensor operation methods: `Add()`, `Mul()`, `Sum()`, `Sqrt()`, etc.
- [cpp/open3d/core/kernel/BinaryEW.cpp](). Binary element-wise dispatcher.
- [cpp/open3d/core/kernel/UnaryEW.cpp](). Unary element-wise dispatcher.
- [cpp/open3d/core/kernel/Reduction.cpp](). Reduction operation dispatcher.
- [cpp/open3d/core/linalg/Matmul.cpp](). Matrix multiplication dispatcher.
- [cpp/open3d/core/CMakeLists.txt:67-88](). CPU kernel implementations.
- [cpp/open3d/core/CMakeLists.txt:116-139](). CUDA kernel implementations.
- [cpp/open3d/core/CMakeLists.txt:92-109](). SYCL kernel implementations.

## Python Integration

Open3D's C++ `Tensor` class is exposed to Python through pybind11. The Python interface provides NumPy-style syntax and interoperability with NumPy arrays.

**Python Binding Architecture**

```mermaid
graph TB
    subgraph "Python Layer"
        PyUser["Python User Code"]
        PyTensor["o3c.Tensor"]
        PyNumpy["numpy.ndarray"]
    end
    
    subgraph "pybind11 Layer"
        TensorInit["pybind_core_tensor_definitions"]
        TensorConv["tensor_converter.cpp"]
        PyArrayToTensor["PyArrayToTensor()"]
        TensorToPyArray["TensorToPyArray()"]
        DLPack["DLPack Protocol"]
    end
    
    subgraph "C++ Core"
        Tensor["core::Tensor"]
        Blob["core::Blob"]
        MemMgr["MemoryManager"]
    end
    
    PyUser --> PyTensor
    PyUser --> PyNumpy
    
    PyTensor --> TensorInit
    PyNumpy --> PyArrayToTensor
    TensorInit --> PyArrayToTensor
    TensorInit --> TensorToPyArray
    
    PyArrayToTensor --> TensorConv
    TensorToPyArray --> TensorConv
    
    TensorConv --> DLPack
    DLPack --> Tensor
    
    Tensor --> Blob
    Blob --> MemMgr
```

**Key Python-C++ Conversions:**

| Python Expression | C++ Method Called | Notes |
|------------------|-------------------|-------|
| `o3c.Tensor(np_array)` | `Tensor(py::array)` constructor | Copies data from NumPy |
| `tensor.numpy()` | `TensorToPyArray()` | Returns NumPy view (zero-copy when possible) |
| `tensor[0]` | `Tensor::operator[](int64_t)` | Indexing returns new tensor (view) |
| `tensor[0:10:2]` | `Tensor::Slice(0, 0, 10, 2)` | Slicing via `TensorKey` |
| `tensor + other` | `Tensor::Add(other)` | Element-wise addition |
| `tensor.sum()` | `Tensor::Sum(dims, keepdim)` | Reduction operation |

Sources:
- [cpp/pybind/core/tensor.cpp:252-270](). `pybind_core_tensor_declarations()` function.
- [cpp/pybind/core/tensor.cpp:313-457](). Python constructors for Tensor from NumPy, lists, scalars.
- [cpp/pybind/core/tensor_converter.h](). `PyArrayToTensor()` and `TensorToPyArray()` declarations.
- [cpp/pybind/core/tensor_converter.cpp](). Conversion implementations using DLPack.
- [cpp/pybind/core/tensor.cpp:32-68](). Macros for binding binary operations with scalar overloads.
- [cpp/open3d/core/Tensor.cpp:115-213](). DLPack integration for tensor exchange.

## Interoperability with External Libraries

The core architecture provides conversion utilities for integration with external libraries like Eigen and NumPy.

**External Library Integration**

```mermaid
graph LR
    subgraph "Eigen Types"
        EigenMatrix["Eigen::MatrixXd<br/>Eigen::MatrixXf<br/>Eigen::MatrixXi"]
        EigenVector["Eigen::Vector3d<br/>Eigen::Vector2i"]
    end
    
    subgraph "Conversion Layer"
        EigenConv["eigen_converter::"]
        ToEigenMat["TensorToEigenMatrixXd()"]
        FromEigenMat["EigenMatrixToTensor()"]
        ToEigenVec["TensorToEigenVector3dVector()"]
        FromEigenVec["EigenVector3dVectorToTensor()"]
    end
    
    subgraph "Core Types"
        Tensor["core::Tensor"]
    end
    
    subgraph "NumPy Types"
        NumpyArray["numpy.ndarray"]
        PyArray["py::array"]
    end
    
    EigenMatrix --> ToEigenMat
    ToEigenMat --> Tensor
    Tensor --> FromEigenMat
    FromEigenMat --> EigenMatrix
    
    EigenVector --> ToEigenVec
    ToEigenVec --> Tensor
    Tensor --> FromEigenVec
    FromEigenVec --> EigenVector
    
    NumpyArray --> PyArray
    PyArray --> Tensor
    Tensor --> PyArray
    PyArray --> NumpyArray
```

**Conversion Functions:**

| Direction | Function | Type Handling |
|-----------|----------|---------------|
| Eigen → Tensor | `EigenMatrixToTensor(matrix)` | Template-based, preserves shape |
| Tensor → Eigen | `TensorToEigenMatrixXd(tensor)` | Converts to double, 2D only |
| Tensor → Eigen | `TensorToEigenMatrixXf(tensor)` | Converts to float, 2D only |
| Tensor → Eigen | `TensorToEigenVector3dVector(tensor)` | (N,3) → `std::vector<Vector3d>` |
| Eigen → Tensor | `EigenVector3dVectorToTensor(vec, dtype, dev)` | With dtype conversion |
| NumPy → Tensor | `PyArrayToTensor(np_array, inplace)` | Via DLPack or copy |
| Tensor → NumPy | `TensorToPyArray(tensor)` | Via DLPack (zero-copy if possible) |

Sources:
- [cpp/open3d/core/EigenConverter.h:19-154](). Eigen conversion function declarations.
- [cpp/open3d/core/EigenConverter.cpp:28-64](). `TensorToEigenMatrix<T>()` template implementation.
- [cpp/open3d/core/EigenConverter.cpp:81-110](). `TensorToEigenVectorNxVector<T, N>()` template.
- [cpp/open3d/core/EigenConverter.cpp:112-143](). `EigenVectorNxVectorToTensor()` template.
- [cpp/pybind/core/tensor_converter.h](). NumPy conversion function declarations.
- [cpp/tests/core/EigenConverter.cpp:26-71](). Eigen converter tests showing usage.

## Tensor Creation and Initialization

Tensors can be created through various methods, including factory functions, constructors, and conversion from external data.

**Tensor Creation Pathways**

```mermaid
graph TB
    subgraph "Factory Methods"
        Empty["Tensor::Empty(shape, dtype, device)"]
        Zeros["Tensor::Zeros(shape, dtype, device)"]
        Ones["Tensor::Ones(shape, dtype, device)"]
        Full["Tensor::Full(shape, value, dtype, device)"]
        Arange["Tensor::Arange(start, stop, step, dtype, device)"]
        Eye["Tensor::Eye(n, dtype, device)"]
    end
    
    subgraph "Constructors"
        VectorCtor["Tensor(vector, shape, dtype, device)"]
        RawCtor["Tensor(raw_ptr, dtype, shape, strides, device)"]
        MoveCtor["Tensor(vector&&, shape)"]
        InitList["Tensor::Init~T~(init_list, device)"]
    end
    
    subgraph "From External Data"
        FromNumPy["Tensor(py::array, dtype, device)"]
        FromEigen["EigenMatrixToTensor(matrix)"]
        FromDLPack["Tensor::FromDLPack(dlpack_capsule)"]
    end
    
    subgraph "Derived Operations"
        Clone["tensor.Clone()"]
        To["tensor.To(device/dtype)"]
        Reshape["tensor.Reshape(shape)"]
        View["tensor.View(shape)"]
    end
    
    Empty --> MemAlloc["MemoryManager::Malloc()"]
    Zeros --> Empty
    Ones --> Empty
    Full --> Empty
    
    VectorCtor --> MemCopy["MemcpyFromHost()"]
    FromNumPy --> MemCopy
    
    Clone --> MemAlloc
    To --> MemAlloc
    
    Reshape --> View
    View --> NoAlloc["No allocation (view)"]
```

**Initialization Examples:**

```cpp
// Factory methods
auto t1 = Tensor::Empty({10, 3}, Float32, Device("CPU:0"));
auto t2 = Tensor::Zeros({10, 3}, Float32, Device("CUDA:0"));
auto t3 = Tensor::Arange(0, 10, 1, Int64, Device("CPU:0"));

// From std::vector
std::vector<float> data = {1.0, 2.0, 3.0};
auto t4 = Tensor(data, {3}, Float32, Device("CPU:0"));

// From raw pointer (wrapping external memory)
float* ptr = ...;
auto t5 = Tensor(ptr, Float32, {10, 3}, {}, Device("CPU:0"));

// From Eigen
Eigen::MatrixXd eigen_mat = ...;
auto t6 = EigenMatrixToTensor(eigen_mat);
```

Sources:
- [cpp/open3d/core/Tensor.h:36-46](). Primary constructor allocating memory.
- [cpp/open3d/core/Tensor.h:49-74](). Constructor with initial values from `std::vector<T>`.
- [cpp/open3d/core/Tensor.h:106-140](). Constructor taking ownership of `std::vector<T>&&`.
- [cpp/open3d/core/Tensor.h:162-173](). Wrapper constructor for external memory.
- [cpp/open3d/core/Tensor.h:241-320](). Static factory methods.
- [cpp/open3d/core/Tensor.cpp:399-421](). Factory method implementations.
- [cpp/open3d/core/Tensor.cpp:435-462](). `Arange()` implementation.
- [cpp/pybind/core/tensor.cpp:316-373](). Python constructors.

## Advanced Indexing

The `Tensor` class supports NumPy-style indexing including slicing, fancy indexing with index tensors, and boolean indexing.

**Indexing Mechanisms**

```mermaid
graph TB
    subgraph "Indexing Types"
        IntIndex["Integer Index<br/>tensor[3]"]
        SliceIndex["Slice Index<br/>tensor[0:10:2]"]
        TensorIndex["Tensor Index<br/>tensor[[0,2,4]]"]
        BoolIndex["Boolean Index<br/>tensor[mask]"]
        MultiIndex["Multi-dimensional<br/>tensor[1, 0:5, [0,2]]"]
    end
    
    subgraph "Internal Representation"
        TensorKey["TensorKey"]
        TKIndex["TensorKey::Index"]
        TKSlice["TensorKey::Slice"]
        TKIndexTensor["TensorKey::IndexTensor"]
    end
    
    subgraph "Operations"
        GetItem["Tensor::GetItem(tks)"]
        SetItem["Tensor::SetItem(tks, value)"]
        IndexExtract["Tensor::IndexExtract(dim, idx)"]
        Slice["Tensor::Slice(dim, start, stop, step)"]
        IndexGet["Tensor::IndexGet(index_tensors)"]
        IndexSet["Tensor::IndexSet(index_tensors, src)"]
    end
    
    subgraph "Advanced Indexing Engine"
        AIP["AdvancedIndexPreprocessor"]
        KernelIndexGet["kernel::IndexGet"]
        KernelIndexSet["kernel::IndexSet"]
    end
    
    IntIndex --> TKIndex
    SliceIndex --> TKSlice
    TensorIndex --> TKIndexTensor
    BoolIndex --> TKIndexTensor
    
    TKIndex --> GetItem
    TKSlice --> GetItem
    TKIndexTensor --> GetItem
    
    GetItem --> IndexExtract
    GetItem --> Slice
    GetItem --> IndexGet
    
    SetItem --> IndexSet
    
    IndexGet --> AIP
    IndexSet --> AIP
    AIP --> KernelIndexGet
    AIP --> KernelIndexSet
```

**Indexing Examples:**

```cpp
// Integer indexing (reduces dimension)
Tensor t = Tensor::Init<float>({{1,2,3}, {4,5,6}});
Tensor row = t[1];  // {4, 5, 6}

// Slicing (preserves dimension)
Tensor slice = t.Slice(0, 0, 2, 1);  // Both rows

// Advanced indexing with index tensors
Tensor indices = Tensor::Init<int64_t>({0, 2});
Tensor subset = t.IndexGet({indices});  // Rows 0 and 2

// Boolean indexing
Tensor mask = t.Gt(3);  // mask where t > 3
Tensor filtered = t.IndexGet({mask});

// Mixed indexing
Tensor result = t.GetItem({TensorKey::Index(0), 
                           TensorKey::Slice(0, 3, 1)});
```

Sources:
- [cpp/open3d/core/Tensor.h:325-400](). `GetItem()` and `SetItem()` methods with `TensorKey`.
- [cpp/open3d/core/Tensor.h:534-545](). `IndexExtract()` and `Slice()` methods.
- [cpp/open3d/core/Tensor.h:563-576](). `IndexGet()` and `IndexSet()` for advanced indexing.
- [cpp/open3d/core/Tensor.cpp:472-561](). `GetItem()` implementation with advanced indexing mode.
- [cpp/open3d/core/Tensor.cpp:563-619](). `SetItem()` implementation.
- [cpp/open3d/core/Tensor.cpp:840-902](). `Slice()` implementation.
- [cpp/open3d/core/Tensor.cpp:904-988](). `IndexGet()` and `IndexSet()` implementations.
- [cpp/open3d/core/AdvancedIndexing.h](). `AdvancedIndexPreprocessor` class.
- [cpp/tests/core/Tensor.cpp:566-625](). Indexing tests showing usage patterns.

## Build Configuration

The core module is compiled as two object libraries: `core` and `core_impl`, with device-specific files conditionally included based on build flags.

**Core Module Build Structure**

```mermaid
graph TB
    subgraph "Build Targets"
        CoreLib["core (OBJECT library)"]
        CoreImplLib["core_impl (OBJECT library)"]
    end
    
    subgraph "Always Compiled"
        CoreSrc["Tensor.cpp<br/>Device.cpp<br/>Dtype.cpp<br/>MemoryManager.cpp<br/>SizeVector.cpp<br/>TensorCheck.cpp"]
        NNS["nns/*.cpp<br/>NearestNeighborSearch<br/>NanoFlannIndex"]
        Hashmap["hashmap/CPU/*.cpp"]
    end
    
    subgraph "Conditional: CUDA"
        CUDAMem["MemoryManagerCUDA.cpp"]
        CUDAKernels["kernel/*CUDA.cu<br/>linalg/*CUDA.cpp"]
        CUDAHashmap["hashmap/CUDA/*.cu"]
    end
    
    subgraph "Conditional: SYCL"
        SYCLMem["MemoryManagerSYCL.cpp<br/>SYCLContext.cpp"]
        SYCLKernels["kernel/*SYCL.cpp<br/>linalg/*SYCL.cpp"]
    end
    
    subgraph "Conditional: ISPC"
        ISPCKernels["kernel/*.ispc<br/>Indexer.ispc"]
    end
    
    CoreLib --> CoreSrc
    CoreLib --> NNS
    CoreLib --> Hashmap
    
    CoreImplLib --> CoreSrc
    
    CUDAMem --> CoreLib
    CUDAKernels --> CoreImplLib
    CUDAHashmap --> CoreImplLib
    
    SYCLMem --> CoreLib
    SYCLKernels --> CoreImplLib
    
    ISPCKernels --> CoreLib
    ISPCKernels --> CoreImplLib
```

**Build Flags:**
| Flag | Effect | Files Included |
|------|--------|----------------|
| `BUILD_CUDA_MODULE=ON` | Enables CUDA support | `MemoryManagerCUDA.cpp`, `kernel/*CUDA.cu`, `hashmap/CUDA/*.cu` |
| `BUILD_SYCL_MODULE=ON` | Enables SYCL support | `MemoryManagerSYCL.cpp`, `SYCLContext.cpp`, `kernel/*SYCL.cpp` |
| `BUILD_ISPC_MODULE=ON` | Enables ISPC vectorization | `kernel/*.ispc`, `Indexer.ispc` |

Sources:
- [cpp/open3d/core/CMakeLists.txt:1-21](). Core library source files (always compiled).
- [cpp/open3d/core/CMakeLists.txt:24-35](). SYCL files and conditional compilation.
- [cpp/open3d/core/CMakeLists.txt:63-89](). `core_impl` CPU source files.
- [cpp/open3d/core/CMakeLists.txt:91-109](). SYCL kernel implementations (conditional).
- [cpp/open3d/core/CMakeLists.txt:111-140](). CUDA files (conditional).
- [cpp/open3d/core/CMakeLists.txt:142-150](). ISPC files (conditional).

## Summary

The core architecture of Open3D provides a solid foundation for efficient data processing and geometric operations:

1. The **Tensor system** provides a unified interface for data manipulation across different devices
2. The **Device abstraction** allows code to run on CPUs, GPUs, and other accelerators
3. The **Memory management system** efficiently handles allocation and transfer of data
4. The **TensorMap** provides a flexible way to store attributes in geometry classes
5. **Tensor operations** enable efficient computation on tensors
6. The **geometry system** leverages tensors to represent and manipulate geometric data

Together, these components form a powerful foundation that enables Open3D to process 3D data efficiently across different hardware platforms.

Sources:
- [cpp/open3d/CMakeLists.txt:1-26]()
- [cpp/open3d/core/CMakeLists.txt:1-131]()
- [cpp/open3d/core/Tensor.h:31-707]()
- [cpp/open3d/t/geometry/PointCloud.h:31-784]()
- [cpp/open3d/t/geometry/TriangleMesh.h:31-409]()

---

# Page: Tensor System

# Tensor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/open3d/core/CMakeLists.txt](cpp/open3d/core/CMakeLists.txt)
- [cpp/open3d/core/EigenConverter.cpp](cpp/open3d/core/EigenConverter.cpp)
- [cpp/open3d/core/EigenConverter.h](cpp/open3d/core/EigenConverter.h)
- [cpp/open3d/core/Tensor.cpp](cpp/open3d/core/Tensor.cpp)
- [cpp/open3d/core/Tensor.h](cpp/open3d/core/Tensor.h)
- [cpp/pybind/core/core.cpp](cpp/pybind/core/core.cpp)
- [cpp/pybind/core/core.h](cpp/pybind/core/core.h)
- [cpp/pybind/core/size_vector.cpp](cpp/pybind/core/size_vector.cpp)
- [cpp/pybind/core/tensor.cpp](cpp/pybind/core/tensor.cpp)
- [cpp/pybind/pipelines/color_map/color_map.cpp](cpp/pybind/pipelines/color_map/color_map.cpp)
- [cpp/tests/core/EigenConverter.cpp](cpp/tests/core/EigenConverter.cpp)
- [cpp/tests/core/Tensor.cpp](cpp/tests/core/Tensor.cpp)
- [cpp/tests/t/geometry/LineSet.cpp](cpp/tests/t/geometry/LineSet.cpp)
- [python/test/core/test_core.py](python/test/core/test_core.py)

</details>



The Open3D Tensor System provides a unified n-dimensional array abstraction for numerical computation across different hardware devices (CPU, CUDA, SYCL). It serves as the foundation for efficient geometric data processing in Open3D, supporting operations from basic element-wise arithmetic to complex algorithms for 3D data manipulation.

The Tensor System is designed to be hardware-agnostic, allowing algorithms to be written once and executed efficiently on different compute devices.

## Architecture Overview

The Tensor System architecture consists of several core components working together to provide a flexible, hardware-agnostic interface for numerical computation.

```mermaid
classDiagram
    class Tensor {
        +SizeVector shape_
        +SizeVector strides_
        +void* data_ptr_
        +Dtype dtype_
        +shared_ptr~Blob~ blob_
        +Tensor(shape, dtype, device)
        +Reshape(shape) Tensor
        +To(device, dtype) Tensor
        +Add(other) Tensor
        +IndexGet(indices) Tensor
        +begin() Iterator
        +ToDLPack() DLManagedTensor*
    }
    
    class Blob {
        +void* data_ptr_
        +size_t size_
        +Device device_
        +function~void(void*)~ deleter_
        +GetDataPtr() void*
        +GetDevice() Device
    }
    
    class Device {
        +DeviceType type_
        +int device_id_
        +GetType() DeviceType
        +GetID() int
        +ToString() string
    }
    
    class Dtype {
        +DtypeCode dtype_code_
        +int64_t byte_size_
        +ToString() string
        +ByteSize() int64_t
        +FromType~T~() Dtype
    }
    
    class MemoryManager {
        <<static>>
        +Malloc(size, device) void*
        +Free(ptr, device) void
        +Memcpy(dst, dst_device, src, src_device, size) void
        +MemcpyFromHost(dst, dst_device, src, size) void
        +MemcpyToHost(dst, src, src_device, size) void
    }
    
    class AdvancedIndexPreprocessor {
        -Tensor tensor_
        -vector~Tensor~ index_tensors_
        +GetOutputShape() SizeVector
        +GetIndexedShape() SizeVector
    }
    
    Tensor --> Blob : references
    Tensor --> Device : specifies
    Tensor --> Dtype : specifies
    Tensor ..> AdvancedIndexPreprocessor : uses for IndexGet/IndexSet
    Blob --> Device : allocated on
    Blob --> MemoryManager : managed by
```

Sources: [cpp/open3d/core/Tensor.h:30-196](), [cpp/open3d/core/Tensor.cpp:38-108](), [cpp/open3d/core/AdvancedIndexing.h]()

### Core Components

1. **Tensor**: The main class that represents an n-dimensional array. It serves as a "view" of a data Blob with:
   - Shape (dimensions of the array)
   - Strides (steps to navigate between elements)
   - Data pointer (starting memory address)
   - Data type (Dtype)
   - Reference to a memory Blob for memory management

2. **Blob**: Manages the underlying memory buffer with reference counting, enabling multiple Tensors to share the same memory.

3. **Device**: Represents the compute device where tensor data resides (CPU, CUDA, SYCL).

4. **Dtype**: Describes the element data type (e.g., Float32, Int64, Bool).

5. **MemoryManager**: Handles device-specific memory operations like allocation, deallocation, and copying.

Sources: [cpp/open3d/core/Tensor.h:30-67](), [cpp/open3d/core/Blob.h](), [cpp/open3d/core/Device.h](), [cpp/open3d/core/Dtype.h](), [cpp/open3d/core/MemoryManager.h]()

### Memory Management Model

```mermaid
flowchart TD
    subgraph MemorySharingModel["Memory Sharing Model"]
        direction LR
        T1["Tensor A\n(original)"] -->|"owns via\nshared_ptr"| BlobObj["Blob\n{data_ptr_, size_,\ndevice_, deleter_}"]
        T2["Tensor B\n(slice)"] -->|"references\nsame Blob"| BlobObj
        T3["Tensor C\n(view)"] -->|"references\nsame Blob"| BlobObj
    end
    
    subgraph MemoryLayout["Memory Layout"]
        LinearMemory["Linear Memory Buffer\n(contiguous or strided)"] ---|"indexed via"| StrideComputation["offset = sum(index[i] * stride[i])"]
        StrideComputation -->|"enables"| MultiDimAccess["Multi-dimensional Access\nwithout reallocation"]
    end
    
    subgraph BlobLifecycle["Blob Lifecycle"]
        Creation["Blob Creation"] --> RefCount["Reference Counting\n(shared_ptr)"]
        RefCount --> LastRef["Last Reference\nDropped"]
        LastRef --> Deleter["Custom Deleter\nInvoked"]
        Deleter --> MemFree["Memory Freed"]
    end
    
    BlobObj -->|"allocated on"| Device["Device\n(CPU/CUDA/SYCL)"]
    BlobObj -->|"managed by"| MemoryManager["MemoryManager\n::Malloc/Free"]
    LinearMemory -.- BlobObj
```

Sources: [cpp/open3d/core/Tensor.h:94-104](), [cpp/open3d/core/Tensor.cpp:130-172](), [cpp/open3d/core/Blob.h]()

The Tensor system uses a reference-counted memory model with these key characteristics:

1. **Shared Ownership**: Multiple Tensors can share the same memory `Blob` through a `std::shared_ptr<Blob>`. This enables efficient slicing and view operations without copying data.

2. **Custom Deleters**: The `Blob` class supports custom deleters via `std::function<void(void*)>`, enabling:
   - Integration with external memory (e.g., wrapping existing buffers)
   - Custom cleanup logic when memory is freed
   - Support for memory from different allocators

3. **Stride-based Access**: The combination of `shape_`, `strides_`, and `data_ptr_` allows non-contiguous views without additional memory allocation. Element access is computed as: `data_ptr_ + sum(index[i] * stride[i] * dtype_.ByteSize())`.

4. **Device-agnostic Interface**: The `MemoryManager` provides a unified interface for memory operations across CPU, CUDA, and SYCL devices, abstracting device-specific allocation and transfer details.

5. **Automatic Cleanup**: Memory is automatically freed when the last `Tensor` referencing a `Blob` is destroyed, preventing memory leaks while allowing efficient memory sharing.

## Tensor Creation

Tensors can be created in various ways, depending on your specific needs:

```mermaid
flowchart LR
    subgraph "Tensor Creation Methods"
        Constructor["Constructor\nTensor(shape, dtype, device)"]
        FromValues["From Values\nTensor(values, shape, dtype, device)"]
        Factory["Factory Methods\nEmpty, Zeros, Ones, Full"]
        Special["Special Creation\nEye, Arange, Diag"]
        FromNumpy["From NumPy Array\n(Python Interface)"]
        Wrappers["Memory Wrappers\nTensor(data_ptr, dtype, shape, device)"]
    end
    
    Constructor --> Tensor[("Tensor")]
    FromValues --> Tensor
    Factory --> Tensor
    Special --> Tensor
    FromNumpy --> Tensor
    Wrappers --> Tensor
```

Sources: [cpp/open3d/core/Tensor.h:36-172](), [cpp/open3d/core/Tensor.cpp:368-431](), [cpp/pybind/core/tensor.cpp:254-341]()

### Constructors

The Tensor class provides multiple constructors:

1. **Basic constructor**: Creates a contiguous tensor with specified shape, dtype, and device
   ```cpp
   // Create a 2×3 tensor on CPU
   Tensor t({2, 3}, Float32, Device("CPU:0"));
   ```

2. **Value-initialized constructor**: Creates a tensor with specified values
   ```cpp
   // Create a tensor from a vector of values
   std::vector<float> values{0, 1, 2, 3, 4, 5};
   Tensor t(values, {2, 3}, Float32, Device("CPU:0"));
   ```

3. **Wrapper constructor**: Creates a tensor view over existing memory with custom deleter
   ```cpp
   // Create a tensor that references external memory
   // The no-op deleter ensures memory is not freed when tensor is destroyed
   Tensor t(data_ptr, Float32, {2, 3}, {3, 1}, Device("CPU:0"));
   ```

4. **Move constructor**: Takes ownership of memory from `std::vector`
   ```cpp
   // Move data from a vector into a tensor
   // The vector's memory is transferred to the Blob with a custom deleter
   std::vector<float> values{0, 1, 2, 3, 4, 5};
   Tensor t(std::move(values), {2, 3});
   ```
   The move constructor creates a `Blob` with a custom deleter that captures the shared pointer to the vector, ensuring the vector's memory remains valid for the tensor's lifetime.

5. **ReinterpretCast**: Reinterprets tensor data as a different type without copying
   ```cpp
   // Reinterpret Float32 tensor as Int32 (must have same byte size)
   Tensor float_tensor({2, 3}, Float32);
   Tensor int_view = float_tensor.ReinterpretCast(Int32);
   ```

Sources: [cpp/open3d/core/Tensor.h:36-140](), [cpp/open3d/core/Tensor.h:162-173](), [cpp/open3d/core/Tensor.cpp:387-397]()

### Factory Methods

Static methods for common tensor creation patterns:

1. **Empty/Zeros/Ones**: Create uninitialized or initialized tensors
   ```cpp
   // Create a 2×3 tensor filled with zeros on CPU
   Tensor::Zeros({2, 3}, Float32, Device("CPU:0"));
   ```

2. **Full**: Create a tensor filled with a specific value
   ```cpp
   // Create a 2×3 tensor filled with the value 5.0
   Tensor::Full({2, 3}, 5.0, Float32, Device("CPU:0"));
   ```

3. **Special tensors**: Create specialized tensor structures
   ```cpp
   // Create a 3×3 identity matrix
   Tensor::Eye(3, Float32, Device("CPU:0"));
   
   // Create a range tensor from 0 to 9
   Tensor::Arange(0, 10, 1, Int32, Device("CPU:0"));
   ```

Sources: [cpp/open3d/core/Tensor.h:240-320](), [cpp/open3d/core/Tensor.cpp:368-431]()

## Tensor Operations

Open3D's Tensor system supports a comprehensive set of operations for data manipulation:

```mermaid
flowchart TD
    Tensor[("Tensor")] --> ShapeOps["Shape Operations"]
    Tensor --> IndexOps["Indexing Operations"]
    Tensor --> MathOps["Mathematical Operations"]
    Tensor --> DeviceOps["Device Operations"]
    
    subgraph "Shape Operations"
        Reshape["Reshape(shape)"]
        View["View(shape)"]
        Flatten["Flatten(start_dim, end_dim)"]
        Transpose["Transpose(dim0, dim1)"]
        Broadcast["Broadcast(shape)"]
        Expand["Expand(shape)"]
    end
    
    subgraph "Indexing Operations"
        GetItem["GetItem(TensorKey)"]
        Slice["Slice(dim, start, stop, step)"]
        IndexGet["IndexGet(indices)"]
        IndexSet["IndexSet(indices, values)"]
        OperatorBracket["operator[](index)"]
    end
    
    subgraph "Mathematical Operations"
        ElementWise["Element-wise (Add, Sub, Mul, Div)"]
        Reduction["Reduction (Sum, Mean, Min, Max)"]
        LinearAlgebra["Linear Algebra (Matmul, Inverse, Solve)"]
        Unary["Unary Ops (Sqrt, Exp, Log, Abs)"]
    end
    
    subgraph "Device Operations"
        To["To(device, dtype)"]
        Contiguous["Contiguous()"]
        Clone["Clone()"]
    end
```

Sources: [cpp/open3d/core/Tensor.h:355-902](), [cpp/open3d/core/Tensor.cpp:595-902]()

### Shape Manipulation

Operations that change the tensor's shape or view:

1. **Reshape**: Returns a new tensor with the same data but a different shape
   ```cpp
   // Reshape a tensor from shape {6} to {2,3}
   tensor.Reshape({2, 3});
   ```

2. **View**: Creates a new tensor view with a different shape when possible
   ```cpp
   // View a tensor in a new shape - fails if not possible with strides
   tensor.View({2, 3});
   ```

3. **Flatten**: Flattens specified dimensions into a single dimension
   ```cpp
   // Flatten all dimensions
   tensor.Flatten();
   // Flatten only dimensions 1 and 2
   tensor.Flatten(1, 2);
   ```

Sources: [cpp/open3d/core/Tensor.h:436-486](), [cpp/open3d/core/Tensor.cpp:639-687]()

### Indexing and Slicing

Methods for accessing and modifying tensor elements:

1. **Operator[]**: Extracts a slice along the first dimension using `IndexExtract`
   ```cpp
   // Get first row of a 2D tensor
   // Internally calls IndexExtract(0, index)
   tensor[0];
   ```

2. **GetItem**: Python-like indexing with `TensorKey` objects
   ```cpp
   // Get a subset of a tensor (similar to tensor[0:2, 1:3] in Python)
   tensor.GetItem({TensorSlice(0, 2), TensorSlice(1, 3)});
   ```

3. **Slice**: Extracts a slice along a specific dimension
   ```cpp
   // Extract elements 1 to 3 along dimension 0 with step 1
   // Returns a view sharing the same Blob
   tensor.Slice(0, 1, 4, 1);
   ```

4. **Advanced Indexing with IndexGet/IndexSet**: Supports NumPy-style integer array indexing
   ```cpp
   // Advanced indexing using integer tensors
   // Creates a new tensor (not a view)
   Tensor indices = Tensor({0, 2, 4}, {3}, Int64, device);
   Tensor result = tensor.IndexGet({indices});
   
   // Set values using advanced indexing
   Tensor values = Tensor::Ones({3}, Float32, device);
   tensor.IndexSet({indices}, values);
   ```
   
   The `AdvancedIndexPreprocessor` class handles the complex logic for advanced indexing, including:
   - Broadcasting index tensors to compatible shapes
   - Computing output shapes
   - Handling mixed slicing and integer array indexing

5. **Iterator Support**: C++-style iteration over the first dimension
   ```cpp
   // Iterate through rows of a 2D tensor
   for (const Tensor& row : tensor) {
       // Process each row
   }
   // Also supports begin(), end(), cbegin(), cend()
   ```

Sources: [cpp/open3d/core/Tensor.h:325-400](), [cpp/open3d/core/Tensor.cpp:441-588](), [cpp/open3d/core/Tensor.cpp:215-349](), [cpp/open3d/core/AdvancedIndexing.h]()

### Mathematical Operations

Element-wise and reduction operations:

1. **Element-wise**: Basic arithmetic operations
   ```cpp
   // Add two tensors
   tensor1.Add(tensor2);
   // Multiply by a scalar
   tensor.Mul(3.14);
   ```

2. **Reduction**: Operations that reduce dimensions
   ```cpp
   // Sum along dimension 0
   tensor.Sum({0});
   // Mean along dimension 1, keeping dimensions
   tensor.Mean({1}, true);
   ```

3. **Linear Algebra**: Matrix operations
   ```cpp
   // Matrix multiplication
   tensor1.Matmul(tensor2);
   // Matrix inverse
   Tensor::Inverse(matrix);
   ```

Sources: [cpp/open3d/core/Tensor.h:630-805](), [cpp/open3d/core/linalg/Matmul.h](), [cpp/open3d/core/linalg/Inverse.h]()

### Device Transfer

Operations for moving tensors between devices or changing data types:

1. **To**: Transfers a tensor to a different device or converts data type
   ```cpp
   // Move tensor to CUDA device
   tensor.To(Device("CUDA:0"));
   // Convert tensor to Float64 data type
   tensor.To(Float64);
   ```

2. **Contiguous**: Ensures a tensor is stored in contiguous memory
   ```cpp
   // Make tensor contiguous in memory
   tensor.Contiguous();
   ```

Sources: [cpp/open3d/core/Tensor.h:507-525](), [cpp/open3d/core/Tensor.cpp:707-746]()

## Python Interface

The Tensor system is exposed to Python through comprehensive pybind11 bindings that provide seamless interoperability with NumPy and ML frameworks:

```mermaid
flowchart TB
    subgraph CppImplementation["C++ Implementation"]
        CTensor["core::Tensor"]
        TensorFunction["core::TensorFunction"]
        Linalg["core::linalg"]
        DLPackImpl["Open3DDLManagedTensor"]
    end
    
    subgraph PybindLayer["Python Bindings Layer"]
        PyBind["pybind_core_tensor_definitions()"]
        TensorConverter["tensor_converter.cpp\n(PyArrayToTensor,\nTensorToPyArray)"]
        PyTensorFunc["pybind_core_tensor_function_definitions()"]
        PyLinalg["pybind_core_linalg_definitions()"]
    end
    
    subgraph PythonInterface["Python Interface"]
        O3CTensor["o3c.Tensor"]
        TensorOps["Tensor Operations\n(add, reshape, etc.)"]
        LinalgOps["Linear Algebra\n(matmul, inverse, etc.)"]
    end
    
    subgraph ExternalIntegration["External Integration"]
        NumPy["NumPy ndarray"]
        DLPack["DLPack Protocol\n(__dlpack__, from_dlpack)"]
        PyTorch["PyTorch Tensor"]
        TensorFlow["TensorFlow Tensor"]
    end
    
    CTensor --> PyBind
    CTensor --> DLPackImpl
    TensorFunction --> PyTensorFunc
    Linalg --> PyLinalg
    
    PyBind --> O3CTensor
    TensorConverter --> O3CTensor
    PyTensorFunc --> TensorOps
    PyLinalg --> LinalgOps
    
    O3CTensor <-->|"copy or view"| NumPy
    O3CTensor -->|"zero-copy via\n__dlpack__()"| DLPack
    DLPack <-->|"from_dlpack()"| PyTorch
    DLPack <-->|"from_dlpack()"| TensorFlow
```

Sources: [cpp/pybind/core/tensor.cpp:252-1029](), [cpp/pybind/core/core.cpp:39-55](), [cpp/pybind/core/tensor_converter.h](), [cpp/open3d/core/Tensor.cpp:130-213]()

### Creating Tensors in Python

```python
import open3d.core as o3c
import numpy as np

# From shape
t1 = o3c.Tensor.empty((2, 3), dtype=o3c.Float32, device="CPU:0")
t2 = o3c.Tensor.zeros((2, 3), dtype=o3c.Float32, device="CPU:0")
t3 = o3c.Tensor.ones((2, 3), dtype=o3c.Float32, device="CPU:0")

# From numpy array
np_array = np.array([[0, 1, 2], [3, 4, 5]], dtype=np.float32)
t4 = o3c.Tensor(np_array, dtype=o3c.Float32, device="CPU:0")

# From Python lists
t5 = o3c.Tensor([[0, 1, 2], [3, 4, 5]], dtype=o3c.Float32, device="CPU:0")

# Special creation
t6 = o3c.Tensor.eye(3, dtype=o3c.Float32, device="CPU:0")
t7 = o3c.Tensor.arange(0, 10, 1, dtype=o3c.Int64, device="CPU:0")
```

Sources: [cpp/pybind/core/tensor.cpp:260-341](), [python/test/core/test_core.py:70-100]()

### NumPy Interoperability

The Python interface provides bidirectional conversion between Open3D tensors and NumPy arrays:

```python
# Tensor to NumPy (creates a copy)
t = o3c.Tensor([[0, 1, 2], [3, 4, 5]], dtype=o3c.Float32, device="CPU:0")
np_array = t.numpy()  # Calls tensor_converter::TensorToPyArray

# NumPy to Tensor (converts and optionally copies)
np_array = np.array([[0, 1, 2], [3, 4, 5]], dtype=np.float32)
t = o3c.Tensor(np_array, dtype=o3c.Float32, device="CPU:0")

# Preserves special strides and non-contiguous layouts
np_strided = np.random.randint(10, size=(10, 10))[1:10:2, 1:10:3].T
t_strided = o3c.Tensor(np_strided, dtype=o3c.Int32, device="CPU:0")
```

Sources: [cpp/pybind/core/tensor.cpp:316-329](), [cpp/pybind/core/tensor_converter.h](), [python/test/core/test_core.py:131-164]()

### DLPack Protocol for Zero-Copy Exchange

Open3D implements the DLPack protocol for zero-copy tensor exchange with PyTorch, TensorFlow, and other frameworks:

```python
import torch
import tensorflow as tf

# Open3D to PyTorch (zero-copy)
o3d_tensor = o3c.Tensor([[1, 2, 3]], dtype=o3c.Float32, device="CUDA:0")
torch_tensor = torch.from_dlpack(o3d_tensor)  # Shares memory

# PyTorch to Open3D (zero-copy)
torch_tensor = torch.tensor([[4, 5, 6]], device='cuda:0')
o3d_tensor = o3c.Tensor.from_dlpack(torch_tensor)  # Shares memory

# TensorFlow interop (zero-copy when possible)
tf_tensor = tf.experimental.dlpack.from_dlpack(o3d_tensor)
```

**Implementation Details**:
- `Tensor.__dlpack__()` creates a `DLManagedTensor` or `DLManagedTensorVersioned` capsule
- The `Open3DDLManagedTensor` class manages the lifecycle and deleter
- Device mapping: CPU → kDLCPU, CUDA:n → kDLCUDA, SYCL:n → kDLOneAPI
- The DLPack capsule holds a reference to the original Blob, preventing premature deallocation

Sources: [cpp/open3d/core/Tensor.cpp:130-213](), [cpp/pybind/core/tensor.cpp:379-423](), [cpp/open3d/core/DLPack.h]()

## Performance Considerations

### Memory Layout and Optimization

```mermaid
flowchart TD
    subgraph MemoryLayout["Memory Layout Impact"]
        ContiguousCheck["IsContiguous()"] -->|"true"| FastPath["Fast Operations\n(vectorized, cache-friendly)"]
        ContiguousCheck -->|"false"| SlowPath["Strided Access\n(may be slower)"]
        SlowPath -->|"call"| MakeContiguous["Contiguous()\n(copies data)"]
        MakeContiguous --> FastPath
    end
    
    subgraph DeviceOperations["Device Operations"]
        CPUOps["CPU Operations\n(multi-threaded)"]
        CUDAOps["CUDA Operations\n(GPU kernels)"] -->|"requires"| Transfer["Device Transfer\nMemoryManager::Memcpy"]
        SYCLOps["SYCL Operations\n(portable acceleration)"] -->|"requires"| Transfer
        Transfer -->|"creates"| Overhead["Memory Copy Overhead"]
    end
    
    subgraph OptimizationStrategies["Optimization Strategies"]
        MinimizeCopies["1. Minimize To() calls\nbetween devices"]
        UseViews["2. Prefer Slice(), View()\nover Reshape()"]
        Preprocess["3. Process data on\ntarget device"]
        BatchOps["4. Batch operations to\nreduce kernel launches"]
        CheckContiguous["5. Check IsContiguous()\nbefore critical ops"]
    end
    
    Overhead -.->|"avoid"| MinimizeCopies
    SlowPath -.->|"use"| UseViews
    Transfer -.->|"reduce"| Preprocess
    CUDAOps -.->|"optimize"| BatchOps
    MakeContiguous -.->|"when needed"| CheckContiguous
```

Sources: [cpp/open3d/core/Tensor.cpp:771-777](), [cpp/open3d/core/Tensor.h:500-525](), [cpp/open3d/core/MemoryManager.h]()

### Key Performance Factors

1. **Contiguous vs. Non-contiguous Tensors**:
   - **Contiguous layout**: Elements stored sequentially in row-major order with default strides
   - **Check**: Use `IsContiguous()` to test layout before performance-critical operations
   - **Fix**: Call `Contiguous()` to create a contiguous copy when needed
   - **Impact**: Contiguous access enables vectorization, better cache utilization, and faster device transfers
   - **Views**: Operations like `Slice()`, `Transpose()`, and `Permute()` may create non-contiguous views

2. **Memory Copies and Device Transfers**:
   - **Implicit copies**: `To(device)` copies data when moving between devices
   - **Explicit control**: Use `copy=false` parameter to avoid unnecessary copies on same device
   - **Zero-copy views**: `Slice()`, `View()`, and `Expand()` create views sharing the same Blob
   - **Copy-required**: `Reshape()` may copy if striding is incompatible; use `View()` to guarantee no copy or fail
   - **Device transfer cost**: CPU↔GPU transfers can be expensive; batch operations to minimize transfers

3. **Device-specific Kernel Implementations**:
   - **CPU**: Multi-threaded kernels in `kernel/*CPU.cpp` files using TBB or OpenMP
   - **CUDA**: GPU-accelerated kernels in `kernel/*CUDA.cu` files with optimized grid/block configurations
   - **SYCL**: Cross-vendor acceleration in `kernel/*SYCL.cpp` files supporting Intel GPUs and other devices
   - **Dispatching**: Runtime dispatch selects appropriate implementation via `DISPATCH_DTYPE_TO_TEMPLATE`

4. **Data Type Selection**:
   - **Float32 vs Float64**: Float32 typically 2x faster on GPUs and uses half the memory
   - **Integer types**: Smaller types (Int32 vs Int64) reduce memory bandwidth
   - **Boolean**: Stored as uint8_t, not single bit; use for masks and logical operations
   - **Type dispatch**: Operations are specialized for each dtype via template instantiation

5. **Advanced Indexing Performance**:
   - **Simple indexing**: `operator[]`, `Slice()` are constant time (create views)
   - **Advanced indexing**: `IndexGet()`, `IndexSet()` create new tensors and are O(n) operations
   - **Preprocessor overhead**: `AdvancedIndexPreprocessor` handles broadcasting, which adds overhead
   - **Optimization**: Prefer simple slicing over integer array indexing when possible

Sources: [cpp/open3d/core/Tensor.cpp:771-777](), [cpp/open3d/core/Tensor.cpp:752-759](), [cpp/open3d/core/CMakeLists.txt:66-140](), [cpp/open3d/core/Dispatch.h]()

## Integration with Open3D Systems

The Tensor system serves as a foundation for other Open3D components:

```mermaid
flowchart TD
    TensorSystem["core::Tensor"] -->|"foundation for"| GeometryT["t::geometry"]
    TensorSystem -->|"powers"| NN["core::nns"]
    TensorSystem -->|"supports"| IO["t::io"]
    TensorSystem -->|"enables"| Pipelines["t::pipelines"]
    
    subgraph "Geometry Processing"
        GeometryT -->|"implements"| PointCloudT["t::geometry::PointCloud"]
        GeometryT -->|"implements"| TriangleMeshT["t::geometry::TriangleMesh"]
        GeometryT -->|"implements"| LineSetT["t::geometry::LineSet"]
        GeometryT -->|"implements"| ImageT["t::geometry::Image"]
    end
    
    subgraph "Algorithms"
        NN -->|"used in"| Registration["t::pipelines::registration"]
        NN -->|"used in"| Reconstruction["t::pipelines::reconstruction"]
        NN -->|"used in"| Processing["t::pipelines::pointcloud"]
    end
    
    subgraph "Visualization"
        TensorSystem -->|"supports"| Rendering["visualization::rendering"]
        Rendering -->|"uses"| TensorVis["t::geometry visualization"]
    end
```

Sources: [cpp/open3d/CMakeLists.txt:60-77](), [cpp/open3d/core/CMakeLists.txt:1-36](), [cpp/open3d/visualization/CMakeLists.txt:1-50]()

The Tensor system powers both legacy and modern geometry processing pipelines in Open3D:

1. **Tensor-based Geometry**: Modern geometry types in the `t::geometry` namespace that use tensors as their underlying data structure
   - `t::geometry::PointCloud`: Point cloud representation using tensors
   - `t::geometry::TriangleMesh`: Mesh representation using tensors
   - `t::geometry::Image`: Image representation using tensors

2. **Algorithms**: Implementations that leverage tensor operations for:
   - Registration (ICP, colored ICP)
   - Surface reconstruction
   - Filtering and downsampling
   - Feature extraction

3. **Performance-critical Operations**:
   - Nearest neighbor search
   - Raycasting
   - Spatial indexing

4. **I/O Operations**:
   - Reading and writing point clouds, meshes, and other 3D data
   - Conversion between different formats
   - Serialization/deserialization

Sources: [cpp/open3d/t/geometry/PointCloud.h](), [cpp/open3d/t/geometry/TriangleMesh.h](), [cpp/open3d/t/io/PointCloudIO.h](), [cpp/open3d/t/pipelines/registration/Registration.h]()

## Implementation Details

### Dispatching System

The Tensor system uses a dispatching mechanism to route operations to the appropriate device-specific implementation:

```mermaid
flowchart TD
    TensorOp["Tensor Operation"] -->|"dispatch on"| DeviceCheck["Device Type Check"]
    DeviceCheck -->|"CPU"| CPUKernel["CPU Kernel Implementation"]
    DeviceCheck -->|"CUDA"| CUDAKernel["CUDA Kernel Implementation"]
    DeviceCheck -->|"SYCL"| SYCLKernel["SYCL Kernel Implementation"]
    
    CPUKernel -->|"dispatch on"| DtypeCheck1["Dtype Check"]
    CUDAKernel -->|"dispatch on"| DtypeCheck2["Dtype Check"]
    SYCLKernel -->|"dispatch on"| DtypeCheck3["Dtype Check"]
    
    DtypeCheck1 -->|"Int32"| Int32Impl["Int32 CPU Implementation"]
    DtypeCheck1 -->|"Float32"| Float32Impl["Float32 CPU Implementation"]
    DtypeCheck1 -->|"..."| OtherImpl["Other CPU Implementations"]
```

Sources: [cpp/open3d/core/Dispatch.h](), [cpp/open3d/core/kernel/Kernel.cpp]()

The implementation is organized into:
- Generic template-based operation definitions
- Device-specific kernel implementations (CPU, CUDA, SYCL)
- Data type specializations for numerical operations
- Dispatching mechanisms to select the appropriate implementation at runtime

### Device-Specific Kernels

Each operation in the Tensor system has implementations specific to different devices, organized in a clear file structure:

#### Kernel Organization

```mermaid
flowchart TB
    subgraph KernelStructure["Kernel Implementation Structure"]
        GenericOp["Generic Operation Interface\n(e.g., kernel/BinaryEW.h)"]
        DispatchFunc["Dispatch Function\n(kernel/BinaryEW.cpp)"]
        
        subgraph DeviceImplementations["Device-Specific Implementations"]
            CPUImpl["CPU Implementation\nkernel/BinaryEWCPU.cpp\n(Multi-threaded, TBB/OpenMP)"]
            CUDAImpl["CUDA Implementation\nkernel/BinaryEWCUDA.cu\n(CUDA kernels)"]
            SYCLImpl["SYCL Implementation\nkernel/BinaryEWSYCL.cpp\n(Portable kernels)"]
        end
        
        GenericOp --> DispatchFunc
        DispatchFunc -->|"DISPATCH_DTYPE_TO_TEMPLATE"| CPUImpl
        DispatchFunc -->|"device.IsCUDA()"| CUDAImpl
        DispatchFunc -->|"device.IsSYCL()"| SYCLImpl
        
        CPUImpl -->|"compiled by"| CPPCompiler["C++ Compiler\n(g++, clang++)"]
        CUDAImpl -->|"compiled by"| NVCCCompiler["NVCC\n(NVIDIA CUDA)"]
        SYCLImpl -->|"compiled by"| SYCLCompiler["DPC++ Compiler\n(Intel oneAPI)"]
    end
    
    subgraph BuildSystem["CMake Build Configuration"]
        CoreTarget["core (library)"]
        CoreImplTarget["core_impl (library)"]
        
        GenericSrc["Generic sources\nkernel/BinaryEW.cpp"]
        CPUSrc["CPU sources\nkernel/BinaryEWCPU.cpp"]
        CUDASrc["CUDA sources\nkernel/BinaryEWCUDA.cu"]
        SYCLSrc["SYCL sources\nkernel/BinaryEWSYCL.cpp"]
        
        CoreTarget --> GenericSrc
        CoreImplTarget --> CPUSrc
        CoreImplTarget --> CUDASrc
        CoreImplTarget --> SYCLSrc
    end
```

Sources: [cpp/open3d/core/CMakeLists.txt:1-165](), [cpp/open3d/core/kernel/Kernel.h]()

#### Kernel File Structure

The codebase follows a consistent naming pattern for device-specific kernels:

| Operation Type | Generic | CPU | CUDA | SYCL |
|---------------|---------|-----|------|------|
| Element-wise Binary | `kernel/BinaryEW.cpp` | `kernel/BinaryEWCPU.cpp` | `kernel/BinaryEWCUDA.cu` | `kernel/BinaryEWSYCL.cpp` |
| Element-wise Unary | `kernel/UnaryEW.cpp` | `kernel/UnaryEWCPU.cpp` | `kernel/UnaryEWCUDA.cu` | `kernel/UnaryEWSYCL.cpp` |
| Reduction | `kernel/Reduction.cpp` | `kernel/ReductionCPU.cpp` | `kernel/ReductionCUDA.cu` | `kernel/ReductionSYCL.cpp` |
| Index Operations | `kernel/IndexGetSet.cpp` | `kernel/IndexGetSetCPU.cpp` | `kernel/IndexGetSetCUDA.cu` | `kernel/IndexGetSetSYCL.cpp` |
| Arange | `kernel/Arange.cpp` | `kernel/ArangeCPU.cpp` | `kernel/ArangeCUDA.cu` | `kernel/ArangeSYCL.cpp` |
| NonZero | `kernel/NonZero.cpp` | `kernel/NonZeroCPU.cpp` | `kernel/NonZeroCUDA.cu` | `kernel/NonZeroSYCL.cpp` |

Sources: [cpp/open3d/core/CMakeLists.txt:66-140]()

#### Device Dispatch Mechanism

Runtime dispatch selects the appropriate kernel implementation:

1. **Device Check**: The operation first checks the tensor's device using `GetDevice().GetType()`
2. **Dtype Dispatch**: Uses `DISPATCH_DTYPE_TO_TEMPLATE` macro to instantiate the appropriate template for the tensor's dtype
3. **Kernel Launch**: Calls the device-specific kernel implementation (CPU function, CUDA kernel, or SYCL kernel)

Example dispatch pattern from `kernel/BinaryEW.cpp`:
```cpp
void BinaryEW(const Tensor& lhs, const Tensor& rhs, Tensor& dst, BinaryEWOpCode op_code) {
    // Device-specific dispatch
    Device device = lhs.GetDevice();
    if (device.IsCUDA()) {
        BinaryEWCUDA(lhs, rhs, dst, op_code);
    } else if (device.IsSYCL()) {
        BinaryEWSYCL(lhs, rhs, dst, op_code);
    } else {
        BinaryEWCPU(lhs, rhs, dst, op_code);
    }
}
```

Sources: [cpp/open3d/core/kernel/BinaryEW.cpp](), [cpp/open3d/core/Dispatch.h]()

## Conclusion

The Open3D Tensor System provides a powerful foundation for numerical computing with n-dimensional arrays. With its unified API across different hardware devices, comprehensive operation set, and integration with other Open3D components, it enables efficient processing of 3D data for a wide range of applications. The system's design emphasizes performance, flexibility, and interoperability, making it a core component of the Open3D library.

---

# Page: Device Management & Backend Selection

# Device Management & Backend Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/filament/filament_build.cmake](3rdparty/filament/filament_build.cmake)
- [3rdparty/filament/filament_download.cmake](3rdparty/filament/filament_download.cmake)
- [3rdparty/openblas/openblas.cmake](3rdparty/openblas/openblas.cmake)
- [cpp/open3d/core/CMakeLists.txt](cpp/open3d/core/CMakeLists.txt)
- [cpp/open3d/core/EigenConverter.cpp](cpp/open3d/core/EigenConverter.cpp)
- [cpp/open3d/core/EigenConverter.h](cpp/open3d/core/EigenConverter.h)
- [cpp/open3d/core/Tensor.cpp](cpp/open3d/core/Tensor.cpp)
- [cpp/open3d/core/Tensor.h](cpp/open3d/core/Tensor.h)
- [cpp/open3d/ml/pytorch/CMakeLists.txt](cpp/open3d/ml/pytorch/CMakeLists.txt)
- [cpp/open3d/ml/tensorflow/CMakeLists.txt](cpp/open3d/ml/tensorflow/CMakeLists.txt)
- [cpp/open3d/visualization/rendering/filament/FilamentEngine.cpp](cpp/open3d/visualization/rendering/filament/FilamentEngine.cpp)
- [cpp/open3d/visualization/rendering/filament/FilamentEngine.h](cpp/open3d/visualization/rendering/filament/FilamentEngine.h)
- [cpp/pybind/core/core.cpp](cpp/pybind/core/core.cpp)
- [cpp/pybind/core/core.h](cpp/pybind/core/core.h)
- [cpp/pybind/core/size_vector.cpp](cpp/pybind/core/size_vector.cpp)
- [cpp/pybind/core/tensor.cpp](cpp/pybind/core/tensor.cpp)
- [cpp/pybind/make_python_package.cmake](cpp/pybind/make_python_package.cmake)
- [cpp/pybind/pipelines/color_map/color_map.cpp](cpp/pybind/pipelines/color_map/color_map.cpp)
- [cpp/tests/core/EigenConverter.cpp](cpp/tests/core/EigenConverter.cpp)
- [cpp/tests/core/Tensor.cpp](cpp/tests/core/Tensor.cpp)
- [cpp/tests/t/geometry/LineSet.cpp](cpp/tests/t/geometry/LineSet.cpp)
- [python/open3d/__init__.py](python/open3d/__init__.py)
- [python/test/core/test_core.py](python/test/core/test_core.py)
- [util/install_deps_ubuntu.sh](util/install_deps_ubuntu.sh)

</details>



## Purpose and Scope

This page documents how Open3D manages computational devices (CPU, CUDA, SYCL) and rendering backends at both compile-time and runtime. It covers:

- Device abstraction and the `Device` class
- Python-level backend selection during package import
- Device-aware tensor operations and memory management
- Build configuration for enabling different backends
- Rendering backend selection for visualization

For information about the Tensor system that uses these devices, see [Tensor System](#3.1). For visualization rendering details, see [Rendering Pipeline with Filament](#5.3).

---

## Device Architecture Overview

Open3D provides a unified device abstraction that allows operations to execute on different computational backends without code changes. The system supports three primary device types: CPU, CUDA (NVIDIA GPUs), and SYCL (Intel GPUs and accelerators).

```mermaid
graph TB
    subgraph "User Code"
        PY[Python Code<br/>o3c.Tensor creation]
        CPP[C++ Code<br/>core::Tensor creation]
    end
    
    subgraph "Device Abstraction Layer"
        DEV["Device Class<br/>(Device.h/Device.cpp)"]
        DTYPE["Dtype Class<br/>Type system"]
    end
    
    subgraph "Backend Selection"
        PYINIT["__init__.py<br/>Runtime detection<br/>Lines 33-98"]
        BUILD["CMake Build Config<br/>BUILD_CUDA_MODULE<br/>BUILD_SYCL_MODULE"]
    end
    
    subgraph "Computational Backends"
        CPU_MM["MemoryManagerCPU<br/>CPU memory ops"]
        CUDA_MM["MemoryManagerCUDA<br/>GPU memory ops"]
        SYCL_MM["MemoryManagerSYCL<br/>SYCL memory ops"]
    end
    
    subgraph "Rendering Backends"
        FILAMENT["FilamentEngine<br/>Backend selection"]
        OPENGL["OpenGL"]
        VULKAN["Vulkan"]
        METAL["Metal"]
    end
    
    PY --> PYINIT
    PY --> DEV
    CPP --> DEV
    
    PYINIT --> CPU_MM
    PYINIT --> CUDA_MM
    
    BUILD --> CPU_MM
    BUILD --> CUDA_MM
    BUILD --> SYCL_MM
    
    DEV --> CPU_MM
    DEV --> CUDA_MM
    DEV --> SYCL_MM
    
    FILAMENT --> OPENGL
    FILAMENT --> VULKAN
    FILAMENT --> METAL
    
    DEV -.-> DTYPE
```

**Diagram: Device Management Architecture**

Sources: [python/open3d/__init__.py:33-98](), [cpp/open3d/core/Device.h](), [cpp/open3d/core/CMakeLists.txt]()

---

## Device Class and API

The `core::Device` class provides the primary interface for specifying where tensors and operations should execute. Each device has a type and an ID for multi-device scenarios.

### Device Type Enumeration

| Device Type | Description | Build Flag Required |
|------------|-------------|---------------------|
| `CPU` | Standard CPU execution | Always available |
| `CUDA` | NVIDIA GPU via CUDA | `BUILD_CUDA_MODULE=ON` |
| `SYCL` | Intel GPUs/accelerators via SYCL | `BUILD_SYCL_MODULE=ON` |

### Device Construction and Usage

```python
# Python API
import open3d.core as o3c

# Default CPU device
device_cpu = o3c.Device("CPU:0")

# CUDA device (if available)
device_cuda = o3c.Device("CUDA:0")

# SYCL device (if available)
device_sycl = o3c.Device("SYCL:0")

# Create tensor on specific device
tensor = o3c.Tensor([[1, 2], [3, 4]], dtype=o3c.float32, device=device_cuda)
```

```cpp
// C++ API
core::Device device_cpu("CPU:0");
core::Device device_cuda("CUDA", 1);  // CUDA device 1

// Create tensor on device
core::Tensor tensor({2, 3}, core::Float32, device_cuda);
```

The `Device` class implementation includes:
- Device type enumeration: [cpp/open3d/core/Device.h:18-23]()
- String parsing constructors: [cpp/open3d/core/Device.cpp:28-52]()
- Device comparison operators: [cpp/open3d/core/Device.h:80-86]()

Sources: [cpp/open3d/core/Device.h](), [cpp/open3d/core/Device.cpp](), [python/test/core/test_core.py:112-129]()

---

## Python Backend Selection at Import Time

Open3D performs automatic backend detection and selection when the Python package is imported. This process determines whether to load CPU-only or CUDA-enabled bindings.

```mermaid
flowchart TD
    START["import open3d"]
    CHECK_BUILD["Check _build_config<br/>BUILD_CUDA_MODULE"]
    
    BUILD_TRUE{{"BUILD_CUDA_MODULE<br/>== True?"}}
    
    LOAD_CPU["Load CPU pybind<br/>cpu/pybind*.so<br/>Lines 37-38"]
    
    CHECK_LIB{{"CUDA pybind<br/>library exists?"}}
    
    CHECK_DEVICES["Call open3d_core_cuda_device_count()<br/>Line 65"]
    
    DEVICE_COUNT{{"CUDA device<br/>count > 0?"}}
    
    LOAD_CUDA["Import from open3d.cuda.pybind<br/>Lines 66-76<br/>__DEVICE_API__ = 'cuda'"]
    
    LOAD_CPU_FALLBACK["Import from open3d.cpu.pybind<br/>Lines 100-110<br/>__DEVICE_API__ = 'cpu'"]
    
    WARN_NO_LIB["Warning:<br/>CUDA pybind not found<br/>Lines 91-97"]
    
    WARN_NO_DEV["Warning:<br/>No CUDA devices found<br/>Lines 80-85"]
    
    WARN_ERROR["Warning:<br/>CUDA load error<br/>Lines 86-90"]
    
    END["Package ready"]
    
    START --> CHECK_BUILD
    CHECK_BUILD --> BUILD_TRUE
    
    BUILD_TRUE -->|Yes| LOAD_CPU
    BUILD_TRUE -->|No| LOAD_CPU_FALLBACK
    
    LOAD_CPU --> CHECK_LIB
    
    CHECK_LIB -->|Not found| WARN_NO_LIB
    CHECK_LIB -->|Found| CHECK_DEVICES
    
    CHECK_DEVICES --> DEVICE_COUNT
    
    DEVICE_COUNT -->|Yes| LOAD_CUDA
    DEVICE_COUNT -->|No| WARN_NO_DEV
    
    WARN_NO_LIB --> LOAD_CPU_FALLBACK
    WARN_NO_DEV --> LOAD_CPU_FALLBACK
    
    CHECK_DEVICES -.->|OSError| WARN_ERROR
    WARN_ERROR --> LOAD_CPU_FALLBACK
    
    LOAD_CUDA --> END
    LOAD_CPU_FALLBACK --> END
```

**Diagram: Python Backend Selection Flow**

### Implementation Details

The backend selection logic is implemented in [python/open3d/__init__.py:33-110](). Key steps:

1. **Build Configuration Check** (Line 34): Reads `_build_config["BUILD_CUDA_MODULE"]` to determine if CUDA support was compiled.

2. **CPU Pybind Preloading** (Lines 37-38): Loads CPU bindings first using `CDLL()` to resolve shared symbols before CUDA bindings.

3. **CUDA Library Detection** (Lines 63-64): Attempts to find and load `cuda/pybind*.so` or equivalent.

4. **CUDA Device Count Check** (Line 65): Calls `open3d_core_cuda_device_count()` to verify available CUDA devices.

5. **Selective Import** (Lines 66-76 or 100-110): Imports either `open3d.cuda.pybind` or `open3d.cpu.pybind` modules.

6. **Global State** (Lines 33, 78, 99): Sets `__DEVICE_API__` to `"cuda"` or `"cpu"` for introspection.

### Windows CUDA Path Handling

On Windows (Python 3.8+), the system explicitly adds CUDA bin directories to the DLL search path:

```python
# Lines 47-59
if sys.platform == "win32" and sys.version_info >= (3, 8):
    cuda_bin_path = None
    for path in os.environ['PATH'].split(';'):
        if re.search(r'cuda.*bin', path, re.IGNORECASE):
            cuda_bin_path = path
            break
    if cuda_bin_path:
        os.add_dll_directory(cuda_bin_path)
```

This workaround is necessary because Python 3.8+ no longer uses the PATH environment variable for DLL loading.

Sources: [python/open3d/__init__.py:33-110](), [python/open3d/_build_config.py]()

---

## Device Management in Tensor Operations

Tensors maintain device affinity and support cross-device operations with automatic data transfer when needed.

### Tensor Creation with Device Specification

```python
import open3d.core as o3c

# Create tensors on different devices
cpu_tensor = o3c.Tensor([1, 2, 3], device=o3c.Device("CPU:0"))
cuda_tensor = o3c.Tensor([1, 2, 3], device=o3c.Device("CUDA:0"))

# Tensors remember their device
print(cpu_tensor.device)   # CPU:0
print(cuda_tensor.device)  # CUDA:0
```

The Tensor constructor accepts device parameters at [cpp/open3d/core/Tensor.h:37-46]() and [cpp/pybind/core/tensor.cpp:316-329]().

### Device Transfer Operations

The `Tensor::To()` method family handles device and dtype conversions:

| Method | Purpose | Copy Behavior |
|--------|---------|---------------|
| `To(Device)` | Transfer to different device | Copies if device differs |
| `To(Dtype)` | Convert data type | Copies if dtype differs |
| `To(Device, Dtype)` | Combined transfer and conversion | Optimized chained operation |
| `Clone()` | Explicit copy | Always copies |

Implementation at [cpp/open3d/core/Tensor.cpp:738-767]():

```cpp
Tensor Tensor::To(const Device& device, bool copy /*= false*/) const {
    if (!copy && GetDevice() == device) {
        return *this;  // No-op if already on target device
    }
    Tensor dst_tensor(shape_, dtype_, device);
    kernel::Copy(*this, dst_tensor);  // Cross-device copy
    return dst_tensor;
}
```

### Device-Specific Memory Management

Each device type has its own memory manager implementing the `MemoryManager` interface:

```mermaid
classDiagram
    class MemoryManager {
        <<interface>>
        +Malloc(size, device) void*
        +Free(ptr, device)
        +Memcpy(dst, src, size)
        +MemcpyToHost(dst, src, device, size)
        +MemcpyFromHost(dst, src, device, size)
    }
    
    class MemoryManagerCPU {
        +Malloc() void*
        +Free() void
        +Uses standard malloc/free
    }
    
    class MemoryManagerCUDA {
        +Malloc() void*
        +Free() void
        +Uses cudaMalloc/cudaFree
        +Handles cudaMemcpy variants
    }
    
    class MemoryManagerSYCL {
        +Malloc() void*
        +Free() void
        +Uses SYCL unified_alloc
        +Manages SYCL queues
    }
    
    class MemoryManagerCached {
        +Wraps base managers
        +Implements caching pool
        +Reduces allocation overhead
    }
    
    MemoryManager <|-- MemoryManagerCPU
    MemoryManager <|-- MemoryManagerCUDA
    MemoryManager <|-- MemoryManagerSYCL
    MemoryManager <|-- MemoryManagerCached
```

**Diagram: Memory Manager Hierarchy**

Each memory manager is responsible for:
- Device-specific allocation: [cpp/open3d/core/MemoryManagerCPU.cpp](), [cpp/open3d/core/MemoryManagerCUDA.cpp](), [cpp/open3d/core/MemoryManagerSYCL.cpp]()
- Cross-device memory transfers
- Device synchronization when needed
- Cached memory pool management (optional): [cpp/open3d/core/MemoryManagerCached.cpp]()

Sources: [cpp/open3d/core/Tensor.cpp:738-777](), [cpp/open3d/core/MemoryManager.h](), [cpp/open3d/core/MemoryManagerCPU.cpp](), [cpp/open3d/core/MemoryManagerCUDA.cpp]()

---

## DLPack Device Interoperability

Open3D supports the DLPack protocol for zero-copy tensor exchange with other frameworks (PyTorch, TensorFlow, JAX). Device information is preserved through DLPack's device enumeration.

### Device Type Mapping

```mermaid
graph LR
    subgraph "Open3D Device Types"
        O3D_CPU["Device::DeviceType::CPU"]
        O3D_CUDA["Device::DeviceType::CUDA"]
        O3D_SYCL["Device::DeviceType::SYCL"]
    end
    
    subgraph "DLPack Device Types"
        DL_CPU["DLDeviceType::kDLCPU"]
        DL_CUDA["DLDeviceType::kDLCUDA"]
        DL_ONEAPI["DLDeviceType::kDLOneAPI"]
    end
    
    O3D_CPU <--> DL_CPU
    O3D_CUDA <--> DL_CUDA
    O3D_SYCL <--> DL_ONEAPI
```

**Diagram: DLPack Device Type Mapping**

Implementation of device conversion at [cpp/open3d/core/Tensor.cpp:186-205]():

```cpp
static DLDevice getDLPackDevice(const Tensor& o3d_tensor) {
    DLDeviceType dl_device_type;
    Device device = o3d_tensor.GetDevice();
    switch (device.GetType()) {
        case Device::DeviceType::CPU:
            dl_device_type = DLDeviceType::kDLCPU;
            break;
        case Device::DeviceType::CUDA:
            dl_device_type = DLDeviceType::kDLCUDA;
            break;
        case Device::DeviceType::SYCL:
            dl_device_type = DLDeviceType::kDLOneAPI;
            break;
        // ...
    }
    return DLDevice{dl_device_type, device.GetID()};
}
```

Python bindings expose DLPack device types at [cpp/pybind/core/tensor.cpp:258-269]() and handle device-aware conversions at [cpp/pybind/core/tensor.cpp:273-310]().

Sources: [cpp/open3d/core/Tensor.cpp:186-210](), [cpp/pybind/core/tensor.cpp:258-310](), [cpp/open3d/core/DLPack.h]()

---

## Build-Time Configuration

Device backends are controlled through CMake configuration flags that determine which code paths are compiled.

### CMake Configuration Flags

| Flag | Default | Effect |
|------|---------|--------|
| `BUILD_CUDA_MODULE` | `OFF` | Enables CUDA device support |
| `BUILD_SYCL_MODULE` | `OFF` | Enables SYCL device support |
| `STATIC_WINDOWS_RUNTIME` | `OFF` | Static vs dynamic CRT on Windows |

### Conditional Compilation Structure

The core module's CMakeLists.txt shows the compilation strategy:

```cmake
# Always compile base files
target_sources(core PRIVATE
    Device.cpp
    Tensor.cpp
    MemoryManager.cpp
    MemoryManagerCPU.cpp
    ...
)

# SYCL files compiled regardless of BUILD_SYCL_MODULE
open3d_sycl_target_sources(core PRIVATE
    EigenConverter.cpp
    SYCLUtils.cpp
)

# SYCL-specific files only when enabled
if (BUILD_SYCL_MODULE)
    open3d_sycl_target_sources(core PRIVATE
        MemoryManagerSYCL.cpp
        SYCLContext.cpp
    )
endif()

# CUDA files only when enabled
if (BUILD_CUDA_MODULE)
    target_sources(core PRIVATE
        MemoryManagerCUDA.cpp
    )
    target_sources(core_impl PRIVATE
        kernel/UnaryEWCUDA.cu
        kernel/BinaryEWCUDA.cu
        ...
    )
endif()
```

The structure at [cpp/open3d/core/CMakeLists.txt:1-166]() separates:
- **Core module**: Always-compiled device-agnostic code
- **Core impl module**: Backend-specific implementations
- **Conditional sources**: Device-specific implementations added based on flags

### Preprocessor Macros

Device availability is checked at runtime using preprocessor macros set during compilation:

```cpp
#ifdef BUILD_CUDA_MODULE
    // CUDA-specific code paths
#endif

#ifdef BUILD_SYCL_MODULE
    // SYCL-specific code paths
#endif
```

These macros gate:
- Memory manager initialization
- Kernel dispatch logic
- Device enumeration
- Backend-specific optimizations

Sources: [cpp/open3d/core/CMakeLists.txt:1-166](), [cpp/open3d/ml/pytorch/CMakeLists.txt:1-15](), [cpp/open3d/ml/tensorflow/CMakeLists.txt:1-15]()

---

## Machine Learning Operations Device Selection

PyTorch and TensorFlow operations follow a similar device selection pattern with architecture-specific output directories.

### PyTorch Ops Device Configuration

```mermaid
graph TB
    subgraph "Build Configuration"
        CMAKE_TORCH["PyTorch CMakeLists.txt"]
        CUDA_FLAG["BUILD_CUDA_MODULE"]
    end
    
    subgraph "Source Files"
        CPU_SRC["*.cpp files<br/>CPU implementations"]
        CUDA_SRC["*.cu files<br/>CUDA kernels"]
    end
    
    subgraph "Compilation"
        TORCH_LIB["open3d_torch_ops.so/dll"]
    end
    
    subgraph "Output Directory Structure"
        CPU_DIR["lib/cpu/open3d_torch_ops.so"]
        CUDA_DIR["lib/cuda/open3d_torch_ops.so"]
    end
    
    CMAKE_TORCH --> CUDA_FLAG
    CUDA_FLAG -->|ON| CUDA_SRC
    CUDA_FLAG -->|Always| CPU_SRC
    
    CPU_SRC --> TORCH_LIB
    CUDA_SRC --> TORCH_LIB
    
    TORCH_LIB -->|CPU build| CPU_DIR
    TORCH_LIB -->|CUDA build| CUDA_DIR
```

**Diagram: PyTorch Ops Device Build Structure**

The output directory is set at [cpp/open3d/ml/pytorch/CMakeLists.txt:120-127]():

```cmake
# Set output directory according to architecture (cpu/cuda)
get_target_property(TORCH_OPS_DIR open3d_torch_ops LIBRARY_OUTPUT_DIRECTORY)
set(TORCH_OPS_ARCH_DIR
    "${TORCH_OPS_DIR}/$<IF:$<BOOL:${BUILD_CUDA_MODULE}>,cuda,cpu>")
set_target_properties(open3d_torch_ops PROPERTIES
    LIBRARY_OUTPUT_DIRECTORY "${TORCH_OPS_ARCH_DIR}"
    ...)
```

This creates parallel directory structures:
- `open3d/cpu/open3d_torch_ops.so` - CPU-only operations
- `open3d/cuda/open3d_torch_ops.so` - CUDA-enabled operations

The same pattern applies to TensorFlow ops at [cpp/open3d/ml/tensorflow/CMakeLists.txt:127-133]().

Sources: [cpp/open3d/ml/pytorch/CMakeLists.txt:1-202](), [cpp/open3d/ml/tensorflow/CMakeLists.txt:1-209]()

---

## Rendering Backend Selection

The visualization system uses Filament as its rendering engine, which supports multiple graphics APIs. Backend selection happens independently from computational device selection.

### Filament Backend Types

```mermaid
graph TB
    subgraph "User Code"
        VIS_CODE["Visualization Code<br/>o3d.visualization"]
    end
    
    subgraph "Filament Backend Selection"
        ENGINE["EngineInstance<br/>Singleton"]
        SELECT["SelectBackend()<br/>RenderingType"]
    end
    
    subgraph "RenderingType Enum"
        DEFAULT["kDefault<br/>Platform-specific"]
        OPENGL["kOpenGL<br/>Force OpenGL"]
        VULKAN["kVulkan<br/>Force Vulkan"]
        METAL["kMetal<br/>Force Metal (macOS)"]
    end
    
    subgraph "Filament Engine"
        FIL_ENGINE["filament::Engine"]
        BACKEND["backend::Backend"]
    end
    
    VIS_CODE --> ENGINE
    SELECT --> ENGINE
    
    ENGINE --> DEFAULT
    ENGINE --> OPENGL
    ENGINE --> VULKAN
    ENGINE --> METAL
    
    DEFAULT --> BACKEND
    OPENGL --> BACKEND
    VULKAN --> BACKEND
    METAL --> BACKEND
    
    BACKEND --> FIL_ENGINE
```

**Diagram: Filament Rendering Backend Selection**

### Backend Selection API

Backend selection must occur before the first rendering call:

```cpp
// C++ API
#include "open3d/visualization/rendering/filament/FilamentEngine.h"

using namespace open3d::visualization::rendering;

// Select backend (must be called before any rendering)
EngineInstance::SelectBackend(RenderingType::kVulkan);

// Set resource path for shaders and materials
EngineInstance::SetResourcePath("/path/to/resources");

// Get Filament engine (creates singleton on first call)
filament::Engine& engine = EngineInstance::GetInstance();
```

The backend selection logic at [cpp/open3d/visualization/rendering/filament/FilamentEngine.cpp:76-95]():

```cpp
EngineInstance::EngineInstance() {
    filament::backend::Backend backend = filament::backend::Backend::DEFAULT;
    switch (type_) {
        case RenderingType::kDefault:
            backend = filament::backend::Backend::DEFAULT;
            break;
        case RenderingType::kOpenGL:
            backend = filament::backend::Backend::OPENGL;
            break;
        case RenderingType::kVulkan:
            backend = filament::backend::Backend::VULKAN;
            break;
        case RenderingType::kMetal:
            backend = filament::backend::Backend::METAL;
            break;
    }
    engine_ = filament::Engine::create(backend);
    resource_manager_ = new FilamentResourceManager(engine_);
}
```

### Filament Build Configuration

Filament can be obtained through two mechanisms:

1. **Pre-built binaries** (default): Downloaded during configuration at [3rdparty/filament/filament_download.cmake:1-75](). Platform-specific URLs:
   - Windows: `filament-v1.54.0-windows.tgz`
   - macOS: `filament-v1.54.0-mac.tgz`
   - Linux: `filament-v1.54.0-linux.tgz` (or Ubuntu 20.04 variant for older glibc)

2. **Build from source**: Compiled during build at [3rdparty/filament/filament_build.cmake:1-78](). Useful for:
   - Unsupported platforms
   - Custom Filament modifications
   - Debug builds on Windows (requires matching CRT)

Sources: [cpp/open3d/visualization/rendering/filament/FilamentEngine.h:24-57](), [cpp/open3d/visualization/rendering/filament/FilamentEngine.cpp:76-95](), [3rdparty/filament/filament_download.cmake](), [3rdparty/filament/filament_build.cmake]()

---

## Device Detection and Query

Open3D provides utilities to query available devices and their capabilities at runtime.

### CUDA Device Detection

```python
# Check if CUDA backend is loaded
import open3d
if open3d.__DEVICE_API__ == "cuda":
    print("CUDA backend active")

# Query CUDA device count
import open3d.core as o3c
if hasattr(o3c, 'cuda'):
    device_count = o3c.cuda.device_count()
    print(f"Found {device_count} CUDA devices")
```

### Device-Specific Testing

The test suite demonstrates device enumeration patterns:

```python
# From test infrastructure
def list_devices(enable_sycl=False):
    """Returns list of available devices for testing"""
    devices = [o3c.Device("CPU:0")]
    
    if o3c.cuda.is_available():
        devices.append(o3c.Device("CUDA:0"))
    
    if enable_sycl and hasattr(o3c, 'sycl') and o3c.sycl.is_available():
        devices.append(o3c.Device("SYCL:0"))
    
    return devices
```

Test cases use parameterized device lists at [python/test/core/test_core.py:19-20]() and [cpp/tests/core/CoreTest.h]() to run the same tests across all available backends.

Sources: [python/test/core/test_core.py:19-20](), [python/open3d/__init__.py:33](), [cpp/tests/core/Tensor.cpp:29-50]()

---

## Cross-Device Operation Behavior

When operations involve tensors on different devices, Open3D follows specific rules for device resolution and data transfer.

### Device Resolution Rules

| Operation | Device Resolution Strategy |
|-----------|---------------------------|
| Binary operation (`+`, `-`, `*`, `/`) | Both tensors must be on same device; error otherwise |
| Assignment (`t1 = t2`) | Shallow copy; no device transfer |
| Assignment to slice (`t1[:] = t2`) | Deep copy with automatic device transfer |
| Explicit `To()` | Creates new tensor on target device |
| `Clone()` | Creates copy on same device |
| Advanced indexing | Returns new tensor on same device as source |

### Automatic Device Transfer Example

```python
import open3d.core as o3c

# Create tensors on different devices
cpu_tensor = o3c.Tensor([1, 2, 3], device=o3c.Device("CPU:0"))
cuda_tensor = o3c.Tensor([4, 5, 6], device=o3c.Device("CUDA:0"))

# Error: binary operation requires same device
try:
    result = cpu_tensor + cuda_tensor
except RuntimeError as e:
    print("Error: Tensors must be on same device")

# Explicit transfer required
cuda_tensor_on_cpu = cuda_tensor.to(o3c.Device("CPU:0"))
result = cpu_tensor + cuda_tensor_on_cpu  # OK

# Assignment-based transfer
cpu_tensor[:] = cuda_tensor  # Automatically transfers cuda_tensor to CPU
```

The copy kernel dispatches device-specific implementations at [cpp/open3d/core/kernel/Copy.cpp]() based on source and destination devices.

Sources: [cpp/open3d/core/Tensor.cpp:375-385](), [python/test/core/test_core.py:314-331](), [cpp/tests/core/Tensor.cpp:314-404]()

---

## Platform-Specific Considerations

### Windows

- **DLL Search Paths**: Python 3.8+ requires explicit `add_dll_directory()` calls for CUDA libraries [python/open3d/__init__.py:47-59]()
- **CRT Matching**: Debug/Release builds must match CUDA toolkit CRT settings
- **Multi-config Generators**: Build type handling at [3rdparty/filament/filament_build.cmake:5-13]()

### Linux

- **glibc Version**: Filament binary selection based on glibc version [3rdparty/filament/filament_download.cmake:26-41]()
  - glibc < 2.33: Uses Open3D-built Filament binary for Ubuntu 20.04
  - glibc >= 2.33: Uses Google's official Filament binary
- **RPATH Settings**: Ensures `libtbb.so` is found [cpp/open3d/ml/pytorch/CMakeLists.txt:133-137]()

### macOS

- **Architecture Split**: Separate library directories for x86_64 and arm64 [3rdparty/filament/filament_download.cmake:35-40]()
- **Metal Backend**: Available only on macOS for GPU rendering
- **RPATH**: Uses `@loader_path` relative paths [cpp/open3d/ml/pytorch/CMakeLists.txt:133-134]()

### ARM64

- **OpenBLAS Target**: Uses `ARMV8` target instead of `NEHALEM` [3rdparty/openblas/openblas.cmake:3-7]()
- **Fortran Compiler**: Required for LAPACK compilation [util/install_deps_ubuntu.sh:69-73]()

Sources: [python/open3d/__init__.py:47-59](), [3rdparty/filament/filament_download.cmake:26-41](), [3rdparty/openblas/openblas.cmake:3-7](), [util/install_deps_ubuntu.sh:69-73]()

---

# Page: Nearest Neighbor Search

# Nearest Neighbor Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/open3d/core/nns/FixedRadiusIndex.cpp](cpp/open3d/core/nns/FixedRadiusIndex.cpp)
- [cpp/open3d/core/nns/FixedRadiusIndex.h](cpp/open3d/core/nns/FixedRadiusIndex.h)
- [cpp/open3d/core/nns/NNSIndex.h](cpp/open3d/core/nns/NNSIndex.h)
- [cpp/open3d/core/nns/NanoFlannIndex.cpp](cpp/open3d/core/nns/NanoFlannIndex.cpp)
- [cpp/open3d/core/nns/NanoFlannIndex.h](cpp/open3d/core/nns/NanoFlannIndex.h)
- [cpp/open3d/core/nns/NearestNeighborSearch.cpp](cpp/open3d/core/nns/NearestNeighborSearch.cpp)
- [cpp/open3d/core/nns/NearestNeighborSearch.h](cpp/open3d/core/nns/NearestNeighborSearch.h)
- [cpp/open3d/geometry/TetraMesh.h](cpp/open3d/geometry/TetraMesh.h)
- [cpp/pybind/core/nns/nearest_neighbor_search.cpp](cpp/pybind/core/nns/nearest_neighbor_search.cpp)
- [cpp/tests/core/FixedRadiusIndex.cpp](cpp/tests/core/FixedRadiusIndex.cpp)
- [cpp/tests/core/NanoFlannIndex.cpp](cpp/tests/core/NanoFlannIndex.cpp)
- [cpp/tests/core/NearestNeighborSearch.cpp](cpp/tests/core/NearestNeighborSearch.cpp)
- [docker/README.md](docker/README.md)
- [docs/_static/contribute/example_python_docstring.webp](docs/_static/contribute/example_python_docstring.webp)
- [docs/contribute/contribution_recipes.rst](docs/contribute/contribution_recipes.rst)
- [docs/contribute/example_python_docstring.rst](docs/contribute/example_python_docstring.rst)
- [python/test/core/test_nn.py](python/test/core/test_nn.py)

</details>



The Nearest Neighbor Search system provides efficient spatial search capabilities for 3D point data in Open3D. This system supports multiple search algorithms and device backends (CPU/GPU) through a unified interface, enabling K-nearest neighbor, radius-based, and hybrid search operations on tensor-based point cloud data.

For tensor system fundamentals, see [Tensor System](#3.1). For point cloud geometry processing, see [Legacy Geometry Classes](#4.1) and [Tensor-Based Geometry](#4.2).

## System Architecture

The nearest neighbor search system follows a facade pattern with pluggable backends for different algorithms and compute devices.

### Core Architecture Overview

```mermaid
graph TB
    subgraph "User Interface Layer"
        NNS["NearestNeighborSearch<br/>Facade class"]
    end
    
    subgraph "Index Implementations"
        NNSIndex["NNSIndex<br/>Base interface"]
        NanoFlann["NanoFlannIndex<br/>KD-tree (CPU)"]
        FixedRadius["FixedRadiusIndex<br/>Spatial hash (CPU/GPU)"]
        KnnIndex["KnnIndex<br/>GPU KNN"]
    end
    
    subgraph "Backend Libraries"
        NanoFlannLib["NanoFlann Library<br/>KD-tree implementation"]
        CUDA["CUDA Kernels<br/>GPU spatial hash"]
    end
    
    subgraph "Data Layer"
        Tensor["core::Tensor<br/>Point data storage"]
    end
    
    NNS --> NNSIndex
    NNSIndex --> NanoFlann
    NNSIndex --> FixedRadius
    NNSIndex --> KnnIndex
    
    NanoFlann --> NanoFlannLib
    FixedRadius --> CUDA
    KnnIndex --> CUDA
    
    NNS --> Tensor
    NanoFlann --> Tensor
    FixedRadius --> Tensor
    KnnIndex --> Tensor
```

Sources: [cpp/open3d/core/nns/NearestNeighborSearch.h:22-137](), [cpp/open3d/core/nns/NNSIndex.h:21-125]()

### Class Hierarchy and Relationships

```mermaid
graph TB
    subgraph "Inheritance Hierarchy"
        NNSIndex["NNSIndex<br/>Abstract base class"]
        NanoFlannIndex["NanoFlannIndex<br/>: public NNSIndex"]
        FixedRadiusIndex["FixedRadiusIndex<br/>: public NNSIndex"]
        KnnIndexClass["KnnIndex<br/>: public NNSIndex"]
    end
    
    subgraph "Composition"
        NearestNeighborSearch["NearestNeighborSearch"]
        DatasetPoints["dataset_points_<br/>Tensor"]
        IndexDtype["index_dtype_<br/>Dtype"]
        NanoFlannPtr["nanoflann_index_<br/>unique_ptr"]
        FixedRadiusPtr["fixed_radius_index_<br/>unique_ptr"]
        KnnPtr["knn_index_<br/>unique_ptr"]
    end
    
    NNSIndex --> NanoFlannIndex
    NNSIndex --> FixedRadiusIndex
    NNSIndex --> KnnIndexClass
    
    NearestNeighborSearch --> DatasetPoints
    NearestNeighborSearch --> IndexDtype
    NearestNeighborSearch --> NanoFlannPtr
    NearestNeighborSearch --> FixedRadiusPtr
    NearestNeighborSearch --> KnnPtr
    
    NanoFlannPtr -.-> NanoFlannIndex
    FixedRadiusPtr -.-> FixedRadiusIndex
    KnnPtr -.-> KnnIndexClass
```

Sources: [cpp/open3d/core/nns/NearestNeighborSearch.h:127-133](), [cpp/open3d/core/nns/NanoFlannIndex.h:24-112](), [cpp/open3d/core/nns/FixedRadiusIndex.h:382-457]()

## Search Operations

The system supports four primary search operation types, each optimized for different use cases and computational backends.

### Search Method Comparison

| Search Type | Algorithm | Backend | Output Format | Use Case |
|-------------|-----------|---------|---------------|----------|
| KNN | KD-tree | CPU/GPU | Fixed-size matrix | Fixed neighbor count |
| Fixed Radius | Spatial hash | CPU/GPU | Variable-length lists | Distance-based queries |
| Multi-Radius | KD-tree | CPU only | Variable-length lists | Per-query radius |
| Hybrid | Spatial hash | CPU/GPU | Fixed-size matrix + counts | Radius with max neighbors |

Sources: [cpp/open3d/core/nns/NearestNeighborSearch.h:64-119]()

### Search Workflow

```mermaid
graph TD
    Start["User creates NearestNeighborSearch"]
    SetData["Constructor sets dataset_points_"]
    ChooseIndex{"Choose index type"}
    
    KnnPath["KnnIndex()"]
    FixedPath["FixedRadiusIndex(radius)"]
    MultiPath["MultiRadiusIndex()"]
    HybridPath["HybridIndex(radius)"]
    
    DeviceCheck{"dataset_points_.IsCUDA()"}
    CPUBackend["Use NanoFlannIndex"]
    GPUBackend["Use specialized GPU index"]
    
    Search["Perform search operation"]
    Results["Return (indices, distances, ...)"]
    
    Start --> SetData
    SetData --> ChooseIndex
    
    ChooseIndex --> KnnPath
    ChooseIndex --> FixedPath
    ChooseIndex --> MultiPath
    ChooseIndex --> HybridPath
    
    KnnPath --> DeviceCheck
    FixedPath --> DeviceCheck
    MultiPath --> CPUBackend
    HybridPath --> DeviceCheck
    
    DeviceCheck -->|CPU| CPUBackend
    DeviceCheck -->|GPU| GPUBackend
    
    CPUBackend --> Search
    GPUBackend --> Search
    Search --> Results
```

Sources: [cpp/open3d/core/nns/NearestNeighborSearch.cpp:23-77](), [cpp/open3d/core/nns/NearestNeighborSearch.cpp:79-151]()

## Implementation Details

### NanoFlann Backend (CPU)

The `NanoFlannIndex` class provides CPU-based nearest neighbor search using KD-tree data structures from the NanoFlann library.

**Key Features:**
- Supports KNN, radius, and hybrid search
- Automatic dataset size handling when k > dataset size
- Template-based implementation for different data types
- L2 distance metric with squared distances

**Core Methods:**
- `SetTensorData()`: Builds KD-tree from dataset points
- `SearchKnn()`: Returns fixed-size neighbor matrices
- `SearchRadius()`: Returns variable-length neighbor lists with row splits
- `SearchHybrid()`: Combines radius search with maximum neighbor limit

Sources: [cpp/open3d/core/nns/NanoFlannIndex.cpp:24-198](), [cpp/open3d/core/nns/NanoFlannIndex.h:50-104]()

### Fixed Radius Backend (CPU/GPU)

The `FixedRadiusIndex` class implements spatial hash table-based search for fixed radius queries.

**Spatial Hash Table Structure:**
- Hash table size: `hash_table_size_factor * num_dataset_points` (default factor: 1/32)
- Maximum hash table size: 33,554,432 cells
- Cell-based point organization for efficient radius queries
- Supports batch processing with row splits

**Key Components:**
- `hash_table_splits_`: Defines hash table boundaries for each batch
- `hash_table_cell_splits_`: Start/end indices for each hash cell
- `hash_table_index_`: Point indices stored in hash table
- `points_row_splits_`: Batch boundaries for dataset points

Sources: [cpp/open3d/core/nns/FixedRadiusIndex.cpp:36-115](), [cpp/open3d/core/nns/FixedRadiusIndex.h:449-457]()

### Backend Selection Logic

```mermaid
graph TD
    StartSearch["Search method called"]
    CheckDevice{"dataset_points_.IsCUDA()"}
    
    subgraph "CPU Path"
        CPUCheck{"Index type?"}
        UseNanoFlann["Use nanoflann_index_"]
        NanoFlannOps["KNN/Radius/Hybrid search"]
    end
    
    subgraph "GPU Path"
        GPUCheck{"Index type?"}
        UseKnn["Use knn_index_"]
        UseFixed["Use fixed_radius_index_"]
        CUDAOps["GPU kernel execution"]
    end
    
    CheckBuild{"Index built?"}
    Error["LogError: Index is not set"]
    Return["Return results"]
    
    StartSearch --> CheckDevice
    CheckDevice -->|CPU| CPUCheck
    CheckDevice -->|GPU| GPUCheck
    
    CPUCheck -->|Any| UseNanoFlann
    UseNanoFlann --> NanoFlannOps
    
    GPUCheck -->|KNN| UseKnn
    GPUCheck -->|Fixed/Hybrid| UseFixed
    UseKnn --> CUDAOps
    UseFixed --> CUDAOps
    
    NanoFlannOps --> CheckBuild
    CUDAOps --> CheckBuild
    CheckBuild -->|Yes| Return
    CheckBuild -->|No| Error
```

Sources: [cpp/open3d/core/nns/NearestNeighborSearch.cpp:79-151]()

## Data Types and Memory Layout

### Tensor Requirements

**Dataset Points:**
- Shape: `{n_points, d_dimensions}`
- Supported dtypes: `Float32`, `Float64`
- Device: CPU or CUDA
- Memory layout: Contiguous required for optimal performance

**Index Types:**
- Supported: `Int32`, `Int64`
- Configurable via constructor parameter
- Affects output tensor dtypes

### Output Formats

**KNN Search Results:**
```cpp
std::pair<Tensor, Tensor> SearchKnn(query_points, knn)
// indices: {n_queries, knn} 
// distances: {n_queries, knn}
```

**Radius Search Results:**
```cpp
std::tuple<Tensor, Tensor, Tensor> SearchRadius(query_points, radius)
// indices: {total_neighbors}
// distances: {total_neighbors}  
// neighbors_row_splits: {n_queries + 1}
```

**Hybrid Search Results:**
```cpp
std::tuple<Tensor, Tensor, Tensor> SearchHybrid(query_points, radius, max_knn)
// indices: {n_queries, max_knn} (padded with -1)
// distances: {n_queries, max_knn} (padded with 0)
// counts: {n_queries} (actual neighbor counts)
```

Sources: [cpp/open3d/core/nns/NearestNeighborSearch.h:64-117](), [cpp/open3d/core/nns/NNSIndex.h:47-97]()

## Performance Considerations

### Algorithm Selection Guidelines

**Use NanoFlann (KD-tree) when:**
- Performing KNN searches
- Dataset size is moderate (< 1M points)
- Query patterns are random/scattered
- CPU processing is preferred

**Use FixedRadiusIndex (Spatial Hash) when:**
- Performing radius-based searches
- Large datasets (> 1M points)
- Spatially coherent query patterns
- GPU acceleration is available

**Memory Usage:**
- NanoFlann: O(n) tree storage + O(d*n) point storage
- FixedRadius: O(n) hash table + O(n) point indices + O(cells) cell splits

Sources: [cpp/open3d/core/nns/FixedRadiusIndex.h:48-54](), [cpp/tests/core/NearestNeighborSearch.cpp:30-158]()

## Error Handling and Validation

The system includes comprehensive input validation and error handling:

**Common Validation Checks:**
- Tensor device compatibility between dataset and query points
- Positive radius values for radius-based searches
- Non-zero knn values for KNN searches
- Proper tensor shapes and dimensions
- CUDA module availability for GPU operations

**Error Conditions:**
- Invalid tensor dtypes or shapes
- Negative or zero search parameters
- Missing CUDA support when GPU tensors are used
- Uninitialized index before search operations

Sources: [cpp/open3d/core/nns/NanoFlannIndex.cpp:40-44](), [cpp/open3d/core/nns/FixedRadiusIndex.cpp:50-57](), [cpp/open3d/core/nns/NearestNeighborSearch.cpp:29-32]()

---

# Page: Geometry Processing

# Geometry Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/benchmarks/t/geometry/PointCloud.cpp](cpp/benchmarks/t/geometry/PointCloud.cpp)
- [cpp/open3d/geometry/HalfEdgeTriangleMesh.cpp](cpp/open3d/geometry/HalfEdgeTriangleMesh.cpp)
- [cpp/open3d/geometry/ImageFactory.cpp](cpp/open3d/geometry/ImageFactory.cpp)
- [cpp/open3d/geometry/PointCloud.cpp](cpp/open3d/geometry/PointCloud.cpp)
- [cpp/open3d/geometry/PointCloud.h](cpp/open3d/geometry/PointCloud.h)
- [cpp/open3d/geometry/PointCloudFactory.cpp](cpp/open3d/geometry/PointCloudFactory.cpp)
- [cpp/open3d/geometry/PointCloudSegmentation.cpp](cpp/open3d/geometry/PointCloudSegmentation.cpp)
- [cpp/open3d/geometry/RGBDImageFactory.cpp](cpp/open3d/geometry/RGBDImageFactory.cpp)
- [cpp/open3d/geometry/SurfaceReconstructionAlphaShape.cpp](cpp/open3d/geometry/SurfaceReconstructionAlphaShape.cpp)
- [cpp/open3d/t/geometry/PointCloud.cpp](cpp/open3d/t/geometry/PointCloud.cpp)
- [cpp/open3d/t/geometry/PointCloud.h](cpp/open3d/t/geometry/PointCloud.h)
- [cpp/open3d/t/geometry/TriangleMesh.cpp](cpp/open3d/t/geometry/TriangleMesh.cpp)
- [cpp/open3d/t/geometry/TriangleMesh.h](cpp/open3d/t/geometry/TriangleMesh.h)
- [cpp/open3d/t/geometry/TriangleMeshFactory.cpp](cpp/open3d/t/geometry/TriangleMeshFactory.cpp)
- [cpp/open3d/t/geometry/VtkUtils.cpp](cpp/open3d/t/geometry/VtkUtils.cpp)
- [cpp/open3d/t/geometry/VtkUtils.h](cpp/open3d/t/geometry/VtkUtils.h)
- [cpp/open3d/t/geometry/kernel/PointCloud.h](cpp/open3d/t/geometry/kernel/PointCloud.h)
- [cpp/open3d/t/geometry/kernel/PointCloudCPU.cpp](cpp/open3d/t/geometry/kernel/PointCloudCPU.cpp)
- [cpp/open3d/t/geometry/kernel/PointCloudCUDA.cu](cpp/open3d/t/geometry/kernel/PointCloudCUDA.cu)
- [cpp/open3d/t/geometry/kernel/PointCloudImpl.h](cpp/open3d/t/geometry/kernel/PointCloudImpl.h)
- [cpp/open3d/t/geometry/kernel/Transform.cpp](cpp/open3d/t/geometry/kernel/Transform.cpp)
- [cpp/pybind/geometry/pointcloud.cpp](cpp/pybind/geometry/pointcloud.cpp)
- [cpp/pybind/t/geometry/pointcloud.cpp](cpp/pybind/t/geometry/pointcloud.cpp)
- [cpp/pybind/t/geometry/trianglemesh.cpp](cpp/pybind/t/geometry/trianglemesh.cpp)
- [cpp/tests/geometry/PointCloud.cpp](cpp/tests/geometry/PointCloud.cpp)
- [cpp/tests/t/geometry/PointCloud.cpp](cpp/tests/t/geometry/PointCloud.cpp)
- [cpp/tests/t/geometry/TriangleMesh.cpp](cpp/tests/t/geometry/TriangleMesh.cpp)
- [python/test/t/geometry/test_pointcloud.py](python/test/t/geometry/test_pointcloud.py)
- [python/test/t/geometry/test_trianglemesh.py](python/test/t/geometry/test_trianglemesh.py)

</details>



The Geometry Processing module in Open3D provides functionality for manipulating and analyzing 3D geometric data such as point clouds, triangle meshes, and line sets. This includes operations like transformations, downsampling, normal estimation, surface reconstruction, and segmentation. Open3D provides both a legacy CPU-based implementation (`geometry` namespace) and a newer tensor-based implementation (`t::geometry` namespace) that supports both CPU and GPU computation.

For information about the I/O capabilities for geometry data, see [Input/Output](6).

## Geometry Types Overview

Open3D's geometry processing operates on several key data types, each with specific attributes and operations.

```mermaid
classDiagram
    class Geometry {
        +GetGeometryType()
        +Dimension()
        +Clear()
        +IsEmpty()
    }
    
    class Geometry3D {
        +GetMinBound()
        +GetMaxBound()
        +GetCenter()
        +Transform()
        +Translate()
        +Scale()
        +Rotate()
    }
    
    class PointCloud {
        +points_
        +normals_
        +colors_
        +covariances_
        +EstimateNormals()
        +VoxelDownSample()
        +RemoveStatisticalOutliers()
        +ClusterDBSCAN()
        +SegmentPlane()
    }
    
    class TriangleMesh {
        +vertices_
        +triangles_
        +vertex_normals_
        +vertex_colors_
        +triangle_normals_
        +ComputeTriangleNormals()
        +ComputeVertexNormals()
        +SimplifyQuadricDecimation()
        +FilterSmoothSimple()
    }
    
    class LineSet {
        +points_
        +lines_
        +colors_
    }
    
    Geometry <|-- Geometry3D
    Geometry3D <|-- PointCloud
    Geometry3D <|-- TriangleMesh
    Geometry3D <|-- LineSet
```

Sources:
- [cpp/open3d/geometry/PointCloud.h:32-756]()
- [cpp/open3d/geometry/TriangleMesh.h:28-1187]()
- [cpp/open3d/t/geometry/PointCloud.h:34-742]()
- [cpp/open3d/t/geometry/TriangleMesh.h:30-752]()

## Tensor-based vs. Legacy Implementations

Open3D provides two implementations of geometry processing:

| Feature | Legacy (CPU) | Tensor-based (CPU/GPU) |
| ------- | ------------ | ---------------------- |
| Namespace | `open3d::geometry` | `open3d::t::geometry` |
| Device Support | CPU only | CPU and CUDA/SYCL |
| Storage | Eigen vectors | `core::Tensor` |
| Attribute Access | Direct member access (e.g., `pcd.points_`) | Getter/setter methods (e.g., `pcd.GetPointPositions()`) |
| Key Classes | `PointCloud`, `TriangleMesh`, `LineSet` | `t::geometry::PointCloud`, `t::geometry::TriangleMesh`, `t::geometry::LineSet` |

### Tensor-based Attribute Storage

The tensor-based implementation uses key-value maps to store attributes:

```mermaid
classDiagram
    class TensorMap {
        +Contains(key)
        +at(key)
        +operator[](key)
        +Erase(key)
        +clear()
    }
    
    class PointCloud {
        -device_
        -point_attr_: TensorMap
        +GetPointPositions()
        +GetPointNormals()
        +GetPointColors()
        +HasPointAttr(key)
        +SetPointAttr(key, value)
        +RemovePointAttr(key)
    }
    
    class TriangleMesh {
        -device_
        -vertex_attr_: TensorMap
        -triangle_attr_: TensorMap
        +GetVertexPositions()
        +GetTriangleIndices()
        +HasVertexAttr(key)
        +SetVertexAttr(key, value)
        +HasTriangleAttr(key)
        +SetTriangleAttr(key, value)
    }
    
    TensorMap -- PointCloud: point_attr_
    TensorMap -- TriangleMesh: vertex_attr_
    TensorMap -- TriangleMesh: triangle_attr_
```

Sources:
- [cpp/open3d/t/geometry/PointCloud.h:38-110]() 
- [cpp/open3d/t/geometry/TriangleMesh.h:31-97]()
- [cpp/open3d/t/geometry/TensorMap.h]()

## Common Geometry Processing Operations

### Basic Transformations

All geometry types support basic transformations including:

```mermaid
graph LR
    subgraph "Transformation Operations"
        Transform["Transform(4x4 matrix)"]
        Translate["Translate(vector)"]
        Scale["Scale(factor, center)"]
        Rotate["Rotate(R, center)"]
    end
```

Sources:
- [cpp/open3d/t/geometry/PointCloud.cpp:170-216]()
- [cpp/open3d/t/geometry/TriangleMesh.cpp:143-196]()

### Point Cloud Processing

#### Downsampling Methods

Point clouds often have excessive points that need to be reduced for efficient processing:

```mermaid
graph TD
    PC["PointCloud"]
    
    PC --> VoxelDown["VoxelDownSample(voxel_size)
    Group points into voxels and compute
    representative points"]
    
    PC --> UniformDown["UniformDownSample(every_k_points)
    Select every k-th point"]
    
    PC --> RandomDown["RandomDownSample(sampling_ratio)
    Randomly select points"]
    
    PC --> FarthestDown["FarthestPointDownSample(num_samples)
    Iteratively select farthest points"]
```

Implementation details:
- **VoxelDownSample**: Discretizes space into voxels and represents all points in a voxel by a single point (typically the centroid). The implementation uses a hash map to efficiently group points by their voxel coordinates.
- **UniformDownSample**: Selects points at regular intervals by taking every k-th point from the original point cloud.
- **RandomDownSample**: Randomly selects points based on sampling ratio using a random shuffle algorithm.
- **FarthestPointDownSample**: Iteratively selects points that are farthest from the already selected points, starting from a specified index.

Sources:
- [cpp/open3d/t/geometry/PointCloud.cpp:279-423]()
- [cpp/open3d/geometry/PointCloud.h:129-170]()
- [cpp/open3d/geometry/PointCloud.cpp:1016-1051]()

#### Normal Estimation

Normals are essential for many algorithms and visualization:

```mermaid
graph TD
    PC["PointCloud"] --> NormalEst["EstimateNormals(max_nn, radius)"]
    NormalEst --> KNNSearch["KNN Search
    Find k nearest neighbors"]
    NormalEst --> RadiusSearch["Radius Search
    Find neighbors within radius"]
    NormalEst --> HybridSearch["Hybrid Search
    Combination of KNN and radius"]
    
    KNNSearch --> PCA["Compute covariance matrix
    and perform PCA"]
    RadiusSearch --> PCA
    HybridSearch --> PCA
    
    PCA --> Normal["Extract eigenvector with 
    smallest eigenvalue as normal"]
    
    Normal --> Orient["Optional: Orient normals
    consistently or towards camera"]
```

The normal estimation process:
1. For each point, find neighbors using KNN, radius search, or hybrid search
2. Compute covariance matrix of neighboring points
3. Perform PCA (Principal Component Analysis)
4. Normal is the eigenvector corresponding to the smallest eigenvalue
5. Optionally orient normals consistently or towards a camera location

After computing normals, you can orient them in several ways:
- `OrientNormalsToAlignWithDirection()`: Orients normals to align with a specified direction
- `OrientNormalsTowardsCameraLocation()`: Orients normals to point towards a camera location
- `OrientNormalsConsistentTangentPlane()`: Orients normals consistently based on tangent planes

Sources:
- [cpp/open3d/t/geometry/PointCloud.cpp:618-710]()
- [cpp/open3d/t/geometry/kernel/PointCloud.h]()
- [cpp/open3d/geometry/PointCloud.cpp:1094-1159]()
- [cpp/open3d/t/geometry/PointCloud.cpp:711-777]()

#### Outlier Removal

Removing outliers improves the quality of point clouds:

```mermaid
graph TD
    PC["PointCloud"]
    
    PC --> StatOutlier["RemoveStatisticalOutliers(nb_neighbors, std_ratio)
    Remove points that are statistically far from neighbors"]
    
    PC --> RadiusOutlier["RemoveRadiusOutliers(nb_points, search_radius)
    Remove points with few neighbors in radius"]
    
    PC --> NonFinite["RemoveNonFinitePoints(remove_nan, remove_inf)
    Remove points with NaN or infinite coordinates"]
    
    PC --> Duplicated["RemoveDuplicatedPoints()
    Remove points with identical coordinates"]
```

Each method returns a tuple containing the filtered point cloud and a boolean mask tensor indicating which points were kept:

- **RemoveStatisticalOutliers**: Computes the average distance of each point to its k nearest neighbors. Points with average distances beyond a threshold (mean + std_ratio * std_dev) are considered outliers.
- **RemoveRadiusOutliers**: Counts the number of neighbors within a specified radius for each point. Points with fewer than nb_points neighbors are considered outliers.
- **RemoveNonFinitePoints**: Removes points with NaN or infinite coordinate values.
- **RemoveDuplicatedPoints**: Uses a hash map to identify and remove duplicate points with identical coordinates.

Sources:
- [cpp/open3d/t/geometry/PointCloud.cpp:425-535]()
- [cpp/open3d/geometry/PointCloud.cpp:1239-1303]()
- [cpp/open3d/t/geometry/PointCloud.cpp:491-513]()

#### Segmentation

Segmentation methods divide a point cloud into meaningful parts:

```mermaid
graph TD
    PC["PointCloud"] --> SegPlane["SegmentPlane(distance_threshold, ransac_n, num_iterations, probability)
    Uses RANSAC to find plane model and inliers"]
    
    PC --> Cluster["ClusterDBSCAN(eps, min_points, print_progress)
    Groups points into clusters based on density"]
    
    PC --> ComputeBoundary["ComputeBoundaryPoints(radius, max_nn, angle_threshold)
    Identifies points on the boundary of the point cloud"]
```

- **SegmentPlane**: Implements the RANSAC algorithm to find a plane model in the point cloud. Returns a tuple containing the plane equation (ax + by + cz + d = 0) and indices of inlier points.
  - `distance_threshold`: Maximum distance a point can be from the plane to be considered an inlier
  - `ransac_n`: Number of points randomly sampled to estimate a plane
  - `num_iterations`: Maximum number of iterations
  - `probability`: Probability of finding the optimal plane

- **ClusterDBSCAN**: Implements the DBSCAN clustering algorithm to group points based on density.
  - `eps`: Density parameter used to find neighboring points
  - `min_points`: Minimum number of points to form a cluster
  - Returns a tensor of labels where -1 indicates noise points

- **ComputeBoundaryPoints**: Identifies boundary points by analyzing the distribution of neighboring points.
  - Returns a tuple containing the boundary points and a boolean mask

Sources:
- [cpp/open3d/geometry/PointCloudSegmentation.cpp]()
- [cpp/open3d/t/geometry/PointCloud.cpp:573-616]() 
- [cpp/open3d/t/geometry/kernel/PCAPartition.h]()
- [cpp/pybind/t/geometry/pointcloud.cpp:493-533]()

### Triangle Mesh Processing

Triangle meshes represent surfaces using vertices and triangular faces:

```mermaid
graph TD
    Mesh["TriangleMesh"] --> NormalCalc["Compute normals"]
    NormalCalc --> TriNormal["ComputeTriangleNormals(normalized)
    Calculate normals for each triangle"]
    NormalCalc --> VertNormal["ComputeVertexNormals(normalized)
    Calculate normals for each vertex"]
    
    Mesh --> Simplify["SimplifyQuadricDecimation(target_reduction, preserve_volume)
    Reduce number of triangles while preserving shape"]
    
    Mesh --> Boolean["Boolean operations"]
    Boolean --> Union["BooleanUnion(mesh, tolerance)"]
    Boolean --> Intersection["BooleanIntersection(mesh, tolerance)"]
    Boolean --> Difference["BooleanDifference(mesh, tolerance)"]
    
    Mesh --> Clip["ClipPlane(point, normal)
    Cut mesh with a plane"]
    
    Mesh --> Slice["SlicePlane(point, normal, contour_values)
    Create line contours from plane intersection"]
    
    Mesh --> ConvexHull["ComputeConvexHull(joggle_inputs)
    Compute convex hull of mesh vertices"]
```

- **ComputeTriangleNormals**: Calculates normals for each triangle by taking the cross product of two edges.
- **ComputeVertexNormals**: Calculates normals for each vertex by averaging the normals of adjacent triangles.
- **SimplifyQuadricDecimation**: Implements the Quadric Error Metric method by Garland and Heckbert to reduce the number of triangles while preserving the shape.
  - `target_reduction`: The factor of triangles to delete (e.g., 0.9 means reduce to 10% of original)
  - `preserve_volume`: When true, enables volume preservation to reduce error in normal direction

- **Boolean Operations**: Combine meshes using set operations (union, intersection, difference).
- **ClipPlane**: Cuts the mesh with a plane, keeping parts on the positive side of the plane.
- **SlicePlane**: Creates line contours from the intersection of the mesh with a plane.
- **ComputeConvexHull**: Computes the convex hull of the mesh vertices using qhull.

Sources:
- [cpp/open3d/t/geometry/TriangleMesh.cpp:116-305]()
- [cpp/open3d/geometry/TriangleMeshSimplification.cpp]()
- [cpp/open3d/geometry/TriangleMesh.cpp:107-146]()
- [cpp/pybind/t/geometry/trianglemesh.cpp:617-644]()
- [cpp/open3d/t/geometry/TriangleMesh.cpp:2137-2250]()

### Surface Reconstruction

Converting point clouds to triangle meshes is a fundamental operation:

```mermaid
graph TD
    PC["PointCloud"] --> Normal["Requires normals
    pc.EstimateNormals()"]
    
    Normal --> Orient["Orient normals consistently
    pc.OrientNormalsConsistentTangentPlane()"]
    
    Orient --> Alpha["Alpha shapes
    CreateFromPointCloudAlphaShape()
    Create surface using alpha-radius balls"]
    
    Orient --> Poisson["Poisson reconstruction
    CreateFromPointCloudPoisson()
    Solve Poisson equation to reconstruct surface"]
    
    Orient --> BPA["Ball-pivoting algorithm
    CreateFromPointCloudBallPivoting()
    Roll a ball on points to create triangles"]
    
    Alpha --> Mesh["TriangleMesh"]
    Poisson --> Mesh
    BPA --> Mesh
```

Surface reconstruction methods typically require oriented normals. The main approaches are:

- **Alpha shapes**: Based on alpha radius that determines the level of detail. Smaller alpha values create more detailed surfaces with potential holes, while larger values create smoother surfaces.
  - Parameters: `alpha` - controls the size of the ball used for reconstruction

- **Poisson reconstruction**: Generates watertight meshes by solving the Poisson equation. This method is robust to noise and can fill holes.
  - Parameters: `depth` - octree depth, `width` - adaptive octree width, `scale` - point cloud scale factor, `linear_fit` - use linear fit or not

- **Ball-pivoting**: A local reconstruction method that is less computationally intensive. It works by rolling a ball on the point cloud and creating triangles where the ball touches three points.
  - Parameters: `radii` - list of ball radii, `num_neighbors` - number of neighbors for normal estimation

Sources:
- [cpp/open3d/geometry/SurfaceReconstructionAlphaShape.cpp]()
- [cpp/open3d/geometry/SurfaceReconstructionPoisson.cpp]()
- [cpp/open3d/geometry/TriangleMesh.cpp:776-846]()
- [cpp/open3d/geometry/SurfaceReconstructionBallPivoting.cpp]()

## Creating and Converting Geometry

Open3D provides factory functions to create geometry types:

```mermaid
graph TD
    subgraph "PointCloud Creation"
        PC_From_Points["From points array
        PointCloud(points)"]
        PC_From_Depth["CreateFromDepthImage(depth, intrinsics, extrinsics)
        Convert depth image to point cloud"]
        PC_From_RGBD["CreateFromRGBDImage(rgbd, intrinsics, extrinsics)
        Convert RGBD image to colored point cloud"]
        PC_From_Mesh["From TriangleMesh
        mesh.SamplePointsUniformly()
        mesh.SamplePointsPoissonDisk()"]
        PC_From_Legacy["from_legacy(pcd_legacy)
        Convert legacy PointCloud to tensor-based"]
    end
    
    subgraph "TriangleMesh Creation"
        TM_From_Points["From vertices and triangles
        TriangleMesh(vertex_positions, triangle_indices)"]
        TM_Create_Box["create_box(width, height, depth)"]
        TM_Create_Sphere["create_sphere(radius, resolution)"]
        TM_Create_Cylinder["create_cylinder(radius, height, resolution, split)"]
        TM_Create_Cone["create_cone(radius, height, resolution, split)"]
        TM_Create_Torus["create_torus(torus_radius, tube_radius, radial_resolution, tubular_resolution)"]
        TM_Create_Arrow["create_arrow(cylinder_radius, cone_radius, cylinder_height, cone_height)"]
        TM_Create_Coordinate["create_coordinate_frame(size, origin)"]
        TM_Create_Text["create_text(text, depth)"]
        TM_Create_Isosurfaces["create_isosurfaces(volume, contour_values)"]
        TM_From_PC["From PointCloud (reconstruction)"]
        TM_Create_Convex["ComputeConvexHull(joggle_inputs)"]
        TM_From_Legacy["from_legacy(mesh_legacy)
        Convert legacy TriangleMesh to tensor-based"]
    end
    
    PC_From_Points --> PC["PointCloud"]
    PC_From_Depth --> PC
    PC_From_RGBD --> PC
    PC_From_Mesh --> PC
    PC_From_Legacy --> PC
    
    TM_From_Points --> TM["TriangleMesh"]
    TM_Create_Box --> TM
    TM_Create_Sphere --> TM
    TM_Create_Cylinder --> TM
    TM_Create_Cone --> TM
    TM_Create_Torus --> TM
    TM_Create_Arrow --> TM
    TM_Create_Coordinate --> TM
    TM_Create_Text --> TM
    TM_Create_Isosurfaces --> TM
    TM_From_PC --> TM
    TM_Create_Convex --> TM
    TM_From_Legacy --> TM
    
    PC -- "Surface Reconstruction" --> TM
    TM -- "SamplePointsUniformly()" --> PC
```

The tensor-based implementation provides numerous factory methods for creating common geometric shapes and converting between different geometry types. Each creation method allows specifying the data type (float_dtype, int_dtype) and device for the resulting geometry.

Sources:
- [cpp/open3d/t/geometry/PointCloud.cpp:870-1107]()
- [cpp/open3d/t/geometry/TriangleMesh.cpp:1152-2136]()
- [cpp/pybind/t/geometry/trianglemesh.cpp:345-416]()
- [cpp/pybind/t/geometry/trianglemesh.cpp:529-595]()
- [cpp/open3d/t/geometry/TriangleMesh.cpp:370-455]()

## Implementation Comparison: Legacy vs. Tensor-based

The main differences between legacy and tensor-based implementations affect how you interact with them:

```mermaid
graph TD
    subgraph "Legacy Implementation"
        L_PC["geometry::PointCloud"]
        L_TM["geometry::TriangleMesh"]
        
        L_PC --> L_Access["Direct member access
        pcd.points_
        pcd.normals_
        pcd.colors_"]
        
        L_TM --> L_Mesh_Access["Direct member access
        mesh.vertices_
        mesh.triangles_
        mesh.vertex_normals_"]
        
        L_PC --> L_Methods["Methods
        pcd.EstimateNormals()
        pcd.VoxelDownSample()
        pcd.RemoveStatisticalOutliers()"]
        
        L_TM --> L_TM_Methods["Methods
        mesh.ComputeVertexNormals()
        mesh.FilterSmoothSimple()
        mesh.SimplifyQuadricDecimation()"]
    end
    
    subgraph "Tensor-based Implementation"
        T_PC["t::geometry::PointCloud"]
        T_TM["t::geometry::TriangleMesh"]
        
        T_PC --> T_Access["TensorMap access methods
        pcd.GetPointPositions()
        pcd.GetPointNormals()
        pcd.GetPointAttr(\"custom_attr\")"]
        
        T_TM --> T_Mesh_Access["TensorMap access methods
        mesh.GetVertexPositions()
        mesh.GetTriangleIndices()
        mesh.GetVertexAttr(\"custom_attr\")"]
        
        T_PC --> T_Methods["Methods
        pcd.EstimateNormals()
        pcd.VoxelDownSample()
        pcd.RemoveStatisticalOutliers()"]
        
        T_TM --> T_TM_Methods["Methods
        mesh.ComputeVertexNormals()
        mesh.ClipPlane()
        mesh.SimplifyQuadricDecimation()"]
        
        T_PC --> T_Device["Device management
        pcd.To(device)
        pcd.Clone()
        pcd.IsCPU()/IsCUDA()"]
        
        T_TM --> T_TM_Device["Device management
        mesh.To(device)
        mesh.Clone()
        mesh.IsCPU()/IsCUDA()"]
    end
```

Legacy implementation stores data in Eigen vectors, while tensor-based implementation uses `TensorMap` with named attributes. The tensor-based implementation provides:

1. **GPU acceleration** through `core::Tensor` with support for CUDA and SYCL devices
2. **More flexible attribute handling** with named key-value pairs
3. **Consistent API across devices** with automatic kernel dispatch based on device
4. **Support for custom attributes** beyond the standard ones
5. **Device management** methods for transferring geometry between devices

### Python API Differences

In Python, the tensor-based implementation provides a more object-oriented interface:

```python
# Legacy implementation
pcd = o3d.geometry.PointCloud()
pcd.points = o3d.utility.Vector3dVector(np.array([[0, 0, 0], [1, 1, 1]]))
pcd.colors = o3d.utility.Vector3dVector(np.array([[1, 0, 0], [0, 1, 0]]))

# Tensor-based implementation
pcd = o3d.t.geometry.PointCloud(device)
pcd.point.positions = o3d.core.Tensor([[0, 0, 0], [1, 1, 1]], dtype, device)
pcd.point.colors = o3d.core.Tensor([[1, 0, 0], [0, 1, 0]], dtype, device)
```

Sources:
- [cpp/open3d/t/geometry/PointCloud.h:82-216]()
- [cpp/open3d/t/geometry/TriangleMesh.h:96-358]()
- [cpp/pybind/t/geometry/pointcloud.cpp:99-165]()
- [cpp/pybind/t/geometry/trianglemesh.cpp:82-148]()
- [python/test/t/geometry/test_pointcloud.py:22-47]()

## Data Flow in Geometry Processing Pipeline

A typical geometry processing pipeline in Open3D:

```mermaid
graph TD
    subgraph "Input Sources"
        File["3D File
        (PLY, PCD, OBJ)"]
        RGBD["RGBD Image"]
        GenData["Generated Data"]
    end
    
    subgraph "Initial Processing"
        Down["Downsampling
        pcd.VoxelDownSample()"]
        Clean["Cleaning
        pcd.RemoveStatisticalOutliers()
        pcd.RemoveNonFinitePoints()"]
        Normal["Normal Estimation
        pcd.EstimateNormals()"]
    end
    
    subgraph "Analysis"
        Segment["Segmentation
        pcd.SegmentPlane()"]
        Register["Registration
        o3d.pipelines.registration"]
        Cluster["Clustering
        pcd.ClusterDBSCAN()"]
    end
    
    subgraph "Surface Creation"
        Recon["Surface Reconstruction"]
        Hull["Convex Hull"]
        MeshOps["Mesh Operations
        mesh.SimplifyQuadricDecimation()
        mesh.ComputeVertexNormals()"]
    end
    
    subgraph "Output"
        Vis["Visualization"]
        Export["Export to File"]
    end
    
    File --> PointCloud
    RGBD --> PointCloud
    GenData --> PointCloud
    
    PointCloud --> Down
    PointCloud --> Clean
    Down --> Normal
    Clean --> Normal
    
    Normal --> Segment
    Normal --> Register
    Normal --> Cluster
    
    Normal --> Recon
    PointCloud --> Hull
    
    Recon --> TriangleMesh
    Hull --> TriangleMesh
    
    TriangleMesh --> MeshOps
    
    PointCloud --> Vis
    TriangleMesh --> Vis
    
    PointCloud --> Export
    TriangleMesh --> Export
```

Sources:
- [cpp/open3d/t/geometry/PointCloud.cpp]()
- [cpp/open3d/t/geometry/TriangleMesh.cpp]()
- [cpp/open3d/geometry/PointCloud.cpp]()
- [cpp/open3d/geometry/TriangleMesh.cpp]()

## GPU Acceleration for Geometry Processing

The tensor-based implementation leverages GPU acceleration through CUDA and SYCL:

```mermaid
graph TD
    subgraph "Tensor-based Geometry (t::geometry)"
        PC["PointCloud"] --> Core["core::Tensor"]
        TM["TriangleMesh"] --> Core
        
        Core --> CPU["CPU Implementation"]
        Core --> CUDA["CUDA Implementation"]
        Core --> SYCL["SYCL Implementation"]
        
        CPU --> DISPATCH["Kernel Dispatch
        If IsCPU() 
            kernel::function_cpu
        Else If IsCUDA()
            CUDA_CALL(kernel::function_cuda)
        Else If IsSYCL()
            SYCL_CALL(kernel::function_sycl)"]
        
        CUDA --> DISPATCH
        SYCL --> DISPATCH
    end
    
    subgraph "Kernels"
        N_CPU["CPU Kernels:
        NormalizeNormalsCPU
        EstimateNormalsFromCovariancesCPU
        ComputeTriangleNormalsCPU"]
        
        N_CUDA["CUDA Kernels:
        NormalizeNormalsCUDA
        EstimateNormalsFromCovariancesCUDA
        ComputeTriangleNormalsCUDA"]
        
        N_SYCL["SYCL Kernels:
        NormalizeNormalsSYCL
        EstimateNormalsFromCovariancesSYCL
        ComputeTriangleNormalsSYCL"]
    end
    
    DISPATCH --> N_CPU
    DISPATCH --> N_CUDA
    DISPATCH --> N_SYCL
```

The tensor-based implementation uses device-specific kernels for processing. The device is checked at runtime, and the appropriate implementation is called using macros like `CUDA_CALL` or `SYCL_CALL`. This architecture allows for:

1. **Unified API**: The same high-level API works across all devices
2. **Optimized implementations**: Each device has specialized kernels
3. **Runtime dispatch**: The correct implementation is selected based on the device
4. **Transparent device management**: Data can be moved between devices with `To()` method

Example of kernel dispatch in the code:

```cpp
if (IsCPU()) {
    kernel::pointcloud::NormalizeNormalsCPU(normals);
} else if (IsCUDA()) {
    CUDA_CALL(kernel::pointcloud::NormalizeNormalsCUDA, normals);
} else {
    utility::LogError("Unimplemented device");
}
```

Sources:
- [cpp/open3d/t/geometry/kernel/PointCloud.h]()
- [cpp/open3d/t/geometry/kernel/TriangleMesh.h]()
- [cpp/open3d/t/geometry/PointCloud.cpp:537-553]()
- [cpp/open3d/t/geometry/TriangleMesh.cpp:198-229]()
- [cpp/open3d/core/CUDAUtils.h]()

## Performance Considerations

When choosing between legacy and tensor-based implementations, consider:

1. **Data size**: Tensor-based implementations with GPU acceleration excel for large datasets (millions of points)
2. **Operation complexity**: Operations with high parallelization potential benefit most from GPU
3. **Memory transfers**: Minimize transfers between CPU and GPU to avoid performance bottlenecks
4. **Device compatibility**: Not all operations are implemented for both CPU and GPU
5. **Memory usage**: GPU implementations may require more memory due to additional buffers

### Operations with Significant GPU Speedups

The most compute-intensive operations with significant GPU speedups include:

| Operation | CPU Performance | GPU Performance | Speedup Factor |
|-----------|----------------|-----------------|----------------|
| Normal estimation | O(n log n) | O(n) with parallelization | 10-50x |
| Voxel downsampling | O(n) | O(log n) with parallel hashing | 5-20x |
| RANSAC plane segmentation | O(k*n) | O(k*n/p) with p parallel threads | 10-30x |
| Nearest neighbor search | O(n log n) | O(n) with parallel search | 5-15x |

### Memory Management Tips

To optimize performance with tensor-based geometry:

1. **Reuse tensors** when possible to avoid memory allocation overhead
2. **Use contiguous tensors** for better memory access patterns
3. **Perform multiple operations** on the GPU before transferring back to CPU
4. **Monitor memory usage** with `GetDevice().GetMemoryInfo()` for CUDA devices
5. **Use appropriate data types** (Float32 is usually sufficient and faster than Float64)

Sources:
- [cpp/benchmarks/t/geometry/PointCloud.cpp]()
- [cpp/open3d/core/CUDAUtils.h]()
- [cpp/open3d/t/geometry/PointCloud.cpp:618-710]()
- [cpp/open3d/t/geometry/PointCloud.cpp:279-342]()

## Summary

Open3D's Geometry Processing module provides a comprehensive set of tools for manipulating and analyzing 3D geometric data. The tensor-based implementation offers GPU acceleration for many operations, while the legacy implementation provides a traditional CPU-based approach. Both implementations support common operations such as transformations, normal estimation, downsampling, and segmentation.

Understanding the differences between these implementations and their capabilities allows users to choose the appropriate approach for their specific geometry processing needs.

---

# Page: Legacy Geometry Classes

# Legacy Geometry Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/open3d/geometry/Geometry3D.h](cpp/open3d/geometry/Geometry3D.h)
- [cpp/open3d/geometry/ImageFactory.cpp](cpp/open3d/geometry/ImageFactory.cpp)
- [cpp/open3d/geometry/LineSet.cpp](cpp/open3d/geometry/LineSet.cpp)
- [cpp/open3d/geometry/LineSet.h](cpp/open3d/geometry/LineSet.h)
- [cpp/open3d/geometry/MeshBase.cpp](cpp/open3d/geometry/MeshBase.cpp)
- [cpp/open3d/geometry/MeshBase.h](cpp/open3d/geometry/MeshBase.h)
- [cpp/open3d/geometry/Octree.cpp](cpp/open3d/geometry/Octree.cpp)
- [cpp/open3d/geometry/Octree.h](cpp/open3d/geometry/Octree.h)
- [cpp/open3d/geometry/PointCloud.cpp](cpp/open3d/geometry/PointCloud.cpp)
- [cpp/open3d/geometry/PointCloud.h](cpp/open3d/geometry/PointCloud.h)
- [cpp/open3d/geometry/PointCloudFactory.cpp](cpp/open3d/geometry/PointCloudFactory.cpp)
- [cpp/open3d/geometry/PointCloudPlanarPatchDetection.cpp](cpp/open3d/geometry/PointCloudPlanarPatchDetection.cpp)
- [cpp/open3d/geometry/PointCloudSegmentation.cpp](cpp/open3d/geometry/PointCloudSegmentation.cpp)
- [cpp/open3d/geometry/RGBDImageFactory.cpp](cpp/open3d/geometry/RGBDImageFactory.cpp)
- [cpp/open3d/geometry/SurfaceReconstructionBallPivoting.cpp](cpp/open3d/geometry/SurfaceReconstructionBallPivoting.cpp)
- [cpp/open3d/geometry/SurfaceReconstructionPoisson.cpp](cpp/open3d/geometry/SurfaceReconstructionPoisson.cpp)
- [cpp/open3d/geometry/TetraMesh.cpp](cpp/open3d/geometry/TetraMesh.cpp)
- [cpp/open3d/geometry/TriangleMesh.cpp](cpp/open3d/geometry/TriangleMesh.cpp)
- [cpp/open3d/geometry/TriangleMesh.h](cpp/open3d/geometry/TriangleMesh.h)
- [cpp/open3d/geometry/TriangleMeshFactory.cpp](cpp/open3d/geometry/TriangleMeshFactory.cpp)
- [cpp/open3d/geometry/TriangleMeshSimplification.cpp](cpp/open3d/geometry/TriangleMeshSimplification.cpp)
- [cpp/pybind/geometry/pointcloud.cpp](cpp/pybind/geometry/pointcloud.cpp)
- [cpp/pybind/geometry/trianglemesh.cpp](cpp/pybind/geometry/trianglemesh.cpp)
- [cpp/tests/geometry/PointCloud.cpp](cpp/tests/geometry/PointCloud.cpp)
- [cpp/tests/geometry/TetraMesh.cpp](cpp/tests/geometry/TetraMesh.cpp)
- [cpp/tests/geometry/TriangleMesh.cpp](cpp/tests/geometry/TriangleMesh.cpp)
- [docs/docker.in.rst](docs/docker.in.rst)
- [docs/jupyter/geometry/pointcloud.ipynb](docs/jupyter/geometry/pointcloud.ipynb)
- [docs/tutorial/visualization/cpu_rendering.rst](docs/tutorial/visualization/cpu_rendering.rst)
- [examples/python/visualization/online_processing.py](examples/python/visualization/online_processing.py)
- [examples/python/visualization/tensorboard_pytorch.py](examples/python/visualization/tensorboard_pytorch.py)
- [examples/python/visualization/tensorboard_tensorflow.py](examples/python/visualization/tensorboard_tensorflow.py)

</details>



This page documents the traditional C++ geometry classes in Open3D, which form the foundation of the library's 3D data representation capabilities. These classes provide CPU-based implementations for common 3D geometry types and operations. For the newer tensor-based geometry classes that support GPU acceleration, see [Tensor-Based Geometry](#4.2).

## Overview

The legacy geometry classes in the `open3d::geometry` namespace provide CPU-based data structures for 3D geometric data. These classes use `std::vector` containers for storing point coordinates, normals, colors, and topology information. All data resides in CPU memory and operations are executed on the CPU.

The primary classes are:
- `geometry::PointCloud` - stores points in `std::vector<Eigen::Vector3d> points_`
- `geometry::TriangleMesh` - stores vertices in `std::vector<Eigen::Vector3d> vertices_` and triangles in `std::vector<Eigen::Vector3i> triangles_`
- `geometry::MeshBase` - base class providing common vertex storage
- `geometry::LineSet`, `geometry::TetraMesh` - specialized geometry types

### Geometry Class Hierarchy

```mermaid
graph TB
    Geometry["open3d::geometry::Geometry<br/>(base class)"]
    Geometry3D["open3d::geometry::Geometry3D<br/>Dimension() = 3"]
    Geometry2D["open3d::geometry::Geometry2D<br/>Dimension() = 2"]
    
    MeshBase["open3d::geometry::MeshBase<br/>vertices_<br/>vertex_normals_<br/>vertex_colors_"]
    PointCloud["open3d::geometry::PointCloud<br/>points_<br/>normals_<br/>colors_<br/>covariances_"]
    TriangleMesh["open3d::geometry::TriangleMesh<br/>triangles_<br/>triangle_normals_<br/>adjacency_list_"]
    LineSet["open3d::geometry::LineSet<br/>points_<br/>lines_"]
    TetraMesh["open3d::geometry::TetraMesh<br/>tetras_"]
    Image["open3d::geometry::Image<br/>data_"]
    
    Geometry --> Geometry2D
    Geometry --> Geometry3D
    Geometry3D --> PointCloud
    Geometry3D --> MeshBase
    Geometry3D --> LineSet
    MeshBase --> TriangleMesh
    MeshBase --> TetraMesh
    Geometry2D --> Image
```

Sources: [cpp/open3d/geometry/PointCloud.h:36-45](), [cpp/open3d/geometry/TriangleMesh.h:35-47](), [cpp/open3d/geometry/MeshBase.h:27-43](), [cpp/open3d/geometry/Geometry3D.h:20-32](), [cpp/open3d/geometry/LineSet.h:25-38]().

## Data Storage Model

All legacy geometry classes use `std::vector` containers for data storage, which provides:
- Contiguous memory layout for cache efficiency
- Dynamic resizing
- CPU-only access
- Standard C++ memory management

```mermaid
graph LR
    subgraph "PointCloud Data Storage"
        PC["geometry::PointCloud"]
        PC --> points["std::vector&lt;Eigen::Vector3d&gt;<br/>points_"]
        PC --> normals["std::vector&lt;Eigen::Vector3d&gt;<br/>normals_"]
        PC --> colors["std::vector&lt;Eigen::Vector3d&gt;<br/>colors_"]
        PC --> covariances["std::vector&lt;Eigen::Matrix3d&gt;<br/>covariances_"]
    end
    
    subgraph "TriangleMesh Data Storage"
        TM["geometry::TriangleMesh"]
        TM --> vertices["std::vector&lt;Eigen::Vector3d&gt;<br/>vertices_"]
        TM --> vertex_normals["std::vector&lt;Eigen::Vector3d&gt;<br/>vertex_normals_"]
        TM --> triangles["std::vector&lt;Eigen::Vector3i&gt;<br/>triangles_"]
        TM --> triangle_normals["std::vector&lt;Eigen::Vector3d&gt;<br/>triangle_normals_"]
        TM --> adjacency_list["std::vector&lt;std::unordered_set&lt;int&gt;&gt;<br/>adjacency_list_"]
    end
```

Sources: [cpp/open3d/geometry/PointCloud.h:463-471](), [cpp/open3d/geometry/TriangleMesh.cpp:27-38](), [cpp/open3d/geometry/MeshBase.cpp:26-31]().

## Core Geometry Classes

### PointCloud

The `geometry::PointCloud` class stores an unordered collection of 3D points with optional per-point attributes. All data is stored in `std::vector` containers on the CPU.

**Core Data Members:**

| Member | Type | Description |
|--------|------|-------------|
| `points_` | `std::vector<Eigen::Vector3d>` | Point coordinates (required) |
| `normals_` | `std::vector<Eigen::Vector3d>` | Per-point normals (optional) |
| `colors_` | `std::vector<Eigen::Vector3d>` | RGB colors in [0,1] range (optional) |
| `covariances_` | `std::vector<Eigen::Matrix3d>` | Per-point covariance matrices (optional) |

**Key Methods:**

```mermaid
graph TB
    subgraph "PointCloud Operations"
        PC["geometry::PointCloud"]
        
        PC --> Query["Query Methods<br/>HasPoints()<br/>HasNormals()<br/>HasColors()<br/>HasCovariances()"]
        PC --> Transform["Transformation<br/>Transform()<br/>Translate()<br/>Scale()<br/>Rotate()"]
        PC --> Filter["Filtering<br/>RemoveNonFinitePoints()<br/>RemoveDuplicatedPoints()<br/>RemoveRadiusOutliers()<br/>RemoveStatisticalOutliers()"]
        PC --> Downsample["Downsampling<br/>VoxelDownSample()<br/>UniformDownSample()<br/>RandomDownSample()<br/>FarthestPointDownSample()"]
        PC --> Normal["Normal Estimation<br/>EstimateNormals()<br/>OrientNormalsToAlignWithDirection()<br/>OrientNormalsTowardsCameraLocation()"]
        PC --> Analysis["Analysis<br/>ComputePointCloudDistance()<br/>ComputeConvexHull()<br/>SegmentPlane()<br/>ClusterDBSCAN()"]
    end
```

Sources: [cpp/open3d/geometry/PointCloud.h:36-471](), [cpp/open3d/geometry/PointCloud.cpp:27-243](), [cpp/pybind/geometry/pointcloud.cpp:38-230]().

### TriangleMesh

The `geometry::TriangleMesh` class stores a surface mesh with triangular faces. It inherits from `MeshBase` and adds triangle topology stored in `std::vector<Eigen::Vector3i>` where each element contains indices into the `vertices_` array.

**Core Data Members:**

| Member | Type | Description |
|--------|------|-------------|
| `vertices_` | `std::vector<Eigen::Vector3d>` | Vertex positions (inherited from MeshBase) |
| `vertex_normals_` | `std::vector<Eigen::Vector3d>` | Per-vertex normals (inherited) |
| `vertex_colors_` | `std::vector<Eigen::Vector3d>` | Per-vertex colors (inherited) |
| `triangles_` | `std::vector<Eigen::Vector3i>` | Triangle indices (v0, v1, v2) |
| `triangle_normals_` | `std::vector<Eigen::Vector3d>` | Per-triangle normals |
| `adjacency_list_` | `std::vector<std::unordered_set<int>>` | Vertex adjacency graph |
| `triangle_uvs_` | `std::vector<Eigen::Vector2d>` | UV coordinates (3 per triangle) |
| `triangle_material_ids_` | `std::vector<int>` | Material ID per triangle |
| `textures_` | `std::vector<geometry::Image>` | Texture images |
| `materials_` | `std::vector<MeshBase::Material>` | Material properties |

**Key Methods by Category:**

```mermaid
graph TB
    subgraph "TriangleMesh Operations"
        TM["geometry::TriangleMesh"]
        
        TM --> Normal["Normal Computation<br/>ComputeTriangleNormals()<br/>ComputeVertexNormals()"]
        TM --> Topology["Topology<br/>ComputeAdjacencyList()<br/>GetEdgeToTrianglesMap()"]
        TM --> Clean["Cleaning<br/>RemoveDuplicatedVertices()<br/>RemoveDuplicatedTriangles()<br/>RemoveUnreferencedVertices()<br/>RemoveDegenerateTriangles()<br/>RemoveNonManifoldEdges()"]
        TM --> Filter["Filtering<br/>FilterSharpen()<br/>FilterSmoothSimple()<br/>FilterSmoothLaplacian()<br/>FilterSmoothTaubin()"]
        TM --> Simplify["Simplification<br/>SimplifyVertexClustering()<br/>SimplifyQuadricDecimation()"]
        TM --> Sample["Sampling<br/>SamplePointsUniformly()<br/>SamplePointsPoissonDisk()"]
        TM --> Subdivide["Subdivision<br/>SubdivideMidpoint()<br/>SubdivideLoop()"]
        TM --> Validate["Validation<br/>IsEdgeManifold()<br/>IsVertexManifold()<br/>IsWatertight()<br/>IsOrientable()<br/>IsSelfIntersecting()"]
    end
```

Sources: [cpp/open3d/geometry/TriangleMesh.h:35-495](), [cpp/open3d/geometry/TriangleMesh.cpp:27-843](), [cpp/pybind/geometry/trianglemesh.cpp:28-465]().

### MeshBase

`geometry::MeshBase` is an abstract base class (inherits from `Geometry3D`) that provides vertex storage and common vertex operations for mesh types.

**Protected Data Members:**

| Member | Type | Description |
|--------|------|-------------|
| `vertices_` | `std::vector<Eigen::Vector3d>` | Vertex positions |
| `vertex_normals_` | `std::vector<Eigen::Vector3d>` | Per-vertex normals |
| `vertex_colors_` | `std::vector<Eigen::Vector3d>` | Per-vertex RGB colors |

**Inherited By:**
- `geometry::TriangleMesh` - adds `triangles_` topology
- `geometry::TetraMesh` - adds `tetras_` topology

**Common Operations:**

```mermaid
graph LR
    MeshBase["geometry::MeshBase"]
    MeshBase --> Clear["Clear()<br/>Clears all vertex data"]
    MeshBase --> Query["HasVertices()<br/>HasVertexNormals()<br/>HasVertexColors()"]
    MeshBase --> Transform["Transform()<br/>Translate()<br/>Scale()<br/>Rotate()"]
    MeshBase --> Paint["PaintUniformColor()<br/>NormalizeNormals()"]
```

Sources: [cpp/open3d/geometry/MeshBase.h:27-96](), [cpp/open3d/geometry/MeshBase.cpp:26-85]().

### TetraMesh

The `TetraMesh` class represents a tetrahedral mesh, which consists of vertices and tetrahedra (defined by indices to four vertices). It is used for volumetric representations.

```mermaid
classDiagram
    class TetraMesh {
        +std::vector~Eigen::Vector3d~ vertices_
        +std::vector~Eigen::Vector3d~ vertex_normals_
        +std::vector~Eigen::Vector3d~ vertex_colors_
        +std::vector~Eigen::Vector4i~ tetras_
        +Clear()
        +HasTetras()
        +ExtractTriangleMesh()
    }
```

Sources: [cpp/open3d/geometry/TetraMesh.cpp:23-27](). [cpp/tests/geometry/TetraMesh.cpp:20-26]().

### Image and RGBDImage

The `Image` class represents 2D images with various pixel formats. `RGBDImage` combines color and depth images for RGB-D data processing.

```mermaid
classDiagram
    class Image {
        +int width_
        +int height_
        +int num_of_channels_
        +int bytes_per_channel_
        +std::vector~uint8_t~ data_
        +Clear()
        +IsEmpty()
        +HasData()
        +BytesPerLine()
        +FloatValueAt()
        +CreateDepthToCameraDistanceMultiplierFloatImage()
    }
    
    class RGBDImage {
        +Image color_
        +Image depth_
        +Clear()
        +IsEmpty()
        +CreateFromColorAndDepth()
        +CreateFromRedwoodFormat()
        +CreateFromTUMFormat()
        +CreateFromSUNFormat()
        +CreateFromNYUFormat()
    }
```

Sources: [cpp/open3d/geometry/RGBDImageFactory.cpp:13-24](). [cpp/open3d/geometry/ImageFactory.cpp:14-20]().

## Common Operations

### Transformation

All `Geometry3D`-derived classes implement transformation methods that operate on their `std::vector` data members.

**Transformation Methods:**

| Method | Parameters | Effect on Data |
|--------|-----------|----------------|
| `Transform()` | `Eigen::Matrix4d` | Applies 4×4 matrix to `points_`/`vertices_`, normals, covariances |
| `Translate()` | `Eigen::Vector3d, bool relative` | Adds offset to `points_`/`vertices_` |
| `Scale()` | `double scale, Eigen::Vector3d center` | Scales `points_`/`vertices_` around center |
| `Rotate()` | `Eigen::Matrix3d R, Eigen::Vector3d center` | Rotates `points_`/`vertices_` and normals |

**Implementation Pattern:**

```mermaid
sequenceDiagram
    participant User
    participant PC as "PointCloud::Transform()"
    participant Helper as "TransformPoints()"
    participant Vector as "points_ vector"
    
    User->>PC: Transform(transformation)
    PC->>Helper: TransformPoints(transformation, points_)
    Helper->>Vector: For each point in points_
    Vector->>Vector: Apply matrix multiplication
    Helper->>PC: Done
    PC->>Helper: TransformNormals(transformation, normals_)
    Helper->>PC: Done
    PC->>Helper: TransformCovariances(transformation, covariances_)
    Helper->>PC: Done
    PC-->>User: return *this
```

**Example - PointCloud::Transform:**
```cpp
// cpp/open3d/geometry/PointCloud.cpp:60-65
PointCloud &PointCloud::Transform(const Eigen::Matrix4d &transformation) {
    TransformPoints(transformation, points_);
    TransformNormals(transformation, normals_);
    TransformCovariances(transformation, covariances_);
    return *this;
}
```

Sources: [cpp/open3d/geometry/PointCloud.cpp:60-85](), [cpp/open3d/geometry/TriangleMesh.cpp:40-51](), [cpp/open3d/geometry/MeshBase.cpp:57-83]().

### Normal Computation

Normal computation fills the `normals_`/`vertex_normals_`/`triangle_normals_` vectors with calculated values.

**TriangleMesh Normal Computation:**

```mermaid
flowchart TB
    subgraph "ComputeTriangleNormals"
        CTN["ComputeTriangleNormals(normalized=true)"]
        CTN --> Resize["triangle_normals_.resize(triangles_.size())"]
        Resize --> Loop["For i in 0..triangles_.size()"]
        Loop --> GetVerts["Get triangle = triangles_[i]<br/>v0 = vertices_[triangle(0)]<br/>v1 = vertices_[triangle(1)]<br/>v2 = vertices_[triangle(2)]"]
        GetVerts --> Cross["triangle_normals_[i] = (v1-v0).cross(v2-v0)"]
        Cross --> Norm["if normalized: NormalizeNormals()"]
    end
    
    subgraph "ComputeVertexNormals"
        CVN["ComputeVertexNormals(normalized=true)"]
        CVN --> CallCTN["ComputeTriangleNormals(false)"]
        CallCTN --> InitVN["vertex_normals_.resize(vertices_.size())<br/>Fill with Eigen::Vector3d::Zero()"]
        InitVN --> LoopTri["For each triangle in triangles_"]
        LoopTri --> AccumNormals["vertex_normals_[triangle(j)] += triangle_normals_[i]<br/>for j in 0,1,2"]
        AccumNormals --> NormVN["if normalized: NormalizeNormals()"]
    end
```

**Implementation:**
- `ComputeTriangleNormals()` at [cpp/open3d/geometry/TriangleMesh.cpp:116-129]()
- `ComputeVertexNormals()` at [cpp/open3d/geometry/TriangleMesh.cpp:131-146]()
- `PointCloud::EstimateNormals()` uses KDTree for local neighborhood covariance analysis

Sources: [cpp/open3d/geometry/TriangleMesh.cpp:116-146](), [cpp/open3d/geometry/PointCloud.cpp:234-236]().

### Downsampling

`PointCloud` downsampling methods create new point clouds with reduced `points_.size()`.

**Downsampling Methods:**

| Method | Implementation | Time Complexity |
|--------|---------------|-----------------|
| `VoxelDownSample(voxel_size)` | Groups points into voxels, averages per voxel | O(n) |
| `UniformDownSample(every_k_points)` | Selects `points_[0], points_[k], points_[2k], ...` | O(n/k) |
| `RandomDownSample(sampling_ratio)` | Random selection without replacement | O(n) |
| `FarthestPointDownSample(num_samples)` | Iteratively selects farthest point | O(n*num_samples) |

**VoxelDownSample Algorithm:**

```mermaid
flowchart TB
    Input["PointCloud with N points"]
    Input --> ComputeBounds["Compute min_bound, max_bound"]
    ComputeBounds --> CreateMap["std::unordered_map&lt;Eigen::Vector3i, AccumulatedPoint&gt;<br/>voxel_index to accumulated data"]
    CreateMap --> Loop["For each point in points_"]
    Loop --> GetVoxel["voxel_idx = floor((point - min_bound) / voxel_size)"]
    GetVoxel --> Accumulate["voxel_map[voxel_idx].AddPoint(point, normal, color)"]
    Accumulate --> Loop
    Loop --> BuildOutput["For each voxel in voxel_map"]
    BuildOutput --> Average["Add averaged point to output->points_"]
    Average --> Return["return output PointCloud"]
```

Sources: [cpp/open3d/geometry/PointCloud.cpp:245-279](), [cpp/open3d/geometry/PointCloud.h:129-181]().

### Mesh Processing

`TriangleMesh` provides various mesh processing capabilities:

- Mesh filtering: `FilterSharpen()`, `FilterSmoothSimple()`, `FilterSmoothLaplacian()`, `FilterSmoothTaubin()`
- Mesh simplification: `SimplifyVertexClustering()`, `SimplifyQuadricDecimation()`
- Mesh cleaning: `RemoveDuplicatedVertices()`, `RemoveDuplicatedTriangles()`, `RemoveUnreferencedVertices()`, `RemoveDegenerateTriangles()`
- Mesh analysis: `IsEdgeManifold()`, `IsVertexManifold()`, `IsWatertight()`, `IsOrientable()`

```mermaid
flowchart TD
    subgraph "TriangleMesh Processing Pipeline"
        A["Input Mesh"] --> B["Cleaning"]
        B --> C["Processing"]
        C --> D["Analysis"]
        
        B --> B1["RemoveDuplicatedVertices()"]
        B --> B2["RemoveDuplicatedTriangles()"]
        B --> B3["RemoveUnreferencedVertices()"]
        B --> B4["RemoveDegenerateTriangles()"]
        
        C --> C1["Filtering (Smoothing/Sharpening)"]
        C --> C2["Simplification"]
        
        D --> D1["Manifold Testing"]
        D --> D2["Watertight Testing"]
        D --> D3["Orientability Testing"]
    end
```

Sources: [cpp/open3d/geometry/TriangleMesh.h:107-146](). [cpp/open3d/geometry/TriangleMesh.cpp:162-438](). [cpp/open3d/geometry/TriangleMeshSimplification.cpp:72-190]().

## Surface Reconstruction

Open3D provides several methods for surface reconstruction from point clouds:

- `CreateFromPointCloudAlphaShape()`: Creates a triangle mesh using alpha shapes
- `CreateFromPointCloudBallPivoting()`: Implements the ball-pivoting algorithm
- `CreateFromPointCloudPoisson()`: Implements Poisson surface reconstruction

```mermaid
flowchart TD
    subgraph "Surface Reconstruction Methods"
        A["PointCloud"] --> B["Alpha Shape"]
        A --> C["Ball Pivoting"]
        A --> D["Poisson Reconstruction"]
        
        B --> E["TriangleMesh"]
        C --> E
        D --> E
    end
```

Sources: [cpp/open3d/geometry/TriangleMesh.h:322-353](). [cpp/open3d/geometry/SurfaceReconstructionBallPivoting.cpp:30-45](). [cpp/open3d/geometry/SurfaceReconstructionPoisson.cpp:42-84]().

## Plane Segmentation

The `PointCloud` class provides methods for segmenting planes from point clouds:

- `SegmentPlane()`: Uses RANSAC to find the best plane model and inliers
- `DetectPlanarPatches()`: Detects multiple planar regions in a point cloud

```mermaid
flowchart TD
    subgraph "Plane Segmentation"
        A["PointCloud"] --> B["SegmentPlane()"]
        A --> C["DetectPlanarPatches()"]
        
        B --> D["Plane Model (a,b,c,d)"]
        B --> E["Inlier Indices"]
        
        C --> F["List of OrientedBoundingBox"]
    end
```

Sources: [cpp/open3d/geometry/PointCloudSegmentation.cpp:147-240](). [cpp/open3d/geometry/PointCloudPlanarPatchDetection.cpp:33-43]().

## Factory Functions

Both `PointCloud` and `TriangleMesh` provide factory functions to create standard shapes and to convert between different geometry types:

### PointCloud Factory Functions

- `CreateFromDepthImage()`: Creates a point cloud from a depth image
- `CreateFromRGBDImage()`: Creates a point cloud from an RGB-D image
- `CreateFromVoxelGrid()`: Creates a point cloud from a voxel grid

### TriangleMesh Factory Functions

- `CreateBox()`, `CreateSphere()`, `CreateCylinder()`, `CreateCone()`, `CreateTorus()`, `CreateArrow()`, `CreateMobius()`: Create primitive shapes
- `CreateFromPointCloudAlphaShape()`, `CreateFromPointCloudBallPivoting()`, `CreateFromPointCloudPoisson()`: Surface reconstruction methods

```mermaid
flowchart TD
    subgraph "Factory Functions"
        A["TriangleMesh::Create..."] --> A1["CreateBox()"]
        A --> A2["CreateSphere()"]
        A --> A3["CreateCylinder()"]
        A --> A4["CreateCone()"]
        A --> A5["CreateTorus()"]
        A --> A6["CreateArrow()"]
        A --> A7["CreateMobius()"]
        
        B["PointCloud::Create..."] --> B1["CreateFromDepthImage()"]
        B --> B2["CreateFromRGBDImage()"]
        B --> B3["CreateFromVoxelGrid()"]
    end
```

Sources: [cpp/open3d/geometry/TriangleMeshFactory.cpp:15-72](). [cpp/open3d/geometry/PointCloudFactory.cpp:23-24]().

## Python Interface

Legacy geometry classes are exposed to Python via pybind11 bindings defined in `cpp/pybind/geometry/`. The Python API mirrors the C++ API with automatic type conversions for `std::vector` containers.

**Binding Architecture:**

```mermaid
flowchart TB
    subgraph "C++ Layer"
        CPP_PC["geometry::PointCloud<br/>std::vector&lt;Eigen::Vector3d&gt; points_"]
        CPP_TM["geometry::TriangleMesh<br/>std::vector&lt;Eigen::Vector3i&gt; triangles_"]
    end
    
    subgraph "pybind11 Bindings"
        Bind_PC["pybind_pointcloud.cpp<br/>pybind_pointcloud_definitions()"]
        Bind_TM["pybind_trianglemesh.cpp<br/>pybind_trianglemesh_definitions()"]
        
        Bind_PC --> DefReadWrite["def_readwrite('points', &PointCloud::points_)"]
        Bind_PC --> DefMethod["def('voxel_down_sample', &PointCloud::VoxelDownSample)"]
        
        Bind_TM --> DefReadWrite2["def_readwrite('vertices', &TriangleMesh::vertices_)"]
        Bind_TM --> DefMethod2["def('compute_vertex_normals', ...)"]
    end
    
    subgraph "Python Layer"
        PY_PC["o3d.geometry.PointCloud<br/>pcd.points (numpy array view)"]
        PY_TM["o3d.geometry.TriangleMesh<br/>mesh.vertices (numpy array view)"]
    end
    
    CPP_PC --> Bind_PC --> PY_PC
    CPP_TM --> Bind_TM --> PY_TM
```

**Key Binding Features:**
- `std::vector<Eigen::Vector3d>` exposed as NumPy array properties (e.g., `pcd.points`)
- Automatic conversion between C++ and Python types
- Member variables readable/writable via `def_readwrite`
- Methods bound with `def()` maintaining C++ signature

**Example Bindings:**

```cpp
// cpp/pybind/geometry/pointcloud.cpp:254-257
.def_readwrite("points", &PointCloud::points_,
               "``float64`` array of shape ``(num_points, 3)``, "
               "use ``numpy.asarray()`` to access data: Points "
               "coordinates.")
```

```cpp
// cpp/pybind/geometry/trianglemesh.cpp:426-429
.def_readwrite("vertices", &TriangleMesh::vertices_,
               "``float64`` array of shape ``(num_vertices, 3)``, "
               "use ``numpy.asarray()`` to access data: Vertex "
               "coordinates.")
```

Sources: [cpp/pybind/geometry/pointcloud.cpp:31-271](), [cpp/pybind/geometry/trianglemesh.cpp:28-465]().

## Usage Examples

### Visualization

Legacy geometry classes can be directly visualized using Open3D's visualization functions:

```python
import open3d as o3d

# Create a triangle mesh box
mesh = o3d.geometry.TriangleMesh.create_box(1, 2, 4)
mesh.compute_vertex_normals()
mesh.paint_uniform_color([0.8, 0.2, 0.3])

# Visualize the mesh
o3d.visualization.draw_geometries([mesh])
```

Sources: [examples/python/visualization/tensorboard_pytorch.py:27-40](). [examples/python/visualization/tensorboard_tensorflow.py:26-46]().

### Point Cloud Processing Pipeline

A typical point cloud processing pipeline might include:

1. Loading or capturing point cloud data
2. Preprocessing (removing outliers, downsampling)
3. Normal estimation
4. Feature computation
5. Registration or reconstruction
6. Visualization

```mermaid
flowchart TD
    A["Load/Capture Data"] --> B["Preprocess"]
    B --> C["Estimate Normals"]
    C --> D["Compute Features"]
    D --> E1["Registration"]
    D --> E2["Surface Reconstruction"]
    E1 --> F["Visualization"]
    E2 --> F
```

Sources: [examples/python/visualization/online_processing.py:33-34]().

## Performance Considerations

Legacy geometry classes use `std::vector` with the following performance characteristics:

**Memory Layout:**
- Contiguous memory allocation provides good cache locality
- Dynamic resizing may cause reallocation and copying
- All data resides in CPU RAM (no GPU memory)

**Operation Performance:**

| Operation | Typical Performance | Notes |
|-----------|-------------------|-------|
| Element access (`points_[i]`) | O(1) | Direct memory access |
| Sequential iteration | Very fast | Cache-friendly contiguous layout |
| Insertion/deletion | O(n) worst case | May require reallocation |
| Downsampling | O(n) to O(n²) | Depends on algorithm |
| Normal computation | O(n*k) | k = neighborhood size |
| Mesh smoothing | O(n*iterations) | Multiple passes over adjacency |

**Optimization Tips:**
1. **Pre-allocate vectors:** Use `points_.reserve(n)` before adding many points
2. **Avoid repeated downsampling:** Chain operations instead
3. **Use appropriate data structures:** For large meshes, consider precomputing `adjacency_list_`
4. **Parallel operations:** Many algorithms use OpenMP (check `#pragma omp parallel for`)
5. **For GPU acceleration:** Use `t::geometry::PointCloud` and `t::geometry::TriangleMesh` (see [Tensor-Based Geometry](#4.2))

**Example - Parallelized Point Cloud Distance:**
```cpp
// cpp/open3d/geometry/PointCloud.cpp:130-142
#pragma omp parallel for schedule(static) \
        num_threads(utility::EstimateMaxThreads())
for (int i = 0; i < (int)points_.size(); i++) {
    // Compute distance for each point in parallel
}
```

Sources: [cpp/open3d/geometry/PointCloud.cpp:125-145](), [cpp/open3d/geometry/TriangleMesh.cpp:930-936]().

## Relationship with Tensor-Based Geometry

The legacy geometry classes described in this document are complemented by newer tensor-based geometry classes in Open3D (namespace `open3d::t::geometry`). The tensor-based classes provide similar functionality but with GPU acceleration support.

```mermaid
flowchart LR
    subgraph "Legacy Geometry (CPU)"
        A["geometry::PointCloud"]
        B["geometry::TriangleMesh"]
        C["geometry::Image"]
    end
    
    subgraph "Tensor Geometry (CPU/GPU)"
        D["t::geometry::PointCloud"]
        E["t::geometry::TriangleMesh"]
        F["t::geometry::Image"]
    end
    
    A <-.-> D
    B <-.-> E
    C <-.-> F
```

The legacy classes are more mature and have a wider range of implemented algorithms, while the tensor-based classes offer better performance for large datasets through GPU acceleration.

Sources: [CHANGELOG.md:11-12](). [CHANGELOG.md:74-75]().

---

# Page: Tensor-Based Geometry

# Tensor-Based Geometry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/benchmarks/t/geometry/PointCloud.cpp](cpp/benchmarks/t/geometry/PointCloud.cpp)
- [cpp/open3d/geometry/HalfEdgeTriangleMesh.cpp](cpp/open3d/geometry/HalfEdgeTriangleMesh.cpp)
- [cpp/open3d/geometry/SurfaceReconstructionAlphaShape.cpp](cpp/open3d/geometry/SurfaceReconstructionAlphaShape.cpp)
- [cpp/open3d/io/PointCloudIO.cpp](cpp/open3d/io/PointCloudIO.cpp)
- [cpp/open3d/io/PointCloudIO.h](cpp/open3d/io/PointCloudIO.h)
- [cpp/open3d/io/file_format/FilePTS.cpp](cpp/open3d/io/file_format/FilePTS.cpp)
- [cpp/open3d/io/file_format/FileXYZ.cpp](cpp/open3d/io/file_format/FileXYZ.cpp)
- [cpp/open3d/t/geometry/PointCloud.cpp](cpp/open3d/t/geometry/PointCloud.cpp)
- [cpp/open3d/t/geometry/PointCloud.h](cpp/open3d/t/geometry/PointCloud.h)
- [cpp/open3d/t/geometry/TensorMap.cpp](cpp/open3d/t/geometry/TensorMap.cpp)
- [cpp/open3d/t/geometry/TensorMap.h](cpp/open3d/t/geometry/TensorMap.h)
- [cpp/open3d/t/geometry/TriangleMesh.cpp](cpp/open3d/t/geometry/TriangleMesh.cpp)
- [cpp/open3d/t/geometry/TriangleMesh.h](cpp/open3d/t/geometry/TriangleMesh.h)
- [cpp/open3d/t/geometry/TriangleMeshFactory.cpp](cpp/open3d/t/geometry/TriangleMeshFactory.cpp)
- [cpp/open3d/t/geometry/VtkUtils.cpp](cpp/open3d/t/geometry/VtkUtils.cpp)
- [cpp/open3d/t/geometry/VtkUtils.h](cpp/open3d/t/geometry/VtkUtils.h)
- [cpp/open3d/t/geometry/kernel/PointCloud.h](cpp/open3d/t/geometry/kernel/PointCloud.h)
- [cpp/open3d/t/geometry/kernel/PointCloudCPU.cpp](cpp/open3d/t/geometry/kernel/PointCloudCPU.cpp)
- [cpp/open3d/t/geometry/kernel/PointCloudCUDA.cu](cpp/open3d/t/geometry/kernel/PointCloudCUDA.cu)
- [cpp/open3d/t/geometry/kernel/PointCloudImpl.h](cpp/open3d/t/geometry/kernel/PointCloudImpl.h)
- [cpp/open3d/t/geometry/kernel/Transform.cpp](cpp/open3d/t/geometry/kernel/Transform.cpp)
- [cpp/open3d/t/io/CMakeLists.txt](cpp/open3d/t/io/CMakeLists.txt)
- [cpp/open3d/t/io/PointCloudIO.cpp](cpp/open3d/t/io/PointCloudIO.cpp)
- [cpp/open3d/t/io/PointCloudIO.h](cpp/open3d/t/io/PointCloudIO.h)
- [cpp/open3d/t/io/file_format/FilePLY.cpp](cpp/open3d/t/io/file_format/FilePLY.cpp)
- [cpp/open3d/t/io/file_format/FilePTS.cpp](cpp/open3d/t/io/file_format/FilePTS.cpp)
- [cpp/open3d/t/io/file_format/FileSPLAT.cpp](cpp/open3d/t/io/file_format/FileSPLAT.cpp)
- [cpp/open3d/t/io/file_format/FileTXT.cpp](cpp/open3d/t/io/file_format/FileTXT.cpp)
- [cpp/pybind/t/geometry/pointcloud.cpp](cpp/pybind/t/geometry/pointcloud.cpp)
- [cpp/pybind/t/geometry/tensormap.cpp](cpp/pybind/t/geometry/tensormap.cpp)
- [cpp/pybind/t/geometry/trianglemesh.cpp](cpp/pybind/t/geometry/trianglemesh.cpp)
- [cpp/pybind/t/io/io.cpp](cpp/pybind/t/io/io.cpp)
- [cpp/pybind/t/io/io.h](cpp/pybind/t/io/io.h)
- [cpp/pybind/t/t.cpp](cpp/pybind/t/t.cpp)
- [cpp/tests/io/PointCloudIO.cpp](cpp/tests/io/PointCloudIO.cpp)
- [cpp/tests/io/file_format/FileXYZ.cpp](cpp/tests/io/file_format/FileXYZ.cpp)
- [cpp/tests/t/geometry/PointCloud.cpp](cpp/tests/t/geometry/PointCloud.cpp)
- [cpp/tests/t/geometry/TriangleMesh.cpp](cpp/tests/t/geometry/TriangleMesh.cpp)
- [cpp/tests/t/io/PointCloudIO.cpp](cpp/tests/t/io/PointCloudIO.cpp)
- [python/test/core/test_sycl_utils.py](python/test/core/test_sycl_utils.py)
- [python/test/io/test_io.py](python/test/io/test_io.py)
- [python/test/t/geometry/test_pointcloud.py](python/test/t/geometry/test_pointcloud.py)
- [python/test/t/geometry/test_tensormap.py](python/test/t/geometry/test_tensormap.py)
- [python/test/t/geometry/test_trianglemesh.py](python/test/t/geometry/test_trianglemesh.py)

</details>



## Purpose and Scope

This page documents the modern tensor-based geometry classes in Open3D's `t::geometry::` namespace. These classes use `core::Tensor` for storage and provide device-agnostic geometry processing across CPU, CUDA, and SYCL backends. They replace the legacy `geometry::` classes that use `std::vector` for storage. For information about the legacy geometry classes, see [Legacy Geometry Classes](#4.1). For details on the underlying `core::Tensor` system, see [Tensor System](#3.1).

The tensor-based geometry system provides:
- **Device-agnostic operations**: Seamlessly work with geometries on CPU, CUDA, or SYCL devices
- **Flexible attribute storage**: Store arbitrary attributes using `TensorMap` key-value containers
- **Zero-copy interoperability**: Direct memory sharing with NumPy, PyTorch, and TensorFlow via DLPack
- **Unified processing**: Consistent API across point clouds, meshes, and other geometric primitives

## Architecture Overview

### Class Hierarchy and Storage Model

```mermaid
graph TB
    subgraph "Base Classes"
        Geometry["t::geometry::Geometry<br/>(abstract base)"]
        DrawableGeometry["t::geometry::DrawableGeometry<br/>(interface)"]
    end
    
    subgraph "Core Storage"
        Tensor["core::Tensor<br/>Multi-dimensional array<br/>Device-agnostic"]
        Device["core::Device<br/>CPU/CUDA/SYCL"]
        Dtype["core::Dtype<br/>Float32/Float64/Int32/Int64/etc"]
        TensorMap["t::geometry::TensorMap<br/>Key-value attribute storage<br/>Primary key tracking"]
        
        Tensor --> Device
        Tensor --> Dtype
        TensorMap --> Tensor
    end
    
    subgraph "Geometry Classes"
        PointCloud["t::geometry::PointCloud<br/>point_attr_: TensorMap<br/>Primary: 'positions'"]
        TriangleMesh["t::geometry::TriangleMesh<br/>vertex_attr_: TensorMap<br/>triangle_attr_: TensorMap<br/>Primary: 'positions', 'indices'"]
        
        Geometry --> PointCloud
        Geometry --> TriangleMesh
        DrawableGeometry --> PointCloud
        DrawableGeometry --> TriangleMesh
        
        PointCloud --> TensorMap
        TriangleMesh --> TensorMap
    end
    
    subgraph "Operations"
        Transform["Transform()<br/>Translate()<br/>Rotate()<br/>Scale()"]
        Sampling["VoxelDownSample()<br/>UniformDownSample()<br/>FarthestPointDownSample()"]
        Filtering["RemoveRadiusOutliers()<br/>RemoveStatisticalOutliers()<br/>RemoveDuplicatedPoints()"]
        Normals["EstimateNormals()<br/>NormalizeNormals()<br/>OrientNormals...()"]
        
        PointCloud --> Transform
        PointCloud --> Sampling
        PointCloud --> Filtering
        PointCloud --> Normals
        TriangleMesh --> Transform
    end
```

**Sources:** [cpp/open3d/t/geometry/PointCloud.h:34-81](), [cpp/open3d/t/geometry/TriangleMesh.h:30-96](), [cpp/open3d/t/geometry/TensorMap.h](), [cpp/open3d/core/Tensor.h]()

### Attribute Storage Model

The tensor-based geometry classes use `TensorMap` for flexible attribute storage. Each geometry type has one or more `TensorMap` instances:

| Geometry Type | TensorMap Members | Primary Keys |
|---------------|-------------------|--------------|
| `PointCloud` | `point_attr_` | `"positions"` |
| `TriangleMesh` | `vertex_attr_`, `triangle_attr_` | `"positions"`, `"indices"` |
| `LineSet` | `point_attr_`, `line_attr_` | `"positions"`, `"indices"` |

**Sources:** [cpp/open3d/t/geometry/PointCloud.cpp:48-51](), [cpp/open3d/t/geometry/TriangleMesh.cpp:65-69]()

## TensorMap Attribute System

### Attribute Categories

```mermaid
graph LR
    subgraph "TensorMap Structure"
        TensorMap["TensorMap<br/>map&lt;string, Tensor&gt;<br/>primary_key_"]
        
        Primary["Primary Attributes<br/>Required, cannot be removed"]
        Common["Common Attributes<br/>Optional, recognized by algorithms"]
        Custom["Custom Attributes<br/>User-defined, arbitrary"]
        
        TensorMap --> Primary
        TensorMap --> Common
        TensorMap --> Custom
    end
    
    subgraph "PointCloud Attributes"
        PP["'positions' (N,3)<br/>REQUIRED<br/>Float32/Float64"]
        PN["'normals' (N,3)<br/>Float32/Float64"]
        PC["'colors' (N,3)<br/>Float32/Float64/UInt8"]
        PI["'intensities' (N,1)<br/>Any dtype"]
        PL["'labels' (N,K)<br/>Custom shape/dtype"]
        
        Primary --> PP
        Common --> PN
        Common --> PC
        Custom --> PI
        Custom --> PL
    end
    
    subgraph "TriangleMesh Attributes"
        VP["vertex: 'positions' (N,3)<br/>REQUIRED"]
        TI["triangle: 'indices' (M,3)<br/>REQUIRED<br/>Int32/Int64"]
        VN["vertex: 'normals' (N,3)"]
        VC["vertex: 'colors' (N,3)"]
        TN["triangle: 'normals' (M,3)"]
        TC["triangle: 'colors' (M,3)"]
        
        Primary --> VP
        Primary --> TI
        Common --> VN
        Common --> VC
        Common --> TN
        Common --> TC
    end
```

**Sources:** [cpp/open3d/t/geometry/PointCloud.h:36-81](), [cpp/open3d/t/geometry/TriangleMesh.h:30-95](), [cpp/pybind/t/geometry/pointcloud.cpp:54-97]()

### TensorMap API

The `TensorMap` class provides dictionary-like access to geometry attributes with primary key tracking:

```cpp
// Key methods in TensorMap
class TensorMap {
    std::string GetPrimaryKey() const;
    bool Contains(const std::string& key) const;
    void Erase(const std::string& key);  // Cannot erase primary key
    core::Tensor& at(const std::string& key);
    core::Tensor& operator[](const std::string& key);
    // ... iterator support ...
};
```

**Sources:** [cpp/open3d/t/geometry/TensorMap.h](), [cpp/pybind/t/geometry/tensormap.cpp]()

## PointCloud

### Class Structure

```mermaid
graph TB
    subgraph "PointCloud Components"
        PC["t::geometry::PointCloud"]
        Attr["point_attr_: TensorMap<br/>Primary key: 'positions'"]
        Dev["device_: core::Device"]
        
        PC --> Attr
        PC --> Dev
    end
    
    subgraph "Attribute Access Methods"
        GetPos["GetPointPositions()<br/>GetPointColors()<br/>GetPointNormals()"]
        SetPos["SetPointPositions(tensor)<br/>SetPointColors(tensor)<br/>SetPointNormals(tensor)"]
        HasPos["HasPointPositions()<br/>HasPointColors()<br/>HasPointNormals()"]
        Generic["GetPointAttr(key)<br/>SetPointAttr(key, tensor)<br/>HasPointAttr(key)<br/>RemovePointAttr(key)"]
        
        PC --> GetPos
        PC --> SetPos
        PC --> HasPos
        PC --> Generic
    end
    
    subgraph "Operations"
        Spatial["GetMinBound()<br/>GetMaxBound()<br/>GetCenter()"]
        Xform["Transform(4x4)<br/>Translate(3)<br/>Rotate(3x3)<br/>Scale(scalar)"]
        Sample["VoxelDownSample(voxel_size)<br/>UniformDownSample(every_k)<br/>RandomDownSample(ratio)<br/>FarthestPointDownSample(n)"]
        Filter["SelectByMask(mask)<br/>SelectByIndex(indices)<br/>RemoveRadiusOutliers(nb, r)<br/>RemoveStatisticalOutliers(nb, std)<br/>RemoveDuplicatedPoints()<br/>RemoveNonFinitePoints()"]
        Normal["EstimateNormals(max_nn, radius)<br/>NormalizeNormals()<br/>OrientNormalsToAlignWithDirection()<br/>OrientNormalsTowardsCameraLocation()<br/>OrientNormalsConsistentTangentPlane()"]
        Color["EstimateColorGradients(max_nn, radius)<br/>PaintUniformColor(color)"]
        
        PC --> Spatial
        PC --> Xform
        PC --> Sample
        PC --> Filter
        PC --> Normal
        PC --> Color
    end
```

**Sources:** [cpp/open3d/t/geometry/PointCloud.h:81-551](), [cpp/open3d/t/geometry/PointCloud.cpp]()

### Constructors and Initialization

The `PointCloud` class provides multiple construction patterns:

```cpp
// Empty point cloud on specified device
PointCloud(const core::Device& device = core::Device("CPU:0"));

// From points tensor (shape {N, 3})
PointCloud(const core::Tensor& points);

// From attribute map (must contain "positions")
PointCloud(const std::unordered_map<std::string, core::Tensor>& map_keys_to_tensors);
```

**Sources:** [cpp/open3d/t/geometry/PointCloud.h:83-102](), [cpp/open3d/t/geometry/PointCloud.cpp:48-71](), [cpp/pybind/t/geometry/pointcloud.cpp:105-113]()

### Attribute Validation

The `HasPointAttr()` method validates attributes by checking three conditions:

1. Attribute key exists in `point_attr_`
2. Attribute tensor length equals positions length
3. Attribute tensor length > 0

This ensures attribute consistency across the point cloud.

**Sources:** [cpp/open3d/t/geometry/PointCloud.h:188-191](), [cpp/tests/t/geometry/PointCloud.cpp:224-252]()

### Downsampling Operations

| Method | Description | Device Support | Key Parameters |
|--------|-------------|----------------|----------------|
| `VoxelDownSample()` | Grid-based averaging | CPU, CUDA, SYCL | `voxel_size`, `reduction="mean"` |
| `UniformDownSample()` | Regular interval sampling | CPU, CUDA, SYCL | `every_k_points` |
| `RandomDownSample()` | Random selection | CPU, CUDA, SYCL | `sampling_ratio` |
| `FarthestPointDownSample()` | Iterative farthest point | CPU, CUDA, SYCL | `num_samples`, `start_index` |

**Sources:** [cpp/open3d/t/geometry/PointCloud.cpp:279-423](), [cpp/pybind/t/geometry/pointcloud.cpp:217-263]()

### Normal Estimation

```mermaid
graph LR
    subgraph "Normal Estimation Pipeline"
        Input["Input: PointCloud<br/>with positions"]
        
        Search["Neighbor Search<br/>KNN / Radius / Hybrid"]
        
        Cov["Compute Covariances<br/>EstimateCovariancesUsing...()"]
        
        Eigen["Eigen Decomposition<br/>Smallest eigenvalue → normal"]
        
        Orient["Optional Orientation<br/>OrientNormalsTo...()"]
        
        Output["Output: PointCloud<br/>with normals attribute"]
        
        Input --> Search
        Search --> Cov
        Cov --> Eigen
        Eigen --> Orient
        Orient --> Output
    end
    
    subgraph "Search Methods"
        KNN["KNN: max_nn only<br/>EstimateCovariancesUsingKNNSearchCPU/CUDA"]
        Radius["Radius: radius only<br/>EstimateCovariancesUsingRadiusSearchCPU/CUDA"]
        Hybrid["Hybrid: max_nn + radius<br/>EstimateCovariancesUsingHybridSearchCPU/CUDA"]
        
        Search --> KNN
        Search --> Radius
        Search --> Hybrid
    end
```

**Sources:** [cpp/open3d/t/geometry/PointCloud.cpp:618-710](), [cpp/open3d/t/geometry/kernel/PointCloudImpl.h](), [cpp/pybind/t/geometry/pointcloud.cpp:311-320]()

### Factory Methods

The `PointCloud` class provides factory methods for creating point clouds from depth images:

| Method | Input | Output Attributes |
|--------|-------|-------------------|
| `CreateFromDepthImage()` | Depth image + intrinsics | `positions` (optional: `normals`) |
| `CreateFromRGBDImage()` | RGBD image + intrinsics | `positions`, `colors` (optional: `normals`) |

**Sources:** [cpp/open3d/t/geometry/PointCloud.h:577-611](), [cpp/open3d/t/geometry/PointCloud.cpp:870-979](), [cpp/pybind/t/geometry/pointcloud.cpp:406-430]()

## TriangleMesh

### Class Structure

```mermaid
graph TB
    subgraph "TriangleMesh Components"
        TM["t::geometry::TriangleMesh"]
        VAttr["vertex_attr_: TensorMap<br/>Primary key: 'positions'"]
        TAttr["triangle_attr_: TensorMap<br/>Primary key: 'indices'"]
        Dev["device_: core::Device"]
        Mat["material_: Material<br/>(optional)"]
        
        TM --> VAttr
        TM --> TAttr
        TM --> Dev
        TM --> Mat
    end
    
    subgraph "Vertex Attributes"
        VPos["'positions' (N,3)<br/>Float32/Float64<br/>REQUIRED"]
        VNorm["'normals' (N,3)"]
        VCol["'colors' (N,3)"]
        VTex["'texture_uvs' (N,2)"]
        VCustom["Custom attributes"]
        
        VAttr --> VPos
        VAttr --> VNorm
        VAttr --> VCol
        VAttr --> VTex
        VAttr --> VCustom
    end
    
    subgraph "Triangle Attributes"
        TInd["'indices' (M,3)<br/>Int32/Int64<br/>REQUIRED"]
        TNorm["'normals' (M,3)"]
        TCol["'colors' (M,3)"]
        TTex["'texture_uvs' (M,3,2)"]
        TCustom["Custom attributes"]
        
        TAttr --> TInd
        TAttr --> TNorm
        TAttr --> TCol
        TAttr --> TTex
        TAttr --> TCustom
    end
```

**Sources:** [cpp/open3d/t/geometry/TriangleMesh.h:96-365](), [cpp/open3d/t/geometry/TriangleMesh.cpp:65-85](), [cpp/pybind/t/geometry/trianglemesh.cpp:26-82]()

### Dual TensorMap Architecture

Unlike `PointCloud` which has a single `TensorMap`, `TriangleMesh` maintains two separate attribute containers:

- **`vertex_attr_`**: Stores per-vertex data (positions, normals, colors, etc.)
- **`triangle_attr_`**: Stores per-triangle data (indices, normals, colors, etc.)

Each has its own primary key and attribute validation logic.

**Sources:** [cpp/open3d/t/geometry/TriangleMesh.h:130-246](), [cpp/open3d/t/geometry/TriangleMesh.cpp:87-141]()

### Normal Computation

```cpp
// Compute triangle normals from vertex positions
TriangleMesh& ComputeTriangleNormals(bool normalized = true);

// Compute vertex normals by averaging adjacent triangle normals
TriangleMesh& ComputeVertexNormals(bool normalized = true);

// Normalize existing normals to unit length
TriangleMesh& NormalizeNormals();
```

The implementation uses device-specific kernels:
- CPU: [cpp/open3d/t/geometry/kernel/TriangleMeshCPU.cpp]()
- CUDA: [cpp/open3d/t/geometry/kernel/TriangleMeshCUDA.cu]()

**Sources:** [cpp/open3d/t/geometry/TriangleMesh.cpp:198-305](), [cpp/pybind/t/geometry/trianglemesh.cpp:190-201]()

### Mesh Factory Methods

The `TriangleMesh` class provides static factory methods for primitive shapes:

| Method | Description | Parameters |
|--------|-------------|------------|
| `CreateBox()` | Axis-aligned box | `width`, `height`, `depth` |
| `CreateSphere()` | UV sphere | `radius`, `resolution` |
| `CreateTetrahedron()` | Regular tetrahedron | `radius` |
| `CreateOctahedron()` | Regular octahedron | `radius` |
| `CreateIcosahedron()` | Regular icosahedron | `radius` |
| `CreateCylinder()` | Cylinder | `radius`, `height`, `resolution`, `split` |
| `CreateCone()` | Cone | `radius`, `height`, `resolution`, `split` |
| `CreateTorus()` | Torus | `torus_radius`, `tube_radius`, resolutions |
| `CreateArrow()` | Arrow (cylinder + cone) | radii, heights, resolutions |
| `CreateCoordinateFrame()` | RGB axes | `size`, `origin` |
| `CreateMobius()` | Möbius strip | `length_split`, `width_split`, `twists` |
| `CreateText()` | Text mesh | `text`, `depth` |

All factory methods accept `float_dtype`, `int_dtype`, and `device` parameters.

**Sources:** [cpp/open3d/t/geometry/TriangleMesh.h:367-452](), [cpp/open3d/t/geometry/TriangleMeshFactory.cpp](), [cpp/pybind/t/geometry/trianglemesh.cpp:345-527]()

### Advanced Operations

```mermaid
graph TB
    subgraph "Mesh Processing Operations"
        Input["TriangleMesh"]
        
        Clip["ClipPlane(point, normal)<br/>Returns clipped mesh"]
        Slice["SlicePlane(point, normal, values)<br/>Returns LineSet contours"]
        Simplify["SimplifyQuadricDecimation(ratio)<br/>Garland-Heckbert decimation"]
        Boolean["Boolean Operations<br/>Union/Intersection/Difference"]
        Isosurface["CreateIsosurfaces(volume, values)<br/>Flying Edges algorithm"]
        Convex["ComputeConvexHull(joggle)<br/>QHull-based"]
        
        Input --> Clip
        Input --> Slice
        Input --> Simplify
        Input --> Boolean
        Input --> Convex
    end
    
    subgraph "VTK Integration"
        VTK["vtkPolyData<br/>Intermediate representation"]
        
        Clip --> VTK
        Slice --> VTK
        Simplify --> VTK
        Boolean --> VTK
    end
```

**Sources:** [cpp/open3d/t/geometry/TriangleMesh.cpp:1097-1501](), [cpp/open3d/t/geometry/VtkUtils.cpp](), [cpp/pybind/t/geometry/trianglemesh.cpp:278-644]()

## Device Transfer and Memory Management

### Device Transfer API

```mermaid
graph LR
    subgraph "Device Transfer Methods"
        Geom["Geometry on Device A"]
        
        To["To(device, copy)<br/>Transfer to target device"]
        Clone["Clone()<br/>Deep copy on same device"]
        CPU["cpu()<br/>Convenience for To(CPU:0)"]
        CUDA["cuda(device_id)<br/>Convenience for To(CUDA:N)"]
        
        Geom --> To
        Geom --> Clone
        Geom --> CPU
        Geom --> CUDA
    end
    
    subgraph "Copy Semantics"
        NoCopy["copy=false<br/>Return same if already on device<br/>Otherwise transfer"]
        YesCopy["copy=true<br/>Always create new copy"]
        
        To --> NoCopy
        To --> YesCopy
    end
    
    subgraph "Attribute Transfer"
        AllAttr["All TensorMap attributes<br/>transferred atomically"]
        
        To --> AllAttr
    end
```

**Sources:** [cpp/open3d/t/geometry/PointCloud.h:218-226](), [cpp/open3d/t/geometry/PointCloud.cpp:111-122](), [cpp/pybind/t/geometry/pointcloud.cpp:161-181]()

### Example Usage

```python
# Create on CPU
pcd = o3d.t.geometry.PointCloud(o3d.core.Device("CPU:0"))
pcd.point.positions = o3d.core.Tensor([[0, 0, 0]], dtype=o3d.core.float32)

# Transfer to CUDA (no copy if already there)
pcd_cuda = pcd.cuda(0)  # Equivalent to pcd.to(o3d.core.Device("CUDA:0"))

# Force copy on same device
pcd_copy = pcd.clone()  # Equivalent to pcd.to(pcd.device, copy=True)

# Transfer back to CPU
pcd_cpu = pcd_cuda.cpu()
```

**Sources:** [python/test/t/geometry/test_pointcloud.py](), [cpp/tests/t/geometry/PointCloud.cpp:116-170]()

### Device Compatibility Rules

All attributes in a geometry must reside on the same device:

```cpp
// Device check in SetPointAttr
void SetPointAttr(const std::string& key, const core::Tensor& value) {
    if (value.GetDevice() != device_) {
        utility::LogError("Attribute device {} != Pointcloud's device {}.",
                          value.GetDevice().ToString(), device_.ToString());
    }
    point_attr_[key] = value;
}
```

**Sources:** [cpp/open3d/t/geometry/PointCloud.h:158-164](), [cpp/tests/t/geometry/PointCloud.cpp:172-192]()

## Python Interface

### Attribute Access Pattern

Python bindings expose `TensorMap` objects as properties with dictionary-like access:

```python
import open3d as o3d
import open3d.core as o3c

# Create point cloud
pcd = o3d.t.geometry.PointCloud(device=o3c.Device("CPU:0"))

# Access TensorMap (read-only property)
point_attrs = pcd.point

# Set attributes (dictionary-like)
pcd.point.positions = o3c.Tensor([[0, 0, 0], [1, 1, 1]], dtype=o3c.float32)
pcd.point.colors = o3c.Tensor([[255, 0, 0], [0, 255, 0]], dtype=o3c.uint8)
pcd.point.custom_labels = o3c.Tensor([[0], [1]], dtype=o3c.int32)

# Check existence
if "colors" in pcd.point:
    colors = pcd.point.colors

# Iterate over attributes
for key in pcd.point.keys():
    print(f"{key}: {pcd.point[key].shape}")
```

**Sources:** [cpp/pybind/t/geometry/pointcloud.cpp:153-158](), [cpp/pybind/t/geometry/trianglemesh.cpp:142-147](), [python/test/t/geometry/test_pointcloud.py:22-47]()

### NumPy Interoperability

Tensor-based geometries support zero-copy conversion with NumPy arrays:

```python
import numpy as np

# From NumPy (shares memory if possible)
points_np = np.array([[0, 0, 0], [1, 1, 1]], dtype=np.float32)
points_tensor = o3c.Tensor.from_numpy(points_np)
pcd.point.positions = points_tensor

# To NumPy (shares memory if on CPU)
positions_np = pcd.point.positions.numpy()
```

**Sources:** [cpp/pybind/core/tensor.cpp](), [python/test/t/geometry/test_pointcloud.py]()

### Pickle Support

Both `PointCloud` and `TriangleMesh` support Python pickle serialization:

```python
import pickle

# Serialize
with open("pointcloud.pkl", "wb") as f:
    pickle.dump(pcd, f)

# Deserialize
with open("pointcloud.pkl", "rb") as f:
    pcd_loaded = pickle.load(f)
```

The pickle protocol saves the device, all attributes, and handles device availability gracefully (falls back to CPU if target device unavailable).

**Sources:** [cpp/pybind/t/geometry/pointcloud.cpp:118-151](), [cpp/pybind/t/geometry/trianglemesh.cpp:102-136](), [python/test/t/geometry/test_pointcloud.py]()

## Conversion with Legacy Geometries

### Conversion API

```mermaid
graph LR
    subgraph "Legacy Geometry"
        LegacyPC["geometry::PointCloud<br/>std::vector&lt;Eigen::Vector3d&gt; points_<br/>std::vector&lt;Eigen::Vector3d&gt; normals_<br/>std::vector&lt;Eigen::Vector3d&gt; colors_"]
        LegacyTM["geometry::TriangleMesh<br/>std::vector&lt;Eigen::Vector3d&gt; vertices_<br/>std::vector&lt;Eigen::Vector3i&gt; triangles_<br/>..."]
    end
    
    subgraph "Tensor Geometry"
        TensorPC["t::geometry::PointCloud<br/>TensorMap point_attr_<br/>core::Tensor positions"]
        TensorTM["t::geometry::TriangleMesh<br/>TensorMap vertex_attr_<br/>TensorMap triangle_attr_"]
    end
    
    LegacyPC -->|"FromLegacy(legacy, dtype, device)"| TensorPC
    TensorPC -->|"ToLegacy()"| LegacyPC
    
    LegacyTM -->|"FromLegacy(legacy, float_dtype, int_dtype, device)"| TensorTM
    TensorTM -->|"ToLegacy()"| LegacyTM
```

**Sources:** [cpp/open3d/t/geometry/PointCloud.h:618-626](), [cpp/open3d/t/geometry/PointCloud.cpp:1036-1084](), [cpp/open3d/t/geometry/TriangleMesh.cpp:370-511]()

### Conversion Details

#### PointCloud Conversion

```cpp
// Legacy -> Tensor (with dtype and device specification)
static PointCloud FromLegacy(const open3d::geometry::PointCloud& pcd_legacy,
                             core::Dtype dtype = core::Float32,
                             const core::Device& device = core::Device("CPU:0"));

// Tensor -> Legacy (always on CPU, Float64)
open3d::geometry::PointCloud ToLegacy() const;
```

Attributes converted:
- `points_` ↔ `positions`
- `normals_` ↔ `normals`
- `colors_` ↔ `colors`

**Sources:** [cpp/open3d/t/geometry/PointCloud.cpp:1036-1084](), [cpp/pybind/t/geometry/pointcloud.cpp:431-434]()

#### TriangleMesh Conversion

```cpp
// Legacy -> Tensor
static TriangleMesh FromLegacy(const open3d::geometry::TriangleMesh& mesh_legacy,
                               core::Dtype float_dtype = core::Float32,
                               core::Dtype int_dtype = core::Int64,
                               const core::Device& device = core::Device("CPU:0"));

// Tensor -> Legacy
open3d::geometry::TriangleMesh ToLegacy() const;
```

Attributes converted:
- Vertices: `vertices_` ↔ `vertex.positions`
- Triangles: `triangles_` ↔ `triangle.indices`
- Vertex normals/colors: `vertex_normals_`, `vertex_colors_`
- Triangle normals/UVs: `triangle_normals_`, `triangle_uvs_` ↔ `texture_uvs`
- Materials: First material only (tensor-based supports single material)

**Sources:** [cpp/open3d/t/geometry/TriangleMesh.cpp:370-511](), [cpp/pybind/t/geometry/trianglemesh.cpp:245-276]()

### Performance Considerations

The conversion process involves memory allocation and data copying:

1. **Memory allocation**: New tensors/vectors created for target representation
2. **Type conversion**: May involve dtype conversion (e.g., Float64 → Float32)
3. **Device transfer**: Implicit CPU transfer for legacy geometries

For performance-critical code, prefer staying in tensor representation when possible.

**Sources:** [cpp/benchmarks/t/geometry/PointCloud.cpp:23-57]()

## File I/O Integration

### Supported Formats

The tensor-based I/O system supports the following formats with full attribute preservation:

| Format | Extension | Read Support | Write Support | Special Attributes |
|--------|-----------|--------------|---------------|-------------------|
| PLY | `.ply` | ✓ | ✓ | 3DGS attributes, custom properties |
| SPLAT | `.splat` | ✓ | ✓ | Gaussian Splatting (56 bytes/point) |
| NPZ | `.npz` | ✓ | ✓ | All attributes as NumPy arrays |
| PCD | `.pcd` | ✓ | ✓ | Viewpoint metadata |
| Text | `.xyz`, `.xyzn`, `.xyzrgb`, `.xyzi`, `.xyzd` | ✓ | ✓ | Format-specific columns |
| PTS | `.pts` | ✓ | ✓ | Intensity, color |

**Sources:** [cpp/open3d/t/io/PointCloudIO.cpp:24-58](), [cpp/open3d/t/io/file_format/FilePLY.cpp](), [cpp/open3d/t/io/file_format/FileSPLAT.cpp]()

### 3D Gaussian Splatting Support

The PLY and SPLAT formats support 3D Gaussian Splatting attributes:

| Attribute | Shape | Description |
|-----------|-------|-------------|
| `f_dc` | (N, 3) | DC component of spherical harmonics |
| `f_rest` | (N, 45) | Higher-order SH coefficients (15×3) |
| `opacity` | (N, 1) | Gaussian opacity |
| `scale` | (N, 3) | Gaussian scale parameters |
| `rot` | (N, 4) | Quaternion rotation |

**Sources:** [cpp/open3d/t/io/file_format/FilePLY.cpp:25-29](), [cpp/open3d/t/io/file_format/FileSPLAT.cpp:28-31](), [cpp/tests/t/io/PointCloudIO.cpp:218-373]()

### I/O Example

```python
import open3d as o3d

# Read point cloud with all attributes
pcd = o3d.t.io.read_point_cloud("model.ply")

# Access 3DGS attributes if present
if "f_dc" in pcd.point:
    print(f"Gaussian Splatting data: {pcd.point.f_dc.shape}")

# Write with custom attributes preserved
o3d.t.io.write_point_cloud("output.ply", pcd)

# NPZ format preserves all attributes exactly
o3d.t.io.write_point_cloud("output.npz", pcd)
```

**Sources:** [cpp/open3d/t/io/PointCloudIO.cpp:60-108](), [python/test/t/io/test_pointcloud_io.py]()

---

# Page: Surface Reconstruction

# Surface Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/open3d/geometry/Geometry3D.h](cpp/open3d/geometry/Geometry3D.h)
- [cpp/open3d/geometry/LineSet.cpp](cpp/open3d/geometry/LineSet.cpp)
- [cpp/open3d/geometry/LineSet.h](cpp/open3d/geometry/LineSet.h)
- [cpp/open3d/geometry/MeshBase.cpp](cpp/open3d/geometry/MeshBase.cpp)
- [cpp/open3d/geometry/MeshBase.h](cpp/open3d/geometry/MeshBase.h)
- [cpp/open3d/geometry/Octree.cpp](cpp/open3d/geometry/Octree.cpp)
- [cpp/open3d/geometry/Octree.h](cpp/open3d/geometry/Octree.h)
- [cpp/open3d/geometry/PointCloudPlanarPatchDetection.cpp](cpp/open3d/geometry/PointCloudPlanarPatchDetection.cpp)
- [cpp/open3d/geometry/SurfaceReconstructionBallPivoting.cpp](cpp/open3d/geometry/SurfaceReconstructionBallPivoting.cpp)
- [cpp/open3d/geometry/SurfaceReconstructionPoisson.cpp](cpp/open3d/geometry/SurfaceReconstructionPoisson.cpp)
- [cpp/open3d/geometry/TetraMesh.cpp](cpp/open3d/geometry/TetraMesh.cpp)
- [cpp/open3d/geometry/TriangleMesh.cpp](cpp/open3d/geometry/TriangleMesh.cpp)
- [cpp/open3d/geometry/TriangleMesh.h](cpp/open3d/geometry/TriangleMesh.h)
- [cpp/open3d/geometry/TriangleMeshFactory.cpp](cpp/open3d/geometry/TriangleMeshFactory.cpp)
- [cpp/open3d/geometry/TriangleMeshSimplification.cpp](cpp/open3d/geometry/TriangleMeshSimplification.cpp)
- [cpp/pybind/geometry/trianglemesh.cpp](cpp/pybind/geometry/trianglemesh.cpp)
- [cpp/tests/geometry/TetraMesh.cpp](cpp/tests/geometry/TetraMesh.cpp)
- [cpp/tests/geometry/TriangleMesh.cpp](cpp/tests/geometry/TriangleMesh.cpp)
- [docs/docker.in.rst](docs/docker.in.rst)
- [docs/jupyter/geometry/pointcloud.ipynb](docs/jupyter/geometry/pointcloud.ipynb)
- [docs/tutorial/visualization/cpu_rendering.rst](docs/tutorial/visualization/cpu_rendering.rst)
- [examples/python/visualization/online_processing.py](examples/python/visualization/online_processing.py)
- [examples/python/visualization/tensorboard_pytorch.py](examples/python/visualization/tensorboard_pytorch.py)
- [examples/python/visualization/tensorboard_tensorflow.py](examples/python/visualization/tensorboard_tensorflow.py)

</details>



Surface reconstruction is the process of creating a continuous surface (mesh) from a set of discrete points (point cloud). Open3D provides several algorithms for surface reconstruction, allowing users to convert point clouds into triangle meshes that can be used for visualization, analysis, and further processing.

This page covers the surface reconstruction algorithms available in Open3D, their implementation details, and usage patterns. For information about point cloud processing, see [Geometry Processing](#4).

## Overview of Surface Reconstruction in Open3D

Open3D implements three main surface reconstruction algorithms:

1. **Poisson Surface Reconstruction** - Creates watertight meshes using an implicit function approach
2. **Ball Pivoting Algorithm (BPA)** - Incrementally builds a mesh by rolling a ball on the point cloud
3. **Alpha Shapes** - Generalizes the convex hull to create meshes with concavities

These algorithms are implemented as static methods in the `TriangleMesh` class, making them accessible through both C++ and Python interfaces.

```mermaid
flowchart LR
    subgraph "Input"
        PC["PointCloud"]
    end
    
    subgraph "Surface Reconstruction"
        PSR["PoissonReconstruction"]
        BPA["BallPivoting"]
        AS["AlphaShape"]
    end
    
    subgraph "Output"
        TM["TriangleMesh"]
    end
    
    PC --> PSR
    PC --> BPA
    PC --> AS
    
    PSR --> TM
    BPA --> TM
    AS --> TM
```

Sources: [cpp/open3d/geometry/TriangleMesh.h:508-558](), [cpp/open3d/geometry/SurfaceReconstructionPoisson.cpp:1-50](), [cpp/open3d/geometry/SurfaceReconstructionBallPivoting.cpp:1-30]()

## Poisson Surface Reconstruction

Poisson Surface Reconstruction is an algorithm that creates watertight meshes by solving a Poisson equation. It's particularly effective for creating smooth, closed surfaces from noisy point clouds.

### Algorithm Overview

The algorithm works by:
1. Converting the oriented points (points with normals) into a vector field
2. Finding a scalar function whose gradient best approximates this vector field
3. Extracting an isosurface from this scalar function

```mermaid
flowchart TD
    subgraph "Poisson Reconstruction Process"
        A["Input: Point Cloud with Normals"] --> B["Convert to Vector Field"]
        B --> C["Solve Poisson Equation"]
        C --> D["Extract Isosurface"]
        D --> E["Output: Triangle Mesh"]
    end
```

### Implementation in Open3D

Open3D's implementation uses the original code by Kazhdan and Hoppe, integrated into the Open3D framework. The implementation is available through the static method `CreateFromPointCloudPoisson` in the `TriangleMesh` class.

```mermaid
classDiagram
    class TriangleMesh {
        +static CreateFromPointCloudPoisson(pcd, depth, width, scale, linear_fit, n_threads)
    }
    
    class PointCloud {
        +points_
        +normals_
        +colors_
        +HasNormals()
    }
    
    PointCloud --> TriangleMesh: input to
```

The method takes several parameters:
- `pcd`: The input point cloud (must have normals)
- `depth`: Maximum depth of the octree used for reconstruction (default: 8)
- `width`: Target width of the finest level octree cells (default: 0)
- `scale`: Ratio between reconstruction cube and bounding cube (default: 1.1)
- `linear_fit`: Whether to use linear interpolation for iso-vertices (default: false)
- `n_threads`: Number of threads to use (default: -1, which means automatic)

The method returns a tuple containing:
1. The reconstructed triangle mesh
2. A vector of density values that can be used for trimming the mesh

Sources: [cpp/open3d/geometry/TriangleMesh.h:534-558](), [cpp/open3d/geometry/SurfaceReconstructionPoisson.cpp:1-300]()

### Usage Example

```python
# Python example
import open3d as o3d

# Load a point cloud
pcd = o3d.io.read_point_cloud("pointcloud.ply")

# Estimate normals if the point cloud doesn't have them
if not pcd.has_normals():
    pcd.estimate_normals()

# Apply Poisson surface reconstruction
mesh, densities = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(
    pcd, depth=9, scale=1.1, linear_fit=False)

# Visualize the mesh
o3d.visualization.draw_geometries([mesh])
```

## Ball Pivoting Algorithm

The Ball Pivoting Algorithm (BPA) is a surface reconstruction method that incrementally builds a triangle mesh by rolling a ball on the point cloud.

### Algorithm Overview

The algorithm works as follows:
1. Start with a seed triangle by placing a ball in contact with three points
2. Roll the ball while keeping contact with two points (an edge) until it touches another point
3. Create a new triangle with the edge and the new point
4. Continue rolling the ball until all possible triangles are created

```mermaid
flowchart TD
    subgraph "Ball Pivoting Process"
        A["Input: Point Cloud with Normals"] --> B["Find Seed Triangle"]
        B --> C["Roll Ball Along Edges"]
        C --> D["Create New Triangles"]
        D --> E["Output: Triangle Mesh"]
        C -->|"Continue until no\nnew triangles"| C
    end
```

### Implementation in Open3D

Open3D implements the Ball Pivoting Algorithm through the static method `CreateFromPointCloudBallPivoting` in the `TriangleMesh` class.

```mermaid
classDiagram
    class TriangleMesh {
        +static CreateFromPointCloudBallPivoting(pcd, radii)
    }
    
    class PointCloud {
        +points_
        +normals_
        +HasNormals()
    }
    
    class BallPivotingVertex {
        -idx_
        -point_
        -normal_
        -edges_
        -type_
    }
    
    class BallPivotingEdge {
        -source_
        -target_
        -triangle0_
        -triangle1_
        -type_
    }
    
    class BallPivotingTriangle {
        -vert0_
        -vert1_
        -vert2_
        -ball_center_
    }
    
    PointCloud --> TriangleMesh: input to
    BallPivotingVertex --> BallPivotingEdge: referenced by
    BallPivotingEdge --> BallPivotingTriangle: part of
```

The method takes two parameters:
- `pcd`: The input point cloud (must have normals)
- `radii`: A vector of ball radii to use for reconstruction

The algorithm can use multiple ball radii to capture features at different scales. It starts with the smallest radius and progressively uses larger ones to fill in gaps.

Sources: [cpp/open3d/geometry/TriangleMesh.h:527-533](), [cpp/open3d/geometry/SurfaceReconstructionBallPivoting.cpp:1-400]()

### Usage Example

```python
# Python example
import open3d as o3d
import numpy as np

# Load a point cloud
pcd = o3d.io.read_point_cloud("pointcloud.ply")

# Estimate normals if the point cloud doesn't have them
if not pcd.has_normals():
    pcd.estimate_normals()

# Apply Ball Pivoting surface reconstruction with multiple radii
radii = [0.005, 0.01, 0.02, 0.04]
mesh = o3d.geometry.TriangleMesh.create_from_point_cloud_ball_pivoting(
    pcd, o3d.utility.DoubleVector(radii))

# Visualize the mesh
o3d.visualization.draw_geometries([mesh])
```

## Alpha Shapes

Alpha Shapes are a generalization of the convex hull that can represent concave shapes. The algorithm creates a mesh by removing triangles from the Delaunay triangulation based on a size parameter alpha.

### Algorithm Overview

The algorithm works by:
1. Computing the Delaunay tetrahedralization of the point cloud
2. For each tetrahedron, computing the radius of its circumscribed sphere
3. Removing tetrahedra with radius greater than alpha
4. Extracting the boundary triangles of the remaining tetrahedra

```mermaid
flowchart TD
    subgraph "Alpha Shape Process"
        A["Input: Point Cloud"] --> B["Compute Delaunay Tetrahedralization"]
        B --> C["Filter Tetrahedra by Alpha Value"]
        C --> D["Extract Boundary Triangles"]
        D --> E["Output: Triangle Mesh"]
    end
```

### Implementation in Open3D

Open3D implements Alpha Shapes through the static method `CreateFromPointCloudAlphaShape` in the `TriangleMesh` class.

```mermaid
classDiagram
    class TriangleMesh {
        +static CreateFromPointCloudAlphaShape(pcd, alpha, tetra_mesh, pt_map)
    }
    
    class PointCloud {
        +points_
    }
    
    class TetraMesh {
        +vertices_
        +tetras_
    }
    
    PointCloud --> TriangleMesh: input to
    TetraMesh --> TriangleMesh: optional input to
```

The method takes several parameters:
- `pcd`: The input point cloud
- `alpha`: The alpha value controlling the size of the "ball" used to carve the shape
- `tetra_mesh`: Optional pre-computed tetrahedral mesh
- `pt_map`: Optional mapping from tetrahedral mesh vertices to point cloud points

The alpha parameter controls the level of detail in the reconstruction:
- Large alpha values produce shapes close to the convex hull
- Small alpha values create more detailed shapes with concavities
- Too small alpha values may result in disconnected components

Sources: [cpp/open3d/geometry/TriangleMesh.h:508-512](), [cpp/open3d/geometry/TriangleMesh.cpp:515-530]()

### Usage Example

```python
# Python example
import open3d as o3d

# Load a point cloud
pcd = o3d.io.read_point_cloud("pointcloud.ply")

# Apply Alpha Shape surface reconstruction
alpha = 0.03
mesh = o3d.geometry.TriangleMesh.create_from_point_cloud_alpha_shape(pcd, alpha)

# Visualize the mesh
o3d.visualization.draw_geometries([mesh])
```

## Comparison of Reconstruction Methods

Each surface reconstruction method has its strengths and weaknesses, making them suitable for different scenarios.

| Method | Strengths | Weaknesses | Best Use Cases |
|--------|-----------|------------|---------------|
| Poisson | - Creates watertight meshes<br>- Handles noise well<br>- Produces smooth surfaces | - Requires normals<br>- May create artifacts in areas with sparse points<br>- Slower than other methods | - Complete object reconstruction<br>- Noisy point clouds<br>- When a closed surface is needed |
| Ball Pivoting | - Preserves original points<br>- Fast computation<br>- Works well on uniform point clouds | - Requires normals<br>- Sensitive to noise<br>- May leave holes in sparse areas | - Uniform density point clouds<br>- When preserving original points is important<br>- Quick visualization |
| Alpha Shapes | - Can represent concavities<br>- Does not require normals<br>- Simple parameter control | - Not robust to noise<br>- May create non-manifold meshes<br>- Sensitive to point density variations | - Simple shapes with concavities<br>- When normals are not available<br>- Analytical applications |

```mermaid
graph TD
    subgraph "Decision Flow for Surface Reconstruction"
        Start["Point Cloud"] --> HasNormals{"Has Normals?"}
        HasNormals -->|"Yes"| WatertightNeeded{"Watertight Mesh Needed?"}
        HasNormals -->|"No"| EstimateNormals["Estimate Normals"] --> WatertightNeeded
        
        WatertightNeeded -->|"Yes"| Poisson["Poisson Reconstruction"]
        WatertightNeeded -->|"No"| UniformDensity{"Uniform Point Density?"}
        
        UniformDensity -->|"Yes"| BallPivoting["Ball Pivoting"]
        UniformDensity -->|"No"| SimpleConcave{"Simple Shape with Concavities?"}
        
        SimpleConcave -->|"Yes"| AlphaShape["Alpha Shape"]
        SimpleConcave -->|"No"| Poisson
    end
```

Sources: [cpp/open3d/geometry/TriangleMesh.h:508-558](), [cpp/open3d/geometry/SurfaceReconstructionPoisson.cpp](), [cpp/open3d/geometry/SurfaceReconstructionBallPivoting.cpp]()

## Post-Processing Reconstructed Meshes

After surface reconstruction, it's often necessary to post-process the mesh to improve its quality. Open3D provides several methods for this purpose.

### Mesh Filtering

Open3D provides several mesh filtering methods to smooth or sharpen the reconstructed surface:

```mermaid
flowchart LR
    subgraph "Mesh Filtering Methods"
        A["Input Mesh"] --> B["FilterSmoothSimple"]
        A --> C["FilterSmoothLaplacian"]
        A --> D["FilterSmoothTaubin"]
        A --> E["FilterSharpen"]
        
        B --> F["Output Mesh"]
        C --> F
        D --> F
        E --> F
    end
```

These methods are available as member functions of the `TriangleMesh` class:
- `FilterSmoothSimple`: Simple averaging of vertex positions with neighbors
- `FilterSmoothLaplacian`: Laplacian smoothing with controllable strength
- `FilterSmoothTaubin`: Taubin smoothing that prevents shrinkage
- `FilterSharpen`: Sharpens features by accentuating differences with neighbors

Sources: [cpp/open3d/geometry/TriangleMesh.h:174-208](), [cpp/open3d/geometry/TriangleMesh.cpp:233-438]()

### Mesh Cleaning

Open3D also provides methods to clean up the mesh by removing problematic elements:

```mermaid
flowchart LR
    subgraph "Mesh Cleaning Methods"
        A["Input Mesh"] --> B["RemoveDuplicatedVertices"]
        A --> C["RemoveDuplicatedTriangles"]
        A --> D["RemoveUnreferencedVertices"]
        A --> E["RemoveDegenerateTriangles"]
        A --> F["RemoveNonManifoldEdges"]
        
        B --> G["Output Mesh"]
        C --> G
        D --> G
        E --> G
        F --> G
    end
```

These methods help ensure the mesh is valid and suitable for further processing:
- `RemoveDuplicatedVertices`: Merges vertices at the same position
- `RemoveDuplicatedTriangles`: Removes triangles that reference the same vertices
- `RemoveUnreferencedVertices`: Removes vertices not used by any triangle
- `RemoveDegenerateTriangles`: Removes triangles with repeated vertices
- `RemoveNonManifoldEdges`: Removes edges shared by more than two triangles

Sources: [cpp/open3d/geometry/TriangleMesh.h:119-142](), [cpp/open3d/geometry/TriangleMesh.cpp:677-843]()

### Mesh Simplification

For large meshes, simplification can be useful to reduce complexity while preserving the overall shape:

```mermaid
flowchart LR
    subgraph "Mesh Simplification Methods"
        A["Input Mesh"] --> B["SimplifyVertexClustering"]
        A --> C["SimplifyQuadricDecimation"]
        
        B --> D["Output Mesh"]
        C --> D
    end
```

Open3D provides two main simplification methods:
- `SimplifyVertexClustering`: Fast but less accurate, based on spatial clustering
- `SimplifyQuadricDecimation`: More accurate, based on quadric error metrics

Sources: [cpp/open3d/geometry/TriangleMesh.h:391-408](), [cpp/open3d/geometry/TriangleMeshSimplification.cpp:72-244]()

## Integration with Visualization

Surface reconstruction is often used as part of a visualization pipeline. Open3D provides seamless integration with its visualization tools.

```mermaid
flowchart LR
    subgraph "Visualization Pipeline"
        A["Point Cloud"] --> B["Surface Reconstruction"]
        B --> C["Post-Processing"]
        C --> D["Visualization"]
        
        D --> E["GUI Interaction"]
        D --> F["TensorBoard Integration"]
        D --> G["Image Export"]
    end
```

The reconstructed meshes can be visualized using:
- `draw_geometries()` for simple visualization
- `O3DVisualizer` for more advanced interactive visualization
- TensorBoard integration for machine learning workflows

Sources: [examples/python/visualization/tensorboard_pytorch.py:1-188](), [examples/python/visualization/tensorboard_tensorflow.py:1-204](), [examples/python/visualization/online_processing.py:1-200]()

## Performance Considerations

Surface reconstruction can be computationally intensive. Here are some considerations to improve performance:

1. **Point Cloud Preprocessing**:
   - Downsample the point cloud using `voxel_down_sample()` to reduce the number of points
   - Remove outliers using `remove_statistical_outlier()` or `remove_radius_outlier()`
   - Ensure normals are properly oriented

2. **Algorithm Selection**:
   - For quick visualization, use Ball Pivoting
   - For high-quality watertight meshes, use Poisson with appropriate depth
   - For simple shapes without normals, use Alpha Shapes

3. **Parameter Tuning**:
   - Poisson: Adjust `depth` based on desired detail level (higher values for more detail)
   - Ball Pivoting: Use multiple radii to capture features at different scales
   - Alpha Shapes: Adjust `alpha` based on the scale of features to capture

4. **Hardware Acceleration**:
   - Open3D can leverage multi-threading for Poisson reconstruction
   - Set `n_threads` parameter to control the number of threads used

Sources: [cpp/open3d/geometry/SurfaceReconstructionPoisson.cpp:534-558](), [docs/jupyter/geometry/pointcloud.ipynb:1-200]()

## Conclusion

Surface reconstruction is a powerful tool for converting point clouds into triangle meshes. Open3D provides multiple algorithms with different strengths and trade-offs, allowing users to choose the most appropriate method for their specific needs.

By understanding the characteristics of each algorithm and applying appropriate pre-processing and post-processing steps, users can achieve high-quality surface reconstructions for a wide range of applications.

---

# Page: Raycasting & Distance Queries

# Raycasting & Distance Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/embree/embree.cmake](3rdparty/embree/embree.cmake)
- [cpp/open3d/t/geometry/RGBDImage.h](cpp/open3d/t/geometry/RGBDImage.h)
- [cpp/open3d/t/geometry/RaycastingScene.cpp](cpp/open3d/t/geometry/RaycastingScene.cpp)
- [cpp/open3d/t/geometry/RaycastingScene.h](cpp/open3d/t/geometry/RaycastingScene.h)
- [cpp/open3d/utility/IJsonConvertible.cpp](cpp/open3d/utility/IJsonConvertible.cpp)
- [cpp/open3d/utility/IJsonConvertible.h](cpp/open3d/utility/IJsonConvertible.h)
- [cpp/open3d/visualization/rendering/RendererHandle.cpp](cpp/open3d/visualization/rendering/RendererHandle.cpp)
- [cpp/open3d/visualization/rendering/RendererHandle.h](cpp/open3d/visualization/rendering/RendererHandle.h)
- [cpp/pybind/t/geometry/raycasting_scene.cpp](cpp/pybind/t/geometry/raycasting_scene.cpp)
- [examples/cpp/TICPSequential.cpp](examples/cpp/TICPSequential.cpp)
- [python/test/t/geometry/test_raycasting_scene.py](python/test/t/geometry/test_raycasting_scene.py)

</details>



This document describes the raycasting and distance query capabilities in Open3D, which enable efficient ray-object intersection testing and distance computations. These functionalities are essential for various 3D applications including rendering, collision detection, occupancy testing, and signed distance field generation.

For information about general point cloud operations and spatial queries, see [Nearest Neighbor Search](#3.2).

## Architecture Overview

The raycasting and distance query system is provided through the `t::geometry::RaycastingScene` class, which wraps Intel Embree 4 for hardware-accelerated ray tracing. The class supports both CPU and SYCL GPU backends.

**RaycastingScene Class Structure**

```mermaid
classDiagram
    class RaycastingScene {
        +RaycastingScene(nthreads, device)
        +uint32_t AddTriangles(vertex_positions, triangle_indices)
        +uint32_t AddTriangles(TriangleMesh)
        +unordered_map CastRays(rays, nthreads)
        +Tensor TestOcclusions(rays, tnear, tfar, nthreads)
        +Tensor CountIntersections(rays, nthreads)
        +unordered_map ListIntersections(rays, nthreads)
        +unordered_map ComputeClosestPoints(query_points, nthreads)
        +Tensor ComputeDistance(query_points, nthreads)
        +Tensor ComputeSignedDistance(query_points, nthreads, nsamples)
        +Tensor ComputeOccupancy(query_points, nthreads, nsamples)
        +static Tensor CreateRaysPinhole(...)
        +static uint32_t INVALID_ID()
        -unique_ptr~Impl~ impl_
    }
    
    class Impl {
        <<abstract>>
        +virtual ~Impl()
        +void CommitScene()
        +virtual void CastRays(...) = 0
        +virtual void TestOcclusions(...) = 0
        +virtual void CountIntersections(...) = 0
        +virtual void ListIntersections(...) = 0
        +virtual void ComputeClosestPoints(...) = 0
        #RTCScene scene_
        #RTCDevice device_
        #vector~GeometryPtr~ geometry_ptrs_
        #bool scene_committed_
        #core::Device tensor_device_
        #bool devprop_join_commit
    }
    
    class CPUImpl {
        +void CastRays(...) override
        +void TestOcclusions(...) override
        +void CountIntersections(...) override
        +void ListIntersections(...) override
        +void ComputeClosestPoints(...) override
        -const size_t BATCH_SIZE = 1024
    }
    
    class SYCLImpl {
        +void CastRays(...) override
        +void TestOcclusions(...) override
        +void CountIntersections(...) override
        +void ListIntersections(...) override
        +void ComputeClosestPoints(...) override
        -sycl::queue queue_
        -sycl::context context_
        -sycl::device sycl_device_
        -GeomPrimID* li_previous_geom_prim_ID_tfar
        -GeomPrimID* ci_previous_geom_prim_ID_tfar
    }
    
    class GeometryPtr {
        +RTCGeometryType geom_type
        +const void* ptr1
        +const void* ptr2
    }
    
    RaycastingScene o-- Impl
    Impl <|-- CPUImpl
    Impl <|-- SYCLImpl
    Impl *-- GeometryPtr
```

Sources: [cpp/open3d/t/geometry/RaycastingScene.h:21-261](), [cpp/open3d/t/geometry/RaycastingScene.cpp:358-433](), [cpp/open3d/t/geometry/RaycastingScene.cpp:824-911](), [cpp/open3d/t/geometry/RaycastingScene.cpp:435-822]()

### Implementation Strategy

**PIMPL Pattern with Backend Dispatch**

```mermaid
graph TB
    A["RaycastingScene constructor"] --> B{device type?}
    B -->|"CPU"| C["new CPUImpl()"]
    B -->|"SYCL"| D["new SYCLImpl()"]
    
    C --> E["rtcNewDevice(NULL)"]
    D --> F["rtcNewSYCLDevice(context, ...)"]
    
    E --> G["rtcNewScene(device)"]
    F --> G
    
    G --> H["Store scene_ and device_"]
    
    subgraph "CPUImpl Execution"
        I["CastRays()"] --> J["tbb::parallel_for"]
        J --> K["rtcIntersect1 per ray"]
    end
    
    subgraph "SYCLImpl Execution"
        L["CastRays()"] --> M["queue_.submit()"]
        M --> N["sycl::parallel_for"]
        N --> O["rtcIntersect1 per ray"]
    end
    
    H --> I
    H --> L
```

The implementation uses a PIMPL pattern where `RaycastingScene::Impl` is an abstract base with virtual methods. At construction time, either `CPUImpl` or `SYCLImpl` is instantiated based on the `device` parameter. Both implementations wrap Embree 4's ray tracing engine but differ in execution model:

- **CPUImpl**: Uses TBB (`tbb::parallel_for`) with batching (default `BATCH_SIZE=1024`) for multi-threaded ray processing on CPU
- **SYCLImpl**: Uses SYCL queues and kernels for GPU-parallel execution, managing device memory explicitly

The Embree scene (`RTCScene`) and device (`RTCDevice`) handles are stored in the base `Impl` class. The scene is lazily committed via `CommitScene()` on the first query operation.

Sources: [cpp/open3d/t/geometry/RaycastingScene.cpp:358-433](), [cpp/open3d/t/geometry/RaycastingScene.cpp:824-911](), [cpp/open3d/t/geometry/RaycastingScene.cpp:436-473]()

## Scene Construction

Triangle meshes are added to the scene using `AddTriangles()` before performing queries. The method registers geometry with Embree using shared memory buffers and returns a geometry ID for later identification.

**Geometry Registration Flow**

```mermaid
sequenceDiagram
    participant User
    participant RaycastingScene
    participant AddTriangles
    participant Embree
    
    User->>RaycastingScene: "AddTriangles(vertices, triangles)"
    RaycastingScene->>AddTriangles: "Forward to impl_->AddTriangles()"
    AddTriangles->>Embree: "rtcNewGeometry(device_, RTC_GEOMETRY_TYPE_TRIANGLE)"
    AddTriangles->>Embree: "rtcSetSharedGeometryBuffer(geom, RTC_BUFFER_TYPE_VERTEX, ...)"
    AddTriangles->>Embree: "rtcSetSharedGeometryBuffer(geom, RTC_BUFFER_TYPE_INDEX, ...)"
    AddTriangles->>Embree: "rtcCommitGeometry(geom)"
    AddTriangles->>Embree: "rtcAttachGeometry(scene_, geom)"
    Note over AddTriangles: "Store GeometryPtr{RTC_GEOMETRY_TYPE_TRIANGLE, vertex_ptr, triangle_ptr}"
    AddTriangles-->>RaycastingScene: "return geomID"
    RaycastingScene-->>User: "return geomID"
    Note over RaycastingScene: "scene_committed_ = false (lazy commit)"
```

**AddTriangles Overloads**

| Method Signature | Input | Return | Details |
|------------------|-------|--------|---------|
| `AddTriangles(core::Tensor vertex_positions, core::Tensor triangle_indices)` | Vertices `{N, 3}` Float32, Triangles `{M, 3}` UInt32 | `uint32_t` geometry ID | Direct tensor input, validates shape and dtype |
| `AddTriangles(TriangleMesh mesh)` | `t::geometry::TriangleMesh` | `uint32_t` geometry ID | Extracts `vertex.positions` and `triangle.indices` |

The geometry is stored in Embree using `rtcSetSharedGeometryBuffer()` which directly references the tensor data without copying. A `GeometryPtr` struct stores pointers to the vertex and triangle data for use in callbacks like `ClosestPointFunc`.

The scene's acceleration structure (BVH) is built lazily on the first query via `CommitScene()`, which calls either `rtcCommitScene()` (CPU) or `rtcJoinCommitScene()` (SYCL) depending on the device's `devprop_join_commit` property.

Sources: [cpp/open3d/t/geometry/RaycastingScene.cpp:460-558](), [cpp/open3d/t/geometry/RaycastingScene.h:38-49](), [cpp/open3d/t/geometry/RaycastingScene.cpp:370-379]()

## Ray Casting Operations

Ray queries use tensors with shape `{..., 6}` where the last dimension is `[ox, oy, oz, dx, dy, dz]` (origin and direction). The `...` prefix allows arbitrary dimensional organization (e.g., `{height, width, 6}` for image-based casting).

**Ray Casting Methods and Return Types**

```mermaid
graph TB
    subgraph "Single Intersection"
        A["CastRays(rays, nthreads)"] --> A1["unordered_map with:"]
        A1 --> A2["t_hit: Tensor {...}"]
        A1 --> A3["geometry_ids: Tensor {...} UInt32"]
        A1 --> A4["primitive_ids: Tensor {...} UInt32"]
        A1 --> A5["primitive_uvs: Tensor {..., 2} Float32"]
        A1 --> A6["primitive_normals: Tensor {..., 3} Float32"]
    end
    
    subgraph "Occlusion Testing"
        B["TestOcclusions(rays, tnear, tfar, nthreads)"] --> B1["Tensor {...} Bool"]
    end
    
    subgraph "Multiple Intersections"
        C["CountIntersections(rays, nthreads)"] --> C1["Tensor {...} Int32"]
        
        D["ListIntersections(rays, nthreads)"] --> D1["unordered_map with:"]
        D1 --> D2["ray_splits: Tensor {num_rays+1} Int32"]
        D1 --> D3["ray_ids: Tensor {num_intersections} UInt32"]
        D1 --> D4["t_hit: Tensor {num_intersections} Float32"]
        D1 --> D5["geometry_ids: Tensor {num_intersections} UInt32"]
        D1 --> D6["primitive_ids: Tensor {num_intersections} UInt32"]
        D1 --> D7["primitive_uvs: Tensor {num_intersections, 2} Float32"]
    end
```

**Method Implementations**

| Method | Embree API Used | CPU Implementation | SYCL Implementation |
|--------|----------------|-------------------|---------------------|
| `CastRays()` | `rtcIntersect1()` | TBB parallel loop calling `rtcIntersect1()` per batch | SYCL kernel with `parallel_for`, each work-item calls `rtcIntersect1()` |
| `TestOcclusions()` | `rtcOccluded1()` | TBB parallel loop with `rtcOccluded1()` | SYCL kernel calling `rtcOccluded1()` |
| `CountIntersections()` | `rtcIntersect1()` with filter | Uses `CountIntersectionsFunc` callback | SYCL kernel with `CountIntersectionsFunc` callback |
| `ListIntersections()` | `rtcIntersect1()` with filter | Two-pass: count then allocate and list | SYCL version with device memory for intermediate results |

**Callback-based Intersection Handling**

For `CountIntersections()` and `ListIntersections()`, custom callbacks track all intersections rather than just the first hit:

```mermaid
sequenceDiagram
    participant User
    participant CountIntersections
    participant Embree
    participant CountIntersectionsFunc
    
    User->>CountIntersections: "rays"
    CountIntersections->>CountIntersections: "Allocate intersections[num_rays] = {0}"
    CountIntersections->>CountIntersections: "Allocate previous_geom_prim_ID_tfar[num_rays]"
    
    loop for each ray
        CountIntersections->>Embree: "rtcIntersect1(scene, &rayhit, &args)"
        Note over Embree: "args.filter = CountIntersectionsFunc"
        Embree->>CountIntersectionsFunc: "For each intersection"
        CountIntersectionsFunc->>CountIntersectionsFunc: "Check if new primitive or geom"
        CountIntersectionsFunc->>CountIntersectionsFunc: "++intersections[ray_id]"
        CountIntersectionsFunc->>CountIntersectionsFunc: "Update previous_geom_prim_ID_tfar"
        CountIntersectionsFunc->>Embree: "Return valid=0 (ignore hit)"
    end
    
    CountIntersections-->>User: "Return intersections tensor"
```

The callbacks use `GeomPrimID` structs to track `{geomID, primID, ray_tfar}` and avoid double-counting the same triangle when rays graze edges.

Sources: [cpp/open3d/t/geometry/RaycastingScene.h:51-135](), [cpp/open3d/t/geometry/RaycastingScene.cpp:560-772](), [cpp/open3d/t/geometry/RaycastingScene.cpp:828-911](), [cpp/open3d/t/geometry/RaycastingScene.cpp:475-550](), [cpp/open3d/t/geometry/RaycastingScene.cpp:31-90]()

## Distance Query Operations

Distance queries use point query and ray casting primitives to compute distances, signed distances, and occupancy with respect to the mesh surface.

**Distance Query Methods**

```mermaid
graph TB
    subgraph "Point Query"
        A["ComputeClosestPoints(query_points, nthreads)"] --> A1["unordered_map with:"]
        A1 --> A2["points: Tensor {..., 3} Float32"]
        A1 --> A3["geometry_ids: Tensor {...} UInt32"]
        A1 --> A4["primitive_ids: Tensor {...} UInt32"]
        A1 --> A5["primitive_uvs: Tensor {..., 2} Float32"]
        A1 --> A6["primitive_normals: Tensor {..., 3} Float32"]
    end
    
    subgraph "Distance Computation"
        B["ComputeDistance(query_points, nthreads)"] --> B1["Tensor {...} Float32"]
        B1 --> B2["Calls ComputeClosestPoints()"]
        B2 --> B3["Returns norm(query - closest)"]
    end
    
    subgraph "Signed Distance"
        C["ComputeSignedDistance(query_points, nthreads, nsamples)"] --> C1["Tensor {...} Float32"]
        C1 --> C2["Calls ComputeClosestPoints() for distance"]
        C2 --> C3["Generates random rays from query points"]
        C3 --> C4["Calls CountIntersections() nsamples times"]
        C4 --> C5["Sign = odd intersections ? -1 : +1"]
    end
    
    subgraph "Occupancy"
        D["ComputeOccupancy(query_points, nthreads, nsamples)"] --> D1["Tensor {...} Float32"]
        D1 --> D2["Same as ComputeSignedDistance"]
        D2 --> D3["Returns 1.0 if inside, 0.0 if outside"]
    end
```

**Implementation Details**

| Method | Embree API | Algorithm | Notes |
|--------|-----------|-----------|-------|
| `ComputeClosestPoints()` | `rtcPointQuery()` with `ClosestPointFunc` callback | Iteratively finds closest point on each triangle using `closestPointTriangle()` helper | CPU-only (SYCL version not implemented) |
| `ComputeDistance()` | Uses `ComputeClosestPoints()` | Computes Euclidean distance: `(query - closest).norm()` | Always unsigned |
| `ComputeSignedDistance()` | `ComputeClosestPoints()` + `CountIntersections()` | Distance from closest point, sign from ray intersection parity | Requires watertight meshes; uses `nsamples` rays with jitter |
| `ComputeOccupancy()` | Same as `ComputeSignedDistance()` | Binary classification: inside (1.0) or outside (0.0) | Odd intersection count → inside |

**Signed Distance and Occupancy Algorithm**

```mermaid
sequenceDiagram
    participant User
    participant ComputeSignedDistance
    participant ComputeClosestPoints
    participant RandomRays as "Generate Random Rays"
    participant CountIntersections
    
    User->>ComputeSignedDistance: "query_points, nsamples=1"
    ComputeSignedDistance->>ComputeClosestPoints: "query_points"
    ComputeClosestPoints-->>ComputeSignedDistance: "unsigned_distance"
    
    loop nsamples times
        ComputeSignedDistance->>RandomRays: "Generate ray with random direction"
        RandomRays-->>ComputeSignedDistance: "rays[i]"
        ComputeSignedDistance->>CountIntersections: "rays[i]"
        CountIntersections-->>ComputeSignedDistance: "intersection_count[i]"
    end
    
    ComputeSignedDistance->>ComputeSignedDistance: "Majority vote on intersection_count"
    ComputeSignedDistance->>ComputeSignedDistance: "sign = (count % 2 == 1) ? -1 : +1"
    ComputeSignedDistance->>ComputeSignedDistance: "signed_distance = sign * unsigned_distance"
    ComputeSignedDistance-->>User: "signed_distance"
```

The `nsamples` parameter (default 1) controls robustness. When rays hit exactly on edges or vertices, intersection counting can be ambiguous. Using `nsamples > 1` (must be odd) with slight ray jitter provides majority voting to handle edge cases. This is demonstrated in the sphere occupancy test at [python/test/t/geometry/test_raycasting_scene.py:388-463]().

**Closest Point Computation**

The `ClosestPointFunc` callback implements the algorithm from Embree's `closest_point` tutorial. For each triangle, it computes the closest point using `closestPointTriangle<Vec3faType>()` which returns the point and barycentric coordinates. The `rtcPointQuery()` call iteratively updates the search radius as closer points are found.

Sources: [cpp/open3d/t/geometry/RaycastingScene.h:136-219](), [cpp/open3d/t/geometry/RaycastingScene.cpp:774-821](), [cpp/open3d/t/geometry/RaycastingScene.cpp:913-1178](), [cpp/open3d/t/geometry/RaycastingScene.cpp:203-271](), [cpp/open3d/t/geometry/RaycastingScene.cpp:292-350]()

## Helper Methods

The `RaycastingScene` class also provides helper methods for creating rays from camera parameters:

```mermaid
flowchart LR
    A["CreateRaysPinhole()"] -->|"Overload 1"| B["From Camera Matrices"]
    A -->|"Overload 2"| C["From Camera Parameters"]
    
    B --> D["intrinsic_matrix"]
    B --> E["extrinsic_matrix"]
    B --> F["width_px"]
    B --> G["height_px"]
    
    C --> H["fov_deg"]
    C --> I["center"]
    C --> J["eye"]
    C --> K["up"]
    C --> F
    C --> G
    
    A -->|"Returns"| L["Tensor of rays {height, width, 6}"]
```

| Method | Parameters | Output | Description |
|--------|------------|--------|-------------|
| **CreateRaysPinhole** (Overload 1) | `intrinsic_matrix`, `extrinsic_matrix`, `width_px`, `height_px` | Tensor of rays `{height_px, width_px, 6}` | Creates rays using camera matrices |
| **CreateRaysPinhole** (Overload 2) | `fov_deg`, `center`, `eye`, `up`, `width_px`, `height_px` | Tensor of rays `{height_px, width_px, 6}` | Creates rays using camera parameters |

These helpers are useful for creating rays for rendering or visibility testing from a camera viewpoint. The rays are generated in a grid pattern corresponding to the pixels of a virtual camera.

Sources: [cpp/open3d/t/geometry/RaycastingScene.h:221-248](), [cpp/pybind/t/geometry/raycasting_scene.cpp:402-442]()

## Usage Examples

### Basic Ray Casting

```python
import open3d as o3d
import numpy as np

# Create a mesh and a raycasting scene
mesh = o3d.t.geometry.TriangleMesh.create_box()
scene = o3d.t.geometry.RaycastingScene()
scene.add_triangles(mesh)

# Create rays from a viewpoint looking at the center of the box
rays = scene.create_rays_pinhole(
    fov_deg=60,
    center=[0.5, 0.5, 0.5],  # Look at the center of the box
    eye=[2, 2, 2],           # Eye position
    up=[0, 0, 1],            # Up direction
    width_px=640,
    height_px=480
)

# Cast rays and get the first intersections
ray_cast_results = scene.cast_rays(rays)

# Extract depth information
hit_distance = ray_cast_results['t_hit'].numpy()
```

### Occupancy Testing

```python
import open3d as o3d
import numpy as np

# Create a sphere and a raycasting scene
mesh = o3d.t.geometry.TriangleMesh.create_sphere()
scene = o3d.t.geometry.RaycastingScene()
scene.add_triangles(mesh)

# Create a grid of query points
x = np.linspace(-1.5, 1.5, 50)
y = np.linspace(-1.5, 1.5, 50)
z = np.linspace(-1.5, 1.5, 50)
X, Y, Z = np.meshgrid(x, y, z, indexing='ij')
points = np.stack([X, Y, Z], axis=-1).astype(np.float32)

# Convert to tensor
points_tensor = o3d.core.Tensor(points)

# Compute occupancy (1 inside, 0 outside)
occupancy = scene.compute_occupancy(points_tensor)

# Compute signed distance (negative inside, positive outside)
sdf = scene.compute_signed_distance(points_tensor)
```

### Multiple Ray Intersections

```python
import open3d as o3d
import numpy as np

# Create a mesh and a raycasting scene
mesh = o3d.t.geometry.TriangleMesh.create_box()
scene = o3d.t.geometry.RaycastingScene()
scene.add_triangles(mesh)

# Create a single ray that passes through the box
ray = np.array([[0.5, 0.5, -1, 0, 0, 1]], dtype=np.float32)  # Origin at (0.5, 0.5, -1), direction (0, 0, 1)
ray_tensor = o3d.core.Tensor(ray)

# Count the number of intersections (should be 2 for a box)
count = scene.count_intersections(ray_tensor)
print(f"Number of intersections: {count.item()}")

# List all intersections
intersections = scene.list_intersections(ray_tensor)
print(f"Intersection distances: {intersections['t_hit'].numpy()}")
```

Sources: [python/test/t/geometry/test_raycasting_scene.py:19-286](), [cpp/pybind/t/geometry/raycasting_scene.cpp:17-54](), [cpp/pybind/t/geometry/raycasting_scene.cpp:191-282]()

## Device Support and Python Bindings

The `RaycastingScene` supports CPU and SYCL GPU devices with device-specific implementations.

**Device Backend Selection**

```mermaid
graph LR
    A["core::Device device"] --> B{device.GetType()}
    B -->|"DeviceType::CPU"| C["CPUImpl"]
    B -->|"DeviceType::SYCL"| D["SYCLImpl"]
    
    C --> E["rtcNewDevice(NULL)"]
    D --> F["rtcNewSYCLDevice(context, \"\")"]
    
    E --> G["TBB parallel_for"]
    F --> H["SYCL queue.submit()"]
```

| Device Type | Availability | Embree Initialization | Execution Model |
|-------------|-------------|----------------------|-----------------|
| CPU | Always | `rtcNewDevice(NULL)` | `tbb::parallel_for` with batching |
| SYCL | When `BUILD_SYCL_MODULE=ON` | `rtcNewSYCLDevice(context, "")` | `sycl::queue.parallel_for` on GPU |

SYCL support requires:
- Build flag: `BUILD_SYCL_MODULE=ON` in CMake
- Compiler: Intel oneAPI DPC++ (icpx/icx)
- Embree compiled with `-DEMBREE_SYCL_SUPPORT=ON` (see [3rdparty/embree/embree.cmake:67-74]())
- Linked libraries: `embree4_sycl`, `ze_wrapper`

**Python Bindings**

The Python interface is defined in [cpp/pybind/t/geometry/raycasting_scene.cpp:16-452](). Key binding characteristics:

```mermaid
graph TB
    A["Python: o3d.t.geometry.RaycastingScene"] --> B["pybind11 class declaration"]
    B --> C["Constructor(nthreads=0, device='CPU:0')"]
    B --> D["add_triangles() overloads"]
    B --> E["Query methods return dict or Tensor"]
    B --> F["Static methods: create_rays_pinhole()"]
    B --> G["Static property: INVALID_ID"]
    
    E --> E1["cast_rays() → dict"]
    E --> E2["test_occlusions() → Tensor"]
    E --> E3["count_intersections() → Tensor"]
    E --> E4["list_intersections() → dict"]
    E --> E5["compute_closest_points() → dict"]
    E --> E6["compute_distance() → Tensor"]
    E --> E7["compute_signed_distance() → Tensor"]
    E --> E8["compute_occupancy() → Tensor"]
```

Methods returning dictionaries use `std::unordered_map<std::string, core::Tensor>` which pybind11 automatically converts to Python dicts. Dictionary keys are strings like `"t_hit"`, `"geometry_ids"`, `"primitive_ids"`, etc.

**Example Usage**

```python
import open3d as o3d

# CPU (always available)
scene = o3d.t.geometry.RaycastingScene(device=o3d.core.Device("CPU:0"))

# SYCL GPU (if built with SYCL support)
if o3d.core.Device.sycl_is_available():
    scene_gpu = o3d.t.geometry.RaycastingScene(device=o3d.core.Device("SYCL:0"))
    
# Add mesh
mesh = o3d.t.geometry.TriangleMesh.create_box()
geom_id = scene.add_triangles(mesh)

# Query
rays = scene.create_rays_pinhole(fov_deg=60, center=[0.5,0.5,0.5], 
                                  eye=[2,2,2], up=[0,0,1], 
                                  width_px=640, height_px=480)
result = scene.cast_rays(rays)  # Returns dict with 't_hit', 'geometry_ids', etc.
```

The SYCL implementation provides significant speedup for large ray batches. Tests show SYCL can process millions of rays efficiently on GPUs like Intel Arc or Data Center GPUs.

Sources: [cpp/open3d/t/geometry/RaycastingScene.h:30-37](), [cpp/open3d/t/geometry/RaycastingScene.cpp:435-473](), [cpp/pybind/t/geometry/raycasting_scene.cpp:16-452](), [3rdparty/embree/embree.cmake:67-74](), [python/test/t/geometry/test_raycasting_scene.py:20-21]()

## Embree Integration

The implementation wraps Intel Embree 4 for hardware-accelerated ray tracing. Embree provides BVH (Bounding Volume Hierarchy) acceleration structures and SIMD-optimized intersection routines.

**Embree API Usage Map**

```mermaid
graph TB
    subgraph "Scene Setup"
        A["rtcNewDevice(NULL) or rtcNewSYCLDevice()"] --> B["RTCDevice device_"]
        B --> C["rtcNewScene(device_)"]
        C --> D["RTCScene scene_"]
    end
    
    subgraph "Geometry Registration"
        E["rtcNewGeometry(device_, RTC_GEOMETRY_TYPE_TRIANGLE)"] --> F["RTCGeometry"]
        F --> G["rtcSetSharedGeometryBuffer(RTC_BUFFER_TYPE_VERTEX)"]
        F --> H["rtcSetSharedGeometryBuffer(RTC_BUFFER_TYPE_INDEX)"]
        G --> I["rtcCommitGeometry()"]
        H --> I
        I --> J["rtcAttachGeometry(scene_, geom)"]
    end
    
    subgraph "Scene Commit"
        K["rtcCommitScene(scene_)"] --> L["Build BVH"]
        M["rtcJoinCommitScene(scene_)"] --> L
    end
    
    subgraph "Query APIs"
        N["rtcIntersect1(scene_, &rayhit)"]
        O["rtcOccluded1(scene_, &ray)"]
        P["rtcPointQuery(scene_, &query, ClosestPointFunc)"]
    end
    
    D --> J
    J --> K
    J --> M
    L --> N
    L --> O
    L --> P
```

**Key Implementation Techniques**

1. **Zero-Copy Buffer Sharing**: `rtcSetSharedGeometryBuffer()` directly references `core::Tensor` data without copying. The tensor memory layout matches Embree's requirements (Float32 vertices, UInt32 indices).

2. **Batch Processing (CPU)**: The `CPUImpl::CastRays()` uses `tbb::blocked_range<size_t>` with `BATCH_SIZE=1024` to divide rays into chunks. Each chunk allocates a local `std::vector<RTCRayHit>` to minimize memory overhead while maintaining parallelism via TBB.

3. **Filter Callbacks**: For multi-intersection queries, Embree's filter mechanism is used:
   ```cpp
   RTCIntersectArguments args;
   rtcInitIntersectArguments(&args);
   args.filter = callbacks::CountIntersectionsFunc;
   args.context = &custom_context;
   rtcIntersect1(scene_, &rayhit, &args);
   ```
   The filter function receives every intersection and can modify `valid[i]` to accept/reject hits. Setting `valid[i]=0` causes Embree to continue searching for more intersections.

4. **SYCL Device Memory**: The `SYCLImpl` uses `sycl::malloc_device()` to allocate device-side memory for intermediate results (e.g., `ci_previous_geom_prim_ID_tfar` in `CountIntersections()`). Results are copied back with `queue_.memcpy()`.

5. **Lazy Commit with Device Property**: The `devprop_join_commit` flag (queried from Embree device) determines whether to use `rtcJoinCommitScene()` (SYCL) or `rtcCommitScene()` (CPU). Join commits allow GPU-side BVH building.

6. **ISA-Specific Builds**: Embree is compiled with architecture-specific instruction sets (AVX, AVX2, SSE4.2, NEON) selected at [3rdparty/embree/embree.cmake:8-48](). The build system creates separate libraries (`embree_avx`, `embree_avx2`, etc.) that are linked in order.

**Geometry Pointer Storage**

The `GeometryPtr` struct stores references to mesh data for use in callbacks:
```cpp
struct GeometryPtr {
    RTCGeometryType geom_type;  // RTC_GEOMETRY_TYPE_TRIANGLE
    const void* ptr1;           // vertex_positions data pointer
    const void* ptr2;           // triangle_indices data pointer
};
```

This is stored in `std::vector<GeometryPtr> geometry_ptrs_` and accessed via `geomID` in callbacks like `ClosestPointFunc()` at [cpp/open3d/t/geometry/RaycastingScene.cpp:306-308]().

Sources: [cpp/open3d/t/geometry/RaycastingScene.cpp:273-278](), [cpp/open3d/t/geometry/RaycastingScene.cpp:460-558](), [cpp/open3d/t/geometry/RaycastingScene.cpp:370-379](), [cpp/open3d/t/geometry/RaycastingScene.cpp:824-911](), [cpp/open3d/t/geometry/RaycastingScene.cpp:31-162](), [3rdparty/embree/embree.cmake:8-113]()

## Limitations

1. Signed distance and occupancy computation require closed, watertight meshes with well-defined inside and outside.
2. For accurate inside/outside determination in edge cases (rays hitting exactly on edges or vertices), the `nsamples` parameter can be increased in methods like `ComputeSignedDistance` and `ComputeOccupancy`.
3. The SYCL implementation (for GPU acceleration) is currently limited to Intel GPUs.

Sources: [cpp/open3d/t/geometry/RaycastingScene.h:169-219](), [python/test/t/geometry/test_raycasting_scene.py:388-458]()

---

# Page: Visualization & Rendering

# Visualization & Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/Open3DAddCompiledMaterials.cmake](cmake/Open3DAddCompiledMaterials.cmake)
- [cpp/open3d/visualization/CMakeLists.txt](cpp/open3d/visualization/CMakeLists.txt)
- [cpp/open3d/visualization/gui/Application.cpp](cpp/open3d/visualization/gui/Application.cpp)
- [cpp/open3d/visualization/gui/Application.h](cpp/open3d/visualization/gui/Application.h)
- [cpp/open3d/visualization/gui/CMakeLists.txt](cpp/open3d/visualization/gui/CMakeLists.txt)
- [cpp/open3d/visualization/gui/ImguiFilamentBridge.h](cpp/open3d/visualization/gui/ImguiFilamentBridge.h)
- [cpp/open3d/visualization/gui/Layout.cpp](cpp/open3d/visualization/gui/Layout.cpp)
- [cpp/open3d/visualization/gui/Layout.h](cpp/open3d/visualization/gui/Layout.h)
- [cpp/open3d/visualization/gui/Materials/defaultLit.mat](cpp/open3d/visualization/gui/Materials/defaultLit.mat)
- [cpp/open3d/visualization/gui/Materials/gaussianSplat.mat](cpp/open3d/visualization/gui/Materials/gaussianSplat.mat)
- [cpp/open3d/visualization/gui/Native.h](cpp/open3d/visualization/gui/Native.h)
- [cpp/open3d/visualization/gui/NativeMacOS.mm](cpp/open3d/visualization/gui/NativeMacOS.mm)
- [cpp/open3d/visualization/gui/SceneWidget.cpp](cpp/open3d/visualization/gui/SceneWidget.cpp)
- [cpp/open3d/visualization/gui/SceneWidget.h](cpp/open3d/visualization/gui/SceneWidget.h)
- [cpp/open3d/visualization/gui/Theme.h](cpp/open3d/visualization/gui/Theme.h)
- [cpp/open3d/visualization/gui/Window.cpp](cpp/open3d/visualization/gui/Window.cpp)
- [cpp/open3d/visualization/gui/Window.h](cpp/open3d/visualization/gui/Window.h)
- [cpp/open3d/visualization/rendering/Material.h](cpp/open3d/visualization/rendering/Material.h)
- [cpp/open3d/visualization/rendering/MaterialRecord.h](cpp/open3d/visualization/rendering/MaterialRecord.h)
- [cpp/open3d/visualization/rendering/Open3DScene.cpp](cpp/open3d/visualization/rendering/Open3DScene.cpp)
- [cpp/open3d/visualization/rendering/Open3DScene.h](cpp/open3d/visualization/rendering/Open3DScene.h)
- [cpp/open3d/visualization/rendering/Scene.h](cpp/open3d/visualization/rendering/Scene.h)
- [cpp/open3d/visualization/rendering/filament/FilamentGeometryBuffersBuilder.cpp](cpp/open3d/visualization/rendering/filament/FilamentGeometryBuffersBuilder.cpp)
- [cpp/open3d/visualization/rendering/filament/FilamentGeometryBuffersBuilder.h](cpp/open3d/visualization/rendering/filament/FilamentGeometryBuffersBuilder.h)
- [cpp/open3d/visualization/rendering/filament/FilamentResourceManager.cpp](cpp/open3d/visualization/rendering/filament/FilamentResourceManager.cpp)
- [cpp/open3d/visualization/rendering/filament/FilamentResourceManager.h](cpp/open3d/visualization/rendering/filament/FilamentResourceManager.h)
- [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp](cpp/open3d/visualization/rendering/filament/FilamentScene.cpp)
- [cpp/open3d/visualization/rendering/filament/FilamentScene.h](cpp/open3d/visualization/rendering/filament/FilamentScene.h)
- [cpp/open3d/visualization/rendering/filament/LineSetBuffers.cpp](cpp/open3d/visualization/rendering/filament/LineSetBuffers.cpp)
- [cpp/open3d/visualization/rendering/filament/PointCloudBuffers.cpp](cpp/open3d/visualization/rendering/filament/PointCloudBuffers.cpp)
- [cpp/open3d/visualization/rendering/filament/TriangleMeshBuffers.cpp](cpp/open3d/visualization/rendering/filament/TriangleMeshBuffers.cpp)
- [cpp/open3d/visualization/shader/glsl/ShCoeffsToColorFast.glsl](cpp/open3d/visualization/shader/glsl/ShCoeffsToColorFast.glsl)
- [cpp/open3d/visualization/visualizer/GuiSettingsModel.cpp](cpp/open3d/visualization/visualizer/GuiSettingsModel.cpp)
- [cpp/open3d/visualization/visualizer/GuiSettingsModel.h](cpp/open3d/visualization/visualizer/GuiSettingsModel.h)
- [cpp/open3d/visualization/visualizer/GuiSettingsView.cpp](cpp/open3d/visualization/visualizer/GuiSettingsView.cpp)
- [cpp/open3d/visualization/visualizer/GuiSettingsView.h](cpp/open3d/visualization/visualizer/GuiSettingsView.h)
- [cpp/open3d/visualization/visualizer/GuiVisualizer.cpp](cpp/open3d/visualization/visualizer/GuiVisualizer.cpp)
- [cpp/open3d/visualization/visualizer/O3DVisualizer.cpp](cpp/open3d/visualization/visualizer/O3DVisualizer.cpp)
- [cpp/open3d/visualization/visualizer/O3DVisualizer.h](cpp/open3d/visualization/visualizer/O3DVisualizer.h)
- [cpp/pybind/visualization/gui/gui.cpp](cpp/pybind/visualization/gui/gui.cpp)
- [cpp/pybind/visualization/o3dvisualizer.cpp](cpp/pybind/visualization/o3dvisualizer.cpp)
- [cpp/pybind/visualization/rendering/rendering.cpp](cpp/pybind/visualization/rendering/rendering.cpp)
- [python/open3d/visualization/draw.py](python/open3d/visualization/draw.py)

</details>



The Open3D visualization and rendering system provides a complete stack for displaying 3D geometry, managing interactive scenes, and producing high-quality rendered output. The system consists of three main layers: the GUI layer (covered in section 5.1), scene management with visualizer classes (section 5.2), and the Filament-based rendering pipeline (section 5.3).

## Architecture Overview

The visualization stack integrates multiple subsystems to transform user-provided geometry into interactive 3D visualizations:

```mermaid
graph TB
    subgraph "GUI Layer (Section 5.1)"
        Application["gui::Application"]
        Window["gui::Window"]
        SceneWidget["gui::SceneWidget"]
    end
    
    subgraph "Visualizer Layer (Section 5.2)"
        O3DVisualizer["O3DVisualizer"]
        Visualizer["Visualizer"]
        VisualizerWithKeyCallback["VisualizerWithKeyCallback"]
    end
    
    subgraph "Scene Management"
        Open3DScene["rendering::Open3DScene"]
        Scene["rendering::Scene"]
    end
    
    subgraph "Rendering Backend (Section 5.3)"
        FilamentScene["rendering::FilamentScene"]
        FilamentResourceManager["FilamentResourceManager"]
        FilamentEngine["FilamentEngine"]
        FilamentRenderer["FilamentRenderer"]
    end
    
    Application --> Window
    Window --> SceneWidget
    SceneWidget --> Open3DScene
    O3DVisualizer --> Window
    O3DVisualizer --> SceneWidget
    O3DVisualizer --> Open3DScene
    Visualizer -.legacy.-> Open3DScene
    Open3DScene --> Scene
    Scene --> FilamentScene
    FilamentScene --> FilamentResourceManager
    FilamentScene --> FilamentEngine
    FilamentRenderer --> FilamentEngine
```

**Three-Layer Architecture:**

The visualization system follows a three-layer design:

| Layer | Components | Purpose |
|-------|------------|---------|
| **GUI Layer** | `gui::Application`, `gui::Window`, `gui::SceneWidget` | Manages application lifecycle, window system integration, and UI widgets. Detailed in section 5.1. |
| **Visualizer Layer** | `O3DVisualizer`, `Visualizer`, `rendering::Open3DScene` | Provides high-level interfaces for adding geometry, controlling cameras, and managing scenes. Detailed in section 5.2. |
| **Rendering Backend** | `FilamentScene`, `FilamentResourceManager`, `FilamentEngine` | Implements physically-based rendering using Google's Filament engine. Detailed in section 5.3. |

Sources:
- [cpp/open3d/visualization/gui/Application.cpp:176-179](()): Application singleton
- [cpp/open3d/visualization/gui/Window.cpp:237-252](()): Window class
- [cpp/open3d/visualization/gui/SceneWidget.cpp:307-400](()): SceneWidget implementation
- [cpp/open3d/visualization/visualizer/O3DVisualizer.cpp:89-110](()): O3DVisualizer class
- [cpp/open3d/visualization/rendering/Open3DScene.cpp:38-42](()): Open3DScene
- [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:149-158](()): FilamentScene

## Core Visualization Workflow

**Data Flow from Geometry to Display:**

```mermaid
graph LR
    UserCode["User Code"] --> GeometryInput["Geometry3D or<br/>t::geometry::Geometry"]
    GeometryInput --> AddGeometry["AddGeometry()"]
    AddGeometry --> MaterialRecord["MaterialRecord"]
    MaterialRecord --> Open3DScene
    Open3DScene --> Scene["rendering::Scene"]
    Scene --> FilamentScene
    FilamentScene --> GeometryBuffers["GeometryBuffersBuilder"]
    GeometryBuffers --> VertexBuffer["filament::VertexBuffer"]
    GeometryBuffers --> IndexBuffer["filament::IndexBuffer"]
    VertexBuffer --> FilamentEntity["filament::Entity"]
    IndexBuffer --> FilamentEntity
    FilamentEntity --> FilamentSceneObj["filament::Scene"]
    FilamentSceneObj --> FilamentView["filament::View"]
    FilamentView --> FilamentRenderer["filament::Renderer"]
    FilamentRenderer --> Display["Display"]
```

The visualization workflow proceeds through these stages:

1. **Geometry Input**: User provides `geometry::Geometry3D` (legacy) or `t::geometry::Geometry` (tensor-based)
2. **Material Assignment**: `MaterialRecord` specifies rendering properties (colors, textures, shaders)
3. **Scene Addition**: `Open3DScene::AddGeometry()` adds geometry to the scene
4. **Buffer Creation**: `GeometryBuffersBuilder` converts geometry to GPU buffers
5. **Entity Creation**: Filament entities are created with vertex/index buffers and materials
6. **Rendering**: Filament renders the scene to the display

Sources:
- [cpp/open3d/visualization/rendering/Open3DScene.cpp:77-120](()): AddGeometry workflow
- [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:307-367](()): Geometry addition to FilamentScene
- [cpp/open3d/visualization/rendering/filament/FilamentGeometryBuffersBuilder.cpp:40-70](()): Buffer building
- [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:471-529](()): Entity creation

## Scene Management Components

**Key Classes for Scene Management:**

```mermaid
classDiagram
    class Open3DScene {
        +AddGeometry(name, geom, material)
        +RemoveGeometry(name)
        +ShowGeometry(name, show)
        +SetLighting(profile, sun_dir)
        +ShowSkybox(enable)
        +ShowAxes(enable)
        +SetBackground(color, image)
        +GetCamera() Camera*
        +GetView() View*
    }
    
    class Scene {
        <<interface>>
        +AddGeometry(name, geometry, material) bool
        +RemoveGeometry(name)
        +AddPointLight(...)
        +AddDirectionalLight(...)
        +SetBackground(...)
    }
    
    class O3DVisualizer {
        +AddGeometry(name, geom, material, group, time)
        +AddAction(name, callback)
        +SetShader(shader)
        +SetPointSize(size)
        +EnableBasicMode(enable)
        +SetCurrentTime(t)
    }
    
    Open3DScene --> Scene
    O3DVisualizer --> Open3DScene
```

**`Open3DScene`** is the primary high-level interface for scene management. It wraps the lower-level `Scene` interface and provides convenient methods for common operations.

**`O3DVisualizer`** extends `gui::Window` and combines `Open3DScene` with a complete UI for visualization controls. It manages groups of geometry, time-based animations, and provides a settings panel.

For detailed information on these classes and the visualizer hierarchy, see section 5.2.

Sources:
- [cpp/open3d/visualization/rendering/Open3DScene.h:38-85](()): Open3DScene interface
- [cpp/open3d/visualization/rendering/Scene.h:42-90](()): Scene interface
- [cpp/open3d/visualization/visualizer/O3DVisualizer.h:38-160](()): O3DVisualizer class

## Rendering and Materials

The rendering system transforms geometry into visual output using Google's Filament engine. The process involves:

1. **Geometry Buffer Creation**: Converting geometry to GPU-friendly vertex and index buffers
2. **Material Application**: Assigning physically-based materials with shaders and properties  
3. **Scene Assembly**: Creating Filament entities and adding them to the scene
4. **Rendering**: Filament renders frames using OpenGL, Vulkan, or Metal backends

**Common Material Shaders:**

| Shader | Purpose | Key Properties |
|--------|---------|----------------|
| `defaultLit` | PBR with lighting | `base_color`, `base_roughness`, `base_metallic` |
| `defaultUnlit` | No lighting | `base_color` |
| `normals` | Show surface normals | None |
| `depth` | Show depth buffer | None |
| `gaussianSplat` | Point-based rendering | None |
| `unlitLine` | Line rendering | `line_width` |

Example material setup:
```cpp
rendering::MaterialRecord material;
material.shader = "defaultLit";
material.base_color = Eigen::Vector4f(1.0, 0.5, 0.2, 1.0);
material.base_roughness = 0.5f;
material.base_metallic = 0.0f;
```

The rendering pipeline, materials system, resource management, and Filament integration are covered in detail in section 5.3.

Sources:
- [cpp/open3d/visualization/rendering/filament/FilamentResourceManager.cpp:318-360](()): Default materials
- [cpp/open3d/visualization/rendering/MaterialRecord.h:24-80](()): Material properties
- [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:471-529](()): Entity creation

## High-Level API: `draw()`

Open3D provides a simplified high-level API for visualization through the `draw()` function in Python:

```python
import open3d as o3d

# Load a mesh
mesh = o3d.io.read_triangle_mesh("model.obj")

# Visualize with default settings
o3d.visualization.draw([{
    "name": "mesh",
    "geometry": mesh,
    "material": None,  # Uses default material
    "group": "",       # No group
    "time": 0          # No animation time
}])

# Or with simplified syntax
o3d.visualization.draw(mesh)

# Advanced usage with camera control and lighting
o3d.visualization.draw(
    [mesh],
    title="Custom Visualization",
    width=1024,
    height=768,
    lookat=[0, 0, 0],  # Look at origin
    eye=[0, 0, 5],     # Camera position
    up=[0, 1, 0],      # Up direction
    field_of_view=60.0,
    bg_color=(0.1, 0.1, 0.1, 1.0),
    ibl="default",     # Image-based lighting
    show_skybox=True,
    show_ui=True,
    point_size=2,
    line_width=1
)
```

The `draw()` function creates an `O3DVisualizer` window, adds the geometry, and runs the application event loop. It provides numerous parameters for customizing the visualization:

| Parameter | Type | Description |
|-----------|------|-------------|
| `geometry` | List[Geometry] or List[Dict] | 3D data to display |
| `title` | str | Window title |
| `width`, `height` | int | Viewport dimensions |
| `lookat`, `eye`, `up` | List[float] | Camera positioning |
| `field_of_view` | float | Camera field of view in degrees |
| `bg_color` | Tuple[float] | Background color (RGBA) |
| `ibl` | str | Image-based lighting environment |
| `show_skybox` | bool | Whether to show the skybox |
| `show_ui` | bool | Whether to show the UI controls |
| `point_size` | int | Size of points in point clouds |
| `line_width` | int | Width of lines in line sets |
| `animation_time_step` | float | Time between animation frames |
| `on_init`, `on_animation_frame` | Callable | Callbacks for initialization and animation |

Sources:
- [python/open3d/visualization/draw.py:12-38](()): Draw function signature
- [python/open3d/visualization/draw.py:39-63](()): Draw function documentation

## Camera Controls and Interaction

The `gui::SceneWidget` provides multiple interaction modes through the `Controls` enumeration:

**Camera Control Modes:**

| Mode | Description | Mouse Controls |
|------|-------------|----------------|
| `ROTATE_CAMERA` | Arcball rotation | Left-drag: rotate, Right-drag: pan, Wheel: zoom |
| `ROTATE_CAMERA_SPHERE` | Constrained arcball | Same as ROTATE_CAMERA but prevents tilting |
| `FLY` | First-person navigation | WASD keys move, mouse rotates view |
| `ROTATE_SUN` | Adjust directional light | Left-drag: rotate light direction |
| `ROTATE_IBL` | Adjust environment lighting | Left-drag: rotate IBL orientation |
| `ROTATE_MODEL` | Rotate geometry | Left-drag: rotate model, camera stays fixed |
| `PICK_POINTS` | Point selection | Click: select point, Ctrl+Alt+Click: polygon select |

The mouse interactors delegate to logic classes:
- `CameraInteractorLogic`: Handles camera transformations
- `CameraSphereInteractorLogic`: Constrained camera movement
- `LightDirectionInteractorLogic`: Adjusts light direction
- `IBLRotationInteractorLogic`: Rotates environment map
- `ModelInteractorLogic`: Transforms geometry
- `PickPointsInteractor`: Point/region selection

For detailed information on GUI widgets, event handling, and the application lifecycle, see section 5.1.

Sources:
- [cpp/open3d/visualization/gui/SceneWidget.h:49-70](()): Controls enumeration
- [cpp/open3d/visualization/gui/SceneWidget.cpp:45-152](()): Mouse interactor implementations
- [cpp/open3d/visualization/rendering/CameraInteractorLogic.h:20-50](()): Camera logic interface

## Common Usage Patterns

### Adding Geometry to a Scene

```cpp
// Create a material
rendering::MaterialRecord material;
material.shader = "defaultLit";
material.base_color = Eigen::Vector4f(1.0, 0.0, 0.0, 1.0);  // Red color
material.base_roughness = 0.5f;
material.base_metallic = 0.0f;
material.base_reflectance = 0.5f;

// Add geometry to scene
open3d_scene->AddGeometry("point_cloud", point_cloud, material);

// Add geometry with custom point size
material.point_size = 5.0f;
open3d_scene->AddGeometry("large_points", point_cloud, material);

// Add line set with custom width
material.shader = "unlitLine";
material.line_width = 3.0f;
open3d_scene->AddGeometry("thick_lines", line_set, material);
```

### Camera Control

```cpp
// Set up camera with view parameters
open3d_scene->SetupCamera(60.0,  // Field of view in degrees
                         center,  // Look-at point
                         eye,     // Camera position
                         up);     // Up direction

// Or directly control camera properties
auto camera = scene->GetCamera();
camera->SetProjection(60.0, aspect_ratio, near_plane, far_plane,
                     Camera::FovType::Vertical);
camera->LookAt(center, eye, up);

// Set up camera from intrinsic matrix
camera->SetProjection(intrinsic_matrix, near_plane, far_plane, 
                     image_width, image_height);
```

### Lighting Setup

```cpp
// Set up lighting with a profile
open3d_scene->SetLighting(Open3DScene::LightingProfile::SOFT_SHADOWS,
                         Eigen::Vector3f(0.577, -0.577, -0.577));  // Sun direction

// Add custom lights
scene->AddPointLight("point_light", 
                    Eigen::Vector3f(1.0, 1.0, 1.0),  // Color
                    Eigen::Vector3f(0.0, 0.0, 2.0),  // Position
                    100.0,  // Intensity
                    10.0,   // Falloff
                    true);  // Cast shadows

// Add directional light (sun)
scene->AddDirectionalLight("sun", 
                          Eigen::Vector3f(1.0, 1.0, 1.0),  // Color
                          Eigen::Vector3f(0.577, -0.577, -0.577),  // Direction
                          100000.0,  // Intensity
                          true);  // Cast shadows

// Set up image-based lighting
scene->SetIndirectLight("default.hdr");  // Uses default HDR environment map
scene->SetIndirectLightIntensity(10000.0);
```

### Offscreen Rendering

```cpp
// Create an offscreen renderer
auto renderer = std::make_shared<rendering::OffscreenRenderer>(
        width, height, resource_path);

// Get the scene and set up camera
auto scene = renderer->GetScene();
scene->SetupCamera(60.0, center, eye, up);

// Add geometry
scene->AddGeometry("mesh", mesh, material);

// Render to image
std::shared_ptr<geometry::Image> image = renderer->RenderToImage();
std::shared_ptr<geometry::Image> depth = renderer->RenderToDepthImage();
```

Sources:
- [cpp/open3d/visualization/visualizer/O3DVisualizer.cpp:95-150](()): Example usage
- [cpp/open3d/visualization/rendering/Open3DScene.cpp:65-85](()): Scene setup
- [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:134-150](()): Light setup
- [cpp/pybind/visualization/rendering/rendering.cpp:30-64](()): Offscreen rendering

## Conclusion

The Open3D visualization and rendering system provides a comprehensive framework for interactive 3D visualization. By combining a flexible GUI system with a powerful physically-based rendering engine, it enables applications ranging from simple geometry viewing to complex interactive visualization tools.

Sources: 
- [cpp/open3d/visualization/visualizer/O3DVisualizer.h:38-89](()): Core visualization capabilities
- [cpp/open3d/visualization/rendering/Open3DScene.cpp:1-50](()): Scene management overview

---

# Page: GUI System & Application Lifecycle

# GUI System & Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/Open3DAddCompiledMaterials.cmake](cmake/Open3DAddCompiledMaterials.cmake)
- [cpp/open3d/visualization/gui/Application.cpp](cpp/open3d/visualization/gui/Application.cpp)
- [cpp/open3d/visualization/gui/Application.h](cpp/open3d/visualization/gui/Application.h)
- [cpp/open3d/visualization/gui/CMakeLists.txt](cpp/open3d/visualization/gui/CMakeLists.txt)
- [cpp/open3d/visualization/gui/ImguiFilamentBridge.h](cpp/open3d/visualization/gui/ImguiFilamentBridge.h)
- [cpp/open3d/visualization/gui/Layout.cpp](cpp/open3d/visualization/gui/Layout.cpp)
- [cpp/open3d/visualization/gui/Layout.h](cpp/open3d/visualization/gui/Layout.h)
- [cpp/open3d/visualization/gui/Materials/gaussianSplat.mat](cpp/open3d/visualization/gui/Materials/gaussianSplat.mat)
- [cpp/open3d/visualization/gui/Native.h](cpp/open3d/visualization/gui/Native.h)
- [cpp/open3d/visualization/gui/NativeMacOS.mm](cpp/open3d/visualization/gui/NativeMacOS.mm)
- [cpp/open3d/visualization/gui/Theme.h](cpp/open3d/visualization/gui/Theme.h)
- [cpp/open3d/visualization/gui/Window.cpp](cpp/open3d/visualization/gui/Window.cpp)
- [cpp/open3d/visualization/gui/Window.h](cpp/open3d/visualization/gui/Window.h)
- [cpp/open3d/visualization/shader/glsl/ShCoeffsToColorFast.glsl](cpp/open3d/visualization/shader/glsl/ShCoeffsToColorFast.glsl)
- [cpp/open3d/visualization/visualizer/O3DVisualizer.cpp](cpp/open3d/visualization/visualizer/O3DVisualizer.cpp)
- [cpp/open3d/visualization/visualizer/O3DVisualizer.h](cpp/open3d/visualization/visualizer/O3DVisualizer.h)
- [cpp/pybind/visualization/gui/gui.cpp](cpp/pybind/visualization/gui/gui.cpp)
- [cpp/pybind/visualization/o3dvisualizer.cpp](cpp/pybind/visualization/o3dvisualizer.cpp)
- [python/open3d/visualization/draw.py](python/open3d/visualization/draw.py)

</details>



## Purpose and Scope

This document describes Open3D's GUI infrastructure, focusing on the `Application` singleton, `Window` lifecycle, event loop mechanics, and threading model. It covers how GUI applications are initialized, how windows are created and managed, and how the event loop processes user interactions.

For information about specific widgets and layouts, see [5.2](#5.2). For details on the Filament rendering backend, see [5.3](#5.3). For high-level Python visualization APIs, see the `draw()` function usage.

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application<br/>(Singleton)"]
        WS["WindowSystem<br/>(GLFWWindowSystem)"]
    end
    
    subgraph "Window Layer"
        Win1["Window 1"]
        Win2["Window 2"]
        WinN["Window N"]
    end
    
    subgraph "Per-Window Resources"
        ImGuiCtx["ImGuiContext"]
        Renderer["FilamentRenderer"]
        ImGuiBridge["ImguiFilamentBridge"]
    end
    
    subgraph "Widget Tree"
        RootWidget["Root Widget"]
        Layout["Layout (Vert/Horiz)"]
        Button["Button"]
        SceneWidget["SceneWidget"]
    end
    
    subgraph "Event Processing"
        EventQueue["OS Event Queue"]
        MouseEvents["Mouse Events"]
        KeyEvents["Key Events"]
        TickEvents["Tick Events"]
    end
    
    App -->|manages| WS
    App -->|owns| Win1
    App -->|owns| Win2
    App -->|owns| WinN
    
    Win1 -->|has| ImGuiCtx
    Win1 -->|has| Renderer
    Win1 -->|has| ImGuiBridge
    Win1 -->|contains| RootWidget
    
    RootWidget --> Layout
    Layout --> Button
    Layout --> SceneWidget
    
    WS -->|polls| EventQueue
    EventQueue --> MouseEvents
    EventQueue --> KeyEvents
    EventQueue --> TickEvents
    
    MouseEvents -->|dispatches to| Win1
    KeyEvents -->|dispatches to| Win1
    TickEvents -->|dispatches to| Win1
```

**Application Architecture**: The `Application` singleton manages all windows and coordinates with the `WindowSystem` to process OS events. Each `Window` has its own ImGui context and Filament renderer, and contains a tree of widgets.

Sources: [cpp/open3d/visualization/gui/Application.h:39-193](), [cpp/open3d/visualization/gui/Window.h:30-202]()

---

## Application Singleton

### Initialization and Resource Management

The `Application` class is a singleton accessed via `Application::GetInstance()`. It must be initialized before creating any windows:

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> Initialized: Initialize(resource_path)
    Initialized --> Running: Run() or RunOneTick()
    Running --> Running: Process events
    Running --> CleanedUp: All windows closed
    CleanedUp --> Initialized: Can run again
    CleanedUp --> [*]: OnTerminate()
    
    note right of Initialized
        - Finds resource directory
        - Loads fonts and theme
        - Initializes WindowSystem
        - Prepares Filament
    end note
    
    note right of Running
        - Processes OS events
        - Updates windows
        - Handles callbacks
        - Manages threads
    end note
```

**Application State Machine**: The application transitions from uninitialized to initialized (via `Initialize()`), then to running (via `Run()` or `RunOneTick()`), and finally to cleaned up when all windows close.

Sources: [cpp/open3d/visualization/gui/Application.cpp:264-317](), [cpp/open3d/visualization/gui/Application.cpp:484-504]()

### Key Initialization Methods

| Method | Purpose | When to Call |
|--------|---------|--------------|
| `Initialize()` | Auto-detect resource path | Before creating windows |
| `Initialize(argc, argv)` | Use executable path for resources | C++ applications with `main()` |
| `Initialize(resource_path)` | Explicit resource directory | Python or custom setups |
| `VerifyIsInitialized()` | Check initialization, error if not | Called internally by `Window` |

The initialization process:

1. **Locate Resources**: Find the `resources/` directory containing fonts, shaders, and materials ([cpp/open3d/visualization/gui/Application.cpp:47-100]())
2. **Initialize WindowSystem**: Create and initialize the platform-specific window system ([cpp/open3d/visualization/gui/Application.cpp:134-143]())
3. **Setup Theme**: Load default fonts and configure UI theme ([cpp/open3d/visualization/gui/Application.cpp:199-260]())
4. **Prepare Rendering**: Initialize Filament engine with selected backend ([cpp/open3d/visualization/gui/Application.cpp:145-154]())

Sources: [cpp/open3d/visualization/gui/Application.cpp:264-317](), [cpp/open3d/visualization/gui/Application.h:45-54]()

---

## Window Lifecycle

### Window Creation

```mermaid
sequenceDiagram
    participant User
    participant Application
    participant Window
    participant WindowSystem
    participant Renderer
    participant ImGuiBridge
    
    User->>Window: new Window(title, width, height)
    Window->>Application: VerifyIsInitialized()
    Window->>WindowSystem: CreateOSWindow(width, height)
    WindowSystem-->>Window: OSWindow handle
    Window->>Window: ImGui::CreateContext()
    Window->>Renderer: new FilamentRenderer
    Window->>ImGuiBridge: new ImguiFilamentBridge
    Window->>Window: CreateFonts()
    User->>Application: AddWindow(window)
    Application->>Window: OnResize()
    Application->>Window: Show()
```

**Window Creation Sequence**: Creating a window involves verifying application initialization, creating an OS window, setting up ImGui context, creating the Filament renderer, and registering with the application.

Sources: [cpp/open3d/visualization/gui/Window.cpp:236-379](), [cpp/open3d/visualization/gui/Application.cpp:454-458]()

### Window Class Hierarchy

```mermaid
classDiagram
    class Window {
        +Window(title, width, height)
        +AddChild(widget)
        +SetNeedsLayout()
        +PostRedraw()
        +Show(visible)
        +Close()
        +ShowDialog(dialog)
        #Layout(context)
        #CalcPreferredSize()
        #OnDraw()
        #OnResize()
        #OnMouseEvent(e)
        #OnKeyEvent(e)
    }
    
    class O3DVisualizer {
        +AddGeometry(name, geometry)
        +RemoveGeometry(name)
        +SetupCamera(...)
        +ShowSettings(show)
        +SetMouseMode(mode)
        -Impl* impl_
        -SceneWidget* scene_
    }
    
    class PyWindow {
        +on_layout_: function
        #Layout(context)
    }
    
    Window <|-- O3DVisualizer
    Window <|-- PyWindow
    
    note for Window "Base window class with\nwidget tree, layout,\nand event handling"
    note for O3DVisualizer "Specialized window for\n3D visualization with\nsettings panel"
    note for PyWindow "Python-specific wrapper\nfor custom layout callbacks"
```

**Window Class Hierarchy**: `Window` is the base class providing core functionality. `O3DVisualizer` extends it for 3D visualization use cases, while `PyWindow` provides Python-specific customization hooks.

Sources: [cpp/open3d/visualization/gui/Window.h:30-202](), [cpp/open3d/visualization/visualizer/O3DVisualizer.h:38-219](), [cpp/pybind/visualization/gui/gui.cpp:77-108]()

### Window Components

Each `Window` instance maintains:

| Component | Type | Purpose |
|-----------|------|---------|
| `impl_->window_` | `WindowSystem::OSWindow` | Platform-specific window handle |
| `impl_->imgui_.context` | `ImGuiContext*` | Per-window ImGui state |
| `impl_->renderer_` | `FilamentRenderer*` | Filament rendering backend |
| `impl_->imgui_bridge_` | `ImguiFilamentBridge` | Translates ImGui to Filament |
| `impl_->children_` | `vector<shared_ptr<Widget>>` | Root-level widgets |
| `impl_->theme_` | `Theme` | Scaled UI theme for this window |
| `impl_->active_dialog_` | `shared_ptr<Dialog>` | Currently shown modal dialog |

Sources: [cpp/open3d/visualization/gui/Window.cpp:192-235]()

### Layout and Drawing Cycle

```mermaid
sequenceDiagram
    participant App as Application
    participant Win as Window
    participant Widgets as Widget Tree
    participant ImGui as ImGui
    participant Bridge as ImguiFilamentBridge
    participant Renderer as FilamentRenderer
    
    App->>Win: OnDraw()
    Win->>Win: MakeDrawContextCurrent()
    
    alt needs_layout_
        Win->>Win: Layout(context)
        Win->>Widgets: Layout(context)
    end
    
    Win->>ImGui: NewFrame()
    Win->>Widgets: Draw(context)
    Widgets->>ImGui: ImGui::* calls
    Win->>ImGui: Render()
    ImGui-->>Win: ImDrawData
    
    Win->>Bridge: Update(ImDrawData)
    Bridge->>Renderer: Update vertex/index buffers
    Win->>Renderer: RenderFrame()
    
    Win->>Win: RestoreDrawContext()
```

**Layout and Drawing Cycle**: On each frame, the window performs layout if needed, then calls widgets' `Draw()` methods which emit ImGui commands. ImGui's draw data is translated to Filament primitives and rendered.

Sources: [cpp/open3d/visualization/gui/Window.cpp:681-887]()

---

## Event Loop

### Main Event Loop

The `Application::Run()` method implements the main event loop:

```mermaid
flowchart TD
    Start["Run()"] --> InitUnlocker["Create EnvUnlocker<br/>(Python GIL handler)"]
    InitUnlocker --> LoopCheck{"RunOneTick()<br/>returns true?"}
    
    LoopCheck -->|Yes| CheckSignals["PyErr_CheckSignals()<br/>(Enable Ctrl-C)"]
    CheckSignals --> LoopCheck
    
    LoopCheck -->|No| Done["All windows closed<br/>or Quit() called"]
    Done --> Return["Return to caller"]
    
    subgraph "RunOneTick()"
        ProcessEvents["ProcessQueuedEvents()"]
        PollOS["WindowSystem::WaitEvents()"]
        TickCallbacks["Process tick callbacks"]
        DrawWindows["Redraw windows if needed"]
        CleanupWindows["Destroy closed windows"]
        
        ProcessEvents --> PollOS
        PollOS --> TickCallbacks
        TickCallbacks --> DrawWindows
        DrawWindows --> CleanupWindows
    end
```

**Event Loop Flow**: The main loop repeatedly calls `RunOneTick()` which processes queued events, waits for OS events, executes tick callbacks, redraws windows, and cleans up destroyed windows.

Sources: [cpp/open3d/visualization/gui/Application.cpp:630-641](), [cpp/open3d/visualization/gui/Application.cpp:497-712]()

### Event Processing Stages

The `RunOneTick()` method processes events in stages:

1. **Process Posted Events**: Execute callbacks posted from background threads via `PostToMainThread()` ([cpp/open3d/visualization/gui/Application.cpp:571-587]())
2. **Wait for OS Events**: Call `WindowSystem::WaitEvents()` with timeout to handle mouse, keyboard, resize events ([cpp/open3d/visualization/gui/Application.cpp:589-597]())
3. **Execute Tick Callbacks**: Invoke each window's tick callback if registered ([cpp/open3d/visualization/gui/Application.cpp:599-618]())
4. **Redraw Windows**: For each window needing redraw, call `OnDraw()` ([cpp/open3d/visualization/gui/Application.cpp:620-625]())
5. **Cleanup**: Destroy windows marked for removal ([cpp/open3d/visualization/gui/Application.cpp:627-628]())

Sources: [cpp/open3d/visualization/gui/Application.cpp:497-712]()

### Event Dispatch

```mermaid
graph TD
    OSEvent["OS Event<br/>(GLFW callback)"] --> WSDispatch["WindowSystem<br/>event dispatch"]
    
    WSDispatch --> MouseEvent["Window::OnMouseEvent()"]
    WSDispatch --> KeyEvent["Window::OnKeyEvent()"]
    WSDispatch --> ResizeEvent["Window::OnResize()"]
    WSDispatch --> TickEvent["Window::OnTickEvent()"]
    
    MouseEvent --> ImGuiMouse["ImGui::GetIO()<br/>update mouse state"]
    KeyEvent --> ImGuiKey["ImGui::GetIO()<br/>update key state"]
    
    ImGuiMouse --> WidgetDispatch{"ImGui wants<br/>mouse input?"}
    ImGuiKey --> KeyCallback{"OnKeyEvent<br/>callback set?"}
    
    WidgetDispatch -->|No| FindWidget["Find widget at<br/>mouse position"]
    WidgetDispatch -->|Yes| ImGuiHandles["ImGui handles event"]
    
    FindWidget --> WidgetMouse["Widget::Mouse(event)"]
    
    KeyCallback -->|Yes| UserCallback["Call user callback"]
    KeyCallback -->|No| FocusWidget["Dispatch to<br/>focused widget"]
    
    UserCallback -->|Returns false| FocusWidget
    UserCallback -->|Returns true| Done["Stop dispatch"]
    
    FocusWidget --> WidgetKey["Widget::Key(event)"]
```

**Event Dispatch Flow**: OS events are routed through the WindowSystem to the appropriate window. Mouse and keyboard events check if ImGui needs them first, then dispatch to the appropriate widget.

Sources: [cpp/open3d/visualization/gui/Window.cpp:888-1063](), [cpp/open3d/visualization/gui/Window.cpp:1064-1133]()

---

## Threading Model

### Thread Safety Principles

Open3D's GUI follows these threading rules:

| Operation | Thread Requirement | Reason |
|-----------|-------------------|--------|
| Create `Window` | Main thread only | GLFW/OS limitation |
| Call `Run()` or `RunOneTick()` | Main thread only | OpenGL/Filament context |
| Widget operations | Main thread only | ImGui context not thread-safe |
| `RunInThread(func)` | Any thread | Spawns new thread |
| `PostToMainThread(window, func)` | Any thread | Thread-safe queue |

Sources: [cpp/open3d/visualization/gui/Application.h:70-83](), [cpp/open3d/visualization/gui/Window.h:40-45]()

### Background Thread Integration

```mermaid
sequenceDiagram
    participant Main as Main Thread<br/>(Event Loop)
    participant Worker as Worker Thread
    participant Queue as Posted Queue<br/>(mutex protected)
    participant Window as Window
    
    Main->>Worker: RunInThread(long_operation)
    activate Worker
    
    Worker->>Worker: Perform computation
    Worker->>Queue: PostToMainThread(window, update_ui)
    Queue-->>Worker: Queued
    
    Note over Main: Next event loop iteration
    Main->>Queue: ProcessQueuedEvents()
    Queue->>Main: Dequeue callbacks
    Main->>Window: MakeDrawContextCurrent()
    Main->>Main: Execute update_ui callback
    Main->>Window: PostRedraw()
    
    Worker->>Worker: Continue work
    deactivate Worker
    
    Main->>Window: OnDraw()
```

**Background Thread Integration**: Background threads use `PostToMainThread()` to safely execute UI updates. The main thread processes these callbacks during `RunOneTick()` with proper context setup.

Sources: [cpp/open3d/visualization/gui/Application.cpp:718-751](), [cpp/open3d/visualization/gui/Application.cpp:753-774]()

### Implementation Details

The posted callback queue is protected by a mutex:

```cpp
struct Application::Impl {
    std::mutex posted_lock_;
    std::vector<Posted> posted_;  // Callbacks to execute on main thread
};

struct Posted {
    Window* window;
    std::function<void()> f;
};
```

When `PostToMainThread()` is called:
1. Acquires `posted_lock_` ([cpp/open3d/visualization/gui/Application.cpp:756]())
2. Adds callback to `posted_` vector ([cpp/open3d/visualization/gui/Application.cpp:757]())
3. Releases lock

During `ProcessQueuedEvents()`:
1. Acquires lock and swaps `posted_` with local vector ([cpp/open3d/visualization/gui/Application.cpp:574-579]())
2. Releases lock (minimal hold time)
3. Executes each callback with proper window context ([cpp/open3d/visualization/gui/Application.cpp:581-586]())

Sources: [cpp/open3d/visualization/gui/Application.cpp:108-132](), [cpp/open3d/visualization/gui/Application.cpp:571-587]()

---

## Python Integration

### Initialization from Python

The Python bindings provide `InitializeForPython()` which automatically locates resources:

```mermaid
flowchart TD
    PyImport["import open3d.visualization.gui"] --> InitCheck{"Application<br/>initialized?"}
    
    InitCheck -->|No| FindResources["Find __file__ attribute<br/>of open3d module"]
    FindResources --> GetParent["Get parent directory"]
    GetParent --> ResourcePath["Construct path:<br/>module_dir/resources"]
    ResourcePath --> CallInit["Application::Initialize(<br/>resource_path)"]
    
    InitCheck -->|Yes| SkipInit["Skip initialization"]
    
    CallInit --> InstallAtexit["Install atexit handler<br/>cleanup_filament_atexit()"]
    
    InstallAtexit --> Ready["Ready to create windows"]
    SkipInit --> Ready
```

**Python Initialization Flow**: The Python bindings automatically find the resources directory using the `open3d.__file__` path and install cleanup handlers to ensure Filament is properly destroyed on exit.

Sources: [cpp/pybind/visualization/gui/gui.cpp:135-155]()

### Python GIL Management

Python's Global Interpreter Lock (GIL) must be released during the event loop to allow Ctrl-C interruption:

```cpp
class PythonUnlocker : public Application::EnvUnlocker {
public:
    void unlock() { unlocker_ = new py::gil_scoped_release(); }
    void relock() { delete unlocker_; unlocker_ = nullptr; }
private:
    py::gil_scoped_release* unlocker_;
};

// In Python's run() binding:
PythonUnlocker unlocker;
while (instance.RunOneTick(unlocker, false)) {
    if (PyErr_CheckSignals() != 0) {  // Enable Ctrl-C
        throw py::error_already_set();
    }
}
```

The `EnvUnlocker` interface allows:
1. **Unlocking before wait**: Release GIL before `WaitEvents()` so Python can handle signals ([cpp/open3d/visualization/gui/Application.cpp:592]())
2. **Relocking after wait**: Reacquire GIL after `WaitEvents()` returns ([cpp/open3d/visualization/gui/Application.cpp:598]())

Sources: [cpp/pybind/visualization/gui/gui.cpp:58-75](), [cpp/pybind/visualization/gui/gui.cpp:633-641](), [cpp/open3d/visualization/gui/Application.h:129-146]()

### Python Window Wrapper

`PyWindow` extends `Window` to support Python layout callbacks:

```cpp
class PyWindow : public Window {
    std::function<void(const LayoutContext&)> on_layout_;
    
    void Layout(const LayoutContext& context) override {
        if (on_layout_) {
            on_layout_(context);  // Call Python callback
            // Then layout children
            for (auto child : GetChildren()) {
                child->Layout(context);
            }
        } else {
            Super::Layout(context);  // Default layout
        }
    }
};
```

This allows Python code to customize window layout:

```python
window = gui.Application.instance.create_window("My Window", 800, 600)
window.on_layout = lambda context: custom_layout_logic(context)
```

Sources: [cpp/pybind/visualization/gui/gui.cpp:77-108]()

### Memory Management

Python bindings use `UnownedPointer<T>` for `Window` and `Widget` objects:

- **Rationale**: Application/Window owns these objects, not Python
- **Effect**: Python `shared_ptr` has use_count=0, doesn't affect lifetime
- **Conversion**: `TakeOwnership(ptr)` creates proper `shared_ptr` when passing to C++

Example from bindings:

```cpp
.def("add_child",
     [](PyWindow& w, UnownedPointer<Widget> widget) {
         w.AddChild(TakeOwnership<Widget>(widget));
     })
```

Sources: [cpp/pybind/visualization/gui/gui.cpp:726-729](), [cpp/open3d/visualization/gui/Gui.h]()

---

## atexit Cleanup

### Problem

Filament's rendering threads must be destroyed before C++ static variables are destroyed. Python scripts can exit in several ways:

1. Normal completion after `Application.run()`
2. Exception during `Application.run()` (e.g., in callback)
3. Exception before calling `Application.run()`
4. Fatal error causing Python interpreter shutdown

### Solution

Install an `atexit` handler that calls `Application::OnTerminate()`:

```cpp
bool g_installed_atexit = false;

void cleanup_filament_atexit() {
    Application::GetInstance().OnTerminate();
}

void install_cleanup_atexit() {
    if (!g_installed_atexit) {
        atexit(cleanup_filament_atexit);
        g_installed_atexit = true;
    }
}

// Called during InitializeForPython()
if (!headless) {
    install_cleanup_atexit();
}
```

`OnTerminate()` is idempotent and safe to call multiple times:
- If already cleaned up, it's a no-op
- Calls `Quit()` to close all windows ([cpp/open3d/visualization/gui/Application.cpp:478-482]())
- Destroys Filament engine instance ([cpp/open3d/visualization/gui/Application.cpp:156-171]())
- Uninitializes window system ([cpp/open3d/visualization/gui/Application.cpp:167-170]())

Sources: [cpp/pybind/visualization/gui/gui.cpp:110-154](), [cpp/open3d/visualization/gui/Application.cpp:484-504]()

---

## ImGui and Filament Integration

### Per-Window ImGui Context

Each `Window` has its own `ImGuiContext`:

```mermaid
graph TB
    subgraph "Window 1"
        W1["Window 1"]
        IC1["ImGuiContext 1"]
        IB1["ImguiFilamentBridge 1"]
        R1["FilamentRenderer 1"]
        
        W1 --> IC1
        W1 --> IB1
        W1 --> R1
        IB1 --> R1
    end
    
    subgraph "Window 2"
        W2["Window 2"]
        IC2["ImGuiContext 2"]
        IB2["ImguiFilamentBridge 2"]
        R2["FilamentRenderer 2"]
        
        W2 --> IC2
        W2 --> IB2
        W2 --> R2
        IB2 --> R2
    end
    
    IC1 -.->|"MakeDrawContextCurrent()<br/>ImGui::SetCurrentContext()"| IC1
    IC2 -.->|"MakeDrawContextCurrent()<br/>ImGui::SetCurrentContext()"| IC2
```

**Per-Window ImGui Contexts**: Each window maintains its own ImGui context and Filament renderer. Before drawing, the window makes its context current with `MakeDrawContextCurrent()`.

Sources: [cpp/open3d/visualization/gui/Window.cpp:286](), [cpp/open3d/visualization/gui/Window.cpp:435-443]()

### Context Switching

```cpp
void* Window::MakeDrawContextCurrent() const {
    auto old_context = ImGui::GetCurrentContext();
    ImGui::SetCurrentContext(impl_->imgui_.context);
    return old_context;
}

void Window::RestoreDrawContext(void* old_context) const {
    ImGui::SetCurrentContext((ImGuiContext*)old_context);
}
```

This allows creating windows during draw (e.g., file dialog):

```cpp
auto old_context = MakeDrawContextCurrent();
auto new_window = new Window("Dialog");  // Sets up its own context
RestoreDrawContext(old_context);  // Restore original window's context
```

Sources: [cpp/open3d/visualization/gui/Window.cpp:435-443]()

### Font Management

Fonts are shared across all windows but scaled per-window based on monitor DPI:

1. **Application Theme**: Base theme with font paths and sizes ([cpp/open3d/visualization/gui/Application.cpp:199-260]())
2. **Window Theme**: Scaled copy based on window's display scaling factor ([cpp/open3d/visualization/gui/Window.cpp:286-306]())
3. **ImGui Font Atlas**: All fonts loaded into single texture atlas per window ([cpp/open3d/visualization/gui/Window.cpp:82-119]())

```mermaid
graph LR
    AppTheme["Application::theme_<br/>font_size = 16"] --> WinTheme1["Window 1 theme_<br/>font_size = 16 * 1.0<br/>(Standard DPI)"]
    AppTheme --> WinTheme2["Window 2 theme_<br/>font_size = 16 * 2.0<br/>(Retina/HiDPI)"]
    
    WinTheme1 --> Atlas1["ImGui Font Atlas 1<br/>16pt fonts"]
    WinTheme2 --> Atlas2["ImGui Font Atlas 2<br/>32pt fonts"]
```

**Font Scaling Per Window**: Each window scales the application theme based on its display's DPI, creating appropriately-sized font atlases.

Sources: [cpp/open3d/visualization/gui/Window.cpp:286-306](), [cpp/open3d/visualization/gui/Window.cpp:82-119]()

### ImguiFilamentBridge

The bridge translates ImGui's immediate-mode draw commands to Filament's retained-mode API:

```mermaid
sequenceDiagram
    participant Widget as Widget::Draw()
    participant ImGui
    participant DrawData as ImDrawData
    participant Bridge as ImguiFilamentBridge
    participant Filament as FilamentRenderer
    
    Widget->>ImGui: ImGui::Button("Click")
    Widget->>ImGui: ImGui::Text("Hello")
    ImGui->>ImGui: Record draw commands
    
    Note over ImGui: End of frame
    ImGui->>DrawData: ImGui::Render()
    DrawData-->>Bridge: Update(ImDrawData)
    
    Bridge->>Bridge: Parse draw lists
    Bridge->>Bridge: Create/update vertex buffers
    Bridge->>Bridge: Create/update index buffers
    Bridge->>Filament: Update mesh geometry
    
    Filament->>Filament: Render frame
```

**ImGui to Filament Translation**: The bridge converts ImGui's draw data (vertex lists, index lists, textures) into Filament geometry each frame.

Key responsibilities:
- Maintain vertex/index buffer pools ([cpp/open3d/visualization/gui/ImguiFilamentBridge.cpp])
- Upload font texture atlas to GPU ([cpp/open3d/visualization/gui/Window.cpp:116]())
- Synchronize buffer updates with rendering thread ([cpp/open3d/visualization/gui/ImguiFilamentBridge.cpp])

Sources: [cpp/open3d/visualization/gui/ImguiFilamentBridge.h:74-108](), [cpp/open3d/visualization/gui/Window.cpp:392-396]()

---

## High-Level Python API

### The draw() Function

The `draw()` function provides a simple Python interface:

```python
def draw(geometry=None, title="Open3D", width=1024, height=768,
         actions=None, lookat=None, eye=None, up=None, ...):
    gui.Application.instance.initialize()
    w = O3DVisualizer(title, width, height)
    
    # Configure window
    w.set_background(bg_color, bg_image)
    if point_size: w.point_size = point_size
    if actions:
        for name, callback in actions:
            w.add_action(name, callback)
    
    # Add geometry
    for g in geometry:
        w.add_geometry(g)
    
    # Setup camera
    if lookat and eye and up:
        w.setup_camera(field_of_view, lookat, eye, up)
    
    gui.Application.instance.add_window(w)
    gui.Application.instance.run()
```

**Flow**:
1. Initialize application
2. Create `O3DVisualizer` window
3. Configure visualization settings
4. Add geometry and setup camera
5. Register window with application
6. Run event loop

Sources: [python/open3d/visualization/draw.py:12-231]()

### Usage Pattern

```mermaid
flowchart LR
    User["User Script"] -->|"draw(geometry)"| Draw["draw() function"]
    Draw -->|Initialize| App["Application.instance"]
    Draw -->|Create| Vis["O3DVisualizer"]
    Draw -->|Configure| Vis
    Draw -->|"add_window()"| App
    Draw -->|"run()"| App
    
    App -->|Event loop| MainThread["Main Thread<br/>Event Processing"]
    MainThread -->|Draw| Vis
    Vis -->|Render| Scene["Open3DScene<br/>Filament"]
```

**draw() Function Flow**: The high-level `draw()` function handles all initialization, window setup, and event loop management automatically.

Sources: [python/open3d/visualization/draw.py:12-231]()

---

## Summary of Key Classes

| Class | File | Purpose |
|-------|------|---------|
| `Application` | [cpp/open3d/visualization/gui/Application.h]() | Singleton managing GUI lifecycle, event loop, windows |
| `Window` | [cpp/open3d/visualization/gui/Window.h]() | Base window class with widget tree and event handling |
| `O3DVisualizer` | [cpp/open3d/visualization/visualizer/O3DVisualizer.h]() | Specialized window for 3D visualization |
| `PyWindow` | [cpp/pybind/visualization/gui/gui.cpp:77-108]() | Python wrapper with custom layout callbacks |
| `WindowSystem` | [cpp/open3d/visualization/gui/WindowSystem.h]() | Platform abstraction for OS windowing |
| `ImguiFilamentBridge` | [cpp/open3d/visualization/gui/ImguiFilamentBridge.h]() | Translates ImGui to Filament rendering |
| `Widget` | [cpp/open3d/visualization/gui/Widget.h]() | Base class for all UI elements |

Sources: Multiple files listed above

---

# Page: Visualizer Classes

# Visualizer Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/Open3DAddCompiledMaterials.cmake](cmake/Open3DAddCompiledMaterials.cmake)
- [cpp/open3d/core/TensorKey.cpp](cpp/open3d/core/TensorKey.cpp)
- [cpp/open3d/core/TensorKey.h](cpp/open3d/core/TensorKey.h)
- [cpp/open3d/visualization/gui/Application.cpp](cpp/open3d/visualization/gui/Application.cpp)
- [cpp/open3d/visualization/gui/Application.h](cpp/open3d/visualization/gui/Application.h)
- [cpp/open3d/visualization/gui/CMakeLists.txt](cpp/open3d/visualization/gui/CMakeLists.txt)
- [cpp/open3d/visualization/gui/ImguiFilamentBridge.h](cpp/open3d/visualization/gui/ImguiFilamentBridge.h)
- [cpp/open3d/visualization/gui/Layout.cpp](cpp/open3d/visualization/gui/Layout.cpp)
- [cpp/open3d/visualization/gui/Layout.h](cpp/open3d/visualization/gui/Layout.h)
- [cpp/open3d/visualization/gui/Materials/gaussianSplat.mat](cpp/open3d/visualization/gui/Materials/gaussianSplat.mat)
- [cpp/open3d/visualization/gui/Native.h](cpp/open3d/visualization/gui/Native.h)
- [cpp/open3d/visualization/gui/NativeMacOS.mm](cpp/open3d/visualization/gui/NativeMacOS.mm)
- [cpp/open3d/visualization/gui/Theme.h](cpp/open3d/visualization/gui/Theme.h)
- [cpp/open3d/visualization/gui/Window.cpp](cpp/open3d/visualization/gui/Window.cpp)
- [cpp/open3d/visualization/gui/Window.h](cpp/open3d/visualization/gui/Window.h)
- [cpp/open3d/visualization/shader/glsl/ShCoeffsToColorFast.glsl](cpp/open3d/visualization/shader/glsl/ShCoeffsToColorFast.glsl)
- [cpp/open3d/visualization/utility/DrawGeometry.cpp](cpp/open3d/visualization/utility/DrawGeometry.cpp)
- [cpp/open3d/visualization/utility/DrawGeometry.h](cpp/open3d/visualization/utility/DrawGeometry.h)
- [cpp/open3d/visualization/utility/SelectionPolygonVolume.cpp](cpp/open3d/visualization/utility/SelectionPolygonVolume.cpp)
- [cpp/open3d/visualization/utility/SelectionPolygonVolume.h](cpp/open3d/visualization/utility/SelectionPolygonVolume.h)
- [cpp/open3d/visualization/visualizer/O3DVisualizer.cpp](cpp/open3d/visualization/visualizer/O3DVisualizer.cpp)
- [cpp/open3d/visualization/visualizer/O3DVisualizer.h](cpp/open3d/visualization/visualizer/O3DVisualizer.h)
- [cpp/pybind/core/tensor_accessor.cpp](cpp/pybind/core/tensor_accessor.cpp)
- [cpp/pybind/core/tensor_converter.cpp](cpp/pybind/core/tensor_converter.cpp)
- [cpp/pybind/core/tensor_converter.h](cpp/pybind/core/tensor_converter.h)
- [cpp/pybind/io/class_io.cpp](cpp/pybind/io/class_io.cpp)
- [cpp/pybind/ml/contrib/contrib_subsample.cpp](cpp/pybind/ml/contrib/contrib_subsample.cpp)
- [cpp/pybind/open3d_pybind.h](cpp/pybind/open3d_pybind.h)
- [cpp/pybind/t/io/class_io.cpp](cpp/pybind/t/io/class_io.cpp)
- [cpp/pybind/t/io/sensor.cpp](cpp/pybind/t/io/sensor.cpp)
- [cpp/pybind/visualization/gui/gui.cpp](cpp/pybind/visualization/gui/gui.cpp)
- [cpp/pybind/visualization/o3dvisualizer.cpp](cpp/pybind/visualization/o3dvisualizer.cpp)
- [cpp/pybind/visualization/renderoption.cpp](cpp/pybind/visualization/renderoption.cpp)
- [cpp/pybind/visualization/utility.cpp](cpp/pybind/visualization/utility.cpp)
- [cpp/pybind/visualization/visualizer.cpp](cpp/pybind/visualization/visualizer.cpp)
- [python/open3d/visualization/draw.py](python/open3d/visualization/draw.py)
- [python/test/ml/test_contrib_subsample.py](python/test/ml/test_contrib_subsample.py)

</details>



Open3D provides several visualizer classes that allow users to interactively view 3D geometry and perform various operations on them. These classes range from a basic visualizer for displaying geometry to more complex visualizers that support custom key callbacks, editing operations, and advanced UI features. This page describes the visualizer class hierarchy and their key capabilities.

For information about the GUI system that powers these visualizers, see [GUI System](#5.1). For details on the rendering pipeline, see [Rendering Pipeline](#5.3).

## Visualizer Class Hierarchy

Open3D's visualizer classes form two distinct hierarchies:

1. Legacy visualizer classes based directly on GLFW (`visualization::Visualizer`)
2. Modern `visualization::visualizer::O3DVisualizer` built on the `gui::Window` system

### Legacy Visualizer Hierarchy

**Legacy Visualizer Class Hierarchy**
```mermaid
classDiagram
    class Visualizer {
        +CreateVisualizerWindow()
        +DestroyVisualizerWindow()
        +Run()
        +AddGeometry(geometry_ptr)
        +RemoveGeometry(geometry_ptr)
        +UpdateGeometry(geometry_ptr)
        +CaptureScreenFloatBuffer()
        +CaptureScreenImage()
        +CaptureDepthFloatBuffer()
        +CaptureDepthImage()
        +ViewControl* GetViewControl()
        +RenderOption* GetRenderOption()
        #ViewControl view_control_
        #RenderOption render_option_
    }
    
    class VisualizerWithKeyCallback {
        +RegisterKeyCallback(key, callback)
        +RegisterKeyActionCallback(key, callback)
        +RegisterMouseMoveCallback(callback)
        +RegisterMouseScrollCallback(callback)
        +RegisterMouseButtonCallback(callback)
        #std::map key_to_callback_
        #std::map key_action_callback_
    }
    
    class VisualizerWithEditing {
        +VisualizerWithEditing(voxel_size, use_dialog, directory)
        +GetPickedPoints()
        +GetCroppedGeometry()
        #double voxel_size_
        #bool use_dialog_
        #std::string directory_
    }
    
    class VisualizerWithVertexSelection {
        +GetPickedPoints()
        +PickedPoint struct
    }
    
    Visualizer <|-- VisualizerWithKeyCallback
    VisualizerWithKeyCallback <|-- VisualizerWithEditing
    VisualizerWithKeyCallback <|-- VisualizerWithVertexSelection
```

### Modern Visualizer Hierarchy

**Modern Visualizer Class Hierarchy**
```mermaid
classDiagram
    class Window["gui::Window"] {
        +AddChild(widget)
        +SetOnClose(callback)
        +SetOnTickEvent(callback)
        +Show(visible)
        +Close()
        +PostRedraw()
        +ShowDialog(dialog)
        +CloseDialog()
        +GetRenderer()
        +GetTheme()
        +SetTitle(title)
        +GetOSFrame()
        +SetOSFrame(rect)
        #Impl* impl_
    }
    
    class O3DVisualizer["visualizer::O3DVisualizer"] {
        +AddAction(name, callback)
        +AddGeometry(name, geom, material, group, time, visible)
        +RemoveGeometry(name)
        +UpdateGeometry(name, tgeom, flags)
        +ShowGeometry(name, show)
        +GetGeometry(name)
        +Add3DLabel(pos, text)
        +Clear3DLabels()
        +SetupCamera(fov, center, eye, up)
        +ResetCameraToDefault()
        +SetShader(shader)
        +SetBackground(color, image)
        +ShowSettings(show)
        +ShowSkybox(show)
        +ShowAxes(show)
        +ShowGround(show)
        +EnableSunFollowsCamera(enable)
        +EnableBasicMode(enable)
        +SetPointSize(size)
        +SetAnimating(is_animating)
        +GetScene()
        +StartRPCInterface(address, timeout)
        +StopRPCInterface()
        #Impl* impl_
        +struct DrawObject
        +struct UIState
        +enum Shader
        +enum TickResult
    }
    
    Window <|-- O3DVisualizer
```

Sources: 
- [cpp/open3d/visualization/visualizer/Visualizer.h:42-248]()
- [cpp/pybind/visualization/visualizer.cpp:42-264]()
- [cpp/open3d/visualization/visualizer/O3DVisualizer.h:38-219]()
- [cpp/pybind/visualization/o3dvisualizer.cpp:24-58]()
- [cpp/open3d/visualization/gui/Window.h:30-202]()

## Base Visualizer

The `Visualizer` class is the foundation of Open3D's visualization system. It provides core functionality for creating a window, managing OpenGL context, handling user input, and rendering geometry.

### Key Features

- **Window Management**: Creates and manages an OpenGL window via GLFW
- **Geometry Management**: Allows adding and removing geometry objects
- **Camera Control**: Provides view control and navigation
- **Rendering Options**: Offers customization of rendering parameters
- **Screen Capture**: Supports capturing RGB images, depth images, and point clouds

### Usage Example

```python
import open3d as o3d

# Create a visualizer object
vis = o3d.visualization.Visualizer()

# Create a window
vis.create_window(window_name="My Visualizer", width=800, height=600)

# Add geometry to the scene
pcd = o3d.io.read_point_cloud("my_point_cloud.pcd")
vis.add_geometry(pcd)

# Access view control and render options
view_ctl = vis.get_view_control()
render_opt = vis.get_render_option()
render_opt.point_size = 5.0

# Run the visualization loop
vis.run()

# Clean up
vis.destroy_window()
```

Sources:
- [cpp/pybind/visualization/visualizer.cpp:68-171]()

## VisualizerWithKeyCallback

`VisualizerWithKeyCallback` extends the base `Visualizer` class by providing a framework for registering callback functions for keyboard and mouse events.

### Key Features

- **Key Callbacks**: Register functions to be called when specific keys are pressed
- **Key Action Callbacks**: Handle key actions (press, release, repeat) with modifiers
- **Mouse Callbacks**: Register callbacks for mouse movements, scrolling, and button actions

### Usage Example

```python
import open3d as o3d

def key_callback(vis, key, modifier):
    if key == ord('C'):
        print("C is pressed")
        return True
    return False

def key_action_callback(vis, action, mods):
    if action == 1:  # GLFW_PRESS
        print("Key pressed")
    return False

# Create a visualizer with key callbacks
vis = o3d.visualization.VisualizerWithKeyCallback()
vis.create_window()

# Register a callback for the 'C' key
vis.register_key_callback(ord('C'), key_callback)

# Register a callback for key actions
vis.register_key_action_callback(ord('A'), key_action_callback)

# Add geometry and run
pcd = o3d.io.read_point_cloud("my_point_cloud.pcd")
vis.add_geometry(pcd)
vis.run()
vis.destroy_window()
```

Sources:
- [cpp/open3d/visualization/visualizer/VisualizerWithKeyCallback.h]()
- [cpp/pybind/visualization/visualizer.cpp:171-236]()
- [examples/python/visualization/customized_visualization_key_action.py:11-17]()

## VisualizerWithEditing and VisualizerWithVertexSelection

These classes extend `VisualizerWithKeyCallback` for specific editing operations.

### VisualizerWithEditing

`VisualizerWithEditing` provides interactive geometry editing capabilities:

- **Point Picking**: Select individual points in point clouds using Ctrl+click
- **Geometry Cropping**: Crop geometry using selection boxes (press X key)
- **Voxel Downsampling**: Constructor accepts `voxel_size` parameter for downsampling

**Constructor**: `VisualizerWithEditing(double voxel_size, bool use_dialog, std::string directory)`

**Key Methods**:
- `GetPickedPoints()`: Returns indices of picked points
- `GetCroppedGeometry()`: Returns the cropped geometry after selection

### VisualizerWithVertexSelection

`VisualizerWithVertexSelection` specializes in vertex/point selection:

- **Vertex Selection**: Select vertices in meshes or points in point clouds
- **PickedPoint Structure**: Contains `index`, `order`, and `point` (3D coordinates) for each selection
- **Selection Information**: Tracks selection order for reproducible operations

**Key Methods**:
- `PickPoints()`: Initiates point picking mode
- `GetPickedPoints()`: Returns vector of `PickedPoint` structures

Sources:
- [cpp/pybind/visualization/visualizer.cpp:238-284]()
- [cpp/open3d/visualization/visualizer/VisualizerWithEditing.h]()
- [cpp/open3d/visualization/visualizer/VisualizerWithVertexSelection.h]()

## O3DVisualizer

`O3DVisualizer` is a modern visualizer built on top of the GUI system. Unlike the legacy visualizers that are built directly on GLFW, this visualizer is derived from the `Window` class of the GUI system.

```mermaid
graph TD
    subgraph "O3DVisualizer Architecture"
        OV["O3DVisualizer"]
        Window["gui::Window"]
        Scene["rendering::Open3DScene"]
        SceneWidget["gui::SceneWidget"]
        DrawObjects["std::vector<DrawObject>"]
        Selections["O3DVisualizerSelections"]
        
        subgraph "UI Panels"
            MousePanel["mouse_panel (CollapsableVert)"]
            ScenePanel["scene_panel (CollapsableVert)"]
            LightPanel["light_panel (CollapsableVert)"]
            GeometriesPanel["geometries_panel (CollapsableVert)"]
            TimePanel["time_panel (EmptyIfHiddenVert)"]
            ActionsPanel["actions_panel (EmptyIfHiddenVert)"]
        end
        
        Window --> OV
        OV --> SceneWidget
        OV --> Selections
        SceneWidget --> Scene
        OV --> DrawObjects
        OV --> MousePanel
        OV --> ScenePanel
        OV --> LightPanel
        OV --> GeometriesPanel
        OV --> TimePanel
        OV --> ActionsPanel
    end
```

### Internal Structure

The `O3DVisualizer` class uses a private implementation pattern with an `Impl` struct that contains all the internal state:

**O3DVisualizer Implementation Structure**
```mermaid
classDiagram
    class O3DVisualizer {
        -std::unique_ptr~Impl~ impl_
        +AddGeometry()
        +ShowGeometry()
        +SetupCamera()
        +SetShader()
        +SetBackground()
        #Layout(context)
    }
    
    class Impl {
        +std::set~std::string~ added_names_
        +std::set~std::string~ added_groups_
        +std::vector~DrawObject~ objects_
        +std::vector~DrawObject~ inspection_objects_
        +std::vector~DrawObject~ wireframe_objects_
        +std::shared_ptr~O3DVisualizerSelections~ selections_
        +UIState ui_state_
        +Window* window_
        +SceneWidget* scene_
        +std::function~void(double)~ on_animation_
        +std::function~bool()~ on_animation_tick_
        +std::shared_ptr~io::rpc::ZMQReceiver~ receiver_
        +std::shared_ptr~MessageProcessor~ message_processor_
        +struct settings
        +void Construct(O3DVisualizer*)
        +void MakeSettingsUI()
    }
    
    class settings_struct {
        +Menu* actions_menu
        +Vert* panel
        +CollapsableVert* mouse_panel
        +TabControl* mouse_tab
        +Vert* view_panel
        +Vert* pick_panel
        +CollapsableVert* scene_panel
        +CollapsableVert* light_panel
        +CollapsableVert* geometries_panel
        +TreeView* geometries
        +EmptyIfHiddenVert* time_panel
        +Slider* time_slider
        +NumberEdit* time_edit
        +SmallToggleButton* play
        +EmptyIfHiddenVert* actions_panel
        +ButtonList* actions
    }
    
    class DrawObject {
        +std::string name
        +std::shared_ptr~geometry::Geometry3D~ geometry
        +std::shared_ptr~t::geometry::Geometry~ tgeometry
        +std::shared_ptr~rendering::TriangleMeshModel~ model
        +rendering::MaterialRecord material
        +std::string group
        +double time
        +bool is_visible
        +bool is_color_default
    }
    
    class UIState {
        +gui::SceneWidget::Controls mouse_mode
        +Shader scene_shader
        +bool show_settings
        +bool show_skybox
        +bool show_axes
        +bool show_ground
        +rendering::Scene::GroundPlane ground_plane
        +bool is_animating
        +std::set~std::string~ enabled_groups
        +Eigen::Vector4f bg_color
        +int point_size
        +int line_width
        +bool use_ibl
        +bool use_sun
        +bool sun_follows_camera
        +std::string ibl_path
        +int ibl_intensity
        +int sun_intensity
        +Eigen::Vector3f sun_dir
        +Eigen::Vector3f sun_color
        +double current_time
        +double time_step
        +double frame_delay
    }
    
    O3DVisualizer *-- Impl
    Impl *-- settings_struct
    Impl *-- DrawObject
    Impl *-- UIState
```
</thinking>

Sources:
- [cpp/open3d/visualization/visualizer/O3DVisualizer.h:38-87]()
- [cpp/open3d/visualization/visualizer/O3DVisualizer.cpp:282-371]()

### Key Features

- **Modern UI**: Uses Open3D's GUI system with panels, buttons, and other UI elements
- **Advanced Rendering**: Uses Filament-based rendering pipeline
- **Materials**: Support for PBR materials with `MaterialRecord`
- **Animation**: Timeline for animated visualization with time-based display
- **Selection Tools**: Point selection via `O3DVisualizerSelections`
- **Groups**: Group geometries for organization and collective operations
- **Actions**: Custom action buttons for user-defined operations
- **3D Labels**: Add text labels in 3D space with `Add3DLabel()`
- **Image-Based Lighting**: Support for environment maps and IBL

### Usage Example

```python
import open3d as o3d
import numpy as np

# Create a simple point cloud
points = np.random.rand(1000, 3)
pcd = o3d.geometry.PointCloud()
pcd.points = o3d.utility.Vector3dVector(points)

# Create a custom action
def custom_action(o3dvis):
    print("Custom action triggered!")

# Use the high-level draw function which uses O3DVisualizer internally
o3d.visualization.draw(
    geometry=pcd,
    title="My O3DVisualizer",
    width=800,
    height=600,
    actions=[("Custom Action", custom_action)],
    point_size=5,
    show_ui=True
)
```

Sources:
- [cpp/open3d/visualization/visualizer/O3DVisualizer.h:38-219]()
- [cpp/open3d/visualization/visualizer/O3DVisualizer.cpp:60-280]()
- [cpp/open3d/visualization/visualizer/O3DVisualizer.cpp:282-372]()
- [cpp/pybind/visualization/o3dvisualizer.cpp:24-42]()
- [python/open3d/visualization/draw.py:12-50]()

## Common Visualizer Features

### ViewControl

All visualizers use a `ViewControl` class to manage camera parameters and viewing transformations:

```mermaid
classDiagram
    class ViewControl {
        +SetViewMatrices()
        +ChangeFieldOfView()
        +ResetBoundingBox()
        +FitInGeometry()
        +SetProjectionParameters()
        +GetProjectionType()
        +SetProjectionType()
        +Reset()
        +ConvertToViewParameters()
        +ConvertFromViewParameters()
    }
    
    class ViewParameters {
        +double field_of_view_
        +double zoom_
        +Eigen::Vector3d lookat_
        +Eigen::Vector3d up_
        +Eigen::Vector3d front_
        +Eigen::Vector3d boundingbox_min_
        +Eigen::Vector3d boundingbox_max_
    }
    
    ViewControl --> ViewParameters
```

Sources:
- [cpp/open3d/visualization/visualizer/ViewControl.h:23-44]()
- [cpp/open3d/visualization/visualizer/ViewControl.cpp:26-107]()
- [cpp/pybind/visualization/viewcontrol.cpp]()

### RenderOption

`RenderOption` allows customization of the rendering appearance:

| Option | Purpose |
|--------|---------|
| PointSize | Size of points for point clouds |
| LineWidth | Width of lines for wireframe views |
| ShowCoordinateFrame | Whether to show axes |
| BackgroundColor | Color of the rendering background |
| PointColorOption | How to colorize points |
| MeshShadeOption | Shading model for meshes |
| MeshColorOption | How to colorize meshes |

Sources:
- [cpp/open3d/visualization/visualizer/RenderOption.h]()
- [cpp/pybind/visualization/renderingoption.cpp]()

## Python High-Level API

Open3D provides a high-level `draw()` function in Python that simplifies visualization by creating an `O3DVisualizer` internally and configuring it based on the provided parameters.

### The `draw()` Function

**draw() Function Execution Flow**
```mermaid
graph TD
    Draw["draw(geometry, title, ...)"]
    Init["gui.Application.instance.initialize()"]
    CreateVis["w = O3DVisualizer(title, width, height)"]
    SetBG["w.set_background(bg_color, bg_image)"]
    AddActions["for action in actions:<br/>w.add_action(name, callback)"]
    SetPointSize["if point_size:<br/>w.point_size = point_size"]
    SetLineWidth["if line_width:<br/>w.line_width = line_width"]
    AddGeometry["for g in geometry:<br/>w.add_geometry(name, g)"]
    ResetCamera["w.reset_camera_to_default()"]
    SetCamera["if lookat/eye/up:<br/>w.setup_camera(fov, lookat, eye, up)<br/>elif intrinsic/extrinsic:<br/>w.setup_camera(intrinsic, extrinsic, w, h)"]
    SetAnimation["w.animation_time_step = animation_time_step<br/>if animation_duration:<br/>w.animation_duration = animation_duration"]
    SetUI["if show_ui is not None:<br/>w.show_settings = show_ui"]
    SetIBL["if ibl:<br/>w.set_ibl(ibl)<br/>if ibl_intensity:<br/>w.set_ibl_intensity(ibl_intensity)"]
    SetSkybox["if show_skybox:<br/>w.show_skybox(show_skybox)"]
    StartRPC["if rpc_interface:<br/>w.start_rpc_interface(address, timeout)<br/>w.set_on_close(stop_rpc)"]
    RawMode["if raw_mode:<br/>w.enable_raw_mode(True)"]
    Callbacks["if on_init:<br/>on_init(w)<br/>if on_animation_frame:<br/>w.set_on_animation_frame(callback)<br/>if on_animation_tick:<br/>w.set_on_animation_tick(callback)"]
    AddWindow["gui.Application.instance.add_window(w)"]
    Run["if non_blocking_and_return_uid:<br/>return w.uid<br/>else:<br/>gui.Application.instance.run()"]
    
    Draw --> Init
    Init --> CreateVis
    CreateVis --> SetBG
    SetBG --> AddActions
    AddActions --> SetPointSize
    SetPointSize --> SetLineWidth
    SetLineWidth --> AddGeometry
    AddGeometry --> ResetCamera
    ResetCamera --> SetCamera
    SetCamera --> SetAnimation
    SetAnimation --> SetUI
    SetUI --> SetIBL
    SetIBL --> SetSkybox
    SetSkybox --> StartRPC
    StartRPC --> RawMode
    RawMode --> Callbacks
    Callbacks --> AddWindow
    AddWindow --> Run
```

### Usage Example

```python
import open3d as o3d

# Create some geometry
mesh = o3d.geometry.TriangleMesh.create_sphere()
mesh.compute_vertex_normals()
mesh.paint_uniform_color([0.8, 0.3, 0.3])

# Visualize with a single function call
o3d.visualization.draw(
    geometry=mesh,
    title="Sphere",
    width=800,
    height=600,
    show_ui=True,
    point_size=5,
    bg_color=(0.1, 0.1, 0.1, 1.0)
)
```

### Advanced Usage with Multiple Geometries and Actions

```python
import open3d as o3d
import numpy as np

# Create a point cloud
pcd = o3d.geometry.PointCloud()
pcd.points = o3d.utility.Vector3dVector(np.random.rand(1000, 3))

# Create a mesh
mesh = o3d.geometry.TriangleMesh.create_sphere()
mesh.compute_vertex_normals()
mesh.paint_uniform_color([0.8, 0.3, 0.3])

# Define a custom action
def toggle_geometries(o3dvis):
    pcd_visible = o3dvis.get_geometry("Point Cloud").is_visible
    o3dvis.show_geometry("Point Cloud", not pcd_visible)
    o3dvis.show_geometry("Sphere", pcd_visible)

# Visualize with multiple geometries and a custom action
o3d.visualization.draw(
    [
        {
            "name": "Point Cloud",
            "geometry": pcd,
            "material": None,  # Use default material
            "group": "Group 1",
            "is_visible": True
        },
        {
            "name": "Sphere",
            "geometry": mesh,
            "group": "Group 1",
            "is_visible": False
        }
    ],
    title="Multiple Geometries",
    width=800,
    height=600,
    actions=[("Toggle Geometries", toggle_geometries)],
    show_ui=True
)
```

The `draw()` function provides a convenient way to visualize 3D data without having to manually create and configure an `O3DVisualizer` instance.

Sources:
- [python/open3d/visualization/draw.py:12-231]()
- [cpp/pybind/visualization/o3dvisualizer.cpp:59-420]()

## Relationship to GUI and Rendering Systems

The visualizer classes work closely with Open3D's GUI and rendering systems. Understanding this relationship is crucial for extending or customizing the visualization capabilities.

```mermaid
graph TD
    subgraph "Legacy Visualization"
        Visualizer["visualization::Visualizer"]
        GLFW["GLFW (direct)"]
        ViewControl["visualization::ViewControl"]
        RenderOption["visualization::RenderOption"]
    end
    
    subgraph "Modern GUI System"
        Window["gui::Window"]
        Application["gui::Application"]
        SceneWidget["gui::SceneWidget"]
        Layout["gui::Layout Classes"]
        Theme["gui::Theme"]
        WidgetStack["gui::WidgetStack"]
        WidgetProxy["gui::WidgetProxy"]
        Button["gui::Button"]
        Checkbox["gui::Checkbox"]
        TreeView["gui::TreeView"]
    end
    
    subgraph "Rendering System"
        Renderer["rendering::FilamentRenderer"]
        Scene["rendering::Scene"]
        Open3DScene["rendering::Open3DScene"]
        Material["rendering::MaterialRecord"]
        View["rendering::View"]
        Camera["rendering::Camera"]
        FilamentEngine["rendering::FilamentEngine"]
    end
    
    Visualizer --> GLFW
    Visualizer --> ViewControl
    Visualizer --> RenderOption
    
    O3DVisualizer["visualization::O3DVisualizer"] --> Window
    Window --> Application
    Window --> SceneWidget
    Window --> Layout
    Window --> Theme
    Window --> Renderer
    
    Layout --> WidgetStack
    Layout --> WidgetProxy
    Layout --> Button
    Layout --> Checkbox
    Layout --> TreeView
    
    SceneWidget --> Open3DScene
    Open3DScene --> Scene
    Scene --> Renderer
    Scene --> Material
    Scene --> View
    View --> Camera
    Renderer --> FilamentEngine
    
    ViewControl --> Camera
```

### Window and Application Architecture

The `Window` class is the foundation for `O3DVisualizer` and provides the core functionality for creating and managing a window with GUI elements:

**Window and Application Class Architecture**
```mermaid
classDiagram
    class Application["gui::Application"] {
        -std::unique_ptr~Impl~ impl_
        +static Application& GetInstance()
        +Initialize(resource_path)
        +Run()
        +Quit()
        +RunOneTick(unlocker, cleanup)
        +AddWindow(window)
        +RemoveWindow(window)
        +GetMenubar()
        +SetMenubar(menubar)
        +RunInThread(f)
        +PostToMainThread(window, f)
        +Now()
        +GetWindowSystem()
        +GetTheme()
        +GetResourcePath()
        +AddFont(fd)
        +SetFont(id, fd)
    }
    
    class Window["gui::Window"] {
        -std::unique_ptr~Impl~ impl_
        +AddChild(widget)
        +SetOnMenuItemActivated(id, callback)
        +SetOnTickEvent(callback)
        +SetOnClose(callback)
        +SetOnKeyEvent(callback)
        +Show(visible)
        +Close()
        +PostRedraw()
        +SetNeedsLayout()
        +ShowDialog(dialog)
        +CloseDialog()
        +GetRenderer()
        +GetTheme()
        +GetSize()
        +GetContentRect()
        +SetTitle(title)
        +GetOSFrame()
        +SetOSFrame(rect)
        +SetFocusWidget(widget)
        #Layout(context)
        #CalcPreferredSize()
        #OnDraw()
        #OnResize()
        #OnMouseEvent(event)
        #OnKeyEvent(event)
    }
    
    class WindowImpl["Window::Impl"] {
        +WindowSystem::OSWindow window_
        +std::string title_
        +std::unordered_map callback_map
        +std::function~bool()~ on_tick_event_
        +std::function~bool()~ on_close_
        +std::function~bool(KeyEvent)~ on_key_event_
        +Theme theme_
        +FilamentRenderer* renderer_
        +ImguiWindowContext imgui_
        +std::vector~Widget~ children_
        +std::shared_ptr~Dialog~ active_dialog_
        +Widget* mouse_grabber_widget_
        +Widget* focus_widget_
        +bool needs_layout_
        +bool needs_redraw_
    }
    
    class Widget["gui::Widget"] {
        +CalcPreferredSize(context, constraints)
        +Layout(context)
        +Draw(context)
        +Mouse(event)
        +Key(event)
        +GetFrame()
        +SetFrame(rect)
        +IsVisible()
        +SetVisible(visible)
        +GetChildren()
    }
    
    class SceneWidget["gui::SceneWidget"] {
        -rendering::Open3DScene* scene_
        +SetScene(scene)
        +GetScene()
        +SetViewControls(controls)
        +SetOnCameraChanged(callback)
        +SetOnSunDirectionChanged(callback)
        +EnableSceneCaching(enable)
        +SetOnPointsPicked(callback)
        +DoPolygonPick(action)
        +enum Controls
    }
    
    class PyWindow["PyWindow"] {
        +std::function on_layout_
        #Layout(context)
    }
    
    Application --> Window : manages
    Window *-- WindowImpl
    Window --> Widget : contains
    Widget <|-- SceneWidget
    Window <|-- PyWindow
```

**Python Binding Extensions**:
- `PyWindow`: Python-extensible window with custom `on_layout_` callback [cpp/pybind/visualization/gui/gui.cpp:77-108]()
- `PyImageWidget`: Image widget with mouse/key event callbacks [cpp/pybind/visualization/gui/gui.cpp:176-251]()
- `PySceneWidget`: Scene widget with mouse/key event callbacks [cpp/pybind/visualization/gui/gui.cpp:253-305]()

Sources:
- [cpp/open3d/visualization/gui/Window.h:30-202]()
- [cpp/open3d/visualization/gui/Window.cpp:192-235]()
- [cpp/open3d/visualization/gui/Application.h:39-177]()
- [cpp/open3d/visualization/gui/Application.cpp:176-198]()
- [cpp/pybind/visualization/gui/gui.cpp:77-305]()
- [cpp/open3d/visualization/gui/SceneWidget.h]()

## Comparison of Visualizer Classes

| Feature | Visualizer | VisualizerWithKeyCallback | O3DVisualizer |
|---------|------------|---------------------------|---------------|
| Base Technology | Direct GLFW | Direct GLFW | GUI System (Window) |
| Rendering Backend | OpenGL | OpenGL | Filament |
| UI Elements | Minimal | Minimal | Rich UI panels |
| Materials | Basic | Basic | PBR support via MaterialRecord |
| Custom Actions | Limited | Via callbacks | Buttons & menu items |
| Animation | No | No | Yes (time-based) |
| Selection | No | No | Yes (O3DVisualizerSelections) |
| 3D Labels | No | No | Yes (Label3D) |
| Groups | No | No | Yes (hierarchical) |
| Time-based display | No | No | Yes (timeline) |
| Image-Based Lighting | No | No | Yes (IBL) |
| Python Integration | Direct | Direct | Also via `draw()` |
| Shader Options | Limited | Limited | Multiple (Standard, Unlit, Normals, Depth) |
| Camera Controls | Basic | Basic | Multiple modes (Arcball, Fly, Model) |
| Lighting Controls | Limited | Limited | Extensive (IBL, sun direction, intensity) |

Sources:
- [cpp/open3d/visualization/visualizer/Visualizer.h:42-248]()
- [cpp/open3d/visualization/visualizer/O3DVisualizer.h:38-219]()
- [cpp/open3d/visualization/visualizer/O3DVisualizer.cpp:372-450]()
- [python/open3d/visualization/draw.py:12-230]()
- [cpp/pybind/visualization/o3dvisualizer.cpp:115-419]()

## Summary

Open3D provides a flexible set of visualizer classes to meet different needs:

1. **Visualizer**: Basic visualization needs
2. **VisualizerWithKeyCallback**: Custom keyboard and mouse handling
3. **VisualizerWithEditing**: Geometry editing operations
4. **VisualizerWithVertexSelection**: Point selection
5. **O3DVisualizer**: Advanced visualization with modern UI

For most applications, using the high-level `draw()` function or `O3DVisualizer` directly provides the richest feature set and best user experience.

---

# Page: Rendering Pipeline with Filament

# Rendering Pipeline with Filament

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/open3d/visualization/CMakeLists.txt](cpp/open3d/visualization/CMakeLists.txt)
- [cpp/open3d/visualization/gui/Materials/defaultLit.mat](cpp/open3d/visualization/gui/Materials/defaultLit.mat)
- [cpp/open3d/visualization/gui/SceneWidget.cpp](cpp/open3d/visualization/gui/SceneWidget.cpp)
- [cpp/open3d/visualization/gui/SceneWidget.h](cpp/open3d/visualization/gui/SceneWidget.h)
- [cpp/open3d/visualization/rendering/Material.h](cpp/open3d/visualization/rendering/Material.h)
- [cpp/open3d/visualization/rendering/MaterialRecord.h](cpp/open3d/visualization/rendering/MaterialRecord.h)
- [cpp/open3d/visualization/rendering/Open3DScene.cpp](cpp/open3d/visualization/rendering/Open3DScene.cpp)
- [cpp/open3d/visualization/rendering/Open3DScene.h](cpp/open3d/visualization/rendering/Open3DScene.h)
- [cpp/open3d/visualization/rendering/Scene.h](cpp/open3d/visualization/rendering/Scene.h)
- [cpp/open3d/visualization/rendering/filament/FilamentGeometryBuffersBuilder.cpp](cpp/open3d/visualization/rendering/filament/FilamentGeometryBuffersBuilder.cpp)
- [cpp/open3d/visualization/rendering/filament/FilamentGeometryBuffersBuilder.h](cpp/open3d/visualization/rendering/filament/FilamentGeometryBuffersBuilder.h)
- [cpp/open3d/visualization/rendering/filament/FilamentResourceManager.cpp](cpp/open3d/visualization/rendering/filament/FilamentResourceManager.cpp)
- [cpp/open3d/visualization/rendering/filament/FilamentResourceManager.h](cpp/open3d/visualization/rendering/filament/FilamentResourceManager.h)
- [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp](cpp/open3d/visualization/rendering/filament/FilamentScene.cpp)
- [cpp/open3d/visualization/rendering/filament/FilamentScene.h](cpp/open3d/visualization/rendering/filament/FilamentScene.h)
- [cpp/open3d/visualization/rendering/filament/LineSetBuffers.cpp](cpp/open3d/visualization/rendering/filament/LineSetBuffers.cpp)
- [cpp/open3d/visualization/rendering/filament/PointCloudBuffers.cpp](cpp/open3d/visualization/rendering/filament/PointCloudBuffers.cpp)
- [cpp/open3d/visualization/rendering/filament/TriangleMeshBuffers.cpp](cpp/open3d/visualization/rendering/filament/TriangleMeshBuffers.cpp)
- [cpp/open3d/visualization/visualizer/GuiSettingsModel.cpp](cpp/open3d/visualization/visualizer/GuiSettingsModel.cpp)
- [cpp/open3d/visualization/visualizer/GuiSettingsModel.h](cpp/open3d/visualization/visualizer/GuiSettingsModel.h)
- [cpp/open3d/visualization/visualizer/GuiSettingsView.cpp](cpp/open3d/visualization/visualizer/GuiSettingsView.cpp)
- [cpp/open3d/visualization/visualizer/GuiSettingsView.h](cpp/open3d/visualization/visualizer/GuiSettingsView.h)
- [cpp/open3d/visualization/visualizer/GuiVisualizer.cpp](cpp/open3d/visualization/visualizer/GuiVisualizer.cpp)
- [cpp/pybind/visualization/rendering/rendering.cpp](cpp/pybind/visualization/rendering/rendering.cpp)

</details>



## Purpose and Scope

This document describes the Filament-based rendering pipeline in Open3D, which provides hardware-accelerated 3D visualization with support for physically-based rendering (PBR). The pipeline handles GPU resource management, scene graph management, geometry buffer construction, and multi-backend rendering (OpenGL, Vulkan, Metal).

For high-level scene management and user-facing APIs, see [Visualizer Classes](#5.2) and [GUI System & Application Lifecycle](#5.1). For camera and view control, see the sections on Camera and View management within those pages.

## Architecture Overview

The Filament rendering system consists of several layers that bridge high-level geometry data to low-level GPU resources:

### Rendering Stack Layers

```mermaid
graph TB
    subgraph "High-Level API Layer"
        Open3DScene["Open3DScene<br/>cpp/open3d/visualization/rendering/Open3DScene.h"]
        SceneWidget["SceneWidget<br/>cpp/open3d/visualization/gui/SceneWidget.h"]
    end
    
    subgraph "Scene Management Layer"
        FilamentScene["FilamentScene<br/>cpp/open3d/visualization/rendering/filament/FilamentScene.h"]
        FilamentView["FilamentView<br/>cpp/open3d/visualization/rendering/filament/FilamentView.h"]
    end
    
    subgraph "Resource Management Layer"
        FilamentResourceManager["FilamentResourceManager<br/>cpp/open3d/visualization/rendering/filament/FilamentResourceManager.h"]
        BufferBuilders["GeometryBuffersBuilder<br/>cpp/open3d/visualization/rendering/filament/FilamentGeometryBuffersBuilder.h"]
    end
    
    subgraph "Filament Engine Layer"
        FilamentEngine["FilamentEngine<br/>filament::Engine"]
        FilamentRenderer["FilamentRenderer<br/>filament::Renderer"]
        FilamentBackend["Backend Selection<br/>OpenGL/Vulkan/Metal"]
    end
    
    Open3DScene --> FilamentScene
    SceneWidget --> Open3DScene
    FilamentScene --> FilamentView
    FilamentScene --> FilamentResourceManager
    FilamentScene --> BufferBuilders
    BufferBuilders --> FilamentResourceManager
    FilamentResourceManager --> FilamentEngine
    FilamentView --> FilamentEngine
    FilamentScene --> FilamentRenderer
    FilamentEngine --> FilamentBackend
```

**Sources:** [cpp/open3d/visualization/rendering/Open3DScene.h:1-152](), [cpp/open3d/visualization/rendering/filament/FilamentScene.h:1-310](), [cpp/open3d/visualization/rendering/filament/FilamentResourceManager.h:1-189]()

## Core Components

### FilamentScene

`FilamentScene` is the central scene management class that maintains all renderable entities (geometries, lights) and views. It implements the abstract `Scene` interface and provides the core rendering scene graph.

```mermaid
graph TB
    FilamentScene["FilamentScene"]
    
    subgraph "Scene Contents"
        Geometries["geometries_<br/>std::unordered_map<br/>name → RenderableGeometry"]
        Lights["lights_<br/>std::unordered_map<br/>name → LightEntity"]
        Views["views_<br/>std::unordered_map<br/>ViewHandle → ViewContainer"]
        ModelGeometries["model_geometries_<br/>std::unordered_map<br/>name → mesh names"]
    end
    
    subgraph "Filament Resources"
        FScene["scene_<br/>filament::Scene*"]
        Sun["sun_<br/>LightEntity<br/>directional light"]
        IBL["ibl_handle_<br/>IndirectLightHandle"]
        Skybox["skybox_handle_<br/>SkyboxHandle"]
    end
    
    subgraph "Dependencies"
        Engine["engine_<br/>filament::Engine&"]
        ResourceMgr["resource_mgr_<br/>FilamentResourceManager&"]
        Renderer["renderer_<br/>Renderer&"]
    end
    
    FilamentScene --> Geometries
    FilamentScene --> Lights
    FilamentScene --> Views
    FilamentScene --> ModelGeometries
    FilamentScene --> FScene
    FilamentScene --> Sun
    FilamentScene --> IBL
    FilamentScene --> Skybox
    FilamentScene --> Engine
    FilamentScene --> ResourceMgr
    FilamentScene --> Renderer
```

**Key Data Structures:**

| Structure | Purpose | Location |
|-----------|---------|----------|
| `RenderableGeometry` | Stores geometry entity, material, visibility, shadow settings | [cpp/open3d/visualization/rendering/filament/FilamentScene.h:265-283]() |
| `LightEntity` | Stores light entity and enabled state | [cpp/open3d/visualization/rendering/filament/FilamentScene.h:285-288]() |
| `GeometryMaterialInstance` | Manages material properties, texture maps, and material instance handle | [cpp/open3d/visualization/rendering/filament/FilamentScene.h:259-263]() |
| `ViewContainer` | Wraps FilamentView with active state and render count | [cpp/open3d/visualization/rendering/filament/FilamentScene.h:291-295]() |

**Sources:** [cpp/open3d/visualization/rendering/filament/FilamentScene.h:66-310](), [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:149-174]()

### FilamentResourceManager

`FilamentResourceManager` manages the lifecycle of all GPU resources, providing centralized creation, access, and destruction of Filament objects. It uses handle-based access patterns for type safety.

```mermaid
graph TB
    FilamentResourceManager["FilamentResourceManager"]
    
    subgraph "Resource Containers"
        Materials["materials_<br/>ResourcesContainer<Material>"]
        MaterialInstances["material_instances_<br/>ResourcesContainer<MaterialInstance>"]
        Textures["textures_<br/>ResourcesContainer<Texture>"]
        RenderTargets["render_targets_<br/>ResourcesContainer<RenderTarget>"]
        VertexBuffers["vertex_buffers_<br/>ResourcesContainer<VertexBuffer>"]
        IndexBuffers["index_buffers_<br/>ResourcesContainer<IndexBuffer>"]
        IBLs["ibls_<br/>ResourcesContainer<IndirectLight>"]
        Skyboxes["skyboxes_<br/>ResourcesContainer<Skybox>"]
    end
    
    subgraph "Resource Handles"
        MaterialHandle["MaterialHandle"]
        TextureHandle["TextureHandle"]
        VBHandle["VertexBufferHandle"]
        IBHandle["IndexBufferHandle"]
    end
    
    subgraph "Default Resources"
        DefaultLit["kDefaultLit"]
        DefaultUnlit["kDefaultUnlit"]
        DefaultTexture["kDefaultTexture"]
        DefaultNormalMap["kDefaultNormalMap"]
    end
    
    subgraph "Support Systems"
        TextureCache["texture_cache_<br/>hash → TextureHandle"]
        Dependencies["dependencies_<br/>handle → dependent handles"]
    end
    
    FilamentResourceManager --> Materials
    FilamentResourceManager --> MaterialInstances
    FilamentResourceManager --> Textures
    FilamentResourceManager --> RenderTargets
    FilamentResourceManager --> VertexBuffers
    FilamentResourceManager --> IndexBuffers
    FilamentResourceManager --> IBLs
    FilamentResourceManager --> Skyboxes
    FilamentResourceManager --> TextureCache
    FilamentResourceManager --> Dependencies
    
    MaterialHandle -.->|"identifies"| Materials
    TextureHandle -.->|"identifies"| Textures
    VBHandle -.->|"identifies"| VertexBuffers
    IBHandle -.->|"identifies"| IndexBuffers
```

**Resource Handle Types:**

The resource manager uses strongly-typed handles that derive from `REHandle_abstract`:

| Handle Type | Resource Type | Default Constants |
|-------------|---------------|-------------------|
| `MaterialHandle` | `filament::Material` | `kDefaultLit`, `kDefaultUnlit`, `kDefaultLitWithTransparency`, etc. |
| `MaterialInstanceHandle` | `filament::MaterialInstance` | `kDepthMaterial`, `kNormalsMaterial` |
| `TextureHandle` | `filament::Texture` | `kDefaultTexture`, `kDefaultColorMap`, `kDefaultNormalMap` |
| `VertexBufferHandle` | `filament::VertexBuffer` | None |
| `IndexBufferHandle` | `filament::IndexBuffer` | None |
| `IndirectLightHandle` | `filament::IndirectLight` | None |
| `SkyboxHandle` | `filament::Skybox` | None |
| `RenderTargetHandle` | `filament::RenderTarget` | None |

**Sources:** [cpp/open3d/visualization/rendering/filament/FilamentResourceManager.h:50-189](), [cpp/open3d/visualization/rendering/filament/FilamentResourceManager.cpp:318-360]()

### FilamentRenderer

`FilamentRenderer` manages the rendering context and provides high-level rendering operations. It wraps the Filament engine and provides texture management, material modification, and render-to-buffer capabilities.

**Key responsibilities:**
- Engine lifecycle management
- Texture creation and updates
- Material instance modification via `MaterialModifier`
- Offscreen rendering to images and depth buffers

**Sources:** [cpp/open3d/visualization/rendering/filament/FilamentEngine.cpp:1-200](), [cpp/pybind/visualization/rendering/rendering.cpp:30-107]()

### FilamentView

`FilamentView` configures rendering parameters for a specific viewport, including:
- Camera configuration
- Post-processing effects (ambient occlusion, anti-aliasing, color grading)
- Shadow mapping (PCF or VSM)
- View mode (Color, Depth, Normals)
- Viewport dimensions and layer masks

**Sources:** [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:237-254](), [cpp/pybind/visualization/rendering/rendering.cpp:499-533]()

## Geometry Buffer Pipeline

The geometry buffer pipeline converts Open3D geometry objects into Filament vertex and index buffers through a builder pattern.

### Buffer Builder Hierarchy

```mermaid
graph TB
    GeometryBuffersBuilder["GeometryBuffersBuilder<br/>(abstract base)"]
    
    subgraph "Legacy Geometry Builders"
        PointCloudBuilder["PointCloudBuffersBuilder<br/>geometry::PointCloud"]
        TriangleMeshBuilder["TriangleMeshBuffersBuilder<br/>geometry::TriangleMesh"]
        LineSetBuilder["LineSetBuffersBuilder<br/>geometry::LineSet"]
    end
    
    subgraph "Tensor Geometry Builders"
        TPointCloudBuilder["TPointCloudBuffersBuilder<br/>t::geometry::PointCloud"]
        TTriangleMeshBuilder["TTriangleMeshBuffersBuilder<br/>t::geometry::TriangleMesh"]
        TLineSetBuilder["TLineSetBuffersBuilder<br/>t::geometry::LineSet"]
    end
    
    subgraph "Special Builders"
        VoxelGridBuilder["VoxelGridBuilder<br/>geometry::VoxelGrid"]
        OctreeBuilder["OctreeBuilder<br/>geometry::Octree"]
        GaussianSplatBuilder["GaussianSplatBuffersBuilder<br/>t::geometry::PointCloud"]
    end
    
    GeometryBuffersBuilder --> PointCloudBuilder
    GeometryBuffersBuilder --> TriangleMeshBuilder
    GeometryBuffersBuilder --> LineSetBuilder
    GeometryBuffersBuilder --> TPointCloudBuilder
    GeometryBuffersBuilder --> TTriangleMeshBuilder
    GeometryBuffersBuilder --> TLineSetBuilder
    GeometryBuffersBuilder --> VoxelGridBuilder
    GeometryBuffersBuilder --> OctreeBuilder
    GeometryBuffersBuilder --> GaussianSplatBuilder
```

**Builder Selection:** The static factory method `GeometryBuffersBuilder::GetBuilder()` selects the appropriate builder based on geometry type.

**Sources:** [cpp/open3d/visualization/rendering/filament/FilamentGeometryBuffersBuilder.h:57-169](), [cpp/open3d/visualization/rendering/filament/FilamentGeometryBuffersBuilder.cpp:55-227]()

### Buffer Construction Process

```mermaid
sequenceDiagram
    participant Client
    participant FilamentScene
    participant BufferBuilder
    participant ResourceMgr
    participant FilamentEngine
    
    Client->>FilamentScene: AddGeometry(name, geometry, material)
    FilamentScene->>BufferBuilder: GetBuilder(geometry)
    BufferBuilder->>BufferBuilder: ConstructBuffers()
    
    Note over BufferBuilder: Create vertex data array<br/>with positions, colors,<br/>normals, UVs
    
    BufferBuilder->>FilamentEngine: VertexBuffer::Builder()
    FilamentEngine-->>BufferBuilder: VertexBuffer*
    BufferBuilder->>ResourceMgr: AddVertexBuffer(vbuf)
    ResourceMgr-->>BufferBuilder: VertexBufferHandle
    
    BufferBuilder->>FilamentEngine: IndexBuffer::Builder()
    FilamentEngine-->>BufferBuilder: IndexBuffer*
    BufferBuilder->>ResourceMgr: CreateIndexBuffer()
    ResourceMgr-->>BufferBuilder: IndexBufferHandle
    
    BufferBuilder->>BufferBuilder: ComputeAABB()
    BufferBuilder-->>FilamentScene: (vb, ib, ib_downsampled)
    
    FilamentScene->>FilamentScene: CreateAndAddFilamentEntity()
    Note over FilamentScene: Create RenderableManager::Builder<br/>with buffers and material
    FilamentScene->>FilamentEngine: builder.build(engine, entity)
    FilamentScene->>FilamentScene: scene_->addEntity(entity)
```

**Buffer Data Structures:**

Point cloud vertex structure ([cpp/open3d/visualization/rendering/filament/PointCloudBuffers.cpp:42-86]()):
```cpp
struct ColoredVertex {
    math::float3 position;
    math::float4 color;
    math::quatf tangent;  // quaternion for normals
    math::float2 uv;
}
```

Triangle mesh supports three vertex layouts based on available attributes:
- `BaseVertex`: position + tangent (normals)
- `ColoredVertex`: position + tangent + color
- `TexturedVertex`: position + tangent + color + UV

**Sources:** [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:307-426](), [cpp/open3d/visualization/rendering/filament/PointCloudBuffers.cpp:88-262](), [cpp/open3d/visualization/rendering/filament/TriangleMeshBuffers.cpp:47-112]()

### Downsampling for Performance

Large point clouds can be automatically downsampled for better interactive performance:

```mermaid
graph LR
    Original["Original Geometry<br/>n_points vertices"]
    
    Check{"n_points ≥<br/>downsample_threshold?"}
    
    FullIB["Full IndexBuffer<br/>all points"]
    DownsampledIB["Downsampled IndexBuffer<br/>threshold points"]
    
    FastGeometry["Fast LOD Geometry<br/>name + '.fast'"]
    HighDetailGeometry["High Detail Geometry<br/>original name"]
    
    Original --> Check
    Check -->|No| FullIB
    Check -->|Yes| FullIB
    Check -->|Yes| DownsampledIB
    
    FullIB --> HighDetailGeometry
    DownsampledIB --> FastGeometry
    
    Note1["Both share same<br/>VertexBuffer"]
    FullIB -.-> Note1
    DownsampledIB -.-> Note1
```

**Implementation details:**
- Default threshold: 6,000,000 points ([cpp/open3d/visualization/rendering/Open3DScene.h:146]())
- Downsampling uses uniform index sampling with double precision to handle large counts
- LOD switching between high-detail and fast versions controlled by `Open3DScene::SetLOD()`

**Sources:** [cpp/open3d/visualization/rendering/filament/PointCloudBuffers.cpp:89-149](), [cpp/open3d/visualization/rendering/Open3DScene.cpp:234-263]()

## Material System

The material system provides physically-based rendering (PBR) with support for multiple built-in shaders and custom materials.

### Material and Shader Mappings

```mermaid
graph TB
    subgraph "Material Record"
        MaterialRecord["MaterialRecord<br/>High-level material properties"]
        Props["Properties:<br/>base_color, metallic,<br/>roughness, reflectance,<br/>clearcoat, anisotropy"]
        Maps["Texture Maps:<br/>albedo_img, normal_img,<br/>ao_rough_metal_img"]
        Shader["shader: string<br/>e.g., 'defaultLit'"]
    end
    
    subgraph "Shader Registry"
        DefaultLit["'defaultLit' →<br/>kDefaultLit"]
        DefaultUnlit["'defaultUnlit' →<br/>kDefaultUnlit"]
        GaussianSplat["'gaussianSplat' →<br/>kGaussianSplatShader"]
        NormalShader["'normals' →<br/>kDefaultNormalShader"]
        DepthShader["'depth' →<br/>kDefaultDepthShader"]
        LineShader["'unlitLine' →<br/>kDefaultLineShader"]
    end
    
    subgraph "Filament Resources"
        Material["filament::Material<br/>(shader program)"]
        MaterialInstance["filament::MaterialInstance<br/>(parameter values)"]
    end
    
    MaterialRecord --> Props
    MaterialRecord --> Maps
    MaterialRecord --> Shader
    
    Shader -.->|"shader_mappings"| DefaultLit
    Shader -.->|"shader_mappings"| DefaultUnlit
    Shader -.->|"shader_mappings"| GaussianSplat
    Shader -.->|"shader_mappings"| NormalShader
    Shader -.->|"shader_mappings"| DepthShader
    Shader -.->|"shader_mappings"| LineShader
    
    DefaultLit --> Material
    Material --> MaterialInstance
    Props --> MaterialInstance
    Maps --> MaterialInstance
```

**Shader Mapping Table** ([cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:89-107]()):

| Shader String | MaterialHandle | Purpose |
|---------------|---------------|---------|
| `"defaultLit"` | `kDefaultLit` | Physically-based lit material with full PBR parameters |
| `"defaultLitTransparency"` | `kDefaultLitWithTransparency` | Lit material with alpha blending |
| `"defaultLitSSR"` | `kDefaultLitSSR` | Lit material with screen-space reflections |
| `"defaultUnlit"` | `kDefaultUnlit` | Unlit material (no lighting calculations) |
| `"defaultUnlitTransparency"` | `kDefaultUnlitWithTransparency` | Unlit with alpha blending |
| `"normals"` | `kDefaultNormalShader` | Visualizes surface normals |
| `"depth"` | `kDefaultDepthShader` | Renders depth buffer |
| `"unlitLine"` | `kDefaultLineShader` | Thick lines with width control |
| `"gaussianSplat"` | `kGaussianSplatShader` | 3D Gaussian splatting rendering |
| `"infiniteGroundPlane"` | `kInfinitePlaneShader` | Infinite ground plane visualization |

**Sources:** [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:82-118](), [cpp/open3d/visualization/rendering/MaterialRecord.h:22-89]()

### Material Instance Updates

Material properties are updated through material-specific update functions:

```mermaid
graph TB
    UpdateMaterialProperties["UpdateMaterialProperties()"]
    
    CheckShader{"Which shader?"}
    
    UpdateDefaultLit["UpdateDefaultLit()<br/>Sets PBR parameters<br/>and texture samplers"]
    UpdateGaussianSplat["UpdateGaussianSplat()<br/>Sets splat-specific<br/>parameters + sh_degree"]
    UpdateDefaultLitSSR["UpdateDefaultLitSSR()<br/>Sets refraction params:<br/>transmission, thickness,<br/>absorption"]
    UpdateDepthValue["UpdateDepthValueShader()<br/>Sets depth range"]
    UpdateNormalShader["UpdateNormalShader()"]
    UpdateGradient["UpdateGradientShader()<br/>Sets gradient texture"]
    UpdateSolidColor["UpdateSolidColorShader()<br/>Sets base color"]
    
    ModifyMaterial["renderer_.ModifyMaterial()<br/>MaterialModifier chain"]
    
    UpdateMaterialProperties --> CheckShader
    CheckShader -->|"defaultLit"| UpdateDefaultLit
    CheckShader -->|"gaussianSplat"| UpdateGaussianSplat
    CheckShader -->|"defaultLitSSR"| UpdateDefaultLitSSR
    CheckShader -->|"depthValue"| UpdateDepthValue
    CheckShader -->|"normals"| UpdateNormalShader
    CheckShader -->|"unlitGradient"| UpdateGradient
    CheckShader -->|"unlitSolidColor"| UpdateSolidColor
    
    UpdateDefaultLit --> ModifyMaterial
    UpdateGaussianSplat --> ModifyMaterial
    UpdateDefaultLitSSR --> ModifyMaterial
```

**Example: DefaultLit Material Update** ([cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:826-858]()):
```cpp
renderer_.ModifyMaterial(geom_mi.mat_instance)
    .SetColor("baseColor", material.base_color, false)
    .SetParameter("pointSize", material.point_size)
    .SetParameter("baseRoughness", material.base_roughness)
    .SetParameter("baseMetallic", material.base_metallic)
    .SetParameter("reflectance", material.base_reflectance)
    .SetTexture("albedo", maps.albedo_map, TextureSamplerParameters::Pretty())
    .SetTexture("normalMap", maps.normal_map, TextureSamplerParameters::Pretty())
    .Finish();
```

**Sources:** [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:826-1006]()

## Rendering Flow

### Geometry Addition to Rendering

```mermaid
sequenceDiagram
    participant User
    participant Open3DScene
    participant FilamentScene
    participant BufferBuilder
    participant ResourceMgr
    participant RenderableManager
    
    User->>Open3DScene: AddGeometry(name, geom, mat)
    Open3DScene->>FilamentScene: AddGeometry(name, geom, mat, fast_name, threshold)
    
    Note over FilamentScene: Validate geometry not empty<br/>and not already added
    
    FilamentScene->>BufferBuilder: GetBuilder(geometry)
    activate BufferBuilder
    
    BufferBuilder->>BufferBuilder: SetDownsampleThreshold()
    BufferBuilder->>BufferBuilder: SetAdjustColorsForSRGBToneMapping()
    BufferBuilder->>BufferBuilder: ConstructBuffers()
    Note over BufferBuilder: Creates vertex/index buffers
    
    BufferBuilder->>BufferBuilder: ComputeAABB()
    BufferBuilder-->>FilamentScene: (vb_handle, ib_handle, ib_downsampled)
    deactivate BufferBuilder
    
    FilamentScene->>FilamentScene: CreateAndAddFilamentEntity()
    activate FilamentScene
    
    FilamentScene->>FilamentScene: AssignMaterialToFilamentGeometry()
    Note over FilamentScene: Maps shader string to MaterialHandle<br/>Creates MaterialInstance
    
    FilamentScene->>RenderableManager: Builder(1).boundingBox().geometry()
    FilamentScene->>RenderableManager: builder.build(engine, entity)
    FilamentScene->>FilamentScene: scene_->addEntity(entity)
    
    FilamentScene->>FilamentScene: Store in geometries_[name]
    Note over FilamentScene: RenderableGeometry struct:<br/>name, visible, shadows,<br/>material, entity, vb, ib
    
    deactivate FilamentScene
    
    FilamentScene-->>Open3DScene: true
    Open3DScene->>Open3DScene: Update bounds_
    Open3DScene->>Open3DScene: SetGeometryToLOD()
```

**Sources:** [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:307-529](), [cpp/open3d/visualization/rendering/Open3DScene.cpp:234-263]()

### Frame Rendering Pipeline

```mermaid
graph TB
    SceneWidget["SceneWidget::Draw()"]
    Open3DScene["Open3DScene"]
    FilamentScene["FilamentScene::Draw()"]
    
    subgraph "View Processing"
        ActiveViews["Iterate active views_"]
        ViewContainer["ViewContainer<br/>(view, is_active, render_count)"]
        FilamentView["FilamentView"]
    end
    
    subgraph "Filament Rendering"
        BeginFrame["renderer.beginFrame()"]
        Render["renderer.render(view)"]
        EndFrame["renderer.endFrame()"]
    end
    
    subgraph "Post-Processing"
        ColorGrading["Color Grading<br/>Tone Mapping"]
        AO["Ambient Occlusion<br/>(if enabled)"]
        AA["Anti-Aliasing<br/>MSAA or TAA"]
        Shadows["Shadow Mapping<br/>PCF or VSM"]
    end
    
    SceneWidget --> Open3DScene
    Open3DScene --> FilamentScene
    FilamentScene --> ActiveViews
    ActiveViews --> ViewContainer
    ViewContainer --> FilamentView
    
    FilamentView --> BeginFrame
    BeginFrame --> Render
    Render --> ColorGrading
    Render --> AO
    Render --> AA
    Render --> Shadows
    Shadows --> EndFrame
```

**View Rendering Configuration:**
- Each `FilamentView` wraps a `filament::View` with rendering settings
- Post-processing effects configured via `View::SetPostProcessing()`, `View::SetAmbientOcclusion()`, `View::SetAntiAliasing()`
- Shadow mapping type set via `View::SetShadowing()` with PCF or VSM algorithms
- Multiple views can render to same scene with different viewports and settings

**Sources:** [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:1733-1779](), [cpp/pybind/visualization/rendering/rendering.cpp:499-533]()

### Render-to-Buffer Operations

For offscreen rendering and image capture:

```mermaid
sequenceDiagram
    participant Client
    participant FilamentScene
    participant FilamentRenderer
    participant FilamentEngine
    participant Callback
    
    Client->>FilamentScene: RenderToImage(callback)
    FilamentScene->>FilamentRenderer: RenderToBuffer(view, scene, callback)
    
    Note over FilamentRenderer: Create temporary<br/>color/depth textures<br/>and RenderTarget
    
    FilamentRenderer->>FilamentEngine: beginFrame()
    FilamentRenderer->>FilamentEngine: render(view)
    FilamentRenderer->>FilamentEngine: endFrame()
    
    Note over FilamentRenderer: Read pixels from<br/>RenderTarget texture
    
    FilamentRenderer->>FilamentRenderer: ConvertToImage()
    FilamentRenderer->>Callback: callback(image)
    
    Note over FilamentRenderer: Cleanup temporary<br/>textures and RenderTarget
```

**Key Methods:**
- `RenderToImage()`: Captures RGBA color image
- `RenderToDepthImage()`: Captures depth buffer as float image (0.0=near, 1.0=far)
- Depth can be optionally transformed to view space (linear distance from camera)

**Sources:** [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:1679-1690](), [cpp/pybind/visualization/rendering/rendering.cpp:53-61]()

## Resource Lifecycle Management

### Resource Creation

```mermaid
graph TB
    Client["Client Code"]
    
    subgraph "Material Creation"
        LoadMat["LoadMaterialFromFile()<br/>Read .mat file"]
        MaterialBuilder["Material::Builder()<br/>.package(data, size)"]
        RegisterMat["RegisterResource()<br/>Store in materials_"]
        MatHandle["Return MaterialHandle"]
    end
    
    subgraph "Texture Creation"
        LoadImg["LoadTextureFromImage()"]
        CheckCache{"texture_cache_<br/>contains hash?"}
        TextureBuilder["Texture::Builder()<br/>.width().height().format()"]
        RegisterTex["RegisterResource()<br/>Store in textures_"]
        TexHandle["Return TextureHandle"]
    end
    
    subgraph "Buffer Creation"
        VBBuilder["VertexBuffer::Builder()<br/>.bufferCount().vertexCount()"]
        AddVB["AddVertexBuffer()<br/>Store in vertex_buffers_"]
        IBBuilder["IndexBuffer::Builder()<br/>.indexCount()"]
        CreateIB["CreateIndexBuffer()<br/>Store in index_buffers_"]
    end
    
    Client --> LoadMat
    LoadMat --> MaterialBuilder
    MaterialBuilder --> RegisterMat
    RegisterMat --> MatHandle
    
    Client --> LoadImg
    LoadImg --> CheckCache
    CheckCache -->|"Cache hit"| TexHandle
    CheckCache -->|"Cache miss"| TextureBuilder
    TextureBuilder --> RegisterTex
    RegisterTex --> TexHandle
    
    Client --> VBBuilder
    VBBuilder --> AddVB
    Client --> IBBuilder
    IBBuilder --> CreateIB
```

**Resource Container Pattern** ([cpp/open3d/visualization/rendering/filament/FilamentResourceManager.cpp:69-133]()):
```cpp
template <class ResourceType>
struct BoxedResource {
    std::shared_ptr<ResourceType> ptr;
    size_t use_count = 0;  // Reference counting for reuse
};

template <class ResourceType>
using ResourcesContainer = 
    std::unordered_map<REHandle_abstract, BoxedResource<ResourceType>>;
```

**Sources:** [cpp/open3d/visualization/rendering/filament/FilamentResourceManager.cpp:386-509](), [cpp/open3d/visualization/rendering/filament/FilamentResourceManager.cpp:70-133]()

### Resource Access and Lifetime

Resources are accessed via `std::weak_ptr` to prevent dangling references:

```mermaid
graph LR
    Handle["ResourceHandle<br/>(e.g., TextureHandle)"]
    Container["ResourcesContainer<br/>BoxedResource<Texture>"]
    SharedPtr["std::shared_ptr<Texture>"]
    WeakPtr["std::weak_ptr<Texture>"]
    
    Client["Client Code"]
    Usage["Use resource:<br/>auto tex = weak.lock();<br/>if (tex) { ... }"]
    
    Handle -->|"lookup in"| Container
    Container -->|"contains"| SharedPtr
    Container -->|"returns"| WeakPtr
    
    Client -->|"GetTexture(handle)"| WeakPtr
    WeakPtr -->|"lock()"| Usage
```

**Usage Pattern:**
```cpp
auto texture_weak = resource_mgr_.GetTexture(texture_handle);
if (auto texture = texture_weak.lock()) {
    // Use texture - it's guaranteed to exist
    texture->setImage(engine_, 0, descriptor);
} else {
    // Resource was destroyed
    utility::LogWarning("Texture not found");
}
```

**Sources:** [cpp/open3d/visualization/rendering/filament/FilamentResourceManager.cpp:104-115]()

### Resource Destruction

```mermaid
sequenceDiagram
    participant Client
    participant ResourceMgr
    participant Container
    participant Dependencies
    participant Engine
    
    Client->>ResourceMgr: Destroy(handle)
    ResourceMgr->>Container: Find resource
    
    alt Resource exists
        ResourceMgr->>Container: Decrement use_count
        
        alt use_count == 0
            ResourceMgr->>Dependencies: Get dependent resources
            loop For each dependent
                ResourceMgr->>ResourceMgr: Destroy(dependent)
            end
            
            ResourceMgr->>Container: Erase from container
            Note over Container: shared_ptr destructor<br/>calls engine.destroy()
            Container->>Engine: destroy(resource)
        else use_count > 0
            Note over ResourceMgr: Resource still in use,<br/>keep alive
        end
    else Resource not found
        ResourceMgr->>Client: LogError("Nonexistent resource")
    end
```

**Dependency Management:**
Certain resources depend on others (e.g., IndirectLight depends on its texture). The `dependencies_` map ensures dependent resources are destroyed when the parent is destroyed.

**Automatic Cleanup:**
Resources use custom deleters in `std::shared_ptr` that call `engine.destroy()`:
```cpp
std::shared_ptr<ResourceType>(pointer, 
    [&engine](ResourceType* p) { engine.destroy(p); });
```

**Sources:** [cpp/open3d/visualization/rendering/filament/FilamentResourceManager.cpp:118-133](), [cpp/open3d/visualization/rendering/filament/FilamentResourceManager.cpp:608-659]()

### Buffer Reuse

Vertex buffers can be reused across multiple geometries (e.g., downsampled versions sharing the full vertex buffer):

```mermaid
graph TB
    FullGeometry["High Detail Geometry"]
    DownsampledGeometry["Fast LOD Geometry"]
    
    SharedVB["Shared VertexBuffer<br/>(all vertex data)"]
    FullIB["Full IndexBuffer<br/>(all indices)"]
    DownsampledIB["Downsampled IndexBuffer<br/>(subset of indices)"]
    
    FullGeometry --> SharedVB
    FullGeometry --> FullIB
    DownsampledGeometry --> SharedVB
    DownsampledGeometry --> DownsampledIB
    
    Note["ReuseVertexBuffer()<br/>increments use_count"]
    DownsampledGeometry -.-> Note
```

**Reuse Pattern** ([cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:524-526]()):
```cpp
if (reusing_vertex_buffer == BufferReuse::kYes) {
    resource_mgr_.ReuseVertexBuffer(vb);
}
```

**Sources:** [cpp/open3d/visualization/rendering/filament/FilamentScene.cpp:471-529](), [cpp/open3d/visualization/rendering/filament/FilamentResourceManager.cpp:702-712]()

---

# Page: Input/Output

# Input/Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/open3d/io/PointCloudIO.cpp](cpp/open3d/io/PointCloudIO.cpp)
- [cpp/open3d/io/PointCloudIO.h](cpp/open3d/io/PointCloudIO.h)
- [cpp/open3d/io/file_format/FilePTS.cpp](cpp/open3d/io/file_format/FilePTS.cpp)
- [cpp/open3d/io/file_format/FileXYZ.cpp](cpp/open3d/io/file_format/FileXYZ.cpp)
- [cpp/open3d/t/geometry/TensorMap.cpp](cpp/open3d/t/geometry/TensorMap.cpp)
- [cpp/open3d/t/geometry/TensorMap.h](cpp/open3d/t/geometry/TensorMap.h)
- [cpp/open3d/t/io/CMakeLists.txt](cpp/open3d/t/io/CMakeLists.txt)
- [cpp/open3d/t/io/PointCloudIO.cpp](cpp/open3d/t/io/PointCloudIO.cpp)
- [cpp/open3d/t/io/PointCloudIO.h](cpp/open3d/t/io/PointCloudIO.h)
- [cpp/open3d/t/io/file_format/FilePLY.cpp](cpp/open3d/t/io/file_format/FilePLY.cpp)
- [cpp/open3d/t/io/file_format/FilePTS.cpp](cpp/open3d/t/io/file_format/FilePTS.cpp)
- [cpp/open3d/t/io/file_format/FileSPLAT.cpp](cpp/open3d/t/io/file_format/FileSPLAT.cpp)
- [cpp/open3d/t/io/file_format/FileTXT.cpp](cpp/open3d/t/io/file_format/FileTXT.cpp)
- [cpp/pybind/t/geometry/tensormap.cpp](cpp/pybind/t/geometry/tensormap.cpp)
- [cpp/pybind/t/io/io.cpp](cpp/pybind/t/io/io.cpp)
- [cpp/pybind/t/io/io.h](cpp/pybind/t/io/io.h)
- [cpp/pybind/t/t.cpp](cpp/pybind/t/t.cpp)
- [cpp/tests/io/PointCloudIO.cpp](cpp/tests/io/PointCloudIO.cpp)
- [cpp/tests/io/file_format/FileXYZ.cpp](cpp/tests/io/file_format/FileXYZ.cpp)
- [cpp/tests/t/io/PointCloudIO.cpp](cpp/tests/t/io/PointCloudIO.cpp)
- [python/test/core/test_sycl_utils.py](python/test/core/test_sycl_utils.py)
- [python/test/io/test_io.py](python/test/io/test_io.py)
- [python/test/t/geometry/test_tensormap.py](python/test/t/geometry/test_tensormap.py)

</details>



## Purpose and Scope

The Input/Output (I/O) system in Open3D provides functionality for reading and writing 3D data formats. This page documents the tensor-based I/O capabilities in the `t::io` namespace, which works with Open3D's tensor-based geometry data structures (`t::geometry::PointCloud`, `t::geometry::TriangleMesh`). The I/O system supports various file formats for point clouds, triangle meshes, and images.

This documentation focuses on the tensor-based I/O functionality implemented in [cpp/open3d/t/io/]() directory. Open3D also maintains a legacy I/O system in the `io` namespace for non-tensor-based geometries (see [cpp/open3d/io/]()).

Sources: [cpp/open3d/t/io/PointCloudIO.h:19-95](), [cpp/open3d/t/io/PointCloudIO.cpp:1-207]()

## Architecture Overview

The I/O system uses a modular architecture that separates high-level API functions from format-specific implementations. This design enables easy extension for new file formats while maintaining a consistent interface.

### I/O System Organization

**Diagram: I/O System Components and Data Flow**

```mermaid
graph TD
    UserCode["User Code"] --> ReadPointCloud["t::io::ReadPointCloud()"]
    UserCode --> WritePointCloud["t::io::WritePointCloud()"]
    
    ReadPointCloud --> FormatDetection["Format Detection\nutility::filesystem::GetFileExtensionInLowerCase()"]
    WritePointCloud --> FormatDetection
    
    FormatDetection --> DispatchMap["Dispatch Maps"]
    
    DispatchMap --> ReadMap["file_extension_to_pointcloud_read_function"]
    DispatchMap --> WriteMap["file_extension_to_pointcloud_write_function"]
    
    ReadMap --> ReadHandlers["Format Read Handlers"]
    WriteMap --> WriteHandlers["Format Write Handlers"]
    
    ReadHandlers --> ReadPLY["ReadPointCloudFromPLY()"]
    ReadHandlers --> ReadPCD["ReadPointCloudFromPCD()"]
    ReadHandlers --> ReadTXT["ReadPointCloudFromTXT()"]
    ReadHandlers --> ReadPTS["ReadPointCloudFromPTS()"]
    ReadHandlers --> ReadSPLAT["ReadPointCloudFromSPLAT()"]
    ReadHandlers --> ReadNPZ["ReadPointCloudFromNPZ()"]
    
    WriteHandlers --> WritePLY["WritePointCloudToPLY()"]
    WriteHandlers --> WritePCD["WritePointCloudToPCD()"]
    WriteHandlers --> WriteTXT["WritePointCloudToTXT()"]
    WriteHandlers --> WritePTS["WritePointCloudToPTS()"]
    WriteHandlers --> WriteSPLAT["WritePointCloudToSPLAT()"]
    WriteHandlers --> WriteNPZ["WritePointCloudToNPZ()"]
    
    ReadPLY --> PointCloud["t::geometry::PointCloud"]
    ReadPCD --> PointCloud
    ReadTXT --> PointCloud
    ReadPTS --> PointCloud
    ReadSPLAT --> PointCloud
    ReadNPZ --> PointCloud
    
    PointCloud --> TensorMap["point_attr_\n(TensorMap)"]
    
    PointCloud --> WritePLY
    PointCloud --> WritePCD
    PointCloud --> WriteTXT
    PointCloud --> WritePTS
    PointCloud --> WriteSPLAT
    PointCloud --> WriteNPZ
```

The high-level API functions `ReadPointCloud()` and `WritePointCloud()` in [cpp/open3d/t/io/PointCloudIO.cpp]() detect the file format based on the file extension and delegate to the appropriate format-specific handler. Each handler is implemented in the [cpp/open3d/t/io/file_format/]() directory.

Sources: [cpp/open3d/t/io/PointCloudIO.cpp:24-58](), [cpp/open3d/t/io/PointCloudIO.cpp:70-108](), [cpp/open3d/t/io/PointCloudIO.cpp:133-153](), [cpp/open3d/t/io/CMakeLists.txt:1-39]()

## Format Registration System

Open3D uses static dispatch maps to route file operations to format-specific handlers. These maps are defined in [cpp/open3d/t/io/PointCloudIO.cpp:24-58]() as `file_extension_to_pointcloud_read_function` and `file_extension_to_pointcloud_write_function`.

**Diagram: Format Registration and Dispatch**

```mermaid
graph TD
    FileExtension["File Extension\ne.g., '.ply', '.pcd'"] --> Lookup["Map Lookup"]
    
    Lookup --> ReadMap["file_extension_to_pointcloud_read_function\n(unordered_map)"]
    Lookup --> WriteMap["file_extension_to_pointcloud_write_function\n(unordered_map)"]
    
    ReadMap --> PLYKey["'ply' -> ReadPointCloudFromPLY"]
    ReadMap --> PCDKey["'pcd' -> ReadPointCloudFromPCD"]
    ReadMap --> XYZKey["'xyz' -> ReadPointCloudFromTXT"]
    ReadMap --> XYZNKey["'xyzn' -> ReadPointCloudFromTXT"]
    ReadMap --> XYZRGBKey["'xyzrgb' -> ReadPointCloudFromTXT"]
    ReadMap --> XYZIKey["'xyzi' -> ReadPointCloudFromTXT"]
    ReadMap --> XYZDKey["'xyzd' -> ReadPointCloudFromTXT"]
    ReadMap --> PTSKey["'pts' -> ReadPointCloudFromPTS"]
    ReadMap --> SPLATKey["'splat' -> ReadPointCloudFromSPLAT"]
    ReadMap --> NPZKey["'npz' -> ReadPointCloudFromNPZ"]
    
    PLYKey --> PLYHandler["FilePLY.cpp"]
    PCDKey --> PCDHandler["FilePCD.cpp"]
    XYZKey --> TXTHandler["FileTXT.cpp"]
    PTSKey --> PTSHandler["FilePTS.cpp"]
    SPLATKey --> SPLATHandler["FileSPLAT.cpp"]
    NPZKey --> NPZHandler["NumpyIO.cpp"]
```

Each format handler is implemented as a separate source file in [cpp/open3d/t/io/file_format/]() and linked via function pointers stored in the dispatch maps.

Sources: [cpp/open3d/t/io/PointCloudIO.cpp:24-58](), [cpp/open3d/t/io/CMakeLists.txt:11-20]()

## Supported File Formats

Open3D's I/O system supports various file formats for point cloud data:

| Format | Extensions | Description | Supported Features |
|--------|------------|-------------|-------------------|
| PLY    | .ply       | Polygon File Format | ASCII/Binary, Points, Normals, Colors, Custom Attributes, 3D Gaussian Splats |
| PCD    | .pcd       | Point Cloud Data | ASCII/Binary/Compressed, Points, Normals, Colors, Custom Attributes |
| TXT    | .xyz, .xyzn, .xyzrgb, .xyzi, .xyzd | Text-based formats | Format-specific attributes defined by extension |
| PTS    | .pts       | Points format | ASCII, Points, Colors, Intensities |
| SPLAT  | .splat     | Gaussian Splats | Binary, 3D Gaussian Splats attributes |
| NPZ    | .npz       | NumPy Compressed | Any tensor attributes |

Sources: [cpp/open3d/t/io/file_format/FilePLY.cpp](). [cpp/open3d/t/io/file_format/FilePTS.cpp](). [cpp/open3d/t/io/file_format/FileTXT.cpp](). [cpp/open3d/t/io/file_format/FileSPLAT.cpp]()

### Format-Specific Features

#### PLY Format
The PLY format handler in [cpp/open3d/t/io/file_format/FilePLY.cpp]() uses the rply library to support both ASCII and binary PLY files. It includes specialized support for 3D Gaussian Splat attributes.

**Diagram: PLY File Structure**

```mermaid
graph TD
    PLYFile["PLY File"] --> Header["Header Section"]
    PLYFile --> Data["Data Section"]
    
    Header --> Format["format ascii/binary_little_endian 1.0"]
    Header --> Elements["element vertex N"]
    Header --> Properties["property declarations"]
    
    Properties --> StandardProps["Standard Properties"]
    Properties --> CustomProps["Custom Properties"]
    
    StandardProps --> XYZ["property float x\nproperty float y\nproperty float z"]
    StandardProps --> NormalsProps["property float nx\nproperty float ny\nproperty float nz"]
    StandardProps --> ColorsProps["property uchar red\nproperty uchar green\nproperty uchar blue"]
    
    CustomProps --> GaussianProps["3DGS Properties"]
    GaussianProps --> ScaleProps["property float scale_0\nproperty float scale_1\nproperty float scale_2"]
    GaussianProps --> RotProps["property float rot_0..rot_3"]
    GaussianProps --> OpacityProps["property float opacity"]
    GaussianProps --> SHProps["property float f_dc_0..f_dc_2\nproperty float f_rest_0..f_rest_N"]
    
    Data --> VertexData["Vertex Data\n(N vertices)"]
```

Property mapping is handled by `GetNameStrideOffsetForAttribute()` [cpp/open3d/t/io/file_format/FilePLY.cpp:133-172]() which maps PLY property names to point cloud attribute names and tensor indices.

Sources: [cpp/open3d/t/io/file_format/FilePLY.cpp:176-319](), [cpp/open3d/t/io/file_format/FilePLY.cpp:354-514]()

#### PTS Format
The PTS format handler in [cpp/open3d/t/io/file_format/FilePTS.cpp]() is an ASCII format that starts with a point count followed by point data. Each line contains space-separated values.

**Diagram: PTS File Format Variants**

```mermaid
graph TD
    PTSFile["PTS File"] --> FirstLine["First Line: Point Count N"]
    FirstLine --> DataLines["Subsequent Lines: Point Data"]
    
    DataLines --> Format3["3 fields: X Y Z"]
    DataLines --> Format4["4 fields: X Y Z I"]
    DataLines --> Format6["6 fields: X Y Z R G B"]
    DataLines --> Format7["7 fields: X Y Z I R G B"]
    
    Format3 --> Positions["TensorMap['positions']"]
    Format4 --> Positions
    Format4 --> Intensities["TensorMap['intensities']"]
    Format6 --> Positions
    Format6 --> Colors["TensorMap['colors']"]
    Format7 --> Positions
    Format7 --> Intensities
    Format7 --> Colors
```

The number of fields is detected from the first data line [cpp/open3d/t/io/file_format/FilePTS.cpp:67-114](), and attributes are created accordingly.

Sources: [cpp/open3d/t/io/file_format/FilePTS.cpp:22-175](), [cpp/open3d/t/io/file_format/FilePTS.cpp:190-332]()

#### SPLAT Format
The SPLAT format is a binary format for 3D Gaussian Splats, with each Gaussian encoded in exactly 32 bytes. The format is defined by constant `SPLAT_GAUSSIAN_BYTE_SIZE` [cpp/open3d/t/io/file_format/FileSPLAT.cpp:31]().

**Diagram: SPLAT Binary Layout (32 bytes per Gaussian)**

```mermaid
graph LR
    Byte0["Bytes 0-11\nPosition\n(3 x float)"] --> Byte12["Bytes 12-23\nScale\n(3 x float)"]
    Byte12 --> Byte24["Bytes 24-27\nRGBA Color\n(4 x uint8)"]
    Byte24 --> Byte28["Bytes 28-31\nRotation Quat\n(4 x uint8)"]
```

The format uses quantization for colors and rotations to reduce file size. Reading converts from quantized values back to floating point [cpp/open3d/t/io/file_format/FileSPLAT.cpp:84-204](), while writing quantizes from floating point [cpp/open3d/t/io/file_format/FileSPLAT.cpp:206-315]().

Sources: [cpp/open3d/t/io/file_format/FileSPLAT.cpp:28-315]()

#### TXT Formats
The TXT format handler in [cpp/open3d/t/io/file_format/FileTXT.cpp]() supports multiple text-based formats distinguished by file extension:

| Extension | Fields | Attributes Created |
|-----------|--------|-------------------|
| `.xyz`    | X Y Z  | positions |
| `.xyzn`   | X Y Z Nx Ny Nz | positions, normals |
| `.xyzrgb` | X Y Z R G B | positions, colors |
| `.xyzi`   | X Y Z I | positions, intensities |
| `.xyzd`   | X Y Z D | positions, dopplers |

The format is determined from the file extension [cpp/open3d/t/io/file_format/FileTXT.cpp:47-61](), and data is read into a buffer tensor before being sliced into individual attributes [cpp/open3d/t/io/file_format/FileTXT.cpp:100-120]().

Sources: [cpp/open3d/t/io/file_format/FileTXT.cpp:26-128](), [cpp/open3d/t/io/file_format/FileTXT.cpp:130-278]()

## TensorMap Integration

Point cloud data in Open3D is stored in a `TensorMap` (see [cpp/open3d/t/geometry/TensorMap.h:31-214]()), which is an `std::unordered_map<std::string, core::Tensor>` with a primary key. Each attribute of a point cloud (positions, normals, colors, etc.) is stored as a named tensor in this map.

**Diagram: Point Cloud Data Structure**

```mermaid
graph TD
    PointCloud["t::geometry::PointCloud"] --> GetPointAttr["GetPointAttr()"]
    GetPointAttr --> TensorMap["point_attr_\n(TensorMap)"]
    
    TensorMap --> PrimaryKey["primary_key_ = 'positions'"]
    TensorMap --> Attributes["Attribute Tensors"]
    
    Attributes --> Positions["'positions': Tensor(N, 3, Float32)"]
    Attributes --> Normals["'normals': Tensor(N, 3, Float32)"]
    Attributes --> Colors["'colors': Tensor(N, 3, UInt8/Float32)"]
    Attributes --> Intensities["'intensities': Tensor(N, 1, Float32)"]
    Attributes --> Custom["Custom Attributes\nTensor(N, ...)"]
    
    PointCloud --> Methods["Convenience Methods"]
    Methods --> GetPointPositions["GetPointPositions()"]
    Methods --> GetPointNormals["GetPointNormals()"]
    Methods --> GetPointColors["GetPointColors()"]
    Methods --> SetPointAttr["SetPointAttr(key, tensor)"]
```

**Diagram: I/O Operations and TensorMap**

```mermaid
graph LR
    File["File\n(.ply, .pcd, etc.)"] -->|"Read"| Parser["Format Parser\ne.g., ReadPointCloudFromPLY()"]
    Parser -->|"Create Tensors"| Tensors["core::Tensor objects"]
    Tensors -->|"Insert"| TensorMap["TensorMap\npoint_attr_"]
    TensorMap -->|"Wrap"| PointCloud["t::geometry::PointCloud"]
    
    PointCloud2["t::geometry::PointCloud"] -->|"Get Attributes"| TensorMap2["TensorMap\npoint_attr_"]
    TensorMap2 -->|"Access Tensors"| Writer["Format Writer\ne.g., WritePointCloudToPLY()"]
    Writer -->|"Serialize"| File2["File\n(.ply, .pcd, etc.)"]
```

The TensorMap design provides:
- **Unified storage**: All attributes stored in a single container
- **Arbitrary attributes**: Support for custom attributes beyond positions/normals/colors
- **Type safety**: Each tensor has a specific dtype (Float32, UInt8, etc.)
- **Size synchronization**: `IsSizeSynchronized()` checks all tensors have the same length
- **Python-friendly**: Exposes dict-like interface via [cpp/pybind/t/geometry/tensormap.cpp]()

Sources: [cpp/open3d/t/geometry/TensorMap.h:20-214](), [cpp/open3d/t/geometry/TensorMap.cpp:22-180](), [cpp/pybind/t/geometry/tensormap.cpp:119-214]()

## Read/Write Process

### Reading Point Clouds

The `ReadPointCloud()` function in [cpp/open3d/t/io/PointCloudIO.cpp:70-108]() orchestrates the reading process.

**Diagram: Point Cloud Read Flow**

```mermaid
graph TD
    Start["t::io::ReadPointCloud(filename, pointcloud, params)"] --> CheckFormat["params.format == 'auto' ?"]
    CheckFormat -->|"Yes"| ExtractExt["format = GetFileExtensionInLowerCase(filename)"]
    CheckFormat -->|"No"| UseFormat["format = params.format"]
    ExtractExt --> Lookup
    UseFormat --> Lookup
    
    Lookup["map_itr = file_extension_to_pointcloud_read_function.find(format)"] --> Found{"Handler\nfound?"}
    Found -->|"No"| Error["LogWarning\nReturn false"]
    Found -->|"Yes"| CallHandler["success = map_itr->second(filename, pointcloud, params)"]
    
    CallHandler --> HandlerExec["Format-Specific Handler Executes"]
    HandlerExec --> OpenFile["Open file\ne.g., ply_open() for PLY"]
    OpenFile --> ParseHeader["Parse header/metadata\ne.g., ply_read_header()"]
    ParseHeader --> AllocTensors["Allocate Tensors\ne.g., Tensor::Empty({N, 3}, dtype)"]
    AllocTensors --> ReadData["Read data into tensors\ne.g., ply_read() with callbacks"]
    ReadData --> SetAttrs["pointcloud.SetPointAttr(name, tensor)"]
    SetAttrs --> Progress["Update progress\nparams.update_progress()"]
    Progress --> ReturnSuccess["Return true"]
    
    ReturnSuccess --> LogDebug["LogDebug attributes"]
    Error --> End["End"]
    LogDebug --> End
```

Key steps:
1. **Format detection**: Use `utility::filesystem::GetFileExtensionInLowerCase()` if format is "auto"
2. **Handler lookup**: Find handler in `file_extension_to_pointcloud_read_function` map
3. **Handler execution**: Format-specific handler opens file, parses header, allocates tensors, reads data
4. **Attribute population**: Tensors are inserted into point cloud's `TensorMap` via `SetPointAttr()`

Sources: [cpp/open3d/t/io/PointCloudIO.cpp:70-108]()

### Writing Point Clouds

The `WritePointCloud()` function in [cpp/open3d/t/io/PointCloudIO.cpp:133-153]() handles the writing process.

**Diagram: Point Cloud Write Flow**

```mermaid
graph TD
    Start["t::io::WritePointCloud(filename, pointcloud, params)"] --> ExtractExt["format = GetFileExtensionInLowerCase(filename)"]
    ExtractExt --> Lookup["map_itr = file_extension_to_pointcloud_write_function.find(format)"]
    
    Lookup --> Found{"Handler\nfound?"}
    Found -->|"No"| FallbackLegacy["Try legacy io::WritePointCloud()\nwith pointcloud.ToLegacy()"]
    Found -->|"Yes"| EnsureCPU["pointcloud_cpu = pointcloud.To(Device('CPU:0'))"]
    
    EnsureCPU --> CallHandler["success = map_itr->second(filename, pointcloud_cpu, params)"]
    CallHandler --> HandlerExec["Format-Specific Handler Executes"]
    
    HandlerExec --> Validate["Validate data\ne.g., check attributes exist"]
    Validate --> PrepareData["Prepare data for format\ne.g., contiguous tensors, dtype conversion"]
    PrepareData --> OpenFile["Open file for writing"]
    OpenFile --> WriteHeader["Write header/metadata\ne.g., ply_write_header()"]
    WriteHeader --> WriteData["Write data\ne.g., loop over points, ply_write()"]
    WriteData --> Progress["Update progress\nparams.update_progress()"]
    Progress --> CloseFile["Close file"]
    CloseFile --> ReturnSuccess["Return true"]
    
    FallbackLegacy --> End["End"]
    ReturnSuccess --> End
```

Key steps:
1. **Format detection**: Extract format from file extension
2. **Handler lookup**: Find handler in `file_extension_to_pointcloud_write_function` map
3. **CPU transfer**: Ensure point cloud is on CPU with `pointcloud.To(Device("CPU:0"))`
4. **Handler execution**: Format-specific handler validates, prepares, and writes data
5. **Fallback**: If tensor handler not found, try legacy I/O with `ToLegacy()` conversion

Sources: [cpp/open3d/t/io/PointCloudIO.cpp:133-153]()

## Read/Write Options

Both read and write operations support options to control the process:

### Read Options
- **format**: File format to use (auto-detected by default)
- **remove_nan_points**: Whether to remove points with NaN values (not implemented in tensor version)
- **remove_infinite_points**: Whether to remove points with infinite values (not implemented in tensor version)
- **print_progress**: Whether to display progress information

### Write Options
- **write_ascii**: Whether to write in ASCII format (if supported by the format)
- **compressed**: Whether to use compression (if supported by the format)
- **print_progress**: Whether to display progress information

| Format | ASCII Support | Compression Support | Notes |
|--------|--------------|---------------------|-------|
| PLY    | Yes          | No                  | Both ASCII and binary formats supported |
| PCD    | Yes          | Yes                 | Supports ASCII, binary, and binary compressed |
| TXT/XYZ| Yes (only)   | No                  | Always ASCII format |
| PTS    | Yes (only)   | No                  | Always ASCII format |
| SPLAT  | No           | No                  | Binary format only |
| NPZ    | No           | No                  | Binary format only |

Sources: [cpp/open3d/t/io/PointCloudIO.cpp:110-131](). [cpp/open3d/t/io/PointCloudIO.cpp:155-171]()

## Implementation Examples

### PLY Handler Implementation

The PLY handler uses the rply library to parse PLY files. It creates a mapping between PLY properties and point cloud attributes:

```mermaid
graph TD
    PLYProperty["PLY Properties\n(x, y, z, nx, ny, nz, etc.)"] --> Mapping["Property Mapping\nGetNameStrideOffsetForAttribute()"]
    Mapping --> PCAttribute["Point Cloud Attributes\n(positions, normals, colors, etc.)"]
    
    ReadCB["Read Callbacks\nReadAttributeCallback<T>"] --> AttributeState["Attribute State\n(name, offset, stride, etc.)"]
    AttributeState --> TensorPtr["Tensor Data Pointer\nGetDataPtr<T>()"]
    
    PLYRead["ReadPointCloudFromPLY()"] --> OpenPLY["ply_open()"]
    OpenPLY --> ReadHeader["ply_read_header()"]
    ReadHeader --> FindVertex["Find vertex element"]
    FindVertex --> SetupCallbacks["Setup read callbacks\nfor each property"]
    SetupCallbacks --> ReadData["ply_read()"]
    ReadData --> PopulateTensors["Populate tensors via callbacks"]
```

Sources: [cpp/open3d/t/io/file_format/FilePLY.cpp:132-319]()

### SPLAT Handler Implementation

The SPLAT handler reads and writes binary Gaussian Splat data:

```mermaid
graph TD
    ReadSPLAT["ReadPointCloudFromSPLAT()"] --> OpenFile["Open Binary File"]
    OpenFile --> CheckSize["Check file size\n(multiple of 32 bytes)"]
    CheckSize --> AllocateTensors["Allocate Tensors\n(positions, scale, rot, etc.)"]
    AllocateTensors --> ReadLoop["Read Data Loop\n(32 bytes per splat)"]
    ReadLoop --> ParsePosition["Parse Position\n(12 bytes)"]
    ParsePosition --> ParseScale["Parse Scale\n(12 bytes)"]
    ParseScale --> ParseColor["Parse RGBA Color\n(4 bytes)"]
    ParseColor --> ParseRotation["Parse Rotation\n(4 bytes)"]
    
    WriteSPLAT["WritePointCloudToSPLAT()"] --> ValidateData["Validate Gaussian Splat Data"]
    ValidateData --> PrepareData["Prepare Data\n(convert to float32, make contiguous)"]
    PrepareData --> SortSplats["Sort Splats by Importance\nSortedSplatIndices()"]
    SortSplats --> WriteLoop["Write Data Loop"]
    WriteLoop --> WritePosition["Write Position\n(12 bytes)"]
    WritePosition --> WriteScale["Write Scale\n(12 bytes)"]
    WriteScale --> ComputeColor["Compute RGBA Color\nfrom f_dc and opacity"]
    ComputeColor --> WriteColor["Write Color\n(4 bytes)"]
    WriteColor --> NormalizeRotation["Normalize Rotation Quaternion"]
    NormalizeRotation --> QuantizeRotation["Quantize Rotation\nto 8-bit values"]
    QuantizeRotation --> WriteRotation["Write Rotation\n(4 bytes)"]
```

Sources: [cpp/open3d/t/io/file_format/FileSPLAT.cpp:84-204](). [cpp/open3d/t/io/file_format/FileSPLAT.cpp:206-315]()

## Usage Examples

### Reading Point Clouds

```python
import open3d as o3d

# Read a point cloud from a PLY file
pointcloud = o3d.t.io.ReadPointCloud("example.ply")

# Access point attributes
positions = pointcloud.GetPointPositions()
if pointcloud.HasPointColors():
    colors = pointcloud.GetPointColors()
if pointcloud.HasPointNormals():
    normals = pointcloud.GetPointNormals()

# Access custom attributes
if pointcloud.HasPointAttr("intensities"):
    intensities = pointcloud.GetPointAttr("intensities")
```

### Writing Point Clouds

```python
import open3d as o3d
import numpy as np

# Create a point cloud
pointcloud = o3d.t.geometry.PointCloud()
pointcloud.SetPointPositions(o3d.core.Tensor(np.random.rand(100, 3).astype(np.float32)))
pointcloud.SetPointColors(o3d.core.Tensor(np.random.rand(100, 3).astype(np.float32)))

# Write to different formats
o3d.t.io.WritePointCloud("output.ply", pointcloud, write_ascii=True)
o3d.t.io.WritePointCloud("output.pcd", pointcloud, compressed=True)
o3d.t.io.WritePointCloud("output.xyz", pointcloud)
```

### Working with 3D Gaussian Splats

```python
import open3d as o3d

# Read a 3D Gaussian Splat
splat = o3d.t.io.ReadPointCloud("example.splat")

# Check if it's a Gaussian splat
if splat.IsGaussianSplat():
    # Access splat-specific attributes
    positions = splat.GetPointPositions()
    scale = splat.GetPointAttr("scale")
    rotation = splat.GetPointAttr("rot")
    opacity = splat.GetPointAttr("opacity")
    
    # Convert between formats while preserving splat attributes
    o3d.t.io.WritePointCloud("converted.ply", splat)
```

Sources: [cpp/tests/t/io/PointCloudIO.cpp:83-136](), [cpp/tests/t/io/PointCloudIO.cpp:376-397](), [cpp/tests/t/io/PointCloudIO.cpp:582-612]()

---

# Page: File Format Support

# File Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/open3d/io/PointCloudIO.cpp](cpp/open3d/io/PointCloudIO.cpp)
- [cpp/open3d/io/PointCloudIO.h](cpp/open3d/io/PointCloudIO.h)
- [cpp/open3d/io/file_format/FilePTS.cpp](cpp/open3d/io/file_format/FilePTS.cpp)
- [cpp/open3d/io/file_format/FileXYZ.cpp](cpp/open3d/io/file_format/FileXYZ.cpp)
- [cpp/open3d/t/geometry/TensorMap.cpp](cpp/open3d/t/geometry/TensorMap.cpp)
- [cpp/open3d/t/geometry/TensorMap.h](cpp/open3d/t/geometry/TensorMap.h)
- [cpp/open3d/t/io/CMakeLists.txt](cpp/open3d/t/io/CMakeLists.txt)
- [cpp/open3d/t/io/PointCloudIO.cpp](cpp/open3d/t/io/PointCloudIO.cpp)
- [cpp/open3d/t/io/PointCloudIO.h](cpp/open3d/t/io/PointCloudIO.h)
- [cpp/open3d/t/io/file_format/FilePLY.cpp](cpp/open3d/t/io/file_format/FilePLY.cpp)
- [cpp/open3d/t/io/file_format/FilePTS.cpp](cpp/open3d/t/io/file_format/FilePTS.cpp)
- [cpp/open3d/t/io/file_format/FileSPLAT.cpp](cpp/open3d/t/io/file_format/FileSPLAT.cpp)
- [cpp/open3d/t/io/file_format/FileTXT.cpp](cpp/open3d/t/io/file_format/FileTXT.cpp)
- [cpp/pybind/t/geometry/tensormap.cpp](cpp/pybind/t/geometry/tensormap.cpp)
- [cpp/pybind/t/io/io.cpp](cpp/pybind/t/io/io.cpp)
- [cpp/pybind/t/io/io.h](cpp/pybind/t/io/io.h)
- [cpp/pybind/t/t.cpp](cpp/pybind/t/t.cpp)
- [cpp/tests/io/PointCloudIO.cpp](cpp/tests/io/PointCloudIO.cpp)
- [cpp/tests/io/file_format/FileXYZ.cpp](cpp/tests/io/file_format/FileXYZ.cpp)
- [cpp/tests/t/io/PointCloudIO.cpp](cpp/tests/t/io/PointCloudIO.cpp)
- [python/test/core/test_sycl_utils.py](python/test/core/test_sycl_utils.py)
- [python/test/io/test_io.py](python/test/io/test_io.py)
- [python/test/t/geometry/test_tensormap.py](python/test/t/geometry/test_tensormap.py)

</details>



This document describes Open3D's file format support for reading and writing 3D geometry data, primarily point clouds. The library maintains two parallel I/O systems: a legacy system in the `io::` namespace for traditional `geometry::PointCloud` objects, and a modern tensor-based system in the `t::io::` namespace for `t::geometry::PointCloud` objects.

For information about real-time sensor data acquisition from RGBD cameras, see [Sensor Integration](#6.2). For details on the tensor-based geometry classes that use these I/O functions, see [Tensor-Based Geometry](#4.2).

## Architecture Overview

Open3D provides separate I/O implementations for legacy and tensor-based geometry representations:

### Dual I/O System

```mermaid
graph TB
    subgraph "User Code"
        USER_LEGACY["User calls<br/>io::ReadPointCloud()"]
        USER_TENSOR["User calls<br/>t::io::ReadPointCloud()"]
    end
    
    subgraph "Legacy I/O System"
        LEGACY_DISPATCH["io::PointCloudIO.cpp<br/>file_extension_to_pointcloud_read_function"]
        LEGACY_HANDLERS["Legacy Format Handlers<br/>FileXYZ.cpp, FilePLY.cpp, FilePCD.cpp, FilePTS.cpp"]
        LEGACY_PC["geometry::PointCloud<br/>std::vector based storage"]
    end
    
    subgraph "Tensor-Based I/O System"
        TENSOR_DISPATCH["t::io::PointCloudIO.cpp<br/>file_extension_to_pointcloud_read_function"]
        TENSOR_HANDLERS["Tensor Format Handlers<br/>FilePLY.cpp, FileSPLAT.cpp<br/>FilePTS.cpp, FileTXT.cpp<br/>FilePCD.cpp, NumpyIO.cpp"]
        TENSOR_PC["t::geometry::PointCloud<br/>core::Tensor based storage"]
    end
    
    USER_LEGACY --> LEGACY_DISPATCH
    USER_TENSOR --> TENSOR_DISPATCH
    
    LEGACY_DISPATCH --> LEGACY_HANDLERS
    TENSOR_DISPATCH --> TENSOR_HANDLERS
    
    LEGACY_HANDLERS --> LEGACY_PC
    TENSOR_HANDLERS --> TENSOR_PC
```

**Dual I/O System Architecture**: The legacy system uses `std::vector` for storage and is located in `cpp/open3d/io/`, while the tensor-based system uses `core::Tensor` and is located in `cpp/open3d/t/io/`. Both systems share similar file format dispatch logic but have independent implementations.

Sources: [cpp/open3d/io/PointCloudIO.cpp:1-239](), [cpp/open3d/t/io/PointCloudIO.cpp:1-208]()

### Format Dispatch Mechanism

Both I/O systems use hash maps to dispatch file extensions to appropriate reader/writer functions:

```mermaid
graph LR
    subgraph "Tensor-Based Dispatch"
        EXT_MAP["file_extension_to_pointcloud_read_function<br/>std::unordered_map"]
        NPZ["ReadPointCloudFromNPZ()"]
        TXT["ReadPointCloudFromTXT()"]
        PLY["ReadPointCloudFromPLY()"]
        SPLAT["ReadPointCloudFromSPLAT()"]
        PTS["ReadPointCloudFromPTS()"]
        PCD["ReadPointCloudFromPCD()"]
        
        EXT_MAP -->|"npz"| NPZ
        EXT_MAP -->|"xyz, xyzd, xyzi<br/>xyzn, xyzrgb"| TXT
        EXT_MAP -->|"ply"| PLY
        EXT_MAP -->|"splat"| SPLAT
        EXT_MAP -->|"pts"| PTS
        EXT_MAP -->|"pcd"| PCD
    end
```

**Format Dispatch Map**: The dispatch system maps file extensions to handler functions. The map is defined at [cpp/open3d/t/io/PointCloudIO.cpp:24-40]() for the tensor-based system and [cpp/open3d/io/PointCloudIO.cpp:21-33]() for the legacy system.

Sources: [cpp/open3d/t/io/PointCloudIO.cpp:24-58](), [cpp/open3d/io/PointCloudIO.cpp:21-67]()

## Supported File Formats

### Format Comparison Table

| Format | Extension | ASCII/Binary | Compressed | Attributes Supported | 3DGS Support | NPZ Alternative |
|--------|-----------|--------------|------------|---------------------|--------------|-----------------|
| **PLY** | `.ply` | Both | No | positions, normals, colors, custom | Yes | No |
| **PCD** | `.pcd` | Both | Binary only | positions, normals, colors, custom | No | No |
| **PTS** | `.pts` | ASCII | No | positions, colors, intensities | No | No |
| **XYZ** | `.xyz` | ASCII | No | positions only | No | No |
| **XYZI** | `.xyzi` | ASCII | No | positions, intensities | No | No |
| **XYZRGB** | `.xyzrgb` | ASCII | No | positions, colors | No | No |
| **XYZN** | `.xyzn` | ASCII | No | positions, normals | No | No |
| **XYZD** | `.xyzd` | ASCII | No | positions, dopplers | No | No |
| **SPLAT** | `.splat` | Binary | No | 3DGS attributes | Yes (primary) | No |
| **NPZ** | `.npz` | Binary | No | All TensorMap attributes | No | Yes (primary) |

### PLY Format

PLY (Polygon File Format) is the most versatile format, supporting both ASCII and binary encoding, as well as custom attributes including 3D Gaussian Splatting data.

**Standard Attribute Mapping:**
- PLY properties `x`, `y`, `z` → `positions` tensor (shape: [N, 3])
- PLY properties `nx`, `ny`, `nz` → `normals` tensor (shape: [N, 3])
- PLY properties `red`, `green`, `blue` → `colors` tensor (shape: [N, 3])

**3D Gaussian Splatting Attributes:**
- `f_dc_0`, `f_dc_1`, `f_dc_2` → `f_dc` tensor (shape: [N, 3]) - DC component of spherical harmonics
- `f_rest_0...f_rest_N` → `f_rest` tensor (shape: [N, K, 3]) - Higher-order SH components
- `scale_0`, `scale_1`, `scale_2` → `scale` tensor (shape: [N, 3]) - Gaussian scales
- `rot_0`, `rot_1`, `rot_2`, `rot_3` → `rot` tensor (shape: [N, 4]) - Rotation quaternions (wxyz)
- `opacity` → `opacity` tensor (shape: [N, 1])

```mermaid
graph TB
    subgraph "PLY Reading Pipeline"
        FILE["PLY File<br/>vertex element"]
        RPLY["rply library<br/>p_ply_element"]
        
        CALLBACKS["ReadAttributeCallback&lt;T&gt;()<br/>per property per point"]
        
        STATE["PLYReaderState<br/>id_to_attr_state_"]
        
        MAPPING["GetNameStrideOffsetForAttribute()<br/>Maps PLY names to Open3D names"]
        
        TENSORS["TensorMap<br/>pointcloud.GetPointAttr()"]
        
        FILE --> RPLY
        RPLY --> CALLBACKS
        CALLBACKS --> STATE
        STATE --> MAPPING
        MAPPING --> TENSORS
    end
    
    subgraph "Attribute Name Mapping Examples"
        X["x → positions[i, 0]"]
        NX["nx → normals[i, 0]"]
        F_DC["f_dc_0 → f_dc[i, 0]"]
        F_REST["f_rest_5 → f_rest[i, 5]"]
        SCALE["scale_1 → scale[i, 1]"]
        ROT["rot_2 → rot[i, 2]"]
    end
    
    MAPPING --> X
    MAPPING --> NX
    MAPPING --> F_DC
    MAPPING --> F_REST
    MAPPING --> SCALE
    MAPPING --> ROT
```

**PLY Reading Pipeline**: The PLY reader uses the rply library to parse files. Each property callback writes directly into tensor memory. The `GetNameStrideOffsetForAttribute()` function at [cpp/open3d/t/io/file_format/FilePLY.cpp:133-172]() maps PLY property names to Open3D tensor names and offsets.

Sources: [cpp/open3d/t/io/file_format/FilePLY.cpp:176-319](), [cpp/open3d/t/io/file_format/FilePLY.cpp:133-172]()

**Writing PLY Files:**

The writer validates that standard attributes have correct shapes and supports arbitrary custom attributes with shape `(num_points, channels, ...)`. Multi-channel attributes are flattened and written as separate properties (e.g., `custom_attr_0`, `custom_attr_1`).

Sources: [cpp/open3d/t/io/file_format/FilePLY.cpp:354-514]()

### SPLAT Format

SPLAT is a compact binary format specifically designed for 3D Gaussian Splatting, with exactly 32 bytes per Gaussian (56 in some variants):

**Binary Layout (32 bytes per Gaussian):**
```
Bytes 0-11:   Position (3 × float32)
Bytes 12-23:  Scale (3 × float32)
Bytes 24-27:  Color RGBA (4 × uint8) - encoded as DC SH component + opacity
Bytes 28-31:  Rotation quaternion (4 × uint8) - quantized
```

The SPLAT format uses quantization for storage efficiency:
- Colors are stored as uint8 but converted to/from float32 SH DC components using the formula: `f_dc[i] = ((color[i] / 255.0) - 0.5) / SH_C0` where `SH_C0 = 0.28209479177387814`
- Opacity is encoded via inverse sigmoid: `opacity = -log(1/(alpha/255) - 1)`
- Rotation quaternions are normalized and quantized to uint8: `quat_uint8 = (quat_normalized * 128 + 128)`

```mermaid
graph TB
    subgraph "SPLAT Write Process"
        VALIDATE["IsGaussianSplat()<br/>Validates required attributes"]
        CONVERT["Convert to Float32<br/>Make contiguous, move to CPU"]
        SORT["SortedSplatIndices()<br/>Sort by -exp(scale_sum)/(1+exp(-opacity))"]
        QUANTIZE["ComputeColor() + Quantize<br/>f_dc → uint8 RGBA<br/>rot → uint8 quaternion"]
        WRITE["Binary write<br/>32 bytes per Gaussian"]
        
        VALIDATE --> CONVERT
        CONVERT --> SORT
        SORT --> QUANTIZE
        QUANTIZE --> WRITE
    end
    
    subgraph "Required Attributes"
        POS["positions [N,3]"]
        SCALE["scale [N,3]"]
        F_DC["f_dc [N,3]"]
        OPACITY["opacity [N,1]"]
        ROT["rot [N,4]"]
    end
    
    POS --> VALIDATE
    SCALE --> VALIDATE
    F_DC --> VALIDATE
    OPACITY --> VALIDATE
    ROT --> VALIDATE
```

**SPLAT Write Pipeline**: Writing SPLAT files involves validation, sorting for optimal rendering, quantization, and binary serialization. The sorting function at [cpp/open3d/t/io/file_format/FileSPLAT.cpp:50-80]() orders Gaussians by importance for rendering efficiency.

Sources: [cpp/open3d/t/io/file_format/FileSPLAT.cpp:206-315](), [cpp/open3d/t/io/file_format/FileSPLAT.cpp:84-204]()

### PTS Format

PTS is a simple ASCII format that starts with a header line containing the number of points, followed by point data:

**Supported Variants:**
- `X Y Z` - positions only (3 fields)
- `X Y Z I` - positions + intensity (4 fields)
- `X Y Z R G B` - positions + colors (6 fields)
- `X Y Z I R G B` - positions + intensity + colors (7 fields)

The format auto-detects the variant by counting fields in the first data line. Colors are stored as integers (0-255) and converted to/from the internal float/uint8 representation.

Sources: [cpp/open3d/t/io/file_format/FilePTS.cpp:22-175](), [cpp/open3d/t/io/file_format/FilePTS.cpp:190-332]()

### TXT Formats (XYZ variants)

TXT formats are ASCII-only and determined by file extension:

| Extension | Fields | Attribute Mapping |
|-----------|--------|-------------------|
| `.xyz` | 3 | X Y Z → positions |
| `.xyzi` | 4 | X Y Z I → positions, intensities |
| `.xyzd` | 4 | X Y Z D → positions, dopplers |
| `.xyzn` | 6 | X Y Z Nx Ny Nz → positions, normals |
| `.xyzrgb` | 6 | X Y Z R G B → positions, colors |

The entire file is read into a buffer tensor `[num_points, num_attrs]` and then sliced to extract individual attributes:

```cpp
// Example from FileTXT.cpp
pointcloud.SetPointPositions(pcd_buffer.Slice(1, 0, 3, 1).Contiguous());
if (format_txt == "xyzi") {
    pointcloud.SetPointAttr("intensities", pcd_buffer.Slice(1, 3, 4, 1).Contiguous());
}
```

Sources: [cpp/open3d/t/io/file_format/FileTXT.cpp:26-128](), [cpp/open3d/t/io/file_format/FileTXT.cpp:130-278]()

### PCD Format

PCD (Point Cloud Data) is the native format of the PCL library, supporting:
- ASCII, binary, and binary compressed modes
- Multiple data types: uint8, uint16, uint32, int32, int64, float32, float64
- Custom attributes with flexible field definitions

The tensor-based implementation supports all these features and preserves data types during round-trip I/O.

Sources: [cpp/tests/t/io/PointCloudIO.cpp:457-579]()

### NPZ Format

NPZ (NumPy Archive) is a versatile format that stores all attributes in a `TensorMap` as separate arrays in a compressed zip archive. This is the most flexible format for preserving arbitrary tensor attributes:

```mermaid
graph LR
    subgraph "NPZ Write"
        TENSORMAP["t::geometry::PointCloud<br/>GetPointAttr() → TensorMap"]
        NPZ_WRITE["WriteNpz(filename, tensormap)<br/>Each key-value becomes an .npy file"]
        ZIP["NPZ Archive<br/>positions.npy<br/>colors.npy<br/>custom_attr.npy"]
        
        TENSORMAP --> NPZ_WRITE
        NPZ_WRITE --> ZIP
    end
    
    subgraph "NPZ Read"
        ZIP2["NPZ Archive"]
        NPZ_READ["ReadNpz(filename)<br/>Returns TensorMap"]
        PC["t::geometry::PointCloud(tensormap)"]
        
        ZIP2 --> NPZ_READ
        NPZ_READ --> PC
    end
```

**NPZ Format Pipeline**: NPZ preserves the complete `TensorMap` structure, making it ideal for storing point clouds with many custom attributes. Each tensor is stored as a separate `.npy` array within the archive.

Sources: [cpp/open3d/t/io/PointCloudIO.cpp:173-203](), [cpp/tests/t/io/PointCloudIO.cpp:375-397]()

## Read and Write Options

Both I/O systems accept option structs that control read/write behavior:

### ReadPointCloudOption

```cpp
struct ReadPointCloudOption {
    std::string format = "auto";              // File format, "auto" uses extension
    bool remove_nan_points = false;            // Remove NaN coordinates
    bool remove_infinite_points = false;       // Remove infinite coordinates
    bool print_progress = false;               // Console progress output
    std::function<bool(double)> update_progress; // Custom progress callback
};
```

**Format Detection:** When `format = "auto"`, the system extracts the file extension using `utility::filesystem::GetFileExtensionInLowerCase()` and looks it up in the dispatch map.

Sources: [cpp/open3d/io/PointCloudIO.h:34-68]()

### WritePointCloudOption

```cpp
struct WritePointCloudOption {
    std::string format = "auto";
    IsAscii write_ascii = IsAscii::Binary;    // ASCII vs binary (where supported)
    Compressed compressed = Compressed::Uncompressed; // Compression (PCD only)
    bool print_progress = false;
    std::function<bool(double)> update_progress;
};
```

**Format Capabilities:**
- **ASCII/Binary:** PLY and PCD support both; others are fixed
- **Compression:** Only PCD binary mode supports compression
- **NPZ:** Always binary, cannot be ASCII or manually compressed

Sources: [cpp/open3d/io/PointCloudIO.h:89-148]()

## 3D Gaussian Splatting Support

The tensor-based I/O system provides specialized support for 3D Gaussian Splatting (3DGS) data:

### Validation

Point clouds can be checked for valid 3DGS structure using `IsGaussianSplat()`, which verifies the presence and shapes of required attributes:
- `positions`: [N, 3]
- `scale`: [N, 3]
- `rot`: [N, 4] (quaternion in wxyz order)
- `f_dc`: [N, 3] (DC spherical harmonic component)
- `opacity`: [N, 1]
- Optional: `f_rest`: [N, K, 3] where K = (sh_order+1)² - 1

The spherical harmonic order can be queried with `GaussianSplatGetSHOrder()`.

Sources: [cpp/tests/t/io/PointCloudIO.cpp:256-271](), [cpp/tests/t/io/PointCloudIO.cpp:409-455]()

### PLY ↔ SPLAT Conversion

The I/O system supports bidirectional conversion between PLY and SPLAT formats:

```mermaid
graph LR
    PLY_READ["ReadPointCloudFromPLY()<br/>ASCII with f_dc, f_rest, etc."]
    PC["t::geometry::PointCloud<br/>IsGaussianSplat() = true"]
    SPLAT_WRITE["WritePointCloudToSPLAT()<br/>Binary, 32 bytes/Gaussian"]
    SPLAT_READ["ReadPointCloudFromSPLAT()<br/>Binary format"]
    
    PLY_READ --> PC
    PC --> SPLAT_WRITE
    SPLAT_READ --> PC
    
    NOTE["Note: f_rest is lost in<br/>PLY→SPLAT conversion<br/>(SPLAT stores only DC)"]
    PC --> NOTE
```

**Format Conversion Considerations**: Converting from PLY to SPLAT loses higher-order spherical harmonics (`f_rest`) since SPLAT only stores the DC component. There is also quantization error in colors, opacity, and rotation due to SPLAT's uint8 encoding.

Sources: [cpp/tests/t/io/PointCloudIO.cpp:582-613](), [cpp/tests/t/io/PointCloudIO.cpp:616-671]()

## API Usage Examples

### Reading Point Clouds

```cpp
// Tensor-based (recommended)
#include "open3d/t/io/PointCloudIO.h"

t::geometry::PointCloud pcd;
t::io::ReadPointCloud("data/sample.ply", pcd);

// With options
t::io::ReadPointCloudOption params;
params.print_progress = true;
t::io::ReadPointCloud("data/sample.pcd", pcd, params);

// Legacy API
#include "open3d/io/PointCloudIO.h"

geometry::PointCloud legacy_pcd;
io::ReadPointCloud("data/sample.ply", legacy_pcd);
```

### Writing Point Clouds

```cpp
// Tensor-based
t::geometry::PointCloud pcd;
// ... populate pcd ...

// Write as binary PLY
t::io::WritePointCloudOption params;
params.write_ascii = t::io::WritePointCloudOption::IsAscii::Binary;
t::io::WritePointCloud("output.ply", pcd, params);

// Write as SPLAT (for 3DGS)
if (pcd.IsGaussianSplat()) {
    t::io::WritePointCloud("output.splat", pcd);
}

// Write as NPZ (preserves all attributes)
t::io::WritePointCloud("output.npz", pcd);
```

Sources: [cpp/tests/t/io/PointCloudIO.cpp:90-136](), [cpp/open3d/t/io/PointCloudIO.h:22-91]()

## Format-Specific Considerations

### Data Type Handling

Different formats support different data types:

| Format | Supported Types | Color Handling |
|--------|----------------|----------------|
| PLY | UInt8, UInt16, Int32, Float32, Float64 | Preserves original type |
| PCD | UInt8, UInt16, UInt32, Int32, Int64, Float32, Float64 | Converts to UInt8 on write |
| PTS | Float32 positions, UInt8 colors | Colors converted from float |
| SPLAT | Float32 (positions, scale), quantized colors/rot | Heavy quantization |
| NPZ | All core::Dtype types | Preserves original type |

**Color Conversion:** Most formats store colors as uint8 (0-255), but Open3D internally uses various types. The conversion function `ConvertColorTensorToUint8()` at [cpp/open3d/t/io/file_format/FilePTS.cpp:177-188]() handles float, boolean, and integer color tensors.

Sources: [cpp/open3d/t/io/file_format/FilePLY.cpp:322-340](), [cpp/open3d/t/io/file_format/FilePTS.cpp:177-188]()

### Device Support

The tensor-based I/O system works with tensors on any device (CPU, CUDA, SYCL), but file operations always occur on the CPU. The system automatically transfers data as needed:

```cpp
// Writing from GPU tensor
core::Tensor points = core::Tensor::Ones({10, 3}, core::Float32, core::Device("CUDA:0"));
t::geometry::PointCloud pcd(points);
t::io::WritePointCloud("test.ply", pcd); // Automatically moves to CPU for writing
```

Sources: [cpp/tests/t/io/PointCloudIO.cpp:399-406](), [cpp/open3d/t/io/PointCloudIO.cpp:133-171]()

### Empty Point Cloud Handling

All format handlers support reading and writing empty point clouds:

```cpp
t::geometry::PointCloud empty_pcd;
assert(empty_pcd.IsEmpty());
t::io::WritePointCloud("empty.pts", empty_pcd); // Writes "0" header
t::io::ReadPointCloud("empty.pts", empty_pcd);  // Returns empty point cloud
```

Sources: [cpp/tests/t/io/PointCloudIO.cpp:274-283]()

## Implementation Details

### CMake Build Organization

File format handlers are organized in `cpp/open3d/t/io/CMakeLists.txt`:

```cmake
target_sources(tio PRIVATE
    file_format/FileASSIMP.cpp
    file_format/FileJPG.cpp
    file_format/FilePCD.cpp
    file_format/FilePLY.cpp
    file_format/FileSPLAT.cpp
    file_format/FilePNG.cpp
    file_format/FilePTS.cpp
    file_format/FileTXT.cpp
)
```

Each format handler is in a separate `.cpp` file implementing the `ReadPointCloudFrom*` and `WritePointCloudTo*` functions.

Sources: [cpp/open3d/t/io/CMakeLists.txt:11-20]()

### Dispatch Map Population

The dispatch maps are populated at compile time as static const variables:

```cpp
static const std::unordered_map<
    std::string,
    std::function<bool(const std::string &,
                       geometry::PointCloud &,
                       const ReadPointCloudOption &)>>
file_extension_to_pointcloud_read_function{
    {"npz", ReadPointCloudFromNPZ},
    {"xyz", ReadPointCloudFromTXT},
    {"xyzd", ReadPointCloudFromTXT},
    // ... etc
};
```

The read/write entry points then perform a lookup and invoke the appropriate handler.

Sources: [cpp/open3d/t/io/PointCloudIO.cpp:24-58](), [cpp/open3d/t/io/PointCloudIO.cpp:70-108]()

---

# Page: Sensor Integration

# Sensor Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/open3d/core/TensorKey.cpp](cpp/open3d/core/TensorKey.cpp)
- [cpp/open3d/core/TensorKey.h](cpp/open3d/core/TensorKey.h)
- [cpp/open3d/io/PointCloudIO.cpp](cpp/open3d/io/PointCloudIO.cpp)
- [cpp/open3d/io/PointCloudIO.h](cpp/open3d/io/PointCloudIO.h)
- [cpp/open3d/io/file_format/FilePTS.cpp](cpp/open3d/io/file_format/FilePTS.cpp)
- [cpp/open3d/io/file_format/FileXYZ.cpp](cpp/open3d/io/file_format/FileXYZ.cpp)
- [cpp/open3d/t/geometry/TensorMap.cpp](cpp/open3d/t/geometry/TensorMap.cpp)
- [cpp/open3d/t/geometry/TensorMap.h](cpp/open3d/t/geometry/TensorMap.h)
- [cpp/open3d/t/io/CMakeLists.txt](cpp/open3d/t/io/CMakeLists.txt)
- [cpp/open3d/t/io/PointCloudIO.cpp](cpp/open3d/t/io/PointCloudIO.cpp)
- [cpp/open3d/t/io/PointCloudIO.h](cpp/open3d/t/io/PointCloudIO.h)
- [cpp/open3d/t/io/file_format/FilePLY.cpp](cpp/open3d/t/io/file_format/FilePLY.cpp)
- [cpp/open3d/t/io/file_format/FilePTS.cpp](cpp/open3d/t/io/file_format/FilePTS.cpp)
- [cpp/open3d/t/io/file_format/FileSPLAT.cpp](cpp/open3d/t/io/file_format/FileSPLAT.cpp)
- [cpp/open3d/t/io/file_format/FileTXT.cpp](cpp/open3d/t/io/file_format/FileTXT.cpp)
- [cpp/open3d/visualization/utility/DrawGeometry.cpp](cpp/open3d/visualization/utility/DrawGeometry.cpp)
- [cpp/open3d/visualization/utility/DrawGeometry.h](cpp/open3d/visualization/utility/DrawGeometry.h)
- [cpp/open3d/visualization/utility/SelectionPolygonVolume.cpp](cpp/open3d/visualization/utility/SelectionPolygonVolume.cpp)
- [cpp/open3d/visualization/utility/SelectionPolygonVolume.h](cpp/open3d/visualization/utility/SelectionPolygonVolume.h)
- [cpp/pybind/core/tensor_accessor.cpp](cpp/pybind/core/tensor_accessor.cpp)
- [cpp/pybind/core/tensor_converter.cpp](cpp/pybind/core/tensor_converter.cpp)
- [cpp/pybind/core/tensor_converter.h](cpp/pybind/core/tensor_converter.h)
- [cpp/pybind/io/class_io.cpp](cpp/pybind/io/class_io.cpp)
- [cpp/pybind/ml/contrib/contrib_subsample.cpp](cpp/pybind/ml/contrib/contrib_subsample.cpp)
- [cpp/pybind/open3d_pybind.h](cpp/pybind/open3d_pybind.h)
- [cpp/pybind/t/geometry/tensormap.cpp](cpp/pybind/t/geometry/tensormap.cpp)
- [cpp/pybind/t/io/class_io.cpp](cpp/pybind/t/io/class_io.cpp)
- [cpp/pybind/t/io/io.cpp](cpp/pybind/t/io/io.cpp)
- [cpp/pybind/t/io/io.h](cpp/pybind/t/io/io.h)
- [cpp/pybind/t/io/sensor.cpp](cpp/pybind/t/io/sensor.cpp)
- [cpp/pybind/t/t.cpp](cpp/pybind/t/t.cpp)
- [cpp/pybind/visualization/renderoption.cpp](cpp/pybind/visualization/renderoption.cpp)
- [cpp/pybind/visualization/utility.cpp](cpp/pybind/visualization/utility.cpp)
- [cpp/pybind/visualization/visualizer.cpp](cpp/pybind/visualization/visualizer.cpp)
- [cpp/tests/io/PointCloudIO.cpp](cpp/tests/io/PointCloudIO.cpp)
- [cpp/tests/io/file_format/FileXYZ.cpp](cpp/tests/io/file_format/FileXYZ.cpp)
- [cpp/tests/t/io/PointCloudIO.cpp](cpp/tests/t/io/PointCloudIO.cpp)
- [python/test/core/test_sycl_utils.py](python/test/core/test_sycl_utils.py)
- [python/test/io/test_io.py](python/test/io/test_io.py)
- [python/test/ml/test_contrib_subsample.py](python/test/ml/test_contrib_subsample.py)
- [python/test/t/geometry/test_tensormap.py](python/test/t/geometry/test_tensormap.py)

</details>



## Purpose and Scope

This document describes Open3D's sensor integration system for acquiring real-time 3D data from RGBD cameras. The system provides unified interfaces for capturing depth and color data from supported sensors (RealSense and Azure Kinect) and reading recorded sensor data from video files.

For information about reading static point cloud files, see [File Format Support](#6.1). For tensor-based point cloud data structures, see [Tensor-Based Geometry](#4.2).

## System Architecture

The sensor integration system is organized into three layers: a device-agnostic abstraction layer, sensor-specific implementations, and Python bindings that expose functionality to users.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Python API Layer"
        PY_SENSOR["t.io.RGBDSensor"]
        PY_READER["t.io.RGBDVideoReader"]
        PY_META["t.io.RGBDVideoMetadata"]
    end
    
    subgraph "Base Abstractions"
        RGBD_SENSOR["RGBDSensor<br/>Base class for live sensors"]
        RGBD_READER["RGBDVideoReader<br/>Base class for file readers"]
        RGBD_META["RGBDVideoMetadata<br/>Stream metadata"]
        RGBD_IMAGE["RGBDImage<br/>Synchronized frame pair"]
    end
    
    subgraph "RealSense Implementation"
        RS_SENSOR["RealSenseSensor<br/>Live capture"]
        RS_BAG["RSBagReader<br/>Bag file playback"]
        RS_CONFIG["RealSenseSensorConfig<br/>Device configuration"]
    end
    
    subgraph "Azure Kinect Implementation"
        AK_CONFIG["AzureKinectSensorConfig<br/>Device configuration"]
        AK_META["MKVMetadata<br/>MKV file metadata"]
    end
    
    PY_SENSOR --> RGBD_SENSOR
    PY_READER --> RGBD_READER
    PY_META --> RGBD_META
    
    RGBD_SENSOR --> RS_SENSOR
    RGBD_READER --> RS_BAG
    
    RS_SENSOR --> RS_CONFIG
    RS_BAG --> RS_CONFIG
    
    RGBD_SENSOR -.->|"when BUILD_AZURE_KINECT"| AK_CONFIG
    RGBD_READER -.->|"when BUILD_AZURE_KINECT"| AK_META
    
    RGBD_READER --> RGBD_IMAGE
    RGBD_SENSOR --> RGBD_IMAGE
```

**Sources:** [cpp/pybind/t/io/sensor.cpp:70-116](), [cpp/open3d/t/io/CMakeLists.txt:22-38]()

## Core Abstractions

### RGBDVideoMetadata

The `RGBDVideoMetadata` structure stores stream properties common to both live sensors and recorded videos.

| Field | Type | Description |
|-------|------|-------------|
| `intrinsics` | `PinholeCameraIntrinsic` | Shared intrinsics between RGB & depth |
| `device_name` | `string` | Capture device name |
| `serial_number` | `string` | Capture device serial number |
| `stream_length_usec` | `uint64_t` | Video length in microseconds (0 for live) |
| `width` / `height` | `int` | Frame dimensions |
| `fps` | `int` | Frame rate (common for color and depth) |
| `color_format` / `depth_format` | `string` | Pixel format strings |
| `color_dt` / `depth_dt` | `Dtype` | Tensor data types |
| `depth_scale` | `double` | Depth units per meter |
| `color_channels` | `int` | Number of color channels |

**Sources:** [cpp/pybind/t/io/sensor.cpp:136-169]()

### RGBDVideoReader

The `RGBDVideoReader` base class defines the interface for reading synchronized RGBD frame pairs from files or streams. Implementations must provide:

```mermaid
graph LR
    subgraph "RGBDVideoReader Interface"
        OPEN["Open(filename)<br/>Open file/stream"]
        CLOSE["Close()<br/>Release resources"]
        IS_OPEN["IsOpened()<br/>Check open status"]
        IS_EOF["IsEOF()<br/>Check end of stream"]
        NEXT["NextFrame()<br/>Returns RGBDImage"]
        SEEK["SeekTimestamp(usec)<br/>Seek to time"]
        GET_TS["GetTimestamp()<br/>Current timestamp"]
        META["GetMetadata()<br/>Stream properties"]
    end
    
    OPEN --> IS_OPEN
    IS_OPEN --> NEXT
    NEXT --> GET_TS
    NEXT --> IS_EOF
    SEEK --> NEXT
    META --> NEXT
```

The `Create()` factory method selects the appropriate reader based on file extension.

**Sources:** [cpp/pybind/t/io/sensor.cpp:28-68](), [cpp/pybind/t/io/sensor.cpp:176-191]()

### RGBDSensor

The `RGBDSensor` base class provides an interface for live sensor control. Implementations handle device initialization, configuration, and frame streaming.

**Sources:** [cpp/pybind/t/io/sensor.cpp:80-81](), [cpp/pybind/t/io/sensor.cpp:194-196]()

## RealSense Integration

Open3D provides comprehensive support for Intel RealSense cameras when compiled with `BUILD_LIBREALSENSE=ON`.

### RealSenseSensor

The `RealSenseSensor` class enables live capture from RealSense devices. It provides:

- Device discovery and configuration
- Stream control (start/stop/pause)
- Synchronized frame capture
- Recording to bag files

**Sources:** [cpp/pybind/t/io/sensor.cpp:112-115](), [cpp/open3d/t/io/CMakeLists.txt:27-32]()

### RSBagReader

The `RSBagReader` reads recorded RealSense bag files with the following requirements:

- Only the first color and depth streams are read
- Streams must have identical frame rates
- Color must be RGB8 or BGR8 format
- Depth must be Z16 format (16-bit unsigned int)
- Output frames are synchronized and aligned (depth → color viewpoint)

```mermaid
graph LR
    BAG_FILE["RS Bag File<br/>.bag format"]
    
    subgraph "RSBagReader Processing"
        PARSE["Parse Streams<br/>First color + depth"]
        SYNC["Frame Synchronization<br/>Match timestamps"]
        ALIGN["Depth Alignment<br/>To color viewpoint"]
        BUFFER["Frame Buffer<br/>Configurable size"]
    end
    
    OUTPUT["RGBDImage<br/>Synchronized pair"]
    
    BAG_FILE --> PARSE
    PARSE --> SYNC
    SYNC --> ALIGN
    ALIGN --> BUFFER
    BUFFER --> OUTPUT
```

**Sources:** [cpp/pybind/t/io/sensor.cpp:83-104](), [cpp/pybind/t/io/sensor.cpp:200-224]()

### RealSenseSensorConfig

Configuration management for RealSense devices:

| Component | Description |
|-----------|-------------|
| `RealSenseSensorConfig` | Device settings (resolution, fps, depth range) |
| `RealSenseValidConfigs` | Set of supported configurations for a device |

Configurations can be saved to and loaded from JSON files.

**Sources:** [cpp/pybind/t/io/sensor.cpp:105-111]()

## Azure Kinect Integration

Azure Kinect support is available when compiled with `BUILD_AZURE_KINECT=ON`. The integration provides:

### Configuration Management

The `AzureKinectSensorConfig` class manages device settings including:
- Color and depth camera modes
- Frame rate
- Synchronized capture mode
- Depth delay off color

```mermaid
graph TB
    JSON["JSON Config File"]
    
    subgraph "Configuration Flow"
        READ["read_azure_kinect_<br/>sensor_config()"]
        CONFIG["AzureKinectSensorConfig"]
        WRITE["write_azure_kinect_<br/>sensor_config()"]
        VALIDATE["Validation<br/>Uses defaults if invalid"]
    end
    
    SENSOR["Azure Kinect Device"]
    
    JSON --> READ
    READ --> VALIDATE
    VALIDATE --> CONFIG
    CONFIG --> SENSOR
    SENSOR --> CONFIG
    CONFIG --> WRITE
    WRITE --> JSON
```

**Sources:** [cpp/pybind/io/class_io.cpp:475-503]()

### MKV Metadata

The `MKVMetadata` class stores metadata for Azure Kinect MKV video files:

```python
# Read MKV metadata
metadata = o3d.io.read_azure_kinect_mkv_metadata("recording.mkv")

# Write metadata
o3d.io.write_azure_kinect_mkv_metadata("output.json", metadata)
```

**Sources:** [cpp/pybind/io/class_io.cpp:505-531]()

## Data Flow and Frame Processing

### Capture to Point Cloud Pipeline

```mermaid
graph TB
    SENSOR["RGBD Sensor<br/>RealSense/Kinect"]
    
    subgraph "Frame Acquisition"
        CAPTURE["Capture Frame"]
        COLOR["Color Image<br/>RGB8/BGR8"]
        DEPTH["Depth Image<br/>Z16/Float"]
    end
    
    subgraph "Tensor Conversion"
        COLOR_T["Color Tensor<br/>UInt8 or Float32"]
        DEPTH_T["Depth Tensor<br/>UInt16 or Float32"]
        RGBD["RGBDImage<br/>t::geometry"]
    end
    
    subgraph "3D Reconstruction"
        INTRINSIC["Camera Intrinsic<br/>From metadata"]
        PROJECT["Create Point Cloud<br/>from RGBD"]
        POINTCLOUD["t::geometry::PointCloud<br/>With colors"]
    end
    
    SENSOR --> CAPTURE
    CAPTURE --> COLOR
    CAPTURE --> DEPTH
    
    COLOR --> COLOR_T
    DEPTH --> DEPTH_T
    COLOR_T --> RGBD
    DEPTH_T --> RGBD
    
    RGBD --> PROJECT
    INTRINSIC --> PROJECT
    PROJECT --> POINTCLOUD
```

The depth scale from `RGBDVideoMetadata` is used to convert depth pixel values to metric distances:
```
depth_in_meters = depth_pixel_value / depth_scale
```

**Sources:** [cpp/pybind/t/io/sensor.cpp:136-169]()

## Python Interface

### Reading Recorded Data

```python
import open3d as o3d

# Create reader for bag file
reader = o3d.t.io.RGBDVideoReader.create("recording.bag")

# Access metadata
metadata = reader.metadata
print(f"Resolution: {metadata.width}x{metadata.height}")
print(f"Frame rate: {metadata.fps}")
print(f"Depth scale: {metadata.depth_scale}")

# Read frames
while not reader.is_eof():
    rgbd_image = reader.next_frame()
    # Process rgbd_image
    
reader.close()
```

### Saving Frames to Disk

The `save_frames()` method extracts synchronized frame pairs to individual files:

```python
# Save frames from 5-15 seconds
reader.save_frames(
    frame_path="./output",
    start_time_us=5000000,
    end_time_us=15000000
)
# Creates: output/color/*.jpg, output/depth/*.png, output/intrinsic.json
```

**Sources:** [cpp/pybind/t/io/sensor.cpp:183-191]()

### Live Capture (RealSense)

```python
import open3d as o3d

# List connected RealSense devices
sensor = o3d.t.io.RealSenseSensor()

# Load configuration
config = o3d.io.read_azure_kinect_sensor_config("config.json")

# Start streaming
sensor.start_capture()

# Capture frames in loop
for i in range(100):
    rgbd_image = sensor.capture_frame()
    # Process frame
    
sensor.stop_capture()
```

**Sources:** [cpp/pybind/t/io/sensor.cpp:112-115]()

### Configuration Examples

#### RealSense Configuration

```python
# Query valid configurations
valid_configs = o3d.t.io.RealSenseValidConfigs()
# Select and save configuration
config = valid_configs.get_config(width=1280, height=720, fps=30)
```

#### Azure Kinect Configuration

```python
# Read configuration from file
config = o3d.io.read_azure_kinect_sensor_config("ak_config.json")

# Validate and apply defaults if invalid
# (done automatically during read)

# Save configuration
o3d.io.write_azure_kinect_sensor_config("output_config.json", config)
```

**Sources:** [cpp/pybind/io/class_io.cpp:476-503]()

## Build Configuration

Sensor support is controlled by CMake options:

| Option | Enables | Required Dependencies |
|--------|---------|----------------------|
| `BUILD_LIBREALSENSE` | RealSense sensors and bag files | Intel RealSense SDK 2.x |
| `BUILD_AZURE_KINECT` | Azure Kinect sensors and MKV files | Azure Kinect Sensor SDK |

When disabled, the corresponding sensor classes are not compiled, and Python bindings are conditionally excluded.

**Sources:** [cpp/open3d/t/io/CMakeLists.txt:27-33](), [cpp/pybind/io/class_io.cpp:31-34](), [cpp/pybind/t/io/sensor.cpp:82-116]()

## Frame Buffering

The `RSBagReader` uses an internal frame buffer to handle processing delays:

- Default buffer size: `RSBagReader::DEFAULT_BUFFER_SIZE`
- Configurable at construction: `RSBagReader(buffer_size)`
- Warning: Frames may drop if processing takes >10 frame intervals
- Unsynchronized frames are automatically dropped

**Sources:** [cpp/pybind/t/io/sensor.cpp:95-104](), [cpp/pybind/t/io/sensor.cpp:204-206]()

## Error Handling

### File Reading

```python
# Automatic fallback to defaults on invalid files
config = o3d.io.read_azure_kinect_sensor_config("invalid.json")
# Logs warning and returns default AzureKinectSensorConfig()
```

### Stream Requirements

The `RSBagReader` validates:
- Stream format compatibility (RGB8/BGR8 for color, Z16 for depth)
- Frame rate synchronization between streams
- Only warns and uses defaults if validation fails

**Sources:** [cpp/pybind/io/class_io.cpp:482-487](), [cpp/pybind/t/io/sensor.cpp:88-104]()

---

# Page: Python Interface

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/filament/filament_build.cmake](3rdparty/filament/filament_build.cmake)
- [3rdparty/filament/filament_download.cmake](3rdparty/filament/filament_download.cmake)
- [3rdparty/openblas/openblas.cmake](3rdparty/openblas/openblas.cmake)
- [cpp/open3d/core/TensorKey.cpp](cpp/open3d/core/TensorKey.cpp)
- [cpp/open3d/core/TensorKey.h](cpp/open3d/core/TensorKey.h)
- [cpp/open3d/ml/pytorch/CMakeLists.txt](cpp/open3d/ml/pytorch/CMakeLists.txt)
- [cpp/open3d/ml/tensorflow/CMakeLists.txt](cpp/open3d/ml/tensorflow/CMakeLists.txt)
- [cpp/open3d/visualization/rendering/filament/FilamentEngine.cpp](cpp/open3d/visualization/rendering/filament/FilamentEngine.cpp)
- [cpp/open3d/visualization/rendering/filament/FilamentEngine.h](cpp/open3d/visualization/rendering/filament/FilamentEngine.h)
- [cpp/open3d/visualization/utility/DrawGeometry.cpp](cpp/open3d/visualization/utility/DrawGeometry.cpp)
- [cpp/open3d/visualization/utility/DrawGeometry.h](cpp/open3d/visualization/utility/DrawGeometry.h)
- [cpp/open3d/visualization/utility/SelectionPolygonVolume.cpp](cpp/open3d/visualization/utility/SelectionPolygonVolume.cpp)
- [cpp/open3d/visualization/utility/SelectionPolygonVolume.h](cpp/open3d/visualization/utility/SelectionPolygonVolume.h)
- [cpp/pybind/core/tensor_accessor.cpp](cpp/pybind/core/tensor_accessor.cpp)
- [cpp/pybind/core/tensor_converter.cpp](cpp/pybind/core/tensor_converter.cpp)
- [cpp/pybind/core/tensor_converter.h](cpp/pybind/core/tensor_converter.h)
- [cpp/pybind/io/class_io.cpp](cpp/pybind/io/class_io.cpp)
- [cpp/pybind/make_python_package.cmake](cpp/pybind/make_python_package.cmake)
- [cpp/pybind/ml/contrib/contrib_subsample.cpp](cpp/pybind/ml/contrib/contrib_subsample.cpp)
- [cpp/pybind/open3d_pybind.h](cpp/pybind/open3d_pybind.h)
- [cpp/pybind/t/io/class_io.cpp](cpp/pybind/t/io/class_io.cpp)
- [cpp/pybind/t/io/sensor.cpp](cpp/pybind/t/io/sensor.cpp)
- [cpp/pybind/visualization/renderoption.cpp](cpp/pybind/visualization/renderoption.cpp)
- [cpp/pybind/visualization/utility.cpp](cpp/pybind/visualization/utility.cpp)
- [cpp/pybind/visualization/visualizer.cpp](cpp/pybind/visualization/visualizer.cpp)
- [python/open3d/__init__.py](python/open3d/__init__.py)
- [python/test/ml/test_contrib_subsample.py](python/test/ml/test_contrib_subsample.py)
- [util/install_deps_ubuntu.sh](util/install_deps_ubuntu.sh)

</details>



This page provides an overview of the Python interface for Open3D, explaining how it's structured, implemented, and used. The Python API is a core part of Open3D that allows users to access the library's powerful 3D data processing capabilities through Python, one of the most popular programming languages for data science and computer vision.

## Purpose and Architecture

Open3D's Python interface serves as a bridge between Python and the high-performance C++ core of the library. It exposes carefully selected data structures and algorithms to Python users while ensuring the backend remains highly optimized and set up for parallelization.

### Architecture Overview

```mermaid
flowchart TD
    subgraph "Python Layer"
        PyAPI["Python API\n(User-facing)"]
        PyExamples["Python Examples\n& Tutorials"]
    end

    subgraph "Python/C++ Binding Layer"
        PyBind11["PyBind11 Bindings"]
    end

    subgraph "C++ Core"
        CoreLib["Core C++ Library"]
        subgraph CoreComponents["Core Components"]
            Tensor["Tensor System"]
            Geom["Geometry Processing"]
            Vis["Visualization"]
            IO["I/O Operations"]
            Pipe["Pipelines"]
        end
    end

    PyAPI <--> PyBind11
    PyExamples --> PyAPI
    PyBind11 <--> CoreLib
    CoreLib --> CoreComponents
```

Sources:
- [cpp/open3d/core/Tensor.h:1-50]()
- [cpp/pybind/core/tensor.cpp:1-50]()
- [python/open3d/__init__.py:1-50]()

## Implementation Details

The Python bindings in Open3D are implemented using PyBind11, a lightweight header-only library that exposes C++ types to Python and vice versa. The binding code defines how C++ classes, methods, and functions are presented to Python users.

### Python Binding Architecture

```mermaid
flowchart TD
    subgraph "Python User Code"
        UserCode["import open3d as o3d\npcd = o3d.geometry.PointCloud()"]
    end

    subgraph "Python/C++ Interface Layer"
        PyModule["Python Module (open3d)"]
        CoreBindings["Core Bindings\n(Tensor, Device)"]
        GeomBindings["Geometry Bindings\n(PointCloud, TriangleMesh)"]
        VisBindings["Visualization Bindings"]
        MLBindings["Machine Learning Bindings\n(PyTorch/TensorFlow)"]
    end

    subgraph "C++ Implementation"
        GeomImpl["Geometry Classes"]
        TensorImpl["Tensor Implementation"]
        VisImpl["Visualization Engine"]
        MLImpl["ML Operations"]
    end

    UserCode --> PyModule
    PyModule --> CoreBindings & GeomBindings & VisBindings & MLBindings
    CoreBindings --> TensorImpl
    GeomBindings --> GeomImpl
    VisBindings --> VisImpl
    MLBindings --> MLImpl
    
    GeomImpl --> TensorImpl
    VisImpl --> GeomImpl
    MLImpl --> TensorImpl
```

The binding process follows a two-step approach:
1. **Declaration phase**: Declares the Python module structure and class interfaces
2. **Definition phase**: Implements the actual bindings with method exposures

Sources:
- [cpp/pybind/core/core.cpp:16-55]()
- [cpp/pybind/core/tensor.cpp:217-276]()
- [cpp/pybind/core/core.h:16-41]()

## Python API Structure

The Open3D Python API is organized into several modules that mirror the C++ structure. There are two main branches in the geometry system:

1. **Legacy/Traditional API** - Original C++ classes directly exposed to Python (e.g., `open3d.geometry.PointCloud`)
2. **Tensor-based API** - Modern implementation using the tensor system (e.g., `open3d.t.geometry.PointCloud`)

### Module Organization

```mermaid
graph TD
    subgraph "open3d"
        Core["core\n(Tensor, Device, Dtype)"]
        Geometry["geometry\n(Legacy Geometry Classes)"]
        T["t\n(Tensor-based Modules)"]
        Visualization["visualization\n(Rendering & GUI)"]
        IO["io\n(File I/O)"]
        Pipelines["pipelines\n(Registration, etc)"]
        ML["ml\n(Machine Learning)"]
        Utility["utility\n(Helper Functions)"]
        Camera["camera\n(Camera Models)"]
        Data["data\n(Dataset Access)"]
    end

    subgraph "open3d.t"
        TGeometry["t.geometry\n(Tensor-based Geometry)"]
        TIO["t.io\n(Tensor I/O)"]
        TPipelines["t.pipelines\n(Tensor-based Pipelines)"]
    end

    subgraph "open3d.ml"
        TorchOps["torch\n(PyTorch Ops)"]
        TFOps["tf\n(TensorFlow Ops)"]
        Contrib["contrib\n(Shared Implementations)"]
    end

    open3d --> Core & Geometry & T & Visualization & IO & Pipelines & ML & Utility & Camera & Data
    T --> TGeometry & TIO & TPipelines
    ML --> TorchOps & TFOps & Contrib
```

The Python package is dynamically configured at import time to use either CPU or CUDA implementations based on hardware availability, as shown in the `__init__.py` file.

Sources:
- [python/open3d/__init__.py:33-110]()
- [python/open3d/ml/torch/__init__.py:7-114]()
- [python/open3d/ml/tf/__init__.py:7-39]()

## Core Components

### Tensor System

The core of Open3D's modern Python interface is the Tensor system, which provides a unified way to handle multi-dimensional data arrays across different devices (CPU/CUDA/SYCL). The Tensor class is similar to NumPy arrays or PyTorch tensors but is specifically designed for 3D data processing.

```mermaid
classDiagram
    class Tensor {
        +shape_ : SizeVector
        +strides_ : SizeVector
        +dtype_ : Dtype
        +blob_ : shared_ptr~Blob~
        +device_ : Device
        +data_ptr_ : void*
        +To(Device, Dtype) Tensor
        +Reshape(SizeVector) Tensor
        +Contiguous() Tensor
        +GetShape() SizeVector
        +GetDtype() Dtype
        +GetDevice() Device
        +NumElements() int64_t
        +IsContiguous() bool
        +Item() T
    }
    
    class Blob {
        +GetDataPtr() void*
        +GetDevice() Device
        +GetDeleter() function
    }
    
    class Device {
        +DeviceType type_
        +int device_id_
        +ToString() string
        +GetType() DeviceType
        +GetID() int
    }
    
    class Dtype {
        +DtypeCode dtype_code_
        +int byte_size_
        +ToString() string
        +ByteSize() int
    }
    
    Tensor --> Blob : contains
    Tensor --> Device : references
    Tensor --> Dtype : has
```

Sources:
- [cpp/open3d/core/Tensor.h:30-200]()
- [cpp/open3d/core/Tensor.cpp:40-150]()
- [cpp/pybind/core/tensor.cpp:217-276]()

### Key Geometry Types

The most commonly used geometry types in Open3D are available in both legacy and tensor-based versions:

| Legacy API | Tensor-based API | Description |
|------------|------------------|-------------|
| `open3d.geometry.PointCloud` | `open3d.t.geometry.PointCloud` | Collection of 3D points and their attributes |
| `open3d.geometry.TriangleMesh` | `open3d.t.geometry.TriangleMesh` | Mesh of triangles with vertices and attributes |
| `open3d.geometry.LineSet` | `open3d.t.geometry.LineSet` | Collection of lines |
| `open3d.geometry.Image` | `open3d.t.geometry.Image` | 2D image data |
| `open3d.geometry.RGBDImage` | `open3d.t.geometry.RGBDImage` | RGB-D image pair |
| `open3d.geometry.VoxelGrid` | `open3d.t.geometry.VoxelGrid` | 3D voxel grid |

Sources:
- [cpp/tests/core/Tensor.cpp:70-187]()
- [python/test/core/test_core.py:71-105]()

## Tensor-based Geometry API

The modern tensor-based API (`open3d.t.geometry`) uses attribute maps for storing geometry data. This design allows for flexible and efficient handling of various geometry attributes.

### PointCloud Structure

```mermaid
classDiagram
    class PointCloud {
        +TensorMap point_attr_
        +Device device_
        +GetPointPositions() Tensor
        +GetPointNormals() Tensor
        +GetPointColors() Tensor
        +SetPointPositions(Tensor)
        +SetPointNormals(Tensor)
        +SetPointColors(Tensor)
        +HasPointPositions() bool
        +HasPointNormals() bool
        +HasPointColors() bool
        +GetPointAttr(string) Tensor
        +SetPointAttr(string, Tensor)
        +Transform(Tensor) PointCloud
        +VoxelDownSample(double) PointCloud
        +EstimateNormals() PointCloud
    }

    class TensorMap {
        +operator[](string) Tensor
        +at(string) Tensor
        +Contains(string) bool
        +size() size_t
    }

    class Tensor {
        +GetShape() SizeVector
        +GetDtype() Dtype
        +GetDevice() Device
        +To(Device) Tensor
        +Contiguous() Tensor
    }

    PointCloud --> TensorMap : contains
    TensorMap --> Tensor : stores
```

Sources:
- [cpp/tests/core/Tensor.cpp:70-187]()
- [python/test/core/test_core.py:132-178]()

### TriangleMesh Structure

```mermaid
classDiagram
    class TriangleMesh {
        +TensorMap vertex_attr_
        +TensorMap triangle_attr_
        +Device device_
        +GetVertexPositions() Tensor
        +GetVertexNormals() Tensor
        +GetVertexColors() Tensor
        +GetTriangleIndices() Tensor
        +GetTriangleNormals() Tensor
        +SetVertexPositions(Tensor)
        +SetVertexColors(Tensor)
        +ComputeTriangleNormals() TriangleMesh
        +ComputeVertexNormals() TriangleMesh
    }

    class TensorMap {
        +operator[](string) Tensor
        +at(string) Tensor
        +Contains(string) bool
        +size() size_t
    }

    TriangleMesh --> "2" TensorMap : contains
```

Sources:
- [cpp/tests/core/Tensor.cpp:276-350]()
- [python/test/core/test_core.py:228-270]()

## Tensor Operations

The Tensor class provides a rich set of operations for data manipulation, similar to NumPy and PyTorch. These operations are exposed to Python through the pybind11 bindings.

### Core Tensor Operations

```mermaid
graph TD
    subgraph "Creation Operations"
        Empty["Tensor.Empty()"]
        Zeros["Tensor.Zeros()"]
        Ones["Tensor.Ones()"]
        Full["Tensor.Full()"]
        Arange["Tensor.Arange()"]
    end
    
    subgraph "Data Type Operations"
        To["tensor.To(dtype, device)"]
        Clone["tensor.Clone()"]
        CopyFrom["tensor.CopyFrom(other)"]
    end
    
    subgraph "Shape Operations"
        Reshape["tensor.Reshape()"]
        Flatten["tensor.Flatten()"]
        View["tensor.View()"]
        Transpose["tensor.Transpose()"]
    end
    
    subgraph "Math Operations"
        Add["tensor.Add(other)"]
        Sub["tensor.Sub(other)"]
        Mul["tensor.Mul(other)"]
        Div["tensor.Div(other)"]
        Matmul["tensor.Matmul(other)"]
    end
    
    subgraph "Reduction Operations"
        Sum["tensor.Sum(dims)"]
        Mean["tensor.Mean(dims)"]
        Min["tensor.Min(dims)"]
        Max["tensor.Max(dims)"]
    end
```

Sources:
- [cpp/open3d/core/Tensor.h:230-705]()
- [cpp/pybind/core/tensor.cpp:160-195]()
- [python/test/core/test_core.py:180-227]()

## Attribute System

A key concept in the tensor-based geometry API is the attribute system. Each geometry class stores its data in tensor maps with predefined keys:

### PointCloud Attributes

- **Default attribute**: `"positions"` (required, shape `{N, 3}`)
- **Common attributes**: `"normals"`, `"colors"` (shape `{N, 3}`)
- **Custom attributes**: Any user-defined attributes

### TriangleMesh Attributes

- **Default vertex attribute**: `"positions"` (required, shape `{N, 3}`)
- **Default triangle attribute**: `"indices"` (required, shape `{M, 3}`)
- **Common vertex attributes**: `"normals"`, `"colors"` (shape `{N, 3}`)
- **Common triangle attributes**: `"normals"`, `"colors"` (shape `{M, 3}`)

Sources:
- [cpp/tests/core/Tensor.cpp:626-664]()
- [python/test/core/test_core.py:372-406]()

## Python Usage Examples

### Basic PointCloud Usage

```python
import open3d as o3d
import numpy as np

# Create a point cloud
pcd = o3d.geometry.PointCloud()
pcd.points = o3d.utility.Vector3dVector(np.random.rand(100, 3))

# Estimate normals
pcd.estimate_normals()

# Visualize
o3d.visualization.draw_geometries([pcd])
```

### Tensor-based PointCloud Example

```python
import open3d as o3d
import numpy as np

# Create a tensor-based point cloud
device = o3d.core.Device("CPU:0")
dtype = o3d.core.float32

# Create with positions attribute
points = o3d.core.Tensor(np.random.rand(100, 3), dtype, device)
pcd = o3d.t.geometry.PointCloud(points)

# Add colors attribute
colors = o3d.core.Tensor(np.random.rand(100, 3), dtype, device)
pcd.point.colors = colors

# Compute normals
pcd.estimate_normals()

# Convert to legacy point cloud for visualization
legacy_pcd = pcd.to_legacy()
o3d.visualization.draw_geometries([legacy_pcd])
```

### Tensor Operations Example

```python
import open3d as o3d
import numpy as np

# Create tensors
a = o3d.core.Tensor([[1, 2, 3], [4, 5, 6]], dtype=o3d.core.Float32)
b = o3d.core.Tensor([[7, 8, 9], [10, 11, 12]], dtype=o3d.core.Float32)

# Basic operations
c = a + b  # Element-wise addition
d = a.matmul(b.t())  # Matrix multiplication with transpose

# Shape operations
e = a.reshape((3, 2))
f = a.flatten()

# Device transfer (if CUDA is available)
if o3d.core.cuda.is_available():
    a_cuda = a.to(o3d.core.Device("CUDA:0"))
    b_cuda = b.to(o3d.core.Device("CUDA:0"))
    c_cuda = a_cuda + b_cuda
    c_cpu = c_cuda.to(o3d.core.Device("CPU:0"))
```

Sources:
- [python/test/core/test_core.py:132-178]()
- [python/test/core/test_core.py:228-270]()
- [python/test/core/test_core.py:372-406]()

## Machine Learning Integration

Open3D provides integration with popular machine learning frameworks like PyTorch and TensorFlow through its ML module. This allows seamless interoperability between Open3D tensors and ML framework tensors.

### ML Framework Integration

```mermaid
graph TD
    subgraph "Open3D Core"
        O3DTensor["o3d.core.Tensor"]
    end
    
    subgraph "PyTorch Integration"
        TorchTensor["torch.Tensor"]
        TorchOps["o3d.ml.torch.ops"]
        TorchLayers["o3d.ml.torch.layers"]
    end
    
    subgraph "TensorFlow Integration"
        TFTensor["tf.Tensor"]
        TFOps["o3d.ml.tf.ops"]
        TFLayers["o3d.ml.tf.layers"]
    end
    
    O3DTensor <--> TorchTensor
    O3DTensor <--> TFTensor
    TorchTensor --> TorchOps
    TorchTensor --> TorchLayers
    TFTensor --> TFOps
    TFTensor --> TFLayers
```

Sources:
- [python/open3d/ml/torch/__init__.py:7-114]()
- [python/open3d/ml/tf/__init__.py:7-39]()
- [cpp/open3d/ml/pytorch/CMakeLists.txt:1-202]()
- [cpp/open3d/ml/tensorflow/CMakeLists.txt:1-208]()

## Installation and Requirements

The Python interface is available through pip packages for:

| Platform | Python Versions |
|----------|----------------|
| Ubuntu 18.04+ | 3.8, 3.9, 3.10, 3.11, 3.12 |
| macOS 10.15+ | 3.8, 3.9, 3.10, 3.11, 3.12 |
| Windows 10+ (64-bit) | 3.8, 3.9, 3.10, 3.11, 3.12 |

Installation:

```bash
pip install open3d
```

Simple verification:

```python
import open3d as o3d
print(o3d.__version__)
```

Sources:
- [util/install_deps_ubuntu.sh:1-78]()
- [cpp/pybind/make_python_package.cmake:1-120]()

## Implementation Details

### Python Binding Process

The Python bindings in Open3D follow a two-phase approach:

1. **Declaration Phase**: Defines the structure of the Python module
   ```cpp
   void pybind_core_declarations(py::module& m) {
       py::module m_core = m.def_submodule("core");
       pybind_core_tensor_declarations(m_core);
       pybind_core_dtype_declarations(m_core);
       // ...
   }
   ```

2. **Definition Phase**: Implements the actual bindings
   ```cpp
   void pybind_core_definitions(py::module& m) {
       auto m_core = static_cast<py::module>(m.attr("core"));
       pybind_core_tensor_definitions(m_core);
       pybind_core_dtype_definitions(m_core);
       // ...
   }
   ```

### Python Package Structure

```mermaid
graph TD
    subgraph "Python Package Structure"
        Init["__init__.py\n(Device detection & module loading)"]
        CPUModule["cpu/pybind*.so\n(CPU implementation)"]
        CUDAModule["cuda/pybind*.so\n(CUDA implementation)"]
        MLModules["ml/\n(ML framework integrations)"]
        CoreModules["core, geometry, etc.\n(Python modules)"]
    end
    
    Init --> CPUModule
    Init --> CUDAModule
    Init --> MLModules
    Init --> CoreModules
    
    CPUModule -.-> CoreModules
    CUDAModule -.-> CoreModules
```

Sources:
- [cpp/pybind/core/core.cpp:16-55]()
- [cpp/pybind/core/core.h:16-41]()
- [python/open3d/__init__.py:33-110]()

## Developer Guide

For developers working on extending the Python interface:

1. The Python bindings are implemented using PyBind11 in the `cpp/pybind/` directory
2. Each C++ class is bound to Python with appropriate docstrings and method exposures
3. Custom Python-only functionality can be added in the `python/` directory

### Building from Source

To build the Python interface from source:

1. Clone the repository
2. Install dependencies
3. Configure with CMake
4. Build
5. Install the Python package

Detailed steps:

```bash
git clone https://github.com/isl-org/Open3D
cd Open3D
# Install dependencies (Ubuntu example)
util/install_deps_ubuntu.sh
# Configure
mkdir build && cd build
cmake ..
# Build
make -j$(nproc)
# Install Python package
make install-pip-package
```

Sources:
- [cpp/open3d/CMakeLists.txt:1-220]()
- [cpp/open3d/core/CMakeLists.txt:1-166]()
- [cpp/open3d/visualization/CMakeLists.txt:1-155]()

## Common Design Patterns

The Python interface follows specific design patterns to make it easier to use:

1. **Numpy Integration**: All tensor data can be converted to/from numpy arrays
2. **Context Management**: Resources are properly managed and released
3. **Method Chaining**: Many methods return self to allow method chaining
4. **Property-like Access**: Direct access to attributes using property-like syntax
5. **TensorMap Access**: Access to point/vertex/triangle attributes through `point`, `vertex`, and `triangle` property-like accessors

Sources:
- [cpp/pybind/t/geometry/pointcloud.cpp:156-158]()
- [cpp/pybind/t/geometry/trianglemesh.cpp:142-147]()

## Python-Specific Features

Some features are specific to the Python interface:

1. **Visualization**: Simple visualization commands like `o3d.visualization.draw()`
2. **One-liners**: Convenience functions for common operations
3. **Jupyter Integration**: Support for Jupyter notebook visualization
4. **CLI**: Command-line interface for examples and utilities

Sources:
- [README.md:50-67]()
- [docs/getting_started.in.rst:143-155]()

---

# Page: Package Initialization & Device Selection

# Package Initialization & Device Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/filament/filament_build.cmake](3rdparty/filament/filament_build.cmake)
- [3rdparty/filament/filament_download.cmake](3rdparty/filament/filament_download.cmake)
- [3rdparty/openblas/openblas.cmake](3rdparty/openblas/openblas.cmake)
- [cpp/open3d/ml/pytorch/CMakeLists.txt](cpp/open3d/ml/pytorch/CMakeLists.txt)
- [cpp/open3d/ml/tensorflow/CMakeLists.txt](cpp/open3d/ml/tensorflow/CMakeLists.txt)
- [cpp/open3d/visualization/rendering/filament/FilamentEngine.cpp](cpp/open3d/visualization/rendering/filament/FilamentEngine.cpp)
- [cpp/open3d/visualization/rendering/filament/FilamentEngine.h](cpp/open3d/visualization/rendering/filament/FilamentEngine.h)
- [cpp/pybind/make_python_package.cmake](cpp/pybind/make_python_package.cmake)
- [python/open3d/__init__.py](python/open3d/__init__.py)
- [util/install_deps_ubuntu.sh](util/install_deps_ubuntu.sh)

</details>



## Purpose and Scope

This document explains how the Open3D Python package initializes when imported and how it selects between CPU and CUDA computational backends at runtime. The initialization process determines which device-specific bindings to load, configures platform-specific dependencies, and establishes the Python module structure that users interact with.

For information about how the Python bindings are structured and implemented, see [Python Bindings Architecture](#7.2). For details on tensor-NumPy data exchange mechanisms, see [Tensor-NumPy Interoperability](#7.3).

## Initialization Flow Overview

The initialization sequence begins when a user executes `import open3d`. The `__init__.py` module orchestrates device detection, backend selection, and module loading. The following diagram illustrates the complete initialization flow:

```mermaid
graph TB
    IMPORT["User: import open3d"]
    ENV["Set Environment Variables<br/>KMP_DUPLICATE_LIB_OK<br/>TCM_ENABLE"]
    WIN32_DLL["Windows: os.add_dll_directory()<br/>Add DLL search paths"]
    BUILD_CONFIG["Load _build_config module<br/>Check BUILD_CUDA_MODULE flag"]
    
    CUDA_CHECK{"BUILD_CUDA_MODULE<br/>== True?"}
    CPU_LOAD["Load CPU pybind DLL<br/>CDLL(cpu/pybind*)"]
    CUDA_DLL_SEARCH["Windows >= 3.8:<br/>Search PATH for CUDA bin"]
    CUDA_LOAD["Load CUDA pybind DLL<br/>CDLL(cuda/pybind*)"]
    
    DEVICE_COUNT{"open3d_core_cuda_device_count()<br/>> 0?"}
    
    IMPORT_CUDA["Import from open3d.cuda.pybind<br/>core, geometry, io, etc."]
    SET_CUDA["__DEVICE_API__ = 'cuda'"]
    
    IMPORT_CPU["Import from open3d.cpu.pybind<br/>core, geometry, io, etc."]
    SET_CPU["__DEVICE_API__ = 'cpu'"]
    
    INSERT_NAMES["_insert_pybind_names()<br/>Expose pybind modules as open3d.*"]
    VIS_IMPORT["import open3d.visualization"]
    JUPYTER_CHECK["Detect Jupyter environment<br/>Enable WebVisualizer if present"]
    ML_IMPORT["import open3d.ml<br/>Load ML operations"]
    
    IMPORT --> ENV
    ENV --> WIN32_DLL
    WIN32_DLL --> BUILD_CONFIG
    BUILD_CONFIG --> CUDA_CHECK
    
    CUDA_CHECK -->|Yes| CPU_LOAD
    CPU_LOAD --> CUDA_DLL_SEARCH
    CUDA_DLL_SEARCH --> CUDA_LOAD
    CUDA_LOAD --> DEVICE_COUNT
    
    DEVICE_COUNT -->|Yes| IMPORT_CUDA
    IMPORT_CUDA --> SET_CUDA
    
    DEVICE_COUNT -->|No| IMPORT_CPU
    CUDA_CHECK -->|No| IMPORT_CPU
    IMPORT_CPU --> SET_CPU
    
    SET_CUDA --> INSERT_NAMES
    SET_CPU --> INSERT_NAMES
    INSERT_NAMES --> VIS_IMPORT
    VIS_IMPORT --> JUPYTER_CHECK
    JUPYTER_CHECK --> ML_IMPORT
```

**Sources:** [python/open3d/__init__.py:1-214]()

## Device Selection Logic

The device selection process determines whether Open3D uses CPU or CUDA backends. This decision is made dynamically at import time based on build configuration and runtime availability.

### Decision Tree

```mermaid
graph TB
    START["Package Import Starts"]
    CHECK_BUILD{"_build_config<br/>[BUILD_CUDA_MODULE]<br/>== True?"}
    
    CPU_GRACEFUL["Try: Load CPU bindings<br/>CDLL(cpu/pybind*)"]
    CPU_WARNING["Warning: CPU bindings not found<br/>CUDA build without CPU fallback"]
    
    CUDA_PATH["Windows: Add CUDA bin to DLL path<br/>Search PATH for 'cuda.*bin'"]
    CUDA_DLL["Load: CDLL(cuda/pybind*)"]
    
    DEVICE_QUERY["Call: _pybind_cuda.<br/>open3d_core_cuda_device_count()"]
    
    HAS_DEVICES{"Device count<br/>> 0?"}
    
    USE_CUDA["Backend: CUDA<br/>from open3d.cuda.pybind import *<br/>__DEVICE_API__ = 'cuda'"]
    
    NO_DEVICES_WARN["Warning: No CUDA devices found<br/>Check drivers and runtime"]
    OS_ERROR_WARN["OSError: CUDA libraries not found<br/>Check CUDA installation"]
    STOPITER_WARN["Warning: CUDA bindings not found<br/>File missing from package"]
    
    USE_CPU["Backend: CPU<br/>from open3d.cpu.pybind import *<br/>__DEVICE_API__ = 'cpu'"]
    
    START --> CHECK_BUILD
    CHECK_BUILD -->|False| USE_CPU
    CHECK_BUILD -->|True| CPU_GRACEFUL
    
    CPU_GRACEFUL -->|Success| CUDA_PATH
    CPU_GRACEFUL -->|StopIteration| CPU_WARNING
    CPU_WARNING --> CUDA_PATH
    
    CUDA_PATH --> CUDA_DLL
    CUDA_DLL -->|Success| DEVICE_QUERY
    CUDA_DLL -->|OSError| OS_ERROR_WARN
    CUDA_DLL -->|StopIteration| STOPITER_WARN
    
    DEVICE_QUERY --> HAS_DEVICES
    HAS_DEVICES -->|True| USE_CUDA
    HAS_DEVICES -->|False| NO_DEVICES_WARN
    
    NO_DEVICES_WARN --> USE_CPU
    OS_ERROR_WARN --> USE_CPU
    STOPITER_WARN --> USE_CPU
```

**Sources:** [python/open3d/__init__.py:34-98]()

### The `__DEVICE_API__` Variable

The module-level variable `__DEVICE_API__` tracks which backend is active. It is set to either `"cpu"` or `"cuda"` and is used throughout the initialization process to determine import paths.

| Variable | Type | Values | Purpose |
|----------|------|--------|---------|
| `__DEVICE_API__` | `str` | `"cpu"` or `"cuda"` | Identifies active backend |
| `_build_config["BUILD_CUDA_MODULE"]` | `bool` | `True`/`False` | Indicates if CUDA support was compiled |

**Sources:** [python/open3d/__init__.py:33](), [python/open3d/__init__.py:78](), [python/open3d/__init__.py:99]()

## Module Loading Architecture

Open3D organizes compiled bindings into separate directories based on backend architecture. The package structure enables runtime selection between CPU and CUDA implementations.

### Directory Structure

```
open3d/
├── cpu/
│   └── pybind*.so          # CPU-only compiled bindings
├── cuda/
│   └── pybind*.so          # CUDA-enabled compiled bindings
├── __init__.py             # Package initialization and device selection
├── _build_config.py        # Build-time configuration flags
└── visualization/
    └── ...                 # Pure Python modules
```

### Module Import Pattern

The initialization loads backend-specific modules and re-exports them under the `open3d` namespace:

```mermaid
graph LR
    subgraph "Backend Modules"
        CPU_CORE["open3d.cpu.pybind.core"]
        CPU_GEOM["open3d.cpu.pybind.geometry"]
        CPU_IO["open3d.cpu.pybind.io"]
        CUDA_CORE["open3d.cuda.pybind.core"]
        CUDA_GEOM["open3d.cuda.pybind.geometry"]
        CUDA_IO["open3d.cuda.pybind.io"]
    end
    
    subgraph "Device Selection"
        DEVICE_API["__DEVICE_API__<br/>'cpu' or 'cuda'"]
    end
    
    subgraph "Exposed Modules"
        O3D_CORE["open3d.core"]
        O3D_GEOM["open3d.geometry"]
        O3D_IO["open3d.io"]
    end
    
    DEVICE_API -->|"cpu"| CPU_CORE
    DEVICE_API -->|"cpu"| CPU_GEOM
    DEVICE_API -->|"cpu"| CPU_IO
    DEVICE_API -->|"cuda"| CUDA_CORE
    DEVICE_API -->|"cuda"| CUDA_GEOM
    DEVICE_API -->|"cuda"| CUDA_IO
    
    CPU_CORE --> O3D_CORE
    CPU_GEOM --> O3D_GEOM
    CPU_IO --> O3D_IO
    CUDA_CORE --> O3D_CORE
    CUDA_GEOM --> O3D_GEOM
    CUDA_IO --> O3D_IO
```

**Sources:** [python/open3d/__init__.py:66-110]()

### The `_insert_pybind_names()` Function

This function creates aliases for pybind modules directly under the `open3d` namespace, eliminating the need for users to specify `.cpu.pybind` or `.cuda.pybind` in their import statements:

```mermaid
graph TB
    SYS_MODULES["sys.modules dictionary<br/>All loaded Python modules"]
    
    SEARCH["Search for modules matching<br/>'open3d.{cpu|cuda}.pybind.*'"]
    
    SKIP{"Skip if name in<br/>skip_names tuple?"}
    
    TRANSFORM["Extract subname<br/>Replace '{device}.pybind.' with ''<br/>Example: 'open3d.cpu.pybind.core' → 'open3d.core'"]
    
    EXISTS{"Subname already<br/>in sys.modules?"}
    
    REGISTER["Add to submodules dict<br/>submodules[subname] = sys.modules[modname]"]
    
    UPDATE["sys.modules.update(submodules)<br/>Make aliases accessible"]
    
    SYS_MODULES --> SEARCH
    SEARCH --> SKIP
    SKIP -->|Yes| SEARCH
    SKIP -->|No| TRANSFORM
    TRANSFORM --> EXISTS
    EXISTS -->|No| REGISTER
    EXISTS -->|Yes| SEARCH
    REGISTER --> SEARCH
    SEARCH -->|Done| UPDATE
```

This function is called twice:
1. After importing core modules: `_insert_pybind_names(skip_names=("ml",))` [python/open3d/__init__.py:129]()
2. After ML initialization: `_insert_pybind_names()` [python/open3d/__init__.py:166]()

**Sources:** [python/open3d/__init__.py:113-124]()

## Platform-Specific Considerations

### Windows DLL Loading

On Windows, Python 3.8+ changed DLL search behavior, requiring explicit directory registration:

| Python Version | Behavior | Implementation |
|----------------|----------|----------------|
| < 3.8 | Uses PATH environment variable | No special handling needed |
| >= 3.8 | Requires `os.add_dll_directory()` | Explicit directory registration |

The initialization handles Windows-specific DLL loading in two stages:

1. **Package DLL Directory**: [python/open3d/__init__.py:30-31]()
   ```
   _win32_dll_dir = os.add_dll_directory(str(Path(__file__).parent))
   ```

2. **CUDA Binary Directory**: [python/open3d/__init__.py:47-59]()
   - Searches PATH for directories matching pattern `cuda.*bin`
   - Adds found directory to DLL search path
   - Enables CUDA runtime DLL discovery

**Sources:** [python/open3d/__init__.py:30-59](), [python/open3d/__init__.py:212-213]()

### OpenMP Runtime Conflicts

When multiple OpenMP runtimes are loaded (e.g., PyTorch loads its own), conflicts can cause crashes. Open3D sets environment variables to mitigate this:

```python
os.environ["KMP_DUPLICATE_LIB_OK"] = "True"      # Allow duplicate OpenMP libraries
os.environ["TCM_ENABLE"] = "1"                    # Enable Intel thread composability
```

These are set early in initialization [python/open3d/__init__.py:20-23]() before any C++ modules are loaded.

**Sources:** [python/open3d/__init__.py:8-23]()

## Build Configuration Integration

The `_build_config` module is generated at build time and contains CMake configuration flags. It provides runtime access to compile-time decisions:

```mermaid
graph LR
    CMAKE["CMake Build System"]
    PYBIND_CONFIG["cpp/pybind/make_python_package.cmake"]
    
    BUILD_CONFIG_PY["_build_config.py<br/>Generated at build time"]
    
    INIT_PY["__init__.py<br/>Runtime device selection"]
    
    FLAGS["Build Flags:<br/>BUILD_CUDA_MODULE<br/>BUILD_JUPYTER_EXTENSION<br/>BUILD_TENSORFLOW_OPS<br/>BUILD_PYTORCH_OPS"]
    
    CMAKE --> FLAGS
    FLAGS --> PYBIND_CONFIG
    PYBIND_CONFIG --> BUILD_CONFIG_PY
    BUILD_CONFIG_PY --> INIT_PY
```

Key configuration flags used during initialization:

| Flag | Usage | Location |
|------|-------|----------|
| `BUILD_CUDA_MODULE` | Determines if CUDA backend loading is attempted | [python/open3d/__init__.py:34]() |
| `BUILD_JUPYTER_EXTENSION` | Controls Jupyter/web visualizer initialization | [python/open3d/__init__.py:136]() |

**Sources:** [python/open3d/__init__.py:28](), [python/open3d/__init__.py:34](), [python/open3d/__init__.py:136](), [cpp/pybind/make_python_package.cmake:65-66]()

## CUDA Device Detection

When CUDA support is built, the initialization queries available devices before committing to the CUDA backend:

```mermaid
graph TB
    LOAD_DLL["Load CUDA pybind DLL<br/>CDLL(cuda/pybind*)"]
    
    GET_FUNC["Obtain function pointer:<br/>_pybind_cuda.open3d_core_cuda_device_count"]
    
    CALL["Execute: device_count = <br/>open3d_core_cuda_device_count()"]
    
    CHECK{"device_count > 0?"}
    
    IMPORT_CUDA["Import CUDA modules:<br/>from open3d.cuda.pybind import<br/>core, geometry, io, etc."]
    
    FALLBACK["Fall back to CPU:<br/>from open3d.cpu.pybind import<br/>core, geometry, io, etc."]
    
    LOAD_DLL --> GET_FUNC
    GET_FUNC --> CALL
    CALL --> CHECK
    CHECK -->|Yes| IMPORT_CUDA
    CHECK -->|No| FALLBACK
```

The function `open3d_core_cuda_device_count()` is exposed from the C++ core and performs actual CUDA API calls to enumerate devices. This prevents importing CUDA symbols when no devices are available, which would fail with runtime errors.

**Sources:** [python/open3d/__init__.py:61-85]()

## Error Handling and Warnings

The initialization provides informative warnings for various failure scenarios:

| Scenario | Warning Type | Message | Source |
|----------|--------------|---------|--------|
| CPU bindings missing (CUDA build) | `ImportWarning` | "Open3D CPU Python bindings were not found" | [python/open3d/__init__.py:40-45]() |
| No CUDA devices found | `ImportWarning` | "No suitable CUDA devices found" | [python/open3d/__init__.py:80-85]() |
| CUDA libraries not found | `ImportWarning` | "Error occurred while loading CUDA bindings" | [python/open3d/__init__.py:86-90]() |
| CUDA bindings missing | `ImportWarning` | "CUDA Python binding library not found" | [python/open3d/__init__.py:91-97]() |

All warnings use Python's `warnings.warn()` mechanism, allowing users to filter or suppress them as needed.

**Sources:** [python/open3d/__init__.py:40-97]()

## Jupyter Environment Detection

If the Jupyter extension was built, the initialization automatically detects Jupyter environments and enables the WebVisualizer:

```mermaid
graph TB
    CHECK_FLAG{"_build_config<br/>[BUILD_JUPYTER_EXTENSION]<br/>== True?"}
    
    CHECK_ENV{"OPEN3D_DISABLE_<br/>WEB_VISUALIZER<br/>!= 'true'?"}
    
    CHECK_ARCH{"platform.machine()<br/>not ARM/AARCH?"}
    
    GET_IPYTHON["Try: get_ipython()"]
    
    CHECK_SHELL{"shell class ==<br/>'ZMQInteractiveShell'?"}
    
    ENABLE["Enable WebRTC:<br/>open3d.visualization.webrtc_server.enable_webrtc()<br/>disable_http_handshake()"]
    
    SKIP["Skip Jupyter integration"]
    
    CHECK_FLAG -->|No| SKIP
    CHECK_FLAG -->|Yes| CHECK_ENV
    CHECK_ENV -->|No| SKIP
    CHECK_ENV -->|Yes| CHECK_ARCH
    CHECK_ARCH -->|No| SKIP
    CHECK_ARCH -->|Yes| GET_IPYTHON
    GET_IPYTHON -->|NameError| SKIP
    GET_IPYTHON -->|Success| CHECK_SHELL
    CHECK_SHELL -->|No| SKIP
    CHECK_SHELL -->|Yes| ENABLE
```

The `ZMQInteractiveShell` check specifically identifies Jupyter notebook/lab environments (not IPython console). When detected, WebRTC is enabled for 3D visualization in browser cells.

**Sources:** [python/open3d/__init__.py:136-156]()

## ML Operations Loading

Open3D supports external ML operations for PyTorch and TensorFlow. These are loaded separately and placed in architecture-specific directories:

### ML Operations Directory Structure

```
open3d/
├── cpu/
│   ├── pybind*.so
│   ├── open3d_torch_ops.so    # PyTorch CPU operations
│   └── open3d_tf_ops.so        # TensorFlow CPU operations
└── cuda/
    ├── pybind*.so
    ├── open3d_torch_ops.so     # PyTorch CUDA operations
    └── open3d_tf_ops.so         # TensorFlow CUDA operations
```

The ML module import occurs after core initialization:

```python
import open3d.ml    # Line 163
_insert_pybind_names()  # Line 166 - makes ML ops accessible
```

**Sources:** [python/open3d/__init__.py:158-166](), [cpp/open3d/ml/pytorch/CMakeLists.txt:120-127](), [cpp/open3d/ml/tensorflow/CMakeLists.txt:127-133]()

## Summary of Key Code Entities

| Entity | Type | Purpose |
|--------|------|---------|
| `__DEVICE_API__` | Module variable | Tracks active backend ("cpu" or "cuda") |
| `_build_config` | Module | Build-time configuration flags |
| `_insert_pybind_names()` | Function | Creates module aliases under open3d namespace |
| `open3d.cpu.pybind` | Package | CPU-only compiled bindings |
| `open3d.cuda.pybind` | Package | CUDA-enabled compiled bindings |
| `open3d_core_cuda_device_count()` | C function | Returns number of available CUDA devices |
| `_win32_dll_dir` | DLL directory handle | Windows DLL search path registration |

**Sources:** [python/open3d/__init__.py:1-214]()

---

# Page: Python Bindings Architecture

# Python Bindings Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/open3d/core/CMakeLists.txt](cpp/open3d/core/CMakeLists.txt)
- [cpp/open3d/core/EigenConverter.cpp](cpp/open3d/core/EigenConverter.cpp)
- [cpp/open3d/core/EigenConverter.h](cpp/open3d/core/EigenConverter.h)
- [cpp/open3d/core/Tensor.cpp](cpp/open3d/core/Tensor.cpp)
- [cpp/open3d/core/Tensor.h](cpp/open3d/core/Tensor.h)
- [cpp/open3d/core/TensorKey.cpp](cpp/open3d/core/TensorKey.cpp)
- [cpp/open3d/core/TensorKey.h](cpp/open3d/core/TensorKey.h)
- [cpp/open3d/visualization/utility/DrawGeometry.cpp](cpp/open3d/visualization/utility/DrawGeometry.cpp)
- [cpp/open3d/visualization/utility/DrawGeometry.h](cpp/open3d/visualization/utility/DrawGeometry.h)
- [cpp/open3d/visualization/utility/SelectionPolygonVolume.cpp](cpp/open3d/visualization/utility/SelectionPolygonVolume.cpp)
- [cpp/open3d/visualization/utility/SelectionPolygonVolume.h](cpp/open3d/visualization/utility/SelectionPolygonVolume.h)
- [cpp/pybind/core/core.cpp](cpp/pybind/core/core.cpp)
- [cpp/pybind/core/core.h](cpp/pybind/core/core.h)
- [cpp/pybind/core/size_vector.cpp](cpp/pybind/core/size_vector.cpp)
- [cpp/pybind/core/tensor.cpp](cpp/pybind/core/tensor.cpp)
- [cpp/pybind/core/tensor_accessor.cpp](cpp/pybind/core/tensor_accessor.cpp)
- [cpp/pybind/core/tensor_converter.cpp](cpp/pybind/core/tensor_converter.cpp)
- [cpp/pybind/core/tensor_converter.h](cpp/pybind/core/tensor_converter.h)
- [cpp/pybind/io/class_io.cpp](cpp/pybind/io/class_io.cpp)
- [cpp/pybind/ml/contrib/contrib_subsample.cpp](cpp/pybind/ml/contrib/contrib_subsample.cpp)
- [cpp/pybind/open3d_pybind.h](cpp/pybind/open3d_pybind.h)
- [cpp/pybind/pipelines/color_map/color_map.cpp](cpp/pybind/pipelines/color_map/color_map.cpp)
- [cpp/pybind/t/io/class_io.cpp](cpp/pybind/t/io/class_io.cpp)
- [cpp/pybind/t/io/sensor.cpp](cpp/pybind/t/io/sensor.cpp)
- [cpp/pybind/visualization/renderoption.cpp](cpp/pybind/visualization/renderoption.cpp)
- [cpp/pybind/visualization/utility.cpp](cpp/pybind/visualization/utility.cpp)
- [cpp/pybind/visualization/visualizer.cpp](cpp/pybind/visualization/visualizer.cpp)
- [cpp/tests/core/EigenConverter.cpp](cpp/tests/core/EigenConverter.cpp)
- [cpp/tests/core/Tensor.cpp](cpp/tests/core/Tensor.cpp)
- [cpp/tests/t/geometry/LineSet.cpp](cpp/tests/t/geometry/LineSet.cpp)
- [python/test/core/test_core.py](python/test/core/test_core.py)
- [python/test/ml/test_contrib_subsample.py](python/test/ml/test_contrib_subsample.py)

</details>



## Purpose and Scope

This document describes the pybind11-based architecture that exposes Open3D's C++ functionality to Python. It covers the binding layer structure, common binding patterns, operator overloading, and the type conversion mechanisms used to bridge C++ and Python. For information about package initialization and device selection, see [7.1](#7.1). For details on Tensor-NumPy conversion mechanics, see [7.3](#7.3).

## Architecture Overview

Open3D uses [pybind11](https://github.com/pybind/pybind11) to create Python bindings for C++ classes and functions. The binding code is organized in [cpp/pybind/](). Each major subsystem has its own binding files that mirror the C++ module structure.

### Binding Layer Organization

```mermaid
graph TB
    subgraph "Python Layer"
        PY_USER["Python User Code"]
        PY_MOD["open3d module"]
    end
    
    subgraph "pybind11 Binding Layer"
        PYBIND_CORE["cpp/pybind/core/<br/>tensor.cpp, device.cpp, etc."]
        PYBIND_GEOM["cpp/pybind/geometry/<br/>pointcloud.cpp, mesh.cpp, etc."]
        PYBIND_VIS["cpp/pybind/visualization/<br/>visualizer.cpp, rendering.cpp"]
        PYBIND_IO["cpp/pybind/io/<br/>class_io.cpp"]
        TYPE_CASTER["tensor_type_caster.h<br/>Automatic conversion"]
        CONVERTERS["tensor_converter.cpp<br/>PyArray↔Tensor"]
        ACCESSORS["tensor_accessor.cpp<br/>__getitem__/__setitem__"]
    end
    
    subgraph "C++ Core"
        CPP_CORE["core::Tensor<br/>core::Device, core::Dtype"]
        CPP_GEOM["geometry::PointCloud<br/>t::geometry::PointCloud"]
        CPP_VIS["visualization::Visualizer<br/>rendering::Open3DScene"]
        CPP_IO["io::ReadPointCloud<br/>io::WritePointCloud"]
    end
    
    PY_USER --> PY_MOD
    PY_MOD --> PYBIND_CORE
    PY_MOD --> PYBIND_GEOM
    PY_MOD --> PYBIND_VIS
    PY_MOD --> PYBIND_IO
    
    PYBIND_CORE --> TYPE_CASTER
    PYBIND_CORE --> CONVERTERS
    PYBIND_CORE --> ACCESSORS
    
    TYPE_CASTER --> CPP_CORE
    CONVERTERS --> CPP_CORE
    ACCESSORS --> CPP_CORE
    
    PYBIND_GEOM --> CPP_GEOM
    PYBIND_VIS --> CPP_VIS
    PYBIND_IO --> CPP_IO
```

**Sources:** [cpp/pybind/core/core.cpp:19-55](), [cpp/pybind/open3d_pybind.h:1-89]()

### Module Hierarchy

| Python Module | Binding Files | C++ Namespace |
|--------------|---------------|---------------|
| `open3d.core` | [cpp/pybind/core/]()|`open3d::core` |
| `open3d.geometry` | [cpp/pybind/geometry/]() | `open3d::geometry` |
| `open3d.t.geometry` | [cpp/pybind/t/geometry/]() | `open3d::t::geometry` |
| `open3d.visualization` | [cpp/pybind/visualization/]() | `open3d::visualization` |
| `open3d.io` | [cpp/pybind/io/]() | `open3d::io` |
| `open3d.t.io` | [cpp/pybind/t/io/]() | `open3d::t::io` |

**Sources:** [cpp/pybind/core/core.cpp:19-37]()

## Two-Phase Binding Pattern

Open3D uses a two-phase pattern to handle circular dependencies between modules. Each binding file implements two functions:

1. **Declarations Phase:** Creates `py::class_` objects and registers them with the module
2. **Definitions Phase:** Defines methods, properties, and bindings on the classes

### Declaration-Definition Flow

```mermaid
graph LR
    subgraph "Phase 1: Declarations"
        DECL_CORE["pybind_core_declarations()<br/>Create py::class_ objects"]
        DECL_GEOM["pybind_geometry_declarations()<br/>Register class types"]
        DECL_VIS["pybind_visualization_declarations()<br/>Register class types"]
    end
    
    subgraph "Phase 2: Definitions"
        DEF_CORE["pybind_core_definitions()<br/>Bind methods/properties"]
        DEF_GEOM["pybind_geometry_definitions()<br/>Bind methods/properties"]
        DEF_VIS["pybind_visualization_definitions()<br/>Bind methods/properties"]
    end
    
    DECL_CORE --> DECL_GEOM
    DECL_GEOM --> DECL_VIS
    DECL_VIS --> DEF_CORE
    DEF_CORE --> DEF_GEOM
    DEF_GEOM --> DEF_VIS
```

**Example: Tensor Binding**

```mermaid
graph TB
    subgraph "Declaration Phase<br/>[tensor.cpp:252-270]()"
        DECL["py::class_<Tensor> tensor<br/>m.def_submodule('core')<br/>Tensor class registered"]
    end
    
    subgraph "Definition Phase<br/>[tensor.cpp:313-789]()"
        INIT["Constructors<br/>py::init from numpy/list/scalar"]
        METHODS["Methods<br/>.def('to', ...)<br/>.def('reshape', ...)<br/>.def('clone', ...)"]
        OPERATORS["Operators<br/>__add__, __sub__, __mul__<br/>__getitem__, __setitem__"]
        STATIC["Static Methods<br/>Tensor.zeros()<br/>Tensor.ones()<br/>Tensor.arange()"]
    end
    
    DECL --> INIT
    DECL --> METHODS
    DECL --> OPERATORS
    DECL --> STATIC
```

**Sources:** [cpp/pybind/core/tensor.cpp:252-270](), [cpp/pybind/core/tensor.cpp:313-789]()

### Implementation Pattern

**Declaration in [cpp/pybind/core/tensor.cpp:252-270]()**
```cpp
void pybind_core_tensor_declarations(py::module& m) {
    py::class_<Tensor> tensor(
            m, "Tensor",
            "A Tensor is a view of a data Blob with shape, stride, data_ptr.");
    // DLPack enums
    py::native_enum<DLDeviceType>(m, "DLDeviceType", ...)
}
```

**Definition in [cpp/pybind/core/tensor.cpp:313-789]()**
```cpp
void pybind_core_tensor_definitions(py::module& m) {
    auto tensor = static_cast<py::class_<Tensor>>(m.attr("Tensor"));
    
    // Constructors
    tensor.def(py::init([](const py::array& np_array, ...) { ... }))
    
    // Methods
    tensor.def("to", &Tensor::To)
          .def("reshape", &Tensor::Reshape)
          .def("clone", &Tensor::Clone)
    
    // Operators
    tensor.def("__add__", ...)
          .def("__getitem__", ...)
}
```

**Sources:** [cpp/pybind/core/tensor.cpp:252-270](), [cpp/pybind/core/tensor.cpp:313-789]()

## Tensor Type Caster

The tensor type caster enables automatic conversion between `core::Tensor` and Python objects in function signatures. This is implemented in [cpp/pybind/core/tensor_type_caster.h]() and included in [cpp/pybind/open3d_pybind.h:44]() to ensure it's available in every compilation unit.

### Type Caster Mechanism

```mermaid
graph LR
    subgraph "Python → C++"
        PY_OBJ["Python Object<br/>(numpy.ndarray, list, etc.)"]
        LOAD["type_caster::load()<br/>Convert to Tensor"]
        CPP_TENSOR["core::Tensor"]
    end
    
    subgraph "C++ → Python"
        CPP_RET["core::Tensor return"]
        CAST["type_caster::cast()<br/>Convert to PyObject"]
        PY_RET["Python Object<br/>(wraps Tensor)"]
    end
    
    PY_OBJ --> LOAD
    LOAD --> CPP_TENSOR
    CPP_RET --> CAST
    CAST --> PY_RET
```

**How It Works:**

The type caster is automatically invoked by pybind11 when a function parameter or return type is `core::Tensor`. It eliminates the need for explicit conversion calls in binding code.

**Sources:** [cpp/pybind/open3d_pybind.h:42-44](), [cpp/pybind/core/tensor.cpp:316-373]()

## Operator Overloading Patterns

Open3D uses macros to systematically bind operators across all numeric types. This ensures consistent behavior between C++ and Python.

### Binary Operator Binding

```mermaid
graph TB
    subgraph "Macro Definition<br/>[tensor.cpp:32-68]()"
        MACRO["BIND_BINARY_OP_ALL_DTYPES_WITH_SCALAR<br/>py_name, cpp_name, self_const"]
    end
    
    subgraph "Expands to Multiple Overloads"
        TENSOR_TENSOR["tensor.def('add', [](Tensor& self, Tensor& other) { ... })"]
        TENSOR_FLOAT["tensor.def('add', [](Tensor& self, float value) { ... })"]
        TENSOR_DOUBLE["tensor.def('add', [](Tensor& self, double value) { ... })"]
        TENSOR_INT32["tensor.def('add', [](Tensor& self, int32_t value) { ... })"]
        TENSOR_OTHER["tensor.def('add', ...)<br/>int8, int16, int64, uint8, etc."]
    end
    
    MACRO --> TENSOR_TENSOR
    MACRO --> TENSOR_FLOAT
    MACRO --> TENSOR_DOUBLE
    MACRO --> TENSOR_INT32
    MACRO --> TENSOR_OTHER
```

**Macro Usage Example from [tensor.cpp:630-641]()**

```cpp
// Binds Tensor.add(Tensor) and Tensor.add(scalar) for all types
BIND_BINARY_OP_ALL_DTYPES_WITH_SCALAR(add, Add, CONST_ARG);

// Expands to:
tensor.def("add", [](const Tensor& self, const Tensor& other) { 
    return self.Add(other); 
});
tensor.def("add", [](Tensor& self, float value) { 
    return self.Add(Scalar(value)); 
});
// ... and 10+ more overloads for different scalar types
```

### Operator Categories

| Python Operator | Macro | C++ Method | Example |
|----------------|-------|------------|---------|
| `+`, `-`, `*`, `/` | `BIND_BINARY_OP_ALL_DTYPES_WITH_SCALAR` | `Add`, `Sub`, `Mul`, `Div` | `tensor + 5` |
| Reverse ops | `BIND_BINARY_R_OP_ALL_DTYPES` | Same as above | `5 + tensor` |
| `sum()`, `mean()` | `BIND_REDUCTION_OP` | `Sum`, `Mean` | `tensor.sum(dim=[0])` |
| `__getitem__` | Custom implementation | `GetItem` | `tensor[0:10]` |
| `__setitem__` | Custom implementation | `SetItem` | `tensor[0] = value` |

**Sources:** [cpp/pybind/core/tensor.cpp:32-194]()

## Tensor Indexing Implementation

Python-style indexing is implemented in [cpp/pybind/core/tensor_accessor.cpp](). This module converts Python index expressions into `TensorKey` objects that the C++ layer understands.

### Index Type Conversion

```mermaid
graph TB
    subgraph "Python Indexing Syntax"
        INT["tensor[0]<br/>int"]
        SLICE["tensor[0:10:2]<br/>slice"]
        LIST["tensor[[1,2,3]]<br/>list"]
        TUPLE["tensor[(1,2,3)]<br/>tuple"]
        NUMPY["tensor[np.array(...)]<br/>ndarray"]
        TENSOR["tensor[o3d_tensor]<br/>Tensor"]
    end
    
    subgraph "Conversion Functions<br/>[tensor_accessor.cpp:25-79]()"
        TO_INDEX["ToTensorKey(int)<br/>→ TensorKey::Index"]
        TO_SLICE["ToTensorKey(slice)<br/>→ TensorKey::Slice"]
        TO_LIST["ToTensorKey(list)<br/>→ TensorKey::IndexTensor"]
        TO_TUPLE["ToTensorKey(tuple)<br/>→ TensorKey::IndexTensor"]
        TO_NUMPY["ToTensorKey(ndarray)<br/>→ TensorKey::IndexTensor"]
        TO_TENSOR["ToTensorKey(Tensor)<br/>→ TensorKey::IndexTensor"]
    end
    
    subgraph "C++ TensorKey<br/>[TensorKey.h]()"
        KEY_INDEX["TensorKey::Index<br/>int64_t index"]
        KEY_SLICE["TensorKey::Slice<br/>start, stop, step"]
        KEY_ADVANCED["TensorKey::IndexTensor<br/>Tensor indices"]
    end
    
    INT --> TO_INDEX --> KEY_INDEX
    SLICE --> TO_SLICE --> KEY_SLICE
    LIST --> TO_LIST --> KEY_ADVANCED
    TUPLE --> TO_TUPLE --> KEY_ADVANCED
    NUMPY --> TO_NUMPY --> KEY_ADVANCED
    TENSOR --> TO_TENSOR --> KEY_ADVANCED
```

**Sources:** [cpp/pybind/core/tensor_accessor.cpp:25-97]()

### __getitem__ and __setitem__ Binding

The binding in [tensor_accessor.cpp:100-191]() handles both single and multi-dimensional indexing:

```python
# Single dimension
t[0]           # TensorKey::Index(0)
t[0:10]        # TensorKey::Slice(0, 10, 1)
t[[0, 2, 4]]   # TensorKey::IndexTensor([0, 2, 4])

# Multiple dimensions
t[0, 1:5]      # [TensorKey::Index(0), TensorKey::Slice(1, 5, 1)]
t[:, [0, 1]]   # [TensorKey::Slice(None, None, None), TensorKey::IndexTensor([0, 1])]
```

**Implementation in [tensor_accessor.cpp:100-147]()**
```cpp
tensor.def("__getitem__", [](const Tensor &tensor, const py::object &index) {
    // Convert Python index to TensorKey
    if (py::isinstance<py::tuple>(index)) {
        // Multi-dimensional indexing: t[0, 1:5, :]
        std::vector<TensorKey> keys = ...;
        return tensor.GetItem(keys);
    } else {
        // Single-dimensional: t[0] or t[0:10]
        TensorKey key = PyHandleToTensorKey(index);
        return tensor.GetItem(key);
    }
});
```

**Sources:** [cpp/pybind/core/tensor_accessor.cpp:100-191]()

## Function Binding Patterns

### I/O Function Bindings

I/O functions use lambda wrappers to handle filesystem paths and release the GIL during blocking operations.

**Pattern from [class_io.cpp:161-177]()**
```cpp
m_io.def(
    "read_point_cloud",
    [](const fs::path &filename, const std::string &format,
       bool remove_nan_points, bool remove_infinite_points,
       bool print_progress) {
        py::gil_scoped_release release;  // Release GIL for I/O
        geometry::PointCloud pcd;
        ReadPointCloud(filename.string(), pcd,
                      {format, remove_nan_points,
                       remove_infinite_points, print_progress});
        return pcd;
    },
    "Function to read PointCloud from file", "filename"_a,
    "format"_a = "auto", "remove_nan_points"_a = false,
    "remove_infinite_points"_a = false, "print_progress"_a = false);
```

**Key Patterns:**
- `fs::path` parameters are automatically converted from Python strings
- `py::gil_scoped_release` releases the GIL during blocking I/O
- Named arguments use the `"name"_a` syntax
- Default values are specified directly in the binding

**Sources:** [cpp/pybind/io/class_io.cpp:161-177](), [cpp/pybind/t/io/class_io.cpp:127-143]()

### Visualization Callback Registration

Visualizer bindings expose callback registration methods that accept Python callables.

**From [visualizer.cpp:83-88]()**
```cpp
visualizer
    .def("register_animation_callback",
         &Visualizer::RegisterAnimationCallback,
         "Function to register a callback function for animation. The "
         "callback function returns if UpdateGeometry() needs to be run.",
         "callback_func"_a)
```

**Python Usage:**
```python
vis = o3d.visualization.Visualizer()
def animation_callback(vis):
    # Update geometry
    return True  # Need to call UpdateGeometry()

vis.register_animation_callback(animation_callback)
```

**Sources:** [cpp/pybind/visualization/visualizer.cpp:83-88](), [cpp/pybind/visualization/visualizer.cpp:186-236]()

## Conversion Utilities

### NumPy ↔ Tensor Conversion

The [tensor_converter.cpp]() module provides explicit conversion functions used in constructors and converters.

```mermaid
graph LR
    subgraph "Python → C++"
        NP["numpy.ndarray"]
        PY_LIST["Python list"]
        PY_TUPLE["Python tuple"]
        SCALAR["Python scalar"]
        
        ARRAY_FUNC["PyArrayToTensor()<br/>[converter.cpp:98-122]()"]
        LIST_FUNC["PyListToTensor()<br/>[converter.cpp:124-131]()"]
        TUPLE_FUNC["PyTupleToTensor()<br/>[converter.cpp:133-140]()"]
        SCALAR_FUNCS["IntToTensor()<br/>DoubleToTensor()<br/>BoolToTensor()"]
    end
    
    subgraph "C++ → Python"
        TENSOR["core::Tensor"]
        TO_NP["TensorToPyArray()<br/>[converter.cpp:36-96]()"]
        NP_OUT["numpy.ndarray<br/>(shares memory)"]
    end
    
    NP --> ARRAY_FUNC --> TENSOR
    PY_LIST --> LIST_FUNC --> TENSOR
    PY_TUPLE --> TUPLE_FUNC --> TENSOR
    SCALAR --> SCALAR_FUNCS --> TENSOR
    
    TENSOR --> TO_NP --> NP_OUT
```

**Memory Management in TensorToPyArray ([converter.cpp:36-96]()**

The conversion creates a NumPy array that shares memory with the Tensor through a capsule-based ownership mechanism:

```cpp
Tensor* base_tensor = new Tensor(tensor);  // Heap-allocated copy
py::capsule base_tensor_capsule(base_tensor, "open3d::Tensor",
                                capsule_destructor);
return py::array(py_dtype, py_shape, py_strides, tensor.GetDataPtr(),
                 base_tensor_capsule);  // NumPy array references capsule
```

When the NumPy array is deleted, the capsule destructor is called, which deletes the base Tensor and decrements the reference count on the underlying `Blob`.

**Sources:** [cpp/pybind/core/tensor_converter.cpp:36-96](), [cpp/pybind/core/tensor_converter.cpp:98-140]()

## Common Header and Macros

### open3d_pybind.h

All binding files include [cpp/pybind/open3d_pybind.h]() which provides:

| Include | Purpose |
|---------|---------|
| `pybind11/pybind11.h` | Core pybind11 functionality |
| `pybind11/numpy.h` | NumPy array support |
| `pybind11/stl.h` | STL container conversion |
| `pybind11/eigen.h` | Eigen matrix conversion |
| `pybind11/functional.h` | std::function support |
| `pybind11/native_enum.h` | Python enum support |
| `tensor_type_caster.h` | Automatic Tensor conversion |

**Opaque Type Declarations ([open3d_pybind.h:54-70]()**

```cpp
PYBIND11_MAKE_OPAQUE(std::vector<int>);
PYBIND11_MAKE_OPAQUE(std::vector<double>);
PYBIND11_MAKE_OPAQUE(std::vector<Eigen::Vector3d>);
// etc.
```

These declarations prevent automatic conversion of STL containers, allowing them to be exposed as Python buffer protocol objects for better performance.

**Sources:** [cpp/pybind/open3d_pybind.h:1-89]()

### Utility Functions

**Default Constructor Binding ([open3d_pybind.h:76-78]()**
```cpp
template <typename T, typename Class_>
void bind_default_constructor(Class_ &cl) {
    cl.def(py::init([]() { return new T(); }), "Default constructor");
}
```

**Copy Functions Binding ([open3d_pybind.h:80-85]()**
```cpp
template <typename T, typename Class_>
void bind_copy_functions(Class_ &cl) {
    cl.def(py::init([](const T &cp) { return new T(cp); }), "Copy constructor");
    cl.def("__copy__", [](T &v) { return T(v); });
    cl.def("__deepcopy__", [](T &v, py::dict &memo) { return T(v); });
}
```

**Sources:** [cpp/pybind/open3d_pybind.h:76-85]()

## Module Initialization Flow

```mermaid
graph TD
    START["Python: import open3d"]
    
    subgraph "C++ Entry Point"
        PYBIND_INIT["PYBIND11_MODULE(pybind, m)<br/>(auto-generated)"]
    end
    
    subgraph "Declaration Phase"
        DECL_CORE["pybind_core_declarations(m)"]
        DECL_GEOM["pybind_geometry_declarations(m)"]
        DECL_VIS["pybind_visualization_declarations(m)"]
        DECL_IO["pybind_io_declarations(m)"]
        DECL_T["pybind_t_declarations(m)"]
    end
    
    subgraph "Definition Phase"
        DEF_CORE["pybind_core_definitions(m)"]
        DEF_GEOM["pybind_geometry_definitions(m)"]
        DEF_VIS["pybind_visualization_definitions(m)"]
        DEF_IO["pybind_io_definitions(m)"]
        DEF_T["pybind_t_definitions(m)"]
    end
    
    LOADED["open3d module loaded<br/>Python objects available"]
    
    START --> PYBIND_INIT
    
    PYBIND_INIT --> DECL_CORE
    DECL_CORE --> DECL_GEOM
    DECL_GEOM --> DECL_VIS
    DECL_VIS --> DECL_IO
    DECL_IO --> DECL_T
    
    DECL_T --> DEF_CORE
    DEF_CORE --> DEF_GEOM
    DEF_GEOM --> DEF_VIS
    DEF_VIS --> DEF_IO
    DEF_IO --> DEF_T
    
    DEF_T --> LOADED
```

**Sources:** [cpp/pybind/core/core.cpp:19-55]()

## Summary

Open3D's Python binding architecture provides:

1. **Systematic Organization:** Two-phase declaration/definition pattern handles circular dependencies
2. **Automatic Type Conversion:** Type casters eliminate manual conversion boilerplate
3. **Operator Overloading:** Macros ensure consistent operator support across numeric types
4. **Memory Safety:** Capsule-based memory management enables zero-copy NumPy interop
5. **Pythonic APIs:** Custom `__getitem__`/`__setitem__` implementations support NumPy-style indexing
6. **Performance:** GIL release during blocking operations and opaque container types

The binding layer is deliberately minimal, delegating complex logic to C++ while providing intuitive Python interfaces.

**Sources:** [cpp/pybind/core/tensor.cpp:1-789](), [cpp/pybind/core/tensor_converter.cpp:1-280](), [cpp/pybind/core/tensor_accessor.cpp:1-191](), [cpp/pybind/open3d_pybind.h:1-89]()

---

# Page: Tensor-NumPy Interoperability

# Tensor-NumPy Interoperability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/open3d/core/CMakeLists.txt](cpp/open3d/core/CMakeLists.txt)
- [cpp/open3d/core/EigenConverter.cpp](cpp/open3d/core/EigenConverter.cpp)
- [cpp/open3d/core/EigenConverter.h](cpp/open3d/core/EigenConverter.h)
- [cpp/open3d/core/Tensor.cpp](cpp/open3d/core/Tensor.cpp)
- [cpp/open3d/core/Tensor.h](cpp/open3d/core/Tensor.h)
- [cpp/pybind/core/core.cpp](cpp/pybind/core/core.cpp)
- [cpp/pybind/core/core.h](cpp/pybind/core/core.h)
- [cpp/pybind/core/size_vector.cpp](cpp/pybind/core/size_vector.cpp)
- [cpp/pybind/core/tensor.cpp](cpp/pybind/core/tensor.cpp)
- [cpp/pybind/pipelines/color_map/color_map.cpp](cpp/pybind/pipelines/color_map/color_map.cpp)
- [cpp/tests/core/EigenConverter.cpp](cpp/tests/core/EigenConverter.cpp)
- [cpp/tests/core/Tensor.cpp](cpp/tests/core/Tensor.cpp)
- [cpp/tests/t/geometry/LineSet.cpp](cpp/tests/t/geometry/LineSet.cpp)
- [python/test/core/test_core.py](python/test/core/test_core.py)

</details>



This document describes how Open3D's `core::Tensor` class interoperates with NumPy arrays and other Python array libraries through the DLPack protocol. This enables efficient, often zero-copy, data exchange between Open3D's C++ tensor operations and Python's scientific computing ecosystem.

For information about the core Tensor system itself, see [Tensor System](#3.1). For Python binding architecture more broadly, see [Python Bindings Architecture](#7.2).

---

## Architecture Overview

The Tensor-NumPy interoperability system consists of three main layers that bridge C++ and Python:

```mermaid
graph TB
    subgraph "Python Layer"
        NP["NumPy ndarray"]
        TORCH["PyTorch Tensor"]
        TF["TensorFlow Tensor"]
        O3D_PY["open3d.core.Tensor<br/>(Python object)"]
    end
    
    subgraph "DLPack Protocol Layer"
        DLPACK["DLPack Capsule<br/>Zero-copy exchange"]
        DLMT["DLManagedTensor<br/>DLManagedTensorVersioned"]
    end
    
    subgraph "Binding Layer"
        PYBIND["pybind11 type_caster"]
        CONVERTER["tensor_converter.cpp<br/>PyArrayToTensor<br/>TensorToPyArray"]
        ACCESSOR["tensor_accessor.cpp<br/>__getitem__/__setitem__"]
    end
    
    subgraph "C++ Layer"
        TENSOR["core::Tensor"]
        BLOB["core::Blob<br/>Memory management"]
        DEVICE["core::Device<br/>CPU/CUDA/SYCL"]
        DTYPE["core::Dtype<br/>Type system"]
    end
    
    NP --> CONVERTER
    O3D_PY --> PYBIND
    PYBIND --> CONVERTER
    CONVERTER --> TENSOR
    
    TORCH --> DLPACK
    TF --> DLPACK
    O3D_PY --> DLPACK
    DLPACK --> DLMT
    DLMT --> TENSOR
    
    TENSOR --> BLOB
    TENSOR --> DEVICE
    TENSOR --> DTYPE
    
    ACCESSOR --> TENSOR
    O3D_PY -.-> ACCESSOR

    style DLPACK fill:#ffe1e1
    style CONVERTER fill:#fff4e1
    style TENSOR fill:#e1f5ff
```

**Key Components:**
- **tensor_converter.cpp**: Handles bidirectional conversion between NumPy arrays and Tensors
- **DLPack Protocol**: Enables zero-copy exchange with PyTorch, TensorFlow, and other libraries
- **pybind11 type_caster**: Automatic type conversion in Python bindings
- **core::Blob**: Reference-counted memory buffer shared between Python and C++

Sources: [cpp/pybind/core/tensor.cpp:1-30](), [cpp/open3d/core/Tensor.cpp:1-56](), [cpp/open3d/core/Tensor.h:1-46]()

---

## Memory Model

The interoperability system supports both **shared memory** (zero-copy) and **copied memory** operations, depending on the use case:

```mermaid
graph LR
    subgraph "Zero-Copy Path"
        NP1["NumPy array<br/>on CPU"]
        BLOB1["core::Blob<br/>with custom deleter"]
        TENSOR1["core::Tensor<br/>shares memory"]
        
        NP1 -->|"Tensor(np_array, inplace=True)"| BLOB1
        BLOB1 --> TENSOR1
        TENSOR1 -.->|"shared pointer"| BLOB1
        BLOB1 -.->|"keeps alive"| NP1
    end
    
    subgraph "Copy Path"
        NP2["NumPy array"]
        BLOB2["core::Blob<br/>owns memory"]
        TENSOR2["core::Tensor<br/>independent copy"]
        
        NP2 -->|"Tensor(np_array, inplace=False)"| BLOB2
        BLOB2 --> TENSOR2
    end
    
    subgraph "Device Transfer Path"
        CPU["NumPy on CPU"]
        GPU_BLOB["core::Blob<br/>CUDA memory"]
        GPU_TENSOR["core::Tensor<br/>on CUDA"]
        
        CPU -->|"Tensor(np_array, device='CUDA:0')"| GPU_BLOB
        GPU_BLOB --> GPU_TENSOR
    end
```

**Memory Ownership Rules:**
1. **Inplace conversion**: Tensor wraps existing NumPy memory without copying
2. **Copy conversion**: Tensor allocates new memory and copies data
3. **Device transfer**: Always requires a copy when moving between CPU/CUDA/SYCL
4. **Lifetime management**: `core::Blob` uses shared_ptr with custom deleters to ensure memory remains valid

Sources: [cpp/open3d/core/Tensor.h:95-173](), [cpp/open3d/core/Blob.h](), [cpp/pybind/core/tensor.cpp:316-329]()

---

## DLPack Protocol Implementation

Open3D implements the DLPack protocol for zero-copy tensor exchange with PyTorch, TensorFlow, and other libraries:

```mermaid
graph TB
    subgraph "DLPack Export: Open3D → Other Libraries"
        O3D_EXPORT["core::Tensor"]
        DLMT_CREATE["Open3DDLManagedTensor::Create<br/>Creates DLManagedTensorVersioned"]
        DLMT_STRUCT["DLManagedTensorVersioned<br/>manager_ctx<br/>deleter<br/>dl_tensor"]
        CAPSULE["Python Capsule"]
        TARGET["PyTorch/TF"]
        
        O3D_EXPORT -->|"ToDLPack()"| DLMT_CREATE
        DLMT_CREATE --> DLMT_STRUCT
        DLMT_STRUCT --> CAPSULE
        CAPSULE --> TARGET
    end
    
    subgraph "DLPack Import: Other Libraries → Open3D"
        SOURCE["PyTorch/TF"]
        CAPSULE2["Python Capsule"]
        DLMT_PARSE["Parse DLManagedTensor"]
        O3D_IMPORT["core::Tensor"]
        
        SOURCE --> CAPSULE2
        CAPSULE2 --> DLMT_PARSE
        DLMT_PARSE -->|"FromDLPack()"| O3D_IMPORT
    end
    
    subgraph "DLPack Structure"
        DL_DEVICE["DLDevice<br/>device_type: CPU/CUDA/OneAPI<br/>device_id: int"]
        DL_DTYPE["DLDataType<br/>code: Float/Int/UInt/Bool<br/>bits: 8/16/32/64<br/>lanes: 1"]
        DL_TENSOR["DLTensor<br/>data ptr<br/>shape<br/>strides<br/>byte_offset"]
        
        DL_TENSOR --> DL_DEVICE
        DL_TENSOR --> DL_DTYPE
    end

    style CAPSULE fill:#ffe1e1
    style DLMT_STRUCT fill:#fff4e1
```

**DLPack Device Type Mapping:**

| Open3D Device | DLPack Device Type | Notes |
|---------------|-------------------|-------|
| `CPU:0` | `kDLCPU` | Standard CPU memory |
| `CUDA:n` | `kDLCUDA` | CUDA device n |
| `SYCL:n` | `kDLOneAPI` | Intel OneAPI/SYCL device n |

**Data Type Conversion:**
- The system maps between `core::Dtype` and `DLDataType` structures
- Supports Float32/64, Int8/16/32/64, UInt8/16/32/64, Bool
- DLPack requires `lanes == 1` (no vectorization)

Sources: [cpp/open3d/core/Tensor.cpp:43-213](), [cpp/open3d/core/DLPack.h](), [cpp/pybind/core/tensor.cpp:258-269]()

---

## Conversion Functions

### NumPy to Tensor Conversion

The primary conversion function is `PyArrayToTensor`, which handles NumPy arrays in Python bindings:

**Conversion Flow:**

```mermaid
graph TD
    START["py::array (NumPy)"]
    CHECK_CONT["Check contiguous"]
    CHECK_DEVICE["Check device placement"]
    CHECK_DTYPE["Parse dtype"]
    
    INPLACE["Inplace=True"]
    COPY["Inplace=False"]
    
    WRAP["Wrap memory<br/>Blob with no-op deleter"]
    ALLOC["Allocate new memory<br/>Blob owns memory"]
    
    MEMCPY["MemoryManager::MemcpyFromHost"]
    RESULT["core::Tensor"]
    
    START --> CHECK_CONT
    CHECK_CONT --> CHECK_DEVICE
    CHECK_DEVICE --> CHECK_DTYPE
    
    CHECK_DTYPE --> INPLACE
    CHECK_DTYPE --> COPY
    
    INPLACE --> WRAP
    COPY --> ALLOC
    ALLOC --> MEMCPY
    
    WRAP --> RESULT
    MEMCPY --> RESULT
```

**Key Constructor Signatures (Python):**

From [cpp/pybind/core/tensor.cpp:316-373]():

```cpp
// From NumPy array
tensor.def(py::init([](const py::array& np_array, 
                       std::optional<Dtype> dtype,
                       std::optional<Device> device) {
    Tensor t = PyArrayToTensor(np_array, /*inplace=*/false);
    if (dtype.has_value()) { t = t.To(dtype.value()); }
    if (device.has_value()) { t = t.To(device.value()); }
    return t;
}));

// From scalar values (bool, int, float)
tensor.def(py::init([](bool scalar_value, ...) { 
    return BoolToTensor(scalar_value, dtype, device); 
}));
tensor.def(py::init([](int64_t scalar_value, ...) { 
    return IntToTensor(scalar_value, dtype, device); 
}));
tensor.def(py::init([](double scalar_value, ...) { 
    return DoubleToTensor(scalar_value, dtype, device); 
}));

// From nested lists/tuples
tensor.def(py::init([](const py::list& shape, ...) { 
    return PyListToTensor(shape, dtype, device); 
}));
```

Sources: [cpp/pybind/core/tensor.cpp:316-373](), [cpp/pybind/core/tensor_converter.h]()

### Tensor to NumPy Conversion

Conversion back to NumPy is handled through the `TensorToPyArray` function and the `.cpu().numpy()` pattern:

**Typical Usage Pattern:**
```python
# Convert Tensor to NumPy
tensor = o3c.Tensor([1, 2, 3], device=device)
np_array = tensor.cpu().numpy()  # Ensures CPU placement first
```

**Conversion Steps:**
1. Ensure Tensor is on CPU (`.cpu()` may trigger device transfer)
2. Ensure Tensor is contiguous (`.contiguous()` if needed)
3. Create NumPy array wrapping Tensor memory (or copy if necessary)
4. Tensor's `core::Blob` keeps memory alive while NumPy array exists

Sources: [python/test/core/test_core.py:133-172]()

---

## Type System Mapping

The conversion between Open3D's `core::Dtype` and NumPy/DLPack types:

```mermaid
graph LR
    subgraph "Open3D Dtypes"
        O3D_F32["core::Float32"]
        O3D_F64["core::Float64"]
        O3D_I32["core::Int32"]
        O3D_I64["core::Int64"]
        O3D_U8["core::UInt8"]
        O3D_BOOL["core::Bool"]
    end
    
    subgraph "DLPack Types"
        DL_F32["DLDataType<br/>code=kDLFloat<br/>bits=32"]
        DL_F64["DLDataType<br/>code=kDLFloat<br/>bits=64"]
        DL_I32["DLDataType<br/>code=kDLInt<br/>bits=32"]
        DL_I64["DLDataType<br/>code=kDLInt<br/>bits=64"]
        DL_U8["DLDataType<br/>code=kDLUInt<br/>bits=8"]
        DL_BOOL["DLDataType<br/>code=kDLBool<br/>bits=8"]
    end
    
    subgraph "NumPy Types"
        NP_F32["np.float32"]
        NP_F64["np.float64"]
        NP_I32["np.int32"]
        NP_I64["np.int64"]
        NP_U8["np.uint8"]
        NP_BOOL["np.bool_"]
    end
    
    O3D_F32 <--> DL_F32
    O3D_F64 <--> DL_F64
    O3D_I32 <--> DL_I32
    O3D_I64 <--> DL_I64
    O3D_U8 <--> DL_U8
    O3D_BOOL <--> DL_BOOL
    
    DL_F32 <--> NP_F32
    DL_F64 <--> NP_F64
    DL_I32 <--> NP_I32
    DL_I64 <--> NP_I64
    DL_U8 <--> NP_U8
    DL_BOOL <--> NP_BOOL
```

**Type Conversion Functions:**

From [cpp/open3d/core/Tensor.cpp:43-113]():

```cpp
// Dtype to DLPack
static DLDataTypeCode DtypeToDLDataTypeCode(const Dtype& dtype) {
    if (dtype == core::Float32) return DLDataTypeCode::kDLFloat;
    if (dtype == core::Int64) return DLDataTypeCode::kDLInt;
    if (dtype == core::Bool) return DLDataTypeCode::kDLBool;
    // ... etc
}

// DLPack to Dtype
static Dtype DLDataTypeToDtype(const DLDataType& dltype) {
    switch (dltype.code) {
        case DLDataTypeCode::kDLFloat:
            return (dltype.bits == 32) ? core::Float32 : core::Float64;
        case DLDataTypeCode::kDLInt:
            // Check bits to determine Int8/16/32/64
        // ... etc
    }
}
```

**Automatic Type Inference:**

From [python/test/core/test_core.py:204-226]():

```python
# Integer inference
t = o3c.Tensor.arange(0, 5)  # Infers Int64
assert t.dtype == o3c.int64

# Float inference  
t = o3c.Tensor.arange(0.0, 5.0)  # Infers Float64
assert t.dtype == o3c.float64

# Explicit type casting
t = o3c.Tensor([1.5, 2.7], dtype=o3c.int32)  # Casts to Int32
```

Sources: [cpp/open3d/core/Tensor.cpp:43-113](), [python/test/core/test_core.py:53-68](), [python/test/core/test_core.py:204-226]()

---

## Device Handling in Conversions

Device placement is a critical aspect of tensor conversion, as it determines where computation occurs:

**Device Transfer Flow:**

```mermaid
graph TB
    subgraph "NumPy Source"
        NP_CPU["NumPy array<br/>Always on CPU"]
    end
    
    subgraph "Tensor Creation"
        PARSE["Parse device argument"]
        CPU_PATH["Device == CPU:0"]
        CUDA_PATH["Device == CUDA:n"]
        SYCL_PATH["Device == SYCL:n"]
    end
    
    subgraph "Memory Operations"
        WRAP_CPU["Wrap or copy on CPU<br/>Blob on CPU:0"]
        ALLOC_CUDA["Allocate CUDA memory<br/>Blob on CUDA:n"]
        ALLOC_SYCL["Allocate SYCL memory<br/>Blob on SYCL:n"]
        
        MEMCPY_CUDA["MemoryManager::<br/>MemcpyFromHost<br/>CPU → CUDA"]
        MEMCPY_SYCL["MemoryManager::<br/>MemcpyFromHost<br/>CPU → SYCL"]
    end
    
    subgraph "Result Tensors"
        T_CPU["Tensor on CPU:0"]
        T_CUDA["Tensor on CUDA:n"]
        T_SYCL["Tensor on SYCL:n"]
    end
    
    NP_CPU --> PARSE
    PARSE --> CPU_PATH
    PARSE --> CUDA_PATH
    PARSE --> SYCL_PATH
    
    CPU_PATH --> WRAP_CPU
    CUDA_PATH --> ALLOC_CUDA
    SYCL_PATH --> ALLOC_SYCL
    
    ALLOC_CUDA --> MEMCPY_CUDA
    ALLOC_SYCL --> MEMCPY_SYCL
    
    WRAP_CPU --> T_CPU
    MEMCPY_CUDA --> T_CUDA
    MEMCPY_SYCL --> T_SYCL
```

**Device Selection in Python:**

From [cpp/pybind/core/tensor.cpp:272-310]():

```python
# Create on CPU (zero-copy possible)
t = o3c.Tensor(np_array)  # Default: CPU:0

# Create on CUDA (requires copy)
t = o3c.Tensor(np_array, device=o3c.Device("CUDA:0"))

# Transfer between devices
t_cpu = t_cuda.to(o3c.Device("CPU:0"), copy=True)

# DLPack device handling
dl_device = t.__dlpack_device__()  # Returns (device_type, device_id)
```

**DLPack Device Mapping:**

From [cpp/pybind/core/tensor.cpp:273-310]():

```cpp
Device to_device;
switch (optional_dl_device.value().first) {
    case DLDeviceType::kDLCPU:
        to_device = Device("CPU:0");
        break;
    case DLDeviceType::kDLCUDA:
        to_device = Device(fmt::format("CUDA:{}", device_id));
        break;
    case DLDeviceType::kDLOneAPI:
        to_device = Device(fmt::format("SYCL:{}", device_id));
        break;
}
```

Sources: [cpp/pybind/core/tensor.cpp:272-310](), [cpp/open3d/core/Tensor.cpp:186-205](), [cpp/open3d/core/MemoryManager.cpp]()

---

## Python Binding Layer

The pybind11 binding layer provides seamless integration between Python and C++:

**Binding Architecture:**

```mermaid
graph TB
    subgraph "Python API"
        CTOR["o3c.Tensor(...)<br/>__init__"]
        GETITEM["tensor[index]<br/>__getitem__"]
        SETITEM["tensor[index] = value<br/>__setitem__"]
        TO_NUMPY["tensor.cpu().numpy()"]
        DLPACK_EXPORT["tensor.__dlpack__()"]
        DLPACK_IMPORT["o3c.Tensor.from_dlpack(capsule)"]
    end
    
    subgraph "pybind11 Bindings"
        TENSOR_CPP["tensor.cpp<br/>py::init<>()"]
        ACCESSOR["tensor_accessor.cpp<br/>__getitem__/__setitem__"]
        CONVERTER["tensor_converter.cpp<br/>type_caster"]
        TYPE_CASTER["tensor_type_caster.h<br/>Automatic conversions"]
    end
    
    subgraph "C++ Implementation"
        TENSOR_CLASS["core::Tensor"]
        GETITEM_IMPL["Tensor::GetItem()"]
        SETITEM_IMPL["Tensor::SetItem()"]
        DLPACK_CREATE["Open3DDLManagedTensor::Create"]
        DLPACK_FROM["Tensor::FromDLPack()"]
    end
    
    CTOR --> TENSOR_CPP
    GETITEM --> ACCESSOR
    SETITEM --> ACCESSOR
    TO_NUMPY --> CONVERTER
    DLPACK_EXPORT --> DLPACK_CREATE
    DLPACK_IMPORT --> DLPACK_FROM
    
    TENSOR_CPP --> CONVERTER
    ACCESSOR --> GETITEM_IMPL
    ACCESSOR --> SETITEM_IMPL
    CONVERTER --> TYPE_CASTER
    
    TYPE_CASTER --> TENSOR_CLASS
    GETITEM_IMPL --> TENSOR_CLASS
    SETITEM_IMPL --> TENSOR_CLASS
    DLPACK_CREATE --> TENSOR_CLASS
    DLPACK_FROM --> TENSOR_CLASS

    style CONVERTER fill:#fff4e1
    style TYPE_CASTER fill:#ffe1e1
```

**Key Binding Functions:**

From [cpp/pybind/core/tensor.cpp:252-270]():

```cpp
void pybind_core_tensor_declarations(py::module& m) {
    py::class_<Tensor> tensor(m, "Tensor", 
        "A Tensor is a view of a data Blob with shape, stride, data_ptr.");
    
    // Expose DLPack device types
    py::native_enum<DLDeviceType>(m, "DLDeviceType", "enum.Enum")
        .value("CPU", DLDeviceType::kDLCPU)
        .value("CUDA", DLDeviceType::kDLCUDA)
        .value("ONE_API", DLDeviceType::kDLOneAPI);
}
```

**NumPy-like Indexing:**

The tensor accessor provides NumPy-compatible indexing through pybind11:

From [cpp/pybind/core/tensor.cpp:23-24]():

```cpp
#include "pybind/core/tensor_accessor.h"  // __getitem__/__setitem__

// Enables: tensor[0, 1:3, ::2] = value
```

Sources: [cpp/pybind/core/tensor.cpp:1-270](), [cpp/pybind/core/tensor_converter.h](), [cpp/pybind/core/tensor_accessor.cpp]()

---

## Usage Examples

### Basic NumPy Conversion

```python
import open3d.core as o3c
import numpy as np

# NumPy → Tensor (copy)
np_array = np.array([[1, 2, 3], [4, 5, 6]], dtype=np.float32)
tensor = o3c.Tensor(np_array)

# Tensor → NumPy
np_result = tensor.cpu().numpy()

# Shape and dtype preserved
assert tensor.shape == o3c.SizeVector([2, 3])
assert tensor.dtype == o3c.float32
```

### Zero-Copy with DLPack

```python
import torch

# PyTorch → Open3D (zero-copy)
torch_tensor = torch.ones(10, 3, device='cuda:0')
o3d_tensor = o3c.Tensor.from_dlpack(torch_tensor)

# Open3D → PyTorch (zero-copy)
o3d_tensor = o3c.Tensor.ones((10, 3), o3c.float32, o3c.Device("CUDA:0"))
torch_tensor = torch.from_dlpack(o3d_tensor)

# Memory is shared
o3d_tensor[0] = 42
assert torch_tensor[0, 0] == 42
```

### Device Transfers

```python
# Create on CPU from NumPy
cpu_tensor = o3c.Tensor(np.random.rand(100, 100))

# Transfer to GPU
gpu_tensor = cpu_tensor.to(o3c.Device("CUDA:0"))

# Transfer back to CPU for NumPy
np_result = gpu_tensor.cpu().numpy()
```

### Type Conversion

```python
# Automatic type casting
float_array = np.array([1.5, 2.7, 3.9])
int_tensor = o3c.Tensor(float_array, dtype=o3c.int32)
# Result: [1, 2, 3]

# Manual conversion
tensor = o3c.Tensor([1, 2, 3], dtype=o3c.int64)
float_tensor = tensor.to(o3c.float32)
```

Sources: [python/test/core/test_core.py:133-172](), [python/test/core/test_core.py:373-428]()

---

## Related Systems

**Eigen Converter**: For conversions between `core::Tensor` and Eigen matrices, see `core::eigen_converter` in [cpp/open3d/core/EigenConverter.h]() and [cpp/open3d/core/EigenConverter.cpp](). This provides functions like:
- `TensorToEigenMatrixXd()` - Converts Tensor to Eigen::MatrixXd
- `EigenMatrixToTensor()` - Converts Eigen matrix to Tensor
- `TensorToEigenVector3dVector()` - Converts (N,3) Tensor to vector of Eigen::Vector3d

Sources: [cpp/open3d/core/EigenConverter.h:1-155](), [cpp/open3d/core/EigenConverter.cpp:1-195]()

---

# Page: Machine Learning Integration

# Machine Learning Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/filament/filament_build.cmake](3rdparty/filament/filament_build.cmake)
- [3rdparty/filament/filament_download.cmake](3rdparty/filament/filament_download.cmake)
- [3rdparty/openblas/openblas.cmake](3rdparty/openblas/openblas.cmake)
- [cpp/open3d/ml/pytorch/CMakeLists.txt](cpp/open3d/ml/pytorch/CMakeLists.txt)
- [cpp/open3d/ml/tensorflow/CMakeLists.txt](cpp/open3d/ml/tensorflow/CMakeLists.txt)
- [cpp/open3d/visualization/rendering/filament/FilamentEngine.cpp](cpp/open3d/visualization/rendering/filament/FilamentEngine.cpp)
- [cpp/open3d/visualization/rendering/filament/FilamentEngine.h](cpp/open3d/visualization/rendering/filament/FilamentEngine.h)
- [cpp/pybind/make_python_package.cmake](cpp/pybind/make_python_package.cmake)
- [python/open3d/__init__.py](python/open3d/__init__.py)
- [util/install_deps_ubuntu.sh](util/install_deps_ubuntu.sh)

</details>



## Purpose and Scope

This document describes Open3D's machine learning integration, which provides custom operations for PyTorch and TensorFlow. These operations enable efficient 3D deep learning tasks such as point cloud convolutions, neighborhood search, and voxelization. The ML operations are compiled as separate shared libraries (`open3d_torch_ops` and `open3d_tf_ops`) that integrate with the respective ML frameworks while leveraging Open3D's core tensor system and device abstraction.

For information about the core tensor system that underpins these ML operations, see [Tensor System](#3.1). For details on how these operations are exposed to Python, see [Python Bindings Architecture](#7.2).

## System Architecture

The ML integration consists of two parallel implementations: one for PyTorch and one for TensorFlow. Each is built as a separate shared library that can be loaded independently based on the user's ML framework of choice.

```mermaid
graph TB
    subgraph "Python User Space"
        USER["User Application<br/>PyTorch or TensorFlow"]
        ML_IMPORT["import open3d.ml"]
    end

    subgraph "Open3D Python Package"
        INIT["open3d.__init__<br/>Module initialization"]
        ML_MODULE["open3d.ml<br/>Python ML module"]
        BUILD_CONFIG["_build_config<br/>BUILD_CUDA_MODULE flag"]
    end

    subgraph "Compiled ML Operations"
        TORCH_CPU["open3d_torch_ops<br/>cpu/open3d_torch_ops.so"]
        TORCH_CUDA["open3d_torch_ops<br/>cuda/open3d_torch_ops.so"]
        TF_CPU["open3d_tf_ops<br/>cpu/open3d_tf_ops.so"]
        TF_CUDA["open3d_tf_ops<br/>cuda/open3d_tf_ops.so"]
    end

    subgraph "ML Frameworks"
        PYTORCH["PyTorch<br/>libtorch"]
        TENSORFLOW["TensorFlow<br/>libtensorflow_framework"]
    end

    subgraph "Open3D Core"
        CORE_LIB["Open3D::Open3D<br/>Core library"]
        TENSOR["core::Tensor<br/>Device-agnostic arrays"]
        TBB["TBB::tbb<br/>Parallelization"]
    end

    subgraph "Device Backends"
        CPU_IMPL["CPU Implementations<br/>*.cpp kernels"]
        CUDA_IMPL["CUDA Implementations<br/>*.cu kernels"]
    end

    USER --> ML_IMPORT
    ML_IMPORT --> INIT
    INIT --> ML_MODULE
    INIT --> BUILD_CONFIG
    
    ML_MODULE --> TORCH_CPU
    ML_MODULE --> TORCH_CUDA
    ML_MODULE --> TF_CPU
    ML_MODULE --> TF_CUDA
    
    TORCH_CPU --> PYTORCH
    TORCH_CUDA --> PYTORCH
    TF_CPU --> TENSORFLOW
    TF_CUDA --> TENSORFLOW
    
    TORCH_CPU --> CORE_LIB
    TORCH_CUDA --> CORE_LIB
    TF_CPU --> CORE_LIB
    TF_CUDA --> CORE_LIB
    
    CORE_LIB --> TENSOR
    CORE_LIB --> TBB
    
    TORCH_CPU --> CPU_IMPL
    TORCH_CUDA --> CUDA_IMPL
    TF_CPU --> CPU_IMPL
    TF_CUDA --> CUDA_IMPL
```

**Sources:** [python/open3d/__init__.py:158-166](), [cpp/open3d/ml/pytorch/CMakeLists.txt:1-180](), [cpp/open3d/ml/tensorflow/CMakeLists.txt:1-209]()

## PyTorch Operations Library

The `open3d_torch_ops` library provides custom PyTorch operations for 3D deep learning. It is built as a shared library that extends PyTorch's C++ API.

### Build Configuration

The PyTorch operations are configured and built by [cpp/open3d/ml/pytorch/CMakeLists.txt:1-180](). Key configuration steps include:

| Configuration Aspect | Details |
|---------------------|---------|
| **Library Name** | `open3d_torch_ops` |
| **Type** | Shared library (`.so`/`.dll`/`.dylib`) |
| **Output Directory** | `cpu/` or `cuda/` subdirectory based on `BUILD_CUDA_MODULE` |
| **Prefix** | Empty (no "lib" prefix) [cpp/open3d/ml/pytorch/CMakeLists.txt:130]() |
| **Debug Postfix** | `_debug` [cpp/open3d/ml/pytorch/CMakeLists.txt:131]() |
| **RPATH** | `@loader_path/..` (macOS) or `$ORIGIN/..` (Linux) [cpp/open3d/ml/pytorch/CMakeLists.txt:133-137]() |

### Operation Categories

The PyTorch operations are organized into several categories:

```mermaid
graph LR
    subgraph "open3d_torch_ops Library"
        CONTINUOUS["Continuous Convolutions<br/>ContinuousConvOps.cpp<br/>ContinuousConvTransposeOps.cpp"]
        SPARSE["Sparse Convolutions<br/>SparseConvOps.cpp<br/>SparseConvTransposeOps.cpp"]
        MISC["Miscellaneous Ops<br/>BuildSpatialHashTableOps.cpp<br/>FixedRadiusSearchOps.cpp<br/>KnnSearchOps.cpp<br/>RadiusSearchOps.cpp<br/>VoxelizeOps.cpp<br/>NmsOps.cpp"]
        POINTNET["PointNet Ops<br/>BallQueryOps.cpp<br/>InterpolateOps.cpp<br/>SamplingOps.cpp"]
        PVCNN["PVCNN Ops<br/>TrilinearDevoxelizeOps.cpp"]
        RAGGED["Ragged Tensor<br/>RaggedTensor.cpp"]
    end
    
    CONTINUOUS --> MISC
    SPARSE --> MISC
    MISC --> POINTNET
    POINTNET --> PVCNN
    PVCNN --> RAGGED
```

**Sources:** [cpp/open3d/ml/pytorch/CMakeLists.txt:17-66]()

### Dependencies and Linking

The library links against multiple components:

| Dependency | Purpose |
|-----------|---------|
| `torch_cpu` | PyTorch CPU library |
| `Open3D::Open3D` | Core Open3D functionality |
| `Open3D::3rdparty_eigen3` | Linear algebra |
| `Open3D::3rdparty_fmt` | String formatting |
| `Open3D::3rdparty_nanoflann` | KNN search |
| `TBB::tbb` | Thread Building Blocks for parallelization |
| `CUDA::cuda_driver` | CUDA runtime (if `BUILD_CUDA_MODULE`) |
| `Open3D::3rdparty_cutlass` | CUDA template library (if `BUILD_CUDA_MODULE`) |

**Sources:** [cpp/open3d/ml/pytorch/CMakeLists.txt:144-175]()

## TensorFlow Operations Library

The `open3d_tf_ops` library provides similar functionality for TensorFlow users.

### Build Configuration

The TensorFlow operations follow a similar build structure but with framework-specific requirements defined in [cpp/open3d/ml/tensorflow/CMakeLists.txt:1-209]().

| Configuration Aspect | Details |
|---------------------|---------|
| **Library Name** | `open3d_tf_ops` |
| **Type** | Shared library |
| **Output Directory** | `cpu/` or `cuda/` subdirectory |
| **CXX11 ABI** | Handled separately via `Tensorflow_DEFINITIONS` [cpp/open3d/ml/tensorflow/CMakeLists.txt:146-148]() |
| **Compilation Definitions** | Includes TensorFlow-specific defines and `BUILD_CUDA_MODULE` flag [cpp/open3d/ml/tensorflow/CMakeLists.txt:148-152]() |

### Operation Categories

TensorFlow operations mirror the PyTorch structure with some additions:

```mermaid
graph TB
    subgraph "open3d_tf_ops Library"
        TF_CONTINUOUS["Continuous Convolutions<br/>ContinuousConvOps.cpp<br/>ContinuousConvBackpropFilterOps.cpp<br/>ContinuousConvTransposeOps.cpp<br/>ContinuousConvTransposeBackpropFilterOps.cpp"]
        TF_SPARSE["Sparse Convolutions<br/>SparseConvOps.cpp<br/>SparseConvBackpropFilterOps.cpp<br/>SparseConvTransposeOps.cpp<br/>SparseConvTransposeBackpropFilterOps.cpp"]
        TF_MISC["Miscellaneous Ops<br/>BuildSpatialHashTableOps.cpp<br/>FixedRadiusSearchOps.cpp<br/>KnnSearchOps.cpp<br/>VoxelizeOps.cpp<br/>VoxelPoolingOps.cpp"]
        TF_POINTNET["PointNet/PVCNN Ops<br/>BallQueryOps.cpp<br/>InterpolateOps.cpp<br/>RoiPoolOps.cpp<br/>SamplingOps.cpp<br/>TrilinearDevoxelizeOps.cpp"]
        TF_SUBSAMPLE["Subsampling Ops<br/>tf_batch_subsampling.cpp<br/>tf_subsampling.cpp"]
        TF_CONTRIB["Contributed Ops<br/>Cloud.cpp<br/>GridSubsampling.cpp<br/>Nms.cpp"]
    end
    
    TF_CONTINUOUS --> TF_SPARSE
    TF_SPARSE --> TF_MISC
    TF_MISC --> TF_POINTNET
    TF_POINTNET --> TF_SUBSAMPLE
    TF_SUBSAMPLE --> TF_CONTRIB
```

**Sources:** [cpp/open3d/ml/tensorflow/CMakeLists.txt:13-74]()

### TensorFlow-Specific Considerations

The TensorFlow build includes special handling:

- **ABI Compatibility**: The `_GLIBCXX_USE_CXX11_ABI` flag is explicitly removed from TensorFlow definitions and handled separately [cpp/open3d/ml/tensorflow/CMakeLists.txt:146-148]()
- **Framework Linking**: Links to `Tensorflow_FRAMEWORK_LIB` instead of the full TensorFlow library [cpp/open3d/ml/tensorflow/CMakeLists.txt:164]()
- **Include Directories**: Prioritizes TensorFlow includes after project includes to avoid conflicts [cpp/open3d/ml/tensorflow/CMakeLists.txt:157-161]()

**Sources:** [cpp/open3d/ml/tensorflow/CMakeLists.txt:145-169]()

## CUDA Support and Device Selection

Both libraries support dual CPU and CUDA implementations with conditional compilation.

### CUDA Kernel Organization

```mermaid
graph TB
    subgraph "Source Organization"
        CPP_KERNEL["OpKernel.cpp<br/>CPU + CUDA dispatch"]
        CPP_OPS["Ops.cpp<br/>Framework registration"]
        CU_KERNEL["OpKernel.cu<br/>CUDA kernel implementations"]
    end
    
    subgraph "Compilation Flow"
        CPP_COMPILE["C++ Compiler<br/>All .cpp files"]
        CUDA_COMPILE["NVCC<br/>All .cu files"]
        BUILD_FLAG["BUILD_CUDA_MODULE<br/>CMake flag"]
    end
    
    subgraph "Build Output"
        CPU_LIB["cpu/open3d_torch_ops.so<br/>cpu/open3d_tf_ops.so"]
        CUDA_LIB["cuda/open3d_torch_ops.so<br/>cuda/open3d_tf_ops.so"]
    end
    
    BUILD_FLAG -->|OFF| CPP_COMPILE
    BUILD_FLAG -->|ON| CPP_COMPILE
    BUILD_FLAG -->|ON| CUDA_COMPILE
    
    CPP_KERNEL --> CPP_COMPILE
    CPP_OPS --> CPP_COMPILE
    CU_KERNEL --> CUDA_COMPILE
    
    CPP_COMPILE -->|BUILD_CUDA_MODULE=OFF| CPU_LIB
    CPP_COMPILE -->|BUILD_CUDA_MODULE=ON| CUDA_LIB
    CUDA_COMPILE --> CUDA_LIB
```

**Sources:** [cpp/open3d/ml/pytorch/CMakeLists.txt:72-115](), [cpp/open3d/ml/tensorflow/CMakeLists.txt:76-120]()

### Runtime Device Selection

The Python package handles device selection at import time:

1. **Build Configuration Check**: The `_build_config` module indicates whether CUDA support was compiled [python/open3d/__init__.py:34]()
2. **CUDA Device Detection**: If built with CUDA, checks for available CUDA devices [python/open3d/__init__.py:65]()
3. **Module Loading**: Loads either `open3d.cuda.pybind` or `open3d.cpu.pybind` accordingly [python/open3d/__init__.py:66-110]()
4. **ML Module Import**: The ML operations are loaded after determining the device API [python/open3d/__init__.py:163-166]()

**Sources:** [python/open3d/__init__.py:33-110](), [python/open3d/__init__.py:158-166]()

## Python Package Integration

The ML operations are integrated into the Python package through a multi-step process.

### Package Structure

```mermaid
graph TB
    subgraph "Python Package Structure"
        PKG_ROOT["open3d/<br/>Python package root"]
        CPU_DIR["open3d/cpu/<br/>CPU bindings"]
        CUDA_DIR["open3d/cuda/<br/>CUDA bindings"]
        ML_DIR["open3d/ml/<br/>ML Python module"]
    end
    
    subgraph "Compiled Binaries"
        PYBIND_CPU["cpu/pybind*.so<br/>Core bindings"]
        PYBIND_CUDA["cuda/pybind*.so<br/>Core bindings"]
        TORCH_CPU["cpu/open3d_torch_ops.so"]
        TORCH_CUDA["cuda/open3d_torch_ops.so"]
        TF_CPU["cpu/open3d_tf_ops.so"]
        TF_CUDA["cuda/open3d_tf_ops.so"]
    end
    
    subgraph "Installation Process"
        CMAKE_COPY["CMake Package Assembly<br/>make_python_package.cmake"]
        SETUP_PY["setup.py<br/>pip install"]
    end
    
    PKG_ROOT --> CPU_DIR
    PKG_ROOT --> CUDA_DIR
    PKG_ROOT --> ML_DIR
    
    CPU_DIR --> PYBIND_CPU
    CPU_DIR --> TORCH_CPU
    CPU_DIR --> TF_CPU
    
    CUDA_DIR --> PYBIND_CUDA
    CUDA_DIR --> TORCH_CUDA
    CUDA_DIR --> TF_CUDA
    
    CMAKE_COPY --> PKG_ROOT
    SETUP_PY --> PKG_ROOT
```

**Sources:** [cpp/pybind/make_python_package.cmake:20-33](), [cpp/pybind/make_python_package.cmake:68-72]()

### Package Assembly Process

The CMake script [cpp/pybind/make_python_package.cmake]() assembles the package:

1. **Module Discovery**: Iterates through `COMPILED_MODULE_PATH_LIST` [cpp/pybind/make_python_package.cmake:22]()
2. **Architecture Separation**: Copies modules into `cpu/` and `cuda/` subdirectories [cpp/pybind/make_python_package.cmake:26-32]()
3. **ML Module Copying**: If `BUILD_TENSORFLOW_OPS` or `BUILD_PYTORCH_OPS` is enabled, copies generated ML files [cpp/pybind/make_python_package.cmake:68-72]()
4. **Dependency Bundling**: Includes additional libraries like `libc++.so` needed by Filament [cpp/pybind/make_python_package.cmake:37-46]()

**Sources:** [cpp/pybind/make_python_package.cmake:1-142]()

## Operation Implementation Patterns

### Common Operation Structure

Each operation follows a consistent pattern across both frameworks:

```mermaid
graph LR
    subgraph "Operation Components"
        OPS_FILE["*Ops.cpp<br/>Framework registration<br/>Input validation<br/>Shape inference"]
        KERNEL_H["*OpKernel.h<br/>Kernel interface<br/>Template declarations"]
        KERNEL_CPP["*OpKernel.cpp<br/>CPU implementation<br/>Device dispatch"]
        KERNEL_CU["*OpKernel.cu<br/>CUDA implementation"]
    end
    
    subgraph "Shared Implementations"
        IMPL_CPU["../impl/*CPUKernels.cpp<br/>CPU kernel templates"]
        IMPL_CUDA["../impl/*CUDAKernels.cu<br/>CUDA kernel templates"]
        CONTRIB["../contrib/*.cpp/cu<br/>Utility functions"]
    end
    
    OPS_FILE --> KERNEL_H
    KERNEL_H --> KERNEL_CPP
    KERNEL_H --> KERNEL_CU
    
    KERNEL_CPP --> IMPL_CPU
    KERNEL_CPP --> CONTRIB
    KERNEL_CU --> IMPL_CUDA
    KERNEL_CU --> CONTRIB
```

### Example: Continuous Convolution Operations

For PyTorch continuous convolutions:

| File | Purpose | Lines |
|------|---------|-------|
| `ContinuousConvOps.cpp` | Registers forward op with PyTorch | [cpp/open3d/ml/pytorch/continuous_conv/ContinuousConvOps.cpp:20]() |
| `ContinuousConvOpKernel.cpp` | CPU kernel and dispatch logic | [cpp/open3d/ml/pytorch/continuous_conv/ContinuousConvOpKernel.cpp:19]() |
| `ContinuousConvOpKernel.cu` | CUDA kernel implementation | [cpp/open3d/ml/pytorch/continuous_conv/ContinuousConvOpKernel.cu:74]() |
| `ContinuousConvBackpropFilterOps.cpp` | Registers backward op | [cpp/open3d/ml/pytorch/continuous_conv/ContinuousConvBackpropFilterOps.cpp:21]() |
| `ContinuousConvBackpropFilterOpKernel.cpp` | Backward pass CPU kernel | [cpp/open3d/ml/pytorch/continuous_conv/ContinuousConvBackpropFilterOpKernel.cpp:18]() |
| `ContinuousConvBackpropFilterOpKernel.cu` | Backward pass CUDA kernel | [cpp/open3d/ml/pytorch/continuous_conv/ContinuousConvBackpropFilterOpKernel.cu:76]() |

**Sources:** [cpp/open3d/ml/pytorch/CMakeLists.txt:18-24](), [cpp/open3d/ml/pytorch/CMakeLists.txt:73-78]()

## Core Operation Categories

### Spatial Operations

| Operation | PyTorch Source | TensorFlow Source | Purpose |
|-----------|---------------|-------------------|---------|
| `BuildSpatialHashTable` | [cpp/open3d/ml/pytorch/misc/BuildSpatialHashTableOps.cpp:37]() | [cpp/open3d/ml/tensorflow/misc/BuildSpatialHashTableOps.cpp:37]() | Creates spatial hash tables for neighbor queries |
| `FixedRadiusSearch` | [cpp/open3d/ml/pytorch/misc/FixedRadiusSearchOps.cpp:39]() | [cpp/open3d/ml/tensorflow/misc/FixedRadiusSearchOps.cpp:39]() | Finds neighbors within fixed radius |
| `KnnSearch` | [cpp/open3d/ml/pytorch/misc/KnnSearchOps.cpp:43]() | [cpp/open3d/ml/tensorflow/misc/KnnSearchOps.cpp:43]() | K-nearest neighbor search |
| `RadiusSearch` | [cpp/open3d/ml/pytorch/misc/RadiusSearchOps.cpp:46]() | [cpp/open3d/ml/tensorflow/misc/RadiusSearchOps.cpp:46]() | Variable radius neighbor search |

**Sources:** [cpp/open3d/ml/pytorch/CMakeLists.txt:36-43](), [cpp/open3d/ml/tensorflow/CMakeLists.txt:36-47]()

### Convolution Operations

| Operation | Description | Forward Source | Backward Source |
|-----------|-------------|----------------|-----------------|
| **Continuous Conv** | Convolution on continuous point clouds | [cpp/open3d/ml/pytorch/continuous_conv/ContinuousConvOps.cpp:20]() | [cpp/open3d/ml/pytorch/continuous_conv/ContinuousConvBackpropFilterOps.cpp:21]() |
| **Continuous Conv Transpose** | Transpose/deconvolution variant | [cpp/open3d/ml/pytorch/continuous_conv/ContinuousConvTransposeOps.cpp:23]() | [cpp/open3d/ml/pytorch/continuous_conv/ContinuousConvTransposeBackpropFilterOps.cpp:22]() |
| **Sparse Conv** | Convolution on sparse voxel grids | [cpp/open3d/ml/pytorch/sparse_conv/SparseConvOps.cpp:29]() | [cpp/open3d/ml/pytorch/sparse_conv/SparseConvBackpropFilterOps.cpp:30]() |
| **Sparse Conv Transpose** | Sparse transpose/deconvolution | [cpp/open3d/ml/pytorch/sparse_conv/SparseConvTransposeOps.cpp:32]() | [cpp/open3d/ml/pytorch/sparse_conv/SparseConvTransposeBackpropFilterOps.cpp:31]() |

**Sources:** [cpp/open3d/ml/pytorch/CMakeLists.txt:18-33]()

### PointNet Operations

The library includes operations specifically for PointNet and PointNet++ architectures:

| Operation | Purpose | PyTorch Source | TensorFlow Source |
|-----------|---------|----------------|-------------------|
| `BallQuery` | Queries points within ball radius | [cpp/open3d/ml/pytorch/pointnet/BallQueryOps.cpp:62]() | [cpp/open3d/ml/tensorflow/pointnet/BallQueryOps.cpp:58]() |
| `Interpolate` | Three-interpolation for feature propagation | [cpp/open3d/ml/pytorch/pointnet/InterpolateOps.cpp:63]() | [cpp/open3d/ml/tensorflow/pointnet/InterpolateOps.cpp:59]() |
| `Sampling` | Farthest point sampling | [cpp/open3d/ml/pytorch/pointnet/SamplingOps.cpp:64]() | [cpp/open3d/ml/tensorflow/pointnet/SamplingOps.cpp:61]() |
| `RoiPool` | Region of interest pooling | N/A (uses `RoiPoolOps.cpp:51`) | [cpp/open3d/ml/tensorflow/pointnet/RoiPoolOps.cpp:60]() |

**Sources:** [cpp/open3d/ml/pytorch/CMakeLists.txt:62-65](), [cpp/open3d/ml/tensorflow/CMakeLists.txt:58-62]()

### Voxelization and Processing

| Operation | Purpose | PyTorch Source | TensorFlow Source |
|-----------|---------|----------------|-------------------|
| `Voxelize` | Converts point cloud to voxel grid | [cpp/open3d/ml/pytorch/misc/VoxelizeOps.cpp:53]() | [cpp/open3d/ml/tensorflow/misc/VoxelizeOps.cpp:51]() |
| `VoxelPooling` | Pools features within voxels | [cpp/open3d/ml/pytorch/misc/VoxelPoolingOps.cpp:55]() | [cpp/open3d/ml/tensorflow/misc/VoxelPoolingOps.cpp:54]() |
| `TrilinearDevoxelize` | Trilinear interpolation for devoxelization | [cpp/open3d/ml/pytorch/pvcnn/TrilinearDevoxelizeOps.cpp:66]() | [cpp/open3d/ml/tensorflow/pvcnn/TrilinearDevoxelizeOps.cpp:63]() |

**Sources:** [cpp/open3d/ml/pytorch/CMakeLists.txt:52-55](), [cpp/open3d/ml/tensorflow/CMakeLists.txt:50-54]()

## Installation and Distribution

### System Requirements Check

The PyTorch integration includes version checks to prevent compatibility issues:

```
Python 3.9+ requires PyTorch 1.8.0+ to prevent segmentation faults
```

**Sources:** [cpp/open3d/ml/pytorch/CMakeLists.txt:9-13]()

### Package Installation Artifacts

Both libraries generate `.pc` (pkg-config) files for Linux/Unix systems:

| File | Content | Location |
|------|---------|----------|
| `open3d_torch_ops.pc` | PyTorch ops metadata | [cpp/open3d/ml/pytorch/CMakeLists.txt:183-200]() |
| `open3d_tf_ops.pc` | TensorFlow ops metadata | [cpp/open3d/ml/tensorflow/CMakeLists.txt:190-207]() |

These files specify:
- Library name and version
- Required dependencies (`Open3D`, `tbb`)
- Include and library paths
- Linking flags

**Sources:** [cpp/open3d/ml/pytorch/CMakeLists.txt:182-201](), [cpp/open3d/ml/tensorflow/CMakeLists.txt:189-208]()

### Export Targets

CMake export targets enable downstream projects to use the libraries:

- `Open3DTorchOps` export: [cpp/open3d/ml/pytorch/CMakeLists.txt:177-180]()
- `Open3DTFOps` export: [cpp/open3d/ml/tensorflow/CMakeLists.txt:184-187]()

**Sources:** [cpp/open3d/ml/pytorch/CMakeLists.txt:177-180](), [cpp/open3d/ml/tensorflow/CMakeLists.txt:184-187]()

---

# Page: Documentation & Examples

# Documentation & Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/0-build-issue-report.yml](.github/ISSUE_TEMPLATE/0-build-issue-report.yml)
- [.github/ISSUE_TEMPLATE/1-bug-report.yml](.github/ISSUE_TEMPLATE/1-bug-report.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [cpp/benchmarks/t/pipelines/CMakeLists.txt](cpp/benchmarks/t/pipelines/CMakeLists.txt)
- [cpp/open3d/CMakeLists.txt](cpp/open3d/CMakeLists.txt)
- [cpp/open3d/Open3D.h.in](cpp/open3d/Open3D.h.in)
- [cpp/open3d/camera/CMakeLists.txt](cpp/open3d/camera/CMakeLists.txt)
- [cpp/open3d/geometry/CMakeLists.txt](cpp/open3d/geometry/CMakeLists.txt)
- [cpp/open3d/io/CMakeLists.txt](cpp/open3d/io/CMakeLists.txt)
- [cpp/open3d/pipelines/CMakeLists.txt](cpp/open3d/pipelines/CMakeLists.txt)
- [cpp/open3d/t/pipelines/CMakeLists.txt](cpp/open3d/t/pipelines/CMakeLists.txt)
- [cpp/open3d/t/pipelines/kernel/CMakeLists.txt](cpp/open3d/t/pipelines/kernel/CMakeLists.txt)
- [cpp/open3d/t/pipelines/kernel/FeatureCPU.cpp](cpp/open3d/t/pipelines/kernel/FeatureCPU.cpp)
- [cpp/open3d/t/pipelines/kernel/FeatureCUDA.cu](cpp/open3d/t/pipelines/kernel/FeatureCUDA.cu)
- [cpp/open3d/utility/CMakeLists.txt](cpp/open3d/utility/CMakeLists.txt)
- [cpp/pybind/t/pipelines/CMakeLists.txt](cpp/pybind/t/pipelines/CMakeLists.txt)
- [cpp/pybind/t/pipelines/registration/registration.h](cpp/pybind/t/pipelines/registration/registration.h)
- [cpp/tests/CMakeLists.txt](cpp/tests/CMakeLists.txt)
- [cpp/tests/t/pipelines/CMakeLists.txt](cpp/tests/t/pipelines/CMakeLists.txt)
- [cpp/tools/CMakeLists.txt](cpp/tools/CMakeLists.txt)
- [cpp/tools/ManuallyAlignPointCloud/CMakeLists.txt](cpp/tools/ManuallyAlignPointCloud/CMakeLists.txt)
- [docs/arm.rst](docs/arm.rst)
- [docs/builddocs.rst](docs/builddocs.rst)
- [docs/compilation.rst](docs/compilation.rst)
- [docs/conf.py](docs/conf.py)
- [docs/getting_started.in.rst](docs/getting_started.in.rst)
- [docs/index.rst](docs/index.rst)
- [docs/introduction.rst](docs/introduction.rst)
- [docs/jupyter/visualization/3d_gaussian_splatting.ipynb](docs/jupyter/visualization/3d_gaussian_splatting.ipynb)
- [docs/make_docs.py](docs/make_docs.py)
- [docs/release.md](docs/release.md)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/sycl.rst](docs/sycl.rst)
- [docs/tutorial/visualization/tensorboard_plugin.rst](docs/tutorial/visualization/tensorboard_plugin.rst)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [examples/cpp/GaussianSplat.cpp](examples/cpp/GaussianSplat.cpp)
- [python/README.rst](python/README.rst)
- [python/pyproject.toml](python/pyproject.toml)
- [python/requirements_jupyter_build.txt](python/requirements_jupyter_build.txt)
- [python/requirements_jupyter_install.txt](python/requirements_jupyter_install.txt)
- [python/requirements_test.txt](python/requirements_test.txt)
- [python/setup.py](python/setup.py)

</details>



Open3D provides comprehensive documentation, tutorials, and example programs to help users understand and use the library. This page provides an overview of the documentation system, example programs, and development resources available in the Open3D repository.

## Overview

The Open3D project includes:
- **Documentation**: API references for C++ and Python, tutorials, and usage guides
- **Example Programs**: Standalone C++ and Python programs demonstrating library features
- **Development Resources**: Tools for building documentation, version tracking, and code style enforcement

For detailed information about specific components:
- Documentation build process: see **Page 8.1**
- Example programs and tools: see **Page 8.2**
- Version management and code style: see **Page 8.3**

## Documentation System

Open3D's documentation system generates API references, tutorials, and examples for both C++ and Python interfaces. The system is hosted at [www.open3d.org/docs](http://www.open3d.org/docs) and supports multiple versions.

### Documentation Types

**Documentation Type and Location**

| Type | Content | Location | Generator |
|------|---------|----------|-----------|
| Python API | Class and function references with docstrings | `docs/python_api/` | Sphinx + `PyAPIDocsBuilder` |
| C++ API | Class and function references from Doxygen comments | `docs/cpp_api/` | Doxygen |
| Tutorials | Interactive Jupyter notebooks | `docs/jupyter/` → `docs/tutorial/` | `JupyterDocsBuilder` + nbsphinx |
| Python Examples | Documented example scripts | `examples/python/` → `docs/python_example/` | `PyExampleDocsBuilder` |
| Getting Started | Installation and compilation guides | `docs/*.rst` | Sphinx |

Sources: [docs/index.rst:1-89](), [docs/make_docs.py:51-358](), [docs/conf.py:64-74]()

### Documentation Components

**Component Overview Diagram**

```mermaid
flowchart TB
    subgraph "Source_Materials"
        CPP["C++ Headers<br/>(cpp/open3d/)"]
        PYBIND["pybind11 Bindings<br/>(cpp/pybind/)"]
        RST["RST Files<br/>(docs/*.rst)"]
        JUPYTER["Jupyter Notebooks<br/>(docs/jupyter/)"]
        EXAMPLES["Python Examples<br/>(examples/python/)"]
    end
    
    subgraph "Build_System"
        MAKEDOCS["make_docs.py"]
        PYAPI["PyAPIDocsBuilder"]
        PYEX["PyExampleDocsBuilder"]
        JNB["JupyterDocsBuilder"]
        SPHINX["SphinxDocsBuilder"]
        DOXY["DoxygenDocsBuilder"]
    end
    
    subgraph "Output"
        HTML["docs/_out/html/"]
    end
    
    CPP --> DOXY
    PYBIND --> PYAPI
    RST --> SPHINX
    JUPYTER --> JNB
    EXAMPLES --> PYEX
    
    MAKEDOCS --> PYAPI
    MAKEDOCS --> PYEX
    MAKEDOCS --> JNB
    MAKEDOCS --> SPHINX
    MAKEDOCS --> DOXY
    
    PYAPI --> SPHINX
    PYEX --> SPHINX
    JNB --> SPHINX
    
    SPHINX --> HTML
    DOXY --> HTML
```

Sources: [docs/make_docs.py:360-443](), [docs/make_docs.py:445-467](), [docs/builddocs.rst:1-118]()

## Example Programs

Open3D includes example programs demonstrating various features and use cases. Examples are available in both C++ and Python and serve as starting points for building applications.

### C++ Examples

C++ examples are located in `examples/cpp/` and are built as standalone executables. Each example demonstrates a specific feature or workflow.

**C++ Example Build Process**

```mermaid
flowchart LR
    subgraph "Build_Configuration"
        CMAKE["examples/cpp/CMakeLists.txt"]
        MACRO["open3d_add_example()"]
    end
    
    subgraph "Example_Sources"
        DRAW["Draw.cpp"]
        VISUALIZER["Visualizer.cpp"]
        POINTCLOUD["PointCloud.cpp"]
        MESH["TriangleMesh.cpp"]
        SPLAT["GaussianSplat.cpp"]
        MORE["...30+ more examples"]
    end
    
    subgraph "Output"
        BINARIES["bin/examples/<example_name>"]
    end
    
    CMAKE --> MACRO
    MACRO --> DRAW
    MACRO --> VISUALIZER
    MACRO --> POINTCLOUD
    MACRO --> MESH
    MACRO --> SPLAT
    MACRO --> MORE
    
    DRAW --> BINARIES
    VISUALIZER --> BINARIES
    POINTCLOUD --> BINARIES
    MESH --> BINARIES
    SPLAT --> BINARIES
    MORE --> BINARIES
```

**Key C++ Example Categories**

| Category | Examples | Purpose |
|----------|----------|---------|
| Visualization | `Draw.cpp`, `Visualizer.cpp`, `ViewGeometry.cpp` | GUI and rendering demonstrations |
| Geometry | `PointCloud.cpp`, `TriangleMesh.cpp`, `LineSet.cpp` | Geometry processing |
| I/O | `Image.cpp`, `PCDFileFormat.cpp` | File format handling |
| Registration | `RegistrationRANSAC.cpp`, `RegistrationColoredICP.cpp` | Point cloud alignment |
| Integration | `IntegrateRGBD.cpp`, `TIntegrateRGBD.cpp` | RGBD integration |
| SLAM | `OnlineSLAMRGBD.cpp`, `OfflineSLAM.cpp` | Real-time reconstruction |
| Sensors | `RealSenseBagReader.cpp`, `AzureKinectViewer.cpp` | Sensor integration |
| 3D Gaussian Splatting | `GaussianSplat.cpp` | 3DGS visualization |

Sources: [examples/cpp/CMakeLists.txt:1-124](), [examples/cpp/GaussianSplat.cpp:1-41]()

### Python Examples

Python examples are organized by topic in `examples/python/` and are integrated into the documentation as example pages.

**Python Example Organization**

```mermaid
flowchart TB
    subgraph "Python_Examples"
        ROOT["examples/python/"]
        
        CAMERA["camera/"]
        GEOM["geometry/"]
        IO["io/"]
        PIPE["pipelines/"]
        UTIL["utility/"]
        VIS["visualization/"]
        
        ROOT --> CAMERA
        ROOT --> GEOM
        ROOT --> IO
        ROOT --> PIPE
        ROOT --> UTIL
        ROOT --> VIS
        
        GEOM --> PC["point_cloud_*.py"]
        GEOM --> MESH["triangle_mesh_*.py"]
        GEOM --> VOXEL["voxel_grid_*.py"]
        
        VIS --> DRAW["draw.py"]
        VIS --> VIS3D["visualization.py"]
        VIS --> CALLBACK["interactive_visualization.py"]
    end
```

Sources: [docs/make_docs.py:266-357]()

### Command-Line Tools

Open3D provides command-line tools in `cpp/tools/` for common tasks:

| Tool | Purpose | Source |
|------|---------|--------|
| `ConvertPointCloud` | Convert between point cloud formats | [cpp/tools/ConvertPointCloud.cpp]() |
| `ViewGeometry` | View 3D geometry files | [cpp/tools/ViewGeometry.cpp]() |
| `ManuallyCropGeometry` | Interactive geometry cropping | [cpp/tools/ManuallyCropGeometry.cpp]() |
| `ManuallyAlignPointCloud` | Interactive point cloud alignment | [cpp/tools/ManuallyAlignPointCloud/]() |

Sources: [cpp/tools/CMakeLists.txt:1-19]()

## Development Resources

### Documentation Quick Start

The main entry point for building documentation is `make_docs.py`:

```bash
# Build everything (Python + C++ docs)
python make_docs.py --execute_notebooks=auto --sphinx --doxygen

# Build only Python docs, skip notebooks
python make_docs.py --execute_notebooks=never --sphinx

# Build only C++ API docs
python make_docs.py --doxygen
```

Output is generated in `docs/_out/html/index.html`. See **Page 8.1** for detailed build instructions.

Sources: [docs/make_docs.py:586-717](), [docs/builddocs.rst:70-100]()

### Version Information

Open3D tracks version information in multiple locations:

| Location | Purpose | Format |
|----------|---------|--------|
| `cpp/open3d/version.txt` | C++ version definition | Three lines: `OPEN3D_VERSION_MAJOR`, `OPEN3D_VERSION_MINOR`, `OPEN3D_VERSION_PATCH` |
| `CHANGELOG.md` | Release notes and changes | Markdown with sections per version |
| Git tags | Release markers | Format: `vX.Y.Z` |
| `docs/conf.py` | Documentation version | Extracted from git or version file |

The documentation build system uses different version strings for development and release builds:
- Development: `"primary (git_hash)"` - shows git commit
- Release: `"X.Y.Z"` - shows version number

Sources: [docs/conf.py:106-111](), [docs/make_docs.py:402-428](), [CHANGELOG.md:1-77]()

### README and Getting Started

The project includes user-facing documentation at multiple levels:

**README Structure**

```mermaid
flowchart TB
    subgraph "User_Documentation"
        MAIN["README.md<br/>(Root)"]
        PYTHON["python/README.rst<br/>(Python Package)"]
        INTRO["docs/introduction.rst"]
        GET["docs/getting_started.in.rst"]
        
        MAIN --> INTRO
        PYTHON --> INTRO
        
        GET --> INSTALL["Installation"]
        GET --> COMPILE["Compilation"]
        GET --> VIEWER["Viewer App"]
    end
```

- `README.md`: Project overview, quick start, links to documentation
- `python/README.rst`: Python package description for PyPI
- `docs/getting_started.in.rst`: Detailed installation and quick start guide
- `docs/introduction.rst`: Links to `README.md` for documentation

Sources: [README.md:1-144](), [python/README.rst:1-60](), [docs/introduction.rst:1-8](), [docs/getting_started.in.rst:1-271]()

### Release Process

The release process is documented in `docs/release.md` and includes:

1. Version bump and tagging
2. Building wheels for all platforms (Linux, macOS, Windows)
3. Building C++ binaries and viewer apps
4. Documentation generation and deployment
5. PyPI upload
6. Release announcement

The checklist covers platform-specific builds, testing, and distribution channels.

Sources: [docs/release.md:1-43]()

## System Integration

**Complete Documentation and Example System**

```mermaid
flowchart TB
    subgraph "Source_Code"
        CPP_SRC["C++ Source<br/>(cpp/open3d/)"]
        PY_SRC["Python Source<br/>(python/open3d/)"]
        PYBIND_SRC["pybind11<br/>(cpp/pybind/)"]
    end
    
    subgraph "Documentation_Sources"
        DOXY_COM["Doxygen Comments"]
        DOCSTR["Python Docstrings"]
        RST_FILES["RST Files<br/>(docs/*.rst)"]
        JUPYTER_NB["Jupyter Notebooks<br/>(docs/jupyter/)"]
    end
    
    subgraph "Example_Sources"
        CPP_EX["C++ Examples<br/>(examples/cpp/)"]
        PY_EX["Python Examples<br/>(examples/python/)"]
    end
    
    subgraph "Build_Tools"
        MAKEDOCS["make_docs.py"]
        CMAKE_EX["CMakeLists.txt"]
    end
    
    subgraph "Outputs"
        DOCS["Documentation<br/>(www.open3d.org/docs)"]
        CPP_BIN["C++ Example Binaries"]
        PY_CLI["Python CLI<br/>(open3d command)"]
    end
    
    CPP_SRC --> DOXY_COM
    PY_SRC --> DOCSTR
    PYBIND_SRC --> DOCSTR
    
    DOXY_COM --> MAKEDOCS
    DOCSTR --> MAKEDOCS
    RST_FILES --> MAKEDOCS
    JUPYTER_NB --> MAKEDOCS
    PY_EX --> MAKEDOCS
    
    CPP_EX --> CMAKE_EX
    
    MAKEDOCS --> DOCS
    CMAKE_EX --> CPP_BIN
    PY_SRC --> PY_CLI
```

Sources: [docs/make_docs.py:1-718](), [examples/cpp/CMakeLists.txt:1-124](), [python/setup.py:106-115]()

## Conclusion

The Open3D documentation system provides a comprehensive framework for documenting the library's APIs, tutorials, and examples. The system combines multiple documentation tools to create a unified documentation experience for users of both the C++ and Python interfaces.

---

# Page: Documentation Build Process

# Documentation Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/0-build-issue-report.yml](.github/ISSUE_TEMPLATE/0-build-issue-report.yml)
- [.github/ISSUE_TEMPLATE/1-bug-report.yml](.github/ISSUE_TEMPLATE/1-bug-report.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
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
- [python/pyproject.toml](python/pyproject.toml)
- [python/requirements_jupyter_build.txt](python/requirements_jupyter_build.txt)
- [python/requirements_jupyter_install.txt](python/requirements_jupyter_install.txt)
- [python/requirements_test.txt](python/requirements_test.txt)
- [python/setup.py](python/setup.py)

</details>



The Open3D documentation build process is responsible for generating comprehensive documentation for the Open3D library. This document explains the architecture and processes used to create the documentation, covering both Python and C++ API documentation, tutorials, and examples. For information about documentation style guidelines and contribution practices, see [Contribute](#8).

## Architecture Overview

The documentation system in Open3D uses a combination of tools to generate complete documentation from various sources including source code, example files, and Jupyter notebooks. The central script `make_docs.py` orchestrates the entire build process.

Documentation Architecture
```mermaid
flowchart TD
    subgraph "Documentation Sources"
        CPP["C++ Source Code"]
        PY["Python Source Code"]
        JN["Jupyter Notebooks"]
        EX["Python/C++ Examples"]
        RST["reStructuredText Files"]
    end

    subgraph "make_docs.py Builder Classes"
        PYAPI["PyAPIDocsBuilder"]
        PYEX["PyExampleDocsBuilder"]
        JDB["JupyterDocsBuilder"]
        SDB["SphinxDocsBuilder"]
        DDB["DoxygenDocsBuilder"]
    end

    subgraph "Build Tools"
        SPHINX["Sphinx"]
        DOXY["Doxygen"]
        NBSPHINX["nbsphinx"]
        M2R2["m2r2 (Markdown to RST)"]
    end

    subgraph "Documentation Outputs"
        HTML["HTML Documentation"]
        PYAPIDOCS["Python API Docs"]
        CPPAPIDOCS["C++ API Docs"]
        TUTORIALS["Tutorials"]
        EXAMPLES["Code Examples"]
    end

    CPP --> DDB
    PY --> PYAPI
    JN --> JDB
    EX --> PYEX
    RST --> SDB
    
    PYAPI --> SDB
    PYEX --> SDB
    JDB --> SDB
    
    SDB --> SPHINX
    DDB --> DOXY
    
    SPHINX --> HTML
    DOXY --> CPPAPIDOCS
    
    HTML --> PYAPIDOCS
    HTML --> TUTORIALS
    HTML --> EXAMPLES
    
    M2R2 --> SPHINX
    NBSPHINX --> SPHINX
```

Sources:
[docs/make_docs.py:31-175]()(PyAPIDocsBuilder)
[docs/make_docs.py:261-356]()(PyExampleDocsBuilder)
[docs/make_docs.py:358-440]()(SphinxDocsBuilder)
[docs/make_docs.py:443-465]()(DoxygenDocsBuilder)
[docs/make_docs.py:468-582]()(JupyterDocsBuilder)
[docs/conf.py:64-74]()(Sphinx extensions)

## Documentation Generation Process

The documentation generation process is controlled by `make_docs.py`, which orchestrates the entire build process. The script provides command-line arguments to control which parts of the documentation to build and how to process Jupyter notebooks.

Documentation Build Sequence
```mermaid
sequenceDiagram
    participant User
    participant MakeDocs as "make_docs.py main()"
    participant PyAPI as "PyAPIDocsBuilder"
    participant PyEx as "PyExampleDocsBuilder" 
    participant Jupyter as "JupyterDocsBuilder"
    participant Sphinx as "SphinxDocsBuilder"
    participant Doxygen as "DoxygenDocsBuilder"
    
    User->>MakeDocs: python make_docs.py [options]
    
    alt py_api_rst != "never"
        MakeDocs->>PyAPI: generate_rst()
        PyAPI->>PyAPI: _generate_module_class_function_docs()
        PyAPI->>PyAPI: _generate_class_doc()
        PyAPI->>PyAPI: _generate_function_doc()
        PyAPI->>PyAPI: _generate_module_doc()
        PyAPI-->>MakeDocs: RST files in python_api/
    end
    
    alt py_example_rst != "never"
        MakeDocs->>PyEx: generate_rst()
        PyEx->>PyEx: _get_examples_dict()
        PyEx->>PyEx: _generate_index()
        PyEx->>PyEx: _add_example_to_docs()
        PyEx-->>MakeDocs: RST files in python_example/
    end
    
    alt execute_notebooks != "never"
        MakeDocs->>Jupyter: run()
        Jupyter->>Jupyter: Copy notebooks from jupyter/ to tutorial/
        Jupyter->>Jupyter: Execute notebooks if needed
        Jupyter-->>MakeDocs: Processed notebooks in tutorial/
    end
    
    alt sphinx option enabled
        MakeDocs->>Sphinx: run()
        Sphinx->>Sphinx: Configure sphinx-build
        Sphinx->>Sphinx: Execute sphinx-build
        Sphinx-->>MakeDocs: HTML docs in _out/html/
    end
    
    alt doxygen option enabled
        MakeDocs->>Doxygen: run()
        Doxygen->>Doxygen: Execute doxygen
        Doxygen->>Doxygen: Copy output to _out/html/cpp_api/
        Doxygen-->>MakeDocs: C++ API docs
    end
    
    MakeDocs-->>User: Documentation complete
```

Sources:
[docs/make_docs.py:584-717]()(Main function)
[docs/make_docs.py:51-259]()(PyAPIDocsBuilder methods)
[docs/make_docs.py:261-356]()(PyExampleDocsBuilder methods)
[docs/make_docs.py:468-582]()(JupyterDocsBuilder methods)
[docs/make_docs.py:358-440]()(SphinxDocsBuilder methods)
[docs/make_docs.py:443-465]()(DoxygenDocsBuilder methods)
[docs/builddocs.rst:77-100]()(Build command examples)

## Key Components

### Python API Documentation Generator

The `PyAPIDocsBuilder` class is responsible for generating Python API documentation in reStructuredText format. It performs the following steps:

1. Reads the list of documented modules from `documented_modules.txt`
2. Imports each module
3. Generates documentation for classes, functions, and submodules
4. Outputs reStructuredText files in the `python_api` directory

Python API Documentation Generation
```mermaid
flowchart TD
    subgraph "PyAPIDocsBuilder"
        ReadModules["_get_documented_module_names()"]
        ImportModules["_try_import_module()"]
        GenerateDocs["generate_rst()"]
        GenModuleDocs["_generate_module_class_function_docs()"]
        
        ReadModules --> GenerateDocs
        GenerateDocs --> ImportModules
        ImportModules --> GenModuleDocs
        
        subgraph "Documentation Generation"
            ClassDocs["_generate_class_doc()"]
            FunctionDocs["_generate_function_doc()"]
            ModuleDocs["_generate_module_doc()"]
        end
        
        GenModuleDocs --> ClassDocs
        GenModuleDocs --> FunctionDocs
        GenModuleDocs --> ModuleDocs
    end
```

The class handles special cases like custom input files that override the generated documentation and properly formats the documentation with autosummary directives.

Sources:
[docs/make_docs.py:51-259]()(PyAPIDocsBuilder class)
[docs/index.rst:49-59]()(Python API section in index)

### Python Example Documentation Generator

The `PyExampleDocsBuilder` class generates documentation for Python examples. It:

1. Collects examples from specified directories using `get_all_examples_dict()`
2. Organizes them by category (e.g., geometry, visualization)
3. Generates reStructuredText files with code snippets and explanations

Example Documentation Structure
```mermaid
flowchart TD
    subgraph "PyExampleDocsBuilder"
        GetExamples["_get_examples_dict()"]
        GenRST["generate_rst()"]
        GenIndex["_generate_index()"]
        AddExample["_add_example_to_docs()"]
        
        GetExamples --> GenRST
        GenRST --> GenIndex
        GenRST --> AddExample
    end
    
    subgraph "Example Categories"
        Geometry["geometry/"]
        IO["io/"]
        Pipelines["pipelines/"]
        Visualization["visualization/"]
    end
    
    GenRST --> Geometry
    GenRST --> IO
    GenRST --> Pipelines
    GenRST --> Visualization
    
    subgraph "Geometry Subcategories"
        PointCloud["point_cloud/"]
        TriangleMesh["triangle_mesh/"]
        Image["image/"]
        VoxelGrid["voxel_grid/"]
    end
    
    Geometry --> PointCloud
    Geometry --> TriangleMesh
    Geometry --> Image
    Geometry --> VoxelGrid
```

Sources:
[docs/make_docs.py:261-356]()(PyExampleDocsBuilder class)
[docs/index.rst:62-70]()(Python Examples section in index)

### Jupyter Notebook Processor

The `JupyterDocsBuilder` class handles Jupyter notebooks for tutorials:

1. Copies notebooks from `jupyter/` to `tutorial/` directory
2. Optionally executes notebooks to include their output based on the `execute_notebooks` parameter
3. Ensures tutorials are properly formatted for documentation

The execution mode can be:
- `auto`: Execute notebooks only if they don't have output cells
- `always`: Always execute notebooks
- `never`: Never execute notebooks

Sources:
[docs/make_docs.py:468-582]()(JupyterDocsBuilder class)
[docs/index.rst:32-44]()(Tutorial section in index)

### Sphinx Documentation Builder

The `SphinxDocsBuilder` class uses Sphinx to build HTML documentation from reStructuredText files:

1. Configures Sphinx options based on command-line arguments
2. Runs Sphinx to generate HTML output
3. Handles versioning information (release vs. development)

The class also copies documentation files from the Open3D-ML repository if the `OPEN3D_ML_ROOT` environment variable is set.

Sources:
[docs/make_docs.py:358-440]()(SphinxDocsBuilder class)
[docs/conf.py:64-301]()(Sphinx configuration)

### C++ API Documentation Builder

The `DoxygenDocsBuilder` class generates C++ API documentation using Doxygen:

1. Creates a temporary directory for Doxygen output
2. Runs Doxygen with the configuration file `Doxyfile`
3. Copies generated documentation to the HTML output directory at `_out/html/cpp_api/`

Sources:
[docs/make_docs.py:443-465]()(DoxygenDocsBuilder class)
[docs/contribute/contribution_recipes.rst:184-186]()(Doxygen syntax guidelines)

## Documentation Structure

The Open3D documentation is organized into several main sections, each with its own purpose and content type:

| Section | Description | Source Files | Generation Method |
|---------|-------------|--------------|------------------|
| Getting Started | Installation and basic usage | index.rst, getting_started.rst, compilation.rst | Sphinx from RST |
| Tutorial | Detailed tutorials on Open3D features | tutorial/ directory (from jupyter/) | nbsphinx from Jupyter notebooks |
| Python API | Python API reference | python_api/ directory | PyAPIDocsBuilder + Sphinx |
| Python Examples | Example code showing usage | python_example/ directory | PyExampleDocsBuilder + Sphinx |
| C++ API | C++ API reference | cpp/ directory | Doxygen |
| Contribute | Contribution guidelines | contribute/ directory | Sphinx from RST |

The documentation structure is defined in the main `index.rst` file, which contains the table of contents for the entire documentation:

```
docs/
├── _out/                  # Output directory for built documentation
├── _static/               # Static assets (images, CSS, etc.)
├── jupyter/               # Source Jupyter notebooks
├── python_api/            # Generated Python API documentation
├── python_api_in/         # Custom Python API documentation overrides
├── python_example/        # Generated Python example documentation
├── tutorial/              # Processed Jupyter notebooks
├── conf.py                # Sphinx configuration
├── documented_modules.txt # List of Python modules to document
├── index.rst              # Main documentation index
├── make_docs.py           # Documentation build script
└── requirements.txt       # Python dependencies for documentation
```

Sources:
[docs/index.rst:16-84]()(Documentation structure)
[docs/make_docs.py:31-40]()(Directory structure)

## Versioning System

Open3D documentation maintains multiple versions to support different releases of the library. The version information is managed in the build process and configured in `conf.py`.

Documentation Versioning
```mermaid
flowchart TD
    subgraph "Version Management"
        direction LR
        Main["Main Branch"]
        Releases["Release Versions"]
        
        Main --> |"is_release=False"| LatestDocs["Latest Docs (primary + git hash)"]
        Releases --> |"is_release=True"| ReleaseDocs["Release Docs (version number)"]
        
        GitHash["get_git_short_hash()"]
        VersionFile["../cpp/open3d/version.txt"]
        
        GitHash --> LatestDocs
        VersionFile --> ReleaseDocs
        
        HTMLContext["html_context"]
        VersionDisplay["display_all_docs_versions=True"]
        
        HTMLContext --> VersionDisplay
    end
```

The documentation build process handles versioning in two ways:
1. For development builds, it uses the current git commit hash as the version
2. For release builds, it reads the version from `version.txt`

The `--is_release` flag to `make_docs.py` controls which versioning method is used:

```python
if self.is_release:
    version_list = [
        line.rstrip("\n").split(" ")[1]
        for line in open("../cpp/open3d/version.txt")
    ]
    release_version = ".".join(version_list[:3])
    print("Building docs for release:", release_version)
    
    cmd = [
        "sphinx-build", "-j",
        str(nproc), "-b", "html", "-D", "version=" + release_version,
        "-D", "release=" + release_version
    ] + cmd_args_today + [
        ".",
        build_dir,
    ]
else:
    cmd = [
        "sphinx-build",
        "-j",
        str(nproc),
        "-b",
        "html",
    ] + cmd_args_today + [
        ".",
        build_dir,
    ]
```

Sources:
[docs/make_docs.py:402-428]()(Version handling in SphinxDocsBuilder)
[docs/conf.py:102-111]()(Version configuration)
[docs/conf.py:36-42]()(Git hash retrieval)
[docs/conf.py:163]()(HTML context for version display)

## Building the Documentation

To build the Open3D documentation, the `make_docs.py` script provides several command-line options to control the build process. The script uses `argparse` to define and parse these options.

```
python make_docs.py [options]

Options:
  --clean_notebooks       Clean existing notebooks in docs/tutorial
  --execute_notebooks     Jupyter notebook execution mode (auto, always, never)
  --delete_notebooks      Delete all *.ipynb files recursively in the output folder
  --py_api_rst            Build Python API documentation in reST format (always, never)
  --py_example_rst        Build Python example documentation in reST format (always, never)
  --sphinx                Build Sphinx for main docs and Python API docs
  --doxygen               Build Doxygen for C++ API docs
  --is_release            Show Open3D version number rather than git hash
  --parallel              Enable parallel Sphinx build
```

The build process creates an output directory `_out` where all generated documentation is stored. The main HTML documentation is available at `_out/html/index.html`.

Common build commands:

```bash
# Build .rst and C++ docs only, skip notebooks
python make_docs.py --execute_notebooks=never --sphinx --doxygen

# Build .rst and C++ docs only, skip notebooks, with parallel build
python make_docs.py --execute_notebooks=never --sphinx --doxygen --parallel

# Build .rst and c++ docs, execute notebooks when it has not been executed
python make_docs.py --execute_notebooks=auto --sphinx --doxygen
```

Sources:
[docs/make_docs.py:596-656]()(Command-line options)
[docs/make_docs.py:662-664]()(Output directory creation)
[docs/builddocs.rst:77-100]()(Build command examples)

## Documentation Style Guidelines

Open3D maintains consistent documentation style using specific conventions for different languages:

### C++ Documentation Style

For C++ code, Doxygen syntax is used with `///` for docstring blocks:

```cpp
/// \brief Computes summation.
///
/// Performs addition of \p a and \p b, i.e. \f$ c=a+b \f$.
/// \param a LHS operand for summation.
/// \param b RHS operand for summation.
/// \return The sum of \p a and \p b.
/// \example
///
///     c = add(5, 4);
int add(int a, int b) { return a + b; }
```

Key Doxygen commands used:
- `\brief` for short descriptions
- `\param` for parameter documentation
- `\return` for return value documentation
- `\p` to reference parameters
- `\f$` for inline math equations
- `\example` for code examples

### Python Documentation Style

For Python code, Google-style docstrings are used:

```python
def function(param1, param2):
    """Short description of the function.
    
    Longer description with more details.
    
    Args:
        param1 (type): Description of param1.
        param2 (type): Description of param2.
        
    Returns:
        type: Description of return value.
        
    Example:
        >>> result = function(1, 2)
        >>> print(result)
    """
```

The documentation build process automatically converts these docstrings to properly formatted HTML documentation.

Sources:
[docs/contribute/contribution_recipes.rst:183-258]()(Documentation style guidelines)
[docs/contribute/example_python_docstring.rst:1-97]()(Python docstring example)
[cpp/pybind/core/nns/nearest_neighbor_search.cpp:22-159]()(Example of Python docstring in C++ bindings)

## Documentation Deployment

The documentation is deployed through a continuous integration process:

1. Documentation is built during CI/CD workflows
2. Generated files are pushed to the Open3D website repository
3. Multiple versions are maintained simultaneously

For documentation releases, the process includes:

1. Building documentation for the release version
2. Updating version information in `versions.js`
3. Pushing documentation to the website

Sources:
[docs/release.md:12-13]()
[docs/release.md:36-40]()

## Examples and Media in Documentation

The documentation system supports embedding various media:

1. Code examples (inline and in separate files)
2. Images and diagrams
3. Interactive Jupyter notebooks
4. External resources and links

This multi-modal documentation approach provides users with comprehensive learning resources for Open3D.

Sources:
[docs/contribute/example_python_docstring.rst:1-97]()
[docs/contribute/contribution_recipes.rst:247-254]()
[docs/_static/contribute/example_python_docstring.webp:1-150]()

---

# Page: Examples & Tools

# Examples & Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/benchmarks/t/pipelines/CMakeLists.txt](cpp/benchmarks/t/pipelines/CMakeLists.txt)
- [cpp/open3d/CMakeLists.txt](cpp/open3d/CMakeLists.txt)
- [cpp/open3d/Open3D.h.in](cpp/open3d/Open3D.h.in)
- [cpp/open3d/camera/CMakeLists.txt](cpp/open3d/camera/CMakeLists.txt)
- [cpp/open3d/geometry/CMakeLists.txt](cpp/open3d/geometry/CMakeLists.txt)
- [cpp/open3d/io/CMakeLists.txt](cpp/open3d/io/CMakeLists.txt)
- [cpp/open3d/pipelines/CMakeLists.txt](cpp/open3d/pipelines/CMakeLists.txt)
- [cpp/open3d/t/pipelines/CMakeLists.txt](cpp/open3d/t/pipelines/CMakeLists.txt)
- [cpp/open3d/t/pipelines/kernel/CMakeLists.txt](cpp/open3d/t/pipelines/kernel/CMakeLists.txt)
- [cpp/open3d/t/pipelines/kernel/FeatureCPU.cpp](cpp/open3d/t/pipelines/kernel/FeatureCPU.cpp)
- [cpp/open3d/t/pipelines/kernel/FeatureCUDA.cu](cpp/open3d/t/pipelines/kernel/FeatureCUDA.cu)
- [cpp/open3d/utility/CMakeLists.txt](cpp/open3d/utility/CMakeLists.txt)
- [cpp/pybind/t/pipelines/CMakeLists.txt](cpp/pybind/t/pipelines/CMakeLists.txt)
- [cpp/pybind/t/pipelines/registration/registration.h](cpp/pybind/t/pipelines/registration/registration.h)
- [cpp/tests/CMakeLists.txt](cpp/tests/CMakeLists.txt)
- [cpp/tests/t/pipelines/CMakeLists.txt](cpp/tests/t/pipelines/CMakeLists.txt)
- [cpp/tools/CMakeLists.txt](cpp/tools/CMakeLists.txt)
- [cpp/tools/ManuallyAlignPointCloud/CMakeLists.txt](cpp/tools/ManuallyAlignPointCloud/CMakeLists.txt)
- [docs/jupyter/visualization/3d_gaussian_splatting.ipynb](docs/jupyter/visualization/3d_gaussian_splatting.ipynb)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [examples/cpp/GaussianSplat.cpp](examples/cpp/GaussianSplat.cpp)

</details>



This page documents the C++ examples and command-line tools available in Open3D. These programs demonstrate how to use Open3D's functionality through concrete, runnable code examples. The examples serve as both learning resources and starting points for developing Open3D-based applications.

## Overview of Examples and Tools

Open3D provides two types of executable programs:
1. **C++ Examples**: Standalone programs demonstrating specific Open3D features
2. **Command-line Tools**: Utility programs for common 3D data processing tasks

```mermaid
graph TB
    subgraph "Examples System"
        ExamplesMacro["open3d_add_example macro<br/>examples/cpp/CMakeLists.txt"]
        Examples["C++ Examples<br/>60+ example programs"]
        ExampleBin["EXAMPLE_BIN_DIR<br/>examples/ directory"]
    end
    
    subgraph "Tools System"
        ToolsMacro["open3d_add_tool macro<br/>cpp/tools/CMakeLists.txt"]
        Tools["Command-line Tools<br/>Utility programs"]
        ManualAlign["ManuallyAlignPointCloud<br/>Separate subdirectory"]
    end
    
    subgraph "Open3D Library"
        Open3DLib["Open3D::Open3D<br/>Main library"]
        ThirdParty["3rd Party Libraries<br/>As needed per example"]
    end
    
    ExamplesMacro --> Examples
    Examples --> ExampleBin
    Examples --> Open3DLib
    Examples --> ThirdParty
    
    ToolsMacro --> Tools
    ManualAlign --> Tools
    Tools --> Open3DLib
    Tools --> ThirdParty
```

**Diagram: Examples and Tools Build System**

Sources: [examples/cpp/CMakeLists.txt:1-124](), [cpp/tools/CMakeLists.txt:1-19]()

## C++ Examples Build System

C++ examples are built using the `open3d_add_example` macro defined in [examples/cpp/CMakeLists.txt:3-28](). This macro:

1. Creates an executable target with the example name
2. Links against `Open3D::Open3D`
3. Optionally links additional 3rd party libraries (e.g., `Open3D::3rdparty_threads`, `Open3D::3rdparty_librealsense`)
4. Sets output directory to `${EXAMPLE_BIN_DIR}`
5. Excludes from default build unless `BUILD_EXAMPLES` is enabled

```mermaid
graph LR
    subgraph "Example Compilation Flow"
        Source["ExampleName.cpp<br/>Source file"]
        Macro["open3d_add_example<br/>CMake macro"]
        Executable["ExampleName<br/>Executable"]
        Output["examples/<br/>Output directory"]
    end
    
    subgraph "Dependencies"
        Open3D["Open3D::Open3D"]
        Optional["Optional libs<br/>threads, openmp, etc"]
    end
    
    Source --> Macro
    Macro --> Executable
    Executable --> Output
    Open3D --> Executable
    Optional --> Executable
```

**Diagram: Example Build Process**

The examples can be built iteratively to conserve space using the `build-examples-iteratively` target, which builds each example one at a time and removes intermediate objects.

Sources: [examples/cpp/CMakeLists.txt:1-28](), [examples/cpp/CMakeLists.txt:111-123]()

## C++ Examples Catalog

Open3D includes over 60 C++ examples demonstrating various features. The examples are categorized by functionality:

### Core Geometry Examples

| Example Name | Open3D Components Used | Purpose |
|--------------|------------------------|---------|
| `PointCloud` | `geometry::PointCloud` | Basic point cloud operations |
| `TriangleMesh` | `geometry::TriangleMesh` | Mesh creation and manipulation |
| `LineSet` | `geometry::LineSet` | Line set operations |
| `Octree` | `geometry::Octree` | Octree data structure |
| `Voxelization` | `geometry::VoxelGrid` | Voxel grid creation |
| `Image` | `geometry::Image` | Image processing |

Sources: [examples/cpp/CMakeLists.txt:37-43](), [examples/cpp/CMakeLists.txt:51-52](), [examples/cpp/CMakeLists.txt:64-73]()

### Registration Examples

These examples demonstrate point cloud alignment algorithms:

| Example Name | Algorithm | Key Classes |
|--------------|-----------|-------------|
| `GeneralizedICP` | Generalized ICP | `pipelines::registration::*` |
| `RegistrationColoredICP` | Colored ICP | `pipelines::registration::RegistrationColoredICP` |
| `RegistrationDopplerICP` | Doppler ICP | `pipelines::registration::*` |
| `RegistrationRANSAC` | RANSAC-based registration | `pipelines::registration::*` |
| `RegistrationFGR` | Fast Global Registration | `pipelines::registration::FastGlobalRegistration` |
| `EvaluatePCDMatch` | Match evaluation | `pipelines::registration::EvaluateRegistration` |
| `ViewPCDMatch` | Match visualization | `visualization::Visualizer` |

Sources: [examples/cpp/CMakeLists.txt:54-58](), [examples/cpp/CMakeLists.txt:33](), [examples/cpp/CMakeLists.txt:71]()

### RGBD Processing Examples

Examples demonstrating RGBD sensor data processing:

| Example Name | Feature | Components Used |
|--------------|---------|-----------------|
| `IntegrateRGBD` | RGBD integration | `pipelines::integration::*` |
| `OdometryRGBD` | RGBD odometry | `pipelines::odometry::*` |
| `RGBDOdometry` | RGBD odometry (alternative) | `pipelines::odometry::RGBDOdometry` |
| `TIntegrateRGBD` | Tensor-based RGBD integration | `t::pipelines::*` |
| `TOdometryRGBD` | Tensor-based odometry | `t::pipelines::odometry::RGBDOdometry` |

Sources: [examples/cpp/CMakeLists.txt:38](), [examples/cpp/CMakeLists.txt:44](), [examples/cpp/CMakeLists.txt:59](), [examples/cpp/CMakeLists.txt:62-63]()

### Visualization Examples

| Example Name | Features Demonstrated | Dependencies |
|--------------|----------------------|--------------|
| `Visualizer` | Basic visualization | `visualization::Visualizer` |
| `Draw` | High-level draw API | `visualization::Draw`, GUI required |
| `GaussianSplat` | 3D Gaussian Splatting visualization | `t::geometry::PointCloud`, GUI required |
| `MultipleWindows` | Multiple visualization windows | `gui::Application`, threads required |
| `OffscreenRendering` | Headless rendering | `visualization::rendering::*` |
| `ViewDistances` | Distance field visualization | `visualization::Visualizer` |
| `ViewGeometry` | General geometry viewer | `visualization::Visualizer` |

Sources: [examples/cpp/CMakeLists.txt:72](), [examples/cpp/CMakeLists.txt:79-83]()

### SLAM Examples

Examples demonstrating Simultaneous Localization and Mapping:

| Example Name | Feature | Requirements |
|--------------|---------|--------------|
| `SLAC` | Simultaneous Localization and Calibration | `t::pipelines::slac::*` |
| `SLACIntegrate` | SLAC with TSDF integration | `t::pipelines::slac::*` |
| `TICPSequential` | Sequential tensor ICP | `t::pipelines::registration::*`, threads |
| `TICP` | Tensor-based ICP | `t::pipelines::registration::*`, threads |
| `OfflineSLAM` | Offline SLAM pipeline | `t::pipelines::slam::*`, threads |
| `OnlineSLAMRGBD` | Online RGBD SLAM | `t::pipelines::slam::*`, threads |
| `OnlineSLAMRealSense` | RealSense-based online SLAM | `t::io::sensor::realsense::*`, RealSense SDK |

Sources: [examples/cpp/CMakeLists.txt:60-61](), [examples/cpp/CMakeLists.txt:83-89]()

### Sensor Integration Examples

Examples for RGBD camera integration:

| Example Name | Sensor | Dependencies |
|--------------|--------|--------------|
| `RealSenseBagReader` | Intel RealSense | `Open3D::3rdparty_librealsense`, `Open3D::3rdparty_jsoncpp` |
| `RealSenseRecorder` | Intel RealSense | `Open3D::3rdparty_librealsense` |
| `AzureKinectMKVReader` | Azure Kinect | `Open3D::3rdparty_jsoncpp` |
| `AzureKinectRecord` | Azure Kinect | `Open3D::3rdparty_k4a` |
| `AzureKinectViewer` | Azure Kinect | `Open3D::3rdparty_k4a` |
| `DepthCapture` | Generic depth capture | Core Open3D |

Sources: [examples/cpp/CMakeLists.txt:96-109](), [examples/cpp/CMakeLists.txt:32]()

### Utility Examples

| Example Name | Purpose | Components |
|--------------|---------|------------|
| `FileDialog` | File selection dialogs | `Open3D::3rdparty_tinyfiledialogs` |
| `FileSystem` | File system operations | `utility::filesystem::*` |
| `Log` | Logging functionality | `utility::Logger` |
| `ProgramOptions` | Command-line parsing | `utility::ProgramOptions` |
| `CPUInfo` | CPU information | `utility::CPUInfo` |
| `Flann` | FLANN nearest neighbor | `geometry::KDTreeFlann` |
| `OpenMP` | OpenMP parallelization | `Open3D::3rdparty_openmp` (optional) |

Sources: [examples/cpp/CMakeLists.txt:34-53]()

### Advanced Examples

| Example Name | Feature | Description |
|--------------|---------|-------------|
| `ColorMapOptimization` | Color map optimization | `pipelines::color_map::*` |
| `CameraPoseTrajectory` | Camera trajectory | `camera::PinholeCameraTrajectory` |
| `PoseGraph` | Pose graph optimization | `pipelines::registration::PoseGraph` |
| `ISSKeypoints` | ISS keypoint detection | `geometry::keypoint::ComputeISSKeypoints` |
| `PlanarPatchDetection` | Planar patch detection | Requires OpenMP |
| `TrimMeshBasedOnPointCloud` | Mesh trimming | Optionally uses OpenMP |
| `PCDFileFormat` | PCD format details | `io::ReadPointCloud` |
| `SYCLDemo` | SYCL backend demo | Requires `BUILD_SYCL_MODULE` |
| `DrawWebRTC` | WebRTC visualization | Requires `BUILD_WEBRTC` |

Sources: [examples/cpp/CMakeLists.txt:30-94]()

## Example of a C++ Example: GaussianSplat

The `GaussianSplat` example demonstrates visualization of 3D Gaussian Splatting data. This example shows the typical structure of an Open3D C++ example:

```mermaid
graph TB
    subgraph "GaussianSplat Example Flow"
        Main["main()<br/>Entry point"]
        ArgParse["Argument parsing<br/>utility::ProgramOptionExists"]
        ReadPC["t::io::ReadPointCloud()<br/>Load .ply or .splat file"]
        CreateObj["Create DrawObject<br/>visualization::DrawObject"]
        Draw["visualization::Draw()<br/>Display in window"]
    end
    
    subgraph "Key Components"
        TensorPC["t::geometry::PointCloud<br/>Holds Gaussian attributes"]
        IO["t::io::ReadPointCloud<br/>File format handler"]
        Vis["visualization::Draw<br/>High-level visualization API"]
    end
    
    Main --> ArgParse
    ArgParse --> ReadPC
    ReadPC --> TensorPC
    ReadPC --> CreateObj
    CreateObj --> Draw
    
    TensorPC --> CreateObj
    IO --> ReadPC
    Vis --> Draw
```

**Diagram: GaussianSplat Example Structure**

The example demonstrates:
1. Command-line argument handling with `utility::ProgramOptionExistsAny`
2. Reading point cloud files with `t::io::ReadPointCloud` (supports both `.ply` and `.splat` formats)
3. Working with tensor-based geometry (`t::geometry::PointCloud`)
4. Using the high-level `visualization::Draw` API for display

Sources: [examples/cpp/GaussianSplat.cpp:1-41]()

## Command-Line Tools

Open3D provides utility programs for common 3D data processing tasks. These tools are built using the `open3d_add_tool` macro defined in [cpp/tools/CMakeLists.txt:3-12]().

```mermaid
graph TB
    subgraph "Command-Line Tools"
        ConvertPC["ConvertPointCloud<br/>Format conversion"]
        ViewGeom["ViewGeometry<br/>Quick viewer"]
        ManualCrop["ManuallyCropGeometry<br/>Interactive cropping"]
        MergeMesh["MergeMesh<br/>Mesh merging"]
        GLInfo["GLInfo<br/>OpenGL information"]
        ManualAlign["ManuallyAlignPointCloud<br/>Interactive alignment"]
    end
    
    subgraph "Open3D Components Used"
        IO["io::ReadPointCloud<br/>io::WritePointCloud"]
        Vis["visualization::Visualizer<br/>visualization::gui::*"]
        Geom["geometry::PointCloud<br/>geometry::TriangleMesh"]
        GL["OpenGL context<br/>GLFW backend"]
    end
    
    ConvertPC --> IO
    ViewGeom --> Vis
    ViewGeom --> Geom
    ManualCrop --> Vis
    ManualAlign --> Vis
    MergeMesh --> IO
    MergeMesh --> Geom
    GLInfo --> GL
```

**Diagram: Command-Line Tools and Components**

### Tool Descriptions

| Tool Name | Purpose | Key Features |
|-----------|---------|--------------|
| `ConvertPointCloud` | Convert between point cloud formats | Supports all `io::` format handlers |
| `ViewGeometry` | Quick visualization of geometry files | Simple viewer for point clouds and meshes |
| `ManuallyCropGeometry` | Interactive geometry cropping | GUI-based selection and cropping |
| `MergeMesh` | Combine multiple mesh files | Merges multiple meshes into one |
| `GLInfo` | Display OpenGL capabilities | Reports OpenGL version, extensions, and limits |
| `ManuallyAlignPointCloud` | Manual point cloud alignment | Interactive alignment tool with GUI |

The `ManuallyAlignPointCloud` tool is more complex and has its own subdirectory with multiple source files:

```mermaid
graph LR
    subgraph "ManuallyAlignPointCloud Structure"
        Main["ManuallyAlignPointCloud.cpp<br/>Main program"]
        Session["AlignmentSession.cpp<br/>Session management"]
        VisAlign["VisualizerForAlignment.cpp<br/>Custom visualizer"]
    end
    
    subgraph "Dependencies"
        Open3D["Open3D::Open3D"]
        JSON["Open3D::3rdparty_jsoncpp<br/>Config file handling"]
        FileDialog["Open3D::3rdparty_tinyfiledialogs<br/>File dialogs"]
    end
    
    Main --> Session
    Main --> VisAlign
    Main --> Open3D
    Main --> JSON
    Main --> FileDialog
```

**Diagram: ManuallyAlignPointCloud Tool Structure**

Sources: [cpp/tools/CMakeLists.txt:1-19](), [cpp/tools/ManuallyAlignPointCloud/CMakeLists.txt:1-17]()

## Building and Running Examples

### Building C++ Examples

To build the C++ examples:

1. Configure CMake with `BUILD_EXAMPLES=ON`:
   ```bash
   cmake -DBUILD_EXAMPLES=ON ..
   ```

2. Build all examples:
   ```bash
   cmake --build . --target all
   ```

3. Or build examples iteratively (saves space):
   ```bash
   cmake --build . --target build-examples-iteratively
   ```

Examples are placed in `${CMAKE_RUNTIME_OUTPUT_DIRECTORY}/examples/`.

Sources: [examples/cpp/CMakeLists.txt:1](), [examples/cpp/CMakeLists.txt:21-25](), [examples/cpp/CMakeLists.txt:115-123]()

### Running C++ Examples

After building, run examples directly:

```bash
# Basic examples
./examples/PointCloud
./examples/TriangleMesh
./examples/Visualizer

# Examples with arguments
./examples/GaussianSplat path/to/file.ply
./examples/ViewGeometry path/to/model.ply

# Sensor examples (if built with sensor support)
./examples/RealSenseBagReader path/to/bag.bag
./examples/AzureKinectViewer
```

### Conditional Examples

Some examples are only built when specific features are enabled:

| Build Flag | Examples Enabled |
|------------|------------------|
| `BUILD_GUI=ON` | `Draw`, `GaussianSplat`, `MultipleWindows`, `OffscreenRendering`, SLAM examples |
| `BUILD_SYCL_MODULE=ON` | `SYCLDemo` |
| `BUILD_WEBRTC=ON` | `DrawWebRTC` |
| `BUILD_LIBREALSENSE=ON` | `RealSenseBagReader`, `RealSenseRecorder`, `OnlineSLAMRealSense` |
| `BUILD_AZURE_KINECT=ON` | `AzureKinectMKVReader`, `AzureKinectRecord`, `AzureKinectViewer` |

Sources: [examples/cpp/CMakeLists.txt:74-109]()

## Examples-to-Code Component Mapping

The examples demonstrate how to use Open3D's code components in practical applications:

```mermaid
graph TB
    subgraph "Example Categories"
        GeomExamples["Geometry Examples<br/>PointCloud, TriangleMesh, etc."]
        RegExamples["Registration Examples<br/>ICP variants, RANSAC, FGR"]
        RGBDExamples["RGBD Examples<br/>Integration, Odometry"]
        SLAMExamples["SLAM Examples<br/>SLAC, Online/Offline SLAM"]
        VisExamples["Visualization Examples<br/>Draw, GaussianSplat, etc."]
        SensorExamples["Sensor Examples<br/>RealSense, Azure Kinect"]
    end
    
    subgraph "Open3D Components"
        GeometryClasses["geometry::PointCloud<br/>geometry::TriangleMesh<br/>t::geometry::*"]
        RegClasses["pipelines::registration::*<br/>t::pipelines::registration::*"]
        IntegrationClasses["pipelines::integration::*<br/>pipelines::odometry::*"]
        SLAMClasses["t::pipelines::slac::*<br/>t::pipelines::slam::*"]
        VisClasses["visualization::Draw<br/>visualization::Visualizer<br/>gui::Application"]
        IOClasses["io::*<br/>t::io::sensor::*"]
    end
    
    GeomExamples --> GeometryClasses
    RegExamples --> RegClasses
    RGBDExamples --> IntegrationClasses
    SLAMExamples --> SLAMClasses
    VisExamples --> VisClasses
    SensorExamples --> IOClasses
```

**Diagram: Examples to Open3D Components Mapping**

### Key Examples by Feature Area

| Feature Area | Example Name | Primary Classes/Functions Used |
|--------------|--------------|-------------------------------|
| Core Geometry | `PointCloud`, `TriangleMesh` | `geometry::PointCloud`, `geometry::TriangleMesh` |
| Tensor Geometry | `TIntegrateRGBD`, `TOdometryRGBD` | `t::geometry::PointCloud`, `core::Tensor` |
| Registration | `GeneralizedICP`, `RegistrationFGR` | `pipelines::registration::RegistrationGeneralizedICP`, `pipelines::registration::FastGlobalRegistration` |
| Visualization | `Draw`, `Visualizer`, `GaussianSplat` | `visualization::Draw`, `visualization::Visualizer`, `gui::Application` |
| I/O | `FileSystem`, `PCDFileFormat` | `utility::filesystem::*`, `io::ReadPointCloud` |
| SLAM | `SLAC`, `OfflineSLAM`, `OnlineSLAMRGBD` | `t::pipelines::slac::*`, `t::pipelines::slam::Model` |
| Sensors | `RealSenseRecorder`, `AzureKinectViewer` | `t::io::sensor::realsense::*`, `io::sensor::azure_kinect::*` |

Sources: [examples/cpp/CMakeLists.txt:30-109](), [cpp/open3d/Open3D.h.in:1-152]()

## Open3D Header for Examples

All C++ examples and tools include the main Open3D header [cpp/open3d/Open3D.h.in:1-152](). This header provides access to all Open3D functionality through a single include:

```cpp
#include "open3d/Open3D.h"
```

The header includes:
- **Core**: `core::Tensor`, `core::Device`, `core::Dtype`, memory management
- **Geometry**: Legacy `geometry::*` and tensor-based `t::geometry::*` classes
- **I/O**: File format handlers in `io::*` and `t::io::*`
- **Pipelines**: Registration, odometry, integration, SLAM in `pipelines::*` and `t::pipelines::*`
- **Visualization**: `visualization::Visualizer`, `visualization::gui::*`, `visualization::rendering::*`
- **Utility**: Logging, file system, parallel processing, timing utilities

Conditional includes based on build flags:
- Azure Kinect sensor support (if `BUILD_AZURE_KINECT`)
- RealSense sensor support (if `BUILD_LIBREALSENSE`)
- WebRTC support (if `BUILD_WEBRTC`)

Sources: [cpp/open3d/Open3D.h.in:1-152]()

## Example Dependency Management

Examples link against the main Open3D library and optionally against 3rd party libraries:

```mermaid
graph LR
    subgraph "Example Dependencies"
        Example["Example Executable"]
        Open3DLib["Open3D::Open3D<br/>Main library"]
        Threads["Open3D::3rdparty_threads<br/>Thread support"]
        OpenMP["Open3D::3rdparty_openmp<br/>Parallel processing"]
        TinyFile["Open3D::3rdparty_tinyfiledialogs<br/>File dialogs"]
        LibRS["Open3D::3rdparty_librealsense<br/>RealSense SDK"]
        K4A["Open3D::3rdparty_k4a<br/>Azure Kinect SDK"]
        JSON["Open3D::3rdparty_jsoncpp<br/>JSON parsing"]
    end
    
    Example --> Open3DLib
    Example -.->|Optional| Threads
    Example -.->|Optional| OpenMP
    Example -.->|Optional| TinyFile
    Example -.->|Optional| LibRS
    Example -.->|Optional| K4A
    Example -.->|Optional| JSON
```

**Diagram: Example Dependency Links**

Examples link only against `Open3D::Open3D` by default. Additional libraries are specified per-example:

- Threading: `MultipleWindows`, `TICP`, `TICPSequential`, `OfflineSLAM`, `OnlineSLAMRGBD`, `OnlineSLAMRealSense`
- OpenMP: `OpenMP`, `PlanarPatchDetection`, `TrimMeshBasedOnPointCloud`, `RealSenseBagReader`
- File Dialogs: `FileDialog`
- RealSense: `RealSenseBagReader`, `RealSenseRecorder`, `OnlineSLAMRealSense`
- Azure Kinect: `AzureKinectRecord`, `AzureKinectViewer`
- JSON: `RealSenseBagReader`, `AzureKinectMKVReader`

Sources: [examples/cpp/CMakeLists.txt:3-28](), [examples/cpp/CMakeLists.txt:34-109]()

## Summary

Open3D's tutorials and examples provide a comprehensive learning resource for users at all levels. They cover the full range of Open3D's capabilities, from basic geometry processing to advanced visualization and machine learning integration. The Docker-based environment ensures that users can quickly get started without complex setup procedures.

For information about the overall documentation system, see [Documentation System](#8).

---

# Page: Version Management & Code Style

# Version Management & Code Style

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/0-build-issue-report.yml](.github/ISSUE_TEMPLATE/0-build-issue-report.yml)
- [.github/ISSUE_TEMPLATE/1-bug-report.yml](.github/ISSUE_TEMPLATE/1-bug-report.yml)
- [.github/ISSUE_TEMPLATE/2-questions.yml](.github/ISSUE_TEMPLATE/2-questions.yml)
- [.github/ISSUE_TEMPLATE/3-feature-request.yml](.github/ISSUE_TEMPLATE/3-feature-request.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [cpp/open3d/version.txt](cpp/open3d/version.txt)
- [docs/_templates/sidebar/variant-selector.html](docs/_templates/sidebar/variant-selector.html)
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
- [docs/versions.js](docs/versions.js)
- [python/README.rst](python/README.rst)
- [python/pyproject.toml](python/pyproject.toml)
- [python/requirements.txt](python/requirements.txt)
- [python/requirements_build.txt](python/requirements_build.txt)
- [python/requirements_jupyter_build.txt](python/requirements_jupyter_build.txt)
- [python/requirements_jupyter_install.txt](python/requirements_jupyter_install.txt)
- [python/requirements_style.txt](python/requirements_style.txt)
- [python/requirements_test.txt](python/requirements_test.txt)
- [python/setup.py](python/setup.py)
- [python/test/ml_ops/particle_network_tf.py](python/test/ml_ops/particle_network_tf.py)
- [python/test/ml_ops/test_tf_training_graph_mode.py](python/test/ml_ops/test_tf_training_graph_mode.py)
- [util/check_cpp_style.cmake](util/check_cpp_style.cmake)
- [util/check_style.py](util/check_style.py)

</details>



This document describes how Open3D manages version numbers across releases and enforces consistent code formatting across C++, Python, and Jupyter notebook files. For information about the documentation build process itself, see [Documentation Build Process](#8.1). For contribution guidelines, see the Open3D contribution documentation.

## Version Management

### Version Number Structure

Open3D uses semantic versioning with a three-component version number: `MAJOR.MINOR.PATCH`.

The authoritative version source is [cpp/open3d/version.txt:1-3](), which defines:

```
OPEN3D_VERSION_MAJOR 0
OPEN3D_VERSION_MINOR 19
OPEN3D_VERSION_PATCH 0
```

This file is read by the CMake build system and propagated to all build artifacts including Python packages, C++ libraries, and documentation.

**Sources:** [cpp/open3d/version.txt:1-3]()

### Version Propagation Architecture

```mermaid
graph TB
    VERSION_TXT["cpp/open3d/version.txt<br/>Source of Truth"]
    CMAKE["CMake Build System<br/>Reads version.txt"]
    SETUP_PY["python/setup.py<br/>@PROJECT_VERSION@"]
    SPHINX_CONF["docs/conf.py<br/>get_git_short_hash()"]
    MAKE_DOCS["docs/make_docs.py<br/>--is_release flag"]
    
    WHEELS["Python Wheels<br/>open3d-X.Y.Z-*.whl"]
    CPP_PKG["C++ Package<br/>Open3DConfig.h"]
    DOCS_HTML["Documentation<br/>version display"]
    VERSIONS_JS["docs/versions.js<br/>Version selector"]
    
    VERSION_TXT --> CMAKE
    CMAKE --> SETUP_PY
    CMAKE --> CPP_PKG
    CMAKE --> SPHINX_CONF
    
    SETUP_PY --> WHEELS
    SPHINX_CONF --> MAKE_DOCS
    MAKE_DOCS --> DOCS_HTML
    VERSIONS_JS --> DOCS_HTML
    
    GIT_HASH["Git Short Hash<br/>for dev versions"]
    GIT_HASH --> SPHINX_CONF
```

**Sources:** [cpp/open3d/version.txt:1-3](), [python/setup.py:171](), [docs/conf.py:36-42,109-111](), [docs/make_docs.py:403-413]()

### Version Handling in Documentation

The documentation system uses different version identifiers depending on the build context:

| Build Type | Version String | Determined By |
|------------|---------------|---------------|
| Development | `"primary ({git_hash})"` | [docs/conf.py:109-110]() |
| Release | `"X.Y.Z"` | [docs/make_docs.py:407]() with `--is_release` flag |
| Latest | `"latest"` | URL path convention |

The `make_docs.py` script controls version display:

- **Development builds** ([docs/make_docs.py:419-428]()): Display git commit hash via `get_git_short_hash()` function
- **Release builds** ([docs/make_docs.py:403-417]()): Read version from [cpp/open3d/version.txt:1-3]() and pass to `sphinx-build` via `-D version=X.Y.Z -D release=X.Y.Z` flags

**Sources:** [docs/conf.py:36-42,106-111](), [docs/make_docs.py:395-428]()

### Documentation Version Selector

The [docs/versions.js:1-81]() file generates an HTML table displayed in the documentation sidebar listing all available documentation versions:

- **main branch**: Latest development version at `https://www.open3d.org/docs/latest`
- **Release versions**: Tagged releases like `0.19.0`, `0.18.0`, etc.
- Each version links to both Python and C++ API documentation

The version selector is rendered via [docs/_templates/sidebar/variant-selector.html:1-21](), which dynamically loads [docs/versions.js:1-81]() to populate available versions.

**Sources:** [docs/versions.js:1-81](), [docs/_templates/sidebar/variant-selector.html:1-21]()

## Code Style Enforcement

Open3D enforces consistent code formatting across all source files using automated style checkers. The style system supports C++, CUDA, Python, and Jupyter notebook files.

### Style Tool Dependencies

The project uses these formatting tools, specified in [python/requirements_style.txt:1-4]():

```
clang-format==18.*
yapf==0.43.*
nbformat==5.10.*
```

**Sources:** [python/requirements_style.txt:1-4]()

### Style Checking Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CHECK_STYLE["util/check_style.py<br/>Main Python script"]
        CHECK_CPP_CMAKE["util/check_cpp_style.cmake<br/>CMake alternative"]
    end
    
    subgraph "Formatters"
        CPP_FMT["CppFormatter<br/>Lines 40-119"]
        PY_FMT["PythonFormatter<br/>Lines 122-190"]
        JUPYTER_FMT["JupyterFormatter<br/>Lines 193-263"]
    end
    
    subgraph "Configuration Files"
        CLANG_CONFIG[".clangformat<br/>Not shown in files"]
        YAPF_CONFIG[".style.yapf<br/>Referenced at line 356"]
    end
    
    subgraph "Tools"
        CLANG_FORMAT["clang-format binary<br/>_find_clang_format()"]
        YAPF_LIB["yapf library<br/>yapflib.yapf_api"]
        NBFORMAT_LIB["nbformat library"]
    end
    
    CHECK_STYLE --> CPP_FMT
    CHECK_STYLE --> PY_FMT
    CHECK_STYLE --> JUPYTER_FMT
    
    CHECK_CPP_CMAKE --> CLANG_FORMAT
    
    CPP_FMT --> CLANG_FORMAT
    PY_FMT --> YAPF_LIB
    JUPYTER_FMT --> YAPF_LIB
    JUPYTER_FMT --> NBFORMAT_LIB
    
    CLANG_FORMAT --> CLANG_CONFIG
    YAPF_LIB --> YAPF_CONFIG
```

**Sources:** [util/check_style.py:40-263,293-315,326-408]()

### File Coverage by Formatter

| Formatter | File Types | Directories Covered | Definition |
|-----------|------------|---------------------|------------|
| `CppFormatter` | `.h`, `.cpp`, `.cuh`, `.cu`, `.isph`, `.ispc`, `.h.in` | `cpp/`, `examples/`, `docs/_static/` | [util/check_style.py:30-34,358-361]() |
| `PythonFormatter` | `.py` | `examples/`, `docs/`, `python/`, `util/` | [util/check_style.py:18-23,365-366]() |
| `JupyterFormatter` | `.ipynb` | `examples/` | [util/check_style.py:25-27,367-369]() |

**Sources:** [util/check_style.py:18-34,358-369]()

### Standard File Headers

Both C++ and Python files must include a standard copyright header.

**C++ Header** ([util/check_style.py:42-48]()):
```cpp
// ----------------------------------------------------------------------------
// -                        Open3D: www.open3d.org                            -
// ----------------------------------------------------------------------------
// Copyright (c) 2018-2024 www.open3d.org
// SPDX-License-Identifier: MIT
// ----------------------------------------------------------------------------
```

**Python Header** ([util/check_style.py:124-130]()):
```python
# ----------------------------------------------------------------------------
# -                        Open3D: www.open3d.org                            -
# ----------------------------------------------------------------------------
# Copyright (c) 2018-2024 www.open3d.org
# SPDX-License-Identifier: MIT
# ----------------------------------------------------------------------------
```

The style checker validates that all files start with the appropriate header pattern.

**Sources:** [util/check_style.py:42-48,124-130]()

### CppFormatter Implementation

The `CppFormatter` class ([util/check_style.py:40-119]()) handles C++ and CUDA file formatting:

**Key Methods:**

| Method | Purpose | Line Range |
|--------|---------|------------|
| `__init__(file_paths, clang_format_bin)` | Initialize with file list and `clang-format` binary path | [util/check_style.py:50-52]() |
| `_check_style(file_path, clang_format_bin)` | Verify formatting and header validity | [util/check_style.py:54-78]() |
| `_apply_style(file_path, clang_format_bin)` | Apply formatting in-place | [util/check_style.py:80-88]() |
| `run(apply, no_parallel, verbose)` | Execute style check/apply with multiprocessing | [util/check_style.py:90-119]() |

The checker uses `clang-format -output-replacements-xml` to detect formatting differences without modifying files ([util/check_style.py:67-72]()), then applies changes with `clang-format -i` if requested ([util/check_style.py:82-88]()).

**Sources:** [util/check_style.py:40-119]()

### PythonFormatter Implementation

The `PythonFormatter` class ([util/check_style.py:122-190]()) uses the `yapf` library:

**Key Methods:**

| Method | Purpose | Line Range |
|--------|---------|------------|
| `__init__(file_paths, style_config)` | Initialize with file list and yapf config path | [util/check_style.py:132-134]() |
| `_check_style(file_path, style_config)` | Check formatting and header using `yapflib.yapf_api.FormatFile` | [util/check_style.py:136-153]() |
| `_apply_style(file_path, style_config)` | Apply formatting in-place | [util/check_style.py:155-159]() |
| `run(apply, no_parallel, verbose)` | Execute with multiprocessing support | [util/check_style.py:161-190]() |

The yapf configuration is loaded from `.style.yapf` in the repository root ([util/check_style.py:356]()).

**Sources:** [util/check_style.py:122-190,356]()

### JupyterFormatter Implementation

The `JupyterFormatter` class ([util/check_style.py:193-263]()) formats code cells in Jupyter notebooks:

**Processing Steps:**

1. Read notebook with `nbformat.read()` ([util/check_style.py:208-210]())
2. Validate notebook structure with `nbformat.validate()` ([util/check_style.py:210]())
3. Iterate through code cells, skipping those with `# noqa` marker ([util/check_style.py:213-219]())
4. Format cell source with `yapf.yapflib.yapf_api.FormatCode()` ([util/check_style.py:222-223]())
5. Write back with `nbformat.write()` if changes detected ([util/check_style.py:231-232]())

The formatter preserves non-code cells (markdown, raw) unchanged.

**Sources:** [util/check_style.py:193-263]()

### Style Checking Workflow

```mermaid
flowchart TD
    START["util/check_style.py"]
    PARSE_ARGS["Parse Arguments<br/>--apply, --no_parallel, --verbose"]
    FIND_TOOLS["Find Tools<br/>_find_clang_format()<br/>import yapf, nbformat"]
    GLOB_FILES["Glob Files<br/>_glob_files()"]
    
    FILTER["Filter Ignored Files<br/>_filter_files()"]
    
    CREATE_FORMATTERS["Create Formatters<br/>CppFormatter<br/>PythonFormatter<br/>JupyterFormatter"]
    
    RUN_CPP["CppFormatter.run()"]
    RUN_PY["PythonFormatter.run()"]
    RUN_JUPYTER["JupyterFormatter.run()"]
    
    CHECK_APPLY{"--apply flag?"}
    
    CHECK_MODE["Check mode:<br/>Report errors"]
    APPLY_MODE["Apply mode:<br/>Fix in-place"]
    
    COLLECT_ERRORS["Collect errors:<br/>changed_files<br/>wrong_header_files"]
    
    EXIT_SUCCESS["Exit 0:<br/>All files passed"]
    EXIT_FAILURE["Exit 1:<br/>Style errors found"]
    
    START --> PARSE_ARGS
    PARSE_ARGS --> FIND_TOOLS
    FIND_TOOLS --> GLOB_FILES
    GLOB_FILES --> FILTER
    FILTER --> CREATE_FORMATTERS
    
    CREATE_FORMATTERS --> RUN_CPP
    CREATE_FORMATTERS --> RUN_PY
    CREATE_FORMATTERS --> RUN_JUPYTER
    
    RUN_CPP --> CHECK_APPLY
    RUN_PY --> CHECK_APPLY
    RUN_JUPYTER --> CHECK_APPLY
    
    CHECK_APPLY -->|No| CHECK_MODE
    CHECK_APPLY -->|Yes| APPLY_MODE
    
    CHECK_MODE --> COLLECT_ERRORS
    APPLY_MODE --> COLLECT_ERRORS
    
    COLLECT_ERRORS -->|No errors| EXIT_SUCCESS
    COLLECT_ERRORS -->|Errors found| EXIT_FAILURE
```

**Sources:** [util/check_style.py:325-408]()

### Usage Examples

**Check style without applying changes:**
```bash
python util/check_style.py
```

**Apply style to all files:**
```bash
python util/check_style.py --apply
```

**Check style with verbose output and no parallel processing:**
```bash
python util/check_style.py --verbose --no_parallel
```

**CMake-based C++ style check (alternative):**
```bash
cmake -DPROJECT_SOURCE_DIR=/path/to/open3d \
      -DAPPLY=ON \
      -P util/check_cpp_style.cmake
```

The CMake version ([util/check_cpp_style.cmake:1-88]()) provides equivalent functionality for C++/CUDA files without Python dependencies, useful in CI environments where Python may not be available.

**Sources:** [util/check_style.py:325-348](), [util/check_cpp_style.cmake:1-14]()

### CI Integration

Style checking is integrated into the CI/CD pipeline (see [CI/CD Workflows](#2.2)) to automatically validate all pull requests. The CI runs `util/check_style.py` without the `--apply` flag, causing build failure if any style violations are detected.

**Sources:** [util/check_style.py:1-412]()

### Ignored Files

Some generated or external files are excluded from style checking:

- [cpp/open3d/visualization/shader/Shader.h]() - Generated shader code ([util/check_style.py:358-361]())

Additional patterns can be filtered using `_filter_files()` ([util/check_style.py:318-322]()).

**Sources:** [util/check_style.py:318-322,358-361]()