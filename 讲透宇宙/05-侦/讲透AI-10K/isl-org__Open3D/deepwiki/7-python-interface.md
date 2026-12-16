<!-- source: DeepWiki mcp.deepwiki.com · repo isl-org/Open3D · page 7 Python Interface · fetched 2026-11-19 -->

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

