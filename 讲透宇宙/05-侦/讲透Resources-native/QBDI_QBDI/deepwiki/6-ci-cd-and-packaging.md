<!-- source: DeepWiki mcp.deepwiki.com · repo QBDI/QBDI · page 6 CI/CD and Packaging · fetched 2026-11-16 -->

# CI/CD and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android.yml](.github/workflows/android.yml)
- [.github/workflows/clang_format.yml](.github/workflows/clang_format.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [.github/workflows/python_linux.yml](.github/workflows/python_linux.yml)
- [.github/workflows/python_osx.yml](.github/workflows/python_osx.yml)
- [.github/workflows/python_windows.yml](.github/workflows/python_windows.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)

</details>



This document covers QBDI's continuous integration, continuous deployment, and packaging systems. It explains how the project builds, tests, and distributes packages across multiple platforms and architectures through automated GitHub Actions workflows and Docker-based packaging systems.

For information about the underlying build system configuration, see [Build System](#5). For details about specific build options and CMake configuration, see [CMake Configuration](#5.1).

## CI/CD Pipeline Overview

QBDI uses GitHub Actions to automate building, testing, and packaging across multiple platforms. The system produces both native QBDI packages and Python wheels (PyQBDI) for distribution.

### Workflow Architecture

```mermaid
graph TB
    subgraph "Source Control"
        Git["Git Repository"]
        Master["master branch"]
        DevNext["dev-next branch"]
        PR["Pull Requests"]
    end
    
    subgraph "GitHub Actions Triggers"
        PushTrigger["Push Events"]
        PRTrigger["PR Events"]
        ManualTrigger["workflow_dispatch"]
    end
    
    subgraph "Build Workflows"
        NativeLinux[".github/workflows/linux.yml"]
        NativeWindows[".github/workflows/windows.yml"]
        NativeOSX[".github/workflows/osx.yml"]
        AndroidBuild[".github/workflows/android.yml"]
        PythonLinux[".github/workflows/python_linux.yml"]
        PythonWindows[".github/workflows/python_windows.yml"]
        PythonOSX[".github/workflows/python_osx.yml"]
        FormatCheck[".github/workflows/clang_format.yml"]
    end
    
    subgraph "Build Outputs"
        NativePackages["Native Packages<br/>.tar.gz, .pkg, .exe"]
        PythonWheels["Python Wheels<br/>.whl files"]
        DockerImages["Docker Images"]
        TestResults["Test Results"]
    end
    
    Git --> PushTrigger
    Git --> PRTrigger
    Git --> ManualTrigger
    
    PushTrigger --> NativeLinux
    PushTrigger --> NativeWindows
    PushTrigger --> NativeOSX
    PushTrigger --> AndroidBuild
    
    PRTrigger --> NativeLinux
    PRTrigger --> NativeWindows
    PRTrigger --> NativeOSX
    PRTrigger --> FormatCheck
    
    ManualTrigger --> PythonLinux
    ManualTrigger --> PythonWindows
    ManualTrigger --> PythonOSX
    
    NativeLinux --> NativePackages
    NativeWindows --> NativePackages
    NativeOSX --> NativePackages
    AndroidBuild --> NativePackages
    
    PythonLinux --> PythonWheels
    PythonWindows --> PythonWheels
    PythonOSX --> PythonWheels
    
    NativeLinux --> TestResults
    NativeWindows --> TestResults
    NativeOSX --> TestResults
```

**Sources:** [.github/workflows/linux.yml:1-122](), [.github/workflows/windows.yml:1-82](), [.github/workflows/osx.yml:1-129](), [.github/workflows/android.yml:1-91](), [.github/workflows/python_linux.yml:1-53](), [.github/workflows/python_windows.yml:1-81](), [.github/workflows/python_osx.yml:1-113](), [.github/workflows/clang_format.yml:1-25]()

## GitHub Actions Workflows

### Native Package Workflows

The native package workflows build and test QBDI for each target platform using CMake and CPack.

#### Linux Workflow Architecture

```mermaid
graph TB
    subgraph "linux.yml Workflow"
        LinuxTrigger["Push/PR to master/dev-next"]
        LinuxMatrix["Build Matrix<br/>QBDI_ARCH: X86_64, X86"]
        ARMMatrix["ARM Matrix<br/>QBDI_ARCH: AARCH64, ARM"]
    end
    
    subgraph "Docker Infrastructure"
        DockerLogin["docker/login-action"]
        ImgBuild["docker/ci_linux/img_build.sh"]
        QBDIBuild["docker/ci_linux/qbdi.sh"]
        ARMImgBuild["docker/ci_linux_arm/images/img_build.sh"]
        ARMQBDIBuild["docker/ci_linux_arm/build_qbdi_linux.sh"]
    end
    
    subgraph "Caching Strategy"
        CcacheCache["ccache Cache<br/>~/.ccache"]
        ThirdPartyCache["Third-party Cache<br/>third-party/"]
        TestCache["Test Cache<br/>tools/validation_runner/travis_db"]
    end
    
    subgraph "Build Outputs"
        X86Package["QBDI-*-linux-X86.tar.gz"]
        X64Package["QBDI-*-linux-X86_64.tar.gz"]
        ARMPackage["QBDI-*-linux-ARM.tar.gz"]
        AArch64Package["QBDI-*-linux-AARCH64.tar.gz"]
    end
    
    LinuxTrigger --> LinuxMatrix
    LinuxTrigger --> ARMMatrix
    
    LinuxMatrix --> DockerLogin
    LinuxMatrix --> ImgBuild
    LinuxMatrix --> QBDIBuild
    
    ARMMatrix --> ARMImgBuild
    ARMMatrix --> ARMQBDIBuild
    
    DockerLogin --> ImgBuild
    
    LinuxMatrix --> CcacheCache
    LinuxMatrix --> ThirdPartyCache
    LinuxMatrix --> TestCache
    
    QBDIBuild --> X86Package
    QBDIBuild --> X64Package
    ARMQBDIBuild --> ARMPackage
    ARMQBDIBuild --> AArch64Package
```

**Sources:** [.github/workflows/linux.yml:11-66](), [.github/workflows/linux.yml:67-122]()

#### Platform-Specific Build Configurations

| Platform | Runner | Architectures | Package Format | Test Execution |
|----------|---------|---------------|----------------|----------------|
| Linux | ubuntu-latest | X86, X86_64, ARM, AARCH64 | .tar.gz | Docker-based |
| Windows | windows-latest | X86, X86_64 | .exe | Native |
| macOS | macos-13/macos-14 | X86_64, AARCH64 | .pkg | Native |
| Android | ubuntu-22.04 | X86, X86_64, ARM, AARCH64 | .tar.gz | Cross-compile only |

**Sources:** [.github/workflows/linux.yml:13-16](), [.github/workflows/windows.yml:13-21](), [.github/workflows/osx.yml:12-16](), [.github/workflows/android.yml:11-24]()

### Python Package Workflows

The Python workflows build PyQBDI wheels using the Python `build` module and platform-specific toolchains.

#### Python Build Matrix

```mermaid
graph TB
    subgraph "Python Version Matrix"
        Py38["Python 3.8"]
        Py39["Python 3.9"]
        Py310["Python 3.10"]
        Py311["Python 3.11"]
        Py312["Python 3.12"]
        Py313["Python 3.13"]
    end
    
    subgraph "Platform Workflows"
        LinuxPy["python_linux.yml<br/>Docker-based"]
        WindowsPy["python_windows.yml<br/>Native MSVC"]
        OSXPy["python_osx.yml<br/>Native Brew"]
    end
    
    subgraph "Architecture Support"
        LinuxArch["Linux: X86, X86_64"]
        WinArch["Windows: X86, X86_64"]
        OSXArch["macOS: X86_64, AARCH64"]
    end
    
    subgraph "Build Tools"
        PythonBuild["python -m build -w"]
        SetupTools["setuptools, wheel"]
        DockerBuild["docker/ci_python_linux/"]
        MSVC["MSVC + sccache"]
        Brew["Homebrew + ccache"]
    end
    
    Py38 --> LinuxPy
    Py39 --> LinuxPy
    Py310 --> LinuxPy
    Py311 --> LinuxPy
    Py312 --> LinuxPy
    Py313 --> LinuxPy
    
    Py38 --> WindowsPy
    Py39 --> WindowsPy
    Py310 --> WindowsPy
    Py311 --> WindowsPy
    Py312 --> WindowsPy
    Py313 --> WindowsPy
    
    Py310 --> OSXPy
    Py311 --> OSXPy
    Py312 --> OSXPy
    Py313 --> OSXPy
    
    LinuxPy --> LinuxArch
    WindowsPy --> WinArch
    OSXPy --> OSXArch
    
    LinuxPy --> DockerBuild
    WindowsPy --> MSVC
    OSXPy --> Brew
    
    DockerBuild --> PythonBuild
    MSVC --> PythonBuild
    Brew --> PythonBuild
```

**Sources:** [.github/workflows/python_linux.yml:10-14](), [.github/workflows/python_windows.yml:10-19](), [.github/workflows/python_osx.yml:10-16]()

## Docker-Based Packaging System

Linux builds use Docker containers to ensure consistent build environments and enable cross-compilation for ARM architectures.

### Docker Build Infrastructure

```mermaid
graph TB
    subgraph "Docker Scripts"
        ImgBuildScript["docker/ci_linux/img_build.sh"]
        QBDIScript["docker/ci_linux/qbdi.sh"]
        PyImgScript["docker/ci_python_linux/img_build.sh"]
        PyWhlScript["docker/ci_python_linux/whl_build.sh"]
        ARMImgScript["docker/ci_linux_arm/images/img_build.sh"]
        ARMBuildScript["docker/ci_linux_arm/build_qbdi_linux.sh"]
    end
    
    subgraph "Build Environments"
        X86Container["ci_linux Container<br/>X86/X86_64"]
        ARMContainer["ci_linux_arm Container<br/>ARM/AARCH64"]
        PythonContainer["ci_python_linux Container<br/>Python wheels"]
    end
    
    subgraph "Build Process"
        CMakeConfig["CMake Configuration"]
        NinjaBuild["Ninja Build"]
        CPackPackage["CPack Packaging"]
        PythonBuild["Python Wheel Build"]
    end
    
    subgraph "Outputs"
        LinuxTarGz["QBDI-*-linux-*.tar.gz"]
        PythonWheel["PyQBDI-*.whl"]
    end
    
    ImgBuildScript --> X86Container
    PyImgScript --> PythonContainer
    ARMImgScript --> ARMContainer
    
    QBDIScript --> X86Container
    PyWhlScript --> PythonContainer
    ARMBuildScript --> ARMContainer
    
    X86Container --> CMakeConfig
    ARMContainer --> CMakeConfig
    PythonContainer --> PythonBuild
    
    CMakeConfig --> NinjaBuild
    NinjaBuild --> CPackPackage
    CPackPackage --> LinuxTarGz
    
    PythonBuild --> PythonWheel
```

**Sources:** [.github/workflows/linux.yml:56-60](), [.github/workflows/python_linux.yml:42-46](), [.github/workflows/linux.yml:110-113]()

## Caching Strategy

The CI system implements comprehensive caching to reduce build times and resource usage.

### Cache Types and Keys

| Cache Type | Platforms | Key Pattern | Purpose |
|------------|-----------|-------------|---------|
| ccache | Linux, macOS | `ccache-{platform}-{arch}-{config_hash}-{run_number}` | C++ compilation cache |
| sccache | Windows | `sccache-win-{arch}-{config_hash}-{python_version}-{run_number}` | MSVC compilation cache |
| third-party | All | `QBDI-third-party-{cmake_hash}` | Dependencies cache |
| test-cache | Linux | `test-linux-{arch}` | Validation test results |

### Cache Configuration

```mermaid
graph LR
    subgraph "Cache Actions"
        CacheAction["actions/cache@v4"]
        CacheKey["Cache Key Generation"]
        RestoreKeys["Restore Key Fallbacks"]
    end
    
    subgraph "Cache Paths"
        CcachePath["~/.ccache"]
        SccachePath["C:\\Users\\runner\\AppData\\Local\\Mozilla\\sccache"]
        ThirdPartyPath["third-party/"]
        TestPath["tools/validation_runner/travis_db"]
    end
    
    subgraph "Cache Configuration Files"
        CcacheConf[".github/workflows/ccache.conf"]
        CMakeFiles["**/CMakeLists.txt"]
        CMakeScripts["**/*.cmake"]
    end
    
    CacheAction --> CacheKey
    CacheKey --> RestoreKeys
    
    CacheKey --> CcachePath
    CacheKey --> SccachePath
    CacheKey --> ThirdPartyPath
    CacheKey --> TestPath
    
    CcacheConf --> CacheKey
    CMakeFiles --> CacheKey
    CMakeScripts --> CacheKey
```

**Sources:** [.github/workflows/linux.yml:28-36](), [.github/workflows/windows.yml:32-40](), [.github/workflows/osx.yml:29-37](), [.github/workflows/python_linux.yml:20-28]()

## Build Environment Configuration

### Environment Variables by Platform

**Linux Builds:**
- `QBDI_PLATFORM=linux`
- `QBDI_ARCH={X86_64|X86|ARM|AARCH64}`

**Windows Builds:**
- `QBDI_PLATFORM=windows`
- `SCCACHE_CACHE_SIZE=1G`
- `SCCACHE_DIR=C:\Users\runner\AppData\Local\Mozilla\sccache`

**macOS Builds:**
- `QBDI_PLATFORM=osx`
- `MACOSX_DEPLOYMENT_TARGET={10.14|11.0}`
- `_PYTHON_HOST_PLATFORM=macosx-{version}-{arch}`
- `ARCHFLAGS=-arch {x86_64|arm64}`

**Android Builds:**
- `QBDI_PLATFORM=android`
- `NDK_VERSION=r26c`
- `ANDROID_PLATFORM=23`

**Sources:** [.github/workflows/linux.yml:18-19](), [.github/workflows/windows.yml:22-25](), [.github/workflows/osx.yml:14-17](), [.github/workflows/android.yml:25-28]()

## Artifact Management

### Artifact Naming Convention

The workflows upload build artifacts using standardized naming patterns:

| Artifact Type | Naming Pattern | Example |
|---------------|----------------|---------|
| Native Linux | `package_linux_{ARCH}` | `package_linux_X86_64` |
| Native Windows | `package_Windows_{ARCH}` | `package_Windows_x64` |
| Native macOS | `package_OSX_{ARCH}` | `package_OSX_AARCH64` |
| Native Android | `package_android_{ARCH}` | `package_android_ARM` |
| Python Linux | `PyQBDI_linux_{ARCH}_python_{VERSION}` | `PyQBDI_linux_X86_64_python_3.12` |
| Python Windows | `PyQBDI_windows_{ARCH}_python_{VERSION}` | `PyQBDI_windows_X86_64_python_3.12` |
| Python macOS | `PyQBDI_OSX_{ARCH}_{VERSION}` | `PyQBDI_OSX_X86_64_3.12` |

### Artifact Upload Process

```mermaid
graph TB
    subgraph "Build Completion"
        BuildSuccess["Successful Build"]
        TestSuccess["Test Completion"]
        PackageCreation["Package Creation"]
    end
    
    subgraph "Artifact Upload"
        UploadAction["actions/upload-artifact@v4"]
        ArtifactNaming["Artifact Naming"]
        PathSpecification["Path Specification"]
    end
    
    subgraph "Storage Locations"
        GitHubArtifacts["GitHub Actions Artifacts"]
        BuildDir["build/ Directory"]
        DistDir["dist/ Directory"]
        OutWheelDir["outwheel/ Directory"]
    end
    
    BuildSuccess --> UploadAction
    TestSuccess --> UploadAction
    PackageCreation --> UploadAction
    
    UploadAction --> ArtifactNaming
    UploadAction --> PathSpecification
    
    ArtifactNaming --> GitHubArtifacts
    PathSpecification --> BuildDir
    PathSpecification --> DistDir
    PathSpecification --> OutWheelDir
```

**Sources:** [.github/workflows/linux.yml:61-65](), [.github/workflows/windows.yml:74-78](), [.github/workflows/python_linux.yml:47-51](), [.github/workflows/python_osx.yml:55-59]()

## Code Quality and Validation

The `clang_format.yml` workflow enforces code formatting standards across the codebase.

### Format Checking Process

```mermaid
graph TB
    subgraph "Format Check Workflow"
        FormatTrigger["Push/PR Events"]
        UbuntuRunner["ubuntu-22.04 Runner"]
        ClangVersion["CLANG_FORMAT_VERSION=15"]
    end
    
    subgraph "Dependencies"
        PythonSetup["Python 3.12 Setup"]
        ClangInstall["clang-format-15 Install"]
        CMakeLangInstall["cmakelang Install"]
    end
    
    subgraph "Format Validation"
        FormatScript[".github/format_check.sh"]
        ClangFormat["clang-format Validation"]
        CMakeFormat["CMake Format Validation"]
    end
    
    FormatTrigger --> UbuntuRunner
    UbuntuRunner --> ClangVersion
    
    UbuntuRunner --> PythonSetup
    UbuntuRunner --> ClangInstall
    UbuntuRunner --> CMakeLangInstall
    
    ClangInstall --> FormatScript
    CMakeLangInstall --> FormatScript
    
    FormatScript --> ClangFormat
    FormatScript --> CMakeFormat
```

**Sources:** [.github/workflows/clang_format.yml:5-22]()

---

