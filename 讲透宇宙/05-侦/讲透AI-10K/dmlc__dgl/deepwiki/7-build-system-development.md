<!-- source: DeepWiki mcp.deepwiki.com · repo dmlc/dgl · page 7 Build System & Development · fetched 2026-11-19 -->

# Build System & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [Jenkinsfile](Jenkinsfile)
- [cmake/modules/CUDA.cmake](cmake/modules/CUDA.cmake)
- [cmake/util/FindCUDA.cmake](cmake/util/FindCUDA.cmake)
- [cmake/util/Util.cmake](cmake/util/Util.cmake)
- [docker/Dockerfile.ci_gpu](docker/Dockerfile.ci_gpu)
- [docker/install/conda_env/mxnet_cpu.yml](docker/install/conda_env/mxnet_cpu.yml)
- [docker/install/conda_env/mxnet_gpu.yml](docker/install/conda_env/mxnet_gpu.yml)
- [docker/install/conda_env/tensorflow_cpu.yml](docker/install/conda_env/tensorflow_cpu.yml)
- [docker/install/conda_env/tensorflow_gpu.yml](docker/install/conda_env/tensorflow_gpu.yml)
- [docker/install/conda_env/torch_cpu.yml](docker/install/conda_env/torch_cpu.yml)
- [docker/install/conda_env/torch_cpu_pip.txt](docker/install/conda_env/torch_cpu_pip.txt)
- [docker/install/conda_env/torch_gpu.yml](docker/install/conda_env/torch_gpu.yml)
- [docker/install/conda_env/torch_gpu_pip.txt](docker/install/conda_env/torch_gpu_pip.txt)
- [graphbolt/CMakeLists.txt](graphbolt/CMakeLists.txt)
- [graphbolt/build.sh](graphbolt/build.sh)
- [graphbolt/include/graphbolt/async.h](graphbolt/include/graphbolt/async.h)
- [graphbolt/src/cnumpy.cc](graphbolt/src/cnumpy.cc)
- [graphbolt/src/cnumpy.h](graphbolt/src/cnumpy.h)
- [graphbolt/src/io_uring.cc](graphbolt/src/io_uring.cc)
- [graphbolt/src/io_uring.h](graphbolt/src/io_uring.h)
- [script/build_dgl.sh](script/build_dgl.sh)
- [src/array/check.h](src/array/check.h)
- [src/random/random.cc](src/random/random.cc)
- [src/runtime/cuda/cuda_common.h](src/runtime/cuda/cuda_common.h)
- [tests/README.md](tests/README.md)
- [tests/python/pytorch/graphbolt/impl/test_disk_based_feature_store.py](tests/python/pytorch/graphbolt/impl/test_disk_based_feature_store.py)
- [tests/scripts/build_dgl.bat](tests/scripts/build_dgl.bat)
- [tests/scripts/build_dgl.sh](tests/scripts/build_dgl.sh)

</details>



This document provides a comprehensive overview of the DGL (Deep Graph Library) build system and development workflow. It covers how to build DGL from source, customize builds with various options, and understand the CI/CD infrastructure.

## Overview of the Build System

DGL uses CMake as its primary build system, with support for multiple platforms (Linux, macOS, Windows) and backends (PyTorch, MXNet, TensorFlow). The build system handles the compilation of core C++ components, CUDA extensions (when enabled), and various submodules including GraphBolt and the sparse library.

```mermaid
flowchart TD
    subgraph "DGL Build System"
        CMake["CMake Configuration"]
        BuildScripts["Build Scripts\nbuild_dgl.sh/bat"]
        
        subgraph "Components"
            CoreDGL["Core DGL Library\nlibdgl.so/dgl.dll"]
            TensorAdapters["Tensor Adapters\nPyTorch/MXNet/TF"]
            DGLSparse["DGL Sparse Library"]
            GraphBolt["GraphBolt Library"]
            Tests["Unit Tests"]
        end
        
        CMake --> CoreDGL
        CMake --> TensorAdapters
        CMake --> DGLSparse
        CMake --> GraphBolt
        CMake --> Tests
        
        BuildScripts --> CMake
    end
    
    subgraph "Backends"
        PyTorch["PyTorch"]
        MXNet["MXNet"]
        TensorFlow["TensorFlow"]
    end
    
    TensorAdapters --> PyTorch
    TensorAdapters --> MXNet
    TensorAdapters --> TensorFlow
    
    subgraph "Options"
        CUDA["CUDA Support"]
        CPU["CPU Only"]
        BuildTypes["Build Types\ndev/dogfood/release"]
        FeatureFlags["Feature Flags"]
    end
    
    CMake --> CUDA
    CMake --> CPU
    CMake --> BuildTypes
    CMake --> FeatureFlags
```

Sources: [CMakeLists.txt:1-551](), [script/build_dgl.sh:1-93](), [tests/scripts/build_dgl.sh:1-63](), [tests/scripts/build_dgl.bat:1-34]()

## Build Types and Feature Flags

DGL supports three build types with different optimization levels and features:

| Build Type | Description | Optimization | Use Case |
|------------|-------------|--------------|----------|
| dev        | Development build with debug symbols | -O0 -g3 -ggdb (gcc/clang)<br>/Od (MSVC) | Local development, debugging |
| dogfood    | Intermediate build for testing | -O2 -DNDEBUG (gcc/clang)<br>/O2 /DNDEBUG (MSVC) | Regression testing, benchmarking |
| release    | Optimized release build | -O2 -DNDEBUG (gcc/clang)<br>/O2 /DNDEBUG (MSVC) | Production deployment |

Feature flags can be selectively enabled based on the build type:

```mermaid
flowchart LR
    BuildType["Build Type"]
    
    subgraph "Feature Flags"
        BuildSparse["BUILD_SPARSE\nDGL sparse library"]
        BuildTorch["BUILD_TORCH\nPyTorch plugin"]
        UseEpoll["USE_EPOLL\nUse epoll for socket communicator"]
        UseLibxsmm["USE_LIBXSMM\nLIBXSMM library optimization"]
        UseOpenMP["USE_OPENMP\nOpenMP support"]
        BuildGraphbolt["BUILD_GRAPHBOLT\nGraphBolt library"]
        BuildCppTest["BUILD_CPP_TEST\nC++ unit tests"]
        LibcxxParallel["LIBCXX_ENABLE_PARALLEL_ALGORITHMS\nParallel algorithms library"]
        RebuildLibxsmm["REBUILD_LIBXSMM\nClean LIBXSMM build cache"]
        UseHdfs["USE_HDFS\nHDFS support"]
        UseS3["USE_S3\nS3 support"]
    end
    
    BuildType -->|"dev"| BuildCppTest
    BuildType -->|"all"| BuildSparse
    BuildType -->|"all"| BuildTorch
    BuildType -->|"all"| UseEpoll
    BuildType -->|"all"| UseLibxsmm
    BuildType -->|"all"| UseOpenMP
    BuildType -->|"all"| BuildGraphbolt
    BuildType -->|"none"| LibcxxParallel
    BuildType -->|"none"| RebuildLibxsmm
    BuildType -->|"none"| UseHdfs
    BuildType -->|"none"| UseS3
```

Sources: [CMakeLists.txt:19-126](), [cmake/util/Util.cmake:1-69]()

## Build Dependencies

DGL depends on several external libraries, some of which are included as git submodules:

```mermaid
flowchart TD
    DGL["DGL Core"]
    
    subgraph "Required Dependencies"
        dlpack["dlpack\nTensor specifications"]
        dmlc["dmlc-core\nCore utilities"]
        TSLRobin["tsl_robin_map\nHash map implementation"]
        PCG["pcg\nRandom number generator"]
    end
    
    subgraph "Optional Dependencies"
        CUDA["CUDA\nFor GPU support"]
        METIS["METIS\nGraph partitioning"]
        GKlib["GKlib\nGeneral utilities"]
        Nanoflann["nanoflann\nkNN search"]
        LibXSMM["libxsmm\nMatrix multiplication optimization"]
        GoogleTest["googletest\nFor C++ unit tests"]
        HugeCTR["HugeCTR\nGPU embedding cache"]
        CCCL["CCCL\nCUDA C++ Core Libraries"]
        liburing["liburing\nLinux io_uring interface"]
        cuCollections["cuCollections\nGPU data structures"]
        Taskflow["taskflow\nParallel task programming"]
    end
    
    DGL --> dlpack
    DGL --> dmlc
    DGL --> TSLRobin
    DGL --> PCG
    
    DGL -.->|"if USE_CUDA=ON"| CUDA
    DGL -.->|"if NOT EXTERNAL_METIS_PATH"| METIS
    METIS -.-> GKlib
    DGL -.->|"if NOT EXTERNAL_NANOFLANN_PATH"| Nanoflann
    DGL -.->|"if USE_LIBXSMM=ON"| LibXSMM
    DGL -.->|"if BUILD_CPP_TEST=ON"| GoogleTest
    DGL -.->|"if USE_CUDA=ON"| HugeCTR
    DGL -.->|"if USE_CUDA=ON"| CCCL
    
    subgraph "GraphBolt Dependencies"
        GB_CUDA["CUDA Support"]
        GB_OpenMP["OpenMP\nParallel processing"]
        GB_liburing["liburing\nFast I/O operations"]
        GB_Taskflow["taskflow\nParallel task scheduling"]
    end
    
    GraphBolt["GraphBolt"] -.->|"if USE_CUDA=ON"| GB_CUDA
    GraphBolt -.->|"if USE_OPENMP=ON"| GB_OpenMP
    GraphBolt -.->|"if USE_LIBURING=ON"| GB_liburing
    GraphBolt -.->|"if BUILD_WITH_TASKFLOW=ON"| GB_Taskflow
```

Sources: [.gitmodules:1-40](), [CMakeLists.txt:261-389](), [graphbolt/CMakeLists.txt:1-167]()

## Building DGL from Source

### Prerequisites

- C++ compiler with C++17 support
- CMake >= 3.18
- Git
- For GPU support: CUDA Toolkit
- Python and backend frameworks (PyTorch, MXNet, or TensorFlow)

### Using the Build Scripts

DGL provides helper scripts to simplify the build process:

**Linux/macOS**:
```bash
# CPU-only build
bash script/build_dgl.sh -c

# GPU build
bash script/build_dgl.sh -g

# Clean build with custom CMake options
bash script/build_dgl.sh -c -r -e '-DBUILD_TORCH=ON -DUSE_OPENMP=OFF'

# Specify build type
bash script/build_dgl.sh -c -t release
```

**Windows**:
```batch
call "C:\Program Files (x86)\Microsoft Visual Studio\2019\BuildTools\VC\Auxiliary\Build\vcvars64.bat"
cmake -DCMAKE_CXX_FLAGS="/DDGL_EXPORTS" -DCMAKE_CONFIGURATION_TYPES="Release" .. -G "Visual Studio 16 2019"
msbuild dgl.sln /m /nr:false
```

```mermaid
flowchart TD
    Start["Start Build"]
    
    subgraph "Linux/macOS"
        L_Script["script/build_dgl.sh"]
        L_Options{"Options"}
        L_Clean["Remove build files\nrm -rf build"]
        L_BuildDir["Create build directory\nmkdir -p build"]
        L_CMake["Configure with CMake\ncmake -DUSE_CUDA=...]
        L_Make["Build\nmake -j"]
    end
    
    subgraph "Windows"
        W_Script["tests/scripts/build_dgl.bat"]
        W_MSVC["Configure MSVC\nvcvars64.bat"]
        W_CMake["Configure with CMake\ncmake -G 'Visual Studio 16 2019'..."]
        W_MSBuild["Build\nmsbuild dgl.sln"]
    end
    
    Start --> L_Script
    Start --> W_Script
    
    L_Script --> L_Options
    L_Options -->|"-r (remove)"| L_Clean
    L_Options -->|"-c/-g (CPU/GPU)"| L_BuildDir
    L_Clean --> L_BuildDir
    L_BuildDir --> L_CMake
    L_CMake --> L_Make
    
    W_Script --> W_MSVC
    W_MSVC --> W_CMake
    W_CMake --> W_MSBuild
```

Sources: [script/build_dgl.sh:1-93](), [tests/scripts/build_dgl.sh:1-63](), [tests/scripts/build_dgl.bat:1-34]()

### Building GraphBolt

GraphBolt is built as part of the main DGL build process, but has its own CMake configuration:

```bash
# Building GraphBolt from the main DGL build
cmake -DBUILD_GRAPHBOLT=ON ..
make -j

# Building GraphBolt directly
cd graphbolt
mkdir -p build
cd build
cmake -DUSE_CUDA=ON ..
make -j
```

GraphBolt has several optional features:
- CUDA support for GPU acceleration
- OpenMP for parallel CPU computation
- liburing for efficient I/O operations (Linux only)
- Taskflow for parallel task execution

Sources: [graphbolt/CMakeLists.txt:1-167](), [graphbolt/build.sh:1-49]()

## CUDA Configuration

When building with CUDA support (`USE_CUDA=ON`), DGL configures target architectures based on the `CUDA_ARCH_NAME` parameter:

```mermaid
flowchart TD
    CudaSupport["USE_CUDA=ON\nEnables CUDA support"]
    
    subgraph "Architecture Selection"
        ArchAuto["Auto\nDetect installed GPUs"]
        ArchAll["All\nBuild for all known architectures"]
        ArchManual["Manual\nSpecify architectures explicitly"]
        ArchKepler["Kepler\nsm_35"]
        ArchMaxwell["Maxwell\nsm_50"]
        ArchPascal["Pascal\nsm_60"]
        ArchVolta["Volta\nsm_70"]
        ArchTuring["Turing\nsm_75"]
        ArchAmpere["Ampere\nsm_80"]
        ArchAda["Ada\nsm_89"]
        ArchHopper["Hopper\nsm_90"]
    end
    
    CudaSupport --> ArchAuto
    CudaSupport --> ArchAll
    CudaSupport --> ArchManual
    CudaSupport --> ArchKepler
    CudaSupport --> ArchMaxwell
    CudaSupport --> ArchPascal
    CudaSupport --> ArchVolta
    CudaSupport --> ArchTuring
    CudaSupport --> ArchAmpere
    CudaSupport --> ArchAda
    CudaSupport --> ArchHopper
    
    subgraph "CUDA Components"
        CoreCUDA["Core CUDA Operations\nsrc/array/cuda, src/runtime/cuda"]
        GraphBoltCUDA["GraphBolt CUDA\ngraphbolt/src/cuda"]
        GPUCache["HugeCTR GPU Cache\nthird_party/HugeCTR/gpu_cache"]
    end
    
    CudaSupport --> CoreCUDA
    CudaSupport --> GraphBoltCUDA
    CudaSupport --> GPUCache
```

Sources: [CMakeLists.txt:139-147](), [cmake/modules/CUDA.cmake:1-252]()

## Continuous Integration

DGL uses Jenkins for CI/CD with a multi-stage pipeline for testing across different platforms and backend frameworks:

```mermaid
flowchart TD
    PR["Pull Request"]
    
    subgraph "Jenkins Pipeline"
        Auth["Authentication\nVerify contributor"]
        Regression["Regression Test\nFor benchmarking (Admins only)"]
        LintCheck["Lint Check\nCode style verification"]
        
        subgraph "Build Stage"
            CPUBuild["CPU Build\nLinux"]
            GPUBuild["GPU Build\nLinux"]
            CUGraphBuild["PyTorch Cugraph GPU Build\nWith Rapids"]
            Win64Build["CPU Build\nWindows"]
        end
        
        subgraph "Test Stage"
            CPPTestCPU["C++ CPU Tests"]
            CPPTestGPU["C++ GPU Tests"]
            CPPTestWin["C++ CPU Tests\nWindows"]
            
            TorchCPU["PyTorch CPU Tests"]
            TorchGPU["PyTorch GPU Tests"]
            TorchWin["PyTorch CPU Tests\nWindows"]
            
            TensorflowCPU["Tensorflow CPU Tests"]
            TensorflowGPU["Tensorflow GPU Tests"]
            
            Distributed["Distributed Tests"]
            CUGraphTests["Cugraph GPU Tests"]
            DGLGo["DGL-Go Tests"]
        end
    end
    
    PR --> Auth
    Auth --> Regression
    Auth --> LintCheck
    
    LintCheck --> CPUBuild
    LintCheck --> GPUBuild
    LintCheck --> CUGraphBuild
    LintCheck --> Win64Build
    
    CPUBuild --> CPPTestCPU
    CPUBuild --> TorchCPU
    CPUBuild --> TensorflowCPU
    CPUBuild --> Distributed
    CPUBuild --> DGLGo
    
    GPUBuild --> CPPTestGPU
    GPUBuild --> TorchGPU
    GPUBuild --> TensorflowGPU
    
    CUGraphBuild --> CUGraphTests
    
    Win64Build --> CPPTestWin
    Win64Build --> TorchWin
```

The CI infrastructure uses Docker containers for Linux environments and specialized Jenkins nodes for different platforms:

| Node Type | Purpose | Instance Type | Executors per Node |
|-----------|---------|---------------|-------------------|
| linux-benchmark-node | Authentication and lint check | m5.2xlarge (8 vCPUs, 32 GB) | 6 |
| dgl-ci-linux-cpu | Linux CPU build and test | m6i.24xlarge (96 vCPUs, 384 GB) | 6 |
| dgl-ci-linux-gpu | Linux GPU build and test | g4dn.4xlarge (16 vCPUs, 64 GB, 1 GPU) | 1 |
| dgl-ci-windows-cpu | Windows CPU build and test | m6i.8xlarge (32 vCPUs, 128 GB) | 2 |

Sources: [Jenkinsfile:1-680]()

### Docker Environments

The CI system uses specialized Docker images for different test environments:

- `dgllib/dgl-ci-lint`: For linting and code style checks
- `dgllib/dgl-ci-cpu`: For CPU builds and tests
- `dgllib/dgl-ci-gpu`: For GPU builds and tests
- `rapidsai/cugraph_stable_torch-cuda`: For Cugraph integration tests

These Docker environments include the necessary dependencies for different backends:

| Backend | Environment | Python | Key Packages |
|---------|-------------|--------|-------------|
| PyTorch | pytorch-ci | 3.10 | torch==2.3.0, networkx, numpy, scipy |
| MXNet | mxnet-ci | 3.7.0 | mxnet==1.6.0 (CPU) / mxnet-cu101==1.7.0 (GPU) |
| TensorFlow | tensorflow-ci | 3.7.0 | tensorflow==2.3.0 |

Sources: [docker/install/conda_env/torch_cpu.yml:1-7](), [docker/install/conda_env/torch_gpu.yml:1-7](), [docker/install/conda_env/torch_cpu_pip.txt:1-25](), [docker/install/conda_env/torch_gpu_pip.txt:1-23](), [docker/install/conda_env/mxnet_cpu.yml:1-23](), [docker/install/conda_env/mxnet_gpu.yml:1-23](), [docker/install/conda_env/tensorflow_cpu.yml:1-23](), [docker/install/conda_env/tensorflow_gpu.yml:1-23](), [docker/Dockerfile.ci_gpu:1-39]()

## Development Workflow

The development workflow follows these general steps:

1. **Code Changes**: Implement features or fix bugs
2. **Testing**: Run unit tests and examples
3. **Code Review**: Submit a pull request for review
4. **CI Verification**: Automated tests via Jenkins
5. **Merge**: Changes are merged after approval

```mermaid
flowchart LR
    Developer["Developer"]
    DGLRepo["DGL Repository"]
    
    subgraph "Development Process"
        Fork["Fork Repository"]
        Clone["Clone Repository"]
        Branch["Create Branch"]
        Code["Write Code"]
        Test["Run Local Tests"]
        PR["Create Pull Request"]
        Review["Code Review"]
        CI["CI Tests"]
        Merge["Merge to Master"]
    end
    
    Developer -->|"1. Fork"| Fork
    Fork -->|"2. Clone"| Clone
    Clone -->|"3. Branch"| Branch
    Branch -->|"4. Code"| Code
    Code -->|"5. Test"| Test
    Test -->|"6. Push"| PR
    PR -->|"7. Review"| Review
    PR -->|"8. CI"| CI
    Review -->|"9. Approved"| Merge
    CI -->|"Tests Pass"| Merge
    Merge -->|"Update"| DGLRepo
```

### Testing

DGL provides several testing mechanisms:

1. **C++ Unit Tests**: Built when `BUILD_CPP_TEST=ON` (default in dev builds)
   ```bash
   # Build and run C++ tests
   bash script/build_dgl.sh -c -r
   ./runUnitTests
   ```

2. **Python Unit Tests**: Tests for different backends and components
   ```bash
   # Run all Python tests
   pytest tests/
   
   # Run backend-specific tests
   DGLBACKEND=pytorch pytest tests/pytorch/
   ```

3. **Example Tests**: Verify examples are working correctly
   ```bash
   # Run example tests
   bash tests/scripts/task_example_test.sh cpu
   ```

Sources: [tests/README.md:1-27](), [tests/scripts/task_cpp_unit_test.sh](), [tests/scripts/task_unit_test.sh]()

## Special Features

### GraphBolt I/O Performance

GraphBolt includes specialized I/O operations for high-performance graph data loading, particularly for disk-based feature stores:

```mermaid
flowchart TD
    subgraph "GraphBolt I/O System"
        DiskFeature["DiskBasedFeature\nOn-disk feature storage"]
        OnDiskNpy["OnDiskNpyArray\nNumPy file access"]
        IOUring["io_uring API\nEfficient Linux I/O"]
        AsyncOps["Async Operations\nParallel processing"]
    end
    
    DiskFeature --> OnDiskNpy
    OnDiskNpy --> IOUring
    OnDiskNpy --> AsyncOps
    
    subgraph "Performance Features"
        DirectIO["Direct I/O\nBypass kernel buffers"]
        ParallelReads["Parallel Reads\nMulti-threaded access"]
        AsyncReads["Asynchronous Reads\nNon-blocking operations"]
        PinnedMemory["Pinned Memory\nEfficient CPU-GPU transfers"]
    end
    
    IOUring --> DirectIO
    IOUring --> ParallelReads
    IOUring --> AsyncReads
    AsyncOps --> PinnedMemory
```

Sources: [graphbolt/src/cnumpy.h:1-229](), [graphbolt/src/cnumpy.cc:1-321](), [graphbolt/src/io_uring.h:1-43](), [graphbolt/src/io_uring.cc:1-83](), [graphbolt/include/graphbolt/async.h:1-346](), [tests/python/pytorch/graphbolt/impl/test_disk_based_feature_store.py:1-193]()

## Conclusion

The DGL build system provides a flexible framework for building and customizing the library for different environments and use cases. The CMake-based system, combined with helper scripts, simplifies the process of building from source with various options. The CI infrastructure ensures code quality through automated testing across multiple platforms and backends.

For more detailed information about specific components, refer to:
- [Building DGL from Source](#7.1) for detailed instructions on compiling DGL
- [Continuous Integration](#7.2) for details on the CI/CD pipeline

---

