<!-- source: DeepWiki mcp.deepwiki.com · repo winsiderss/systeminformer · page 8 Development and Building · fetched 2026-11-16 -->

# Development and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [Common.Kernel.props](Common.Kernel.props)
- [Common.Kernel.ruleset](Common.Kernel.ruleset)
- [Common.User.props](Common.User.props)
- [Directory.Build.props](Directory.Build.props)
- [Directory.Build.targets](Directory.Build.targets)
- [build/build_cmake.cmd](build/build_cmake.cmd)
- [build/build_compile_commands.cmd](build/build_compile_commands.cmd)
- [build/build_devenv.cmd](build/build_devenv.cmd)
- [build/build_init.cmd](build/build_init.cmd)
- [build/build_thirdparty.cmd](build/build_thirdparty.cmd)
- [build/build_tools.cmd](build/build_tools.cmd)
- [build/build_verbose.cmd](build/build_verbose.cmd)
- [build/build_zdriver.cmd](build/build_zdriver.cmd)
- [build/build_zdriver_sdk.cmd](build/build_zdriver_sdk.cmd)
- [build/build_zsign.cmd](build/build_zsign.cmd)
- [packages.config](packages.config)

</details>



This page provides a high-level overview for developers working on the System Informer codebase. It covers essential topics such as environment requirements, repository structure, build system usage, CI/CD workflows, and pointers to detailed guides on building, packaging, installing, and plugin development. For in-depth technical details, please consult the respective child pages.

---

## Development Environment Requirements

Building System Informer necessitates several specialized tools supporting native, managed, and kernel-mode development:

| Component            | Purpose                         | Notes / Detection                                                                                 |
|----------------------|--------------------------------|-------------------------------------------------------------------------------------------------|
| Visual Studio 2022+  | C/C++ compilation               | Located using `vswhere.exe` [build/build_tools.cmd:121-128]()                           |
| Windows SDK 10.0+    | Native user-mode APIs           | Required for phlib, application, and plugins (`packages.config`) [packages.config:3-6]()        |
| Windows Driver Kit   | Kernel-mode driver development  | Necessary for building `KSystemInformer.sys` (`Common.Kernel.props`) [Common.Kernel.props:5-11]() |
| .NET 9.0 SDK        | Build tooling and utilities     | Required to build the `CustomBuildTool` project [build/build_tools.cmd:104-105]()               |
| Git                  | Build metadata versioning       | Used by `CustomBuildTool` to generate version hashes                                            |

The central build scripts and orchestrator configure process priorities and paths to ensure consistent environment setup [build/build_tools.cmd:10-34]().

Sources: [build/build_tools.cmd:10-134](), [packages.config:1-9](), [Common.Kernel.props:1-11]()

---

## Repository Structure and Solutions Overview

System Informer is organized into multiple distinct Visual Studio solutions to separate concerns and optimize build management:

```mermaid
graph TD
    subgraph "SystemInformer.sln"
        SI["SystemInformer.exe"]
        PHL["phlib.lib"]
        KPHU["kphlib_um.lib"]
    end

    subgraph "KSystemInformer.sln"
        KSI["KSystemInformer.sys"]
        KSID["ksi.dll"]
        KPHK["kphlib_km.lib"]
    end

    subgraph "Plugins.sln"
        EXT["ExtendedTools.dll"]
        UPD["Updater.dll"]
        TS["ToolStatus.dll"]
    end

    subgraph "Build Tooling"
        CBT["CustomBuildTool.exe"]
    end

    CBT -- "Orchestrates Build" --> SI
    CBT -- "Orchestrates Build" --> KSI
    CBT -- "Orchestrates Build" --> EXT

    SI -- "Links" --> PHL
    SI -- "Links" --> KPHU
    EXT -- "Links" --> PHL
    KSI -- "Links" --> KPHK
    KSID -- "Wraps" --> KSI
```

| Solution Name          | Main Projects / Targets                 | Role                                               |
|-----------------------|---------------------------------------|----------------------------------------------------|
| SystemInformer.sln    | `SystemInformer.exe`, `phlib.lib`, `kphlib_um.lib` | User-mode application and core libraries.          |
| KSystemInformer.sln   | `KSystemInformer.sys`, `ksi.dll`, `kphlib_km.lib` | Kernel-mode driver and companion DLL.               |
| Plugins.sln           | Various DLL plugins (`ExtendedTools.dll`, `Updater.dll`, `ToolStatus.dll`, etc.) | Extensible plugins to augment functionality.        |
| Build Tooling         | `CustomBuildTool.exe`                   | Central C# build orchestrator and code generator.  |

This modularization supports independent builds and testing, while linking dependencies appropriately during packaging.

Sources: [build/build_tools.cmd:101-105](), [build/build_verbose.cmd:47-61]()

---

## Build System Overview

The build system is orchestrated primarily through `CustomBuildTool.exe`, along with companion MSBuild scripts, properties files (`Common.User.props`, `Common.Kernel.props`, `Directory.Build.props`), and CMake toolchain files under `cmake/`.

### Build Flow Summary

```mermaid
sequenceDiagram
    participant User
    participant CBT as "CustomBuildTool.exe"
    participant GEN as "Code Generators (DynData, HeaderGen)"
    participant MSB as "MSBuild / CMake"

    User->>CBT: Launch build with arguments (e.g., -bin, -debug)
    CBT->>CBT: Initialize environment (priority, paths)
    CBT->>GEN: Generate dynamic kernel data sources (kphdyn.xml -> kphdyn.c)
    CBT->>GEN: Merge public headers (phapppub.h)
    CBT->>MSB: Invoke MSBuild or CMake commands for build
    MSB->>CBT: Return build result
    CBT->>CBT: Perform post-build tasks (build ZIPs, setup EXE, driver signing)
    CBT->>User: Output build artifacts
```

Multi-architecture compilation targets include `x86`, `x64`, and `ARM64` [build/build_tools.cmd:19-55](), supported by MSBuild and CMake configurations (`build/build_cmake.cmd`) [build/build_cmake.cmd:118-182]().

Sources: [build/build_tools.cmd:37-91](), [build/build_cmake.cmd:118-182](), [Common.User.props:1-38]()

---

## Quick Start: Building System Informer from Source

Developers usually invoke batch scripts under the `build\` directory to automate key build steps. These scripts bootstrap the environment, orchestrate the build tool, and compile each component.

### Common Build Scripts and Their Purposes

| Script / Command             | Purpose                                      | Comments / Details                                             |
|-----------------------------|----------------------------------------------|----------------------------------------------------------------|
| `build\build_tools.cmd`      | Publish `CustomBuildTool`                    | Uses `dotnet publish` to prepare the build orchestrator [build/build_tools.cmd:100-105](). |
| `build\build_zdriver.cmd`    | Build the kernel driver solution             | Supports multiple platforms and configurations [build/build_zdriver.cmd:77-85]().|
| `build\build_verbose.cmd`    | Rebuild solutions with configurable verbosity| Useful for debugging build issues [build/build_verbose.cmd:70-74](). |
| `build\build_thirdparty.cmd` | Rebuild third-party dependencies             | Compiles dependencies under `tools/thirdparty/` [build/build_thirdparty.cmd:69-79](). |
| `build\build_cmake.cmd`      | Out-of-tree CMake build/generation           | Supports Ninja and MSVC toolchains [build/build_cmake.cmd:118-182](). |
| `build\build_zsign.cmd`      | Sign binaries using CustomBuildTool          | Recursively signs executables/libraries [build/build_zsign.cmd:59-78](). |
| `build\build_compile_commands.cmd` | Emit JSON compilation databases        | Generates `compile_commands.json` [build/build_compile_commands.cmd:84-93](). |

These scripts handle environment detection, Visual Studio toolchain resolution (`vswhere.exe`), and compiler environment initialization (`vcvarsall.bat`).

Sources: [build/build_tools.cmd:1-115](), [build/build_zdriver.cmd:1-86](), [build/build_verbose.cmd:1-75](), [build/build_thirdparty.cmd:1-79](), [build/build_cmake.cmd:1-194](), [build/build_zsign.cmd:1-89](), [build/build_compile_commands.cmd:1-94]()

---

## Continuous Integration and Automation Workflows

The System Informer repository integrates with GitHub Actions to automate builds and analysis, with multiple workflows defined under `.github/workflows/`.

### Major CI Workflows

| Workflow File           | Responsibility                            | Summary                                                       |
|------------------------|------------------------------------------|---------------------------------------------------------------|
| `msbuild.yml`           | Primary build pipeline                   | Builds main solution, plugins, tools, and kernel driver.      |
| `scan.yml`              | Static analysis with CodeQL             | Runs CodeQL scans on C++, kernel driver, and C# tools.        |
| `cmake.yml`             | Alternative CMake/Clang build            | Validates build using CMake generators and different toolchains.|

Caching strategies speed up restores for NuGet packages, third-party binaries, and build tools. Environment variables like `GITHUB_ACTIONS` are used to adjust verbosity and logging dynamically [build/build_thirdparty.cmd:145-153]().

Sources: [build/build_thirdparty.cmd:145-161]()

---

## Child Pages and Advanced Topics

For in-depth understanding and guidance on specific development areas, consult these child pages:

- **[Build System and Code Generation](#8.1)**  
  Comprehensive details on the build pipeline including batch scripts under `build/`, MSBuild integration, CMake and custom toolchain files under `cmake/`, header and dynamic data generation, driver packaging and signing, and GitHub Actions workflows.

- **[Installer (CustomSetupTool)](#8.2)**  
  Documentation on the setup/installer tool that handles wizard UI pages, download and extraction steps, installation, update and uninstall flows, and packaging considerations.

- **[Creating Plugins](#8.3)**  
  Developer guide for plugin creation including required plugin exports, use of callbacks, integrating UI elements, working with the ToolStatus interface, registering settings, and best practices for plugin authors.

---

### Summary Diagram: Natural Language to Key Code Entities in Build and Development

```mermaid
graph TD
    User["Developer"]
    Repo["SystemInformerRepository"]
    Scripts["build/*.cmd scripts"]
    Tool["CustomBuildTool.exe"]
    MSBuild["MSBuild / dotnet CLI"]
    CMake["CMake / Ninja"]
    Plugins["Plugins.sln"]
    KernelDriver["KSystemInformer.sln"]
    MainApp["SystemInformer.sln"]

    User --> Repo
    Repo --> Scripts
    Scripts --> Tool
    Tool --> MSBuild
    Tool --> CMake
    MSBuild --> MainApp
    MSBuild --> Plugins
    MSBuild --> KernelDriver
    User --> Plugins
```

Sources: [build/build_tools.cmd:1-115](), [build/build_zdriver.cmd:1-86](), [build/build_cmake.cmd:1-94]()

---

### Summary Diagram: Build and Tools Integration

```mermaid
graph TD
    subgraph "Build Environment Setup"
        VS["VisualStudio vswhere.exe"]
        WDK["Windows Driver Kit WDK"]
        SDK["Windows SDK"]
        DotNet["DotNet SDK 9.0"]
    end

    subgraph "Build Orchestrator"
        CBT["CustomBuildTool.exe"]
        DynData["DynData Code Generator"]
        HeaderGen["phapppub.h Merger"]
        SignTool["build_zsign.cmd"]
    end

    subgraph "Build Targets"
        KDriver["KSystemInformer.sys"]
        UserApp["SystemInformer.exe"]
        Plugins["ExtendedTools.dll"]
    end

    VS --> CBT
    WDK --> CBT
    SDK --> CBT
    DotNet --> CBT
    CBT --> DynData
    CBT --> HeaderGen
    CBT --> SignTool
    DynData --> KDriver
    HeaderGen --> UserApp
    HeaderGen --> Plugins
    CBT --> KDriver
    CBT --> UserApp
    CBT --> Plugins
```

Sources: [build/build_tools.cmd:100-134](), [build/build_zsign.cmd:1-57](), [Common.Kernel.props:1-43]()

---

