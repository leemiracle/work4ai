<!-- source: DeepWiki mcp.deepwiki.com · repo ARM-software/ComputeLibrary · page 2 Building the Library · fetched 2026-11-17 -->

# Building the Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [SConscript](SConscript)
- [SConstruct](SConstruct)
- [include/half/half.hpp](include/half/half.hpp)

</details>



This document provides a comprehensive guide to building the Arm Compute Library (ACL) using various build systems. It covers build options, platform configurations, architecture-specific settings, and how to compile the library for different target platforms.

## Overview of Build Systems

The Arm Compute Library supports multiple build systems to accommodate different development environments and platforms:

```mermaid
flowchart TD
    subgraph "Build Systems"
        SCons["SCons"]
        CMake["CMake"]
        Bazel["Bazel"]
        Android["Android.bp"]
    end
    
    subgraph "Common Options"
        Arch["Architecture Selection"]
        Features["Feature Selection"]
        DataTypes["Data Type Support"]
        DataLayouts["Data Layout Support"]
        Debug["Debug Settings"]
    end
    
    subgraph "Output Libraries"
        Core["arm_compute (Core)"]
        Graph["arm_compute_graph"]
        SVE["arm_compute_sve"]
        SVE2["arm_compute_sve2"]
    end
    
    SCons --> Common
    CMake --> Common
    Bazel --> Common
    Android --> Common
    
    Common --> Output
    
    Common --> Arch
    Common --> Features
    Common --> DataTypes
    Common --> DataLayouts
    Common --> Debug
    
    Output --> Core
    Output --> Graph
    Output --> SVE
    Output --> SVE2
```

Sources: [SConstruct:92-148](), [CMakeLists.txt:35-50](), [BUILD.bazel:39-85]()

## Common Build Options

Regardless of the build system you choose, the Arm Compute Library offers consistent configuration options:

| Option Category | Description | Examples |
|----------------|-------------|----------|
| Architecture | Target CPU architecture | armv7a, armv8a, armv8.2-a, armv8.6-a, SVE, SVE2 |
| Backends | Computational backends | NEON, OpenCL |
| Data types | Supported data types | FP16, FP32, QASYMM8, INT8 |
| Data layouts | Supported data layouts | NHWC, NCHW |
| Features | Additional features | Logging, Asserts, Multi-threading |
| Build type | Debug or release build | Debug, Release |

The library produces several components during the build process:

1. **arm_compute** - The core library containing optimized kernels
2. **arm_compute_graph** - Graph framework for neural networks
3. **arm_compute_core** - Core components with specific architecture optimizations 
4. **arm_compute_sve** - SVE-specific optimizations
5. **arm_compute_sve2** - SVE2-specific optimizations

Sources: [SConscript:136-132](), [CMakeLists.txt:117-166](), [BUILD.bazel:232-433]()

## Building with SCons

SCons is the primary build system for Arm Compute Library, offering the most comprehensive set of options.

### Basic Usage

```
scons [options]
```

### Key Options

```mermaid
flowchart LR
    subgraph "SCons Options"
        Arch["arch=armv8a|armv8.2-a|..."]
        Backend["neon=1|0 opencl=1|0"]
        OS["os=linux|android|..."]
        Build["build=native|cross_compile"]
        Debug["debug=1|0"]
        Threading["openmp=1|0 cppthreads=1|0"]
        Extra["examples=1|0 logging=1|0"]
    end
    
    subgraph "Configuration Files"
        BuildConfig["build_config"]
        FileList["filelist.json"]
        FileDefs["filedefs.json"]
    end
    
    subgraph "Output Controls"
        BuildDir["build_dir=path"]
        InstallDir["install_dir=path"]
    end
    
    SCons --> Arch
    SCons --> Backend
    SCons --> OS
    SCons --> Build
    SCons --> Debug
    SCons --> Threading
    SCons --> Extra
    
    SCons --> BuildConfig
    BuildConfig --> FileList
    BuildConfig --> FileDefs
    
    SCons --> BuildDir
    SCons --> InstallDir
```

#### Architecture Selection

```bash
scons arch=armv8a                    # ARMv8-A architecture
scons arch=armv8.2-a                 # ARMv8.2-A architecture with FP16 support
scons arch=armv8.2-a-sve             # ARMv8.2-A with SVE support
scons arch=armv8.6-a-sve2            # ARMv8.6-A with SVE2 support
```

#### Backend Selection

```bash
scons neon=1 opencl=0                # NEON only
scons neon=1 opencl=1                # Both NEON and OpenCL
```

#### Build Type

```bash
scons debug=1                        # Debug build with assertions enabled
scons Werror=1                       # Treat warnings as errors
```

#### Multi-threading Support

```bash
scons cppthreads=1 openmp=0          # Use C++11 threads
scons cppthreads=0 openmp=1          # Use OpenMP
```

#### Data Type and Layout Support

```bash
scons data_type_support=fp16,fp32    # Support only FP16 and FP32 data types
scons data_layout_support=nhwc       # Support only NHWC data layout
```

#### Building for Specific Platforms

```bash
scons os=android                     # Build for Android
scons os=bare_metal                  # Build for bare metal (no OS)
```

#### Advanced Configuration

For custom operator sets or specialized builds:

```bash
scons build_config=build_config.json  # Custom build configuration
```

Sources: [SConstruct:92-148](), [SConstruct:183-203](), [SConscript:92-209]()

## Building with CMake

CMake offers a more standardized build system that's widely supported in modern development environments.

### Basic Usage

```bash
mkdir build && cd build
cmake .. [options]
make -j$(nproc)
```

### Key Options

```mermaid
flowchart TD
    subgraph "CMake Options"
        direction LR
        Component["Component Options"]
        Feature["Feature Options"]
        Arch["Architecture Options"]
    end
    
    subgraph "Component Options"
        direction TB
        BuildExamples["ARM_COMPUTE_BUILD_EXAMPLES"]
        BuildSharedLib["ARM_COMPUTE_BUILD_SHARED_LIB"]
        BuildTesting["ARM_COMPUTE_BUILD_TESTING"]
    end
    
    subgraph "Feature Options"
        direction TB
        EnableAsserts["ARM_COMPUTE_ENABLE_ASSERTS"]
        EnableCPPThreads["ARM_COMPUTE_ENABLE_CPPTHREADS"]
        EnableLogging["ARM_COMPUTE_ENABLE_LOGGING"]
        EnableOpenMP["ARM_COMPUTE_ENABLE_OPENMP"]
    end
    
    subgraph "Architecture Options"
        direction TB
        ACArch["ARM_COMPUTE_ARCH"]
        CoreFP16Arch["ARM_COMPUTE_CORE_FP16_ARCH"]
        SVEArch["ARM_COMPUTE_SVE_ARCH"]
        SVE2Arch["ARM_COMPUTE_SVE2_ARCH"]
    end
    
    CMake --> Component
    CMake --> Feature
    CMake --> Arch
```

#### Component Selection

```bash
cmake -DARM_COMPUTE_BUILD_EXAMPLES=ON ..   # Build examples
cmake -DARM_COMPUTE_BUILD_SHARED_LIB=ON .. # Build shared library (default)
cmake -DARM_COMPUTE_BUILD_TESTING=ON ..    # Build tests
```

#### Feature Configuration

```bash
cmake -DARM_COMPUTE_ENABLE_ASSERTS=ON ..   # Enable assertions
cmake -DARM_COMPUTE_ENABLE_LOGGING=ON ..   # Enable logging
cmake -DARM_COMPUTE_ENABLE_OPENMP=ON ..    # Enable OpenMP backend
```

#### Architecture Configuration

```bash
cmake -DARM_COMPUTE_ARCH="armv8-a" ..                    # Base architecture
cmake -DARM_COMPUTE_CORE_FP16_ARCH="armv8.2-a+fp16" ..   # Architecture for FP16 support
cmake -DARM_COMPUTE_SVE_ARCH="armv8.2-a+sve+fp16" ..     # SVE architecture
cmake -DARM_COMPUTE_SVE2_ARCH="armv8.6-a+sve2+fp16" ..   # SVE2 architecture
```

#### Build Type Selection

```bash
cmake -DCMAKE_BUILD_TYPE=Debug ..     # Debug build
cmake -DCMAKE_BUILD_TYPE=Release ..   # Release build (optimized)
```

#### Installation Options

```bash
cmake -DCMAKE_INSTALL_PREFIX=/usr/local ..  # Set installation directory
make install                                # Install the library
```

Sources: [CMakeLists.txt:35-60](), [CMakeLists.txt:264-272]()

## Building with Bazel

Bazel provides another option for building the library, which is especially useful for integrating with other Bazel-based projects.

### Basic Usage

```bash
bazel build //:arm_compute                # Build core library
bazel build //:arm_compute_graph          # Build graph library
```

### Key Options

```bash
bazel build --arch=armv8.2-a+fp16 //:arm_compute   # Specify architecture
bazel build --debug=true //:arm_compute            # Debug build
bazel build --openmp=true //:arm_compute           # Enable OpenMP
bazel build --cppthreads=true //:arm_compute       # Enable C++ threads
bazel build --Werror=true //:arm_compute           # Treat warnings as errors
```

Bazel configuration is defined in the `.bazelrc` file and `BUILD.bazel` file, providing a consistent set of options aligned with other build systems.

Sources: [.bazelrc:23-32](), [BUILD.bazel:39-85](), [BUILD.bazel:233-433]()

## Building for Android

The Arm Compute Library can be built for Android using either SCons or the Android build system.

### Using SCons

```bash
scons os=android arch=arm64-v8a opencl=1 neon=1
```

### Using Android.bp

The Android.bp build system support allows integration into the Android Open Source Project (AOSP) or projects using the Android build system.

Sources: [SConstruct:180-200](), [SConscript:46-51]()

## Multi-ISA Support

The Arm Compute Library supports creating binaries that contain optimizations for multiple instruction set architectures (ISAs):

```bash
scons multi_isa=1
```

This creates a binary that includes optimizations for:
- Base ARMv8-A architecture
- ARMv8.2-A with FP16 support  
- SVE extensions
- SVE2 extensions

The library automatically selects the best available implementation at runtime based on CPU features.

```mermaid
flowchart TD
    subgraph "Multi-ISA Build Process"
        direction LR
        Source["Source Files"]
        CompileBase["Compile Base ARMv8-A"]
        CompileFP16["Compile ARMv8.2-A+FP16"]
        CompileSVE["Compile SVE Files"]
        CompileSVE2["Compile SVE2 Files"]
        LinkAll["Link All Objects"]
        Library["Final Library"]
    end
    
    Source --> CompileBase
    Source --> CompileFP16
    Source --> CompileSVE
    Source --> CompileSVE2
    
    CompileBase --> LinkAll
    CompileFP16 --> LinkAll
    CompileSVE --> LinkAll
    CompileSVE2 --> LinkAll
    
    LinkAll --> Library
```

Sources: [SConscript:94-132](), [SConstruct:321-368]()

## Customized Builds

For specialized use cases, the library supports customizing the set of operators, data types, and data layouts that are included in the build:

```bash
scons build_config=custom_config.json
```

The configuration file should be in JSON format:

```json
{
  "operators": ["Convolution", "GEMM", "Pooling", "Softmax"],
  "data_types": ["fp32", "fp16", "qasymm8"],
  "data_layouts": ["nhwc"]
}
```

This allows creating smaller, specialized builds that include only the required functionality.

Sources: [SConscript:376-396](), [SConstruct:482-489]()

## Installation

All build systems support installation of the built libraries and headers:

### SCons
```bash
scons install_dir=/path/to/install
```

### CMake
```bash
cmake -DCMAKE_INSTALL_PREFIX=/path/to/install ..
make install
```

The installation typically includes:
- Library files (static and/or shared)
- Header files
- Example binaries (if built)

Sources: [SConstruct:175-195](), [CMakeLists.txt:264-272]()

---

