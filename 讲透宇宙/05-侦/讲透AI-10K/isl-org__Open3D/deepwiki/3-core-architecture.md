<!-- source: DeepWiki mcp.deepwiki.com · repo isl-org/Open3D · page 3 Core Architecture · fetched 2026-11-19 -->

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

