# Page: ReXGlue SDK Overview

# ReXGlue SDK Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [README.md](README.md)
- [cmake/rexglueConfig.cmake.in](cmake/rexglueConfig.cmake.in)
- [cmake/rexglue_helpers.cmake](cmake/rexglue_helpers.cmake)
- [cmake/rexglue_install.cmake](cmake/rexglue_install.cmake)
- [cmake/rexglue_vulkan_stack.cmake](cmake/rexglue_vulkan_stack.cmake)
- [include/rex/image_info.h](include/rex/image_info.h)
- [include/rex/runtime.h](include/rex/runtime.h)
- [resources/templates/codegen/init_cpp.inja](resources/templates/codegen/init_cpp.inja)
- [src/core/CMakeLists.txt](src/core/CMakeLists.txt)
- [src/system/runtime.cpp](src/system/runtime.cpp)
- [thirdparty/CMakeLists.txt](thirdparty/CMakeLists.txt)

</details>





## Purpose and Scope

ReXGlue is a modern C++23 static recompilation toolkit designed to convert Xbox 360 PowerPC executables into portable C++ code. The generated code runs natively on contemporary x86-64 and ARM64 platforms (Windows and Linux) by linking against the ReXGlue runtime libraries. This approach enables efficient execution without the overhead of dynamic translation at runtime. [CMakeLists.txt:1-9]()

This overview introduces:
- The concept of static recompilation as implemented by ReXGlue.
- The two-phase workflow: development-time code generation and runtime execution.
- The SDK’s modular structure, key libraries, and platform requirements.

For hands-on setup and usage, see [Getting Started](#1.1). For an in-depth look at the system design and major subsystems, see [SDK Architecture](#1.2).

**Sources:** [README.md:1-56](), [CMakeLists.txt:1-183]()

---

## What is Static Recompilation?

Static recompilation is an ahead-of-time binary translation approach. Unlike traditional emulators such as Xenia that interpret or JIT-compile PowerPC (PPC) instructions at runtime, ReXGlue processes the Xbox 360 `.xex` binaries beforehand. It analyzes the binary offline and produces equivalent C++ source code. This C++ is then compiled and linked against the ReXGlue runtime, which emulates Xbox 360 kernel and hardware functionality. [README.md:21-23]()

| Approach               | Translation Time            | Output              | Runtime Overhead        |
|------------------------|----------------------------|---------------------|------------------------|
| **Interpretation**      | Per instruction at runtime | None                | High                   |
| **JIT Compilation**     | Per function at runtime    | Native machine code | Medium                 |
| **Static Recompilation**| Once at development time   | Portable C++ source | Low (native execution)  |

Key to this process is using the `simde` SIMD intrinsics library to efficiently map PPC vector operations to host SIMD instructions, ensuring high performance. [thirdparty/CMakeLists.txt:85-90]()

---

## SDK Component Architecture

The ReXGlue SDK is organized into modular libraries under the `rex::` namespace, each targeting specific aspects of the system. The libraries are built and installed via CMake, providing well-defined interfaces and extensibility.

```mermaid
graph TB
    subgraph "Development Tools"
        CLI["rexglue CLI<br/>(src/rexglue/main.cpp)"]
    end
    
    subgraph "Core Libraries"
        Core["rex::core<br/>(src/core/CMakeLists.txt)"]
        Codegen["rex::codegen<br/>(cmake/rexglue_install.cmake)"]
        Filesystem["rex::filesystem<br/>(src/system/runtime.cpp)"]
    end
    
    subgraph "Runtime & Kernel"
        Runtime["rex::Runtime<br/>(src/system/runtime.cpp)"]
        Kernel["rex::system::KernelState<br/>(src/system/runtime.cpp)"]
        XMem["rex::memory<br/>(src/system/runtime.cpp)"]
    end
    
    subgraph "Hardware Abstraction Layer (HAL)"
        Graphics["rex::system::IGraphicsSystem<br/>(include/rex/runtime.h)"]
        Audio["rex::system::IAudioSystem<br/>(include/rex/runtime.h)"]
        Input["rex::system::IInputSystem<br/>(include/rex/runtime.h)"]
    end
    
    CLI --> Codegen
    Codegen --> Core
    
    Runtime --> Core
    Runtime --> XMem
    Runtime --> Kernel
    
    Kernel --> Filesystem
    
    Graphics --> Core
    Audio --> Core
    Input --> Core
```

### Key SDK Libraries

| Library Target       | Description                                   | Key Code Entities / Files                         |
|---------------------|-----------------------------------------------|--------------------------------------------------|
| `rex::core`         | Foundation utilities, OS abstractions, threading primitives | `rex::chrono::Clock`, `rex::thread` [src/core/CMakeLists.txt:4-25]() |
| `rex::codegen`      | Binary analysis, instruction decoding, C++ code emission | `RecompilerConfig`, `FunctionGraph`              |
| `rex::system`       | Runtime environment and subsystem coordination | `rex::Runtime`, `FunctionDispatcher` [src/system/runtime.cpp:95-97]() |
| `rex::kernel`       | Xbox 360 kernel and XAM emulation             | `KernelState`, `XThread` [src/system/runtime.cpp:103-104]()          |
| `rex::graphics`     | Graphics backend abstraction (D3D12, Vulkan)  | `IGraphicsSystem` [include/rex/runtime.h:28-30]()                  |

**Sources:** [src/core/CMakeLists.txt:1-26](), [cmake/rexglue_install.cmake:4-12](), [include/rex/runtime.h:27-30](), [src/system/runtime.cpp:1-170]()

---

## Two-Phase Workflow

ReXGlue separates the complex backend binary translation from the runtime execution using a two-phase approach:

### 1. Development Phase (Static Recompilation)

- Input Xbox 360 `.xex` binaries plus a TOML project configuration.
- The `rexglue codegen` command performs binary analysis, function discovery, and instruction decoding.
- Produces portable C++ files representing the original game logic.
- Heavy analysis and complex translation happen once.

### 2. Runtime Phase (Execution)

- The generated C++ source is compiled into a native executable.
- The executable initializes a `rex::Runtime` instance to manage the emulated environment.
- Runtime maintains virtual memory, dispatches calls between guest and host using `FunctionDispatcher`.
- Provides kernel API implementations and hardware abstraction layers for graphics, audio, and input.

```mermaid
graph LR
    subgraph "Code Generation Space"
        XEX[[".xex Binary"]]
        Config[["TOML Project Config"]]
        Pipeline[["CodegenPipeline"]]
        CppOut[["Generated C++ Files"]]
        
        XEX --> Pipeline
        Config --> Pipeline
        Pipeline --> CppOut
    end
    
    subgraph "Application Space"
        App["rex::ReXApp<br/>(src/ui/rex_app.cpp)"]
        RTime["rex::Runtime<br/>(src/system/runtime.cpp)"]
        KState["rex::system::KernelState"]
        FDisp["rex::runtime::FunctionDispatcher"]
        
        CppOut -.->|"Compiled & Linked"| App
        App --> RTime
        RTime --> KState
        RTime --> FDisp
        FDisp -->|"Invokes Guest Code"| CppOut
    end
```

**Sources:** [src/system/runtime.cpp:171-205](), [include/rex/runtime.h:93-162](), [src/ui/rex_app.cpp:50-75]()

---

## Development Tools: The `rexglue` CLI

The `rexglue` command-line tool serves as the primary interface for interacting with the SDK. It supports several subcommands for managing projects and generating code.

| Command           | Purpose                                        | Key Implementation |
|-------------------|------------------------------------------------|--------------------|
| `init`            | Create new project directories and files based on templates | `InitProject`       |
| `codegen`          | Perform static recompilation producing C++ code | `CodegenFromConfig` |
| `migrate`          | Update existing projects to newer SDK versions | `MigrateProject`    |
| `recompile-tests`  | Generate and run test suites for PPC instructions | `test_recompiler.cpp`|

The CLI context also manages verbosity, overwriting options, error handling flags, and user prompts to streamline the codegen workflow. [src/rexglue/cli_utils.h:15-25]()

**Sources:** [cmake/rexglue_install.cmake:12-19](), [src/rexglue/cli_utils.h:1-25](), [thirdparty/CMakeLists.txt:53-61]()

---

## Platform and Toolchain Requirements

ReXGlue targets modern 64-bit desktop platforms with the following constraints:

- **Compiler:** Clang 18.0 or newer is *mandatory* to support the advanced C++23 features and codegen complexity. [CMakeLists.txt:83-95]()
- **C++ Standard:** C++23 is required, enforced in the build system. [CMakeLists.txt:102-105]()
- **Architecture:** Supports x86-64 and ARM64 architectures exclusively (no 32-bit support). [CMakeLists.txt:97-101]()
- **Operating Systems:**
  - Windows (uses D3D12 graphics backend by default)
  - Linux (uses Vulkan graphics backend by default) [CMakeLists.txt:37-43]()

The build system provides presets for various CPU/OS combinations to ensure compatibility. [CMakePresets.json:1-98]()

**Sources:** [CMakeLists.txt:67-134](), [thirdparty/CMakeLists.txt:8-28]()

---

## SDK Integration

The SDK integrates into consumer projects primarily using the CMake build system:

- **Entry Points and Target Configuration:** The SDK provides `rexglue_helpers.cmake` functions to set up platform-specific entry points for host apps and guest DLL modules, including SDL windowed app mains for cross-platform support. This also handles runtime DLL staging and platform-specific build flags. [cmake/rexglue_helpers.cmake:40-140]()

- **Installation and Package Export:** Upon install, ReXGlue registers itself in the CMake User Package Registry, enabling `find_package(rexglue)` without external environment variables. Public headers and vendored libraries are installed as well, and version compatibility is maintained via version config files. [cmake/rexglue_install.cmake:4-192]()

**Sources:** [cmake/rexglue_helpers.cmake:40-140](), [cmake/rexglue_install.cmake:1-192]()

---

## Next Steps

- **[Getting Started](#1.1)** — Step-by-step guide to install SDK, initialize projects, and run code generation.
- **[SDK Architecture](#1.2)** — Detailed exploration of the internal components including the codegen pipeline, runtime, and hardware abstraction.
- **[Code Generation Pipeline](#2)** — In-depth explanation of how Xbox 360 binaries are analyzed and translated to C++ source.

---

**Complete Citations**

- [README.md:1-56]()
- [CMakeLists.txt:1-183]()
- [thirdparty/CMakeLists.txt:8-28]()
- [cmake/rexglue_install.cmake:1-192]()
- [src/core/CMakeLists.txt:1-26]()
- [include/rex/runtime.h:1-169]()
- [src/system/runtime.cpp:1-170]()
- [src/ui/rex_app.cpp:50-75]()
- [src/rexglue/cli_utils.h:1-25]()
- [CMakePresets.json:1-98]()
- [cmake/rexglue_helpers.cmake:1-140]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [CMakePresets.json](CMakePresets.json)
- [README.md](README.md)
- [include/rex/graphics/pipeline/render_target/cache.h](include/rex/graphics/pipeline/render_target/cache.h)
- [include/rex/graphics/util/draw.h](include/rex/graphics/util/draw.h)
- [scripts/PSReX/PSReX.psd1](scripts/PSReX/PSReX.psd1)
- [scripts/PSReX/Public/Get-ReXClangFormat.ps1](scripts/PSReX/Public/Get-ReXClangFormat.ps1)
- [scripts/PSReX/Public/Invoke-ReXFormat.ps1](scripts/PSReX/Public/Invoke-ReXFormat.ps1)
- [scripts/PSReX/Public/Invoke-ReXSetup.ps1](scripts/PSReX/Public/Invoke-ReXSetup.ps1)
- [scripts/git/hook-pre-commit.ps1](scripts/git/hook-pre-commit.ps1)
- [scripts/requirements-dev.txt](scripts/requirements-dev.txt)
- [src/rexglue/CMakeLists.txt](src/rexglue/CMakeLists.txt)
- [src/rexglue/cli_utils.h](src/rexglue/cli_utils.h)
- [src/rexglue/commands/codegen_command.cpp](src/rexglue/commands/codegen_command.cpp)
- [src/rexglue/commands/codegen_command.h](src/rexglue/commands/codegen_command.h)
- [src/rexglue/main.cpp](src/rexglue/main.cpp)
- [src/rexglue/ui/ui.cpp](src/rexglue/ui/ui.cpp)
- [src/rexglue/ui/ui.h](src/rexglue/ui/ui.h)

</details>



This guide covers the quick start essentials for the ReXGlue SDK, including SDK installation, creating a new project with the `init` command, and the basic workflow to build a recompiled Xbox 360 application. It also details the use of the PSReX PowerShell module for environment setup and developer tooling, along with Visual Studio and Git helper scripts.

---

## Prerequisites

The ReXGlue SDK requires a modern C++23 toolchain with strict compiler and architecture requirements to support advanced language features and efficient PowerPC recompilation.

| Component            | Requirement           | Notes                                                         |
|----------------------|-----------------------|---------------------------------------------------------------|
| **Compiler**         | Clang 18 or newer     | Strictly enforced. Required for C++23 features and intrinsics |
| **Build System**     | CMake 3.25 or newer   | Configured via presets for multi-platform builds               |
| **Build Generator**  | Ninja recommended     | Enhances parallel builds and multi-config support              |
| **Architecture**     | x86_64-v3 or ARM64    | x86_64-v3 required for AVX2; ARM64 supported                   |

### Platform Support Matrix

The SDK supports Windows and Linux with architecture-specific presets for native compilation:

- **Windows AMD64/ARM64:** Using DirectX 12 backend and Clang compiler
- **Linux AMD64/ARM64:** Using Vulkan backend with Clang

These presets are defined in the central `CMakePresets.json`, which enforces compiler flags, platform-specific optimizations, and graphics backend selection. Example snippet from `CMakePresets.json` shows platform-specific presets inheriting base configurations with architecture flags:

```json
{
  "configurePresets": [
    {
      "name": "windows-base",
      "cacheVariables": {
        "CMAKE_C_COMPILER": "clang",
        "CMAKE_CXX_COMPILER": "clang++",
        "CMAKE_CXX_STANDARD": "23",
        "CMAKE_C_FLAGS": "-march=x86-64-v2",
        "CMAKE_CXX_FLAGS": "-march=x86-64-v2"
      },
      "condition": {
        "type": "equals",
        "lhs": "${hostSystemName}",
        "rhs": "Windows"
      }
    },
    {
      "name": "win-amd64",
      "inherits": "windows-base"
    },
    {
      "name": "linux-base",
      "cacheVariables": {
        "CMAKE_C_COMPILER": "clang",
        "CMAKE_CXX_COMPILER": "clang++",
        "CMAKE_CXX_STANDARD": "23",
        "CMAKE_C_FLAGS": "-march=x86-64-v2",
        "CMAKE_CXX_FLAGS": "-march=x86-64-v2"
      },
      "condition": {
        "type": "equals",
        "lhs": "${hostSystemName}",
        "rhs": "Linux"
      }
    },
    {
      "name": "linux-amd64",
      "inherits": "linux-base"
    }
  ]
}
```

*Excerpt from `CMakePresets.json:7-143`*

---

## Installing the SDK

The ReXGlue SDK is available via GitHub as source code with all dependencies vendored through git submodules.

### Step 1: Clone repository with submodules

```bash
git clone --recursive https://github.com/rexglue/rexglue-sdk
cd rexglue-sdk
```

If submodules were not initialized, run:

```bash
git submodule update --init --recursive
```

### Step 2: Configure and build with CMake

Use the appropriate build preset for your platform:

```bash
# For Windows x64 Clang
cmake --preset win-amd64
cmake --build --preset win-amd64-release

# For Linux x64 Clang + Vulkan
cmake --preset linux-amd64
cmake --build --preset linux-amd64-release
```

This process builds the `rexglue` CLI tool located in `src/rexglue/main.cpp`. The CLI tool is the central interface for project management, code generation, testing, and other developer commands.

The main CLI entry function sets up logging, command line parsing with CLI11, and registers subcommands like `init` and `codegen` [src/rexglue/main.cpp:9-121]().

#### CLI Application Initialization Flow

```mermaid
flowchart TB
    Start["main(int argc, char** argv)"]
    ConfigureLogging["ConfigureLogging(log_level, log_file, verbose)"]
    RegisterSubcommands["Register Init / Codegen / Test subcommands"]
    ParseArgs["CLI11_PARSE(app, argc, argv)"]
    RunPendingAction["Execute deferred CLI action"]
    Shutdown["Shutdown UI and exit"]

    Start --> ConfigureLogging --> RegisterSubcommands --> ParseArgs --> RunPendingAction --> Shutdown
```

---

## Creating a Project with `init`

ReXGlue uses a **manifest-first** workflow. The project configuration is maintained in a TOML manifest that lists the main XEX entrypoint and dependent DLL modules.

### Using the `rexglue init` Command

The `init` command scaffolds an initial project directory and template files.

Example:

```bash
rexglue init --project_name MyAwesomeGame --xex_path ./bin/default.xex --scan_dlls
```

Key options:

- `--project_name`: Defines the project namespace and output naming
- `--xex_path`: Path to the Xbox 360 executable (XEX) file
- `--scan_dlls`: Automatically discovers DLL modules in the game directory

### Internal Implementation

The `InitProject` function (in `src/rexglue/commands/init_command.cpp`) executes:

- Validation of naming conventions and paths
- Resolves absolute, canonical paths for the project root, entry XEX, and game root directories
- Scans for DLL files and constructs module entries including their guest paths for inclusion in the manifest
- Loads template files via `TemplateRegistry` for flexible project scaffolding
- Renders the TOML manifest (`manifest.toml.inja`) and associated build scripts (`rexglue_cmake.inja`) with substituted variables

### Data Flow of Project Initialization

```mermaid
graph TD
    CLI["Command line: rexglue init"] --> ParseOpts["Parse InitOptions"]
    ParseOpts --> InitProject["InitProject(opts)"]
    InitProject --> PathRes["ResolveDir for paths"]
    InitProject --> DllScan["Scan DLL files (--scan_dlls)"]
    DllScan --> CanonPath["CanonicalizeModuleGuestPath"]
    InitProject --> TemplateLoad["TemplateRegistry loads templates"]
    TemplateLoad --> RenderManifest["Render manifest.toml.inja"]
    TemplateLoad --> RenderCMake["Render rexglue_cmake.inja"]
    RenderManifest --> WriteManifest["Write manifest.toml"]
    RenderCMake --> WriteCMake["Write rexglue.cmake"]
```

---

## Understanding the Manifest Configuration

The manifest file (e.g., `manifest.toml`) defines project-wide configurations used by code generation and build steps. It specifies the entrypoint XEX and any DLL modules, with paths and output directories.

Example fragment of a manifest:

```toml
[project]
name = "my_awesome_game"
game_root = "game_data/"

[entrypoint]
file_path = "bin/default.xex"
out_directory_path = "generated/default"

[[modules]]
guest_path = "modules/engine.dll"
file_path = "bin/engine.dll"
out_directory_path = "generated/engine"
```

- `guest_path`: Path as seen by the guest Xbox 360 environment.
- `file_path`: Physical path to the file on the host filesystem.
- `out_directory_path`: Directory where codegen outputs C++ sources.

The manifest loading and validation system (`ManifestConfig`) ensure path consistency and correctness, enforcing relative path restrictions and manifest completeness [include/rex/codegen/manifest.h:20-50](), [src/codegen/manifest.cpp:70-150]().

---

## Code Generation Workflow

Once a project manifest is established, generate portable C++ source code from Xbox 360 binaries.

### Step 1: Run the codegen command

```bash
rexglue codegen my_awesome_game_manifest.toml
```

This command:

- Loads the manifest configuration
- For each module (including the entrypoint), runs the ProjectRecompiler pipeline to generate C++ source files
- Reports progress and warnings in the UI
- Emits a `sources.cmake` file listing the generated sources for integration in build systems

The `CodegenFromConfig` function drives this process, invoking the recompiler and managing error handling and stale file detection [src/rexglue/commands/codegen_command.cpp:67-92](), [src/rexglue/commands/codegen_command.cpp:184-247]().

### Step 2: Integrate generated files

The generated `rexglue.cmake` file (rendered from templates during `init`) can be included in your host project's `CMakeLists.txt` to compile and link the recompiled code.

---

### Codegen Pipeline High-Level Diagram

```mermaid
graph LR
    Manifest["manifest.toml (Config)"] --parsed by--> CodegenCLI["rexglue codegen Command"]
    CodegenCLI --runs--> ProjectRecompiler["ProjectRecompiler instance"]
    ProjectRecompiler --outputs--> GeneratedSources["generated/<module>/ *"]
    GeneratedSources --list--> SourcesCMake["generated/<module>/sources.cmake"]
    SourcesCMake --included by--> HostCMake["Host CMake Project"]
    HostCMake --links to--> RuntimeLib["rex::runtime library"]
    RuntimeLib --provides--> KernelExports["Guest Kernel Exports & Runtime"]
    HostCMake --builds--> NativeExe["Native Executable with recompiled code"]
```

---

## Developer Tools & Environment Setup

### PSReX PowerShell Module

The SDK provides `PSReX`, a PowerShell module that streamlines development workflows:

- `Invoke-ReXSetup`: Installs dependencies and sets up environment variables, configuring the build environment with presets.
- `Invoke-ReXBuild`: Simplifies building SDK and projects with chosen configurations.
- `Invoke-ReXTest`: Runs the PPC instruction test suite and other unit tests.

PSReX helps automate environment setup on Windows and Linux, encapsulating common developer tasks and versioning [scripts/PSReX/Public/Invoke-ReXSetup.ps1]().

### Additional Developer Scripts

- **IDA Pro Integration:** Python script exporting Xbox 360 function details to TOML manifest configuration to aid codegen analysis.
- **Bundled PowerPC Toolchain:** Includes `powerpc-none-elf` binutils for assembly, disassembly, and static analysis.
- **Linting and Formatting:** Enforced with `clang-format-20` and validated in CI via GitHub workflows [.github/workflows/lint.yaml:1-35]().

---

## Summary

ReXGlue uses a manifest-driven static recompilation workflow:

1. **Installation:** Build the SDK using CMake presets for your platform.
2. **Initialize Project:** Use `rexglue init` to scaffold a project manifest and build templates.
3. **Code Generation:** Run `rexglue codegen` to generate portable C++ sources from Xbox 360 binaries and modules.
4. **Build Integration:** Include the generated `rexglue.cmake` in your host project to compile the recompiled sources into a native executable.
5. **Developer Tooling:** Use the PSReX PowerShell module and provided scripts to automate environment setup, build, test, and codebase maintenance.

This quickstart forms a foundation for converting Xbox 360 executables into efficient, inspectable, and portable C++ code with ReXGlue’s static recompilation pipeline.

---

# Bridging Natural Language Space to Code Entity Space

### Diagram 1: Mapping User Commands to Code Entities

```mermaid
graph LR
    CLI[("rexglue CLI Tool")]
    InitCmd["Commands::InitCommand (init_command.cpp)"]
    CodegenCmd["Commands::CodegenCommand (codegen_command.cpp)"]
    TestCmd["Commands::TestRecompiler (test_recompiler.cpp)"]
    MainCpp["main.cpp"]
    CliContext["cli::CliContext"]
    DeferredAction["cli::DeferredAction"]

    CLI -->|registers subcommands| InitCmd
    CLI -->|registers subcommands| CodegenCmd
    CLI -->|registers subcommands| TestCmd
    MainCpp -->|creates| CliContext
    MainCpp -->|uses| DeferredAction
    DeferredAction -->|executes| InitCmd
    DeferredAction -->|executes| CodegenCmd
    DeferredAction -->|executes| TestCmd
```

### Diagram 2: Manifest File to Codegen Pipeline

```mermaid
graph TD
    Manifest["manifest.toml (Config)"]
    ManifestConfig["rex::codegen::ManifestConfig"]
    ProjectRecompiler["rex::codegen::ProjectRecompiler"]
    CodegenCmd["commands::codegen_command.cpp"]
    GeneratedCode["Generated C++ Source"]
    BuildSystem["CMake Integration"]
    HostApp["Host Application"]

    Manifest -->|loaded by| ManifestConfig
    ManifestConfig -->|passed to| ProjectRecompiler
    CodegenCmd -->|invokes| ProjectRecompiler
    ProjectRecompiler -->|outputs| GeneratedCode
    GeneratedCode -->|referenced by| BuildSystem
    BuildSystem -->|builds| HostApp
```

---

**Sources:**  
- [src/rexglue/main.cpp:1-121]()  
- [src/rexglue/commands/init_command.cpp:85-185]()  
- [src/rexglue/commands/codegen_command.cpp:1-192]()  
- [CMakePresets.json:7-143]()  
- [src/rexglue/ui/ui.cpp:1-250]()  
- [.github/workflows/lint.yaml:1-35]()

---

# Page: SDK Architecture

# SDK Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/rex_pch.cmake](cmake/rex_pch.cmake)
- [cmake/rexglueConfig.cmake.in](cmake/rexglueConfig.cmake.in)
- [cmake/rexglue_helpers.cmake](cmake/rexglue_helpers.cmake)
- [cmake/rexglue_install.cmake](cmake/rexglue_install.cmake)
- [cmake/rexglue_vulkan_stack.cmake](cmake/rexglue_vulkan_stack.cmake)
- [include/rex/image_info.h](include/rex/image_info.h)
- [include/rex/runtime.h](include/rex/runtime.h)
- [resources/templates/codegen/init_cpp.inja](resources/templates/codegen/init_cpp.inja)
- [src/audio/CMakeLists.txt](src/audio/CMakeLists.txt)
- [src/core/CMakeLists.txt](src/core/CMakeLists.txt)
- [src/filesystem/CMakeLists.txt](src/filesystem/CMakeLists.txt)
- [src/graphics/CMakeLists.txt](src/graphics/CMakeLists.txt)
- [src/input/CMakeLists.txt](src/input/CMakeLists.txt)
- [src/system/runtime.cpp](src/system/runtime.cpp)
- [thirdparty/CMakeLists.txt](thirdparty/CMakeLists.txt)

</details>



This page provides an overview of ReXGlue's architectural organization, focusing on major subsystems and their implementation details. It describes the layered architecture that underpins the SDK, covering the static recompilation pipeline, runtime environment, kernel emulation, and hardware abstraction layers. The aim is to present a cohesive picture of how these subsystems interact to enable recompilation and execution of Xbox 360 binaries.

For more in-depth information on individual subsystems, see:  
- Code generation pipeline internals: [2. Code Generation Pipeline]()  
- Runtime execution environment: [4. Runtime & Application Framework]()  
- Kernel emulation layer: [5. Kernel & System Emulation]()  
- Hardware backends: [6. Hardware Abstraction Layer]()  
- Build system details: [8. Build System]()

---

## Architectural Overview

ReXGlue’s architecture is divided into two principal phases:

| Phase           | Purpose                                                    | Key Subsystems                                    |
|-----------------|------------------------------------------------------------|-------------------------------------------------|
| **Development** | Analyze Xbox 360 binaries and generate portable C++ code   | CLI Tool (`rexglue`), Codegen Pipeline (`rexcodegen`)  |
| **Runtime**     | Execute generated code within an emulated Xbox 360 environment | Runtime System (`rexruntime`), Kernel Emulation (`rexkernel`), Hardware Abstraction (`rexgraphics`, `rexaudio`, `rexinput`) |

The SDK accomplishes static recompilation by converting Xbox 360 binaries into portable, analyzable C++ sources via the code generation pipeline. At runtime, the compiled output runs inside an emulated environment coordinated by the runtime subsystem, which provides virtual memory, kernel APIs, and integration with hardware abstraction layers.

A high-level subsystem dependency diagram showing layers and main components:

```mermaid
graph TB
    subgraph Development
        CLI["rexglue CLI<br/>src/cli"]
        Codegen["rexcodegen<br/>src/codegen"]
    end

    subgraph Runtime
        RuntimeLib["rexruntime<br/>src/system"]
        Kernel["rexkernel<br/>src/kernel"]
        Graphics["rexgraphics<br/>src/graphics"]
        Audio["rexaudio<br/>src/audio"]
        Input["rexinput<br/>src/input"]
        UI["rexui<br/>src/ui"]
    end

    CLI --> Codegen
    Codegen --> RuntimeLib
    RuntimeLib --> Kernel
    Kernel --> Graphics
    Kernel --> Audio
    Kernel --> Input
    UI --> RuntimeLib
    UI --> Graphics
```

**Sources:** [CMakeLists.txt:1-183](), [src/system/runtime.cpp:2-46]()

---

## Core Library Structure

ReXGlue organizes the SDK into modular libraries, exported under the `rex::` namespace with layered dependencies:

| Library Target  | Export Name     | Purpose                                                             | Notable Code Location            |
|-----------------|-----------------|---------------------------------------------------------------------|---------------------------------|
| **rexcore**     | `rex::core`     | Foundation utilities: logging, threading, memory, and base types    | `src/core/CMakeLists.txt`       |
| **rexcodegen**  | `rex::codegen`  | Static recompilation pipeline, instruction dispatch, C++ codegen    | `src/codegen`                   |
| **rexruntime**  | `rex::runtime`  | Core runtime coordination, memory, VFS, kernel state, threading     | `src/system/runtime.cpp`        |
| **rexkernel**   | `rex::kernel`   | Xbox 360 kernel and XAM emulation layer, kernel APIs and exports    | `src/kernel`                    |
| **rexgraphics** | `rex::graphics` | GPU emulation backends (D3D12/Vulkan), shader translation           | `src/graphics`                  |
| **rexaudio**    | `rex::audio`    | Audio backend, XMA decoding, SDL audio driver, FFmpeg overlays      | `src/audio`                    |
| **rexinput**    | `rex::input`    | Input device drivers (SDL gamepads, XInput, keyboard/mouse emu)     | `src/input`                    |
| **rexui**       | `rex::ui`       | Windowing, ImGui overlays, presentation abstraction                 | `src/ui`                       |

The core foundation `rexcore` supports all other libraries via utilities, low-level threading, atomic operations, logging, platform abstractions, and SIMD translation helper code.

```mermaid
graph TB
    rexcore["rexcore<br/>Foundation utilities"]
    rexcodegen["rexcodegen<br/>Static recompilation pipeline"]
    rexruntime["rexruntime<br/>Runtime coordination & VFS"]
    rexkernel["rexkernel<br/>Kernel & XAM emulation"]
    rexgraphics["rexgraphics<br/>GPU emulation & backends"]
    rexaudio["rexaudio<br/>Audio subsystem"]
    rexinput["rexinput<br/>Input subsystem"]
    rexui["rexui<br/>Windowing and UI overlays"]

    rexcodegen --> rexcore
    rexruntime --> rexcore
    rexkernel --> rexruntime
    rexkernel --> rexgraphics
    rexkernel --> rexaudio
    rexkernel --> rexinput
    rexgraphics --> rexcore
    rexaudio --> rexcore
    rexinput --> rexcore
    rexui --> rexcore
    rexui --> rexgraphics
```

**Sources:** [src/core/CMakeLists.txt:4-25](), [src/system/CMakeLists.txt:1-51](), [cmake/rexglue_install.cmake:4-12]()

---

## Runtime System Architecture

The `rex::Runtime` class is the central coordinator for runtime behavior. It owns and orchestrates:

- Virtual memory management for guest code via `xmemory.cpp`.
- The kernel state, containing kernel objects and thread scheduling.
- Guest function dispatch through `runtime::FunctionDispatcher`.
- Export symbol resolution for guest modules.
- Hardware backend interfaces (Graphics, Audio, Input).
- Virtual file system (VFS) for managing virtual devices and paths.

### Runtime Subsystem Components and Data Flow

```mermaid
graph LR
    Runtime["rex::Runtime<br/>(runtime.cpp)"]

    Memory["Memory Manager<br/>xmemory.cpp"]
    KernelState["KernelState<br/>kernel_state.cpp"]
    FunctionDispatcher["FunctionDispatcher<br/>function_dispatcher.cpp"]
    ExportResolver["ExportResolver<br/>export_resolver.cpp"]
    FileSystem["VirtualFileSystem<br/>vfs.cpp"]
    GraphicsSystem["GraphicsSystem Interface<br/>(rexgraphics)"]
    AudioSystem["AudioSystem Interface<br/>(rexaudio)"]
    InputSystem["InputSystem Interface<br/>(rexinput)"]

    Runtime --> Memory
    Runtime --> KernelState
    Runtime --> FunctionDispatcher
    Runtime --> ExportResolver
    Runtime --> FileSystem
    Runtime --> GraphicsSystem
    Runtime --> AudioSystem
    Runtime --> InputSystem

    KernelState --> FunctionDispatcher
```

### Key Classes and Responsibilities

- **`rex::Runtime` (`runtime.h`, `runtime.cpp`):**  
  Manages global subsystem instances, lifecycle (Setup, Shutdown), and paths for data (game, user, update, cache, metadata). It exposes APIs to load and launch XEX modules.  
  Setup initializes memory, kernel state, function dispatcher, export resolver, file system, hardware subsystems, and profiler support. The `Setup()` method accepts a `RuntimeConfig` struct to inject hardware backends and kernel initialization callbacks, allowing flexible subsystem configuration including tool mode which skips graphics initialization [src/system/runtime.cpp:37-202](), [include/rex/runtime.h:100-176]().
  
- **`rex::runtime::FunctionDispatcher`:**  
  Dispatches calls from emulated guest PowerPC functions to their host equivalents, managing calling conventions and emulated context [src/system/CMakeLists.txt:1-51]().

- **`rex::system::KernelState`:**  
  Contains kernel objects, manages thread lifecycle and synchronization primitives, and supports kernel APIs [src/system/CMakeLists.txt:1-51]().

- **Virtual File System (`rex::filesystem::VirtualFileSystem`):**  
  Manages mountable devices and path resolution for game:/, user:/, and update:/ virtual volumes [src/system/runtime.cpp:129-174]().

- **Hardware Interfaces:**  
  Graphics, Audio, and Input subsystems implement standard interfaces injected at runtime, allowing for multiple backend implementations (D3D12/Vulkan for graphics, SDL3/FFmpeg for audio, multiple drivers for input) [include/rex/runtime.h:66-75](), [src/system/runtime.cpp:130-197]().

### Initialization Sequence Summary

1. Exception handling support (SEH) initialized for platform exceptions.  
2. Clock system is initialized to map guest tick frequency and system time.  
3. Memory subsystem is created and initialized.  
4. Export resolver and function dispatcher instantiated.  
5. Virtual file system mounts the game and update directories.  
6. Kernel state is created and set as global singleton.  
7. Input system is created from factory and setup attempted.  
8. Audio system is created and setup attempted.  
9. GPU backend is initialized unless running in tool mode (GPU skipped).  
10. Setup completes and runtime instance is globally accessible.

**Sources:** [src/system/runtime.cpp:37-202](), [include/rex/runtime.h:100-176](), [src/system/CMakeLists.txt:1-51]()

---

## Kernel & System Emulation Layer

The `rexkernel` layer provides Xbox 360 kernel and Xbox Access Module (XAM) emulation. This includes emulation of kernel exports, threading and synchronization primitives, Xenon kernel APIs, and interaction with the runtime.

### Kernel Layer Structure

```mermaid
graph TB
    subgraph "Kernel Exports (xboxkrnl)"
        Threading["Threading & Synchronization<br/>xboxkrnl_threading.cpp"]
        Memory["Memory Management<br/>xboxkrnl_memory.cpp"]
        IO["I/O & Filesystem Support<br/>xboxkrnl_io.cpp"]
        RTL["Runtime Library<br/>xboxkrnl_rtl.cpp"]
        Crypto["Cryptography<br/>xboxkrnl_crypt.cpp"]
    end

    subgraph "XAM Services"
        Content["Content Manager<br/>xam_content.cpp"]
        UserProfile["User Profile<br/>xam_user_profile.cpp"]
        AppManager["App Manager<br/>app_manager.cpp"]
    end

    subgraph "Support Utilities"
        ObjectTable["Handle and Object Table<br/>util/object_table.cpp"]
        MMIOHandler["MMIO Hardware Access<br/>mmio_handler.cpp"]
    end

    Threading --> KernelState["KernelState"]
    Memory --> KernelState
    IO --> KernelState
    Content --> UserProfile
    Content --> AppManager
    KernelState --> FunctionDispatcher["FunctionDispatcher"]
```

### Implementation Highlights

- **Threading:** Kernel thread management, scheduling, synchronization objects (events, semaphores, mutexes), user APC/DPC delivery is implemented across `xthread.cpp` and kernel export implementations [src/kernel/CMakeLists.txt:1-64](), [src/system/CMakeLists.txt:1-51]().
  
- **Memory:** Provides kernel memory APIs, handles virtual address allocations, and interacts with the runtime's memory system and O(1) heap allocator for guest allocations.

- **I/O & Filesystem:** Xbox kernel I/O APIs, file access, and integration with the virtual file system layer are implemented, allowing mapping of game virtual paths.

- **XAM Services:** Provides high-level Xbox Access Module services such as content management, DLC handling and user profile features, implemented in respective kernel modules.

- **MMIO Handler:** Hardware emulation for memory-mapped I/O domains to emulate Xbox 360 device registers and behaviors.

**Sources:** [src/kernel/CMakeLists.txt:1-64](), [src/system/CMakeLists.txt:1-51]()

---

## Hardware Abstraction Layer

To support diverse host platforms and enable accurate emulation, the SDK abstracts hardware via modular backends with plugin architecture. This includes graphics, audio, and input subsystems.

### Graphics System

- **Backend Selection:** Controlled by CMake options `REXGLUE_USE_D3D12` (Windows default) and `REXGLUE_USE_VULKAN` (Linux/macOS default) [CMakeLists.txt:32-48]().
- **D3D12 Backend:** Implements command processing, pipeline caching, render target and descriptor management using Direct3D 12 APIs. Source under `src/graphics/d3d12/` [src/graphics/CMakeLists.txt:75-85]().
- **Vulkan Backend:** Provides a cross-platform GPU backend utilizing Vulkan APIs, command buffering, pipeline cache and SPIR-V shader translation. Source under `src/graphics/vulkan/` [src/graphics/CMakeLists.txt:45-55]().
- **Shader Translation:** Translates Xbox 360’s Xenos shaders to DXBC (for D3D12) or SPIR-V (for Vulkan), via a layered shader translator pipeline [src/graphics/CMakeLists.txt:34-42]().
  
### Audio System

- Built on SDL3 for audio playback, with FFmpeg overlays to decode XMA and WMA Pro codecs, essential for Xbox 360 audio container support.  
- Uses `IAudioSystem` interface and implements SDL audio backend [src/audio/CMakeLists.txt:1-41]().

### Input System

- Abstracts Xbox 360 controller and input device emulation. Supports multiple drivers: SDL gamepad, XInput (Windows), mouse/keyboard emulation (MnK) [src/input/CMakeLists.txt:1-38]().

### Integration and Runtime Setup

- All hardware subsystems are injected via the `RuntimeConfig` struct during `rex::Runtime::Setup()`, allowing flexible backend selection or disabling subsystems for tools or headless runs [include/rex/runtime.h:66-75](), [src/system/runtime.cpp:130-197]().

**Sources:** [CMakeLists.txt:32-48](), [src/graphics/CMakeLists.txt:1-106](), [thirdparty/CMakeLists.txt:1-182](), [src/audio/CMakeLists.txt:1-41](), [src/input/CMakeLists.txt:1-38]()

---

## Build System & Dependencies

ReXGlue uses a modern CMake build system enforcing C++23 and requiring Clang 18 or AppleClang 16 with strict compiler flags tailored to large recompilation projects and cross-platform development.

### Key Build Features

- Large code model enabled on Linux x86_64 to support very large binaries (35MB+ text sections).  
- Position independent code and platform-specific source files for exception and threading support.  
- Optional profiling using Tracy and lightweight performance counters for development builds.  
- Graphics backend selection via `REXGLUE_USE_D3D12` or `REXGLUE_USE_VULKAN` options.  
- Comprehensive vendored dependencies including SIMD Everywhere, SDL3, FFmpeg, tomlplusplus and others managed via git submodules.

### Notable Vendored Libraries

| Library              | Purpose                               | Type         |
|----------------------|-------------------------------------|--------------|
| `simde`              | SIMD Everywhere and VMX128 support  | Header-only  |
| `o1heap`             | O(1) heap allocator for runtime     | Static lib   |
| `FFmpeg`             | Audio codec support (XMA, WMA Pro)  | External     |
| `tomlplusplus`       | TOML configuration parsing           | Header-only  |
| `sdl3`               | Windowing, input, and audio backend | External     |

### Installation and SDK Packaging

- Components and dependencies are installed and exported with `rex::` namespace targets for easy integration by downstream projects.  
- Runtime DLLs, GPU plugins, and FidelityFX DLLs are staged alongside executables as needed by platform [cmake/rexglue_install.cmake:1-192]().  
- Helper macros in `rexglue_helpers.cmake` configure compiler and linker flags, manage runtime DLL staging, and macOS Vulkan runtime deployment [cmake/rexglue_helpers.cmake:1-136]().

**Sources:** [CMakeLists.txt:1-183](), [thirdparty/CMakeLists.txt:1-182](), [cmake/rexglue_install.cmake:1-192](), [cmake/rexglue_helpers.cmake:1-136]()

---

## Bridging Natural Language to Code Entities

### Subsystems and Their Representative Code Entities

```mermaid
graph TD
    "Code Generation Pipeline" -->|Implemented By| rexcodegen["rexcodegen"]
    rexcodegen -->|Key Files| InstructionDispatch["Instruction Dispatch System<br/>dispatch_instruction.cpp"]
    rexcodegen -->|Contains| BuilderContext["BuilderContext<br/>builder_context.h"]

    "Runtime Environment" -->|Implemented By| rexruntime["rexruntime"]
    rexruntime -->|Core Class| RuntimeClass["rex::Runtime<br/>include/rex/runtime.h, runtime.cpp"]
    rexruntime -->|Includes| FunctionDispatcher["FunctionDispatcher<br/>function_dispatcher.cpp"]
    rexruntime -->|Kernel State| KernelStateClass["KernelState<br/>kernel_state.cpp"]

    "Kernel Emulation" -->|Implemented By| rexkernel["rexkernel"]
    rexkernel -->|Threading| XboxThread["XThread<br/>xthread.cpp"]
    rexkernel -->|Kernel APIs| XboxKrnExports["xboxkrnl_threading.cpp"]

    "Hardware Abstraction" -->|Graphics Backend| rexgraphics["rexgraphics"]
    rexgraphics -->|D3D12| D3D12Backend["D3D12CommandProcessor<br/>d3d12/command_processor.cpp"]
    rexgraphics -->|Vulkan| VulkanBackend["VulkanCommandProcessor<br/>vulkan/command_processor.cpp"]
    rexgraphics -->|Shader Translation| ShaderPipeline["ShaderTranslation<br/>pipeline/shader/"]

    "Hardware Abstraction" -->|Audio Backend| rexaudio["rexaudio"]
    rexaudio -->|SDL Audio Driver| SDLAudio["SDLAudioSystem (sdl_audio_system.cpp)"]

    "Hardware Abstraction" -->|Input Backend| rexinput["rexinput"]
    rexinput -->|Driver Interface| InputSystem["IInputSystem (input_system.cpp)"]
```

### SDK Architecture Layered Map with Core Code Units

```mermaid
graph TB
    subgraph "Static Recompilation Phase"
        Codegen["rex::codegen"]
        InstructionDispatcher["DispatchInstruction"]
        BuilderContext["BuilderContext"]
    end

    subgraph "Runtime Execution Phase"
        Runtime["rex::Runtime"]
        FunctionDispatcher["FunctionDispatcher"]
        KernelState["KernelState"]
        ExportResolver["ExportResolver"]
    end

    subgraph "Kernel & System Emulation"
        xboxkrnl_threading["xboxkrnl_threading.cpp"]
        xthread["xthread.cpp"]
        mmio_handler["mmio_handler.cpp"]
    end

    subgraph "Hardware Abstraction Layer"
        Graphics["rex::graphics"]
        D3D12["D3D12CommandProcessor"]
        Vulkan["VulkanCommandProcessor"]
        Audio["rexaudio::AudioSystem"]
        Input["rexinput::IInputSystem"]
    end

    Codegen --> Runtime
    Runtime --> KernelState
    KernelState --> xthread
    KernelState --> xboxkrnl_threading
    KernelState --> mmio_handler
    Runtime --> Graphics
    Runtime --> Audio
    Runtime --> Input
```

---

This detailed architectural overview equips onboarding engineers and contributors with insight into the comprehensive subsystem layering and key code entities facilitating Xbox 360 static recompilation and execution.

**Sources:**  
[CMakeLists.txt:1-183](), [src/system/runtime.cpp:2-202](), [src/system/CMakeLists.txt:1-51](), [src/core/CMakeLists.txt:4-25](), [cmake/rexglue_helpers.cmake:1-136](), [cmake/rexglue_install.cmake:1-192]()

---

# Page: Code Generation Pipeline

# Code Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/codegen/codegen_context.h](include/rex/codegen/codegen_context.h)
- [include/rex/codegen/config.h](include/rex/codegen/config.h)
- [include/rex/codegen/function_graph.h](include/rex/codegen/function_graph.h)
- [include/rex/codegen/function_node.h](include/rex/codegen/function_node.h)
- [include/rex/codegen/function_scanner.h](include/rex/codegen/function_scanner.h)
- [src/codegen/analyze.cpp](src/codegen/analyze.cpp)
- [src/codegen/builders/builder_context.h](src/codegen/builders/builder_context.h)
- [src/codegen/builders/context.cpp](src/codegen/builders/context.cpp)
- [src/codegen/codegen.cpp](src/codegen/codegen.cpp)
- [src/codegen/codegen_context.cpp](src/codegen/codegen_context.cpp)
- [src/codegen/config.cpp](src/codegen/config.cpp)
- [src/codegen/function_graph.cpp](src/codegen/function_graph.cpp)
- [src/codegen/function_scanner.cpp](src/codegen/function_scanner.cpp)
- [src/codegen/phase_discover.cpp](src/codegen/phase_discover.cpp)
- [src/codegen/phase_gapfill.cpp](src/codegen/phase_gapfill.cpp)
- [src/codegen/phase_helpers.h](src/codegen/phase_helpers.h)
- [src/codegen/phase_merge.cpp](src/codegen/phase_merge.cpp)
- [src/codegen/phase_register.cpp](src/codegen/phase_register.cpp)
- [src/codegen/phase_scan.cpp](src/codegen/phase_scan.cpp)
- [src/codegen/phase_validate.cpp](src/codegen/phase_validate.cpp)

</details>



## Overview

The Code Generation Pipeline transforms Xbox 360 PowerPC binaries (commonly in XEX format) into portable C++ source code through a structured static recompilation process. This transformation involves multiple phases that analyze the binary’s executable regions, discover function boundaries, construct a detailed function dependency graph, translate PowerPC instructions to high-level C++ constructs, and finally emit organized C++ source code suitable for compilation.

Central to this pipeline is the `CodegenContext` which consolidates binary data, decoded instructions, function analysis, and configuration. The pipeline advances in sequential phases, each focusing on a distinct aspect of code recovery and generation.

The process supports manual configuration overrides, exception handling, and maintains correctness and completeness through iterative analysis and resolution.

This page provides a high-level summary of the pipeline’s stages and core components, linking to detailed child pages for each aspect.

---

## Complete Pipeline Architecture

The pipeline operates as a series of interconnected phases organized around core data structures and orchestrated through the `Analyze` function. The stages transform raw binary input plus configuration into final emitted C++ source output.

### Pipeline Flow Diagram

```mermaid
graph TB
    subgraph "Input Space"
        XEX["XEX Binary"]
        Config["RecompilerConfig<br/>(TOML)"]
    end
    
    subgraph "Phase 1: Analysis [analyze.cpp]"
        Register["phases::Register<br/>Imports/Exports"]
        Scan["phases::Scan<br/>Code/Data regions"]
        Discover["phases::Discover<br/>FunctionScanner"]
        GapFill["phases::GapFill<br/>Uncovered regions"]
    end
    
    subgraph "Phase 2: Graph [function_graph.cpp]"
        FGraph["FunctionGraph"]
        FNode["FunctionNode"]
        Merge["phases::Merge<br/>Resolve Jumps"]
        Validate["phases::Validate"]
    end
    
    subgraph "Phase 3: Codegen [instruction_dispatch.cpp,recompiler.cpp]"
        Dispatch["InstructionDispatch<br/>(DispatchInstruction)"]
        Builders["Instruction Builders<br/>(builders/ *.cpp)"]
        Emitter["BuilderContext & CodeEmitter"]
    end
    
    subgraph "Phase 4: Output [codegen_writer.cpp]"
        Templates["TemplateRegistry<br/>(Inja templating)"]
        Writer["CodegenWriter"]
        CPP["C++ Source (*.cpp, *.h)"]
    end
    
    XEX --> Register
    Config --> Register
    Register --> Scan
    Scan --> Discover
    Discover --> GapFill
    GapFill --> FGraph
    FGraph --> Merge
    Merge --> Validate
    Validate --> Dispatch
    Dispatch --> Builders
    Builders --> Emitter
    Emitter --> Writer
    Writer --> Templates
    Templates --> CPP
```

This diagram illustrates the linear progression beginning with raw binary and configuration input, moving through analysis and function graph construction, instruction translation, and culminating with the generation of C++ source files.

**Sources:**  
[src/codegen/analyze.cpp:26-89](),  
[src/codegen/codegen.cpp:21-92]()

---

## Core Components

| Component                | Class / Namespace              | Role                                                                                              |
|-------------------------|-------------------------------|--------------------------------------------------------------------------------------------------|
| **Context**             | `CodegenContext`              | Central container holding the loaded `BinaryView`, decoded instructions (`DecodedBinary`), the `FunctionGraph`, and configuration options. Manages pipeline state. <br/>[src/codegen/codegen_context.cpp:26-82]() |
| **Binary Access**       | `BinaryView`                  | Provides memory section lookup, address translation, and raw binary access within loaded modules. <br/>[src/codegen/binary_view.cpp:1-40]() |
| **Disassembly**         | `DecodedBinary`               | Caches PowerPC instruction decodings across binary for scan and discovery phases. <br/>[src/codegen/decoded_binary.cpp:1-50]() |
| **Function Scanner**    | `FunctionScanner`              | Implements recursive, heuristic-driven discovery of functions and basic blocks, including jump table detection. <br/>[src/codegen/function_scanner.cpp:33-171]() |
| **Function Graph**      | `FunctionGraph`, `FunctionNode` | Manages function lifecycle states (registered, discovered, sealed), unresolved jumps, merging and final validation of function boundaries. <br/>[src/codegen/function_graph.cpp:40-160]() |
| **Instruction Dispatch**| `DispatchInstruction`           | Maps PowerPC opcodes to their corresponding builder functions for instruction translation. Reports unimplemented instructions. <br/>[src/codegen/instruction_dispatch.cpp:1-60]() |
| **Instruction Builders**| Multiple builder modules        | Contains logic for translating instruction categories (memory operations, branches, arithmetic, floating point, vector) into C++ instructions. <br/>[src/codegen/builders/arithmetic.cpp:10-80]() |
| **Code Generator**      | `BuilderContext`, `CodegenWriter` | Coordinates emitting fully formed C++ translation units, manages local variables, and writes output files using the Inja templating system. <br/>[src/codegen/codegen_writer.cpp:140-210]() |
| **Configuration**       | `RecompilerConfig`              | TOML-driven layered configuration supporting manual overrides for functions, jump tables, mid-asm hooks, and codegen options. <br/>[include/rex/codegen/config.h:60-155](), [src/codegen/config.cpp:14-175]() |

---

## Phase 1: Binary Analysis & Block Discovery

This phase inspects the binary's executable sections and applies heuristics to find function start points as well as basic blocks within each function.

- **Register:** Add imports, declared helpers, and manual config hints as root entry points in the function graph, priming the discovery phase. Implements `phases::Register`. [src/codegen/phase_register.cpp:1-40]()
- **Scan:** Decode the entire binary to differentiate code and data regions through linear sweep and heuristics around invalid instruction density. This is handled by `phases::Scan`. [src/codegen/phase_scan.cpp:1-60]()
- **Discover:** Use `FunctionScanner` to recursively trace function control flow, detect jump tables, and identify call targets. This phase builds up `FunctionBlocks` containing discovered blocks, instructions, jump tables, and outgoing calls. [src/codegen/phase_discover.cpp:30-190]()

Iterative exploration continues until all executable areas are covered. This provides a robust foundation for building a function-level map of the code.

For details, see [Binary Analysis & Block Discovery](#2.1).

---

## Phase 2: Function Graph & Resolution

This stage constructs a comprehensive function call graph, resolves indirect jumps and calls, merges function chunks, and validates function boundaries.

- **Merge:** Resolves all outstanding unresolved jumps by comparing known functions, imports, and labels. Performs iterative passes until no further changes occur. Seals functions that have all branches resolved. [src/codegen/phase_merge.cpp:30-80]()
- **GapFill:** Detects and incorporates any uncovered code regions as additional functions, typically filling holes missed by discovery, while filtering out exception handler data patterns. [src/codegen/phase_gapfill.cpp:30-170]()
- **Validate:** Ensures functions have valid sizes and addresses, flags warnings for anomalies like discontinuous functions or unimplemented instructions, preparing for code emission. [src/codegen/phase_validate.cpp:30-100]()

The `FunctionGraph` manages `FunctionNode`s’ lifecycle states:  
- `kRegistered` (discovered but not yet decoded),  
- `kDiscovered` (with blocks and instructions known), and  
- `kSealed` (fully resolved and ready for generation).

For more, see [Function Graph & Resolution](#2.2).

---

## Phase 3: Instruction Translation

This phase converts PowerPC machine instructions into a high-level intermediate representation, eventually emitting C++ source.

- **Instruction Dispatch System:** The `DispatchInstruction` system performs static dispatch of over 600 PowerPC opcodes to dedicated specialized builder functions. It ensures efficient per-instruction decoding and handles reporting of unsupported instructions to improve coverage. [src/codegen/instruction_dispatch.cpp:1-60]()
- **Instruction Builders:** The translation is modularized into seven major builder categories, including:  
  - Memory & Load/Store builders  
  - Control Flow & Branch builders  
  - Arithmetic & Logical builders  
  - Floating Point & Vector builders  
Each builder uses the `BuilderContext` which tracks registers, local variables, CSR state, and active jump tables, assisting in generating optimal C++ code. The builder architecture emphasizes maintainability and extensibility. [src/codegen/builders/builder_context.cpp:1-211](), [src/codegen/builders/builder_context.h:1-212]()

- **Register localization:** Configuration flags in `RecompilerConfig` enable promotion of some guest registers (GPRs, CRs, CTR, XER) to local C++ variables for cleaner, more efficient code. [include/rex/codegen/config.h:90-115]()

For details, see [Instruction Dispatch System](#2.3) and [Instruction Builders](#2.4).

---

## Phase 4: Code Emission & Output Generation

In the final phase, the translated intermediate representation is emitted into output C++ source files, organized per project conventions.

- **CodegenWriter:** Handles output directory management, file generation, incremental writes, cleanup of stale files, and batching of multiple functions per output module. [src/codegen/codegen_writer.cpp:140-210]()
- **Template Registry:** Uses the Inja templating system to produce flexible and readable C++ headers, source files, and build configurations based on project templates. This allows customization and incremental enhancements to output formatting and structure. [src/codegen/template_registry.cpp:15-75]()
- **rexcrt mapping:** Maps guest CRT function names to their addresses in the binary, enabling generation of shim functions or direct calls in emitted code. [src/codegen/config.cpp:150-180]()

This step also performs optimization such as local variable allocation for registers, and generates metadata for exception handling.

See [Code Emission & Output Generation](#2.5) for comprehensive details.

---

## Configuration & Manual Overrides

`RecompilerConfig` is a layered, TOML-driven configuration system allowing manual control and tuning of codegen behavior.

- Supports explicit function entry points and chunk declarations to handle discontinuous functions.
- Allows overriding or hinting jump table addresses and structures.
- Supports mid-assembly hooks for injection of custom assembly within emitted code.
- Provides flags for register promotion, exception handler generation, and DLL module marking.
- `rexcrt` section maps known CRT APIs to addresses, integrating guest runtime support.
- Supports recursive inclusion of config files with predictable merge semantics (scalars last-wins, tables additive).
- Validates configuration correctness before starting pipeline.

For full config details, see [Codegen Configuration](#2.6).

---

## Bridging Concepts: From Pipeline Space to Code Entities

These diagrams help relate the natural language phases of the pipeline to specific code entities and source files, assisting developers in navigating and extending the SDK.

### Diagram: Analysis Pipeline and Function Graph Components

```mermaid
classDiagram
    class CodegenContext {
        +config: RecompilerConfig
        +binary: BinaryView
        +graph: FunctionGraph
        +decoded: DecodedBinary
    }
    class AnalyzePhases {
        <<namespace>>
        +Register()
        +Scan()
        +Discover()
        +GapFill()
        +Merge()
        +Validate()
    }
    class FunctionScanner {
        +discoverBlocks(entry_point, pdata_size)
        +detect_jump_table(bctr_addr)
    }
    class FunctionGraph {
        +addFunction(...)
        +tryResolveFunction(...)
        +sealAllReady()
    }
    class FunctionNode {
        +base()
        +size()
        +discover(...)
        +seal()
    }

    CodegenContext --> FunctionGraph : owns
    CodegenContext --> FunctionScanner : uses
    AnalyzePhases ..> CodegenContext : modifies
    AnalyzePhases ..> FunctionScanner : calls
    AnalyzePhases ..> FunctionGraph : calls
    FunctionGraph "1" --> "*" FunctionNode : manages
```

### Diagram: Instruction Translation & Emission Components

```mermaid
classDiagram
    class DispatchInstruction {
        +opcode_table[600+]
        +dispatch(instruction)
    }
    class BuilderContext {
        +emitCode(...)
        +registerHelpers
    }
    class InstructionBuilders {
        +MemoryBuilders
        +BranchBuilders
        +ArithmeticBuilders
        +VectorBuilders
    }
    class CodegenWriter {
        +write(force)
    }
    class TemplateRegistry {
        +render(template_name, json_data)
    }

    DispatchInstruction --> BuilderContext : invokes
    BuilderContext --> InstructionBuilders : groups of builder functions
    BuilderContext --> CodegenWriter : generates code strings
    CodegenWriter --> TemplateRegistry : uses to render files
```

---

## Summary

The ReXGlue SDK's Code Generation Pipeline converts raw Xbox 360 binary PowerPC code into portable and maintainable C++ through a rigorously phased approach. Starting from binary analysis and block discovery, progressing through function graph resolution and instruction dispatch, and culminating in efficient code emission powered by templating and configuration, this pipeline forms the foundation of static recompilation for the platform.

Each stage is designed for extensibility, correctness, and transparency, with manual override capabilities and robust validation ensuring quality output.

For full technical depth, refer to the child pages documenting each phase in detail.

---

## Related Pages

- [Binary Analysis & Block Discovery](#2.1)  
- [Function Graph & Resolution](#2.2)  
- [Instruction Dispatch System](#2.3)  
- [Instruction Builders](#2.4)  
- [Code Emission & Output Generation](#2.5)  
- [Codegen Configuration](#2.6)  

---

**Sources:**  
[src/codegen/analyze.cpp:26-89](),  
[src/codegen/codegen.cpp:21-92](),  
[src/codegen/function_scanner.cpp:33-171](),  
[src/codegen/phase_discover.cpp:30-190](),  
[src/codegen/phase_merge.cpp:30-80](),  
[src/codegen/phase_gapfill.cpp:30-170](),  
[src/codegen/codegen_context.cpp:26-82](),  
[include/rex/codegen/config.h:60-155](),  
[src/codegen/config.cpp:14-175]()

---

# Page: Binary Analysis & Block Discovery

# Binary Analysis & Block Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/codegen/codegen_context.h](include/rex/codegen/codegen_context.h)
- [include/rex/codegen/codegen_writer.h](include/rex/codegen/codegen_writer.h)
- [include/rex/codegen/function_graph.h](include/rex/codegen/function_graph.h)
- [include/rex/codegen/function_node.h](include/rex/codegen/function_node.h)
- [include/rex/codegen/function_scanner.h](include/rex/codegen/function_scanner.h)
- [src/codegen/analyze.cpp](src/codegen/analyze.cpp)
- [src/codegen/builders/builder_context.h](src/codegen/builders/builder_context.h)
- [src/codegen/builders/context.cpp](src/codegen/builders/context.cpp)
- [src/codegen/codegen_flags.cpp](src/codegen/codegen_flags.cpp)
- [src/codegen/codegen_flags.h](src/codegen/codegen_flags.h)
- [src/codegen/codegen_writer.cpp](src/codegen/codegen_writer.cpp)
- [src/codegen/function_graph.cpp](src/codegen/function_graph.cpp)
- [src/codegen/function_scanner.cpp](src/codegen/function_scanner.cpp)
- [src/codegen/phase_discover.cpp](src/codegen/phase_discover.cpp)
- [src/codegen/phase_gapfill.cpp](src/codegen/phase_gapfill.cpp)
- [src/codegen/phase_helpers.h](src/codegen/phase_helpers.h)
- [src/codegen/phase_merge.cpp](src/codegen/phase_merge.cpp)
- [src/codegen/phase_register.cpp](src/codegen/phase_register.cpp)
- [src/codegen/phase_scan.cpp](src/codegen/phase_scan.cpp)
- [src/codegen/phase_validate.cpp](src/codegen/phase_validate.cpp)
- [src/core/perf/counter.cpp](src/core/perf/counter.cpp)

</details>



## Overview

Binary analysis and block discovery is a foundational subsystem within the ReXGlue static recompilation pipeline. Its purpose is to transform raw PowerPC machine code from an Xbox 360 binary into a structured, semantic representation consisting of functions, basic blocks, jump tables, and control flow graphs. This subsystem handles complexities arising from non-contiguous function chunks, nuanced function boundaries, indirect branches (via jump tables), and overlapping code segments such as ABI helpers.

The core component, `FunctionScanner`, operates on executable memory sections via a binary abstraction (`BinaryView`). It performs recursive block scanning, applies heuristics to identify function prologues and epilogues, detects jump tables by analyzing indirect branches, and builds a function’s CFG in terms of basic blocks and their branch targets. Discovered functions are represented by instances of `FunctionNode` contained within a global `FunctionGraph`, which manages their lifecycle states and resolves inter-function calls.

Key challenges addressed include:

- Handling discontinuous functions segmented via user configuration or derived from the exception handling `.pdata` tables.
- Recognizing multiple jump table patterns emitted by Xbox 360 compilers.
- Detecting ABI helper functions by byte-pattern scanning.
- Employing vacancy rules to decide whether uncovered code should be absorbed into existing functions or registered as new gap fill units.
- Iterative resolution of unresolved jump targets and sealing functions once all internal branches are confirmed.

Sources: [src/codegen/function_scanner.cpp:1-147](), [src/codegen/phase_discover.cpp:42-191](), [src/codegen/analyze.cpp:26-89]()

---

## Analysis Pipeline Phases

The binary analysis is orchestrated through a multi-phase pipeline implemented in `rex::codegen::Analyze()`. The phases work sequentially to register known functions, scan memory sections, discover function blocks, fill gaps, merge and resolve branches, and finally validate the integrity of the discovered graph.

```mermaid
graph TD
    subgraph "rex::codegen::Analyze Pipeline"
    Register["1. Register<br/>(phases::Register)"]
    Scan["2. Scan<br/>(phases::Scan)"]
    Discover["3. Discover<br/>(phases::Discover)"]
    GapFill["4. GapFill<br/>(phases::GapFill)"]
    Merge["5. Merge<br/>(phases::Merge)"]
    Validate["6. Validate<br/>(phases::Validate)"]
    end

    Register --> Scan
    Scan --> Discover
    Discover --> GapFill
    GapFill --> Merge
    Merge --> Validate
```

**Figure 1: Analysis pipeline phases and their order**

### Phase Details

1. **Register Phase**  
   Registers known function entry points derived from imports, user-configured (CONFIG) functions, `.pdata` exception handler function addresses (PDATA), and ABI helpers. This phase initializes `FunctionNode` instances with appropriate authority levels and marks exception handlers for later boundary enforcement [src/codegen/phase_register.cpp:42-154](), [src/codegen/analyze.cpp:33-39]().

2. **Scan Phase**  
   Divides the binary memory into executable `CodeRegion` and non-executable `DataRegion` segments based on memory content heuristics. This segmentation prevents inappropriate merges across unrelated code segments [src/codegen/phase_scan.cpp:84-164]().

3. **Discover Phase**  
   Iteratively scans each registered function entry point to recursively discover basic blocks and branch edges. Utilizes `FunctionScanner` to follow control flow, identify instructions, detect jump tables, and gather unresolved branches. Also registers new functions discovered from branch targets [src/codegen/phase_discover.cpp:42-191]().

4. **GapFill Phase**  
   Identifies uncovered executable regions not claimed by any function and registers them as speculative functions with `GAP_FILL` authority. These gap fills act as placeholders that may later be merged with discovered functions if vacancy rules permit [src/codegen/phase_gapfill.cpp:122-173]().

5. **Merge Phase**  
   Resolves previously unresolved jumps by matching branch targets to known functions, labels, or imports. Absorbs gap fill functions into neighboring discovered functions when allowed. Finally seals functions with all branches resolved, marking them ready for code generation [src/codegen/phase_merge.cpp:30-80]().

6. **Validate Phase**  
   Validates that all branches and calls resolve to registered functions or valid internal labels. Reports errors via `AnalysisErrors` for unresolved calls or out-of-bounds jump targets, blocking code generation until resolved [src/codegen/phase_validate.cpp:45-156]().

Sources: [src/codegen/analyze.cpp:26-89](), [src/codegen/phase_register.cpp:42-154](), [src/codegen/phase_scan.cpp:84-164](), [src/codegen/phase_discover.cpp:42-191](), [src/codegen/phase_gapfill.cpp:122-173](), [src/codegen/phase_merge.cpp:30-80](), [src/codegen/phase_validate.cpp:45-156]()

---

## Block Discovery Algorithm

Block discovery is performed by the `FunctionScanner` class, which explores code starting from a known function entry address by recursively analyzing control flow to collect all reachable basic blocks.

```mermaid
graph LR
    Worklist["Worklist Stack<br/>(rex::guest_addr_t)"]
    FunctionScanner["rex::codegen::FunctionScanner"]
    DecodedBinary["rex::codegen::DecodedBinary"]
    FunctionGraph["rex::codegen::FunctionGraph"]

    Worklist -->|"Pop next address"| FunctionScanner
    FunctionScanner -->|"Decode instruction at address"| DecodedBinary
    DecodedBinary -->|"Return instruction data"| FunctionScanner
    FunctionScanner -->|"Add discovered blocks, jump tables"| FunctionGraph
    FunctionScanner -->|"Push next addresses"| Worklist
```

**Figure 2: Data flow and recursive block discovery**

### Key Concepts

- **DiscoveredBlock**  
  A basic block discovered during recursive scanning, describing the start and end addresses, whether it ends with a terminal instruction (e.g., branch or return), the set of successor block addresses (branch targets), and a size projection for conditional branch fall-through detection [include/rex/codegen/function_scanner.h:50-57]().

- **Termination of Blocks**  
  Discovery ends a block upon hitting an instruction like `blr`, `bctr` (returns), or an unconditional branch (`b`). The scanner also heuristically identifies function epilogues and prologues using instruction patterns to avoid overextending blocks [src/codegen/function_scanner.cpp:64-119]().

- **Successor Branch Tracking**  
  Branch and call instruction target addresses are collected into a worklist for recursive discovery, supporting fall-through and conditional branching.

Sources: [src/codegen/function_scanner.cpp:64-119](), [include/rex/codegen/function_scanner.h:50-57]()

---

## Jump Table Detection

Jump tables implement multi-way branches and are detected during block discovery via analysis of indirect branches (`bctr`). The `FunctionScanner` attempts to recognize four common Xbox 360 jump table patterns by backward instruction pattern matching and decoding.

| Jump Table Pattern | How Target Addresses Are Obtained                    | Description                                                |
|--------------------|-----------------------------------------------------|------------------------------------------------------------|
| **Absolute**       | `lwzx` loads full 32-bit absolute addresses         | Table entries directly store full function addresses.      |
| **Computed**       | `lbzx` loads byte offset, shifted by rotate-mask    | Offsets are bytes, shifted before adding to base address.  |
| **ByteOffset**     | `lbzx` loads byte offset, used as is (no shift)     | Byte offsets added directly to a base address.             |
| **ShortOffset**    | `lhzx` loads half-word (16-bit) offset, added to base| Table entries are 16-bit half-word offsets.                |

Detection involves:

- Identifying the `bctr` instruction and its use of the `ctr` register.
- Backward scanning to locate the indexed load (`lwzx`, `lbzx`, or `lhzx`) loading an entry from the jump table.
- Resolving the jump table base address by combining `lis` and `addi` instructions.
- Detecting bounds checks constraining the jump index register using comparison instructions like `cmpli` or `clrlwi`.
- Extracting and validating jump targets within the binary’s code regions.

If successful, `detect_jump_table` returns a fully resolved `JumpTable` instance for inclusion in the function’s control flow [src/codegen/function_scanner.cpp:173-202]().

Sources: [src/codegen/function_scanner.cpp:173-202]()

---

## Function State Machine

Function discovery and resolution are encapsulated in the `FunctionNode` class, which tracks the lifecycle of each function with a three-state machine:

```mermaid
stateDiagram-v2
    [*] --> kRegistered: addFunction()
    kRegistered --> kDiscovered: discover() or discoverAsImport()
    kDiscovered --> kSealed: trySealFunction()
    kSealed --> [*]

    note right of kRegistered
        - Function entry point known
        - Authority assigned (e.g., CONFIG, IMPORT, PDATA)
        - No blocks or instructions loaded yet
    end note

    note right of kDiscovered
        - Discovered blocks assigned
        - May contain unresolved branches
    end note
    
    note right of kSealed
        - All branches resolved
        - Function boundaries fixed
        - Ready for code emission
    end note
```

**Figure 3: FunctionNode lifecycle states and transitions**

### Authority Levels

Functions are registered with an `FunctionAuthority` tier that affects boundary mutability, merge eligibility, and semantics:

| Authority        | Description                                         | Merge Eligibility                   |
|------------------|-----------------------------------------------------|-----------------------------------|
| `GAP_FILL`       | Speculative functions from uncovered gaps          | Can be absorbed into others         |
| `DISCOVERED`     | Functions discovered via scanning or branch targets| Immutable entry points              |
| `VTABLE`         | Functions found from vtable references              | Always protected                   |
| `HELPER`         | ABI helper functions identified by signature       | Always protected                   |
| `PDATA`          | Functions registered from `.pdata` exception handler| Boundaries are fixed but size expandable |
| `CONFIG`         | User-configured functions with explicit boundaries | Always protected                   |
| `IMPORT`         | External imported functions                          | Always protected and no blocks     |

`GAP_FILL` functions may later be merged into immutable functions if vacancy rules permit. Authorities `CONFIG`, `IMPORT`, and others generally prevent merging for correctness [src/codegen/phase_discover.cpp:72-82](), [src/codegen/phase_gapfill.cpp:179-213]().

Sources: [include/rex/codegen/function_node.h:24-173](), [src/codegen/phase_discover.cpp:72-82](), [src/codegen/phase_gapfill.cpp:179-213]()

---

## Analysis Errors & Validation

The analysis subsystem includes an `AnalysisErrors` tracker to capture and report issues during merge and validate phases. Key error categories include:

| Error Category       | Description                                                                           |
|----------------------|---------------------------------------------------------------------------------------|
| `UnresolvedCall`     | Branch or call to address not registered as a function or import                      |
| `MissingJumpTable`   | Indirect jump where no jump table pattern could be detected                           |
| `JumpTargetOutOfBounds` | Target address outside known executable regions                                     |
| `DiscontinuousFunction` | Function with unexpected gaps or unresolved branch targets                          |

After jump resolution (merge phase), the validate phase confirms that all branches and calls are resolved to known functions or internal labels, generating errors for any unresolved targets and blocking further code generation until fixed [src/codegen/analyze.cpp:95-152](), [src/codegen/phase_validate.cpp:45-156]().

Sources: [src/codegen/analyze.cpp:95-152](), [src/codegen/phase_validate.cpp:45-156]()

---

## Glossary of Key Classes & Data Flow

```mermaid
graph TD
  NL_FunctionScanner["Natural Language: Function Scanner"] -->|Implements| CS_FunctionScanner["rex::codegen::FunctionScanner"]
  CS_FunctionScanner -->|Discovers blocks and jump tables| CS_FunctionBlocks["FunctionBlocks"]
  CS_FunctionBlocks -->|Contains| CS_DiscoveredBlock["DiscoveredBlock"]
  CS_FunctionScanner -->|Uses| CS_DecodedBinary["rex::codegen::DecodedBinary"]
  CS_FunctionScanner -->|Adds discovered info to| CS_FunctionGraph["rex::codegen::FunctionGraph"]
  CS_FunctionGraph -->|Manages| CS_FunctionNode["rex::codegen::FunctionNode"]
  CS_FunctionNode -->|Tracks states: Registered, Discovered, Sealed| CS_FunctionState["FunctionState enum"]
  CS_FunctionNode -->|Uses authority levels| CS_FunctionAuthority["FunctionAuthority enum"]
  CS_FunctionGraph -->|Calls| CS_tryResolveFunction["tryResolveFunction()"]
  CS_tryResolveFunction -->|Resolves unresolved jumps in| CS_FunctionNode
```

**Figure 4: Core entities bridging natural language and code components in function scanning and graph building**

```mermaid
graph TD
  RegisterPhase["Register Phase"] -->|Adds entry points as| FuncNodes["FunctionNode (Registered state)"]
  FuncNodes -->|Recursive block discovery via| Scanner["FunctionScanner::discover_blocks()"]
  Scanner -->|Populates blocks, labels, calls| FuncNodes
  FuncNodes -->|Resolve unresolved jumps| MergePhase["Merge Phase"]
  MergePhase -->|Seal functions, absorb gap fills| FuncNodes
  FuncNodes -->|Ready for code emission| CodegenPipeline["Code Emission Pipeline"]
```

**Figure 5: End-to-end flow linking high-level analysis phases to core code entities**

---

## Summary

The ReXGlue SDK’s binary analysis and block discovery subsystem systematically transforms raw PowerPC executable code from an Xbox 360 binary into a precise intermediate representation of functions, control flow, and jump tables. Through a robust multi-pass pipeline, it leverages recursive control flow scanning (`FunctionScanner`), jump table pattern recognition, function graph management (`FunctionGraph` and `FunctionNode`), and iterative resolution phases.

Key subsystems such as function authority and function state machines enable fine-grained handling of complex binary characteristics like exceptions, ABI helpers, and indirect jumps. The analysis errors module ensures detection and reporting of unresolved or erroneous code regions, preserving recompilation correctness.

Mastering this layer is essential for understanding ReXGlue’s static recompilation pipeline and extending its code analysis and function reconstruction capabilities.

---

## Sources

- [src/codegen/function_scanner.cpp:1-147]()
- [src/codegen/phase_discover.cpp:42-191]()
- [src/codegen/analyze.cpp:26-89]()
- [src/codegen/phase_register.cpp:42-154]()
- [src/codegen/phase_scan.cpp:84-164]()
- [src/codegen/phase_gapfill.cpp:122-173]()
- [src/codegen/phase_merge.cpp:30-80]()
- [src/codegen/phase_validate.cpp:45-156]()
- [include/rex/codegen/function_graph.h:31-175]()
- [include/rex/codegen/function_node.h:24-173]()
- [include/rex/codegen/function_scanner.h:50-57]()

---

# Page: Function Graph & Resolution

# Function Graph & Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/codegen/codegen_context.h](include/rex/codegen/codegen_context.h)
- [include/rex/codegen/function_graph.h](include/rex/codegen/function_graph.h)
- [include/rex/codegen/function_node.h](include/rex/codegen/function_node.h)
- [include/rex/codegen/function_scanner.h](include/rex/codegen/function_scanner.h)
- [include/rex/codegen/function_types.h](include/rex/codegen/function_types.h)
- [include/rex/codegen/output_partition.h](include/rex/codegen/output_partition.h)
- [include/rex/codegen/output_stamp.h](include/rex/codegen/output_stamp.h)
- [include/rex/hash.h](include/rex/hash.h)
- [src/codegen/analyze.cpp](src/codegen/analyze.cpp)
- [src/codegen/builders/builder_context.h](src/codegen/builders/builder_context.h)
- [src/codegen/builders/context.cpp](src/codegen/builders/context.cpp)
- [src/codegen/function_graph.cpp](src/codegen/function_graph.cpp)
- [src/codegen/function_scanner.cpp](src/codegen/function_scanner.cpp)
- [src/codegen/phase_discover.cpp](src/codegen/phase_discover.cpp)
- [src/codegen/phase_gapfill.cpp](src/codegen/phase_gapfill.cpp)
- [src/codegen/phase_helpers.h](src/codegen/phase_helpers.h)
- [src/codegen/phase_merge.cpp](src/codegen/phase_merge.cpp)
- [src/codegen/phase_register.cpp](src/codegen/phase_register.cpp)
- [src/codegen/phase_scan.cpp](src/codegen/phase_scan.cpp)
- [src/codegen/phase_validate.cpp](src/codegen/phase_validate.cpp)

</details>





## Purpose & Scope

The **Function Graph & Resolution** system is responsible for organizing all functions identified in the Xbox 360 binary as part of the static recompilation process. It manages:

- How functions are ordered and represented as stateful objects.
- The discovery of function code blocks and instructions.
- Resolution of call and jump dependencies between functions.
- Controlled merging of code regions governed by authority levels.
- Preparation of functions for final code emission.

Two core abstractions are the `FunctionNode` (representing individual functions with their metadata and code) and the `FunctionGraph` (the container managing all functions with their relations and merging logic).

This page details:

- The function lifecycle state machine.
- The hierarchy of function authorities controlling mutability.
- Internal data structures and their roles.
- The resolution process for jumps and calls.
- Vacancy checking and absorption for merging sparse code.
- Integration with the overall binary decoding pipeline (`BinaryView`, `DecodedBinary`).

**Sources:**  
[include/rex/codegen/function_graph.h:1-90](), [src/codegen/function_graph.cpp:2-253](), [include/rex/codegen/function_node.h:1-180](), [include/rex/codegen/function_types.h:30-180](), [src/codegen/function_scanner.cpp:1-180](), [src/codegen/phase_discover.cpp:1-191](), [src/codegen/phase_merge.cpp:1-80](), [src/codegen/phase_gapfill.cpp:1-173](), [src/codegen/phase_register.cpp:1-220](), [src/codegen/phase_validate.cpp:1-166]()

---

## Function State Machine

Functions in the graph follow a **three-state lifecycle** transitioning as they are discovered, resolved, and finalized:

```mermaid
stateDiagram-v2
    [*] --> kRegistered : "FunctionNode constructor"
    kRegistered --> kDiscovered : "discover() / discoverAsImport()"
    kDiscovered --> kSealed : "seal()"
    kSealed --> [*] : "CodegenWriter::write()"
    
    note right of kRegistered
        "Entry point known"
        "No blocks or instructions assigned"
        "Authority governs merging eligibility"
    end note
    
    note right of kDiscovered
        "Blocks and instructions assigned"
        "May have unresolved jumps"
        "Can grow by absorbing vacant regions"
    end note
    
    note right of kSealed
        "All unresolved jumps resolved"
        "Blocks sorted, merged if needed"
        "Analysis computed (including exception info)"
        "Immutable state"
    end note
```

### States

| State      | Symbol                    | Description                                                    | Transition Conditions                  |
|------------|---------------------------|----------------------------------------------------------------|--------------------------------------|
| Registered | `FunctionState::kRegistered` | Function registered with known entry but not discovered.      | Discovered by assigning blocks & instructions or marked as import. |
| Discovered | `FunctionState::kDiscovered` | Blocks and instructions set; unresolved jumps possible.       | Jumps resolved and boundaries finalized; can absorb vacant code regions. |
| Sealed     | `FunctionState::kSealed`     | Fully resolved and immutable; ready for code generation.      | Requires no unresolved jumps for non-imports, blocks sorted, analysis done. |

Key methods controlling these states:

- `bool canDiscover() const;` — returns `true` if in `kRegistered` state to allow discovery [include/rex/codegen/function_node.h:65]().
- `void discover(...)` — move `kRegistered` → `kDiscovered` by assigning blocks, instructions, and labels [src/codegen/function_graph.cpp:83-109]().
- `bool canSeal() const;` — checks if function can be sealed (no unresolved jumps and valid blocks) [src/codegen/function_graph.cpp:120-130]().
- `void seal();` — perfoms final sorting, analysis, and marks function sealed [src/codegen/function_graph.cpp:265-312]().

---

## Function Authority Hierarchy

Each function is associated with a `FunctionAuthority` enum value that indicates the source and mutability of its boundaries. This hierarchy determines:

- Whether functions can be merged or absorbed.
- Which functions take precedence when overlapping or conflicting.

| Authority    | Enum Value | Description                                           | Boundary Mutability              | Merge Eligibility                 |
|--------------|------------|-------------------------------------------------------|--------------------------------|----------------------------------|
| GAP_FILL     | 0          | Speculative functions from filling gaps               | Mutable                        | Can be absorbed/merged           |
| DISCOVERED   | 1          | Functions found by scanning call targets              | Immutable entry boundary       | Can be merged if no protections  |
| VTABLE       | 2          | Functions identified in vtables                        | Immutable                     | No merging allowed               |
| HELPER       | 3          | Save/restore helpers                                   | Fixed and overlapping          | No merging                      |
| PDATA        | 4          | Functions from exception data (.pdata)                 | Immutable, can extend during discovery | No merging                  |
| CONFIG       | 5          | User-configured functions                               | Immutable                     | No merging                      |
| IMPORT       | 6          | Imported external functions                             | Immutable                     | No merging                      |

Higher authority functions prevent lower authority functions from overlapping or merging into them (except GAP_FILL functions can be absorbed).

Helper function to map authority to string:

```cpp
const char* AuthorityName(FunctionAuthority auth) {
  switch (auth) {
    case FunctionAuthority::GAP_FILL: return "gap_fill";
    case FunctionAuthority::DISCOVERED: return "discovered";
    case FunctionAuthority::VTABLE: return "vtable";
    case FunctionAuthority::HELPER: return "helper";
    case FunctionAuthority::PDATA: return "pdata";
    case FunctionAuthority::CONFIG: return "config";
    case FunctionAuthority::IMPORT: return "import";
    default: return "unknown";
  }
}
```

---

## Architecture: FunctionGraph & FunctionNode

### Class Overview

```mermaid
classDiagram
    class FunctionGraph {
        -unordered_map~uint32_t,unique_ptr~FunctionNode~~ functions_
        -vector~CodeBuffer~ codeBuffers_
        -MemoryReader memoryReader_
        +addFunction(uint32_t base, uint32_t size, FunctionAuthority authority) FunctionNode*
        +getFunction(uint32_t entryPoint) FunctionNode*
        +getFunctionContaining(uint32_t addr) FunctionNode*
        +tryResolveFunction(uint32_t entry) size_t
        +absorbRegionIntoFunction(uint32_t entry, uint32_t base, uint32_t size)
        +isVacant(uint32_t fromAddr, uint32_t targetAddr) bool
        +sealAll()
    }
    
    class FunctionNode {
        -uint32_t base_
        -uint32_t size_
        -string name_
        -FunctionAuthority authority_
        -FunctionState state_
        -vector~Block~ blocks_
        -vector~Instruction*~ instructions_
        -vector~UnresolvedJump~ unresolvedJumps_
        -optional~ExceptionInfo~ exceptionInfo_
        +discover(vector~Block~ blocks, vector~Instruction*~ instructions, set~uint32_t~ labels)
        +canSeal() bool
        +seal()
        +tryResolveAgainst(FunctionNode* newFunction) bool
        +emitCpp(const EmitContext& ctx) string
    }
    
    class UnresolvedJump {
        +uint32_t site
        +uint32_t target
        +bool isCall
        +bool conditional
    }
    
    FunctionGraph "1" *-- "many" FunctionNode : "owns via functions_"
    FunctionNode "1" *-- "many" UnresolvedJump : "tracks via unresolvedJumps_"
```

### Responsibilities

- `FunctionGraph`:
  - Holds all `FunctionNode` instances representing discovered or registered functions.
  - Provides O(1) lookups by function entry, and range queries to find containing functions.
  - Manages vacancy checking, merging policies, and conflict resolution.
  - Notifies pending functions to attempt resolution when new functions are added.

- `FunctionNode`:
  - Represents metadata for one function: base address, size, authority, state.
  - Holds blocks and instructions discovered within the function.
  - Tracks internal labels, resolved calls, tail calls, jump tables, and unresolved jumps.
  - Runs its own state machine, moving through registered → discovered → sealed.
  - Stores exception handling metadata once sealed.
  - Supports code emission for this function.

**Sources:**  
[include/rex/codegen/function_graph.h:31-180](), [include/rex/codegen/function_node.h:20-180](), [src/codegen/function_graph.cpp:150-254]()

---

## Resolution Process

The **resolution process** converts **unresolved jumps** in functions to known targets:

- Internal branch labels within the same function.
- Calls or tail calls to other functions.
- Calls to imported functions (thunks).

This process is iterative during the merge phase until no unresolved jumps remain or iteration limit is reached.

Resolution procedure:

```mermaid
flowchart TD
    UJ["UnresolvedJump(site, target)"]
    T0{"Is target inside same FunctionNode?"}
    T1{"Does target match another FunctionNode base?"}
    T2{"Is target an Import thunk?"}
    
    UJ --> T0
    T0 -- Yes --> Label["Resolve as internal label"]
    T0 -- No  --> T1
    T1 -- Yes --> FuncCall["Resolve as function call/tail call"]
    T1 -- No  --> T2
    T2 -- Yes --> ImpCall["Resolve as import call"]
    T2 -- No  --> Unresolved["Remain unresolved"]
```

When a jump is resolved:

- The jump is removed from the unresolved list.
- A call or tail call edge is added to the function.
- Functions with pending unresolved jumps are notified to retry resolution.

Tail calls (unconditional branches to other functions) are tracked separately from normal calls.

This reactive design allows functions created/registered later to enable resolution in others.

**Relevant code:**  
- `FunctionNode::tryResolveAgainst` attempts resolution against a new function [src/codegen/function_graph.cpp:190-253]().  
- `FunctionGraph::tryResolveFunction` applies resolution attempts [include/rex/codegen/function_graph.h:140-150]().

---

## Vacancy Checking & Function Region Merging

The system implements **vacancy rules** to determine if a region of code is vacant and can be **absorbed** into an existing function to handle fragmented binaries.

### Vacancy Checking

To decide if a function can merge a new region starting at `targetAddr` (relative to a function at `fromAddr`):

1. **No Null Dword Sentinel:**  
   The dword immediately before `targetAddr` must NOT be `0x00000000`. This prevents merging into zero-padded or empty space [src/codegen/function_graph.cpp:665-678]().
   
2. **No Chunk Claim:**  
   User-defined chunks (from config) claim ranges which block merging [src/codegen/function_graph.cpp:680-690]().
   
3. **Not Inside Immutable Functions:**  
   Target region cannot lie inside functions with authorities `PDATA`, `CONFIG`, or `HELPER`. These functions protect their regions from merges [src/codegen/function_graph.cpp:690-741]().

If all conditions hold, the region is `vacant`.

### Merging Behavior

- Only `GAP_FILL` functions (lowest authority) are eligible to be absorbed into higher-authority functions.
- Merge extends the base function's size and includes all blocks of the absorbed function.
- Absorbed functions are removed from the graph to avoid duplicates.
- After merging, code emission sees a unified function region.

This mechanism ensures fragmented or gap-filled code discovered later does not produce redundant overlapping function entries.

---

## Exception Handling Data

The function graph also integrates exception handling metadata which is attached to `FunctionNode` instances once sealed. This supports emitting robust, correctly unwinding-friendly code.

### Exception Types

1. **SEH (Structured Exception Handling):**  
   - Represented by `SehExceptionInfo` and `SehScope` ranges.
   - Includes handler thunk addresses, scope tables parsed from `.rdata`.
   - Tracks try, filter, and handler regions associated with scopes [include/rex/codegen/function_types.h:98-140]().

2. **C++ Exception Handling:**  
   - Recognized via magic constant `0x19930522` in the function info.
   - Contains unwind state machines, try/catch blocks, and address-to-state mappings.
   - Uses `CxxExceptionInfo` variant [include/rex/codegen/function_types.h:141-176]().

These exception infos are stored in an optional variant inside `FunctionNode` and influence codegen.

---

## Integration with BinaryView & DecodedBinary Pipeline

The function graph participates in the overall static recompilation pipeline, interacting with:

- **BinaryView:** Provides raw binary data view and address translation.
- **DecodedBinary:** Provides decoded PPC instructions and code regions.
- **FunctionGraph:** Manages functions extracted from decoded data and dependencies.
- **CodegenWriter:** Consumes sealed functions to emit C++ code.

Relationship diagram bridging natural language to code entities:

```mermaid
flowchart LR
    XEX["Xbox 360 XEX Module"] --> BV["BinaryView::fromModule()"]
    BV --> DB["DecodedBinary (decoded PPC instructions)"]
    DB --> FG["FunctionGraph (manages FunctionNodes)"]
    FG --> FN["FunctionNode (individual functions)"]
    FN --> CW["CodegenWriter::write() (emits code)"]
    CW --> CPP["Generated C++ (inja templates)"]
```

- `BinaryView` enables translation from guest addresses to host pointers and section data [src/codegen/function_graph.cpp:43-46]().
- `DecodedBinary` holds decoded instructions and code regions used for block discovery [src/codegen/function_scanner.cpp:52-55](), [src/codegen/phase_discover.cpp:12-111]().
- `FunctionGraph` manages the full function set, executes resolution and merging logic [src/codegen/function_graph.cpp:580-746]().
- `FunctionNode` objects represent each function's data, including code, blocks, labels, and calls.
- `CodegenWriter` consumes sealed `FunctionNode`s to produce output [src/codegen/builders/context.cpp:150-210]().

---

# Summary

The **Function Graph & Resolution** component provides the backbone for organizing, discovering, and resolving function code in the ReXGlue static recompilation pipeline. Its design:

- Maintains precise function boundaries using authority levels.
- Iteratively discovers and expands functions with blocks and instructions.
- Resolves call graphs via reactive unresolved jump processing.
- Supports merging fragmented code via vacancy checks.
- Stores and exposes exception metadata for robust codegen.
- Interfaces tightly with binary decoding and code emission systems.

This well-structured reactive model enables an accurate, consistent, and extensible function representation essential for high-fidelity recompilation.

---

# Key References

| Topic                      | File & Line References                           |
|----------------------------|-------------------------------------------------|
| FunctionNode & State Machine| include/rex/codegen/function_node.h:24-180, src/codegen/function_graph.cpp:65-240 |
| FunctionGraph              | include/rex/codegen/function_graph.h:30-159, src/codegen/function_graph.cpp:580-746 |
| Resolution Algorithm        | src/codegen/function_graph.cpp:190-253          |
| Vacancy Checking & Merging  | src/codegen/function_graph.cpp:660-746           |
| Exception Handling Support  | include/rex/codegen/function_types.h:98-176, src/codegen/phase_register.cpp:40-220 |
| Function Discovery & Scan   | src/codegen/phase_discover.cpp                   |
| Function Merge & Seal Phase | src/codegen/phase_merge.cpp                       |
| GapFill Phase              | src/codegen/phase_gapfill.cpp                     |
| Validation Phase            | src/codegen/phase_validate.cpp                    |

---

# Appendix: FunctionAuthority Enum & Name Mapping

```cpp
enum class FunctionAuthority : uint8_t {
  GAP_FILL = 0,
  DISCOVERED = 1,
  VTABLE = 2,
  HELPER = 3,
  PDATA = 4,
  CONFIG = 5,
  IMPORT = 6,
};
```

Name mapping helper:

```cpp
const char* AuthorityName(FunctionAuthority auth) {
  switch (auth) {
    case FunctionAuthority::GAP_FILL: return "gap_fill";
    case FunctionAuthority::DISCOVERED: return "discovered";
    case FunctionAuthority::VTABLE: return "vtable";
    case FunctionAuthority::HELPER: return "helper";
    case FunctionAuthority::PDATA: return "pdata";
    case FunctionAuthority::CONFIG: return "config";
    case FunctionAuthority::IMPORT: return "import";
    default: return "unknown";
  }
}
```

---

# Diagrams Bridging Natural & Code Entity Space

### 1. Function Resolution & Graph Relationships

```mermaid
flowchart TD
    A["UnresolvedJump (site, target)"]
    B["FunctionNode (blocks, labels, calls)"]
    C["FunctionGraph (manages Functions)"]
    D["Import Functions (IMPORT authority)"]
    E["Resolved call or tail call instruction"]
    
    A -->|Checks target| B
    B -->|Add call/tail call edges| E
    B -->|Notify graph for new Function| C
    C -->|Add new function node| B
    C -->|Lookup import functions| D
    A -->|If import target| D
    D -->|Creates import FunctionNode| C
```

### 2. Pipeline from Binary to Code Emission

```mermaid
flowchart LR
    XEX["Xbox 360 Binary (XEX)"]
    BV["BinaryView (Section Info, Address I/O)"]
    DB["DecodedBinary (Decoded PPC Instructions)"]
    FG["FunctionGraph (FunctionNodes with blocks, calls)"]
    CW["CodegenWriter (Emits C++ from sealed functions)"]
    OUT["Portable C++ code output"]
    
    XEX --> BV
    BV --> DB
    DB --> FG
    FG --> CW
    CW --> OUT
```

---

This ends section 2.2: **Function Graph & Resolution**.

---

# Page: Instruction Dispatch System

# Instruction Dispatch System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/platform/exceptions.h](include/rex/platform/exceptions.h)
- [include/rex/platform/fpscr.h](include/rex/platform/fpscr.h)
- [include/rex/platform/seh.h](include/rex/platform/seh.h)
- [include/rex/ppc.h](include/rex/ppc.h)
- [include/rex/ppc/context.h](include/rex/ppc/context.h)
- [include/rex/ppc/function.h](include/rex/ppc/function.h)
- [include/rex/ppc/intrinsics.h](include/rex/ppc/intrinsics.h)
- [src/codegen/builders.h](src/codegen/builders.h)
- [src/codegen/builders/arithmetic.cpp](src/codegen/builders/arithmetic.cpp)
- [src/codegen/builders/comparison.cpp](src/codegen/builders/comparison.cpp)
- [src/codegen/builders/control_flow.cpp](src/codegen/builders/control_flow.cpp)
- [src/codegen/builders/floating_point.cpp](src/codegen/builders/floating_point.cpp)
- [src/codegen/builders/helpers.h](src/codegen/builders/helpers.h)
- [src/codegen/builders/logical.cpp](src/codegen/builders/logical.cpp)
- [src/codegen/builders/memory.cpp](src/codegen/builders/memory.cpp)
- [src/codegen/builders/system.cpp](src/codegen/builders/system.cpp)
- [src/codegen/builders/vector.cpp](src/codegen/builders/vector.cpp)
- [src/codegen/instruction_dispatch.cpp](src/codegen/instruction_dispatch.cpp)
- [src/core/seh_posix.cpp](src/core/seh_posix.cpp)
- [src/core/seh_win.cpp](src/core/seh_win.cpp)
- [src/system/ppc_types.cpp](src/system/ppc_types.cpp)

</details>





## Overview

The **Instruction Dispatch System** is the core translation mechanism responsible for mapping over 600 PowerPC instructions to their corresponding builder functions that generate portable C++ code. This system is a crucial bridge linking binary-level instruction decoding analysis with the high-level C++ code generation that forms the core of the static recompilation process.

At its core, the system uses a static dispatch table that maps each unique PowerPC instruction ID (defined as `PPC_INST_*` constants, imported from the PowerPC disassembler headers) to a corresponding builder function. These builder functions implement the detailed logic required to translate PowerPC instructions to their appropriate C++ representations by emitting code snippets via a shared `BuilderContext`.

This page covers the architecture, data flow, key interfaces, dispatch implementation, and error handling surrounding this logic.

**Sources:** [src/codegen/instruction_dispatch.cpp:1-659](), [src/codegen/builders.h:18-25]()

---

## Architecture

### Dispatch Table Structure

The instruction dispatch system centers on a large static, unordered map from integer instruction IDs (`int`) to builder function pointers (`Builder`).

```cpp
using Builder = bool (*)(BuilderContext&);
```

The dispatch table is defined once in `instruction_dispatch.cpp` and covers all major PowerPC instruction categories, including arithmetic, logical, control flow, floating point, memory, vector (VMX128), and system instructions. The table is lazy-initialized inside the function `GetDispatchTable()`, ensuring a single instantiation per process lifetime.

```cpp
static const std::unordered_map<int, Builder>& GetDispatchTable() {
  static const std::unordered_map<int, Builder> table = {
      {PPC_INST_ADD, build_add},
      {PPC_INST_B, build_b},
      {PPC_INST_VADDFP, build_vaddfp},
      // ... many more entries mapping PPC_INST_* constants to build_* functions
  };
  return table;
}
```

Each map entry associates a constant such as `PPC_INST_ADD` with a builder function of signature `bool build_add(BuilderContext&)`.

**Instruction Dispatch Mapping Diagram**

```mermaid
graph TB
    subgraph "StaticDispatch_[instruction_dispatch.cpp]"
        GetDispatchTable["GetDispatchTable()"]
        DispatchMap["static unordered_map<int, Builder>"]
        GetDispatchTable -->|returns ref| DispatchMap
    end
    
    subgraph "BuilderFunctions"
      BuilderType["using Builder = bool (*)(BuilderContext&)"]
      BuilderSig["bool build_<instr>(BuilderContext& ctx)"]
      BuilderType -.-> BuilderSig
    end
    
    DispatchMap -->|maps| BuilderSig
    DispatchMap ---|example entry| ADD["PPC_INST_ADD → build_add"]
    DispatchMap ---|example entry| B["PPC_INST_B → build_b"]
    DispatchMap ---|example entry| VADDFP["PPC_INST_VADDFP → build_vaddfp"]
```

**Sources:** [src/codegen/instruction_dispatch.cpp:26-633](), [src/codegen/builders.h:18-25]()

---

### Builder Function Signature

All instruction builder functions conform to a unified signature:

```cpp
bool build_instruction(BuilderContext& ctx);
```

- **Input:** A reference to `BuilderContext` which encapsulates all relevant information needed to generate output code:
  - The current instruction (`ppc_insn`).
  - The current function being compiled (`FunctionNode`).
  - The raw output string under construction.
  - Register and local variable tracking.
  - Configuration flags and precomputed analysis results such as jump tables and call targets.
  - Current CSR (Control/Status Register) flush mode state (e.g., FPU vs VMX).
  
- **Return value:** Returns `true` if the instruction was successfully handled, or `false` if the instruction is unknown or unimplemented.

This design enables the dispatch system to run arbitrary logic specific to each instruction, leveraging the rich compiler context.

**Sources:** [src/codegen/builders.h:18-30]()

---

## Instruction Categories and Builder Modules

The PowerPC instruction set is divided into several categories, each handled by specialized `builders/*` source files implementing the relevant builders:

| Instruction Category | Builder Source File               | Example Functions                               |
|----------------------|----------------------------------|------------------------------------------------|
| Arithmetic           | `builders/arithmetic.cpp`        | `build_add`, `build_subf`, `build_mulld`, `build_divd` |
| Logical              | `builders/logical.cpp`            | `build_and`, `build_or`, `build_xor`, `build_cntlzw`    |
| Control Flow         | `builders/control_flow.cpp`       | `build_b`, `build_bl`, `build_blr`, `build_bctr`        |
| Comparison           | `builders/comparison.cpp`         | `build_cmpd`, `build_cmpdi`, `build_cmplw`              |
| Memory               | `builders/memory.cpp`             | `build_lbz`, `build_lwz`, `build_ld`, `build_stwu`       |
| Vector (VMX128)      | `builders/vector.cpp`             | `build_vaddfp`, `build_vmaddfp`, `build_vexptefp`        |
| System               | `builders/system.cpp`             | `build_nop`, `build_sync`, `build_dcbz`, `build_mr`       |
| Floating Point       | `builders/floating_point.cpp`    | `build_fadd`, `build_fmul`, `build_fcmpu`               |

Each of these modules exports the builder functions named like `build_<instruction mnemonic>` matching the IDs in the dispatch table.

This modular division keeps the codebase maintainable and logically grouped by instruction functionality.

**Sources:** [src/codegen/builders.h:18-224](), [src/codegen/instruction_dispatch.cpp:30-402]()

---

## DispatchInstruction Function

The main dispatch function defined in `builders.h` and implemented in `instruction_dispatch.cpp` is:

```cpp
bool DispatchInstruction(int id, BuilderContext& ctx);
```

### Function Behavior

- **Input:**
  - `id`: The integer instruction ID (`PPC_INST_*` constant) for the decoded PowerPC instruction.
  - `ctx`: The `BuilderContext` providing the instruction details and output buffer.

- **Process:**
  1. Performs a special-case fixup for certain vector unpack instructions:
     - If the instruction is `VUPKHSB128` with `operands[2] == 0x60`, remap to `VUPKHSH128`.
     - If the instruction is `VUPKLSB128` with `operands[2] == 0x60`, remap to `VUPKLSH128`.
  
  2. Looks up the builder function pointer in the static dispatch table using `id`.
  
  3. If found, calls the builder function with `ctx`, returning its boolean result.
  
  4. If not found (instruction unimplemented), logs a warning and emits the macro `PPC_UNIMPLEMENTED(...)` in the generated C++ code, then returns true to allow generation to continue (but notes the unsupported instruction).

### Dispatch Flow Diagram

```mermaid
flowchart TD
    DISP["DispatchInstruction(id, ctx)"]
    FIXUP_CHECK{"id == VUPKHSB128 or VUPKLSB128\nwith operands[2] == 0x60?"}
    FIXUP_VUPKH["id = PPC_INST_VUPKHSH128"]
    FIXUP_VUPKL["id = PPC_INST_VUPKLSH128"]
    DISPATCH_TABLE["auto it = GetDispatchTable().find(id)"]
    FOUND_CHECK{"it != end?"}
    CALL_BUILDER["return it->second(ctx)"]
    LOG_WARN["REXCODEGEN_WARN(\"Unimplemented instruction: id {} at 0x{:08X}\", id, ctx.base)"]
    EMIT_TRAP["ctx.println(\"PPC_UNIMPLEMENTED(...)\" )"]
    RETURN_TRUE["return true"]

    DISP --> FIXUP_CHECK
    FIXUP_CHECK -->|Yes and VUPKHSB128| FIXUP_VUPKH
    FIXUP_CHECK -->|Yes and VUPKLSB128| FIXUP_VUPKL
    FIXUP_CHECK -->|No| DISPATCH_TABLE
    FIXUP_VUPKH --> DISPATCH_TABLE
    FIXUP_VUPKL --> DISPATCH_TABLE
    DISPATCH_TABLE --> FOUND_CHECK
    FOUND_CHECK -->|Yes| CALL_BUILDER
    FOUND_CHECK -->|No| LOG_WARN
    LOG_WARN --> EMIT_TRAP
    EMIT_TRAP --> RETURN_TRUE
```

This function centralizes the dispatch for all PowerPC instructions using fast hashtable lookup and special-casing where needed.

**Sources:** [src/codegen/instruction_dispatch.cpp:635-657]()

---

## Unimplemented Instruction Handling

When `DispatchInstruction` fails to find an entry for an instruction:

- It logs a warning via the `REXCODEGEN_WARN` macro with the instruction ID and the guest address.
- Emits a `PPC_UNIMPLEMENTED` macro call in the generated C++ output. This acts as a compilation-time marker for missing support.
- Returns `true` to allow the recompiler to continue processing subsequent instructions in the current function without aborting.

This design ensures that unsupported instructions don't cause immediate failure during recompilation but are flagged for developer attention.

**Sources:** [src/codegen/instruction_dispatch.cpp:651-657]()

---

## BuilderContext and Helper Integration

### BuilderContext Role

The `BuilderContext` struct provides the environment for the current instruction builder to generate code. It includes:

- Output string reference (`std::string& out`) for writing C++ code.
- Instruction metadata: decoded PPC instruction, instruction base address.
- Reference to the current function graph node.
- Configuration, function graph, and symbol resolution context.
- Local variable tracking for efficient code generation (e.g., which registers are locals).
- CSR state indicating flush mode used for floating-point or vector instructions.
- Optional active jump table for dispatching branch-on-ctr instructions.

### Register Accessors

Builder functions use `BuilderContext` methods to get expressions for registers:

- `ctx.r(idx)` - General purpose register access expression.
- `ctx.f(idx)` - Floating point register access.
- `ctx.v(idx)` - Vector register access.
- `ctx.cr(idx)` - Condition register field.

These return either local variable names or context-qualified names depending on config.

### Output Helpers

- `ctx.println(fmt, args...)` - Emit a formatted output line with newline.
- `ctx.print(fmt, args...)` - Emit formatted output without newline.

### Record Form Instructions

Many PPC instructions have "record form" variants, indicated by a '.' suffix, and update condition register field CR0 based on their computation results.

The helper function `emitRecordFormCompare(ctx)` emits condition code updates automatically for these instructions.

```cpp
inline void emitRecordFormCompare(BuilderContext& ctx) {
  if (isRecordForm(ctx.insn)) {
    ctx.println("\t{}.compare<int32_t>({}.s32, 0, {});", ctx.cr(0), ctx.r(ctx.insn.operands[0]), ctx.xer());
  }
}
```

### Memory Operation Helpers

Memory instruction builders use helper functions such as:

- `emitLoadWithUpdate(ctx, "REX_LOAD_U8")` for D-form loads with address update.
- `emitLoadXFormWithUpdate(ctx, "REX_LOAD_U8")` for X-form loads.
- `emitSignExtendLoadDForm` / `emitSignExtendLoadXForm` for sign-extended loads.
- `mmio_check_d_form()` and `mmio_check_x_form()` to detect MMIO accesses by peeking ahead for next instruction (`eieio`) or register MMIO base flags.

These helpers encapsulate common PowerPC memory addressing modes and update semantics.

**Sources:**  
- [src/codegen/builders/helpers.h:55-190](),  
- [src/codegen/builders/memory.cpp:12-201](),  
- [src/codegen/builders/context.cpp:30-150]()

---

## Vector Instruction Dispatch

Vector (VMX128) instructions comprise a large portion of the dispatch table. They are implemented via builders that emit calls to `simde` (SIMD Everywhere) intrinsics for portable SIMD operations matching the PowerPC vector semantics.

Typical vector builder steps:

- Set the floating-point environment flush mode to VMX (denormals flushed).
- Emit intrinsics for vector load/store or arithmetic (e.g., `simde_mm_add_ps`).
- Use `ctx.emit_vec_fp_binary("add")` helper functions to abstract common patterns.

Example snippet for vector floating point addition builder:

```cpp
bool build_vaddfp(BuilderContext& ctx) {
  ctx.emit_set_flush_mode(true);  // VMX flush-to-zero enabled
  ctx.emit_vec_fp_binary("add");  // Uses simde_mm_add_ps via helper
  return true;
}
```

This approach supports a clean translation of even complex SIMD instructions while maintaining portability and easy maintainability.

**Vector Instruction Mapping Diagram**

```mermaid
graph TB
  VectorDispatch["PPC_INST_VADDFP → build_vaddfp()"]
  BuilderContext["BuilderContext"]
  EmitFlushMode["ctx.emit_set_flush_mode(true)"]
  EmitIntrinsic["ctx.emit_vec_fp_binary('add')"]
  SimdeIntrinsic["simde_mm_add_ps(...)"]

  VectorDispatch --> BuilderContext
  BuilderContext --> EmitFlushMode
  BuilderContext --> EmitIntrinsic
  EmitIntrinsic --> SimdeIntrinsic
```

**Sources:** [src/codegen/builders/vector.cpp:75-115](), [src/codegen/instruction_dispatch.cpp:320-340]()

---

# Summary

The Instruction Dispatch System in the ReXGlue SDK provides a highly structured, efficient, and extensible mechanism to translate PowerPC instructions into nearly 1:1 mapped C++ builder functions. It uses:

- A **static dispatch table** mapping instruction IDs to builders.
- Consistent builder function signatures leveraging an enriched **BuilderContext** for code emission.
- Modular builder implementations by instruction categories.
- Special-case fixups and detailed handler logic for system and SIMD instructions.
- Logging and safe fallback for unimplemented instructions to maintain recompilation continuity.

This foundational subsystem enables the SDK's static recompiler to cover a comprehensive PowerPC instruction set with maintainable code, enabling accurate and performant Xbox 360 binary translation.

---

# References

- `DispatchInstruction` function: [src/codegen/instruction_dispatch.cpp:635-657]()
- Static dispatch table: [src/codegen/instruction_dispatch.cpp:29-633]()
- Instruction ID constants: `ppc-inst.h` included in `instruction_dispatch.cpp`
- Builder function declarations: [src/codegen/builders.h:18-224]()
- BuilderContext interface: [src/codegen/builders/builder_context.h:73-157](), [src/codegen/builders/context.cpp:30-150]()
- Memory helpers: [src/codegen/builders/helpers.h:55-190]()
- Vector instruction builders: [src/codegen/builders/vector.cpp:75-115]()
- Control Flow builders with jump table integration: [src/codegen/builders/control_flow.cpp:27-183]()

**Sources:** [src/codegen/instruction_dispatch.cpp:1-659](), [src/codegen/builders.h:18-224](), [src/codegen/builders/context.cpp:30-150](), [src/codegen/builders/helpers.h:55-190](), [src/codegen/builders/vector.cpp:75-115](), [src/codegen/builders/control_flow.cpp:27-183]()

---

# Page: Instruction Builders

# Instruction Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/codegen/function_graph.h](include/rex/codegen/function_graph.h)
- [include/rex/codegen/function_node.h](include/rex/codegen/function_node.h)
- [src/codegen/builders.h](src/codegen/builders.h)
- [src/codegen/builders/arithmetic.cpp](src/codegen/builders/arithmetic.cpp)
- [src/codegen/builders/builder_context.h](src/codegen/builders/builder_context.h)
- [src/codegen/builders/comparison.cpp](src/codegen/builders/comparison.cpp)
- [src/codegen/builders/context.cpp](src/codegen/builders/context.cpp)
- [src/codegen/builders/control_flow.cpp](src/codegen/builders/control_flow.cpp)
- [src/codegen/builders/floating_point.cpp](src/codegen/builders/floating_point.cpp)
- [src/codegen/builders/helpers.h](src/codegen/builders/helpers.h)
- [src/codegen/builders/logical.cpp](src/codegen/builders/logical.cpp)
- [src/codegen/builders/memory.cpp](src/codegen/builders/memory.cpp)
- [src/codegen/builders/system.cpp](src/codegen/builders/system.cpp)
- [src/codegen/builders/vector.cpp](src/codegen/builders/vector.cpp)
- [src/codegen/function_graph.cpp](src/codegen/function_graph.cpp)
- [src/codegen/instruction_dispatch.cpp](src/codegen/instruction_dispatch.cpp)
- [src/codegen/phase_merge.cpp](src/codegen/phase_merge.cpp)
- [src/codegen/phase_register.cpp](src/codegen/phase_register.cpp)
- [src/codegen/phase_validate.cpp](src/codegen/phase_validate.cpp)

</details>





## Purpose and Scope

Instruction builders are functions that translate individual PowerPC (PPC) instructions into portable C++ code as part of the static recompilation pipeline. Each builder handles emitting C++ code to perform the equivalent operation of a specific PPC instruction, including accessing operands, updating register state, managing special semantics like memory ordering or floating-point control, and supporting host SIMD instruction mappings.

This page presents an architectural overview of the builder system: the dispatch mechanism, usage of `BuilderContext`, core helper functions, and the seven major builder categories. It serves as a parent page linking to detailed child pages covering each of these builder categories.

- For in-depth technical details, see:
  - [Memory & Load/Store Builders](#2.4.1)
  - [Control Flow & Branch Builders](#2.4.2)
  - [Arithmetic & Logical Builders](#2.4.3)
  - [Floating Point & Vector Builders](#2.4.4)

---

## Architecture Overview

The instruction builder subsystem comprises over 600 specific builder functions, each tasked with converting a PPC opcode into equivalent C++ source code using a shared `BuilderContext`. Builders follow a uniform signature of `bool build_xxx(BuilderContext&)` returning `true` when successful, or `false` if the instruction isn't recognized.

### Instruction Dispatch Mechanism

Instruction translation starts by dispatching the decoded PPC instruction's unique ID (`PPC_INST_*` constant) to its corresponding builder function via a static dispatch table.

```mermaid
graph TB
    Insn["PowerPC Instruction<br/>(32-bit opcode)"]
    Dispatch["DispatchInstruction()<br/>src/codegen/builders.h"]
    Table["GetDispatchTable()<br/>src/codegen/instruction_dispatch.cpp"]
    Builder["Builder Function<br/>bool build_xxx(BuilderContext&)"]
    Context["BuilderContext<br/>ctx.insn, ctx.base<br/>Register accessors<br/>Code emission"]

    Insn --> Dispatch
    Dispatch --> Table
    Table -->|"PPC_INST_ADD"| build_add["build_add"]
    Table -->|"PPC_INST_LWZ"| build_lwz["build_lwz"]
    Table -->|"PPC_INST_VADDFP"| build_vaddfp["build_vaddfp"]

    build_add --> Context
    build_lwz --> Context
    build_vaddfp --> Context
```

The key dispatch table is defined in `src/codegen/instruction_dispatch.cpp`, associating numeric PPC instruction IDs with builder functions such as `build_add`, `build_lwz`, and `build_vaddfp` [src/codegen/instruction_dispatch.cpp:26-198]().

The general entry point function `DispatchInstruction(int id, BuilderContext& ctx)` resides in `builders.h` and routes the instruction to the correct builder based on `id` [src/codegen/builders.h:20-25]().

---

## BuilderContext

`BuilderContext` is the central data structure passed to every builder, encapsulating:

- The decoded PPC instruction (`ppc_insn`) and its operands
- The base guest instruction address (`base`)
- The function currently being recompiled (`FunctionNode`)
- The output code buffer (`std::string& out`)
- Configuration settings (`RecompilerConfig`) affecting register access and codegen style
- Local variable tracking for optimization (`RecompilerLocalVariables`)
- State relating to floating-point control (CSR flush mode)
- Access to the function call graph and symbol resolver

### Register Access Helpers

To emit readable, efficient C++ code, builders invoke accessor methods on `BuilderContext` to reference registers. These accessors automatically decide between emitting local variable names (e.g., `r3`, `f1`, `v0`) and explicit context member references (e.g., `ctx.r3`, `ctx.f1`, `ctx.v0`), depending on optimization flags in the configuration.

```mermaid
graph LR
    Builder["Builder Function"]
    r_acc["BuilderContext::r(index)"]
    f_acc["BuilderContext::f(index)"]
    v_acc["BuilderContext::v(index)"]
    cr_acc["BuilderContext::cr(index)"]
    ctr_acc["BuilderContext::ctr()"]
    xer_acc["BuilderContext::xer()"]
    Config["RecompilerConfig"]
    
    Builder --> r_acc
    Builder --> f_acc
    Builder --> v_acc
    Builder --> cr_acc
    Builder --> ctr_acc
    Builder --> xer_acc
    
    r_acc -.->|"Check config"| Config
    r_acc -->|"Local"| L_GPR["'r3'"]
    r_acc -->|"Ctx"| C_GPR["'ctx.r3'"]
    
    f_acc -->|"Local"| L_FPR["'f1'"]
    f_acc -->|"Ctx"| C_FPR["'ctx.f1'"]
    
    v_acc -->|"Local"| L_VR["'v0'"]
    v_acc -->|"Ctx"| C_VR["'ctx.v0'"]
    
    cr_acc -->|"Local"| L_CR["'cr0'"]
    cr_acc -->|"Ctx"| C_CR["'ctx.cr0'"]
    
    ctr_acc -->|"Local"| L_CTR["'ctr'"]
    ctr_acc -->|"Ctx"| C_CTR["'ctx.ctr'"]
    
    xer_acc -->|"Local"| L_XER["'xer'"]
    xer_acc -->|"Ctx"| C_XER["'ctx.xer'"]
```

- `r(size_t index)` returns GPR access (`"rN"` or `"ctx.rN"`).
- `f(size_t index)` returns floating-point register access.
- `v(size_t index)` returns vector register access.
- `cr(size_t index)` returns condition register field access.
- Special registers such as `ctr()`, `xer()`, and `reserved()` also provide local or context-based references.

This system allows the code generator to use local variables when beneficial to improve performance while falling back on context members where necessary [src/codegen/builders/context.cpp:45-127]().

### Code Emission Utilities

Builders emit C++ source code lines directly using formatted printing methods on `BuilderContext`:

- `println(fmt, ...)`: Print formatted text with indentation and newline.
- `print(fmt, ...)`: Print formatted text without newline.
- Temporary variable helpers: `temp()`, `v_temp()`, `ea()` (for "effective address"), and `env()` (for setjmp environment).

These helpers use `fmt` style formatting for convenience and clarity [src/codegen/builders/builder_context.h:170-185](), [src/codegen/builders/context.cpp:124-127]().

---

## Builder Categories

Builder functions are logically grouped into seven major categories for maintainability. Each category lives mostly within its own implementation file(s) and has dedicated child wiki pages for detailed coverage.

| Category                  | Implementation File(s)                 | Description                                                      |
|---------------------------|--------------------------------------|------------------------------------------------------------------|
| **Memory & Load/Store**    | `memory.cpp`                         | Memory operations including loads, stores, atomic loads/reserves, byte-swapping, and MMIO detection [src/codegen/builders/memory.cpp:21-221](). |
| **Control Flow & Branch**  | `control_flow.cpp`                   | Branch, call, return instructions, jump tables, and label emission [src/codegen/builders/control_flow.cpp:27-208](). |
| **Arithmetic & Logical**   | `arithmetic.cpp`, `logical.cpp`     | Integer arithmetic, bitwise logical operations, rotates/shifts, and carry/compare flags [src/codegen/builders/arithmetic.cpp:20-178](), [src/codegen/builders/logical.cpp:20-203](). |
| **Floating Point**         | `floating_point.cpp`                  | Scalar floating-point arithmetic, conversions, comparisons, and CSR flush mode [src/codegen/builders/floating_point.cpp:21-195](). |
| **Vector**                 | `vector.cpp`                         | PowerPC VMX128 vector SIMD instructions implemented using `simde` intrinsics [src/codegen/builders/vector.cpp:75-189](). |
| **System**                 | `system.cpp`                         | PPC traps, cache hints, no-ops, special registers, and system-related instructions [src/codegen/builders/system.cpp:21-207](). |
| **Comparison**             | `comparison.cpp`                     | Comparison instructions (cmp*, cmpl*) (not shown in full). |

---

## Common Builder Patterns and Helpers

Several patterns recur in instruction builders, supported by shared helper functions to reduce boilerplate and ensure correctness.

### Record-Form Instructions and CR0 Updates

Instructions with a `.` suffix (e.g., `add.`, `and.`) implicitly update Condition Register field 0 (CR0) based on the result:

- CR0[LT] = result < 0
- CR0[GT] = result > 0
- CR0[EQ] = result == 0
- CR0[SO] = XER[SO] flag

The helper `emitRecordFormCompare(BuilderContext&)` detects if the instruction is record-form (checks for '.' in opcode name) and emits the appropriate CR0 comparison code [src/codegen/builders/helpers.h:63-84]().

### MMIO Detection

Memory access instructions differentiate between normal and Memory-Mapped I/O (MMIO) ranges. MMIO detection is based on:

- Tracking GPR registers loaded with MMIO base addresses (typically with upper bits >= 0x7F00 or 0xC800 from `lis` and `oris` instructions).
- Checking if the following instruction is an `eieio` memory barrier (encoded as `0xAC06007C`), which indicates MMIO access.

Builders invoke `BuilderContext::mmio_check_d_form()` or `mmio_check_x_form()` to detect MMIO and switch load/store macros accordingly (e.g., `REX_MM_LOAD_U16` instead of `REX_LOAD_U16`) [src/codegen/builders/builder_context.h:40-150](), [src/codegen/builders/context.cpp:140-150]().

### Trap Instruction Handling

PPC trap instructions (`tw`, `twi`, `td`, `tdi`) embed a 5-bit TO (Trap Options) bitmask in bits 21-25 of the instruction word. Builders extract this mask directly from the raw instruction word and invoke runtime trap helper functions with appropriate condition checks [src/codegen/builders/system.cpp:84-126]().

### SIMD and Vector Representation

Because PowerPC is big-endian and x86/ARM hosts are little-endian, vector instructions require careful element order management. Builders in `vector.cpp` use the `simde` library's portable SIMD intrinsics (e.g., `simde_mm_load_ps`, `simde_mm_mul_ps`) to implement VMX128 operations.

For example, negations are efficiently expressed with bitwise XOR using floating point sign bit constants (`0x80000000`) [src/codegen/builders/vector.cpp:103-114]().

---

## Architecture Diagram: From Natural Language to Code Entity

This diagram illustrates how high-level instruction concepts relate to specific code entities in the builder system:

```mermaid
graph TD
    NL_LoadStore["Memory Load/Store Instructions (e.g., lbz, stw)"]
    NL_Branch["Control Flow Instructions (branch, call, return)"]
    NL_ArithmeticLogical["Integer Arithmetic & Logical Instructions (add, and, xor)"]
    NL_FloatingVector["Floating Point & Vector Instructions (fadd, vmulfp)"]
    NL_System["System Instructions (nop, trap, sync)"]
    NL_Comparison["Comparison Instructions (cmp, cmpl)"]

    BuilderContext["BuilderContext"]
    DispatchInstr["DispatchInstruction(int id, BuilderContext& ctx)"]
    DispatchTable["Instruction Dispatch Table (PPC_INST_* -> build_xxx)"]

    MemoryBuilder["Memory Builders (build_lbz, build_stw, ...)\nsrc/codegen/builders/memory.cpp"]
    ControlBuilder["Control Flow Builders (build_b, build_bl, build_bctr, ...)\nsrc/codegen/builders/control_flow.cpp"]
    ArithmeticBuilder["Arithmetic Builders (build_add, build_mul, ...)\nsrc/codegen/builders/arithmetic.cpp\nLogical Builders (build_and, build_or, ...)\nsrc/codegen/builders/logical.cpp"]
    FloatingVectorBuilder["Floating Point Builders (build_fadd, build_fcmp, ...)\nsrc/codegen/builders/floating_point.cpp\nVector Builders (build_vaddfp, build_vmulfp128, ...)\nsrc/codegen/builders/vector.cpp"]
    SystemBuilder["System Builders (build_nop, build_trap, build_sync, ...)\nsrc/codegen/builders/system.cpp"]
    ComparisonBuilder["Comparison Builders (build_cmpd, build_cmplw, ...)\nsrc/codegen/builders/comparison.cpp"]

    NL_LoadStore -->|dispatched by ID| DispatchInstr
    NL_Branch --> DispatchInstr
    NL_ArithmeticLogical --> DispatchInstr
    NL_FloatingVector --> DispatchInstr
    NL_System --> DispatchInstr
    NL_Comparison --> DispatchInstr

    DispatchInstr --> DispatchTable
    DispatchTable --> MemoryBuilder
    DispatchTable --> ControlBuilder
    DispatchTable --> ArithmeticBuilder
    DispatchTable --> FloatingVectorBuilder
    DispatchTable --> SystemBuilder
    DispatchTable --> ComparisonBuilder

    MemoryBuilder --> BuilderContext
    ControlBuilder --> BuilderContext
    ArithmeticBuilder --> BuilderContext
    FloatingVectorBuilder --> BuilderContext
    SystemBuilder --> BuilderContext
    ComparisonBuilder --> BuilderContext
```

---

## Bridging the Natural Language Space to Code Entities: Register Access Example

The following diagram connects human concepts of PPC registers to the specific accessor methods in `BuilderContext` and how these methods choose between local variables and context members:

```mermaid
graph LR
    NL_CPU_Registers["CPU Registers\nGPRs, FPRs, VRs, CRs, CTR, XER"]
    Builder_Function["Builder Function\n(e.g. build_add)"]
    BuilderContext["BuilderContext Accessors"]
    RecompilerConfig["RecompilerConfig flags:\n- nonVolatileRegistersAsLocalVariables\n- crRegistersAsLocalVariables\n- ctrAsLocalVariable\n- xerAsLocalVariable"]
    
    NL_CPU_Registers --> Builder_Function
    Builder_Function --> BuilderContext
    BuilderContext -->|"r(index)"| GPR_Local["Local var 'rN'"]
    BuilderContext -->|""| GPR_Ctx["Context member 'ctx.rN'"]
    
    BuilderContext -->|"f(index)"| FPR_Local["Local var 'fN'"]
    BuilderContext -->|"v(index)"| VR_Local["Local var 'vN'"]
    BuilderContext -->|"cr(index)"| CR_Local["Local var 'crN' or 'ctx.crN'"]
    BuilderContext -->|"ctr()"| CTR_Local["'ctr' or 'ctx.ctr'"]
    BuilderContext -->|"xer()"| XER_Local["'xer' or 'ctx.xer'"]
    
    BuilderContext -.-> RecompilerConfig
```

Based on the compiler settings in `RecompilerConfig`, accessors choose the optimal C++ register representation to balance readability and runtime efficiency [src/codegen/builders/context.cpp:45-127]().

---

## Sub-Topic Details and Child Pages

This parent page introduces the builder architecture and categories. For thorough exploration of each domain, consult the dedicated child pages:

- **[Memory & Load/Store Builders](#2.4.1)**  
  Focuses on load/store instructions, including D-form and X-form addressing modes, atomics like `lwarx`/`stwcx`, byte/halfword/word/doubleword access, byte-reverse loads/stores, and MMIO detection mechanisms.

- **[Control Flow & Branch Builders](#2.4.2)**  
  Covers unconditional and conditional branches, calls and link register manipulation, returns, jump table handling via `bctr`, and emitting correct labels or function calls based on CFG analysis.

- **[Arithmetic & Logical Builders](#2.4.3)**  
  Details signed/unsigned integer arithmetic, including addition with carry, multiplication, safe division, and bitwise logic with support for rotate and mask instructions, and correct CR0 comparison updates.

- **[Floating Point & Vector Builders](#2.4.4)**  
  Discusses scalar floating-point arithmetic, conversions, comparisons, fused multiply-add, floating-point status register flush mode management, and VMX128 SIMD operations implemented using `simde` intrinsics with special attention to numeric precision and host architecture differences.

---

**Sources:**  
[src/codegen/instruction_dispatch.cpp:26-198](),  
[src/codegen/builders.h:1-207](),  
[src/codegen/builders/context.cpp:45-127](),  
[src/codegen/builders/builder_context.h:45-150](),  
[src/codegen/builders/helpers.h:60-130](),  
[src/codegen/builders/memory.cpp:15-221](),  
[src/codegen/builders/control_flow.cpp:21-208](),  
[src/codegen/builders/arithmetic.cpp:20-178](),  
[src/codegen/builders/logical.cpp:20-192](),  
[src/codegen/builders/floating_point.cpp:21-190](),  
[src/codegen/builders/vector.cpp:75-140](),  
[src/codegen/builders/system.cpp:21-197]()

---

# Page: Memory & Load/Store Builders

# Memory & Load/Store Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/codegen/builders.h](src/codegen/builders.h)
- [src/codegen/builders/arithmetic.cpp](src/codegen/builders/arithmetic.cpp)
- [src/codegen/builders/comparison.cpp](src/codegen/builders/comparison.cpp)
- [src/codegen/builders/control_flow.cpp](src/codegen/builders/control_flow.cpp)
- [src/codegen/builders/floating_point.cpp](src/codegen/builders/floating_point.cpp)
- [src/codegen/builders/helpers.h](src/codegen/builders/helpers.h)
- [src/codegen/builders/logical.cpp](src/codegen/builders/logical.cpp)
- [src/codegen/builders/memory.cpp](src/codegen/builders/memory.cpp)
- [src/codegen/builders/system.cpp](src/codegen/builders/system.cpp)
- [src/codegen/builders/vector.cpp](src/codegen/builders/vector.cpp)
- [src/codegen/instruction_dispatch.cpp](src/codegen/instruction_dispatch.cpp)
- [src/system/mmio_handler.cpp](src/system/mmio_handler.cpp)

</details>



This page describes the PowerPC memory operation builders responsible for generating C++ code that replicates load, store, atomic, and MMIO operations from Xbox 360 binaries. These builders cover byte, halfword, word, and doubleword integer and floating-point memory accesses, vector loads/stores, atomic primitives, and hardware register (MMIO) detection integrated into the code generation.

For related information on instruction dispatching invoking these builders, refer to [Instruction Dispatch System (2.3)]. Control flow and branch builders are documented separately in [Control Flow & Branch Builders (2.4.2)], and vector computational builders in [Floating Point & Vector Builders (2.4.4)].

---

## Builder Architecture

Memory builders are primarily implemented in `src/codegen/builders/memory.cpp` following the functional interface `bool build_<instruction>(BuilderContext& ctx)` [src/codegen/builders.h:30-310](). These builder functions generate C++ code snippets that precisely model the semantics of each PowerPC load/store instruction variant.

The recompiler uses macros such as `REX_LOAD_*` and `REX_STORE_*` in emitted code to abstract endian behavior and memory access; vector register and local variables are accessed through the `BuilderContext` interface.

The architecture includes explicit differentiation between two core memory addressing forms supported by PowerPC:

- **D-form (displacement) addressing:** Effective Address (EA) = rA + displacement (a signed 16-bit immediate)
- **X-form (indexed) addressing:** EA = rA + rB (two registers)

Builders also accommodate update forms, which modify a base register after memory operations (e.g., `lwzu`, `stwux`).

The system integrates MMIO detection and routes memory accesses targeting hardware registers to appropriate macros.

### High-Level Builder Organization

```mermaid
graph TB
    subgraph "Instruction Dispatch System"
        Dispatch["DispatchInstruction<br/>(instruction dispatch table)"]
    end
    
    subgraph "Memory Builders [memory.cpp]"
        LoadImm["Load Immediate: build_li, build_lis"]
        IntLoads["Integer Loads: lbz, lhz, lwz, ld<br/>and variants with update/index forms"]
        IntStores["Integer Stores: stb, sth, stw, std<br/>and variants"]
        FPLoads["Floating-Point Loads: lfd, lfs, etc."]
        FPStores["Floating-Point Stores: stfd, stfs, stfiwx"]
        VecLoads["Vector Loads: lvx, lvlx, lvrx, lvsl, lvsr"]
        VecStores["Vector Stores: stvx, stvlx, stvrx, stvehx, stvewx"]
        AtomicOps["Atomic Load-Reserve / Store-Conditional: lwarx, ldarx, stwcx., stdcx."]
    end
    
    subgraph "Helpers & MMIO Detection [helpers.h & builder_context.cpp]"
        MMIOHelper["isMMIOUpperBits(), mmio_check_d_form(), mmio_check_x_form()"]
        LoadHelpers["emitLoadWithUpdate(), emitLoadXFormWithUpdate()"]
        StoreHelpers["emitStoreWithUpdate(), emitStoreXFormWithUpdate()"]
        AtomicHelpers["emitAtomicLoadReserve(), emitAtomicStoreConditional()"]
    end
    
    subgraph "Generated C++ Code"
        PPCMacros["REX_LOAD_U8/U16/U32/U64<br/>REX_STORE_U8/U16/U32/U64<br/>REX_MM_LOAD_*/REX_MM_STORE_*"]
        RegAccessors["ctx.r(N), ctx.f(N), ctx.v(N), locals, EA local variable"]
    end
    
    Dispatch --> LoadImm
    Dispatch --> IntLoads
    Dispatch --> IntStores
    Dispatch --> FPLoads
    Dispatch --> FPStores
    Dispatch --> VecLoads
    Dispatch --> VecStores
    Dispatch --> AtomicOps
    
    IntLoads --> LoadHelpers
    IntStores --> StoreHelpers
    AtomicOps --> AtomicHelpers
    
    LoadImm --> MMIOHelper
    IntLoads --> MMIOHelper
    IntStores --> MMIOHelper
    FPLoads --> MMIOHelper
    FPStores --> MMIOHelper
    
    LoadHelpers --> PPCMacros
    StoreHelpers --> PPCMacros
    AtomicHelpers --> PPCMacros
    
    LoadImm --> RegAccessors
    IntLoads --> RegAccessors
    IntStores --> RegAccessors
    FPLoads --> RegAccessors
    FPStores --> RegAccessors
    VecLoads --> RegAccessors
    VecStores --> RegAccessors
    AtomicOps --> RegAccessors
```

**Sources:** [src/codegen/builders/memory.cpp:1-15](), [src/codegen/builders.h:30-310](), [src/codegen/instruction_dispatch.cpp:29-200]()

---

## Addressing Modes in Memory Builders

PowerPC load/store instructions use two main addressing modes with variations for updates:

### 1. D-Form (Displacement Addressing)

- Effective Address (EA) is computed as `EA = rA + signed_displacement`
- Displacement is a 16-bit immediate embedded in the instruction encoding
- Used in instructions like `lbz`, `lwz`, `stw`, `ld`, etc.
- Builders generate code computing the EA, then calling memory access macros
- Update forms (e.g., `lwzu`, `stwu`) write EA back into `rA` after load/store

**D-Form Load Example (simplified):**

```cpp
ctx.println("\t{}.u64 = REX_LOAD_U32({}.u32 + {});", ctx.r(rD), ctx.r(rA), displacement);
```

### 2. X-Form (Indexed Addressing)

- Effective Address (EA) is computed as `EA = rA + rB`
- If `rA == 0`, the base register is treated as zero, i.e., EA = rB only
- Used in instructions like `lwzx`, `stwx`, `lhax`, etc.
- Update forms with 'x' and 'u' suffixes combine indexed addressing and base register update semantics
- Builders emit a conditional pattern choosing between `rA + rB` or `rB` only

**X-Form Load Example:**

```cpp
if (rA != 0)
  ctx.println("\t{}.u64 = REX_LOAD_U32({}.u32 + {}.u32);", ctx.r(rD), ctx.r(rA), ctx.r(rB));
else
  ctx.println("\t{}.u64 = REX_LOAD_U32({}.u32);", ctx.r(rD), ctx.r(rB));
```

### Update Forms

- Update forms write the computed EA back into the base register `rA` after the load or store completes
- Helper functions such as `emitLoadWithUpdate()` and `emitStoreWithUpdate()` encapsulate the standard pattern:
  1. Compute EA
  2. Perform memory access with load/store macros
  3. Write EA back into base register

**Update Form Pattern Mermaid Diagram:**

```mermaid
graph LR
  subgraph Load_With_Update
    Displacement["EA = displacement + ctx.rA.u32"]
    Load["ctx.rD.u64 = REX_LOAD(EA)"]
    UpdateBase["ctx.rA.u32 = EA"]
    Displacement --> Load --> UpdateBase
  end
  
  subgraph Store_With_Update
    DisplacementS["EA = displacement + ctx.rA.u32"]
    Store["REX_STORE(EA, ctx.rD.u64)"]
    UpdateBaseS["ctx.rA.u32 = EA"]
    DisplacementS --> Store --> UpdateBaseS
  end
```

**Sources:** [src/codegen/builders/memory.cpp:47-98](), [src/codegen/builders/helpers.h:175-192](), [src/codegen/builders/memory.cpp:303-350]()

---

## Load Operations

Memory load builders generate C++ code that loads data from memory into PowerPC registers. They cover:

- **Integer loads:** signed/unsigned byte, halfword, word, doubleword
- **Sign-extended algebraic loads**
- **Floating-point loads (single and double precision)**
- **Vector loads (VMX)**
- **Atomic load and reserve (LWARX, LDARX) primitives**

### Integer Loads

- Use macros like `REX_LOAD_U8`, `REX_LOAD_U16`, `REX_LOAD_U32`, `REX_LOAD_U64`
- Byte order and endian byte-swapping are handled inside these macros transparently
- Loaded data is zero-extended to 64-bit registers unless instruction semantics demand sign-extension
- Implementations vary based on addressing mode (D-form or X-form) and update presence

Examples:

- `lbz` loads a zero-extended byte
- `lha` loads a halfword and sign extends to 64-bit
- `lwz` loads a word zero-extended to 64-bit
- `ld` loads a 64-bit doubleword

Example snippet for byte load (D-form):

```cpp
bool build_lbz(BuilderContext& ctx) {
  ctx.emit_load_d_form("REX_LOAD_U8", "u64");
  return true;
}
```

### Sign-Extending Loads (Algebraic)

- Handles instructions like `lha`, `lhax` (load halfword algebraic)
- Use helper functions `emitSignExtendLoadDForm()` and `emitSignExtendLoadXForm()` which explicitly cast loaded unsigned values to signed types (`int16_t` or `int32_t`) before assigning to `.s64` fields for widening

Example:

```cpp
void emitSignExtendLoadDForm(BuilderContext& ctx, const char* ctype, const char* macro) {
  ctx.println("\t{}.s64 = {}({}({}));", ctx.r(ctx.insn.operands[0]), ctype, macro, ctx.ea());
}
```

### Floating-Point Loads

- Instructions such as `lfd` (load floating double) and `lfs` (load floating single) load 64-bit or 32-bit floating point values
- `lfs` loads a single-precision float and the builder converts it to double precision in emitted code (`double(float(...))`)
- The floating-point flush mode for denormals is set to false (preserving denormal behavior of PPC FPU)
- Load macros reflect size, e.g., `REX_LOAD_U64` for `lfd`

Example:

```cpp
bool build_lfd(BuilderContext& ctx) {
  ctx.emit_set_flush_mode(false);
  ctx.println("\t{}.u64 = REX_LOAD_U64({});", ctx.f(ctx.insn.operands[0]), ctx.ea());
  return true;
}
```

### Atomic Load and Reserve Instructions

- `lwarx` and `ldarx` are atomic load-reserve instructions forming the first half of a synchronization primitive with paired conditional stores
- These instructions load from memory and establish a reservation for a later atomic store
- The builder emits code invoking `emitAtomicLoadReserve()` helper which performs load with appropriate byte swapping and type handling

**Sources:** [src/codegen/builders/memory.cpp:46-210](), [src/codegen/builders/helpers.h:173-240]()

---

## Store Operations

Store builders generate C++ code emitting memory writes from registers to computed addresses, supporting:

- Integer stores (byte, halfword, word, doubleword)
- Floating-point stores
- Vector stores
- Atomic store-conditional instructions (`stwcx.`, `stdcx.`)

These builders also respect MMIO detection and emit special macros for hardware register access.

### Integer Stores

- Use macros `REX_STORE_U8`, `REX_STORE_U16`, `REX_STORE_U32`, `REX_STORE_U64` for normal memory
- For MMIO detected addresses, `REX_MM_STORE_*` variants are emitted instead
- Addressing modes follow D-form or X-form conventions mirrored from loads
- Update store forms compute EA and update base register similarly to load update forms

Example D-form store:

```cpp
bool build_stw(BuilderContext& ctx) {
  ctx.emit_store_d_form("REX_STORE_U32");
  return true;
}
```

### Atomic Store-Conditional Instructions

- `stwcx.` and `stdcx.` attempt to store conditionally if the earlier reservation set by `lwarx`/`ldarx` remains valid
- Use `emitAtomicStoreConditional()` helper emitting calls with correct types and byte swapping as needed for 32-bit or 64-bit atomic stores

**Sources:** [src/codegen/builders/memory.cpp:306-428]()

---

## MMIO Detection & Handling

A critical part of memory operation builders is recognizing when an access is targeting **memory-mapped I/O (MMIO)** addresses in the Xbox 360 hardware address space.

### MMIO Detection Mechanism

- During `lis` instruction building (which loads upper 16 bits into a register), the immediate value is checked to see if it falls into known MMIO hardware register address ranges (e.g., upper 16 bits in 0x7F00+)
- If detected, the destination register for `lis` is flagged as an MMIO base register (`mmio_base_regs` bitmask)
- Subsequent loads or stores using that register as a base are specially emitted with `REX_MM_LOAD_*` or `REX_MM_STORE_*` macros instead of normal memory macros
- Additional triggers include checking if the next instruction in the stream is `eieio` (Enforce In-Order Execution of I/O), which often follows MMIO instructions on PowerPC

### MMIO Helper Functions

- `bool isMMIOUpperBits(uint32_t imm)` checks if an immediate used in `lis` likely corresponds to MMIO address range
- `BuilderContext` methods `mmio_check_d_form()` and `mmio_check_x_form()` are used to decide if the current instruction is operating on MMIO by inspecting base/index registers and looking at upcoming instructions

### MMIO Detection Flow Diagram

```mermaid
graph TB
  LIS["build_lis: Load Immediate Shifted"]
  CheckMMIO["isMMIOUpperBits(imm) checks if upper bits in MMIO range"]
  MarkReg["Mark rX as MMIO base in RecompilerLocalVariables"]
  ClearReg["Clear MMIO base mark"]
  
  LoadStore["Memory Load/Store Instructions"]
  DFormMMIOChk["mmio_check_d_form() checks base reg"]
  XFormMMIOChk["mmio_check_x_form() checks base & index regs"]
  NextIsEieio["Next instruction == eieio triggers MMIO detection"]
  
  EmitNormal["Emit normal REX_LOAD_/REX_STORE_ macros"]
  EmitMMIO["Emit REX_MM_LOAD_/REX_MM_STORE_ macros for MMIO"]
  
  LIS --> CheckMMIO
  CheckMMIO -->|true| MarkReg
  CheckMMIO -->|false| ClearReg
  
  LoadStore --> DFormMMIOChk
  LoadStore --> XFormMMIOChk
  LoadStore --> NextIsEieio
  
  DFormMMIOChk -->|true| EmitMMIO
  DFormMMIOChk -->|false| EmitNormal
  XFormMMIOChk -->|true| EmitMMIO
  XFormMMIOChk -->|false| EmitNormal
  NextIsEieio --> EmitMMIO
```

### MMIO Register Flag Management

```cpp
struct RecompilerLocalVariables {
  uint32_t mmio_base_regs = 0;

  void set_mmio_base(size_t reg) {
    if (reg < 32)
      mmio_base_regs |= (1u << reg);
  }
  void clear_mmio_base(size_t reg) {
    if (reg < 32)
      mmio_base_regs &= ~(1u << reg);
  }
  bool is_mmio_base(size_t reg) const {
    return reg < 32 && (mmio_base_regs & (1u << reg));
  }
};
```

This mechanism ensures that subsequent memory operations emit special MMIO macros for hardware special-cased address manipulations.

**Sources:** [src/codegen/builders/memory.cpp:27-40](), [src/codegen/builders/helpers.h:46-54](), [src/codegen/builders/context.cpp:130-160]() (context inferred)

---

## Load Immediate Instructions (L-Form)

Although not memory accesses per se, the `li` and `lis` instructions are grouped here because `lis` plays a pivotal role in MMIO base address range detection.

- **li (Load Immediate)** loads a sign-extended 16-bit immediate into a GPR as 64-bit signed
- **lis (Load Immediate Shifted)** loads an immediate into the upper 16 bits of a GPR and triggers MMIO base tracking if the immediate is within MMIO range 

Example `li` builder snippet:

```cpp
bool build_li(BuilderContext& ctx) {
  ctx.println("\t{}.s64 = {};", ctx.r(ctx.insn.operands[0]),
              static_cast<int32_t>(ctx.insn.operands[1]));
  return true;
}
```

Example `lis` builder snippet with MMIO detection:

```cpp
bool build_lis(BuilderContext& ctx) {
  uint32_t imm = static_cast<uint32_t>(ctx.insn.operands[1]);
  size_t dest_reg = ctx.insn.operands[0];

  ctx.println("\t{}.s64 = {};", ctx.r(dest_reg), static_cast<int32_t>(imm << 16));

  if (isMMIOUpperBits(imm)) {
    ctx.locals.set_mmio_base(dest_reg);
  } else {
    ctx.locals.clear_mmio_base(dest_reg);
  }

  return true;
}
```

**Sources:** [src/codegen/builders/memory.cpp:21-40]()

---

## BuilderContext Memory API Summary

The `BuilderContext` class exposes methods and access patterns used by memory builders:

| API / Method                            | Description                                                      |
|---------------------------------------|------------------------------------------------------------------|
| `ctx.r(reg_index)`                     | Returns a string representing GPR access (`rN` or `ctx.rN`)     |
| `ctx.f(reg_index)`                     | Returns string for floating-point register access                |
| `ctx.v(reg_index)`                     | Returns string for vector register access                        |
| `ctx.ea()`                            | Returns string for effective address local variable name         |
| `ctx.mmio_check_d_form()`              | Returns true if D-form base register or next insn indicates MMIO |
| `ctx.mmio_check_x_form()`              | Returns true if X-form base or index register or next insn indicates MMIO |
| `ctx.emit_load_d_form(macro, type)`   | Emits D-form load using specified macro and type string          |
| `ctx.emit_load_x_form(macro, type)`   | Emits X-form load using specified macro and type string          |
| `emitLoadWithUpdate(ctx, macro)`      | Emits D-form load with base register update (update forms)       |
| `emitLoadXFormWithUpdate(ctx, macro)` | Emits X-form load with base register update                       |
| `emitAtomicLoadReserve(ctx, ctype, bswap, type)` | Emits atomic load-reserve code                            |
| `emit_store_d_form(macro)`             | Emits D-form store with normal/MMIO detection                     |
| `emit_store_x_form(macro)`             | Emits X-form store similarly                                     |
| `emitStoreWithUpdate(ctx, macro)`     | Emits store with D-form update                                    |
| `emitStoreXFormWithUpdate(ctx, macro)`| Emits store with X-form update                                    |
| `emitAtomicStoreConditional(ctx, ctype, bswap, type)` | Emits atomic store conditional                               |

These helper functions encapsulate common code emission patterns for memory instructions, including MMIO detection branching logic inside the store/load macros.

---

# Summary

This page detailed the implementation of PowerPC memory and load/store instruction builders in the ReXGlue SDK, with focus on:

- D-form and X-form addressing mode handling with update variants
- Integer, floating-point, vector, and atomic load/store instruction builders
- MMIO detection via range checks on `lis` immediates and instruction pattern heuristics
- Use of macros such as `REX_LOAD_*`, `REX_STORE_*`, and their MMIO variants for endian-correct memory operations
- The role of the `BuilderContext` class to provide register access and emission context for load/store builders

These components collectively form a robust foundation to recompile Xbox 360 binary memory operations into safe, efficient, and accurate C++ code that interfaces correctly with both normal RAM and hardware register address ranges.

---

**Sources:**

- [src/codegen/builders/memory.cpp:1-215]()
- [src/codegen/builders/helpers.h:46-160]()
- [src/codegen/builders/context.cpp:130-160]() (inferred from usage)
- [src/codegen/builders.h:30-310]()
- [src/codegen/instruction_dispatch.cpp:29-200]()

---

# Page: Control Flow & Branch Builders

# Control Flow & Branch Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/codegen/function_graph.h](include/rex/codegen/function_graph.h)
- [include/rex/codegen/function_node.h](include/rex/codegen/function_node.h)
- [src/codegen/builders.h](src/codegen/builders.h)
- [src/codegen/builders/arithmetic.cpp](src/codegen/builders/arithmetic.cpp)
- [src/codegen/builders/builder_context.h](src/codegen/builders/builder_context.h)
- [src/codegen/builders/comparison.cpp](src/codegen/builders/comparison.cpp)
- [src/codegen/builders/context.cpp](src/codegen/builders/context.cpp)
- [src/codegen/builders/control_flow.cpp](src/codegen/builders/control_flow.cpp)
- [src/codegen/builders/floating_point.cpp](src/codegen/builders/floating_point.cpp)
- [src/codegen/builders/helpers.h](src/codegen/builders/helpers.h)
- [src/codegen/builders/logical.cpp](src/codegen/builders/logical.cpp)
- [src/codegen/builders/memory.cpp](src/codegen/builders/memory.cpp)
- [src/codegen/builders/system.cpp](src/codegen/builders/system.cpp)
- [src/codegen/builders/vector.cpp](src/codegen/builders/vector.cpp)
- [src/codegen/function_graph.cpp](src/codegen/function_graph.cpp)
- [src/codegen/instruction_dispatch.cpp](src/codegen/instruction_dispatch.cpp)
- [src/codegen/phase_merge.cpp](src/codegen/phase_merge.cpp)
- [src/codegen/phase_register.cpp](src/codegen/phase_register.cpp)
- [src/codegen/phase_validate.cpp](src/codegen/phase_validate.cpp)

</details>



## Purpose and Scope

This page provides an in-depth technical explanation of the builder functions responsible for translating PowerPC (PPC) control flow instructions into C++ code within the ReXGlue SDK. These builders cover unconditional branches (`b`), function calls (`bl`), returns (`blr`), conditional branches (`beq`, `bne`, etc.), count register branches (`bctr`), decrement counter branches (`bdz`/`bdnz`), and related indirect call constructs. Special handling for jump tables (switch statements) is also detailed. The builders generate appropriate flow control in the recompiled output, such as `goto` labels for internal jumps, direct function calls for calls, and switch-case constructs for jump tables.

For context on instruction dispatch and overall builder architecture, see [Instruction Dispatch System (2.3)](./2.3.md) and [Instruction Builders Overview (2.4)](./2.4.md). For complementary topics like memory instruction builders, see [Memory & Load/Store Builders (2.4.1)](./2.4.1.md).

Sources: [src/codegen/builders/control_flow.cpp:1-107](), [src/codegen/builders.h:160-206](), [src/codegen/instruction_dispatch.cpp:131-163]()

---

## Branch Target Classification

The instruction builders begin by classifying the target of a branch or call instruction to determine the appropriate code generation strategy. The classification distinguishes whether the target is an internal label within the current function, a known function entry point, an import (external function), or an unresolved target.

### Target Classification Method

- The core method used is `FunctionGraph::classifyTarget(target, site, isCall)` where:
  - `target` is the target branch address.
  - `site` is the current instruction address.
  - `isCall` is a boolean indicating whether the instruction is a call (e.g., `bl`) or a branch (e.g., `b`).

The classification returns one of:

- `TargetKind::InternalLabel`: The target is a label inside the current function, not a separate function entry.
- `TargetKind::Function`: The target is a known function entry.
- `TargetKind::Import`: The target is an externally imported function.
- `TargetKind::Unknown`: The target cannot be resolved.

The `isCall` flag changes interpretation:
- When `true`, the current function base is treated as recursive calls.
- When `false`, it is treated as loop back branches.

### Classification to Code Emission Mapping

```mermaid
graph TB
    BranchInsn["Branch Instruction<br>(b, bl, beq, etc.)"]
    ClassifyTarget["FunctionGraph::classifyTarget(target, site, isCall)"]
    
    InternalLabel["TargetKind::InternalLabel"]
    Function["TargetKind::Function"]
    Import["TargetKind::Import"]
    Unknown["TargetKind::Unknown"]
    
    EmitGoto["Emit: goto loc_{\ntarget\n};"]
    EmitCall["Emit: function_name(ctx, base); return;"]
    EmitImport["Emit: __imp__symbol(ctx, base); return;"]
    EmitError["Emit: REX_FATAL(\"Unresolved target\")"]
    
    BranchInsn --> ClassifyTarget
    
    ClassifyTarget --> InternalLabel
    ClassifyTarget --> Function
    ClassifyTarget --> Import
    ClassifyTarget --> Unknown
    
    InternalLabel --> EmitGoto
    Function --> EmitCall
    Import --> EmitImport
    Unknown --> EmitError
```

**Table: Branch Target Classification**

| Target Kind     | Condition                                          | Emitted Code                                     |
|-----------------|--------------------------------------------------|-------------------------------------------------|
| InternalLabel   | Target is inside current function, not a function entry | `goto loc_XXXXXXXX;`                             |
| Function        | Target is a known function entry point            | `function_name(ctx, base); return;`              |
| Import          | Target is an externally imported function         | `__imp__symbol(ctx, base); return;`              |
| Unknown         | Target cannot be resolved                          | `REX_FATAL("Unresolved target ...");`             |

Sources: [src/codegen/builders/control_flow.cpp:27-59](), [src/codegen/builders/control_flow.cpp:70-71]()

---

## Unconditional Branch Instructions

### `build_b` — Unconditional Branch (b)

The `build_b` builder handles unconditional branch instructions (`b`). It classifies the target with `isCall = false`:

- For `InternalLabel` targets (e.g., forward/backward within the function), it emits a C++ `goto` label to jump locally.
- For `Function` or `Import` targets, it treats the branch as a tail call by emitting a direct function call followed by `return`.
- For `Unknown` targets that lie within the current function's address range, it safely emits a local `goto`.
- Otherwise, it logs a warning, emits a fallback call and `return`.

**Code Example:**

```cpp
bool build_b(BuilderContext& ctx) {
  uint32_t target = ctx.insn.operands[0];
  auto kind = ctx.graph().classifyTarget(target, ctx.base, false);
  switch(kind) {
    case TargetKind::InternalLabel:
      ctx.println("\tgoto loc_{:X};", target);
      break;
    case TargetKind::Function:
    case TargetKind::Import:
      ctx.emit_function_call(target);
      ctx.println("\treturn;");
      break;
    case TargetKind::Unknown:
      if (target >= ctx.fn.base() && target < ctx.fn.end()) {
        ctx.println("\tgoto loc_{:X};", target);
      } else {
        REXCODEGEN_WARN("Unresolved b target 0x{:08X} from 0x{:08X}", target, ctx.base);
        ctx.emit_function_call(target);
        ctx.println("\treturn;");
      }
      break;
  }
  return true;
}
```

Sources: [src/codegen/builders/control_flow.cpp:27-59]()

---

### `build_bl` — Branch and Link (bl, call)

The `build_bl` builder implements function call instructions (`bl`). This instruction sets up the Link Register (LR) with the return address (current instruction address + 4) unless disabled in the configuration (`skipLr`).

It classifies the target with `isCall = true`:

- If the target is an internal label, it emits a `goto` to the label (typical position-independent code "PIC" pattern) after setting LR.
- For `Function` and `Import` targets, it emits a direct function call and sets CSR state to unknown because calls can alter floating point control states.
- For unresolved targets, it logs an error and emits fatal error code.

**Code Example:**

```cpp
bool build_bl(BuilderContext& ctx) {
  uint32_t target = ctx.insn.operands[0];
  if (!ctx.config().skipLr)
    ctx.println("\tctx.lr = 0x{:X};", ctx.base + 4);
  auto kind = ctx.graph().classifyTarget(target, ctx.base, true);
  switch(kind) {
    case TargetKind::InternalLabel:
      ctx.println("\tgoto loc_{:X};", target);
      break;
    case TargetKind::Function:
    case TargetKind::Import:
      ctx.emit_function_call(target);
      ctx.csrState = CSRState::Unknown;
      break;
    case TargetKind::Unknown:
      REXCODEGEN_ERROR("Unresolved bl target 0x{:08X} from 0x{:08X}", target, ctx.base);
      ctx.println("\t// ERROR: unresolved bl target 0x{:08X}", target);
      ctx.println("\tREX_FATAL(\"Unresolved call from 0x{:08X} to 0x{:08X}\");", ctx.base, target);
      break;
  }
  return true;
}
```

Sources: [src/codegen/builders/control_flow.cpp:61-92]()

---

### `build_blr` & `build_blrl` — Return and Indirect Calls via LR

- `build_blr()` emits a simple `return;` because return via LR corresponds to function return in C++.

- `build_blrl()` implements an indirect call via the LR register:
  1. Stores current LR in a local.
  2. Updates LR to the next instruction address.
  3. Invokes an indirect call macro `REX_CALL_INDIRECT_FUNC` with the saved LR.
  4. Marks the CSR state unknown due to side effects.

```cpp
bool build_blr(BuilderContext& ctx) {
  ctx.println("\treturn;");
  return true;
}

bool build_blrl(BuilderContext& ctx) {
  ctx.println("\t{{ auto old_lr = ctx.lr;");
  if (!ctx.config().skipLr)
    ctx.println("\tctx.lr = 0x{:X};", ctx.base + 4);
  ctx.println("\tREX_CALL_INDIRECT_FUNC(uint32_t(old_lr)); }}");
  ctx.csrState = CSRState::Unknown;
  return true;
}
```

Sources: [src/codegen/builders/control_flow.cpp:94-107]()

---

## Count Register Branch Instructions and Jump Tables

### `build_bctr` — Branch to Count Register (bctr)

The `bctr` instruction dispatches control flow through the PowerPC Count Register (CTR). It is commonly used for jump tables (switch dispatch) or indirect tail calls.

#### Jump Table Handling

- The builder first tries to acquire the active jump table via `BuilderContext::activeJumpTable`.
- If `activeJumpTable` is null, it scans the current function's jump tables for one matching the current instruction address (`bctrAddress`).

When a jump table is found:

- Emits code in the form:

  ```cpp
  switch(ctx.r(indexRegister).u32) {
  case 0:
      goto loc_XXXXXXXX;
  case 1:
      function_name(ctx, base);
      return;
  default:
      __builtin_trap();
  }
  ```

- The cases correspond to the jump table's target addresses.
- Internal label targets generate local `goto` statements.
- Function or import targets generate direct calls and return.
- The default case traps on out-of-range indices.

When no jump table is found:

- Emits an indirect call thunk via:

  ```cpp
  REX_CALL_INDIRECT_FUNC(ctx.ctr.u32);
  return;
  ```

**Diagram for `bctr` Jump Table Handling:**

```mermaid
graph TB
    BCTR["bctr Instruction"]
    CheckJT["Check activeJumpTable or fn.jumpTables()"]
    
    HasJT["Jump Table Found"]
    NoJT["No Jump Table"]
    
    EmitSwitch["Emit switch(ctx.r(indexRegister).u32) {...}"]
    EmitCases["Emit cases for each target label"]
    EmitDefault["Emit default: __builtin_trap()"]
    
    EmitIndirect["Emit indirect call: REX_CALL_INDIRECT_FUNC(ctx.ctr.u32); return;"]
    
    BCTR --> CheckJT
    CheckJT --> HasJT
    CheckJT --> NoJT
    HasJT --> EmitSwitch --> EmitCases --> EmitDefault
    NoJT --> EmitIndirect
```

Sources: [src/codegen/builders/control_flow.cpp:113-183]()

---

### Other Count Register Branch Instructions

- `build_bctrl()` — Branch and link to CTR: Sets `ctx.lr` and calls indirectly via CTR register pointer, setting CSR state unknown for safety.

- `build_bnectr()` — Conditional branch that calls indirectly via CTR if a condition register bit is not set.

```cpp
bool build_bctrl(BuilderContext& ctx) {
  if (!ctx.config().skipLr)
    ctx.println("\tctx.lr = 0x{:X};", ctx.base + 4);
  ctx.println("\tREX_CALL_INDIRECT_FUNC({}.u32);", ctx.ctr());
  ctx.csrState = CSRState::Unknown;
  return true;
}
```

Sources: [src/codegen/builders/control_flow.cpp:185-199]()

---

## Decrement Counter and Branch Instructions (bdz, bdnz, etc.)

These instructions decrement the CTR and conditionally branch or return based on the counter and condition register bits.

- Examples: `bdz`, `bdnz`, `bdzlr`, `bdnzlr`, `bdnzf`, `bdnzt`.

**Example emitted code for `bdnz`:**

```cpp
--ctx.ctr.u64;
if (ctx.ctr.u32 != 0) goto loc_target;
```

**Example emitted code for `bdnzlr`:**

```cpp
--ctx.ctr.u64;
if (ctx.ctr.u32 != 0) return;
```

**Example emitted code for `bdnzf`:**

```cpp
--ctx.ctr.u64;
if (ctx.ctr.u32 != 0 && !ctx.cr0.lt) goto loc_target;
```

Sources: [src/codegen/builders/control_flow.cpp:205-259]()

---

## Conditional Branch Instructions

Conditional branches test bits in the condition register (`cr`) fields to decide whether to branch.

### Condition Register Fields and Bit Meanings

PowerPC condition register contains 8 fields (`cr0` to `cr7`), each with bits:

| Bit | Name | Meaning                                              |
|------|-------|----------------------------------------------------|
| 0    | lt    | Less than                                           |
| 1    | gt    | Greater than                                        |
| 2    | eq    | Equal                                              |
| 3    | so    | Summary overflow / unordered (floating-point)      |

Bits are accessed in code as e.g. `ctx.cr(0).lt`, `ctx.cr(0).eq` etc.

### Conditional Branch Builder Functions and Conditions

| Instruction | Condition Tested       | Inversion | Builder Function |
|-------------|-----------------------|-----------|------------------|
| `beq`       | `cr0.eq`              | no        | `build_beq`      |
| `bne`       | `cr0.eq`              | yes       | `build_bne`      |
| `beqlr`     | `cr0.eq`              | no        | `build_beqlr`    |
| `bnelr`     | `cr0.eq`              | yes       | `build_bnelr`    |
| `blt`       | `cr0.lt`              | no        | `build_blt`      |
| `bge`       | `cr0.lt`              | yes       | `build_bge`      |
| `bgt`       | `cr0.gt`              | no        | `build_bgt`      |
| `ble`       | `cr0.gt`              | yes       | `build_ble`      |
| `bso`       | `cr0.so`              | no        | `build_bso`      |
| `bns`       | `cr0.so`              | yes       | `build_bns`      |

**Sample emitted code for `beq`:**

```cpp
if (ctx.cr0.eq) goto loc_target;
```

**Sample emitted code for reversed condition (`bne`):**

```cpp
if (!ctx.cr0.eq) {
    function_call(ctx, base);
    return;
}
```

Sources: [src/codegen/builders/control_flow.cpp:262-356](), [src/codegen/builders/helpers.h:46-49]()

---

## CSR State and Call Side Effects

Function calls may modify the floating-point control/status register state (`CSRState`). To conservatively handle this, builder functions mark the CSR state as `Unknown` upon emitting calls and indirect calls. This forces subsequent floating point instructions to emit necessary flush mode management.

Example after call emission:

```cpp
ctx.csrState = CSRState::Unknown;
```

Sources: [src/codegen/builders/control_flow.cpp:82](), [src/codegen/builders/control_flow.cpp:105](), [src/codegen/builders/control_flow.cpp:189]()

---

## Summary Table of Control Flow Builder Functions

| Instruction    | Builder Function | Description                                |
|----------------|------------------|--------------------------------------------|
| `b`            | `build_b()`      | Unconditional branch or tail call          |
| `bl`           | `build_bl()`     | Branch and link (function call)             |
| `blr`          | `build_blr()`    | Return from function                        |
| `blrl`         | `build_blrl()`   | Indirect call via Link Register             |
| `bctr`         | `build_bctr()`   | Jump table dispatch or tail call via CTR    |
| `bctrl`        | `build_bctrl()`  | Indirect call via Count Register            |
| `bnectr`       | `build_bnectr()` | Conditional indirect tail call              |
| `bdz`          | `build_bdz()`    | Decrement CTR, branch if zero               |
| `bdnz`         | `build_bdnz()`   | Decrement CTR, branch if non-zero           |
| Various conditional branches | `build_beq()`, `build_bne()`, etc. | Branch based on CR bit conditions            |

Sources: [src/codegen/instruction_dispatch.cpp:131-163](), [src/codegen/builders.h:160-206](), [src/codegen/builders/control_flow.cpp:27-356]()

---

## Code Data Flow and Key Objects

- **`BuilderContext`**: Central object passed to all builder functions containing:
  - Buffer and API for emitting C++ output code.
  - `insn` (instruction details and operands).
  - `base` (guest instruction address) and raw instruction data.
  - Reference to the `FunctionNode` for the current function.
  - Reference to the `FunctionGraph` for target classification and function lookups.
  - Local variable and register tracking state.
  - CSR flush mode state management.
  - Pointer to `activeJumpTable` if currently generating a jump table block.

- **Branch Target Classification**: `FunctionGraph::classifyTarget()` enables deciding whether to jump to local label, call a function/import, or emit error.

- **Jump Tables**: Represented by `JumpTable` struct containing:
  - `indexRegister`: GPR used as jump table index.
  - `targets`: vector of target addresses.
  - `bctrAddress`: base address of the `bctr` instruction triggering the switch.

- **Emission Helpers**:
  - `emit_function_call(address)`: Emit a direct call to known function/import with appropriate setup.
  - `println()`: Emit a line of code with formatting into output buffer.
  - Register accessor functions `r()`, `cr()`, and others to get properly qualified C++ variable names.

---

## Summary Diagram: Mapping Control Flow Instructions to Builder Functions and Code Emission Paths

```mermaid
graph TD
    PPC_Instruction["PPC Instruction"]
    BuilderContext["BuilderContext"]
    TargetClassification["FunctionGraph::classifyTarget()"]
    JumpTableDetection["Detect Jump Table (activeJumpTable / fn.jumpTables)"]
    CodeEmission["Code Emission Logic"]

    PPC_Instruction --> BuilderContext
    BuilderContext --> TargetClassification
    TargetClassification -->|InternalLabel| CodeEmission_InternalLabel["Emit goto loc_X"]
    TargetClassification -->|Function/Import| CodeEmission_FunctionCall["Emit function/import call & return"]
    TargetClassification -->|Unknown| CodeEmission_Error["Emit REX_FATAL / trap"]

    PPC_Instruction -->|bctr and variants| JumpTableDetection
    JumpTableDetection -->|Found| CodeEmission_Switch["Emit switch-case jump table"]
    JumpTableDetection -->|Not Found| CodeEmission_IndirectCall["Emit indirect call via CTR"]

    CodeEmission_InternalLabel --> CodeEmission
    CodeEmission_FunctionCall --> CodeEmission
    CodeEmission_Error --> CodeEmission
    CodeEmission_Switch --> CodeEmission
    CodeEmission_IndirectCall --> CodeEmission
```

Sources: [src/codegen/builders/control_flow.cpp:1-356](), [src/codegen/builders.h:160-206](), [src/codegen/instruction_dispatch.cpp:131-163]()

---

## Summary Diagram: Natural Language to Code Entities Mapping for Branch Handling

```mermaid
graph LR
    "Unconditional Branch (b)" -->|"Calls"| build_b["build_b() @ control_flow.cpp:27-59"]
    "Function Call (bl)" -->|"Calls"| build_bl["build_bl() @ control_flow.cpp:61-92"]
    "Return (blr)" -->|"Calls"| build_blr["build_blr() @ control_flow.cpp:94-97"]
    "Indirect Call via LR (blrl)" -->|"Calls"| build_blrl["build_blrl() @ control_flow.cpp:99-107"]
    "Branch to Count Register (bctr)" -->|"Calls"| build_bctr["build_bctr() @ control_flow.cpp:113-183"]
    "Indirect Call via CTR (bctrl)" -->|"Calls"| build_bctrl["build_bctrl() @ control_flow.cpp:185-191"]
    "Decrement and Branch (bdz, bdnz)" -->|"Calls"| build_bdz_bdnz["build_bdz(), build_bdnz() @ control_flow.cpp:205-259"]
    "Conditional Branch (beq, bne, blt etc.)" -->|"Calls"| cond_branch_builders["build_beq(), build_bne(), build_blt(), etc. @ control_flow.cpp:262-356"]
```

---

# References and Sources

- Control flow instruction implementations: [src/codegen/builders/control_flow.cpp:1-356]()
- Control flow builder declarations: [src/codegen/builders.h:160-206]()
- Instruction dispatch entries for control flow: [src/codegen/instruction_dispatch.cpp:131-163]()
- Helper functions related to CR bit operations and emission: [src/codegen/builders/helpers.h:46-83]()
- BuilderContext interface and helper methods: [src/codegen/builders/context.cpp:1-211]()
- Overall instruction dispatch system: [src/codegen/instruction_dispatch.cpp:11-61]()

This page provides the complete technical detail on how ReXGlue SDK implements static recompilation for control flow and branch instructions, serving advanced engineers aiming to understand or extend the SDK's code generation pipeline.

---

# Page: Arithmetic & Logical Builders

# Arithmetic & Logical Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/codegen/builders.h](src/codegen/builders.h)
- [src/codegen/builders/arithmetic.cpp](src/codegen/builders/arithmetic.cpp)
- [src/codegen/builders/comparison.cpp](src/codegen/builders/comparison.cpp)
- [src/codegen/builders/control_flow.cpp](src/codegen/builders/control_flow.cpp)
- [src/codegen/builders/floating_point.cpp](src/codegen/builders/floating_point.cpp)
- [src/codegen/builders/helpers.h](src/codegen/builders/helpers.h)
- [src/codegen/builders/logical.cpp](src/codegen/builders/logical.cpp)
- [src/codegen/builders/memory.cpp](src/codegen/builders/memory.cpp)
- [src/codegen/builders/system.cpp](src/codegen/builders/system.cpp)
- [src/codegen/builders/vector.cpp](src/codegen/builders/vector.cpp)
- [src/codegen/instruction_dispatch.cpp](src/codegen/instruction_dispatch.cpp)

</details>



This page documents the instruction builders responsible for translating PowerPC integer arithmetic and bitwise logical operations into C++ code for the ReXGlue SDK static recompiler. These builders handle the full range of integer arithmetic (addition, subtraction, multiplication, division), bitwise operations (AND, OR, XOR, NOT, NAND, NOR, EQV), rotate and shift instructions, and condition register updates associated with record-form instructions.

**Scope:** This page focuses exclusively on integer arithmetic and logical instructions, including how updates to CR0 (condition register field 0) are handled in record form. For floating-point and vector SIMD arithmetic, see [Floating Point & Vector Builders (2.4.4)](2.4.4). For memory operations, see [Memory & Load/Store Builders (2.4.1)](2.4.1). For control flow instructions, see [Control Flow & Branch Builders (2.4.2)](2.4.2).

---

## Builder Architecture and Dispatch

Each PowerPC arithmetic or logical instruction handled during recompilation has a matching builder function of the form:

```cpp
bool build_<instruction>(BuilderContext& ctx);
```

These builders are registered in a static dispatch table within `instruction_dispatch.cpp`, mapping PPC instruction IDs (e.g. `PPC_INST_ADD`, `PPC_INST_AND`) to builder functions (`build_add`, `build_and`, etc.).

When recompiling an instruction, `DispatchInstruction(id, ctx)` looks up and runs the appropriate builder.

The builders use the `BuilderContext` to:

- Access operands and registers.
- Emit C++ code into the output stream.
- Track local variables and MMIO base flags.
- Detect if an instruction is record form (denoted by a trailing '.' in the opcode).
- Emit condition register (CR0) updates if required.

### Dispatch Table Snippet for Arithmetic and Logical Instructions

```mermaid
graph LR
    subgraph "PowerPC Instruction IDs (src/ppc-inst.h)"
        ADD["PPC_INST_ADD"]
        SUBF["PPC_INST_SUBF"]
        MULHW["PPC_INST_MULHW"]
        DIVD["PPC_INST_DIVD"]
        AND["PPC_INST_AND"]
        OR["PPC_INST_OR"]
        XOR["PPC_INST_XOR"]
        ROTLW["PPC_INST_ROTLW"]
        SRAD["PPC_INST_SRAD"]
        CRAND["PPC_INST_CRAND"]
    end

    subgraph "Builder Functions (src/codegen/builders.h)"
        BUILD_ADD["build_add()"]
        BUILD_SUBF["build_subf()"]
        BUILD_MULHW["build_mulhw()"]
        BUILD_DIVD["build_divd()"]
        BUILD_AND["build_and()"]
        BUILD_OR["build_or()"]
        BUILD_XOR["build_xor()"]
        BUILD_ROTLW["build_rotlw()"]
        BUILD_SRAD["build_srad()"]
        BUILD_CRAND["build_crand()"]
    end
    
    ADD --> BUILD_ADD
    SUBF --> BUILD_SUBF
    MULHW --> BUILD_MULHW
    DIVD --> BUILD_DIVD
    AND --> BUILD_AND
    OR --> BUILD_OR
    XOR --> BUILD_XOR
    ROTLW --> BUILD_ROTLW
    SRAD --> BUILD_SRAD
    CRAND --> BUILD_CRAND
```

**Sources:** [src/codegen/instruction_dispatch.cpp:29-105](), [src/codegen/builders.h:40-150]()

---

## Register and Operand Access

Builders uniformly access operands and registers via `BuilderContext` methods to abstract variations in local variable storage and to facilitate optimization.

| Accessor          | Description                                             |
|-------------------|---------------------------------------------------------|
| `ctx.r(index)`    | General-purpose register (GPR) accessed as 64-bit value |
| `ctx.f(index)`    | Floating-point register (FPR) (for floating point builders) |
| `ctx.v(index)`    | VMX vector registers (VMX128)                            |
| `ctx.cr(index)`   | Condition register field (bitfields representing CR0..CR7) |
| `ctx.ctr()`       | Count Register                                           |
| `ctx.xer()`       | Fixed-point Exception Register (carry/overflow bits)    |
| `ctx.temp()`      | Temporary scalar variable reserved for intermediate calculations |

These accessors insert the appropriate variable names or struct accessors into emitted C++ source code.

**Sources:** [src/codegen/builders/context.cpp:33-112]() (not shown here but relevant), [src/codegen/builders/builder_context.h:40-150]()

---

## Integer Addition Builders

PowerPC supports various addition operations, including simple addition, addition with carry, and immediate-based variants. These are implemented as follows.

### Basic Addition (`build_add`)

Emits:

```cpp
rD.u64 = rA.u64 + rB.u64;
```

Followed by condition register update if record form is detected:

```cpp
emitRecordFormCompare(ctx);
```

Which compares the 32-bit signed result to zero and sets CR0 bits appropriately.

```cpp
bool build_add(BuilderContext& ctx) {
  ctx.println("\t{}.u64 = {}.u64 + {}.u64;", ctx.r(ctx.insn.operands[0]),
              ctx.r(ctx.insn.operands[1]), ctx.r(ctx.insn.operands[2]));
  emitRecordFormCompare(ctx);
  return true;
}
```

### Immediate Addition (`build_addi`, `build_addis`)

- `build_addi`: adds signed immediate to a register.

- `build_addis`: adds signed immediate shifted left by 16 bits.

They handle the case where the source register is zero (register 0 treated as zero).

### Carry-aware Additions (`build_addc`, `build_adde`, `build_addze`, `build_addme`)

These use the XER carry bit (`XER.ca`) for multi-word arithmetic:

- `build_addc`: Adds two 32-bit unsigned values, sets carry flag based on overflow, stores result 64-bit.

- `build_adde`: Adds two unsigned 32-bit operands plus the carry flag, updating the carry.

- `build_addze`: Adds register plus carry flag, updates carry.

- `build_addme`: Adds register plus carry minus one (effectively borrow).

These carefully compute overflow using 32-bit unsigned arithmetic and propagate the carry bit exactly similar to PPC semantics.

---

### Addition Builder Summary Diagram

```mermaid
graph TB
    BasicAdd["build_add: rD = rA + rB"]
    AddImmediate["build_addi: rD = rA + SIMM"]
    AddImmediateShifted["build_addis: rD = rA + (SIMM << 16)"]

    CarryAdd["build_addc: rD = rA + rB, sets CA"]
    AddWithCarry["build_adde: rD = rA + rB + CA"]
    AddZeroExtend["build_addze: rD = rA + CA"]
    AddMinusOne["build_addme: rD = rA + CA - 1"]

    XERCarry["XER.ca -- carry flag"]

    BasicAdd -->|simple addition| XERCarry
    AddImmediate -->|immediate addition| XERCarry
    AddImmediateShifted -->|immediate << 16| XERCarry

    CarryAdd --> XERCarry
    AddWithCarry --> XERCarry
    AddZeroExtend --> XERCarry
    AddMinusOne --> XERCarry
```

**Sources:** [src/codegen/builders/arithmetic.cpp:20-82](), [src/codegen/builders/helpers.h:79-84]()

---

## Subtraction Builders

PowerPC subtraction is expressed as "subtract from" instructions (`subf`):

- `build_subf` implements:  
  ```cpp
  rD.u64 = rB.u64 - rA.u64;
  ```
- Carry and record forms set carry/borrow flags (XER.CA) as needed.

- Immediate subtraction with carry (`build_subfic`) subtracts from immediate and sets carry flags based on unsigned overflow conditions.

These builders also call `emitRecordFormCompare(ctx)` when applicable to update CR0.

**Sources:** [src/codegen/builders/arithmetic.cpp:227-260]()

---

## Multiplication Builders

PowerPC multiplication instructions vary by operand size and result part (high/low).

| Instruction | Builder           | Description                        | Output Size   |
|-------------|-------------------|----------------------------------|---------------|
| `mullw`     | `build_mullw`     | Multiply low 32 bits signed       | 64-bit (low)  |
| `mulld`     | `build_mulld`     | Multiply 64-bit low part          | 64-bit        |
| `mulli`     | `build_mulli`     | Multiply immediate                | 64-bit        |
| `mulhw`     | `build_mulhw`     | High 32 bits multiply signed      | 64-bit signed |
| `mulhwu`    | `build_mulhwu`    | High 32 bits multiply unsigned    | 64-bit unsigned|
| `mulhd`     | `build_mulhd`     | High 64 bits multiply signed      | 64-bit signed |
| `mulhdu`    | `build_mulhdu`    | High 64 bits multiply unsigned    | 64-bit unsigned|

For 64-bit high multiplication (`mulhd`, `mulhdu`), the code uses compiler support for 128-bit integers (`__int128`, `__uint128_t`) to compute the full-width product and shift right 64 bits for the high word result:

```cpp
__int128 tmp = __int128(rA.s64) * __int128(rB.s64);
rD.s64 = tmp >> 64;
```

This reflects PPC semantics exactly and is more efficient than emulated wide multiply.

**Sources:** [src/codegen/builders/arithmetic.cpp:153-180](), [src/codegen/builders/arithmetic.cpp:199-209]()

---

## Division Builders and Safety

Division instructions in PPC do not trap on division by zero or signed integer overflow (e.g., `INT_MIN / -1`). The Recompiler generates safe division expressions returning zero in these cases to avoid undefined behavior.

| Instruction   | Builder         | Width    | Safety Handling Details                                       |
|---------------|-----------------|----------|--------------------------------------------------------------|
| `divw`        | `build_divw`    | 32-bit   | Checks divisor != 0 && special case INT32_MIN/-1 returns 0   |
| `divwu`       | `build_divwu`   | 32-bit   | Returns 0 if divisor is zero                                  |
| `divd`        | `build_divd`    | 64-bit   | Checks divisor != 0 && special case INT64_MIN/-1 returns 0   |
| `divdu`       | `build_divdu`   | 64-bit   | Returns 0 if divisor is zero                                  |

Example of safe 64-bit signed division code:

```cpp
rD.s64 = (rB.s64 && !(rA.s64 == INT64_MIN && rB.s64 == -1)) ? rA.s64 / rB.s64 : 0;
```

After the division expression, record-form instructions call `emitRecordFormCompare` to update CR0.

**Sources:** [src/codegen/builders/arithmetic.cpp:100-147]()

---

## Logical and Bitwise Operations

All bitwise logical operations are defined in `builders/logical.cpp`, implementing PPC instructions and associated record-form CR0 updates.

### Supported Logical Operations and Builders

| Operation    | Builder Function | Description                            |
|--------------|------------------|------------------------------------|
| AND          | `build_and`      | `rD = rA & rB`                     |
| AND with complement | `build_andc` | `rD = rA & ~rB`                   |
| AND Immediate| `build_andi`     | `rD = rA & IMM`                    |
| OR           | `build_or`       | `rD = rA | rB`                     |
| OR with complement  | `build_orc`  | `rD = rA | ~rB`                   |
| OR Immediate | `build_ori`      | `rD = rA | IMM`                    |
| XOR          | `build_xor`      | `rD = rA ^ rB`                    |
| XOR Immediate| `build_xori`     | `rD = rA ^ IMM`                   |
| NOT          | `build_not`      | `rD = ~rA`                        |
| NAND         | `build_nand`     | `rD = ~(rA & rB)`                |
| NOR          | `build_nor`      | `rD = ~(rA | rB)`                |
| EQV (XNOR)   | `build_eqv`      | `rD = ~(rA ^ rB)`                |

### Record Form Compare Updates

For most logical instructions that have a record ('.') form, the builder calls:

```cpp
emitRecordFormCompare(ctx);
```

which updates CR0 comparing the 32-bit signed result against zero and propagates summary overflow (SO) from `XER.so`.

### MMIO Base Flag Propagation

Some logical instructions propagate MMIO base flags when operating on registers marked as MMIO base to maintain accurate memory-mapped I/O tracking.

Example for `build_or`:

```cpp
if (ctx.locals.is_mmio_base(rA) || ctx.locals.is_mmio_base(rB))
  ctx.locals.set_mmio_base(rD);
else
  ctx.locals.clear_mmio_base(rD);
```

**Example `build_and` Snippet:**

```cpp
bool build_and(BuilderContext& ctx) {
  ctx.println("\t{}.u64 = {}.u64 & {}.u64;", ctx.r(ctx.insn.operands[0]),
              ctx.r(ctx.insn.operands[1]), ctx.r(ctx.insn.operands[2]));
  emitRecordFormCompare(ctx);
  return true;
}
```

**Sources:** [src/codegen/builders/logical.cpp:20-175]()

---

## Rotate and Shift Instructions

PPC rotate and shift instructions are handled through multiple builders, including:

- `build_rlwinm`, `build_rlwimi` - rotate left word mask instructions
- `build_rotlw`, `build_rotlwi` - rotate left word immediate
- `build_rldcl`, `build_rldcr`, `build_rldic`, `build_rldicl`, `build_rldicr`, `build_rldimi` - rotate left doubleword variants
- `build_sld` - shift left doubleword
- `build_slw` - shift left word
- `build_srad`, `build_sradi`, `build_sraw`, `build_srawi` - shift right algebraic (arithmetic shift right)
- `build_srd`, `build_srw` - shift right logical

These builders use helper functions such as `compute_mask(mstart, mstop)` which computes a 64-bit bitmask appropriate for mask fields in PPC rotate instructions.

Example of the mask computation helper:

```cpp
inline uint64_t compute_mask(uint32_t mstart, uint32_t mstop) {
  mstart &= 0x3F;
  mstop &= 0x3F;
  uint64_t value = (UINT64_MAX >> mstart) ^ ((mstop >= 63) ? 0 : UINT64_MAX >> (mstop + 1));
  return mstart <= mstop ? value : ~value;
}
```

These builders emit appropriately masked rotate and shift operations translating the PPC semantics precisely in portable C++.

**Sources:** [src/codegen/builders/helpers.h:22-40](), [src/codegen/builders/logical.cpp:120-160]() (for related bit operations)

---

## Record-Form Instructions and CR0 Updates

Instructions with a trailing '.' suffix (record form) update the PPC Condition Register field 0 (CR0). This includes many arithmetic and logical instructions.

The common pattern implemented by all record form builders is:

- After computing the instruction result, invoke:

```cpp
emitRecordFormCompare(ctx);
```

- This helper checks for the '.' suffix and emits:

```cpp
cr0.compare<int32_t>(result.s32, 0, XER);
```

which updates the CR0 bits:

| Bit | Meaning           |
|------|-------------------|
| LT   | result < 0        |
| GT   | result > 0        |
| EQ   | result == 0       |
| SO   | Summary overflow (from XER.SO) |

This centralized approach ensures condition flags are correctly managed across all builders.

**Sources:** [src/codegen/builders/helpers.h:63-84]()

---

## Comparison Instruction Builders

Comparison instructions (`cmpd`, `cmpdi`, `cmpld`, `cmplwi`, etc.) set CR fields based on integer register or immediate comparisons.

Two utility helpers are used:

- `emitCompareRegister(ctx, type_name, field)` — emits code comparing two registers.

- `emitCompareImmediate(ctx, type_name, field, sign_extend)` — emits code comparing a register with an immediate.

Comparison builders call these helpers directly to generate code that sets the appropriate CR bits.

Example for signed 64-bit comparison `build_cmpd`:

```cpp
bool build_cmpd(BuilderContext& ctx) {
  emitCompareRegister(ctx, "int64_t", "s64");
  return true;
}
```

**Sources:** [src/codegen/builders/comparison.cpp:20-71](), [src/codegen/builders/helpers.h:130-169]()

---

## Summary Diagram: PowerPC Integer Arithmetic & Logical Instruction Processing Flow

```mermaid
graph TD
  PPC_INS["PowerPC Instruction (PPC_INST_*)"]
  DISPATCH["Instruction Dispatch Table\n(src/codegen/instruction_dispatch.cpp)"]
  BUILDER["Builder Function\n(build_<instruction>)\n(src/codegen/builders/*.cpp)"]
  CTX["BuilderContext (ctx)"]
  REG_ACCESS["Register Accessors\n(ctx.r(), ctx.cr(), ctx.xer(), etc.)\n(src/codegen/builders/context.cpp)"]
  EMIT_CODE["Emit C++ Code\n(e.g., ctx.rD.u64 = ctx.rA.u64 + ctx.rB.u64;)\n(src/codegen/builders/arithmetic.cpp, logical.cpp)"]
  CR0_UPDATE["Record Form CR0 Update\nvia emitRecordFormCompare()\n(src/codegen/builders/helpers.h)"]

  PPC_INS --> DISPATCH
  DISPATCH --> BUILDER
  BUILDER --> CTX
  CTX --> REG_ACCESS
  BUILDER --> EMIT_CODE
  BUILDER --> CR0_UPDATE
```

This diagram illustrates the mapping from a PowerPC instruction through the dispatch system into a builder, which uses `BuilderContext` to access registers and emit the corresponding C++ code that maintains PPC semantics and condition register updates.

---

# References

- `src/codegen/instruction_dispatch.cpp` [24-105]()
- `src/codegen/builders.h` [40-150]()
- `src/codegen/builders/arithmetic.cpp` [1-180]()
- `src/codegen/builders/logical.cpp` [1-175]()
- `src/codegen/builders/helpers.h` [22-84]()
- `src/codegen/builders/comparison.cpp` [20-71]()

---

This completes the detailed technical overview for the Arithmetic & Logical Builders in the ReXGlue SDK code generation pipeline.

---

# Page: Floating Point & Vector Builders

# Floating Point & Vector Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ppc/altivec_instructions.pdf](docs/ppc/altivec_instructions.pdf)
- [docs/ppc/core_instructions.pdf](docs/ppc/core_instructions.pdf)
- [docs/ppc/vmx128.txt](docs/ppc/vmx128.txt)
- [src/codegen/builders.h](src/codegen/builders.h)
- [src/codegen/builders/arithmetic.cpp](src/codegen/builders/arithmetic.cpp)
- [src/codegen/builders/comparison.cpp](src/codegen/builders/comparison.cpp)
- [src/codegen/builders/control_flow.cpp](src/codegen/builders/control_flow.cpp)
- [src/codegen/builders/floating_point.cpp](src/codegen/builders/floating_point.cpp)
- [src/codegen/builders/helpers.h](src/codegen/builders/helpers.h)
- [src/codegen/builders/logical.cpp](src/codegen/builders/logical.cpp)
- [src/codegen/builders/memory.cpp](src/codegen/builders/memory.cpp)
- [src/codegen/builders/system.cpp](src/codegen/builders/system.cpp)
- [src/codegen/builders/vector.cpp](src/codegen/builders/vector.cpp)
- [src/codegen/instruction_dispatch.cpp](src/codegen/instruction_dispatch.cpp)

</details>



## Purpose and Scope

This page documents the **floating point and vector instruction builders** responsible for translating PowerPC floating-point (`fp`) and VMX128 SIMD instructions into portable C++ code using SIMD intrinsics via the [simde](https://github.com/simd-everywhere/simde) library. It details core builders such as `build_fadd`, `build_fmadd`, and `build_vaddfp`, the use of specialized lookup tables like `FrsqrteLUT` for reciprocal square root estimates, management of the CSR flush mode for floating point and vector instructions, and tables like `VectorMaskL`/`VectorMaskR` supporting vector boolean masking.

This page covers implementation details, data flow through the recompilation pipeline, key functions, and architectural interactions.

Related Pages:
- [Memory & Load/Store Builders](src/codegen/builders/memory.cpp)
- [Control Flow & Branch Builders](src/codegen/builders/control_flow.cpp)
- [Arithmetic & Logical Builders](src/codegen/builders/arithmetic.cpp)
- [Instruction Dispatch System](src/codegen/instruction_dispatch.cpp)

---

## System Architecture

### Integration within the Static Recompilation Pipeline

The floating point and vector instruction builders are invoked by the core dispatch system when encountering PPC instructions related to scalar floating point or vector (VMX128) operations. The dispatch employs an opcode-to-builder mapping which binds each PowerPC instruction to its corresponding builder function receiving a `BuilderContext` parameter. This context encapsulates the current instruction, emitting streams, and relevant runtime state such as the current CSR (Control/Status Register) flush mode.

```mermaid
graph TB
    subgraph "Instruction Dispatch"
        Dispatch["DispatchInstruction()<br/>src/codegen/builders.h:25"]
        Table["Static Dispatch Table<br/>src/codegen/instruction_dispatch.cpp:26-198"]
    end

    subgraph "Builder Context"
        BuilderCtx["BuilderContext<br/>src/codegen/builders/builder_context.h:28-160"]
        Locals["RecompilerLocalVariables<br/>src/codegen/builders/builder_context.h:28-55"]
        CSRState["CSRState (enum class)<br/>src/codegen/builders/builder_context.h:57-68"]
        EmitCtx["EmitContext (code emission utilities)<br/>src/codegen/builders/builder_context.cpp"]
    end

    subgraph "Floating Point Builders"
        FPSign["build_fabs, build_fneg, build_fnabs<br/>src/codegen/builders/floating_point.cpp:21-40"]
        FPArith["build_fadd, build_fmul, build_fdiv, build_fsub<br/>src/codegen/builders/floating_point.cpp:128-186"]
        FPConv["build_fcfid, build_fctid, build_fctidz<br/>src/codegen/builders/floating_point.cpp:52-75"]
        FPFMA["build_fmadd, build_fmsub, build_fnmadd<br/>src/codegen/builders/floating_point.cpp"]
    end

    subgraph "Vector Builders"
        VecFP["build_vaddfp, build_vmulfp128, build_vmaddfp, build_vnmsubfp<br/>src/codegen/builders/vector.cpp:75-114"]
        VecDotProd["build_vmsum3fp128, build_vdotfp128<br/>src/codegen/builders/vector.cpp"]
        VecMaskTables["VectorMaskL / VectorMaskR lookup tables<br/>src/codegen/builders/vector.cpp"]
        FrsqrteLUT["FrsqrteLUT Lookup Table<br/>src/codegen/builders/vector.cpp"]
    end

    subgraph "Helpers & Modes"
        FlushMode["emit_set_flush_mode() — manages CSRState flush mode<br/>src/codegen/builders/context.cpp:302-311"]
        RecordForm["Helpers: isRecordForm(), emitRecordFormCompare() for '.' instructions<br/>src/codegen/builders/helpers.h:63-84"]
    end
    
    subgraph "Output"
        CppCode["Generated C++ Code using simde SIMD intrinsics"]
    end

    Dispatch --> Table
    Table --> BuilderCtx

    BuilderCtx --> CSRState
    BuilderCtx --> Locals
    BuilderCtx --> EmitCtx

    BuilderCtx --> FPSign
    BuilderCtx --> FPArith
    BuilderCtx --> FPConv
    BuilderCtx --> FPFMA

    BuilderCtx --> VecFP
    BuilderCtx --> VecDotProd
    BuilderCtx --> VecMaskTables
    BuilderCtx --> FrsqrteLUT

    FPSign --> FlushMode
    FPArith --> FlushMode
    FPFMA --> FlushMode
    VecFP --> FlushMode

    FlushMode --> CppCode
    RecordForm --> CppCode
```

**Sources:**  
[src/codegen/instruction_dispatch.cpp:26-198](),  
[src/codegen/builders/builder_context.h:28-160](),  
[src/codegen/builders/floating_point.cpp:21-190](),  
[src/codegen/builders/vector.cpp:1-141](),  
[src/codegen/builders/context.cpp:302-311](),  
[src/codegen/builders/helpers.h:63-84]()

---

## Floating Point Builders

### Overview

Floating point builders translate PowerPC scalar floating-point instructions into portable C++ floating point arithmetic or conversion code. They access the instruction operands from the `BuilderContext` and emit corresponding C++ expressions involving double-precision (`f64`) or single-precision (`f32`) floating-point member access to registers.

Builders like `build_fadd`, `build_fmul`, and `build_fdiv` perform straightforward C++ arithmetic expressions, while others like `build_fctid` or `build_fctidz` handle corner cases like NaN and bounds checks.

Builders consistently invoke `emit_set_flush_mode(false)` early to set CSR flush mode to **FPU mode**, which disables flush-to-zero. This preserves denormals during scalar FP operations, matching PPC FP semantics.

Example: `build_fadd` emits the addition pattern:

```cpp
ctx.emit_set_flush_mode(false);
ctx.println("\t{}.f64 = {}.f64 + {}.f64;", ctx.f(ctx.insn.operands[0]),
            ctx.f(ctx.insn.operands[1]), ctx.f(ctx.insn.operands[2]));
```

### Floating Point Categories

| Category           | Example Functions                                 | Typical PPC Instructions           |
|--------------------|-------------------------------------------------|----------------------------------|
| Sign Manipulation   | `build_fabs`, `build_fneg`, `build_fnabs`         | `fabs`, `fneg`, `fnabs`            |
| Move & Conversion   | `build_fmr`, `build_fcfid`, `build_fctid`, `build_fctidz` | `fmr`, `fcfid`, `fctid`, `fctidz` |
| Comparison         | `build_fcmpu`, `build_fcmpo`                       | `fcmpu`, `fcmpo`                   |
| Basic Arithmetic    | `build_fadd`, `build_fsub`, `build_fmul`, `build_fdiv` | `fadd`, `fsub`, `fmul`, `fdiv`     |
| Fused Multiply-Add | `build_fmadd`, `build_fmsub`, `build_fnmadd`        | `fmadd`, `fmsub`, `fnmadd`         |

### CSR Flush Mode Management for Floating Point

The `BuilderContext` tracks CSR flush mode using an enum class:

```cpp
enum class CSRState {
  Unknown,   // Initial or after function call; uncertain state
  FPU,       // Flush-to-zero disabled (denormals preserved)
  VMX        // Flush-to-zero enabled (for vector instructions)
};
```

- Scalar FP instructions set flush mode to FPU mode (`emit_set_flush_mode(false)`).
- The state machine avoids redundant CSR changes by emitting mode switch code only when the mode really changes.

The CSR flush mode state transitions:

```mermaid
stateDiagram-v2
    [*] --> Unknown : Function start
    Unknown --> FPU : set_flush_mode(false) (conditional emit)
    Unknown --> VMX : set_flush_mode(true) (conditional emit)
    FPU --> VMX : set_flush_mode(true) (emit mode change)
    VMX --> FPU : set_flush_mode(false) (emit mode change)
    FPU --> Unknown: after function call (CSRs may be modified)
    VMX --> Unknown: after function call (CSRs may be modified)
    FPU --> FPU : no emit (already in FPU)
    VMX --> VMX : no emit (already in VMX)
```

This flush mode management optimizes for minimal CSR state instructions in generated code, improving runtime performance and correctness.

### Conversion and Special Cases

Builders for conversions add explicit handling of floating-point edge cases to match PPC semantics:

- `build_fctid` handles NaN inputs by returning `0x8000000000000000ULL` and clamps to `LLONG_MAX`.
- `build_fctiwz` similarly manages single-precision integer conversion with truncation and saturation.
- `build_frsp` forces rounding to single precision by casting to `float` and back to `double`.

---

## Vector Builders

### Overview of VMX128 Vector ISA

The Xbox 360’s VMX128 extension expands the PowerPC vector unit from 32 to 128 vector registers (`v0` through `v127`). These vectors are 16-byte wide and are used heavily in graphics and multimedia code. 

The builders translate VMX128 instructions into calls to the simde library, which provides portable SIMD intrinsics abstraction over x86 SSE and other architectures.

### Core Vector Floating Point Builders

Builders such as `build_vaddfp`, `build_vmulfp128`, `build_vmaddfp`, and `build_vnmsubfp` emit C++ code utilizing simde’s SSE intrinsics:

- They call `emit_set_flush_mode(true)` to set the CSR flush mode to **VMX mode**, enabling flush-to-zero for denormals in vector FP.
- Unary and binary vector operators are emitted using helper methods in `BuilderContext`.

Example `build_vaddfp` use:

```cpp
bool build_vaddfp(BuilderContext& ctx) {
  ctx.emit_set_flush_mode(true);
  ctx.emit_vec_fp_binary("add"); // emits simde_mm_add_ps for vectors
  return true;
}
```

The `build_vmaddfp` builder emits a fused multiply-add pattern:

```cpp
ctx.emit_set_flush_mode(true);
ctx.println(
    "\tsimde_mm_store_ps({}.f32, simde_mm_add_ps(simde_mm_mul_ps(simde_mm_load_ps({}.f32), "
    "simde_mm_load_ps({}.f32)), simde_mm_load_ps({}.f32)));",
    ctx.v(ctx.insn.operands[0]), ctx.v(ctx.insn.operands[1]), ctx.v(ctx.insn.operands[2]),
    ctx.v(ctx.insn.operands[3]));
```

### Vector Mask Lookup Tables

The VMX128 instruction set sometimes requires lookup tables for boolean masks in vector operations:

- `VectorMaskL` and `VectorMaskR` are precomputed lookup tables mapping bit indices to masks.
- These masks are used in instructions controlling lane-wise operations or boolean selections.

These tables help generate fast constant masks without runtime computation.

### FrsqrteLUT: Reciprocal Square Root Estimate LUT

The reciprocal square root estimate (`frsqrte`) instruction is used to rapidly approximate 1/sqrt(x) in PPC vector code.

- `FrsqrteLUT` is a lookup table used by builders emulating this instruction to produce hardware-accurate approximations.
- This LUT is incorporated into generated code or runtime data.

### Special Vector Instruction Builders: Dot Product

VMX128 supports specialized 3- and 4-element vector dot product instructions.

- Masks control which elements to multiply and where to store the results in the destination vector.
- For example, mask `0xEF` encodes multiplication of elements `y, z, w` with a broadcast of the result.
- The builder emits `simde_mm_dp_ps` calls with appropriate masks.

Example excerpt for 3-element dot product builder:

```cpp
// 0xEF mask: dot product of y,z,w elements, broadcast result
simde_mm_store_ps(vD.f32, simde_mm_dp_ps(simde_mm_load_ps(vA.f32), simde_mm_load_ps(vB.f32), 0xEF));
```

This masking matches the VMX128 bit mappings and simde intrinsic semantics.

### CSR Flush Mode for Vector Instructions

VMX128 vector builders set flush mode to **true** (VMX mode), differing from scalar FP builders. This ensures vector FP behavior matches PPC hardware by enabling flush-to-zero (denormals flushed):

```cpp
ctx.emit_set_flush_mode(true);
```

---

## Implementation Patterns and Helpers

### Record Form Detection for Vector Compare Instructions

Some PPC instructions have "record" forms, indicated by a `.` suffix (e.g., `vmaxfp.`), which cause them to update condition register bits (typically CR6).

- The helper `isRecordForm(const ppc_insn& insn)` checks if the opcode contains a '.' (indicating record form).
- `emitRecordFormCompare(BuilderContext&)` emits condition register update code when applicable.
- This pattern is important in vector comparisons where flags are set based on element-wise results.

### Helper Methods for Code Emission

Common builder helper methods in `BuilderContext` and helpers.h include:

| Helper                         | Purpose                                             |
|-----------------------------|--------------------------------------------------|
| `emit_set_flush_mode(bool vmx_mode)` | Emits code to set CSR flush-to-zero mode, skipping if unchanged |
| `emit_vec_fp_binary(string op)` | Emits vector floating point binary operation (add, sub, mul, etc.) via simde intrinsics |
| `emit_vec_fp_unary_expr(string expr)` | Emits a unary vector floating point expression |
| `isRecordForm(insn)`             | Checks if an instruction is a record form (ends with '.') for condition register updates |
| `emitRecordFormCompare(ctx)`     | Emits C++ code to update CR6 condition register on record form vector compares |

These helpers abstract common patterns simplifying individual builder functions.

---

## SIMD Constants Reference

The vector builder code makes use of key hard-coded constants reflecting IEEE 754 encoding and SSE semantics:

| Constant    | Value       | Semantic Meaning                                       | Reference Lines          |
|-------------|-------------|-------------------------------------------------------|-------------------------|
| `0x80000000`| Sign bit mask | IEEE 754 sign bit for 32-bit floating point          | vector.cpp:44           |
| `0x7F800000`| Exponent mask | IEEE 754 exponent bits for 32-bit floating point     | vector.cpp:48           |
| `0x40400000`| Encoding for 3.0f| D3D NormShort encoding bias (used in vector ops)   | vector.cpp:51           |
| `0xEF`      | Dot product mask | Vector dot product mask for y,z,w elements with broadcast | vector.cpp:39            |
| `0xFF`      | Dot product mask | Full 4-element dot product mask broadcast            | vector.cpp:41           |
| `0x7C00`    | Half-float exponent mask | FP16 exponent bits for half to single conversion | vector.cpp:54           |

These constants support efficient generation of vector intrinsics without runtime bit manipulations.

---

## Summary

This page has detailed the floating point and vector instruction builders in the ReXGlue SDK static recompilation framework. We covered:

- Scalar floating-point instruction builders that emit C++ arithmetic/conversion code with precise CSR flush mode control.
- VMX128 vector builders leveraging simde SIMD intrinsics to implement vector arithmetic, fused multiply-add, reciprocal square root estimates, and dot products.
- CSR flush mode management via `BuilderContext` to switch between scalar FPU and vector VMX floating point modes, optimizing generated code.
- Lookup tables (`VectorMaskL`, `VectorMaskR`, `FrsqrteLUT`) and special handling for vector boolean masks and scalar approximations.
- Common builder helpers for record form detection and condition register updates.

Together, these builders implement the PPC floating point and VMX128 instruction semantics in a portable, optimized manner using portable SIMD intrinsics in the generated C++ code.

---

## References to Code Locations

| Topic                                    | File & Lines                                      |
|------------------------------------------|--------------------------------------------------|
| Instruction dispatch table (FP & vector) | `src/codegen/instruction_dispatch.cpp:26-198`    |
| Floating point instruction builders      | `src/codegen/builders/floating_point.cpp:21-190` |
| Vector instruction builders and utilities | `src/codegen/builders/vector.cpp:1-141`           |
| BuilderContext and CSR flush mode state  | `src/codegen/builders/builder_context.h:28-160`  |
| CSR flush mode emission                   | `src/codegen/builders/context.cpp:302-311`        |
| Helpers (record form detection, CR ops) | `src/codegen/builders/helpers.h:63-84`            |

**Sources:**  
[src/codegen/instruction_dispatch.cpp:26-198](),  
[src/codegen/builders/builder_context.h:28-160](),  
[src/codegen/builders/floating_point.cpp:21-190](),  
[src/codegen/builders/vector.cpp:1-141](),  
[src/codegen/builders/context.cpp:302-311](),  
[src/codegen/builders/helpers.h:63-84]()

---

# Page: Code Emission & Output Generation

# Code Emission & Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/embed_templates.cmake](cmake/embed_templates.cmake)
- [include/rex/codegen/codegen.h](include/rex/codegen/codegen.h)
- [include/rex/codegen/codegen_writer.h](include/rex/codegen/codegen_writer.h)
- [include/rex/codegen/config.h](include/rex/codegen/config.h)
- [include/rex/codegen/project_recompiler.h](include/rex/codegen/project_recompiler.h)
- [include/rex/codegen/template_registry.h](include/rex/codegen/template_registry.h)
- [resources/templates/codegen/_indirect_call.inja](resources/templates/codegen/_indirect_call.inja)
- [resources/templates/codegen/module_registry_cpp.inja](resources/templates/codegen/module_registry_cpp.inja)
- [src/codegen/codegen.cpp](src/codegen/codegen.cpp)
- [src/codegen/codegen_context.cpp](src/codegen/codegen_context.cpp)
- [src/codegen/codegen_flags.cpp](src/codegen/codegen_flags.cpp)
- [src/codegen/codegen_flags.h](src/codegen/codegen_flags.h)
- [src/codegen/codegen_writer.cpp](src/codegen/codegen_writer.cpp)
- [src/codegen/config.cpp](src/codegen/config.cpp)
- [src/codegen/template_registry.cpp](src/codegen/template_registry.cpp)
- [src/codegen/template_registry_internal.h](src/codegen/template_registry_internal.h)
- [src/core/perf/counter.cpp](src/core/perf/counter.cpp)

</details>



This page covers how the code generation pipeline produces C++ source code from decoded PowerPC instructions. Topics include the `CodegenWriter` system, the `TemplateRegistry` for output file generation, and the `inja` templating system used to bridge binary analysis data into buildable C++ projects. It also explains local variable optimization flags and the overall integration of code emission into the SDK's output files.

---

## Output Orchestration

The code emission phase is orchestrated by the `CodegenPipeline` class, which drives the flow from analysis to generating source outputs. After completing the function and binary analysis phases, the pipeline invokes the codegen writer to produce C++ files suitable for recompilation.

### CodegenPipeline Code Emission Flow

The key entry points in the pipeline for code emission are:

- `CodegenPipeline::Run(bool force)`: Initiates the entire generation process by running analysis and then output generation.
- `CodegenPipeline::RunWrite(bool force)`: Calls the main writer logic to emit files.

These call into:

- `CodegenWriter::write()`: The main method which orchestrates file generation, validation, and cleanup.
- `CodegenWriter::FlushPendingWrites()`: Ensures all buffered writes are persisted to disk.

```mermaid
graph TD
    subgraph "Pipeline Entry"
        CP_Run["CodegenPipeline::Run() [src/codegen/codegen.cpp:69-75]"]
        CP_Write["CodegenPipeline::RunWrite() [src/codegen/codegen.cpp:85-90]"]
    end

    subgraph "CodegenWriter Implementation"
        CW_Write["CodegenWriter::write() [src/codegen/codegen_writer.cpp:139-491]"]
        CW_Flush["CodegenWriter::FlushPendingWrites() [src/codegen/codegen_writer.cpp:477-489]"]
    end

    subgraph "Template System"
        TR_Render["TemplateRegistry::render() [src/codegen/template_registry.cpp:155-175]"]
        InjaEnv["inja::Environment [src/codegen/template_registry.cpp:40-81]"]
    end

    CP_Run --> CP_Write
    CP_Write --> CW_Write
    CW_Write --> TR_Render
    TR_Render --> InjaEnv
    CW_Write --> CW_Flush
```

The `CodegenPipeline` collects the analyzed function graph and invokes `CodegenWriter` to emit files in a well-structured project directory, clearing previous outputs to prevent stale files.

Sources: [src/codegen/codegen.cpp:69-90](), [src/codegen/codegen_writer.cpp:139-384]()

---

## CodegenWriter: Implementation Details

`CodegenWriter` encapsulates the logic to render output C++ source files, organize them into a project layout, and apply project-specific configuration flags. It uses the analyzed `FunctionGraph`, the overall `CodegenContext`, and the project `RecompilerConfig`.

### Key responsibilities of `CodegenWriter::write()`:

1. **Validation:** Blocks output if validation errors exist, unless overridden by a force flag.
2. **Output directory management:** Creates the output directory and removes old generated files matching known patterns (e.g., `.cpp`, `.h`, `.cmake` files with the project prefix).
3. **Function list construction:** Collects and sorts functions by base address from the `FunctionGraph`.
4. **Rexcrt function mapping:** Renames known runtime CRT functions to `rexcrt_` prefixed names and maps them for use in templates.
5. **Template registry loading:** Loads embedded templates and applies any user overrides from a configured template directory.
6. **JSON template data generation:** Builds a comprehensive JSON object including project info, functions, code base/ranges, and special config flags.
7. **Template rendering:** Invokes `TemplateRegistry` to generate key output files from templates (e.g., `{project}_init.h`, `{project}_init.cpp`, `sources.cmake`, etc).
8. **Individual function code emission:** For each function, generates a C++ source file using corresponding templates.
9. **File flushing:** Writes all buffered outputs to disk.

### Local Variable Optimization Flags

The output generation respects several configuration flags controlling how CPU registers are treated for local calculation:

- `skipLr`
- `ctrAsLocalVariable`
- `xerAsLocalVariable`
- `reservedRegisterAsLocalVariable`
- `skipMsr`
- `crRegistersAsLocalVariables`
- `nonArgumentRegistersAsLocalVariables`
- `nonVolatileRegistersAsLocalVariables`

These flags influence how the generated C++ source accesses and caches PPC registers to optimize performance and readability by localizing certain registers or skipping redundant saves/restores.

### Internal Data Flow

The main JSON template data is constructed by the internal function `buildTemplateData()` which collects from the context:

- Executable sections and calculates code address ranges.
- Function metadata with names, addresses, and import/rexcrt flags.
- Configuration flags reflecting optimization choices.

The `TemplateRegistry` renders these JSON data objects into source files via embedded or overridden `inja` templates.

Sources: [src/codegen/codegen_writer.cpp:12-110](), [src/codegen/codegen_writer.cpp:139-384](), [src/codegen/codegen_flags.h]()

---

## Template Registry System

The `TemplateRegistry` class manages the `inja` templating engine to generate source files from JSON data. It provides facilities to embed default templates in the SDK binary and load override templates from disk.

### Storage and Lookup

- Default templates are embedded at build-time via the CMake script `embed_templates.cmake`, which converts `.inja` files under `resources/templates/` into C++ header string literals embedded in the binary [cmake/embed_templates.cmake:1-58]().

- At runtime, `TemplateRegistry::Impl` holds:
  - an `inja::Environment` instance with custom callbacks for SDK-specific syntax.
  - lookup maps for embedded templates and loaded override templates.
  - a parsed template cache to avoid re-parsing templates on each render.

- When rendering a template by canonical ID, the registry first checks overrides, then cached parsed templates, and finally embedded defaults.

### Custom Callbacks in `inja::Environment`

- **`cmake_var`**: wraps a variable name with `${}`, simplifying CMake integration.
- **`hex`**: formats integers into uppercase `0x`-prefixed hex strings.

### Template Includes Resolution

- Include directives in templates (e.g., `{% include "<template_id>" %}`) are resolved by looking up embedded templates by canonical IDs, ignoring `.inja` extension.
- Overrides cannot introduce new template IDs; they must match existing embedded templates, preventing runaway template resolution.

```mermaid
graph LR
    subgraph "Template Storage"
        ET["Embedded Templates<br/>(compiled header strings)"]
        OV["Filesystem Overrides<br/>(optional .inja override files)"]
    end

    subgraph "TemplateRegistry Implementation [src/codegen/template_registry.cpp]"
        Impl["TemplateRegistry::Impl"]
        Env["inja::Environment"]
        Cache["parsedCache_"]
        Overrides["overrides_"]
        Embedded["embedded_"]
    end

    ET --> Embedded
    OV --> Overrides
    Embedded --> Impl
    Overrides --> Impl
    Impl --> Env
    Env --> Cache
```

Sources: [src/codegen/template_registry.cpp:1-181](), [cmake/embed_templates.cmake:1-58]()

---

## Inja Templating and Output Files

The templating system uses the JSON data to fill out C++ source and header files, structuring output for integration with the SDK build.

### Core Generated Files

- **`{project}_init.h`**: Contains configuration macros, image base/range definitions, and compile-time flags about local variable optimizations [resources/templates/codegen/init_h.inja:1-8]().
- **`{project}_init.cpp`**: Defines `PPCImageInfo` and `PPCFuncMappings` arrays mapping guest function addresses to generated C++ functions. If DLL modules are present, a registration function for those modules is declared [resources/templates/codegen/init_cpp.inja:1-25]().
- **`sources.cmake`**: Lists all generated `.cpp` source files to be compiled by the build system, including per-function files, init files, and optionally DLL module files [resources/templates/codegen/sources_cmake.inja:1-11]().
- **Per-function `.cpp` files**: Individual source files for each discovered function are emitted from templates named after their function names.

### Indirect Call Handling

A dedicated inja template (`codegen/_indirect_call.inja`) provides the indirect call dispatch mechanism used by the runtime. This code implements:

- `REX_LOOKUP_FUNC`: Efficiently checks if an address lies within the current compiled module and computes the function index.
- `REX_CALL_INDIRECT_FUNC`: Performs a fast in-module indirect dispatch and falls back to cross-module resolution if needed.

This approach provides efficient jump table and indirect branch support in the recompiled code.

Sources: Templates and their usage can be referenced at [resources/templates/](resources/templates/) and the invocation in [src/codegen/codegen_writer.cpp:139-384]().

---

## Data Flow from Natural Language Concepts to Code Entities

### Diagram: High-Level System Overview Linking Concepts to Code

This diagram illustrates how natural language descriptions of the static recompilation process correspond to precise code entities managing code emission and output generation.

```mermaid
graph TD
    NL1["Static Recompilation of Xbox 360 binary"]
    NL2["FunctionGraph: ordered & resolved functions"]
    NL3["CodegenWriter: produces C++ source files"]
    NL4["TemplateRegistry: render templates with data"]
    NL5["inja: JSON-based lightweight templating system"]

    CE1["FunctionGraph class\n[src/codegen/function_graph.h]"]
    CE2["CodegenWriter class\n[src/codegen/codegen_writer.cpp]"]
    CE3["TemplateRegistry class\n[src/codegen/template_registry.cpp]"]
    CE4["inja::Environment\n[src/codegen/template_registry.cpp]"]
    CE5["Templates embedded via CMake\n[cmake/embed_templates.cmake]"]

    NL1 --> NL2 --> NL3 --> NL4 --> NL5
    NL2 --> CE1
    NL3 --> CE2
    NL4 --> CE3 --> CE4
    CE4 --> CE5
```

---

### Diagram: Flow of Code Generation with Local Variable Optimization

This diagram maps the flow from configuration flags controlling register usage and local variable optimization, through the builder phases, into the final code generation and emission steps.

```mermaid
graph LR
    ConfigFlags["RecompilerConfig\n(src/codegen/config.h)"]
    Builder["BuilderContext & Builders\n(src/codegen/xxx_builders.cpp)"]
    FunctionGraph["FunctionGraph\n(data structure of functions)"]
    CodegenContext["CodegenContext\n(analysis + config)"]
    CodegenWriter["CodegenWriter::write()\n[emission & file output]"]
    JSONData["JSON template data\n(built by buildTemplateData)"]
    TemplateRegistry["TemplateRegistry::render()"]
    OutputFiles["Generated C++ source files\n(init, functions, cmake, etc.)"]

    ConfigFlags -->|controls| Builder
    Builder -->|emits IR + function graph| FunctionGraph
    CodegenContext --> FunctionGraph
    CodegenContext --> ConfigFlags
    CodegenWriter --> CodegenContext
    CodegenWriter --> JSONData
    JSONData --> TemplateRegistry
    TemplateRegistry --> OutputFiles
```

Sources: [src/codegen/config.h](), [src/codegen/codegen_writer.cpp:139-384](), [src/codegen/template_registry.cpp]()

---

## Summary

The code emission and output generation phase bridges the analysis performed on the Xbox 360 binary and the generation of portable, readable, and optimized C++ source code. The key components are:

- The **`CodegenWriter`** which validates, organizes, and emits source files using the analyzed function graph and configuration.
- The **`TemplateRegistry`** that manages embedded and override inja templates for file generation.
- The **`inja`** templates and custom callbacks that consume JSON data representing analysis results and project configuration to output full C++ projects.
- Local variable optimization flags affecting how registers are synthesized in the output improve performance and maintainability.

This system provides a scalable and extensible foundation for static recompilation within the ReXGlue SDK.

---

# Appendix: Important Source Locations

| Concept                                | File Path & Lines                                         |
|--------------------------------------|----------------------------------------------------------|
| CodegenPipeline main emission flow   | [src/codegen/codegen.cpp:69-90]()                         |
| CodegenWriter main emission function | [src/codegen/codegen_writer.cpp:139-384]()               |
| TemplateRegistry and inja integration| [src/codegen/template_registry.cpp:1-181]()              |
| Embedded templates generation via CMake | [cmake/embed_templates.cmake:1-58]()                  |
| `codegen/init_h.inja` template header| [resources/templates/codegen/init_h.inja:1-8]()         |
| `codegen/init_cpp.inja` template source| [resources/templates/codegen/init_cpp.inja:1-25]()     |
| `codegen/sources_cmake.inja` template| [resources/templates/codegen/sources_cmake.inja:1-11]()  |
| Indirect call dispatch template      | [resources/templates/codegen/_indirect_call.inja]()      |

---

**Page Sources:**  
[src/codegen/codegen.cpp]()  
[src/codegen/codegen_writer.cpp]()  
[src/codegen/template_registry.cpp]()  
[cmake/embed_templates.cmake]()  
[resources/templates/codegen/init_h.inja]()  
[resources/templates/codegen/init_cpp.inja]()  
[resources/templates/codegen/sources_cmake.inja]()  
[resources/templates/codegen/_indirect_call.inja]()

---

# Page: Codegen Configuration

# Codegen Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/codegen/config.h](include/rex/codegen/config.h)
- [include/rex/codegen/manifest.h](include/rex/codegen/manifest.h)
- [include/rex/ppc/func.h](include/rex/ppc/func.h)
- [resources/templates/codegen/dll_targets_cmake.inja](resources/templates/codegen/dll_targets_cmake.inja)
- [resources/templates/codegen/init_h.inja](resources/templates/codegen/init_h.inja)
- [resources/templates/codegen/sources_cmake.inja](resources/templates/codegen/sources_cmake.inja)
- [resources/templates/init/main_cpp.inja](resources/templates/init/main_cpp.inja)
- [resources/templates/init/manifest_toml.inja](resources/templates/init/manifest_toml.inja)
- [resources/templates/init/rexglue_cmake.inja](resources/templates/init/rexglue_cmake.inja)
- [resources/templates/test/ppc_config_h.inja](resources/templates/test/ppc_config_h.inja)
- [resources/templates/test/ppc_test_decls_h.inja](resources/templates/test/ppc_test_decls_h.inja)
- [resources/templates/test/ppc_test_functions_cpp.inja](resources/templates/test/ppc_test_functions_cpp.inja)
- [src/codegen/codegen.cpp](src/codegen/codegen.cpp)
- [src/codegen/codegen_context.cpp](src/codegen/codegen_context.cpp)
- [src/codegen/config.cpp](src/codegen/config.cpp)
- [src/codegen/manifest.cpp](src/codegen/manifest.cpp)
- [src/codegen/project_recompiler.cpp](src/codegen/project_recompiler.cpp)
- [src/rexglue/commands/init_command.h](src/rexglue/commands/init_command.h)

</details>





This page describes the configuration file format, codegen options, and the `RecompilerConfig` system that controls the static recompilation pipeline. It covers the TOML format used for project and binary configuration, recursive includes, `FunctionConfig` and `MidAsmHook` structures for manual function and hook overrides, jump table settings, `rexcrt` CRT function mappings, and validation rules enforced before code generation. Further, it explains the relation to the CLI command `rexglue codegen` and the overall data flow within the codebase.

---

## Overview

The ReXGlue static recompilation pipeline relies on declarative TOML configuration files that specify input Xbox 360 binaries, analysis parameters, output directory structure, and manual overrides for functions, hooks, and CRT mappings.

Key components:

- **`RecompilerConfig`**: Holds all configuration options for recompiling a single binary.
- Recursive TOML includes (_layered config_), with strict include depth limits.
- Keyed tables to configure `functions`, `switch_tables`, `mid_asm_hooks`, `rexcrt` mappings, and additional hints.
- Strict validation of configuration for alignment, field consistency, and required fields.
- Integration with CLI commands to drive the full code generation process.

This page details data structures, config parsing and merging rules, validation, and how these configs map to runtime data structures.

**Sources:**  
[include/rex/codegen/config.h:24-157]()  
[src/codegen/config.cpp:20-175]()  
[src/codegen/codegen_context.cpp:25-82]()  
[src/codegen/codegen.cpp:20-92]()  
[src/codegen/project_recompiler.cpp:30-180]()

---

## RecompilerConfig TOML Format and Loading

### Recursive Includes and Merge Semantics

- Config files can contain an `includes` array of relative paths to other TOML files.
- Included files are loaded recursively, resolving paths relative to the including file.
- A maximum include depth of 32 prevents excessive recursion or cycles.
- On merging multiple TOML configs:
  - **Scalars** (e.g. strings, bools, integers): last occurrence overrides earlier ones.
  - **Keyed tables** (e.g. `[functions]`, `[rexcrt]`): merged additively with last-wins keys.
  - **Arrays and sets**: additive; special arrays like exception handler hints are deduplicated.
- Override logging: when scalar values are overridden, debug-level logs trace which keys were overridden and from what to what.

### Key Scalar and Section Fields

- **Root-level scalars:**

| Key                  | Type    | Description                                      |
|----------------------|---------|------------------------------------------------|
| `project_name`       | string  | Project identifier, used for naming output.    |
| `file_path`          | string  | Path to the binary input (XEX or ELF file).    |
| `out_directory_path` | string  | Directory path where generated code is output. |
| `template_dir`       | string  | Optional: override directory for the inja templates.|

- **Boolean flags** for codegen behavior:

  - `skip_lr`: skip saving/restoring link register.
  - `skip_msr`: skip MSR register management.
  - `ctr_as_local`: local variable for CTR register.
  - `xer_as_local`: local variable for XER register.
  - `reserved_as_local`: local for reserved registers.
  - `cr_as_local`: local variables for CR fields.
  - `non_argument_as_local`: locals for non-argument registers.
  - `non_volatile_as_local`: locals for non-volatile registers.
  - `generate_exception_handlers`: emit MSVC SEH wrappers.

- **[analysis] section:**

| Key                   | Type    | Description                                          |
|-----------------------|---------|-----------------------------------------------------|
| `max_jump_extension`  | uint32  | Max bytes to extend a function for jump targets.    |
| `data_region_threshold` | uint32 | Number of invalid instructions to mark data regions.|
| `large_function_threshold` | uint32 | Threshold (bytes) to warn about large functions. |

- **`is_dll`** (optional boolean): override DLL module status flag.

---

### Example TOML snippet

```toml
project_name = "MyGameRecomp"
file_path = "bin/game.xex"
out_directory_path = "build/generated"
skip_lr = true

[analysis]
max_jump_extension = 65536
data_region_threshold = 16
```

---

### Loading Process

- Use `RecompilerConfig::Load(const std::string_view& configFilePath)` to load a config file.
- It parses the file with toml++, processes includes recursively, and merges data.
- Merge operations log overriding of values at debug level.
- Errors or malformed entries abort the load, returning false.
- `LoadFromTable` overload supports loading from a parsed TOML table and a base directory for relative includes.

**Sources:**  
[src/codegen/config.cpp:30-175]()  
[include/rex/codegen/config.h:79-164]()

---

## FunctionConfig: Manual Function and Chunk Overrides

### Purpose

Allows fine-grained overrides of discovered functions or chunks:

- Specify explicit sizes or end addresses.
- Provide custom symbol names to replace autogenerated `sub_XXXXXXXX`.
- Mark chunks (discontinuous code segments) linked to a parent function.
- Specify `shareRegisters` to control register sharing for MSVC SEH funclets.

### Structure

```cpp
struct FunctionConfig {
  uint32_t size = 0;      // size in bytes (mutually exclusive with end)
  uint32_t end = 0;       // exclusive end address (mutually exclusive with size)
  std::string name;       // symbol name (empty = autogenerated)
  uint32_t parent = 0;    // parent func address; zero if top-level
  bool shareRegisters = false; // non-volatile register sharing for SEH funclets

  uint32_t getSize(uint32_t address) const;
  bool isChunk() const;
};
```

### Example usage in TOML:

```toml
[functions]
"0x82001000" = { name = "MainRoutine", size = 768 }
"0x82001200" = { parent = 0x82001000, end = 0x82001300, shareRegisters = true }
```

Here, `0x82001200` is a chunk of the `MainRoutine` function.

**Sources:**  
[include/rex/codegen/config.h:44-62]()  
[src/codegen/config.cpp:177-220]()

---

## MidAsmHook: Inline Assembly Hook Injection

### Concept

`MidAsmHook` enables injection of custom C++ hooks at specific guest instruction addresses. This allows patching or influencing recompiled code mid-function.

### Structure

```cpp
struct MidAsmHook {
  std::string name;                    // Hook function name (C++ callable)
  std::vector<std::string> registers; // Registers to pass (e.g., "r3", "r4")

  bool ret = false;                    // Hook returns to caller early
  bool returnOnTrue = false;           // Return early if hook returns true
  bool returnOnFalse = false;          // Return early if hook returns false

  uint32_t jumpAddress = 0;            // Jump to this address after hook (optional)
  uint32_t jumpAddressOnTrue = 0;     // Jump addr if hook returns true
  uint32_t jumpAddressOnFalse = 0;    // Jump addr if hook returns false

  bool afterInstruction = false;      // If true, run hook after instruction else before
};
```

### Usage

Configured per address in `mid_asm_hooks` table in TOML, allowing codegen to invoke custom callbacks with specified registers in scope.

### Example TOML snippet

```toml
[mid_asm_hooks]
"0x82002000" = { name = "MyHook", registers = ["r3", "r4"], returnOnTrue = true }
```

This injects a call to `MyHook` at `0x82002000` passing `r3` and `r4`.

**Sources:**  
[include/rex/codegen/config.h:28-41]()  
[src/codegen/config.cpp:575-590]()

---

## Jump Table Configuration

### Purpose

Manually specify or override discovered jump tables (switch-case branch tables) used in control flow analysis.

### Data Structure

- Uses `JumpTable` type defined in `function_graph.h`, which includes fields like base address, count, stride, and type.
- Stored in `RecompilerConfig::switchTables` keyed by guest addresses.
- In TOML, jump tables keyed by hex guest addresses allow specifying overrides.

### Example TOML snippet (schematic)

```toml
[switch_tables]
"0x82003000" = { base = 0x82003000, count = 10, stride = 4, type = "jump" }
```

This configures a jump table manually for `0x82003000`.

**Sources:**  
[include/rex/codegen/config.h:112-113]()  
[src/codegen/config.cpp:580-590]()

---

## rexcrt Mappings: Mapping Guest Functions to CRT Implementations

### Purpose

Allows manual mapping of guest functions to known CRT implementations in the recompiler runtime.

- Defines a map from function name strings (e.g. `"CreateFileA"`) to guest binary addresses.
- These enable codegen to generate symbolic `rexcrt_` calls resolving to native faster implementations.

### TOML Format

- Under `[rexcrt]` table, each function name maps to a hex address.

Example:

```toml
[rexcrt]
CreateFileA = 0x8248B780
malloc = 0x82700000
```

### Usage

Codegen uses `rexcrtFunctions` map to identify and replace calls with calls to internal CRT functions where possible.

**Sources:**  
[include/rex/codegen/config.h:118-121]()  
[src/codegen/config.cpp:157-181]()

---

## Validation Rules

`RecompilerConfig::Validate()` performs sanity checks:

- Required fields `projectName`, `filePath` must be set and non-empty.
- Function addresses and sizes must be 4-byte aligned.
- `FunctionConfig` entries cannot specify both `size` and `end` simultaneously.
- Flags and numeric thresholds must be within acceptable ranges.
- Cross-check overlapping or conflicting function ranges.
- Reports warnings for non-fatal issues, errors block code generation.
- Validation runs before codegen phases to ensure robustness.

Validation results are returned as a struct containing `valid` flag, and lists of warnings and errors.

**Sources:**  
[include/rex/codegen/config.h:140-157]()  
[src/codegen/config.cpp:395-450]()

---

## Codegen Pipeline and Configuration Interaction

### Process Flow

The configuration drives a pipeline via CLI command `rexglue codegen <manifest.toml>`:

```mermaid
sequenceDiagram
    participant CLI as "rexglue CLI"
    participant MAN as "ManifestConfig"
    participant PROJ as "ProjectRecompiler"
    participant CFG as "RecompilerConfig"
    participant TPL as "TemplateRegistry"

    CLI->>MAN: Load manifest TOML
    CLI->>PROJ: Run codegen with ManifestConfig
    loop Each binary config
        PROJ->>CFG: Validate RecompilerConfig
        PROJ->>TPL: Load Templates (customizable)
        PROJ->>PROJ: Run Analysis (FunctionGraph build)
        PROJ->>PROJ: Apply MidAsmHooks, rexcrt renaming
        PROJ->>TPL: Render C++ source files
    end
    PROJ->>TPL: Emit integration files (cmake, headers)
```

### Key Components

- `ManifestConfig` aggregates multiple `RecompilerConfig`s for multi-binary projects.
- `ProjectRecompiler` orchestrates each binary's codegen.
- `CodegenContext` initializes based on `RecompilerConfig`.
- The analysis state and code emitter refer to the config for options and manual hints.
- Templates render the final C++ source files.

This modular system enables multi-module project support, template overrides, and code generation tuning.

**Sources:**  
[src/codegen/codegen.cpp:27-92]()  
[src/codegen/project_recompiler.cpp:50-180]()  
[src/rexglue/commands/init_command.cpp:80-170]()

---

## Data Flow: Natural Language Space to Code Entities

```mermaid
graph TD
  A["manifest.toml (User-facing config)"] --> B["ManifestConfig (rex::codegen)"]
  B --> C["RecompilerConfig (entrypoint)"]
  B --> D["RecompilerConfig (modules[])"]

  subgraph "RecompilerConfig internals"
    C --> E["functions: std::unordered_map<uint32_t, FunctionConfig>"]
    C --> F["switchTables: std::unordered_map<uint32_t, JumpTable>"]
    C --> G["midAsmHooks: std::unordered_map<uint32_t, MidAsmHook>"]
    C --> H["rexcrtFunctions: std::unordered_map<std::string, uint32_t>"]
  end

  C --> I["CodegenContext / AnalysisState"]
  D --> I
```

This diagram shows how the manifest user file is parsed into data structures which are then used to control the recompilation analysis and code emission.

---

## Data Flow: CLI Command to Runtime Code Entities

```mermaid
graph TD
  subgraph "CLI Layer"
    CLI[rexglue codegen command]
  end

  subgraph "Manifest Layer"
    MAN[ManifestConfig]
    CFG[RecompilerConfig]
  end

  subgraph "Runtime Layer"
    CP[CodegenPipeline]
    CC[CodegenContext]
    CW[CodegenWriter]
  end

  CLI --> MAN
  MAN --> CFG
  CFG --> CC
  CC --> CP
  CP --> CW
```

Shows the high-level interaction flow from CLI input manifest to runtime codegen pipeline and output generation.

---

## Summary Table: Key Config Sections and Fields

| Section/Table    | Field/Key                   | Type                            | Description                                  |
|------------------|-----------------------------|--------------------------------|----------------------------------------------|
| Root             | `project_name`               | string                         | Project identifier and output file root.    |
| Root             | `file_path`                 | string                         | Input XEX or ELF binary path.                |
| Root             | `out_directory_path`        | string                         | Output folder path for generated code.      |
| Root             | `template_dir`              | string (optional)              | Optional directory with template overrides. |
| Root             | `skip_lr`, `skip_msr`, etc.| bool                          | Various codegen tuning flags.                |
| `[analysis]`      | `max_jump_extension`        | uint32                        | Jump table analysis extension in bytes.     |
| `[functions]`     | `<hex address>`             | Table/FunctionConfig           | Function size, naming, chunk parent overrides |
| `[switch_tables]` | `<hex address>`             | Table/JumpTable                | Manual jump table overrides.                 |
| `[mid_asm_hooks]` | `<hex address>`             | Table/MidAsmHook               | Assembly hook injection points.              |
| `[rexcrt]`        | `<function name>`           | uint32 (guest address)         | CRT function address overrides.              |

---

## References in the Codebase

- **Config loading and merging:** `RecompilerConfig::Load()`, `ApplyToml()` parse TOML, merge, and handle includes with debug logging ([src/codegen/config.cpp])().
- **Data types:** `FunctionConfig`, `MidAsmHook`, `RecompilerConfig` defined in `include/rex/codegen/config.h` with validation support.
- **Pipeline integration:** Config used in `CodegenPipeline` to load config, validate, analyze, and write output ([src/codegen/codegen.cpp])().
- **Project handling:** Multi-module manifests parsed and run via `ProjectRecompiler` ([src/codegen/project_recompiler.cpp])().
- **CLI integration:** Manifest loading and config validate/load in CLI commands ([src/rexglue/commands/init_command.cpp])().

---

# Appendix: `RecompilerConfig` Core Structure

```cpp
struct RecompilerConfig {
  // Required
  std::string projectName;
  std::string filePath;
  std::string outDirectoryPath;
  std::string templateDir;

  // Codegen boolean options
  bool skipLr = false;
  bool ctrAsLocalVariable = false;
  bool xerAsLocalVariable = false;
  bool reservedRegisterAsLocalVariable = false;
  bool skipMsr = false;
  bool crRegistersAsLocalVariables = false;
  bool nonArgumentRegistersAsLocalVariables = false;
  bool nonVolatileRegistersAsLocalVariables = false;
  bool generateExceptionHandlers = false;

  // Analysis tuning
  uint32_t maxJumpExtension = 65536;
  uint32_t dataRegionThreshold = 16;
  uint32_t largeFunctionThreshold = 1048576;

  // Optional override of DLL flag
  std::optional<bool> isDll;

  // Manual overrides
  std::unordered_map<uint32_t, FunctionConfig> functions;
  std::unordered_map<uint32_t, JumpTable> switchTables;
  std::unordered_map<uint32_t, MidAsmHook> midAsmHooks;

  // Longjmp/setjmp addresses
  uint32_t longJmpAddress = 0;
  uint32_t setJmpAddress = 0;

  // rexcrt CRT function mappings
  std::unordered_map<std::string, uint32_t> rexcrtFunctions;

  // User hints
  std::unordered_map<uint32_t, uint32_t> invalidInstructionHints;
  std::unordered_set<uint32_t> knownIndirectCallHints;
  std::vector<uint32_t> exceptionHandlerFuncHints;

  bool Load(const std::string_view& configFilePath);
  bool LoadFromTable(const toml::table& tbl, const std::filesystem::path& base_dir);
  ValidationResult Validate() const;
};
```

---

# Summary

The Codegen Configuration subsystem of ReXGlue centralizes static recompilation project settings into structured TOML files represented by `RecompilerConfig`. These configurations support modular layering through recursive includes, rich manual overrides for functions and hooks, jump table control, and CRT function address mappings. Validation ensures correctness before code emission and integrates tightly with the overall codegen pipeline orchestrated by CLI commands. This design enables flexible and robust compilation tuning for Xbox 360 binaries into portable C++.

---

# Diagrams Recap

**1. Natural Language to Code Entities: Configuration files to typed code structures**

```mermaid
graph TD
  "manifest.toml" --> "ManifestConfig"
  "ManifestConfig" --> "RecompilerConfig"
  RecompilerConfig --> "functions: std::unordered_map<uint32_t, FunctionConfig>"
  RecompilerConfig --> "midAsmHooks: std::unordered_map<uint32_t, MidAsmHook>"
  RecompilerConfig --> "rexcrtFunctions: std::unordered_map<std::string, uint32_t>"
```

**2. CLI Command to Manifest to Runtime Code Entities**

```mermaid
graph TD
  subgraph "CLI Layer"
    A[rexglue codegen command]
  end

  subgraph "Manifest Layer"
    B[ManifestConfig]
    C[RecompilerConfig]
  end

  subgraph "Runtime Layer"
    D[CodegenPipeline]
    E[CodegenContext]
    F[CodegenWriter]
  end

  A --> B
  B --> C
  C --> E
  E --> D
  D --> F
```


**Sources:**  
[include/rex/codegen/config.h]()  
[src/codegen/config.cpp]()  
[src/codegen/project_recompiler.cpp]()  
[src/codegen/codegen.cpp]()  
[src/rexglue/commands/init_command.cpp]()

---

# Page: CLI Tool

# CLI Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/codegen/analyze.h](include/rex/codegen/analyze.h)
- [include/rex/codegen/phases.h](include/rex/codegen/phases.h)
- [include/rex/codegen/progress_reporter.h](include/rex/codegen/progress_reporter.h)
- [src/rexglue/CMakeLists.txt](src/rexglue/CMakeLists.txt)
- [src/rexglue/cli_utils.h](src/rexglue/cli_utils.h)
- [src/rexglue/commands/codegen_command.cpp](src/rexglue/commands/codegen_command.cpp)
- [src/rexglue/commands/codegen_command.h](src/rexglue/commands/codegen_command.h)
- [src/rexglue/main.cpp](src/rexglue/main.cpp)
- [src/rexglue/ui/progress.cpp](src/rexglue/ui/progress.cpp)
- [src/rexglue/ui/progress.h](src/rexglue/ui/progress.h)
- [src/rexglue/ui/ui.cpp](src/rexglue/ui/ui.cpp)
- [src/rexglue/ui/ui.h](src/rexglue/ui/ui.h)

</details>



The `rexglue` executable serves as the primary command-line interface to the ReXGlue SDK's offline tooling ecosystem. This page provides a high-level overview of the CLI architecture, the `CliContext` shared runtime state, and the core commands exposed by the tool. Detailed technical coverage of command internals and workflows is delegated to dedicated child pages.

---

## Overview

The CLI tool orchestrates major SDK capabilities such as binary analysis, project scaffolding, and test generation from the command line. It comprises a single executable built from the source files in [src/rexglue/](), linking against the `rexcodegen` static library as configured in [src/rexglue/CMakeLists.txt:3-24]().

The `rexglue` command exposes three primary subcommands reflecting the core phases of the SDK workflow:

- **`init`** — Create a new recompilation project with CMake and source templates.
- **`codegen`** — Perform static recompilation, analyzing Xbox 360 binaries to generate portable C++ code.
- **`recompile-tests`** — Generate and run Catch2 test cases validating the PowerPC instruction recompiler.

Internally, these subcommands are registered as `DeferredAction` callbacks and share runtime flags encapsulated in `CliContext`. The CLI integration leverages the CLI11 library for argument parsing.

### CLI Architecture Diagram

```mermaid
graph TD
    subgraph "CLI Entrypoint"
        main["main.cpp<br/>main()"]
        cli_ctx["CliContext<br/>rexglue/cli_utils.h"]
    end

    subgraph "Subcommands"
        init_cmd["InitProject()<br/>init_command.cpp"]
        codegen_cmd["RecompileProject()<br/>codegen_command.cpp"]
        test_cmd["RegisterRecompileTests()<br/>test_recompiler.cpp"]
    end

    subgraph "Core Libraries"
        rexcodegen["rexcodegen.lib"]
        manifest["ManifestConfig<br/>include/rex/codegen/manifest.h"]
        templates["TemplateRegistry<br/>resources/templates"]
    end

    main --> cli_ctx
    main --> init_cmd
    main --> codegen_cmd
    main --> test_cmd

    init_cmd --> templates
    codegen_cmd --> manifest
    codegen_cmd --> rexcodegen
```

Sources: [src/rexglue/main.cpp:58-121](), [src/rexglue/CMakeLists.txt:3-24](), [src/rexglue/commands/codegen_command.cpp:30-120]()

---

## Startup Sequence

When launched, `rexglue` executes a methodical initialization series to configure logging, parse command-line arguments, and prepare the user interface:

1. **Early Logging Setup** — Initializes logging sinks immediately to start capturing diagnostic messages (`rex::InitLoggingEarly()`) [src/rexglue/main.cpp:75-78]().

2. **Environment Variables Applied** — Environment variables starting with `REX_` override default configuration flags to influence the runtime [src/rexglue/main.cpp:79]().

3. **Subcommand Registration** — Each major subcommand (`codegen`, `init`, `recompile-tests`) registers its CLI handler functions, linking their deferred execution to the main app [src/rexglue/main.cpp:80-85]().

4. **Global CLI Options Parsed** — Common flags such as `--log-level`, `--log-file`, `--verbose`, and `--force` are parsed along with subcommand-specific options [src/rexglue/main.cpp:72-77]().

5. **UI Initialization** — A TTY-detection step determines if colored output and progress spinners are enabled, and the UI layer is initialized accordingly [src/rexglue/main.cpp:103-104]().

6. **Deferred Action Execution** — The selected subcommand's immediate code runs; its result determines the exit code and any summary/log output [src/rexglue/main.cpp:107-120]().

### User Input to Initialization Flow Diagram

```mermaid
flowchart TD
    subgraph "User Inputs"
        args["CLI Arguments<br/> e.g. 'rexglue codegen --log-level=debug'"]
        env["Environment Variables<br/> e.g. 'REX_LOG_LEVEL=trace'"]
    end

    subgraph "Startup Steps"
        early_log["rex::InitLoggingEarly()"]
        cvar_env["rex::cvar::ApplyEnvironment()"]
        cli_parse["CLI11_PARSE() - Argument parsing and validation"]
        ui_init["rexglue::ui::Init() - Console UI setup"]
        exec_cmd["DeferredAction execution of subcommand"]
    end

    env --> cvar_env
    early_log --> cli_parse
    cvar_env --> cli_parse
    args --> cli_parse
    cli_parse --> ui_init
    ui_init --> exec_cmd
```

Sources: [src/rexglue/main.cpp:31-121](), [src/rexglue/ui/ui.cpp:27-220]()

---

## CliContext & Shared Configuration

`CliContext` is a minimal struct defined in [src/rexglue/cli_utils.h](). It centralizes common flags and runtime state shared across subcommands:

```cpp
struct CliContext {
  bool verbose = false;                 // Enable trace-level logs
  bool overwrite_existing = false;     // Bypass confirmation prompts
  bool generate_despite_errors = false; // Continue codegen despite non-fatal errors
};
```

This object is initialized in `main()` and updated from global CLI flags. It is passed by reference into subcommand handlers to avoid duplication and enforce consistent behavior.

Additionally, the `codegen` subcommand relies heavily on a JSON-like **manifest configuration** represented by the `ManifestConfig` class (defined in [include/rex/codegen/manifest.h]()). This manifest describes:

- Project metadata, including project name and SDK version.
- Entrypoint binary path and output directories.
- A list of modules and DLLs to analyze and recompile.

The manifest enables complex multi-binary projects to be specified and processed consistently by the CLI.

Sources: [src/rexglue/cli_utils.h:15-25](), [include/rex/codegen/manifest.h](), [src/rexglue/commands/codegen_command.cpp:68-150]()

---

## Commands

### `codegen`

Handles the core recompilation pipeline, analyzing Xbox 360 binaries and producing portable C++ code output.

- Entry point function: `RecompileProject()` in [src/rexglue/commands/codegen_command.cpp]().

- Uses `ManifestConfig` to parse and validate project manifests, then invokes the `ProjectRecompiler` class to run all recompilation phases.

- Reports progress via the `ui::ProgressView` interface which manages console spinner and task-list rendering.

- Detects outdated projects needing migration based on SDK version comparisons.

For comprehensive details on the full static recompilation pipeline, configuration, and emitted outputs, see the [Code Generation Command](#3.1) child page.

---

### `init` & `migrate`

Project management commands:

- `init` scaffolds new recompilation projects using the `InitProject()` function ([src/rexglue/commands/init_command.cpp]()).

- This sets up directory structures, CMake configurations, and inja-rendered source templates found under `resources/templates/init/`.

- `migrate` handles project upgrades keeping source files compatible with SDK changes, integrated into the codegen workflow.

Refer to the [Project Management Commands](#3.2) page for template structure and detailed project lifecycle management.

---

### `recompile-tests`

Test suite generation:

- This command generates and validates Catch2 unit tests covering PowerPC recompilation correctness.

- Implemented in `test_recompiler.cpp` and integrated into the CLI with `RegisterRecompileTests()`.

- Helps ensure correctness and stability of instruction dispatch and builder code mappings.

See the [Test Recompiler Command](#3.3) page for pipeline internals and test template usage.

---

## Summary

The `rexglue` CLI tool is central to the ReXGlue SDK developer workflow, providing a unified interface to project creation, static recompilation, and test generation. Its architecture decouples commands cleanly via shared context and deferred execution, supported by comprehensive UI feedback.

### Overview & Navigation

| Subtopic                          | Description                                             | Link  |
|----------------------------------|---------------------------------------------------------|-------|
| Code Generation Command           | Binary analysis and C++ code emission pipeline          | [3.1] |
| Project Management Commands       | Project scaffolding and migration tools                  | [3.2] |
| Test Recompiler Command           | Unit test generation and validation                      | [3.3] |

Sources: [src/rexglue/main.cpp:58-121](), [src/rexglue/cli_utils.h:15-25](), [src/rexglue/commands/codegen_command.cpp:30-192](), [src/rexglue/commands/init_command.cpp](), [src/rexglue/commands/test_recompiler.cpp](), [src/rexglue/ui/ui.cpp:12-248]()

---

## Diagrams Bridging Natural Language and Code Entities

### CLI Execution Flow to Code Entities

```mermaid
graph TD
    args["User CLI Args (e.g. 'rexglue codegen')"]
    env_vars["Environment Variables (REX_*)"]

    main_cpp["main.cpp<br/>main(argc, argv)"]
    cli_ctx["CliContext<br/>cli_utils.h"]
    cli11["CLI11 Arg Parser"]

    reg_codegen["RegisterCodegen() - codegen_command.cpp"]
    reg_init["RegisterInit() - init_command.cpp"]
    reg_test["RegisterRecompileTests() - test_recompiler.cpp"]

    codegen_func["RecompileProject() - codegen_command.cpp"]
    init_func["InitProject() - init_command.cpp"]
    test_func["TestRecompiler Run - test_recompiler.cpp"]

    ui_layer["UI Init: rexglue::ui with ProgressView"]

    args --> cli11
    env_vars --> cli_ctx
    cli11 --> main_cpp
    main_cpp --> cli_ctx
    main_cpp --> reg_codegen
    main_cpp --> reg_init
    main_cpp --> reg_test

    reg_codegen --> codegen_func
    reg_init --> init_func
    reg_test --> test_func

    main_cpp --> ui_layer
```

---

### `codegen` Command Natural Language to Code

```mermaid
graph TD
    manifest_file["Project Manifest (*.toml)"]

    manifest_cfg["ManifestConfig<br/>include/rex/codegen/manifest.h"]
    proj_recomp["ProjectRecompiler<br/>codegen_command.cpp"]
    pipeline["Recompilation Pipeline:<br/>Analyze(), Scan(), Discover(), Emit()"]
    progress_ui["ProgressView - rexglue::ui"]

    manifest_file --> manifest_cfg
    manifest_cfg --> proj_recomp
    proj_recomp --> pipeline
    pipeline --> progress_ui
```

---

This page summarizes the CLI tool architecture and usage surface. For detailed command implementations, workflows, and pipelines, please consult the child pages:

- [Code Generation Command](#3.1)
- [Project Management Commands](#3.2)
- [Test Recompiler Command](#3.3)

---

# Page: Code Generation Command

# Code Generation Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/codegen/manifest.h](include/rex/codegen/manifest.h)
- [resources/templates/codegen/dll_targets_cmake.inja](resources/templates/codegen/dll_targets_cmake.inja)
- [resources/templates/codegen/sources_cmake.inja](resources/templates/codegen/sources_cmake.inja)
- [resources/templates/init/main_cpp.inja](resources/templates/init/main_cpp.inja)
- [resources/templates/init/manifest_toml.inja](resources/templates/init/manifest_toml.inja)
- [resources/templates/init/rexglue_cmake.inja](resources/templates/init/rexglue_cmake.inja)
- [src/codegen/manifest.cpp](src/codegen/manifest.cpp)
- [src/codegen/project_recompiler.cpp](src/codegen/project_recompiler.cpp)
- [src/rexglue/CMakeLists.txt](src/rexglue/CMakeLists.txt)
- [src/rexglue/cli_utils.h](src/rexglue/cli_utils.h)
- [src/rexglue/commands/codegen_command.cpp](src/rexglue/commands/codegen_command.cpp)
- [src/rexglue/commands/codegen_command.h](src/rexglue/commands/codegen_command.h)
- [src/rexglue/commands/init_command.h](src/rexglue/commands/init_command.h)
- [src/rexglue/commands/project_scan.cpp](src/rexglue/commands/project_scan.cpp)
- [src/rexglue/commands/project_scan.h](src/rexglue/commands/project_scan.h)
- [src/rexglue/main.cpp](src/rexglue/main.cpp)
- [src/rexglue/ui/ui.cpp](src/rexglue/ui/ui.cpp)
- [src/rexglue/ui/ui.h](src/rexglue/ui/ui.h)

</details>



This page documents the `rexglue codegen` command, which triggers the static recompilation pipeline to convert Xbox 360 XEX executables into portable C++ source code. The command reads a project manifest or a single binary configuration, performs analysis on input binaries through a `BinaryView`, and generates C++ output files.

The detailed recompilation pipeline, including function discovery, instruction dispatch, and code emission, is covered in [Code Generation Pipeline](2.).

---

## Command Syntax

The `rexglue codegen` command serves as the main entry point for generating source from Xbox 360 binaries.

```bash
rexglue codegen [manifest.toml] [flags]
```

### Arguments

| Argument               | Description                                                   | Required |
|------------------------|---------------------------------------------------------------|----------|
| `[manifest.toml]`      | Path to the project manifest or single binary config file. If omitted, attempts to discover a suitable manifest in the current directory. | No        |

### Flags

| Flag         | Type   | Default | Description                                                                                       |
|--------------|--------|---------|-------------------------------------------------------------------------------------------------|
| `--target`   | string | (all)   | Restricts generation to a specific DLL module target name within a multi-binary manifest.       |
| `--force`    | bool   | false   | Forces generation despite validation errors and bypasses project migration prompts.             |
| `--log-level`| string | info    | Logging verbosity level: trace, debug, info, warn, error.                                        |

---

## Command Invocation Flow

The execution flow of the `codegen` command integrates CLI parsing, manifest discovery, migration scanning, and the core recompilation pipeline managed by `ProjectRecompiler`.

```mermaid
graph TD
    subgraph "CLI Entry"
        main["main() [src/rexglue/main.cpp:59-121]"]
        reg["RegisterCodegen() [src/rexglue/commands/codegen_command.cpp:31-32]"]
    end

    subgraph "Orchestration"
        DiscoverManifest["DiscoverManifestInCwd() [src/rexglue/commands/codegen_command.cpp:141-182]"]
        RecompileProject["RecompileProject() [src/rexglue/commands/codegen_command.cpp:67-92]"]
        ManifestLoad["ManifestConfig::Load() [src/rexglue/commands/codegen_command.cpp:69-70]"]
        MigrationScan["ScanProjectMigrations() [src/rexglue/commands/codegen_command.cpp:166-186]"]
        ProjRecRun["ProjectRecompiler::Run() [src/codegen/project_recompiler.cpp:126-185]"]
    end

    subgraph "Binary Analysis and Generation"
        RuntimeSetup["rex::Runtime::Setup() [src/codegen/project_recompiler.cpp:190-198]"]
        LoadXexModule["rex::Runtime::LoadXexImage() [src/codegen/project_recompiler.cpp:203-207]"]
        CodegenPipe["CodegenPipeline::Run() [src/codegen/codegen.cpp:27-91]"]
    end

    main --> reg
    reg --> DiscoverManifest
    DiscoverManifest --> RecompileProject
    RecompileProject --> ManifestLoad
    RecompileProject --> MigrationScan
    RecompileProject --> ProjRecRun
    ProjRecRun --> RuntimeSetup
    RuntimeSetup --> LoadXexModule
    ProjRecRun --> CodegenPipe
```

**Explanation:**

1. `main()` sets up CLI parsing and defers command execution by registering `codegen`.
2. `DiscoverManifestInCwd()` attempts to find a manifest file if none specified.
3. `RecompileProject()` loads the manifest and scans for necessary project migrations.
4. If migrations are needed and not forced, the process aborts with a user warning.
5. `ProjectRecompiler::Run()` iterates over targeted binaries, initializes runtime, loads binaries, and invokes the codegen pipeline.
6. Code generation emits all C++ sources according to project config.

**Sources:**  
[src/rexglue/main.cpp:59-121](), [src/rexglue/commands/codegen_command.cpp:30-92](), [src/codegen/project_recompiler.cpp:126-210](), [src/codegen/codegen.cpp:9-91]()

---

## Project Configuration

ReXGlue projects rely on a manifest file (`*_manifest.toml`) for multi-binary projects or a standalone recompiler config TOML for single binaries.

### Manifest and Binary Configuration

- The manifest contains a `[project]` section and per-binary `entrypoint` and `modules` tables.
- Each binary entry includes:
  - `recompiler`: a `RecompilerConfig` specifying codegen settings, analysis parameters, and overrides.
  - `guestPath`: guest-visible path of the binary (DLL modules only).

### `RecompilerConfig` Overview

The core codegen configuration per binary includes:

| Configuration Aspect      | Description                                                                                 |
|--------------------------|---------------------------------------------------------------------------------------------|
| Manual Instructions      | `functions` specifies explicit function boundaries; `switchTables` defines jump table entries. |
| CRT Mappings             | Maps guest CRT function addresses to host equivalents `[rexcrt]` table.                    |
| Codegen Flags            | Optimizations including `ctrAsLocalVariable`, `skipLr`, or `generateExceptionHandlers`.    |
| Analysis Parameters      | Limits and thresholds like max discovery iterations, max blocks per function, and jump extensions. |

Merge semantics for included configurations are:

- Scalar values override previous entries.
- Keyed tables merge key-by-key, replacing or inheriting as appropriate.

```mermaid
graph LR
    "Natural Language: Manifest" --> "Code Entity: ManifestConfig [include/rex/codegen/manifest.h:43-71]"
    "Natural Language: Binary Config" --> "Code Entity: BinaryConfig [include/rex/codegen/manifest.h:29-32]"
    "Natural Language: Recompiler Settings" --> "Code Entity: RecompilerConfig [include/rex/codegen/config.h:74-131]"
```

This interface also validates project and binary names on load.

**Sources:**  
[include/rex/codegen/manifest.h:24-71](), [src/rexglue/commands/codegen_command.cpp:68-87](), [src/codegen/manifest.cpp:26-151](), [include/rex/codegen/config.h:74-131](), [src/codegen/config.cpp:53-180]()

---

## BinaryView and Recompilation State

The binary analysis and recompilation pipeline relies heavily on the creation of an in-memory `BinaryView`. This class represents the analyzed binary, including function layout, discovered blocks, symbols, and more.

- The `ProjectRecompiler` instantiates a runtime environment (`rex::Runtime`) in tool mode to load binaries.
- The binary is loaded via `LoadXexImage`.
- A `CodegenPipeline` is then run over `BinaryView` instances to perform analysis and generate code.

```mermaid
graph LR
    "ManifestConfig" --> "ProjectRecompiler [src/codegen/project_recompiler.cpp:124]"
    "ProjectRecompiler" --> "rex::Runtime (tool mode) [src/codegen/project_recompiler.cpp:190]"
    "rex::Runtime" --> "rex::runtime::XexModule (loaded binary) [src/codegen/project_recompiler.cpp:203]"
    "rex::runtime::XexModule" --> "BinaryView [src/codegen/codegen_context.cpp:26-81]"
    "BinaryView" --> "CodegenPipeline [src/codegen/codegen.cpp:27]"
```

The pipeline progresses through stages of analysis (function scan, block merge, validation) and finally invokes code emission through the `CodegenWriter`.

**Sources:**  
[src/codegen/project_recompiler.cpp:124-210](), [src/codegen/codegen_context.cpp:26-81](), [src/codegen/codegen.cpp:26-91]()

---

## Implementation Details

### RecompileProject()

This function orchestrates the codegen workflow starting from the manifest path:

- Loads the manifest using `ManifestConfig::Load`.
- Checks that specified `--target` values match available modules.
- Performs migration checks to ensure the project and source files are synchronized with SDK expectations.
- Iterates over all targeted binaries including the entrypoint and DLL modules.

For each binary:

1. Sets up `rex::Runtime` instance in tool mode to handle binary loading and symbol resolution.
2. Loads the binary's executable image (`XexModule`), populating symbol and import state.
3. Calls `CodegenPipeline::Run` to analyze and emit generated code.
4. Aggregates written, unchanged, and deleted file sets for reporting.

This function is designed to produce atomic output by writing to temporary `.tmp` files and renaming them once stable.

### Migration Scanning and Safety

Prior to recompilation, the project must verify that its source and manifest are compatible with the current SDK:

- Uses embedded template hash comparison against generated files.
- Scans source files for legacy macros or naming patterns requiring automated rewrite.
- Prompts the user or aborts unless forced via the `--force` flag.

### Error Handling

- Configuration errors (e.g., invalid manifest, unknown targets) result in `ErrorCategory::Config`.
- Validation errors during analysis cause `ErrorCategory::Validation`.
- IO errors writing generated files produce `ErrorCategory::IO`.
- User aborts due to migration declines produce `ErrorCategory::UserAbort`.

---

## Summary Table of Key Classes/Functions

| Component               | Role                                           | Location/Details                              |
|-------------------------|------------------------------------------------|----------------------------------------------|
| `CodegenFromConfig`     | CLI-facing codegen executor via manifest path | `rexglue::cli` namespace [codegen_command.cpp:184-216]() |
| `ProjectRecompiler`     | Manages multi-binary codegen across project   | `rex::codegen` namespace [project_recompiler.cpp:124-210]() |
| `ManifestConfig`        | Manifest TOML parser/validator                 | [include/rex/codegen/manifest.h:43-71]() and [manifest.cpp]() |
| `RecompilerConfig`      | Holds codegen config per binary                | [include/rex/codegen/config.h]()             |
| `BinaryView`            | Represents analyzed binary                      | [codegen_context.cpp:26-81]()                 |
| `CodegenPipeline`       | The full static recompilation pipeline         | [codegen.cpp:22-93]()                        |

---

# Additional Diagrams

### 1) Natural Language to Code Entity Mapping Overview

```mermaid
graph TD
    "Manifest file (*.toml)" --> "ManifestConfig"
    "Binary (XEX/DLL)" --> "rex::runtime::XexModule"
    "Analysis settings" --> "RecompilerConfig"

    "ManifestConfig" --> "ProjectRecompiler"
    "RecompilerConfig" --> "CodegenPipeline"
    "rex::runtime::XexModule" --> "BinaryView"
    "BinaryView" --> "CodegenPipeline"
    "ProjectRecompiler" --> "CodegenPipeline"
```

### 2) CLI Codegen Command Components & Pipeline

```mermaid
graph TD
    subgraph "CLI Layer"
      CodegenCmd["rexglue codegen"]
      CliContext
    end

    subgraph "Manifest & Config"
      ManifestConfig
      ManifestDiscovery["DiscoverManifestInCwd()"]
    end

    subgraph "Recompiler Layer"
      ProjectRecompiler
      RuntimeSetup["Runtime setup & XexModule load"]
      CodegenPipeline
    end

    CodegenCmd --> CliContext
    CliContext --> ManifestDiscovery
    ManifestDiscovery --> ManifestConfig
    ManifestConfig --> ProjectRecompiler
    ProjectRecompiler --> RuntimeSetup
    RuntimeSetup --> CodegenPipeline
```

---

This detailed overview captures the full lifecycle of the `rexglue codegen` command from CLI invocation through multi-binary manifest interpretation, binary analysis, and finally generation of portable C++ source code files.

**Sources:**  
[src/rexglue/commands/codegen_command.cpp](), [src/codegen/project_recompiler.cpp](), [include/rex/codegen/manifest.h](), [src/codegen/manifest.cpp](), [src/codegen/codegen.cpp](), [src/rexglue/main.cpp]()

---

# Page: Project Management Commands

# Project Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/codegen/manifest.h](include/rex/codegen/manifest.h)
- [include/rex/rex_app.h](include/rex/rex_app.h)
- [resources/templates/codegen/dll_targets_cmake.inja](resources/templates/codegen/dll_targets_cmake.inja)
- [resources/templates/codegen/sources_cmake.inja](resources/templates/codegen/sources_cmake.inja)
- [resources/templates/init/app_header.inja](resources/templates/init/app_header.inja)
- [resources/templates/init/cmake_presets.inja](resources/templates/init/cmake_presets.inja)
- [resources/templates/init/cmakelists.inja](resources/templates/init/cmakelists.inja)
- [resources/templates/init/main_cpp.inja](resources/templates/init/main_cpp.inja)
- [resources/templates/init/manifest_toml.inja](resources/templates/init/manifest_toml.inja)
- [resources/templates/init/rexglue_cmake.inja](resources/templates/init/rexglue_cmake.inja)
- [src/codegen/manifest.cpp](src/codegen/manifest.cpp)
- [src/codegen/project_recompiler.cpp](src/codegen/project_recompiler.cpp)
- [src/rexglue/commands/init_command.cpp](src/rexglue/commands/init_command.cpp)
- [src/rexglue/commands/init_command.h](src/rexglue/commands/init_command.h)
- [src/rexglue/commands/template_utils.h](src/rexglue/commands/template_utils.h)
- [src/ui/rex_app.cpp](src/ui/rex_app.cpp)

</details>



This page documents the `rexglue` CLI project management commands, specifically the `init` and `migrate` subcommands. These commands are responsible for creating and updating the boilerplate, manifest files, and project scaffolding necessary to define and manage a ReXGlue SDK project. At their core, project management revolves around the functions `InitProject` and `MigrateProject`, which respectively create new projects and update existing ones by leveraging the `TemplateRegistry` to generate project source files from embedded inja templates and maintain the `manifest.toml` that orchestrates multi-binary recompilation.

---

## Overview

The `rexglue` CLI exposes two central project management commands implemented within the `rexglue::cli` namespace:

| Command         | Purpose                                                      | Core Implementation                        |
|-----------------|--------------------------------------------------------------|--------------------------------------------|
| `rexglue init`   | Create a new project, generating a manifest and boilerplate | `InitProject` [src/rexglue/commands/init_command.cpp:89-187]() |
| `rexglue migrate`| Update SDK-generated files, applying migrations and patches | `MigrateProject` [src/rexglue/commands/codegen_command.cpp:166-186]() |

Both commands share common utility functions and data structures in `template_utils.h` and utilize the `TemplateRegistry` abstraction to render templated files from the SDK’s embedded source in `resources/templates/init/`.

---

## Shared Utilities (`template_utils.h`)

The `template_utils.h` header defines core parsing, validation, JSON conversion, and atomic file write utilities that underpin project initialization and migration processes.

### AppNameParts Struct

Defined at [src/rexglue/commands/template_utils.h:24-28](), the `AppNameParts` struct holds three canonical forms of a project/application name for templating and source generation:

| Field      | Description                         | Example (for input "my game") | Typical Usage                        |
|------------|-----------------------------------|-------------------------------|------------------------------------|
| `snake_case` | Lowercase words separated by `_` | `my_game`                     | CMake project name, directory paths, manifest `[project].name` |
| `pascal_case`| Upper CamelCase concatenation     | `MyGame`                      | C++ class names (e.g. `MyGameApp`) |
| `upper_case` | Uppercase without separators      | `MYGAME`                      | CMake variables, code macros       |

### Key Functions

- **`validate_app_name(const std::string&, std::string&)`**  
  Validates the user’s project/app name to ensure it is non-empty, begins with a letter, and only contains alphanumeric characters, spaces, underscores, or dashes. Returns success with no error, or failure with an explanatory message.  
  [src/rexglue/commands/template_utils.h:30-47]()

- **`parse_app_name(const std::string&) → AppNameParts`**  
  Takes the input app name string, splits it into lowercase words by spaces, underscores, or dashes, then constructs an `AppNameParts` instance with the three naming variants.  
  [src/rexglue/commands/template_utils.h:49-85]()

- **`names_to_json(const AppNameParts&) → nlohmann::json`**  
  Converts the name parts structure to a JSON object for use in inja templating, mapping to keys `snake_case`, `pascal_case`, and `upper_case`.  
  [src/rexglue/commands/template_utils.h:87-91]()

- **`write_file_atomic(const std::filesystem::path&, const std::string&) → bool`**  
  Writes to a temporary `.tmp` file, flushes and closes, then atomically renames to the target path, ensuring safe file replacements. Returns `true` on success.  
  [src/rexglue/commands/template_utils.h:93-119]()

- **`read_file(const std::filesystem::path&) → std::string`**  
  Helper to read an entire file contents into a string, returning an empty string on failure.  
  [src/rexglue/commands/template_utils.h:121-126]()

### Name Derivation Process

```mermaid
flowchart LR
    input["User input: project_name (string)"]
    validate["validate_app_name(project_name)"]
    parse["parse_app_name(project_name)"]
    parts["AppNameParts {snake_case, pascal_case, upper_case}"]

    input --> validate
    validate -- success --> parse
    parse --> parts
    validate -- fail --> error["Abort with validation error"]
```

Sources: [src/rexglue/commands/template_utils.h]()

---

## The `init` Command

The `init` command bootstraps a ReXGlue static recompilation project by generating a canonical `manifest.toml`, project directory structure, and scaffolded source files using SDK-embedded templates.

### InitOptions Structure

Defined at [src/rexglue/commands/init_command.h:26-33](), the `InitOptions` structure captures the command flags:

| Field         | CLI Flag         | Required | Description                                                  |
|---------------|------------------|----------|--------------------------------------------------------------|
| `project_name`| `--project_name` | Yes      | Human-readable project name                                  |
| `xex_path`    | `--xex_path`     | Yes      | Path to the entrypoint XEX binary to recompile              |
| `game_root`   | `--game_root`    | No       | Root directory of game assets (default: XEX containing folder) |
| `project_root`| `--project_root` | No       | Directory in which to create the project (default: cwd)     |
| `scan_dlls`   | `--scan_dlls`    | No       | Recursively scans `.dll` files under `game_root` for modules |
| `template_dir`| `--template_dir` | No       | Optional override location for init templates               |
| `force`       | `--force`        | No       | Overwrites existing files without prompting                 |

### `InitProject` Function Operation

Implemented at [src/rexglue/commands/init_command.cpp:89-187](), `InitProject` executes the following steps:

1. **Argument Validation**:  
   Ensures the essential flags `project_name` and `xex_path` are provided and that the project name passes `validate_app_name`.

2. **Name Parsing**:  
   Converts the project name into a structured `AppNameParts` for consistent naming across files.

3. **Path Resolution & Validation**:  
   Resolves absolute, canonical paths for the project root, entrypoint XEX, and game root.  
   Validates the XEX file exists and is a regular file.  
   Confirms the XEX lies inside the game root for relative path correctness.

4. **DLL Module Discovery (optional)**:  
   If `scan_dlls` is enabled, recursively enumerates `.dll` files inside the game root to add as modules in the manifest.

5. **Manifest JSON Preparation**:  
   Constructs a JSON object with project names, lowercased relative paths (to project root), scanned DLL modules, the SDK version, and a timestamp to be passed to templates.

6. **Template Loading and Overrides**:  
   Instantiates a `TemplateRegistry` and loads embedded `init` templates, optionally augmented by user-supplied templates from `template_dir`.

7. **File Rendering and Atomic Writing**:  
   For each target template, renders the template with JSON data to produce output file strings.  
   Uses `write_file_atomic()` to save updates, safeguarding against partial writes or corruption.

```mermaid
flowchart TD
    IP["InitProject(InitOptions)"]
    validate["validate_app_name(project_name)"]
    parseNames["parse_app_name(project_name) -> AppNameParts"]
    resolvePaths["ResolveDir() - project_root, xex_path, game_root"]
    dllScan{"scan_dlls enabled?"}
    scanIter["recursive_directory_iterator(game_root) for .dll files"]
    buildManifest["Construct manifest JSON data"]
    loadTemplates["TemplateRegistry load embedded + override"]
    renderFiles["Render each inja template with JSON data"]
    atomicWrite["Write files atomically to disk"]

    IP --> validate
    validate --> parseNames
    parseNames --> resolvePaths
    resolvePaths --> dllScan
    dllScan -- yes --> scanIter
    scanIter --> buildManifest
    dllScan -- no --> buildManifest
    buildManifest --> loadTemplates
    loadTemplates --> renderFiles
    renderFiles --> atomicWrite
```

### Manifest Generation

The central project manifest is generated from the `manifest_toml.inja` template under `resources/templates/init/` using the JSON data prepared. The manifest TOML contains sections:

- `[project]`  
  Includes the validated `name`, optionally the `sdk_version` stamp (SDK version string), and optional `game_root`.

- `[entrypoint]`  
  Describes the entrypoint binary with fields like `file_path` relative to the project root, output directory, and default codegen options.

- `[[modules]]` (optional)  
  Multiple entries for discovered DLL modules with canonical guest paths, relative file paths, and output directories.

This manifest governs the core recompilation pipeline, linking source binaries to generated output targets.

### Common Generated Files and Directories

Files and layout created via the template system include:

| Output File                                             | Template                      | Purpose / Notes                                              |
|---------------------------------------------------------|-------------------------------|--------------------------------------------------------------|
| `CMakeLists.txt`                                        | `cmakelists.inja`              | Root CMake project file, sets up build including SDK targets |
| `generated/rexglue.cmake`                              | `rexglue_cmake.inja`           | Macro definitions for setting up recomp targets and options  |
| `src/main.cpp`                                         | `main_cpp.inja`                | Project entrypoint; calls `REX_DEFINE_APP` with generated app|
| `src/{snake_case}_app.h`                              | `app_header.inja`              | Defines your app class inheriting from `rex::ReXApp`          |

The structure is intended to be a foundation on which developers can expand and customize the runtime behavior of the recompiled executable.

Sources:  
[src/rexglue/commands/init_command.cpp]()  
[resources/templates/init/manifest_toml.inja]()  
[resources/templates/init/cmakelists.inja]()  
[resources/templates/init/rexglue_cmake.inja]()  
[resources/templates/init/app_header.inja]()

---

## The `migrate` Command

`rexglue migrate` enables project maintenance by synchronizing existing project files with updated SDK templates and applied migration rules.

### Migration Workflow

Outlined in [src/rexglue/commands/codegen_command.cpp:166-186](), the migration process:

- Loads the project’s `manifest.toml` using `ManifestConfig::Load`.
- Compares the manifest's logged SDK version with the currently installed SDK version, deciding if migration is required.
- Executes `ScanProjectMigrations` to detect files requiring rewriting or updates due to template changes or deprecated APIs.
- Collects a migration plan including a set of file rewrites and warning messages for manual review.
- Prompts the user for consent to apply the changes, unless forced by a command flag.
- Applies rewrites atomically with file backups / temporary files.
- Emits warnings for code or project issues needing manual attention.

```mermaid
flowchart TD
    MP["MigrateProject(project_dir, ctx)"]
    LoadManifest["ManifestConfig::Load(manifest_path)"]
    NeedMigration{"MigrationNeeded(last_version, current_version)?"}
    ScanMigrations["ScanProjectMigrations(...)"]
    UserConsent["Prompt user to accept migration plan"]
    ApplyChanges["Apply file rewrites via write_file_atomic()"]
    ShowWarnings["Display warnings for manual review"]

    MP --> LoadManifest
    LoadManifest --> NeedMigration
    NeedMigration -- no --> End["Exit, no migration needed"]
    NeedMigration -- yes --> ScanMigrations
    ScanMigrations --> UserConsent
    UserConsent --> ApplyChanges
    ApplyChanges --> ShowWarnings
```

### Migration File Writing and Safety

All file updates during migration use `write_file_atomic` to prevent partial writes, ensuring the project remains in a consistent state even if the process is interrupted. Migration may also update the manifest’s SDK version stamp to avoid redundant future migrations.

Sources:  
[src/rexglue/commands/codegen_command.cpp]()  
[src/rexglue/commands/migration_scan.cpp]()  
[src/rexglue/commands/template_utils.h]()

---

## Template System and File Generation

### TemplateRegistry Utility

`TemplateRegistry` is the core abstraction through which both `init` and `migrate` commands generate files:

- It loads embedded SDK templates from locations such as `resources/templates/init/`.
- Allows user-supplied template directories (e.g. provided with `--template_dir`) to override default templates.
- Provides file rendering by ID with JSON context data to produce output source or configuration files.
- Ensures uniform, up-to-date project scaffolds following the latest SDK standards.

This system leverages the inja template engine for flexible template expansions.

---

## Command Registration and Dispatch in CLI

The `rexglue` CLI tool’s entrypoint (`src/rexglue/main.cpp`) configures its commands with CLI11:

- Registers `rexglue init` with a callback bound to `InitProject`.
- Registers `rexglue migrate` similarly bound to `MigrateProject`.
- Sets up shared CLI flags such as `--verbose` and `--force`.
- Initializes logging and the UI system before dispatching to the selected command handler.

```mermaid
flowchart LR
    main["main() (src/rexglue/main.cpp)"]
    RegisterInit["RegisterInit(CLI app context)"]
    DeferredAction["DeferredAction queue"]
    InitCmd["InitProject() execution"]

    main --> RegisterInit
    RegisterInit -->|"CLI11 callback schedules"| DeferredAction
    DeferredAction --> InitCmd
```

Sources:  
[src/rexglue/main.cpp]()  
[src/rexglue/commands/init_command.cpp]()  

---

# Summary

This page documents how the ReXGlue SDK manages project creation and maintenance using the `rexglue` CLI tool’s `init` and `migrate` commands. These commands handle the crucial tasks of:

- Parsing, validating, and transforming user-provided project names via `AppNameParts`.
- Resolving and validating file system paths for entrypoint and game assets.
- Optionally scanning for dynamically loaded DLL modules.
- Rendering project manifests and source boilerplate from JSON-contextualized inja templates.
- Generating or updating build files, app source headers, and CMake configurations atomically.
- Performing safe migrations driven by changes in SDK templates or coding guidelines.

The commands tightly integrate with SDK subsystems and command-line infrastructure, providing a robust foundation for static recompilation projects.

---

## References

- Project initialization implementation: [src/rexglue/commands/init_command.cpp:8-187]()  
- Migration implementation and scanning: [src/rexglue/commands/codegen_command.cpp:33-186](), [src/rexglue/commands/migration_scan.cpp:1-~]()  
- Template utilities: [src/rexglue/commands/template_utils.h:9-128]()  
- Manifest parsing: [include/rex/codegen/manifest.h:12-71](), [src/codegen/manifest.cpp:12-161]()  
- CLI setup and registration: [src/rexglue/main.cpp:1-110]()  
- Inja templates for project files:  
  - `app_header.inja`  
  - `manifest_toml.inja`  
  - `cmakelists.inja`  
  - `rexglue_cmake.inja`  

This completes the detailed documentation of the ReXGlue SDK project management commands.

---

# Page: Test Recompiler Command

# Test Recompiler Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/ppc_test_pipeline.cmake](cmake/ppc_test_pipeline.cmake)
- [include/rex/ppc/func.h](include/rex/ppc/func.h)
- [resources/templates/codegen/init_h.inja](resources/templates/codegen/init_h.inja)
- [resources/templates/test/ppc_config_h.inja](resources/templates/test/ppc_config_h.inja)
- [resources/templates/test/ppc_test_cases_cpp.inja](resources/templates/test/ppc_test_cases_cpp.inja)
- [resources/templates/test/ppc_test_decls_h.inja](resources/templates/test/ppc_test_decls_h.inja)
- [resources/templates/test/ppc_test_functions_cpp.inja](resources/templates/test/ppc_test_functions_cpp.inja)
- [src/codegen/CMakeLists.txt](src/codegen/CMakeLists.txt)
- [src/codegen/test_support.cpp](src/codegen/test_support.cpp)
- [src/rexglue/commands/test_recompiler.cpp](src/rexglue/commands/test_recompiler.cpp)
- [src/system/CMakeLists.txt](src/system/CMakeLists.txt)
- [tests/ppc/CMakeLists.txt](tests/ppc/CMakeLists.txt)
- [tests/unit/CMakeLists.txt](tests/unit/CMakeLists.txt)
- [tests/unit/system/achievement_manager_test.cpp](tests/unit/system/achievement_manager_test.cpp)

</details>



## Purpose and Scope

The `test-recompiler` command, invoked as `rexglue recompile-tests`, is a specialized CLI tool designed to generate and validate the PowerPC instruction recompiler test suites. It processes linked PowerPC test binaries and annotated assembly source files containing test specifications, recompiles these test functions into C++ code, and produces Catch2 test cases that verify the correctness of the recompiled functions by comparing output registers and memory states against expected values.

This command is primarily intended for SDK developers during static recompilation development to validate instruction builder correctness and identify regressions. It leverages the PPC test pipeline, including parsing symbol maps, assembling test metadata, recompilation via the codegen pipeline, and templated C++ test case generation.

**Sources:** [src/rexglue/commands/test_recompiler.cpp:1-90](), [tests/ppc/CMakeLists.txt:33-45]()

---

## Command Invocation

The `rexglue recompile-tests` command is typically executed as part of the PPC test build pipeline in the CMake system but can also be run manually:

```bash
rexglue recompile-tests --output=<out-dir> --bin-dir=<bin-dir> --asm-dir=<asm-dir>
```

- `--bin-dir`: Directory containing linked `.bin` test binaries and `.map` symbol files.
- `--asm-dir`: Directory containing assembly `.s` test source files annotated with test specifications.
- `--output`: Directory where generated C++ test code files and headers are placed.

The CMake invocation in `tests/ppc/CMakeLists.txt` uses `add_custom_command` to invoke this command, generating:

- `ppc_test_functions.cpp` - recompiled C++ functions.
- `ppc_test_cases.cpp` - Catch2 test cases exercising the functions.
- `ppc_test_decls.h` - forward declarations of test functions.

**Sources:** [tests/ppc/CMakeLists.txt:33-45](), [src/rexglue/commands/test_recompiler.cpp:21-42]()

---

## Test File Format

### Assembly File Structure and Directives

PowerPC assembly test files (`.s`) contain annotated test instructions with embedded directives as comments using the prefixes:

| Directive       | Format                              | Purpose                                                  |
|-----------------|-----------------------------------|----------------------------------------------------------|
| `#_REGISTER_IN` | `#_REGISTER_IN <reg> <value>`     | Set register `<reg>` to `<value>` prior to test execution. |
| `#_REGISTER_OUT`| `#_REGISTER_OUT <reg> <value>`    | Assert that `<reg>` equals `<value>` after test function runs. |
| `#_MEMORY_IN`   | `#_MEMORY_IN <addr> <hex_bytes>`  | Initialize memory at `<addr>` with the given hex bytes before test. |
| `#_MEMORY_OUT`  | `#_MEMORY_OUT <addr> <hex_bytes>` | Assert that memory at `<addr>` equals the given hex bytes upon test completion. |

- Registers include general-purpose (`r0-r31`), floating-point (`f0-f31`), vector (`v0-v31`), and special registers like the condition register `cr`.
- Vector values (VMX128) are specified as four 32-bit components in brackets, e.g., `[AAAAAAAA, BBBBBBBB, CCCCCCCC, DDDDDDDD]`.
- Floating-point values are recognized via presence of `.` in the value string.
- The condition register (`cr`) output assertions compare the packed 32-bit value reconstructed from individual `cr0-cr7` fields in the `PPCContext`.

Example snippet:
```asm
#_REGISTER_IN r3 0x12345678
#_REGISTER_IN v0 [11111111, 22222222, 33333333, 44444444]
#_REGISTER_OUT cr 0x00000001
#_MEMORY_IN 0x1000 "DE AD BE EF"
#_MEMORY_OUT 0x1000 "DE AD BE EF"
```

**Sources:** [src/rexglue/commands/test_recompiler.cpp:105-149](), [resources/templates/test/ppc_test_cases_cpp.inja:42-61]()

---

### Symbol Map Files

Symbol map files (`.map`) are generated as part of the build process with PowerPC toolchains (e.g., `powerpc-none-elf-nm`). They map function names to guest virtual addresses. The parser in `test_recompiler.cpp` reads these to link test function symbols to addresses.

- The test binaries are linked with a fixed image base, `0x82010000`, defined as `kTestBaseAddress` in the code.
- Symbols beginning with `'.'` or empty names are ignored.
- The parsed map is stored as `std::map<size_t, std::string>` mapping address to symbol name.

**Sources:** [src/rexglue/commands/test_recompiler.cpp:48-86]()

---

## Processing Pipeline

### Overview

The test recompiler command performs the following high-level steps:

1. **Load and parse test binaries and symbol maps from `--bin-dir`.**
2. **Parse annotated assembly source files for test input/output specs from `--asm-dir`.**
3. **Build a `rex::codegen::CodegenContext` and populate a FunctionGraph with discovered test functions.**
4. **Invoke the static recompiler to emit C++ code for the test functions.**
5. **Render Catch2 test case source files using Inja templates, embedding input/output validation logic driven by parsed metadata.**
6. **Output header and source files for inclusion in the PPC instruction test suite build.**

### Detailed Data Flow and Key Components

```mermaid
graph TB
  subgraph "Test Inputs"
    AsmFiles["Assembly *.s files"] -->|ParseTestSpecs() parses| TestSpecs["TestSpec structs"]
    MapFiles["Symbol *.map files"] -->|ParseMapFile() produces| SymbolMap["std::map<size_t,string>"]
  end

  subgraph "Recompiler Setup"
    TestSpecs --> CodegenCtx["rex::codegen::CodegenContext"]
    SymbolMap --> CodegenCtx
  end

  subgraph "Codegen Pipeline"
    CodegenCtx --> FunctionGraph["FunctionGraph"]
    FunctionGraph --> EmitCpp["Emit recompiled C++ functions"]
  end

  subgraph "Test Output Generation"
    TestSpecs --> InjaTemplates["Inja template rendering"]
    EmitCpp --> InjaTemplates
    InjaTemplates --> OutputFiles["ppc_test_*.cpp/.h generated"]
  end
```

- `ParseTestSpecs()` reads `.s` files, extracts function labels, and builds vector/scalar register and memory input/output entries stored as `TestSpec` structures.
- `ParseMapFile()` reads `.map` files to provide mapping from guest addresses to symbol names.
- `CodegenContext` loads test binaries and uses `FunctionGraph` to represent and analyze the discovered test function set.
- The static recompiler emits C++ for test functions by scanning instructions and calls.
- Templates generate `ppc_test_cases.cpp` and related files embedding the tests as Catch2 `TEST_CASE` methods which setup inputs, execute recompiled function, then verify expected register and memory outputs.

**Sources:** [src/rexglue/commands/test_recompiler.cpp:50-90](), [src/rexglue/commands/test_recompiler.cpp:173-240](), [tests/ppc/CMakeLists.txt:33-45]()

---

### Phase 1: Binary Loading and Symbol Resolution

- The `.bin` test binary is loaded fully into a memory buffer.
- The `.map` file is parsed with `rex::runtime::ParseNmMap` at base address `0x82010000` to produce symbol-address pairs.
- A `rex::codegen::CodegenContext` instance is created to hold the binary view and function graph.
- Test functions are filtered by prefixes (e.g., `test_`) and registered into the graph with address and size.
- Call edges inside the test functions are discovered by decoding instructions and scanning for branch-with-link (`bl`) instructions.

**Sources:** [src/rexglue/commands/test_recompiler.cpp:72-114](), [src/codegen/test_support.cpp:54-115]()

---

### Phase 2: Test Specification Parsing

- Test assembly files are parsed line-by-line.
- Block and line comments are stripped.
- Function labels are matched against known symbols.
- Directives (`#_REGISTER_IN`, `#_REGISTER_OUT`, `#_MEMORY_IN`, `#_MEMORY_OUT`) are extracted and parsed for inputs and expected outputs.
- Registers may be scalar, floating-point, or vector, with vector registers parsed into arrays of hex strings representing the 4x32-bit lanes.
- Memory directives define initialization or expected memory content as hex byte arrays.
- Tests are renamed hierarchically according to convention for grouping.

**Sources:** [src/rexglue/commands/test_recompiler.cpp:121-236]()

---

## Generated Output Files

The recompiler test command generates the following files in the specified output directory using Inja templates from `resources/templates/test/`:

| File                   | Template                     | Description                            |
|------------------------|------------------------------|------------------------------------|
| `ppc_test_decls.h`      | `ppc_test_decls_h.inja`      | Forward declarations of all test functions (`DECLARE_REX_FUNC`). |
| `ppc_test_functions.cpp`| `ppc_test_functions_cpp.inja`| C++ implementations of recompiled test functions, including forward declarations. |
| `ppc_test_cases.cpp`    | `ppc_test_cases_cpp.inja`    | Catch2 test cases calling the recompiled functions, setting up inputs, and asserting outputs. |
| `ppc_config.h`          | `ppc_config_h.inja`          | Configuration defining test memory layout, image base, and loading/macros for test runtime. |

The templates insert the parsed test metadata and generated code snippets to produce a fully functional C++ test suite driver.

**Sources:** [resources/templates/test/ppc_test_decls_h.inja:1-9](), [resources/templates/test/ppc_test_functions_cpp.inja:1-14](), [resources/templates/test/ppc_test_cases_cpp.inja:1-94](), [resources/templates/test/ppc_config_h.inja:1-32]()

---

## Test Execution Environment and Verification Logic

### Test Setup

- Each Catch2 test case initializes a fresh `PPCContext` and `rex::memory::Memory` instance.
- Memory is allocated as a fixed heap region starting at address `0x10000` with size `0x10000000` to cover test binary addresses (beyond 0x82010000 as shifted).
- Input registers and memory locations are initialized per test specs.
- The recompiled test function is invoked with the initialized context and memory base.

### Output Verification

- After execution, output registers are checked against expected values using `REQUIRE()` macros.
- Condition registers are reconstructed from the individual `cr0-cr7` fields and compared to the 32-bit expected CR value.
- Vector registers are checked lane-by-lane against expected hex values.
- Memory outputs are validated byte-for-byte.
- Floating-point and vector nuances (endian swapping) are handled by the runtime macros and memory model.

```mermaid
graph LR
  subgraph "Catch2 Test Flow"
    SubgraphSetup["rex::memory::Memory + PPCContext initialization"] --> InitRegs["Set input registers and memory"]
    InitRegs --> RunFunc["Call recompiled function (test_symbol)"]
    RunFunc --> VerifyRegs["Assert output registers"]
    RunFunc --> VerifyMem["Assert output memory"]
  end
```

**Sources:** [resources/templates/test/ppc_test_cases_cpp.inja:14-75]()

---

## Build System Integration

The PPC test recompilation pipeline is integrated into the SDK build with CMake and controlled by `tests/ppc/CMakeLists.txt`:

- Assembly source test files are globbed with `file(GLOB ASM_FILES ...)` from `asm/` directory.
- The `rexglue recompile-tests` command is bound to a `add_custom_command` which generates `.cpp`/.h files for Catch2 compilation.
- `ppc_tests` executable is then built from the generated sources and linked against `rexruntime`, `Catch2::Catch2WithMain`, and SIMD libraries.
- On Windows, delay-loading options for graphics DLLs are added to allow headless test runs.
- The tests run in CI and verify the instruction-level correctness of the recompiler.

**Sources:** [tests/ppc/CMakeLists.txt:16-101]()

---

# Summary

The `rexglue recompile-tests` command is an automated test suite generation tool that converts annotated PowerPC assembly test functions into compiled C++ routines with integrated Catch2 test cases. It leverages the SDK's codegen pipeline, symbol parsing, and templating to validate recompiler correctness against expected register and memory outputs.

This system ensures the integrity of the PowerPC static recompiler during development and continuous integration by exercising a comprehensive instruction-level test suite from authentic assembly test cases.

---

# References of Key Code Entities

```mermaid
graph TD
    CLI["rexglue recompile-tests CLI command"]
    TestRecompilerCpp["src/rexglue/commands/test_recompiler.cpp"]
    PpcTestPipeline["cmake/ppc_test_pipeline.cmake"]
    CMakeLists["tests/ppc/CMakeLists.txt"]

    CodegenContext["rex::codegen::CodegenContext"]
    FunctionGraph["rex::codegen::FunctionGraph"]
    FunctionScanner["rex::codegen::FunctionScanner"]
    BinaryView["rex::codegen::BinaryView"]

    TestSpecStruct["struct TestSpec"]
    RegValueStruct["struct RegValue"]
    MemValueStruct["struct MemValue"]

    PpcTemplates["resources/templates/test/*.inja"]
    PpcDeclsHeader["ppc_test_decls.h"]
    PpcFunctionsCpp["ppc_test_functions.cpp"]
    PpcTestCasesCpp["ppc_test_cases.cpp"]
    PpcConfigHeader["ppc_config.h"]

    CLI --> TestRecompilerCpp
    CLI --> PpcTestPipeline
    PpcTestPipeline --> CMakeLists

    TestRecompilerCpp --> CodegenContext
    CodegenContext --> FunctionGraph
    FunctionGraph --> FunctionScanner
    FunctionScanner --> BinaryView

    TestRecompilerCpp --> TestSpecStruct
    TestSpecStruct --> RegValueStruct
    TestSpecStruct --> MemValueStruct

    TestRecompilerCpp --> PpcTemplates
    PpcTemplates --> PpcDeclsHeader
    PpcTemplates --> PpcFunctionsCpp
    PpcTemplates --> PpcTestCasesCpp
    PpcTemplates --> PpcConfigHeader
```

---

**Sources:**  
- [src/rexglue/commands/test_recompiler.cpp:1-240]  
- [tests/ppc/CMakeLists.txt:1-101]  
- [resources/templates/test/ppc_test_decls_h.inja:1-10]  
- [resources/templates/test/ppc_test_functions_cpp.inja:1-15]  
- [resources/templates/test/ppc_test_cases_cpp.inja:1-94]  
- [resources/templates/test/ppc_config_h.inja:1-32]  
- [cmake/ppc_test_pipeline.cmake]()

---

# Page: Runtime & Application Framework

# Runtime & Application Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/image_info.h](include/rex/image_info.h)
- [include/rex/rex_app.h](include/rex/rex_app.h)
- [include/rex/runtime.h](include/rex/runtime.h)
- [resources/templates/codegen/init_cpp.inja](resources/templates/codegen/init_cpp.inja)
- [src/rexglue/commands/init_command.cpp](src/rexglue/commands/init_command.cpp)
- [src/rexglue/commands/template_utils.h](src/rexglue/commands/template_utils.h)
- [src/system/runtime.cpp](src/system/runtime.cpp)
- [src/ui/rex_app.cpp](src/ui/rex_app.cpp)

</details>



## Purpose and Scope

This document provides an overview of the runtime environment that executes statically recompiled Xbox 360 code and the application framework used to build recompiled applications. The runtime phase is distinct from the code generation pipeline (covered in [Code Generation Pipeline](#2)) — here we focus on the execution environment that runs the generated C++ code.

The runtime environment consists of two primary components:

- **`rex::Runtime`** — The central coordinator that owns and manages all subsystems (memory, VFS, kernel, graphics, audio, input).
- **`rex::ReXApp`** — The application base class that handles boilerplate setup, windowing, and lifecycle management.

For detailed coverage of specific subsystems, see:
- [Runtime System](#4.1) — `rex::Runtime` class internals and coordination.
- [Application Framework](#4.2) — `ReXApp` lifecycle hooks and customization.
- [Memory Management](#4.3) — Virtual address space and MMIO handling.
- [Virtual File System](#4.4) — VFS device mounting and path resolution.
- [Kernel & System Emulation](#5) — Xbox 360 kernel API implementations.

---

## Architecture Overview

The runtime architecture follows a clear separation of concerns: `rex::Runtime` owns all subsystems, while `ReXApp` manages the application lifecycle, UI integration, and host-platform interactions. Recompiled code executes within this environment, calling kernel exports and accessing memory through the subsystems.

**Runtime and Application Framework Architecture**

```mermaid
graph TB
    subgraph "ApplicationLayer"
        [ConsumerApp]
        [rex_ReXApp_h_ReXApp["rex::ReXApp"]]
        [rex_windowed_app_h_WindowedApp["rex::ui::WindowedApp"]]
    end
    
    subgraph "RuntimeCoordinator"
        [rex_runtime_h_Runtime["rex::Runtime"]]
        [runtime_cpp_Setup["Runtime::Setup"]]
        [runtime_cpp_LaunchModule["Runtime::LaunchModule"]]
    end
    
    subgraph "CoreSubsystems"
        [rex_memory_h_Memory["rex::memory::Memory"]]
        [rex_vfs_h_VirtualFileSystem["rex::filesystem::VirtualFileSystem"]]
        [rex_kernel_state_h_KernelState["rex::system::KernelState"]]
        [rex_function_dispatcher_h_FunctionDispatcher["rex::runtime::FunctionDispatcher"]]
        [rex_export_resolver_h_ExportResolver["rex::runtime::ExportResolver"]]
    end
    
    subgraph "BackendSystems"
        [rex_graphics_h_IGraphicsSystem["rex::system::IGraphicsSystem"]]
        [rex_audio_h_IAudioSystem["rex::system::IAudioSystem"]]
        [rex_input_h_IInputSystem["rex::system::IInputSystem"]]
    end
    
    subgraph "GeneratedCode"
        [RecompiledFunctions]
        [rex_image_info_h_PPCImageInfo["rex::PPCImageInfo"]]
        [rex_ppc_context_h_PPCFuncMapping["PPCFuncMapping"]]
    end
    
    [ConsumerApp] -.->|"inherits"| [rex_ReXApp_h_ReXApp]
    [rex_ReXApp_h_ReXApp] -.->|"inherits"| [rex_windowed_app_h_WindowedApp]
    [rex_ReXApp_h_ReXApp] -->|"owns"| [rex_runtime_h_Runtime]
    
    [rex_runtime_h_Runtime] --> [runtime_cpp_Setup]
    [runtime_cpp_Setup] --> [rex_memory_h_Memory]
    [runtime_cpp_Setup] --> [rex_vfs_h_VirtualFileSystem]
    [runtime_cpp_Setup] --> [rex_kernel_state_h_KernelState]
    [runtime_cpp_Setup] --> [rex_function_dispatcher_h_FunctionDispatcher]
    [runtime_cpp_Setup] --> [rex_export_resolver_h_ExportResolver]
    [runtime_cpp_Setup] --> [rex_graphics_h_IGraphicsSystem]
    [runtime_cpp_Setup] --> [rex_audio_h_IAudioSystem]
    [runtime_cpp_Setup] --> [rex_input_h_IInputSystem]
    
    [rex_runtime_h_Runtime] --> [runtime_cpp_LaunchModule]
    [runtime_cpp_LaunchModule] --> [rex_kernel_state_h_KernelState]
    
    [rex_ReXApp] -->|"provides"| [rex_image_info_h_PPCImageInfo]
    [rex_image_info_h_PPCImageInfo] --> [rex_ppc_context_h_PPCFuncMapping]
    [rex_ppc_context_h_PPCFuncMapping] --> [rex_function_dispatcher_h_FunctionDispatcher]
    
    [RecompiledFunctions] -->|"executes via"| [rex_function_dispatcher_h_FunctionDispatcher]
    [RecompiledFunctions] -->|"accesses"| [rex_memory_h_Memory]
    [RecompiledFunctions] -->|"calls"| [rex_kernel_state_h_KernelState]
```

**Sources:** [include/rex/runtime.h:92-127](), [src/system/runtime.cpp:91-195](), [include/rex/rex_app.h:88-94]()

---

## Runtime Subsystem Coordination

The `rex::Runtime` class acts as the central coordinator, owning all subsystems and managing their dependencies. During `Setup()`, it initializes subsystems in dependency order and wires them together via the `RuntimeConfig` object.

**Runtime::Setup() Initialization Flow**

```mermaid
graph TB
    Start["Runtime::Setup()"]
    ToolMode{"tool_mode?"}
    
    CreateMemory["Create rex::memory::Memory<br/>Initialize virtual space"]
    CreateVFS["Create rex::filesystem::VirtualFileSystem"]
    
    CreateFuncDispatch["Create rex::runtime::FunctionDispatcher<br/>Register func_mappings"]
    
    CreateGraphics["Create rex::system::IGraphicsSystem<br/>(config.graphics)"]
    CreateAudio["Create rex::system::IAudioSystem<br/>(config.audio_factory)"]
    CreateInput["Create rex::system::IInputSystem<br/>(config.input_factory)"]
    
    CreateKernelState["Create rex::system::KernelState<br/>(this)"]
    InitKernel["Call config.kernel_init<br/>Load xboxkrnl/XAM modules"]
    
    CreateExportResolver["Create rex::runtime::ExportResolver"]
    
    SetGlobalInstance["Set rex::Runtime::instance_"]
    Complete["Setup Complete"]
    
    Start --> ToolMode
    ToolMode -->|"No"| CreateMemory
    ToolMode -->|"Yes"| CreateMemory
    
    CreateMemory --> CreateVFS
    CreateVFS --> CreateFuncDispatch
    
    CreateFuncDispatch --> ToolMode
    ToolMode -->|"No"| CreateGraphics
    ToolMode -->|"Yes"| CreateKernelState
    
    CreateGraphics --> CreateAudio
    CreateAudio --> CreateInput
    CreateInput --> CreateKernelState
    
    CreateKernelState --> InitKernel
    InitKernel --> CreateExportResolver
    CreateExportResolver --> SetGlobalInstance
    SetGlobalInstance --> Complete
```

**Sources:** [src/system/runtime.cpp:91-195](), [include/rex/runtime.h:66-75](), [include/rex/runtime.h:155-159]()

### Subsystem Ownership and Dependencies

| Subsystem | Type | Owned By | Dependencies |
|-----------|------|----------|--------------|
| `rex::memory::Memory` | `std::unique_ptr` | `rex::Runtime` | None (created first) [src/system/runtime.cpp:118]() |
| `rex::filesystem::VirtualFileSystem` | `std::unique_ptr` | `rex::Runtime` | None [src/system/runtime.cpp:129]() |
| `rex::runtime::FunctionDispatcher` | `std::unique_ptr` | `rex::Runtime` | `rex::memory::Memory*`, `ExportResolver*` [src/system/runtime.cpp:125-126]() |
| `rex::system::IGraphicsSystem` | `std::unique_ptr` | `rex::Runtime` | Injected via `RuntimeConfig` [src/system/runtime.cpp:182-183]() |
| `rex::system::IAudioSystem` | `std::unique_ptr` | `rex::Runtime` | `rex::runtime::FunctionDispatcher*` (via factory) [src/system/runtime.cpp:155-156]() |
| `rex::system::IInputSystem` | `std::unique_ptr` | `rex::Runtime` | `tool_mode` (via factory) [src/system/runtime.cpp:135-136]() |
| `rex::system::KernelState` | `std::unique_ptr` | `rex::Runtime` | `rex::Runtime*` [src/system/runtime.cpp:132]() |
| `rex::runtime::ExportResolver` | `std::unique_ptr` | `rex::Runtime` | None [src/system/runtime.cpp:123]() |

**Sources:** [include/rex/runtime.h:117-127](), [src/system/runtime.cpp:118-193]()

---

## Application Framework

The `rex::ReXApp` class provides a structured lifecycle for recompiled applications, managing everything from path resolution to window creation and guest thread launching. It uses a series of virtual hooks to allow consumer projects to customize behavior without overriding the core coordination logic.

### Lifecycle Hooks
`ReXApp::OnInitialize` coordinates four primary phases:
1. **SetupEnvironment**: Resolves paths, loads configuration, and initializes logging [src/ui/rex_app.cpp:105-201]().
2. **SetupPresentation**: Initializes the windowing system and graphics backend [src/ui/rex_app.cpp:89]().
3. **OnFinalizePaths**: Allows for wizard-driven path resolution (e.g., asking the user for game data) [include/rex/rex_app.h:128-132]().
4. **ConstructRuntime**: Builds the `rex::Runtime` and loads the guest XEX [src/ui/rex_app.cpp:99]().

**Application Lifecycle Hooks**

| Hook | Purpose | Source |
|------|---------|--------|
| `OnPreSetup` | Modify `RuntimeConfig` before `Runtime::Setup` | [include/rex/rex_app.h:99]() |
| `OnLoadXexImage` | Modify the XEX path before loading | [include/rex/rex_app.h:102]() |
| `OnPostLoadXexImage` | Register recompiled-specific achievements or patches | [include/rex/rex_app.h:152-155]() |
| `OnPreLaunchModule` | Final chance to patch guest memory before execution | [include/rex/rex_app.h:157-159]() |
| `OnPostLaunchModule` | Attach debuggers to the suspended main thread | [include/rex/rex_app.h:161-163]() |

**Sources:** [include/rex/rex_app.h:57-66](), [src/ui/rex_app.cpp:86-103]()

---

## Path Management and Configuration

The SDK manages several distinct path categories via the `PathConfig` struct. These paths are derived from a combination of default values, CLI arguments, and CVAR overrides.

- **`game_data_root`**: The location of game assets (maps to `game:/`) [include/rex/rex_app.h:41]().
- **`user_data_root`**: Where save games and user profiles are stored (maps to `user:/`) [include/rex/rex_app.h:42]().
- **`cache_root`**: Root directory for shader caches and transient data [include/rex/rex_app.h:44]().
- **`metadata_root`**: Directory for SDK-specific assets like achievement icons [include/rex/rex_app.h:45]().

Configuration is handled via the CVAR system. `rex::cvar::LoadConfig` is called early in `SetupEnvironment` to ensure log levels and other system settings are applied before subsystems initialize [src/ui/rex_app.cpp:157-158]().

**Sources:** [include/rex/rex_app.h:40-47](), [src/system/runtime.cpp:31-35](), [src/ui/rex_app.cpp:105-154]()

---

## Execution Flow Summary

1. **Host Entry**: The application starts via `REX_DEFINE_APP`, which instantiates a subclass of `ReXApp` [include/rex/rex_app.h:83-87]().
2. **Path Discovery**: `SetupEnvironment` computes paths and loads the project TOML config [src/ui/rex_app.cpp:105-158]().
3. **Runtime Creation**: `ConstructRuntime` initializes the `rex::Runtime` and all core subsystems [src/system/runtime.cpp:91-195]().
4. **Image Mapping**: `LoadXexImage` maps the recompiled Xbox 360 binary into the guest virtual address space [include/rex/runtime.h:168]().
5. **Guest Execution**: `LaunchModule` creates the main guest thread (`rex::system::XThread`) and begins execution via the `rex::runtime::FunctionDispatcher` [src/ui/rex_app.cpp:101]().

For detailed coverage of subsystem internals, see the child pages:
- [Runtime System](#4.1) — `Runtime` class lifecycle and subsystem management.
- [Application Framework](#4.2) — `ReXApp` hooks and customization patterns.
- [Memory Management](#4.3) — Virtual memory layout and MMIO handling.
- [Virtual File System](#4.4) — Device mounting and path translation.

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/embedded_metadata.h](include/rex/embedded_metadata.h)
- [include/rex/image_info.h](include/rex/image_info.h)
- [include/rex/runtime.h](include/rex/runtime.h)
- [include/rex/system/function_dispatcher.h](include/rex/system/function_dispatcher.h)
- [resources/templates/codegen/init_cpp.inja](resources/templates/codegen/init_cpp.inja)
- [resources/templates/codegen/register_cpp.inja](resources/templates/codegen/register_cpp.inja)
- [src/system/embedded_metadata.cpp](src/system/embedded_metadata.cpp)
- [src/system/function_dispatcher.cpp](src/system/function_dispatcher.cpp)
- [src/system/runtime.cpp](src/system/runtime.cpp)
- [tests/unit/memory/heap_allocation_test.cpp](tests/unit/memory/heap_allocation_test.cpp)
- [tests/unit/system/function_dispatcher_test.cpp](tests/unit/system/function_dispatcher_test.cpp)
- [tests/unit/test_memory.cpp](tests/unit/test_memory.cpp)
- [tests/unit/test_memory.h](tests/unit/test_memory.h)

</details>



This page documents `rex::Runtime`, the central orchestrator that owns and coordinates all SDK subsystems. It covers the Runtime's architecture, initialization phases, the `Setup()` overloads, the `RuntimeConfig` dependency injection model, and subsystem lifecycle management.

---

## Overview

`rex::Runtime` ([include/rex/runtime.h:100-169]()) is the main entry point for recompiled Xbox 360 applications. It owns and manages all SDK subsystems in a strict initialization order, provides dependency injection for platform backends, and exposes a global singleton instance for recompiled code to access.

**Figure 1: Runtime as the central subsystem orchestrator**

```mermaid
graph TB
    subgraph "rex::Runtime"
        R["`Runtime`<br/>Global singleton<br/>instance_"]
    end
    
    subgraph "Core Subsystems"
        M["`memory::Memory`<br/>Guest virtual space"]
        FD["`runtime::FunctionDispatcher`<br/>Function dispatch table"]
        K["`system::KernelState`<br/>Threading, apps, modules"]
        VFS["`filesystem::VirtualFileSystem`<br/>Device mounting"]
        ER["`runtime::ExportResolver`<br/>Variable imports"]
    end
    
    subgraph "Platform Backends (Injected)"
        G["`IGraphicsSystem`<br/>D3D12 or Vulkan"]
        A["`IAudioSystem`<br/>SDL audio backend"]
        I["`IInputSystem`<br/>Platform input"]
    end
    
    subgraph "Lifecycle"
        Setup["`Setup(RuntimeConfig)`<br/>Initialize subsystems"]
        Load["`LoadXexImage(path)`<br/>Load XEX to memory"]
        Shutdown["`Shutdown()`<br/>Teardown in reverse"]
    end
    
    R --> M
    R --> FD
    R --> K
    R --> VFS
    R --> ER
    R --> G
    R --> A
    R --> I
    
    R --> Setup
    R --> Load
    R --> Shutdown
```

Sources: [include/rex/runtime.h:100-169](), [src/system/runtime.cpp:39-195]()

The Runtime is constructed with filesystem root paths ([src/system/runtime.cpp:46-55]()) and activated by calling `Setup()`. After successful initialization, subsystems are accessed through typed accessor methods on the Runtime instance ([include/rex/runtime.h:117-127]()).

### Global Singleton Access

The Runtime follows a singleton pattern with a static `instance_` pointer ([src/system/runtime.cpp:40]()). This global instance is set during the `Setup()` call ([src/system/runtime.cpp:96]()) and is used by static guest functions to resolve indirect calls.

Sources: [include/rex/runtime.h:114](), [src/system/runtime.cpp:40-44](), [src/system/runtime.cpp:96](), [src/system/function_dispatcher.cpp:30-33]()

### RuntimeConfig and Backend Injection

`RuntimeConfig` ([include/rex/runtime.h:66-75]()) is the mechanism by which concrete backend implementations are injected into the Runtime. This keeps the core library decoupled from specific backend implementations like Vulkan or SDL3.

```cpp
struct RuntimeConfig {
  std::unique_ptr<system::IGraphicsSystem> graphics;
  std::string gpu_plugin;
  std::function<std::unique_ptr<system::IAudioSystem>(runtime::FunctionDispatcher*)> audio_factory;
  std::function<std::unique_ptr<system::IInputSystem>(bool tool_mode)> input_factory;
  std::function<void(Runtime*, system::KernelState*)> kernel_init;
  bool tool_mode = false;
};
```

The `audio_factory` receives a `runtime::FunctionDispatcher*` because audio system construction requires the dispatcher reference for interrupt handling ([include/rex/runtime.h:71]()). The `input_factory` receives the `tool_mode` flag so backends can skip hardware initialization when running as an analysis tool ([include/rex/runtime.h:72]()).

Sources: [include/rex/runtime.h:66-75](), [src/system/runtime.cpp:135-147](), [src/system/runtime.cpp:155-167]()

---

## Setup Overloads

The Runtime provides two `Setup()` overloads with distinct purposes:

| Overload | Signature | Use case |
|---|---|---|
| Standard | `Setup(RuntimeConfig config)` | Generic initialization; used by tools or manual loaders |
| ReXGlue | `Setup(const PPCImageInfo& image_info, RuntimeConfig config)` | Statically recompiled apps; registers host function pointers |

**Figure 2: The ReXGlue Setup() path**

```mermaid
flowchart TD
    A["`Runtime::Setup(PPCImageInfo, RuntimeConfig)`"]
    B{"`Setup(config)`"}
    C["`FunctionDispatcher::InitializeFunctionTable(...)`"]
    D["`Loop: image_info.func_mappings[i]`"]
    E["`FunctionDispatcher::SetFunction(guest, host)`"]
    F["`Success`"]
    
    A --> B
    B --> C
    C --> D
    D -->|"each mapping"| E --> D
    D -->|"done"| F
```

Sources: [include/rex/runtime.h:155-158](), [src/system/runtime.cpp:91-195]()

The `PPCImageInfo` parameter contains image boundaries and function mappings produced by the recompiler ([include/rex/image_info.h:41-50]()). This structure is typically generated in a project's `init.cpp` ([resources/templates/codegen/init_cpp.inja:10-30]()).

---

## Subsystem Initialization Order

Subsystems are initialized in a strict sequential order within `Runtime::Setup(RuntimeConfig)` ([src/system/runtime.cpp:91-195]()):

1.  **SEH**: `rex::initialize_seh()` for hardware exception handling ([src/system/runtime.cpp:105]()).
2.  **Clock**: Guest tick frequency is set to 50 MHz ([src/system/runtime.cpp:108-110]()).
3.  **Memory**: `memory::Memory` maps the guest address space ([src/system/runtime.cpp:118-121]()).
4.  **Export Resolver**: `runtime::ExportResolver` for guest symbol lookup ([src/system/runtime.cpp:123]()).
5.  **Dispatcher**: `runtime::FunctionDispatcher` manages guest function calls ([src/system/runtime.cpp:125-127]()).
6.  **VFS**: `rex::filesystem::VirtualFileSystem` for guest path resolution ([src/system/runtime.cpp:129]()).
7.  **Kernel State**: `system::KernelState` manages kernel objects and threads ([src/system/runtime.cpp:132]()).
8.  **Input**: Initialized via `input_factory` ([src/system/runtime.cpp:135-147]()).
9.  **Kernel Init**: Callback `kernel_init` loads HLE modules ([src/system/runtime.cpp:150-152]()).
10. **Audio**: Initialized via `audio_factory` ([src/system/runtime.cpp:155-167]()).
11. **VFS Mounting**: `SetupVfs()` mounts `game:/`, `user:/`, and `update:/` ([src/system/runtime.cpp:170-172]()).
12. **Graphics**: Initialized via `config.graphics` (skipped in `tool_mode`) ([src/system/runtime.cpp:182-193]()).

Sources: [src/system/runtime.cpp:91-195]()

---

## Function Dispatcher

The `FunctionDispatcher` ([include/rex/system/function_dispatcher.h:53-157]()) is the core component responsible for executing recompiled guest code. It maintains a mapping between guest PowerPC addresses and host C++ function pointers.

### Execution Flow
When a guest function is called via `Execute` ([src/system/function_dispatcher.cpp:60-89]()), the dispatcher:
1.  Looks up the host function pointer via `GetFunction(address)` ([src/system/function_dispatcher.cpp:64]()).
2.  Binds the `ThreadState` to the current host thread ([src/system/function_dispatcher.cpp:74]()).
3.  Adjusts the guest stack pointer (`r1`) to provide a safety margin ([src/system/function_dispatcher.cpp:77]()).
4.  Sets a sentinel Link Register (`lr`) value `0xBCBCBCBC` to detect improper returns ([src/system/function_dispatcher.cpp:80]()).
5.  Invokes the host function (`fn`) directly ([src/system/function_dispatcher.cpp:82]()).

### Indirect Function Resolution
Recompiled code uses `ResolveIndirectFunction` ([src/system/function_dispatcher.cpp:42-53]()) when calling a guest function pointer. If the address is not in the function table, it returns an `InvalidFunctionTrap` ([src/system/function_dispatcher.cpp:37-40]()).

### Interrupt Dispatch
`ExecuteInterrupt` ([src/system/function_dispatcher.cpp:142-178]()) handles asynchronous guest calls (e.g., APCs). It acquires the `global_critical_region_` lock ([src/system/function_dispatcher.cpp:148]()) and temporarily clears the TLS pointer in the Processor Control Region (PCR) at `r13` to signify an interrupt context ([src/system/function_dispatcher.cpp:166-168]()).

Sources: [src/system/function_dispatcher.cpp:42-178](), [include/rex/system/function_dispatcher.h:53-157]()

---

## Metadata and VFS

The Runtime provides access to both loose files on disk and assets embedded directly into the executable.

### Embedded Metadata
Assets can be baked into the host binary and registered via `RegisterEmbeddedMetadataAsset` ([include/rex/embedded_metadata.h:28-29]()). The Runtime can retrieve these via `FindEmbeddedMetadata` ([src/system/runtime.cpp:86-89]()), which calls `FindEmbeddedMetadataAsset` ([include/rex/embedded_metadata.h:31-32]()).

### Path Resolution
`FindMetadataPath` ([src/system/runtime.cpp:61-84]()) implements a search strategy for loose metadata files, checking the explicit `metadata_root` first, followed by legacy locations relative to the `game_data_root`.

Sources: [src/system/runtime.cpp:61-89](), [include/rex/embedded_metadata.h:22-34]()

---

## Shutdown Sequence

The `Runtime` destructor ([src/system/runtime.cpp:57-59]()) calls `Shutdown()`. This releases subsystems in reverse initialization order to ensure that dependencies remain valid while hardware backends are closing.

1.  Shutdown `graphics_system_`.
2.  Shutdown `audio_system_`.
3.  Shutdown `input_system_`.
4.  Reset `kernel_state_`, `file_system_`, `function_dispatcher_`, and `memory_`.
5.  Clear global `instance_` pointer.

Sources: [src/system/runtime.cpp:57-59](), [include/rex/runtime.h:165]()

---

# Page: Application Framework

# Application Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/rex_app.h](include/rex/rex_app.h)
- [include/rex/ui/flags.h](include/rex/ui/flags.h)
- [include/rex/ui/sdl_virtual_key.h](include/rex/ui/sdl_virtual_key.h)
- [include/rex/ui/window_listener.h](include/rex/ui/window_listener.h)
- [include/rex/ui/windowed_app_context_sdl.h](include/rex/ui/windowed_app_context_sdl.h)
- [src/rexglue/commands/init_command.cpp](src/rexglue/commands/init_command.cpp)
- [src/rexglue/commands/template_utils.h](src/rexglue/commands/template_utils.h)
- [src/ui/rex_app.cpp](src/ui/rex_app.cpp)
- [src/ui/sdl_virtual_key.cpp](src/ui/sdl_virtual_key.cpp)
- [src/ui/window.cpp](src/ui/window.cpp)
- [src/ui/windowed_app_context_sdl.cpp](src/ui/windowed_app_context_sdl.cpp)
- [src/ui/windowed_app_main_sdl.cpp](src/ui/windowed_app_main_sdl.cpp)

</details>



The Application Framework provides the `ReXApp` base class and project scaffolding infrastructure for building recompiled Xbox 360 applications. It absorbs all initialization boilerplate—runtime setup, window creation, ImGui wiring, module launch, and shutdown—allowing consumer projects to focus on game-specific customization through virtual hooks.

For information about the runtime environment that `ReXApp` manages, see [Runtime System](#4.1). For details on the underlying window and event system, see [User Interface Layer](#7).

---

## Project Structure and Code Generation

The `rexglue init` command generates a minimal project structure with three categories of files: **user-owned** (never overwritten), **SDK-managed** (regenerated by `rexglue migrate`), and **codegen-generated** (created by `rexglue codegen`).

### Directory Layout

```
project_root/
├── CMakeLists.txt           (user-owned)
├── CMakePresets.json        (user-owned)
├── {name}_config.toml       (user-owned)
├── src/
│   ├── main.cpp             (user-owned)
│   └── {name}_app.h         (user-owned, customization point)
├── generated/
│   ├── rexglue.cmake        (SDK-managed, regenerated by migrate)
│   ├── {name}_config.h      (codegen-generated)
│   ├── {name}_init.h        (codegen-generated)
│   └── sources.cmake        (codegen-generated)
└── assets/
    └── default.xex          (user-provided)
```

### File Categories

| File | Category | Regeneration | Purpose |
|------|----------|--------------|---------|
| `CMakeLists.txt` | User-owned | Never | Top-level build configuration. |
| `src/{name}_app.h` | User-owned | Only if missing | Application subclass with hooks [include/rex/rex_app.h:70-87](). |
| `src/main.cpp` | User-owned | Never | Entry point using `REX_DEFINE_APP` [include/rex/rex_app.h:83-86](). |
| `generated/rexglue.cmake` | SDK-managed | Every `migrate` | SDK integration boilerplate. |

**Sources:** [src/rexglue/commands/init_command.cpp:89-197](), [include/rex/rex_app.h:70-87]()

---

### Generated Application Structure

```mermaid
graph TB
    subgraph "User-Owned Files"
        MainCpp["src/main.cpp<br/>REX_DEFINE_APP macro"]
        AppHeader["src/{name}_app.h<br/>MyApp : ReXApp"]
        CMakeLists["CMakeLists.txt<br/>rexglue_setup_target()"]
    end
    
    subgraph "SDK-Managed Files"
        RexglueCMake["generated/rexglue.cmake<br/>find_package(rexglue)<br/>macro definitions"]
    end
    
    subgraph "Codegen-Generated Files"
        ConfigH["generated/{name}_config.h<br/>PPCImageConfig"]
        InitH["generated/{name}_init.h<br/>PPCFuncMapping tables"]
        SourcesCMake["generated/sources.cmake<br/>GENERATED_SOURCES list"]
        RecompiledCode["generated/*.cpp<br/>Recompiled functions"]
    end
    
    MainCpp -->|includes| AppHeader
    MainCpp -->|includes| ConfigH
    MainCpp -->|includes| InitH
    AppHeader -->|inherits| ReXApp["rex::ReXApp"]
    CMakeLists -->|includes| RexglueCMake
    RexglueCMake -->|includes| SourcesCMake
    SourcesCMake -->|lists| RecompiledCode
    ConfigH -->|defines| PPCImageConfig["PPCImageConfig struct"]
    PPCImageConfig -->|passed to| ReXApp
```

**Sources:** [include/rex/rex_app.h:68-87](), [src/rexglue/commands/init_command.cpp:178-190]()

---

### Entry Point Pattern

The generated `src/main.cpp` uses the `REX_DEFINE_APP` macro to register the application factory. The `src/{name}_app.h` header defines the application subclass [include/rex/rex_app.h:68-87]():

```cpp
// Generated src/{name}_app.h (user customizes this)
class MyGameApp : public rex::ReXApp {
 public:
  using rex::ReXApp::ReXApp;
  
  static std::unique_ptr<rex::ui::WindowedApp> Create(
      rex::ui::WindowedAppContext& ctx) {
    return std::unique_ptr<MyGameApp>(new MyGameApp(ctx, "my_game",
        PPCImageConfig));
  }
  
  // Override hooks here:
  // void OnPreSetup(rex::RuntimeConfig& config) override {}
  // void OnPostSetup() override {}
  // void OnCreateDialogs(rex::ui::ImGuiDrawer* drawer) override {}
};
```

**Sources:** [include/rex/rex_app.h:68-87]()

---

## ReXApp Class Architecture

### Class Hierarchy

```mermaid
graph TB
    WindowedApp["rex::ui::WindowedApp<br/>(platform event loop)"]
    WindowListener["rex::ui::WindowListener<br/>(window events)"]
    WindowInputListener["rex::ui::WindowInputListener<br/>(input events)"]
    
    ReXApp["rex::ReXApp<br/>(application base)"]
    
    MyApp["MyGameApp<br/>(consumer subclass)"]
    
    WindowedApp -->|inherits| ReXApp
    WindowListener -->|inherits| ReXApp
    WindowInputListener -->|inherits| ReXApp
    ReXApp -->|inherits| MyApp
    
    PPCImageInfo["PPCImageInfo<br/>(image layout)"]
    RuntimeConfig["RuntimeConfig<br/>(backend factories)"]
    PathConfig["PathConfig<br/>(data paths)"]
    
    ReXApp -->|stores| PPCImageInfo
    ReXApp -->|constructs| Runtime["rex::Runtime"]
    ReXApp -->|constructs| Window["rex::ui::Window"]
    ReXApp -->|constructs| ImGuiDrawer["rex::ui::ImGuiDrawer"]
    
    MyApp -.->|overrides| OnPreSetup["OnPreSetup()"]
    MyApp -.->|overrides| OnPostSetup["OnPostSetup()"]
    MyApp -.->|overrides| OnCreateDialogs["OnCreateDialogs()"]
    MyApp -.->|overrides| OnShutdown["OnShutdown()"]
    MyApp -.->|overrides| OnConfigurePaths["OnConfigurePaths()"]
    MyApp -.->|overrides| OnLoadXexImage["OnLoadXexImage()"]
```

**Sources:** [include/rex/rex_app.h:88-168](), [include/rex/ui/window_listener.h:22-62]()

---

### Core Members and State

The `ReXApp` class maintains the following state as defined in its initialization phases [include/rex/rex_app.h:177-184]():

| Member | Type | Purpose |
|--------|------|---------|
| `runtime_` | `std::unique_ptr<Runtime>` | Core runtime environment [include/rex/rex_app.h:24](). |
| `window_` | `std::unique_ptr<ui::Window>` | Application window [include/rex/rex_app.h:29](). |
| `imgui_drawer_` | `std::unique_ptr<ui::ImGuiDrawer>` | ImGui rendering context [include/rex/rex_app.h:26](). |
| `immediate_drawer_` | `std::unique_ptr<ui::ImmediateDrawer>` | Immediate-mode graphics helper [include/rex/rex_app.h:27](). |

**Sources:** [include/rex/rex_app.h:24-31]()

---

## Application Lifecycle

### Initialization Sequence

The initialization flow spans `ReXApp::OnInitialize()` which coordinates distinct phases [src/ui/rex_app.cpp:86-103]():

1.  **SetupEnvironment**: Resolves paths, loads config TOML, and initializes logging [src/ui/rex_app.cpp:105-201]().
2.  **SetupPresentation**: Creates the window, initializes graphics, and stands up the ImGui drawer.
3.  **OnFinalizePaths**: Hook for wizard-driven path resolution (sync or async) [src/ui/rex_app.cpp:92-97]().
4.  **ConstructRuntime**: Constructs `Runtime`, initializes guest GPU, loads XEX, and sets up the rexcrt heap [src/ui/rex_app.cpp:203]().
5.  **LaunchModule**: Prepares module launch and resumes the guest thread [src/ui/rex_app.cpp:101]().

### Logging Infrastructure

Logging is initialized during `SetupEnvironment` [src/ui/rex_app.cpp:174](). It builds a configuration based on CVARs and category levels parsed from the project TOML [src/ui/rex_app.cpp:161-172](). A `LogCaptureSink` is added to capture logs for the UI console overlay [src/ui/rex_app.cpp:177-178]().

**Sources:** [src/ui/rex_app.cpp:86-103](), [src/ui/rex_app.cpp:105-201](), [include/rex/rex_app.h:57-66]()

---

### Platform Main Entry Points

The SDK provides entry points that bridge the OS `main` to the `WindowedApp` framework via SDL3.

#### RunWindowedApp
The core entry logic resides in `RunWindowedApp`, which initializes CVARs, early logging, and the `SDLWindowedAppContext` [src/ui/windowed_app_main_sdl.cpp:39-79](). It creates the application instance via the factory registered by `REX_DEFINE_APP` [src/ui/windowed_app_main_sdl.cpp:58]().

#### Windows (wWinMain)
On Windows, `wWinMain` converts wide-character arguments to UTF-8 using `WideArgsToUtf8` before calling `RunWindowedApp` [src/ui/windowed_app_main_sdl.cpp:107-125](). It also initializes apartment-threaded COM for shell dialogs [src/ui/windowed_app_main_sdl.cpp:51-56]().

#### POSIX (main)
On POSIX systems, a standard `main` entry point passes arguments directly to `RunWindowedApp` [src/ui/windowed_app_main_sdl.cpp:129-131]().

**Sources:** [src/ui/windowed_app_main_sdl.cpp:39-131](), [src/ui/windowed_app_context_sdl.cpp:87-97]()

---

## Virtual Hook Reference

### Path & Runtime Configuration

| Hook | Call Phase | Purpose |
|------|------------|---------|
| `OnConfigurePaths` | `SetupEnvironment` | Adjust game/user/update paths programmatically [include/rex/rex_app.h:115](). |
| `OnPreSetup` | `ConstructRuntime` | Modify `RuntimeConfig` (backends/factories) before setup [include/rex/rex_app.h:99](). |
| `OnFinalizePaths` | Post-Presentation | Resolve paths from user input via ImGui dialogs [include/rex/rex_app.h:128-132](). |

### Image & Module Lifecycle

| Hook | Call Phase | Purpose |
|------|------------|---------|
| `OnLoadXexImage` | `ConstructRuntime` | Modify the XEX image path before loading [include/rex/rex_app.h:102](). |
| `OnPostLoadXexImage` | `ConstructRuntime` | Apply data patches to the loaded image in guest memory [include/rex/rex_app.h:155](). |
| `OnPreLaunchModule` | `LaunchModule` | Final chance to patch guest code before thread creation [include/rex/rex_app.h:159](). |
| `OnPostLaunchModule` | `LaunchModule` | Thread created but suspended; attach debuggers here [include/rex/rex_app.h:163](). |
| `OnGuestThreadExit` | Post-Exit | Cleanup resources dependent on the guest runtime [include/rex/rex_app.h:167](). |

**Sources:** [include/rex/rex_app.h:99-167]()

---

## UI and Input Integration

### ImGui Drawer
The `ImGuiDrawer` manages the ImGui context and dialog rendering. `ReXApp` creates standard overlays for console, settings, and debug information [src/ui/rex_app.cpp:25-28](). Subclasses can add custom dialogs via the `OnCreateDialogs` hook [include/rex/rex_app.h:108]().

### Input Mapping
Input events are received from the `Window` and dispatched to `WindowInputListener` [include/rex/ui/window_listener.h:48-62](). SDL scancodes are translated to Win32-style `VirtualKey` codes via `TranslateSDLScancode` for consumption by the guest and UI systems [src/ui/sdl_virtual_key.cpp:18-132]().

**Sources:** [include/rex/rex_app.h:108](), [src/ui/sdl_virtual_key.cpp:18-132](), [include/rex/ui/window_listener.h:48-62](), [src/ui/windowed_app_context_sdl.cpp:140-171]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/kernel/crt/heap.h](include/rex/kernel/crt/heap.h)
- [include/rex/kernel/xboxkrnl/threading.h](include/rex/kernel/xboxkrnl/threading.h)
- [include/rex/memory/ring_buffer.h](include/rex/memory/ring_buffer.h)
- [include/rex/system/flags.h](include/rex/system/flags.h)
- [include/rex/system/kernel_module.h](include/rex/system/kernel_module.h)
- [include/rex/system/user_module.h](include/rex/system/user_module.h)
- [include/rex/system/util/native_list.h](include/rex/system/util/native_list.h)
- [include/rex/system/xmemory.h](include/rex/system/xmemory.h)
- [include/rex/system/xmodule.h](include/rex/system/xmodule.h)
- [include/rex/system/xtimer.h](include/rex/system/xtimer.h)
- [src/core/ring_buffer.cpp](src/core/ring_buffer.cpp)
- [src/kernel/crt/heap.cpp](src/kernel/crt/heap.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_module.cpp](src/kernel/xboxkrnl/xboxkrnl_module.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_modules.cpp](src/kernel/xboxkrnl/xboxkrnl_modules.cpp)
- [src/system/gpu_plugin_loader.cpp](src/system/gpu_plugin_loader.cpp)
- [src/system/kernel_module.cpp](src/system/kernel_module.cpp)
- [src/system/mmio_handler.cpp](src/system/mmio_handler.cpp)
- [src/system/user_module.cpp](src/system/user_module.cpp)
- [src/system/xmemory.cpp](src/system/xmemory.cpp)
- [src/system/xtimer.cpp](src/system/xtimer.cpp)

</details>



This page documents the ReXGlue memory management subsystem, which emulates the Xbox 360's virtual address space and provides heap allocation, address translation, and MMIO handling for recompiled code. The memory system is implemented by the `rex::memory::Memory` class and manages both virtual and physical memory heaps with file-backed mapping to host memory.

## Virtual Address Space Layout

The Xbox 360 memory model is divided into multiple address ranges with different properties. ReXGlue models this using a file-backed mapping with separate heap regions. The address space is initialized to accommodate the entire 4GB guest space plus a 512MB physical mapping [src/system/xmemory.cpp:134-142]().

### Guest Memory Map

| Address Range | Size | Page Size | Description |
|---------------|------|-----------|-------------|
| `0x00000000 - 0x3FFFFFFF` | 1024MB | 4KB | Virtual guest pages [src/system/xmemory.cpp:52-52]() |
| `0x40000000 - 0x7FFFFFFF` | 1024MB | 64KB | Virtual guest pages [src/system/xmemory.cpp:53-53]() |
| `0x80000000 - 0x8BFFFFFF` | 192MB | 64KB | XEX image pages [src/system/xmemory.cpp:54-54]() |
| `0x8C000000 - 0x8FFFFFFF` | 64MB | 64KB | XEX encrypted pages [src/system/xmemory.cpp:55-55]() |
| `0x90000000 - 0x9FFFFFFF` | 256MB | 4KB | XEX pages [src/system/xmemory.cpp:56-56]() |
| `0xA0000000 - 0xBFFFFFFF` | 512MB | 64KB | Physical pages (aliased) [src/system/xmemory.cpp:57-57]() |
| `0xC0000000 - 0xDFFFFFFF` | 512MB | 16MB | Physical pages (aliased) [src/system/xmemory.cpp:58-58]() |
| `0xE0000000 - 0xFFFFFFFF` | ~512MB | 4KB | Physical pages (aliased) [src/system/xmemory.cpp:59-59]() |

**Sources:** [src/system/xmemory.cpp:46-80](), [include/rex/system/xmemory.h:51-68]()

## Memory System Architecture

The `Memory` class manages the guest address space by creating a file mapping and mapping multiple views into the host's 64-bit address space [src/system/xmemory.cpp:143-149]().

### Code-to-System Mapping

The following diagram bridges the natural language concepts of memory management to the specific C++ entities in the SDK.

Title: "Memory Management Entity Mapping"
```mermaid
graph TB
    subgraph "HostOSInterface"
        FileMap["rex::memory::CreateFileMappingHandle"]
        MapViews["rex::memory::Memory::MapViews"]
    end

    subgraph "CoreMemoryEntity"
        Memory["rex::memory::Memory"]
        VBase["virtual_membase_"]
        PBase["physical_membase_"]
    end

    subgraph "HeapManagement"
        BaseHeap["rex::memory::BaseHeap"]
        PageTable["rex::memory::PageEntry"]
        VirtualHeap["rex::memory::VirtualHeap"]
        PhysicalHeap["rex::memory::PhysicalHeap"]
    end

    Memory -->|"manages"| VBase
    Memory -->|"manages"| PBase
    Memory -->|"contains"| BaseHeap
    BaseHeap -->|"uses"| PageTable
    VirtualHeap --|> BaseHeap
    PhysicalHeap --|> BaseHeap
    
    MapViews -->|"setsup"| VBase
    FileMap -->|"backs"| Memory
```

**Sources:** [src/system/xmemory.cpp:95-182](), [include/rex/system/xmemory.h:133-184]()

## Heap Management

### BaseHeap
`BaseHeap` is the abstract base for all page-based allocators. It maintains a `page_table_` of `PageEntry` structures [include/rex/system/xmemory.h:133-160]().

*   **PageEntry**: A 64-bit union storing base address, region page count, protection bits (allocation and current), and state (reserve/commit) [include/rex/system/xmemory.h:113-130]().
*   **Allocation APIs**:
    *   `Alloc`: Standard allocation with alignment and strategy (top-down/bottom-up) [include/rex/system/xmemory.h:175-176]().
    *   `AllocFixed`: Allocation at a specific guest address [include/rex/system/xmemory.h:181-182]().

### ReXHeap (o1heap)
For fine-grained CRT allocations (e.g., `RtlAllocateHeap`), the SDK uses `ReXHeap`, which wraps the `o1heap` constant-time allocator [src/kernel/crt/heap.cpp:14-19](). It manages memory in `HeapSegment` blocks [include/rex/kernel/crt/heap.h:50-54]().

To support `RtlSizeHeap`, `ReXHeap` prepends a `SizeHeader` to every allocation to track the original requested size [src/kernel/crt/heap.cpp:36-43]().

### Physical Heap Offset Workaround
On Windows and Apple Silicon, host memory allocation granularity is coarser than 4KB (64KB and 16KB respectively). This creates issues when mapping guest physical ranges that use smaller page sizes (like 4KB at `0xE0000000`). ReXGlue implements a `PhysicalHostOffset` in `rex::memory::detail` to shift the host pointer relative to `membase_` to align with host granularity [include/rex/system/xmemory.h:41-47]().

The recompiled code and runtime helpers use this offset during address translation via `GuestPtr` [include/rex/system/xmemory.h:57-59]().

**Sources:** [src/kernel/crt/heap.cpp:30-65](), [include/rex/system/xmemory.h:29-59]()

## MMIO Handling

Memory-Mapped I/O is handled by the `MMIOHandler`. While standard memory access is direct via pointer arithmetic, specific ranges can be registered to trigger callbacks [src/system/mmio_handler.cpp:28-32]().

Title: "MMIO Access Flow"
```mermaid
graph LR
    subgraph "AccessDetection"
        CheckLoad["MMIOHandler::CheckLoad"]
        CheckStore["MMIOHandler::CheckStore"]
    end

    subgraph "Registration"
        RegRange["MMIOHandler::RegisterRange"]
        RangeList["mapped_ranges_"]
    end

    subgraph "Execution"
        ReadCB["MMIOReadCallback"]
        WriteCB["MMIOWriteCallback"]
    end

    RegRange --> RangeList
    CheckLoad -->|"Lookup"| RangeList
    CheckStore -->|"Lookup"| RangeList
    RangeList -->|"Invoke"| ReadCB
    RangeList -->|"Invoke"| WriteCB
```

**Sources:** [src/system/mmio_handler.cpp:82-124](), [include/rex/system/mmio_handler.h:22-29]()

### Instruction Decoding
For host-side exceptions (e.g., access violations on guarded memory), the `MMIOHandler` includes `TryDecodeLoadStore` to parse x86-64 instructions (like `MOV`, `MOVBE`) and determine if they were load or store operations and whether they involved byte-swapping [src/system/mmio_handler.cpp:126-169]().

## Xbox Kernel Memory APIs

The kernel handles loading modules into guest memory via `UserModule` and `XexModule` [src/system/user_module.cpp:131-158](). When a module is loaded, its headers are copied to guest memory via `SystemHeapAlloc` [src/system/user_module.cpp:201-204]().

### Module Memory Management

| Kernel Export | Internal Implementation | Description |
|---------------|-------------------------|-------------|
| `XexLoadImage` | `XexLoadImage_entry` | Loads a module and increments `load_count` [src/kernel/xboxkrnl/xboxkrnl_modules.cpp:86-122]() |
| `XexUnloadImage` | `XexUnloadImage_entry` | Decrements `load_count` and unloads if zero [src/kernel/xboxkrnl/xboxkrnl_modules.cpp:124-149]() |
| `XexGetModuleSection` | `XexGetModuleSection_entry` | Retrieves guest address and size of a module section [src/kernel/xboxkrnl/xboxkrnl_modules.cpp:66-84]() |

**Sources:** [src/system/user_module.cpp:180-207](), [src/kernel/xboxkrnl/xboxkrnl_modules.cpp:46-151]()

## Guest Memory Access in Recompiled Code

Recompiled code and runtime hooks access guest memory using the `virtual_membase_` pointer.

### Ring Buffers
The SDK provides a `RingBuffer` class for high-performance memory streaming, commonly used by the GPU command processor. It supports direct `ReadAndSwap<uint32_t>` for efficient processing of big-endian guest data on little-endian hosts [include/rex/memory/ring_buffer.h:131-142]().

### Pointer Translation
ReXGlue provides a `GuestPtr` helper for kernel code and hooks to safely translate guest addresses to host pointers using the same logic as the recompiler, including the `PhysicalHostOffset` adjustment [include/rex/system/xmemory.h:53-59]().

Title: "Pointer Translation and Marshaling"
```mermaid
graph TD
    subgraph "GuestSpace"
        GAddr["Guest Address (u32)"]
    end

    subgraph "TranslationLogic"
        GPTR["rex::memory::GuestPtr"]
        PHO["detail::PhysicalHostOffset"]
    end

    subgraph "HostSpace"
        HAddr["Host Pointer (u8*)"]
        VMB["virtual_membase_"]
    end

    GAddr --> GPTR
    PHO --> GPTR
    VMB --> GPTR
    GPTR --> HAddr
```

**Sources:** [include/rex/memory/ring_buffer.h:28-144](), [include/rex/system/xmemory.h:41-59]()

---

# Page: Virtual File System

# Virtual File System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/filesystem/device.h](include/rex/filesystem/device.h)
- [include/rex/filesystem/devices/stfs_xbox.h](include/rex/filesystem/devices/stfs_xbox.h)
- [include/rex/filesystem/entry.h](include/rex/filesystem/entry.h)
- [include/rex/filesystem/file.h](include/rex/filesystem/file.h)
- [include/rex/filesystem/vfs.h](include/rex/filesystem/vfs.h)
- [include/rex/graphics/pipeline/shader/shader.h](include/rex/graphics/pipeline/shader/shader.h)
- [src/filesystem/devices/disc_image_device.cpp](src/filesystem/devices/disc_image_device.cpp)
- [src/filesystem/devices/disc_image_file.cpp](src/filesystem/devices/disc_image_file.cpp)
- [src/filesystem/devices/host_path_device.cpp](src/filesystem/devices/host_path_device.cpp)
- [src/filesystem/devices/host_path_entry.cpp](src/filesystem/devices/host_path_entry.cpp)
- [src/filesystem/devices/host_path_file.cpp](src/filesystem/devices/host_path_file.cpp)
- [src/filesystem/devices/null_device.cpp](src/filesystem/devices/null_device.cpp)
- [src/filesystem/devices/null_file.cpp](src/filesystem/devices/null_file.cpp)
- [src/filesystem/devices/stfs_container_device.cpp](src/filesystem/devices/stfs_container_device.cpp)
- [src/filesystem/devices/stfs_container_file.cpp](src/filesystem/devices/stfs_container_file.cpp)
- [src/filesystem/entry.cpp](src/filesystem/entry.cpp)
- [src/filesystem/vfs_dump.cpp](src/filesystem/vfs_dump.cpp)
- [src/filesystem/virtual_file_system.cpp](src/filesystem/virtual_file_system.cpp)
- [src/system/util/xdbf_utils.cpp](src/system/util/xdbf_utils.cpp)
- [src/system/xfile.cpp](src/system/xfile.cpp)

</details>



## Purpose and Scope

This document describes the Virtual File System (VFS) architecture that maps host directories and container files to Xbox 360 device paths. The VFS enables recompiled games to access content through standard Xbox 360 path conventions (`game:\`, `d:\`, `update:\`) by abstracting the underlying storage into a unified tree of devices and entries. It covers path resolution, device mounting, and specific implementations like `HostPathDevice`, `STFS` containers, and `DiscImageDevice`.

## Overview

The VFS (`rex::filesystem::VirtualFileSystem`) is a device-based abstraction layer. It manages a collection of `Device` objects, each responsible for a specific subtree of the global virtual namespace [src/filesystem/virtual_file_system.cpp:34-50](). It also handles symbolic links (e.g., `game:` → `\Device\Harddisk0\Partition1`) to ensure compatibility with guest code expectations [src/filesystem/virtual_file_system.cpp:52-84]().

### VFS Architecture

**VFS Code Entity Space**

```mermaid
graph TB
    subgraph "Core VFS Management"
        VFS["VirtualFileSystem"]
        VFS_Resolve["VirtualFileSystem::ResolvePath()"]
        VFS_Open["VirtualFileSystem::OpenFile()"]
    end
    
    subgraph "Abstraction Layer"
        Device["Device (Interface)"]
        Entry["Entry (Interface)"]
        File["File (Interface)"]
    end
    
    subgraph "Implementations"
        HostPathDev["HostPathDevice"]
        HostPathEnt["HostPathEntry"]
        StfsDev["StfsContainerDevice"]
        StfsEnt["StfsContainerEntry"]
        DiscDev["DiscImageDevice"]
        NullDev["NullDevice"]
    end

    VFS -->|"owns"| Device
    Device -->|"manages"| Entry
    Entry -->|"creates"| File
    
    HostPathDev --|> Device
    StfsDev --|> Device
    DiscDev --|> Device
    NullDev --|> Device
    
    HostPathEnt --|> Entry
    StfsEnt --|> Entry
```

**Sources:** [include/rex/filesystem/vfs.h:29-57](), [src/filesystem/virtual_file_system.cpp:25-50](), [include/rex/filesystem/device.h:23-50](), [src/filesystem/devices/stfs_container_device.cpp:25-35]()

## Path Resolution and Symbolic Links

The VFS resolves guest paths through a multi-stage process: normalization, symbolic link expansion, device lookup, and internal device resolution.

### Resolution Logic
1.  **Normalization**: The path is canonicalized using `rex::string::utf8_canonicalize_guest_path` [src/filesystem/virtual_file_system.cpp:109-109]().
2.  **Symlink Expansion**: `ResolveSymbolicLink` recursively replaces prefixes (e.g., `game:\` becomes `\Device\Harddisk0\Partition1\`) [src/filesystem/virtual_file_system.cpp:86-103]().
3.  **Device Matching**: The VFS searches its `devices_` list for the longest matching mount path [src/filesystem/virtual_file_system.cpp:119-122]().
4.  **Device-Specific Resolution**: The remaining relative path is passed to `Device::ResolvePath` [src/filesystem/virtual_file_system.cpp:133-134]().

**Path Resolution Data Flow**

```mermaid
graph TD
    Input["Input Path:<br/>'game:\\default.xex'"]
    Norm["Normalized:<br/>'game:\\default.xex'"]
    Sym["Symlink Resolved:<br/>'\\Device\\Harddisk0\\Partition1\\default.xex'"]
    DevFind["Find Device:<br/>'\\Device\\Harddisk0\\Partition1'"]
    RelPath["Relative Path:<br/>'\\default.xex'"]
    HostMap["HostPathDevice::ResolvePath()"]
    Result["Entry* (HostPathEntry)"]

    Input --> Norm
    Norm --> Sym
    Sym --> DevFind
    DevFind --> RelPath
    RelPath --> HostMap
    HostMap --> Result
```

**Sources:** [src/filesystem/virtual_file_system.cpp:86-154](), [include/rex/filesystem/vfs.h:56-56]()

## Device Implementations

### HostPathDevice
`HostPathDevice` maps a virtual path directly to a directory on the host machine's file system. It is the primary device used for `game:` and `user:` data.

*   **Initialization**: It creates the host directory if it doesn't exist (and is not read-only) and builds an in-memory tree of `HostPathEntry` objects [src/filesystem/devices/host_path_device.cpp:35-52]().
*   **Lazy Lookup**: Supports case-insensitive resolution by searching host files when an entry is missing from the in-memory tree, accommodating differences between guest expectations and host filesystem casing (e.g., on Linux) [src/filesystem/devices/host_path_device.cpp:68-98]().
*   **Entry Mapping**: `HostPathEntry::Open` creates a `HostPathFile` using `rex::filesystem::FileHandle::OpenExisting` [src/filesystem/devices/host_path_entry.cpp:53-67]().

### STFS and Disc Images
The SDK supports specialized devices for Xbox 360 container formats:
*   **StfsContainerDevice**: Handles STFS (Secure Transacted File System) packages and SVOD (Secure Video Optical Disc) layouts [src/filesystem/devices/stfs_container_device.cpp:89-100](). It supports reading headers via `ReadPackageHeader` without mounting the full container [src/filesystem/devices/stfs_container_device.cpp:41-68](). It parses the `StfsVolumeDescriptor` to locate the file table [include/rex/filesystem/devices/stfs_xbox.h:83-112]().
*   **DiscImageDevice**: Mounts `.iso` or `.gdfx` disc images. It verifies the "GDFX" magic (`MICROSOFT*XBOX*MEDIA`) by probing several likely offsets (e.g., `0x0`, `0xFB20`, `0x20600`) at sector 32 of the game partition [src/filesystem/devices/disc_image_device.cpp:73-89](). It recursively reads GDFX entries to build an internal tree [src/filesystem/devices/disc_image_device.cpp:120-131]().

### NullDevice
The `NullDevice` acts as a "black hole" for I/O. It is initialized with a list of "null paths" that will appear to exist within its virtual root [src/filesystem/devices/null_device.cpp:22-38](). It returns these predefined entries during `ResolvePath` but provides no underlying data [src/filesystem/devices/null_device.cpp:45-60]().

**Sources:** [src/filesystem/devices/host_path_device.cpp:68-98](), [src/filesystem/devices/stfs_container_device.cpp:41-100](), [src/filesystem/devices/disc_image_device.cpp:73-109](), [src/filesystem/devices/null_device.cpp:22-60](), [include/rex/filesystem/devices/stfs_xbox.h:83-112]()

## Kernel Integration

The `XFile` class in the kernel subsystem wraps the VFS `File` and `Entry` objects to provide guest-visible file handles.

*   **Directory Queries**: `XFile::QueryDirectory` uses `Entry::IterateChildren` and a `WildcardEngine` to perform guest-side file searches (e.g., `NtQueryDirectoryFile`) [src/system/xfile.cpp:53-103]().
*   **Memory Access**: `XFile::Read` performs physical-to-virtual translation and checks heap access permissions before calling the underlying `File::ReadSync` [src/system/xfile.cpp:105-164]().

**Sources:** [src/system/xfile.cpp:53-164](), [include/rex/filesystem/entry.h:113-113]()

## VFS Utilities and Debugging

### VFS Dump Utility
The VFS architecture supports dumping the current mount state and file hierarchy through the `Device::Dump` interface.
*   **DiscImageDevice::Dump**: Reports file counts, total size, and GDFX-specific sector info [src/filesystem/devices/disc_image_device.cpp:57-63]().
*   **HostPathDevice::Dump**: Recursively calls `HostPathEntry::Dump` to print the in-memory tree structure [src/filesystem/devices/host_path_device.cpp:54-57]().
*   **Generic Entry Dump**: `Entry::Dump` provides a standardized indented string representation of the filesystem tree [src/filesystem/entry.cpp:38-47]().

### Logging and Debugging
The VFS uses specialized macros for tracing path resolution and errors:
*   `REXFS_TRACE`: Logs successful resolutions, including symlink expansions [src/filesystem/virtual_file_system.cpp:138-143]().
*   `REXFS_DEBUG`: Logs entry misses or specific device probes [src/filesystem/virtual_file_system.cpp:146-150]().
*   `REXFS_ERROR`: Logs critical failures like missing devices for a path [src/filesystem/virtual_file_system.cpp:127-128]().

**Sources:** [src/filesystem/virtual_file_system.cpp:123-154](), [src/filesystem/devices/disc_image_device.cpp:57-63](), [src/filesystem/devices/host_path_device.cpp:54-57](), [src/filesystem/entry.cpp:38-47]()

---

# Page: Kernel & System Emulation

# Kernel & System Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/kernel/init.h](include/rex/kernel/init.h)
- [include/rex/system/kernel_state.h](include/rex/system/kernel_state.h)
- [include/rex/system/xam/app_manager.h](include/rex/system/xam/app_manager.h)
- [include/rex/system/xthread.h](include/rex/system/xthread.h)
- [src/kernel/CMakeLists.txt](src/kernel/CMakeLists.txt)
- [src/kernel/kernel_init.cpp](src/kernel/kernel_init.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_threading.cpp](src/kernel/xboxkrnl/xboxkrnl_threading.cpp)
- [src/system/kernel_state.cpp](src/system/kernel_state.cpp)
- [src/system/xam/app_manager.cpp](src/system/xam/app_manager.cpp)
- [src/system/xsocket.cpp](src/system/xsocket.cpp)
- [src/system/xthread.cpp](src/system/xthread.cpp)

</details>



## Purpose and Scope

The Kernel and System Emulation layer provides the core execution environment for recompiled Xbox 360 applications. It emulates the guest operating system by implementing the `xboxkrnl.exe` and `xam.xex` export libraries, managing guest threads, and maintaining the global system state. This layer acts as the bridge between the recompiled PowerPC code and the host operating system.

This page provides a high-level overview of the emulation architecture. For detailed technical specifications, see the following child pages:
- [KernelState & Thread Management](#5.1) — Details on the `KernelState` singleton, `XThread` lifecycles, and synchronization primitives.
- [Function Dispatcher & Calling Conventions](#5.2) — Technical details on `PPCContext` register mapping and the guest-to-host calling convention.
- [Xbox Kernel Exports (xboxkrnl)](#5.3) — Implementation details for core kernel APIs (memory, I/O, threading).
- [XAM Services](#5.4) — Overview of the Xbox Access Module, including user profiles and content management.

## Architecture Overview

The system emulation is centered around the `KernelState` class, which serves as the central authority for all emulated kernel objects and processes.

**System Emulation Entity Mapping**

```mermaid
graph TB
    subgraph "rex::system namespace (Code Entity Space)"
        KS["KernelState"]
        XT["XThread"]
        FD["FunctionDispatcher"]
        XM["XModule"]
        OT["ObjectTable"]
        AM["xam::AppManager"]
    end

    subgraph "Xbox 360 Concepts (Natural Language Space)"
        Process["Guest Process (Title/System/Idle)"]
        Thread["Guest Thread"]
        Exports["Kernel Exports (xboxkrnl/XAM)"]
        Handles["Object Handles"]
        Apps["System Applications (XGI/XMP)"]
    end

    KS -->|"manages"| Process
    XT -->|"emulates"| Thread
    FD -->|"dispatches"| Exports
    OT -->|"tracks"| Handles
    XM -->|"represents"| Process
    KS -->|"owns"| AM
    AM -->|"registers"| Apps
    
    KS --- FD
    KS --- OT
    XT --- KS
```
**Sources**: [src/system/kernel_state.cpp:53-124](), [include/rex/system/kernel_state.h:184-194](), [src/system/xthread.cpp:56-88](), [src/system/xam/app_manager.cpp:22-26]()

## KernelState & Thread Management

The `KernelState` singleton manages the global guest state, including the `ObjectTable`, `VirtualFileSystem`, and the three primary guest processes: `idle_process`, `system_process`, and `title_process` [src/system/kernel_state.cpp:113-124](). It also initializes the `KernelGuestGlobals` which contains the core object type structures and system-wide spinlocks [src/system/kernel_state.cpp:84-99]().

Guest threads are represented by the `XThread` class, which wraps a host thread and maintains a `PPCContext` for the recompiled code. `XThread` handles:
- **Thread Lifecycle**: Creation, suspension, and termination [src/system/xthread.cpp:138-145](), [src/kernel/xboxkrnl/xboxkrnl_threading.cpp:108-169]().
- **Thread Local Storage (TLS)**: Allocation and management of guest TLS slots [src/system/kernel_state.cpp:142-161]().
- **Processor Control Region (PCR)**: Each thread maintains a guest `X_KPCR` structure [include/rex/system/xthread.h:172-191]().
- **Fibers**: Support for XAPI fibers via host-side fiber switching and `FiberInfo` metadata [include/rex/system/kernel_state.h:175-182]().

For details, see [KernelState & Thread Management](#5.1).

**Sources**: [src/system/kernel_state.cpp:53-124](), [src/system/xthread.cpp:56-88](), [include/rex/system/kernel_state.h:106-133](), [include/rex/system/xthread.h:172-191]()

## Function Dispatcher & Calling Conventions

The `FunctionDispatcher` manages the execution of recompiled guest code. It is initialized by the `KernelState` and used to bridge guest address calls to host function implementations [src/system/kernel_state.cpp:64]().

Key features include:
- **Register Mapping**: Mapping PowerPC registers (r0-r31, f0-f31, etc.) to the `PPCContext` struct [include/rex/system/xthread.h:114-124]().
- **Export Thunking**: Kernel exports are implemented as C++ functions that access the guest state via the `REX_KERNEL_STATE()` macro [include/rex/system/kernel_state.h:72]().
- **Calling Context**: Thread-specific state is managed via `ThreadState` which is bound to the current host thread [include/rex/system/kernel_state.h:30]().

For details, see [Function Dispatcher & Calling Conventions](#5.2).

**Sources**: [src/system/kernel_state.cpp:64](), [include/rex/system/kernel_state.h:66-76](), [src/kernel/xboxkrnl/xboxkrnl_threading.cpp:44-78]()

## Xbox Kernel Exports (xboxkrnl)

The `rexruntime` library implements the core APIs found in `xboxkrnl.exe`. These are the primary interfaces used by guest applications for system interaction [src/kernel/CMakeLists.txt:38-57]().

| Subsystem | Key Responsibility | File Reference |
|-----------|--------------------|----------------|
| **Threading** | Thread creation (`ExCreateThread`), mutexes, and events. | [src/kernel/xboxkrnl/xboxkrnl_threading.cpp:108-169]() |
| **Memory** | Virtual memory allocation and heap management. | [src/kernel/xboxkrnl/xboxkrnl_memory.cpp]() |
| **I/O** | File system operations and asynchronous I/O completion. | [src/kernel/xboxkrnl/xboxkrnl_io.cpp]() |
| **Networking** | Socket management (`XSocket`) and Berkeley-style API. | [src/system/xsocket.cpp:36-61]() |
| **RTL/Misc** | String utilities, error handling, and runtime library functions. | [src/kernel/xboxkrnl/xboxkrnl_rtl.cpp]() |

For details, see [Xbox Kernel Exports (xboxkrnl)](#5.3).

**Sources**: [src/kernel/CMakeLists.txt:38-57](), [src/kernel/xboxkrnl/xboxkrnl_threading.cpp:108-169](), [src/system/xsocket.cpp:36-61]()

## XAM Services

The Xbox Access Module (XAM) provides high-level system services such as user profile management and content management.

- **AppManager**: Manages system applications (XMP, XGI, etc.) and UI overlays [src/system/kernel_state.cpp:67](), [src/kernel/kernel_init.cpp:26-30]().
- **ContentManager**: Handles STFS packages, DLC discovery, and save game management [src/system/kernel_state.cpp:75]().
- **UserProfiles**: Manages signed-in users and their associated metadata [src/system/kernel_state.cpp:68-69]().

For details, see [XAM Services](#5.4).

**Sources**: [src/system/kernel_state.cpp:67-76](), [src/kernel/CMakeLists.txt:5-30](), [src/kernel/kernel_init.cpp:25-35]()

## System Object Management

The kernel uses an `ObjectTable` to track guest handles and their corresponding host-side `XObject` instances.

**Object Translation Flow**

```mermaid
graph LR
    GuestHandle["Guest X_HANDLE (uint32_t)"]
    ObjTable["ObjectTable::LookupObject<T>()"]
    HostObj["XObject (XThread, XEvent, XSocket, etc.)"]
    NativePtr["XObject::GetNativeObject()"]
    GuestStruct["Guest Struct (X_KTHREAD, etc.)"]

    GuestHandle --> ObjTable
    ObjTable --> HostObj
    HostObj --> NativePtr
    NativePtr --> GuestStruct
```

Commonly emulated object types include:
- `ExThreadObjectType`: Tagged as `Thrd` [src/system/kernel_state.cpp:89]().
- `ExEventObjectType`: Tagged as `Evnt` [src/system/kernel_state.cpp:90]().
- `ExMutantObjectType`: Tagged as `Muta` [src/system/kernel_state.cpp:91]().
- `ExSemaphoreObjectType`: Tagged as `Sema` [src/system/kernel_state.cpp:92]().

**Sources**: [src/system/kernel_state.cpp:84-99](), [include/rex/system/kernel_state.h:144-154](), [src/kernel/xboxkrnl/xboxkrnl_threading.cpp:80-106](), [src/system/xsocket.cpp:36-39]()

---

# Page: KernelState & Thread Management

# KernelState & Thread Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/system/kernel_state.h](include/rex/system/kernel_state.h)
- [include/rex/system/thread_state.h](include/rex/system/thread_state.h)
- [include/rex/system/xsemaphore.h](include/rex/system/xsemaphore.h)
- [include/rex/system/xthread.h](include/rex/system/xthread.h)
- [include/rex/system/xtypes.h](include/rex/system/xtypes.h)
- [include/rex/thread.h](include/rex/thread.h)
- [include/rex/thread/atomic.h](include/rex/thread/atomic.h)
- [include/rex/thread/fiber.h](include/rex/thread/fiber.h)
- [include/rex/types.h](include/rex/types.h)
- [src/core/atomic_posix.cpp](src/core/atomic_posix.cpp)
- [src/core/atomic_win.cpp](src/core/atomic_win.cpp)
- [src/core/fiber_posix.cpp](src/core/fiber_posix.cpp)
- [src/core/fiber_win32.cpp](src/core/fiber_win32.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_threading.cpp](src/kernel/xboxkrnl/xboxkrnl_threading.cpp)
- [src/system/kernel_state.cpp](src/system/kernel_state.cpp)
- [src/system/thread_state.cpp](src/system/thread_state.cpp)
- [src/system/xobject.cpp](src/system/xobject.cpp)
- [src/system/xthread.cpp](src/system/xthread.cpp)

</details>



## Purpose and Scope

This document describes the `system::KernelState` class and thread management infrastructure in the ReXGlue SDK. `KernelState` acts as the central coordinator for Xbox 360 kernel emulation, managing threads, processes, synchronization primitives, and providing the global state required by kernel exports.

This page focuses on:
- **KernelState architecture** - Singleton pattern, global state management.
- **Process management** - Title/system/idle processes, TLS allocation.
- **Thread lifecycle** - Creation, execution, suspension, termination.
- **Synchronization primitives** - Events, mutants, semaphores, timers.
- **Asynchronous Procedure Calls (APCs)** - Kernel and user-mode APC delivery.
- **Fiber Management** - Cooperative context switching and guest fiber integration.
- **Overlapped I/O** - Completion logic and deferred delivery.

## KernelState Architecture

`system::KernelState` is created during `Runtime::Setup()` and serves as the global coordinator for Xbox 360 kernel emulation. It manages threads, processes, synchronization objects, and provides access to runtime subsystems.

### KernelState Integration with Runtime

The diagram below illustrates how `KernelState` serves as the bridge between the high-level `Runtime` and the low-level guest memory and object structures.

Title: KernelState Subsystem Overview
```mermaid
graph TB
    ["rex::Runtime"] -->|"owns"| ["system::KernelState"]
    ["system::KernelState"] -->|"accesses"| ["memory::Memory"]
    ["system::KernelState"] -->|"accesses"| ["system::FunctionDispatcher"]
    ["system::KernelState"] -->|"accesses"| ["rex::filesystem::VirtualFileSystem"]
    ["system::KernelState"] -->|"owns"| ["system::util::ObjectTable"]
    ["system::KernelState"] -->|"owns"| ["threads_by_id_ (std::unordered_map)"]
    ["system::KernelState"] -->|"owns"| ["KernelGuestGlobals"]
    ["system::KernelState"] -->|"owns"| ["dpc_list_ (NativeList)"]
    ["system::KernelState"] -->|"owns"| ["dispatch_thread_ (XHostThread)"]
```

**Sources:** [include/rex/system/kernel_state.h:184-205](), [src/system/kernel_state.cpp:53-124]()

### Global Singleton Pattern

`KernelState` uses a singleton pattern to provide global access for kernel exports. The `shared_kernel_state_` pointer is initialized during the constructor [src/system/kernel_state.cpp:53-81](). The `kernel_state()` accessor provides access to this global instance [src/system/kernel_state.cpp:55-57]().

### KernelGuestGlobals Structure

`KernelState` allocates a `KernelGuestGlobals` structure in guest memory that contains process structures, object types, and spinlocks. This ensures that guest code inspecting kernel data structures sees expected values (e.g., pool tags).

| Component | Description |
|-----------|-------------|
| `ExThreadObjectType` | `X_OBJECT_TYPE` with pool tag `'Thrd'`. [src/system/kernel_state.cpp:89]() |
| `ExEventObjectType` | `X_OBJECT_TYPE` with pool tag `'Evnt'`. [src/system/kernel_state.cpp:90]() |
| `idle_process` | `X_KPROCESS` for the idle loop. [src/system/kernel_state.cpp:114]() |
| `title_process` | `X_KPROCESS` for the main game executable. [src/system/kernel_state.cpp:123]() |
| `system_process` | `X_KPROCESS` for kernel-level background tasks. [src/system/kernel_state.cpp:117]() |
| `dispatcher_lock` | `X_KSPINLOCK` used to synchronize access to the dispatcher state. [include/rex/system/kernel_state.h:158]() |
| `UsbdBootEnumerationDoneEvent` | `X_DISPATCH_HEADER` initialized as a signaled NotificationEvent. [src/system/kernel_state.cpp:101-103]() |

**Sources:** [include/rex/system/kernel_state.h:143-163](), [src/system/kernel_state.cpp:83-124]()

## Process Management

ReXGlue emulates three Xbox 360 kernel processes. Each `X_KPROCESS` maintains a thread list, TLS bitmap, and process-specific configuration.

### Process Structure (X_KPROCESS)

The `X_KPROCESS` structure [include/rex/system/kernel_state.h:106-128]() includes critical scheduling and TLS metadata.

| Field | Offset | Description |
|-------|--------|-------------|
| `thread_list` | 0x04 | `X_LIST_ENTRY` for all threads in the process. [include/rex/system/kernel_state.h:108]() |
| `quantum` | 0x0C | Default scheduling quantum (usually 60). [include/rex/system/kernel_state.h:109]() |
| `tls_slot_size` | 0x2C | Total size allocated for TLS slots. [include/rex/system/kernel_state.h:120]() |
| `process_type` | 0x2F | `X_PROCTYPE_IDLE(0)`, `X_PROCTYPE_USER(1)`, `X_PROCTYPE_SYSTEM(2)`. [include/rex/system/kernel_state.h:122]() |
| `tls_slot_bitmap` | 0x30 | 8x `uint32_t` bitmap for TLS slot allocation (256 slots). [include/rex/system/kernel_state.h:123]() |

**Sources:** [include/rex/system/kernel_state.h:106-128](), [src/system/kernel_state.cpp:126-140]()

### TLS Allocation

TLS slots are managed via a bitmap in the `X_KPROCESS`. Allocation occurs by finding the first free bit.

1.  **Initialization**: `SetProcessTLSVars` calculates the `tls_slot_size` and initializes the `tls_slot_bitmap` by marking used slots with 1s in high bits [src/system/kernel_state.cpp:142-161]().
2.  **Process-specific TLS**: Each process maintains its own `tls_static_data_address` and `tls_data_size` [include/rex/system/kernel_state.h:117-118]().

## Thread Management

The `XThread` class (derived from `XObject`) represents a guest thread. It encapsulates a host thread, a guest `X_KTHREAD` structure, and a `ThreadState` for CPU context.

### XThread Architecture

Title: XThread Entity Mapping
```mermaid
graph LR
    ["system::XThread"] -->|"owns"| ["runtime::ThreadState"]
    ["system::XThread"] -->|"wraps"| ["rex::thread::Thread"]
    ["system::XThread"] -->|"references"| ["X_KTHREAD (Guest Memory)"]
    ["runtime::ThreadState"] -->|"contains"| ["PPCContext"]
    ["runtime::ThreadState"] -->|"stores"| ["PCR address (r13)"]
```

**Sources:** [include/rex/system/xthread.h:203-242](), [src/system/xthread.cpp:59-88](), [include/rex/system/thread_state.h:21-45]()

### Thread Creation

Thread creation is initiated via `ExCreateThread_entry` [src/kernel/xboxkrnl/xboxkrnl_threading.cpp:108]().

1.  **Memory Allocation**: `XThread` allocates guest stack space (minimum 16KB) and TLS buffers [src/system/xthread.cpp:77-80]().
2.  **Guest Initialization**: `XThread::InitializeGuestObject` sets up the `X_KTHREAD` header, stack pointers, and self-referencing pointers for wait blocks [src/system/xthread.cpp:206-212]().
3.  **Host Execution**: A native thread is spawned. `XThread::GetCurrentThread()` allows code to retrieve the `XThread` pointer from thread-local storage `current_xthread_tls_` [src/system/xthread.cpp:112-136]().

### APC & DPC Delivery

The ReXGlue kernel supports Asynchronous Procedure Calls (APCs) and Deferred Procedure Calls (DPCs).

*   **APCs**: Defined by the `XAPC` structure (40 bytes). They contain pointers to kernel, rundown, and normal routines [include/rex/system/xthread.h:91-111]().
*   **DPCs**: Defined by the `XDPC` structure [include/rex/system/xthread.h:72-89](). `KernelState` manages a `dpc_list_` and uses a `dispatch_thread_` for processing [src/system/kernel_state.cpp:62-63]().

## Fiber Management

Xbox 360 supports cooperative multitasking via fibers. ReXGlue implements this by mapping guest fibers to host OS fiber primitives.

### Fiber Architecture

When guest code manages fibers:
1.  A `FiberInfo` structure tracks the host-side metadata, including the `rex::thread::Fiber` pointer [include/rex/system/kernel_state.h:175-182]().
2.  The `X_FIBER_CONTEXT` structure (0xA50 bytes) in guest memory stores the register save area and stack pointers [include/rex/system/xthread.h:114-125]().

### Fiber Switching

The `rex::thread::Fiber` class provides the abstraction for switching. `Fiber::ConvertCurrentThread()` must be called before any `SwitchTo` [include/rex/thread/fiber.h:37-45](). On Windows, it uses `SwitchToFiber`; on POSIX, it uses `ucontext` [include/rex/thread/fiber.h:56-67]().

**Sources:** [include/rex/thread/fiber.h:1-70](), [include/rex/system/kernel_state.h:175-182]()

## Synchronization Primitives

The kernel emulates standard NT synchronization objects, all deriving from `XObject`.

| Object Type | Code Entity | Description |
|-------------|-------------|-------------|
| **Event** | `XEvent` | Managed via `ExEventObjectType` in globals. [src/system/kernel_state.cpp:90]() |
| **Mutant** | `XMutant` | Managed via `ExMutantObjectType`. [src/system/kernel_state.cpp:91]() |
| **Semaphore** | `XSemaphore` | Uses `X_KSEMAPHORE` (0x14 bytes) guest structure. [include/rex/system/xsemaphore.h:19-23]() |
| **Timer** | `XTimer` | Managed via `ExTimerObjectType`. [src/system/kernel_state.cpp:93]() |

Synchronization objects often use `X_DISPATCH_HEADER` for signaling state and `X_KWAIT_BLOCK` [include/rex/system/xthread.h:132-140]() for managing threads waiting on the object.

**Sources:** [include/rex/system/kernel_state.h:144-153](), [src/system/kernel_state.cpp:89-98](), [include/rex/system/xsemaphore.h:25-48]()

---

# Page: Function Dispatcher & Calling Conventions

# Function Dispatcher & Calling Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/ppc/context.h](include/rex/ppc/context.h)
- [include/rex/ppc/function.h](include/rex/ppc/function.h)
- [include/rex/system/function_dispatcher.h](include/rex/system/function_dispatcher.h)
- [include/rex/system/thread_state.h](include/rex/system/thread_state.h)
- [include/rex/types.h](include/rex/types.h)
- [resources/templates/codegen/register_cpp.inja](resources/templates/codegen/register_cpp.inja)
- [src/system/function_dispatcher.cpp](src/system/function_dispatcher.cpp)
- [src/system/ppc_types.cpp](src/system/ppc_types.cpp)
- [src/system/thread_state.cpp](src/system/thread_state.cpp)
- [tests/unit/memory/heap_allocation_test.cpp](tests/unit/memory/heap_allocation_test.cpp)
- [tests/unit/system/function_dispatcher_test.cpp](tests/unit/system/function_dispatcher_test.cpp)
- [tests/unit/test_memory.cpp](tests/unit/test_memory.cpp)
- [tests/unit/test_memory.h](tests/unit/test_memory.h)

</details>



## Purpose and Scope

This page documents how guest (PowerPC) functions are invoked in the ReXGlue SDK. It covers the `FunctionDispatcher` mechanism that maps guest addresses to host code, the `PPCContext` structure that maintains CPU state, and the calling conventions between recompiled code and native implementations. This system replaces traditional JIT dispatch with a static table-based lookup optimized for AOT (Ahead-of-Time) recompiled binaries.

---

## System Architecture

The following diagram illustrates the relationship between the guest execution state, the dispatcher, and the memory system.

Title: Function Dispatch System Overview
```mermaid
graph TB
    subgraph "Recompiled Guest Code"
        GenFunc["PPCFunc Implementation<br/>void func(PPCContext&, uint8_t*)"]
        DirectCall["Direct Call: Native C++ Call"]
        IndirectCall["Indirect Call: ResolveIndirectFunction"]
    end
    
    subgraph "Function Dispatcher [rex::runtime::FunctionDispatcher]"
        FuncTable["function_table_ (unordered_map)"]
        ModTables["module_tables_ (vector)"]
        Execute["Execute(ThreadState*, addr)"]
        SetFunc["SetFunction(addr, PPCFunc*)"]
    end
    
    subgraph "CPU State [PPCContext]"
        PPCCtx["PPCContext Structure"]
        GPRs["Register r0-r31"]
        FPRs["FPRs f0-f31"]
        VRs["VRegister v0-v127"]
        XER["XERRegister"]
        CR["CRRegister"]
        FPSCR["FPSCRRegister"]
    end
    
    subgraph "Memory System [rex::memory::Memory]"
        MemBase["virtual_membase()"]
        LoadStore["GuestPtr / load_and_swap"]
    end
    
    GenFunc --> DirectCall
    GenFunc --> IndirectCall
    
    DirectCall --> GenFunc
    IndirectCall --> FD_Resolve["ResolveIndirectFunction"]
    FD_Resolve --> FuncTable
    
    Execute --> FuncTable
    SetFunc --> FuncTable
    SetFunc --> ModTables
    
    GenFunc --> PPCCtx
    PPCCtx --> GPRs
    PPCCtx --> FPRs
    PPCCtx --> VRs
    PPCCtx --> XER
    PPCCtx --> CR
    PPCCtx --> FPSCR
    
    GenFunc --> LoadStore
    LoadStore --> MemBase
    
    Execute --> PPCCtx
```

**Sources:**
- [include/rex/ppc/context.h:223-232]()
- [include/rex/system/function_dispatcher.h:53-113]()
- [include/rex/ppc/function.h:103-168]()
- [src/system/function_dispatcher.cpp:42-53]()

---

## PPCContext & ThreadState

The `PPCContext` structure maintains the complete architectural state of the PowerPC CPU. It is aligned to 64 bytes to support SIMD optimizations for vector registers [include/rex/ppc/context.h:223]().

### PPCFunc Signature
All recompiled functions must match the `PPCFunc` type definition:
`using PPCFunc = void(PPCContext& ctx, uint8_t* base);` [include/rex/ppc/func.h:22]().

*   **ctx**: Reference to the thread's CPU state.
*   **base**: The host pointer to the start of the guest's 4GB virtual address space (`virtual_membase`).

### Register Mapping
The context includes:
*   **GPRs**: `r0` through `r31` as `Register` unions (supporting `.u64`, `.u32`, etc.) [include/rex/ppc/context.h:224-232]().
*   **FPRs**: `f0` through `f31` as 64-bit doubles (stored in `Register` union) [include/rex/ppc/context.h:232]().
*   **VRs**: `v0` through `v127` as 128-bit `VRegister` types, aligned to 16 bytes [include/rex/ppc/context.h:124-135]().
*   **Special Registers**: `lr` (Link Register), `ctr` (Count Register), `xer` (`XERRegister`), `cr` (`CRRegister`), and `fpscr` (`FPSCRRegister`) [include/rex/ppc/context.h:60-218]().

### Thread Binding
Each host thread executing guest code must have a `ThreadState` bound to it. This allows native code to retrieve the current context using `ThreadState::Get()->context()` [include/rex/system/thread_state.h:29-33](). `ThreadState` uses thread-local storage to track the active state per host thread [src/system/thread_state.cpp:22]().

**Sources:**
- [include/rex/ppc/context.h:43-232]()
- [include/rex/system/thread_state.h:21-55]()
- [src/system/thread_state.cpp:21-61]()

---

## Function Dispatcher

The `FunctionDispatcher` (defined in `rex::runtime`) manages the mapping between guest PowerPC addresses and host recompiled functions.

### Initialization & Setup
During module loading, the dispatcher is initialized with the code and image boundaries of the recompiled module [src/system/function_dispatcher.cpp:182-191]().
1.  **Function Table**: A host-side registry `function_table_` (an `unordered_map`) stores guest-to-host mappings [include/rex/system/function_dispatcher.h:135]().
2.  **Module Tracking**: The dispatcher manages `ModuleTableInfo` to track per-module ranges and thunk pools [include/rex/system/function_dispatcher.h:118-125]().
3.  **Registration**: Generated code registers its functions via `IModuleRegistrar::SetFunction` [include/rex/system/function_dispatcher.h:41-51](). Templates like `register_cpp.inja` automate this process during codegen [resources/templates/codegen/register_cpp.inja:16-21]().

### Indirect Function Resolution
In recompiled code, indirect calls (like `bctr`) are handled by `ResolveIndirectFunction(guest_address)` [src/system/function_dispatcher.cpp:42](). This function performs a lookup in the dispatcher to return the host `PPCFunc*`. If no function is found, it returns `InvalidFunctionTrap` [src/system/function_dispatcher.cpp:45-52]().

### Thunk Allocation
The dispatcher can allocate "thunks" in guest memory that point to host functions. This is critical for callbacks where the guest expects a function pointer [include/rex/system/function_dispatcher.h:92]().
*   **Caller Awareness**: `AllocateThunk` uses the `caller_address` to route the thunk to the correct module's thunk pool [tests/unit/system/function_dispatcher_test.cpp:32-57]().
*   **Entrypoint Pool**: `caller_address=0` is reserved for host-initiated allocations, routing to the primary entrypoint module [tests/unit/system/function_dispatcher_test.cpp:59-78]().

### Interrupt & Trap Execution
*   **ExecuteInterrupt**: Invokes guest callbacks (e.g., APCs). It holds the `global_critical_region_` and clears the TLS pointer in the PCR during dispatch [src/system/function_dispatcher.cpp:142-178]().
*   **ExecuteTrap**: Executes guest code on a thread already running guest code, saving and restoring the full `PPCContext` (including `fpscr` guest bits) to match kernel trap-frame delivery [src/system/function_dispatcher.cpp:130-140]().

**Sources:**
- [include/rex/system/function_dispatcher.h:53-157]()
- [src/system/function_dispatcher.cpp:55-203]()
- [tests/unit/system/function_dispatcher_test.cpp:32-168]()

---

## Calling Conventions & Register Usage

ReXGlue follows the standard PowerPC ABI for the Xbox 360, translated to C++ via the `ArgTranslator`.

### Argument Passing
The `ArgTranslator` manages mapping between native C++ types and PowerPC registers/stack [include/rex/ppc/function.h:103]():
*   **Integer/Pointer Arguments**: `r3` through `r10` [include/rex/ppc/function.h:107-128]().
*   **Floating Point Arguments**: `f1` through `f13` [include/rex/ppc/function.h:135-168]().
*   **Overflow Arguments**: Arguments beyond the register count are stored on the guest stack at `r1 + 0x54 + ((arg - 8) * 8)` [include/rex/ppc/function.h:130-131]().

### Host-to-Guest Invocation
When the host initiates execution via `FunctionDispatcher::Execute`, it manually populates the registers:
*   Registers `r3` through `r10` are loaded from the `args[]` array [src/system/function_dispatcher.cpp:97-112]().
*   Stack arguments are byte-swapped and stored in guest memory relative to `r1` [src/system/function_dispatcher.cpp:115-122]().

### Longjmp & Setjmp
The SDK provides `ppc_setjmp` and `ppc_longjmp` to handle guest-level non-local jumps, preserving the necessary `PPCContext` state for the guest application.

**Sources:**
- [include/rex/ppc/function.h:103-230]()
- [src/system/function_dispatcher.cpp:91-128]()
- [include/rex/ppc/context.h:1-22]()

---

## Implementation Diagram: Call Flow

This diagram traces a call from a native host system back into a guest-provided callback using the `Execute` mechanism.

Title: Guest Function Execution Flow
```mermaid
sequenceDiagram
    participant H as Host System
    participant FD as FunctionDispatcher
    participant TS as ThreadState
    participant G as Guest Function (PPCFunc)

    H->>FD: Execute(thread_state, entry_addr, args, arg_count)
    activate FD
    Note right of FD: FD translates args to r3-r10
    FD->>TS: Bind(thread_state)
    Note right of FD: Adjust r1 for stack padding
    FD->>G: Invoke: fn(*ctx, base)
    activate G
    Note over G: Execution in recompiled C++
    G-->>FD: Return
    deactivate G
    Note right of FD: Restore r1 and previous Bind
    FD-->>H: Return ctx.r3.u64 (Result)
    deactivate FD
```

**Sources:**
- [include/rex/system/function_dispatcher.h:66-68]()
- [src/system/function_dispatcher.cpp:60-128]()
- [include/rex/ppc/function.h:171-206]()

---

# Page: Xbox Kernel Exports (xboxkrnl)

# Xbox Kernel Exports (xboxkrnl)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/string.h](include/rex/string.h)
- [include/rex/system/export_resolver.h](include/rex/system/export_resolver.h)
- [include/rex/system/kernel_state.h](include/rex/system/kernel_state.h)
- [include/rex/system/xevent.h](include/rex/system/xevent.h)
- [include/rex/system/xthread.h](include/rex/system/xthread.h)
- [src/core/math_gcc.cpp](src/core/math_gcc.cpp)
- [src/core/threading_posix.cpp](src/core/threading_posix.cpp)
- [src/kernel/crt/string.cpp](src/kernel/crt/string.cpp)
- [src/kernel/export_table_post.inc](src/kernel/export_table_post.inc)
- [src/kernel/export_table_pre.inc](src/kernel/export_table_pre.inc)
- [src/kernel/xam/apps/xmp_app.cpp](src/kernel/xam/apps/xmp_app.cpp)
- [src/kernel/xam/export_table.inc](src/kernel/xam/export_table.inc)
- [src/kernel/xam/xam_input.cpp](src/kernel/xam/xam_input.cpp)
- [src/kernel/xam/xam_misc.cpp](src/kernel/xam/xam_misc.cpp)
- [src/kernel/xam/xam_net.cpp](src/kernel/xam/xam_net.cpp)
- [src/kernel/xboxkrnl/export_table.inc](src/kernel/xboxkrnl/export_table.inc)
- [src/kernel/xboxkrnl/xboxkrnl_crypt.cpp](src/kernel/xboxkrnl/xboxkrnl_crypt.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_error.cpp](src/kernel/xboxkrnl/xboxkrnl_error.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_io.cpp](src/kernel/xboxkrnl/xboxkrnl_io.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_memory.cpp](src/kernel/xboxkrnl/xboxkrnl_memory.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_misc.cpp](src/kernel/xboxkrnl/xboxkrnl_misc.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_ob.cpp](src/kernel/xboxkrnl/xboxkrnl_ob.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_threading.cpp](src/kernel/xboxkrnl/xboxkrnl_threading.cpp)
- [src/system/kernel_state.cpp](src/system/kernel_state.cpp)
- [src/system/xevent.cpp](src/system/xevent.cpp)
- [src/system/xthread.cpp](src/system/xthread.cpp)

</details>



## Purpose and Scope

This page documents the **xboxkrnl.exe** kernel export system, which provides Xbox 360 operating system functions to recompiled game code. These exports implement threading, memory management, I/O, cryptography, and other low-level system services using the `XBOXKRNL_EXPORT` and `REX_HOOK` macro patterns.

The implementation bridges the guest PowerPC (PPC) environment to host C++ code, managing the translation of registers, stack arguments, and pointers while maintaining the state of kernel objects like threads, events, and files. The kernel state is managed via a global `KernelState` singleton accessed through `shared_kernel_state_` [src/system/kernel_state.cpp:53-57]().

**Sources:** [src/kernel/xboxkrnl/xboxkrnl_memory.cpp:26-29](), [src/kernel/xboxkrnl/xboxkrnl_ob.cpp:28-31](), [src/kernel/xboxkrnl/xboxkrnl_io.cpp:32-35](), [src/system/kernel_state.cpp:53-57]()

---

## Threading and Synchronization (`xboxkrnl_threading.cpp`)

The threading subsystem manages guest `XThread` objects, scheduling, and synchronization primitives.

### Thread Creation
`ExCreateThread_entry` is the primary guest entry point for spawning new execution contexts.
- **Process Context:** Determines if the thread belongs to the `title_process` or `system_process` based on `creation_flags` [src/kernel/xboxkrnl/xboxkrnl_threading.cpp:125-130]().
- **Stack Management:** Aligns stack sizes to 16KB pages and defaults to the XEX header's stack size if 0 is provided [src/kernel/xboxkrnl/xboxkrnl_threading.cpp:132-140]().
- **XThread Initialization:** Instantiates a host `XThread` object which manages the underlying host thread or fiber. The kernel registers the thread in the `KernelState` registry during construction [src/kernel/xboxkrnl/xboxkrnl_threading.cpp:142-146](), [src/system/xthread.cpp:86-88]().

### APC and DPC Management
The kernel supports Asynchronous Procedure Calls (APC) and Deferred Procedure Calls (DPC).
- **XAPC Structure:** Stored in guest memory (40 bytes), containing routines for kernel, rundown, and normal execution modes [include/rex/system/xthread.h:91-111]().
- **XDPC Structure:** Used for high-priority system tasks, including thread exit and processor switching [include/rex/system/xthread.h:72-89]().

**Sources:** [src/kernel/xboxkrnl/xboxkrnl_threading.cpp:108-169](), [include/rex/system/xthread.h:58-138](), [src/system/xthread.cpp:82-88]()

---

## Memory Management (`xboxkrnl_memory.cpp`)

The memory subsystem implements NT-style virtual memory management, mapping guest allocation requests to the SDK's internal heap system.

### Virtual Memory Allocation
`NtAllocateVirtualMemory_entry` is the primary entry point for guest memory requests.
- **Address Adjustment:** Rounds the base address and size to page boundaries. Xbox 360 uses 64KB allocation granularity when no base address is specified [src/kernel/xboxkrnl/xboxkrnl_memory.cpp:111-135]().
- **Heap Selection:** Uses `REX_KERNEL_MEMORY()->LookupHeap` to find or create an appropriate virtual heap [src/kernel/xboxkrnl/xboxkrnl_memory.cpp:154-173]().
- **Protection Flags:** Translates between Xbox-specific page constants (e.g., `X_PAGE_READWRITE`) and host `memory::kMemoryProtect` flags using `ToXdkProtectFlags` and `FromXdkProtectFlags` [src/kernel/xboxkrnl/xboxkrnl_memory.cpp:29-61]().

**Sources:** [src/kernel/xboxkrnl/xboxkrnl_memory.cpp:63-188]()

---

## Object Manager (`xboxkrnl_ob.cpp`)

The Object Manager handles the mapping between guest handles (integers) and host `XObject` instances.

- **Handle Resolution:** `ObReferenceObjectByHandle_entry` looks up objects in the `ObjectTable`. It handles pseudo-handles like `0xFFFFFFFE` (CurrentThread) by retrieving the thread from `XThread::GetCurrentThread()` [src/kernel/xboxkrnl/xboxkrnl_ob.cpp:83-100]().
- **Kernel Guest Globals:** The SDK allocates a `KernelGuestGlobals` structure in the system heap, which holds object type definitions (tags like `Thrd`, `Evnt`, `Muta`) and process structures [src/system/kernel_state.cpp:83-99](), [include/rex/system/kernel_state.h:143-163]().
- **Symbolic Links:** `ObCreateSymbolicLink_entry` registers path aliases (e.g., `\??\`) into the `VirtualFileSystem` after canonicalizing the guest path [src/kernel/xboxkrnl/xboxkrnl_ob.cpp:173-189]().

**Sources:** [src/kernel/xboxkrnl/xboxkrnl_ob.cpp:31-201](), [include/rex/system/kernel_state.h:143-163](), [src/system/kernel_state.cpp:83-124]()

---

## I/O and File System (`xboxkrnl_io.cpp`)

Wraps the `VirtualFileSystem` to provide NT-style file operations.

- **File Creation:** `NtCreateFile_entry` translates guest `X_OBJECT_ATTRIBUTES` into VFS paths. It validates that paths do not contain invalid characters before passing them to `REX_KERNEL_FS()->OpenFile` [src/kernel/xboxkrnl/xboxkrnl_io.cpp:47-101](), [src/kernel/xboxkrnl/xboxkrnl_io.cpp:103-177]().
- **Synchronous vs Asynchronous:** The `XFile` object tracks whether the file was opened with synchronous flags (`FILE_SYNCHRONOUS_IO_ALERT/NONALERT`), affecting how subsequent read/write operations behave [src/kernel/xboxkrnl/xboxkrnl_io.cpp:156-163]().

**Sources:** [src/kernel/xboxkrnl/xboxkrnl_io.cpp:47-177]()

---

## Native Runtime Hooks (rexcrt)

For performance, certain guest PPC functions are bypassed entirely and replaced with native C++ implementations via the `REX_HOOK` macro.

- **String Operations:** Native hooks in `src/kernel/crt/string.cpp` replace recompiled PPC code for functions like `strncmp`, `strchr`, and `wcslen` [src/kernel/crt/string.cpp:241-250]().
- **Widestring Support:** The SDK provides custom implementations for UTF-16 strings (`int16_t*`) since guest wide characters are 2 bytes, matching the Xbox 360 environment but differing from some host `wchar_t` sizes [src/kernel/crt/string.cpp:131-237]().

**Sources:** [src/kernel/crt/string.cpp:1-250]()

---

## Code Entity Mapping

### Kernel State and Object Relationship
This diagram maps the high-level `KernelState` to the specific guest memory structures it manages.

```mermaid
graph TD
    subgraph "Host Runtime Entities"
        KS["KernelState"]
        XT["XThread"]
        XO["XObject"]
    end

    subgraph "Guest Memory Entities"
        KGG["KernelGuestGlobals (0x...)"]
        KPROC["X_KPROCESS (idle/title/system)"]
        KTHRD["X_KTHREAD (Guest Mirror)"]
        PCR["X_KPCR (r13 base)"]
    end

    KS -->|"allocates"| KGG
    KGG -->|"contains"| KPROC
    KS -->|"manages"| XT
    XT -->|"references"| KTHRD
    XT -->|"manages"| PCR
    PCR -->|"points to"| KTHRD
    XO -->|"handle mapped in"| KS
```
**Sources:** [include/rex/system/kernel_state.h:143-163](), [src/system/kernel_state.cpp:83-124](), [include/rex/system/xthread.h:174-180]()

### Export Resolution and Hooking
This diagram illustrates how a guest import call is routed to a native host implementation.

```mermaid
graph LR
    subgraph "Guest Execution"
        PPC["Recompiled PPC Code"]
        IMP["Import Stub (__imp_NtCreateFile)"]
    end

    subgraph "Export Resolver"
        ER["ExportResolver"]
        TABLE["Export Table (xboxkrnl.exe)"]
    end

    subgraph "Host Implementation"
        ENTRY["NtCreateFile_entry"]
        HOOK["REX_HOOK (rexcrt_strncmp)"]
        NATIVE["Native CRT (std::strncmp)"]
    end

    PPC -->|"calls"| IMP
    IMP -->|"resolved by"| ER
    ER -->|"lookups ordinal in"| TABLE
    TABLE -->|"dispatches to"| ENTRY
    PPC -.->|"bypassed via MidAsmHook"| HOOK
    HOOK -->|"calls"| NATIVE
```
**Sources:** [include/rex/system/export_resolver.h:101-131](), [src/kernel/crt/string.cpp:241-250](), [src/kernel/xboxkrnl/xboxkrnl_io.cpp:103-107]()

---

## Export Registration

Kernel exports are registered using the `XBOXKRNL_EXPORT` macro, which associates a guest symbol name or ordinal with a host C++ entry point.

### Export Table Structure
The mapping is defined across several files:
1. **`export_table.inc`**: Contains the list of ordinals and names [src/kernel/xboxkrnl/export_table.inc]().
2. **`ExportResolver`**: A runtime component that loads these tables and resolves `variable_ptr` or function entry points for the `FunctionDispatcher` [include/rex/system/export_resolver.h:68-100]().
3. **`ExportTag`**: Metadata flags indicating if an export is `kImplemented`, `kStub`, or `kImportant` (triggering logging) [include/rex/system/export_resolver.h:41-66]().

**Sources:** [include/rex/system/export_resolver.h:41-131](), [src/kernel/xboxkrnl/export_table.inc]()

---

# Page: XAM Services

# XAM Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/kernel/init.h](include/rex/kernel/init.h)
- [include/rex/system/achievement_manager.h](include/rex/system/achievement_manager.h)
- [include/rex/system/xam/app_manager.h](include/rex/system/xam/app_manager.h)
- [src/kernel/CMakeLists.txt](src/kernel/CMakeLists.txt)
- [src/kernel/kernel_init.cpp](src/kernel/kernel_init.cpp)
- [src/kernel/xam/apps/xgi_app.cpp](src/kernel/xam/apps/xgi_app.cpp)
- [src/kernel/xam/xam_content.cpp](src/kernel/xam/xam_content.cpp)
- [src/kernel/xam/xam_content_aggregate.cpp](src/kernel/xam/xam_content_aggregate.cpp)
- [src/kernel/xam/xam_content_device.cpp](src/kernel/xam/xam_content_device.cpp)
- [src/kernel/xam/xam_enum.cpp](src/kernel/xam/xam_enum.cpp)
- [src/kernel/xam/xam_info.cpp](src/kernel/xam/xam_info.cpp)
- [src/kernel/xam/xam_msg.cpp](src/kernel/xam/xam_msg.cpp)
- [src/kernel/xam/xam_nui.cpp](src/kernel/xam/xam_nui.cpp)
- [src/kernel/xam/xam_task.cpp](src/kernel/xam/xam_task.cpp)
- [src/kernel/xam/xam_ui.cpp](src/kernel/xam/xam_ui.cpp)
- [src/kernel/xam/xam_user.cpp](src/kernel/xam/xam_user.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_debug.cpp](src/kernel/xboxkrnl/xboxkrnl_debug.cpp)
- [src/system/achievement_manager.cpp](src/system/achievement_manager.cpp)
- [src/system/xam/app_manager.cpp](src/system/xam/app_manager.cpp)
- [src/system/xsocket.cpp](src/system/xsocket.cpp)

</details>



## Purpose and Scope

This document describes the Xbox Application Manager (XAM) service layer in the ReXGlue SDK. XAM (`xam.xex`) is a system library on the Xbox 360 that provides high-level services including content management, user profiles, input handling, achievements, and system UI dialogs. The ReXGlue SDK implements XAM services using native C++ code with the `REX_EXPORT` macro system, allowing recompiled Xbox 360 games to call these services through the standard PPC function calling convention.

For details on low-level kernel exports, see [Xbox Kernel Exports](5.3). For information regarding the content management subsystem, see [Content Management System](#5.4.1).

## XAM Module Architecture

The XAM module is managed by the `KernelState` and is initialized during the `InitializeKernel` sequence. It consists of the `XamModule` class and a set of system applications managed by the `AppManager`.

```mermaid
graph TB
    subgraph "Runtime Initialization"
        Runtime["rex::Runtime"]
        KInit["rex::kernel::InitializeKernel"]
    end

    subgraph "Kernel & Module Space"
        KS["rex::system::KernelState"]
        XamMod["rex::kernel::xam::XamModule"]
        AppMgr["rex::system::xam::AppManager"]
    end

    subgraph "XAM System Applications"
        XamApp["xam::apps::XamApp"]
        XgiApp["xam::apps::XgiApp"]
        XmpApp["xam::apps::XmpApp"]
        XLiveApp["xam::apps::XLiveBaseApp"]
    end

    Runtime -->|"Setup()"| KInit
    KInit -->|"LoadKernelModule&lt;XamModule&gt;()"| XamMod
    KInit -->|"RegisterApp()"| AppMgr
    AppMgr -->|"Owns"| XamApp
    AppMgr -->|"Owns"| XgiApp
    AppMgr -->|"Owns"| XmpApp
    AppMgr -->|"Owns"| XLiveApp
```

**Sources:** [src/kernel/kernel_init.cpp:25-35](), [src/system/xam/app_manager.cpp:22-26](), [src/kernel/CMakeLists.txt:5-26]()

### AppManager and Messaging
The `AppManager` handles synchronous and asynchronous message dispatching between the guest application and XAM system apps using `DispatchMessageSync` and `DispatchMessageAsync`. These calls are often triggered by guest exports like `XMsgInProcessCall`.

| Entity | Role | File |
|---|---|---|
| `AppManager` | Registry and dispatcher for system apps | [src/system/xam/app_manager.cpp:50-56]() |
| `App` | Base class for XAM system applications | [include/rex/system/xam/app_manager.h:33-48]() |
| `XgiApp` | Handles Achievements and Sessions | [src/kernel/xam/apps/xgi_app.cpp:24-29]() |

**Sources:** [src/system/xam/app_manager.cpp:28-52](), [src/kernel/xam/apps/xgi_app.cpp:28-55]()

## System UI and Dialogs

ReXGlue implements XAM UI services by bridging guest calls to the host's ImGui-based UI layer. These often involve asynchronous operations using the `XAM_OVERLAPPED` structure.

```mermaid
graph TD
    subgraph "Guest Code Space"
        GCall["XamShowMessageBoxUI(...)"]
        Overlapped["XAM_OVERLAPPED struct"]
    end

    subgraph "XAM HLE Implementation"
        XamUI["xam_ui.cpp"]
        Dispatch["xeXamDispatchDialog"]
    end

    subgraph "Host UI Space"
        ImGuiD["rex::kernel::xam::XamDialog"]
        AppCtx["rex::ui::WindowedAppContext"]
    end

    GCall --> XamUI
    XamUI --> Dispatch
    Dispatch -->|"CallInUIThreadSynchronous"| AppCtx
    AppCtx -->|"Render"| ImGuiD
    ImGuiD -->|"Complete"| Overlapped
```

### Dialog Dispatching
Dialogs are handled via `xeXamDispatchDialog`, which manages the transition between the guest execution thread and the host UI thread. It broadcasts system notifications (e.g., `XN_SYS_UI = true` via notification ID `0x9`) to inform the game that the system dashboard is active.

**Sources:** [src/kernel/xam/xam_ui.cpp:78-115](), [src/kernel/xam/xam_ui.cpp:161-182](), [src/kernel/xam/xam_ui.cpp:58-75]()

## User Profiles and Achievements

XAM provides APIs for managing user profiles and tracking achievements. ReXGlue uses a dedicated `AchievementManager` to handle persistence and notifications.

| Function / Class | Purpose | File |
|---|---|---|
| `XamUserGetSigninState` | Returns the sign-in state of a user index | [src/kernel/xam/xam_user.cpp:68-77]() |
| `AchievementManager` | Manages achievement catalog and unlocks | [src/system/achievement_manager.cpp:45-76]() |
| `XGIUserWriteAchievements` | Guest message to unlock achievements | [src/kernel/xam/apps/xgi_app.cpp:56-95]() |

**Sources:** [src/kernel/xam/xam_user.cpp:99-104](), [src/system/achievement_manager.cpp:130-157](), [include/rex/system/achievement_manager.h:45-92]()

## Content and Storage

XAM provides APIs for discovering storage devices and managing content packages (DLC, Saves). Storage is represented by dummy devices like `dummy_hdd_device_info_`.

```mermaid
graph LR
    subgraph "XAM Content Exports"
        XCE["xam_content.cpp"]
        XCD["xam_content_device.cpp"]
        XCA["xam_content_aggregate.cpp"]
    end

    subgraph "System Managers"
        CM["rex::system::xam::ContentManager"]
        DS["Dummy Devices (HDD/ODD)"]
    end

    XCE --> CM
    XCD --> DS
    XCA --> CM
```

| Function | Purpose |
|---|---|
| `XamContentGetLicenseMask` | Returns the active license mask for content |
| `XamContentCreateEnumerator` | Enumerates content on specific devices |
| `xeXamContentCreate` | Creates or opens a content package |
| `XamContentGetDeviceData` | Returns metadata for a dummy storage device |

**Sources:** [src/kernel/xam/xam_content.cpp:32-45](), [src/kernel/xam/xam_content.cpp:61-114](), [src/kernel/xam/xam_content.cpp:118-180](), [src/kernel/xam/xam_content_device.cpp:111-124]()

## Child Pages

For detailed technical specifications of XAM sub-components, see the following child pages:

*   **[Content Management System](#5.4.1)**: Detailed coverage of `ContentManager`, STFS containers, save games, and DLC mounting. Covers `xam_content`, `xam_content_aggregate`, and `xam_content_device`.

---

# Page: Content Management System

# Content Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/filesystem.h](include/rex/filesystem.h)
- [include/rex/filesystem/devices/host_path_device.h](include/rex/filesystem/devices/host_path_device.h)
- [include/rex/system/achievement_store.h](include/rex/system/achievement_store.h)
- [include/rex/system/achievements.h](include/rex/system/achievements.h)
- [include/rex/system/xam/content_manager.h](include/rex/system/xam/content_manager.h)
- [src/core/filesystem_posix.cpp](src/core/filesystem_posix.cpp)
- [src/core/filesystem_win.cpp](src/core/filesystem_win.cpp)
- [src/kernel/xam/xam_content.cpp](src/kernel/xam/xam_content.cpp)
- [src/kernel/xam/xam_content_aggregate.cpp](src/kernel/xam/xam_content_aggregate.cpp)
- [src/kernel/xam/xam_content_device.cpp](src/kernel/xam/xam_content_device.cpp)
- [src/kernel/xam/xam_enum.cpp](src/kernel/xam/xam_enum.cpp)
- [src/kernel/xam/xam_info.cpp](src/kernel/xam/xam_info.cpp)
- [src/kernel/xam/xam_msg.cpp](src/kernel/xam/xam_msg.cpp)
- [src/kernel/xam/xam_nui.cpp](src/kernel/xam/xam_nui.cpp)
- [src/kernel/xam/xam_task.cpp](src/kernel/xam/xam_task.cpp)
- [src/kernel/xam/xam_ui.cpp](src/kernel/xam/xam_ui.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_debug.cpp](src/kernel/xboxkrnl/xboxkrnl_debug.cpp)
- [src/system/achievements.cpp](src/system/achievements.cpp)
- [src/system/xam/content_manager.cpp](src/system/xam/content_manager.cpp)
- [src/ui/vulkan/spirv_tools_context.cpp](src/ui/vulkan/spirv_tools_context.cpp)
- [tests/unit/core/filesystem_test.cpp](tests/unit/core/filesystem_test.cpp)

</details>



The Content Management System provides Xbox 360-style content package management, enabling games to create, access, and manage save files, downloadable content (DLC), user profiles, and other packaged data. The system emulates the XAM content APIs and manages virtual filesystem mounting for content packages using `ContentManager` and `ContentPackage`.

For information about the broader XAM services layer, see [XAM Services](#5.4). For virtual filesystem architecture, see [Virtual File System](#4.4).

## Overview

The content system organizes game data into typed packages stored in a hierarchical directory structure on the host filesystem. Each content package is identified by user XUID, title ID, content type, and package name. When a package is opened via `xeXamContentCreate` [src/kernel/xam/xam_content.cpp:118-121]() or `XamContentOpen`, the system mounts it as a virtual device (e.g., `save:`) allowing the guest application to access files within using standard I/O operations.

**Core Components:**
- `ContentManager`: Coordinates content operations and manages open packages. [include/rex/system/xam/content_manager.h:142-174]()
- `ContentPackage`: Represents a mounted content package with virtual device registration and host path mapping. [include/rex/system/xam/content_manager.h:119-140]()
- `XCONTENT_DATA` / `XCONTENT_AGGREGATE_DATA`: Big-endian structures describing content metadata. [include/rex/system/xam/content_manager.h:41-117]()
- `STFSContainerDevice`: Integrated via the VFS to handle Secure Transmittable File System (STFS) containers. [src/system/xam/content_manager.cpp:21-21]()

**Sources:** [include/rex/system/xam/content_manager.h:1-174](), [src/system/xam/content_manager.cpp:1-84]()

## System Architecture

The following diagram illustrates the relationship between XAM guest calls, the `ContentManager`, and the host filesystem integration.

### Content Logic to Code Entity Mapping
```mermaid
graph TB
    subgraph "XAM Content Exports"
        XamCreate["xeXamContentCreate"]
        XamOpen["XamContentOpen"]
        XamClose["XamContentClose"]
        XamEnum["XamContentCreateEnumerator_entry"]
    end
    
    subgraph "ContentManager Class"
        Manager["ContentManager"]
        CreateContent["CreateContent()"]
        OpenContent["OpenContent()"]
        CloseContent["CloseContent()"]
        ListContent["ListContent()"]
        ResolvePackagePath["ResolvePackagePath()"]
    end
    
    subgraph "ContentPackage Class"
        Package["ContentPackage"]
        HostDevice["HostPathDevice"]
        STFSDevice["STFSContainerDevice"]
        SymLink["Symbolic Link<br/>root_name: → device_path_"]
    end
    
    subgraph "Virtual File System (VFS)"
        VFS["VirtualFileSystem"]
        DeviceReg["RegisterDevice()"]
        SymLinkReg["RegisterSymbolicLink()"]
    end
    
    subgraph "Host Storage Layout"
        RootPath["root_path_"]
        XUIDDir["XUID (016X)"]
        TitleDir["TitleID (08X)"]
        TypeDir["ContentType (08X)"]
        PackageDir["PackageName"]
        HeaderDir["Headers/"]
    end
    
    XamCreate --> CreateContent
    XamOpen --> OpenContent
    XamEnum --> ListContent
    
    CreateContent --> ResolvePackagePath
    OpenContent --> ResolvePackagePath
    CreateContent --> Package
    OpenContent --> Package
    
    Package --> HostDevice
    Package --> STFSDevice
    
    HostDevice --> DeviceReg
    SymLink --> SymLinkReg
    DeviceReg --> VFS
    SymLinkReg --> VFS
    
    ResolvePackagePath --> RootPath
    RootPath --> XUIDDir
    XUIDDir --> TitleDir
    TitleDir --> TypeDir
    TypeDir --> PackageDir
```

**Sources:** [src/system/xam/content_manager.cpp:41-54](), [src/system/xam/content_manager.cpp:88-115](), [src/kernel/xam/xam_content.cpp:61-114](), [src/kernel/xam/xam_content.cpp:118-146]()

## Content Data Structures

The system uses two primary data structures to describe content packages, ensuring big-endian compatibility with the guest environment.

### XCONTENT_DATA Structure
Base structure containing identifying information and display names. [include/rex/system/xam/content_manager.h:41-92]()

| Field | Type | Offset | Description |
|-------|------|--------|-------------|
| `device_id` | `be<uint32_t>` | 0x00 | Dummy device identifier (HDD/ODD). |
| `content_type` | `be<XContentType>` | 0x04 | Content type (e.g., Save, DLC). |
| `display_name_raw` | `uint16_t[128]` | 0x08 | Big-endian UTF-16 display name. |
| `file_name_raw` | `char[42]` | 0x108 | Host directory/file name. |
| `padding` | `uint8_t[2]` | 0x132 | Null terminator padding. |

**Key Methods:**
- `display_name()`: Uses `memory::load_and_swap` to return a local `std::u16string`. [include/rex/system/xam/content_manager.h:66-68]()
- `set_display_name()`: Uses `rex::string::copy_and_swap_truncating` for big-endian storage. [include/rex/system/xam/content_manager.h:76-83]()

### XCONTENT_AGGREGATE_DATA Structure
Extends `XCONTENT_DATA` with ownership information. [include/rex/system/xam/content_manager.h:95-116]()

| Field | Type | Offset | Description |
|-------|------|--------|-------------|
| *(inherits XCONTENT_DATA)* | - | 0x00 | Base data. |
| `xuid` | `be<uint64_t>` | 0x134 | User XUID (0 for common content). |
| `title_id` | `be<uint32_t>` | 0x13C | Title ID (0xFFFFFFFF = Current). |

**Sources:** [include/rex/system/xam/content_manager.h:41-117]()

## Content Storage Layout

The `ContentManager` resolves host paths based on a strict hierarchy to isolate data between users and titles.

### Path Resolution Rules
Paths are constructed using `ResolvePackagePath()`: [src/system/xam/content_manager.cpp:102-115]()
1. **Root Path**: Defined in `ContentManager` constructor. [src/system/xam/content_manager.cpp:83-84]()
2. **XUID**: Formatted as 16-character hex. Marketplace content (`XContentType::kMarketplaceContent`) always uses XUID `0`. [src/system/xam/content_manager.cpp:107-109]()
3. **Title ID**: Formatted as 8-character hex. `kCurrentlyRunningTitleId` (0xFFFFFFFF) is replaced by `kernel_state_->title_id()`. [src/system/xam/content_manager.cpp:90-92]()
4. **Headers**: Metadata headers are stored in a dedicated `Headers/` subdirectory within the title folder. [src/system/xam/content_manager.cpp:135-137]()

### Metadata Headers
Headers contain the `XCONTENT_AGGREGATE_DATA` and an optional `uint32_t` license mask. [src/system/xam/content_manager.cpp:78-79]()
- `ReadContentHeaderFile()`: Deserializes metadata from the `.header` file. [src/system/xam/content_manager.cpp:170-171]()
- `WriteContentHeaderFile()`: Saves metadata to the host. [src/system/xam/content_manager.cpp:168-169]()

**Sources:** [src/system/xam/content_manager.cpp:83-137](), [include/rex/system/xam/content_manager.h:168-171]()

## Content Package Lifecycle

### Creation and Mounting
The `xeXamContentCreate` export handles the lifecycle of package creation. [src/kernel/xam/xam_content.cpp:118-121]()
- **Disposition**: Supports `CREATE_NEW`, `CREATE_ALWAYS`, `OPEN_EXISTING`, and `OPEN_ALWAYS`. [src/kernel/xam/xam_content.cpp:149-175]()
- **Mounting**: When content is opened, a `ContentPackage` is instantiated. It registers a `HostPathDevice` (or `STFSContainerDevice`) and a symbolic link (e.g., `save:`) in the VFS. [src/system/xam/content_manager.cpp:48-53]()

### Termination
When `XamContentClose` is called, the `ContentPackage` destructor:
1. Unregisters the symbolic link. [src/system/xam/content_manager.cpp:58-58]()
2. Unregisters the device from the VFS. [src/system/xam/content_manager.cpp:59-59]()

**Sources:** [src/system/xam/content_manager.cpp:41-60](), [src/kernel/xam/xam_content.cpp:118-175]()

## Content Enumeration

The system supports content discovery through static enumerators:

### Standard Enumeration
`XamContentCreateEnumerator_entry` populates an `XStaticEnumerator<XCONTENT_DATA>`. It lists content for the active XUID and also checks for common content (XUID 0). [src/kernel/xam/xam_content.cpp:61-114]()

### Discovery Logic
```mermaid
graph LR
    subgraph "Enumeration Logic"
        Enum["XamContentCreateEnumerator_entry"]
        List["ContentManager::ListContent"]
    end
    
    subgraph "Discovery Sources"
        UserDir["User-Specific (XUID)"]
        CommonDir["Common (XUID 0)"]
        HDD["DummyDeviceId::HDD"]
        ODD["DummyDeviceId::ODD"]
    end
    
    Enum --> List
    List --> UserDir
    List --> CommonDir
    Enum --> HDD
    Enum --> ODD
```

**Sources:** [src/kernel/xam/xam_content.cpp:88-108](), [src/system/xam/content_manager.cpp:139-174]()

## Content Devices

XAM provides dummy device management to report storage availability to the guest.

- **Dummy Devices**: Reported via `GetDummyDeviceInfo`. Includes `HDD` (Hard Disk Drive) and `ODD` (Optical Disc Drive). [src/kernel/xam/xam_content_device.cpp:57-64]()
- **Device Data**: `XamContentGetDeviceData_entry` returns capacity and free space (emulated as 20GB total/3GB free for HDD). [src/kernel/xam/xam_content_device.cpp:39-44]()
- **Device Enumeration**: `XamContentCreateDeviceEnumerator_entry` lists all emulated storage devices. [src/kernel/xam/xam_content_device.cpp:126-156]()

**Sources:** [src/kernel/xam/xam_content_device.cpp:39-156]()

---

# Page: Hardware Abstraction Layer

# Hardware Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/rex_pch.cmake](cmake/rex_pch.cmake)
- [include/rex/graphics/d3d12/graphics_system.h](include/rex/graphics/d3d12/graphics_system.h)
- [include/rex/graphics/graphics_system.h](include/rex/graphics/graphics_system.h)
- [include/rex/graphics/video_mode_util.h](include/rex/graphics/video_mode_util.h)
- [include/rex/graphics/vulkan/graphics_system.h](include/rex/graphics/vulkan/graphics_system.h)
- [include/rex/system/gpu_plugin.h](include/rex/system/gpu_plugin.h)
- [include/rex/system/interfaces/graphics.h](include/rex/system/interfaces/graphics.h)
- [src/audio/CMakeLists.txt](src/audio/CMakeLists.txt)
- [src/filesystem/CMakeLists.txt](src/filesystem/CMakeLists.txt)
- [src/graphics/CMakeLists.txt](src/graphics/CMakeLists.txt)
- [src/graphics/d3d12/graphics_system.cpp](src/graphics/d3d12/graphics_system.cpp)
- [src/graphics/graphics_system.cpp](src/graphics/graphics_system.cpp)
- [src/graphics/vulkan/graphics_system.cpp](src/graphics/vulkan/graphics_system.cpp)
- [src/input/CMakeLists.txt](src/input/CMakeLists.txt)
- [src/kernel/xboxkrnl/xboxkrnl_video.cpp](src/kernel/xboxkrnl/xboxkrnl_video.cpp)

</details>



The Hardware Abstraction Layer (HAL) provides platform-agnostic interfaces between the Xbox 360 emulation runtime and host system hardware. It consists of three major subsystems: graphics rendering, audio playback, and input device handling. Each subsystem is implemented through backend-specific drivers that translate Xbox 360 hardware operations to modern host APIs.

This page provides an overview of the HAL architecture and backend selection. For detailed information about specific backends, see:
- Graphics implementation details: [Graphics System](#6.1)
- Audio implementation: [Audio System](#6.2)
- Input driver architecture: [Input System](#6.3)

---

## HAL Architecture Overview

The Hardware Abstraction Layer isolates platform-specific code into swappable backend implementations. The runtime selects backends at initialization based on platform capabilities and configuration. The `GraphicsSystem` and its associated `CommandProcessor` are the most complex components, handling the translation of guest PM4 command packets into host draw calls.

### System Entity Mapping
The following diagram maps the high-level HAL components to their corresponding classes and implementation files.

```mermaid
graph TB
    subgraph "Runtime & Kernel Interface"
        Runtime["rex::Runtime<br/>(Coordinator)"]
        KernelAudio["xboxkrnl_audio.cpp<br/>(XAudio* Exports)"]
        KernelVideo["xboxkrnl_video.cpp<br/>(Vd* Exports)"]
    end
    
    subgraph "Hardware Abstraction Interfaces"
        GraphicsIface["rex::system::IGraphicsSystem<br/>(Interface)"]
        AudioIface["rex::audio::AudioSystem<br/>(IAudioSystem)"]
        InputIface["rex::input::InputSystem<br/>(IInputSystem)"]
    end
    
    subgraph "Concrete Implementations"
        D3D12Sys["D3D12GraphicsSystem<br/>(d3d12/graphics_system.cpp)"]
        VulkanSys["VulkanGraphicsSystem<br/>(vulkan/graphics_system.cpp)"]
        AudioBase["AudioSystem Implementation<br/>(audio_system.cpp)"]
        InputBase["InputSystem Coordinator<br/>(input_system.cpp)"]
    end

    Runtime --> GraphicsIface
    Runtime --> AudioIface
    Runtime --> InputIface
    
    KernelAudio -.->|"RegisterClient"| AudioIface
    KernelVideo -.->|"VdQueryVideoMode"| GraphicsIface
    
    GraphicsIface --> D3D12Sys
    GraphicsIface --> VulkanSys
    AudioIface --> AudioBase
    InputIface --> InputBase
```
**Sources:** [src/graphics/graphics_system.cpp:118-122](), [include/rex/system/interfaces/graphics.h:34-49](), [src/input/input_system.cpp:4-10](), [src/kernel/xboxkrnl/xboxkrnl_video.cpp:150-158]()

---

## Backend Selection and Initialization

Backend selection occurs during runtime initialization. Graphics backends are platform-specific, while audio and input backends use cross-platform libraries like SDL3 and FFmpeg with platform-specific optimizations.

### Graphics Backend Selection
The graphics system is created through factory functions that instantiate a `CommandProcessor` to handle the guest ringbuffer. The `IGraphicsSystem::Setup` method handles the two-stage initialization: setting up host presentation (windows/swapchains) and wiring the guest GPU into the virtual address space.

| Platform | Backend | Graphics System Class | Notes |
|----------|---------|-------------------|-------|
| Windows | Direct3D 12 | `D3D12GraphicsSystem` | Enabled via `REXGLUE_USE_D3D12` [src/graphics/CMakeLists.txt:58-86]() |
| Linux/Win | Vulkan | `VulkanGraphicsSystem` | Enabled via `REXGLUE_USE_VULKAN` [src/graphics/CMakeLists.txt:88-90]() |

**Sources:** [include/rex/system/interfaces/graphics.h:43-52](), [src/graphics/graphics_system.cpp:79-116](), [src/graphics/d3d12/graphics_system.cpp:40-49]()

### Audio and XMA Decoding
The audio subsystem uses `XmaDecoder` for guest XMA stream processing and a driver-based architecture for host output.

*   **XMA Decoding**: Handled by `XmaDecoder` and `XmaContext` [src/audio/CMakeLists.txt:9-10](). The implementation uses FFmpeg (`libavcodec`) for decoding [src/audio/CMakeLists.txt:40]().
*   **Audio Drivers**: The system supports multiple backends, including an `SDLAudioDriver` for cross-platform output [src/audio/CMakeLists.txt:15-16]().
*   **MMIO Handlers**: Hardware registers are managed via `XmaRegisterFile` [src/audio/CMakeLists.txt:11]().

**Sources:** [src/audio/CMakeLists.txt:4-17](), [src/audio/CMakeLists.txt:40-41]()

### Input Backend Selection
The input system supports multiple simultaneous drivers. The selection is determined by the host platform, with SDL3 serving as the primary cross-platform provider.

| Driver | Backend Name | Implementation Class |
|--------|--------------|----------------------|
| **SDL** | "sdl" | `SDLInputDriver` [src/input/CMakeLists.txt:33-35]() |
| **XInput** | "xinput" | `XinputInputDriver` (Windows only) [src/input/CMakeLists.txt:33]() |
| **MnK** | N/A | `MnkInputDriver` (Mouse/Keyboard emulation) [src/input/CMakeLists.txt:8]() |

**Sources:** [src/input/CMakeLists.txt:4-10](), [src/input/CMakeLists.txt:32-38]()

---

## Subsystem Summaries

### Graphics System
The graphics backend translates Xbox 360 Xenos GPU commands (PM4 packets) to modern APIs. The `GraphicsSystem` base class manages the `RegisterFile` and provides thunks for guest MMIO access [include/rex/graphics/graphics_system.h:102-107](). It coordinates with the `ui::Presenter` and `ui::GraphicsProvider` to handle host windowing and surface management [src/graphics/graphics_system.cpp:79-116]().

For details, see [Graphics System](#6.1).

### Audio System
The audio system manages guest audio clients and XMA decoding. It exports kernel functions to allow guest code to register clients and submit frames. The system uses FFmpeg (`libavcodec` and `libavutil`) for XMA/WMA Pro decoding [src/audio/CMakeLists.txt:40](). It supports cross-platform playback through an SDL3 backend [src/audio/CMakeLists.txt:15-16]().

For details, see [Audio System](#6.2).

### Input System
The input system coordinates multiple input drivers. It supports standard gamepads via SDL3 and XInput, as well as a keyboard/mouse driver (`MnkInputDriver`) that maps host input to virtual Xbox 360 controller states [src/input/CMakeLists.txt:4-10]().

For details, see [Input System](#6.3).

---

## Platform Abstraction Patterns

### 1. Presentation vs. Guest GPU
The HAL separates the concept of "Host Presentation" (the window and swapchain) from the "Guest GPU" (the MMIO registers and command processor). This allows the SDK to stand up a window for UI/Installers without fully initializing the guest hardware state [include/rex/system/interfaces/graphics.h:43-49]().

```mermaid
graph LR
    subgraph "SetupPresentation"
        Provider["GraphicsProvider"]
        Presenter["Presenter"]
    end
    
    subgraph "SetupGuestGpu"
        CmdProc["CommandProcessor"]
        MMIO["MMIO Handlers"]
        VSync["VSync Worker"]
    end
    
    Provider --> Presenter
    CmdProc --> MMIO
    CmdProc --> VSync
```
**Sources:** [include/rex/system/interfaces/graphics.h:43-49](), [src/graphics/graphics_system.cpp:79-116]()

### 2. MMIO Mapping
Hardware registers for the GPU and other subsystems are mapped into the guest virtual address space using `AddVirtualMappedRange`. This allows the HAL to intercept guest reads/writes to hardware registers and update internal state [src/graphics/graphics_system.cpp:142-147]().

*   **GPU Registers**: Base address `0x7FC80000` with a 64KB size [src/graphics/graphics_system.cpp:142-144]().
*   **Video Mode**: Guest vblank timing is derived from the `VdQueryVideoMode` results [src/graphics/graphics_system.cpp:153-158]().

**Sources:** [src/graphics/graphics_system.cpp:140-148](), [src/kernel/xboxkrnl/xboxkrnl_video.cpp:150-158]()

---

# Page: Graphics System

# Graphics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/MoltenVK_icd.json](cmake/MoltenVK_icd.json)
- [include/rex/graphics/command_processor.h](include/rex/graphics/command_processor.h)
- [include/rex/graphics/d3d12/graphics_system.h](include/rex/graphics/d3d12/graphics_system.h)
- [include/rex/graphics/graphics_system.h](include/rex/graphics/graphics_system.h)
- [include/rex/graphics/pipeline/shader/dxbc_translator.h](include/rex/graphics/pipeline/shader/dxbc_translator.h)
- [include/rex/graphics/pipeline/shader/spirv_translator.h](include/rex/graphics/pipeline/shader/spirv_translator.h)
- [include/rex/graphics/pipeline/texture/cache.h](include/rex/graphics/pipeline/texture/cache.h)
- [include/rex/graphics/pipeline_util.h](include/rex/graphics/pipeline_util.h)
- [include/rex/graphics/primitive_processor.h](include/rex/graphics/primitive_processor.h)
- [include/rex/graphics/register_table.inc](include/rex/graphics/register_table.inc)
- [include/rex/graphics/shared_memory.h](include/rex/graphics/shared_memory.h)
- [include/rex/graphics/video_mode_util.h](include/rex/graphics/video_mode_util.h)
- [include/rex/graphics/vulkan/graphics_system.h](include/rex/graphics/vulkan/graphics_system.h)
- [include/rex/system/gpu_plugin.h](include/rex/system/gpu_plugin.h)
- [include/rex/system/interfaces/graphics.h](include/rex/system/interfaces/graphics.h)
- [src/graphics/command_processor.cpp](src/graphics/command_processor.cpp)
- [src/graphics/d3d12/command_processor.cpp](src/graphics/d3d12/command_processor.cpp)
- [src/graphics/d3d12/graphics_system.cpp](src/graphics/d3d12/graphics_system.cpp)
- [src/graphics/graphics_system.cpp](src/graphics/graphics_system.cpp)
- [src/graphics/pipeline/render_target/cache.cpp](src/graphics/pipeline/render_target/cache.cpp)
- [src/graphics/pipeline/shader/dxbc_translator.cpp](src/graphics/pipeline/shader/dxbc_translator.cpp)
- [src/graphics/pipeline/shader/dxbc_translator_fetch.cpp](src/graphics/pipeline/shader/dxbc_translator_fetch.cpp)
- [src/graphics/pipeline/shader/spirv_translator.cpp](src/graphics/pipeline/shader/spirv_translator.cpp)
- [src/graphics/pipeline/texture/cache.cpp](src/graphics/pipeline/texture/cache.cpp)
- [src/graphics/primitive_processor.cpp](src/graphics/primitive_processor.cpp)
- [src/graphics/shared_memory.cpp](src/graphics/shared_memory.cpp)
- [src/graphics/util/draw.cpp](src/graphics/util/draw.cpp)
- [src/graphics/vulkan/command_processor.cpp](src/graphics/vulkan/command_processor.cpp)
- [src/graphics/vulkan/graphics_system.cpp](src/graphics/vulkan/graphics_system.cpp)
- [src/graphics/vulkan/texture_cache.cpp](src/graphics/vulkan/texture_cache.cpp)
- [src/graphics/xenos.cpp](src/graphics/xenos.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_video.cpp](src/kernel/xboxkrnl/xboxkrnl_video.cpp)

</details>



The Graphics System provides the hardware abstraction layer for translating Xbox 360 Xenos GPU commands to modern graphics APIs (Direct3D 12 and Vulkan). It processes guest GPU commands, manages shader translation and pipeline state, handles texture and render target emulation, and coordinates memory transfers between guest and host GPU resources.

For information about the static recompilation of game code that generates these GPU commands, see [Code Generation Pipeline](#2). For details on kernel-level graphics APIs that games call, see [Xbox Kernel Exports (xboxkrnl)](#5.3).

## Architecture Overview

The graphics system consists of a command processor core that orchestrates multiple specialized subsystems. The base `GraphicsSystem` class manages the lifecycle of the command processor and handles host window presentation.

### Graphics System Component Mapping
```mermaid
graph TB
    subgraph "Graphics System Entry [rex::graphics]"
        IGraphicsSystem["IGraphicsSystem<br/>(interface)"]
        GraphicsSystem["GraphicsSystem<br/>(base class)"]
        D3D12GraphicsSystem["D3D12GraphicsSystem"]
        VulkanGraphicsSystem["VulkanGraphicsSystem"]
    end
    
    subgraph "Command Processing Core"
        CommandProcessor["CommandProcessor<br/>(base class)"]
        D3D12CP["D3D12CommandProcessor"]
        VulkanCP["VulkanCommandProcessor"]
        RegisterFile["RegisterFile<br/>GPU Register State"]
    end
    
    subgraph "Pipeline & Shader Management"
        PipelineCache["PipelineCache<br/>(backend-specific)"]
        ShaderTranslator["ShaderTranslator<br/>(uCode to DXBC/SPIR-V)"]
        Shader["Shader<br/>Translation Container"]
    end
    
    subgraph "Resource Management"
        RenderTargetCache["RenderTargetCache<br/>EDRAM Emulation"]
        TextureCache["TextureCache<br/>Texture Translation"]
        SharedMemory["SharedMemory<br/>Guest Memory on GPU"]
        PrimitiveProcessor["PrimitiveProcessor<br/>Vertex Processing"]
    end
    
    IGraphicsSystem -- defines --> GraphicsSystem
    GraphicsSystem --> D3D12GraphicsSystem
    GraphicsSystem --> VulkanGraphicsSystem
    
    D3D12GraphicsSystem -- "CreateCommandProcessor()" --> D3D12CP
    VulkanGraphicsSystem -- "CreateCommandProcessor()" --> VulkanCP
    
    D3D12CP -- inherits --> CommandProcessor
    VulkanCP -- inherits --> CommandProcessor
    
    CommandProcessor --> RegisterFile
    CommandProcessor --> PipelineCache
    CommandProcessor --> RenderTargetCache
    CommandProcessor --> TextureCache
    CommandProcessor --> SharedMemory
    CommandProcessor --> PrimitiveProcessor
```
**Sources:** [include/rex/system/interfaces/graphics.h:34-95](), [include/rex/graphics/graphics_system.h:49-135](), [src/graphics/graphics_system.cpp:79-138](), [include/rex/graphics/command_processor.h:1-20]()

## Command Processing Pipeline

The `CommandProcessor` is the central coordinator that receives Xbox 360 GPU commands via a ringbuffer and orchestrates their translation. It runs on a dedicated "GPU Commands" worker thread to avoid stalling the guest application.

### Command Execution Flow
```mermaid
graph LR
    subgraph "Guest Commands"
        RingBuffer["RingBuffer<br/>(rex::memory::ring_buffer)"]
        PM4Packets["PM4 Packets<br/>(ExecutePacket)"]
    end
    
    subgraph "Command Processor Dispatch [rex::graphics]"
        CP["CommandProcessor<br/>WorkerThreadMain"]
        WriteReg["WriteRegister<br/>(register_file.h)"]
        ExecPkt3["ExecutePacketType3_*<br/>(PM4 Packet Handlers)"]
    end
    
    subgraph "Hardware Operations"
        IssueDraw["IssueDraw<br/>(Draw primitives)"]
        IssueCopy["IssueCopy<br/>(Resolve/Transfer)"]
        Swap["IssueSwap<br/>(Presentation)"]
    end
    
    RingBuffer --> CP
    CP --> PM4Packets
    PM4Packets --> ExecPkt3
    ExecPkt3 --> WriteReg
    ExecPkt3 --> IssueDraw
    ExecPkt3 --> IssueCopy
    CP --> Swap
```

**Key Methods:**
- **`WorkerThreadMain()`**: The primary loop that waits for and executes commands from the ringbuffer [src/graphics/command_processor.cpp:141-141]().
- **`Initialize()`**: Spins up the `worker_thread_` named "GPU Commands" [src/graphics/command_processor.cpp:139-147]().
- **`SetupGuestGpu()`**: Wires GPU MMIO handlers into the guest address space at `0x7FC80000` [src/graphics/graphics_system.cpp:140-147]().
- **`MarkVblank()`**: Dispatched by the `vsync_worker_thread_` to simulate guest vertical blanking intervals based on `VdQueryVideoMode` [src/graphics/graphics_system.cpp:150-168]().

**Sources:** [src/graphics/command_processor.cpp:104-149](), [src/graphics/graphics_system.cpp:118-168](), [include/rex/graphics/graphics_system.h:102-109]()

## Shader Translation Pipeline

The system translates Xbox 360 microcode (ucode) into host-compatible bytecode. The `Shader` class acts as a container for both the original guest ucode and the translated host code.

- **D3D12 Backend**: Uses `DxbcShaderTranslator` to generate DXBC. It handles complex operations like EDRAM offset calculation for pixel shaders.
- **Vulkan Backend**: Uses `SpirvShaderTranslator` (leveraging `glslang`) to generate SPIR-V [src/graphics/pipeline/shader/spirv_translator.cpp:31-73]().

Translation can be performed asynchronously via `async_shader_compilation` to reduce runtime stuttering [src/graphics/command_processor.cpp:77-81](). Persistent storage is supported via `store_shaders` to avoid re-compilation on subsequent launches [src/graphics/graphics_system.cpp:38-40]().

**Sources:** [src/graphics/command_processor.cpp:77-81](), [src/graphics/pipeline/shader/spirv_translator.cpp:92-106](), [src/graphics/graphics_system.cpp:34-40]()

## Resource Caching & Memory

The system maintains several caches to bridge the gap between guest and host memory architectures:

- **Shared Memory**: Implements a GPU-accessible version of guest RAM. It manages memory for unconverted textures, resolve targets, and buffers that can be accessed with Xenon physical addresses [include/rex/graphics/shared_memory.h:23-26](). It supports memory invalidation callbacks to maintain coherency [src/graphics/shared_memory.cpp:38-40]().
- **Texture Cache**: Manages host textures and performs format conversion using compute shaders. It handles resolution scaling via `draw_resolution_scale` [src/graphics/pipeline/texture/cache.cpp:66-78]().
- **Render Target Cache**: Emulates the Xbox 360's EDRAM. It handles format info and write masks for MRT (Multiple Render Targets) [src/graphics/pipeline/render_target/cache.cpp:46-50]().

**Sources:** [src/graphics/shared_memory.cpp:25-40](), [src/graphics/pipeline/texture/cache.cpp:130-174](), [src/graphics/pipeline/render_target/cache.cpp:46-170](), [include/rex/graphics/shared_memory.h:28-30]()

## Backend Details

For detailed information on specific implementations, see the following child pages:

- **[D3D12 Command Processor](#6.1.1)**: Detailed D3D12 command translation, pipeline cache, render targets, and descriptor management. Covers `D3D12CommandProcessor`, pipeline cache, deferred command list, render target cache, texture cache, bindless descriptors, and FXAA post-processing.
- **Vulkan Implementation**: Detailed Vulkan command translation, SPIR-V pipeline management, and memory aliasing strategies using `VulkanCommandProcessor` and `VulkanGraphicsSystem` [src/graphics/vulkan/command_processor.cpp:50-70]().

---

# Page: D3D12 Command Processor

# D3D12 Command Processor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/graphics/command_processor.h](include/rex/graphics/command_processor.h)
- [include/rex/graphics/d3d12/command_processor.h](include/rex/graphics/d3d12/command_processor.h)
- [include/rex/graphics/d3d12/deferred_command_list.h](include/rex/graphics/d3d12/deferred_command_list.h)
- [include/rex/graphics/d3d12/pipeline_cache.h](include/rex/graphics/d3d12/pipeline_cache.h)
- [include/rex/graphics/d3d12/render_target_cache.h](include/rex/graphics/d3d12/render_target_cache.h)
- [include/rex/graphics/d3d12/texture_cache.h](include/rex/graphics/d3d12/texture_cache.h)
- [include/rex/graphics/flags.h](include/rex/graphics/flags.h)
- [include/rex/graphics/register_table.inc](include/rex/graphics/register_table.inc)
- [include/rex/graphics/vulkan/command_processor.h](include/rex/graphics/vulkan/command_processor.h)
- [include/rex/graphics/vulkan/deferred_command_buffer.h](include/rex/graphics/vulkan/deferred_command_buffer.h)
- [include/rex/graphics/vulkan/pipeline_cache.h](include/rex/graphics/vulkan/pipeline_cache.h)
- [include/rex/graphics/vulkan/render_target_cache.h](include/rex/graphics/vulkan/render_target_cache.h)
- [include/rex/graphics/vulkan/texture_cache.h](include/rex/graphics/vulkan/texture_cache.h)
- [src/codegen/binary_view.cpp](src/codegen/binary_view.cpp)
- [src/codegen/codegen_logging.h](src/codegen/codegen_logging.h)
- [src/graphics/command_processor.cpp](src/graphics/command_processor.cpp)
- [src/graphics/d3d12/command_processor.cpp](src/graphics/d3d12/command_processor.cpp)
- [src/graphics/d3d12/deferred_command_list.cpp](src/graphics/d3d12/deferred_command_list.cpp)
- [src/graphics/d3d12/pipeline_cache.cpp](src/graphics/d3d12/pipeline_cache.cpp)
- [src/graphics/d3d12/render_target_cache.cpp](src/graphics/d3d12/render_target_cache.cpp)
- [src/graphics/d3d12/texture_cache.cpp](src/graphics/d3d12/texture_cache.cpp)
- [src/graphics/flags.cpp](src/graphics/flags.cpp)
- [src/graphics/pipeline/shader/dxbc_translator_om.cpp](src/graphics/pipeline/shader/dxbc_translator_om.cpp)
- [src/graphics/shaders/bytecode/d3d12_5_1/resolve_downscale_cs.h](src/graphics/shaders/bytecode/d3d12_5_1/resolve_downscale_cs.h)
- [src/graphics/shaders/placeholder.ps.glsl](src/graphics/shaders/placeholder.ps.glsl)
- [src/graphics/shaders/resolve_downscale.cs.glsl](src/graphics/shaders/resolve_downscale.cs.glsl)
- [src/graphics/shaders/resolve_downscale.cs.hlsl](src/graphics/shaders/resolve_downscale.cs.hlsl)
- [src/graphics/shaders/vulkan_spirv/resolve_downscale_cs.h](src/graphics/shaders/vulkan_spirv/resolve_downscale_cs.h)
- [src/graphics/vulkan/command_processor.cpp](src/graphics/vulkan/command_processor.cpp)
- [src/graphics/vulkan/render_target_cache.cpp](src/graphics/vulkan/render_target_cache.cpp)
- [src/ui/d3d12/d3d12_provider.cpp](src/ui/d3d12/d3d12_provider.cpp)

</details>



The D3D12 Command Processor is the core component of the Direct3D 12 graphics backend that translates Xbox 360 GPU commands into native D3D12 API calls. It manages command buffering, resource binding, descriptor heaps, pipeline state, and synchronization for the entire rendering pipeline.

For the base command processor abstraction, see [Graphics System](#6.1).

---

## Architecture Overview

The `D3D12CommandProcessor` class extends the base `CommandProcessor` [include/rex/graphics/d3d12/command_processor.h:47]() and coordinates multiple subsystems to execute guest graphics commands on the host GPU. It utilizes a `DeferredCommandList` [src/graphics/d3d12/command_processor.cpp:65]() to buffer operations before submission to the hardware.

### Code-to-System Mapping: D3D12 Command Pipeline
This diagram associates specific code entities with the functional stages of the D3D12 command processing pipeline.

```mermaid
graph TB
    subgraph "Guest Input"
        RingBuffer["memory::RingBuffer<br/>(PM4 Packets)"]
    end
    
    subgraph "Translation & Processing"
        CmdProc["D3D12CommandProcessor"]
        PrimProc["D3D12PrimitiveProcessor"]
        Translator["DxbcShaderTranslator"]
    end
    
    subgraph "Caching & Resources"
        PipelineCache["PipelineCache<br/>(PSO Management)"]
        RTCache["D3D12RenderTargetCache<br/>(EDRAM Emulation)"]
        TexCache["D3D12TextureCache"]
        SharedMem["D3D12SharedMemory"]
    end
    
    subgraph "D3D12 Execution"
        DeferredCL["DeferredCommandList"]
        D3DList["ID3D12GraphicsCommandList"]
    end
    
    RingBuffer --> CmdProc
    CmdProc --> PrimProc
    CmdProc --> PipelineCache
    PipelineCache --> Translator
    
    CmdProc --> RTCache
    CmdProc --> TexCache
    CmdProc --> SharedMem
    
    CmdProc --> DeferredCL
    DeferredCL -- "Execute()" --> D3DList
```
**Sources:** [include/rex/graphics/d3d12/command_processor.h:47-68](), [src/graphics/d3d12/command_processor.cpp:63-67](), [src/graphics/d3d12/pipeline_cache.cpp:85-107]()

---

## Command Buffering System

Commands are not executed immediately but buffered in a `DeferredCommandList` [src/graphics/d3d12/command_processor.cpp:65]() to reduce API overhead and enable optimizations. This allows the processor to batch state changes and draw calls.

### DeferredCommandList Architecture

The `DeferredCommandList` acts as an intermediate command buffer, storing D3D12-like commands in a custom `command_stream_` [src/graphics/d3d12/deferred_command_list.cpp:24]().

```mermaid
graph LR
    subgraph "Recording Phase"
        Proc["D3D12CommandProcessor"]
        Write["WriteCommand()"]
        Stream["command_stream_<br/>(vector&lt;uintmax_t&gt;)"]
    end
    
    subgraph "Command Packet"
        Header["CommandHeader<br/>(Command Enum + Size)"]
        Args["Arguments<br/>(e.g., D3DDispatchArguments)"]
    end
    
    subgraph "Replay Phase"
        Exec["Execute()"]
        Switch["Switch(header.command)"]
        Native["Native D3D12 API"]
    end
    
    Proc --> Write
    Write --> Stream
    Stream --> Header
    Header --> Args
    
    Stream --> Exec
    Exec --> Switch
    Switch --> Native
```

**Key Implementation Details:**
- **Storage**: Commands are stored as a stream of `uintmax_t` to ensure alignment for various D3D12 structures [src/graphics/d3d12/deferred_command_list.cpp:24-25]().
- **Execution**: The `Execute` function iterates through the stream, casting the data back to specific argument structures like `D3DDrawIndexedInstancedArguments` [include/rex/graphics/d3d12/deferred_command_list.h:148-152]() or `ClearRenderTargetViewHeader` [include/rex/graphics/d3d12/deferred_command_list.h:66-75]().
- **Debug Integration**: Supports embedding debug markers directly into the stream via `PushDebugMarker` and `PopDebugMarker` which call the deferred list's `BeginDebugMarker` and `EndDebugMarker` [src/graphics/d3d12/command_processor.cpp:74-91]().

**Sources:** [include/rex/graphics/d3d12/deferred_command_list.h:30-153](), [src/graphics/d3d12/deferred_command_list.cpp:21-132]()

---

## Descriptor Management

The D3D12 backend supports two descriptor binding models, with a primary focus on **bindless** resources (Tier 2+ GPUs) to match the Xbox 360's flexible memory model.

### Bindless Resources
When `d3d12_bindless` is enabled [src/graphics/d3d12/command_processor.cpp:35](), the system utilizes a large persistent descriptor heap managed via CPU and GPU start handles [include/rex/graphics/d3d12/command_processor.h:97-104]().

**System Descriptors:**
The processor maintains a set of `SystemBindlessView` descriptors for core hardware resources [include/rex/graphics/d3d12/command_processor.h:121-160]():
- `kSharedMemoryRawSRV`: Provides shaders access to the entire guest physical memory [include/rex/graphics/d3d12/command_processor.h:124]().
- `kEdramRawSRV`: Provides access to the emulated EDRAM [include/rex/graphics/d3d12/command_processor.h:139]().
- `kGammaRampTableSRV` / `kGammaRampPWLSRV`: Used for post-processing color correction [include/rex/graphics/d3d12/command_processor.h:148-149]().

**Sources:** [include/rex/graphics/d3d12/command_processor.h:97-166](), [src/graphics/d3d12/command_processor.cpp:35-36]()

---

## Pipeline and Shader Caching

The `PipelineCache` handles the conversion of Xbox 360 shader microcode into DXBC (DirectX Bytecode) or DXIL (DirectX Intermediate Language).

### Pipeline Cache Components
| Component | Role | File Reference |
| :--- | :--- | :--- |
| `DxbcShaderTranslator` | Translates Xenos microcode to DXBC | [src/graphics/d3d12/pipeline_cache.cpp:98]() |
| `CreationThread` | Background pool for parallel PSO compilation | [src/graphics/d3d12/pipeline_cache.cpp:162]() |
| `InitializeShaderStorage` | Disk-based cache for persistent shader storage | [src/graphics/d3d12/command_processor.cpp:150]() |
| `d3d12_pipeline_creation_threads` | CVAR controlling compilation parallelism | [src/graphics/d3d12/pipeline_cache.cpp:57]() |

**Multi-threaded Compilation:**
The cache initializes a thread pool based on the `logical_processor_count` [src/graphics/d3d12/pipeline_cache.cpp:139-164](). This prevents "stuttering" during gameplay by compiling new Pipeline State Objects (PSOs) asynchronously.

**Sources:** [src/graphics/d3d12/pipeline_cache.cpp:85-164](), [src/graphics/d3d12/command_processor.cpp:147-151]()

---

## Render Target and Texture Management

### Render Target Cache (EDRAM Emulation)
The `D3D12RenderTargetCache` manages the EDRAM buffer. It supports multiple paths for accuracy, including `kPixelShaderInterlock` (Rasterizer Ordered Views) which allows pixel shaders to perform manual depth/color blending [src/graphics/d3d12/pipeline_cache.cpp:95-97](). The processor also handles occlusion queries via `ExecutePacketType3_EVENT_WRITE_ZPD`, writing results to `xe_gpu_depth_sample_counts` [src/graphics/d3d12/command_processor.cpp:153-166]().

### Texture Cache
The `D3D12TextureCache` maps Xenos texture formats to native host formats. 
- **Format Mapping**: Host formats are defined in a static table `host_formats_` [src/graphics/d3d12/texture_cache.cpp:83]().
- **Load Shaders**: The cache utilizes compute shaders for format conversion and tiling/untiling, such as `texture_load_dxt5_rgba8_cs.h` [src/graphics/d3d12/texture_cache.cpp:61]().
- **Swizzling**: The cache handles mapping Xenos swizzles (e.g., `XE_GPU_TEXTURE_SWIZZLE_RGBA`) to DXGI formats [src/graphics/d3d12/texture_cache.cpp:114]().

**Sources:** [src/graphics/d3d12/texture_cache.cpp:38-125](), [include/rex/graphics/d3d12/texture_cache.h:33](), [src/graphics/d3d12/command_processor.cpp:153-166]()

---

## Post-Processing and FXAA

The `D3D12CommandProcessor` includes a built-in post-processing stack implemented via compute shaders [src/graphics/d3d12/command_processor.cpp:53-61]().

| Shader | Purpose | File Reference |
| :--- | :--- | :--- |
| `fxaa_cs.h` | Standard Fast Approximate Anti-Aliasing | [src/graphics/d3d12/command_processor.cpp:58]() |
| `fxaa_extreme_cs.h` | High-quality FXAA variant | [src/graphics/d3d12/command_processor.cpp:59]() |
| `apply_gamma_pwl_cs.h` | Gamma correction using Piecewise Linear ramps | [src/graphics/d3d12/command_processor.cpp:54]() |
| `resolve_downscale_cs.h` | Resolution downscaling for scaled rendering | [src/graphics/d3d12/command_processor.cpp:60]() |

The processor maintains gamma ramp data in `gamma_ramp_256_entry_table_` and `gamma_ramp_pwl_rgb_` [src/graphics/command_processor.cpp:124-134](), which are uploaded to the GPU for use in these shaders.

**Sources:** [src/graphics/d3d12/command_processor.cpp:53-61](), [src/graphics/command_processor.cpp:118-136]()

---

# Page: Audio System

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/audio/audio_system.h](include/rex/audio/audio_system.h)
- [include/rex/audio/conversion.h](include/rex/audio/conversion.h)
- [include/rex/audio/downmix.h](include/rex/audio/downmix.h)
- [include/rex/audio/nop/nop_audio_system.h](include/rex/audio/nop/nop_audio_system.h)
- [include/rex/audio/sdl/sdl_audio_driver.h](include/rex/audio/sdl/sdl_audio_driver.h)
- [include/rex/audio/sdl/sdl_audio_system.h](include/rex/audio/sdl/sdl_audio_system.h)
- [include/rex/audio/xma/context.h](include/rex/audio/xma/context.h)
- [include/rex/audio/xma/decoder.h](include/rex/audio/xma/decoder.h)
- [include/rex/audio/xma/helpers.h](include/rex/audio/xma/helpers.h)
- [src/audio/audio_system.cpp](src/audio/audio_system.cpp)
- [src/audio/downmix.cpp](src/audio/downmix.cpp)
- [src/audio/sdl/sdl_audio_driver.cpp](src/audio/sdl/sdl_audio_driver.cpp)
- [src/audio/xma_context.cpp](src/audio/xma_context.cpp)
- [src/audio/xma_decoder.cpp](src/audio/xma_decoder.cpp)
- [src/kernel/xam/xam_notify.cpp](src/kernel/xam/xam_notify.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_audio.cpp](src/kernel/xboxkrnl/xboxkrnl_audio.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_audio_xma.cpp](src/kernel/xboxkrnl/xboxkrnl_audio_xma.cpp)

</details>



This document covers the audio subsystem of ReXGlue SDK, which provides Xbox 360 audio hardware emulation through SDL3 playback and FFmpeg-based XMA/WMA Pro decoding. The system translates Xbox 360 audio operations into host audio output, handling format conversion and codec decoding.

For information about other hardware abstraction systems, see [Graphics System](#6.1) and [Input System](#6.3).

---

## Overview

The audio system emulates Xbox 360 audio hardware by:

- **XMA Decoding**: Decoding Xbox Media Audio (XMA) and WMA Pro compressed audio using FFmpeg's `libavcodec` [src/audio/xma_context.cpp:69]().
- **Audio Playback**: Outputting decoded audio through SDL3's audio subsystem [src/audio/sdl/sdl_audio_driver.cpp:58-59]().
- **Format Conversion**: Converting Xbox 360's 6-channel sequential format to host-compatible interleaved formats using SIMD-accelerated routines [include/rex/audio/conversion.h:25-111]().
- **Frame-Based Processing**: Operating on frames of audio (typically 256 samples per channel) [src/audio/sdl/sdl_audio_driver.cpp:169-172]().
- **Thread-Safe Queuing**: Managing audio frame submission from the guest environment to the host playback system via `SDLAudioDriver::SubmitFrame` [src/audio/sdl/sdl_audio_driver.cpp:112-139]().

The system integrates with the runtime's memory subsystem to access guest audio buffers and provides synchronization through semaphores for timing-sensitive audio operations.

**Sources**: [src/audio/xma_decoder.cpp:31-54](), [src/audio/sdl/sdl_audio_driver.cpp:112-139](), [include/rex/audio/conversion.h:22-147]()

---

## System Architecture

The following diagram bridges the high-level audio concepts to the specific classes and entities in the codebase.

### Entity Mapping: Audio Subsystem

```mermaid
graph TB
    subgraph "Guest Environment"
        GuestAPU["XMA Registers<br/>(0x7FEA0000)"]
        GuestMem["Guest Memory<br/>(XMA_CONTEXT_DATA)"]
    end
    
    subgraph "Audio System Core"
        AudioSys["AudioSystem<br/>(src/audio/audio_system.cpp)"]
        XMADecoder["XmaDecoder<br/>(src/audio/xma_decoder.cpp)"]
        XMAContext["XmaContext<br/>(src/audio/xma_context.cpp)"]
    end
    
    subgraph "Audio Driver Layer"
        AudioDriver["AudioDriver<br/>(Base Class)"]
        SDLDriver["SDLAudioDriver<br/>(src/audio/sdl/sdl_audio_driver.cpp)"]
    end
    
    subgraph "Third-Party Libraries"
        SDL3["SDL3 Audio Stream<br/>(SDL_AudioStream)"]
        FFmpeg["FFmpeg libavcodec<br/>(AV_CODEC_ID_XMAFRAMES)"]
    end
    
    GuestAPU -->|"MMIORead/Write"| XMADecoder
    GuestMem -->|"XMA_CONTEXT_DATA::Store"| XMAContext
    
    AudioSys -->|"manages"| XMADecoder
    AudioSys -->|"pumps"| AudioDriver
    XMADecoder -->|"worker thread"| XMAContext
    XMAContext -->|"decodes via"| FFmpeg
    
    AudioDriver --> SDLDriver
    SDLDriver -->|"SDL_OpenAudioDeviceStream"| SDL3
```

**Sources**: [src/audio/audio_system.cpp:49-72](), [src/audio/xma_decoder.cpp:89-138](), [src/audio/xma_context.cpp:58-93](), [src/audio/sdl/sdl_audio_driver.cpp:31-110]()

---

## XMA Decoder Subsystem

The XMA decoder is responsible for managing the specialized Xbox 360 audio contexts. It handles the MMIO interface and the background worker thread that performs decoding.

### MMIO and Context Management
The `XmaDecoder` registers a virtual mapped range at `0x7FEA0000` to handle hardware register access [src/audio/xma_decoder.cpp:95-102](). It maintains an array of 64 `XmaContext` objects, each representing a potential audio stream [src/audio/xma_decoder.cpp:115-121](). Contexts are allocated in system physical memory via `SystemHeapAlloc` and mapped into guest space [src/audio/xma_decoder.cpp:108-112]().

### Background Decoding
The `XmaDecoder` runs a dedicated "XMA Decoder" thread [src/audio/xma_decoder.cpp:133](). This thread loops through all allocated contexts and calls `XmaContext::Work()` [src/audio/xma_decoder.cpp:140-165](). It uses an auto-reset event `work_event_` to block when no contexts require processing [src/audio/xma_decoder.cpp:163]().

### XMA_CONTEXT_DATA
This structure represents the 64-byte bitfield used by the Xbox 360 hardware to track stream state, including input/output buffer pointers, sample rates, and loop information [include/rex/audio/xma/context.h:48-152](). It includes helper methods like `IsConsumeOnlyContext()` to identify streams that are draining remaining subframes without new input [include/rex/audio/xma/context.h:149-151]().

**Sources**: [src/audio/xma_decoder.cpp:89-138](), [include/rex/audio/xma/context.h:48-153](), [src/audio/xma_decoder.cpp:140-165]()

---

## XMA Context Decoding (FFmpeg)

Each `XmaContext` manages an instance of the FFmpeg `AVCodecContext` configured for the `AV_CODEC_ID_XMAFRAMES` codec [src/audio/xma_context.cpp:69-79]().

### Decoding Logic Flow

```mermaid
graph LR
    ContextWork["XmaContext::Work"]
    GetGuest["TranslateVirtual<br/>(guest_ptr)"]
    PrepareRB["PrepareOutputRingBuffer"]
    FFmpegDec["XmaContext::Decode"]
    AVSend["avcodec_send_packet"]
    AVRecv["avcodec_receive_frame"]
    Consume["XmaContext::Consume"]
    
    ContextWork --> GetGuest
    GetGuest --> PrepareRB
    PrepareRB --> FFmpegDec
    FFmpegDec --> AVSend
    AVSend --> AVRecv
    AVRecv --> Consume
    Consume -->|"Store PCM to RB"| PrepareRB
```

The decoding loop ensures that at least `minimum_subframe_decode_count` blocks are available in the output buffer before attempting a decode [src/audio/xma_context.cpp:126-133](). If the context is in a "consume-only" state, it simply drains remaining subframes from previous operations [src/audio/xma_context.cpp:114-122]().

**Sources**: [src/audio/xma_context.cpp:95-152](), [src/audio/xma_context.cpp:58-93](), [include/rex/audio/xma/helpers.h:20-46]()

---

## SDL Audio Driver

The `SDLAudioDriver` implements the `AudioDriver` interface using SDL3 for cross-platform audio output.

### Initialization
During `Initialize()`, the driver attempts to open the default playback device with a preferred spec of 48kHz, Float32, and 6 channels (5.1 surround) [src/audio/sdl/sdl_audio_driver.cpp:52-59](). If 6 channels are not supported (e.g., on a 2-channel device), it falls back to stereo [src/audio/sdl/sdl_audio_driver.cpp:78-94]().

### Frame Submission
Guest code (or the AudioSystem) submits PCM frames via `SubmitFrame(uint32_t frame_ptr)` [src/audio/sdl/sdl_audio_driver.cpp:112]().
1. The guest virtual address is translated to a host pointer [src/audio/sdl/sdl_audio_driver.cpp:113]().
2. The frame is copied into a local buffer managed by `frames_queued_` [src/audio/sdl/sdl_audio_driver.cpp:117-139]().
3. A CPU profile counter tracks the buffer queue depth [src/audio/sdl/sdl_audio_driver.cpp:137]().

### Output Mixing and Downmixing
Decoded audio is processed through a mixing stage that handles master gain and surround-to-stereo folding [src/audio/downmix.cpp:28-56]().
- **Stereo Fold**: Uses weights (defaulting to ITU-R BS.775) to fold 5.1 audio into stereo [include/rex/audio/downmix.h:26-31]().
- **Surround Mix**: Provides unity passthrough weights for multi-channel devices [include/rex/audio/downmix.h:46-50]().
- **Conversion**: SIMD routines in `conversion.h` handle the heavy lifting of byte-swapping (BE to LE) and interleaving [include/rex/audio/conversion.h:25-111]().

**Sources**: [src/audio/sdl/sdl_audio_driver.cpp:39-110](), [src/audio/downmix.cpp:11-58](), [include/rex/audio/downmix.h:13-65](), [include/rex/audio/conversion.h:22-111]()

---

## Xbox Kernel Audio Exports

The kernel exports in `xboxkrnl_audio.cpp` and `xboxkrnl_audio_xma.cpp` provide the interface between the guest OS and the ReXGlue `AudioSystem`.

| Export Name | ReXGlue Implementation | Description |
|-------------|-------------------------|-------------|
| `XAudioRegisterRenderDriverClient` | `XAudioRegisterRenderDriverClient_entry` | Registers a guest callback to be invoked by the Audio Worker thread [src/kernel/xboxkrnl/xboxkrnl_audio.cpp:54-80](). |
| `XAudioSubmitRenderDriverFrame` | `XAudioSubmitRenderDriverFrame_entry` | Forwards guest PCM samples to the `AudioSystem::SubmitFrame` [src/kernel/xboxkrnl/xboxkrnl_audio.cpp:91-106](). |
| `XMACreateContext` | `XMACreateContext_entry` | Allocates an XMA decoder context via `XmaDecoder::AllocateContext` [src/kernel/xboxkrnl/xboxkrnl_audio_xma.cpp:66-77](). |
| `XMAInitializeContext` | `XMAInitializeContext_entry` | Sets up physical buffer pointers and parameters for an XMA stream [src/kernel/xboxkrnl/xboxkrnl_audio_xma.cpp:125-170](). |
| `XMAReleaseContext` | `XMAReleaseContext_entry` | Frees an allocated XMA context [src/kernel/xboxkrnl/xboxkrnl_audio_xma.cpp:79-85](). |

### Audio Worker Thread
The `AudioSystem` runs a "Audio Worker" thread [src/audio/audio_system.cpp:93](). This thread waits on semaphores (`client_semaphores_`) signaled by the audio backend and then dispatches the guest's registered callback via `function_dispatcher_->Execute` [src/audio/audio_system.cpp:105-160](). The thread can wait for up to `kMaximumClientCount + 1` handles (including the `shutdown_event_`) [src/audio/audio_system.cpp:94]().

**Sources**: [src/kernel/xboxkrnl/xboxkrnl_audio.cpp:54-106](), [src/kernel/xboxkrnl/xboxkrnl_audio_xma.cpp:66-170](), [src/audio/audio_system.cpp:80-174]()

---

## Configuration and CVARs

The audio system behavior can be adjusted using CVARs:

| CVAR | Default | Description |
|------|---------|-------------|
| `ffmpeg_verbose` | `false` | Enables verbose logging from the FFmpeg decoder [src/audio/xma_decoder.cpp:29](). |
| `audio_mute` | `false` | Mutes the `SDLAudioDriver` output [src/audio/sdl/sdl_audio_driver.cpp:27](). |
| `audio_maxqframes` | `8` | Maximum number of buffered audio frames (range 4-64). Lowering reduces latency [src/audio/audio_system.cpp:27-29](). |

**Sources**: [src/audio/xma_decoder.cpp:29](), [src/audio/sdl/sdl_audio_driver.cpp:27](), [src/audio/audio_system.cpp:27-29]()

---

# Page: Input System

# Input System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/input/device.h](include/rex/input/device.h)
- [include/rex/input/device_assignment.h](include/rex/input/device_assignment.h)
- [include/rex/input/input_driver.h](include/rex/input/input_driver.h)
- [include/rex/input/input_system.h](include/rex/input/input_system.h)
- [include/rex/input/mnk/mnk_input_driver.h](include/rex/input/mnk/mnk_input_driver.h)
- [include/rex/input/nop/nop_input_driver.h](include/rex/input/nop/nop_input_driver.h)
- [include/rex/input/sdl/sdl_input_driver.h](include/rex/input/sdl/sdl_input_driver.h)
- [include/rex/input/state_merge.h](include/rex/input/state_merge.h)
- [include/rex/input/xinput/xinput_input_driver.h](include/rex/input/xinput/xinput_input_driver.h)
- [include/rex/ui/ui_event.h](include/rex/ui/ui_event.h)
- [include/rex/ui/window.h](include/rex/ui/window.h)
- [include/rex/ui/window_sdl.h](include/rex/ui/window_sdl.h)
- [src/input/device_assignment.cpp](src/input/device_assignment.cpp)
- [src/input/input_system.cpp](src/input/input_system.cpp)
- [src/input/mnk/mnk_input_driver.cpp](src/input/mnk/mnk_input_driver.cpp)
- [src/input/sdl/sdl_input_driver.cpp](src/input/sdl/sdl_input_driver.cpp)
- [src/input/xinput/xinput_input_driver.cpp](src/input/xinput/xinput_input_driver.cpp)
- [src/ui/window_sdl.cpp](src/ui/window_sdl.cpp)

</details>



The Input System provides Xbox 360 controller emulation through a multi-driver architecture that supports physical gamepads (via SDL3 or XInput), keyboard/mouse emulation, and headless operation. It implements the Xbox 360 XInput API, allowing recompiled games to query controller state through familiar `XamInputGetState`, `XamInputSetState`, and `XamInputGetCapabilities` calls.

## Architecture Overview

The Input System follows a coordinator pattern where `InputSystem` manages multiple `InputDriver` implementations. A critical distinction in the ReXGlue architecture is the separation between **Physical Devices** (enumerated by drivers) and **Guest Users** (the 0-3 slots the game sees). This mapping is managed by a `DeviceAssignment` strategy [include/rex/input/input_system.h:43-67]().

### Input System Entity Map
This diagram bridges the conceptual input flow to specific code entities within the SDK.

```mermaid
graph TB
    subgraph "XAM Layer (Kernel Space)"
        XamApi["XamInputGetState"]
    end
    
    subgraph "InputSystem (rex::input)"
        IS["InputSystem Class"]
        Refresh["InputSystem::RefreshDevices"]
        DA["DeviceAssignment Strategy"]
        ADT["ActiveDeviceTracker"]
    end
    
    subgraph "Drivers (rex::input::*)"
        SDLDrv["sdl::SDLInputDriver"]
        XInDrv["xinput::XinputInputDriver"]
        MnKDrv["mnk::MnkInputDriver"]
    end
    
    subgraph "Platform Backends"
        SDL3["SDL3 Gamepad API"]
        Win32["XInput1_4.dll"]
        Window["rex::ui::Window Events"]
    end

    XamApi --> IS
    IS --> Refresh
    Refresh --> DA
    DA --> ADT
    IS --> SDLDrv
    IS --> XInDrv
    IS --> MnKDrv
    
    SDLDrv --> SDL3
    XInDrv --> Win32
    MnKDrv --> Window
```
**Sources:** [src/input/input_system.cpp:169-213](), [include/rex/input/input_system.h:28-68](), [include/rex/input/input_driver.h:30-66]()

## Core Components

### InputSystem Class

`InputSystem` is the primary implementation of `system::IInputSystem` [include/rex/input/input_system.h:28](). It coordinates drivers and maintains the mapping of physical devices to guest ordinals. Ordinals are never recycled during a session; if a pad is unplugged, its slot remains vacant to prevent renumbering existing controllers [src/input/input_system.cpp:94-107]().

| Method | Purpose |
|--------|---------|
| `RefreshDevices()` | Re-enumerates every driver and notifies the assignment when the set changes [src/input/input_system.cpp:81-167]() |
| `GetCapabilities()` | Prefers the "active" device (pad in hand) for a user to provide correct button glyphs [src/input/input_system.cpp:187-213]() |
| `AddDriver()` | Registers a new driver instance [src/input/input_system.cpp:57-59]() |
| `AttachWindow()` | Propagates the native window to all drivers for event listening [src/input/input_system.cpp:61-66]() |

### Device Assignment and Ordinals
Devices are assigned a `DeviceId` by their respective drivers. The `InputSystem` then assigns a stable `ordinal`. Physical devices receive the lowest available integer (0, 1, 2...), while "Synthetic" devices (like Keyboard/Mouse) are assigned `kSyntheticOrdinal` (UINT32_MAX) so they do not occupy physical guest slots by default [src/input/input_system.cpp:38-40](), [src/input/input_system.cpp:119-123]().

**Sources:** [src/input/input_system.cpp:81-167](), [include/rex/input/input_system.h:50-68]()

## SDL Input Driver

`SDLInputDriver` provides cross-platform gamepad support using SDL3. It utilizes an asynchronous event watch to ensure no inputs are dropped even if the UI thread is busy [src/input/sdl/sdl_input_driver.cpp:69-89]().

### Event Flow
The driver hooks into the SDL event loop and filters for joystick and gamepad events.

```mermaid
graph LR
    subgraph "SDL3 Subsystem"
        SDLEv["SDL_Event"]
    end

    subgraph "SDLInputDriver"
        Watch["SDL_AddEventWatch"]
        Queue["pending_events_ (std::vector)"]
        Drain["DrainAndLock()"]
        H_Btn["OnControllerDeviceButtonChangedLocked"]
    end

    SDLEv --> Watch
    Watch --> Queue
    Queue --> Drain
    Drain --> H_Btn
```
**Sources:** [src/input/sdl/sdl_input_driver.cpp:59-90](), [include/rex/input/sdl/sdl_input_driver.h:77-83]()

## MnK (Mouse and Keyboard) Driver

The `MnKInputDriver` emulates a physical controller using window events. It is enabled via the `mnk_mode` CVAR [src/input/mnk/mnk_input_driver.cpp:26]().

### Keybind Logic and Modifiers
Keybinds are defined as comma-separated strings (e.g., `keybind_a` = "Semicolon,Space") [src/input/mnk/mnk_input_driver.cpp:33](). The driver supports modifier prefixes like `Shift+`, `Ctrl+`, and `Alt+`. Modifier matching is exact: "Shift+Up" will only fire if Shift is held, allowing the D-pad to share keys with other functions [src/input/mnk/mnk_input_driver.cpp:68-76]().

### Mouse Emulation
The driver can map mouse movement to the Right Stick (`mnk_mouse` CVAR). It handles relative mouse mode by locking the cursor to the window and reporting deltas [include/rex/input/mnk/mnk_input_driver.h:88-90](), [src/input/mnk/mnk_input_driver.cpp:27-31]().

| Feature | Implementation |
|---------|----------------|
| **Sensitivity** | Controlled by `mnk_sensitivity` (0.01 to 10.0) [src/input/mnk/mnk_input_driver.cpp:30-31]() |
| **Capture** | Managed via `ApplyMouseCaptureFromUIThread` and `ReleaseMouseCapture` [include/rex/input/mnk/mnk_input_driver.h:67-68]() |
| **Keystrokes** | Buffered in `keystroke_queue_` for guest polling [include/rex/input/mnk/mnk_input_driver.h:102-103]() |

**Sources:** [src/input/mnk/mnk_input_driver.cpp:26-138](), [include/rex/input/mnk/mnk_input_driver.h:28-107]()

## Window Integration

Input drivers often act as `WindowListener` or `WindowInputListener` to receive platform-specific events.

### Cursor Auto-Hide
The `WindowSDL` implementation includes a `CursorAutoHideTimerCallback`. This timer runs on an SDL thread and defers a `SDL_HideCursor()` call to the UI thread if the cursor state is `kAutoHidden` [src/ui/window_sdl.cpp:87-97]().

### Mouse Mode Transitions
`WindowSDL` manages the transition between absolute and relative mouse modes via `SetRelativeMouseMode`. This is critical for MnK drivers to provide a standard "first-person" look experience [include/rex/ui/window_sdl.h:35-36]().

**Sources:** [src/ui/window_sdl.cpp:87-183](), [include/rex/ui/window.h:44-131](), [include/rex/ui/window_sdl.h:28-87]()

## Data Structures

### Device Information
Used to track physical devices across drivers.
```cpp
struct DeviceInfo {
  DeviceId id;       // Unique ID assigned by driver
  uint32_t ordinal;  // Stable guest slot index
  std::string name;
  std::string guid;
  bool synthetic;    // True for MnK/Emulated devices
};
```
**Sources:** [include/rex/input/input_system.h:66-67](), [src/input/input_system.cpp:88-92]()

### Merging Strategy
When multiple drivers provide input for the same user index, `InputSystem` merges them.
* **Buttons:** Bitwise OR.
* **Triggers:** Maximum value.
* **Thumbsticks:** Maximum magnitude.

**Sources:** [src/input/input_system.cpp:94-138]()

---

# Page: User Interface Layer

# User Interface Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_build-platform.yaml](.github/workflows/_build-platform.yaml)
- [include/rex/ui/flags.h](include/rex/ui/flags.h)
- [include/rex/ui/sdl_virtual_key.h](include/rex/ui/sdl_virtual_key.h)
- [include/rex/ui/surface.h](include/rex/ui/surface.h)
- [include/rex/ui/surface_gnulinux.h](include/rex/ui/surface_gnulinux.h)
- [include/rex/ui/vulkan/api.h](include/rex/ui/vulkan/api.h)
- [include/rex/ui/vulkan/functions/instance_khr_wayland_surface.inc](include/rex/ui/vulkan/functions/instance_khr_wayland_surface.inc)
- [include/rex/ui/vulkan/instance.h](include/rex/ui/vulkan/instance.h)
- [include/rex/ui/window_listener.h](include/rex/ui/window_listener.h)
- [include/rex/ui/windowed_app_context_sdl.h](include/rex/ui/windowed_app_context_sdl.h)
- [src/ui/CMakeLists.txt](src/ui/CMakeLists.txt)
- [src/ui/sdl_virtual_key.cpp](src/ui/sdl_virtual_key.cpp)
- [src/ui/surface_gnulinux.cpp](src/ui/surface_gnulinux.cpp)
- [src/ui/vulkan/vulkan_instance.cpp](src/ui/vulkan/vulkan_instance.cpp)
- [src/ui/vulkan/vulkan_presenter.cpp](src/ui/vulkan/vulkan_presenter.cpp)
- [src/ui/window.cpp](src/ui/window.cpp)
- [src/ui/windowed_app_context_sdl.cpp](src/ui/windowed_app_context_sdl.cpp)
- [src/ui/windowed_app_main_sdl.cpp](src/ui/windowed_app_main_sdl.cpp)

</details>



The User Interface Layer provides the application framework, windowing system, and user interaction components for ReXGlue applications. This includes the `ReXApp` base class that consumer projects inherit from, ImGui-based overlay dialogs for debugging and configuration, and a runtime-configurable keybind system backed by CVARs.

For detailed coverage of the keybind system and CVAR integration, see [Keybind System & CVARs](#7.1). For implementation details of the debug, settings, and console overlays, see [ImGui Overlays](#7.2).

---

## Application Framework

### ReXApp and WindowedApp Framework

ReXGlue applications are built upon a windowed framework that abstracts platform-specific message loops. The `WindowedApp` interface and its SDL implementation coordinate the application lifecycle, including initialization, the main loop, and shutdown.

**Key components:**
- **WindowedAppContext**: An abstraction for the UI thread's event loop. The `SDLWindowedAppContext` implementation uses SDL3 to handle platform events, wakeups, and paint requests [src/ui/windowed_app_context_sdl.cpp:40-72]().
- **Main Loop**: The application enters `RunMainMessageLoop`, which waits for and dispatches events until a quit request is processed [src/ui/windowed_app_context_sdl.cpp:87-97]().
- **Thread Safety**: The framework provides `NotifyUILoopOfPendingFunctions` to allow non-UI threads to safely queue work for execution on the UI thread [src/ui/windowed_app_context_sdl.cpp:74-79]().

**Code Entity Mapping: Application Lifecycle**
```mermaid
graph TB
    subgraph "Framework Entry [src/ui/windowed_app_main_sdl.cpp]"
        Entry["WindowedAppMain"]
    end
    
    subgraph "Context Management [src/ui/windowed_app_context_sdl.cpp]"
        Ctx["SDLWindowedAppContext"]
        Init["Initialize()"]
        Loop["RunMainMessageLoop()"]
        Process["ProcessEvent()"]
    end
    
    subgraph "Event Handling"
        Quit["ProcessQuitRequest()"]
        Wake["ExecutePendingFunctionsFromUIThread()"]
        WinEv["WindowSDL::HandleWindowEvent()"]
    end
    
    Entry --> Init
    Entry --> Loop
    Loop --> Process
    Process --> Quit
    Process --> Wake
    Process --> WinEv
```

**Sources:** [src/ui/windowed_app_context_sdl.cpp:28-181](), [src/ui/windowed_app.cpp:18-21](), [src/ui/CMakeLists.txt:18-20]()

---

## Windowing and Input Dispatch

The `ui::Window` class manages the application's surface and coordinates input event distribution through a listener pattern. The system is built on SDL3, providing platform independence for Win32, Linux (Wayland/X11), and macOS [src/ui/CMakeLists.txt:66-79]().

### Window Configuration & CVARs
Window properties are runtime-configurable via CVARs, allowing users to persist settings like resolution and fullscreen state:
- `window_width` / `window_height`: Startup dimensions [src/ui/window.cpp:24-32]().
- `fullscreen`: Toggle for fullscreen mode [src/ui/window.cpp:37]().
- `video_driver`: Manual override for SDL drivers (e.g., "wayland" or "x11") [src/ui/window.cpp:45-48]().

### Input Listeners
Windows support multiple layers of input handling via `WindowInputListener`. Listeners are managed with a Z-order priority system [src/ui/window.cpp:131-162](). This allows ImGui overlays to capture input (keyboard, mouse, text input) before it reaches the guest application logic.

**Sources:** [src/ui/window.cpp:24-162](), [include/rex/ui/flags.h:29-33](), [src/ui/windowed_app_context_sdl.cpp:140-171]()

---

## Graphics Presentation

### Presenter Abstraction
ReXGlue utilizes a `Presenter` abstraction to bridge the gap between guest framebuffers and host UI. The system supports multiple backends:
- **Vulkan**: `VulkanPresenter` manages swapchains, semaphores, and command pools for Vulkan-based rendering [src/ui/vulkan/vulkan_presenter.cpp:140-180]().
- **D3D12**: `D3D12Presenter` provides the equivalent implementation for DirectX 12 environments [src/ui/CMakeLists.txt:58]().

### Surface Management
The `Surface` class represents the platform-specific handle (HWND, Wayland Surface, etc.) that the `Presenter` draws to [include/rex/ui/surface.h:23-47](). It provides physical pixel dimensions to ensure 1:1 aspect ratio rendering [include/rex/ui/surface.h:55-74]().

**Code Entity Mapping: UI Presentation**
```mermaid
graph LR
    subgraph "Surface Layer [include/rex/ui/surface.h]"
        Surface["Surface (Base)"]
        XcbSurf["XcbWindowSurface"]
        WaySurf["WaylandSurface"]
    end

    subgraph "Presentation Layer [src/ui/presenter.cpp]"
        Presenter["Presenter (Base)"]
        VkPres["VulkanPresenter [src/ui/vulkan/vulkan_presenter.cpp]"]
        D3D12Pres["D3D12Presenter [src/ui/d3d12/d3d12_presenter.cpp]"]
    end

    subgraph "Vulkan Infrastructure [src/ui/vulkan/]"
        VkInst["VulkanInstance"]
        VkDev["VulkanDevice"]
        VkSub["Submission"]
    end

    Surface --> Presenter
    Presenter --> VkPres
    Presenter --> D3D12Pres
    VkPres --> VkInst
    VkPres --> VkDev
    VkPres --> VkSub
```

For detailed implementation coverage, see [ImGui Overlays](#7.2).

**Sources:** [include/rex/ui/surface.h:23-82](), [src/ui/vulkan/vulkan_presenter.cpp:140-180](), [src/ui/vulkan/vulkan_instance.cpp:34-175](), [src/ui/surface_gnulinux.cpp:21-41]()

---

## Keybind System & CVARs

The UI layer features a global keybind registry and a CVAR system for runtime configuration and persistence.

- **Keybinds**: Managed via `keybinds.cpp`, allowing mapping of physical keys (SDL virtual keys) to application actions [src/ui/CMakeLists.txt:11-15]().
- **CVARs**: Defined using macros like `REXCVAR_DEFINE_INT32` and `REXCVAR_DEFINE_BOOL`. They include metadata for ranges and lifecycle (e.g., `kRequiresRestart`) [src/ui/window.cpp:24-66]().
- **FidelityFX Integration**: The presenter supports advanced upscaling and sharpening (FSR/CAS) which are toggled via CVARs [include/rex/ui/flags.h:21-25](), [src/ui/vulkan/vulkan_presenter.cpp:112-120]().

For full details on the keybind system architecture, see [Keybind System & CVARs](#7.1).

**Sources:** [src/ui/window.cpp:24-66](), [include/rex/ui/flags.h:17-65](), [src/ui/vulkan/vulkan_presenter.cpp:49-59]()

---

## Summary

The User Interface Layer provides the essential framework for host-guest interaction:

- **Windowing**: Platform-agnostic window creation and management via SDL3.
- **Overlays**: A robust ImGui-based system for debugging, logging, and settings.
- **Graphics**: High-performance presentation using Vulkan and D3D12 backends with FidelityFX support.
- **Configuration**: A unified CVAR system for managing windowing, graphics, and input settings.

For keybind implementation details and CVAR integration, see [Keybind System & CVARs](#7.1).  
For overlay dialog implementations and ImGui usage patterns, see [ImGui Overlays](#7.2).

**Sources:** [src/ui/windowed_app_context_sdl.cpp](), [src/ui/window.cpp](), [src/ui/vulkan/vulkan_presenter.cpp](), [include/rex/ui/surface.h]()

---

# Page: Keybind System & CVARs

# Keybind System & CVARs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/cvar.h](include/rex/cvar.h)
- [include/rex/cvar_cli.h](include/rex/cvar_cli.h)
- [include/rex/ui/keybinds.h](include/rex/ui/keybinds.h)
- [include/rex/ui/overlay/console_overlay.h](include/rex/ui/overlay/console_overlay.h)
- [include/rex/ui/overlay/debug_overlay.h](include/rex/ui/overlay/debug_overlay.h)
- [include/rex/ui/overlay/settings_overlay.h](include/rex/ui/overlay/settings_overlay.h)
- [include/rex/ui/windowed_app.h](include/rex/ui/windowed_app.h)
- [src/core/cvar.cpp](src/core/cvar.cpp)
- [src/ui/keybinds.cpp](src/ui/keybinds.cpp)
- [src/ui/overlay/console_commands.cpp](src/ui/overlay/console_commands.cpp)
- [src/ui/overlay/console_overlay.cpp](src/ui/overlay/console_overlay.cpp)
- [src/ui/overlay/debug_overlay.cpp](src/ui/overlay/debug_overlay.cpp)
- [src/ui/overlay/settings_overlay.cpp](src/ui/overlay/settings_overlay.cpp)
- [tests/unit/core/cvar_test.cpp](tests/unit/core/cvar_test.cpp)

</details>



The keybind system provides runtime-configurable key bindings backed by a configuration variable (CVAR) system, enabling persistent storage and integration with the settings overlay UI. This page covers the `VirtualKey` abstraction, the global bind registry, and the underlying CVAR framework used for settings management and persistence.

---

## System Architecture

The keybind system bridges low-level keyboard input to high-level application actions through a three-layer architecture: virtual key abstraction, CVAR-backed configuration, and event dispatch.

### Keybind & CVAR Data Flow
Title: Keybind and CVAR Interaction Flow
```mermaid
graph TB
    subgraph "Input Layer [VirtualKey enum]"
        Window["ui::Window"]
        KeyEvent["KeyEvent"]
        VK["VirtualKey"]
    end
    
    subgraph "Configuration Layer [cvar.cpp]"
        CVARRegistry["GetRegistryStorage()<br/>std::vector&lt;FlagEntry&gt;"]
        CVARIndex["GetRegistryIndex()<br/>unordered_map&lt;string, size_t&gt;"]
        ApplyToml["ApplyTomlTable()"]
        SetFlag["SetFlagFromSource()"]
        Pending["GetPendingValuesStorage()"]
    end
    
    subgraph "Keybind Registry [keybinds.cpp]"
        BindRegistry["g_binds<br/>std::deque&lt;BindEntry&gt;"]
        RegisterBind["RegisterBind()"]
        ProcessKeyEvent["ProcessKeyEvent()"]
    end
    
    subgraph "Storage"
        ConfigFile["app.toml<br/>TOML++ Storage"]
        EnvVars["REX_* Env Vars"]
    end
    
    Window --> KeyEvent
    KeyEvent --> VK
    
    RegisterBind --> BindRegistry
    RegisterBind -- "RegisterFlag()" --> CVARRegistry
    
    ProcessKeyEvent -- "ParseVirtualKey()" --> VK
    ProcessKeyEvent --> BindRegistry
    
    ApplyToml --> SetFlag
    SetFlag --> CVARRegistry
    ConfigFile --> ApplyToml
    EnvVars -- "ApplyEnvironment()" --> SetFlag
    Pending -- "Apply late registration" --> CVARRegistry
```
**Sources**: [src/ui/keybinds.cpp:168-215](), [src/core/cvar.cpp:48-68](), [src/core/cvar.cpp:81-138](), [include/rex/cvar.h:132-176]()

---

## VirtualKey Abstraction

The system uses a platform-independent `VirtualKey` enumeration to represent physical keys and mouse buttons. Bidirectional mapping between these enums and human-readable strings is handled by `kKeyNames` [src/ui/keybinds.cpp:22-144]().

### Key Name Mapping

| Category | Example Keys | VirtualKey Range |
|----------|--------------|------------------|
| Function Keys | `F1` - `F24` | `VirtualKey::kF1` - `kF24` |
| Letters | `A` - `Z` | `VirtualKey::kA` - `kZ` |
| Digits | `0` - `9` | `VirtualKey::k0` - `k9` |
| OEM/Special | `Backtick`, `Minus`, `Plus` | `VirtualKey::kOem3`, `kOemMinus`, `kOemPlus` |
| Control | `Escape`, `Return`, `Space`, `Tab` | `VirtualKey::kEscape`, `kReturn`, `kSpace`, `kTab` |
| Navigation | `Left`, `Right`, `Up`, `Down` | `VirtualKey::kLeft`, `kRight`, `kUp`, `kDown` |
| Modifiers | `Shift`, `Control`, `Alt` | `VirtualKey::kShift`, `kControl`, `VirtualKey::kMenu` |
| Numpad | `Numpad0` - `Numpad9`, `NumpadEnter` | `VirtualKey::kNumpad0` - `kNumpad9`, `kReturn` |
| Mouse | `LMB`, `RMB`, `MMB` | `VirtualKey::kLButton`, `kRButton`, `kMButton` |

### Conversion Functions
- **`ParseVirtualKey(name)`**: Looks up a string in `kKeyNames` and returns the corresponding enum [src/ui/keybinds.cpp:146-149]().
- **`VirtualKeyToString(vk)`**: Performs a reverse lookup to find the string name for an enum [src/ui/keybinds.cpp:151-158]().
- **`ImGuiKeyToVirtualKey(key)`**: A utility function used by the settings overlay to convert ImGui input keys into the SDK's internal `VirtualKey` format [src/ui/overlay/settings_overlay.cpp:56-157]().

**Sources**: [src/ui/keybinds.cpp:22-158](), [src/ui/overlay/settings_overlay.cpp:56-157]()

---

## CVAR System (Configuration Variables)

CVARs provide typed, persistent configuration storage with metadata for validation, UI categorization, and lifecycle management.

### Flag Registration & Macros
CVARs are defined using specialized macros (e.g., `REXCVAR_DEFINE_BOOL`, `REXCVAR_DEFINE_INT32`) in `.cpp` files [include/rex/cvar.h:7-13]() and declared for external use via `REXCVAR_DECLARE` [include/rex/cvar.h:34-38]().

Metadata can be chained using the `FlagRegistrar` interface. The implementation uses a `Source` enum [include/rex/cvar.h:144-150]() to manage priority:
1. `kDefault`: Compiled-in default.
2. `kConfig`: TOML config file.
3. `kEnvironment`: `REX_*` environment variables.
4. `kCommandLine`: `--flag` arguments.
5. `kRuntime`: Console or UI modifications.

### Lifecycle Metadata
The `Lifecycle` enum [include/rex/cvar.h:136-140]() determines when a CVAR can be modified:
- `kInitOnly`: Can only be set during initialization (before `FinalizeInit`) [include/rex/cvar.h:137]().
- `kHotReload`: Default; changes apply immediately at runtime [include/rex/cvar.h:138]().
- `kRequiresRestart`: Changes are tracked but only take effect after application restart [include/rex/cvar.h:139]().

### Validation Constraints
The `Constraints` struct [include/rex/cvar.h:153-161]() allows enforcing:
- **Range**: Min/Max numeric bounds [src/core/cvar.cpp:164-188]().
- **Allowed Values**: A whitelist of valid strings [src/core/cvar.cpp:191-203]().
- **Custom Validator**: A functional predicate for complex logic [src/core/cvar.cpp:206-209]().

**Sources**: [include/rex/cvar.h:132-176](), [src/core/cvar.cpp:160-212](), [tests/unit/core/cvar_test.cpp:19-30]()

---

## Keybind Registry Implementation

The keybind registry manages actions triggered by specific keys. Each bind is internally represented by a `BindEntry` [src/ui/keybinds.cpp:162-166]().

### BindEntry Structure
```cpp
struct BindEntry {
  std::string name;          // Unique CVAR name
  std::string current_key;   // Current key name (e.g. "F4")
  std::function<void()> callback; // Action to execute
};
```

### Registration Mechanism
`RegisterBind` [src/ui/keybinds.cpp:171-199]() performs two tasks:
1. Adds a `BindEntry` to the global `g_binds` deque [src/ui/keybinds.cpp:176-179]().
2. Registers a corresponding **String CVAR** in the `Input/Keybinds/System` category [src/ui/keybinds.cpp:186-198]().

The CVAR's `getter` and `setter` capture a pointer to the `BindEntry::current_key` string [src/ui/keybinds.cpp:191-195](). Because `g_binds` is a `std::deque`, pointers to elements remain stable even as new binds are added [src/ui/keybinds.cpp:182-184]().

### Event Processing
When a `KeyEvent` occurs, `ProcessKeyEvent` [src/ui/keybinds.cpp:211-215]() iterates through the registry. It checks for a valid callback and matches the event's key against the parsed `current_key` string.

**Sources**: [src/ui/keybinds.cpp:160-215]()

---

## Initialization & Persistence

The CVAR system handles loading settings from multiple sources during the application boot sequence.

### Initialization Sequence
Title: CVAR Initialization Pipeline
```mermaid
graph LR
    Start["main()"]
    Init["cvar::Init(argc, argv)"]
    LoadConfig["cvar::LoadConfig(path)"]
    ApplyEnv["cvar::ApplyEnvironment()"]
    Finalize["cvar::FinalizeInit()"]
    
    Start --> Init
    Init -- "CLI Override" --> LoadConfig
    LoadConfig -- "TOML Override" --> ApplyEnv
    ApplyEnv -- "Env Var Override" --> Finalize
```
**Sources**: [include/rex/cvar.h:122-125](), [src/core/cvar.cpp:32-38]()

### Configuration Loading (TOML)
`LoadConfig` [include/rex/cvar.h:123]() triggers the parsing of a TOML file. The `ApplyTomlTable` function [src/core/cvar.cpp:97-138]() recursively traverses the TOML structure, mapping nested tables to prefixed CVAR names (e.g., `[gpu] vsync = true` becomes `gpu_vsync`). It supports booleans, integers, floats, and strings [src/core/cvar.cpp:105-112]().

### Console & UI Integration
The system integrates with ImGui-based overlays:
- **`SettingsDialog`**: Allows browsing CVARs by category, viewing lifecycle status (e.g., `[live]`, `[restart]`), and saving to config [src/ui/overlay/settings_overlay.cpp:27-219]().
- **`ConsoleDialog`**: Provides a command-line interface for executing commands defined via `REXCVAR_DEFINE_COMMAND` and `REXCVAR_DEFINE_COMMAND_ARGS` [src/ui/overlay/console_overlay.cpp:156-196](). It features autocomplete [src/ui/overlay/console_overlay.cpp:60-81]() and command history [src/ui/overlay/console_overlay.cpp:128-147]().

**Sources**: [src/core/cvar.cpp:97-138](), [src/ui/overlay/settings_overlay.cpp:32-54](), [src/ui/overlay/console_overlay.cpp:42-196](), [src/ui/overlay/console_commands.cpp:47-49]()

---

# Page: ImGui Overlays

# ImGui Overlays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/rex/ui/d3d12/d3d12_presenter.h](include/rex/ui/d3d12/d3d12_presenter.h)
- [include/rex/ui/imgui_dialog.h](include/rex/ui/imgui_dialog.h)
- [include/rex/ui/imgui_drawer.h](include/rex/ui/imgui_drawer.h)
- [include/rex/ui/keybinds.h](include/rex/ui/keybinds.h)
- [include/rex/ui/overlay/achievement_icon_cache.h](include/rex/ui/overlay/achievement_icon_cache.h)
- [include/rex/ui/overlay/achievement_notification.h](include/rex/ui/overlay/achievement_notification.h)
- [include/rex/ui/overlay/achievement_toast.h](include/rex/ui/overlay/achievement_toast.h)
- [include/rex/ui/overlay/achievements_overlay.h](include/rex/ui/overlay/achievements_overlay.h)
- [include/rex/ui/overlay/console_overlay.h](include/rex/ui/overlay/console_overlay.h)
- [include/rex/ui/overlay/debug_overlay.h](include/rex/ui/overlay/debug_overlay.h)
- [include/rex/ui/overlay/settings_overlay.h](include/rex/ui/overlay/settings_overlay.h)
- [include/rex/ui/presenter.h](include/rex/ui/presenter.h)
- [include/rex/ui/style.h](include/rex/ui/style.h)
- [include/rex/ui/vulkan/presenter.h](include/rex/ui/vulkan/presenter.h)
- [include/rex/ui/windowed_app.h](include/rex/ui/windowed_app.h)
- [src/ui/d3d12/d3d12_presenter.cpp](src/ui/d3d12/d3d12_presenter.cpp)
- [src/ui/imgui_drawer.cpp](src/ui/imgui_drawer.cpp)
- [src/ui/immediate_drawer.cpp](src/ui/immediate_drawer.cpp)
- [src/ui/keybinds.cpp](src/ui/keybinds.cpp)
- [src/ui/overlay/achievement_icon_cache.cpp](src/ui/overlay/achievement_icon_cache.cpp)
- [src/ui/overlay/achievement_toast.cpp](src/ui/overlay/achievement_toast.cpp)
- [src/ui/overlay/achievements_overlay.cpp](src/ui/overlay/achievements_overlay.cpp)
- [src/ui/overlay/console_commands.cpp](src/ui/overlay/console_commands.cpp)
- [src/ui/overlay/console_overlay.cpp](src/ui/overlay/console_overlay.cpp)
- [src/ui/overlay/debug_overlay.cpp](src/ui/overlay/debug_overlay.cpp)
- [src/ui/presenter.cpp](src/ui/presenter.cpp)

</details>



The ImGui overlay system provides runtime debug and configuration interfaces rendered over the game window. Three built-in overlays—debug, console, and settings—are automatically created by `ReXApp` and bound to hotkeys. The system also supports specialized overlays for system events like achievement notifications.

---

## Built-in Overlays

`ReXApp` creates several overlays during initialization, each inheriting from `ImGuiDialog` and bound to a default hotkey or event:

| Overlay | Class | Default Key | Purpose |
|---------|-------|-------------|---------|
| Debug | `DebugOverlayDialog` | F3 | Frame timing and FPS stats [include/rex/ui/overlay/debug_overlay.h:26-30](). |
| Console | `ConsoleDialog` | Backtick | Log history, filtering, and CVAR command execution [include/rex/ui/overlay/console_overlay.h:25-27](). |
| Settings | `SettingsDialog` | F4 | CVAR editing, keybind rebinding, and config persistence [include/rex/ui/overlay/settings_overlay.h:19-22](). |
| Achievements| `AchievementsOverlayDialog` | N/A | List of unlocked/locked achievements [src/ui/overlay/achievements_overlay.cpp:20-26](). |
| Achievement Toast| `AchievementToastDialog` | N/A | Auto-dismissing unlock notification [include/rex/ui/overlay/achievement_toast.h:29-32](). |

All standard overlays are instantiated during the `SetupPresentation` phase of `ReXApp`. Subclasses can register additional custom interfaces via the `OnCreateDialogs` hook.

**Sources:** [include/rex/ui/overlay/debug_overlay.h:26-30](), [include/rex/ui/overlay/console_overlay.h:25-27](), [include/rex/ui/overlay/settings_overlay.h:19-22](), [src/ui/overlay/achievements_overlay.cpp:20-26](), [include/rex/ui/overlay/achievement_toast.h:29-32]()

---

## Architecture Overview

### Dialog Hierarchy and Data Flow

```mermaid
graph TB
    ["ReXApp"] -- "owns" --> ["ImGuiDrawer"]
    ["ImGuiDrawer"] -- "manages" --> ["ImGuiDialog"]
    
    ["ImGuiDialog"] -- "inherits" --> ["DebugOverlayDialog"]
    ["ImGuiDialog"] -- "inherits" --> ["ConsoleDialog"]
    ["ImGuiDialog"] -- "inherits" --> ["SettingsDialog"]
    ["ImGuiDialog"] -- "inherits" --> ["AchievementToastDialog"]
    
    ["ConsoleDialog"] -- "reads" --> ["LogCaptureSink"]
    ["AchievementToastDialog"] -- "uses" --> ["AchievementIconCache"]
    ["AchievementIconCache"] -- "uses" --> ["ImmediateDrawer"]

    subgraph "Code Entities"
        ["ImGuiDrawer"]
        ["ImGuiDialog"]
        ["LogCaptureSink"]
        ["ImmediateDrawer"]
        ["AchievementIconCache"]
    end
```

**Dialog Lifecycle:**
- **Registration**: Dialogs are added to the `ImGuiDrawer` via `AddDialog()` [include/rex/ui/imgui_drawer.h:48-48]().
- **Input Handling**: `ImGuiDrawer` implements `WindowInputListener` to forward mouse and keyboard events from SDL to the ImGui context [include/rex/ui/imgui_drawer.h:34-34]().
- **Rendering**: The `Draw(UIDrawContext&)` method is called per-frame, which invokes `RenderDrawLists` for active dialogs [include/rex/ui/imgui_drawer.h:64-82]().

**Sources:** [include/rex/ui/imgui_drawer.h:34-82](), [src/ui/imgui_drawer.cpp:20-21]()

---

## Log Integration & Console

The `ConsoleDialog` provides a command-line interface for interacting with the runtime and viewing logs.

### Log Capture Mechanism
1. **LogCaptureSink**: `ConsoleDialog` receives a `std::shared_ptr<rex::LogCaptureSink>` during construction [src/ui/overlay/console_overlay.cpp:26-27]().
2. **Console Interleaving**: `ConsoleDialog` maintains `local_entries_` for command feedback, which are tagged with the sink generation ID (`sink_->generation()`) to interleave chronologically with captured logs [src/ui/overlay/console_overlay.cpp:149-154]().
3. **Filtering**: The dialog supports filtering by log level (`min_level_`) and per-category toggles (`category_filter_`) [include/rex/ui/overlay/console_overlay.h:59-62]().

### Command Execution & Autocomplete
The console supports autocomplete and history navigation via `InputTextCallback` [src/ui/overlay/console_overlay.cpp:42-58]().
- **Autocomplete**: `UpdateCompletionCandidates` filters matches from `rex::cvar::ListFlags()` [src/ui/overlay/console_overlay.cpp:60-81]().
- **History**: Arrows navigate a `std::deque<std::string> history_` buffer limited to 32 entries [include/rex/ui/overlay/console_overlay.h:65-68]().
- **Execution**: `ExecuteCommand()` parses input into name and arguments, then checks against CVARs or built-in commands like `help` [src/ui/overlay/console_overlay.cpp:156-196]().

**Sources:** [src/ui/overlay/console_overlay.cpp:26-196](), [include/rex/ui/overlay/console_overlay.h:50-74]()

---

## Presenter Abstraction

The `ImGuiDrawer` is decoupled from specific graphics APIs via the `Presenter` and `ImmediateDrawer` abstractions.

```mermaid
graph LR
    ["ImGuiDrawer"] -- "SetPresenter" --> ["Presenter"]
    ["ImGuiDrawer"] -- "SetImmediateDrawer" --> ["ImmediateDrawer"]
    
    ["Presenter"] -- "Subclass" --> ["D3D12Presenter"]
    ["Presenter"] -- "Subclass" --> ["VulkanPresenter"]
    
    ["ImmediateDrawer"] -- "Subclass" --> ["D3D12ImmediateDrawer"]
    ["ImmediateDrawer"] -- "Subclass" --> ["VulkanImmediateDrawer"]

    subgraph "Graphics Backends"
        ["D3D12Presenter"]
        ["VulkanPresenter"]
        ["D3D12ImmediateDrawer"]
        ["VulkanImmediateDrawer"]
    end
```

### Rendering Contexts
- **UIDrawContext**: The base context carrying render target dimensions [include/rex/ui/presenter.h:56-89]().
- **AppUIDrawContext**: A specialized context for "detached" mode where the application provides its own rendering loop without a `Presenter` [include/rex/ui/presenter.h:97-101]().
- **Backend Composition**: The `Presenter` is responsible for composing the guest output image and the UI overlays onto the host surface [include/rex/ui/presenter.h:111-158]().

**Sources:** [include/rex/ui/presenter.h:56-158](), [include/rex/ui/imgui_drawer.h:55-62]()

---

## Achievement Notifications

The SDK provides a thread-safe `AchievementToastDialog` that auto-dismisses after `kDisplaySeconds` (4.5s) [include/rex/ui/overlay/achievement_toast.h:42-42]().

### Notification Pipeline
1. **Pushing Events**: `Push()` is thread-safe, allowing guest threads to queue `AchievementEvent` data [src/ui/overlay/achievement_toast.cpp:27-30]().
2. **Fade Animation**: `OnDraw` calculates an alpha envelope for smooth entry/exit [src/ui/overlay/achievement_toast.cpp:56-61]().
3. **Icon Rendering**: Uses `AchievementIconCache` to retrieve textures via the `ImmediateDrawer` [src/ui/overlay/achievement_toast.cpp:80-82]().
4. **Overlay View**: The `AchievementsOverlayDialog` provides a full-screen list of all achievements, their unlock status, and gamerscore badges [src/ui/overlay/achievements_overlay.cpp:46-76]().

**Sources:** [src/ui/overlay/achievement_toast.cpp:20-98](), [include/rex/ui/overlay/achievement_toast.h:29-53](), [src/ui/overlay/achievements_overlay.cpp:35-144]()

---

## Summary of Key Classes

| Class | File | Role |
|-------|------|------|
| `ImGuiDrawer` | [include/rex/ui/imgui_drawer.h:34-34]() | Primary coordinator for ImGui context, input handling, and dialog rendering. |
| `ImGuiDialog` | [include/rex/ui/imgui_dialog.h:14-14]() | Base class for all UI windows/dialogs. |
| `Presenter` | [include/rex/ui/presenter.h:53-53]() | Backend-agnostic interface for surface presentation and UI composition. |
| `DebugOverlayDialog` | [include/rex/ui/overlay/debug_overlay.h:26-26]() | Renders performance counters and frame time graphs [src/ui/overlay/debug_overlay.cpp:42-86](). |
| `ConsoleDialog` | [include/rex/ui/overlay/console_overlay.h:25-25]() | Interactive log viewer and CVAR command processor. |

**Sources:** [include/rex/ui/imgui_drawer.h:34-34](), [include/rex/ui/presenter.h:53-53](), [src/ui/overlay/debug_overlay.cpp:42-86]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [README.md](README.md)
- [cmake/rexglueConfig.cmake.in](cmake/rexglueConfig.cmake.in)
- [cmake/rexglue_helpers.cmake](cmake/rexglue_helpers.cmake)
- [cmake/rexglue_install.cmake](cmake/rexglue_install.cmake)
- [cmake/rexglue_vulkan_stack.cmake](cmake/rexglue_vulkan_stack.cmake)
- [src/core/CMakeLists.txt](src/core/CMakeLists.txt)
- [thirdparty/CMakeLists.txt](thirdparty/CMakeLists.txt)

</details>



This page documents the ReXGlue SDK build system, including CMake configuration, compiler requirements, build options, and platform-specific settings. For information about installing the SDK and integrating it into consumer projects, see [CMake Package Export & Installation](#8.2). For details about third-party dependencies, see [Third-Party Dependencies](#8.3).

---

## Build Requirements

The ReXGlue SDK enforces strict build requirements to ensure consistent behavior and leverage modern C++ features:

| Requirement | Value | Rationale |
|------------|-------|-----------|
| **Compiler** | Clang 18+ / AppleClang 16+ | Required for C++23 support and consistent codegen behavior |
| **C++ Standard** | C++23 | Uses `std::expected`, deducing `this`, and enhanced template features |
| **Architecture** | 64-bit only | Supports x86_64 and ARM64; guest code execution assumes 64-bit host |
| **Platforms** | Windows, Linux, macOS | Graphics backends tied to platform (D3D12/Vulkan) |
| **CMake** | 3.25+ | Modern target export and package config generation |

The compiler restriction is enforced at configure time [CMakeLists.txt:82-95]():

```cmake
if(NOT CMAKE_CXX_COMPILER_ID MATCHES "^(Apple)?Clang$")
    message(FATAL_ERROR "ReXGlue requires the Clang compiler (LLVM Clang or AppleClang). Please set CMAKE_CXX_COMPILER to clang++")
endif()

if(CMAKE_CXX_COMPILER_ID STREQUAL "Clang")
    if(CMAKE_CXX_COMPILER_VERSION VERSION_LESS "18.0")
        message(FATAL_ERROR "ReXGlue requires Clang 18 or newer (found ${CMAKE_CXX_COMPILER_VERSION})")
    endif()
elseif(CMAKE_CXX_COMPILER_ID STREQUAL "AppleClang")
    if(CMAKE_CXX_COMPILER_VERSION VERSION_LESS "16.0")
        message(FATAL_ERROR "ReXGlue requires AppleClang 16 or newer / Xcode 16+ for C++23 support (found ${CMAKE_CXX_COMPILER_VERSION})")
    endif()
endif()
```

**Sources:** [CMakeLists.txt:82-95](), [CMakeLists.txt:98-105]()

---

## CMake Project Structure

The root `CMakeLists.txt` orchestrates the entire build through a hierarchical structure:

```mermaid
graph TB
    Root["CMakeLists.txt<br/>(project root)"]
    Thirdparty["thirdparty/CMakeLists.txt"]
    Core["src/core/CMakeLists.txt"]
    
    Install["cmake/rexglue_install.cmake"]
    Helpers["cmake/rexglue_helpers.cmake"]
    VulkanStack["cmake/rexglue_vulkan_stack.cmake"]
    
    Root --> Thirdparty
    Root --> Core
    Root --> Install
    Root --> Helpers
    Thirdparty --> VulkanStack
    
    Thirdparty -.->|"provides"| Core
    Core -.->|"defines"| rexcore["rex::core"]
```

**Configuration Order:**
1. **Build options** - Feature flags and backend selection [CMakeLists.txt:21-53]()
2. **Platform detection** - Set `REX_PLATFORM` (e.g., `win-amd64`, `linux-arm64`, `mac-arm64`) [CMakeLists.txt:143-178]()
3. **Compiler settings** - C++23 standard and global optimization flags [CMakeLists.txt:102-140]()
4. **Third-party libraries** - All vendored dependencies and submodule verification [thirdparty/CMakeLists.txt:33-74]()
5. **SDK libraries** - Core utilities (`rexcore`) and subsystem components [src/core/CMakeLists.txt:4-24]()
6. **Install/export rules** - SDK packaging and CMake package registry integration [cmake/rexglue_install.cmake:182-206]()

**Sources:** [CMakeLists.txt:1-179](), [thirdparty/CMakeLists.txt:1-182](), [src/core/CMakeLists.txt:1-137]()

---

## Build Options

The build system exposes several CMake cache variables to control optional features:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `REXGLUE_BUILD_TESTS` | BOOL | OFF | Build PPC instruction and unit tests |
| `REXGLUE_ENABLE_SANITIZERS` | BOOL | OFF | Enable UndefinedBehaviorSanitizer |
| `REXGLUE_ENABLE_FIDELITYFX` | BOOL | OFF | Enable AMD FidelityFX integration (experimental) |
| `REXGLUE_ENABLE_TRACY` | BOOL | ON | Enable Tracy profiler integration |
| `REXGLUE_ENABLE_PERF_COUNTERS`| BOOL | ON | Enable lightweight perf counter registry |
| `REXGLUE_USE_D3D12` | BOOL | ON (Win), OFF (Other) | Enable D3D12 graphics backend |
| `REXGLUE_USE_VULKAN` | BOOL | ON (Linux/macOS) | Enable Vulkan graphics backend |

**Profiling Defines:** If `REXGLUE_ENABLE_TRACY` or `REXGLUE_ENABLE_PERF_COUNTERS` are enabled, the corresponding `REXGLUE_ENABLE_PROFILING` and `REXGLUE_ENABLE_PERF_COUNTERS` defines are propagated to all non-Release builds [CMakeLists.txt:27-32]().

**Sources:** [CMakeLists.txt:21-53]()

---

## Platform-Specific Configuration

### Windows (D3D12/Vulkan)

**Windows-specific settings:**
- Platform macro: `REX_PLATFORM_WINDOWS=1` [CMakeLists.txt:160]()
- Graphics backend: D3D12 by default [CMakeLists.txt:38]()
- Core implementations: `atomic_win.cpp`, `memory_win.cpp`, `threading_win.cpp`, `fiber_win32.cpp` [src/core/CMakeLists.txt:36-54]()
- DLL Staging: The `rexglue_configure_target` helper handles `POST_BUILD` copying of `TARGET_RUNTIME_DLLS` to the output directory [cmake/rexglue_helpers.cmake:107-111]().

### Linux (Vulkan)

**Linux-specific settings:**
- Platform macro: `REX_PLATFORM_LINUX=1` [CMakeLists.txt:169]()
- Graphics backend: Vulkan by default [CMakeLists.txt:42]()
- Core implementations: `atomic_posix.cpp`, `memory_posix.cpp`, `threading_posix.cpp`, `fiber_posix.cpp` [src/core/CMakeLists.txt:59-76]()
- Large code model: `-mcmodel=large` for linking with large recompiled executables (35MB+) on x86_64 [CMakeLists.txt:123]().
- RPATH configuration: Self-contained binaries resolving shared libs via `$ORIGIN` [CMakeLists.txt:66-71]().

### macOS (Vulkan/MoltenVK)

**macOS-specific settings:**
- Platform macro: `REX_PLATFORM_MAC=1` [CMakeLists.txt:178]()
- Core requirements: AppleClang 16+ for C++23 [CMakeLists.txt:91-95]().
- Vulkan Support: Relies on MoltenVK. The build system includes a helper `_rexglue_stage_macos_vulkan_runtime` to stage `libvulkan.1.dylib` and `libMoltenVK.dylib` alongside the host application [cmake/rexglue_helpers.cmake:11-39]().
- RPATH configuration: Uses `@loader_path` and `@executable_path` for self-contained distribution [CMakeLists.txt:75-80](), [cmake/rexglue_helpers.cmake:96-100]().

**Sources:** [CMakeLists.txt:57-179](), [src/core/CMakeLists.txt:27-77](), [cmake/rexglue_helpers.cmake:11-128]()

---

## Compiler Flags and Standards

### Global Compile Options

**Compiler flags applied globally** [CMakeLists.txt:131-140]():

| Flag | Purpose |
|------|---------|
| `-fno-strict-aliasing` | Prevent aliasing optimizations that break type punning |
| `-ffp-model=strict` | Strict IEEE 754 floating point (matches Xbox 360 behavior) |
| `-fno-char8_t` | Disable C++20 `char8_t` type for compatibility |
| `-g -O0` | Debug symbols and no optimization (Debug configuration) |
| `-O3 -DNDEBUG` | Maximum optimization and disable assertions (Release configuration) |

**Architecture Flags:** The system applies specific SIMD and code model flags based on the target architecture, such as `-msse4.1` for x86_64 and `-march=armv8-a` for ARM64 [cmake/rexglue_helpers.cmake:51-62]().

**Sources:** [CMakeLists.txt:102-140](), [cmake/rexglue_helpers.cmake:47-63]()

---

## SDK Target Structure

The SDK builds into multiple static/object libraries with clear dependency relationships:

```mermaid
graph TB
    subgraph "SDK Libraries (rex:: namespace)"
        rexcore["rexcore<br/>(rex::core)"]
        rexruntime["rexruntime<br/>(rex::runtime)"]
        rexcodegen["rexcodegen<br/>(rex::codegen)"]
    end
    
    subgraph "Third-Party (vendored)"
        fmt["fmt::fmt"]
        spdlog["spdlog::spdlog"]
        simde["simde"]
        tomlpp["tomlplusplus"]
        o1heap["o1heap"]
    end
    
    rexruntime --> rexcore
    rexcore --> fmt
    rexcore --> spdlog
    rexcore --> simde
    rexcore --> tomlpp
    rexruntime --> o1heap
```

### Library Export Names

Each SDK library is installed with an export name under the `rex::` namespace [cmake/rexglue_install.cmake:4-10]():

| Target | Export Name | Purpose |
|--------|-------------|---------|
| `rexcore` | `rex::core` | Foundation types, logging, threading [src/core/CMakeLists.txt:4-24]() |
| `rexruntime` | `rex::runtime` | Core emulation, Kernel, and VFS management [cmake/rexglue_install.cmake:9]() |
| `rexcodegen` | `rex::codegen` | Static recompilation pipeline [cmake/rexglue_install.cmake:10]() |

**Sources:** [cmake/rexglue_install.cmake:4-10](), [src/core/CMakeLists.txt:4-25]()

---

## CMake Presets

The SDK provides `CMakePresets.json` to standardize build configurations across different developer environments.

| Preset Name | Platform | Architecture | Generator |
|-------------|----------|--------------|-----------|
| `win-amd64` | Windows | x86_64 | Ninja Multi-Config |
| `win-arm64` | Windows | ARM64 | Ninja Multi-Config |
| `linux-amd64`| Linux | x86_64 | Ninja Multi-Config |
| `linux-arm64`| Linux | ARM64 | Ninja Multi-Config |
| `mac-amd64`  | macOS | x86_64 | Ninja Multi-Config |
| `mac-arm64`  | macOS | ARM64 | Ninja Multi-Config |

These presets define standard binary and install directories, such as `${sourceDir}/out/build/${presetName}` [CMakePresets.json:13]().

**Sources:** [CMakePresets.json:8-142]()

---

# Page: CMake Build Configuration

# CMake Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_build-platform.yaml](.github/workflows/_build-platform.yaml)
- [.github/workflows/build-linux-aarch64.yaml](.github/workflows/build-linux-aarch64.yaml)
- [.github/workflows/build-linux-amd64.yaml](.github/workflows/build-linux-amd64.yaml)
- [.github/workflows/build-mac-amd64.yaml](.github/workflows/build-mac-amd64.yaml)
- [.github/workflows/build-mac-arm64.yaml](.github/workflows/build-mac-arm64.yaml)
- [.github/workflows/build-win-amd64.yaml](.github/workflows/build-win-amd64.yaml)
- [.github/workflows/nightly.yaml](.github/workflows/nightly.yaml)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/rex_version.cmake](cmake/rex_version.cmake)
- [cmake/rexglueConfig.cmake.in](cmake/rexglueConfig.cmake.in)
- [cmake/rexglue_helpers.cmake](cmake/rexglue_helpers.cmake)
- [cmake/rexglue_install.cmake](cmake/rexglue_install.cmake)
- [cmake/rexglue_vulkan_stack.cmake](cmake/rexglue_vulkan_stack.cmake)
- [docs/RELEASING.md](docs/RELEASING.md)
- [include/rex/chrono/chrono.h](include/rex/chrono/chrono.h)
- [include/rex/ui/surface.h](include/rex/ui/surface.h)
- [include/rex/ui/surface_gnulinux.h](include/rex/ui/surface_gnulinux.h)
- [include/rex/ui/vulkan/api.h](include/rex/ui/vulkan/api.h)
- [include/rex/ui/vulkan/functions/instance_khr_wayland_surface.inc](include/rex/ui/vulkan/functions/instance_khr_wayland_surface.inc)
- [include/rex/ui/vulkan/instance.h](include/rex/ui/vulkan/instance.h)
- [include/rex/version.h.in](include/rex/version.h.in)
- [src/core/CMakeLists.txt](src/core/CMakeLists.txt)
- [src/ui/CMakeLists.txt](src/ui/CMakeLists.txt)
- [src/ui/surface_gnulinux.cpp](src/ui/surface_gnulinux.cpp)
- [src/ui/vulkan/vulkan_instance.cpp](src/ui/vulkan/vulkan_instance.cpp)
- [src/ui/vulkan/vulkan_presenter.cpp](src/ui/vulkan/vulkan_presenter.cpp)
- [thirdparty/CMakeLists.txt](thirdparty/CMakeLists.txt)

</details>



## Purpose and Scope

This page documents the root CMake build configuration defined in [CMakeLists.txt:1-179](). The build system orchestrates the compilation of all SDK modules (e.g., `rexcore`, `rexui`, `rexcodegen`) and the `rexglue` CLI tool. It enforces modern compiler requirements (Clang 18+, AppleClang 16+), C++23 standard compliance, and configures platform-specific settings for Windows, Linux, and macOS.

For information about SDK packaging and the `find_package(rexglue)` integration, see page 8.2. For details on third-party dependency management, see page 8.3.

**Related Systems:**
- **rexglue CLI tool**: The primary build artifact used for project initialization and code generation (page 3).
- **Runtime System**: A collection of libraries (graphics, audio, input, kernel) built as a unified runtime environment (page 4).
- **SDK Consumers**: External projects that utilize `rexglue_helpers.cmake` to configure recompiled guest modules.

---

## Project Definition and Versioning

The ReXGlue SDK is configured as a CMake 3.25+ project [CMakeLists.txt:2-14](). Versioning is managed through a base version in the project definition, with further derivation handled by `cmake/rex_version.cmake` [CMakeLists.txt:10-16]().

| Property | Value | Source |
|----------|-------|--------|
| **Project Name** | `ReXGlue` | [CMakeLists.txt:10]() |
| **Base Version** | `0.10.0` | [CMakeLists.txt:11]() |
| **Minimum CMake** | 3.25 | [CMakeLists.txt:2]() |

The version and build metadata are injected into a generated header `rex/version.h` using a template [include/rex/version.h.in:1-24](). This header defines macros like `REXGLUE_VERSION_STRING` and `REXGLUE_BUILD_STAMP` for use in logs and UI overlays [include/rex/version.h.in:8-24]().

**Versioning Logic (Natural Language to Code)**
```mermaid
graph TD
    subgraph "Git State"
        G1["git tags"]
        G2["Commits since tag"]
    end
    subgraph "Code Entity: rex_version.cmake"
        V1["rex_resolve_version()"]
        V2["REXGLUE_FULL_VERSION"]
        V3["REXGLUE_NUMERIC_VERSION"]
    end
    subgraph "Code Entity: version.h.in"
        H1["REXGLUE_VERSION_STRING"]
        H2["REXGLUE_BUILD_STAMP"]
        H3["REXGLUE_VERSION_NUMERIC"]
    end
    G1 --> V1
    G2 --> V1
    V1 --> V2
    V1 --> V3
    V2 --> H1
    V2 --> H2
    V3 --> H3
```

**Sources:** [CMakeLists.txt:2-16](), [include/rex/version.h.in:1-24]()

---

## Compiler and Language Requirements

The SDK enforces strict toolchain constraints to ensure binary compatibility and modern feature availability.

### Clang Enforcement
The SDK **requires the Clang compiler**. Other compilers (GCC, MSVC) are explicitly blocked during the configuration phase [CMakeLists.txt:82-85](). 

- **LLVM Clang**: Minimum version 18.0 [CMakeLists.txt:87-90]().
- **AppleClang**: Minimum version 16.0 (Xcode 16+) for C++23 support [CMakeLists.txt:91-95]().

**Compiler Validation Logic**
```mermaid
graph TD
    "Start[cmake ..]" --> "CheckID{CMAKE_CXX_COMPILER_ID}"
    "CheckID" -- "Clang" --> "CheckVer{Version >= 18.0?}"
    "CheckID" -- "AppleClang" --> "CheckVerApple{Version >= 16.0?}"
    "CheckID" -- "Other" --> "Err1[FATAL_ERROR: Requires Clang]"
    "CheckVer" -- "No" --> "Err2[FATAL_ERROR: Clang 18+ Required]"
    "CheckVerApple" -- "No" --> "Err3[FATAL_ERROR: AppleClang 16+ Required]"
    "CheckVer" -- "Yes" --> "Standard[Set C++23 Standard]"
    "CheckVerApple" -- "Yes" --> "Standard"
    "Standard" --> "Finish[Generate Build Files]"
```

### C++23 Standard
The project requires C++23 [CMakeLists.txt:102-104](). To prevent character encoding issues in cross-platform paths, `-fno-char8_t` is applied globally [CMakeLists.txt:139](). On macOS, the build system enables `-fexperimental-library` specifically for `timer_queue.cpp` to access `std::jthread` and `std::stop_token` [src/core/CMakeLists.txt:27-33]().

**Sources:** [CMakeLists.txt:82-105, 139](), [src/core/CMakeLists.txt:27-33]()

---

## Architecture and Platform Detection

The SDK supports **64-bit architectures** (x86_64 and ARM64). This is verified by checking `CMAKE_SIZEOF_VOID_P` [CMakeLists.txt:98-100]().

### Platform Mapping
The build system defines `REX_PLATFORM` and platform-specific preprocessor macros [CMakeLists.txt:152-179]().

| OS | Processor | `REX_PLATFORM` | Define |
|----|-----------|----------------|--------|
| Windows | AMD64/x86_64 | `win-amd64` | `REX_PLATFORM_WINDOWS=1` |
| Windows | ARM64 | `win-arm64` | `REX_PLATFORM_WINDOWS=1` |
| Linux | AMD64/x86_64 | `linux-amd64` | `REX_PLATFORM_LINUX=1` |
| macOS | ARM64 | `mac-arm64` | `REX_PLATFORM_MAC=1` |

### Code Models and Optimization
- **Linux x86_64**: Applies `-mcmodel=large` to support linking with recompiled binaries that exceed 35MB [CMakeLists.txt:119-123]().
- **macOS**: Uses `-mcmodel=small` as binaries are mapped in low address space [CMakeLists.txt:125]().
- **Floating Point**: Enforces `-ffp-model=strict` for consistent emulation of PowerPC behavior [CMakeLists.txt:134]().
- **Optimizations**: Uses `-O3` for Release and `-O0 -g` for Debug [CMakeLists.txt:135-137]().

**Sources:** [CMakeLists.txt:98-100, 117-179]()

---

## Build Options and Backend Selection

ReXGlue provides configuration toggles to enable subsystems and debugging features.

### Core Options
| Option | Default | Description |
|--------|---------|-------------|
| `REXGLUE_BUILD_TESTS` | `OFF` | Builds PPC instruction and unit tests [CMakeLists.txt:21](). |
| `REXGLUE_ENABLE_TRACY` | `ON` | Enables Tracy profiler integration [CMakeLists.txt:24](). |
| `REXGLUE_ENABLE_PERF_COUNTERS` | `ON` | Enables lightweight perf counter registry [CMakeLists.txt:25](). |
| `REXGLUE_ENABLE_FIDELITYFX` | `OFF` | Experimental AMD FidelityFX integration [CMakeLists.txt:23](). |

### Graphics Backend Selection
Graphics backends are selected based on the target platform. At least one must be enabled [CMakeLists.txt:45-47]().

- **Windows**: `REXGLUE_USE_D3D12` is `ON` by default; `REXGLUE_USE_VULKAN` is `OFF` [CMakeLists.txt:37-39]().
- **Linux**: `REXGLUE_USE_VULKAN` is `ON` by default; `REXGLUE_USE_D3D12` is `OFF` [CMakeLists.txt:41-42]().

**Sources:** [CMakeLists.txt:21-53]()

---

## CI/CD and Workflow Integration

The project utilizes GitHub Actions for automated building and releases.

### Build Workflows
The SDK uses a reusable workflow `_build-platform.yaml` to standardize builds across platforms [.github/workflows/_build-platform.yaml:1-26]().

- **Toolchain Setup**: Installs Clang 20 on Linux and LLVM via Chocolatey on Windows [.github/workflows/_build-platform.yaml:58-83]().
- **Dependencies**: Installs Vulkan SDK, SDL3, and FFmpeg dependencies [.github/workflows/_build-platform.yaml:89-111]().
- **Caching**: Uses `sccache` to accelerate compilation times [.github/workflows/_build-platform.yaml:113-118]().

### Packaging
Install rules are defined in `cmake/rexglue_install.cmake`. Only the **Release** configuration of the `rexglue` CLI tool is installed [cmake/rexglue_install.cmake:54-59](). Targets are exported with the `rex::` namespace [cmake/rexglue_install.cmake:181-186]().

**Sources:** [.github/workflows/_build-platform.yaml:1-153](), [cmake/rexglue_install.cmake:1-206]()

---

## SDK Module Structure

The build system organizes the SDK into logical targets. `rexcore` provides foundation types, while `rexui` handles the windowing and ImGui overlays.

**Target Dependency and Data Flow**
```mermaid
graph TD
    subgraph "Core Layer"
        "rexcore[Target: rexcore]"
    end
    subgraph "Dependency Space"
        "fmt[fmt::fmt]"
        "spdlog[spdlog::spdlog]"
        "toml[tomlplusplus]"
        "simde[simde]"
    end
    subgraph "UI Layer"
        "rexui[Target: rexui]"
        "SDL3[SDL3::SDL3]"
        "ImGui[imgui::imgui]"
    end
    "fmt" --> "rexcore"
    "spdlog" --> "rexcore"
    "toml" --> "rexcore"
    "simde" --> "rexcore"
    "rexcore" --> "rexui"
    "SDL3" --> "rexui"
    "ImGui" --> "rexui"
    "rexui" --> "rexruntime[Target: rexruntime]"
```

| Target | Type | Key Sources |
|--------|------|-------------|
| `rexcore` | `OBJECT` | `logging.cpp`, `memory.cpp`, `threading.cpp` [src/core/CMakeLists.txt:4-24]() |
| `rexui` | `OBJECT` | `window.cpp`, `imgui_drawer.cpp`, `keybinds.cpp` [src/ui/CMakeLists.txt:4-21]() |
| `rex::core` | `ALIAS` | Alias for `rexcore` [src/core/CMakeLists.txt:25]() |

**Sources:** [src/core/CMakeLists.txt:1-137](), [src/ui/CMakeLists.txt:1-176](), [cmake/rexglue_install.cmake:4-10]()

---

# Page: CMake Package Export & Installation

# CMake Package Export & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/embed_templates.cmake](cmake/embed_templates.cmake)
- [cmake/rexglueConfig.cmake.in](cmake/rexglueConfig.cmake.in)
- [cmake/rexglue_helpers.cmake](cmake/rexglue_helpers.cmake)
- [cmake/rexglue_install.cmake](cmake/rexglue_install.cmake)
- [cmake/rexglue_link_audit.cmake](cmake/rexglue_link_audit.cmake)
- [cmake/rexglue_vulkan_stack.cmake](cmake/rexglue_vulkan_stack.cmake)
- [include/rex/codegen/codegen.h](include/rex/codegen/codegen.h)
- [include/rex/codegen/project_recompiler.h](include/rex/codegen/project_recompiler.h)
- [include/rex/codegen/template_registry.h](include/rex/codegen/template_registry.h)
- [resources/templates/codegen/_indirect_call.inja](resources/templates/codegen/_indirect_call.inja)
- [resources/templates/codegen/module_registry_cpp.inja](resources/templates/codegen/module_registry_cpp.inja)
- [src/codegen/template_registry.cpp](src/codegen/template_registry.cpp)
- [src/codegen/template_registry_internal.h](src/codegen/template_registry_internal.h)
- [src/core/CMakeLists.txt](src/core/CMakeLists.txt)
- [thirdparty/CMakeLists.txt](thirdparty/CMakeLists.txt)

</details>



This page documents the CMake package export and installation system that allows the ReXGlue SDK to be installed as a standard CMake package. Consumer projects can discover and link against the SDK using `find_package(rexglue)` without manual path configuration.

For information about the CMake build configuration and compiler requirements, see [8.1 CMake Build Configuration](). For details on third-party dependencies included in the installation, see [8.3 Third-Party Dependencies]().

---

## Overview

The ReXGlue SDK installation process exports all SDK libraries, the `rexglue` CLI tool, required third-party dependencies, and platform-specific source files as a standard CMake package. After installation, consumer projects can use `find_package(rexglue)` to automatically discover the SDK and access all targets under the `rex::` namespace.

The installation system provides:

- **CMake Target Export**: All SDK libraries exported as `rex::core`, `rex::runtime`, `rex::codegen`, etc. [cmake/rexglue_install.cmake:4-10]()
- **Package Configuration Files**: Standard CMake config files with version compatibility checking. [cmake/rexglue_install.cmake:157-174]()
- **CMake User Package Registry**: Automatic registration for zero-configuration discovery. [cmake/rexglue_install.cmake:188-206]()
- **Platform Entry Points**: Shared source files (`windowed_app_main_sdl.cpp`, `rex_app.cpp`) for consumer projects. [cmake/rexglue_install.cmake:125-129]()
- **Helper Functions**: `rexglue_configure_target()` and `rexglue_configure_module_target()` for automatic platform-specific setup. [cmake/rexglue_helpers.cmake:66-151]()
- **Embedded Templates**: A mechanism to embed Inja templates into the `rexglue` binary for portable project generation. [cmake/embed_templates.cmake:1-58]()

**Sources:** [CMakeLists.txt:58-61](), [cmake/rexglue_install.cmake:1-206](), [cmake/rexglue_helpers.cmake:1-151]()

---

## Installation Directory Structure

When the SDK is installed via `cmake --install`, the following directory structure is created under the installation prefix:

Title: SDK Installation Layout
```mermaid
graph TB
    subgraph "Installation Root ($CMAKE_INSTALL_PREFIX)"
        BinDir["bin/"]
        IncludeDir["include/"]
        LibDir["lib/"]
        ShareDir["share/rexglue/"]
    end
    
    subgraph "bin/ - Executables"
        RexGlue["rexglue (CLI tool)"]
        FFXVk["amd_fidelityfx_vk.dll (Windows+Vulkan)"]
        FFXD12["amd_fidelityfx_dx12.dll (Windows+D3D12)"]
    end
    
    subgraph "include/ - Public Headers"
        RexHeaders["rex/ (SDK headers)"]
        RexVersion["rex/version.h (generated)"]
        ThirdPartyHeaders["thirdparty headers:<br/>disruptorplus/, renderdoc/, toml++,<br/>simde/, xxhash.h, o1heap.h, imgui.h,<br/>dxc/ (D3D12), spirv-tools/ (Vulkan)"]
    end
    
    subgraph "lib/ - Static/Shared Libraries"
        SDKLibs["rexruntime.so/dll, rexcodegen.lib,<br/>rexcore.lib, rexui.lib"]
        ThirdPartyLibs["Vendored libraries:<br/>disasm.lib, xxhash.lib, imgui.lib,<br/>aes128.lib, mspack.lib, o1heap.lib,<br/>libavcodec.lib, libavutil.lib"]
        CMakeDir["cmake/rexglue/"]
    end
    
    subgraph "lib/cmake/rexglue/ - Package Config"
        ConfigFile["rexglueConfig.cmake"]
        VersionFile["rexglueConfigVersion.cmake"]
        TargetsFile["rexglueTargets.cmake"]
        HelpersFile["rexglue_helpers.cmake"]
    end
    
    subgraph "share/rexglue/ - Platform Sources"
        SDLMain["windowed_app_main_sdl.cpp"]
        RexApp["rex_app.cpp"]
    end
    
    BinDir --> RexGlue
    BinDir --> FFXVk
    BinDir --> FFXD12
    
    IncludeDir --> RexHeaders
    IncludeDir --> RexVersion
    IncludeDir --> ThirdPartyHeaders
    
    LibDir --> SDKLibs
    LibDir --> ThirdPartyLibs
    LibDir --> CMakeDir
    
    CMakeDir --> ConfigFile
    CMakeDir --> VersionFile
    CMakeDir --> TargetsFile
    CMakeDir --> HelpersFile
    
    ShareDir --> SDLMain
    ShareDir --> RexApp
```

**Directory Mapping**:

| Component | Default Location | GNUInstallDirs Variable | Description |
|-----------|-----------------|------------------------|-------------|
| Executables | `bin/` | `CMAKE_INSTALL_BINDIR` | CLI tool and Windows DLLs [cmake/rexglue_install.cmake:51,57]() |
| Headers | `include/` | `CMAKE_INSTALL_INCLUDEDIR` | Public SDK and vendored headers [cmake/rexglue_install.cmake:72,83-112]() |
| Libraries | `lib/` | `CMAKE_INSTALL_LIBDIR` | Libraries and shared objects [cmake/rexglue_install.cmake:49-50]() |
| CMake Files | `lib/cmake/rexglue/` | `CMAKE_INSTALL_LIBDIR/cmake/rexglue` | Package config and targets [cmake/rexglue_install.cmake:173,185]() |
| Platform Sources | `share/rexglue/` | `CMAKE_INSTALL_DATADIR/rexglue` | Entry point source files [cmake/rexglue_install.cmake:128]() |

**Sources:** [cmake/rexglue_install.cmake:47-186](), [CMakeLists.txt:59-60]()

---

## Target Export System

The SDK exports all libraries and the CLI tool as CMake imported targets with the `rex::` namespace.

### Exported Targets

Title: Target Export Hierarchy
```mermaid
graph LR
    subgraph "Installation (install command)"
        InstallTargets["install(TARGETS ...)"]
        ExportName["EXPORT rexglueTargets"]
    end
    
    subgraph "Exported SDK Targets"
        CoreTarget["rex::core<br/>(rexcore)"]
        RuntimeTarget["rex::runtime<br/>(rexruntime)"]
        SystemTarget["rex::system<br/>(rexruntime alias)"]
        KernelTarget["rex::kernel<br/>(rexruntime alias)"]
        CodegenTarget["rex::codegen<br/>(rexcodegen)"]
        RexGlueTarget["rex::rexglue<br/>(rexglue CLI)"]
    end
    
    subgraph "Exported Third-Party Targets"
        HeaderOnly["Header-only:<br/>disruptorplus, renderdoc,<br/>simde, tomlplusplus"]
        StaticLibs["Static libraries:<br/>aes128, mspack, o1heap,<br/>disasm, xxhash"]
        FFmpegLibs["FFmpeg:<br/>libavcodec, libavutil"]
    end
    
    InstallTargets --> ExportName
    ExportName --> CoreTarget
    ExportName --> RuntimeTarget
    ExportName --> SystemTarget
    ExportName --> KernelTarget
    ExportName --> CodegenTarget
    ExportName --> RexGlueTarget
    ExportName --> HeaderOnly
    ExportName --> StaticLibs
    ExportName --> FFmpegLibs
```

### Export Name Mapping

Each SDK library target has an internal name and an exported alias name configured via the `EXPORT_NAME` property:

| Internal Target Name | Export Name | Consumer Project Usage |
|---------------------|-------------|------------------------|
| `rexcore` | `core` | `rex::core` [cmake/rexglue_install.cmake:4]() |
| `rexruntime` | `runtime` | `rex::runtime` [cmake/rexglue_install.cmake:9]() |
| `rexcodegen` | `codegen` | `rex::codegen` [cmake/rexglue_install.cmake:10]() |
| `rexglue` | `rexglue` | `rex::rexglue` [cmake/rexglue_install.cmake:55,182]() |

The `rexglueConfig.cmake.in` also provides aliases for backward compatibility or logical grouping, mapping `rex::system` and `rex::kernel` to `rex::runtime` [cmake/rexglueConfig.cmake.in:49-54]().

**Sources:** [cmake/rexglue_install.cmake:4-10,181-186](), [cmake/rexglueConfig.cmake.in:49-54](), [src/core/CMakeLists.txt:25]()

---

## Package Configuration Files

The SDK generates configuration files during installation to facilitate `find_package(rexglue)`.

### 1. rexglueConfig.cmake

This file defines the `REXGLUE_SHARE_DIR` variable and includes the helper functions. It uses `find_dependency` to ensure consumer projects pull in required shared dependencies like `fmt`, `spdlog`, and `SDL3` [cmake/rexglueConfig.cmake.in:5-18](). It also handles configuration mapping, ensuring that even if a consumer is in `Debug` mode, they can link against the `Release` version of the `rexglue` CLI tool [cmake/rexglueConfig.cmake.in:41-47]().

### 2. rexglueConfigVersion.cmake

Provides version compatibility checking. The SDK uses `SameMajorVersion` compatibility mode [cmake/rexglue_install.cmake:167]().

### 3. rexglueTargets.cmake

This file contains the actual imported target definitions with the `rex::` namespace prefix [cmake/rexglue_install.cmake:183]().

Title: Package Discovery Flow
```mermaid
graph TB
    ConsumerCMake["Consumer Project:<br/>find_package(rexglue REQUIRED)"]
    
    SearchPaths["CMake Search Paths:<br/>1. CMAKE_PREFIX_PATH<br/>2. User Package Registry<br/>3. System Package Registry"]
    
    UserRegistry["CMake User Package Registry<br/>(Windows: HKCU registry)<br/>(Unix: ~/.cmake/packages/)"]
    
    FindConfig["Locate rexglueConfig.cmake<br/>in $PREFIX/lib/cmake/rexglue/"]
    
    LoadConfig["Load rexglueConfig.cmake"]
    LoadVersion["Load rexglueConfigVersion.cmake<br/>(Check version compatibility)"]
    LoadTargets["Load rexglueTargets.cmake<br/>(Define rex::* targets)"]
    LoadHelpers["Load rexglue_helpers.cmake<br/>(Define helper functions)"]
    
    SetVariables["Set CMake variables:<br/>rexglue_FOUND = TRUE<br/>REXGLUE_SHARE_DIR = .../share/rexglue"]
    
    ConsumerUse["Consumer project can now:<br/>target_link_libraries(... rex::runtime)<br/>rexglue_configure_target(...)"]
    
    ConsumerCMake --> SearchPaths
    SearchPaths --> UserRegistry
    UserRegistry --> FindConfig
    FindConfig --> LoadConfig
    LoadConfig --> LoadVersion
    LoadVersion --> LoadTargets
    LoadTargets --> LoadHelpers
    LoadHelpers --> SetVariables
    SetVariables --> ConsumerUse
```

**Sources:** [cmake/rexglue_install.cmake:157-186](), [cmake/rexglueConfig.cmake.in:1-60]()

---

## Template Embedding System

To support project initialization and code generation without external file dependencies, the SDK uses a template embedding system.

### embed_templates.cmake
This script runs at build time to convert `.inja` template files into C++ header files containing `inline constexpr std::string_view` constants [cmake/embed_templates.cmake:30-37](). It generates a master index `embedded_templates.h` providing a map from canonical IDs to the template content [cmake/embed_templates.cmake:43-58]().

### TemplateRegistry
The `rex::codegen::TemplateRegistry` class manages these embedded templates.
- **Initialization**: Loads the embedded map from `embeddedTemplates()` [src/codegen/template_registry.cpp:49]().
- **Inja Environment**: Configures an `inja::Environment` with custom callbacks like `cmake_var` and `hex` [src/codegen/template_registry.cpp:52-62]().
- **Overrides**: Allows loading template overrides from a local directory, which take precedence over embedded defaults [src/codegen/template_registry.cpp:121-158]().

**Sources:** [cmake/embed_templates.cmake:1-58](), [src/codegen/template_registry.cpp:42-106](), [include/rex/codegen/template_registry.h:40-67]()

---

## CMake User Package Registry

The SDK registers its installation path in the CMake User Package Registry to enable zero-configuration discovery [cmake/rexglue_install.cmake:188-190]().

### Registry Mechanism

**Windows:** [cmake/rexglue_install.cmake:203-206]()
- Location: `HKCU\Software\Kitware\CMake\Packages\rexglue`
- Entry: A registry value named with the MD5 hash of the install prefix, containing the prefix path.

**Unix:** [cmake/rexglue_install.cmake:193]()
- Location: `~/.cmake/packages/rexglue/`
- Entry: A file named with the MD5 hash containing the prefix path.

**Sources:** [cmake/rexglue_install.cmake:188-217]()

---

## Platform-Specific Integration Helpers

The `cmake/rexglue_helpers.cmake` file provides functions to simplify consumer project setup.

### rexglue_apply_target_settings
Applies common compile and platform flags. On Linux x86_64, it enforces `-mcmodel=large` to support large recompiled executables and `-Wl,--no-relax` to prevent linker relaxation errors [cmake/rexglue_helpers.cmake:47-63]().

### rexglue_configure_target
Configures a **Host Application**.
- Adds platform entry points: `windowed_app_main_sdl.cpp` and `rex_app.cpp` [cmake/rexglue_helpers.cmake:80-82]().
- Sets up `RPATH` ($ORIGIN on Linux, @executable_path on macOS) so the host finds `librexruntime` next to itself [cmake/rexglue_helpers.cmake:87-100]().
- On Windows and macOS, it stages required runtime DLLs/dylibs (including FidelityFX) next to the executable via `POST_BUILD` commands [cmake/rexglue_helpers.cmake:104-143]().

### rexglue_configure_module_target
Configures a **Guest DLL Module** (recompiled code).
- Automatically colocates the output with the specified `HOST` target [cmake/rexglue_helpers.cmake:201-210]().
- Establishes a build dependency so the host target triggers the module build [cmake/rexglue_helpers.cmake:215-216]().

**Sources:** [cmake/rexglue_helpers.cmake:1-292]()

---

# Page: Third-Party Dependencies

# Third-Party Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/rexglueConfig.cmake.in](cmake/rexglueConfig.cmake.in)
- [cmake/rexglue_helpers.cmake](cmake/rexglue_helpers.cmake)
- [cmake/rexglue_install.cmake](cmake/rexglue_install.cmake)
- [cmake/rexglue_vulkan_stack.cmake](cmake/rexglue_vulkan_stack.cmake)
- [include/rex/ui/vulkan/device.h](include/rex/ui/vulkan/device.h)
- [include/rex/ui/vulkan/functions/device_1_0.inc](include/rex/ui/vulkan/functions/device_1_0.inc)
- [include/rex/ui/vulkan/functions/device_1_3_khr_dynamic_rendering.inc](include/rex/ui/vulkan/functions/device_1_3_khr_dynamic_rendering.inc)
- [src/core/CMakeLists.txt](src/core/CMakeLists.txt)
- [src/graphics/vulkan/pipeline_cache.cpp](src/graphics/vulkan/pipeline_cache.cpp)
- [src/ui/vulkan/vulkan_device.cpp](src/ui/vulkan/vulkan_device.cpp)
- [src/ui/vulkan/vulkan_provider.cpp](src/ui/vulkan/vulkan_provider.cpp)
- [thirdparty/CMakeLists.txt](thirdparty/CMakeLists.txt)

</details>



This document catalogs all third-party libraries used by the ReXGlue SDK, their integration methods, and their roles within the system.

For build system configuration, see page 8.1. For SDK package export and installation, see page 8.2.

## Dependency Management Strategy

All third-party dependencies are vendored in the `thirdparty/` directory. There are two categories:

| Category | Method | Examples |
|----------|--------|---------|
| **Git submodules** | Pinned commits tracked via `.gitmodules` | `spdlog`, `FFmpeg`, `sdl3`, `glslang`, `inja` |
| **Locally vendored** | Source files committed directly to the repo | `disasm`, `tiny-aes-c`, `aes_128`, `renderdoc`, `dxc` |

The build system verifies that all required submodules are initialized at CMake configure time via the `REQUIRED_SUBMODULES` list in `thirdparty/CMakeLists.txt` [thirdparty/CMakeLists.txt:33-45](). A missing submodule produces a fatal CMake error instructing the user to run `git submodule update --init --recursive` from the repository root [thirdparty/CMakeLists.txt:67-74]().

Sources: [thirdparty/CMakeLists.txt:33-74](), [.gitmodules:1-68]()

## Dependency Inclusion by CMake Option

Several CMake options gate conditional dependency groups to minimize the build footprint based on the target platform and required features:

| Option | Default (Windows) | Default (Linux) | Gated Libraries |
|--------|:-----------------:|:---------------:|-----------------|
| `REXGLUE_USE_VULKAN` | `OFF` | `ON` | `vulkan-headers`, `vulkan-memory-allocator`, `spirv-headers`, `spirv-tools`, `glslang`, `moltenvk` |
| `REXGLUE_USE_D3D12` | `ON` | `OFF` (forced) | `dxc-headers` |
| `REXGLUE_BUILD_TESTS` | `OFF` | `OFF` | `catch2` |
| `REXGLUE_ENABLE_TRACY` | `ON` | `ON` | `tracy` |
| `REXGLUE_ENABLE_FIDELITYFX`| `OFF` | `OFF` | `amd_fidelityfx_vk`, `amd_fidelityfx_dx12` |

Sources: [CMakeLists.txt:21-43](), [thirdparty/CMakeLists.txt:47-64]()

## Dependency Overview

**All third-party CMake targets by compilation category**

```mermaid
graph TD
    subgraph "Header-Only INTERFACE targets"
        disruptorplus["disruptorplus\n(lock-free queue)"]
        renderdoc["renderdoc\n(RenderDoc API)"]
        tomlplusplus["tomlplusplus\n(TOML parser)"]
        simde["simde\n(SIMD portability)"]
        utfcpp["utf8cpp\n(UTF-8 encoding)"]
    end

    subgraph "Always-Compiled STATIC targets"
        tinyaes["tiny-aes\n(AES for XEX decrypt)"]
        aes128["aes128\n(AES-128 crypt)"]
        mspack["mspack\n(LZX decompress)"]
        o1heap["o1heap\n(RTOS allocator)"]
        xxhash["xxhash\n(fast hashing)"]
        disasm["disasm\n(PPC disassembler)"]
        fmt["fmt\n(string formatting)"]
        spdlog["spdlog\n(logging)"]
        imgui["imgui\n(debug UI)"]
        sdl3["sdl3\n(audio + input)"]
        libavutil["libavutil\n(FFmpeg utilities)"]
        libavcodec["libavcodec\n(XMA codec)"]
    end

    subgraph "REXGLUE_USE_VULKAN"
        vulkanheaders["Vulkan-Headers"]
        vma["VulkanMemoryAllocator"]
        spirvheaders["spirv-headers"]
        spirvtools["SPIRV-Tools"]
        glslang["glslang/SPIRV"]
        moltenvk["MoltenVK (macOS)"]
    end

    subgraph "REXGLUE_USE_D3D12"
        dxcheaders["dxc-headers\n(INTERFACE)"]
    end

    subgraph "REXGLUE_BUILD_TESTS"
        catch2["Catch2"]
    end

    subgraph "REXGLUE_ENABLE_TRACY"
        tracy["TracyClient"]
    end
```

Sources: [thirdparty/CMakeLists.txt:81-200](), [cmake/rexglue_install.cmake:15-36]()

## Header-Only Libraries

These libraries are defined as `INTERFACE` CMake targets and require no compilation step within the SDK build.

| CMake Target | Submodule | Source Dir | Purpose | Primary SDK Consumer |
|-------------|:---------:|-----------|---------|---------------------|
| `disruptorplus` | No | `thirdparty/disruptorplus/` | Lock-free ring buffer queue | `rexcore` |
| `renderdoc` | No | `thirdparty/renderdoc/` | RenderDoc in-application API | `rexgpu-xenos` |
| `tomlplusplus` | Yes | `thirdparty/tomlplusplus/` | TOML 1.0 configuration parser | `rexcore`, `rexcodegen` |
| `simde` | Yes | `thirdparty/simde/` | SIMD intrinsics portability (SSE2, NEON, etc.) | `rexcodegen`, `rexcore` |
| `utf8cpp` | Yes | `thirdparty/utfcpp/` | UTF-8/UTF-16 conversion | `rexcore` |
| `dxc-headers` | No | `thirdparty/dxc/include/` | DirectX Shader Compiler API | `rexgpu-xenos` (D3D12) |

Sources: [thirdparty/CMakeLists.txt:81-103](), [src/core/CMakeLists.txt:107-117](), [cmake/rexglue_install.cmake:31, 131-138]()

## Always-Compiled Libraries

These static libraries are compiled as part of the SDK build on all platforms.

### Encryption & Decompression

| CMake Target | Source Dir | Key Build Details |
|-------------|-----------|-----------------|
| `tiny-aes` | `thirdparty/tiny-aes-c/` | Compiled with `AES128=1 CBC=1`; used for XEX file decryption [thirdparty/CMakeLists.txt:110-114]() |
| `aes128` | `thirdparty/aes_128/` | Used by kernel crypt routine exports [thirdparty/CMakeLists.txt:118-125]() |
| `mspack` | `thirdparty/libmspack/...` | Only `lzxd.c` is compiled; provides LZX decompression for XEX loading [thirdparty/CMakeLists.txt:129-137]() |

### Real-Time Allocation

| CMake Target | Source Dir | Purpose |
|-------------|-----------|---------|
| `o1heap` | `thirdparty/o1heap/` | Constant-time (O(1)) allocator for the guest heap [thirdparty/CMakeLists.txt:143-151]() |

The `o1heap` target is configured with a custom header `include/rex/o1heap_config.h` injected via `O1HEAP_CONFIG_HEADER` to provide correct 64-bit CLZ (Count Leading Zeros) intrinsics on Windows, where `unsigned long` is 32-bit [thirdparty/CMakeLists.txt:149-150]().

### Hashing & Disassembly

| CMake Target | Source | Purpose |
|-------------|--------|---------|
| `xxhash` | `thirdparty/xxHash/` | Fast non-cryptographic hash used for content and shader identification [thirdparty/CMakeLists.txt:153-156]() |
| `disasm` | `thirdparty/disasm/` | PPC instruction disassembler; used during codegen analysis [thirdparty/CMakeLists.txt:158-161]() |

### Logging & Formatting

The SDK uses `spdlog` for logging, which depends on `fmt`. `fmt` is added first to ensure it is available as an external formatting backend for `spdlog` via `SPDLOG_FMT_EXTERNAL ON` [thirdparty/CMakeLists.txt:166-181]().

### SDL3

ReXGlue utilizes **SDL3** (`thirdparty/sdl3`) for cross-platform audio and input handling. It is integrated as a git submodule tracking the `release-3.4.x` branch [.gitmodules:59-62]().

### FFmpeg (Xenia Project Fork)

The SDK uses a specialized fork of FFmpeg (`thirdparty/FFmpeg`) that includes Xbox 360 XMA/XMA2 codec support [.gitmodules:7-10]().

| CMake Target | Description |
|-------------|-------------|
| `libavutil` | FFmpeg utility library (math, memory, string primitives) |
| `libavcodec` | Codec library; restricted to WMA Pro/XMA-relevant source files |

Sources: [thirdparty/CMakeLists.txt:36](), [cmake/rexglue_install.cmake:20]()

## Vulkan Stack (`REXGLUE_USE_VULKAN`)

When the Vulkan backend is enabled, several Khronos-maintained libraries are included to support runtime SPIR-V generation and GPU memory management. On macOS, `MoltenVK` and the `vulkan-loader` are also required and staged to the binary directory [cmake/rexglue_helpers.cmake:11-39]().

**Vulkan target dependency graph**

```mermaid
graph TD
    subgraph "Vulkan Runtime Components"
        VulkanLoader["Vulkan::Loader (rex::vulkan-loader)"]
        MoltenVK["MoltenVK::MoltenVK (rex::moltenvk)"]
        VMA["VulkanMemoryAllocator"]
    end

    subgraph "Shader Pipeline"
        glslang["glslang::SPIRV"] --> spirvtools["SPIRV-Tools"]
        spirvtools --> spirvheaders["SPIRV-Headers"]
    end
    
    VulkanLoader -.-> MoltenVK
```

Sources: [thirdparty/CMakeLists.txt:47-55](), [cmake/rexglue_helpers.cmake:11-39](), [cmake/rexglue_vulkan_stack.cmake:4-12]()

## SDK Module → Third-Party Library Mapping

**Association of SDK Internal Libraries with Third-Party Entities**

```mermaid
graph LR
    rexcore["rex::core (rexcore)"] --> fmt["fmt::fmt"]
    rexcore --> spdlog["spdlog::spdlog"]
    rexcore --> tomlplusplus["tomlplusplus"]
    rexcore --> disruptorplus["disruptorplus"]
    rexcore --> simde["simde"]
    rexcore --> xxhash["xxHash::xxhash"]

    rexcodegen["rex::codegen (rexcodegen)"] --> simde
    rexcodegen --> disasm["disasm"]

    rexruntime["rex::runtime (rexruntime)"] --> aes128["aes128"]
    rexruntime --> tinyaes["tiny-aes"]
    rexruntime --> mspack["mspack"]
    rexruntime --> o1heap["o1heap"]
```

Sources: [src/core/CMakeLists.txt:107-117](), [cmake/rexglue_install.cmake:4-10]()

## Build Configuration & Platform Optimizations

The build system applies platform-specific optimizations and warning suppressions to third-party code:

*   **Warning Suppression**: Most third-party static targets are compiled with `-w` to ignore warnings in external codebases [thirdparty/CMakeLists.txt:125, 137, 151, 156, 161, 170, 181]().
*   **Architecture Support**: The build system detects `x86_64/AMD64` and `aarch64/ARM64` architectures to set appropriate compiler flags, such as `-msse4.1` for x86 [cmake/rexglue_helpers.cmake:50-62]().
*   **Code Model**: For Linux AMD64, `-mcmodel=large` is used to support linking with extremely large recompiled executables [CMakeLists.txt:119-123]().
*   **Floating Point**: The SDK enforces strict floating point models via `-ffp-model=strict` to maintain guest instruction fidelity [CMakeLists.txt:134]().

## SDK Consumer Requirements

Projects integrating the ReXGlue SDK via `find_package(rexglue)` inherit these dependencies through the `rex::` namespace targets. The SDK's CMake config file automatically searches for these dependencies using `find_dependency` [cmake/rexglueConfig.cmake.in:15-37]().

Sources: [cmake/rexglueConfig.cmake.in:1-60](), [cmake/rexglue_install.cmake:181-186]()

---

# Page: Testing & Developer Tooling

# Testing & Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [cmake/ppc_test_pipeline.cmake](cmake/ppc_test_pipeline.cmake)
- [include/rex/graphics/pipeline/render_target/cache.h](include/rex/graphics/pipeline/render_target/cache.h)
- [include/rex/graphics/util/draw.h](include/rex/graphics/util/draw.h)
- [resources/templates/test/ppc_test_cases_cpp.inja](resources/templates/test/ppc_test_cases_cpp.inja)
- [scripts/PSReX/PSReX.psd1](scripts/PSReX/PSReX.psd1)
- [scripts/PSReX/Public/Get-ReXClangFormat.ps1](scripts/PSReX/Public/Get-ReXClangFormat.ps1)
- [scripts/PSReX/Public/Invoke-ReXFormat.ps1](scripts/PSReX/Public/Invoke-ReXFormat.ps1)
- [scripts/PSReX/Public/Invoke-ReXSetup.ps1](scripts/PSReX/Public/Invoke-ReXSetup.ps1)
- [scripts/git/hook-pre-commit.ps1](scripts/git/hook-pre-commit.ps1)
- [scripts/requirements-dev.txt](scripts/requirements-dev.txt)
- [src/codegen/CMakeLists.txt](src/codegen/CMakeLists.txt)
- [src/rexglue/commands/test_recompiler.cpp](src/rexglue/commands/test_recompiler.cpp)
- [src/system/CMakeLists.txt](src/system/CMakeLists.txt)
- [tests/ppc/CMakeLists.txt](tests/ppc/CMakeLists.txt)
- [tests/unit/CMakeLists.txt](tests/unit/CMakeLists.txt)
- [tests/unit/system/achievement_manager_test.cpp](tests/unit/system/achievement_manager_test.cpp)

</details>



The ReXGlue SDK includes a comprehensive testing infrastructure designed to validate the correctness of the static recompilation pipeline and the underlying hardware emulation. This infrastructure ranges from low-level PowerPC (PPC) instruction validation to high-level unit tests for core subsystems. Additionally, the SDK provides a suite of developer scripts and tools to streamline project setup, binary analysis, and build management.

## Test Infrastructure

The testing architecture is split into two primary categories: the PPC Instruction Test Suite and standard C++ Unit Tests. Both utilize the [Catch2](https://github.com/catchorg/Catch2) framework for test discovery and execution [tests/unit/CMakeLists.txt:35-39]().

### PPC Instruction Test Suite
The PPC instruction test suite validates that the recompiler correctly translates PowerPC assembly into functional C++ code. It uses a custom pipeline to assemble raw `.s` files into binaries, recompile them using the SDK, and then run them against expected register and memory states.

*   **Assembly Test Cases:** Located in `tests/ppc/asm/`, containing numerous individual instruction test files [tests/ppc/CMakeLists.txt:16-24]().
*   **Recompilation Pipeline:** Managed by `ppc_test_pipeline.cmake`, which coordinates the assembly and linking of test cases [tests/ppc/CMakeLists.txt:4-5]().
*   **Test Generation:** The `rexglue recompile-tests` command parses assembly files for `REGISTER_IN`, `MEMORY_IN`, and corresponding `OUTPUT` directives to generate Catch2 test cases [src/rexglue/commands/test_recompiler.cpp:144-153]()[src/rexglue/commands/test_recompiler.cpp:212-223]().
*   **Execution Environment:** Tests run within a minimal environment to verify instruction side-effects on the `PPCContext` and memory [tests/ppc/CMakeLists.txt:64-69]().

### Unit Tests
Unit tests target individual C++ components of the SDK, such as the memory allocator, kernel object tables, and configuration logic.

*   **Core & System Tests:** Validate fundamental utilities like `fiber_test.cpp`, `filesystem_test.cpp`, and `achievement_manager_test.cpp` [tests/unit/CMakeLists.txt:7-12]()[tests/unit/CMakeLists.txt:15-16]().
*   **Codegen & PPC:** Test the `codegen_writer_test.cpp`, `stack_test.cpp`, and `function_dispatcher_test.cpp` logic [tests/unit/CMakeLists.txt:14-21]().
*   **Catch2 Integration:** Tests are discovered using `catch_discover_tests` and labeled for easy filtering during CI [tests/unit/CMakeLists.txt:71-77]().

For details, see [Test Infrastructure](#9.1).

### Test System Flow
The following diagram illustrates how assembly source files are transformed into executable C++ tests.

**PPC Test Pipeline Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace (Test Definitions)"
        A["ASM Source (.s)"] -- "REGISTER_IN / MEMORY_IN comments" --> B["TestSpec"]
    end

    subgraph "CodeEntitySpace (Build Pipeline)"
        B --> C["rexglue_recompile-tests"]
        A --> D["powerpc-none-elf-as"]
        D --> E["powerpc-none-elf-ld"]
        E --> F[".bin / .map files"]
        F --> C
        C -- "Uses inja templates" --> G["ppc_test_cases.cpp"]
        G -- "Catch2" --> H["ppc_tests.exe"]
    end

    subgraph "RuntimeVerification"
        H --> I["PPCContext"]
        I -- "Validate" --> J["Register/Memory State"]
    end
```
Sources: [tests/ppc/CMakeLists.txt:34-45](), [src/rexglue/commands/test_recompiler.cpp:63-70](), [tests/unit/CMakeLists.txt:35-39]()

---

## Developer Scripts & Tools

The SDK provides several tools to automate the development workflow, primarily centered around the `PSReX` PowerShell module, code formatting, and CI/CD linting.

### PSReX PowerShell Module
`PSReX` is the primary interface for managing the SDK environment. It wraps complex CMake and CLI commands into simple PowerShell functions [scripts/PSReX/PSReX.psd1:8-17]():
*   `Invoke-ReXSetup`: Configures the build environment and dependencies.
*   `Invoke-ReXBuild`: Compiles the SDK and project targets.
*   `Invoke-ReXTest`: Executes the unit and instruction test suites.
*   `Invoke-ReXFormat`: Formats C/C++ source files using `clang-format` [scripts/PSReX/Public/Invoke-ReXFormat.ps1:10-21]().
*   `Invoke-ReXLint`: Runs static analysis and formatting checks.

### CI/CD and Linting
The SDK maintains high code quality through automated checks in GitHub Actions.
*   **Format Check:** Uses `clang-format` to verify that all code in `include`, `src`, and `tests` adheres to the project style guide [.github/workflows/lint.yaml:24-29]().
*   **Dependency Pins:** A specialized script `check_vulkan_stack.py` ensures Vulkan-related dependencies remain consistent [.github/workflows/lint.yaml:30-31]().
*   **Script Testing:** Python-based developer scripts are themselves tested using `pytest` [.github/workflows/lint.yaml:33-34]().

### IDA Pro Integration
To facilitate binary analysis, the SDK includes scripts to bridge the gap between IDA Pro and the ReXGlue configuration format.
*   **`export_named_funcs.py`**: An IDA script that scans the database for named functions and exports them to a project's TOML configuration file.

### Bundled Toolchain
The SDK relies on a `powerpc-none-elf` binutils toolchain (assembler, linker, nm) to ensure consistent test compilation across different developer environments without requiring manual toolchain installation [tests/ppc/CMakeLists.txt:34-45]().

For details, see [Developer Scripts & Tools](#9.2).

### Developer Tooling Overview
The following diagram shows the relationship between external analysis tools and the SDK configuration.

**Analysis to Codegen Tooling**
```mermaid
graph LR
    subgraph "ExternalAnalysis"
        IDA["IDA Pro (IDB)"] -- "export_named_funcs.py" --> TOML["RecompilerConfig (.toml)"]
    end

    subgraph "SDKTooling"
        TOML -- "rexglue codegen" --> CPP["ProjectRecompiler"]
        PS["PSReX Module"] -- "Invoke-ReXBuild" --> CPP
        PS -- "Invoke-ReXTest" --> TESTS["unit_tests"]
    end

    subgraph "Toolchain"
        BIN["binutils (powerpc-none-elf-*)"] -- "Assemble/Link" --> PPC_BIN[".bin / .map"]
    end

    PPC_BIN -- "Input for Validation" --> TESTS
```
Sources: [src/codegen/CMakeLists.txt:28-31](), [tests/ppc/CMakeLists.txt:34-45](), [tests/unit/CMakeLists.txt:3-22]()

## Summary Table of Tools

| Category | Tool/Script | Purpose |
| :--- | :--- | :--- |
| **Testing** | `ppc_tests` | Validates PPC -> C++ instruction translation [tests/ppc/CMakeLists.txt:47-50](). |
| **Testing** | `unit_tests` | Validates core SDK C++ logic [tests/unit/CMakeLists.txt:3-22](). |
| **CLI** | `rexglue` | The main driver for recompilation and test generation [src/rexglue/commands/test_recompiler.cpp:38-40](). |
| **Templates** | `Inja` | Logic-less templating used for C++ code generation [src/codegen/CMakeLists.txt:53-57](). |
| **Workflow** | `PSReX` | PowerShell module for setup, build, and test automation [scripts/PSReX/PSReX.psd1:8-17](). |
| **Toolchain** | `binutils` | Bundled PPC cross-assembler and linker for test suite generation. |

Sources: [tests/ppc/CMakeLists.txt:1-110](), [tests/unit/CMakeLists.txt:1-77](), [src/codegen/CMakeLists.txt:1-117](), [scripts/PSReX/PSReX.psd1:1-29]()

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/ppc_test_pipeline.cmake](cmake/ppc_test_pipeline.cmake)
- [include/rex/system/function_dispatcher.h](include/rex/system/function_dispatcher.h)
- [include/rex/system/guest_path.h](include/rex/system/guest_path.h)
- [resources/templates/codegen/register_cpp.inja](resources/templates/codegen/register_cpp.inja)
- [resources/templates/test/ppc_test_cases_cpp.inja](resources/templates/test/ppc_test_cases_cpp.inja)
- [src/codegen/CMakeLists.txt](src/codegen/CMakeLists.txt)
- [src/rexglue/commands/test_recompiler.cpp](src/rexglue/commands/test_recompiler.cpp)
- [src/system/CMakeLists.txt](src/system/CMakeLists.txt)
- [src/system/function_dispatcher.cpp](src/system/function_dispatcher.cpp)
- [src/system/guest_path.cpp](src/system/guest_path.cpp)
- [tests/ppc/CMakeLists.txt](tests/ppc/CMakeLists.txt)
- [tests/unit/CMakeLists.txt](tests/unit/CMakeLists.txt)
- [tests/unit/kernel/object_table_test.cpp](tests/unit/kernel/object_table_test.cpp)
- [tests/unit/memory/heap_allocation_test.cpp](tests/unit/memory/heap_allocation_test.cpp)
- [tests/unit/ppc/import_function_test.cpp](tests/unit/ppc/import_function_test.cpp)
- [tests/unit/ppc/stack_test.cpp](tests/unit/ppc/stack_test.cpp)
- [tests/unit/system/achievement_manager_test.cpp](tests/unit/system/achievement_manager_test.cpp)
- [tests/unit/system/function_dispatcher_test.cpp](tests/unit/system/function_dispatcher_test.cpp)
- [tests/unit/system/guest_path_test.cpp](tests/unit/system/guest_path_test.cpp)
- [tests/unit/test_memory.cpp](tests/unit/test_memory.cpp)
- [tests/unit/test_memory.h](tests/unit/test_memory.h)

</details>



The ReXGlue SDK includes a comprehensive test infrastructure designed to validate the correctness of the PowerPC (PPC) instruction recompilation pipeline and the core runtime subsystems. The infrastructure is divided into two primary categories: a specialized PPC instruction test suite that uses a custom assembly-to-recompilation pipeline, and a standard C++ unit test suite for core library components.

## PPC Instruction Test Suite

The PPC instruction test suite validates the functional correctness of the code generation pipeline by comparing the behavior of recompiled PPC instructions against expected register and memory states. It consists of approximately 166 assembly files (`.s`) located in `tests/ppc/asm/` [tests/ppc/CMakeLists.txt:16-24]().

### Test Pipeline Architecture

The test suite uses a multi-stage pipeline that bridges the gap between raw PowerPC assembly and Catch2 C++ test cases.

1.  **Assembly & Linking**: The `ppc_add_test_binary` CMake function uses a bundled `powerpc-none-elf` binutils toolchain to assemble `.s` files into big-endian ELF objects and link them into flat binaries at a fixed base address (`0x82010000`) [tests/ppc/CMakeLists.txt:7-13](), [src/rexglue/commands/test_recompiler.cpp:48]().
2.  **Symbol Extraction**: The toolchain's `nm` utility generates map files for each test, which are later parsed by `rex::runtime::ParseNmMap` to identify function entry points [src/rexglue/commands/test_recompiler.cpp:72-86]().
3.  **Recompilation & Generation**: The `rexglue recompile-tests` command processes the flat binaries and map files [tests/ppc/CMakeLists.txt:34-45](). It parses custom metadata embedded in assembly comments (e.g., `# REGISTER_IN`, `# MEMORY_OUT`) to build `TestSpec` objects [src/rexglue/commands/test_recompiler.cpp:63-70](), [src/rexglue/commands/test_recompiler.cpp:173-236]().
4.  **Code Emission**: Using the `inja` templating engine, the system emits three files:
    *   `ppc_test_functions.cpp`: Contains the recompiled C++ code for the PPC instructions [tests/ppc/CMakeLists.txt:48]().
    *   `ppc_test_cases.cpp`: Contains Catch2 `TEST_CASE` definitions that initialize `PPCContext`, invoke the recompiled functions, and assert final states [tests/ppc/CMakeLists.txt:49]().
    *   `ppc_test_decls.h`: Header declarations for the recompiled functions [tests/ppc/CMakeLists.txt:55]().

### Data Flow: Assembly to Catch2

The following diagram illustrates how an assembly test case is transformed into a C++ unit test via the `rexglue` CLI tool.

**PPC Test Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Source Space"
        A["instr_addi.s"] -- "powerpc-none-elf-as" --> B["instr_addi.o"]
        B -- "powerpc-none-elf-ld" --> C["instr_addi.bin"]
        B -- "powerpc-none-elf-nm" --> D["instr_addi.map"]
    end

    subgraph "rexglue CLI Tool"
        E["rexglue::cli::RegisterTestRecompiler"]
        F["rexglue::cli::ParseTestSpecs"]
        G["rex::codegen::AnalyzeTestBinary"]
        H["rex::codegen::TemplateRegistry"]
    end

    C & D & A --> E
    E --> F
    E --> G
    F & G --> H

    subgraph "Catch2 Test Space"
        H --> I["ppc_test_functions.cpp"]
        H --> J["ppc_test_cases.cpp"]
        I & J -- "Compile & Link" --> K["ppc_tests.exe"]
    end
```
**Sources:** [tests/ppc/CMakeLists.txt:34-50](), [src/rexglue/commands/test_recompiler.cpp:173-236](), [cmake/ppc_test_pipeline.cmake:4-6]()

### Test Metadata Specification

Test cases are defined in assembly using special comment directives parsed by `ApplyDirective` in the test recompiler [src/rexglue/commands/test_recompiler.cpp:144-153]().

| Directive | Description | Implementation Function |
| :--- | :--- | :--- |
| `REGISTER_IN` | Sets initial register value before execution. | `ParseRegisterDirective` [src/rexglue/commands/test_recompiler.cpp:121-133]() |
| `REGISTER_OUT` | Asserts register value after execution. | `ParseRegisterDirective` [src/rexglue/commands/test_recompiler.cpp:121-133]() |
| `MEMORY_IN` | Writes hex data to a guest address. | `ParseMemoryDirective` [src/rexglue/commands/test_recompiler.cpp:135-142]() |
| `MEMORY_OUT` | Asserts hex data at a address. | `ParseMemoryDirective` [src/rexglue/commands/test_recompiler.cpp:135-142]() |

## Test Support Framework

The `rex::codegen` namespace provides a lightweight infrastructure to facilitate testing the recompiler without requiring the full Xbox 360 kernel environment.

### Shared Test Memory
Because `rex::memory::Memory::Initialize` reserves a massive 4.5GB page-file backed mapping, the test suite utilizes a process-wide singleton `GetTestMemory()` to avoid multiple conflicting mappings [tests/unit/test_memory.h:5-20](). This ensures all unit tests operate on a consistent virtual address space [tests/unit/test_memory.cpp:17-26]().

### Function Dispatcher Testing
The `FunctionDispatcher` is tested for its ability to route thunks to appropriate module pools [tests/unit/system/function_dispatcher_test.cpp:32-57](). It validates:
*   **Thunk Allocation**: Ensuring thunks land within the 64KB `kThunkReserveSize` per module [include/rex/system/function_dispatcher.h:78-84]().
*   **Module Cleanup**: `UnregisterModule` must clear function-table entries and release thunk pools [tests/unit/system/function_dispatcher_test.cpp:137-168]().
*   **Trap Frames**: Validating `ExecuteTrap` correctly restores the `PPCContext` after guest execution [src/system/function_dispatcher.cpp:130-140]().

**Function Dispatcher Component Mapping**
```mermaid
graph LR
    subgraph "rex::runtime::FunctionDispatcher"
        A["InitializeFunctionTable"] --> B["module_tables_"]
        C["AllocateThunk"] --> D["thunk_limit"]
        E["GetFunction"] --> F["function_table_"]
    end
    
    subgraph "Unit Test Space"
        G["function_dispatcher_test.cpp"]
        H["DummyFn"]
    end

    G -- "calls" --> A
    G -- "verifies" --> E
    H -- "registered in" --> F
```
**Sources:** [include/rex/system/function_dispatcher.h:134-157](), [src/system/function_dispatcher.cpp:55-89](), [tests/unit/system/function_dispatcher_test.cpp:32-57]()

## Unit Tests

Standard unit tests for the SDK's C++ libraries are located in `tests/unit/` and use the Catch2 framework [tests/unit/CMakeLists.txt:1-22](). 

### Coverage Areas

| Component | File Path | Description |
| :--- | :--- | :--- |
| **Memory** | `memory/heap_allocation_test.cpp` | Validates page rounding, alignment, and top-down vs bottom-up allocation [tests/unit/memory/heap_allocation_test.cpp:35-185](). |
| **Kernel** | `kernel/object_table_test.cpp` | Tests handle allocation and object referencing [tests/unit/CMakeLists.txt:6](). |
| **System** | `system/achievement_manager_test.cpp` | Validates metadata layering (Embedded vs TOML) and persistence [tests/unit/system/achievement_manager_test.cpp:69-107](). |
| **PPC Stack** | `ppc/stack_test.cpp` | Tests guest stack manipulation and alignment [tests/unit/CMakeLists.txt:14](). |
| **Codegen** | `codegen/codegen_writer_test.cpp` | Validates the C++ code emission logic [tests/unit/CMakeLists.txt:19](). |

### Memory Heap Testing
The `heap_allocation_test.cpp` validates the `BaseHeap` logic:
*   **Page Rounding**: Requests smaller than 4KB are rounded up to the page size [tests/unit/memory/heap_allocation_test.cpp:42-56]().
*   **Alignment**: Validates that large alignments (e.g., 64KB) are respected [tests/unit/memory/heap_allocation_test.cpp:121-133]().
*   **Allocation Direction**: Confirms top-down allocations return addresses near the top of the heap range [tests/unit/memory/heap_allocation_test.cpp:158-185]().

### Achievement Manager Testing
The `achievement_manager_test.cpp` ensures that the system can handle concurrent unlock operations and metadata overrides:
*   **Metadata Layering**: TOML files can override embedded achievement descriptions [tests/unit/system/achievement_manager_test.cpp:69-107]().
*   **Persistence**: Unlock states are serialized to TOML and can be reloaded by separate manager instances [tests/unit/system/achievement_manager_test.cpp:142-160]().
*   **Concurrency**: Uses `std::thread` to verify that concurrent unlocks are serialized correctly to the save path [tests/unit/system/achievement_manager_test.cpp:162-189]().

**Sources:** [tests/unit/CMakeLists.txt:1-77](), [tests/unit/memory/heap_allocation_test.cpp:1-195](), [tests/unit/system/achievement_manager_test.cpp:1-199](), [tests/unit/system/function_dispatcher_test.cpp:1-173]()

---

# Page: Developer Scripts & Tools

# Developer Scripts & Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-linux-aarch64.yaml](.github/workflows/build-linux-aarch64.yaml)
- [.github/workflows/build-linux-amd64.yaml](.github/workflows/build-linux-amd64.yaml)
- [.github/workflows/build-mac-amd64.yaml](.github/workflows/build-mac-amd64.yaml)
- [.github/workflows/build-mac-arm64.yaml](.github/workflows/build-mac-arm64.yaml)
- [.github/workflows/build-win-amd64.yaml](.github/workflows/build-win-amd64.yaml)
- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [.github/workflows/nightly.yaml](.github/workflows/nightly.yaml)
- [cmake/rex_version.cmake](cmake/rex_version.cmake)
- [docs/RELEASING.md](docs/RELEASING.md)
- [include/rex/chrono/chrono.h](include/rex/chrono/chrono.h)
- [include/rex/graphics/pipeline/render_target/cache.h](include/rex/graphics/pipeline/render_target/cache.h)
- [include/rex/graphics/util/draw.h](include/rex/graphics/util/draw.h)
- [include/rex/version.h.in](include/rex/version.h.in)
- [scripts/PSReX/PSReX.psd1](scripts/PSReX/PSReX.psd1)
- [scripts/PSReX/Public/Get-ReXClangFormat.ps1](scripts/PSReX/Public/Get-ReXClangFormat.ps1)
- [scripts/PSReX/Public/Invoke-ReXFormat.ps1](scripts/PSReX/Public/Invoke-ReXFormat.ps1)
- [scripts/PSReX/Public/Invoke-ReXSetup.ps1](scripts/PSReX/Public/Invoke-ReXSetup.ps1)
- [scripts/git/hook-pre-commit.ps1](scripts/git/hook-pre-commit.ps1)
- [scripts/ida/export_named_funcs.py](scripts/ida/export_named_funcs.py)
- [scripts/requirements-dev.txt](scripts/requirements-dev.txt)
- [tools/binutils/powerpc-none-elf-addr2line](tools/binutils/powerpc-none-elf-addr2line)
- [tools/binutils/powerpc-none-elf-ar](tools/binutils/powerpc-none-elf-ar)
- [tools/binutils/powerpc-none-elf-as](tools/binutils/powerpc-none-elf-as)
- [tools/binutils/powerpc-none-elf-c++filt](tools/binutils/powerpc-none-elf-c++filt)
- [tools/binutils/powerpc-none-elf-elfedit](tools/binutils/powerpc-none-elf-elfedit)
- [tools/binutils/powerpc-none-elf-embedspu](tools/binutils/powerpc-none-elf-embedspu)
- [tools/binutils/powerpc-none-elf-gprof](tools/binutils/powerpc-none-elf-gprof)
- [tools/binutils/powerpc-none-elf-ld](tools/binutils/powerpc-none-elf-ld)
- [tools/binutils/powerpc-none-elf-ld.bfd](tools/binutils/powerpc-none-elf-ld.bfd)
- [tools/binutils/powerpc-none-elf-nm](tools/binutils/powerpc-none-elf-nm)
- [tools/binutils/powerpc-none-elf-objcopy](tools/binutils/powerpc-none-elf-objcopy)

</details>



The ReXGlue SDK provides a suite of automation scripts and pre-compiled toolchains to streamline the transition from binary analysis to C++ recompilation. This ecosystem includes the **PSReX** PowerShell module for build orchestration, **IDA Pro** integration for metadata synchronization, and a bundled **PowerPC binutils** toolchain for low-level binary manipulation and testing.

## PSReX PowerShell Module

The PSReX module serves as the primary developer interface for managing the SDK lifecycle. It abstracts complex CMake and CLI operations into high-level commands. While the core build logic resides in CMake, PSReX provides the "glue" for local developer workflows and CI/CD automation.

### Key Lifecycle Commands

| Command | Implementation | Purpose |
|:---|:---|:---|
| `Invoke-ReXSetup` | Environment initialization | Configures the local dev environment, installs dependencies like `llvm` or `vulkan-sdk`, and validates the toolchain [scripts/PSReX/Public/Invoke-ReXSetup.ps1:1-20](). |
| `Invoke-ReXBuild` | CMake build orchestration | Wraps `cmake --build` calls using platform-specific presets (`win-amd64`, `linux-amd64`) [.github/workflows/build-win-amd64.yaml:13-19](). |
| `Invoke-ReXTest` | Test execution | Runs the Catch2 unit tests and the 166+ PPC instruction validation assembly cases [9.1. Test Infrastructure](). |
| `Invoke-ReXInstall` | SDK Packaging | Executes the `install` target to export the `rex::` namespace targets and bundled resources [.github/workflows/build-win-amd64.yaml:1-19](). |
| `Invoke-ReXFormat` | Code Style | Applies `clang-format-20` across `include`, `src`, and `tests` directories [scripts/PSReX/Public/Invoke-ReXFormat.ps1:1-15](), [.github/workflows/lint.yaml:24-28](). |
| `Invoke-ReXLint` | Static Analysis | Runs `clang-tidy` and format checks to ensure code quality [.github/workflows/lint.yaml:1-34](). |

### Data Flow: SDK Orchestration
The following diagram illustrates how PSReX and the GitHub Actions workflows interact with the underlying system components during a standard build-and-test cycle.

**Diagram: PSReX & CI Orchestration**
```mermaid
graph TD
    User["Developer / GitHub Actions"] -->|Invoke-ReXBuild| PSReX["PSReX Module"]
    PSReX -->|cmake --preset| CMake["CMake Build System"]
    CMake -->|CC/CXX Clang-20| Compiler["LLVM/Clang Toolchain"]
    Compiler -->|Compiles| SDK["ReXGlue SDK Binaries"]
    User -->|Invoke-ReXTest| PSReX
    PSReX -->|ctest| Catch2["Catch2 Test Runner"]
    Catch2 -->|Validates| SDK
    Catch2 -->|Runs| PPCTests["PPC Instruction Tests"]
```
Sources: [.github/workflows/build-win-amd64.yaml:1-19](), [.github/workflows/lint.yaml:24-28](), [scripts/PSReX/Public/Invoke-ReXFormat.ps1:1-15]()

## IDA Pro Integration

The SDK includes specialized scripts to bridge the gap between static analysis in IDA Pro and the Recompiler's configuration requirements. The primary tool is `export_named_funcs.py`.

### export_named_funcs.py
This script automates the generation and updating of the `[functions]` section within a Recompiler TOML configuration file.

*   **Implementation**: It uses `idautils`, `ida_funcs`, and `idc` to iterate through the database and extract function boundaries and names [scripts/ida/export_named_funcs.py:22-28]().
*   **Synchronization**: The script reads an existing TOML file, parses entries using regex `_ENTRY_RE`, preserves manual metadata (like `parent` or `size` overrides), and appends new functions discovered in IDA [scripts/ida/export_named_funcs.py:105-130, 149-191]().
*   **Sanitization**: Function names are converted into valid C++ identifiers by stripping non-alphanumeric characters and collapsing underscores via `sanitize_name` [scripts/ida/export_named_funcs.py:85-96]().
*   **Persistence**: The script maintains a sidecar configuration file (`.export_config.json`) next to the IDB to store user preferences like TOML paths, name filters, and group synchronization settings [scripts/ida/export_named_funcs.py:32-60]().

**Diagram: IDA Export Data Flow**
```mermaid
graph LR
    subgraph "IDA_Pro_Environment"
        IDB["IDB Database"]
        Script["export_named_funcs.py"]
        Sidecar["export_config.json"]
    end

    subgraph "Recompiler_Project"
        TOML["Recompiler TOML Config"]
    end

    IDB -->|ida_funcs.get_func| Script
    Script -->|sanitize_name| Script
    Sidecar -->|load_config| Script
    TOML -->|load_toml_functions| Script
    Script -->|write_toml| TOML
```

**Function Metadata Mapping**
| IDA Attribute | TOML Key | Logic |
|:---|:---|:---|
| Start Address | `0xADDRESS` | Used as the primary key for the function entry [scripts/ida/export_named_funcs.py:105-107](). |
| Function Name | `name` | Sanitized IDA name [scripts/ida/export_named_funcs.py:85-96](). |
| Function Size | `size` | Calculated as `end_ea - start_ea` [scripts/ida/export_named_funcs.py:101-104](). |

Sources: [scripts/ida/export_named_funcs.py:1-215]()

## Bundled PowerPC Binutils

The SDK includes a pre-compiled `powerpc-none-elf` toolchain located in `tools/binutils/`. This toolchain is essential for the PPC instruction test pipeline and for inspecting recompiled binary fragments.

### Included Tools
The toolchain provides standard GNU binutils utilities compiled for the PowerPC architecture:

*   **`powerpc-none-elf-as`**: The assembler used to compile assembly test cases in `tests/ppc/asm/` into object files [tools/binutils/powerpc-none-elf-as:1]().
*   **`powerpc-none-elf-objcopy`**: Used to extract raw instruction bytes from ELF objects for the recompiler to process [tools/binutils/powerpc-none-elf-objcopy:1]().
*   **`powerpc-none-elf-nm`**: Provides symbol listings for validating function boundaries [tools/binutils/powerpc-none-elf-nm:1]().
*   **`powerpc-none-elf-addr2line`**: Assists in mapping runtime crashes in recompiled code back to original guest addresses [tools/binutils/powerpc-none-elf-addr2line:1]().
*   **`powerpc-none-elf-ld.bfd`**: The linker used to create small guest test binaries [tools/binutils/powerpc-none-elf-ld.bfd:1]().
*   **`powerpc-none-elf-ar`**: Archive utility for creating static libraries of guest code [tools/binutils/powerpc-none-elf-ar:1]().
*   **`powerpc-none-elf-c++filt`**: Demangles C++ symbols for guest binaries [tools/binutils/powerpc-none-elf-c++filt:1]().
*   **`powerpc-none-elf-gprof`**: Profiling tool for guest execution analysis [tools/binutils/powerpc-none-elf-gprof:1]().
*   **`powerpc-none-elf-embedspu`**: Specialized script for embedding SPU ELF executables into PowerPC objects [tools/binutils/powerpc-none-elf-embedspu:1-2]().

### Integration with Test Pipeline
The `ppc_test_pipeline.cmake` script utilizes these tools to automate the "Assembly -> Binary -> Recompiled C++ -> Execution" loop.

**Diagram: PPC Test Pipeline Data Flow**
```mermaid
graph LR
    ASM[".asm Source"] -->|powerpc-none-elf-as| OBJ[".o Object File"]
    OBJ -->|powerpc-none-elf-objcopy| BIN[".bin Raw Bytes"]
    BIN -->|rexglue codegen| CPP[".cpp Recompiled Code"]
    CPP -->|Host Compiler| EXE["Test Executable"]
    EXE -->|Catch2| Results["Pass/Fail"]
```
Sources: [tools/binutils/powerpc-none-elf-as:1](), [tools/binutils/powerpc-none-elf-objcopy:1](), [9.1. Test Infrastructure]()

## Versioning & Release Scripts

The SDK employs a dynamic versioning system driven by Git tags and CMake logic to ensure build traceability.

*   **Version Derivation**: The `rex_compute_version` function in `cmake/rex_version.cmake` derives the version string from `git describe`. It handles tagged commits (e.g., `0.7.5`), release candidates (`-rc.gSHA`), and development builds (`-dev.gSHA`) [cmake/rex_version.cmake:20-79]().
*   **API Floor**: The `MAJOR.MINOR` version floor is maintained in `CMakeLists.txt` and validated against the most recent tag to prevent version regression [docs/RELEASING.md:9-15](), [cmake/rex_version.cmake:62-67]().
*   **Release Automation**: GitHub Actions workflows (`build-win-amd64.yaml`, etc.) automate the cross-platform compilation and packaging of the SDK into `.zip` artifacts for distribution [.github/workflows/build-win-amd64.yaml:1-19](), [.github/workflows/build-linux-amd64.yaml:1-19]().
*   **Nightly Builds**: A scheduled workflow builds the `development` branch tip, tagging it with the current date and SHA if new commits are detected [ .github/workflows/nightly.yaml:1-65]().

Sources: [cmake/rex_version.cmake:1-100](), [docs/RELEASING.md:1-126](), [.github/workflows/nightly.yaml:1-186]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ppc/altivec_instructions.pdf](docs/ppc/altivec_instructions.pdf)
- [docs/ppc/core_instructions.pdf](docs/ppc/core_instructions.pdf)
- [docs/ppc/vmx128.txt](docs/ppc/vmx128.txt)
- [include/rex/image_info.h](include/rex/image_info.h)
- [include/rex/ppc/context.h](include/rex/ppc/context.h)
- [include/rex/ppc/function.h](include/rex/ppc/function.h)
- [include/rex/runtime.h](include/rex/runtime.h)
- [include/rex/system/kernel_state.h](include/rex/system/kernel_state.h)
- [include/rex/system/xthread.h](include/rex/system/xthread.h)
- [resources/templates/codegen/init_cpp.inja](resources/templates/codegen/init_cpp.inja)
- [src/codegen/builders.h](src/codegen/builders.h)
- [src/codegen/builders/arithmetic.cpp](src/codegen/builders/arithmetic.cpp)
- [src/codegen/builders/comparison.cpp](src/codegen/builders/comparison.cpp)
- [src/codegen/builders/control_flow.cpp](src/codegen/builders/control_flow.cpp)
- [src/codegen/builders/floating_point.cpp](src/codegen/builders/floating_point.cpp)
- [src/codegen/builders/helpers.h](src/codegen/builders/helpers.h)
- [src/codegen/builders/logical.cpp](src/codegen/builders/logical.cpp)
- [src/codegen/builders/memory.cpp](src/codegen/builders/memory.cpp)
- [src/codegen/builders/system.cpp](src/codegen/builders/system.cpp)
- [src/codegen/builders/vector.cpp](src/codegen/builders/vector.cpp)
- [src/codegen/instruction_dispatch.cpp](src/codegen/instruction_dispatch.cpp)
- [src/kernel/xboxkrnl/xboxkrnl_threading.cpp](src/kernel/xboxkrnl/xboxkrnl_threading.cpp)
- [src/system/kernel_state.cpp](src/system/kernel_state.cpp)
- [src/system/ppc_types.cpp](src/system/ppc_types.cpp)
- [src/system/runtime.cpp](src/system/runtime.cpp)
- [src/system/xthread.cpp](src/system/xthread.cpp)

</details>



This page provides definitions for codebase-specific terminology, architecture-specific jargon (PowerPC/Xbox 360), and key SDK concepts. It serves as a reference for onboarding engineers to understand the mapping between high-level system concepts and their implementation in the ReXGlue SDK.

## Core SDK Concepts

| Term | Definition | Key Code Entities |
| :--- | :--- | :--- |
| **Static Recompilation** | The process of translating guest (PPC) machine code into host (C++) source code at build-time, rather than using a JIT or interpreter at runtime. | `rex::codegen::CodegenPipeline` |
| **Guest Space** | The emulated 32-bit virtual address space of the Xbox 360 (typically `0x40000000` to `0xFFFFFFFF`). | `rex::system::KernelState` [src/system/kernel_state.cpp:61-61]() |
| **Host Space** | The 64-bit virtual address space of the process running the recompiled game (Windows or Linux). | `rex::memory::Memory::TranslateVirtual` [src/system/kernel_state.cpp:85-85]() |
| **Builder** | A function responsible for generating C++ code for a specific PowerPC instruction. | `rex::codegen::Builder` [src/codegen/instruction_dispatch.cpp:26-26]() |
| **Dispatch Table** | A static map linking PowerPC instruction IDs to their respective Builder functions. | `rex::codegen::GetDispatchTable` [src/codegen/instruction_dispatch.cpp:29-30]() |
| **HLE (High Level Emulation)** | Emulating system functionality by intercepting library calls (exports) and implementing them in native C++ rather than recompiling the original library code. | `rex::runtime::ExportResolver` [src/system/runtime.cpp:123-123]() |
| **Tool Mode** | A runtime state where graphics initialization is skipped, used for analysis and codegen tools. | `rex::Runtime::tool_mode_` [src/system/runtime.cpp:115-115]() |

### Code Generation Data Flow
The following diagram illustrates how a PowerPC instruction is transformed into C++ code via the Dispatcher and Builder system.

**Instruction Dispatch to Code Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["PPC Instruction (e.g. add)"]
        B["Target Register (rD)"]
        C["Source Registers (rA, rB)"]
    end

    subgraph "Code Entity Space"
        D["PPC_INST_ADD"] -- "Lookup" --> E["GetDispatchTable()"]
        E -- "Calls" --> F["build_add(BuilderContext& ctx)"]
        F -- "Uses" --> G["ctx.println()"]
        G -- "Emits" --> H["rD.u64 = rA.u64 + rB.u64;"]
    end

    A -.-> D
    B -.-> H
    C -.-> H
```
Sources: [src/codegen/instruction_dispatch.cpp:29-34](), [src/codegen/builders.h:45-45](), [src/codegen/builders/logical.cpp:20-25]()

---

## PowerPC & Xbox 360 Architecture Terms

### Registers & State
*   **GPR (General Purpose Register):** 64-bit registers (`r0`-`r31`). In ReXGlue, these are defined in `rex::ppc::Register` [include/rex/ppc/context.h:43-54]() and accessed via `ctx.r(index)` [src/codegen/builders/memory.cpp:22-22]().
*   **FPR (Floating Point Register):** 64-bit double-precision registers (`f0`-`f31`). In the generated code, these are typically members of `PPCContext` [include/rex/ppc/context.h:223-232]().
*   **VR (Vector Register):** 128-bit SIMD registers (`v0`-`v31`) used by the VMX128 (AltiVec) unit. Represented as `VRegister` [include/rex/ppc/context.h:124-135]() and accessed via `ctx.v(index)` [src/codegen/builders/vector.cpp:98-99]().
*   **CR (Condition Register):** A 32-bit register divided into eight 4-bit fields (`cr0`-`cr7`). Implemented as `CRRegister` [include/rex/ppc/context.h:70-118]() with specialized `compare` methods [include/rex/ppc/context.h:88-101]().
*   **XER (Fixed-Point Exception Register):** Contains carry (`ca`), overflow (`ov`), and summary overflow (`so`) bits [include/rex/ppc/context.h:60-64]().
*   **FPSCR (Floating-Point Status and Control Register):** Manages rounding modes and flush-to-zero status [include/rex/ppc/context.h:147-209]().

### Instruction Forms
*   **D-Form:** Instructions using a register and a signed 16-bit immediate displacement (e.g., `lwz`). Handled by `emit_load_d_form` [src/codegen/builders/memory.cpp:152-152]().
*   **X-Form:** Instructions using two registers to calculate an address (e.g., `lwzx`). Handled by `emit_load_x_form` [src/codegen/builders/memory.cpp:161-164]().
*   **Record Form (`.` suffix):** Instructions that update `CR0` based on the result (e.g., `and.`). Handled by `emitRecordFormCompare` [src/codegen/builders/logical.cpp:23-23]().

---

## Kernel & Runtime Terminology

### Execution Model
*   **Function Dispatcher:** The central hub managing guest function calls and interrupt execution. Initialized in `Runtime::Setup` [src/system/runtime.cpp:125-126]().
*   **XThread:** The SDK's representation of an Xbox 360 kernel thread [src/system/xthread.cpp:59-61](). It manages the `PPCContext` and guest-to-host lifecycle.
*   **Fiber:** ReXGlue uses `rex::thread::Fiber` to implement guest threads on the host, allowing for precise control over execution context [src/system/xthread.cpp:91-93]().
*   **APC (Asynchronous Procedure Call):** A mechanism to execute functions in a specific thread context, represented by `XAPC` [src/system/xthread.cpp:48-51]().
*   **DPC (Deferred Procedure Call):** A kernel routine deferred for execution, tracked in the `dpc_list_` within `KernelState` [src/system/kernel_state.cpp:63-63]().

### Memory & Objects
*   **MMIO (Memory Mapped I/O):** Hardware registers mapped into the guest address space. Detected via `isMMIOUpperBits` [src/codegen/builders/memory.cpp:33-33]() to trigger specialized code generation paths.
*   **Object Table:** A kernel structure mapping handles to `XObject` pointers, managed via `util::object_table` [include/rex/system/kernel_state.h:33-33]().
*   **System Heap:** A dedicated memory region for kernel allocations [src/system/kernel_state.cpp:84-84]().
*   **Kernel Guest Globals:** A structure at `kernel_guest_globals_` [src/system/kernel_state.cpp:84-85]() containing global kernel state (like `ExThreadObjectType`) visible to guest code [include/rex/system/kernel_state.h:143-163]().

**Kernel Object Lifecycle**
```mermaid
graph LR
    subgraph "Guest Code"
        A["NtCreateEvent"] -- "Export Call" --> B["xboxkrnl_ob"]
    end

    subgraph "Kernel Subsystem"
        B -- "Allocates" --> C["XEvent : XObject"]
        C -- "Inserts" --> D["ObjectTable"]
        D -- "Returns" --> E["Handle (uint32_t)"]
    end

    subgraph "Memory Space"
        C -- "Guest Pointer" --> F["KernelGuestGlobals"]
    end

    E -- "Used by" --> A
```
Sources: [src/system/kernel_state.cpp:84-99](), [src/system/xthread.cpp:59-65](), [include/rex/system/kernel_state.h:143-163]()

---

## Build System & Tooling Jargon

*   **SIMD Everywhere (SIMDe):** A library used to map PowerPC VMX128 instructions to host SIMD. Extensive use of `simde_mm_ps` intrinsics is found in vector builders [src/codegen/builders/vector.cpp:17-18]().
*   **CVAR:** Configuration Variable. Runtime-tunable settings defined using macros like `REXCVAR_DEFINE_STRING` [src/system/runtime.cpp:31-35]().
*   **VFS (Virtual File System):** The abstraction layer for game and system files, managed by `rex::filesystem::VirtualFileSystem` [src/system/runtime.cpp:129-129]().

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **XEX** | Xbox Executable | The native binary format for Xbox 360 applications [src/system/kernel_state.cpp:122-122](). |
| **EA** | Effective Address | The 32-bit address calculated by a PPC instruction, accessed via `ctx.ea()` [src/codegen/builders/memory.cpp:102-105](). |
| **IRQL** | Interrupt Request Level | A priority level for kernel operations, emulated via `apc_lock_old_irql_` [src/system/xthread.cpp:66-66](). |
| **Flush Mode** | Denormals-are-zero (DAZ) | Floating point state where subnormal numbers are treated as zero [include/rex/ppc/context.h:180-202](). |

Sources: [src/system/kernel_state.cpp:53-124](), [src/codegen/instruction_dispatch.cpp:29-188](), [src/system/runtime.cpp:91-195](), [include/rex/ppc/context.h:1-232](), [src/codegen/builders/memory.cpp:1-214]()