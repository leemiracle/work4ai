<!-- source: DeepWiki mcp.deepwiki.com · repo BVLC/caffe · page 4 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [Makefile.config.example](Makefile.config.example)
- [cmake/ConfigGen.cmake](cmake/ConfigGen.cmake)
- [cmake/Dependencies.cmake](cmake/Dependencies.cmake)
- [cmake/Summary.cmake](cmake/Summary.cmake)
- [docs/installation.md](docs/installation.md)
- [src/caffe/CMakeLists.txt](src/caffe/CMakeLists.txt)
- [src/caffe/solvers/sgd_solver.cpp](src/caffe/solvers/sgd_solver.cpp)

</details>



This document explains the build system for Caffe, including the Makefile-based and CMake-based approaches. It covers how to configure, build, and customize Caffe for different environments and requirements. For information about installation prerequisites, see [Overview](#1).

## Overview

Caffe provides two build systems:

1. A Makefile-based system (primary/official)
2. A CMake-based system (community-supported)

The build system handles compilation of:
- The core Caffe library
- Command-line tools
- Python interface (PyCaffe)
- MATLAB interface (optional)
- Examples and tests

It also manages dependencies like BLAS, CUDA, cuDNN, and various IO libraries.

Sources:
[Makefile:1-710]()
[CMakeLists.txt:1-126]()

## Build System Architecture

```mermaid
flowchart TD
    subgraph "User Configuration"
        config["Makefile.config
        User Configuration"]
        cmake_options["CMake Options
        -DCPU_ONLY, -DUSE_CUDNN, etc."]
    end

    subgraph "Build Systems"
        make["Makefile
        Primary build system"]
        cmake["CMakeLists.txt
        Alternative build system"]
    end

    subgraph "Dependencies"
        cuda["CUDA/cuDNN
        GPU acceleration"]
        blas["BLAS
        Linear algebra"]
        io["IO Libraries
        OpenCV, LMDB, LevelDB"]
        other["Other
        glog, gflags, protobuf"]
    end

    subgraph "Build Targets"
        lib["libcaffe
        Core library"]
        tools["Tools
        caffe, convert_imageset, etc."]
        interfaces["Interfaces
        pycaffe, matcaffe"]
        tests["Tests
        Unit tests"]
        docs["Documentation
        Doxygen"]
    end

    config --> make
    cmake_options --> cmake
    make --> dependencies
    cmake --> dependencies
    dependencies --> lib
    lib --> tools
    lib --> interfaces
    lib --> tests
```

Sources:
[Makefile:4-8]()
[Makefile:458-465]()
[CMakeLists.txt:30-44]()

## Makefile-based Build

The primary build system uses GNU Make with a configuration file that users can customize.

### Configuration

The build starts by reading `Makefile.config` which contains user-defined settings:

```mermaid
flowchart LR
    user["User"] --> copy["Copy Makefile.config.example to Makefile.config"]
    copy --> edit["Edit Makefile.config
    - Enable/disable features
    - Set dependency paths
    - Configure options"]
    edit --> build["Run make"]
```

Key configuration options include:

| Option | Description | Default |
| ------ | ----------- | ------- |
| `CPU_ONLY` | Build without CUDA support | Disabled |
| `USE_CUDNN` | Enable cuDNN acceleration | Disabled |
| `USE_OPENCV` | Build with OpenCV support | Enabled |
| `USE_LEVELDB` | Build with LevelDB support | Enabled |
| `USE_LMDB` | Build with LMDB support | Enabled |
| `USE_HDF5` | Build with HDF5 support | Enabled |
| `BLAS` | BLAS library to use (atlas, mkl, open) | atlas |
| `CUDA_DIR` | CUDA installation path | /usr/local/cuda |
| `PYTHON_INCLUDE` | Python include directories | System-dependent |
| `PYTHON_LIB` | Python library directory | System-dependent |
| `WITH_PYTHON_LAYER` | Support for Python-defined layers | Disabled |

Sources:
[Makefile:4-8]()
[Makefile.config.example:4-120]()

### Build Process

The Makefile handles the entire build process:

```mermaid
flowchart TD
    config["Parse Makefile.config"] --> src["Find Source Files"]
    src --> deps["Set up Dependencies"]
    deps --> proto["Generate Protocol Buffers"]
    proto --> compile["Compile Source Files"]
    compile --> link["Link Libraries"]
    link --> targets["Build Targets"]

    subgraph "Build Targets"
        all["all: lib + tools + examples"]
        lib["lib: static and dynamic libraries"]
        tools["tools: command-line utilities"]
        test["test: testing binaries"]
        py["py: Python interface"]
        mat["mat: MATLAB interface"]
        dist["distribute: distribution package"]
    end
```

Sources:
[Makefile:27-42]()
[Makefile:47-70]()
[Makefile:110-137]()
[Makefile:458-465]()

### Build Outputs

The build generates the following main outputs:

1. `libcaffe.so` - Shared library 
2. `libcaffe.a` - Static library
3. Command-line tools in `build/tools/`
4. Python module at `python/caffe/`
5. MATLAB module at `matlab/+caffe/` (if enabled)

Sources:
[Makefile:32-41]()
[Makefile:582-588]()
[Makefile:516-520]()
[Makefile:526-539]()

### Key Build Targets

| Target | Description |
| ------ | ----------- |
| `make all` | Build library, tools, and examples |
| `make lib` | Build libcaffe.so and libcaffe.a only |
| `make test` | Build test binaries |
| `make tools` | Build command-line tools |
| `make examples` | Build examples |
| `make pycaffe` | Build Python interface |
| `make matcaffe` | Build MATLAB interface |
| `make distribute` | Create a distribution directory |
| `make runtest` | Run tests |
| `make clean` | Clean build artifacts |

Sources:
[Makefile:458-465]()
[Makefile:512-539]()
[Makefile:541-543]()
[Makefile:658-688]()

## CMake-based Build

The community-supported CMake build system provides an alternative, especially for platforms where CMake is preferred or for integration with other CMake-based projects.

### Configuration

CMake configuration is done through command-line options or CMake GUI:

```mermaid
flowchart TD
    mkdir["mkdir build"] --> cd["cd build"]
    cd --> cmake["cmake .. 
    with options like 
    -DCPU_ONLY=ON"]
    cmake --> make["make -j8"]
    make --> install["make install"]
```

Key CMake options:

| Option | Description | Default |
| ------ | ----------- | ------- |
| `CPU_ONLY` | Build without CUDA | OFF |
| `USE_CUDNN` | Enable cuDNN | ON (if CUDA enabled) |
| `USE_NCCL` | Enable NCCL library | OFF |
| `BUILD_SHARED_LIBS` | Build shared libraries | ON |
| `BUILD_python` | Build Python wrapper | ON |
| `BUILD_matlab` | Build MATLAB wrapper | OFF |
| `BUILD_docs` | Build documentation | ON |
| `USE_OPENCV` | Build with OpenCV | ON |
| `USE_LEVELDB` | Build with levelDB | ON |
| `USE_LMDB` | Build with LMDB | ON |
| `BLAS` | BLAS library to use | Atlas (on Linux) |

Sources:
[CMakeLists.txt:30-43]()
[docs/installation.md:125-135]()

### CMake Build Process

CMake uses a different approach to building Caffe:

```mermaid
flowchart TD
    options["Parse CMake Options"] --> deps["Find Dependencies"]
    deps --> targets["Configure Targets"]
    targets --> build["Build Library"]
    build --> interfaces["Build Interfaces"]
    build --> tests["Build Tests"]

    subgraph "Dependencies Handling"
        find["find_package() for dependencies"]
        ext["ExternalProject for some dependencies"]
        include["Set include directories"]
        link["Set link libraries"]
    end
```

Sources:
[CMakeLists.txt:49]()
[Dependencies.cmake:7-211]()
[src/caffe/CMakeLists.txt:1-50]()

### Dependency Management

CMake handles dependencies differently from Make:

1. Uses `find_package()` to locate system libraries
2. Sets include directories and link libraries using modern CMake
3. Provides better cross-platform support
4. Uses the `ExternalProject` module for some dependencies

Sources:
[Dependencies.cmake:8-10]()
[Dependencies.cmake:46-56]()
[Dependencies.cmake:104-113]()

## Platform-specific Considerations

The build system handles different platforms with specific adaptations:

```mermaid
flowchart TD
    platform["Detect Platform"] --> linux["Linux"]
    platform --> osx["macOS"]
    platform --> windows["Windows"]
    
    linux --> gcc["GCC Compiler
    - boost_thread
    - stdc++
    - soname settings"]
    
    osx --> clang["Clang Compiler
    - boost_thread-mt
    - libstdc++ for CUDA < 7.0
    - dylib naming"]
    
    windows --> msvc["MSVC Compiler
    - See Windows branch"]
```

### Linux-specific

- Uses g++ compiler by default
- Links to `boost_thread` and `stdc++`
- Sets soname for shared libraries

### macOS-specific

- Uses clang++ compiler
- Links to `boost_thread-mt`
- Uses `libstdc++` for CUDA < 7.0 on macOS >= 10.9
- Sets install_name for shared libraries

Sources:
[Makefile:251-306]()

## Continuous Integration

Caffe uses Travis CI for testing different build configurations:

```mermaid
flowchart TD
    travis[".travis.yml"] --> matrix["Build Matrix
    - Make vs. CMake
    - With/without CUDA
    - With/without cuDNN
    - With/without IO libraries"]
    
    matrix --> install["Install Dependencies"]
    install --> config["Configure Build"]
    config --> build["Build Caffe"]
    build --> test["Run Tests"]
```

The CI system tests multiple build configurations to ensure compatibility across different environments.

Sources:
[.travis.yml:8-28]()
[.travis.yml:36-49]()

## Common Issues and Troubleshooting

### Dependency Issues

- Missing dependencies: Ensure all prerequisites are installed
- Incorrect paths: Check paths in `Makefile.config`
- BLAS conflicts: Ensure only one BLAS library is configured

### Build Performance

- Use parallel builds: `make -j8` (adjust number to your CPU cores)
- Incremental builds: Avoid `make clean` unless necessary
- Consider separating debug/release builds

### Platform Specifics

- macOS: Watch for framework path issues with Accelerate/vecLib
- Linux: Ensure compatible compiler versions with CUDA
- CMake: May require newer CMake versions for some features

Sources:
[Makefile:251-306]()
[Makefile:323-329]()

## Extending the Build System

For advanced users who need to extend the build system:

1. **Adding new source files**: They will be automatically included if placed in existing directories
2. **Adding new dependencies**: Update Makefile.config.example and Dependencies.cmake
3. **Adding new target**: Define new targets in Makefile or CMakeLists.txt

Sources:
[Makefile:47-70]()
[Dependencies.cmake:7-211]()

## Summary

Caffe's build system provides flexibility for different environments and requirements, with two main approaches:

1. **Makefile-based**: The primary official build system
   - Simple configuration via Makefile.config
   - Comprehensive targets for different needs
   - Well-tested on various platforms

2. **CMake-based**: Community-supported alternative
   - Better cross-platform support
   - Modern dependency management
   - Easier integration with other CMake projects

Choose the approach that best fits your environment and requirements. For most users, the Makefile-based build with appropriate configuration in Makefile.config will be the simplest approach.

---

