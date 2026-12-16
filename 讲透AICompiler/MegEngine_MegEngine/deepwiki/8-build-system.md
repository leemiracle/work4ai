<!-- source: DeepWiki mcp.deepwiki.com · repo MegEngine/MegEngine · page 8 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE](LICENSE)
- [cmake/cpp_redis.cmake](cmake/cpp_redis.cmake)
- [cmake/gflags.cmake](cmake/gflags.cmake)
- [dnn/src/CMakeLists.txt](dnn/src/CMakeLists.txt)
- [dnn/test/CMakeLists.txt](dnn/test/CMakeLists.txt)
- [imperative/CMakeLists.txt](imperative/CMakeLists.txt)
- [imperative/python/megengine/tools/mge](imperative/python/megengine/tools/mge)
- [imperative/python/requires-test.txt](imperative/python/requires-test.txt)
- [imperative/python/setup.py](imperative/python/setup.py)
- [imperative/python/test/run.sh](imperative/python/test/run.sh)
- [imperative/python/test/unit/utils/test_utils.py](imperative/python/test/unit/utils/test_utils.py)
- [imperative/src/impl/utils/base64.cpp](imperative/src/impl/utils/base64.cpp)
- [imperative/src/include/megbrain/imperative/utils/base64.h](imperative/src/include/megbrain/imperative/utils/base64.h)
- [imperative/test/CMakeLists.txt](imperative/test/CMakeLists.txt)
- [lite/CMakeLists.txt](lite/CMakeLists.txt)
- [lite/example/c_example/CMakeLists.txt](lite/example/c_example/CMakeLists.txt)
- [lite/example/cpp_example/CMakeLists.txt](lite/example/cpp_example/CMakeLists.txt)
- [lite/load_and_run/CMakeLists.txt](lite/load_and_run/CMakeLists.txt)
- [lite/test/CMakeLists.txt](lite/test/CMakeLists.txt)
- [scripts/cmake-build/BUILD_README.md](scripts/cmake-build/BUILD_README.md)
- [scripts/whl/BUILD_PYTHON_WHL_README.md](scripts/whl/BUILD_PYTHON_WHL_README.md)
- [scripts/whl/macos/macos_build_whl.sh](scripts/whl/macos/macos_build_whl.sh)
- [scripts/whl/macos/macos_whl_env_prepare.sh](scripts/whl/macos/macos_whl_env_prepare.sh)
- [scripts/whl/manylinux2014/Dockerfile](scripts/whl/manylinux2014/Dockerfile)
- [scripts/whl/manylinux2014/Dockerfile_aarch64](scripts/whl/manylinux2014/Dockerfile_aarch64)
- [scripts/whl/manylinux2014/Dockerfile_aarch64_ubuntu2004](scripts/whl/manylinux2014/Dockerfile_aarch64_ubuntu2004)
- [scripts/whl/manylinux2014/build_image.sh](scripts/whl/manylinux2014/build_image.sh)
- [scripts/whl/manylinux2014/build_wheel_common.sh](scripts/whl/manylinux2014/build_wheel_common.sh)
- [scripts/whl/manylinux2014/do_build_common.sh](scripts/whl/manylinux2014/do_build_common.sh)
- [scripts/whl/manylinux2014/init_image.sh](scripts/whl/manylinux2014/init_image.sh)
- [scripts/whl/manylinux2014/init_ubuntu2004.sh](scripts/whl/manylinux2014/init_ubuntu2004.sh)
- [scripts/whl/utils/utils.sh](scripts/whl/utils/utils.sh)
- [scripts/whl/windows/windows_build_whl.sh](scripts/whl/windows/windows_build_whl.sh)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/megbrain_build_config.h.in](src/megbrain_build_config.h.in)
- [src/opr/impl/dnn/batch_norm.cpp](src/opr/impl/dnn/batch_norm.cpp)
- [src/opr/include/megbrain/opr/dnn/batch_norm.h](src/opr/include/megbrain/opr/dnn/batch_norm.h)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



This document describes the build system used by MegEngine, which is responsible for compiling the framework's source code and generating libraries and Python packages. The build system is primarily based on CMake with additional scripts for packaging and platform-specific configurations. This page covers the overall architecture, key components, and typical build workflows.

For information about specific pre-built packages, see [Python Wheel Building](#8.2). For a guide on setting up a development environment for building the framework, see [Build Configuration](#8.1).

## Build System Architecture

The MegEngine build system consists of several interconnected components that handle different aspects of the build process.

```mermaid
graph TD
    subgraph "Build Tools"
        CMake["CMake (Core build system)"]
        Ninja["Ninja (Build executor)"]
        Scripts["Shell scripts"]
    end

    subgraph "Build Configuration"
        CMakeRoot["CMakeLists.txt\n(Root configuration)"]
        CMakeModules["cmake/\n(Modules)"]
        ModuleConfig["Component-specific\nCMakeLists.txt"]
    end

    subgraph "Build Targets"
        LibTargets["Library targets\n(megengine_shared, lite_shared)"]
        PythonTargets["Python targets\n(_imperative_rt, wheel packages)"]
        TestTargets["Test targets\n(megbrain_test, megdnn_test)"]
    end

    CMake --> CMakeRoot
    CMakeRoot --> CMakeModules
    CMakeRoot --> ModuleConfig
    ModuleConfig --> LibTargets
    ModuleConfig --> PythonTargets
    ModuleConfig --> TestTargets
    CMake --> Ninja
    Ninja --> LibTargets
    Ninja --> PythonTargets
    Ninja --> TestTargets
    Scripts --> CMake
```

Sources: [CMakeLists.txt:1-901](), [src/CMakeLists.txt:1-307](), [dnn/src/CMakeLists.txt:1-323](), [imperative/CMakeLists.txt:1-148]()

The build system is organized hierarchically:

1. **Root CMakeLists.txt**: Defines global build options, detects architecture, configures compiler flags, and includes other CMake modules
2. **Component-specific CMakeLists.txt**: Located in subdirectories like `src/`, `dnn/src/`, and `imperative/`, these files define how to build specific components
3. **CMake modules**: Located in the `cmake/` directory, these files handle specific aspects like finding dependencies or configuring third-party libraries
4. **Build scripts**: Shell scripts in `scripts/cmake-build/` and `scripts/whl/` that simplify the build process for different use cases

## Build Configuration Options

MegEngine's build system provides numerous configuration options to customize the build. Here are the most important ones:

| Option | Description | Default |
|--------|-------------|---------|
| `MGE_WITH_CUDA` | Enable CUDA support | ON |
| `MGE_WITH_CUDNN_SHARED` | Use shared CUDNN instead of static | ON |
| `MGE_WITH_LITE` | Build with lite inference library | ON |
| `MGE_WITH_TRT` | Build with TensorRT support | ON |
| `MGE_WITH_DISTRIBUTED` | Build with distributed training support | ON |
| `MGE_BUILD_IMPERATIVE_RT` | Build Python module | ON |
| `MGE_INFERENCE_ONLY` | Build for inference only (no training) | OFF |
| `MGE_ENABLE_RTTI` | Build with runtime type information | ON |
| `MGE_ENABLE_EXCEPTIONS` | Build with exception support | ON |
| `MGE_ENABLE_LOGGING` | Build with logging support | ON |
| `MGE_WITH_TEST` | Enable tests | OFF |
| `BUILD_SHARED_LIBS` | Build shared libraries instead of static | ON |
| `MGE_ARCH` | Target architecture | AUTO |

These options can be set via command line arguments to CMake or through helper build scripts.

Sources: [CMakeLists.txt:63-101](), [src/megbrain_build_config.h.in:1-267]()

## Build Process Flow

The build process typically follows these steps:

```mermaid
flowchart TD
    subgraph "Configuration Phase"
        UserInput["User invokes build script\n(e.g., host_build.sh)"]
        CMakeConfig["CMake configuration\n(CMakeCache.txt generation)"]
        ThirdPartyPrep["Third-party dependency preparation"]
    end
    
    subgraph "Build Phase"
        Compilation["Source compilation\n(object files)"]
        Linking["Library linking\n(shared/static libraries)"]
        ModuleBuilding["Python module building"]
    end
    
    subgraph "Packaging Phase"
        PostBuild["Post-build operations\n(strip, copy)"]
        WheelBuilding["Python wheel building\n(if requested)"]
        Installation["Installation\n(if requested)"]
    end
    
    UserInput --> ThirdPartyPrep
    ThirdPartyPrep --> CMakeConfig
    CMakeConfig --> Compilation
    Compilation --> Linking
    Linking --> ModuleBuilding
    ModuleBuilding --> PostBuild
    PostBuild --> WheelBuilding
    PostBuild --> Installation
```

Sources: [scripts/cmake-build/BUILD_README.md:19-173](), [scripts/whl/BUILD_PYTHON_WHL_README.md:36-103]()

## Key Components

The build system generates several key components:

1. **Core Libraries**:
   - `megbrain`: Core functionality (object library)
   - `megdnn`: Deep neural network operators (object library)
   - `megengine_shared`: Main shared library combining core components

2. **Python Bindings**:
   - `_imperative_rt`: Python extension module

3. **Lite Libraries**:
   - `lite_static`: Static library for inference
   - `lite_shared`: Shared library for inference
   - `lite_shared_whl`: Version for Python wheel packaging

4. **Test Executables**:
   - `megbrain_test`: Tests for core functionality
   - `megdnn_test`: Tests for neural network operators
   - `imperative_test`: Tests for Python bindings

Sources: [src/CMakeLists.txt:109-307](), [dnn/src/CMakeLists.txt:47-323](), [imperative/CMakeLists.txt:35-148](), [lite/CMakeLists.txt:46-371]()

## Python Wheel Building

MegEngine provides specialized scripts for building Python wheels for various platforms:

```mermaid
flowchart TD
    subgraph "Platform Selection"
        BuildWheelScript["Scripts/whl/*_build_whl.sh"]
        Linux["Linux\n(manylinux2014)"]
        Windows["Windows"]
        MacOS["macOS"]
    end
    
    subgraph "SDK Configuration"
        CUDA["CUDA configuration\n(cu101, cu111, cu118)"]
        CPUOnly["CPU-only"]
        AccelLibs["Other accelerator libs\n(Cambricon, Atlas)"]
    end
    
    subgraph "Multi-Python Support"
        PythonVersions["Python versions\n(3.6-3.10)"]
        CMakeSetup["Configure CMake for\ncurrent Python version"]
        BuildLibs["Build libraries and module"]
        Packaging["Package as wheel"]
    end
    
    BuildWheelScript --> Linux
    BuildWheelScript --> Windows
    BuildWheelScript --> MacOS
    
    Linux --> CUDA
    Linux --> CPUOnly
    Linux --> AccelLibs
    Windows --> CUDA
    Windows --> CPUOnly
    MacOS --> CPUOnly
    
    CUDA --> PythonVersions
    CPUOnly --> PythonVersions
    AccelLibs --> PythonVersions
    
    PythonVersions --> CMakeSetup
    CMakeSetup --> BuildLibs
    BuildLibs --> Packaging
```

The wheel building process involves:

1. Setting up the build environment (Docker for Linux)
2. Configuring the SDK version (CPU-only or specific CUDA version)
3. Building for multiple Python versions sequentially
4. For each Python version:
   - Configuring CMake with the correct Python paths
   - Running the build
   - Copying required dependencies
   - Creating the wheel package

Sources: [scripts/whl/manylinux2014/build_wheel_common.sh:1-503](), [scripts/whl/windows/windows_build_whl.sh:1-590](), [scripts/whl/macos/macos_build_whl.sh:1-266](), [imperative/python/setup.py:1-154]()

## Platform-Specific Considerations

### Linux

- Uses Docker with manylinux2014 for compatible wheel packages
- Supports multiple CUDA versions and CPU-only builds
- Special handling for different Python versions

### Windows

- Requires MSVC with Clang/LLVM toolchain
- Special handling for Windows XP compatibility
- Library path configurations for CUDA and other dependencies

### macOS

- CPU-only builds
- Special handling for universal2 (arm64/x86_64) builds
- Configuration for minimum deployment target

### Cross-compilation

- Support for ARM Android, ARM Linux, RISCV Linux
- iOS support on macOS hosts
- Toolchain file selection

Sources: [CMakeLists.txt:107-245](), [CMakeLists.txt:290-339](), [scripts/cmake-build/BUILD_README.md:92-125]()

## Helper Build Scripts

MegEngine provides several helper scripts to simplify the build process:

1. **host_build.sh**: Builds MegEngine for the host platform
2. **cross_build_android_arm_inference.sh**: Cross-compiles for Android ARM
3. **cross_build_linux_arm_inference.sh**: Cross-compiles for Linux ARM
4. **cross_build_linux_riscv_inference.sh**: Cross-compiles for RISC-V
5. **cross_build_ios_arm_inference.sh**: Cross-compiles for iOS
6. **build_wheel_common.sh**: Builds Python wheels for various platforms

These scripts accept arguments to customize the build configuration.

Sources: [scripts/cmake-build/BUILD_README.md:129-172](), [scripts/whl/BUILD_PYTHON_WHL_README.md:38-103]()

## Typical Build Workflows

### Development Build

For development and debugging:

```bash
# CPU-only build with debug symbols
./scripts/cmake-build/host_build.sh -d

# CUDA-enabled build with debug symbols
./scripts/cmake-build/host_build.sh -c -d

# Build with Python support
./scripts/cmake-build/host_build.sh -t
```

### Release Build

For optimized release builds:

```bash
# CPU-only release build
./scripts/cmake-build/host_build.sh

# CUDA-enabled release build
./scripts/cmake-build/host_build.sh -c

# Inference-only optimized build
EXTRA_CMAKE_ARGS="-DMGE_INFERENCE_ONLY=ON" ./scripts/cmake-build/host_build.sh
```

### Python Wheel Build

For building distributable Python packages:

```bash
# CPU-only wheel
./scripts/whl/manylinux2014/build_wheel_common.sh -sdk cpu

# CUDA 11.8 wheel
./scripts/whl/manylinux2014/build_wheel_common.sh -sdk cu118

# Build for specific Python versions
ALL_PYTHON="38 39" ./scripts/whl/manylinux2014/build_wheel_common.sh -sdk cpu
```

Sources: [scripts/whl/BUILD_PYTHON_WHL_README.md:42-103](), [scripts/cmake-build/BUILD_README.md:131-172]()

## Internal Build System Structure

The overall structure of MegEngine's build components:

```mermaid
graph TD
    subgraph "Core Components"
        Megbrain["megbrain (Core library)"]
        Megdnn["megdnn (Neural network operators)"]
        Megengine["megengine (Main library)"]
        ImperativeRT["_imperative_rt (Python module)"]
    end
    
    subgraph "Lite Components"
        LiteStatic["lite_static (Static library)"]
        LiteShared["lite_shared (Shared library)"]
        LiteWhl["lite_shared_whl (For wheel)"]
    end
    
    subgraph "Executables"
        LoadAndRun["load_and_run (Inference tool)"]
        Tests["Test executables"]
    end
    
    subgraph "Packages"
        PythonWhl["Python wheel package"]
    end
    
    Megbrain --> Megengine
    Megdnn --> Megengine
    Megengine --> ImperativeRT
    Megengine --> LiteStatic
    
    LiteStatic --> LiteShared
    LiteStatic --> LiteWhl
    
    Megengine --> LoadAndRun
    LiteStatic --> LoadAndRun
    
    Megbrain --> Tests
    Megdnn --> Tests
    
    ImperativeRT --> PythonWhl
    LiteWhl --> PythonWhl
```

Sources: [src/CMakeLists.txt:109-307](), [dnn/src/CMakeLists.txt:9-323](), [imperative/CMakeLists.txt:35-148](), [lite/CMakeLists.txt:46-371]()

This diagram illustrates how different components are combined to create the final libraries, executables, and packages.

## Conclusion

MegEngine's build system provides a flexible, cross-platform framework for building the library with various configurations and options. It accommodates different use cases, from development and debugging to creating optimized releases and distributable packages. The CMake-based system, supplemented by helper scripts, simplifies the complex process of building for different platforms and with different feature sets.

---

