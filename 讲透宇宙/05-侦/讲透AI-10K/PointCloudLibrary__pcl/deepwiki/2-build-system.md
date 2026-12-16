<!-- source: DeepWiki mcp.deepwiki.com · repo PointCloudLibrary/pcl · page 2 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [PCLConfig.cmake.in](PCLConfig.cmake.in)
- [PCLConfigVersion.cmake.in](PCLConfigVersion.cmake.in)
- [cmake/cpack_options.cmake.in](cmake/cpack_options.cmake.in)
- [cmake/pcl_alignment.cmake](cmake/pcl_alignment.cmake)
- [cmake/pcl_all_in_one_installer.cmake](cmake/pcl_all_in_one_installer.cmake)
- [cmake/pcl_cpack.cmake](cmake/pcl_cpack.cmake)
- [cmake/pcl_find_avx.cmake](cmake/pcl_find_avx.cmake)
- [cmake/pcl_find_boost.cmake](cmake/pcl_find_boost.cmake)
- [cmake/pcl_find_sse.cmake](cmake/pcl_find_sse.cmake)
- [cmake/pcl_options.cmake](cmake/pcl_options.cmake)
- [cmake/pcl_pclconfig.cmake](cmake/pcl_pclconfig.cmake)
- [cmake/pcl_targets.cmake](cmake/pcl_targets.cmake)
- [cmake/pcl_utils.cmake](cmake/pcl_utils.cmake)
- [cmake/pkgconfig-headeronly.cmake.in](cmake/pkgconfig-headeronly.cmake.in)
- [cmake/pkgconfig.cmake.in](cmake/pkgconfig.cmake.in)
- [common/include/pcl/common/pcl_filesystem.h](common/include/pcl/common/pcl_filesystem.h)
- [pcl_config.h.in](pcl_config.h.in)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



## Purpose and Scope

The PCL Build System is a comprehensive CMake-based infrastructure responsible for configuring, compiling, and packaging the entire Point Cloud Library. With an importance rating of 785.96, it is the foundational component that orchestrates all other modules. This page documents the build system architecture, configuration mechanisms, target creation, and packaging infrastructure.

For specific subsystems of the build system, see:
- [CMake Configuration](#2.1) - detailed configuration options and feature detection
- [CI/CD Pipeline](#2.2) - continuous integration and testing infrastructure  
- [External Dependencies](#2.3) - dependency management and integration
- [Module System](#2.4) - PCL's modular architecture and dependency resolution

**Sources:** [CMakeLists.txt:1-530](), [Diagram 4 from architecture overview]

---

## CMake File Organization

The build system is organized into a hierarchical structure of CMake files, each with specific responsibilities:

```mermaid
graph TB
    CMakeLists["CMakeLists.txt<br/>(Top-Level)"]
    
    subgraph "Core Configuration"
        Options["pcl_options.cmake<br/>Build Options"]
        Targets["pcl_targets.cmake<br/>Target Macros"]
        Utils["pcl_utils.cmake<br/>Utility Functions"]
        Verbosity["pcl_verbosity.cmake<br/>Logging"]
    end
    
    subgraph "Feature Detection"
        SSE["pcl_find_sse.cmake<br/>SSE Detection"]
        AVX["pcl_find_avx.cmake<br/>AVX Detection"]
        Alignment["pcl_alignment.cmake<br/>Memory Alignment"]
        CUDA["pcl_find_cuda.cmake<br/>CUDA Detection"]
    end
    
    subgraph "Dependency Management"
        Boost["pcl_find_boost.cmake<br/>Boost 1.71.0+"]
        VTK["pcl_find_vtk.cmake<br/>VTK Integration"]
        Qt["pcl_find_qt.cmake<br/>Qt5/Qt6"]
        GL["pcl_find_gl.cmake<br/>OpenGL/GLUT"]
        Libusb["pcl_find_libusb.cmake<br/>USB Support"]
    end
    
    subgraph "Output Generation"
        Config["pcl_config.h.in<br/>→ pcl_config.h"]
        PCLConfig["pcl_pclconfig.cmake<br/>→ PCLConfig.cmake"]
        CPack["pcl_cpack.cmake<br/>Packaging"]
        AllInOne["pcl_all_in_one_installer.cmake<br/>Windows Installer"]
    end
    
    subgraph "Module CMakeLists"
        ModuleCMake["Module CMakeLists.txt<br/>(common, io, filters, etc.)"]
        TestCMake["test/CMakeLists.txt<br/>Unit Tests"]
        DocCMake["doc/CMakeLists.txt<br/>Documentation"]
    end
    
    CMakeLists --> Options
    CMakeLists --> Targets
    CMakeLists --> Utils
    CMakeLists --> Verbosity
    
    CMakeLists --> SSE
    CMakeLists --> AVX
    CMakeLists --> Alignment
    CMakeLists --> CUDA
    
    CMakeLists --> Boost
    CMakeLists --> VTK
    CMakeLists --> Qt
    CMakeLists --> GL
    CMakeLists --> Libusb
    
    CMakeLists --> Config
    CMakeLists --> PCLConfig
    CMakeLists --> CPack
    CMakeLists --> AllInOne
    
    CMakeLists --> ModuleCMake
    CMakeLists --> TestCMake
    CMakeLists --> DocCMake
    
    Targets -.->|uses| Utils
    PCLConfig -.->|uses| Utils
```

**Key Components:**

| Component | Purpose | Location |
|-----------|---------|----------|
| **CMakeLists.txt** | Top-level build orchestration | Root directory |
| **pcl_targets.cmake** | Target creation macros | cmake/ |
| **pcl_options.cmake** | Configurable build options | cmake/ |
| **pcl_utils.cmake** | Utility functions (topological sort, etc.) | cmake/ |
| **pcl_pclconfig.cmake** | Generates PCLConfig.cmake for external projects | cmake/ |
| **pcl_cpack.cmake** | CPack packaging configuration | cmake/ |
| **Module CMakeLists.txt** | Per-module build definitions | Each module directory |

**Sources:** [CMakeLists.txt:38-96](), [cmake/pcl_targets.cmake:1-592](), [cmake/pcl_utils.cmake:1-464]()

---

## Build Configuration Flow

The build process follows a structured sequence from initialization through module compilation to package generation:

```mermaid
flowchart TD
    Start["cmake -B build"]
    
    subgraph "Initialization"
        Init1["Set C++ Standard (C++17)<br/>CMAKE_CXX_STANDARD=17"]
        Init2["Set Build Type<br/>Default: RelWithDebInfo"]
        Init3["Project Version<br/>PCL_VERSION=1.15.1.99"]
    end
    
    subgraph "Compiler Configuration"
        Compiler1["Detect Compiler<br/>GNUCXX/Clang/MSVC/MinGW"]
        Compiler2["Set Compiler Flags<br/>SSE_FLAGS, AVX_FLAGS"]
        Compiler3["Platform-Specific Flags<br/>Windows/Linux/macOS"]
    end
    
    subgraph "Feature Detection"
        Feature1["Check SSE Support<br/>PCL_CHECK_FOR_SSE()"]
        Feature2["Check AVX Support<br/>PCL_CHECK_FOR_AVX()"]
        Feature3["Check Memory Alignment<br/>_mm_malloc, posix_memalign"]
        Feature4["Check Atomic Operations<br/>libatomic requirement"]
    end
    
    subgraph "Dependency Resolution"
        Dep1["Find Required<br/>Boost, Eigen3, Threads"]
        Dep2["Find Optional<br/>VTK, FLANN, OpenNI, Qt"]
        Dep3["Find Hardware SDKs<br/>RealSense, Ensenso"]
        Dep4["Find Algorithms<br/>Qhull, CUDA, OpenMP"]
    end
    
    subgraph "Module Discovery"
        Module1["collect_subproject_directory_names()<br/>Scan for modules"]
        Module2["topological_sort()<br/>Resolve dependencies"]
        Module3["PCL_SUBSYS_DEPEND()<br/>Check requirements"]
        Module4["add_subdirectory()<br/>Include modules"]
    end
    
    subgraph "Configuration Generation"
        Gen1["Generate pcl_config.h<br/>Version, features, macros"]
        Gen2["Generate PCLConfig.cmake<br/>For external projects"]
        Gen3["Generate pkg-config<br/>.pc files"]
        Gen4["Setup CPack<br/>Installers"]
    end
    
    Build["cmake --build build<br/>Compile modules"]
    Install["cmake --install build<br/>Install libraries"]
    Package["cpack<br/>Create packages"]
    
    Start --> Init1
    Init1 --> Init2
    Init2 --> Init3
    
    Init3 --> Compiler1
    Compiler1 --> Compiler2
    Compiler2 --> Compiler3
    
    Compiler3 --> Feature1
    Feature1 --> Feature2
    Feature2 --> Feature3
    Feature3 --> Feature4
    
    Feature4 --> Dep1
    Dep1 --> Dep2
    Dep2 --> Dep3
    Dep3 --> Dep4
    
    Dep4 --> Module1
    Module1 --> Module2
    Module2 --> Module3
    Module3 --> Module4
    
    Module4 --> Gen1
    Gen1 --> Gen2
    Gen2 --> Gen3
    Gen3 --> Gen4
    
    Gen4 --> Build
    Build --> Install
    Install --> Package
```

**Key Configuration Variables:**

| Variable | Purpose | Set By |
|----------|---------|--------|
| `CMAKE_CXX_STANDARD` | Target C++ standard (17 by default) | [CMakeLists.txt:5]() |
| `PCL_VERSION` | Library version | [CMakeLists.txt:30]() |
| `PCL_SHARED_LIBS` | Build shared vs static libraries | [cmake/pcl_options.cmake:14]() |
| `PCL_LIB_TYPE` | Resolved library type (SHARED/STATIC) | [cmake/pcl_options.cmake:18-27]() |
| `SSE_FLAGS` | Compiler flags for SSE optimization | [cmake/pcl_find_sse.cmake:233]() |
| `PCL_SUBSYSTEMS` | List of available modules | [cmake/pcl_targets.cmake:614]() |

**Sources:** [CMakeLists.txt:1-30](), [CMakeLists.txt:94-125](), [CMakeLists.txt:306-453](), [CMakeLists.txt:498-505]()

---

## Target Creation System

PCL provides a set of macros for creating libraries, executables, and tests with consistent configuration:

```mermaid
graph TB
    subgraph "Subsystem Declaration"
        Option["PCL_SUBSYS_OPTION<br/>Define build option"]
        Depend["PCL_SUBSYS_DEPEND<br/>Declare dependencies"]
        Status["PCL_SET_SUBSYS_STATUS<br/>Track build status"]
    end
    
    subgraph "Target Creation Macros"
        AddLib["PCL_ADD_LIBRARY<br/>(name, COMPONENT, SOURCES)"]
        AddExe["PCL_ADD_EXECUTABLE<br/>(name, COMPONENT, SOURCES)"]
        AddTest["PCL_ADD_TEST<br/>(name, exename, FILES, LINK_WITH)"]
        AddExample["PCL_ADD_EXAMPLE<br/>(name, FILES, LINK_WITH)"]
        CudaLib["PCL_CUDA_ADD_LIBRARY<br/>(name, COMPONENT, SOURCES)"]
    end
    
    subgraph "Library Configuration"
        VersionInfo["PCL_ADD_VERSION_INFO<br/>Embed version.rc (MSVC)"]
        Includes["target_include_directories<br/>BUILD_INTERFACE + INSTALL_INTERFACE"]
        Features["target_compile_features<br/>PCL_CXX_COMPILE_FEATURES"]
        LinkLibs["target_link_libraries<br/>Threads, OpenMP, atomic"]
    end
    
    subgraph "Installation"
        InstallTargets["install(TARGETS)<br/>LIBRARY, ARCHIVE, RUNTIME"]
        InstallHeaders["PCL_ADD_INCLUDES<br/>Install headers"]
        InstallPkgConfig["PCL_MAKE_PKGCONFIG<br/>Generate .pc files"]
        InstallPDB["install PDB files<br/>(MSVC only)"]
    end
    
    Option --> Depend
    Depend --> Status
    
    Status --> AddLib
    Status --> AddExe
    Status --> AddTest
    Status --> AddExample
    Status --> CudaLib
    
    AddLib --> VersionInfo
    VersionInfo --> Includes
    Includes --> Features
    Features --> LinkLibs
    
    LinkLibs --> InstallTargets
    InstallTargets --> InstallHeaders
    InstallHeaders --> InstallPkgConfig
    InstallPkgConfig --> InstallPDB
```

### Library Creation Example

The `PCL_ADD_LIBRARY` macro wraps CMake's `add_library()` with PCL-specific configuration:

**Function Signature:**
```cmake
PCL_ADD_LIBRARY(name COMPONENT component SOURCES source_files...)
```

**Implementation Flow:**
1. Creates library target with `PCL_LIB_TYPE` (SHARED or STATIC)
2. Adds version information via `PCL_ADD_VERSION_INFO`
3. Sets C++ features via `target_compile_features(${name} PUBLIC ${PCL_CXX_COMPILE_FEATURES})`
4. Configures include directories for build and install interfaces
5. Links common dependencies: `Threads::Threads`, `OpenMP::OpenMP_CXX`, `${ATOMIC_LIBRARY}`
6. Sets SOVERSION to `${PCL_VERSION_MAJOR}.${PCL_VERSION_MINOR}`
7. Installs targets to appropriate directories

**Sources:** [cmake/pcl_targets.cmake:172-243]()

### Executable Creation Example

The `PCL_ADD_EXECUTABLE` macro creates executables with consistent settings:

**Function Signature:**
```cmake
PCL_ADD_EXECUTABLE(name COMPONENT component [BUNDLE] SOURCES source_files...)
```

**Key Features:**
- Supports macOS bundles with `BUNDLE` option and `VTK_USE_COCOA`
- Links to `Threads::Threads` automatically
- Sets debug/release output names on Windows/MSVC
- Organizes into "Tools" or "Apps" folders in IDEs
- Handles installation to `BIN_INSTALL_DIR`

**Sources:** [cmake/pcl_targets.cmake:310-356]()

### Test Creation Example

The `PCL_ADD_TEST` macro creates unit test executables:

**Function Signature:**
```cmake
PCL_ADD_TEST(test_name exe_name FILES source_files ARGUMENTS args LINK_WITH libraries)
```

**Configuration:**
- Creates executable with `add_executable()`
- Links to specified libraries and `${ATOMIC_LIBRARY}`
- Adds to CTest with `add_test(NAME ${name} COMMAND ${exename} ${ARGUMENTS})`
- Registers with `tests` target as dependency
- Organizes into "Tests" folder

**Sources:** [cmake/pcl_targets.cmake:408-440](), [test/CMakeLists.txt:11-41]()

---

## Subsystem Dependency Management

PCL uses a sophisticated dependency tracking system to ensure modules are built in the correct order and only when their dependencies are satisfied:

```mermaid
graph LR
    subgraph "Dependency Declaration"
        Declare["PCL_SUBSYS_DEPEND<br/>NAME, DEPS, EXT_DEPS, OPT_DEPS"]
        InternalDeps["PCL_SUBSYS_DEPS<br/>Internal module deps"]
        ExternalDeps["PCL_SUBSYS_EXT_DEPS<br/>Required external libs"]
        OptionalDeps["PCL_SUBSYS_OPT_DEPS<br/>Optional external libs"]
    end
    
    subgraph "Dependency Resolution"
        Check["Check Internal Deps<br/>PCL_GET_SUBSYS_STATUS"]
        CheckExt["Check External Deps<br/>${EXT_DEP}_FOUND"]
        Enable["PCL_ENABLE_DEPENDIES<br/>Enable dependencies"]
        Disable["PCL_DISABLE_DEPENDIES<br/>Disable dependents"]
    end
    
    subgraph "Topological Sort"
        Collect["collect_subproject_directory_names<br/>Find all modules"]
        Sort["topological_sort<br/>(PCL_MODULES_NAMES PCL_ _DEPENDS)"]
        Order["Sorted Build Order<br/>Dependencies first"]
    end
    
    subgraph "Build Execution"
        Iterate["foreach module in sorted order"]
        AddSubdir["add_subdirectory(module)"]
        BuildModule["Build module CMakeLists.txt"]
    end
    
    Declare --> InternalDeps
    Declare --> ExternalDeps
    Declare --> OptionalDeps
    
    InternalDeps --> Check
    ExternalDeps --> CheckExt
    
    Check --> Enable
    Check --> Disable
    CheckExt --> Enable
    CheckExt --> Disable
    
    Enable --> Collect
    Disable --> Collect
    
    Collect --> Sort
    Sort --> Order
    
    Order --> Iterate
    Iterate --> AddSubdir
    AddSubdir --> BuildModule
```

### Dependency Tracking Macros

**`PCL_SUBSYS_DEPEND`** - Declares dependencies for a subsystem:
```cmake
PCL_SUBSYS_DEPEND(variable
  NAME subsystem_name
  [PARENT_NAME parent_subsystem]
  DEPS internal_dependencies...
  EXT_DEPS external_dependencies...
  OPT_DEPS optional_dependencies...
)
```

**Implementation:**
- Stores dependencies in global maps: `PCL_SUBSYS_DEPS`, `PCL_SUBSYS_EXT_DEPS`, `PCL_SUBSYS_OPT_DEPS`
- Checks each internal dependency status via `PCL_GET_SUBSYS_STATUS`
- Checks each external dependency via `${EXT_DEP}_FOUND` variable
- Sets `${variable}` to FALSE and disables subsystem if dependencies not met

**Sources:** [cmake/pcl_targets.cmake:85-135]()

### Topological Sorting

The `topological_sort()` function ensures modules are built in dependency order:

**Algorithm:**
1. Takes list of module names and dependency prefix/suffix
2. Performs depth-first search to discover all dependencies
3. Outputs modules in reverse topological order (dependencies first)
4. Ensures module A is built before module B if B depends on A

**Usage in PCL:**
```cmake
collect_subproject_directory_names("${PCL_SOURCE_DIR}" "CMakeLists.txt" 
                                   PCL_MODULES_NAMES PCL_MODULES_DIRS doc)
topological_sort(PCL_MODULES_NAMES PCL_ _DEPENDS)
foreach(subdir ${PCL_MODULES_DIRS})
  add_subdirectory("${PCL_SOURCE_DIR}/${subdir}")
endforeach()
```

**Sources:** [cmake/pcl_utils.cmake:228-306](), [CMakeLists.txt:499-505]()

---

## Configuration File Generation

The build system generates multiple configuration files for use by PCL itself and external projects:

```mermaid
graph TB
    subgraph "Input Templates"
        ConfigH["pcl_config.h.in<br/>Feature macros template"]
        PCLConfigCMake["PCLConfig.cmake.in<br/>CMake config template"]
        VersionCMake["PCLConfigVersion.cmake.in<br/>Version check template"]
        PkgConfig["pkgconfig.cmake.in<br/>pkg-config template"]
    end
    
    subgraph "Build Variables"
        Version["PCL_VERSION_MAJOR/MINOR/PATCH"]
        Features["HAVE_OPENNI, HAVE_CUDA, etc."]
        SSEDefs["SSE_DEFINITIONS, SSE_FLAGS"]
        Components["PCLCONFIG_AVAILABLE_COMPONENTS"]
        Dependencies["PCLCONFIG_INTERNAL_DEPENDENCIES"]
    end
    
    subgraph "Generated Outputs"
        ConfigHOut["build/include/pcl/pcl_config.h<br/>C++ feature macros"]
        PCLConfigOut["build/PCLConfig.cmake<br/>find_package support"]
        VersionOut["build/PCLConfigVersion.cmake<br/>Version checking"]
        PkgConfigOut["build/pcl_*.pc<br/>pkg-config files"]
    end
    
    subgraph "Installation"
        InstallH["install/include/pcl-X.Y/pcl/pcl_config.h"]
        InstallCMake["install/share/pcl-X.Y/PCLConfig.cmake"]
        InstallPC["install/lib/pkgconfig/pcl_*.pc"]
    end
    
    ConfigH --> ConfigHOut
    PCLConfigCMake --> PCLConfigOut
    VersionCMake --> VersionOut
    PkgConfig --> PkgConfigOut
    
    Version --> ConfigHOut
    Features --> ConfigHOut
    SSEDefs --> ConfigHOut
    
    Version --> PCLConfigOut
    Components --> PCLConfigOut
    Dependencies --> PCLConfigOut
    
    ConfigHOut --> InstallH
    PCLConfigOut --> InstallCMake
    VersionOut --> InstallCMake
    PkgConfigOut --> InstallPC
```

### pcl_config.h Generation

The `pcl_config.h` header provides compile-time configuration macros:

**Key Macros Defined:**

| Macro | Purpose | Set By |
|-------|---------|--------|
| `PCL_MAJOR_VERSION` | Major version number | [pcl_config.h.in:13]() |
| `PCL_MINOR_VERSION` | Minor version number | [pcl_config.h.in:14]() |
| `PCL_VERSION` | Combined version number | [pcl_config.h.in:19-20]() |
| `PCL_INDEX_SIZE` | Size of index type in bits | [pcl_config.h.in:27-36]() |
| `PCL_INDEX_SIGNED` | Whether indices are signed | [pcl_config.h.in:25]() |
| `HAVE_OPENNI` | OpenNI support available | [pcl_config.h.in:40]() |
| `HAVE_CUDA` | CUDA support available | [pcl_config.h.in:46]() |
| `PCL_HAS_FLANN` | FLANN library available | [pcl_config.h.in:57]() |
| `HAVE_MM_MALLOC` | `_mm_malloc()` available | [pcl_config.h.in:62]() |

**Generation Process:**
```cmake
set(pcl_config_h_in "${CMAKE_CURRENT_SOURCE_DIR}/pcl_config.h.in")
set(pcl_config_h "${CMAKE_CURRENT_BINARY_DIR}/include/pcl/pcl_config.h")
configure_file("${pcl_config_h_in}" "${pcl_config_h}")
PCL_ADD_INCLUDES(common "" "${pcl_config_h}")
```

**Sources:** [pcl_config.h.in:1-112](), [CMakeLists.txt:492-496]()

### PCLConfig.cmake Generation

The `PCLConfig.cmake` file enables external projects to find and use PCL via `find_package(PCL)`:

**Key Functionality:**
- Defines available components via `PCLCONFIG_AVAILABLE_COMPONENTS`
- Provides dependency information via `pcl_<component>_int_dep` and `pcl_<component>_ext_dep`
- Exports compile definitions and options
- Creates imported targets for each PCL library
- Locates and validates PCL installation

**Component Discovery:**
```cmake
foreach(component ${PCL_TO_FIND_COMPONENTS})
  find_path(PCL_${COMPONENT}_INCLUDE_DIR ...)
  find_library(PCL_${COMPONENT}_LIBRARY ...)
  find_library(PCL_${COMPONENT}_LIBRARY_DEBUG ...)
  find_package_handle_standard_args(PCL_${COMPONENT} ...)
  add_library(pcl_${component} ${PCL_LIB_TYPE} IMPORTED)
  set_target_properties(pcl_${component} PROPERTIES ...)
endforeach()
```

**Sources:** [PCLConfig.cmake.in:1-712](), [cmake/pcl_pclconfig.cmake:1-105]()

### pkg-config File Generation

Each PCL module generates a `.pc` file for pkg-config support:

**Template Structure:**
```
prefix=@CMAKE_INSTALL_PREFIX@
libdir=${prefix}/@LIB_INSTALL_DIR@
includedir=${prefix}/include/pcl-@VERSION@

Name: @PKG_NAME@
Description: @PKG_DESC@
Version: @PCL_VERSION@
Requires: @PKG_EXTERNAL_DEPS@
Libs: -L${libdir} -l@PKG_NAME@ @PKG_LIBFLAGS@
Cflags: -I${includedir} @PKG_CFLAGS@
```

**Macro Usage:**
```cmake
PCL_MAKE_PKGCONFIG(pcl_common
  COMPONENT common
  DESC "Common PCL functionality"
  PCL_DEPS  # other PCL modules
  EXT_DEPS boost eigen3
)
```

**Sources:** [cmake/pkgconfig.cmake.in:1-13](), [cmake/pcl_targets.cmake:555-591]()

---

## Build Options

PCL provides numerous CMake options to customize the build configuration:

### Core Build Options

| Option | Default | Purpose |
|--------|---------|---------|
| `PCL_SHARED_LIBS` | ON | Build shared libraries instead of static |
| `PCL_ONLY_CORE_POINT_TYPES` | ON (MSVC/MinGW)<br/>OFF (others) | Precompile only core point types to reduce compile time |
| `PCL_NO_PRECOMPILE` | OFF | Disable all point type precompilation |
| `CMAKE_BUILD_TYPE` | RelWithDebInfo | Build configuration (Debug/Release/etc.) |
| `CMAKE_CXX_STANDARD` | 17 | Target C++ standard (14 or 17+) |

**Sources:** [cmake/pcl_options.cmake:14-32](), [cmake/pcl_options.cmake:57-67](), [CMakeLists.txt:5-28]()

### Optimization Options

| Option | Default | Purpose |
|--------|---------|---------|
| `PCL_ENABLE_SSE` | ON (x86)<br/>OFF (ARM) | Enable SSE optimizations |
| `PCL_ENABLE_AVX` | ON (x86)<br/>OFF (ARM) | Enable AVX optimizations |
| `PCL_ENABLE_MARCHNATIVE` | ON (Unix)<br/>OFF (Windows) | Use `-march=native` optimization |
| `CMAKE_MSVC_CODE_LINK_OPTIMIZATION` | ON | Enable MSVC `/GL` and `/LTCG` optimizations |
| `PCL_ENABLE_CCACHE` | OFF | Use compiler cache (ccache) |

**Sources:** [cmake/pcl_options.cmake:70-90](), [cmake/pcl_options.cmake:101-102]()

### Feature Options

| Option | Default | Purpose |
|--------|---------|---------|
| `WITH_CUDA` | TRUE | Build NVIDIA CUDA support |
| `WITH_OPENMP` | TRUE | Enable OpenMP parallelization |
| `WITH_VTK` | TRUE | Build VTK visualizations |
| `WITH_QT` | AUTO | Build Qt front-ends (AUTO/YES/QT6/QT5/NO) |
| `WITH_OPENGL` | TRUE | Support for OpenGL |
| `WITH_LIBUSB` | TRUE | Build USB RGBD camera drivers |
| `WITH_PCAP` | TRUE | PCAP support for Velodyne HDL driver |
| `WITH_PNG` | TRUE | PNG file support |
| `WITH_QHULL` | TRUE | Convex hull operations |
| `WITH_SYSTEM_ZLIB` | TRUE | Use system zlib |

**Sources:** [CMakeLists.txt:127-459]()

### Index Configuration

| Option | Default | Purpose |
|--------|---------|---------|
| `PCL_INDEX_SIZE` | -1 | Index size in bits: -1/8/16/32/64<br/>(-1 = default 32 for PCL ≥1.12) |
| `PCL_INDEX_SIGNED` | TRUE | Use signed indices |

These options affect the `pcl::index_t` type used throughout PCL for indexing point cloud data.

**Sources:** [cmake/pcl_options.cmake:110-119](), [pcl_config.h.in:24-36]()

### Dependency Library Type Options

| Option | Default | Purpose |
|--------|---------|---------|
| `PCL_ALLOW_BOTH_SHARED_AND_STATIC_DEPENDENCIES` | OFF | Allow mixed shared/static dependencies |
| `PCL_BUILD_WITH_BOOST_DYNAMIC_LINKING_WIN32` | OFF | Link Boost dynamically on Windows |
| `PCL_FLANN_REQUIRED_TYPE` | DONTCARE | Force FLANN library type (STATIC/SHARED) |
| `PCL_QHULL_REQUIRED_TYPE` | DONTCARE | Force Qhull library type (STATIC/SHARED) |
| `PCL_PREFER_BOOST_FILESYSTEM` | OFF | Use `boost::filesystem` over `std::filesystem` in C++17+ |

**Sources:** [cmake/pcl_options.cmake:11-49]()

### Development Options

| Option | Default | Purpose |
|--------|---------|---------|
| `PCL_WARNINGS_ARE_ERRORS` | OFF | Treat compiler warnings as errors |
| `CMAKE_TIMING_VERBOSE` | OFF | Display compilation timing |
| `WITH_DOCS` | OFF | Build Doxygen documentation |
| `PCL_DISABLE_GPU_TESTS` | OFF | Disable GPU tests in CI |
| `PCL_DISABLE_VISUALIZATION_TESTS` | OFF | Disable visualization tests in CI |
| `PCL_SYMBOL_VISIBILITY_HIDDEN` | OFF | Hide symbols by default (gcc/clang) |

**Sources:** [cmake/pcl_options.cmake:93-135](), [test/CMakeLists.txt:25-39]()

---

## Platform-Specific Configuration

### Windows (MSVC) Configuration

```cmake
if(MSVC)
  add_definitions("-DBOOST_ALL_NO_LIB -D_SCL_SECURE_NO_WARNINGS 
                   -D_CRT_SECURE_NO_WARNINGS -DNOMINMAX ${SSE_DEFINITIONS}")
  
  string(APPEND CMAKE_CXX_FLAGS " /fp:precise ${SSE_FLAGS} ${AVX_FLAGS}")
  string(APPEND CMAKE_CXX_FLAGS " /bigobj")  # Large object files
  
  # Disable specific warnings
  string(APPEND CMAKE_CXX_FLAGS " /wd4800 /wd4521 /wd4251 /wd4275 /wd4305 /wd4355")
  
  # Parallel compilation
  add_compile_options($<$<OR:$<COMPILE_LANGUAGE:C>,$<COMPILE_LANGUAGE:CXX>>:/MP>)
  
  # Link-time code generation
  if(CMAKE_MSVC_CODE_LINK_OPTIMIZATION AND PCL_USE_GLOBAL_OPTIMIZATION)
    string(APPEND CMAKE_CXX_FLAGS_RELEASE " /GL")
    string(APPEND CMAKE_SHARED_LINKER_FLAGS_RELEASE " /LTCG /OPT:REF")
  endif()
endif()
```

**Key Features:**
- `/bigobj` flag for large template instantiations
- `/MP` for parallel compilation using all CPU cores
- `/GL` and `/LTCG` for global optimization and link-time code generation
- Warning suppression for common Boost and PCL patterns

**Sources:** [CMakeLists.txt:165-225]()

### Linux/GCC Configuration

```cmake
if(CMAKE_COMPILER_IS_GNUCXX)
  if(CMAKE_CXX_COMPILER_VERSION VERSION_GREATER 7)
    string(APPEND CMAKE_CXX_FLAGS " -Wabi=18")
  else()
    string(APPEND CMAKE_CXX_FLAGS " -Wabi")
  endif()
  
  string(APPEND CMAKE_CXX_FLAGS " -Wall -Wextra -fno-strict-aliasing 
                                  ${SSE_FLAGS} ${AVX_FLAGS}")
  
  if(NOT CMAKE_SYSTEM_NAME STREQUAL "Darwin")
    set(CMAKE_SHARED_LINKER_FLAGS "-Wl,--as-needed")
  endif()
  
  # Windows-specific GCC flags
  if(WIN32 AND PCL_SHARED_LIBS)
    string(APPEND CMAKE_SHARED_LINKER_FLAGS 
           " -Wl,--export-all-symbols -Wl,--enable-auto-import")
  endif()
endif()
```

**Key Features:**
- `-Wall -Wextra` for comprehensive warnings
- `-fno-strict-aliasing` to prevent type-punning issues
- `-Wl,--as-needed` to avoid linking unused libraries
- ABI compatibility warnings for C++ standard library changes

**Sources:** [CMakeLists.txt:134-163]()

### macOS/Clang Configuration

```cmake
if(CMAKE_COMPILER_IS_CLANG)
  set(CMAKE_CXX_FLAGS "-ftemplate-depth=1024 -Wno-invalid-offsetof 
                       ${SSE_FLAGS} ${AVX_FLAGS}")
  
  if(APPLE AND WITH_CUDA AND CUDA_FOUND)
    string(APPEND CMAKE_CXX_FLAGS " -stdlib=libstdc++")
  endif()
  
  string(APPEND CMAKE_CXX_FLAGS " -Wall -Wextra")
  set(CLANG_LIBRARIES "stdc++")
endif()
```

**Key Features:**
- Increased template recursion depth (`-ftemplate-depth=1024`)
- `offsetof` warning suppression for PCL macros
- Special handling for CUDA on macOS (requires libstdc++)

**Sources:** [CMakeLists.txt:236-248]()

---

## Feature Detection

### SSE/AVX Detection

PCL automatically detects and enables SIMD instruction sets:

```mermaid
graph TD
    Start["PCL_CHECK_FOR_SSE()"]
    
    CheckNative["Check -march=native support"]
    
    SSE42["Test SSE 4.2<br/>_mm_cmpgt_epi64"]
    SSE41["Test SSE 4.1<br/>_mm_dp_ps"]
    SSSE3["Test SSSE3<br/>_mm_abs_epi32"]
    SSE3["Test SSE3<br/>_mm_hadd_pd"]
    SSE2["Test SSE2<br/>_mm_add_pd"]
    SSE["Test SSE<br/>_mm_add_ps"]
    
    SetFlags["Set SSE_FLAGS<br/>-msse4.2, -msse4.1, etc."]
    AddMarch["Add -march=native<br/>if available"]
    SetMFPMath["Add -mfpmath=sse"]
    
    Done["Export SSE_FLAGS"]
    
    Start --> CheckNative
    CheckNative --> SSE42
    
    SSE42 -->|Found| SetFlags
    SSE42 -->|Not Found| SSE41
    SSE41 -->|Found| SetFlags
    SSE41 -->|Not Found| SSSE3
    SSSE3 -->|Found| SetFlags
    SSSE3 -->|Not Found| SSE3
    SSE3 -->|Found| SetFlags
    SSE3 -->|Not Found| SSE2
    SSE2 -->|Found| SetFlags
    SSE2 -->|Not Found| SSE
    SSE -->|Found| SetFlags
    
    SetFlags --> AddMarch
    AddMarch --> SetMFPMath
    SetMFPMath --> Done
```

**Detection Method:**
- Uses `check_cxx_source_compiles()` with actual SIMD intrinsics
- Tests from highest (SSE 4.2) to lowest (SSE 1.0) instruction set
- Sets appropriate compiler flags (`-msse4.2`, etc.)
- Adds `-mfpmath=sse` for consistent floating-point precision across 32/64-bit

**MSVC Handling:**
- 64-bit: SSE2+ always available, defines `__SSE*__` macros
- 32-bit: Uses `/arch:SSE` or `/arch:SSE2` flags

**Sources:** [cmake/pcl_find_sse.cmake:1-237]()

### AVX Detection

Similar process for Advanced Vector Extensions:

```cmake
# Test AVX2
check_cxx_source_compiles("
  #include <immintrin.h>
  int main() {
    __m256i a = {0};
    a = _mm256_abs_epi16(a);
    return 0;
  }"
  HAVE_AVX2)

# Test AVX
check_cxx_source_compiles("
  #include <immintrin.h>
  int main() {
    __m256 a;
    a = _mm256_set1_ps(0);
    return 0;
  }"
  HAVE_AVX)
```

**Compiler Flags:**
- GCC/Clang: `-mavx` or `-mavx2`
- MSVC: `/arch:AVX` or `/arch:AVX2`

**Sources:** [cmake/pcl_find_avx.cmake:1-59]()

### Memory Alignment Detection

PCL checks for platform-specific aligned memory allocation functions:

```cmake
# Check for _mm_malloc (Intel/MSVC)
check_cxx_source_compiles("
  #if defined(__INTEL_COMPILER)
    #include <malloc.h>
  #else
    #include <mm_malloc.h>
  #endif
  int main() {
    void* mem = _mm_malloc(100, 16);
    return 0;
  }"
  HAVE_MM_MALLOC)

# Check for posix_memalign (POSIX)
check_cxx_source_compiles("
  #include <stdlib.h>
  int main() {
    void* mem;
    return posix_memalign(&mem, 16, 100);
  }"
  HAVE_POSIX_MEMALIGN)
```

Results are exposed via macros in `pcl_config.h` and used by PCL's memory allocators.

**Sources:** [cmake/pcl_alignment.cmake:1-31](), [pcl_config.h.in:61-62]()

---

## Packaging System

PCL uses CPack to generate platform-specific installers:

```mermaid
graph TB
    subgraph "Package Configuration"
        CPackCfg["pcl_cpack.cmake<br/>Detect generators"]
        Components["PCLCONFIG_AVAILABLE_COMPONENTS<br/>Module list"]
        Options["cpack_options.cmake.in<br/>Installer options"]
    end
    
    subgraph "Platform-Specific Generators"
        DEB["DEB (Debian/Ubuntu)<br/>dpkg detected"]
        NSIS["NSIS (Windows)<br/>Installer UI"]
        PackageMaker["PackageMaker (macOS)<br/>Legacy installer"]
    end
    
    subgraph "All-in-One Installer (Windows)"
        AIO["BUILD_all_in_one_installer"]
        Copy3rdParty["Copy Boost, VTK, Eigen3, Qhull<br/>to 3rdParty/"]
        DownloadOpenNI["Download OpenNI MSI"]
        DownloadRealSense["Download RealSense2"]
    end
    
    subgraph "Component Groups"
        PCLGroup["PCL Group<br/>pcl_common, pcl_io, etc."]
        ThirdPartyGroup["3rdParty Group<br/>Boost, VTK, etc."]
        ConfigGroup["PCLConfig<br/>CMake scripts"]
        DocGroup["Documentation<br/>API docs, tutorials"]
    end
    
    subgraph "CPack Execution"
        Generate["cpack -G GENERATOR"]
        DEB_Output["PCL-X.Y.Z.deb"]
        NSIS_Output["PCL-X.Y.Z-msvcYYYY-win64.exe"]
        TGZ_Output["PCL-X.Y.Z.tar.gz"]
    end
    
    CPackCfg --> DEB
    CPackCfg --> NSIS
    CPackCfg --> PackageMaker
    
    Components --> PCLGroup
    Components --> ConfigGroup
    
    NSIS --> AIO
    AIO --> Copy3rdParty
    AIO --> DownloadOpenNI
    AIO --> DownloadRealSense
    
    Copy3rdParty --> ThirdPartyGroup
    
    PCLGroup --> Generate
    ThirdPartyGroup --> Generate
    ConfigGroup --> Generate
    DocGroup --> Generate
    
    Generate --> DEB_Output
    Generate --> NSIS_Output
    Generate --> TGZ_Output
```

### CPack Component Organization

Each PCL subsystem and its dependencies are organized into components:

```cmake
# Per-subsystem components
foreach(_ss ${PCL_SUBSYSTEMS})
  PCL_GET_SUBSYS_STATUS(_status ${_ss})
  if(_status)
    # Component: pcl_<subsystem>
    set(CPACK_COMPONENT_PCL_${SUBSYS}_DISPLAY_NAME "${_ss}")
    set(CPACK_COMPONENT_PCL_${SUBSYS}_DESCRIPTION "${_desc}")
    set(CPACK_COMPONENT_PCL_${SUBSYS}_DEPENDS ${_deps})
    set(CPACK_COMPONENT_PCL_${SUBSYS}_GROUP "PCL")
  endif()
endforeach()

# Additional components
set(CPACK_COMPONENT_PCLCONFIG_GROUP "PCL")
set(CPACK_COMPONENT_DOC_GROUP "PCL")
```

**Component Groups:**
| Group | Components | Purpose |
|-------|-----------|---------|
| **PCL** | pcl_common, pcl_io, pcl_filters, etc. | Core library modules |
| **PCLConfig** | pclconfig | CMake configuration scripts |
| **Documentation** | doc | API docs and tutorials |
| **ThirdParty** | Boost, VTK, Eigen3, Qhull | Bundled dependencies (all-in-one only) |

**Sources:** [cmake/pcl_cpack.cmake:1-147](), [cmake/cpack_options.cmake.in:1-50]()

### Platform-Specific Package Features

#### Windows NSIS Installer

```cmake
if(WIN32)
  list(APPEND CPACK_GENERATOR "NSIS")
  set(CPACK_NSIS_PACKAGE_NAME "${PROJECT_NAME}-${PCL_VERSION_PRETTY}")
  set(CPACK_NSIS_DISPLAY_NAME "PCL ${PCL_VERSION_PRETTY}")
  set(CPACK_NSIS_MUI_ICON "cmake/images/pcl.ico")
  set(CPACK_NSIS_MODIFY_PATH ON)  # Add to PATH
  set(CPACK_PACKAGE_EXECUTABLES @PCL_EXECUTABLES@)
  set(CPACK_NSIS_MENU_LINKS
    "share/doc/pcl-X.Y/tutorials/html/index.html" "Tutorials"
    "share/doc/pcl-X.Y/html/pcl-X.Y.chm" "Documentation"
    "http://www.pointclouds.org" "PCL Website")
endif()
```

**Features:**
- GUI installer with start menu shortcuts
- Automatic PATH modification
- Bundled documentation links
- Optional 3rd-party library installation

**Sources:** [cmake/pcl_cpack.cmake:27-56](), [cmake/cpack_options.cmake.in:10-32]()

#### Linux DEB Package

```cmake
if("${CMAKE_SYSTEM}" MATCHES "Linux")
  find_program(DPKG_PROGRAM dpkg)
  if(EXISTS ${DPKG_PROGRAM})
    list(APPEND CPACK_GENERATOR "DEB")
    set(CPACK_DEBIAN_PACKAGE_SHLIBDEPS ON)  # Auto-detect dependencies
  endif()
endif()
```

**Features:**
- Automatic shared library dependency detection
- Standard Debian package structure
- Compatible with `apt` package manager

**Sources:** [cmake/pcl_cpack.cmake:18-24](), [cmake/cpack_options.cmake.in:34-41]()

### All-in-One Installer

The all-in-one installer bundles PCL with all dependencies:

```cmake
option(BUILD_all_in_one_installer "Build an all-in-one NSIS installer" OFF)

if(BUILD_all_in_one_installer)
  # Copy Boost
  install(DIRECTORY "${BOOST_ROOT}/"
          DESTINATION 3rdParty/Boost
          COMPONENT Boost)
  
  # Copy VTK
  install(DIRECTORY "${VTK_ROOT}/"
          DESTINATION 3rdParty/VTK
          COMPONENT VTK)
  
  # Copy Eigen3 (special handling for paths)
  install(DIRECTORY "${Eigen3_DIR}/"
          DESTINATION 3rdParty/Eigen3${DESTINATION_EIGEN3_DIR}
          COMPONENT Eigen3)
  
  # Download and install OpenNI MSI
  file(DOWNLOAD ${OPENNI_URL} "${CMAKE_CURRENT_BINARY_DIR}/${OPENNI_PACKAGE}")
  install(FILES "${CMAKE_CURRENT_BINARY_DIR}/${OPENNI_PACKAGE}"
          DESTINATION 3rdParty/OpenNI
          COMPONENT OpenNI)
endif()
```

**Bundle Contents:**
- Boost 1.71.0+
- Eigen3
- VTK
- FLANN
- Qhull
- OpenNI 1.5.4 (downloaded)
- OpenNI2 2.2 (downloaded)
- RealSense2 SDK (optional)

**Sources:** [cmake/pcl_all_in_one_installer.cmake:1-198]()

---

## Build Workflow Summary

### Complete Build Process

```bash
# 1. Configure
cmake -B build -S . \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo \
  -DPCL_SHARED_LIBS=ON \
  -DWITH_VTK=ON \
  -DWITH_CUDA=OFF

# 2. Build
cmake --build build --parallel

# 3. Test
cd build && ctest --output-on-failure

# 4. Install
cmake --install build --prefix /usr/local

# 5. Package
cd build && cpack -G DEB
```

### Key Build Artifacts

| Artifact | Location | Purpose |
|----------|----------|---------|
| Libraries | `build/lib/` | Compiled `.so`/`.dll`/`.a` files |
| Executables | `build/bin/` | Tools and applications |
| Headers | `build/include/pcl/` | Generated headers (pcl_config.h) |
| PCLConfig.cmake | `build/PCLConfig.cmake` | CMake package config |
| pkg-config files | `build/lib/pkgconfig/` | `.pc` files for each module |
| Packages | `build/PCL-*.deb/exe/tar.gz` | Installable packages |

**Sources:** [CMakeLists.txt:260-277](), [cmake/pcl_pclconfig.cmake:96-104]()

---

## Utility Functions and Macros

PCL provides numerous utility functions in `pcl_utils.cmake`:

### Key Utilities

| Function | Purpose |
|----------|---------|
| `topological_sort(LIST PREFIX SUFFIX)` | Sort modules by dependency order |
| `LIST_TO_STRING(_string _list)` | Convert list to space-separated string |
| `FILTER_LIST(_list _pattern _output)` | Filter list by regex |
| `SET_IN_GLOBAL_MAP(_map _key _value)` | Store key-value in cached map |
| `GET_IN_MAP(_dest _map _key)` | Retrieve value from map |
| `DISSECT_VERSION()` | Parse version into major/minor/patch |
| `GET_OS_INFO()` | Detect OS and architecture |
| `SET_INSTALL_DIRS()` | Configure installation directories |
| `check_if_ide(_out)` | Detect if generator is IDE (Xcode, VS) |

### Example: Map-Based Storage

PCL uses maps to track subsystem status and dependencies:

```cmake
# Store subsystem status
SET_IN_GLOBAL_MAP(PCL_SUBSYS_STATUS common TRUE)
SET_IN_GLOBAL_MAP(PCL_SUBSYS_STATUS io TRUE)

# Store subsystem dependencies
SET_IN_GLOBAL_MAP(PCL_SUBSYS_DEPS io "common;octree")

# Retrieve status
GET_IN_MAP(_status PCL_SUBSYS_STATUS common)
if(_status)
  message("common is enabled")
endif()
```

The map is implemented using CMake cached variables with namespaced keys:
```cmake
macro(SET_IN_GLOBAL_MAP _map _key _value)
  set("${_map}_${_key}" "${_value}" CACHE INTERNAL "Map value" FORCE)
endmacro()

macro(GET_IN_MAP _dest _map _key)
  set(${_dest} ${${_map}_${_key}})
endmacro()
```

**Sources:** [cmake/pcl_utils.cmake:163-185](), [cmake/pcl_targets.cmake:598-720]()

---

## Integration with External Projects

### Using PCL via find_package()

External projects integrate PCL using CMake's `find_package()`:

```cmake
# Find all PCL modules
find_package(PCL 1.12 REQUIRED)

# Or find specific components
find_package(PCL 1.12 REQUIRED COMPONENTS common io filters)

# Link to PCL
target_link_libraries(my_app ${PCL_LIBRARIES})

# Or link specific modules
target_link_libraries(my_app pcl_common pcl_io pcl_filters)
```

### Variables Set by PCLConfig.cmake

| Variable | Content |
|----------|---------|
| `PCL_FOUND` | TRUE if PCL found |
| `PCL_VERSION` | Version string (e.g., "1.15.1") |
| `PCL_INCLUDE_DIRS` | Include directories |
| `PCL_LIBRARY_DIRS` | Library directories |
| `PCL_LIBRARIES` | All found PCL libraries |
| `PCL_DEFINITIONS` | Compile definitions |
| `PCL_COMPILE_OPTIONS` | Compile options (SSE/AVX flags) |
| `PCL_<COMPONENT>_FOUND` | TRUE if specific component found |
| `PCL_<COMPONENT>_LIBRARIES` | Libraries for specific component |

### Imported Targets

PCLConfig.cmake creates imported targets for each module:

```cmake
# Each module becomes an IMPORTED target
add_library(pcl_common SHARED IMPORTED)
set_target_properties(pcl_common PROPERTIES
  IMPORTED_LOCATION "${PCL_COMMON_LIBRARY}"
  IMPORTED_LOCATION_DEBUG "${PCL_COMMON_LIBRARY_DEBUG}"
  INTERFACE_INCLUDE_DIRECTORIES "${PCL_COMMON_INCLUDE_DIRS}"
  INTERFACE_COMPILE_DEFINITIONS "${definitions}"
  INTERFACE_COMPILE_OPTIONS "${PCL_COMPILE_OPTIONS}"
  INTERFACE_LINK_LIBRARIES "${PCL_COMMON_LINK_LIBRARIES}")
```

**Modern CMake Usage:**
```cmake
# Target-based approach (recommended)
target_link_libraries(my_app PRIVATE pcl_common pcl_io)
# Automatically propagates include dirs, definitions, and link libraries
```

**Sources:** [PCLConfig.cmake.in:634-683]()

---

## Key Source File Reference

| File | Primary Responsibility |
|------|----------------------|
| [CMakeLists.txt:1-530]() | Top-level build orchestration, compiler setup, dependency finding |
| [cmake/pcl_targets.cmake:1-855]() | Macros for creating libraries, executables, tests |
| [cmake/pcl_options.cmake:1-136]() | User-configurable build options |
| [cmake/pcl_utils.cmake:1-464]() | Utility functions (topological sort, maps, etc.) |
| [cmake/pcl_find_boost.cmake:1-34]() | Boost dependency configuration |
| [cmake/pcl_find_sse.cmake:1-237]() | SSE instruction set detection |
| [cmake/pcl_find_avx.cmake:1-59]() | AVX instruction set detection |
| [cmake/pcl_alignment.cmake:1-31]() | Memory alignment function detection |
| [cmake/pcl_pclconfig.cmake:1-105]() | PCLConfig.cmake generation logic |
| [cmake/pcl_cpack.cmake:1-147]() | CPack packaging configuration |
| [cmake/pcl_all_in_one_installer.cmake:1-198]() | All-in-one installer with bundled dependencies |
| [PCLConfig.cmake.in:1-712]() | Template for find_package() support |
| [pcl_config.h.in:1-112]() | Template for compile-time configuration header |
| [test/CMakeLists.txt:1-65]() | Test infrastructure and CTest integration |

---

