<!-- source: DeepWiki mcp.deepwiki.com · repo XiaoMi/mace · page 6 Build System and Deployment · fetched 2026-11-17 -->

# Build System and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WORKSPACE](WORKSPACE)
- [docker/gitlab-runner/Dockerfile](docker/gitlab-runner/Dockerfile)
- [docker/mace-dev-lite/Dockerfile](docker/mace-dev-lite/Dockerfile)
- [docker/mace-dev/Dockerfile](docker/mace-dev/Dockerfile)
- [docker/update_images.sh](docker/update_images.sh)
- [docs/installation/using_docker.rst](docs/installation/using_docker.rst)
- [tools/aarch64_compiler/CROSSTOOL](tools/aarch64_compiler/CROSSTOOL)
- [tools/arm_compiler/CROSSTOOL](tools/arm_compiler/CROSSTOOL)
- [tools/bazel.rc](tools/bazel.rc)

</details>



This document describes the build system and deployment options for MACE (Mobile AI Compute Engine). It covers Bazel and CMake build systems, cross-compilation for different target platforms, Docker-based development environments, and deployment strategies.

## Build System Overview

MACE supports two build systems: Bazel (primary) and CMake (alternative). These build systems handle the compilation of the MACE library and its dependencies for various target platforms, including Android, iOS, and Linux-based systems.

```mermaid
flowchart TD
    subgraph "Build Entry Points"
        bazel["Bazel Build"]
        cmake["CMake Build"]
    end
    
    subgraph "Build Configuration"
        workspace["WORKSPACE File"]
        bazelrc["tools/bazel.rc"]
        crosstool["CROSSTOOL Files"]
        cmakelist["CMakeLists.txt"]
    end
    
    subgraph "Target Platforms"
        host["Host (Development Machine)"]
        android["Android (ARM/ARM64)"]
        ios["iOS"]
        arm_linux["ARM Linux"]
    end
    
    subgraph "Build Output"
        lib["MACE Library"]
        model_code["Model Code"]
        model_data["Model Data"]
    end
    
    bazel --> workspace
    bazel --> bazelrc
    cmake --> cmakelist
    
    workspace --> crosstool
    bazelrc --> android
    bazelrc --> ios
    bazelrc --> arm_linux
    bazelrc --> host
    
    android --> lib
    ios --> lib
    arm_linux --> lib
    host --> lib
    
    lib --> model_code
    lib --> model_data
```

Sources: [WORKSPACE](), [tools/bazel.rc]()

## Bazel Build System

Bazel is the primary build system for MACE. It provides consistent and reproducible builds across different platforms and configurations.

### Workspace Configuration

The WORKSPACE file defines external dependencies and tools required for building MACE:

- Protocol buffers library
- Google Test for unit testing
- OpenCL headers for GPU support
- Various third-party libraries (Eigen, gemmlowp, half)
- Cross-compilers for ARM and AArch64 Linux
- Android NDK for Android platform builds

### Build Configurations

MACE provides various build configurations through Bazel's config system, defined in [tools/bazel.rc]():

| Configuration | Purpose | Key Options |
|---------------|---------|-------------|
| `android` | Android platform build | Cross-compilation with Android NDK |
| `linux` | Linux host or target build | Native Linux build options |
| `darwin` | macOS host build | macOS-specific compiler flags |
| `ios` | iOS platform build | iOS SDK and compiler flags |
| `arm_linux_gnueabihf` | ARM Linux build | Cross-compilation for 32-bit ARM |
| `aarch64_linux_gnu` | AArch64 Linux build | Cross-compilation for 64-bit ARM |
| `optimization` | Production optimization | Strips symbols, removes debug info |
| `debug` | Debug build | Enables debugging symbols |

### Basic Bazel Build Commands

```bash
# Build MACE for Android
bazel build --config android //path/to/target

# Build MACE for Linux ARM
bazel build --config arm_linux_gnueabihf //path/to/target

# Build optimized release version
bazel build --config optimization //path/to/target

# Build with debug symbols
bazel build --config debug //path/to/target
```

Sources: [tools/bazel.rc:15-160](), [WORKSPACE:1-163]()

## Cross-Compilation Support

MACE supports cross-compilation for various target platforms including Android, iOS, and ARM Linux.

### Android Cross-Compilation

Android builds use the Android NDK, which is specified in the WORKSPACE file:

```mermaid
flowchart LR
    subgraph "Android Build Process"
        bazel["Bazel with --config android"]
        ndk["Android NDK"]
        toolchain["Android Toolchain"]
        target["Target Library"]
    end
    
    bazel --> ndk
    ndk --> toolchain
    toolchain --> target
```

Android builds target API level 21 (Android 5.0) by default, which can be changed in the WORKSPACE file.

Sources: [WORKSPACE:135-140](), [tools/bazel.rc:15-27]()

### ARM Linux Cross-Compilation

For ARM Linux targets, MACE uses the Linaro GCC toolchain:

```mermaid
flowchart TD
    subgraph "ARM Cross-Compilation"
        bazel["Bazel with --config arm_linux_gnueabihf"]
        crosstool["ARM CROSSTOOL Definition"]
        gcc["Linaro GCC Compiler"]
        
        aarch64["Bazel with --config aarch64_linux_gnu"]
        aarch64_crosstool["AArch64 CROSSTOOL Definition"]
        gcc64["Linaro GCC 64-bit Compiler"]
    end
    
    bazel --> crosstool
    crosstool --> gcc
    
    aarch64 --> aarch64_crosstool
    aarch64_crosstool --> gcc64
```

The ARM and AArch64 toolchains are defined in separate CROSSTOOL configuration files and are referenced in the build configurations.

Sources: [tools/arm_compiler/CROSSTOOL](), [tools/aarch64_compiler/CROSSTOOL](), [WORKSPACE:143-162]()

## Docker Development Environment

MACE provides Docker images to simplify development environment setup. These images come with all required dependencies pre-installed.

### Available Docker Images

1. **Lite Edition**: Basic development environment with essential tools
2. **Full Edition**: Comprehensive environment with multiple NDK versions and development tools
3. **GitLab Runner**: Used for CI/CD pipelines

```mermaid
flowchart TD
    subgraph "Docker Images"
        lite["mace-dev-lite"]
        full["mace-dev"]
        runner["gitlab-runner"]
    end
    
    subgraph "Base Components"
        ubuntu["Ubuntu 16.04"]
        bazel["Bazel 0.16.0"]
        ndk["Android NDK"]
        python["Python with TF/PyTorch"]
    end
    
    subgraph "Additional Components"
        compilers["Cross Compilers"]
        multi_ndk["Multiple NDK Versions"]
        tools["Development Tools"]
    end
    
    ubuntu --> lite
    bazel --> lite
    ndk --> lite
    python --> lite
    
    lite --> full
    compilers --> full
    multi_ndk --> full
    tools --> full
    
    full --> runner
```

Sources: [docker/mace-dev-lite/Dockerfile](), [docker/mace-dev/Dockerfile](), [docker/gitlab-runner/Dockerfile]()

### Using Docker for Development

To use the Docker development environment:

1. Pull the image: `docker pull registry.cn-hangzhou.aliyuncs.com/xiaomimace/mace-dev-lite`
2. Create and run a container:
   ```bash
   docker run -it --privileged -d --name mace-dev \
              -v /dev/bus/usb:/dev/bus/usb --net=host \
              -v /local/path:/container/path \
              registry.cn-hangzhou.aliyuncs.com/xiaomimace/mace-dev-lite
   ```
3. Execute an interactive shell: `docker exec -it mace-dev /bin/bash`

Sources: [docs/installation/using_docker.rst:5-53]()

## Build Optimization Options

MACE provides various optimization options for production builds:

| Optimization | Description | Configuration Flag |
|--------------|-------------|-------------------|
| Symbol Stripping | Reduces binary size by removing symbols | `--config optimization` |
| Function/Data Sections | Enables more efficient dead code elimination | `--config optimization` |
| Symbol Hiding | Hides internal symbols for smaller binaries | `--config symbol_hidden` |
| RTTI Disabling | Disables runtime type information | `--config optimization` |
| Exception Disabling | Disables exception handling | `--config optimization` |

These optimization flags can be combined with platform-specific configurations.

Sources: [tools/bazel.rc:78-100]()

## Build Configuration Matrix

MACE supports multiple combinations of platforms, runtimes, and optimization options:

```mermaid
flowchart TD
    subgraph "Target Platforms"
        android["Android ARM/ARM64"]
        ios["iOS"]
        linux_arm["Linux ARM/ARM64"]
        host["Host (x86/x64)"]
    end
    
    subgraph "Runtime Options"
        cpu["CPU"]
        opencl["OpenCL"]
        hexagon["Hexagon DSP"]
        apu["APU"]
    end
    
    subgraph "Optimization Options"
        quant["Quantization"]
        bf16["BFloat16/FP16"]
        opt["Code Optimization"]
    end
    
    subgraph "Build Output"
        lib["MACE Library"]
        data["Model Data"]
        code["Model Code"]
    end
    
    android --> cpu
    android --> opencl
    android --> hexagon
    android --> apu
    ios --> cpu
    ios --> opencl
    linux_arm --> cpu
    linux_arm --> opencl
    host --> cpu
    host --> opencl
    
    cpu --> quant
    opencl --> quant
    hexagon --> quant
    
    quant --> lib
    bf16 --> lib
    opt --> lib
    
    lib --> data
    lib --> code
```

Sources: [tools/bazel.rc:15-160]()

## Sanitizer Configurations

For development and debugging, MACE provides various sanitizer configurations to catch runtime issues:

| Sanitizer | Purpose | Flag |
|-----------|---------|------|
| Address Sanitizer (ASAN) | Memory errors | `--config asan` |
| Thread Sanitizer (TSAN) | Thread safety issues | `--config tsan` |
| Memory Sanitizer (MSAN) | Uninitialized reads | `--config msan` |
| Undefined Behavior (UBSAN) | Undefined behavior | `--config ubsan` |

Sources: [tools/bazel.rc:106-141]()

## Deployment Strategies

After building MACE, there are several ways to deploy it:

1. **Static Library**: Include MACE as a static library in your application
2. **Dynamic Library**: Link against MACE as a shared library
3. **Embedded Model**: Deploy with model weights and parameters embedded in code
4. **External Model**: Load model data from external files

The deployment choice depends on your specific application requirements, platform constraints, and security considerations.

## Summary

MACE provides a flexible build system to support various platforms, hardware backends, and deployment strategies. The Bazel build system is the primary tool for building MACE, with CMake available as an alternative. Docker-based development environments simplify the setup process by providing pre-configured environments with all necessary dependencies.

For platform-specific optimizations and detailed usage instructions, refer to the specific documentation for each target platform:
- For Android-specific details, see [Supported Platforms and Hardware](#1.2)
- For hardware backend specifics, see [Hardware Backends](#5)

---

