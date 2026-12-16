<!-- source: DeepWiki mcp.deepwiki.com · repo chainer/chainer · page 3 Backend System · fetched 2026-11-17 -->

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/_backend.py](chainer/_backend.py)
- [chainer/backend.py](chainer/backend.py)
- [chainer/backends/__init__.py](chainer/backends/__init__.py)
- [chainer/backends/_chainerx.py](chainer/backends/_chainerx.py)
- [chainer/backends/_cpu.py](chainer/backends/_cpu.py)
- [chainer/backends/cuda.py](chainer/backends/cuda.py)
- [chainer/backends/intel64.py](chainer/backends/intel64.py)
- [chainer/cuda.py](chainer/cuda.py)
- [tests/chainer_tests/backends_tests/test_chainerx.py](tests/chainer_tests/backends_tests/test_chainerx.py)
- [tests/chainer_tests/backends_tests/test_cpu.py](tests/chainer_tests/backends_tests/test_cpu.py)
- [tests/chainer_tests/backends_tests/test_cuda.py](tests/chainer_tests/backends_tests/test_cuda.py)
- [tests/chainer_tests/backends_tests/test_intel64.py](tests/chainer_tests/backends_tests/test_intel64.py)
- [tests/chainer_tests/test_backend.py](tests/chainer_tests/test_backend.py)

</details>



The Backend System in Chainer provides a unified device abstraction layer that enables seamless execution of neural networks across different hardware devices. It allows transparent data transfer between devices and offers a consistent interface for array operations. For information about specific backends like ChainerX, please see [ChainerX](#5).

## Device Abstraction Architecture

Chainer implements a device abstraction hierarchy centered around the `Device` base class that defines a common interface. This allows code written for Chainer to execute on different hardware platforms with minimal changes.

```mermaid
graph TD
    Device["Device (Abstract Base Class)"]
    CPU["CpuDevice"]
    GPU["GpuDevice"]
    Intel["Intel64Device"]
    ChainerX["ChainerxDevice"]
    
    Device --> CPU
    Device --> GPU
    Device --> Intel
    Device --> ChainerX
    
    CPU -. "uses" .-> NumPy["NumPy Arrays"]
    GPU -. "uses" .-> CuPy["CuPy Arrays"]
    Intel -. "uses" .-> iDeep["iDeep Arrays"]
    ChainerX -. "uses" .-> ChX["ChainerX Arrays"]
```

Sources:
- [chainer/_backend.py:32-130]() - Base `Device` class definition
- [chainer/backends/_cpu.py:11-37]() - `CpuDevice` implementation
- [chainer/backends/cuda.py:215-273]() - `GpuDevice` implementation
- [chainer/backends/intel64.py:26-70]() - `Intel64Device` implementation
- [chainer/backends/_chainerx.py:11-102]() - `ChainerxDevice` implementation

Each device implementation provides:
- Access to the appropriate array module (`xp` property)
- Methods for data transfer between devices
- Context management for device-specific operations
- Support for specific array types

## Device Specifiers

The backend system uses a flexible device specifier system that enables users to reference devices in multiple ways:

```mermaid
graph TD
    DevSpec["Device Specifier"]
    
    DevSpec --> StringSpec["String Specifier"]
    DevSpec --> DeviceObj["Device Object"]
    DevSpec --> IntSpec["Integer"]
    
    StringSpec --> ChXString["ChainerX Device\n'native:0', 'cuda:0'"]
    StringSpec --> ModuleString["Module String\n'@numpy', '@cupy:0', '@intel64'"]
    
    IntSpec --> NegInt["Negative Int\n-1 (CPU)"]
    IntSpec --> PosInt["Positive Int\n0, 1, ... (GPU)"]
    
    DeviceObj --> CpuDevObj["CpuDevice"]
    DeviceObj --> GpuDevObj["GpuDevice"]
    DeviceObj --> IntelDevObj["Intel64Device"]
    DeviceObj --> ChxDevObj["ChainerxDevice"]
```

The `get_device` function processes these specifiers and returns the appropriate device object:

| Device Type | Specifier Examples | Code Reference |
|-------------|-------------------|----------------|
| CPU         | `'@numpy'`, `-1`  | `CpuDevice()`  |
| GPU         | `'@cupy:0'`, `0`  | `GpuDevice(Device(0))` |
| Intel64     | `'@intel64'`      | `Intel64Device()` |
| ChainerX    | `'native:0'`, `'cuda:0'` | `ChainerxDevice(device)` |

Sources:
- [chainer/backend.py:101-182]() - `get_device` implementation 
- [tests/chainer_tests/test_backend.py:195-336]() - Device specifier tests

## Data Movement Between Devices

The backend system provides APIs for moving data between different devices:

```mermaid
graph LR
    CPU["CPU (NumPy)"]
    GPU["GPU (CuPy)"]
    Intel["Intel64 (iDeep)"]
    ChX["ChainerX"]
    
    CPU -- "to_gpu()" --> GPU
    GPU -- "to_cpu()" --> CPU
    CPU -- "device.send()" --> Intel
    Intel -- "to_cpu()" --> CPU
    CPU -- "to_chx()" --> ChX
    GPU -- "to_chx()" --> ChX
    ChX -- "from_chx()" --> CPU
    ChX -- "from_chx()" --> GPU
    
    CPU == "copyto()" ==> GPU
    GPU == "copyto()" ==> CPU
    ChX == "copyto()" ==> CPU
    ChX == "copyto()" ==> GPU
```

Key transfer functions:

- `device.send(array)`: Sends an array to the specified device
- `copyto(dst, src)`: Copies array data between devices
- `to_cpu(array)`: Converts array to CPU/NumPy
- `to_gpu(array)`: Converts array to GPU/CuPy
- `to_chx(array)`: Converts array to ChainerX
- `from_chx(array)`: Converts ChainerX array to NumPy or CuPy

Sources:
- [chainer/backend.py:40-82]() - `copyto` implementation
- [chainer/backends/cuda.py:395-470]() - `to_gpu` implementation
- [chainer/backends/cuda.py:473-501]() - `to_cpu` implementation
- [chainer/backends/_chainerx.py:105-119]() - `to_chx` and `from_chx` implementations

## Device Detection and Selection

The backend system provides functions to detect the appropriate device or array module:

```python
# Get device from array
device = chainer.get_device_from_array(array)

# Get array module (NumPy, CuPy, or ChainerX)
xp = chainer.get_array_module(array)

# Use specific device for operations
with chainer.using_device(device_spec):
    # Operations here use the specified device
```

Sources:
- [chainer/backend.py:217-247]() - `get_array_module` implementation
- [chainer/backend.py:250-283]() - `get_device_from_array` implementation
- [chainer/backend.py:193-216]() - `using_device` implementation

## Device Features and Capabilities

Each device implementation offers specific features and capabilities:

### CpuDevice

- Array module: NumPy
- Device specifier: `'@numpy'` or `-1`
- Supported array types: `numpy.ndarray`

### GpuDevice

- Array module: CuPy
- Device specifier: `'@cupy:<device_id>'` or non-negative integers
- Supported array types: `cupy.ndarray`
- Additional features:
  - Memory pool management
  - cuDNN integration
  - Tensor core support
  - CUDA kernel utilities

### Intel64Device

- Array module: NumPy with Intel optimizations
- Device specifier: `'@intel64'`
- Supported array types: `numpy.ndarray` and `ideep4py.mdarray`
- Uses Intel MKL-DNN for accelerated operations

### ChainerxDevice

- Array module: ChainerX
- Device specifier: Backend name and device (e.g., `'native:0'`, `'cuda:0'`)
- Supported array types: `chainerx.ndarray`
- Provides fallback to CPU or GPU devices

Sources:
- [chainer/backends/_cpu.py:11-62]() - `CpuDevice` implementation details
- [chainer/backends/cuda.py:215-273]() - `GpuDevice` implementation details
- [chainer/backends/intel64.py:26-147]() - `Intel64Device` and iDeep support
- [chainer/backends/_chainerx.py:11-201]() - `ChainerxDevice` and ChainerX integration

## Usage Example: Multi-Backend Function

The backend system enables creating functions that work regardless of the device:

```python
def my_function(x1, x2):
    # Get appropriate array module
    xp = chainer.get_array_module(x1, x2)
    
    # Use device-appropriate operations
    y = xp.dot(x1, x2)
    return xp.mean(y)
```

This function will work correctly with NumPy, CuPy, or ChainerX arrays, allowing code to run across different devices without modification.

## Backend Integration with Core Chainer Components

The Backend System serves as a foundation for Chainer's device-agnostic computation model:

```mermaid
graph TD
    Backend["Backend System"]
    Variable["Variable"]
    Link["Link/Chain"]
    Function["FunctionNode"]
    Gradient["Gradient Computation"]
    Optimizer["Optimizer"]
    
    Backend --> Variable
    Backend --> Function
    Backend --> Link
    Backend --> Optimizer
    
    Variable --> Function
    Variable --> Link
    Function --> Gradient
    Link --> Optimizer
    Gradient --> Optimizer
    
    Backend -. "provides device abstraction" .-> Computation["Computation Graph"]
```

The Backend System integrates with:
- [Variable and FunctionNode](#2.1) - Enabling automatic differentiation across devices
- [Link and Chain](#2.2) - Allowing neural network components to run on different devices
- [Optimizers](#2.4) - Supporting parameter updates on various hardware platforms

Sources:
- [chainer/backend.py:1-284]() - Core backend functionality
- [chainer/backends/cuda.py:1-825]() - CUDA backend implementation
- [chainer/backends/intel64.py:1-186]() - Intel64 backend implementation
- [chainer/backends/_chainerx.py:1-201]() - ChainerX backend implementation

## Device Selection Guidelines

When choosing a device for your computations:

| Device Type | Best For | Considerations |
|-------------|----------|----------------|
| CPU (`'@numpy'`) | Small models, debugging, development | Limited performance for large models |
| GPU (`'@cupy:0'`) | Training deep networks, large datasets | Requires CUDA, higher memory bandwidth |
| Intel64 (`'@intel64'`) | CPU acceleration without GPUs | Limited to specific operations, requires iDeep |
| ChainerX (`'native:0'`, `'cuda:0'`) | Production, performance-critical applications | Newest backend, highest performance |

The appropriate device can be selected based on hardware availability and computational needs, with minimal code changes required to switch between backends.

---

