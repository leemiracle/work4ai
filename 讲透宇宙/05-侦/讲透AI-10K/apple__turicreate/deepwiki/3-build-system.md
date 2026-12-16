<!-- source: DeepWiki mcp.deepwiki.com · repo apple/turicreate · page 3 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [.gitlab-ci.yml](.gitlab-ci.yml)
- [BUILD.md](BUILD.md)
- [CMakeLists.txt](CMakeLists.txt)
- [configure](configure)
- [scripts/Dockerfile-CentOS-6](scripts/Dockerfile-CentOS-6)
- [scripts/Dockerfile-Ubuntu-14.04](scripts/Dockerfile-Ubuntu-14.04)
- [scripts/Dockerfile-Ubuntu-18.04](scripts/Dockerfile-Ubuntu-18.04)
- [scripts/create_docker_images.sh](scripts/create_docker_images.sh)
- [scripts/get_docker_image.sh](scripts/get_docker_image.sh)
- [scripts/install_python_toolchain.sh](scripts/install_python_toolchain.sh)
- [scripts/make_wheel.sh](scripts/make_wheel.sh)
- [scripts/requirements-minimal.txt](scripts/requirements-minimal.txt)
- [scripts/requirements.txt](scripts/requirements.txt)
- [scripts/test_wheel.sh](scripts/test_wheel.sh)
- [src/.clang-tidy](src/.clang-tidy)
- [src/external/.clang-tidy](src/external/.clang-tidy)
- [src/external/coremltools_wrap/CMakeLists.txt](src/external/coremltools_wrap/CMakeLists.txt)
- [src/model_server/lib/version_number.hpp](src/model_server/lib/version_number.hpp)
- [src/python/setup.py](src/python/setup.py)
- [src/python/turicreate/version_info.py](src/python/turicreate/version_info.py)
- [src/visualization/CMakeLists.txt](src/visualization/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



This document describes the Turi Create build system, which is responsible for compiling source code, generating Python bindings, and packaging the project into Python wheels. The build system supports multiple platforms (macOS, Linux, Windows) and Python versions (2.7, 3.5-3.9) while providing both debug and release configurations.

For information about using the built packages, see [Overview](#1).

## Build System Architecture

The Turi Create build system utilizes CMake for C++ compilation configuration, Python's setuptools for packaging, and custom scripts for orchestration. Below is a high-level view of the system components and their relationships:

```mermaid
flowchart TD
    subgraph "Configuration Layer"
        ConfigureScript["configure script"]
        CMakeListsFile["CMakeLists.txt"]
        BuildOptions["Build options (--with-python, etc.)"]
    end

    subgraph "Compilation Layer"
        CMakeBuild["CMake build process"]
        CppCompilation["C++ compilation"]
        PythonBindings["Python bindings generation"]
    end

    subgraph "Packaging Layer"
        MakeWheelScript["make_wheel.sh"]
        SetupPy["setup.py"]
        PackageWheel["package_wheel()"]
    end

    subgraph "Testing Layer"
        TestWheelScript["test_wheel.sh"]
        CppTests["run_cpp_tests.py"]
        PyTests["Python unit tests"]
    end

    ConfigureScript -- "processes" --> BuildOptions
    BuildOptions -- "configures" --> CMakeListsFile
    CMakeListsFile -- "generates" --> CMakeBuild
    CMakeBuild -- "performs" --> CppCompilation
    CppCompilation -- "enables" --> PythonBindings
    PythonBindings -- "used by" --> MakeWheelScript
    MakeWheelScript -- "invokes" --> SetupPy
    SetupPy -- "calls" --> PackageWheel
    PackageWheel -- "produces wheel for" --> TestWheelScript
    TestWheelScript -- "runs" --> CppTests
    TestWheelScript -- "runs" --> PyTests
```

Sources: [configure:1-476](), [CMakeLists.txt:1-547](), [scripts/make_wheel.sh:1-434](), [src/python/setup.py:1-258]()

## Build Configuration

### Configure Script

The `configure` script is the primary entry point for setting up the build environment. It:

1. Parses command-line options to customize the build
2. Detects and configures compilers and CMake
3. Sets up the build directory structure
4. Generates CMake configuration files

```mermaid
flowchart LR
    subgraph "configure"
        ParseOptions["Parse command-line options"]
        DetectCompilers["find_compiler.sh"]
        DetectCMake["find_cmake.sh"]
        SetupBuildDirs["mkdir debug/release"]
        RunCMake["Execute cmake with flags"]
    end

    ParseOptions --> DetectCompilers
    DetectCompilers --> DetectCMake
    DetectCMake --> SetupBuildDirs
    SetupBuildDirs --> RunCMake
```

Sources: [configure:15-95](), [configure:129-475]()

### Key Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `--with-python` / `--no-python` | Build Python components | Enabled |
| `--with-visualization` / `--no-visualization` | Build visualization client | Enabled |
| `--with-remotefs` / `--no-remotefs` | Include remote file access | Enabled |
| `--release-opt-for-size` | Optimize release build for size | Disabled |
| `--debug-opt-for-size` | Optimize debug build for size | Disabled |
| `--builder=[make/xcode/ninja]` | Build system generator | make |
| `--arch=[architecture]` | Target architecture | Platform default |
| `--target=[platform]` | Target platform | Platform default |

Sources: [configure:174-246]()

### CMake Configuration

The CMakeLists.txt file configures the C++ build environment with:

- Compiler flags and options
- Dependencies management
- Build targets definition
- Platform-specific settings

```bash
# Typical workflow
./configure --with-python --builder=ninja
cd debug
ninja
```

Sources: [CMakeLists.txt:1-547]()

## Build Process

The build process is orchestrated by the `make_wheel.sh` script, which executes the following steps:

```mermaid
flowchart TD
    BuildSource["build_source()"]
    RunTests["unit_test(), cpp_test()"]
    SetVersion["set_build_number(), set_git_SHA()"]
    PackageWheel["package_wheel()"]
    
    BuildSource --> RunTests
    RunTests --> SetVersion
    SetVersion --> PackageWheel
    
    subgraph "package_wheel()"
        MacPatchRpath["mac_patch_rpath()"]
        StripBinaries["strip binary files"]
        BuildFullWheel["package_wheel_helper(0)"]
        BuildMinimalWheel["package_wheel_helper(1)"]
    end
    
    PackageWheel --> MacPatchRpath
    MacPatchRpath --> StripBinaries
    StripBinaries --> BuildFullWheel
    BuildFullWheel --> BuildMinimalWheel
```

Sources: [scripts/make_wheel.sh:180-396]()

### Building the Source

The `build_source()` function compiles the C++ code using the configured CMake build:

```bash
cd ${WORKSPACE}/${build_type}/src
make -j${NUM_PROCS}
```

It also builds the test directory if tests are enabled.

Sources: [scripts/make_wheel.sh:180-206]()

### Packaging the Wheel

The `package_wheel()` function handles packaging the Python wheel:

1. For macOS, patches RPaths using `mac_patch_rpath()`
2. For Linux, strips binaries to reduce size
3. Builds both full and minimal wheels using `package_wheel_helper()`
4. Runs a smoke test to verify the wheel works
5. Moves the wheels to the target directory

Sources: [scripts/make_wheel.sh:272-396]()

## Docker Build Environment

For Linux builds, Docker containers provide consistent environments across distributions:

```mermaid
flowchart TD
    MakeWheelDocker["make_wheel.sh --docker-python*"]
    CreateImages["create_docker_images.sh"]
    
    subgraph "Docker Images"
        CentOS6["TC_BUILD_IMAGE_CENTOS_6 (building)"]
        Ubuntu1404["TC_BUILD_IMAGE_1404 (testing 2.7, 3.5)"]
        Ubuntu1804["TC_BUILD_IMAGE_1804 (testing 3.6-3.9)"]
    end
    
    TestWheelDocker["test_wheel.sh --docker-python*"]
    
    MakeWheelDocker --> CreateImages
    CreateImages --> CentOS6
    CreateImages --> Ubuntu1404
    CreateImages --> Ubuntu1804
    
    CentOS6 -- "builds wheel" --> TestWheelDocker
    TestWheelDocker -- "tests on" --> Ubuntu1404
    TestWheelDocker -- "tests on" --> Ubuntu1804
```

Sources: [scripts/make_wheel.sh:100-158](), [scripts/create_docker_images.sh:1-69]()

### CentOS 6 Build Environment

The CentOS 6 Docker image (`Dockerfile-CentOS-6`) is specifically designed for building wheels with maximum compatibility:

- Uses GCC 4.8.5 runtime for GLIBCXX compatibility
- Includes Clang 8.0.0 for modern compiler features
- Has Python 2.7, 3.5-3.9 built from source
- Includes all dependencies needed for building

Sources: [scripts/Dockerfile-CentOS-6:1-231]()

### Ubuntu Test Environments

- `Dockerfile-Ubuntu-14.04`: For testing Python 2.7 and 3.5
- `Dockerfile-Ubuntu-18.04`: For testing Python 3.6-3.9

Sources: [scripts/Dockerfile-Ubuntu-14.04:1-27](), [scripts/Dockerfile-Ubuntu-18.04:1-45]()

## CI/CD Pipeline

The GitLab CI pipeline (defined in `.gitlab-ci.yml`) automates building and testing across platforms and Python versions:

```mermaid
flowchart TD
    subgraph "CI Pipeline Stages"
        BuildStage["build stage"]
        TestStage["test stage"]
        CollectStage["collect_artifacts stage"]
    end
    
    subgraph "Linux Build Jobs"
        BuildLinuxPy27["build_wheel_linux_python27"]
        BuildLinuxPy35["build_wheel_linux_python35"]
        BuildLinuxPy36["build_wheel_linux_python36"]
        BuildLinuxPy37["build_wheel_linux_python37"]
        BuildLinuxPy38["build_wheel_linux_python38"]
        BuildLinuxPy39["build_wheel_linux_python39"]
    end
    
    subgraph "macOS Build Jobs"
        BuildMacPy27["build_wheel_mac_10_15_python27"]
        BuildMacPy35["build_wheel_mac_10_15_python35"]
        BuildMacPy36["build_wheel_mac_10_15_python36"]
        BuildMacPy37["build_wheel_mac_10_15_python37"]
        BuildMacPy38["build_wheel_mac_10_15_python38"]
        BuildMacPy39["build_wheel_mac_10_15_python39"]
    end
    
    BuildStage --> BuildLinuxPy27
    BuildStage --> BuildLinuxPy35
    BuildStage --> BuildLinuxPy36
    BuildStage --> BuildLinuxPy37
    BuildStage --> BuildLinuxPy38
    BuildStage --> BuildLinuxPy39
    
    BuildStage --> BuildMacPy27
    BuildStage --> BuildMacPy35
    BuildStage --> BuildMacPy36
    BuildStage --> BuildMacPy37
    BuildStage --> BuildMacPy38
    BuildStage --> BuildMacPy39
    
    BuildLinuxPy27 --> TestStage
    BuildMacPy27 --> TestStage
    TestStage --> CollectStage
```

Sources: [.gitlab-ci.yml:1-840]()

### CI Pipeline Structure

The pipeline consists of three stages:

1. **Build Stage**: Builds wheels for different platforms/Python versions
   - `build_wheel_linux_python*` jobs for Linux builds
   - `build_wheel_mac_10_15_python*` jobs for macOS builds
   - `build_dylib_*` jobs for building dynamic libraries

2. **Test Stage**: Runs C++, Python, and scenario tests
   - `test_cpp_*` jobs for C++ unit tests
   - `test_python_*` jobs for Python unit tests
   - `scenario_tests_*` jobs for end-to-end testing
   - `build_documentation` job for building docs

3. **Collect Artifacts Stage**: Gathers all build outputs in the `target/` directory

Sources: [.gitlab-ci.yml:11-840]()

## Python Package Structure

The Python package is built by `setup.py`, which handles dependency management and package configuration:

```mermaid
flowchart TD
    SetupPy["setup.py"]
    VersionInfo["VERSION = '6.4.2'"]
    
    subgraph "Package Classes"
        BinaryDist["BinaryDistribution class"]
        InstallEng["InstallEngine class"]
    end
    
    subgraph "Package Configuration"
        Dependencies["install_requires[]"]
        PlatformChecks["Platform/Architecture checks"]
        PackageData["package_data{}"]
    end
    
    SetupPy --> VersionInfo
    SetupPy --> BinaryDist
    SetupPy --> InstallEng
    InstallEng --> Dependencies
    SetupPy --> PlatformChecks
    SetupPy --> PackageData
```

Sources: [src/python/setup.py:1-258](), [src/python/turicreate/version_info.py:1-18]()

### Key Python Package Features

1. **Version Management**: Version controlled in `setup.py` (line 16) and `version_info.py`
2. **Minimal Package Option**: `--minimal` flag reduces dependencies via `InstallEngine` class
3. **Platform Validation**: Checks for 64-bit systems and minimum OS versions
4. **Dependency Management**: Different dependencies based on platform and Python version
5. **Package Data**: Includes all necessary binary files, visualization resources, etc.

Sources: [src/python/setup.py:15-177](), [src/python/setup.py:205-257]()

## Dependencies Management

Turi Create manages dependencies at two levels:

1. **Build Dependencies**: Required for compiling the source code
2. **Runtime Dependencies**: Required for running the installed package

### Build Dependencies

- C++ compiler with C++11 support
- CMake (≥ 3.12.0)
- Python development environment
- Platform-specific libraries (X11, BLAS, etc.)

Sources: [BUILD.md:35-52]()

### Runtime Dependencies

Runtime dependencies are defined in `requirements.txt` and `requirements-minimal.txt`:

| Package | Purpose | Full Package | Minimal Package |
|---------|---------|--------------|----------------|
| numpy | Core numerical operations | Required | Required |
| pandas | Data manipulation | Required | Required |
| pillow | Image processing | Required | Required |
| coremltools | Core ML export | Required | Excluded |
| scipy | Scientific computing | Required | Excluded |
| tensorflow | Neural network backend | Required | Excluded |
| resampy | Audio resampling | Required | Excluded |

Sources: [scripts/requirements.txt:1-32](), [scripts/requirements-minimal.txt:1-32](), [src/python/setup.py:166-177]()

## Troubleshooting and Best Practices

### Common Build Issues

1. **Missing Dependencies**: Ensure all required build dependencies are installed
2. **Compilation Errors**: Check for platform-specific issues (especially on macOS)
3. **Python Environment Problems**: Use the right version of virtualenv
4. **Docker Issues**: Ensure Docker has sufficient resources (at least 8GB RAM)

### Build Best Practices

1. Start with a clean environment: `./configure --cleanup`
2. For faster incremental builds, use Ninja: `./configure --builder=ninja`
3. Build in parallel with appropriate process count: `make -j4`
4. Use Docker for Linux builds to ensure compatibility

Sources: [BUILD.md:95-122](), [scripts/make_wheel.sh:100-158]()

---

