<!-- source: DeepWiki mcp.deepwiki.com · repo lightgbm-org/LightGBM · page 5 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [R-package/DESCRIPTION](R-package/DESCRIPTION)
- [R-package/README.md](R-package/README.md)
- [R-package/src/install.libs.R](R-package/src/install.libs.R)
- [build-cran-package.sh](build-cran-package.sh)
- [build-python.sh](build-python.sh)
- [build_r.R](build_r.R)
- [docs/Installation-Guide.rst](docs/Installation-Guide.rst)
- [python-package/README.rst](python-package/README.rst)

</details>



## Purpose and Scope

This document describes LightGBM's multi-layered build system, which orchestrates cross-platform compilation of the C++ core library and language-specific package creation. The build system uses CMake as the primary build orchestrator for the C++ core, with language-specific wrapper scripts for Python and R packages.

For information about the continuous integration and testing infrastructure that uses this build system, see [CI/CD Pipeline](#6).

For details on CMake configuration options and compiler selection, see [CMake Configuration](#5.1).

For Python package-specific build workflows, see [Python Package Build Process](#5.2).

For R package-specific build workflows, see [R Package Build Process](#5.3).

## Architecture Overview

LightGBM's build system consists of three layers:

1. **C++ Core Build**: CMake-based compilation of `lib_lightgbm` shared library
2. **Language Package Builders**: Shell scripts that prepare source distributions and invoke CMake
3. **Platform Toolchains**: Compiler-specific configurations (Visual Studio, GCC, Clang, MinGW)

```mermaid
graph TB
    subgraph "Build Entry Points"
        BuildPy["build-python.sh<br/>Python Package Builder"]
        BuildR["build_r.R<br/>R Package Builder"]
        BuildCRAN["build-cran-package.sh<br/>CRAN Package Builder"]
        DirectCMake["Direct CMake<br/>CLI/Library Build"]
    end
    
    subgraph "Build Configuration"
        CMakeLists["CMakeLists.txt<br/>Main Build Configuration<br/>Lines 1-866"]
        PyProject["pyproject.toml<br/>Python Metadata<br/>scikit-build-core"]
        RDesc["R-package/DESCRIPTION<br/>R Package Metadata"]
        InstallLibs["R-package/src/install.libs.R<br/>R CMake Integration"]
    end
    
    subgraph "Platform Detection"
        Windows["Windows Detection<br/>VS Build Tools / MinGW / MSYS2"]
        Linux["Linux Detection<br/>gcc / Clang"]
        macOS["macOS Detection<br/>Apple Clang / gcc / Homebrew"]
    end
    
    subgraph "CMake Build Options"
        UseGPU["USE_GPU<br/>OpenCL-based"]
        UseCUDA["USE_CUDA<br/>NVIDIA GPUs"]
        UseROCm["USE_ROCM<br/>AMD GPUs"]
        UseMPI["USE_MPI<br/>Distributed Training"]
        UseOpenMP["USE_OPENMP<br/>Threading (default ON)"]
        UseDebug["USE_DEBUG<br/>Debug Mode"]
        UseSanitizer["USE_SANITIZER<br/>Memory Safety"]
    end
    
    subgraph "Compilation Output"
        LibLightGBM["lib_lightgbm.{so,dll,dylib}<br/>Shared Library"]
        LightGBMCLI["lightgbm{.exe}<br/>CLI Executable"]
        PythonWheel["lightgbm-*.whl<br/>Python Wheel"]
        RTarball["lightgbm_*.tar.gz<br/>R Source Package"]
    end
    
    subgraph "External Dependencies"
        Eigen["Eigen<br/>Linear Algebra<br/>external_libs/eigen"]
        FMT["fmt<br/>String Formatting<br/>external_libs/fmt"]
        FastDouble["fast_double_parser<br/>Number Parsing<br/>external_libs/fast_double_parser"]
        Boost["Boost.Compute<br/>GPU Support (optional)<br/>external_libs/compute"]
    end
    
    BuildPy --> PyProject
    BuildR --> InstallLibs
    BuildCRAN --> RDesc
    DirectCMake --> CMakeLists
    
    PyProject --> CMakeLists
    InstallLibs --> CMakeLists
    RDesc --> InstallLibs
    
    CMakeLists --> Windows
    CMakeLists --> Linux
    CMakeLists --> macOS
    
    CMakeLists --> UseGPU
    CMakeLists --> UseCUDA
    CMakeLists --> UseROCm
    CMakeLists --> UseMPI
    CMakeLists --> UseOpenMP
    CMakeLists --> UseDebug
    CMakeLists --> UseSanitizer
    
    CMakeLists --> Eigen
    CMakeLists --> FMT
    CMakeLists --> FastDouble
    UseGPU --> Boost
    
    Windows --> LibLightGBM
    Linux --> LibLightGBM
    macOS --> LibLightGBM
    
    CMakeLists --> LightGBMCLI
    BuildPy --> PythonWheel
    BuildR --> RTarball
    BuildCRAN --> RTarball
```

**Build System Component Hierarchy**

Sources: [CMakeLists.txt:1-866](), [build-python.sh:1-401](), [build_r.R:1-426](), [build-cran-package.sh:1-215]()

## Core Build Configuration

### CMakeLists.txt Structure

The main [CMakeLists.txt:1-866]() file orchestrates all compilation tasks with the following sections:

| Section | Lines | Purpose |
|---------|-------|---------|
| Build Options | 1-25 | CMake option declarations (`USE_GPU`, `USE_CUDA`, `USE_MPI`, etc.) |
| Compiler Requirements | 67-83 | Minimum compiler versions (GCC 4.8.2+, Clang 3.8+, MSVC 1900+) |
| External Libraries | 113-124 | Integration of Eigen, fmt, fast_double_parser |
| Platform Configuration | 126-211 | R, MPI, OpenMP, GPU, CUDA, ROCm setup |
| Sanitizer Support | 44-51 | Address/Leak/Undefined/Thread sanitizers |
| Source Files | 404-481 | C++ and CUDA source file lists |
| Target Definition | 494-533 | `lightgbm_objs`, `_lightgbm`, `lightgbm` CLI targets |
| Installation Rules | 716-865 | Header and library installation paths |

**Key CMake Options**

```mermaid
graph LR
    subgraph "Parallelization Options"
        UseOpenMP["USE_OPENMP (default ON)<br/>Multi-threading support"]
        UseMPI["USE_MPI (default OFF)<br/>Distributed training"]
    end
    
    subgraph "Hardware Acceleration"
        UseGPU["USE_GPU (default OFF)<br/>OpenCL GPU support"]
        UseCUDA["USE_CUDA (default OFF)<br/>NVIDIA CUDA support"]
        UseROCm["USE_ROCM (default OFF)<br/>AMD ROCm support"]
    end
    
    subgraph "Development Options"
        UseDebug["USE_DEBUG (default OFF)<br/>Debug build mode"]
        UseSanitizer["USE_SANITIZER (default OFF)<br/>Memory sanitizers"]
        UseTimeTag["USE_TIMETAG (default OFF)<br/>Performance profiling"]
    end
    
    subgraph "Package Options"
        BuildForR["__BUILD_FOR_R<br/>R package build"]
        BuildForPython["__BUILD_FOR_PYTHON<br/>Python package build"]
        BuildCLI["BUILD_CLI (default ON)<br/>Command-line interface"]
        BuildStatic["BUILD_STATIC_LIB (default OFF)<br/>Static library"]
    end
    
    subgraph "Advanced Options"
        UseSWIG["USE_SWIG (default OFF)<br/>Java API generation"]
        IntegrateOpenCL["__INTEGRATE_OPENCL<br/>Bundled OpenCL ICD"]
        UseHomebrewFallback["USE_HOMEBREW_FALLBACK (macOS)<br/>Brew dependency search"]
    end
```

**CMake Build Options and Dependencies**

Sources: [CMakeLists.txt:1-25](), [CMakeLists.txt:44-51](), [CMakeLists.txt:59-65]()

### Compiler Detection and Configuration

The build system adapts to different compilers and platforms:

**Compiler Version Enforcement** [CMakeLists.txt:67-83]():
- GCC: minimum 4.8.2
- Clang: minimum 3.8
- AppleClang: minimum 8.1.0
- MSVC: minimum version 1900 (Visual Studio 2015)

**Compiler-Specific Flags** [CMakeLists.txt:325-391]():
- **Unix/MinGW**: `-pthread -Wextra -Wall -Wno-ignored-attributes -O3`
- **MSVC**: `/W4 /MP /utf-8 /O2 /Ob2 /Oi /Ot /Oy`
- **Debug Mode**: `-g -O0` (GCC/Clang) or `/Od` (MSVC)

**Platform-Specific Compilation** [CMakeLists.txt:325-391]():

| Platform | Default Compiler | Flags |
|----------|-----------------|-------|
| Windows | Visual Studio | `/W4 /MP /utf-8`, multi-processor compilation |
| Linux | GCC | `-pthread -fPIC -funroll-loops` |
| macOS | Apple Clang | OpenMP via Homebrew libomp |

Sources: [CMakeLists.txt:67-83](), [CMakeLists.txt:325-391]()

## External Dependencies Integration

LightGBM bundles several header-only libraries to minimize external dependencies:

### Eigen (Linear Algebra)

**Location**: [external_libs/eigen/]()

**Integration** [CMakeLists.txt:113-118]():
```cmake
set(EIGEN_DIR "${PROJECT_SOURCE_DIR}/external_libs/eigen")
include_directories(${EIGEN_DIR})
add_definitions(-DEIGEN_MPL2_ONLY)
add_definitions(-DEIGEN_DONT_PARALLELIZE)
```

The R and Python packages include only specific Eigen modules to reduce package size [build_r.R:232-269](), [build-python.sh:250-269]():
- Cholesky, Core, Dense, Eigenvalues, Geometry, Householder, Jacobi, LU, QR, SVD

### fmt (String Formatting)

**Location**: [external_libs/fmt/]()

**Integration** [CMakeLists.txt:123-124]():
```cmake
set(FMT_INCLUDE_DIR "${PROJECT_SOURCE_DIR}/external_libs/fmt/include")
include_directories(${FMT_INCLUDE_DIR})
```

### fast_double_parser (Number Parsing)

**Location**: [external_libs/fast_double_parser/]()

**Integration** [CMakeLists.txt:120-121]():
```cmake
set(FAST_DOUBLE_PARSER_INCLUDE_DIR "${PROJECT_SOURCE_DIR}/external_libs/fast_double_parser/include")
include_directories(${FAST_DOUBLE_PARSER_INCLUDE_DIR})
```

### Boost.Compute (GPU Support)

**Location**: [external_libs/compute/]()

**Usage**: Required only for GPU builds (`USE_GPU=ON`)

**Integration** [CMakeLists.txt:186-202]():
- Boost.Filesystem and Boost.System libraries required
- OpenCL headers and libraries located via `find_package(OpenCL)`

Sources: [CMakeLists.txt:113-124](), [CMakeLists.txt:186-202](), [build_r.R:232-269](), [build-python.sh:250-269]()

## Python Package Build System

### Build Script Architecture

The [build-python.sh:1-401]() script orchestrates Python package creation through these stages:

1. **Source Preparation**: Create isolated build directory `lightgbm-python/`
2. **Build Type Selection**: sdist, wheel, or install
3. **CMake Configuration**: Pass build options to scikit-build-core
4. **Compilation**: Build `lib_lightgbm` shared library
5. **Package Assembly**: Bundle library with Python code

```mermaid
graph TB
    Start["build-python.sh invoked<br/>with command and options"]
    
    subgraph "Argument Parsing"
        ParseCmd["Parse command:<br/>install, sdist, bdist_wheel"]
        ParseFlags["Parse flags:<br/>--gpu, --cuda, --mpi, etc."]
        ParsePaths["Parse library paths:<br/>--boost-root, --opencl-library"]
    end
    
    subgraph "Source Isolation"
        CreateDir["create_isolated_source_dir()<br/>Create lightgbm-python/"]
        CopyCore["Copy C++ source:<br/>cmake/, src/, include/"]
        CopyPy["Copy Python package:<br/>python-package/"]
        CopyDeps["Copy external_libs:<br/>Eigen, fmt, fast_double_parser"]
    end
    
    subgraph "Build Configuration"
        Precompile{"--precompile<br/>flag set?"}
        ConfigPrecomp["Replace pyproject.toml<br/>Use hatchling backend<br/>Copy pre-built lib"]
        ConfigCMake["Build with scikit-build-core<br/>Pass CMake options:<br/>-DUSE_GPU, -DUSE_CUDA, etc."]
    end
    
    subgraph "Package Build"
        BuildSdist["python -m build --sdist<br/>Create source distribution"]
        BuildWheel["python -m build --wheel<br/>Compile and create wheel"]
        Install["pip install<br/>Install built package"]
    end
    
    Output["dist/lightgbm-*.{whl,tar.gz}<br/>Built package artifact"]
    
    Start --> ParseCmd
    ParseCmd --> ParseFlags
    ParseFlags --> ParsePaths
    ParsePaths --> CreateDir
    
    CreateDir --> CopyCore
    CopyCore --> CopyPy
    CopyPy --> CopyDeps
    
    CopyDeps --> Precompile
    Precompile -->|Yes| ConfigPrecomp
    Precompile -->|No| ConfigCMake
    
    ConfigPrecomp --> BuildWheel
    ConfigCMake --> BuildSdist
    ConfigCMake --> BuildWheel
    
    BuildSdist --> Output
    BuildWheel --> Install
    BuildWheel --> Output
    Install --> Output
```

**Python Package Build Flow**

Sources: [build-python.sh:1-401]()

### Build Options Mapping

The shell script translates command-line arguments to CMake definitions [build-python.sh:95-175]():

| Shell Argument | CMake Definition | Purpose |
|----------------|------------------|---------|
| `--gpu` | `-DUSE_GPU=ON` | Enable OpenCL GPU support |
| `--cuda` | `-DUSE_CUDA=ON` | Enable NVIDIA CUDA support |
| `--rocm` | `-DUSE_ROCM=ON` | Enable AMD ROCm support |
| `--mpi` | `-DUSE_MPI=ON` | Enable MPI distributed training |
| `--nomp` | `-DUSE_OPENMP=OFF` | Disable OpenMP threading |
| `--mingw` | `-G"MinGW Makefiles"` | Use MinGW compiler on Windows |
| `--bit32` | `-AWin32` | Build 32-bit version (Windows only) |
| `--boost-root=PATH` | `-DBOOST_ROOT=PATH` | Boost installation prefix |
| `--opencl-library=PATH` | `-DOpenCL_LIBRARY=PATH` | OpenCL library location |

### pyproject.toml Configuration

The Python package uses [scikit-build-core](https://scikit-build-core.readthedocs.io/) as the build backend, configured in `python-package/pyproject.toml`:

**Build System Declaration**:
```toml
[build-system]
requires = ["scikit-build-core>=0.10.7"]
build-backend = "scikit_build_core.build"
```

**CMake Integration**:
- Build options passed via `--config-setting=cmake.define.OPTION=VALUE`
- Example: `pip install . --config-settings=cmake.define.USE_GPU=ON`

### Precompiled Library Mode

When `--precompile` flag is used [build-python.sh:299-352]():

1. **Backend Switch**: Replace scikit-build-core with hatchling
2. **Library Detection**: Search for `lib_lightgbm.{so,dll,dylib}` in standard locations
3. **Copy Operation**: Place library in `lightgbm/lib/` directory
4. **Fast Build**: Skip C++ compilation entirely

This mode is useful for:
- Custom C++ builds with specific compiler flags
- Distributing pre-compiled binaries
- Reducing installation time in CI/CD pipelines

Sources: [build-python.sh:78-186](), [build-python.sh:299-352]()

## R Package Build System

### Build Script Architecture

LightGBM provides two R package build scripts:

1. **[build_r.R:1-426]()**: CMake-based build (default, supports GPU/MPI)
2. **[build-cran-package.sh:1-215]()**: CRAN-compliant build (Autoconf-based)

```mermaid
graph TB
    subgraph "build_r.R - CMake Build"
        BuildR["build_r.R<br/>Parse arguments"]
        CreateTempR["Create lightgbm_r/<br/>Temporary R package directory"]
        CopySource["Copy R-package/<br/>Copy src/, include/"]
        CopyEigen["Copy Eigen modules<br/>Remove pragmas for CRAN"]
        ModifyInstallLibs["Modify install.libs.R<br/>Set use_gpu, use_mingw flags"]
        BuildTarball["R CMD build<br/>Create lightgbm_*.tar.gz"]
        InstallPkg["R CMD INSTALL<br/>Compile and install"]
    end
    
    subgraph "install.libs.R - Compilation"
        InstallLibsR["install.libs.R executed<br/>During R CMD INSTALL"]
        SetupBuild["Setup build/<br/>Copy CMakeLists.txt"]
        DetectPlatform{"Platform?"}
        GenMakefiles["Generate build files:<br/>Visual Studio / MinGW / make"]
        RunCMake["cmake .. with options"]
        Compile["Build lib_lightgbm<br/>make or MSBuild"]
        CopyLib["Copy library to<br/>libs{R_ARCH}/lightgbm.{so,dll}"]
    end
    
    subgraph "build-cran-package.sh - CRAN Build"
        BuildCRAN["build-cran-package.sh<br/>Create CRAN tarball"]
        CreateCRANTemp["Create lightgbm_r/<br/>CRAN-specific structure"]
        RemoveCMake["Remove install.libs.R<br/>Add configure, Makevars.in"]
        RemovePragmas["Strip all #pragma directives<br/>CRAN compliance"]
        RemoveProcessx["Remove processx from DESCRIPTION<br/>Not in CRAN tarball"]
        BuildVignettes["Build vignettes<br/>(optional)"]
        CreateCRANTarball["R CMD build --keep-empty-dirs<br/>CRAN-ready lightgbm_*.tar.gz"]
    end
    
    BuildR --> CreateTempR
    CreateTempR --> CopySource
    CopySource --> CopyEigen
    CopyEigen --> ModifyInstallLibs
    ModifyInstallLibs --> BuildTarball
    BuildTarball --> InstallPkg
    
    InstallPkg --> InstallLibsR
    InstallLibsR --> SetupBuild
    SetupBuild --> DetectPlatform
    DetectPlatform -->|Windows| GenMakefiles
    DetectPlatform -->|Linux/Mac| GenMakefiles
    GenMakefiles --> RunCMake
    RunCMake --> Compile
    Compile --> CopyLib
    
    BuildCRAN --> CreateCRANTemp
    CreateCRANTemp --> RemoveCMake
    RemoveCMake --> RemovePragmas
    RemovePragmas --> RemoveProcessx
    RemoveProcessx --> BuildVignettes
    BuildVignettes --> CreateCRANTarball
```

**R Package Build System Architecture**

Sources: [build_r.R:1-426](), [build-cran-package.sh:1-215](), [R-package/src/install.libs.R:1-243]()

### CMake-Based Build (build_r.R)

The [build_r.R:1-426]() script creates a temporary R package structure and delegates to CMake:

**Command-Line Arguments** [build_r.R:42-76]():

| Argument | Effect |
|----------|--------|
| `--skip-install` | Build tarball but don't install |
| `--no-build-vignettes` | Skip vignette creation |
| `--use-gpu` | Enable GPU support |
| `--use-mingw` | Force MinGW on Windows |
| `--use-msys2` | Force MSYS2 on Windows |
| `--boost-root=PATH` | Specify Boost location |
| `--opencl-library=PATH` | Specify OpenCL library |
| `-j[N]` | Parallel compilation with N threads |

**Source Preparation** [build_r.R:184-335]():

1. Copy `R-package/` → `lightgbm_r/`
2. Copy `include/`, `src/` → `lightgbm_r/src/`
3. Copy Eigen modules selectively (only 10 modules to reduce size)
4. Copy `external_libs/` (fmt, fast_double_parser)
5. Copy `cmake/modules/FindLibR.cmake`
6. Remove `#pragma` directives from Eigen headers for CRAN compliance

**install.libs.R Customization** [build_r.R:89-130]():

The script modifies `install.libs.R` to inject build flags:
```r
use_gpu <- FALSE  # Replaced with actual value
use_mingw <- FALSE
use_msys2 <- FALSE
```

### CRAN-Compliant Build (build-cran-package.sh)

The [build-cran-package.sh:1-215]() script creates packages suitable for CRAN submission:

**CRAN Requirements**:
- No CMake dependency (uses Autoconf `configure` script)
- No custom pragmas in source code
- Minimal package size (selective file inclusion)
- Reproducible builds

**File Transformations** [build-cran-package.sh:69-156]():

1. **Remove CMake files**: `install.libs.R`, `inst/bin/`
2. **Keep Autoconf files**: `configure`, `configure.ac`, `Makevars.in`
3. **Strip pragmas**: Remove all `#pragma` directives from C++ code
4. **Version substitution**: Replace `~~VERSION~~` in DESCRIPTION
5. **Minimize dependencies**: Remove `processx` from Suggests

**Vignette Handling** [build-cran-package.sh:159-206]():
- Build vignettes if `--no-build-vignettes` not specified
- Remove compiled object files after vignette creation
- Re-tar package to exclude build artifacts

### Platform-Specific R Package Builds

**Windows Toolchain Detection** [R-package/src/install.libs.R:62-91]():

The `install.libs.R` script attempts build strategies in order:

1. **Visual Studio** (default): Try VS 2022, 2019, 2017 generators
2. **MSYS2** (fallback): Use if Visual Studio unavailable
3. **MinGW** (optional): Force with `--use-mingw` flag

**Compiler Selection Logic** [R-package/src/install.libs.R:176-203]():

```r
if (WINDOWS) {
  if (!use_visual_studio) {
    # Use MinGW or MSYS2 with Makefiles
    cmake_args <- c(cmake_args, "-G", shQuote(windows_makefile_generator))
    build_cmd <- windows_build_tool  # mingw32-make.exe or make.exe
  } else {
    # Try Visual Studio generators
    visual_studio_succeeded <- .generate_vs_makefiles(cmake_args)
    if (!visual_studio_succeeded) {
      # Fall back to MSYS2
      cmake_args <- c(cmake_args, "-G", shQuote("MSYS Makefiles"))
    }
  }
}
```

**macOS OpenMP Integration** [CMakeLists.txt:162-184]():
- Search Homebrew prefix for OpenMP: `brew --prefix libomp`
- Add RPATH entries to find `libomp.dylib` at runtime
- Priority order: R's libomp, Homebrew's libomp, MacPorts libomp

Sources: [build_r.R:1-426](), [build-cran-package.sh:1-215](), [R-package/src/install.libs.R:62-91](), [R-package/src/install.libs.R:176-203](), [CMakeLists.txt:162-184]()

## Platform-Specific Build Strategies

### Windows Build Toolchains

LightGBM supports three Windows toolchains with different trade-offs:

| Toolchain | Build Tool | Generator | Performance | Notes |
|-----------|-----------|-----------|-------------|-------|
| **Visual Studio** | MSBuild | "Visual Studio 17 2022" | Best multi-core | Recommended for production |
| **MinGW-w64** | mingw32-make | "MinGW Makefiles" | Good single-core | Portable, slower on many cores |
| **MSYS2** | make | "MSYS Makefiles" | Good single-core | Rtools 4.0+ default |

**Visual Studio Detection** [R-package/src/install.libs.R:62-91]():

The build system tries Visual Studio versions in descending order:
1. Visual Studio 17 2022 (MSVC v143)
2. Visual Studio 16 2019 (MSVC v142)
3. Visual Studio 15 2017 (MSVC v141)

**MinGW/MSYS2 Configuration** [CMakeLists.txt:353-356]():
```cmake
if(WIN32 AND MINGW)
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -static-libstdc++")
endif()
```

**Platform Toolset Selection**: Users can override in Visual Studio GUI via:
- Project → Properties → Configuration Properties → General → Platform Toolset

Sources: [R-package/src/install.libs.R:62-91](), [CMakeLists.txt:353-356](), [docs/Installation-Guide.rst:117-161]()

### Linux Build Configuration

**Default Compiler**: GCC with standard flags

**Compilation Flags** [CMakeLists.txt:325-351]():
```cmake
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -pthread -Wextra -Wall -Wno-ignored-attributes")
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -O3 -funroll-loops -fPIC")
```

**OpenMP Detection** [CMakeLists.txt:162-184]():
```cmake
if(USE_OPENMP)
    find_package(OpenMP REQUIRED)
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} ${OpenMP_CXX_FLAGS}")
endif()
```

**MPI Support** [CMakeLists.txt:144-149]():
```cmake
if(USE_MPI)
    find_package(MPI REQUIRED)
    include_directories(${MPI_CXX_INCLUDE_PATH})
    target_link_libraries(lightgbm_objs PUBLIC ${MPI_CXX_LIBRARIES})
endif()
```

Sources: [CMakeLists.txt:144-149](), [CMakeLists.txt:162-184](), [CMakeLists.txt:325-351]()

### macOS Build Configuration

**Compiler Options**:
1. **Apple Clang** (default): Requires separate OpenMP installation
2. **GCC via Homebrew**: Includes OpenMP support

**OpenMP Setup** [CMakeLists.txt:162-184]():

For Apple Clang, the build system searches Homebrew for OpenMP:
```cmake
if(APPLE AND NOT OpenMP_FOUND AND USE_HOMEBREW_FALLBACK)
    execute_process(COMMAND brew --prefix libomp
                    OUTPUT_VARIABLE HOMEBREW_LIBOMP_PREFIX)
    set(OpenMP_C_FLAGS "-Xpreprocessor -fopenmp -I${HOMEBREW_LIBOMP_PREFIX}/include")
    set(OpenMP_omp_LIBRARY ${HOMEBREW_LIBOMP_PREFIX}/lib/libomp.dylib)
endif()
```

**RPATH Configuration** [CMakeLists.txt:732-842]():

The build system sets RPATH to locate OpenMP at runtime:
```cmake
set_target_properties(_lightgbm PROPERTIES
    BUILD_WITH_INSTALL_RPATH TRUE
    INSTALL_RPATH "${__omp_install_rpaths}"
)
```

RPATH search order (for R package):
1. `${LIBR_LIBS_DIR}` (R's vendored libraries)
2. `${OpenMP_LIBRARY_DIR}` (build-time location)
3. `/opt/homebrew/opt/libomp/lib` (Homebrew ARM64)
4. `/opt/local/lib/libomp` (MacPorts)

**install_name_tool** [CMakeLists.txt:777-788]():

Modify OpenMP dependency reference to use `@rpath`:
```cmake
install_name_tool -change 
    ${OpenMP_LIBRARY_LOCATION}
    "@rpath/${OpenMP_LIBRARY_NAME}"
    "${__LIB_LIGHTGBM_FILENAME}"
```

Sources: [CMakeLists.txt:162-184](), [CMakeLists.txt:732-842](), [CMakeLists.txt:777-788]()

## Build Variants and Options

### GPU Acceleration Builds

LightGBM supports three GPU acceleration technologies:

| Technology | CMake Flag | Platform Support | Use Case |
|------------|-----------|------------------|----------|
| **OpenCL** | `USE_GPU=ON` | Windows, Linux | General GPU (AMD, NVIDIA, Intel) |
| **CUDA** | `USE_CUDA=ON` | Linux | NVIDIA GPUs (compute capability 6.0+) |
| **ROCm** | `USE_ROCM=ON` | Linux | AMD GPUs |

**OpenCL Build** [CMakeLists.txt:186-202]():

Dependencies:
- OpenCL headers and library (`find_package(OpenCL)`)
- Boost.Compute, Boost.Filesystem, Boost.System

**CUDA Build** [CMakeLists.txt:218-262]():

Requirements:
- CUDA Toolkit 11.0+
- NCCL library for multi-GPU support
- Supported architectures: 60, 61, 62, 70, 75, 80, 86, 87, 89, 90, 100, 120

CMake configuration:
```cmake
set(CMAKE_CUDA_STANDARD 17)
set(CMAKE_CUDA_FLAGS "${CMAKE_CUDA_FLAGS} -Xcompiler=${OpenMP_CXX_FLAGS}")
set_target_properties(lightgbm_objs PROPERTIES
    CUDA_SEPARABLE_COMPILATION ON
    CUDA_ARCHITECTURES "${CUDA_ARCHS}"
)
```

**ROCm Build** [CMakeLists.txt:264-293]():

Uses HIP language for AMD GPU support:
```cmake
enable_language(HIP)
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -D__HIP_PLATFORM_AMD__")
set(CMAKE_HIP_FLAGS "${CMAKE_HIP_FLAGS} ${OpenMP_CXX_FLAGS} -fPIC")
```

Sources: [CMakeLists.txt:186-202](), [CMakeLists.txt:218-262](), [CMakeLists.txt:264-293]()

### MPI Distributed Training Build

**Configuration** [CMakeLists.txt:144-149]():
```cmake
if(USE_MPI)
    find_package(MPI REQUIRED)
    add_definitions(-DUSE_MPI)
    include_directories(${MPI_CXX_INCLUDE_PATH})
    target_link_libraries(lightgbm_objs PUBLIC ${MPI_CXX_LIBRARIES})
else()
    add_definitions(-DUSE_SOCKET)
endif()
```

**Platform-Specific MPI**:
- **Windows**: MS-MPI (requires `msmpisdk.msi` and `msmpisetup.exe`)
- **Linux/macOS**: Open MPI or MPICH

**Network Layer** [src/network/]():
- MPI build uses `linkers_mpi.cpp` for communication
- Socket build (default) uses `linkers_socket.cpp`

Sources: [CMakeLists.txt:144-149](), [docs/Installation-Guide.rst:441-581]()

### Debug and Sanitizer Builds

**Debug Mode** [CMakeLists.txt:140-142]():
```cmake
if(USE_DEBUG)
    add_definitions(-DDEBUG)
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -g -O0")  # GCC/Clang
    set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} /Od")     # MSVC
endif()
```

**Sanitizers** [CMakeLists.txt:44-51]():

Supported sanitizer types:
- `address`: AddressSanitizer (ASan) - detects memory errors
- `leak`: LeakSanitizer (LSan) - detects memory leaks
- `undefined`: UndefinedBehaviorSanitizer (UBSan) - detects undefined behavior
- `thread`: ThreadSanitizer (TSan) - detects data races (incompatible with others)

Configuration:
```cmake
-DUSE_SANITIZER=ON -DENABLED_SANITIZERS="address;leak;undefined"
```

**ASAN/UBSAN Testing**: CI uses Docker images from [wch/r-debug](https://github.com/wch/r-debug) to replicate CRAN's sanitizer checks [R-package/README.md:404-449]().

Sources: [CMakeLists.txt:44-51](), [CMakeLists.txt:140-142](), [docs/Installation-Guide.rst:76-89]()

## Build Target Definitions

### C++ Library Targets

The build system defines several CMake targets:

```mermaid
graph LR
    subgraph "Source Objects"
        LGBM_SOURCES["LGBM_SOURCES<br/>C++ core files<br/>Lines 404-440"]
        LGBM_CUDA_SOURCES["LGBM_CUDA_SOURCES<br/>CUDA/ROCm files<br/>Lines 441-477"]
    end
    
    subgraph "Object Libraries"
        lightgbm_objs["lightgbm_objs<br/>Compiled object files<br/>OBJECT library"]
        lightgbm_capi_objs["lightgbm_capi_objs<br/>C API wrapper<br/>src/c_api.cpp"]
    end
    
    subgraph "Link Libraries"
        LibLightGBM["_lightgbm<br/>Shared library<br/>lib_lightgbm.{so,dll,dylib}"]
        StaticLib["_lightgbm (static)<br/>BUILD_STATIC_LIB=ON"]
        CLI["lightgbm<br/>Command-line executable<br/>BUILD_CLI=ON"]
    end
    
    subgraph "Language Wrappers"
        SwigLib["_lightgbm_swig<br/>Java JNI wrapper<br/>USE_SWIG=ON"]
    end
    
    LGBM_SOURCES --> lightgbm_objs
    LGBM_CUDA_SOURCES -->|USE_CUDA or USE_ROCM| lightgbm_objs
    lightgbm_objs --> LibLightGBM
    lightgbm_capi_objs --> LibLightGBM
    lightgbm_objs --> CLI
    LibLightGBM --> SwigLib
    lightgbm_objs --> StaticLib
```

**Target Dependency Graph**

Sources: [CMakeLists.txt:404-533]()

### Target Compilation Details

**lightgbm_objs** [CMakeLists.txt:494]():
- Object library containing all C++ core logic
- Compiled once and linked into both CLI and shared library
- Includes CUDA sources when `USE_CUDA=ON` or `USE_ROCM=ON`

**lightgbm_capi_objs** [CMakeLists.txt:508]():
- C API wrapper (src/c_api.cpp)
- R-specific API (src/lightgbm_R.cpp) when `__BUILD_FOR_R=ON`

**_lightgbm shared library** [CMakeLists.txt:510-533]():
```cmake
if(BUILD_STATIC_LIB)
    add_library(_lightgbm STATIC)
else()
    add_library(_lightgbm SHARED)
endif()
target_link_libraries(_lightgbm PUBLIC lightgbm_capi_objs lightgbm_objs)
```

**Output naming**:
- Default: `lib_lightgbm.{so,dll,dylib}`
- R package: `lightgbm.{so,dll,dylib}` (no "lib" prefix)
- MSVC non-R: `lib_lightgbm.dll`

**lightgbm CLI** [CMakeLists.txt:496-499]():
```cmake
if(BUILD_CLI)
    add_executable(lightgbm src/main.cpp src/application/application.cpp)
    target_link_libraries(lightgbm PRIVATE lightgbm_objs)
endif()
```

Sources: [CMakeLists.txt:494-533]()

## Installation and Artifact Management

### Installation Rules

**Library Installation** [CMakeLists.txt:844-849]():
```cmake
install(TARGETS _lightgbm
    RUNTIME DESTINATION ${CMAKE_INSTALL_PREFIX}/bin
    LIBRARY DESTINATION ${CMAKE_INSTALL_PREFIX}/lib
    ARCHIVE DESTINATION ${CMAKE_INSTALL_PREFIX}/lib
)
```

**Header Installation** [CMakeLists.txt:851-865]():

When `INSTALL_HEADERS=ON` (default for CLI builds):
- Copy `include/LightGBM/` → `${CMAKE_INSTALL_PREFIX}/include/LightGBM/`
- Copy `fast_double_parser.h` → `${CMAKE_INSTALL_PREFIX}/include/LightGBM/utils/`
- Copy `fmt/*.h` → `${CMAKE_INSTALL_PREFIX}/include/LightGBM/utils/fmt/`

**CLI Installation** [CMakeLists.txt:716-720]():
```cmake
if(BUILD_CLI)
    install(TARGETS lightgbm
        RUNTIME DESTINATION ${CMAKE_INSTALL_PREFIX}/bin
    )
endif()
```

**Python Package Installation** [CMakeLists.txt:722-724]():
```cmake
if(__BUILD_FOR_PYTHON)
    set(CMAKE_INSTALL_PREFIX "lightgbm")
endif()
```

### Build Artifacts by Package Type

| Package Type | Artifacts | Location | Installation |
|--------------|----------|----------|--------------|
| **Direct CMake** | `lightgbm` (CLI)<br/>`lib_lightgbm.so` | `./` | `make install` → system paths |
| **Python Wheel** | `lightgbm-*.whl` | `dist/` | `pip install dist/*.whl` |
| **Python Source** | `lightgbm-*.tar.gz` | `dist/` | `pip install dist/*.tar.gz` |
| **R Binary** | `lightgbm_*.tar.gz` | `./` | `R CMD INSTALL lightgbm_*.tar.gz` |
| **CRAN Package** | `lightgbm_*.tar.gz` | `./` | Submit to CRAN |

Sources: [CMakeLists.txt:716-865]()

## Build Performance Optimization

### Parallel Compilation

**CMake Multi-threaded Build** [docs/Installation-Guide.rst:183-184]():
```sh
cmake --build build -j4  # Compile 4 files simultaneously
```

**R Package Parallel Compilation** [build_r.R:27-28]():
- Accepts `-j[N]` argument: `Rscript build_r.R -j4`
- Passed to `make` via `make_args_from_build_script`

**Python Package Parallel Compilation**:
- Handled automatically by scikit-build-core
- Respects system `CMAKE_BUILD_PARALLEL_LEVEL` environment variable

### Compiler Optimization Flags

**Release Mode** (default) [CMakeLists.txt:339-341](), [CMakeLists.txt:382]():
- GCC/Clang: `-O3 -funroll-loops`
- MSVC: `/O2 /Ob2 /Oi /Ot /Oy`

**Debug Mode** [CMakeLists.txt:337-338](), [CMakeLists.txt:380]():
- GCC/Clang: `-g -O0`
- MSVC: `/Od`

### Build Time Profiling

**Time Tag Feature** [CMakeLists.txt:136-138]():
```cmake
if(USE_TIMETAG)
    add_definitions(-DTIMETAG)
endif()
```

Enables internal performance measurements for:
- Histogram construction time
- Split finding time
- Tree update time
- Data I/O time

**Usage**:
- Python: `sh ./build-python.sh install --time-costs`
- R: Configure not supported directly (use CMake)
- CMake: `cmake -DUSE_TIMETAG=ON`

Sources: [CMakeLists.txt:136-138](), [CMakeLists.txt:337-341](), [CMakeLists.txt:380-382]()

## Troubleshooting Common Build Issues

### Windows Build Problems

**Issue**: `sh.exe was found in your PATH`

**Solution** [docs/Installation-Guide.rst:157](), [CMakeLists.txt:353-356]():
- Add `-DCMAKE_SH=CMAKE_SH-NOTFOUND` to CMake flags
- Or run CMake command again (often resolves issue)

**Issue**: Platform Toolset errors in Visual Studio

**Solution** [docs/Installation-Guide.rst:118-120]():
- Go to Project → Properties → Configuration Properties → General
- Select correct Platform Toolset for your Visual Studio version

**Issue**: Windows SDK Version errors

**Solution** [docs/Installation-Guide.rst:120]():
- Go to Project → Properties → Configuration Properties → General
- Select Windows SDK installed on your machine

### macOS Build Problems

**Issue**: OpenMP not found with Apple Clang

**Solution** [docs/Installation-Guide.rst:242-246]():
```sh
brew install cmake libomp
```

**Issue**: Multiple OpenMP libraries loaded (segfault)

**Explanation** [CMakeLists.txt:807-830]():
- R's libomp.dylib conflicts with Homebrew's
- Build system sets RPATH to prioritize R's library for R package builds
- Use `install_name_tool` to modify library dependency references

### Linux Build Problems

**Issue**: Missing OpenMP library

**Solution**:
- Install `libomp-dev` (Debian/Ubuntu) or `libomp-devel` (RHEL/Fedora)

**Issue**: GPU build fails to find OpenCL

**Solution** [docs/Installation-Guide.rst:661-663]():
```sh
cmake -B build -S . -DUSE_GPU=ON \
    -DOpenCL_LIBRARY=/usr/local/cuda/lib64/libOpenCL.so \
    -DOpenCL_INCLUDE_DIR=/usr/local/cuda/include/
```

Sources: [docs/Installation-Guide.rst:157](), [docs/Installation-Guide.rst:242-246](), [docs/Installation-Guide.rst:661-663](), [CMakeLists.txt:807-830]()

---

