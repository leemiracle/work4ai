<!-- source: DeepWiki mcp.deepwiki.com · repo rexglue/rexglue-sdk · page 1 ReXGlue SDK Overview · fetched 2026-11-16 -->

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

