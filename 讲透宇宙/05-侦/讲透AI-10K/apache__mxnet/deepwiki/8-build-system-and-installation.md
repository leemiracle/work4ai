<!-- source: DeepWiki mcp.deepwiki.com · repo apache/mxnet · page 8 Build System and Installation · fetched 2026-11-19 -->

# Build System and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [ci/docker/runtime_functions.sh](ci/docker/runtime_functions.sh)
- [ci/jenkins/Jenkins_steps.groovy](ci/jenkins/Jenkins_steps.groovy)
- [cmake/Modules/FindOpenBLAS.cmake](cmake/Modules/FindOpenBLAS.cmake)
- [include/mxnet/c_api.h](include/mxnet/c_api.h)
- [include/mxnet/ndarray.h](include/mxnet/ndarray.h)
- [python/mxnet/__init__.py](python/mxnet/__init__.py)
- [python/mxnet/base.py](python/mxnet/base.py)
- [src/c_api/c_api.cc](src/c_api/c_api.cc)
- [src/ndarray/ndarray.cc](src/ndarray/ndarray.cc)
- [tests/tutorials/test_sanity_tutorials.py](tests/tutorials/test_sanity_tutorials.py)

</details>



This page provides detailed instructions for building Apache MXNet from source and installing it on different platforms. It covers the build system architecture, dependencies, configuration options, and platform-specific build processes. For information about deploying MXNet models in production environments, see [Deployment and Performance](#7).

## Build System Overview

Apache MXNet uses CMake as its primary build system, which provides a cross-platform way to configure and generate build files. The build system allows for a high degree of customization to support different hardware configurations, dependencies, and optimization options.

```mermaid
flowchart TB
    subgraph "Build Configuration"
        config["CMakeLists.txt"]
        modules["CMake Modules"]
        custom["config.cmake (Optional)"]
    end
    
    subgraph "Build Process"
        cmake["CMake Configure"]
        ninja["Ninja/Make"]
        compile["Compilation"]
        link["Linking"]
        install["Installation"]
    end
    
    subgraph "CI System"
        jenkins["Jenkins Pipeline"]
        docker["Docker Containers"]
        test["Automated Tests"]
    end
    
    config --> cmake
    modules --> cmake
    custom --> cmake
    cmake --> ninja
    ninja --> compile
    compile --> link
    link --> install
    
    jenkins --> docker
    docker --> cmake
    compile --> test
```

Sources: [CMakeLists.txt:18-205](), [ci/docker/runtime_functions.sh:39-111]()

## Dependencies

MXNet requires several dependencies to enable its full functionality. The core dependencies are required for any build, while others are optional and depend on your specific needs.

### Core Dependencies

These dependencies are required for all MXNet builds:

| Dependency | Purpose | Required Version |
|------------|---------|------------------|
| C++ Compiler | Compilation | GCC 7+ or Clang 6+ |
| CMake | Build system | 3.13+ |
| BLAS Library | Linear algebra | OpenBLAS, MKL, or Apple Accelerate |
| Python | Python bindings | 3.6+ |

Sources: [CMakeLists.txt:18-48](), [CMakeLists.txt:372-374]()

### Optional Dependencies

These dependencies enable additional features:

| Dependency | Purpose | Build Flag |
|------------|---------|------------|
| CUDA | GPU acceleration | USE_CUDA=ON |
| cuDNN | Deep learning primitives for GPU | USE_CUDNN=ON |
| cuTENSOR | Tensor operations for GPU | USE_CUTENSOR=ON |
| OpenCV | Computer vision operations | USE_OPENCV=ON |
| OpenMP | Multi-threading | USE_OPENMP=ON |
| oneDNN | Deep learning primitives | USE_ONEDNN=ON |
| TensorRT | Inference optimization | USE_TENSORRT=ON |

Sources: [CMakeLists.txt:59-114](), [CMakeLists.txt:284-311]()

## Build Architecture

The MXNet build system transforms source code into libraries that can be used by different language bindings. Here's a diagram of the architecture:

```mermaid
flowchart TB
    subgraph "Source Code"
        cpp["C++ Source Files"]
        cuda["CUDA Source Files"]
        headers["Header Files"]
        python_src["Python Source"]
    end
    
    subgraph "Build System"
        cmake["CMake"]
        compiler["C++/CUDA Compiler"]
        linker["Linker"]
    end
    
    subgraph "Output Libraries"
        libmxnet["libmxnet.so/dylib/dll"]
        static["Static Libraries"]
        python_pkg["Python Package"]
        other_langs["Other Language Bindings"]
    end
    
    cpp --> cmake
    cuda --> cmake
    headers --> cmake
    cmake --> compiler
    compiler --> linker
    linker --> libmxnet
    linker --> static
    
    libmxnet --> python_pkg
    python_src --> python_pkg
    libmxnet --> other_langs
```

Sources: [CMakeLists.txt:554-588](), [ci/jenkins/Jenkins_steps.groovy:26-41]()

## Build Options

MXNet provides numerous build options to customize the library according to your needs. These options are specified during the CMake configuration step.

### Common Build Options

| Option | Default | Description |
|--------|---------|-------------|
| USE_CUDA | ON | Enable NVIDIA GPU support |
| USE_OPENCV | ON | Build with OpenCV support |
| USE_OPENMP | ON | Build with OpenMP support |
| USE_ONEDNN | Platform-dependent | Build with oneDNN support |
| USE_LAPACK | ON | Build with LAPACK support |
| USE_DIST_KVSTORE | OFF | Enable distributed training support |
| USE_CPP_PACKAGE | OFF | Build C++ package |
| USE_JEMALLOC | OFF | Build with Jemalloc support |
| USE_GPERFTOOLS | OFF | Build with GPerfTools support |
| CMAKE_BUILD_TYPE | Release | Type of build (Debug, Release, RelWithDebInfo) |

Sources: [CMakeLists.txt:59-114](), [CMakeLists.txt:246-255]()

### Advanced Build Options

| Option | Default | Description |
|--------|---------|-------------|
| USE_CUDNN | ON (if USE_CUDA=ON) | Build with cuDNN support |
| MXNET_CUDA_ARCH | Auto | Target NVIDIA GPU architecture |
| USE_NCCL | OFF | Use NVIDIA NCCL for multi-GPU |
| USE_NVML | ON (if USE_CUDA=ON) | Build with NVML support |
| USE_TENSORRT | OFF | Enable TensorRT integration |
| USE_TVM_OP | OFF | Enable TVM operator build |
| USE_INT64_TENSOR_SIZE | ON (if 64-bit system) | Use int64 for tensor dimensions |

Sources: [CMakeLists.txt:72-76](), [CMakeLists.txt:105-113](), [CMakeLists.txt:370-371]()

## Build Process

The general process for building MXNet from source involves several steps. The diagram below illustrates this process:

```mermaid
flowchart TD
    subgraph "Setup"
        git["Git Clone Repository"]
        submodule["Initialize Submodules"]
        dep["Install Dependencies"]
    end
    
    subgraph "Configuration"
        create_build["Create Build Directory"]
        run_cmake["Run CMake"]
    end
    
    subgraph "Compilation"
        build["Build with Ninja/Make"]
        test["Run Tests (Optional)"]
    end
    
    subgraph "Installation"
        install["Install Libraries"]
        python_install["Install Python Package"]
    end
    
    git --> submodule
    submodule --> dep
    dep --> create_build
    create_build --> run_cmake
    run_cmake --> build
    build --> test
    test --> install
    install --> python_install
```

Sources: [ci/docker/runtime_functions.sh:39-46](), [ci/docker/runtime_functions.sh:112-148]()

### Building with CMake

Here's a typical command sequence to build MXNet with CMake:

1. Clone the repository and initialize submodules:
   ```bash
   git clone https://github.com/apache/mxnet.git
   cd mxnet
   git submodule update --init --recursive
   ```

2. Create a build directory and configure with CMake:
   ```bash
   mkdir -p build
   cd build
   cmake -DUSE_CUDA=ON -DUSE_CUDNN=ON -DUSE_BLAS=Open ..
   ```

3. Build the library:
   ```bash
   cmake --build . -j $(nproc)
   ```

4. Install the Python package:
   ```bash
   cd ../python
   pip install -e .
   ```

Sources: [ci/docker/runtime_functions.sh:72-102](), [ci/docker/runtime_functions.sh:112-148]()

## Platform-Specific Build Instructions

MXNet can be built on various platforms, with specific optimizations and requirements for each. Below are instructions for common platforms.

### Linux

Linux is the primary development platform for MXNet and offers the most comprehensive build options.

#### Ubuntu

Building on Ubuntu with GPU support:

```bash
# Install dependencies
sudo apt-get update
sudo apt-get install -y build-essential git ninja-build cmake libopenblas-dev python3-dev python3-pip

# For GPU support
# Install CUDA and cuDNN according to NVIDIA's instructions

# Clone and build
git clone https://github.com/apache/mxnet.git
cd mxnet
git submodule update --init --recursive
mkdir -p build
cd build
cmake -DUSE_CUDA=ON -DUSE_CUDNN=ON -DUSE_BLAS=Open -G Ninja ..
ninja
```

Sources: [ci/docker/runtime_functions.sh:639-661](), [ci/docker/runtime_functions.sh:319-348]()

#### CentOS/RHEL

Building on CentOS with CPU support:

```bash
# Install dependencies
sudo yum group install -y "Development Tools"
sudo yum install -y cmake3 openblas-devel python3-devel python3-pip

# Clone and build
git clone https://github.com/apache/mxnet.git
cd mxnet
git submodule update --init --recursive
mkdir -p build
cd build
cmake3 -DUSE_CUDA=OFF -DUSE_BLAS=Open -DUSE_ONEDNN=ON ..
make -j $(nproc)
```

Sources: [ci/docker/runtime_functions.sh:268-285](), [ci/docker/runtime_functions.sh:979-989]()

### macOS

macOS builds typically use Apple's Accelerate framework or OpenBLAS:

```bash
# Install dependencies with Homebrew
brew install cmake ninja openblas python

# Clone and build
git clone https://github.com/apache/mxnet.git
cd mxnet
git submodule update --init --recursive
mkdir -p build
cd build
cmake -DUSE_CUDA=OFF -DUSE_BLAS=Open -G Ninja ..
ninja
```

Sources: [CMakeLists.txt:739-742]()

### Windows

Windows builds are supported using Microsoft Visual Studio:

```bash
# Install dependencies
# Visual Studio 2019 with C++ components
# CMake for Windows
# Python for Windows
# CUDA Toolkit (for GPU support)

# Clone the repository
git clone https://github.com/apache/mxnet.git
cd mxnet
git submodule update --init --recursive

# Configure and build
mkdir build
cd build
cmake -G "Visual Studio 16 2019" -A x64 -DUSE_CUDA=ON -DUSE_CUDNN=ON ..
cmake --build . --config Release
```

Sources: [CMakeLists.txt:185-189](), [CMakeLists.txt:617-627](), [CMakeLists.txt:694-703]()

## Docker-Based Building

MXNet provides Docker-based build environments that simplify the setup process. These containers include all necessary dependencies for building MXNet with various configurations.

```mermaid
flowchart LR
    subgraph "Docker Containers"
        ubuntu_cpu["ubuntu_cpu"]
        ubuntu_gpu["ubuntu_gpu_cu11*"]
        centos_cpu["centos7_cpu"]
        centos_gpu["centos7_gpu"]
    end
    
    subgraph "Build Functions"
        build_cpu["build_ubuntu_cpu*"]
        build_gpu["build_ubuntu_gpu*"]
        build_centos_cpu["build_centos7_cpu*"]
        build_centos_gpu["build_centos7_gpu*"]
    end
    
    subgraph "Output Libraries"
        lib_cpu["CPU Libraries"]
        lib_gpu["GPU Libraries"]
        lib_specialized["Specialized Libraries"]
    end
    
    ubuntu_cpu --> build_cpu
    ubuntu_gpu --> build_gpu
    centos_cpu --> build_centos_cpu
    centos_gpu --> build_centos_gpu
    
    build_cpu --> lib_cpu
    build_gpu --> lib_gpu
    build_centos_cpu --> lib_cpu
    build_centos_gpu --> lib_gpu
    
    build_cpu --> lib_specialized
    build_gpu --> lib_specialized
```

Sources: [ci/docker/runtime_functions.sh:319-536](), [ci/jenkins/Jenkins_steps.groovy:94-326]()

### Using Docker for Building

```bash
# Pull MXNet CI docker image
docker pull mxnet/ci:gpu_cu101

# Run container with mounted MXNet source
docker run -it --gpus all -v $(pwd):/work/mxnet mxnet/ci:gpu_cu101 /bin/bash

# Inside container, build MXNet
cd /work/mxnet
mkdir -p build
cd build
cmake -DUSE_CUDA=ON -DUSE_CUDNN=ON -DUSE_BLAS=Open ..
make -j$(nproc)
```

Sources: [ci/docker/runtime_functions.sh:23-37]()

## Continuous Integration

MXNet uses Jenkins for continuous integration, with a comprehensive test pipeline that ensures builds work on all supported platforms.

```mermaid
flowchart TD
    subgraph "CI Triggers"
        pr["Pull Request"]
        commit["Commit to Master"]
        nightly["Nightly Build"]
    end
    
    subgraph "Jenkins Pipeline"
        stages["Pipeline Stages"]
        parallel["Parallel Builds"]
        artifacts["Build Artifacts"]
    end
    
    subgraph "Testing"
        unit["Unit Tests"]
        integration["Integration Tests"]
        tutorials["Tutorial Tests"]
    end
    
    pr --> stages
    commit --> stages
    nightly --> stages
    
    stages --> parallel
    parallel --> artifacts
    artifacts --> unit
    unit --> integration
    integration --> tutorials
```

Sources: [ci/jenkins/Jenkins_steps.groovy:43-68](), [ci/jenkins/Jenkins_steps.groovy:714-954]()

## Installing from Source

After building MXNet, you can install it to make it available system-wide.

### Installing the C++ Library

```bash
# From the build directory
sudo make install
```

This will install the MXNet shared libraries, headers, and CMake configuration files to your system.

### Installing the Python Package

```bash
# From the MXNet root directory
cd python
pip install -e .
```

This installs the MXNet Python package in development mode, using the shared library you just built.

Sources: [ci/docker/runtime_functions.sh:72-102](), [python/mxnet/base.py:284-305]()

## Troubleshooting

Common build issues and their solutions:

| Issue | Solution |
|-------|----------|
| CUDA/cuDNN version mismatch | Ensure CUDA and cuDNN versions are compatible |
| Missing dependencies | Install required dependencies before building |
| Compilation errors | Update to a supported compiler version (GCC 7+, Clang 6+) |
| Memory errors during build | Reduce parallel jobs with `-j` flag or increase swap space |
| Python import errors | Ensure `LD_LIBRARY_PATH` includes the directory with `libmxnet.so` |

Sources: [python/mxnet/base.py:295-304]()

## Conclusion

Building MXNet from source provides the highest level of customization and optimization for your specific hardware and use case. By following the instructions in this guide, you can build MXNet with the features you need for your deep learning projects.

For more information about specific features and their implementation details, refer to other sections of this wiki.

---

