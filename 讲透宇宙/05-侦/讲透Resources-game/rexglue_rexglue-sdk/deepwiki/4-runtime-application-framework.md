<!-- source: DeepWiki mcp.deepwiki.com · repo rexglue/rexglue-sdk · page 4 Runtime & Application Framework · fetched 2026-11-16 -->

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

