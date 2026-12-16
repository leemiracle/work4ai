<!-- source: DeepWiki mcp.deepwiki.com · repo LeelaChessZero/lc0 · page 9 Continuous Integration and Deployment · fetched 2026-11-13 -->

# Continuous Integration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/Dockerfile](.circleci/Dockerfile)
- [.circleci/config.yml](.circleci/config.yml)
- [.clang-format](.clang-format)
- [.gitmodules](.gitmodules)
- [appveyor.yml](appveyor.yml)
- [cross-files/aarch64-darwin](cross-files/aarch64-darwin)
- [cross-files/aarch64-linux-android](cross-files/aarch64-linux-android)
- [cross-files/armv7a-linux-android](cross-files/armv7a-linux-android)
- [cross-files/x86_64-darwin](cross-files/x86_64-darwin)
- [scripts/appveyor_android_build.cmd](scripts/appveyor_android_build.cmd)
- [scripts/appveyor_android_package.cmd](scripts/appveyor_android_package.cmd)
- [scripts/appveyor_win_build.cmd](scripts/appveyor_win_build.cmd)
- [subprojects/protobuf.wrap](subprojects/protobuf.wrap)

</details>



This document describes the automated build, test, and deployment infrastructure for lc0. The system uses AppVeyor for Windows/Android builds and CircleCI for Linux/macOS builds, handling multiple backend configurations, dependency management, optimization passes, and automated release packaging.

For information about the build system itself (Meson configuration and backend detection), see [Build System Architecture](#2.1). For backend compilation details, see [Neural Network System](#6).

## Overview

The CI/CD system orchestrates builds across multiple neural network backends (CUDA, cuDNN, ONNX, OpenBLAS, DNNL, DirectX12, OpenCL, Android), manages third-party dependencies through caching, applies Profile-Guided Optimization (PGO) for release builds, executes test suites, packages executables with required runtime libraries, and deploys release artifacts to GitHub.

The primary CI/CD platforms are:
*   **AppVeyor**: Windows and Android builds, configured via [appveyor.yml:1-198]().
*   **CircleCI**: Linux (Ubuntu) and macOS (Intel/ARM universal) builds, configured via [.circleci/config.yml:1-137]().

**Sources:** [appveyor.yml:1-198](), [.circleci/config.yml:1-137]()

## CI/CD Pipeline Architecture

```mermaid
flowchart TB
    subgraph Trigger["Trigger Events"]
        Push["Git Push"]
        Tag["Git Tag"]
    end
    
    subgraph Platforms["CI Platforms"]
        AppVeyor["AppVeyor (Windows/Android)"]
        CircleCI["CircleCI (Linux/macOS)"]
    end

    subgraph Matrix["Build Matrix Dispatch"]
        MatrixConfig["appveyor.yml matrix"]
        CuDNN["gpu-nvidia-cudnn"]
        CUDA12["gpu-nvidia-cuda12"]
        CPUDNNL["cpu-dnnl"]
        ONNX["onnx"]
        Android["android"]
        LinuxGCC["Linux GCC (CircleCI)"]
        MacUniversal["macOS Universal (CircleCI)"]
    end
    
    subgraph Install["Dependency Installation"]
        CheckCache["Check C:\cache (AppVeyor)"]
        AptInstall["apt-get install (Linux)"]
        DownloadDeps["Download Dependencies"]
        InstallCUDA["Install CUDA Toolkit"]
        InstallONNX["Install ONNX Runtime"]
    end
    
    subgraph Build["Build Process"]
        MesonConfig["meson build"]
        MSBuild["msbuild lc0.sln (Win)"]
        Ninja["ninja (Linux/Mac)"]
        PGO["PGO (Release Only)"]
    end
    
    subgraph Package["Packaging & Deployment"]
        CollectArtifacts["Collect Executables"]
        CreateZip["Create Archives"]
        AndroidAPK["Create .apk"]
        UploadGitHub["Upload to GitHub Releases"]
    end
    
    Push --> Platforms
    Tag --> Platforms
    
    Platforms --> MatrixConfig
    MatrixConfig --> CuDNN
    MatrixConfig --> CUDA12
    MatrixConfig --> ONNX
    MatrixConfig --> Android
    MatrixConfig --> LinuxGCC
    MatrixConfig --> MacUniversal
    
    CuDNN --> CheckCache
    LinuxGCC --> AptInstall
    
    CheckCache --> DownloadDeps
    AptInstall --> DownloadDeps
    
    DownloadDeps --> MesonConfig
    MesonConfig --> MSBuild
    MesonConfig --> Ninja
    
    MSBuild --> PGO
    PGO --> CollectArtifacts
    Ninja --> CollectArtifacts
    
    CollectArtifacts --> CreateZip
    CollectArtifacts --> AndroidAPK
    CreateZip --> UploadGitHub
    AndroidAPK --> UploadGitHub
```

**Sources:** [appveyor.yml:1-198](), [.circleci/config.yml:1-137](), [scripts/appveyor_win_build.cmd:1-31]()

## Build Matrix Configuration

The CI system defines a build matrix in [appveyor.yml:7-17]() and jobs in [.circleci/config.yml:2-100]() that spawn parallel build jobs for different backend configurations.

| Configuration Name | Platform | Backend Type | Key Libraries | Tag-Only Build |
|-------------------|----------|--------------|---------------|----------------|
| `gpu-nvidia-cudnn` | Windows | GPU | CUDA 10.1, cuDNN | Yes |
| `gpu-nvidia-cuda12`| Windows | GPU | CUDA 12.9, CUTLASS | No |
| `cpu-dnnl`        | Windows | CPU | DNNL 1.5.0 | Yes |
| `onnx`            | Windows | GPU/Multi | ONNX Runtime 1.22.1 | No |
| `android`         | Android  | Mobile | OpenBLAS (ARM) | No |
| `build`           | Linux    | GPU/ONNX | CUDA 11.6, ONNX 1.22 | No |
| `mac`             | macOS    | Metal/CPU | ISPC 1.21.0 | Tag-Only |

**Sources:** [appveyor.yml:7-27](), [.circleci/config.yml:2-41](), [.circleci/config.yml:42-81]()

## Dependency Management and Caching

### Windows (AppVeyor)
The system maintains a persistent cache at `C:\cache` [appveyor.yml:125-131]() to avoid re-downloading dependencies. It manages specific versions of:
*   **CUDA/cuDNN**: Versions 10.1, 11.1, and 12.9 [appveyor.yml:76-96]().
*   **ONNX Runtime**: Version 1.22.1 (DirectML and GPU variants) [appveyor.yml:62-67]().
*   **Libraries**: mimalloc v1.8.7 [appveyor.yml:101-104](), Abseil [appveyor.yml:105-108](), and OpenBLAS [appveyor.yml:68-69]().

### Linux/macOS (CircleCI)
CircleCI uses Docker images for Linux builds (e.g., `nvidia/cuda:11.6.1-cudnn8-devel-ubuntu20.04`) [.circleci/config.yml:5](). For macOS, it installs tools like `ispc` and `meson` via `pip3` and `curl` [.circleci/config.yml:49-54]().

**Sources:** [appveyor.yml:56-131](), [.circleci/config.yml:8-19]()

## Build Process

### Windows MSVC Build
Windows builds utilize `msbuild` against the generated `.sln` file [scripts/appveyor_win_build.cmd:3](). Release builds for tagged versions often use Profile-Guided Optimization (PGO):
1.  **PGInstrument**: Build instrumented binary [scripts/appveyor_win_build.cmd:5]().
2.  **Profile**: Run `lc0 benchmark` to generate profile data [scripts/appveyor_win_build.cmd:18]().
3.  **PGOptimize**: Re-compile using the profile for performance [scripts/appveyor_win_build.cmd:21]().

### Linux and macOS Ninja Build
Linux and macOS builds use `meson` and `ninja` directly [.circleci/config.yml:33-41](). macOS builds are unique as they produce a universal binary by building for both `x86_64` and `arm64` and merging them with `lipo` [.circleci/config.yml:68-69]().

```mermaid
graph LR
    subgraph macOS_Build["macOS Universal Binary"]
        M_X86["Build x86_64<br/>(cross-files/x86_64-darwin)"]
        M_ARM["Build arm64<br/>(native/cross)"]
        Lipo["lipo -create"]
        Universal["lc0-macos_universal"]
    end
    M_X86 --> Lipo
    M_ARM --> Lipo
    Lipo --> Universal
```

**Sources:** [scripts/appveyor_win_build.cmd:1-21](), [.circleci/config.yml:58-69](), [cross-files/x86_64-darwin:1-28]()

## Testing Infrastructure

Tests are primarily executed for the `onnx` build on Windows [appveyor.yml:50]().
*   **Environment**: Requires Syzygy tablebases downloaded to `C:\cache\syzygy` [appveyor.yml:116-123]().
*   **Execution**: Uses `meson test` [appveyor.yml:191]().
*   **Reporting**: Test results in JUnit XML format are uploaded to the AppVeyor API [appveyor.yml:194-196]().

**Sources:** [appveyor.yml:188-197]()

## Packaging and Deployment

### Release Artifacts
The packaging process [scripts/appveyor_win_package.cmd:1-72]() bundles the executable with:
*   Neural network weights (`.pb.gz`) [appveyor.yml:51-54]().
*   Runtime DLLs (mimalloc, CUDA, OpenBLAS, etc.) [scripts/appveyor_win_build.cmd:8-17]().
*   Installation scripts like `install-trt.cmd` [dist/install-trt.cmd:1-100]() or `install-dml.cmd` [dist/install-dml.cmd:1-25]().

### Deployment Logic
Deployment to GitHub Releases is triggered by tags:
*   **AppVeyor**: Deploys `.zip` and `.apk` files using an encrypted auth token [appveyor.yml:178-187]().
*   **CircleCI**: Uses the GitHub CLI (`gh`) to upload the macOS universal binary [.circleci/config.yml:105-118]().

For details on Windows packaging, see [AppVeyor Windows CI/CD](#9.1).

**Sources:** [appveyor.yml:160-187](), [.circleci/config.yml:112-118](), [scripts/appveyor_win_package.cmd:1-72]()

## Android Deployment

Android builds generate `.so` libraries for `arm64-v8a` and `armeabi-v7a` [scripts/appveyor_android_package.cmd:6-7](). These are bundled into an APK using the `chessenginesupport-androidlib` wrapper [scripts/appveyor_android_package.cmd:1](). The process includes:
1.  Building `lc0` binaries for Android using cross-files [cross-files/aarch64-linux-android:1-25]().
2.  Stripping symbols [scripts/appveyor_android_build.cmd:3]().
3.  Assembling the APK via `gradlew assemble` [scripts/appveyor_android_package.cmd:16]().

**Sources:** [scripts/appveyor_android_package.cmd:1-18](), [cross-files/aarch64-linux-android:1-25]()

---

