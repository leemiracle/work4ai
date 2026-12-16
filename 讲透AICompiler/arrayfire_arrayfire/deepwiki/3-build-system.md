<!-- source: DeepWiki mcp.deepwiki.com · repo arrayfire/arrayfire · page 3 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CMakeModules/AFInstallDirs.cmake](CMakeModules/AFInstallDirs.cmake)
- [CMakeModules/ArrayFireConfig.cmake.in](CMakeModules/ArrayFireConfig.cmake.in)
- [CMakeModules/CPackConfig.cmake](CMakeModules/CPackConfig.cmake)
- [CMakeModules/FindCBLAS.cmake](CMakeModules/FindCBLAS.cmake)
- [CMakeModules/FindFFTW.cmake](CMakeModules/FindFFTW.cmake)
- [CMakeModules/FindFreeImage.cmake](CMakeModules/FindFreeImage.cmake)
- [CMakeModules/FindLAPACKE.cmake](CMakeModules/FindLAPACKE.cmake)
- [CMakeModules/MinBuildTime.cmake](CMakeModules/MinBuildTime.cmake)
- [CMakeModules/platform.cmake](CMakeModules/platform.cmake)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [src/api/c/CMakeLists.txt](src/api/c/CMakeLists.txt)
- [src/api/cpp/CMakeLists.txt](src/api/cpp/CMakeLists.txt)
- [src/api/cpp/meanvar.cpp](src/api/cpp/meanvar.cpp)
- [src/api/unified/CMakeLists.txt](src/api/unified/CMakeLists.txt)
- [src/backend/common/CMakeLists.txt](src/backend/common/CMakeLists.txt)
- [src/backend/cpu/CMakeLists.txt](src/backend/cpu/CMakeLists.txt)
- [src/backend/cpu/kernel/sort_by_key/CMakeLists.txt](src/backend/cpu/kernel/sort_by_key/CMakeLists.txt)
- [src/backend/cuda/CMakeLists.txt](src/backend/cuda/CMakeLists.txt)
- [src/backend/opencl/CMakeLists.txt](src/backend/opencl/CMakeLists.txt)
- [src/backend/opencl/kernel/scan_by_key/CMakeLists.txt](src/backend/opencl/kernel/scan_by_key/CMakeLists.txt)
- [src/backend/opencl/kernel/sort_by_key/CMakeLists.txt](src/backend/opencl/kernel/sort_by_key/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



This page documents the build system for ArrayFire, including its architecture, configuration options, and how different components are built and integrated. ArrayFire uses CMake as its build system to configure, build, and install the library across multiple platforms and backends.

## Overview

The ArrayFire build system is responsible for:

- Configuring builds based on user options and detected dependencies
- Managing multiple backend libraries (CPU, CUDA, OpenCL, oneAPI)
- Handling platform-specific requirements
- Installing libraries, headers, and examples
- Creating packages for distribution

## Build System Architecture

The ArrayFire build system follows a hierarchical structure with the root `CMakeLists.txt` file controlling the overall build process and including subdirectory CMakeLists.txt files based on enabled options.

```mermaid
graph TD
    Root["CMakeLists.txt"] --> Common["src/backend/common/CMakeLists.txt"]
    Root --> CAPI["src/api/c/CMakeLists.txt"]
    Root --> CppAPI["src/api/cpp/CMakeLists.txt"]
    Root --> |"AF_BUILD_CPU"| CPU["src/backend/cpu/CMakeLists.txt"]
    Root --> |"AF_BUILD_CUDA"| CUDA["src/backend/cuda/CMakeLists.txt"]
    Root --> |"AF_BUILD_OPENCL"| OpenCL["src/backend/opencl/CMakeLists.txt"]
    Root --> |"AF_BUILD_ONEAPI"| OneAPI["src/backend/oneapi/CMakeLists.txt"]
    Root --> |"AF_BUILD_UNIFIED"| Unified["src/api/unified/CMakeLists.txt"]
    Root --> |"AF_BUILD_EXAMPLES"| Examples["examples/CMakeLists.txt"]
    Root --> |"BUILD_TESTING"| Tests["test/CMakeLists.txt"]
    Root --> |"AF_BUILD_DOCS"| Docs["docs/CMakeLists.txt"]
    
    class Root,CPU,CUDA,OpenCL,OneAPI,Unified emphasis
```

Sources: [CMakeLists.txt:386-410]()

The build system creates several interface targets that are shared between backends:

- `afcommon_interface`: Common backend code
- `c_api_interface`: C API interface
- `cpp_api_interface`: C++ API interface

Each backend (CPU, CUDA, OpenCL, oneAPI) creates its own library target (`afcpu`, `afcuda`, `afopencl`, `afoneapi`) that depends on these interface targets. The unified API (`af`) creates a library that can dynamically load and use any of the backend libraries at runtime.

## Build Configuration Options

The ArrayFire build system provides numerous options for configuring the build. The following table shows the most important options:

| Option | Default | Description |
|--------|---------|-------------|
| `AF_BUILD_CPU` | ON | Build CPU backend |
| `AF_BUILD_CUDA` | Auto | Build CUDA backend if CUDA is found |
| `AF_BUILD_OPENCL` | Auto | Build OpenCL backend if OpenCL is found |
| `AF_BUILD_ONEAPI` | OFF | Build oneAPI backend |
| `AF_BUILD_UNIFIED` | ON | Build unified backend |
| `AF_BUILD_EXAMPLES` | ON | Build examples |
| `AF_BUILD_DOCS` | Auto | Build documentation if Doxygen is found |
| `AF_COMPUTE_LIBRARY` | Auto | Compute library to use (Intel-MKL or FFTW/LAPACK/BLAS) |
| `AF_WITH_NONFREE` | OFF | Build ArrayFire nonfree algorithms |
| `AF_WITH_IMAGEIO` | Auto | Build with image I/O support (requires FreeImage) |
| `AF_WITH_LOGGING` | ON | Build with logging support |
| `AF_WITH_STATIC_MKL` | OFF | Link against static MKL libraries |
| `AF_WITH_STATIC_CUDA_NUMERIC_LIBS` | OFF | Link with static CUDA numeric libraries |
| `AF_WITH_FAST_MATH` | OFF | Use lower precision but high-performance math optimizations |

Sources: [CMakeLists.txt:92-113]()

## Library Targets and their Dependencies

ArrayFire builds several library targets with different dependencies based on the enabled backends.

```mermaid
graph TD
    subgraph "Interface Libraries"
        afcommon["afcommon_interface"]
        c_api["c_api_interface"]
        cpp_api["cpp_api_interface"]
    end
    
    subgraph "Backend Libraries"
        afcpu["afcpu"]
        afcuda["afcuda"]
        afopencl["afopencl"]
        afoneapi["afoneapi"]
    end
    
    subgraph "Unified Library"
        af["af (unified)"]
    end
    
    c_api --> afcommon
    cpp_api --> c_api
    
    afcpu --> c_api
    afcpu --> cpp_api
    afcpu --> afcommon
    
    afcuda --> c_api
    afcuda --> cpp_api
    afcuda --> afcommon
    
    afopencl --> c_api
    afopencl --> cpp_api
    afopencl --> afcommon
    
    afoneapi --> c_api
    afoneapi --> cpp_api
    afoneapi --> afcommon
    
    af --> c_api
    af --> cpp_api
    af --> afcommon
    
    class afcpu,afcuda,afopencl,afoneapi,af emphasis
```

Sources: [src/backend/common/CMakeLists.txt:8-135](), [src/api/c/CMakeLists.txt:8-211](), [src/api/cpp/CMakeLists.txt:2-98](), [src/api/unified/CMakeLists.txt:13-96]()

Each backend library has its own set of external dependencies:

1. **CPU Backend (`afcpu`)**:
   - CBLAS, LAPACKE for linear algebra
   - FFTW for Fourier transforms (or MKL)
   - Threads library

2. **CUDA Backend (`afcuda`)**:
   - CUDA toolkit libraries (cublas, cufft, cusolver)
   - NVRTC for runtime compilation
   - cuDNN (optional)

3. **OpenCL Backend (`afopencl`)**:
   - OpenCL library
   - clFFT for Fourier transforms
   - CLBlast for linear algebra

4. **oneAPI Backend (`afoneapi`)**:
   - Intel oneAPI libraries
   - MKL for linear algebra and Fourier transforms

5. **Unified Backend (`af`)**:
   - Dynamic loading library (dl on Unix, Windows API on Windows)
   - Symbol manager for backend loading

Sources: [src/backend/cpu/CMakeLists.txt:306-341](), [src/backend/cuda/CMakeLists.txt:575-608](), [src/backend/opencl/CMakeLists.txt:528-540](), [src/api/unified/CMakeLists.txt:89-96]()

## Backend Build Process

Let's examine how the CUDA backend is built as an example of a backend-specific build process.

```mermaid
flowchart TD
    subgraph "CUDA Backend Build"
        direction TB
        config["Configure CUDA Options"]
        detect["Detect CUDA Architecture"]
        sources["Collect Source Files"]
        kernels["Process Kernel Templates"]
        link["Link with CUDA Libraries"]
        install["Configure Installation"]
    end
    
    config --> detect
    detect --> sources
    sources --> kernels
    kernels --> link
    link --> install
    
    subgraph "CUDA Libraries"
        cublas["cuBLAS"]
        cufft["cuFFT"]
        cusolver["cuSOLVER"]
        nvrtc["NVRTC"]
    end
    
    link --> cublas
    link --> cufft
    link --> cusolver
    link --> nvrtc
```

Sources: [src/backend/cuda/CMakeLists.txt:245-564](), [src/backend/cuda/CMakeLists.txt:575-608]()

The CUDA backend build process:

1. Configures CUDA-specific options like compute architecture
2. Processes CUDA kernel templates
3. Compiles source files with CUDA compiler
4. Links with CUDA libraries
5. Sets up installation paths

Similar processes occur for the other backends, with backend-specific dependencies and compilation flags.

## Dependency Resolution

ArrayFire uses CMake's `find_package` mechanism as well as custom Find modules to locate dependencies. For some dependencies, it can also download and build them during the configuration phase.

```mermaid
flowchart TD
    start["CMake Configuration"] --> find_ext["Find External Packages"]
    find_ext --> check_deps["Check Dependencies"]
    check_deps --> |"External Found"| use_ext["Use External Package"]
    check_deps --> |"External Not Found"| download["Download & Build Dependency"]
    download --> use_built["Use Built Package"]
    
    subgraph "Find Modules"
        find_mkl["FindMKL.cmake"]
        find_cblas["FindCBLAS.cmake"]
        find_lapacke["FindLAPACKE.cmake"]
        find_fftw["FindFFTW.cmake"]
        find_image["FindFreeImage.cmake"]
    end
    
    find_ext --> find_mkl
    find_ext --> find_cblas
    find_ext --> find_lapacke
    find_ext --> find_fftw
    find_ext --> find_image
```

Sources: [CMakeLists.txt:67-84](), [CMakeModules/FindCBLAS.cmake](), [CMakeModules/FindLAPACKE.cmake](), [CMakeModules/FindFFTW.cmake](), [CMakeModules/FindFreeImage.cmake]()

Key dependence resolution mechanisms:

1. **Standard Dependencies**: Found using CMake's `find_package`
2. **Custom Find Modules**: For libraries that don't provide CMake config files
3. **Downloaded Dependencies**: ArrayFire can download and build some dependencies using `af_dep_check_and_populate`

For example, the CBLAS dependency is found using a custom FindCBLAS.cmake module, which checks for different CBLAS implementations (MKL, OpenBLAS, Apple Accelerate framework).

## Unified Backend and Dynamic Loading

The unified backend (`af`) provides a consistent API regardless of the underlying hardware. It works by dynamically loading the appropriate backend library at runtime.

```mermaid
flowchart TD
    app["User Application"] --> af["af (Unified API)"]
    af --> sym_mgr["Symbol Manager"]
    
    sym_mgr --> |"Load"| backend_cpu["afcpu Library"]
    sym_mgr --> |"Load"| backend_cuda["afcuda Library"]
    sym_mgr --> |"Load"| backend_opencl["afopencl Library"]
    sym_mgr --> |"Load"| backend_oneapi["afoneapi Library"]
    
    subgraph "Backend Selection"
        user_select["User Selection"]
        available["Available Devices"]
        env_var["Environment Variables"]
    end
    
    user_select --> af
    available --> af
    env_var --> af
```

Sources: [src/api/unified/CMakeLists.txt:13-44](), [src/api/unified/symbol_manager.hpp]()

The unified backend:

1. Implements the ArrayFire API
2. Contains a symbol manager that dynamically loads backend libraries
3. Dispatches function calls to the selected backend
4. Provides mechanisms for switching between backends at runtime

The symbol manager is responsible for loading the backend libraries and resolving function symbols.

## Installation and Packaging

ArrayFire's build system configures installation paths and targets for installing libraries, headers, and examples.

```mermaid
flowchart TD
    install["CMake Install"] --> lib["Libraries"]
    install --> headers["Headers"]
    install --> examples["Examples"]
    install --> cmake["CMake Config"]
    
    subgraph "Installation Paths"
        bin["${AF_INSTALL_BIN_DIR}"]
        lib_dir["${AF_INSTALL_LIB_DIR}"]
        inc_dir["${AF_INSTALL_INC_DIR}"]
        example_dir["${AF_INSTALL_EXAMPLE_DIR}"]
        cmake_dir["${AF_INSTALL_CMAKE_DIR}"]
    end
    
    lib --> lib_dir
    headers --> inc_dir
    examples --> example_dir
    cmake --> cmake_dir
    
    subgraph "Packaging"
        cpack["CPack Configuration"]
        package["Create Package"]
    end
    
    install --> cpack
    cpack --> package
```

Sources: [CMakeLists.txt:467-498](), [CMakeModules/AFInstallDirs.cmake](), [CMakeModules/CPackConfig.cmake]()

The installation process:

1. Installs libraries to the configured library directory
2. Installs headers to the include directory
3. Installs examples and documentation
4. Generates and installs CMake config files for finding ArrayFire in other projects

The packaging system uses CPack to create distributable packages (DEB, RPM, NSIS installer, etc.).

## Testing

ArrayFire includes a testing framework based on Google Test. Tests can be built and run using the standard CTest commands.

```mermaid
flowchart TD
    test["make_test Function"] --> |"For Each Backend"| create["Create Test Target"]
    create --> compile["Compile Test"]
    compile --> register["Register with CTest"]
    
    subgraph "Test Execution"
        ctest["CTest Runner"]
        gtest["Google Test Framework"]
    end
    
    register --> ctest
    ctest --> gtest
```

Sources: [test/CMakeLists.txt:192-280]()

The testing system:

1. Uses the `make_test` function to create test targets for each enabled backend
2. Compiles tests with appropriate flags and libraries
3. Registers tests with CTest
4. Provides options for running tests with different backends

## Platform-Specific Considerations

The build system includes several platform-specific configurations:

1. **Windows**:
   - Uses MSVC compiler flags
   - Handles Windows-specific library names and paths
   - Creates NSIS installers for distribution

2. **macOS**:
   - Supports framework builds
   - Configures appropriate library paths
   - Handles Apple Accelerate framework

3. **Linux**:
   - Sets appropriate compiler flags
   - Creates DEB/RPM packages for distribution
   - Configures library paths for standard Linux directories

Sources: [CMakeLists.txt:437-441](), [CMakeModules/platform.cmake]()

## Summary

ArrayFire's build system is a comprehensive CMake-based system that supports multiple backends, platforms, and configuration options. It handles dependency resolution, compiles backend-specific code, creates a unified API, and configures installation and packaging.

Key features:
- Support for multiple backends (CPU, CUDA, OpenCL, oneAPI)
- Unified API for consistent programming experience
- Flexible configuration options
- Robust dependency management
- Cross-platform support
- Comprehensive testing framework

For more details on using the ArrayFire libraries in your own projects, see the CMake configuration examples in the ArrayFire documentation.

---

