<!-- source: DeepWiki mcp.deepwiki.com · repo simgrid/simgrid · page 2 Build System · fetched 2026-11-22 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [docs/source/Doxyfile](docs/source/Doxyfile)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [examples/java/CMakeLists.txt](examples/java/CMakeLists.txt)
- [include/xbt/base.h](include/xbt/base.h)
- [src/bindings/java/org/simgrid/s4u/Activity.java](src/bindings/java/org/simgrid/s4u/Activity.java)
- [src/bindings/java/org/simgrid/s4u/Actor.java](src/bindings/java/org/simgrid/s4u/Actor.java)
- [src/bindings/java/org/simgrid/s4u/Comm.java](src/bindings/java/org/simgrid/s4u/Comm.java)
- [src/bindings/java/org/simgrid/s4u/Disk.java](src/bindings/java/org/simgrid/s4u/Disk.java)
- [src/bindings/java/org/simgrid/s4u/Engine.java](src/bindings/java/org/simgrid/s4u/Engine.java)
- [src/bindings/java/org/simgrid/s4u/Exec.java](src/bindings/java/org/simgrid/s4u/Exec.java)
- [src/bindings/java/org/simgrid/s4u/Host.java](src/bindings/java/org/simgrid/s4u/Host.java)
- [src/bindings/java/org/simgrid/s4u/Io.java](src/bindings/java/org/simgrid/s4u/Io.java)
- [src/bindings/java/org/simgrid/s4u/NetZone.java](src/bindings/java/org/simgrid/s4u/NetZone.java)
- [src/bindings/java/org/simgrid/s4u/simgridJNI.java](src/bindings/java/org/simgrid/s4u/simgridJNI.java)
- [src/bindings/java/simgrid-java.cpp](src/bindings/java/simgrid-java.cpp)
- [teshsuite/smpi/mpich3-test/f77/testlist](teshsuite/smpi/mpich3-test/f77/testlist)
- [teshsuite/smpi/mpich3-test/f90/testlist](teshsuite/smpi/mpich3-test/f90/testlist)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/address_sanitizer.supp](tools/address_sanitizer.supp)
- [tools/cmake/DefinePackages.cmake](tools/cmake/DefinePackages.cmake)
- [tools/cmake/Option.cmake](tools/cmake/Option.cmake)
- [tools/cmake/Tests.cmake](tools/cmake/Tests.cmake)
- [tools/jenkins/Coverage.sh](tools/jenkins/Coverage.sh)
- [tools/jenkins/DynamicAnalysis.sh](tools/jenkins/DynamicAnalysis.sh)
- [tools/jenkins/Flags.sh](tools/jenkins/Flags.sh)
- [tools/jenkins/Sanitizers.sh](tools/jenkins/Sanitizers.sh)
- [tools/jenkins/build.sh](tools/jenkins/build.sh)
- [tools/jenkins/project_description.sh](tools/jenkins/project_description.sh)
- [tools/tesh/catch-timeout-output.tesh](tools/tesh/catch-timeout-output.tesh)
- [tools/tesh/tesh.py](tools/tesh/tesh.py)
- [tools/thread_sanitizer.supp](tools/thread_sanitizer.supp)

</details>



## Purpose and Scope
This document explains the build system architecture used by SimGrid, focusing on the CMake-based infrastructure, package organization, build options, and testing framework. It covers how the codebase is organized and built, but not the installation or configuration processes (see [Installation and Configuration](#1.2) for those details).

## Overview
SimGrid utilizes CMake as its build system generator, which enables cross-platform builds and configuration management. The build system handles:

1. Configuration and automatic detection of dependencies
2. Organization of source code into logical packages
3. Compilation of the SimGrid library with various optional features
4. Building examples and tests
5. Testing via CTest and the custom Tesh test runner
6. Generating documentation and distributable packages
7. Installation of the library, headers, and tools

### Build System Architecture

```mermaid
graph TD
    subgraph "User Inputs"
        SRC["Source Code"]
        OPT["Build Options"]
        DEP["External Dependencies"]
    end
    
    subgraph "Build System Core"
        CMAKE["CMake Configuration"]
        PKG["Package Definitions"]
        FLAGS["Compiler Flags"]
    end
    
    subgraph "Output Artifacts"
        LIB["SimGrid Library"]
        EXE["Examples & Tools"]
        TST["Test Suite"]
        DOC["Documentation"]
    end
    
    SRC --> CMAKE
    OPT --> CMAKE
    DEP --> CMAKE
    
    CMAKE --> PKG
    CMAKE --> FLAGS
    
    PKG --> LIB
    FLAGS --> LIB
    
    LIB --> EXE
    LIB --> TST
    CMAKE --> DOC
```

Sources:
- [tools/cmake/DefinePackages.cmake]()
- [tools/jenkins/build.sh]()
- [CMakeLists.txt]()

## CMake Configuration

The build system is organized around several key CMake files:

| File | Purpose |
|------|---------|
| `CMakeLists.txt` | Main configuration file |
| `tools/cmake/DefinePackages.cmake` | Defines source packages |
| `tools/cmake/Option.cmake` | Defines build options |
| `tools/cmake/Flags.cmake` | Sets up compiler flags |
| `tools/cmake/Tests.cmake` | Configures test infrastructure |
| `tools/cmake/MakeLib.cmake` | Library build helpers |

### Directory Structure

The build system follows a standard CMake out-of-source build approach:

```
simgrid/
├── CMakeLists.txt        # Main CMake file
├── include/              # Public headers
├── src/                  # Source code
├── examples/             # Example programs
├── teshsuite/            # Test suite
├── tools/
│   └── cmake/            # CMake modules and configuration
└── build/                # Build directory (created during build)
```

### Basic Build Process

```mermaid
flowchart TD
    A["mkdir build"] --> B["cd build"]
    B --> C["cmake .."]
    C --> D["make -j$(nproc)"]
    D --> E["make test"]
    E --> F["make install"]
```

Sources:
- [tools/jenkins/build.sh]()
- [tools/cmake/DefinePackages.cmake]()
- [tools/cmake/Option.cmake]()

## Package Organization

SimGrid's source code is organized into logical packages, defined in `tools/cmake/DefinePackages.cmake`. This organization helps manage the complex codebase and enables conditional compilation of features.

### Main Source Packages

```mermaid
graph TD
    subgraph "SimGrid Library Components"
        XBT["XBT: Core Toolbox"]
        KERNEL["Kernel: Simulation Engine"]
        S4U["S4U: User API"]
        SIMGRID["SimGrid: Core"]
        PLUGINS["Plugins: Optional Features"]
        SMPI["SMPI: MPI Simulation"]
        MC["MC: Model Checking"]
        TRACING["Tracing: Visualization"]
        DAG["DAG: Directed Acyclic Graphs"]
    end
    
    XBT --> KERNEL
    KERNEL --> S4U
    KERNEL --> SMPI
    KERNEL --> MC
    S4U --> SIMGRID
    TRACING --> SIMGRID
    DAG --> SIMGRID
    PLUGINS --> SIMGRID
```

### Package Definition Example

In `DefinePackages.cmake`, packages are defined as CMake lists of source files. For example:

```cmake
set(XBT_SRC
  src/xbt/OsSemaphore.hpp
  src/xbt/PropertyHolder.cpp
  src/xbt/backtrace.cpp
  # ... more files
)

set(KERNEL_SRC
  src/kernel/EngineImpl.cpp
  src/kernel/EngineImpl.hpp
  # ... more files
)
```

These package definitions are then combined to build the SimGrid library:

```cmake
set(simgrid_sources
  ${S4U_SRC}
  ${SIMGRID_SRC}
  ${MC_SRC_BASE}
  ${KERNEL_SRC}
  ${TRACING_SRC}
  ${XBT_SRC}
  ${PLUGINS_SRC}
  ${DAG_SRC}
)
```

Sources:
- [tools/cmake/DefinePackages.cmake:1-54]()
- [tools/cmake/DefinePackages.cmake:734-744]()

## Build Options

SimGrid provides many build options to customize the build process. These options can be specified using the `-D` flag with CMake.

### Core Options

| Option | Default | Description |
|--------|---------|-------------|
| `enable_compile_optimizations` | ON | Enable compiler optimizations |
| `enable_compile_warnings` | OFF | Treat warnings as errors |
| `enable_debug` | ON | Include debug symbols and messages |
| `enable_lto` | ON | Enable Link Time Optimization |
| `enable_mallocators` | ON | Enable memory allocation optimizations |

### Feature Options

| Option | Default | Description |
|--------|---------|-------------|
| `enable_model-checking` | ON | Build with model-checking support |
| `enable_smpi` | ON | Build SMPI for MPI application simulation |
| `enable_ns3` | OFF | Enable NS3 network simulator integration |
| `enable_java` | AUTO | Build Java bindings |
| `enable_python` | AUTO | Build Python bindings |
| `enable_documentation` | OFF | Build documentation |

### Example CMake Command

```bash
cmake -Denable_documentation=OFF \
      -Denable_compile_optimizations=ON \
      -Denable_compile_warnings=ON \
      -Denable_mallocators=ON \
      -Denable_smpi=ON \
      -Denable_ns3=OFF \
      -DCMAKE_INSTALL_PREFIX=/opt/simgrid \
      ..
```

Sources:
- [tools/cmake/Option.cmake]()
- [tools/jenkins/build.sh:217-232]()

## Conditional Compilation

The build system uses CMake's conditional logic to include or exclude features based on build options and available dependencies.

### Feature Detection and Integration

```mermaid
flowchart TD
    CMAKE["CMake Configuration"] --> CHECK["Check Dependencies"]
    CHECK --> JAVA{"Java Available?"}
    CHECK --> PYTHON{"Python Available?"}
    CHECK --> NS3{"NS3 Available?"}
    CHECK --> EIGEN{"Eigen3 Available?"}
    
    JAVA -->|Yes| JAVABIND["Enable Java Bindings"]
    JAVA -->|No| NOJAVABIND["Disable Java Bindings"]
    
    PYTHON -->|Yes| PYBIND["Enable Python Bindings"]
    PYTHON -->|No| NOPYBIND["Disable Python Bindings"]
    
    NS3 -->|Yes| NS3INT["Enable NS3 Integration"]
    NS3 -->|No| NONS3["Disable NS3 Integration"]
    
    EIGEN -->|Yes| EIGENLMM["Enable BMF LMM Solver"]
    EIGEN -->|No| NOEIGEN["Disable BMF LMM Solver"]
```

### Conditional Build Example

The build system conditionally includes components based on detected features:

```cmake
if(SIMGRID_HAVE_NS3)
  set(simgrid_sources ${simgrid_sources} ${NS3_SRC})
else()
  set(EXTRA_DIST ${EXTRA_DIST} include/simgrid/plugins/ns3.hpp)
endif()

if(Eigen3_FOUND)
  set(KERNEL_SRC
    ${KERNEL_SRC}
    src/kernel/lmm/bmf.cpp
    src/kernel/lmm/bmf.hpp)
else()
  set(EXTRA_DIST
    ${EXTRA_DIST}
    src/kernel/lmm/bmf.cpp
    src/kernel/lmm/bmf.hpp)
endif()
```

Sources:
- [tools/cmake/DefinePackages.cmake:754-760]()
- [tools/cmake/DefinePackages.cmake:393-403]()
- [tools/jenkins/build.sh:159-173]()

## Testing Infrastructure

SimGrid has a comprehensive testing infrastructure based on CTest (CMake's testing framework) and Tesh (a custom Testing Shell).

### Testing Architecture

```mermaid
graph TD
    subgraph "Testing Infrastructure"
        CTEST["CTest Framework"]
        TESH["Tesh Test Runner"]
        TESTS["Test Cases"]
    end
    
    subgraph "CI Integration"
        JENKINS["Jenkins CI"]
        VALGRIND["Valgrind Memory Checker"]
        SANITIZERS["Address/Thread Sanitizers"]
    end
    
    TESTS --> TESH
    TESH --> CTEST
    CTEST --> JENKINS
    JENKINS --> VALGRIND
    JENKINS --> SANITIZERS
```

### Tesh (Testing Shell)

Tesh is a custom testing shell that verifies program outputs against expected results. It handles complex test scenarios with input/output redirection, environment variables, and timeout management.

A typical `.tesh` file contains:

```
# Test description
! output sort
$ ./myprogram --some-args
> Expected output line 1
> Expected output line 2
```

### CTest Integration

SimGrid uses CMake's CTest to orchestrate test execution:

```cmake
ADD_TESH(test_name --setenv LD_LIBRARY_PATH=${CMAKE_BINARY_DIR}/lib test_file.tesh)
```

More complex test setup includes factory-specific testing:

```cmake
ADD_TESH_FACTORIES(test_name "thread;boost;raw" --setenv var=value test_file.tesh)
```

Sources:
- [tools/cmake/Tests.cmake]()
- [tools/tesh/tesh.py]()
- [tools/jenkins/build.sh:242-243]()

## Language Bindings

SimGrid supports bindings for Java and Python, which have special build considerations.

### Java Bindings

```mermaid
graph TD
    JNI["JNI Interface\n(simgrid-java.cpp)"] --> JAVACLASSES["Java Classes\n(s4u.*.java)"]
    SIMGRID["LibSimGrid\n(libsimgrid.so)"] --> JNI
    JAVACLASSES --> JAR["simgrid.jar"]
    JNI --> JNILIB["Java Native Library"]
```

The Java bindings use JNI to integrate with SimGrid. The build process:

1. Compiles the JNI interface code in `src/bindings/java/simgrid-java.cpp`
2. Compiles Java classes from `src/bindings/java/org/simgrid/s4u/*.java`
3. Creates a JAR file with all compiled classes
4. Optionally bundles native libraries in the JAR (`enable_lib_in_jar`)

### Python Bindings

The Python bindings use pybind11 to interface with SimGrid. The build system:

1. Detects Python and required dependencies
2. Compiles the binding code in `src/bindings/python/`
3. Creates a loadable Python module

Sources:
- [examples/java/CMakeLists.txt]()
- [src/bindings/java/simgrid-java.cpp:1-45]()
- [src/bindings/java/org/simgrid/s4u/simgridJNI.java]()

## Continuous Integration

SimGrid uses Jenkins for continuous integration, with several build configurations:

### CI Build Matrix

| Build Type | Description |
|------------|-------------|
| Debug | Debug build with assertions enabled |
| ModelChecker | Build with model-checking enabled |
| Release | Optimized build for performance |
| DynamicAnalysis | Build with memory checkers/sanitizers |

### CI Build Process

```mermaid
flowchart TD
    CHECKOUT["Checkout Code"] --> CONFIGURE["Configure with CMake"]
    CONFIGURE --> BUILD["Build SimGrid"]
    BUILD --> TESTS["Run Tests"]
    TESTS --> ANALYZE["Analyze Results"]
    
    subgraph "Analysis Tools"
        MEMCHECK["Memory Check"]
        COVERAGE["Code Coverage"]
        SANITIZERS["Sanitizers"]
    end
    
    TESTS --> MEMCHECK
    TESTS --> COVERAGE
    TESTS --> SANITIZERS
```

Sources:
- [tools/jenkins/build.sh]()
- [tools/jenkins/Coverage.sh]()
- [tools/jenkins/DynamicAnalysis.sh]()
- [tools/jenkins/Sanitizers.sh]()

## Cross-Platform Support

SimGrid's build system supports multiple platforms:

### Platform-Specific Adaptations

```mermaid
graph TD
    CMAKE["CMake"] --> DETECT["Detect Platform"]
    
    DETECT --> LINUX["Linux"]
    DETECT --> MACOS["macOS"]
    DETECT --> WINDOWS["Windows"]
    DETECT --> BSD["BSD"]
    
    LINUX --> LINUXADAPT["Linux Adaptations"]
    MACOS --> MACOSADAPT["macOS Adaptations"]
    WINDOWS --> WINDOWSADAPT["Windows Adaptations"]
    BSD --> BSDADAPT["BSD Adaptations"]
    
    subgraph "Platform Differences"
        LINUXADAPT --> LINUXENV["Set Linux Environment"]
        MACOSADAPT --> MACOSENV["DYLD_LIBRARY_PATH"]
        WINDOWSADAPT --> WINDOWSENV["MSVC Configuration"]
    end
```

The build system handles platform differences:

- Library naming conventions (.so, .dylib, .dll)
- Path separators
- Compiler flags
- Library path environment variables

Sources:
- [tools/jenkins/build.sh:50-101]()
- [examples/java/CMakeLists.txt:52-56]()

## Common Build Tasks

### Building SimGrid Library

```bash
mkdir -p build && cd build
cmake ..
make -j$(nproc)
```

### Building with Specific Options

```bash
cmake -Denable_documentation=OFF \
      -Denable_java=ON \
      -Denable_smpi=ON \
      ..
make -j$(nproc)
```

### Running Tests

```bash
make test       # Run all tests
ctest -R smpi   # Run only SMPI tests
```

### Installing SimGrid

```bash
make install
```

Sources:
- [tools/jenkins/build.sh]()

## Package Generation and Distribution

SimGrid can generate distributable packages through CMake. The process includes:

1. Setting version information
2. Defining install targets
3. Generating package configuration

For source distributions:

```bash
make dist       # Create source tarball
```

Sources:
- [tools/cmake/DefinePackages.cmake]()
- [MANIFEST.in]()

## Conclusion

SimGrid's build system provides a flexible and powerful framework for configuring, building, and testing the simulation framework. Its CMake-based approach ensures cross-platform compatibility while supporting a wide range of optional features and language bindings.

Key strengths of the build system include:
- Modular organization of source code into logical packages
- Extensive configuration options
- Comprehensive testing infrastructure
- Cross-platform support
- Continuous integration pipeline

For installation and configuration details, refer to [Installation and Configuration](#1.2).

---

