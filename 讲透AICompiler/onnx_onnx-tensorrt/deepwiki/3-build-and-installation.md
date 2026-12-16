<!-- source: DeepWiki mcp.deepwiki.com · repo onnx/onnx-tensorrt · page 3 Build and Installation · fetched 2026-11-17 -->

# Build and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for building and installing ONNX-TensorRT, which enables ONNX models to run efficiently using NVIDIA's TensorRT inference engine. For information about the system architecture and components, see [Architecture](#2).

## Prerequisites

Before building ONNX-TensorRT, ensure you have the following dependencies installed:

| Dependency | Version | Notes |
|------------|---------|-------|
| CMake | 3.13+ | Required for build system |
| C++ Compiler | C++17 support | GCC, Clang, or MSVC |
| CUDA Toolkit | - | Typically in `/usr/local/cuda` |
| TensorRT | - | Headers and libraries |
| Protobuf | - | Library and compiler |

For the Python package, additional dependencies include:

| Dependency | Purpose |
|------------|---------|
| Python 3 | Runtime environment |
| pycuda | CUDA integration |
| numpy | Array operations |
| onnx | ONNX model handling |

Sources: [CMakeLists.txt:3-9](), [CMakeLists.txt:72-74](), [CMakeLists.txt:94-107]()

## Build System Overview

The following diagram illustrates the build components and their relationships:

```mermaid
graph TD
    subgraph "Source Code"
        ONNX["ONNX Submodule\n(third_party/onnx)"]
        Sources["C++ Source Files"]
    end
    
    subgraph "Build System"
        CMake["CMake Configuration"]
    end
    
    subgraph "Build Artifacts"
        Shared["nvonnxparser\n(Shared Library)"]
        Static["nvonnxparser_static\n(Static Library)"]
        ONNXIFI["trt_onnxify\n(Optional)"]
        Tests["getSupportedAPITest\n(Optional)"]
        PyPackage["onnx_tensorrt\n(Python Package)"]
    end
    
    subgraph "Dependencies"
        CUDA["CUDA Toolkit"]
        TRT["TensorRT"]
        Protobuf["Protobuf"]
    end
    
    Sources --> CMake
    ONNX --> CMake
    CMake --> Shared
    CMake --> Static
    CMake --> ONNXIFI
    CMake --> Tests
    CMake --> PyPackage
    
    CUDA --> CMake
    TRT --> CMake
    Protobuf --> CMake
    Protobuf --> ONNX
```

Sources: [CMakeLists.txt:39-60](), [CMakeLists.txt:151-170](), [CMakeLists.txt:175-178](), [CMakeLists.txt:184-186]()

## Getting the Source Code

First, clone the repository with its submodules:

```bash
git clone --recursive https://github.com/onnx/onnx-tensorrt.git
cd onnx-tensorrt
```

If you've already cloned without the `--recursive` flag, initialize and update the submodules:

```bash
git submodule update --init --recursive
```

Sources: [.gitmodules:1-4]()

## Building C++ Libraries

### CMake Configuration

Create a build directory and configure the project:

```bash
mkdir build
cd build
cmake ..
```

#### CMake Options

| Option | Description | Default |
|--------|-------------|---------|
| `-DTENSORRT_ROOT=<path>` | Path to TensorRT installation | Auto-detected |
| `-DCUDA_TOOLKIT_ROOT_DIR=<path>` | Path to CUDA Toolkit | `/usr/local/cuda` |
| `-DBUILD_ONNXIFI=ON/OFF` | Build ONNXIFI backend | OFF |
| `-DBUILD_API_TEST=ON/OFF` | Build API test executable | OFF |
| `-DONNX_NAMESPACE=<namespace>` | Custom namespace for ONNX | `onnx2trt_onnx` |

Sources: [CMakeLists.txt:94-96](), [CMakeLists.txt:104-107](), [CMakeLists.txt:62-64](), [CMakeLists.txt:183-186](), [CMakeLists.txt:86-89]()

### Build Process

The build process is illustrated in the following diagram:

```mermaid
flowchart TD
    subgraph "Library Generation"
        direction LR
        Build["make -j$(nproc)"] --> Shared["libnvonnxparser.so\n(or nvonnxparser_10.dll on Windows)"]
        Build --> Static["libnvonnxparser_static.a\n(or .lib on Windows)"]
        Build --> ONNXIFI["libtrt_onnxify.so\n(if BUILD_ONNXIFI=ON)"]
        Build --> Test["getSupportedAPITest\n(if BUILD_API_TEST=ON)"]
    end
    
    subgraph "Installation"
        Install["make install"] --> LibDir["Libraries\n/usr/local/lib"]
        Install --> IncludeDir["Headers\n/usr/local/include"]
    end
    
    Build --> Install
```

After configuration, build the libraries:

```bash
make -j$(nproc)
```

This will generate:
1. `libnvonnxparser.so` (shared library) on Linux/macOS, or `nvonnxparser_10.dll` on Windows
2. `libnvonnxparser_static.a` (static library) on Linux/macOS, or `.lib` on Windows 
3. `libtrt_onnxify.so` (if ONNXIFI support is enabled)
4. `getSupportedAPITest` (if API test is enabled)

Sources: [CMakeLists.txt:140-170](), [CMakeLists.txt:175-178](), [CMakeLists.txt:184-186]()

### Installing the Libraries

To install the libraries:

```bash
sudo make install
```

This installs:
- Libraries to `/usr/local/lib` (or system-specific location)
- Headers to `/usr/local/include`

Sources: [CMakeLists.txt:192-201]()

## Python Package Installation

ONNX-TensorRT provides a Python package that wraps the C++ libraries for easier integration with Python workflows.

### Dependencies

The Python package requires the following dependencies as specified in [setup.py:15-19]():

```bash
pip install pycuda numpy onnx
```

### Installation Methods

#### 1. Installing from Source

From the repository root directory:

```bash
pip install .
```

This builds and installs the `onnx_tensorrt` package.

#### 2. Using the Package

Here's how the Python package integrates with the C++ libraries:

```mermaid
graph TD
    subgraph "Python Layer"
        PyApp["Python Application"] --> Backend["onnx_tensorrt.backend"]
    end
    
    subgraph "C++ Libraries"
        Backend --> Parser["nvonnxparser"]
        Parser --> TRT["TensorRT Engine"]
    end
    
    subgraph "Model Flow"
        ONNXModel["ONNX Model"] --> Backend
        TRT --> Inference["Optimized Inference"]
    end
```

Sources: [setup.py:23-38]()

## Verification

### Verifying C++ Library Installation

Verify the C++ libraries are installed correctly:

```bash
ldconfig -p | grep nvonnxparser  # On Linux
```

### Verifying Python Package

To verify the Python package installation:

```python
import onnx_tensorrt
print(onnx_tensorrt.__version__)
```

## Troubleshooting

### Missing TensorRT Headers

If CMake cannot find TensorRT headers:

```bash
cmake -DTENSORRT_ROOT=/path/to/tensorrt ..
```

Sources: [CMakeLists.txt:104-107]()

### Missing CUDA Headers

If CMake cannot find CUDA headers:

```bash
cmake -DCUDA_TOOLKIT_ROOT_DIR=/path/to/cuda ..
```

Sources: [CMakeLists.txt:94-101]()

### Missing TensorRT Python Headers

If the TensorRT Python header `plugin.h` is not found, CMake will automatically download it from the NVIDIA GitHub repository.

Sources: [CMakeLists.txt:110-137]()

### Build Version Compatibility

ONNX-TensorRT is versioned to match TensorRT versions. The current version in the repository is `10.9.0`, which is designed to work with TensorRT 10.x.

Sources: [CMakeLists.txt:30-33]()

### Linking Errors

If you encounter linking errors related to missing TensorRT symbols, ensure the TensorRT library path is in your `LD_LIBRARY_PATH`:

```bash
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/path/to/tensorrt/lib
```

---

