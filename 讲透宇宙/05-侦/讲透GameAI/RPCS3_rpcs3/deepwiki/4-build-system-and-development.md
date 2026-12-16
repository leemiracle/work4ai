<!-- source: DeepWiki mcp.deepwiki.com · repo RPCS3/rpcs3 · page 4 Build System and Development · fetched 2026-11-12 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .ci/build-mac.sh
- .ci/deploy-mac.sh
- .ci/optimize-mac.sh
- .ci/setup-windows.sh
- .github/workflows/rpcs3.yml
- .gitignore
- .gitmodules
- 3rdparty/CMakeLists.txt
- 3rdparty/MoltenVK/CMakeLists.txt
- 3rdparty/llvm/CMakeLists.txt
- BUILDING.md
- CMakeLists.txt
- buildfiles/msvc/rpcs3_default.props
- rpcs3.sln
- rpcs3/CMakeLists.txt
- rpcs3/Emu/CMakeLists.txt
- rpcs3/emucore.vcxproj
- rpcs3/emucore.vcxproj.filters
- rpcs3/rpcs3.plist.in
- rpcs3/rpcs3.vcxproj
- rpcs3/rpcs3.vcxproj.filters
- rpcs3/rpcs3_version.cpp
- rpcs3/rpcs3_version.h
- rpcs3/rpcs3qt/CMakeLists.txt

</details>



The RPCS3 build system is a multi-platform infrastructure designed to manage complex dependencies (like LLVM and Qt) and provide consistent binaries across Windows, Linux, macOS, and FreeBSD. It supports both a cross-platform CMake-based workflow and a native Visual Studio solution for Windows developers.

## Overview

RPCS3 utilizes a hierarchical build configuration where the emulation core, UI components, and third-party dependencies are decoupled into distinct targets.

### Build System Entry Points

```mermaid
graph TD
    Developer["Developer"] --> BuildSystem{"Choose Build System"}
    
    BuildSystem -->|"Cross-platform"| CMake["CMake Build System"]
    BuildSystem -->|"Windows only"| VisualStudio["Visual Studio Solution"]
    
    CMake --> CMakeRoot["CMakeLists.txt"]
    CMakeRoot --> CMakeGenerate["cmake -B build -G <generator>"]
    CMakeGenerate --> Ninja["Ninja"]
    CMakeGenerate --> VSGen["Visual Studio Generator"]
    
    VisualStudio --> VSSolution["rpcs3.sln"]
    VSSolution --> EmuCoreProj["emucore.vcxproj"]
    VSSolution --> RPCS3Proj["rpcs3.vcxproj"]
    
    BuildTargets["Build Targets"]
    Ninja --> BuildTargets
    VSGen --> BuildTargets
    EmuCoreProj --> BuildTargets
    RPCS3Proj --> BuildTargets
    
    BuildTargets --> rpcs3_emu["rpcs3_emu (Static Lib)"]
    BuildTargets --> rpcs3_ui["rpcs3_ui (Static Lib)"]
    BuildTargets --> rpcs3_lib["rpcs3_lib (Static Lib)"]
    BuildTargets --> rpcs3_exe["rpcs3 (Executable)"]
    
    rpcs3_emu --> rpcs3_lib
    rpcs3_ui --> rpcs3_lib
    rpcs3_lib --> rpcs3_exe
```

Sources: [CMakeLists.txt:1-10](), [rpcs3/CMakeLists.txt:44-101](), [rpcs3/emucore.vcxproj:1-24](), [rpcs3/rpcs3.vcxproj:1-17]()

## Build System Architecture

### Cross-Platform CMake
The CMake infrastructure is the primary build system for Linux, macOS, and CI environments. It enforces modern compiler requirements, specifically requiring at least **GCC 13** or **Clang 19.0** [CMakeLists.txt:15-23](). The system manages the complex linking of the `rpcs3_emu` core library [rpcs3/Emu/CMakeLists.txt:1-22]() with the `rpcs3_ui` layer (defined in `rpcs3qt`) [rpcs3/CMakeLists.txt:35-38]().

For more information on CMake targets and compiler flags, see **[Project Structure and Dependencies](#4.1)**.

### Visual Studio (Windows)
For Windows development, RPCS3 maintains a native `rpcs3.sln` solution. This system uses MSBuild property sheets like `common_default.props` and `rpcs3_default.props` [rpcs3/rpcs3.vcxproj:17-43]() to synchronize settings across the `emucore` static library [rpcs3/emucore.vcxproj:24]() and the main `rpcs3` application [rpcs3/rpcs3.vcxproj:27](). It relies on the `QTDIR` environment variable to locate the Qt framework for include paths and library linking [rpcs3/rpcs3.vcxproj:72]().

## Dependency Management

RPCS3 manages a vast array of dependencies through Git submodules and CMake options. The `3rdparty/CMakeLists.txt` file acts as the central hub for integrating external libraries [3rdparty/CMakeLists.txt:1-230]().

| Category | Key Entities | Role |
| :--- | :--- | :--- |
| **JIT/CPU** | `LLVM`, `asmjit` | PowerPC and SPU recompilation backends [3rdparty/CMakeLists.txt:209](). |
| **Graphics** | `Vulkan`, `glslang` | Rendering API and shader compilation [3rdparty/CMakeLists.txt:92-157](). |
| **UI/App** | `Qt6`, `yaml-cpp` | GUI framework and configuration serialization [3rdparty/CMakeLists.txt:95](). |
| **Audio/IO** | `SDL3`, `cubeb`, `libusb` | Cross-platform input, audio, and USB handling [3rdparty/CMakeLists.txt:53-213](). |

Dependencies can be toggled between "Built-in" (submodule) and "System" (OS-provided) via CMake options such as `USE_SYSTEM_ZLIB` or `USE_SYSTEM_CURL` [CMakeLists.txt:42-59]().

For a full list of libraries and their integration points, see **[Project Structure and Dependencies](#4.1)**.

## CI/CD and Automation

The project employs a robust CI/CD pipeline primarily hosted on GitHub Actions [.github/workflows/rpcs3.yml:1-11]().

### Continuous Integration Workflow

```mermaid
graph LR
    subgraph "Natural Language Space"
    BuildProcess["Build Process"]
    TestProcess["Testing"]
    DeployProcess["Deployment"]
    end

    subgraph "Code Entity Space"
    YML[".github/workflows/rpcs3.yml"]
    BuildLinux["/rpcs3/.ci/build-linux.sh"]
    BuildMac[".ci/build-mac.sh"]
    VersionCPP["rpcs3/rpcs3_version.cpp"]
    end

    BuildProcess -.-> YML
    YML --> BuildLinux
    YML --> BuildMac
    TestProcess -.-> BuildLinux
    BuildLinux -- "Extracts Version" --> VersionCPP
    VersionCPP --> DeployProcess
```

Sources: [.github/workflows/rpcs3.yml:25-53](), [.ci/build-mac.sh:1-10](), [rpcs3/rpcs3_version.cpp:1-5]()

The pipeline automates:
*   **Multi-Platform Compilation**: Linux (AppImage), Windows, and macOS (Bundle) [.github/workflows/rpcs3.yml:25-135]().
*   **Architecture Support**: x86_64 and AArch64 (ARM) builds for Linux and macOS [.github/workflows/rpcs3.yml:42-49]().
*   **Automated Releases**: Successful master branch builds trigger `github-upload.sh` to push artifacts to dedicated binary repositories [.github/workflows/rpcs3.yml:96-109]().

For details on the deployment scripts and build environments, see **[CI/CD and Multi-Platform Builds](#4.2)**.

## Child Pages
*   **[Project Structure and Dependencies](#4.1)**: Deep dive into CMake targets, Visual Studio projects, and the 3rdparty library integration.
*   **[CI/CD and Multi-Platform Builds](#4.2)**: Detailed explanation of the GitHub Actions pipeline, platform-specific build scripts, and versioning logic.

Sources: [CMakeLists.txt:1-140](), [rpcs3/CMakeLists.txt:1-172](), [rpcs3/Emu/CMakeLists.txt:1-253](), [3rdparty/CMakeLists.txt:1-230](), [.github/workflows/rpcs3.yml:1-200](), [BUILDING.md:1-150]()

---

