<!-- source: DeepWiki mcp.deepwiki.com · repo miek/inspectrum · page 3 Development and Build · fetched 2026-11-16 -->

# Development and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)

</details>



This document provides an overview of the development workflow and build infrastructure for inspectrum. It covers the build system architecture, continuous integration pipeline, and cross-platform support mechanisms that enable reliable development and distribution of the signal analysis application.

For detailed information about the CMake build configuration and project structure, see [Build Configuration](#3.1). For specifics about the automated testing and CI/CD pipeline, see [Continuous Integration](#3.2).

## Build System Architecture

Inspectrum uses a CMake-based build system designed for cross-platform compatibility across macOS and Ubuntu Linux distributions. The build architecture follows a modular approach with the main project configuration delegating to source-specific build rules.

### Build System Overview

```mermaid
flowchart TD
    subgraph "Project Configuration"
        CMakeMain["CMakeLists.txt"]
        SrcCMake["src/CMakeLists.txt"]
    end
    
    subgraph "Dependencies"
        FFTW["libfftw3-dev"]
        Liquid["libliquid-dev"] 
        Qt["qtbase5-dev / qt@5"]
    end
    
    subgraph "Build Targets"
        Inspectrum["inspectrum executable"]
        Tests["test targets"]
    end
    
    subgraph "Platform-Specific"
        Ubuntu["Ubuntu 20.04/22.04"]
        macOS["macOS (Homebrew)"]
    end
    
    CMakeMain --> SrcCMake
    CMakeMain --> Tests
    
    FFTW --> Inspectrum
    Liquid --> Inspectrum
    Qt --> Inspectrum
    
    SrcCMake --> Inspectrum
    
    Ubuntu --> FFTW
    Ubuntu --> Liquid  
    Ubuntu --> Qt
    
    macOS --> FFTW
    macOS --> Liquid
    macOS --> Qt
```

Sources: [CMakeLists.txt:1-6](), [.github/workflows/build.yml:26-34]()

The main build configuration requires CMake 3.1 minimum and enables testing support through the `enable_testing()` directive. The project structure separates the main configuration from source-specific build rules by delegating to `src/CMakeLists.txt`.

## Continuous Integration Pipeline

The CI/CD pipeline uses GitHub Actions to provide automated building and testing across multiple operating system platforms. The workflow is configured to run on pushes, pull requests, and weekly scheduled builds.

### CI/CD Workflow Architecture

```mermaid
flowchart LR
    subgraph "Trigger Events"
        Push["git push"]
        PR["pull_request"] 
        Schedule["weekly cron"]
    end
    
    subgraph "Build Matrix"
        macOS["macos-latest"]
        Ubuntu22["ubuntu-22.04"]
        Ubuntu20["ubuntu-20.04"]
    end
    
    subgraph "Build Steps"
        Checkout["actions/checkout@v2"]
        InstallDeps["Install Dependencies"]
        CreateBuild["Create Build Environment"] 
        Configure["Configure CMake"]
        Build["cmake --build"]
        Test["ctest -C Release"]
    end
    
    Push --> macOS
    PR --> macOS
    Schedule --> macOS
    
    Push --> Ubuntu22
    PR --> Ubuntu22
    Schedule --> Ubuntu22
    
    Push --> Ubuntu20
    PR --> Ubuntu20
    Schedule --> Ubuntu20
    
    macOS --> Checkout
    Ubuntu22 --> Checkout
    Ubuntu20 --> Checkout
    
    Checkout --> InstallDeps
    InstallDeps --> CreateBuild
    CreateBuild --> Configure
    Configure --> Build
    Build --> Test
```

Sources: [.github/workflows/build.yml:1-53]()

The build matrix strategy ensures compatibility across different platforms by testing on the latest macOS and two Ubuntu LTS versions. Each platform uses its native package manager for dependency installation.

## Environment Configuration

The build system relies on several key environment variables and configuration parameters:

| Variable | Purpose | Default Value |
|----------|---------|---------------|
| `BUILD_TYPE` | CMake build configuration | `Release` |
| `CMAKE_PREFIX_PATH` | Qt5 location (macOS only) | `/opt/homebrew/opt/qt@5` |

Sources: [.github/workflows/build.yml:11-14]()

The `CMAKE_PREFIX_PATH` is specifically configured for macOS to handle Qt5 as a keg-only Homebrew package, ensuring the build system can locate Qt libraries correctly.

## Platform-Specific Dependencies

### macOS Dependencies
The macOS build uses Homebrew to install required libraries:
- `fftw` - Fast Fourier Transform library
- `liquid-dsp` - Digital signal processing library  
- `qt@5` - Qt5 framework (keg-only package)

### Ubuntu Dependencies  
Ubuntu builds use APT package manager for system libraries:
- `libfftw3-dev` - FFTW development headers
- `libliquid-dev` - Liquid-DSP development headers
- `qtbase5-dev` - Qt5 base development package

Sources: [.github/workflows/build.yml:26-34]()

## Build Process Flow

The standardized build process follows these phases across all platforms:

1. **Environment Setup**: Create isolated build directory using `cmake -E make_directory`
2. **Configuration**: Run `cmake` with build type specification from the workspace
3. **Compilation**: Execute `cmake --build` with release configuration  
4. **Testing**: Run `ctest -C $BUILD_TYPE` to execute test suite

Sources: [.github/workflows/build.yml:36-52]()

This consistent build approach ensures reproducible builds across development and CI environments, with the build type controlled by the `BUILD_TYPE` environment variable for flexibility between debug and release configurations.

---

