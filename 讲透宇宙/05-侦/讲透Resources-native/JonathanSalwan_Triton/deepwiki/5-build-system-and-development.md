<!-- source: DeepWiki mcp.deepwiki.com · repo JonathanSalwan/Triton · page 5 Build System and Development · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codecov.yml](.github/workflows/codecov.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/vcpkg.yml](.github/workflows/vcpkg.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [setup.py](setup.py)
- [src/libtriton/CMakeLists.txt](src/libtriton/CMakeLists.txt)
- [src/libtriton/arch/irBuilder.cpp](src/libtriton/arch/irBuilder.cpp)
- [src/libtriton/includes/triton/irBuilder.hpp](src/libtriton/includes/triton/irBuilder.hpp)
- [src/scripts/docker/Dockerfile](src/scripts/docker/Dockerfile)
- [src/scripts/docker/build-docker-image.sh](src/scripts/docker/build-docker-image.sh)
- [src/scripts/docker/build-wheel-linux.sh](src/scripts/docker/build-wheel-linux.sh)
- [src/scripts/macos/delocate-wheel-custom.py](src/scripts/macos/delocate-wheel-custom.py)
- [src/testers/CMakeLists.txt](src/testers/CMakeLists.txt)
- [src/testers/unittests/test_examples.py](src/testers/unittests/test_examples.py)

</details>



This document explains Triton's build system, focusing on how to configure, compile, and package the library across different platforms. The build system is based on CMake and supports several important configuration options, dependencies, and platform-specific considerations.

For information about testing the framework, see [Testing Framework](#5.1).

## 1. Overview

Triton uses CMake (minimum version 3.20) as its primary build system, supporting Windows, Linux, and macOS platforms. The build system handles:

1. Configuration and compilation of the core C++ library
2. Generation of Python bindings
3. Management of external dependencies
4. Testing across different architectures
5. Packaging and distribution

```mermaid
flowchart TD
    subgraph "Build System Components"
        CMake["CMake Build System"]
        MainCMake["Main CMakeLists.txt"]
        LibTritonCMake["src/libtriton/CMakeLists.txt"]
        TestCMake["src/testers/CMakeLists.txt"]
        DocCMake["doc/CMakeLists.txt"]
        SetupPy["setup.py"]
        CIDeploy["CI/CD Workflows"]
    end

    CMake --> MainCMake
    MainCMake --> LibTritonCMake
    MainCMake --> TestCMake
    MainCMake --> DocCMake
    MainCMake -.-> SetupPy
    CIDeploy -.-> SetupPy
    CIDeploy -.-> MainCMake
```

Sources: [CMakeLists.txt:7-232](), [src/libtriton/CMakeLists.txt:1-381](), [src/testers/CMakeLists.txt:1-88](), [doc/CMakeLists.txt:1-71](), [setup.py:1-219]()

## 2. Configuration and Build Options

The build system provides several configuration options that control which features are enabled and how the library is built.

### 2.1 Core Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_SHARED_LIBS` | ON | Build Triton as a shared library (DLL/SO/DYLIB) |
| `Z3_INTERFACE` | ON | Enable Z3 SMT solver support |
| `BITWUZLA_INTERFACE` | OFF | Enable Bitwuzla SMT solver support |
| `LLVM_INTERFACE` | OFF | Enable LLVM lifting support |
| `BOOST_INTERFACE` | OFF | Use Boost for multiprecision (falls back to wide-integer if OFF) |
| `ASAN` | OFF | Enable Address Sanitizer |
| `GCOV` | OFF | Enable code coverage |
| `MSVC_STATIC` | OFF | Use statically-linked runtime library (Windows only) |

### 2.2 Dependent Options

These options depend on `BUILD_SHARED_LIBS` being enabled:

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_EXAMPLES` | ON | Build example programs |
| `ENABLE_TEST` | ON | Enable test suite |
| `PYTHON_BINDINGS` | ON | Build Python bindings |
| `PYTHON_BINDINGS_AUTOCOMPLETE` | OFF | Generate Python autocomplete stub file |

Sources: [CMakeLists.txt:22-38]()

## 3. Build Process Flow

The following diagram illustrates the standard build process:

```mermaid
flowchart TD
    Start(["Start Build"]) --> Configure["Configure with CMake"]
    Configure --> Dependencies["Resolve Dependencies"]
    Dependencies --> CompileCore["Compile Core Library"]
    CompileCore --> BuildBindings["Build Python Bindings\n(if enabled)"]
    BuildBindings --> RunTests["Run Tests\n(if enabled)"]
    RunTests --> Package["Package Library"]
    Package --> Install["Install"]
    
    subgraph "Configuration Steps"
        Configure -- "Define Build Options" --> SetFlags["Set Compiler Flags"]
        Configure -- "Platform Detection" --> SetPlatform["Set Platform-Specific Options"]
        Configure -- "Dependency Check" --> FindDeps["Find Required Dependencies"]
    end
    
    subgraph "Compilation Steps"
        CompileCore --> SymbolicEngine["Build Symbolic Engine"]
        CompileCore --> TaintEngine["Build Taint Engine"]
        CompileCore --> SolverBackends["Build Solver Backends"]
        CompileCore --> Architecture["Build Architecture Support"]
    end
```

Sources: [CMakeLists.txt:7-232](), [src/libtriton/CMakeLists.txt:1-381](), [setup.py:42-186]()

## 4. Dependency Management

Triton requires several external libraries to function properly. The build system attempts to locate these dependencies and provides configuration options to specify their locations manually.

### 4.1 Core Dependencies

- **Capstone** (required, version ≥ 5.0): Disassembly framework
- **Python** (required for Python bindings): Used for scripting and bindings
- **CMake** (required, version ≥ 3.20): Build system

### 4.2 Optional Dependencies

- **Z3** (optional): SMT solver, enabled with `Z3_INTERFACE`
- **Bitwuzla** (optional): SMT solver, enabled with `BITWUZLA_INTERFACE`
- **LLVM** (optional): Used for code lifting, enabled with `LLVM_INTERFACE`
- **Boost** (optional): Used for multiprecision, enabled with `BOOST_INTERFACE`

### 4.3 Dependency Resolution Process

```mermaid
flowchart TD
    Start(["Build Starts"]) --> CheckCMake["Check CMake Version ≥ 3.20"]
    CheckCMake --> CheckCapstone["Find Capstone (Required)"]
    
    CheckCapstone --> CheckZ3["Find Z3\n(if Z3_INTERFACE=ON)"]
    CheckCapstone --> CheckBitwuzla["Find Bitwuzla\n(if BITWUZLA_INTERFACE=ON)"]
    CheckCapstone --> CheckLLVM["Find LLVM\n(if LLVM_INTERFACE=ON)"]
    CheckCapstone --> CheckBoost["Find Boost\n(if BOOST_INTERFACE=ON)"]
    
    CheckZ3 -- "Z3 Found" --> ConfigZ3["Configure Z3 Support"]
    CheckZ3 -- "Z3 Not Found" --> ErrorZ3["Error: Z3 Required"]
    
    CheckBitwuzla -- "Bitwuzla Found" --> ConfigBitwuzla["Configure Bitwuzla Support"]
    CheckBitwuzla -- "Bitwuzla Not Found" --> ErrorBitwuzla["Error: Bitwuzla Required"]
    
    CheckLLVM -- "LLVM Found" --> ConfigLLVM["Configure LLVM Support"]
    CheckLLVM -- "LLVM Not Found" --> ErrorLLVM["Error: LLVM Required"]
    
    CheckBoost -- "Boost Found" --> ConfigBoost["Configure Boost Support"]
    CheckBoost -- "Boost Not Found" --> FallbackWideInt["Fallback to wide-integer"]
    
    ConfigZ3 --> ContinueBuild
    ConfigBitwuzla --> ContinueBuild
    ConfigLLVM --> ContinueBuild
    ConfigBoost --> ContinueBuild
    FallbackWideInt --> ContinueBuild
    
    ContinueBuild(["Continue Build Process"])
```

Sources: [CMakeLists.txt:151-226](), [setup.py:65-143]()

## 5. Platform-Specific Details

The build system includes specific configurations for different operating systems:

### 5.1 Linux

- Uses the standard shared library format (.so)
- RPATH is set to allow finding dependencies
- Python library detection is automatic
- Code coverage (GCOV) is available on Linux

### 5.2 macOS

- Special OSX policies are set for correct handling of RPATH and Clang
- Uses the .dylib extension for shared libraries
- Python framework detection is handled differently
- Additional processing for wheel packages using `delocate`

### 5.3 Windows

- MSVC settings for static/dynamic runtime linking
- Parallel building with `/MP` flag
- Uses .dll for shared libraries and .pyd for Python extensions
- Special handling for Windows Store Python detection

Sources: [CMakeLists.txt:50-77](), [CMakeLists.txt:141-149](), [src/libtriton/CMakeLists.txt:303-321](), [.github/workflows/python.yml:67-149](), [.github/workflows/osx.yml:1-95]()

## 6. Python Bindings and Packaging

When enabled, the build system generates Python bindings and can create wheel packages for distribution.

```mermaid
flowchart TD
    Start(["Python Bindings Build"]) --> CheckPython["Check Python Version"]
    CheckPython --> BuildTriton["Build C++ Triton Library"]
    BuildTriton --> BindingCode["Compile Python Binding Code"]
    BindingCode --> CreateModule["Create Python Module"]
    
    subgraph "Optional Steps"
        CreateModule -- "If PYTHON_BINDINGS_AUTOCOMPLETE=ON" --> GenStub["Generate Autocomplete Stub"]
        CreateModule -- "For Wheel Distribution" --> BuildWheel["Create Wheel Package"]
        BuildWheel --> RepairWheel["Repair Wheel (Platform-specific)"]
    end
    
    CreateModule --> CopyModule["Copy Module to Install Location"]
    GenStub -- "If enabled" --> CopyStub["Copy Stub to Install Location"]
    
    CopyModule --> Finish(["Python Bindings Ready"])
    CopyStub --> Finish
```

### 6.1 Python Version Detection

The build system searches for Python in a specific order, respecting virtual environments and user-specified versions.

### 6.2 Wheel Package Building

For distribution, Triton can be packaged as a Python wheel:

1. On Linux, wheels are built using the manylinux container
2. On Windows, wheels are built and repaired using delvewheel
3. On macOS, wheels are built and repaired using delocate

Sources: [CMakeLists.txt:47-121](), [src/libtriton/CMakeLists.txt:366-380](), [.github/workflows/python.yml:1-270](), [setup.py:42-186]()

## 7. Testing Integration

The build system integrates with CTest for running tests:

```mermaid
flowchart LR
    subgraph "Test Types"
        UnitTests["Unit Tests"]
        ArchTests["Architecture Tests"]
        PythonTests["Python Tests"]
        GCOVTests["Coverage Tests"]
    end

    subgraph "Test Infrastructure"
        CTest["CTest"]
        PythonUnittest["Python unittest"]
        CMakeCheck["make check"]
    end
    
    CTest --> UnitTests
    CTest --> ArchTests
    PythonUnittest --> PythonTests
    CMakeCheck --> CTest
    CMakeCheck --> PythonUnittest
    CMakeCheck -- "If GCOV=ON" --> GCOVTests
```

Tests are run automatically on various platforms through GitHub Actions workflows.

Sources: [CMakeLists.txt:40-45](), [src/testers/CMakeLists.txt:1-88](), [.github/workflows/linux.yml:1-89](), [.github/workflows/osx.yml:1-95](), [.github/workflows/codecov.yml:1-87]()

## 8. Installation and Packaging

The build system provides targets for installation and packaging:

### 8.1 Library Installation

Triton installs the following components:

- The main Triton library (shared or static)
- Header files to `${CMAKE_INSTALL_INCLUDEDIR}/triton`
- CMake package configuration files to `lib/cmake/triton`
- Python bindings to the appropriate Python site-packages directory

### 8.2 CMake Package

Triton provides a CMake package that can be used by other projects:

- `tritonConfig.cmake`
- `tritonConfigVersion.cmake`
- `tritonTargets.cmake`

This allows using Triton in other CMake projects with `find_package(triton)`.

Sources: [src/libtriton/CMakeLists.txt:324-363](), [setup.py:191-218]()

## 9. Docker Build Support

Triton provides Docker containers for building and testing:

1. A general development container defined in the root `Dockerfile`
2. A specialized container for building Python wheels

```mermaid
flowchart TD
    subgraph "Docker Containers"
        DevDocker["Development Docker"]
        WheelDocker["Wheel Building Docker"]
    end
    
    subgraph "Docker Build Scripts"
        BuildImage["build-docker-image.sh"]
        BuildWheel["build-wheel-linux.sh"]
    end
    
    BuildImage --> WheelDocker
    WheelDocker --> BuildWheel
    BuildWheel --> Wheels["Python Wheels\n(manylinux)"]
    
    DevDocker --> FullBuild["Complete Triton Build"]
```

Sources: [Dockerfile:1-90](), [src/scripts/docker/Dockerfile:1-53](), [src/scripts/docker/build-docker-image.sh:1-15](), [src/scripts/docker/build-wheel-linux.sh:1-113](), [.github/workflows/docker.yml:1-14]()

## 10. Continuous Integration

Triton uses GitHub Actions for continuous integration, with workflows for:

1. Testing on Linux, macOS, and Windows
2. Building Python wheels
3. Measuring code coverage
4. Testing vcpkg integration
5. Building and testing Docker images

Each workflow runs builds with different configurations to ensure compatibility.

Sources: [.github/workflows/linux.yml:1-89](), [.github/workflows/osx.yml:1-95](), [.github/workflows/python.yml:1-270](), [.github/workflows/codecov.yml:1-87](), [.github/workflows/vcpkg.yml:1-96](), [.github/workflows/docker.yml:1-14]()

## 11. Custom Configuration Examples

### Using Custom Dependency Paths

When building with CMake directly:

```bash
cmake -DZ3_INCLUDE_DIRS=/path/to/z3/include \
      -DZ3_LIBRARIES=/path/to/z3/lib/libz3.so \
      -DBITWUZLA_INCLUDE_DIRS=/path/to/bitwuzla/include \
      -DBITWUZLA_LIBRARIES=/path/to/bitwuzla/lib/libbitwuzla.so \
      -DLLVM_INTERFACE=ON \
      -DCMAKE_PREFIX_PATH=/path/to/llvm \
      ..
```

When using setup.py:

```bash
Z3_INCLUDE_DIRS=/path/to/z3/include \
Z3_LIBRARIES=/path/to/z3/lib/libz3.so \
BITWUZLA_INTERFACE=ON \
BITWUZLA_INCLUDE_DIRS=/path/to/bitwuzla/include \
BITWUZLA_LIBRARIES=/path/to/bitwuzla/lib/libbitwuzla.so \
python setup.py build
```

Sources: [CMakeLists.txt:154-180](), [setup.py:73-143]()

---

