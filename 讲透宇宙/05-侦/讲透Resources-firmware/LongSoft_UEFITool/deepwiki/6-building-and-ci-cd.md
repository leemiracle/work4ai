<!-- source: DeepWiki mcp.deepwiki.com · repo LongSoft/UEFITool · page 6 Building and CI/CD · fetched 2026-11-16 -->

# Building and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [UEFIExtract/CMakeLists.txt](UEFIExtract/CMakeLists.txt)
- [UEFIExtract/meson.build](UEFIExtract/meson.build)
- [UEFIFind/CMakeLists.txt](UEFIFind/CMakeLists.txt)
- [UEFIFind/meson.build](UEFIFind/meson.build)
- [UEFITool/CMakeLists.txt](UEFITool/CMakeLists.txt)
- [UEFITool/uefitool.pro](UEFITool/uefitool.pro)
- [appstream/UEFITool.png](appstream/UEFITool.png)
- [appstream/appdata.xml](appstream/appdata.xml)
- [common/meson.build](common/meson.build)
- [fuzzing/CMakeLists.txt](fuzzing/CMakeLists.txt)
- [meson.build](meson.build)
- [version.h](version.h)

</details>



This document details the build systems and continuous integration/continuous deployment (CI/CD) pipeline for the UEFITool project. It covers how to build the project from source using various build systems, and explains how the automated build and release processes work.

## Overview

UEFITool uses multiple build systems to provide flexibility across different platforms and development environments. The project includes three main applications: the UEFITool GUI, UEFIExtract, and UEFIFind. These can be built using CMake (primary method), QMake (for the Qt-based GUI), or Meson (alternative build system).

The CI/CD pipeline uses GitHub Actions to automatically build, test, and deploy the software across multiple platforms, including Windows, macOS, Linux, and FreeBSD.

## Build Systems

UEFITool supports three primary build systems, each with different capabilities and use cases:

### Build System Comparison

| Build System | Components Supported | Prerequisites | Primary Use Case |
|--------------|----------------------|---------------|------------------|
| CMake        | All components       | CMake 3.22+   | Recommended for most users, works for all tools |
| QMake        | UEFITool GUI only    | Qt 5/6        | Traditional build method for the GUI application |
| Meson        | UEFIExtract, UEFIFind| Meson, Ninja  | Alternative for non-GUI components |

### CMake Build System

CMake is the primary build system and supports all components of the project. The repository contains multiple CMakeLists.txt files that define the build configuration:

- Root CMakeLists.txt: Configures the overall project
- UEFITool/CMakeLists.txt: Configures the GUI application
- UEFIExtract/CMakeLists.txt: Configures the UEFIExtract tool
- UEFIFind/CMakeLists.txt: Configures the UEFIFind tool
- fuzzing/CMakeLists.txt: Configures the fuzzing utilities

These files define the source files, dependencies, and build options for each component.

Sources: [CMakeLists.txt:1-8](), [UEFITool/CMakeLists.txt:1-146](), [UEFIExtract/CMakeLists.txt:1-92](), [UEFIFind/CMakeLists.txt:1-82]()

### Meson Build System

Meson provides an alternative build system primarily for the command-line tools. It's defined in:

- Root meson.build: Configures the overall project
- common/meson.build: Defines common libraries
- UEFIExtract/meson.build: Configures UEFIExtract
- UEFIFind/meson.build: Configures UEFIFind

Sources: [meson.build:1-13](), [common/meson.build:1-64](), [UEFIExtract/meson.build:1-18](), [UEFIFind/meson.build:1-17]()

### QMake Build System

For the Qt-based GUI application, a QMake project file is provided in UEFITool/uefitool.pro. This is the traditional method for building Qt applications and works with both Qt5 and Qt6.

Sources: [UEFITool/uefitool.pro:1-190]()

## Build Process Diagram

The following diagram illustrates the build process for the UEFITool project:

```mermaid
flowchart TD
    subgraph "Source Code"
        CommonCode["Common Code"]
        UEFIToolSource["UEFITool Source"]
        UEFIExtractSource["UEFIExtract Source"]
        UEFIFindSource["UEFIFind Source"]
    end

    subgraph "Build Systems"
        CMake["CMake Build System"]
        QMake["QMake Build System"]
        Meson["Meson Build System"]
    end

    subgraph "Dependencies"
        Qt["Qt Framework"]
        zlib["zlib Library"]
        lzma["LZMA Library"]
    end

    subgraph "Build Artifacts"
        UEFIToolGUI["UEFITool GUI"]
        UEFIExtractCLI["UEFIExtract CLI"]
        UEFIFindCLI["UEFIFind CLI"]
    end

    CommonCode --> CMake
    UEFIToolSource --> CMake
    UEFIExtractSource --> CMake
    UEFIFindSource --> CMake

    UEFIToolSource --> QMake
    CommonCode --> QMake

    CommonCode --> Meson
    UEFIExtractSource --> Meson
    UEFIFindSource --> Meson

    CMake --> UEFIToolGUI
    CMake --> UEFIExtractCLI
    CMake --> UEFIFindCLI

    QMake --> UEFIToolGUI

    Meson --> UEFIExtractCLI
    Meson --> UEFIFindCLI

    Qt --> QMake
    Qt --> CMake
    zlib --> CMake
    zlib --> Meson
    lzma --> CMake
    lzma --> Meson
```

Sources: [CMakeLists.txt:1-8](), [UEFITool/CMakeLists.txt:1-146](), [meson.build:1-13](), [UEFITool/uefitool.pro:1-190]()

## Building from Source

### Prerequisites

Before building UEFITool, ensure you have the necessary dependencies installed:

| Component | Dependency | Notes |
|-----------|------------|-------|
| All tools | C++11 compatible compiler | GCC, Clang, MSVC, etc. |
| UEFITool GUI | Qt 5.6.3+ or Qt 6.x | Qt 6 recommended for new builds |
| UEFIExtract, UEFIFind | zlib | For compression support |
| Build system | CMake 3.22+ | Primary build system |
| Alternative build | Meson | Optional alternative build system |

### Building with CMake

To build all components using CMake:

1. Clone the repository
2. Create a build directory
3. Run CMake to configure the project
4. Build the project

```bash
git clone https://github.com/LongSoft/UEFITool.git
cd UEFITool
mkdir build
cd build
cmake ..
cmake --build . --config Release
```

For building the GUI application only:

```bash
cmake ../UEFITool
cmake --build . --config Release
```

For building UEFIExtract only:

```bash
cmake ../UEFIExtract
cmake --build . --config Release
```

For building UEFIFind only:

```bash
cmake ../UEFIFind
cmake --build . --config Release
```

Sources: [README.md:43-47](), [.github/workflows/main.yml:73-81]()

### Building with QMake

To build the GUI application using QMake:

```bash
cd UEFITool
qmake ./UEFITool/uefitool.pro
make release  # Or nmake release on Windows
```

Sources: [README.md:43-47](), [.github/workflows/main.yml:197-205]()

### Building with Meson

To build the command-line tools using Meson:

```bash
meson build
cd build
ninja
```

Sources: [.github/workflows/main.yml:284-287]()

## CI/CD Pipeline

UEFITool employs a comprehensive CI/CD pipeline implemented via GitHub Actions. This pipeline automatically builds, tests, and releases the software across multiple platforms.

### CI/CD Structure

The workflow is defined in `.github/workflows/main.yml` and consists of three main categories of jobs:

1. **Release Builds**: Create production-ready builds for each platform
2. **Build Tests**: Test building with different configurations and compilers
3. **Static Analysis**: Run code quality and security analysis tools

```mermaid
flowchart TD
    subgraph "GitHub Events"
        Push["Push Event"]
        PullRequest["Pull Request"]
        WorkflowDispatch["Manual Trigger"]
        Release["Release Event"]
    end

    subgraph "Release Builds"
        MacOS["macOS Universal (Qt 6.5.0)"]
        Linux["Linux x64 (Qt 6)"]
        FreeBSD["FreeBSD x64 (Qt 6)"]
        Win32["Windows 32-bit (Qt 5.6.3)"]
        Win64["Windows 64-bit (Qt 6.5.0)"]
    end

    subgraph "Build Tests"
        MesonTest["Meson Build System Test"]
        MinGWTest["MinGW Compiler Test"]
        FuzzerTest["Fuzzer Build Test"]
    end

    subgraph "Static Analysis"
        Coverity["Coverity Static Analysis"]
        SonarCloud["SonarCloud Analysis"]
    end

    subgraph "Artifacts"
        Binaries["Build Artifacts"]
        GitHubRelease["GitHub Release"]
    end

    Push --> Release
    Push --> BuildTests
    Push --> StaticAnalysis
    PullRequest --> BuildTests
    WorkflowDispatch --> Release
    WorkflowDispatch --> BuildTests
    WorkflowDispatch --> StaticAnalysis
    Release --> Release
    
    MacOS --> Binaries
    Linux --> Binaries
    FreeBSD --> Binaries
    Win32 --> Binaries
    Win64 --> Binaries
    
    MesonTest --> BuildResult["Build Success/Failure"]
    MinGWTest --> BuildResult
    FuzzerTest --> Binaries
    
    Coverity --> AnalysisResults["Analysis Results"]
    SonarCloud --> AnalysisResults
    
    Binaries --> GitHubRelease
    Release["Release Event"] --> GitHubRelease
```

Sources: [.github/workflows/main.yml:1-400]()

### Build Matrix

The CI/CD pipeline builds UEFITool across a matrix of platforms and configurations:

| Job Name | OS | Architecture | Qt Version | Build Type | Output |
|----------|-------|--------------|------------|-----------|--------|
| build_release_macos | macOS | Universal (x86_64+ARM64) | 6.5.0 (static) | Release | Three .zip packages |
| build_release_linux | Ubuntu 22.04 | x64 | 6.x (shared) | Release | Three .zip packages |
| build_release_freebsd | FreeBSD 13.3 | x64 | 6.x (shared) | Release | Three .zip packages |
| build_release_windows_32 | Windows 2019 | x86 | 5.6.3 (static) | Release | Three .zip packages |
| build_release_windows_64 | Windows 2022 | x64 | 6.5.0 (static) | Release | Three .zip packages |

Sources: [.github/workflows/main.yml:12-272]()

### Build Tests

Several jobs are dedicated to testing different build configurations:

1. **Meson Build System Test**: Tests building with the Meson build system on Linux
2. **MinGW Compiler Test**: Tests building with MinGW compiler on Windows
3. **Fuzzer Build Test**: Tests building the fuzzer component with Clang on Linux

Sources: [.github/workflows/main.yml:275-332]()

### Static Analysis

The pipeline includes jobs for static code analysis:

1. **Coverity Scan**: Performs comprehensive static analysis using Coverity
2. **SonarCloud**: Analyzes code quality and security issues using SonarCloud

These jobs run only on the main repository (not on forks) and not for pull requests.

Sources: [.github/workflows/main.yml:335-400]()

### Release Process

When a GitHub release is published, the CI/CD pipeline:

1. Builds all platforms and configurations
2. Creates packages for each platform
3. Uploads the packages to the GitHub release

The version number is extracted from `version.h` during the build process.

Sources: [.github/workflows/main.yml:55-62](), [.github/workflows/main.yml:97-104](), [.github/workflows/main.yml:134-141](), [.github/workflows/main.yml:216-223](), [.github/workflows/main.yml:266-272](), [version.h:17]()

## Version Management

The project version is defined in `version.h` and follows the format "NE alpha X" where X is the version number. The CI/CD pipeline extracts this version to create appropriately named release packages.

```cpp
#define PROGRAM_VERSION "NE alpha 71" " (" __DATE__ ")"
```

For release packages, the version format is transformed to "AX" (e.g., "NE alpha 71" becomes "A71").

Sources: [version.h:17](), [.github/workflows/main.yml:42-43]()

## Platform-Specific Considerations

### Windows

- Supports both 32-bit and 64-bit builds
- 32-bit builds use Qt 5.6.3 with XP compatibility (v141_xp toolset)
- 64-bit builds use Qt 6.5.0
- Both use static linking for Qt to eliminate runtime dependencies
- UEFIExtract and UEFIFind include manifest files for long path support

Sources: [.github/workflows/main.yml:143-223](), [.github/workflows/main.yml:225-272](), [UEFIExtract/CMakeLists.txt:82](), [UEFIFind/CMakeLists.txt:72]()

### macOS

- Builds universal binaries supporting both Intel (x86_64) and Apple Silicon (arm64)
- Uses static Qt 6.5.0 to eliminate runtime dependencies
- Sets minimum macOS version to 11.0
- Includes code signing steps

Sources: [.github/workflows/main.yml:12-62]()

### Linux and FreeBSD

- Uses shared Qt libraries (typically from system packages)
- Linux builds use Ubuntu 22.04 as the build environment
- FreeBSD builds use FreeBSD 13.3 running in a VM within the GitHub Actions environment

Sources: [.github/workflows/main.yml:64-104](), [.github/workflows/main.yml:106-141]()

## Conclusion

UEFITool's build system and CI/CD pipeline provide a robust framework for building, testing, and releasing the software across multiple platforms. The flexible build system supports multiple build tools, and the automated CI/CD pipeline ensures consistent quality and platform compatibility.

For information about how to extend UEFITool with new functionality, refer to the Developer Guide [7](#7).

---

