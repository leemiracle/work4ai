<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/glow · page 8 Building and Testing · fetched 2026-11-17 -->

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/run_coverage.sh](.circleci/run_coverage.sh)
- [.clang-format](.clang-format)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/modules/CoverageSupport.cmake](cmake/modules/CoverageSupport.cmake)
- [cmake/modules/GlowDefaults.cmake](cmake/modules/GlowDefaults.cmake)
- [cmake/modules/GlowTestSupport.cmake](cmake/modules/GlowTestSupport.cmake)
- [cmake/modules/SanitizerSupport.cmake](cmake/modules/SanitizerSupport.cmake)
- [docs/pytorch.md](docs/pytorch.md)
- [lib/Backends/Backends.cpp](lib/Backends/Backends.cpp)
- [lib/Backends/CMakeLists.txt](lib/Backends/CMakeLists.txt)
- [lib/Backends/CPU/CMakeLists.txt](lib/Backends/CPU/CMakeLists.txt)
- [lib/Backends/Interpreter/CMakeLists.txt](lib/Backends/Interpreter/CMakeLists.txt)
- [lib/Backends/Interpreter/tests/InterpreterParameterSweepTest.cpp](lib/Backends/Interpreter/tests/InterpreterParameterSweepTest.cpp)
- [lib/Backends/OpenCL/CMakeLists.txt](lib/Backends/OpenCL/CMakeLists.txt)
- [lib/Backends/OpenCL/OpenCLTensorLayout.cpp](lib/Backends/OpenCL/OpenCLTensorLayout.cpp)
- [tests/unittests/CMakeLists.txt](tests/unittests/CMakeLists.txt)
- [tests/unittests/GemmTest.cpp](tests/unittests/GemmTest.cpp)
- [tests/unittests/RecommendationSystemTest.cpp](tests/unittests/RecommendationSystemTest.cpp)
- [utils/download_datasets_and_models.py](utils/download_datasets_and_models.py)
- [utils/install_protobuf.sh](utils/install_protobuf.sh)
- [utils/scripts/gen_caffe2_model.py](utils/scripts/gen_caffe2_model.py)

</details>



This document provides a comprehensive guide for building the Glow compiler framework from source and running its test suite. It covers build configuration options, backend selection, testing frameworks, and troubleshooting common issues. For information on example networks, see [Example Networks](#8.1), and for detailed information on the testing infrastructure, see [Testing Infrastructure](#8.2).

## Prerequisites

Before building Glow, ensure you have the following software installed:

- **LLVM**: Version 7.0 or later
- **C++ Compiler**: With C++14 support
- **CMake**: Version 3.5 or later
- **Git**: For repository and submodule management
- **Required Submodules**: Initialize with `git submodule update --init --recursive`
- **Backend-Specific Dependencies**:
  - OpenCL libraries (if using OpenCL backend)
  - Protobuf (for model importing)
  - PNG library (optional, for image loading)

The build system will check for required submodules:

```bash
# Clone repository
git clone https://github.com/pytorch/glow.git
cd glow
git submodule update --init --recursive
```

Sources: [CMakeLists.txt:183-216]()

## Build System Overview

### Build Process Flow

```mermaid
flowchart TD
    Init["Initialize Repository"] --> Configure["Configure with CMake"]
    Configure --> Build["Build Glow"]
    Build --> Test["Run Tests"]
    
    subgraph "Configuration Options"
        CPU["CPU Backend\n(GLOW_WITH_CPU)"]
        LLVM["LLVM IR Codegen\n(GLOW_WITH_LLVMIRCODEGEN)"]
        OpenCL["OpenCL Backend\n(GLOW_WITH_OPENCL)"]
        NNPI["NNPI Backend\n(GLOW_WITH_NNPI)"]
        Habana["Habana Backend\n(GLOW_WITH_HABANA)"]
        BuildTests["Build Tests\n(GLOW_BUILD_TESTS)"]
        BuildExamples["Build Examples\n(GLOW_BUILD_EXAMPLES)"]
    end
    
    Configure --> CPU & LLVM & OpenCL & NNPI & Habana & BuildTests & BuildExamples
    
    subgraph "Test Types"
        Regular["Regular Tests\n(ninja check)"]
        Expensive["Expensive Tests\n(ninja check_expensive)"]
        Stress["Stress Tests\n(ninja check_expensive_stress)"]
    end
    
    Test --> Regular & Expensive & Stress
```

Sources: [CMakeLists.txt:1-39](), [CMakeLists.txt:286-296]()

## Building Glow

### Basic Build Procedure

```bash
# Create build directory
mkdir build && cd build

# Configure with default options
cmake -G Ninja ..

# Build
ninja all
```

### Build Configuration Options

Glow provides several configuration options that can be passed to CMake:

| Option | Default | Description |
|--------|---------|-------------|
| `GLOW_WITH_CPU` | ON | Build the LLVM-based JIT CPU backend |
| `GLOW_WITH_LLVMIRCODEGEN` | ON | Build the LLVM-based code generation library |
| `GLOW_WITH_OPENCL` | OFF | Build the OpenCL backend |
| `GLOW_WITH_NNPI` | OFF | Build the NNPI backend |
| `GLOW_WITH_HABANA` | OFF | Build the Habana backend |
| `GLOW_USE_PNG_IF_REQUIRED` | ON | Link with libpng if required |
| `GLOW_BUILD_EXAMPLES` | ON | Build the examples |
| `GLOW_BUILD_PYTORCH_INTEGRATION` | OFF | Build integration for PyTorch |
| `GLOW_BUILD_TESTS` | ON | Build the tests |
| `GLOW_BUILD_ONNXIFI_DYNLIB` | OFF | Build dynamic library for Onnxifi |
| `TENSOR_DIMS_32_BITS` | OFF | Use 32-bit tensor dimensions (default is 64-bit) |
| `GLOW_LIBJIT_FAST_MATH` | ON | Enable fast math for LIBJIT |
| `CMAKE_BUILD_TYPE` | Debug | Build type (Debug, Release, RelWithDebInfo) |

Sources: [CMakeLists.txt:8-21]()

### Backend System Architecture

```mermaid
classDiagram
    class Backend {
        <<interface>>
        +isOpSupported(Node*)
        +compile(Function*, BackendOptions&)
        +save(Function*, CompilationContext&)
        +createDeviceManager(DeviceConfig&)
    }
    
    class CPUBackend {
        +CPULLVMIRGen irGen
    }
    
    class OpenCLBackend {
        +OpenCLFunction createFunction(Function*)
    }
    
    class InterpreterBackend {
        +InterpreterFunction createFunction(Function*)
    }
    
    class NNPIBackend {
        +NNPIDeviceManager createDeviceManager()
    }
    
    class HabanaBackend {
        +HabanaFunction createFunction(Function*)
    }
    
    Backend <|-- CPUBackend
    Backend <|-- OpenCLBackend
    Backend <|-- InterpreterBackend
    Backend <|-- NNPIBackend
    Backend <|-- HabanaBackend
```

Sources: [lib/Backends/Backends.cpp:20-46](), [lib/Backends/CMakeLists.txt:1-39]()

### Backend-Specific Build Details

#### CPU Backend
The CPU backend uses LLVM for code generation and requires `GLOW_WITH_LLVMIRCODEGEN=ON`.

```bash
# Build with CPU backend (default)
cmake -G Ninja -DGLOW_WITH_CPU=ON ..
```

Sources: [lib/Backends/CPU/CMakeLists.txt:1-102]()

#### OpenCL Backend
The OpenCL backend requires OpenCL libraries to be installed.

```bash
# Build with OpenCL backend
cmake -G Ninja -DGLOW_WITH_OPENCL=ON ..
```

Sources: [lib/Backends/OpenCL/CMakeLists.txt:1-73]()

#### Interpreter Backend
The Interpreter backend is always built and serves as a reference implementation.

Sources: [lib/Backends/Interpreter/CMakeLists.txt:1-22]()

## Testing Glow

### Running Tests

Glow uses Google Test for its test framework. After building, you can run tests with the following commands:

```bash
# Run all regular tests
ninja check

# Run all tests including expensive tests
ninja check_expensive

# Run all tests including expensive and stress tests
ninja check_expensive_stress

# Run specific test executable
./tests/GraphTest
```

Sources: [CMakeLists.txt:277-296](), [cmake/modules/GlowTestSupport.cmake:1-109]()

### Test Organization

```mermaid
flowchart TD
    Tests["Glow Tests"]
    
    subgraph "By Type"
        Unit["Unit Tests\n(basic components)"]
        Backend["Backend Tests\n(backend specific)"]
        Integration["Integration Tests\n(end-to-end)"]
    end
    
    subgraph "By Category"
        Regular["Regular Tests\n(fast, run by default)"]
        Expensive["Expensive Tests\n(longer running)"]
        Stress["Stress Tests\n(system stress testing)"]
    end
    
    Tests --> Unit & Backend & Integration
    Tests --> Regular & Expensive & Stress
```

Sources: [tests/unittests/CMakeLists.txt:43-232](), [tests/unittests/CMakeLists.txt:492-542]()

### Backend-Specific Tests

For each backend, the following test executables are automatically generated:

- `<Backend>BackendCorrectnessTest`: Verifies correctness of backend operations
- `<Backend>BackendTest`: Tests backend-specific functionality
- `<Backend>DeviceManagerTest`: Tests device management
- `<Backend>GradCheckTest`: Tests gradient computations
- `<Backend>HostManagerTest`: Tests host manager with the backend
- `<Backend>MLTest`: Tests machine learning algorithms
- `<Backend>OperatorGradTest`: Tests gradient computations for operators
- `<Backend>OperatorTest`: Tests individual operators
- `<Backend>NumericsTest`: Tests numerical stability
- `<Backend>TensorLayoutTest`: Tests tensor layout handling
- `<Backend>RecommendationSystemTest`: Tests recommendation system models
- `<Backend>TraceEventsTest`: Tests tracing functionality
- `<Backend>DeferredWeightLoaderTest`: Tests deferred weight loading

Sources: [tests/unittests/CMakeLists.txt:492-542]()

### Test Coverage

To measure code coverage during testing:

```bash
# Configure with coverage enabled
cmake -G Ninja -DGLOW_USE_COVERAGE=ON ..

# Build and run coverage
ninja glow_coverage
```

This generates a coverage report in the `glow_coverage` directory.

Sources: [cmake/modules/CoverageSupport.cmake:1-69](), [.circleci/run_coverage.sh:1-19]()

## Advanced Build Configurations

### Sanitizers

Glow supports various sanitizers for debugging and error detection:

```bash
# Build with Address Sanitizer
cmake -G Ninja -DGLOW_USE_SANITIZER=Address ..

# Other options: Memory, MemoryWithOrigins, Undefined, Thread, Leaks
```

Sources: [cmake/modules/SanitizerSupport.cmake:1-56]()

### Building PyTorch Integration

To build Glow with PyTorch integration:

```bash
cmake -G Ninja -DGLOW_BUILD_PYTORCH_INTEGRATION=ON ..
```

The PyTorch integration allows running PyTorch models with Glow as the backend.

Sources: [CMakeLists.txt:258-270](), [docs/pytorch.md:1-181]()

## Troubleshooting Common Issues

### Missing Submodules
If you see errors about missing submodules, run:
```bash
git submodule update --init --recursive
```

### LLVM Version
Ensure LLVM 7.0 or later is installed and findable by CMake:
```bash
# On Ubuntu
apt-get install llvm-7 llvm-7-dev
```

### Backend-Specific Issues
- For OpenCL: Ensure OpenCL libraries and headers are installed
- For NNPI/Habana: Check vendor-specific documentation

### Build Errors
If you encounter build errors, try cleaning the build directory:
```bash
rm -rf build
mkdir build && cd build
cmake -G Ninja ..
```

### Formatting Issues
Glow uses clang-format for code formatting. If you're contributing code:
```bash
clang-format -i your_modified_files.cpp
```

Sources: [.clang-format:1-110]()

## Datasets and Models

You can download test datasets and models for experimenting with Glow:

```bash
# Download MNIST dataset
python utils/download_datasets_and_models.py -d mnist

# Download ONNX models
python utils/download_datasets_and_models.py -o resnet50 squeezenet
```

Sources: [utils/download_datasets_and_models.py:1-298]()

## Building for Different Environments

### Cross-Compilation
The CPU backend's LIBJIT component can be configured for cross-compilation:

```bash
# Example of cross-compilation flags
cmake -G Ninja -DCMAKE_TOOLCHAIN_FILE=your_toolchain.cmake ..
```

Sources: [lib/Backends/CPU/CMakeLists.txt:21-41]()

### Using External Backends
External backends can be registered in the build system through CMake files:

```bash
# Register external backends
add_subdirectory(path/to/your/external/backend)
```

Sources: [lib/Backends/CMakeLists.txt:19-21]()

---

