<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT · page 2 Building From Source · fetched 2026-11-17 -->

# Building From Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [VERSION](VERSION)
- [cmake/toolchains/cmake_qnx.toolchain](cmake/toolchains/cmake_qnx.toolchain)
- [cmake/toolchains/cmake_qnx_safe.toolchain](cmake/toolchains/cmake_qnx_safe.toolchain)
- [docker/rockylinux8.Dockerfile](docker/rockylinux8.Dockerfile)
- [docker/rockylinux9.Dockerfile](docker/rockylinux9.Dockerfile)
- [docker/ubuntu-22.04.Dockerfile](docker/ubuntu-22.04.Dockerfile)
- [docker/ubuntu-24.04-aarch64.Dockerfile](docker/ubuntu-24.04-aarch64.Dockerfile)
- [docker/ubuntu-24.04.Dockerfile](docker/ubuntu-24.04.Dockerfile)
- [docker/ubuntu-cross-aarch64.Dockerfile](docker/ubuntu-cross-aarch64.Dockerfile)
- [include/NvInferVersion.h](include/NvInferVersion.h)
- [samples/CMakeLists.txt](samples/CMakeLists.txt)
- [samples/common/CMakeLists.txt](samples/common/CMakeLists.txt)
- [samples/sampleCudla/CMakeLists.txt](samples/sampleCudla/CMakeLists.txt)
- [samples/trtSafeExec/trtSafeExec.cpp](samples/trtSafeExec/trtSafeExec.cpp)
- [samples/trtexec/trtexec.cpp](samples/trtexec/trtexec.cpp)

</details>



## Purpose and scope

This page outlines the source-build path for TensorRT OSS: obtain the repository and its submodules, install the required dependencies and matching TensorRT GA package, then configure and invoke the CMake build. It is a parent overview; for implementation details, see [Build System Architecture](#2.1), [Docker Build Environments](#2.2), and [Cross-Compilation and Toolchains](#2.3). [README.md:43-107]()

Sources: [README.md:43-107]()

## Build workflow at a glance

A source build combines TensorRT OSS code with the TensorRT GA libraries and CUDA toolkit. The root `CMakeLists.txt` configures the build, selects components, and discovers those dependencies. [README.md:45-67]()[CMakeLists.txt:18-21]()[CMakeLists.txt:89-113]()

**Diagram: From repository checkout to configured build**

```mermaid
flowchart LR
    clone["git clone"] --> checkout["TensorRT repository"]
    checkout --> submodules["git submodule update --init --recursive"]
    submodules --> deps["TensorRT GA + CUDA + build dependencies"]
    deps --> cmake["CMakeLists.txt"]
    cmake --> options["BUILD_PLUGINS / BUILD_PARSERS / BUILD_SAMPLES"]
    options --> outputs["Configured TensorRT OSS build"]
```

Sources: [README.md:90-107]()[CMakeLists.txt:48-54]()

## Get the source and prepare dependencies

Clone the `main` branch and initialize its submodules recursively before configuring the build. The repository’s prerequisites include a TensorRT GA build, CUDA, CMake, Python, and common build utilities; cuDNN is listed as optional. The README identifies TensorRT 11.4.0.106 and recommends CUDA 13.4.0 or 12.9.0 for this source snapshot. [README.md:45-67]()[README.md:90-107]()[VERSION:1-1]()

The TensorRT GA libraries can be supplied by an installed or extracted package. The README notes that the OSS build container includes TensorRT libraries, so users building inside that container can skip the separate package-path setup. [README.md:100-107]()

Sources: [README.md:45-67]()[README.md:90-107]()[VERSION:1-1]()

## Configure and build

CMake is the entry point for the build. The root configuration requires CMake 3.31, enables C++ and CUDA, and defines top-level options for plugins, parsers, samples, safety samples, Python bindings, and tests. [CMakeLists.txt:18-21]()[CMakeLists.txt:34-39]()[CMakeLists.txt:48-55]()

Which components are built depends on the selected options and the TensorRT package discovered by CMake. The root configuration finds CUDA and selects a TensorRT package variant based on the safety-sample and safety-inference-only settings. [CMakeLists.txt:89-97]()[CMakeLists.txt:105-113]()

**Diagram: Natural-language build choices mapped to CMake entities**

```mermaid
flowchart TB
    goal["Build plugins"] --> build_plugins["BUILD_PLUGINS"]
    goal2["Build parsers"] --> build_parsers["BUILD_PARSERS"]
    goal3["Build samples"] --> build_samples["BUILD_SAMPLES"]
    goal4["Build safety samples"] --> build_safe_samples["BUILD_SAFE_SAMPLES"]
    build_safe_samples --> safety_mode["TRT_SAFETY_INFERENCE_ONLY"]
    build_plugins --> root["CMakeLists.txt"]
    build_parsers --> root
    build_samples --> root
    safety_mode --> root
```

Sources: [CMakeLists.txt:48-59]()

For the build-system structure, target setup, CMake options, CUDA architecture selection, and helper modules, see [Build System Architecture](#2.1). For the repository’s broader component layout, see [TensorRT Overview](#1). [CMakeLists.txt:18-21]()[CMakeLists.txt:48-55]()

Sources: [CMakeLists.txt:18-21]()[CMakeLists.txt:48-55]()

## Choose a build environment

A native build uses the host’s CUDA toolkit, TensorRT GA package, and CMake installation. Dockerfiles provide an alternative environment with build dependencies and TensorRT setup; the available files include Ubuntu and Rocky Linux configurations, as well as an aarch64 cross-compilation environment. [README.md:45-74]()[docker/ubuntu-22.04.Dockerfile:18-23]()[docker/rockylinux8.Dockerfile:18-23]()[docker/rockylinux9.Dockerfile:18-23]()[docker/ubuntu-cross-aarch64.Dockerfile:18-25]()

The cross-aarch64 Dockerfile installs an aarch64 GNU compiler and CUDA cross-compilation tools. Its TensorRT download logic maps CUDA 13.x to TensorRT’s CUDA 13.4 package and CUDA 12.x to CUDA 12.9. [docker/ubuntu-cross-aarch64.Dockerfile:39-59]()[docker/ubuntu-cross-aarch64.Dockerfile:93-108]()

**Diagram: Build environment names mapped to repository entities**

```mermaid
flowchart LR
    linux["Ubuntu native environment"] --> ubuntu22["docker/ubuntu-22.04.Dockerfile"]
    linux --> rocky8["docker/rockylinux8.Dockerfile"]
    linux --> rocky9["docker/rockylinux9.Dockerfile"]
    arm["aarch64 cross environment"] --> cross_docker["docker/ubuntu-cross-aarch64.Dockerfile"]
    cross_docker --> compiler["g++-aarch64-linux-gnu"]
    cross_docker --> cuda_cross["cuda-cross-sbsa"]
```

Sources: [docker/ubuntu-22.04.Dockerfile:18-23]()[docker/rockylinux8.Dockerfile:18-23]()[docker/rockylinux9.Dockerfile:18-23]()[docker/ubuntu-cross-aarch64.Dockerfile:39-59]()[docker/ubuntu-cross-aarch64.Dockerfile:93-108]()

For supported Dockerfiles, build and launch helper scripts, and CUDA-to-TensorRT package mapping, see [Docker Build Environments](#2.2). For native and cross-compilation toolchain choices, see [Cross-Compilation and Toolchains](#2.3). [docker/ubuntu-cross-aarch64.Dockerfile:18-25]()[docker/ubuntu-cross-aarch64.Dockerfile:93-108]()

Sources: [docker/ubuntu-cross-aarch64.Dockerfile:18-25]()[docker/ubuntu-cross-aarch64.Dockerfile:93-108]()

## Cross-compilation

Cross-compilation adds a target platform and toolchain to the common source-build flow. For example, the QNX toolchain configures an aarch64 target and requires the `QNX_HOST` and `QNX_TARGET` environment variables; it also expects CUDA configuration. [cmake/toolchains/cmake_qnx.toolchain:17-38]()

The QNX-safe toolchain has additional SafeCUDA-specific configuration, including compiler flags and library paths. These platform-specific requirements are handled in the toolchain files rather than in the high-level checkout workflow. [cmake/toolchains/cmake_qnx_safe.toolchain:67-89]()[cmake/toolchains/cmake_qnx_safe.toolchain:109-136]()

For supported toolchains and their platform-specific setup, see [Cross-Compilation and Toolchains](#2.3). [cmake/toolchains/cmake_qnx.toolchain:17-38]()[cmake/toolchains/cmake_qnx_safe.toolchain:67-89]()

Sources: [cmake/toolchains/cmake_qnx.toolchain:17-38]()[cmake/toolchains/cmake_qnx_safe.toolchain:67-89]()[cmake/toolchains/cmake_qnx_safe.toolchain:109-136]

---

