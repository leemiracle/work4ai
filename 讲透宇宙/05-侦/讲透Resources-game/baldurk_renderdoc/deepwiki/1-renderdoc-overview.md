<!-- source: DeepWiki mcp.deepwiki.com · repo baldurk/renderdoc · page 1 RenderDoc Overview · fetched 2026-11-16 -->

# RenderDoc Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [README.md](README.md)
- [docs/CODE_OF_CONDUCT.md](docs/CODE_OF_CONDUCT.md)
- [docs/CONTRIBUTING/Code-Explanation.md](docs/CONTRIBUTING/Code-Explanation.md)
- [docs/CONTRIBUTING/Compiling.md](docs/CONTRIBUTING/Compiling.md)
- [docs/CONTRIBUTING/Dependencies.md](docs/CONTRIBUTING/Dependencies.md)
- [docs/CONTRIBUTING/Developing-Change.md](docs/CONTRIBUTING/Developing-Change.md)
- [docs/behind_scenes/d3d12_support.rst](docs/behind_scenes/d3d12_support.rst)
- [docs/behind_scenes/index.rst](docs/behind_scenes/index.rst)
- [docs/behind_scenes/raytracing.rst](docs/behind_scenes/raytracing.rst)
- [docs/behind_scenes/vulkan_support.rst](docs/behind_scenes/vulkan_support.rst)
- [docs/getting_started/features.rst](docs/getting_started/features.rst)
- [docs/include/intro_header_inc.rst](docs/include/intro_header_inc.rst)
- [qrenderdoc/Windows/Dialogs/AboutDialog.cpp](qrenderdoc/Windows/Dialogs/AboutDialog.cpp)
- [qrenderdoc/Windows/Dialogs/LiveCapture.cpp](qrenderdoc/Windows/Dialogs/LiveCapture.cpp)
- [qrenderdoc/Windows/Dialogs/LiveCapture.h](qrenderdoc/Windows/Dialogs/LiveCapture.h)
- [qrenderdoc/Windows/Dialogs/LiveCapture.ui](qrenderdoc/Windows/Dialogs/LiveCapture.ui)
- [renderdoc/api/replay/control_types.h](renderdoc/api/replay/control_types.h)
- [renderdoc/api/replay/version.h](renderdoc/api/replay/version.h)
- [renderdoc/common/common.cpp](renderdoc/common/common.cpp)
- [renderdoc/common/common.h](renderdoc/common/common.h)
- [renderdoc/core/core.cpp](renderdoc/core/core.cpp)
- [renderdoc/core/core.h](renderdoc/core/core.h)
- [renderdoc/core/target_control.cpp](renderdoc/core/target_control.cpp)
- [renderdoc/os/os_specific.h](renderdoc/os/os_specific.h)
- [renderdoc/os/posix/android/android_stringio.cpp](renderdoc/os/posix/android/android_stringio.cpp)
- [renderdoc/os/posix/apple/apple_helpers.mm](renderdoc/os/posix/apple/apple_helpers.mm)
- [renderdoc/os/posix/apple/apple_stringio.cpp](renderdoc/os/posix/apple/apple_stringio.cpp)
- [renderdoc/os/posix/linux/linux_stringio.cpp](renderdoc/os/posix/linux/linux_stringio.cpp)
- [renderdoc/os/posix/posix_specific.h](renderdoc/os/posix/posix_specific.h)
- [renderdoc/os/posix/posix_stringio.cpp](renderdoc/os/posix/posix_stringio.cpp)
- [renderdoc/os/win32/win32_specific.h](renderdoc/os/win32/win32_specific.h)
- [renderdoc/os/win32/win32_stringio.cpp](renderdoc/os/win32/win32_stringio.cpp)
- [renderdoc/renderdoc_version.vcxproj.filters](renderdoc/renderdoc_version.vcxproj.filters)
- [renderdoc/replay/entry_points.cpp](renderdoc/replay/entry_points.cpp)
- [renderdoc/replay/version.cpp](renderdoc/replay/version.cpp)

</details>



RenderDoc is an open-source graphics debugger for frame capture and analysis. It supports multiple graphics APIs, including Vulkan, Direct3D 12, Direct3D 11, OpenGL, and OpenGL ES. RenderDoc is designed around a modular architecture that enables robust capture, replay, and inspection of graphics workloads across platforms.

This page provides a high-level technical overview of RenderDoc's architecture, focusing on the main systems, their relationships, and the key code entities that implement them. For details on specific subsystems, see the linked subsystem pages.

Sources:
- [renderdoc/core/core.cpp:139-170]()
- [renderdoc/core/core.h:79-154]()
- [CMakeLists.txt:201-544]()
- [renderdoc/CMakeLists.txt:100-602]()

## High-Level System Topology

RenderDoc's architecture is centered on the "capture and replay" paradigm. The system is composed of several major subsystems, each implemented by specific code entities. The following diagram shows the main systems and their relationships, using code-level names for clarity.

**Diagram: Overall System Topology**

```mermaid
graph TD
    subgraph "Core"
        VK["WrappedVulkan (renderdoc/driver/vulkan/vk_core.cpp)"]
        D3D12["WrappedID3D12Device (renderdoc/driver/d3d12/d3d12_device.cpp)"]
        GL["WrappedOpenGL (renderdoc/driver/gl/gl_driver.cpp)"]
        RM["Resource Managers"]
        REPLAY["IReplayDriver (renderdoc/replay/replay_driver.h)"]
        SHADERDBG["Shader Debuggers (SPIRV, DXIL, DXBC)"]
    end

    subgraph "UI"
        QRD["Qt UI (qrenderdoc)"]
        PIPE["PipelineStateViewer"]
        BUF["BufferViewer"]
        TEX["TextureViewer"]
        SHADERVIEW["ShaderViewer"]
        PIXHIST["PixelHistoryView"]
    end

    subgraph "Build"
        BUILD["Build System (CMake, .vcxproj)"]
        SHADERCACHE["VulkanShaderCache"]
    end

    VK -- manages --> RM
    D3D12 -- manages --> RM
    GL -- manages --> RM

    VK -- provides data to --> REPLAY
    D3D12 -- provides data to --> REPLAY
    GL -- provides data to --> REPLAY

    REPLAY -- exposes API to --> QRD
    REPLAY -- provides data to --> SHADERDBG
    REPLAY -- provides data to --> PIPE
    REPLAY -- provides data to --> BUF
    REPLAY -- provides data to --> TEX
    REPLAY -- provides data to --> SHADERVIEW
    REPLAY -- provides data to --> PIXHIST

    SHADERDBG -- integrates with --> SHADERVIEW
    SHADERDBG -- integrates with --> PIPE

    QRD -- owns --> PIPE
    QRD -- owns --> BUF
    QRD -- owns --> TEX
    QRD -- owns --> SHADERVIEW
    QRD -- owns --> PIXHIST

    VK -- uses --> SHADERCACHE
    BUILD -- builds --> VK
    BUILD -- builds --> D3D12
    BUILD -- builds --> GL
    BUILD -- builds --> QRD
    BUILD -- builds --> REPLAY
```

Sources:
- [renderdoc/driver/vulkan/vk_core.cpp]()
- [renderdoc/driver/d3d12/d3d12_device.cpp]()
- [renderdoc/driver/gl/gl_driver.cpp]()
- [renderdoc/replay/replay_driver.h]()
- [qrenderdoc/Code/CaptureContext.cpp]()

## Capture and Replay Workflow

RenderDoc operates in two main phases: **Capture** and **Replay**. The following sequence diagram shows the flow of control and data, with code-level entities.

**Diagram: Capture and Replay Sequence**

```mermaid
sequenceDiagram
    participant "TargetApp" as "Target Application"
    participant "WrappedVulkan" as "WrappedVulkan / WrappedID3D12Device / WrappedOpenGL"
    participant "ResourceManager" as "ResourceManager"
    participant "Serialiser" as "Serialiser (renderdoc/serialise/serialiser.h)"
    participant "IReplayDriver" as "IReplayDriver"
    participant "QtUI" as "Qt UI (qrenderdoc)"

    Note over TargetApp,QtUI: Capture Phase
    TargetApp->>WrappedVulkan: Graphics API Calls
    WrappedVulkan->>ResourceManager: Track Resources
    WrappedVulkan->>Serialiser: Serialize API Calls & State
    Serialiser->>Serialiser: Write to .rdc file

    Note over TargetApp,QtUI: Replay Phase
    QtUI->>IReplayDriver: Load Capture File
    IReplayDriver->>Serialiser: Deserialize Data
    Serialiser->>IReplayDriver: Reconstruct API Calls & State
    IReplayDriver->>QtUI: Provide Analysis Data
    QtUI->>QtUI: Display to User
```

Sources:
- [renderdoc/driver/vulkan/vk_core.cpp]()
- [renderdoc/serialise/serialiser.h]()
- [renderdoc/replay/replay_driver.h]()
- [qrenderdoc/Code/CaptureContext.cpp]()

## Major Subsystems and Code Entities

RenderDoc is organized into several major subsystems, each implemented by specific classes and modules. The following diagram maps system names to code entities.

**Diagram: System-to-Code Entity Mapping**

```mermaid
classDiagram
    class "WrappedVulkan" {
        +WrappedVulkan()
        +Initialise()
        +ReplayLog()
        +GetResourceManager()
        +GetReplay()
    }
    class "VulkanResourceManager"
    class "VulkanReplay"
    class "VulkanDebugManager"
    class "VulkanShaderCache"
    class "IReplayDriver"
    class "Qt UI (qrenderdoc)"
    class "CaptureContext"
    class "PipelineStateViewer"
    class "ShaderViewer"
    class "BufferViewer"
    class "TextureViewer"
    class "PixelHistoryView"

    "WrappedVulkan" --> "VulkanResourceManager"
    "WrappedVulkan" --> "VulkanReplay"
    "VulkanReplay" --> "VulkanDebugManager"
    "VulkanReplay" --> "VulkanShaderCache"
    "VulkanReplay" --> "IReplayDriver"
    "IReplayDriver" --> "Qt UI (qrenderdoc)"
    "Qt UI (qrenderdoc)" --> "CaptureContext"
    "CaptureContext" --> "PipelineStateViewer"
    "CaptureContext" --> "ShaderViewer"
    "CaptureContext" --> "BufferViewer"
    "CaptureContext" --> "TextureViewer"
    "CaptureContext" --> "PixelHistoryView"
```

Sources:
- [renderdoc/driver/vulkan/vk_core.cpp]()
- [renderdoc/driver/vulkan/vk_replay.cpp]()
- [renderdoc/driver/vulkan/vk_shader_cache.cpp]()
- [qrenderdoc/Code/CaptureContext.cpp]()

### Core Architecture

The core architecture of RenderDoc encompasses the fundamental components that enable its functionality, including the OS abstraction layer, resource management, and serialization framework. This layer provides the foundation upon which API drivers and the replay system are built. For details, see [Core Architecture](#1.1).

Sources:
- [renderdoc/core/core.h:1-234]()
- [renderdoc/os/os_specific.h:1-24]()
- [renderdoc/serialise/serialiser.h]()

### Graphics API Drivers and Wrappers

RenderDoc supports multiple graphics APIs by providing a "wrapped" driver for each API. These wrappers intercept API calls, manage resources, and serialize state for capture and replay.

| API         | Wrapper Class                | Key File(s)                                      |
|-------------|-----------------------------|--------------------------------------------------|
| Vulkan      | `WrappedVulkan`             | [renderdoc/driver/vulkan/vk_core.cpp]()              |
| D3D12       | `WrappedID3D12Device`       | [renderdoc/driver/d3d12/d3d12_device.cpp]()          |
| OpenGL      | `WrappedOpenGL`             | [renderdoc/driver/gl/gl_driver.cpp]()                |

Each wrapper is responsible for:
- Intercepting API calls
- Tracking resources via a ResourceManager
- Serializing commands and state

For detailed information on each driver, refer to the [Graphics API Drivers](#2) page and its sub-pages.

Sources:
- [renderdoc/driver/vulkan/vk_core.cpp]()
- [renderdoc/driver/d3d12/d3d12_device.cpp]()
- [renderdoc/driver/gl/gl_driver.cpp]()
- [renderdoc/core/resource_manager.h]()

### Replay System

The Replay System is responsible for reconstructing the captured frame and providing analysis interfaces. The main interface is `IReplayDriver`, with API-specific implementations such as `VulkanReplay`, `D3D12Replay`, and `GLReplay`.

**Diagram: Replay System Class Hierarchy**

```mermaid
classDiagram
    class "IReplayDriver" {
        +GetAPIProperties()
        +GetTextureData()
        +GetBufferData()
        +DebugVertex()
        +DebugPixel()
        +DebugThread()
    }
    class "VulkanReplay"
    class "D3D12Replay"
    class "GLReplay"
    class "ReplayProxy"

    IReplayDriver <|-- VulkanReplay
    IReplayDriver <|-- D3D12Replay
    IReplayDriver <|-- GLReplay
    IReplayDriver <|-- ReplayProxy
```

For more information, see the [Replay System](#4) page.

Sources:
- [renderdoc/replay/replay_driver.h]()
- [renderdoc/driver/vulkan/vk_replay.cpp]()
- [renderdoc/driver/d3d12/d3d12_replay.cpp]()
- [renderdoc/driver/gl/gl_replay.cpp]()

### Shader Processing and Debugging

RenderDoc includes robust shader processing and debugging capabilities for various shader bytecode formats like SPIR-V, DXIL, and DXBC. This subsystem allows for reflection, disassembly, and step-by-step debugging of shaders. For details, see [Shader Processing and Debugging](#3).

Sources:
- [docs/behind_scenes/vulkan_support.rst]()
- [docs/behind_scenes/d3d12_support.rst]()

### User Interface (Qt UI)

The user interface is implemented in the `qrenderdoc` module using Qt. The main entry point is `MainWindow`, which owns a `CaptureContext` that orchestrates the UI panels and interacts with the replay system.

**Diagram: UI Orchestration and Viewers**

```mermaid
graph TD
    "MainWindow" --> "CaptureContext"
    "CaptureContext" --> "PipelineStateViewer"
    "CaptureContext" --> "BufferViewer"
    "CaptureContext" --> "TextureViewer"
    "CaptureContext" --> "ShaderViewer"
    "CaptureContext" --> "PixelHistoryView"
    "CaptureContext" --> "EventBrowser"
    "CaptureContext" --> "ExtensionManager"
```

For more information on the UI, refer to the [User Interface](#5) page.

Sources:
- [qrenderdoc/Windows/MainWindow.cpp]()
- [qrenderdoc/Code/CaptureContext.cpp]()

### Command-line Interface

RenderDoc provides a command-line interface (`renderdoccmd`) for scripting and automated tasks. This tool allows for launching applications, triggering captures, and performing basic analysis without the full GUI. It also leverages a global hook mechanism (`renderdocshim`) for injection. For details, see [Command-line Interface](#1.2).

Sources:
- [renderdoc/os/os_specific.h:61-65]()
- [renderdoc/core/target_control.cpp:119-120]()

### Serialization System

The Serialization System is responsible for converting API calls and resources into a portable format for storage and replay. The main components are:

- `WriteSerialiser` and `ReadSerialiser` (in `renderdoc/serialise/serialiser.h`)
- `RDCFile` (in `renderdoc/serialise/rdcfile.h`)
- Compression helpers (LZ4, Zstd)

**Diagram: Serialization System Entities**

```mermaid
classDiagram
    class "WriteSerialiser"
    class "ReadSerialiser"
    class "RDCFile"
    class "LZ4Compressor"
    class "ZstdCompressor"

    WriteSerialiser --> RDCFile
    ReadSerialiser --> RDCFile
    WriteSerialiser --> LZ4Compressor
    WriteSerialiser --> ZstdCompressor
    ReadSerialiser --> LZ4Compressor
    ReadSerialiser --> ZstdCompressor
```

Sources:
- [renderdoc/serialise/serialiser.h]()
- [renderdoc/serialise/rdcfile.h]()
- [renderdoc/serialise/lz4io.h]()
- [renderdoc/serialise/zstdio.h]()

### Capture File Format (.rdc)

Captured frames are stored in `.rdc` files, which contain serialized API calls, resources, and metadata. The file format is managed by the `RDCFile` class.

**Diagram: .rdc File Structure**

```mermaid
graph TD
    "FileHeader" --> "TableOfContents"
    "TableOfContents" --> "DriverSection"
    "TableOfContents" --> "FrameSection"
    "TableOfContents" --> "ResourcesSection"
    "TableOfContents" --> "MetadataSection"
    "DriverSection" --> "DriverInitialization"
    "FrameSection" --> "APICallChunks"
    "ResourcesSection" --> "ResourceData"
    "MetadataSection" --> "Thumbnails"
    "MetadataSection" --> "APIInformation"
```

Sources:
- [renderdoc/serialise/rdcfile.cpp]()
- [renderdoc/serialise/rdcfile.h]()

### Extension System

RenderDoc supports extensibility via Python scripting and a plugin interface. The extension system is managed by the `PythonContext` and `ExtensionManager` classes.

**Diagram: Extension System Entities**

```mermaid
graph TD
    "PythonContext" --> "ExtensionsRegistry"
    "ExtensionsRegistry" --> "RegisteredCallbacks"
    "RegisteredCallbacks" --> "UIIntegration"
    "UIIntegration" --> "MenuItems"
    "UIIntegration" --> "Panels"
    "UIIntegration" --> "Commands"
```

Sources:
- [qrenderdoc/Code/pyrenderdoc/PythonContext.cpp]()
- [qrenderdoc/Code/CaptureContext.cpp]()
- [qrenderdoc/Code/Interface/Extensions.h]()

### Build System

RenderDoc uses CMake for cross-platform builds and Visual Studio project files for Windows.

| Platform | Build System    | Main Configuration         |
|----------|-----------------|---------------------------|
| Windows  | Visual Studio   | renderdoc.sln             |
| Linux    | CMake           | CMakeLists.txt            |
| macOS    | CMake           | CMakeLists.txt            |
| Android  | CMake + NDK     | CMakeLists.txt            |

For more details on building RenderDoc, refer to the [Build System and Development](#6) page.

Sources:
- [CMakeLists.txt]()
- [renderdoc/CMakeLists.txt]()
- [qrenderdoc/CMakeLists.txt]()
- [renderdoc/renderdoc_version.vcxproj.filters]()
- [docs/CONTRIBUTING/Compiling.md]()

## Component Interaction Example

The following sequence diagram shows the interaction between user, UI, core, driver, and serialization systems during a typical capture and replay workflow.

**Diagram: Component Interaction Sequence**

```mermaid
sequenceDiagram
    participant "User"
    participant "QRenderDoc" as "Qt UI"
    participant "Core" as "RenderDoc Core"
    participant "WrappedVulkan" as "Graphics API Driver"
    participant "App" as "Target Application"
    participant "Serialiser" as "Serialization System"
    participant "Replay" as "Replay System"

    User->>QRenderDoc: Launch Capture
    QRenderDoc->>Core: ExecuteAndInject(app)
    Core->>App: Inject RenderDoc
    App->>WrappedVulkan: Initialize Graphics API
    User->>App: Trigger Frame Capture
    App->>WrappedVulkan: Graphics API Calls
    WrappedVulkan->>Serialiser: Intercept & Serialize
    Serialiser->>Core: Write .rdc File
    Core->>QRenderDoc: Capture Complete
    QRenderDoc->>User: Notify Completion

    User->>QRenderDoc: Open Capture
    QRenderDoc->>Core: LoadCapture(file)
    Core->>Serialiser: Deserialize Data
    Serialiser->>Replay: Initialize Replay
    Replay->>QRenderDoc: Provide Frame Data
    QRenderDoc->>User: Display Analysis UI
```

Sources:
- [qrenderdoc/Windows/MainWindow.cpp]()
- [renderdoc/core/core.cpp]()
- [qrenderdoc/Code/CaptureContext.cpp]()

## Supported Platforms and Graphics APIs

RenderDoc supports the following platforms and APIs:

| Platform | Vulkan | D3D11 | D3D12 | OpenGL | OpenGL ES |
|----------|--------|-------|-------|--------|-----------|
| Windows  | ✓      | ✓     | ✓     | ✓      | ✓         |
| Linux    | ✓      | -     | -     | ✓      | ✓         |
| macOS    | -      | -     | -     | -      | -         |
| Android  | ✓      | -     | -     | -      | ✓         |

Sources:
- [CMakeLists.txt]()
- [renderdoc/driver/vulkan/vk_shader_cache.cpp]()
- [README.md:30-40]()

## Conclusion

RenderDoc is a comprehensive graphics debugging tool with a modular architecture that supports multiple graphics APIs and platforms. The system is designed around the capture-replay paradigm, where graphics API calls are intercepted, serialized, and later replayed for analysis. The Qt-based user interface provides rich visualization capabilities for examining textures, buffers, pipeline state, and more.

This overview provides a high-level understanding of RenderDoc's architecture. For more detailed information about specific components, refer to the other pages in this wiki.

---

