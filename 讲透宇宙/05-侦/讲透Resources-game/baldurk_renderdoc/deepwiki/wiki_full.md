# Page: RenderDoc Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qrenderdoc/Windows/Dialogs/LiveCapture.cpp](qrenderdoc/Windows/Dialogs/LiveCapture.cpp)
- [qrenderdoc/Windows/Dialogs/LiveCapture.h](qrenderdoc/Windows/Dialogs/LiveCapture.h)
- [qrenderdoc/Windows/Dialogs/LiveCapture.ui](qrenderdoc/Windows/Dialogs/LiveCapture.ui)
- [renderdoc/api/replay/control_types.h](renderdoc/api/replay/control_types.h)
- [renderdoc/api/replay/data_types.h](renderdoc/api/replay/data_types.h)
- [renderdoc/api/replay/rdcarray.h](renderdoc/api/replay/rdcarray.h)
- [renderdoc/api/replay/rdcflatmap.h](renderdoc/api/replay/rdcflatmap.h)
- [renderdoc/api/replay/rdcpair.h](renderdoc/api/replay/rdcpair.h)
- [renderdoc/api/replay/rdcstr.h](renderdoc/api/replay/rdcstr.h)
- [renderdoc/api/replay/structured_data.h](renderdoc/api/replay/structured_data.h)
- [renderdoc/common/common.cpp](renderdoc/common/common.cpp)
- [renderdoc/common/common.h](renderdoc/common/common.h)
- [renderdoc/common/formatting.h](renderdoc/common/formatting.h)
- [renderdoc/core/core.cpp](renderdoc/core/core.cpp)
- [renderdoc/core/core.h](renderdoc/core/core.h)
- [renderdoc/core/intervals.h](renderdoc/core/intervals.h)
- [renderdoc/core/intervals_tests.cpp](renderdoc/core/intervals_tests.cpp)
- [renderdoc/core/rdcbytetrie.h](renderdoc/core/rdcbytetrie.h)
- [renderdoc/core/target_control.cpp](renderdoc/core/target_control.cpp)
- [renderdoc/driver/d3d12/d3d12_sdk_select.cpp](renderdoc/driver/d3d12/d3d12_sdk_select.cpp)
- [renderdoc/os/os_specific.cpp](renderdoc/os/os_specific.cpp)
- [renderdoc/os/os_specific.h](renderdoc/os/os_specific.h)
- [renderdoc/os/posix/android/android_hook.cpp](renderdoc/os/posix/android/android_hook.cpp)
- [renderdoc/os/posix/android/android_process.cpp](renderdoc/os/posix/android/android_process.cpp)
- [renderdoc/os/posix/android/android_stringio.cpp](renderdoc/os/posix/android/android_stringio.cpp)
- [renderdoc/os/posix/apple/apple_helpers.mm](renderdoc/os/posix/apple/apple_helpers.mm)
- [renderdoc/os/posix/apple/apple_hook.cpp](renderdoc/os/posix/apple/apple_hook.cpp)
- [renderdoc/os/posix/apple/apple_process.cpp](renderdoc/os/posix/apple/apple_process.cpp)
- [renderdoc/os/posix/apple/apple_stringio.cpp](renderdoc/os/posix/apple/apple_stringio.cpp)
- [renderdoc/os/posix/linux/linux_hook.cpp](renderdoc/os/posix/linux/linux_hook.cpp)
- [renderdoc/os/posix/linux/linux_process.cpp](renderdoc/os/posix/linux/linux_process.cpp)
- [renderdoc/os/posix/linux/linux_stringio.cpp](renderdoc/os/posix/linux/linux_stringio.cpp)
- [renderdoc/os/posix/posix_libentry.cpp](renderdoc/os/posix/posix_libentry.cpp)
- [renderdoc/os/posix/posix_process.cpp](renderdoc/os/posix/posix_process.cpp)
- [renderdoc/os/posix/posix_specific.h](renderdoc/os/posix/posix_specific.h)
- [renderdoc/os/posix/posix_stringio.cpp](renderdoc/os/posix/posix_stringio.cpp)
- [renderdoc/os/win32/win32_hook.cpp](renderdoc/os/win32/win32_hook.cpp)
- [renderdoc/os/win32/win32_libentry.cpp](renderdoc/os/win32/win32_libentry.cpp)
- [renderdoc/os/win32/win32_process.cpp](renderdoc/os/win32/win32_process.cpp)
- [renderdoc/os/win32/win32_specific.h](renderdoc/os/win32/win32_specific.h)
- [renderdoc/os/win32/win32_stringio.cpp](renderdoc/os/win32/win32_stringio.cpp)
- [renderdoc/renderdoc.version](renderdoc/renderdoc.version)
- [renderdoc/replay/basic_types_tests.cpp](renderdoc/replay/basic_types_tests.cpp)
- [renderdoc/replay/entry_points.cpp](renderdoc/replay/entry_points.cpp)
- [renderdoc/serialise/codecs/xml_codec.cpp](renderdoc/serialise/codecs/xml_codec.cpp)
- [renderdoc/serialise/rdcfile.cpp](renderdoc/serialise/rdcfile.cpp)
- [renderdoc/serialise/rdcfile.h](renderdoc/serialise/rdcfile.h)
- [renderdoc/serialise/serialiser.cpp](renderdoc/serialise/serialiser.cpp)
- [renderdoc/serialise/serialiser.h](renderdoc/serialise/serialiser.h)
- [renderdoc/serialise/serialiser_tests.cpp](renderdoc/serialise/serialiser_tests.cpp)
- [renderdoc/serialise/streamio.cpp](renderdoc/serialise/streamio.cpp)
- [renderdoc/serialise/streamio.h](renderdoc/serialise/streamio.h)
- [renderdoc/serialise/streamio_tests.cpp](renderdoc/serialise/streamio_tests.cpp)
- [renderdoc/strings/grisu2.cpp](renderdoc/strings/grisu2.cpp)
- [renderdoc/strings/string_utils.cpp](renderdoc/strings/string_utils.cpp)
- [renderdoc/strings/string_utils.h](renderdoc/strings/string_utils.h)
- [renderdoc/strings/utf8printf.cpp](renderdoc/strings/utf8printf.cpp)
- [renderdoccmd/android/wrap.sh](renderdoccmd/android/wrap.sh)

</details>



This page describes the overall architecture of RenderDoc, focusing on the relationships between core systems: API drivers, the replay system, shader debugging, and the user interface. It includes key components such as the core library, resource managers, the serialization framework, and the OS abstraction layer. The page provides detailed mappings between high-level subsystems and their implementing code entities.

For details on specific API drivers, see page [2]. For UI details, see page [5].

---

## High-Level System Topology

RenderDoc is organized as a modular capture-replay-analysis pipeline where:

- Graphics API calls are intercepted via API-specific wrapper drivers.
- Captured data is serialized and stored in a structured format.
- Resources and GPU state are tracked and managed across capture and replay.
- A unified replay interface exposes data for UI and analysis.
- Shader debugging and reflection systems integrate with replay and UI.
- The core library abstracts OS-specific functionality for cross-platform support.

### Core System Relationships and Code Entities

```mermaid
graph TD
    subgraph "Core Library"
        RVulkan["WrappedVulkan\n(renderdoc/driver/vulkan/vk_core.cpp)"]
        RD3D12["WrappedID3D12Device\n(renderdoc/driver/d3d12/d3d12_device.cpp)"]
        ROpenGL["WrappedOpenGL\n(renderdoc/driver/gl/gl_driver.cpp)"]
        RMgr["Resource Managers\n(VulkanResourceManager, D3D12ResourceManager, GLResourceManager)"]
        ReplayIntf["IReplayDriver Interface\n(renderdoc/replay/replay_driver.h)"]
        ReplaySys["Replay Drivers\n(VulkanReplay, D3D12Replay, GLReplay, D3D11Replay)"]
        ShaderDbg["Shader Debuggers\n(SPIRV, DXIL, DXBC)"]
        Serialisation["Serialization Framework\n(WriteSerialiser, ReadSerialiser)"]
        OSAbstraction["OS Abstraction Layer\n(os/os_specific.*)"]
    end

    subgraph "User Interface"
        QtUI["Qt UI Layer\n(qrenderdoc)"]
        PipelineViewer["PipelineStateViewer"]
        BufferViewer["BufferViewer"]
        TextureViewer["TextureViewer"]
        ShaderViewer["ShaderViewer"]
        PixelHistory["PixelHistoryView"]
    end

    RVulkan --> RMgr
    RD3D12 --> RMgr
    ROpenGL --> RMgr

    RVulkan --> ReplayIntf
    RD3D12 --> ReplayIntf
    ROpenGL --> ReplayIntf

    ReplayIntf --> ReplaySys
    ReplayIntf --> ShaderDbg

    ReplayIntf --> PipelineViewer
    ReplayIntf --> BufferViewer
    ReplayIntf --> TextureViewer
    ReplayIntf --> ShaderViewer
    ReplayIntf --> PixelHistory

    ShaderDbg --> ShaderViewer
    ShaderDbg --> PipelineViewer

    QtUI --> PipelineViewer
    QtUI --> BufferViewer
    QtUI --> TextureViewer
    QtUI --> ShaderViewer
    QtUI --> PixelHistory
```

This diagram maps key system components to their main code entities across the repository, clarifying responsibilities and interactions.

Sources: [renderdoc/core/core.cpp:163-232](), [renderdoc/driver/vulkan/vk_core.cpp:163-232](), [renderdoc/driver/d3d12/d3d12_device.cpp:63-83](), [renderdoc/driver/gl/gl_driver.cpp:1-95](), [renderdoc/driver/shaders/spirv/spirv_debug.cpp:1-183](), [renderdoc/serialise/serialiser.cpp:88-162]()

---

## Capture and Replay Workflow

RenderDoc’s core workflow follows these major stages:

1. **Capture**: Injected API wrapper drivers intercept application API calls and capture them.
2. **Serialization**: RenderDoc serializes the API call stream and resource data, storing them in an RDC capture file.
3. **Replay**: The capture file is loaded by a replay driver, which reconstructs and replays GPU state for analysis.
4. **Analysis & UI**: The replay system exposes rich GPU state and resource data to UI viewers and debugging tools.

### Capture-Replay Pipeline Mapping

```mermaid
flowchart TD
    Start["Application Start"] --> Capture{"Capture mode active?"}
    Capture -- Yes --> APIWrap["API Wrappers\n(WrappedVulkan, WrappedID3D12Device, etc.)"]
    APIWrap --> Serialise["Serialization Framework\n(WriteSerialiser, vk_serialise.cpp)"]
    Serialise --> RDCFile["RDC Capture File"]
    
    Capture -- No --> ReplayLoad["Load Capture\n(ReadSerialiser, vk_serialise.cpp)"]
    ReplayLoad --> ReplayDrv["Replay Driver\n(VulkanReplay, D3D12Replay, etc.)"]
    ReplayDrv --> GPState["Rebuild GPU State"]
    GPState --> UI["UI and Analysis Tools"]

    UI --> EventBrowser["Event Browser"]
    UI --> TextureViewer["Texture Viewer"]
    UI --> BufferViewer["Buffer Viewer"]
    UI --> PipelineViewer["Pipeline Viewer"]
    UI --> ShaderDebugger["Shader Debugger"]
```

This diagram shows the flow from application start through capture, serialization, replay, and visualization phases.

Sources: [renderdoc/driver/vulkan/vk_core.cpp:163-232](), [renderdoc/driver/vulkan/vk_serialise.cpp:1-100](), [renderdoc/core/core.cpp:60-137]()

---

## Core Components and Their Code Entities

### Resource Management

RenderDoc manages graphics resources via API-specific resource manager classes:

- `VulkanResourceManager` (Vulkan)
- `D3D12ResourceManager` (D3D12)
- `GLResourceManager` (OpenGL)

Each resource manager maintains mappings between the original resource IDs seen during capture and the live resources allocated during replay. Resource records keep track of the lifecycle, usage, and state of resources during capture and replay.

```mermaid
classDiagram
    class VulkanResourceManager {
        +GetOriginalID(ResourceId)
        +GetLiveID(ResourceId)
        +AddLiveResource(ResourceId, void*)
        +EraseLiveResource(ResourceId)
        +ClearWithoutReleasing()
    }
    class ResourceRecord {
        +ResourceId ResourceId
        +AddChunk()
        +Delete()
    }
    class ResourceId {
        +uint64_t id
    }
    VulkanResourceManager *-- ResourceRecord : manages
    ResourceRecord o-- ResourceId
```

Responsibilities include:

- Tracking resource creation/destruction
- Mapping IDs between capture and replay
- Managing disjoint resource lifetimes
- Supporting resource state serialization

Sources: [renderdoc/driver/vulkan/vk_core.cpp:209-255](), [renderdoc/driver/d3d12/d3d12_device.cpp:63-83](), [renderdoc/driver/gl/gl_driver.cpp:1-95]()

---

### Serialization Framework

Serialization enables capturing the state and API calls as a sequence of chunks for efficient storage and later replay.

Key classes:

- `WriteSerialiser` for writing capture data.
- `ReadSerialiser` for reading and interpreting capture files.
- `RDCFile` represents a capture file container with multiple data sections.
- `SDFile` and `SDChunk` represent structured chunked data within a capture.

```mermaid
classDiagram
    class WriteSerialiser {
        +SerialiseValue()
        +BeginChunk()
        +EndChunk()
        +WriteStructuredFile()
    }
    class ReadSerialiser {
        +Open()
        +ReadChunk()
    }
    class RDCFile {
        +Write()
        +Open()
        +GetStructuredData()
        +Sections
    }
    class SDFile {
        +Chunks
        +AddStructuredChunk()
    }
    WriteSerialiser --> RDCFile : writes to
    RDCFile *-- SDFile : contains
    ReadSerialiser --> RDCFile : reads from
```

The serialization framework supports:

- Versioning and backward compatibility
- Selective chunk metadata recording (timestamps, callstacks)
- Structured data export for analysis or format conversion
- Memory-mapped or streamed reading of capture files

Sources: [renderdoc/serialise/serialiser.cpp:88-162](), [renderdoc/core/core.cpp:60-137](), [renderdoc/serialise/rdcfile.h]()

---

### Replay System and API Abstraction

The replay system lets clients reconstruct GPU state and execute captured commands for inspection and debugging. It is driven by the polymorphic interface `IReplayDriver`.

API-specific replay drivers implement `IReplayDriver`:

- `VulkanReplay` reproduces Vulkan captures.
- `D3D12Replay` for Direct3D 12.
- `GLReplay` for OpenGL.
- `D3D11Replay` for Direct3D 11.

```mermaid
classDiagram
    class IReplayDriver {
        <<interface>>
        +ReplayLog()
        +GetTexture()
        +GetBuffer()
        +GetResources()
        +GetShader()
        +PixelHistory()
        +GetAPIProperties()
    }
    class VulkanReplay {
        +ReplayLog()
        +GetTexture()
        +GetBuffer()
        +GetShader()
    }
    class D3D12Replay {
        +ReplayLog()
        +GetTexture()
        +GetBuffer()
        +GetShader()
    }
    class GLReplay
    class D3D11Replay
    IReplayDriver <|-- VulkanReplay
    IReplayDriver <|-- D3D12Replay
    IReplayDriver <|-- GLReplay
    IReplayDriver <|-- D3D11Replay
```

Responsibilities:

- Load capture files and initialize replay context.
- Rebuild and replay command streams.
- Provide interfaces to query and inspect resources and states.
- Implement API-specific pipeline reconstruction and shader management.
- Support pixel history, counters, and debugging integration.

Sources: [renderdoc/driver/vulkan/vk_replay.cpp:53-87](), [renderdoc/driver/d3d12/d3d12_replay.cpp:340-352](), [renderdoc/driver/gl/gl_replay.cpp:49-67](), [renderdoc/driver/d3d11/d3d11_replay.cpp:55-68]()

---

### Remote Replay and Proxy Architecture

Remote replay allows analysis on a different machine than capture. The core entities enabling this are:

- `ReplayProxy` on client machines converts replay API calls into network messages.
- `RemoteServer` on the target machine receives and dispatches replay requests.
- Remote API replay drivers execute commands on the server side.

```mermaid
graph TD
    subgraph "Client Machine"
        QtUI["Qt UI (qrenderdoc)"]
        ReplayProxy["ReplayProxy\n(core/replay_proxy.cpp)"]
    end
    subgraph "Target Machine"
        RemoteServer["RemoteServer\n(core/target_control.cpp)"]
        ReplayDriver["IReplayDriver (VulkanReplay, D3D12Replay, etc.)"]
        CapturedApp["Application with RenderDoc injection"]
    end

    QtUI <--> ReplayProxy : Commands & Responses
    ReplayProxy <--> RemoteServer : Network Communication
    RemoteServer <--> ReplayDriver : Replay Commands
    ReplayDriver <--> CapturedApp : API Interception & Replay
```

This architecture handles:

- Transparent network serialization of replay commands.
- Seamless replay API usage over the network.
- Capture control and file transfer between host and target machines.

Sources: [renderdoc/core/replay_proxy.cpp:1-108](), [renderdoc/core/target_control.cpp:1-22]()

---

## Resource Tracking and Management

Each GPU resource used during capture is assigned a unique `ResourceId`. Metadata describing the resource's format, dimensions, usage flags, and creation parameters is stored to accurately recreate it during replay.

### Resource Description Data Structures

```mermaid
classDiagram
    class ResourceId {
        +uint64_t id
    }
    class ResourceDescription {
        +ResourceId resourceId
        +string name
        +ResourceType type
        +bool autogeneratedName
    }
    class BufferDescription {
        +uint64_t length
        +BufferCategory creationFlags
        +uint64_t gpuAddress
    }
    class TextureDescription {
        +TextureType type
        +ResourceFormat format
        +uint32_t width
        +uint32_t height
        +uint32_t depth
        +uint32_t mips
        +uint32_t arraysize
        +uint32_t msSamples
        +TextureCategory creationFlags
    }
    ResourceDescription <|-- BufferDescription
    ResourceDescription <|-- TextureDescription
    ResourceDescription o-- ResourceId
```

Key points:

- The resource manager maintains both the metadata and resource usage.
- Resource formats encode component count, type, and other flags.
- Resource lifetimes can be tracked including references by parent and child resources.

Sources: [renderdoc/api/replay/data_types.h:20-120](), [renderdoc/driver/vulkan/vk_replay.cpp:302-405](), [renderdoc/driver/d3d12/d3d12_replay.cpp:414-457]()

---

## Replay System Interface and API Implementations

Replay drivers provide the abstraction layer to play back captured command streams and expose the GPU state.

### Replay Interface Class Diagram

```mermaid
classDiagram
    class IReplayDriver {
        <<interface>>
        +ReplayLog()
        +GetResources()
        +GetTexture(ResourceId)
        +GetBuffer(ResourceId)
        +GetShader(ResourceId)
        +BuildTargetShader()
        +PixelHistory()
        +GetAPIProperties()
    }
    class VulkanReplay
    class D3D12Replay
    class GLReplay
    class D3D11Replay
    IReplayDriver <|-- VulkanReplay
    IReplayDriver <|-- D3D12Replay
    IReplayDriver <|-- GLReplay
    IReplayDriver <|-- D3D11Replay
```

Notable features:

- `ReplayLog` replays the full command list up to a desired draw/event.
- Resource views give access to textures and buffers in replay.
- Pipeline state reconstruction supports API-specific pipeline introspection.
- Interfaces for pixel history and shader debugging integration.

Sources: [renderdoc/driver/vulkan/vk_replay.cpp:307-350](), [renderdoc/driver/d3d12/d3d12_replay.cpp:340-352](), [renderdoc/replay/replay_driver.h:13-218]()

---

## API Abstraction and Integration

Each graphics API is accessed via a "wrapped" driver implementation which intercepts API calls during capture and exposes replay functionality.

### API Wrappers and Replay Integration

```mermaid
classDiagram
    class IReplayDriver {
        <<interface>>
    }
    class RenderDoc {
        +Inst()
        +RegisterMemoryRegion()
        +SetProgress()
    }
    class WrappedVulkan {
        +m_State
        +m_ResourceManager
        +ReplayLog()
    }
    class WrappedID3D12Device {
        +m_State
        +m_ResourceManager
        +ReplayLog()
    }
    class WrappedOpenGL {
        +m_State
        +m_ResourceManager
        +ReplayLog()
    }
    WrappedVulkan --> VulkanReplay
    WrappedID3D12Device --> D3D12Replay
    WrappedOpenGL --> GLReplay
    VulkanReplay ..|> IReplayDriver
    D3D12Replay ..|> IReplayDriver
    GLReplay ..|> IReplayDriver
```

Role of wrappers:

- Implement API interception for calls and resource creation.
- Manage per-API resource managers.
- Provide serialization hooks for state and commands.
- Expose replay interface via `IReplayDriver`.

Sources: [renderdoc/driver/vulkan/vk_core.cpp:163-232](), [renderdoc/driver/d3d12/d3d12_device.cpp:63-83](), [renderdoc/driver/gl/gl_driver.cpp:1-95]()

---

## Serialization and Data Storage

Serialization converts internal state and API calls into a binary stream format that can be stored or transmitted. It uses a chunked storage system with structured metadata.

### Serialization Data Entities

```mermaid
classDiagram
    class WriteSerialiser {
        +BeginChunk()
        +EndChunk()
        +SerialiseValue()
    }
    class ReadSerialiser {
        +Open()
        +ReadChunk()
    }
    class RDCFile {
        +StoreSections()
        +WriteToDisk()
        +LoadFromDisk()
        +StructuredData
    }
    class SDFile {
        +Chunks
        +TypeInfo
    }
    class SDChunk {
        +ChunkID
        +Metadata
        +Children
    }
    WriteSerialiser --> RDCFile : writes chunks
    ReadSerialiser --> RDCFile : reads chunks
    RDCFile *-- SDFile : manages
    SDFile *-- SDChunk : contains
```

Features:

- Detailed chunk metadata including timestamps, callstacks, and durations.
- Supports exporting structured data usable for analysis or other formats.
- Includes facilities to handle versioning and feature variations between capture versions.

Sources: [renderdoc/core/core.cpp:71-194](), [renderdoc/serialise/serialiser.cpp:40-90](), [renderdoc/serialise/rdcfile.h]()

---

## Capture and Replay Process Summary

The table below maps each major stage in the capture-replay process to relevant code components and their responsibilities:

| Stage                    | Key Code Entities                         | Responsibilities                                            |
|--------------------------|-------------------------------------------|-------------------------------------------------------------|
| Capture Initialization   | API Wrappers (e.g. `WrappedVulkan`)       | Hook API calls, initialize state tracking                    |
| Frame Capture            | API Wrappers                              | Track resource creation and API calls                        |
| Serialization            | `WriteSerialiser`, `RDCFile`               | Serialize calls and resource state to the capture file       |
| Capture File Storage     | `RDCFile`, `SDFile`                       | Manage chunked, structured capture file                      |
| Capture Load & Replay    | `IReplayDriver`, `VulkanReplay`, etc.     | Load and replay captured commands                            |
| State Reconstruction    | Replay Drivers                            | Rebuild GPU pipeline and resources for analysis             |
| Analysis and UI          | Qt UI, replay interface                   | Expose GPU state and debugging tools                         |

The process flow involves:

- Application runs with injected RenderDoc API wrappers.
- API calls are intercepted, tracked, and serialized.
- Capture files store the serialized binary data.
- Replay drivers load and reconstruct GPU state from capture files.
- UI tools use replay driver interfaces to visualize and debug frames.

Sources: [renderdoc/core/core.cpp:60-137](), [renderdoc/driver/vulkan/vk_serialise.cpp:1-100](), [renderdoc/driver/vulkan/vk_replay.cpp:53-87](), [renderdoc/core/core.cpp:71-194]()

---

## Remote Replay Architecture

Remote replay supports capturing on one machine and replaying/analyzing on another.

### Remote Replay Sequence Diagram

```mermaid
sequenceDiagram
    participant Client as "ReplayProxy (Client)"
    participant Server as "RemoteServer"
    participant Driver as "IReplayDriver (Remote)"

    Client->>Server: Connect request
    Server-->>Client: Connection established

    Client->>Server: Open capture file
    Server->>Driver: Initialize replay environment
    Driver-->>Server: Initialization complete
    Server-->>Client: Ready for replay commands

    Client->>Server: ReplayLog(eventID)
    Server->>Driver: Execute command replay
    Driver-->>Server: Replay finished
    Server-->>Client: Replay status

    Client->>Server: GetTexture(resourceId)
    Server->>Driver: Fetch texture data
    Driver-->>Server: Texture description
    Server-->>Client: Texture data

    Client->>Server: Close connection
    Server->>Driver: Shutdown replay
```

This enables distributed workflows with:

- Network-transparent replay control.
- Transfer of large capture files.
- Flexible remote analysis.

Sources: [renderdoc/core/replay_proxy.cpp:1-108](), [renderdoc/core/target_control.cpp:1-22]()

---

## Integration with Analysis Tools

The core replay interfaces provide rich APIs for UI and debugging tools to access and visualize captured data.

### Analysis Tool Integration Diagram

```mermaid
graph TD
    subgraph "Core"
        IReplayDriver["IReplayDriver\n(renderdoc/replay/replay_driver.h)"]
    end
    subgraph "Analysis Tools"
        EventBrowser["Event Browser"]
        TextureViewer["Texture Viewer"]
        PipelineStateViewer["Pipeline State Viewer"]
        ShaderViewer["Shader Viewer"]
        BufferViewer["Buffer Viewer"]
        PixelHistoryView["Pixel History View"]
    end

    EventBrowser --> IReplayDriver
    TextureViewer --> IReplayDriver
    PipelineStateViewer --> IReplayDriver
    ShaderViewer --> IReplayDriver
    BufferViewer --> IReplayDriver
    PixelHistoryView --> IReplayDriver
```

Key interface methods:

- `GetResources()`
- `GetTexture()`
- `GetBuffer()`
- `GetShader()`
- `SavePipelineState()`
- `DebugPixel()`
- `GetDisassembly()`

These methods enable tool panels to fetch current pipeline state, resource contents, and debug shaders or pixels interactively.

Sources: [renderdoc/driver/vulkan/vk_replay.cpp:270-732](), [renderdoc/driver/d3d12/d3d12_replay.cpp:389-518](), [renderdoc/replay/replay_driver.h:12-220]()

---

## Resource Management Lifecycle

Resource managers handle the entire lifespan of resources, from creation through usage to destruction.

```mermaid
classDiagram
    class ResourceManager {
        +GetOriginalID(ResourceId)
        +GetLiveID(ResourceId)
        +HasLiveResource(ResourceId)
        +RegisterResource(ResourceId, void*)
        +AddLiveResource(ResourceId, void*)
        +EraseLiveResource(ResourceId)
    }
    class ResourceRecord {
        +ResourceId Id
        +AddChunk(Chunk)
        +AddParent(ResourceRecord)
    }
    class Chunk {
        +ChunkType Type
        +Timestamp
        +byte[] Data
    }

    ResourceManager *-- ResourceRecord : manages
    ResourceRecord *-- Chunk : contains
```

Typical flow:

1. Register newly created resources during capture.
2. Track resource usage and dependencies.
3. Store chunked resource data for serialization.
4. During replay, remap original IDs to live GPU objects.
5. Clean up unused resources as needed.

Sources: [renderdoc/driver/vulkan/vk_core.cpp:209-255](), [renderdoc/driver/vulkan/vk_replay.cpp:270-281](), [renderdoc/core/core.cpp:90-137]()

---

## Conclusion

RenderDoc’s core architecture provides a flexible, extensible foundation for graphics debugging and analysis by:

- Structuring the system around API-specific wrapper drivers and replay drivers.
- Employing a robust chunk- and structured-based serialization system.
- Managing complex GPU resource lifecycles comprehensively.
- Abstracting OS dependencies to support multiple platforms.
- Supporting remote capture and replay over networks.
- Exposing rich replay APIs for UI tools and debugging workflows.

This design enables deep insights into graphics applications across multiple APIs and hardware platforms with a unified and integrated environment.

Sources: [renderdoc/core/core.cpp:1-138](), [renderdoc/replay/replay_driver.h:1-218](), [renderdoc/driver/vulkan/vk_replay.cpp:1-213]()

---

# References

- [renderdoc/core/core.cpp]()
- [renderdoc/serialise/serialiser.cpp]()
- [renderdoc/serialise/serialiser.h]()
- [renderdoc/driver/vulkan/vk_core.cpp]()
- [renderdoc/driver/vulkan/vk_replay.cpp]()
- [renderdoc/driver/d3d12/d3d12_device.cpp]()
- [renderdoc/driver/d3d12/d3d12_replay.cpp]()
- [renderdoc/driver/gl/gl_driver.cpp]()
- [renderdoc/driver/gl/gl_replay.cpp]()
- [renderdoc/replay/replay_driver.h]()
- [renderdoc/core/replay_proxy.cpp]()
- [renderdoc/core/target_control.cpp]()
- [renderdoc/api/replay/data_types.h]()
- [renderdoc/api/replay/structured_data.h]()
- [renderdoc/driver/shaders/spirv/spirv_debug.cpp]()
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp]()

---

# Page: Command-line Interface

# Command-line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qrenderdoc/Code/qrenderdoc.cpp](qrenderdoc/Code/qrenderdoc.cpp)
- [qrenderdoc/Windows/Dialogs/UpdateDialog.cpp](qrenderdoc/Windows/Dialogs/UpdateDialog.cpp)
- [qrenderdoc/Windows/Dialogs/UpdateDialog.h](qrenderdoc/Windows/Dialogs/UpdateDialog.h)
- [renderdoc/3rdparty/miniz/miniz.c](renderdoc/3rdparty/miniz/miniz.c)
- [renderdoc/3rdparty/miniz/miniz.h](renderdoc/3rdparty/miniz/miniz.h)
- [renderdoc/common/common.cpp](renderdoc/common/common.cpp)
- [renderdoc/common/common.h](renderdoc/common/common.h)
- [renderdoc/core/crash_handler.h](renderdoc/core/crash_handler.h)
- [renderdoc/os/os_specific.h](renderdoc/os/os_specific.h)
- [renderdoc/os/posix/android/android_stringio.cpp](renderdoc/os/posix/android/android_stringio.cpp)
- [renderdoc/os/posix/apple/apple_helpers.mm](renderdoc/os/posix/apple/apple_helpers.mm)
- [renderdoc/os/posix/apple/apple_stringio.cpp](renderdoc/os/posix/apple/apple_stringio.cpp)
- [renderdoc/os/posix/linux/linux_stringio.cpp](renderdoc/os/posix/linux/linux_stringio.cpp)
- [renderdoc/os/posix/posix_specific.h](renderdoc/os/posix/posix_specific.h)
- [renderdoc/os/posix/posix_stringio.cpp](renderdoc/os/posix/posix_stringio.cpp)
- [renderdoc/os/win32/win32_specific.h](renderdoc/os/win32/win32_specific.h)
- [renderdoc/os/win32/win32_stringio.cpp](renderdoc/os/win32/win32_stringio.cpp)
- [renderdoc/replay/entry_points.cpp](renderdoc/replay/entry_points.cpp)
- [renderdoccmd/apple/cocoa_window.mm](renderdoccmd/apple/cocoa_window.mm)
- [renderdoccmd/renderdoccmd.cpp](renderdoccmd/renderdoccmd.cpp)
- [renderdoccmd/renderdoccmd.h](renderdoccmd/renderdoccmd.h)
- [renderdoccmd/renderdoccmd_android.cpp](renderdoccmd/renderdoccmd_android.cpp)
- [renderdoccmd/renderdoccmd_apple.cpp](renderdoccmd/renderdoccmd_apple.cpp)
- [renderdoccmd/renderdoccmd_linux.cpp](renderdoccmd/renderdoccmd_linux.cpp)
- [renderdoccmd/renderdoccmd_win32.cpp](renderdoccmd/renderdoccmd_win32.cpp)

</details>



This page documents the `renderdoccmd` command-line tool, which provides access to various RenderDoc functionality without using the graphical interface. The command-line tool enables capturing applications, managing and replaying captures, generating thumbnails, setting up remote connections, and more.

For information about the graphical user interface, see [User Interface](#5).

## Overview

The `renderdoccmd` tool is a versatile command-line utility that interfaces with the core RenderDoc library to provide functionality for capturing, replaying, and analyzing graphics API calls. It enables workflow automation, headless operation, and integration with other tools and scripts.

```mermaid
graph TD
    subgraph "Command Line Interface"
        renderdoccmd["renderdoccmd"]
    end

    subgraph "RenderDoc Core"
        RDCore["RenderDoc Library"]
        API["RenderDoc API"]
    end

    subgraph "Graphics Applications"
        App["Target Application"]
    end

    subgraph "Capture Files"
        RDC["Capture (.rdc files)"]
    end

    renderdoccmd -->|"interfaces with"| API
    API -->|"part of"| RDCore
    renderdoccmd -->|"captures"| App
    App -->|"generates"| RDC
    renderdoccmd -->|"analyzes"| RDC
    renderdoccmd -->|"replays"| RDC
    renderdoccmd -->|"generates\nthumbnails"| RDC
```
Sources: [renderdoccmd/renderdoccmd.cpp](). [renderdoccmd/renderdoccmd.h]().

## Command Structure

The `renderdoccmd` utility follows a command-based structure where the first argument specifies the operation to perform, followed by command-specific options.

```
renderdoccmd <command> [command_options]
```

Available commands include:

| Command | Description |
|---------|-------------|
| `version` | Displays version information |
| `help` | Shows help information for commands |
| `capture` | Launches the given executable to capture. |
| `replay` | Replays a capture file |
| `thumbs` | Generates thumbnails for capture files |
| `remoteserver` | Runs a remote server for remote captures |
| `targetcontrol` | Controls a running instance of RenderDoc |

Platform-specific commands:
- `android` - Android-specific functionality
- `package` - Packaging functionality

Sources: [renderdoccmd/renderdoccmd.cpp:130-420]().

## Basic Commands

### Version Command

Displays the version information of the RenderDoc installation.

```
renderdoccmd version
```
The `VersionCommand` class handles this. It prints the `renderdoccmd` version, architecture (x64/x86), commit hash, and distribution information if available.
Sources: [renderdoccmd/renderdoccmd.cpp:130-143]().

### Help Command

Displays general help or help for a specific command.

```
renderdoccmd help [command]
```
The `HelpCommand` class is responsible for this. It calls `command_usage()` to print the usage information.
Sources: [renderdoccmd/renderdoccmd.cpp:144-158]().

## Capture Commands

### Capture Command

Launches an application and captures its rendering.

```
renderdoccmd capture [options] <app_executable> [app_parameters...]
```
The `CaptureCommand` class implements this functionality. It parses the executable path, working directory, and command-line arguments. It then uses `Process::LaunchAndInjectIntoProcess` to start the target application with RenderDoc injection.
Sources: [renderdoccmd/renderdoccmd.cpp:419-575](), [renderdoccmd/renderdoccmd_win32.cpp:157-232](), [renderdoccmd/renderdoccmd_linux.cpp:248-307]().

Common options:

| Option | Description |
|--------|-------------|
| `--working-dir` | Sets the working directory for the application |
| `--capture-file` | Specifies the output capture file path |
| `--wait-for-exit` | Waits for the application to exit |
| `--inject-delay` | Delays injection by a specified number of seconds |
| `--num-frames` | Number of frames to capture (default: 1) |

### Target Control Command

Controls an existing RenderDoc-injected application identified by its target control ID.

```
renderdoccmd targetcontrol [options] <target_control_id>
```
The `TargetControlCommand` class handles communication with a running injected application. It can list active connections, force a capture, and specify where to save the capture.
Sources: [renderdoccmd/renderdoccmd.cpp:576-662]().

Options:

| Option | Description |
|--------|-------------|
| `--list` | Lists available target control connections |
| `--force-cap` | Forces a capture |
| `--cap-file` | Specifies the capture file name |
| `--save-dir` | Specifies directory to save captures in |

## Replay Commands

### Replay Command

Opens and replays a capture file.

```
renderdoccmd replay [options] <capture_file.rdc>
```
The `ReplayCommand` class is responsible for loading and replaying `.rdc` capture files. It can display the replay in a window or perform headless operations. The `DisplayRendererPreview` function [renderdoccmd/renderdoccmd.cpp:73-125]() is used to show the rendered output in a window, which is implemented differently per platform (e.g., `DisplayRendererPreview` in [renderdoccmd/renderdoccmd_win32.cpp:190-239]() for Win32).
Sources: [renderdoccmd/renderdoccmd.cpp:663-867]().

Options:

| Option | Description |
|--------|-------------|
| `--width` | Width of replay window (default: 1280) |
| `--height` | Height of replay window (default: 720) |
| `--max-frames` | Maximum number of frames to display in viewer |
| `--proxy-api` | Force a particular API for replay (useful for remote replay) |
| `--gpu` | Replay on specific GPU device |

## Remote Functionality

### Remote Server Command

Starts a remote server for handling remote captures or replays.

```
renderdoccmd remoteserver [options]
```
The `RemoteServerCommand` class sets up a server that listens for incoming connections from RenderDoc UI or other `renderdoccmd` instances. It uses `Network::CreateServerSocket` to establish the listening socket. The `Daemonise()` function [renderdoccmd/renderdoccmd_win32.cpp:130]() or [renderdoccmd/renderdoccmd_android.cpp:70]() is called to detach the process from the console on some platforms.
Sources: [renderdoccmd/renderdoccmd.cpp:868-927]().

Options:

| Option | Description |
|--------|-------------|
| `--host` | Address to listen on (default: localhost) |
| `--port` | Port to listen on (default: 39900) |
| `--daemon` | Run as a background process |
| `--autostart` | Automatically start server on system boot |

## Thumbnail Generation

### Thumbs Command

Generates thumbnails for capture files.

```
renderdoccmd thumbs [options] <capture_file.rdc>
```
The `ThumbsCommand` class loads a capture file, renders a specific frame, and saves it as an image. It uses `IReplayController::CreateOutput` to render the frame and `IReplayOutput::Get = Thumbnail` to retrieve the thumbnail data.
Sources: [renderdoccmd/renderdoccmd.cpp:928-1019]().

Options:

| Option | Description |
|--------|-------------|
| `--out` | Output filename for the thumbnail |
| `--format` | Output format (jpg, png, bmp) |
| `--width` | Thumbnail width |
| `--height` | Thumbnail height |
| `--max-frames` | Maximum number of frames to check |

## Platform-Specific Commands

```mermaid
graph TD
    subgraph "Platform Specific Commands"
        renderdoccmd["renderdoccmd"]
        android["android command"]
        package["package command"]
    end

    subgraph "Android Functionality"
        apk["Android APK"]
        activity["Android Activity"]
        package_name["Package Name"]
    end

    android_app_glue["android_native_app_glue"]
    android_log["__android_log_print"]

    renderdoccmd -->|"has"| android
    renderdoccmd -->|"has"| package
    android -->|"manages"| apk
    android -->|"launches"| activity
    android -->|"identifies by"| package_name
    android -->|"uses"| android_app_glue
    android -->|"logs via"| android_log
```
Sources: [renderdoccmd/renderdoccmd_android.cpp:36-39]().

### Android Command

Manages Android-specific functionality for capturing Android applications.

```
renderdoccmd android [command] [options]
```
The `AndroidCommand` class provides subcommands for interacting with Android devices. This includes listing packages and activities, installing the RenderDoc APK, and launching applications for capture. The Android implementation uses `android_native_app_glue` for application lifecycle management and `__android_log_print` for logging.
Sources: [renderdoccmd/renderdoccmd_android.cpp:175-550]().

Available subcommands:

| Subcommand | Description |
|------------|-------------|
| `packages` | Lists installed packages |
| `activities` | Lists activities in a package |
| `connect` | Connects to a device |
| `install` | Installs RenderDoc APK |
| `ping` | Pings connected devices |

### Package Command

Manages RenderDoc packaging and installation.

```
renderdoccmd package [options]
```
The `PackageCommand` class handles operations related to RenderDoc's packaging, which can vary significantly between platforms.
Sources: [renderdoccmd/renderdoccmd.cpp:1215-1270]().

Options vary by platform.

## Implementation Details

The command-line interface is implemented using a modular approach with a common base class for commands.

```mermaid
classDiagram
    class Command {
        <<interface>>
        +AddOptions(parser)
        +Description()
        +IsInternalOnly()
        +IsCaptureCommand()
        +Parse(parser, environment)
        +Execute(options)
    }
    
    Command <|-- VersionCommand
    Command <|-- HelpCommand
    Command <|-- CaptureCommand
    Command <|-- ReplayCommand
    Command <|-- ThumbsCommand
    Command <|-- RemoteServerCommand
    Command <|-- TargetControlCommand
    Command <|-- AndroidCommand
    Command <|-- PackageCommand
```
Each command implements:

1.  `AddOptions()` - Registers command-line options.
2.  `Description()` - Provides command description.
3.  `Parse()` - Parses command-line options.
4.  `Execute()` - Performs the command's operations.

The `renderdoccmd` main function [renderdoccmd/renderdoccmd.cpp:1300-1300]() parses the initial command and then dispatches to the appropriate `Command` subclass.
Sources: [renderdoccmd/renderdoccmd.cpp:143-400]().

## Building renderdoccmd

The `renderdoccmd` tool is built as part of the RenderDoc build process. The build configuration is handled by CMake.

On Linux and macOS, it's built as an executable:

```cmake
add_executable(renderdoccmd ${sources})
```

On Android, it's built as a shared library (part of the APK):

```cmake
add_library(renderdoccmd SHARED ${sources})
```
Sources: [renderdoccmd/CMakeLists.txt:73-92]().

## Environment Variables

The command-line interface respects several environment variables that can modify its behavior:

| Variable | Description |
|----------|-------------|
| `RENDERDOC_CAPALTBIT` | Alternate capture hotkey bit (Ctrl vs. Alt). This is checked by `Keyboard::GetKeyState` [renderdoc/os/win32/win32_stringio.cpp:141]() and similar platform-specific implementations. |
| `RENDERDOC_DEBUG_LOG_FILE` | Redirects debug log output to a file. This is used in `FileIO::GetDefaultFiles` [renderdoc/os/posix/android/android_stringio.cpp:238]() and other platform-specific `FileIO` implementations. |
| `RENDERDOC_TEMP` | Alternative path for temporary files. Used by `FileIO::GetDefaultFiles` [renderdoc/os/posix/android/android_stringio.cpp:233](). |
| `RENDERDOC_DISABLE_API_{...}` | Disables specific graphics APIs. These are typically checked during library initialization. |
| `QT_QPA_PLATFORM` | On Linux, if not set or empty, `renderdoccmd` forces it to "xcb" to ensure compatibility on Wayland. This is handled in `qrenderdoc.cpp` [qrenderdoc/Code/qrenderdoc.cpp:203-211](). |

Sources: [renderdoc/os/win32/win32_stringio.cpp:141](), [renderdoc/os/posix/android/android_stringio.cpp:233-238](), [qrenderdoc/Code/qrenderdoc.cpp:203-211]().

## Practical Workflows

### Basic Capture Workflow

1.  Capture an application:
    ```
    renderdoccmd capture --capture-file output.rdc my_application.exe
    ```

2.  Replay the capture:
    ```
    renderdoccmd replay output.rdc
    ```

### Remote Capture Workflow

1.  Start remote server on the target machine:
    ```
    renderdoccmd remoteserver --host 0.0.0.0
    ```

2.  Capture from a controlling machine:
    ```
    renderdoccmd targetcontrol --list
    renderdoccmd targetcontrol --force-cap <target_id>
    ```

3.  Replay the capture:
    ```
    renderdoccmd replay --proxy-api gl capture.rdc
    ```

### Android Capture Workflow

1.  Install RenderDoc APK:
    ```
    renderdoccmd android install
    ```

2.  List packages and activities:
    ```
    renderdoccmd android packages
    renderdoccmd android activities com.example.app
    ```

3.  Launch and capture:
    ```
    renderdoccmd android launch --package com.example.app --activity MainActivity
    ```
Sources: [renderdoccmd/renderdoccmd.cpp:200-400](), [renderdoccmd/renderdoccmd_android.cpp:175-550]().

## Integration with Scripting

The command-line interface can be integrated with scripts for automation. For example, a batch script to capture and generate thumbnails for multiple applications:

```bash
#!/bin/bash
for app in app1 app2 app3; do
    renderdoccmd capture --capture-file ${app}.rdc --num-frames 10 ${app}.exe
    renderdoccmd thumbs --out ${app}.jpg ${app}.rdc
done
```

## Conclusion

The `renderdoccmd` tool provides comprehensive command-line access to RenderDoc's functionality, enabling automation of graphics debugging workflows. It supports capturing applications on multiple platforms, replaying captures, managing remote connections, and more. This makes it a powerful tool for integrating RenderDoc into automated testing and continuous integration pipelines.

---

# Page: Graphics API Drivers

# Graphics API Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderdoc/data/glsl_shaders.cpp](renderdoc/data/glsl_shaders.cpp)
- [renderdoc/data/glsl_shaders.h](renderdoc/data/glsl_shaders.h)
- [renderdoc/driver/d3d11/d3d11_common.cpp](renderdoc/driver/d3d11/d3d11_common.cpp)
- [renderdoc/driver/d3d11/d3d11_context.cpp](renderdoc/driver/d3d11/d3d11_context.cpp)
- [renderdoc/driver/d3d11/d3d11_context.h](renderdoc/driver/d3d11/d3d11_context.h)
- [renderdoc/driver/d3d11/d3d11_context1_wrap.cpp](renderdoc/driver/d3d11/d3d11_context1_wrap.cpp)
- [renderdoc/driver/d3d11/d3d11_context_wrap.cpp](renderdoc/driver/d3d11/d3d11_context_wrap.cpp)
- [renderdoc/driver/d3d11/d3d11_device.cpp](renderdoc/driver/d3d11/d3d11_device.cpp)
- [renderdoc/driver/d3d11/d3d11_device.h](renderdoc/driver/d3d11/d3d11_device.h)
- [renderdoc/driver/d3d11/d3d11_device1_wrap.cpp](renderdoc/driver/d3d11/d3d11_device1_wrap.cpp)
- [renderdoc/driver/d3d11/d3d11_device3_wrap.cpp](renderdoc/driver/d3d11/d3d11_device3_wrap.cpp)
- [renderdoc/driver/d3d11/d3d11_device_wrap.cpp](renderdoc/driver/d3d11/d3d11_device_wrap.cpp)
- [renderdoc/driver/d3d11/d3d11_initstate.cpp](renderdoc/driver/d3d11/d3d11_initstate.cpp)
- [renderdoc/driver/d3d11/d3d11_manager.cpp](renderdoc/driver/d3d11/d3d11_manager.cpp)
- [renderdoc/driver/d3d11/d3d11_manager.h](renderdoc/driver/d3d11/d3d11_manager.h)
- [renderdoc/driver/d3d11/d3d11_resources.cpp](renderdoc/driver/d3d11/d3d11_resources.cpp)
- [renderdoc/driver/d3d11/d3d11_resources.h](renderdoc/driver/d3d11/d3d11_resources.h)
- [renderdoc/driver/d3d12/d3d12_command_list.h](renderdoc/driver/d3d12/d3d12_command_list.h)
- [renderdoc/driver/d3d12/d3d12_command_list1_wrap.cpp](renderdoc/driver/d3d12/d3d12_command_list1_wrap.cpp)
- [renderdoc/driver/d3d12/d3d12_command_list4_wrap.cpp](renderdoc/driver/d3d12/d3d12_command_list4_wrap.cpp)
- [renderdoc/driver/d3d12/d3d12_command_list7_wrap.cpp](renderdoc/driver/d3d12/d3d12_command_list7_wrap.cpp)
- [renderdoc/driver/d3d12/d3d12_command_list_wrap.cpp](renderdoc/driver/d3d12/d3d12_command_list_wrap.cpp)
- [renderdoc/driver/d3d12/d3d12_command_queue.h](renderdoc/driver/d3d12/d3d12_command_queue.h)
- [renderdoc/driver/d3d12/d3d12_command_queue_wrap.cpp](renderdoc/driver/d3d12/d3d12_command_queue_wrap.cpp)
- [renderdoc/driver/d3d12/d3d12_commands.cpp](renderdoc/driver/d3d12/d3d12_commands.cpp)
- [renderdoc/driver/d3d12/d3d12_commands.h](renderdoc/driver/d3d12/d3d12_commands.h)
- [renderdoc/driver/d3d12/d3d12_common.cpp](renderdoc/driver/d3d12/d3d12_common.cpp)
- [renderdoc/driver/d3d12/d3d12_common.h](renderdoc/driver/d3d12/d3d12_common.h)
- [renderdoc/driver/d3d12/d3d12_device.cpp](renderdoc/driver/d3d12/d3d12_device.cpp)
- [renderdoc/driver/d3d12/d3d12_device.h](renderdoc/driver/d3d12/d3d12_device.h)
- [renderdoc/driver/d3d12/d3d12_device_wrap.cpp](renderdoc/driver/d3d12/d3d12_device_wrap.cpp)
- [renderdoc/driver/d3d12/d3d12_initstate.cpp](renderdoc/driver/d3d12/d3d12_initstate.cpp)
- [renderdoc/driver/d3d12/d3d12_manager.cpp](renderdoc/driver/d3d12/d3d12_manager.cpp)
- [renderdoc/driver/d3d12/d3d12_manager.h](renderdoc/driver/d3d12/d3d12_manager.h)
- [renderdoc/driver/d3d12/d3d12_resources.cpp](renderdoc/driver/d3d12/d3d12_resources.cpp)
- [renderdoc/driver/d3d12/d3d12_resources.h](renderdoc/driver/d3d12/d3d12_resources.h)
- [renderdoc/driver/d3d12/d3d12_serialise.cpp](renderdoc/driver/d3d12/d3d12_serialise.cpp)
- [renderdoc/driver/d3d12/d3d12_stringise.cpp](renderdoc/driver/d3d12/d3d12_stringise.cpp)
- [renderdoc/driver/gl/gl_common.cpp](renderdoc/driver/gl/gl_common.cpp)
- [renderdoc/driver/gl/gl_common.h](renderdoc/driver/gl/gl_common.h)
- [renderdoc/driver/gl/gl_driver.cpp](renderdoc/driver/gl/gl_driver.cpp)
- [renderdoc/driver/gl/gl_driver.h](renderdoc/driver/gl/gl_driver.h)
- [renderdoc/driver/gl/gl_initstate.cpp](renderdoc/driver/gl/gl_initstate.cpp)
- [renderdoc/driver/gl/gl_manager.cpp](renderdoc/driver/gl/gl_manager.cpp)
- [renderdoc/driver/gl/gl_manager.h](renderdoc/driver/gl/gl_manager.h)
- [renderdoc/driver/gl/gl_renderstate.cpp](renderdoc/driver/gl/gl_renderstate.cpp)
- [renderdoc/driver/gl/gl_renderstate.h](renderdoc/driver/gl/gl_renderstate.h)
- [renderdoc/driver/gl/gl_resources.cpp](renderdoc/driver/gl/gl_resources.cpp)
- [renderdoc/driver/gl/gl_resources.h](renderdoc/driver/gl/gl_resources.h)
- [renderdoc/driver/gl/gl_shader_refl.cpp](renderdoc/driver/gl/gl_shader_refl.cpp)
- [renderdoc/driver/gl/wrappers/gl_buffer_funcs.cpp](renderdoc/driver/gl/wrappers/gl_buffer_funcs.cpp)
- [renderdoc/driver/gl/wrappers/gl_debug_funcs.cpp](renderdoc/driver/gl/wrappers/gl_debug_funcs.cpp)
- [renderdoc/driver/gl/wrappers/gl_draw_funcs.cpp](renderdoc/driver/gl/wrappers/gl_draw_funcs.cpp)
- [renderdoc/driver/gl/wrappers/gl_emulated.cpp](renderdoc/driver/gl/wrappers/gl_emulated.cpp)
- [renderdoc/driver/gl/wrappers/gl_framebuffer_funcs.cpp](renderdoc/driver/gl/wrappers/gl_framebuffer_funcs.cpp)
- [renderdoc/driver/gl/wrappers/gl_interop_funcs.cpp](renderdoc/driver/gl/wrappers/gl_interop_funcs.cpp)
- [renderdoc/driver/gl/wrappers/gl_query_funcs.cpp](renderdoc/driver/gl/wrappers/gl_query_funcs.cpp)
- [renderdoc/driver/gl/wrappers/gl_sampler_funcs.cpp](renderdoc/driver/gl/wrappers/gl_sampler_funcs.cpp)
- [renderdoc/driver/gl/wrappers/gl_shader_funcs.cpp](renderdoc/driver/gl/wrappers/gl_shader_funcs.cpp)
- [renderdoc/driver/gl/wrappers/gl_texture_funcs.cpp](renderdoc/driver/gl/wrappers/gl_texture_funcs.cpp)
- [renderdoc/driver/metal/CMakeLists.txt](renderdoc/driver/metal/CMakeLists.txt)
- [renderdoc/driver/metal/metal_common.h](renderdoc/driver/metal/metal_common.h)
- [renderdoc/driver/metal/metal_core.cpp](renderdoc/driver/metal/metal_core.cpp)
- [renderdoc/driver/metal/metal_device.cpp](renderdoc/driver/metal/metal_device.cpp)
- [renderdoc/driver/metal/metal_device.h](renderdoc/driver/metal/metal_device.h)
- [renderdoc/driver/metal/metal_device_bridge.mm](renderdoc/driver/metal/metal_device_bridge.mm)
- [renderdoc/driver/metal/metal_resources.cpp](renderdoc/driver/metal/metal_resources.cpp)
- [renderdoc/driver/metal/metal_resources.h](renderdoc/driver/metal/metal_resources.h)
- [renderdoc/driver/metal/metal_serialise.cpp](renderdoc/driver/metal/metal_serialise.cpp)
- [renderdoc/driver/metal/metal_stringise.cpp](renderdoc/driver/metal/metal_stringise.cpp)
- [renderdoc/driver/metal/metal_types.cpp](renderdoc/driver/metal/metal_types.cpp)
- [renderdoc/driver/metal/metal_types.h](renderdoc/driver/metal/metal_types.h)
- [renderdoc/driver/metal/metal_types_bridge.h](renderdoc/driver/metal/metal_types_bridge.h)
- [renderdoc/driver/vulkan/extension_support.md](renderdoc/driver/vulkan/extension_support.md)
- [renderdoc/driver/vulkan/vk_common.h](renderdoc/driver/vulkan/vk_common.h)
- [renderdoc/driver/vulkan/vk_core.cpp](renderdoc/driver/vulkan/vk_core.cpp)
- [renderdoc/driver/vulkan/vk_core.h](renderdoc/driver/vulkan/vk_core.h)
- [renderdoc/driver/vulkan/vk_hookset_defs.h](renderdoc/driver/vulkan/vk_hookset_defs.h)
- [renderdoc/driver/vulkan/vk_next_chains.cpp](renderdoc/driver/vulkan/vk_next_chains.cpp)
- [renderdoc/driver/vulkan/vk_serialise.cpp](renderdoc/driver/vulkan/vk_serialise.cpp)
- [renderdoc/driver/vulkan/vk_state.cpp](renderdoc/driver/vulkan/vk_state.cpp)
- [renderdoc/driver/vulkan/vk_state.h](renderdoc/driver/vulkan/vk_state.h)
- [renderdoc/driver/vulkan/vk_stringise.cpp](renderdoc/driver/vulkan/vk_stringise.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_get_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_get_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_misc_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_misc_funcs.cpp)

</details>



This page provides an overview of RenderDoc's graphics API driver subsystems. These drivers are responsible for intercepting, capturing, and serializing graphics API calls from applications, enabling later analysis and replay. The drivers form the foundation of RenderDoc's capture and replay pipeline, acting as a layer between the application and the native graphics API.

For details on how captured data is replayed and visualized, see page [4] (Replay System).

---

## System Overview

RenderDoc supports multiple graphics APIs by implementing a dedicated driver for each supported API. Each driver wraps the native API, intercepts calls, and tracks resources, commands, and state for capture and replay.

### Diagram: High-Level System Topology

```mermaid
graph TD
    subgraph "Application"
        App["User Application"]
    end

    subgraph "RenderDoc"
        VK["WrappedVulkan"]
        D3D12["WrappedID3D12Device"]
        GL["WrappedOpenGL"]
        RM["Resource Managers"]
        REPLAY["IReplayDriver"]
        SHADERDBG["Shader Debuggers"]
    end

    subgraph "Native Graphics API"
        NativeAPI["Graphics Hardware Drivers"]
    end

    App --> VK
    App --> D3D12
    App --> GL
    VK --> NativeAPI
    D3D12 --> NativeAPI
    GL --> NativeAPI
    VK --> RM
    D3D12 --> RM
    GL --> RM
    VK --> REPLAY
    D3D12 --> REPLAY
    GL --> REPLAY
    REPLAY --> SHADERDBG
```

Sources: [renderdoc/driver/vulkan/vk_core.h:313-565](), [renderdoc/driver/d3d12/d3d12_device.h:551-586](), [renderdoc/driver/gl/gl_driver.h:38-45]()

## Common Driver Architecture

All RenderDoc API drivers follow a similar architectural pattern, regardless of the underlying graphics API.

### Diagram: Core Driver Class Relationships

```mermaid
classDiagram
    class WrappedVulkan {
        +VulkanResourceManager* m_ResourceManager
        +VulkanReplay* m_Replay
        +CaptureState m_State
        +SDFile* m_StructuredFile
        +VulkanActionCallback* m_ActionCallback
        +SerialiseState()
        +InterceptAPICalls()
    }
    class WrappedID3D12Device {
        +D3D12ResourceManager* m_ResourceManager
        +D3D12Replay* m_Replay
        +CaptureState m_State
        +SDFile* m_StructuredFile
        +D3D12ActionCallback* m_ActionCallback
        +SerialiseState()
        +InterceptAPICalls()
    }
    class WrappedOpenGL {
        +GLResourceManager* m_ResourceManager
        +GLReplay* m_Replay
        +GLActionCallback* m_ActionCallback
        +SerialiseState()
        +InterceptAPICalls()
    }
    class ResourceManager {
        +WrapResource()
        +AddLiveResource()
        +GetResourceDesc()
        +MarkResourceFrameReferenced()
    }
    class IReplayDriver {
        +CreateDevice()
        +ReplayLog()
        +PickPixel()
        +GetBufferData()
        +GetTextureData()
    }

    WrappedVulkan --> ResourceManager : manages
    WrappedVulkan --> IReplayDriver : uses
    WrappedID3D12Device --> ResourceManager : manages
    WrappedID3D12Device --> IReplayDriver : uses
    WrappedOpenGL --> ResourceManager : manages
    WrappedOpenGL --> IReplayDriver : uses
```

Sources: [renderdoc/driver/vulkan/vk_core.h:313-394](), [renderdoc/driver/d3d12/d3d12_device.h:551-586](), [renderdoc/driver/gl/gl_driver.h:38-45]()

### Key Components

| Component | Description |
|---|---|
| Wrapped API Objects | All API objects (devices, resources, command buffers) are wrapped for tracking and interception. |
| Resource Manager | Tracks all resources created and used during capture and replay. |
| State Tracking | Maintains current graphics state for accurate capture and replay. |
| Serialization | Records API calls and resource data for later replay. |
| Replay System Interface | Provides API for replaying captured commands and extracting analysis data. |

Sources: [renderdoc/driver/vulkan/vk_core.h:313-394](), [renderdoc/driver/d3d12/d3d12_device.h:551-586](), [renderdoc/driver/gl/gl_driver.h:38-45]()

## Vulkan Driver

The Vulkan driver is responsible for intercepting and capturing Vulkan API calls, tracking resources, and managing state for accurate capture and replay. It is implemented primarily in the `WrappedVulkan` class. For detailed information, see [Vulkan Driver](#2.1).

### Diagram: Vulkan Driver Core Entities

```mermaid
classDiagram
    class WrappedVulkan {
        +VkInstance m_Instance
        +VkPhysicalDevice m_PhysicalDevice
        +VkDevice m_Device
        +VkQueue m_Queue
        +uint32_t m_QueueFamilyIdx
        +VulkanResourceManager* m_ResourceManager
        +VulkanReplay* m_Replay
        +VulkanDebugManager* m_DebugManager
        +VulkanShaderCache* m_ShaderCache
        +CaptureState m_State
        +GetNextCmd()
        +SubmitCmds()
        +FlushQ()
    }
    class VulkanResourceManager {
        +AddLiveResource()
        +RemoveResource()
        +GetResourceDesc()
        +MarkResourceFrameReferenced()
    }
    class VulkanReplay {
        +CreateDevice()
        +ReplayLog()
        +GetOutputWindowData()
        +PickPixel()
        +GetBufferData()
        +GetTextureData()
    }
    WrappedVulkan --> VulkanResourceManager : manages
    WrappedVulkan --> VulkanReplay : uses
    WrappedVulkan --> VulkanDebugManager : uses
    WrappedVulkan --> VulkanShaderCache : manages
```

Sources: [renderdoc/driver/vulkan/vk_core.h:313-565](), [renderdoc/driver/vulkan/vk_core.cpp:163-232]()

### Initialization and Instance/Device Creation

The Vulkan driver initializes in two main phases:

1.  **Instance Creation**: Intercepts `vkCreateInstance` to hook into the Vulkan API and enumerate supported extensions and layers.
2.  **Device Creation**: Intercepts `vkCreateDevice` to hook into device-specific functionality and set up command queues.

During initialization, the driver records device capabilities and establishes command queues for internal operations. For details, see [Vulkan Driver](#2.1).

Sources: [renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp:217-571]()

### Command Buffer Management

The Vulkan driver manages command buffers for both capturing application commands and executing internal operations.

#### Diagram: Vulkan Command Buffer Lifecycle

```mermaid
graph TD
    "GetNextCmd()" --> "m_InternalCmds.pendingcmds"
    "m_InternalCmds.pendingcmds" --> "SubmitCmds()"
    "SubmitCmds()" --> "m_InternalCmds.submittedcmds"
    "m_InternalCmds.submittedcmds" --> "FlushQ()"
    "FlushQ()" --> "m_InternalCmds.freecmds"
    "m_InternalCmds.freecmds" --> "GetNextCmd()"
```

Sources: [renderdoc/driver/vulkan/vk_core.cpp:277-513]()

### Resource Tracking

Resources are tracked through the `VulkanResourceManager` class, which manages:

- Resource lifetimes
- Resource references
- Initial resource states
- Resource transitions

All Vulkan resources (buffers, images, etc.) are wrapped to intercept API calls and track usage. For details, see [Vulkan Resource Management](#2.1.1).

Sources: [renderdoc/driver/vulkan/vk_resources.h:54-175](), [renderdoc/driver/vulkan/vk_manager.h:40-180]()

### Serialization

API calls and state are serialized using thread-local serializers. This allows efficient recording of API calls across multiple threads.

Example code pattern:

```cpp
SERIALISE_TIME_CALL(ret = ObjDisp(device)->CreateBuffer(Unwrap(device), &unwrappedInfo, NULL, &buf));
CACHE_THREAD_SERIALISER();
SCOPED_SERIALISE_CHUNK(VulkanChunk::vkCreateBuffer);
Serialise_vkCreateBuffer(ser, device, &bufInfo, NULL, &buf);
```

Sources: [renderdoc/driver/vulkan/vk_serialise.cpp:25-235](), [renderdoc/driver/vulkan/vk_core.cpp:903-930]()

## D3D12 Driver

The D3D12 driver is responsible for intercepting and capturing Direct3D 12 API calls, tracking resources, and managing state for capture and replay. The main entry point is the `WrappedID3D12Device` class. For detailed information, see [D3D12 Driver](#2.2).

### Diagram: D3D12 Driver Core Entities

```mermaid
classDiagram
    class WrappedID3D12Device {
        +ID3D12Device* m_pDevice
        +D3D12ResourceManager* m_ResourceManager
        +D3D12Replay* m_Replay
        +D3D12DebugManager* m_DebugManager
        +ID3D12CommandQueue* m_Queue
        +rdcarray<WrappedID3D12CommandQueue*> m_Queues
        +HRESULT CreateCommandQueue()
        +HRESULT CreateCommandAllocator()
        +HRESULT CreateCommandList()
        +HRESULT CreateGraphicsPipelineState()
    }
    class WrappedID3D12CommandQueue {
        +ID3D12CommandQueue* m_pReal
        +rdcarray<DWORD*> m_Cmds
        +HRESULT ExecuteCommandLists()
        +HRESULT Signal()
    }
    class WrappedID3D12GraphicsCommandList {
        +ID3D12GraphicsCommandList* m_pList
        +D3D12ResourceRecord* m_ListRecord
        +std::map<ResourceId, BakedCmdListInfo> m_BakedCmdListInfo
        +HRESULT Close()
        +HRESULT Reset()
        +void DrawInstanced()
        +void ExecuteBundle()
    }
    WrappedID3D12Device --> D3D12ResourceManager : manages
    WrappedID3D12Device --> WrappedID3D12CommandQueue : creates
    WrappedID3D12CommandQueue --> WrappedID3D12GraphicsCommandList : executes
```

Sources: [renderdoc/driver/d3d12/d3d12_device.h:551-586](), [renderdoc/driver/d3d12/d3d12_device.cpp:551-586](), [renderdoc/driver/d3d12/d3d12_command_list.h:35-200]()

### Device Wrapping

The D3D12 driver wraps the entire device interface hierarchy, including:

- `ID3D12Device`
- `ID3D12Device1` through `ID3D12Device14`
- Other interfaces such as `ID3D12DebugDevice`, `ID3D12InfoQueue`, etc.

This ensures all API calls are intercepted, regardless of which interface version is used. For details, see [D3D12 Driver](#2.2).

Sources: [renderdoc/driver/d3d12/d3d12_device.cpp:556-586]()

### Command Recording

Command recording in D3D12 is managed through wrapped command allocators, command lists, and command queues. When a command list is closed, it is "baked" into a format suitable for replay, with all resource usage tracked. For details, see [D3D12 Driver](#2.2).

Sources: [renderdoc/driver/d3d12/d3d12_command_list_wrap.cpp:37-113]()

### Resource Management

D3D12 resources are tracked using:

- Resource descriptors
- Heap allocations
- GPU virtual addresses
- Resource transitions

Each resource is wrapped to intercept usage and track state changes. For details, see [D3D12 Driver](#2.2).

Sources: [renderdoc/driver/d3d12/d3d12_resources.h:35-140](), [renderdoc/driver/d3d12/d3d12_resources.cpp:150-350](), [renderdoc/driver/d3d12/d3d12_manager.cpp:61-103]()

## OpenGL Driver

The OpenGL driver handles OpenGL and OpenGL ES APIs, managing their state-based architecture and context management. For detailed information, see [OpenGL Driver](#2.3).

### Diagram: OpenGL Driver Core Entities

```mermaid
classDiagram
    class WrappedOpenGL {
        +GLResourceManager* m_ResourceManager
        +GLReplay* m_Replay
        +GLRenderState m_State
        +std::map<GLContextHandle, ContextData> m_ContextData
        +BuildGLExtensions()
        +glBindBuffer()
        +glDrawArrays()
        +glUseProgram()
    }
    class GLResourceManager {
        +WrapResource()
        +AddLiveResource()
        +GetResourceDesc()
        +MarkResourceFrameReferenced()
    }
    class GLRenderState {
        +ApplyState()
        +CaptureState()
    }
    WrappedOpenGL --> GLResourceManager : manages
    WrappedOpenGL --> GLRenderState : tracks state
    WrappedOpenGL --> GLReplay : uses
    GLResourceManager --> GLResourceRecord : tracks records
```

Sources: [renderdoc/driver/gl/gl_driver.h:45-150](), [renderdoc/driver/gl/gl_driver.cpp:38-267]()

### Context Management

OpenGL relies on contexts, which are wrapped using the `GLWindowingData` structure. This structure supports platform-specific context management for Windows, Linux, and EGL. For details, see [OpenGL Driver](#2.3).

Sources: [renderdoc/driver/gl/gl_common.h:87-190]()

### State Tracking

OpenGL's state-based API requires comprehensive state tracking. The `GLRenderState` class tracks all relevant state variables to ensure accurate capture and replay. For details, see [OpenGL Driver](#2.3).

#### Diagram: OpenGL State Tracking Flow

```mermaid
graph TD
    "GL Command" --> "Capture Current State"
    "Capture Current State" --> "Execute Command"
    "Execute Command" --> "Update Tracked State"
    "Update Tracked State" --> "Serialize State Changes"
```

Sources: [renderdoc/driver/gl/gl_driver.h:150-300](), [renderdoc/driver/gl/wrappers/gl_draw_funcs.cpp:1-100]()

### Function Wrapping

OpenGL functions are grouped and wrapped by category for easier management and tracking:

- Draw functions (`gl_draw_funcs.cpp`)
- Texture functions (`gl_texture_funcs.cpp`)
- Buffer functions (`gl_buffer_funcs.cpp`)
- State functions (`gl_state_funcs.cpp`)
- Shader functions (`gl_shader_funcs.cpp`)

Each function is wrapped to capture parameters, track state changes, and serialize data. For details, see [OpenGL Driver](#2.3).

Sources: [renderdoc/driver/gl/wrappers/gl_draw_funcs.cpp:1-50](), [renderdoc/driver/gl/wrappers/gl_texture_funcs.cpp:1-50](), [renderdoc/driver/gl/wrappers/gl_buffer_funcs.cpp:1-50]()

## Summary

RenderDoc's graphics API drivers form the foundation of its capture and analysis capabilities. Each driver implementation follows a similar pattern while addressing the unique characteristics of its target API:

| Driver | Key Classes | API Characteristics | Special Considerations |
|---|---|---|---|
| Vulkan | `WrappedVulkan` | Explicit, low-level, command-based | Extensions, complex synchronization, memory management |
| D3D12 | `WrappedID3D12Device` | Command list-based, explicit | Multiple device interfaces, descriptor heaps |
| OpenGL | `WrappedOpenGL` | State-based, higher-level | Global state, context management, platform differences |

The drivers work by wrapping API objects, intercepting calls, tracking resources and state, and serializing commands for later replay and analysis.

---

# Page: Vulkan Driver

# Vulkan Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderdoc/driver/d3d11/d3d11_hooks.cpp](renderdoc/driver/d3d11/d3d11_hooks.cpp)
- [renderdoc/driver/d3d12/d3d12_hooks.cpp](renderdoc/driver/d3d12/d3d12_hooks.cpp)
- [renderdoc/driver/dxgi/dxgi_hooks.cpp](renderdoc/driver/dxgi/dxgi_hooks.cpp)
- [renderdoc/driver/vulkan/CMakeLists.txt](renderdoc/driver/vulkan/CMakeLists.txt)
- [renderdoc/driver/vulkan/extension_support.md](renderdoc/driver/vulkan/extension_support.md)
- [renderdoc/driver/vulkan/renderdoc.json](renderdoc/driver/vulkan/renderdoc.json)
- [renderdoc/driver/vulkan/renderdoc_vulkan.vcxproj](renderdoc/driver/vulkan/renderdoc_vulkan.vcxproj)
- [renderdoc/driver/vulkan/renderdoc_vulkan.vcxproj.filters](renderdoc/driver/vulkan/renderdoc_vulkan.vcxproj.filters)
- [renderdoc/driver/vulkan/vk_android.cpp](renderdoc/driver/vulkan/vk_android.cpp)
- [renderdoc/driver/vulkan/vk_apple.cpp](renderdoc/driver/vulkan/vk_apple.cpp)
- [renderdoc/driver/vulkan/vk_common.h](renderdoc/driver/vulkan/vk_common.h)
- [renderdoc/driver/vulkan/vk_core.cpp](renderdoc/driver/vulkan/vk_core.cpp)
- [renderdoc/driver/vulkan/vk_core.h](renderdoc/driver/vulkan/vk_core.h)
- [renderdoc/driver/vulkan/vk_dispatchtables.cpp](renderdoc/driver/vulkan/vk_dispatchtables.cpp)
- [renderdoc/driver/vulkan/vk_hookset_defs.h](renderdoc/driver/vulkan/vk_hookset_defs.h)
- [renderdoc/driver/vulkan/vk_layer.cpp](renderdoc/driver/vulkan/vk_layer.cpp)
- [renderdoc/driver/vulkan/vk_linux.cpp](renderdoc/driver/vulkan/vk_linux.cpp)
- [renderdoc/driver/vulkan/vk_next_chains.cpp](renderdoc/driver/vulkan/vk_next_chains.cpp)
- [renderdoc/driver/vulkan/vk_posix.cpp](renderdoc/driver/vulkan/vk_posix.cpp)
- [renderdoc/driver/vulkan/vk_serialise.cpp](renderdoc/driver/vulkan/vk_serialise.cpp)
- [renderdoc/driver/vulkan/vk_state.cpp](renderdoc/driver/vulkan/vk_state.cpp)
- [renderdoc/driver/vulkan/vk_state.h](renderdoc/driver/vulkan/vk_state.h)
- [renderdoc/driver/vulkan/vk_stringise.cpp](renderdoc/driver/vulkan/vk_stringise.cpp)
- [renderdoc/driver/vulkan/vk_win32.cpp](renderdoc/driver/vulkan/vk_win32.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_get_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_get_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_misc_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_misc_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_wsi_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_wsi_funcs.cpp)
- [renderdoc/hooks/hooks.cpp](renderdoc/hooks/hooks.cpp)
- [renderdoc/hooks/hooks.h](renderdoc/hooks/hooks.h)
- [renderdoc/os/win32/sys_win32_hooks.cpp](renderdoc/os/win32/sys_win32_hooks.cpp)

</details>



## Purpose and Scope

The Vulkan Driver in RenderDoc is responsible for intercepting, capturing, and replaying Vulkan API calls made by an application. It wraps the Vulkan API to track resources, state changes, and commands, enabling frame capture, replay, and debugging. This page documents the internal architecture and components of the Vulkan driver implementation, focusing on API interception, resource management, and state tracking.

For a high-level introduction, see page [1] (RenderDoc Overview). For an overview of all API drivers, see page [2] (Graphics API Drivers).

Sources:
- [renderdoc/driver/vulkan/vk_core.h:25-1270]()
- [renderdoc/driver/vulkan/vk_core.cpp:106-220]()

## Architecture Overview

The Vulkan Driver is implemented as a wrapper layer that sits between the application and the real Vulkan implementation. It intercepts all Vulkan API calls, wraps all Vulkan objects, and tracks all resources and state transitions. This enables RenderDoc to capture, serialize, and later replay frames for debugging and analysis.

### High-Level System Topology

```mermaid
%% Diagram: High-Level System Topology (Vulkan Driver context)
graph TD
    "AppCode"["Application Code"] --> "WrappedVulkan"
    subgraph "RenderDocVulkanDriver"
        "WrappedVulkan"
        "VulkanResourceManager"
        "VulkanReplay"
        "VulkanDebugManager"
        "VulkanShaderCache"
        "VulkanStateTracker"
        "VulkanDescriptorManager"
    end
    "WrappedVulkan" --> "VulkanResourceManager"
    "WrappedVulkan" --> "VulkanStateTracker"
    "WrappedVulkan" --> "VulkanDescriptorManager"
    "WrappedVulkan" --> "VulkanReplay"
    "VulkanReplay" --> "VulkanDebugManager"
    "VulkanReplay" --> "VulkanShaderCache"
    "VulkanReplay" --> "VulkanResourceManager"
    "VulkanReplay" --> "VulkanStateTracker"
    "VulkanReplay" --> "VulkanDescriptorManager"
    "WrappedVulkan" --> "RealVulkanAPI"["Real Vulkan API"]
```

This diagram shows the main code entities and their relationships. The `WrappedVulkan` class is the entry point for all intercepted API calls and owns the major subsystems.

Sources:
- [renderdoc/driver/vulkan/vk_core.h:313-1270]()
- [renderdoc/driver/vulkan/vk_core.cpp:163-232]()

## The `WrappedVulkan` Class

The core of the Vulkan driver is the `WrappedVulkan` class, which implements the `IFrameCapturer` interface. This class is responsible for:

- Intercepting all Vulkan API calls
- Managing the capture and replay process
- Tracking Vulkan objects and resources
- Coordinating with subsystems for resource management, state tracking, and debugging

### Key Members and Responsibilities

| Member | Purpose |
|--------|---------|
| `VkInstance m_Instance` | Wrapped Vulkan instance handle |
| `VkDevice m_Device` | Wrapped Vulkan device handle |
| `VkPhysicalDevice m_PhysicalDevice` | Wrapped physical device handle |
| `VkQueue m_Queue` | Wrapped queue handle |
| `CaptureState m_State` | Current capture/replay state |
| `VulkanResourceManager* m_ResourceManager` | Resource tracking and management |
| `VulkanReplay* m_Replay` | Replay driver for frame re-execution |
| `VulkanDebugManager* m_DebugManager` | Debug message and marker management |
| `VulkanShaderCache* m_ShaderCache` | Shader patching and caching |
| ... | ... |

### Bridging System Names to Code Entities

```mermaid
%% Diagram: "WrappedVulkan" and Subsystem Ownership
classDiagram
    class "WrappedVulkan" {
        - "VkInstance m_Instance"
        - "VkDevice m_Device"
        - "VkPhysicalDevice m_PhysicalDevice"
        - "VkQueue m_Queue"
        - "CaptureState m_State"
        - "VulkanResourceManager* m_ResourceManager"
        - "VulkanReplay* m_Replay"
        - "VulkanDebugManager* m_DebugManager"
        - "VulkanShaderCache* m_ShaderCache"
        + "vkCreateInstance()"
        + "vkCreateDevice()"
        + "vkQueueSubmit()"
        + "GetNextCmd()"
        + "SubmitCmds()"
        + "FlushQ()"
    }
    class "VulkanResourceManager"
    class "VulkanReplay"
    class "VulkanDebugManager"
    class "VulkanShaderCache"
    "WrappedVulkan" --> "VulkanResourceManager" : "m_ResourceManager"
    "WrappedVulkan" --> "VulkanReplay" : "m_Replay"
    "WrappedVulkan" --> "VulkanDebugManager" : "m_DebugManager"
    "WrappedVulkan" --> "VulkanShaderCache" : "m_ShaderCache"
```

During capture, `WrappedVulkan` intercepts all Vulkan API calls, tracks resources, and serializes commands. During replay, it deserializes and executes these commands to reconstruct the captured frame.

Sources:
- [renderdoc/driver/vulkan/vk_core.h:313-1270]()
- [renderdoc/driver/vulkan/vk_core.cpp:163-232]()

## Object Wrapping System

All Vulkan objects are wrapped to enable tracking, serialization, and replay. There are two main categories:

- **Dispatchable objects** (e.g., `VkInstance`, `VkDevice`, `VkCommandBuffer`): These have associated dispatch tables.
- **Non-dispatchable objects** (e.g., `VkBuffer`, `VkImage`): These are simple handles.

### Code Entity Mapping

```mermaid
%% Diagram: Vulkan Object Wrapping Classes
classDiagram
    class "WrappedVkRes" {
        <<abstract>>
    }
    class "WrappedVkDispRes" {
        + "uintptr_t loaderTable"
        + "RealVkRes real"
        + "ResourceId id"
        + "VkResourceRecord* record"
    }
    class "WrappedVkNonDispRes" {
        + "RealVkRes real"
        + "ResourceId id"
        + "VkResourceRecord* record"
    }
    "WrappedVkRes" <|-- "WrappedVkDispRes"
    "WrappedVkRes" <|-- "WrappedVkNonDispRes"
    class "WrappedVkInstance"
    class "WrappedVkDevice"
    class "WrappedVkCommandBuffer"
    class "WrappedVkBuffer"
    class "WrappedVkImage"
    "WrappedVkDispRes" <|-- "WrappedVkInstance"
    "WrappedVkDispRes" <|-- "WrappedVkDevice"
    "WrappedVkDispRes" <|-- "WrappedVkCommandBuffer"
    "WrappedVkNonDispRes" <|-- "WrappedVkBuffer"
    "WrappedVkNonDispRes" <|-- "WrappedVkImage"
```

Each wrapped object contains:
- The real Vulkan handle
- A unique `ResourceId`
- A pointer to a `VkResourceRecord` (for tracking during capture)

**Object creation flow:**
1. The driver calls the real Vulkan function to create the object.
2. A wrapper object is created to store the real handle.
3. A unique `ResourceId` is assigned.
4. A resource record is created for tracking.

Sources:
- [renderdoc/driver/vulkan/vk_resources.h:50-267]()
- [renderdoc/driver/vulkan/vk_resources.cpp:30-60]()

## Resource Management

The `VulkanResourceManager` is responsible for tracking all Vulkan resources, their lifetimes, and dependencies. It manages the mapping between wrapped objects and their real handles, and serializes resource data for capture and replay. For details, see [Vulkan Resource Management](#2.1.1).

### Key Responsibilities

- Manage wrapped objects and their `VkResourceRecord`s
- Track resource lifetimes and dependencies
- Serialize resource data during capture
- Recreate resources during replay

### Class Relationships

```mermaid
%% Diagram: Resource Management Classes
classDiagram
    class "VulkanResourceManager" {
        + "ResourceId WrapResource()"
        + "void AddResourceRecord()"
        + "VkResourceRecord* GetResourceRecord()"
        + "void AddLiveResource()"
        + "void RemoveResourceRecord()"
    }
    class "VkResourceRecord" {
        + "ResourceId id"
        + "VkResourceType type"
        + "rdcarray<Chunk*> chunks"
        + "rdcarray<VkResourceRecord*> pooledChildren"
        + "void AddChunk()"
    }
    "VulkanResourceManager" --> "VkResourceRecord" : "manages"
```

### Resource Records

Each resource has an associated `VkResourceRecord` that stores:
- The resource ID and type
- Serialized chunks for API calls that created or modified the resource
- References to child resources (e.g., memory bound to a buffer)
- Custom data for specific resource types

During capture, these records track resource usage and dependencies, ensuring all necessary data is available for replay.

### Initial State Capture

For resources used in a frame, the driver captures their initial state to ensure correct replay:

```mermaid
%% Diagram: Initial State Capture Flow
flowchart TD
    "ResourceCreation"["Resource Creation"] --> "UsedInFrame"{"Used in Captured Frame?"}
    "UsedInFrame" -- "Yes" --> "CaptureInitialState"["Capture Initial State"]
    "UsedInFrame" -- "No" --> "Skip"
    "CaptureInitialState" --> "ResourceType"{"Resource Type"}
    "ResourceType" -- "Buffer" --> "CopyBufferData"["Copy Buffer Data"]
    "ResourceType" -- "Image" --> "CopyImageData"["Copy Image Data"]
    "ResourceType" -- "Other" --> "SaveOtherState"["Save Other State"]
    "CopyBufferData" --> "Serialize"
    "CopyImageData" --> "Serialize"
    "SaveOtherState" --> "Serialize"
```

Sources:
- [renderdoc/driver/vulkan/vk_manager.h:1-33]()
- [renderdoc/driver/vulkan/vk_manager.cpp:1-47]()
- [renderdoc/core/resource_manager.h:1-24]()
- [renderdoc/driver/vulkan/vk_core.cpp:222-257]()

## Command Buffer Handling

Command buffers are a core concept in Vulkan, and the driver tracks their recording, submission, and resource usage. For details, see [Vulkan Command Processing](#2.1.2).

### Command Recording and Submission Flow

```mermaid
%% Diagram: Command Buffer Interception and Tracking
flowchart TD
    "vkBeginCommandBuffer" --> "CommandRecording"
    "CommandRecording" --> "vkEndCommandBuffer"
    "vkEndCommandBuffer" --> "vkQueueSubmit"
    "vkBeginCommandBuffer" --> "InterceptBegin"
    "CommandRecording" --> "InterceptCommands"
    "InterceptCommands" --> "TrackResourceUsage"
    "vkEndCommandBuffer" --> "InterceptEnd"
    "vkQueueSubmit" --> "InterceptSubmit"
    "InterceptSubmit" --> "SerializeForCapture"
```

When an application records commands:
1. Each command (e.g., `vkCmdDraw`, `vkCmdCopyBuffer`) is intercepted.
2. Parameters are validated and unwrapped (wrapped handles → real handles).
3. The real command is executed.
4. Resources used by the command are tracked.
5. During capture, the command is serialized for replay.

### Internal Command Buffer Utilities

- `GetNextCmd()`: Allocates a command buffer for internal driver use.
- `SubmitCmds()`: Submits internal command buffers.
- `FlushQ()`: Flushes the queue to ensure all commands are executed.

Sources:
- [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp:25-105]()
- [renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp:30-60]()
- [renderdoc/driver/vulkan/vk_core.cpp:222-377]()

## State Tracking

The Vulkan driver tracks the current state of the rendering pipeline to enable accurate replay and debugging.

### State Tracking Classes

```mermaid
%% Diagram: Vulkan State Tracking Classes
classDiagram
    class "VulkanRenderState" {
        + "ResourceId renderPass"
        + "uint32_t subpass"
        + "ResourceId pipeline"
        + "ResourceId framebuffer"
        + "DynamicRendering dynamicRendering"
        + "rdcarray<VkDynamicState> dynamicStates"
        + "rdcarray<ResourceId> descriptorSets"
        + "ResourceId GetRenderPass()"
        + "ResourceId GetFramebuffer()"
        + "rdcarray<ResourceId> GetFramebufferAttachments()"
    }
    class "DynamicRendering" {
        + "bool active"
        + "rdcarray<VkRenderingAttachmentInfo> color"
        + "VkRenderingAttachmentInfo depth"
        + "VkRenderingAttachmentInfo stencil"
    }
    "VulkanRenderState" --> "DynamicRendering" : "contains"
```

The state tracking system monitors:
- Current render pass and subpass
- Active pipeline state
- Bound descriptor sets and dynamic offsets
- Vertex and index buffers
- Dynamic state (viewport, scissor, blend constants)
- Dynamic rendering state (for `VK_KHR_dynamic_rendering`)

This information is used during replay to:
1. Reconstruct the rendering state at any point in the frame
2. Provide detailed UI information about the pipeline state
3. Support features like shader debugging and resource inspection

Sources:
- [renderdoc/driver/vulkan/vk_state.h:1-10]()
- [renderdoc/driver/vulkan/vk_state.cpp:1-10]()

## Serialization System

The serialization system records Vulkan API calls and resource data for later replay.

### Serialization Flow

```mermaid
%% Diagram: Serialization of API Calls and Resources
flowchart TD
    "VulkanAPICall"["Vulkan API Call"] --> "APIWrapper"
    "APIWrapper" --> "RealAPICall"
    "APIWrapper" --> "CaptureActive"{"Capture Active?"}
    "CaptureActive" -- "Yes" --> "CreateSerializationChunk"
    "CreateSerializationChunk" --> "SerializeParameters"
    "SerializeParameters" --> "AddToResourceRecord"
    "AddToResourceRecord" --> "ChunkType"{"Chunk Type"}
    "ChunkType" -- "Command" --> "CommandBufferRecord"
    "ChunkType" -- "Resource" --> "ResourceRecord"
    "ChunkType" -- "Frame" --> "FrameCaptureRecord"
```

Each API call is serialized into a chunk containing:
- The chunk type (e.g., `vkCreateBuffer`, `vkCmdDraw`)
- Serialized parameters
- Metadata (timing, callstack, etc.)

During replay, these chunks are deserialized to reconstruct the API calls and recreate the captured frame.

Sources:
- [renderdoc/driver/vulkan/vk_serialise.cpp:25-232]()
- [renderdoc/driver/vulkan/vk_core.cpp:673-683]()

## Extension Support

The Vulkan driver supports a wide range of Vulkan extensions, with logic to handle differences between capture and replay environments.

### Extension Handling Flow

```mermaid
%% Diagram: Vulkan Extension Support Handling
flowchart TD
    "VulkanExtension"["Vulkan Extension"] --> "SupportLevel"{"Support Level"}
    "SupportLevel" -- "Fully Supported" --> "EnabledDuringReplay"
    "SupportLevel" -- "Conditionally Supported" --> "AvailableOnReplay"{"Available on Replay?"}
    "SupportLevel" -- "Unsupported" --> "DisabledDuringReplay"
    "AvailableOnReplay" -- "Yes" --> "EnabledDuringReplay"
    "AvailableOnReplay" -- "No" --> "FallbackOrFail"
```

During replay, the driver:
1. Identifies which extensions were used during capture.
2. Checks if they are available on the replay device.
3. Enables extensions if available, or uses fallbacks if possible.
4. Fails the replay if critical extensions are unavailable.

This system allows RenderDoc to support a wide range of Vulkan features while maintaining compatibility across hardware and drivers. The `extension_support.md` file lists the currently supported Vulkan extensions [renderdoc/driver/vulkan/extension_support.md:1-16](). The `StripUnwantedLayers` and `StripUnwantedExtensions` functions in `vk_device_funcs.cpp` are responsible for filtering out layers and extensions that should not be enabled during replay or capture [renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp:113-190]().

Sources:
- [renderdoc/driver/vulkan/extension_support.md:1-16]()
- [renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp:113-190]()

## Debug Features

The Vulkan driver provides debug features to assist developers in diagnosing issues.

### Debugging Classes

```mermaid
%% Diagram: Debug Features and Message Management
classDiagram
    class "VkMarkerRegion" {
        + "static void Begin(const rdcstr &marker, VkCommandBuffer cmd)"
        + "static void End(VkCommandBuffer cmd)"
        + "static void Set(const rdcstr &marker, VkCommandBuffer cmd)"
    }
    class "DebugMessage" {
        + "MessageCategory category"
        + "MessageSeverity severity"
        + "MessageSource source"
        + "rdcstr message"
    }
    class "WrappedVulkan" {
        - "rdcarray<DebugMessage> m_DebugMessages"
        + "void AddDebugMessage(DebugMessage msg)"
        + "rdcarray<DebugMessage> GetDebugMessages()"
    }
    "VkMarkerRegion" --> "WrappedVulkan" : "uses"
    "WrappedVulkan" --> "DebugMessage" : "manages"
```

Debug features include:
- Debug markers and regions for annotating command buffers [renderdoc/driver/vulkan/vk_core.cpp:180-181]()
- Error and warning message collection
- Integration with Vulkan validation layers
- Object naming and tagging

These features provide additional context and information during debugging.

Sources:
- [renderdoc/driver/vulkan/vk_core.cpp:180-181]()
- [renderdoc/driver/vulkan/vk_core.h:292-320]()

## Initialization and Setup

When RenderDoc is attached to a Vulkan application, the driver initializes by:

1. Intercepting `vkCreateInstance` to initialize the wrapper system. The `VkInitParams` structure stores the application and engine information, as well as enabled layers and extensions [renderdoc/driver/vulkan/vk_core.h:45-66]().
2. Tracking all physical devices and their capabilities.
3. Intercepting `vkCreateDevice` to set up device-specific functionality.
4. Creating internal resources needed for capture and replay.

During device creation, the driver:
- Sets up queue families and command pools.
- Initializes the debug and replay systems.
- Creates internal buffers and command buffers.
- Configures memory allocation tracking.

Sources:
- [renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp:217-568]()
- [renderdoc/driver/vulkan/vk_core.cpp:106-179]()
- [renderdoc/driver/vulkan/vk_core.h:45-66]()

## Summary

The Vulkan Driver in RenderDoc provides comprehensive capture and replay capabilities for Vulkan applications through:

1. A complete wrapping system for all Vulkan objects and API calls
2. Detailed resource tracking and management. For details, see [Vulkan Resource Management](#2.1.1).
3. Command buffer interception and serialization. For details, see [Vulkan Command Processing](#2.1.2).
4. State tracking and reconstruction
5. Support for Vulkan extensions and features
6. Debug utilities for developers

This architecture allows RenderDoc to provide powerful debugging and analysis tools for Vulkan applications while maintaining high performance and compatibility.

---

# Page: Vulkan Resource Management

# Vulkan Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderdoc/core/resource_manager.cpp](renderdoc/core/resource_manager.cpp)
- [renderdoc/core/resource_manager.h](renderdoc/core/resource_manager.h)
- [renderdoc/driver/vulkan/vk_acceleration_structure.cpp](renderdoc/driver/vulkan/vk_acceleration_structure.cpp)
- [renderdoc/driver/vulkan/vk_acceleration_structure.h](renderdoc/driver/vulkan/vk_acceleration_structure.h)
- [renderdoc/driver/vulkan/vk_common.cpp](renderdoc/driver/vulkan/vk_common.cpp)
- [renderdoc/driver/vulkan/vk_image_states.cpp](renderdoc/driver/vulkan/vk_image_states.cpp)
- [renderdoc/driver/vulkan/vk_initstate.cpp](renderdoc/driver/vulkan/vk_initstate.cpp)
- [renderdoc/driver/vulkan/vk_manager.cpp](renderdoc/driver/vulkan/vk_manager.cpp)
- [renderdoc/driver/vulkan/vk_manager.h](renderdoc/driver/vulkan/vk_manager.h)
- [renderdoc/driver/vulkan/vk_resources.cpp](renderdoc/driver/vulkan/vk_resources.cpp)
- [renderdoc/driver/vulkan/vk_resources.h](renderdoc/driver/vulkan/vk_resources.h)
- [renderdoc/driver/vulkan/wrappers/vk_descriptor_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_descriptor_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_draw_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_draw_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_resource_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_resource_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_sync_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_sync_funcs.cpp)
- [util/test/demos/gl/gl_parameter_zoo.cpp](util/test/demos/gl/gl_parameter_zoo.cpp)
- [util/test/demos/gl/gl_test_linux.cpp](util/test/demos/gl/gl_test_linux.cpp)
- [util/test/demos/gl/gl_test_win32.cpp](util/test/demos/gl/gl_test_win32.cpp)
- [util/test/demos/linux/linux_window.cpp](util/test/demos/linux/linux_window.cpp)
- [util/test/demos/linux/linux_window.h](util/test/demos/linux/linux_window.h)
- [util/test/demos/vk/vk_parameter_zoo.cpp](util/test/demos/vk/vk_parameter_zoo.cpp)
- [util/test/tests/GL/GL_Parameter_Zoo.py](util/test/tests/GL/GL_Parameter_Zoo.py)
- [util/test/tests/Vulkan/VK_Parameter_Zoo.py](util/test/tests/Vulkan/VK_Parameter_Zoo.py)

</details>



This document describes how RenderDoc manages Vulkan resources during capture and replay. It details the wrapping of Vulkan objects, resource tracking, memory management, state tracking, and initial state capture. For command buffer processing, see page [2.1.2]().

## System Overview: Vulkan Resource Management

RenderDoc's Vulkan resource management system is responsible for:

- Wrapping all Vulkan resources to intercept and track API usage.
- Assigning unique `ResourceId` values to each resource.
- Tracking resource creation, destruction, and usage.
- Managing memory allocation and binding.
- Capturing and restoring initial resource state for accurate replay.

### System-to-Code Mapping Diagram

**Diagram: Key Classes and Relationships in Vulkan Resource Management**

```mermaid
classDiagram
    class "WrappedVulkan" {
        +VulkanResourceManager* m_ResourceManager
        +GetResourceManager()
        +WrapResource()
        +UnwrapResource()
    }
    class "VulkanResourceManager" {
        +WrapResource()
        +AddResourceRecord()
        +AddLiveResource()
        +GetResourceRecord()
        +HasLiveResource()
        +HasResourceRecord()
        +MarkResourceFrameReferenced()
    }
    class "VkResourceRecord" {
        +ResourceId id
        +WrappedVkRes* resource
        +AddParent()
        +AddBindFrameRefs()
    }
    class "WrappedVkRes" {
        +Abstract base class
    }
    class "WrappedVkBuffer" {
        +VkBuffer real
        +ResourceId id
        +VkResourceRecord* record
    }
    class "WrappedVkImage" {
        +VkImage real
        +ResourceId id
        +VkResourceRecord* record
    }
    "WrappedVulkan" --> "VulkanResourceManager" : "m_ResourceManager"
    "VulkanResourceManager" --> "VkResourceRecord" : "manages"
    "WrappedVkRes" <|-- "WrappedVkBuffer"
    "WrappedVkRes" <|-- "WrappedVkImage"
    "VkResourceRecord" --> "WrappedVkRes" : "resource"
```

Sources:
- [renderdoc/driver/vulkan/vk_core.h:313-412]()
- [renderdoc/driver/vulkan/vk_resources.h:158-174]()
- [renderdoc/driver/vulkan/vk_resources.h:258-267]()

## Resource Wrapping and Identification

RenderDoc wraps all Vulkan resources to intercept API calls and track their usage. Each resource is assigned a unique `ResourceId` for tracking and serialization.

### Dispatchable vs Non-Dispatchable Handles

Vulkan resources are categorized as:

- **Dispatchable Objects**: Pointers to structs (e.g., `VkDevice`, `VkCommandBuffer`) that include dispatch tables.
- **Non-Dispatchable Objects**: Opaque integer handles (e.g., `VkBuffer`, `VkImage`).

RenderDoc uses two main wrapper base classes:

- `WrappedVkDispRes` for dispatchable objects.
- `WrappedVkNonDispRes` for non-dispatchable objects.

**Diagram: Wrapping Hierarchy for Vulkan Handles**

```mermaid
classDiagram
    class "WrappedVkRes" {
        +Abstract base class
    }
    class "WrappedVkDispRes" {
        +uintptr_t loaderTable
        +uintptr_t table
        +RealVkRes real
        +ResourceId id
        +VkResourceRecord* record
        +WrappedVulkan* core
    }
    class "WrappedVkNonDispRes" {
        +RealVkRes real
        +ResourceId id
        +VkResourceRecord* record
    }
    class "WrappedVkDevice" {
        +inherits WrappedVkDispRes
    }
    class "WrappedVkCommandBuffer" {
        +inherits WrappedVkDispRes
    }
    class "WrappedVkBuffer" {
        +inherits WrappedVkNonDispRes
    }
    class "WrappedVkImage" {
        +inherits WrappedVkNonDispRes
    }
    "WrappedVkRes" <|-- "WrappedVkDispRes"
    "WrappedVkRes" <|-- "WrappedVkNonDispRes"
    "WrappedVkDispRes" <|-- "WrappedVkDevice"
    "WrappedVkDispRes" <|-- "WrappedVkCommandBuffer"
    "WrappedVkNonDispRes" <|-- "WrappedVkBuffer"
    "WrappedVkNonDispRes" <|-- "WrappedVkImage"
```

Sources:
- [renderdoc/driver/vulkan/vk_resources.h:53-117]()
- [renderdoc/driver/vulkan/vk_resources.h:158-230]()

### ResourceId Assignment

Each wrapped resource is assigned a `ResourceId` at creation. This ID is used for:

- Tracking resource lifetimes.
- Referencing resources in the capture file.
- Associating initial state and dependencies.

Sources:
- [renderdoc/core/resource_manager.h:272-290]()
- [renderdoc/driver/vulkan/vk_resources.h:158-174]()

## Resource Records and Dependency Tracking

Each wrapped resource is associated with a `VkResourceRecord` object. This record stores:

- The resource's `ResourceId` and type.
- References to the wrapped resource.
- Parent-child relationships for dependency tracking (e.g., memory bindings).
- Usage and binding information.

**Diagram: Resource Record Dependency Relationships**

```mermaid
graph TD
    "VkDeviceRecord"["VkDevice Record"] --> "VkCommandPoolRecord"["VkCommandPool Record"]
    "VkCommandPoolRecord" --> "VkCommandBufferRecord"["VkCommandBuffer Record"]
    "VkDeviceRecord" --> "VkBufferRecord"["VkBuffer Record"]
    "VkDeviceRecord" --> "VkDeviceMemoryRecord"["VkDeviceMemory Record"]
    "VkBufferRecord" -->|"Memory binding"| "VkDeviceMemoryRecord"
    "VkDeviceRecord" --> "VkImageRecord"["VkImage Record"]
    "VkImageRecord" -->|"Memory binding"| "VkDeviceMemoryRecord"
```

Sources:
- [renderdoc/driver/vulkan/vk_resources.h:59-88]()
- [renderdoc/driver/vulkan/vk_resources.cpp:62-64]()

## Memory Management

Vulkan requires explicit memory allocation and binding. RenderDoc tracks all memory operations to ensure correct capture and replay.

### Memory Allocation and Binding

- On `vkAllocateMemory`, RenderDoc wraps the `VkDeviceMemory` handle, creates a resource record, and tracks allocation size/type.
- On `vkBindBufferMemory` or `vkBindImageMemory`, RenderDoc records the binding in both the resource and memory records, and validates compatibility (size, alignment, memory type).

**Diagram: Memory Allocation and Binding Flow**

```mermaid
sequenceDiagram
    participant "Application"
    participant "WrappedVulkan"
    participant "VulkanResourceManager"
    "Application"->>"WrappedVulkan": "vkAllocateMemory"
    "WrappedVulkan"->>"VulkanResourceManager": "WrapResource(memory)"
    "VulkanResourceManager"-->>"WrappedVulkan": "Wrapped memory"
    "WrappedVulkan"-->>"Application": "Wrapped memory"
    "Application"->>"WrappedVulkan": "vkCreateBuffer"
    "WrappedVulkan"->>"VulkanResourceManager": "WrapResource(buffer)"
    "VulkanResourceManager"-->>"WrappedVulkan": "Wrapped buffer"
    "WrappedVulkan"-->>"Application": "Wrapped buffer"
    "Application"->>"WrappedVulkan": "vkBindBufferMemory(buffer, memory)"
    "WrappedVulkan"->>"VulkanResourceManager": "Record binding"
```

Sources:
- [renderdoc/driver/vulkan/wrappers/vk_resource_funcs.cpp:147-292]()
- [renderdoc/driver/vulkan/wrappers/vk_resource_funcs.cpp:793-953]()

### Memory Mapping

- On `vkMapMemory`, RenderDoc tracks the mapping range and pointer.
- The application receives the real mapped pointer.
- During frame capture, RenderDoc reads back the memory contents as needed for initial state. The current solution is to never intercept any maps and rely on readback from memory during frame capture, where performance impact is less severe [renderdoc/driver/vulkan/wrappers/vk_resource_funcs.cpp:128-133]().

Sources:
- [renderdoc/driver/vulkan/wrappers/vk_resource_funcs.cpp:955-1037]()
- [renderdoc/driver/vulkan/wrappers/vk_resource_funcs.cpp:25-145]()

## Resource State Tracking

Vulkan resources, especially images, can exist in multiple states (e.g., different layouts). RenderDoc tracks these states to:

- Ensure correct replay of resource transitions.
- Validate resource usage.
- Provide state information for analysis.

Image layouts are tracked via:

- Explicit transitions (e.g., `vkCmdPipelineBarrier`).
- Implicit transitions in render passes and subpass dependencies.

**Diagram: Image Layout State Transitions**

```mermaid
graph TD
    "VkImage:UNDEFINED"["VkImage: UNDEFINED"] -->|"vkCmdPipelineBarrier"| "VkImage:TRANSFER_DST_OPTIMAL"["VkImage: TRANSFER_DST_OPTIMAL"]
    "VkImage:TRANSFER_DST_OPTIMAL" -->|"vkCmdPipelineBarrier"| "VkImage:SHADER_READ_ONLY_OPTIMAL"["VkImage: SHADER_READ_ONLY_OPTIMAL"]
    "VkImage:SHADER_READ_ONLY_OPTIMAL" -->|"Begin Render Pass"| "VkImage:COLOR_ATTACHMENT_OPTIMAL"["VkImage: COLOR_ATTACHMENT_OPTIMAL"]
    "VkImage:COLOR_ATTACHMENT_OPTIMAL" -->|"End Render Pass"| "VkImage:SHADER_READ_ONLY_OPTIMAL"
```

Sources:
- [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp:107-358]()
- [renderdoc/driver/vulkan/vk_common.cpp:121-129]()
- [renderdoc/driver/vulkan/vk_manager.cpp:36-152]()

## Initial State Capture

To ensure accurate replay, RenderDoc captures the initial state of all resources used in a frame. This includes:

- **Buffers**: Contents are read using staging buffers.
- **Images**: Contents are copied to buffers, with layout transitions as needed.
- **Descriptor Sets**: The contents of descriptor sets are captured, including descriptor slots, inline uniform blocks, and acceleration structures [renderdoc/driver/vulkan/vk_initstate.cpp:160-182]().
- **Sparse Resources**: For sparse resources, page tables are snapshotted [renderdoc/driver/vulkan/vk_manager.h:87-99]().

**Diagram: Initial State Capture Workflow**

```mermaid
sequenceDiagram
    participant "WrappedVulkan"
    participant "VulkanResourceManager"
    participant "CommandBuffer"
    "WrappedVulkan"->>"VulkanResourceManager": "Prepare_InitialState(resource)"
    alt "Buffer"
        "VulkanResourceManager"->>"CommandBuffer": "Create staging buffer"
        "CommandBuffer"->>"CommandBuffer": "Copy buffer to staging"
        "CommandBuffer"->>"VulkanResourceManager": "Read and store contents"
    else "Image"
        "VulkanResourceManager"->>"CommandBuffer": "Transition image layout"
        "VulkanResourceManager"->>"CommandBuffer": "Create staging buffer"
        "CommandBuffer"->>"CommandBuffer": "Copy image to staging"
        "CommandBuffer"->>"VulkanResourceManager": "Read and store contents"
        "VulkanResourceManager"->>"CommandBuffer": "Restore image layout"
    else "Descriptor Set"
        "VulkanResourceManager"->>"VulkanResourceManager": "Copy descriptor data"
    else "Sparse Resource"
        "VulkanResourceManager"->>"VulkanResourceManager": "Snapshot page table"
    else "Other"
        "VulkanResourceManager"->>"VulkanResourceManager": "Store configuration"
    end
```

Initial state is managed by `VulkanResourceManager::CreateInitialContents()` and restored by `VulkanResourceManager::Apply_InitialState()`. The `VkInitialContents` struct [renderdoc/driver/vulkan/vk_manager.h:55-147]() holds the captured initial data. If the memory usage for initial states exceeds a soft memory limit, RenderDoc flushes a batch of initial states to disk [renderdoc/driver/vulkan/vk_initstate.cpp:103-147]().

Sources:
- [renderdoc/driver/vulkan/vk_initstate.cpp:64-286]()
- [renderdoc/driver/vulkan/vk_initstate.cpp:429-566]()
- [renderdoc/driver/vulkan/vk_manager.h:55-147]()

## Resource Synchronization

RenderDoc tracks all Vulkan synchronization primitives to ensure correct replay:

- **Fences**: Creation, signaling, and waiting.
- **Semaphores**: Creation, signaling, and waiting.
- **Events**: Creation, setting, and waiting.
- **Barriers**: Pipeline barriers and memory dependencies.

Synchronization tracking is essential for correct replay, especially with multiple command buffers and queues.

Sources:
- [renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp:177-652]()
- [renderdoc/driver/vulkan/vk_core.cpp:508-611]()

## Command Buffer Resource Usage

RenderDoc tracks which resources are referenced by each command buffer. This is used to:

- Determine which resources require initial state capture.
- Identify resource dependencies.
- Track resource state transitions.

On command buffer submission, all referenced resources are marked as used for the current frame.

Sources:
- [renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp:177-652]()
- [renderdoc/driver/vulkan/vk_core.cpp:629-672]()

## GPU Buffer Management

RenderDoc uses the `GPUBuffer` utility class to manage internal buffers for capture and replay. This class handles:

- Buffer allocation and memory binding.
- Mapping and unmapping for CPU access.
- Descriptor filling for use in Vulkan API calls.
- Efficient reuse via ring buffer logic.

**Diagram: GPUBuffer Class Structure**

```mermaid
classDiagram
    class "GPUBuffer" {
        -VkBuffer buf
        -VkDeviceMemory mem
        -VkDeviceSize sz
        -VkDeviceSize totalsize
        -VkDeviceSize curoffset
        -uint32_t ringCount
        +Create()
        +Destroy()
        +Map()
        +Unmap()
        +FillDescriptor()
    }
```

Sources:
- [renderdoc/driver/vulkan/vk_common.h:253-308]()
- [renderdoc/driver/vulkan/vk_common.cpp:194-347]()

## Summary

RenderDoc's Vulkan resource management system is a complex framework that tracks, wraps, and manages all Vulkan resources throughout their lifecycle. It ensures that resources are correctly captured and can be accurately replayed, providing the foundation for RenderDoc's Vulkan debugging capabilities.

---

# Page: Vulkan Command Processing

# Vulkan Command Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderdoc/core/resource_manager.cpp](renderdoc/core/resource_manager.cpp)
- [renderdoc/core/resource_manager.h](renderdoc/core/resource_manager.h)
- [renderdoc/driver/vulkan/extension_support.md](renderdoc/driver/vulkan/extension_support.md)
- [renderdoc/driver/vulkan/vk_common.cpp](renderdoc/driver/vulkan/vk_common.cpp)
- [renderdoc/driver/vulkan/vk_common.h](renderdoc/driver/vulkan/vk_common.h)
- [renderdoc/driver/vulkan/vk_core.cpp](renderdoc/driver/vulkan/vk_core.cpp)
- [renderdoc/driver/vulkan/vk_core.h](renderdoc/driver/vulkan/vk_core.h)
- [renderdoc/driver/vulkan/vk_hookset_defs.h](renderdoc/driver/vulkan/vk_hookset_defs.h)
- [renderdoc/driver/vulkan/vk_initstate.cpp](renderdoc/driver/vulkan/vk_initstate.cpp)
- [renderdoc/driver/vulkan/vk_manager.cpp](renderdoc/driver/vulkan/vk_manager.cpp)
- [renderdoc/driver/vulkan/vk_manager.h](renderdoc/driver/vulkan/vk_manager.h)
- [renderdoc/driver/vulkan/vk_next_chains.cpp](renderdoc/driver/vulkan/vk_next_chains.cpp)
- [renderdoc/driver/vulkan/vk_resources.cpp](renderdoc/driver/vulkan/vk_resources.cpp)
- [renderdoc/driver/vulkan/vk_resources.h](renderdoc/driver/vulkan/vk_resources.h)
- [renderdoc/driver/vulkan/vk_serialise.cpp](renderdoc/driver/vulkan/vk_serialise.cpp)
- [renderdoc/driver/vulkan/vk_state.cpp](renderdoc/driver/vulkan/vk_state.cpp)
- [renderdoc/driver/vulkan/vk_state.h](renderdoc/driver/vulkan/vk_state.h)
- [renderdoc/driver/vulkan/vk_stringise.cpp](renderdoc/driver/vulkan/vk_stringise.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_draw_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_draw_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_get_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_get_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_misc_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_misc_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_resource_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_resource_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_sync_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_sync_funcs.cpp)

</details>



This page documents how RenderDoc processes Vulkan commands during both capture and replay. It covers the interception, serialization, and execution of command buffers, as well as RenderDoc's internal command buffer management. For details on Vulkan resource management, see page [2.1.1].

## System Overview: Vulkan Command Processing in RenderDoc

Vulkan uses a command buffer model, where commands are recorded into `VkCommandBuffer` objects and submitted to device queues. RenderDoc intercepts these commands to enable capture and later replay with detailed debugging.

### Diagram: High-Level Command Processing Flow

```mermaid
flowchart TD
    subgraph "Application"
        AppCmd["vkCmd* (recording)"]
        AppSubmit["vkQueueSubmit"]
    end

    subgraph "RenderDoc (WrappedVulkan)"
        CmdIntercept["Intercept vkCmd*"]
        CmdSerialize["Serialize Command"]
        StateTracking["Update State Tracking"]
        InternalCmds["Internal Command Buffers"]
    end

    subgraph "Vulkan Driver"
        RealCmd["VkCommandBuffer"]
        RealQueue["VkQueue"]
        GPU["GPU Execution"]
    end

    AppCmd --> CmdIntercept
    CmdIntercept --> CmdSerialize
    CmdIntercept --> StateTracking
    CmdIntercept --> RealCmd

    AppSubmit --> CmdSerialize
    AppSubmit --> RealQueue

    InternalCmds --> RealCmd
    RealQueue --> GPU
```

**Code Entities:**

- `WrappedVulkan` (class): Main Vulkan driver interception and processing layer.
- `vkCmd*` functions: Intercepted to record commands.
- `vkQueueSubmit`: Intercepted to track submissions and resource usage.

Sources: [renderdoc/driver/vulkan/vk_core.cpp:163-232](), [renderdoc/driver/vulkan/vk_core.h:312-413]()

---

## Command Buffer Management

### Internal Command Buffer Management

RenderDoc uses its own command buffers internally for various operations such as reading back resources, performing state transitions, and drawing debug overlays. These internal command buffers are managed separately from application command buffers.

The internal command buffers and synchronization objects are tracked in the `InternalCmds` structure inside `WrappedVulkan`:

- Pools of free, pending, and submitted command buffers.
- Pools of semaphores in corresponding states.
- A command pool (`cmdpool`) from which these internal command buffers are allocated.

#### Diagram: Internal Command Buffer Management Structures

```mermaid
classDiagram
    class WrappedVulkan {
        - InternalCmds m_InternalCmds
        + VkCommandBuffer GetNextCmd()
        + void SubmitCmds()
        + void FlushQ()
        + void RemovePendingCommandBuffer(VkCommandBuffer)
        + void AddPendingCommandBuffer(VkCommandBuffer)
        + void AddFreeCommandBuffer(VkCommandBuffer)
    }

    class InternalCmds {
        + VkCommandPool cmdpool
        + rdcarray~VkCommandBuffer~ freecmds
        + rdcarray~VkCommandBuffer~ pendingcmds
        + rdcarray~VkCommandBuffer~ submittedcmds
        + rdcarray~VkSemaphore~ freesems
        + rdcarray~VkSemaphore~ pendingsems
        + rdcarray~VkSemaphore~ submittedsems
        + void Reset()
    }

    WrappedVulkan --> InternalCmds : "m_InternalCmds"
```

Sources: [renderdoc/driver/vulkan/vk_core.h:312-413](), [renderdoc/driver/vulkan/vk_core.cpp:277-383]()

### Internal Command Buffer Lifecycle

The lifecycle of internal command buffers managed by RenderDoc consists of:

1. **Allocation**: `GetNextCmd()` returns a command buffer, either grabbed from `freecmds` or newly allocated.
2. **Recording**: Commands are recorded into these buffers for internal operations.
3. **Submission**: `SubmitCmds()` submits all pending command buffers to the GPU queue.
4. **Execution**: The GPU executes the commands.
5. **Recycling**: Upon completion, command buffers and semaphores are moved back to the free pool for reuse.

#### Diagram: Internal Command Buffer Allocation Flow

```mermaid
flowchart TD
    "Start[GetNextCmd()]" --> "CheckFree[\"Are free command buffers available?\"]"
    "CheckFree" -->|Yes| "TakeFree[\"Take command buffer from freecmds\"]"
    "CheckFree" -->|No| "AllocateNew[\"Allocate new command buffer from cmdpool\"]"
    "TakeFree" --> "ResetCmd[\"Reset command buffer state\"]"
    "AllocateNew" --> "WrapResource[\"Wrap in ResourceManager\"]"
    "ResetCmd" --> "AddPending[\"Add to pendingcmds\"]"
    "WrapResource" --> "AddPending"
    "AddPending" --> "ReturnCmd[\"Return command buffer\"]"
```

Sources: [renderdoc/driver/vulkan/vk_core.cpp:328-371](), [renderdoc/driver/vulkan/vk_core.cpp:383-386]()

---

## Command Processing During Capture

### Command Interception and Serialization

RenderDoc intercepts all Vulkan command record functions (`vkCmdDraw`, `vkCmdDispatch`, `vkCmdPipelineBarrier`, etc.) to record them as chunks in the capture file, update internal state tracking, and forward them to the real Vulkan implementation.

Key steps per command intercepted:

- Obtain the thread-local serializer with `GetThreadSerialiser()`.
- Begin a serialization chunk for the command.
- Serialize the command parameters.
- Track referenced resources to handle resource lifetime and usage.
- Update internal Vulkan state tracking (`VulkanRenderState`).
- Forward the unwrapped call to the real Vulkan driver.

#### Diagram: Command Interception and Serialization Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant RDoc as "RenderDoc WrappedVulkan"
    participant VK as "Vulkan API"

    App->>RDoc: vkCmd* call
    RDoc->>RDoc: GetThreadSerialiser()
    RDoc->>RDoc: Serialize command parameters
    RDoc->>RDoc: Track resource references
    RDoc->>RDoc: Update internal state tracking
    RDoc->>VK: Forward unwrapped vkCmd*
    VK-->>RDoc: Result
    RDoc-->>App: Return result
```

Sources: [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp:30-105]()

### Queue Submission Interception: vkQueueSubmit

Submission of command buffers invokes `vkQueueSubmit`. RenderDoc intercepts these calls to:

- Serialize submission parameters and submit info lists.
- Process each command buffer in the submission to update frame tracking and add resource usages.
- Forward the submission call to the real Vulkan driver.

Submission processing also handles synchronization objects like semaphores and fences.

#### Diagram: vkQueueSubmit Interception and Processing

```mermaid
flowchart TD
    "Start[vkQueueSubmit]" --> "Intercept[Intercept submission]"
    "Intercept" --> "Serialize[Serialize submission info]"
    "Serialize" --> "ProcessCBs[Process command buffers in submit]"
    "ProcessCBs" --> "AddUsage[Add resource usage]"
    "AddUsage" --> "ForwardSubmit[Forward to real vkQueueSubmit]"
    "ForwardSubmit" --> "Return[Return to caller]"
```

Sources: [renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp:170-635]()

---

## State Tracking During Command Recording

RenderDoc maintains a shadow Vulkan pipeline and command buffer state during command recording to power features like pipeline state viewing and accurate replay.

The `VulkanRenderState` inside `WrappedVulkan` is the main vessel for tracking:

- Active render pass and framebuffer.
- Bound pipelines (graphics and compute).
- Descriptor sets and push constants.
- Vertex buffers and index buffers.
- Dynamic state like viewports and scissors.

Each command buffer has associated `BakedCmdBufferInfo` data that contains a snapshot of the state at different events and tracks resource usage.

#### Diagram: State Tracking Code Entities

```mermaid
classDiagram
    class VulkanRenderState {
        + renderPass
        + framebuffer
        + pipeline
        + graphics
        + compute
        + pushConstants
        + ApplyState()
    }

    class WrappedVulkan {
        - VulkanRenderState m_RenderState
        - ResourceId m_LastCmdBufferID
        - map~ResourceId, BakedCmdBufferInfo~ m_BakedCmdBufferInfo
    }

    class BakedCmdBufferInfo {
        + VulkanRenderState state
        + rdcarray~pair~ResourceId, EventUsage~~ resourceUsage
    }

    WrappedVulkan --> VulkanRenderState : "m_RenderState"
    WrappedVulkan --> BakedCmdBufferInfo : "m_BakedCmdBufferInfo"
```

Sources: [renderdoc/driver/vulkan/vk_state.h:34-512](), [renderdoc/driver/vulkan/vk_core.h:312-413]()

---

## Command Serialization Details

During capture, all commands are serialized into chunks in a thread-local buffer which are then added to the command buffer's record. This format enables deterministic frame capture and later replay.

Key points in serialization:

- Use `WriteSerialiser &ser = GetThreadSerialiser();` to get serializer.
- Mark chunk timing with macros around serialization calls for debugging.
- Serialize parameters and resource references.
- Add chunk to the parent command buffer's `VkResourceRecord`.

#### Diagram: Command Serialization Flow

```mermaid
flowchart TD
    "Start[Serialise_vkCmd*]" --> "GetSer[Get thread serializer]"
    "GetSer" --> "BeginChunk[Begin serialization chunk]"
    "BeginChunk" --> "SerializeParams[Serialize command parameters]"
    "SerializeParams" --> "TrackRefs[Track resource references]"
    "TrackRefs" --> "AddChunk[Add chunk to resource record]"
    "AddChunk" --> "Return[Return]"
```

Sources: [renderdoc/driver/vulkan/vk_core.h:903-930](), [renderdoc/driver/vulkan/vk_serialise.cpp:24-232]()

---

## Command Buffer Recording and Execution Flow

RenderDoc's overall processing pipeline for Vulkan command buffers spans both capture and replay phases.

#### Diagram: End-to-End Command Buffer Processing Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant RDocRec as "RenderDoc Recording Layer"
    participant CapFile as "Capture File"
    participant RDocRep as "RenderDoc Replay Layer"
    participant VKAPI as "Vulkan API"

    Note over App,RDocRec: Capture Phase
    App->>RDocRec: vkBeginCommandBuffer
    RDocRec->>RDocRec: Track command buffer
    RDocRec->>VKAPI: vkBeginCommandBuffer

    loop Command Recording
        App->>RDocRec: vkCmd*
        RDocRec->>CapFile: Serialize command
        RDocRec->>RDocRec: Update state
        RDocRec->>VKAPI: vkCmd*
    end

    App->>RDocRec: vkEndCommandBuffer
    RDocRec->>RDocRec: Finalize tracking
    RDocRec->>VKAPI: vkEndCommandBuffer

    App->>RDocRec: vkQueueSubmit
    RDocRec->>CapFile: Serialize submission
    RDocRec->>VKAPI: vkQueueSubmit

    Note over RDocRep,VKAPI: Replay Phase
    RDocRep->>CapFile: Read commands
    RDocRep->>RDocRep: Create command buffers

    loop Command Replay
        RDocRep->>VKAPI: Replay commands
    end

    RDocRep->>VKAPI: Submit command buffers
```

Sources: [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp:30-105](), [renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp:170-635]()

---

## Internal Command Buffer Usage

RenderDoc's internal command buffers are used for:

| Purpose                | Description                              | Key Functions                             |
|------------------------|------------------------------------------|------------------------------------------|
| Initial state capture   | Capturing initial contents of resources | `GetInitStateCmd()`, `CloseInitStateCmd()` |
| Resource readbacks      | Copying resources for readback           | `GetNextCmd()`, `SubmitCmds()`          |
| State transitions      | Image/buffer transitions management       | `InlineSetupImageBarriers()`, `InlineCleanupImageBarriers()` |
| Debug overlay rendering| Drawing UI/debug info overlays             | Various debug rendering functions       |

Sources: [renderdoc/driver/vulkan/vk_core.cpp:277-383](), [renderdoc/driver/vulkan/vk_core.cpp:277-326]()

### Init State Command Management

Initial state commands are batched to reduce overhead. A batch size limit triggers closing of the current command buffer and allocation of a new one.

#### Diagram: Init State Command Buffer Flow

```mermaid
flowchart TD
    "Start[GetInitStateCmd()]" --> "AtBatchLimit[Is current batch at limit?]"
    "AtBatchLimit" -->|Yes| "CloseCurrent[Close current command buffer]"
    "CloseCurrent" --> "AllocateNew[Allocate new command buffer]"
    "AtBatchLimit" -->|No| "ExistsCheck[Has command buffer been created?]"
    "ExistsCheck" -->|No| "AllocateNew"
    "AllocateNew" --> "BeginCmd[Begin command buffer recording]"
    "BeginCmd" --> "AddMarker[Add debug marker]"
    "ExistsCheck" -->|Yes| "IncBatchCount[Increase batch counter]"
    "AddMarker" --> "IncBatchCount"
    "IncBatchCount" --> "ReturnCmd[Return command buffer]"
```

Sources: [renderdoc/driver/vulkan/vk_core.cpp:277-326]()

---

## Command Buffer Processing Callbacks

During replay, RenderDoc allows hooking into command processing with callbacks:

- `PreDraw`, `PostDraw`, `PostRedraw` for draw calls.
- `PreDispatch`, `PostDispatch`, `PostRedispatch` for dispatch calls.
- `PreMisc`, `PostMisc`, `PostRemisc` for miscellaneous commands.

This callback system enables modifying, filtering, or augmenting command execution during replay (e.g., shader debugging, event highlighting).

#### Diagram: Callback Processing Flow

```mermaid
flowchart TD
    "Start[On PreCallback]" --> "LookupEventID[Look up event ID]"
    "LookupEventID" --> "IsMultiAction?{Is multi-action event?}"
    "IsMultiAction?" -->|No| "ProcessAliases[Process event aliases]"
    "IsMultiAction?" -->|Yes| "SkipAliases[Skip alias processing]"
    "ProcessAliases" --> "AdjustEventID[Adjust event ID for multi-draw]"
    "SkipAliases" --> "AdjustEventID"
    "AdjustEventID" --> "CmdTypeCheck{Command type?}"
    "CmdTypeCheck" -->|Draw| "InvokePreDraw"
    "CmdTypeCheck" -->|Dispatch| "InvokePreDispatch"
    "CmdTypeCheck" -->|Other| "InvokePreMisc"
    "InvokePreDraw" --> "ReturnEventID"
    "InvokePreDispatch" --> "ReturnEventID"
    "InvokePreMisc" --> "ReturnEventID"
```

Sources: [renderdoc/driver/vulkan/vk_core.cpp:684-727](), [renderdoc/driver/vulkan/vk_core.h:221-280]()

---

## Command Buffer Batching and Submission

RenderDoc batches internal command buffer submissions to reduce overhead. On `SubmitCmds()`:

- If no pending commands, function returns early.
- Submissions are prepared with synchronization.
- Submitted command buffers and semaphores are tracked in `submittedcmds` and `submittedsems`.
- Optionally flushes the queue if `Vulkan_Debug_SingleSubmitFlushing` debug config is enabled.

#### Diagram: Internal Command Submission and Batching

```mermaid
flowchart TD
    "Start[SubmitCmds]" --> "PendingEmpty?[No pending commands?]"
    "PendingEmpty?" -->|Yes| "ReturnEarly"
    "PendingEmpty?" -->|No| "PrepareSubmit[Prepare VkSubmitInfo]"
    "PrepareSubmit" --> "IsQueueValid?[Is queue valid?]"
    "IsQueueValid?" -->|No| "ReturnEarly"
    "IsQueueValid?" -->|Yes| "QueueSubmit[VkQueueSubmit]"
    "QueueSubmit" --> "MoveToSubmitted[Move pending to submitted]"
    "MoveToSubmitted" --> "ClearPending[Clear pending lists]"
    "ClearPending" --> "FlushCheck[Debug single submit flushing enabled?]"
    "FlushCheck" -->|Yes| "FlushQueue[Flush queue]"
    "FlushCheck" -->|No| "Return"
    "FlushQueue" --> "Return"
```

Sources: [renderdoc/driver/vulkan/vk_core.cpp:388-432](), [renderdoc/driver/vulkan/vk_core.cpp:471-513]()

---

## Queue Submission Flow: Application vs. Internal Commands

RenderDoc handles both application-submitted command buffers and its own internal commands in the queue submission process:

```mermaid
flowchart TD
    subgraph "Application Path"
        AppRecord["App: Record Commands"]
        AppSubmit["App: vkQueueSubmit"]
        SerializeSubmit["RenderDoc: Serialize Submission"]
        ForwardSubmit["RenderDoc: Forward to Real vkQueue"]
        GPUExec1["GPU: Command Execution"]
    end

    subgraph "Internal Path"
        InternalCmds["RenderDoc: Internal Commands"]
        GetNextCmd["GetNextCmd()"]
        PendingAdd["Add to pendingcmds"]
        SubmitCmds["SubmitCmds()"]
        MoveSubmitted["Move to submittedcmds"]
        GPUExec2["GPU: Command Execution"]
        FlushQ["FlushQ()"]
        Recycle["Recycle to freecmds"]
    end

    AppRecord --> AppSubmit
    AppSubmit --> SerializeSubmit
    SerializeSubmit --> ForwardSubmit
    ForwardSubmit --> GPUExec1

    InternalCmds --> GetNextCmd
    GetNextCmd --> PendingAdd
    PendingAdd --> SubmitCmds
    SubmitCmds --> MoveSubmitted
    MoveSubmitted --> GPUExec2
    GPUExec2 --> FlushQ
    FlushQ --> Recycle
```

Sources: [renderdoc/driver/vulkan/vk_core.cpp:388-513](), [renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp:170-635]()

---

## Managing Command Buffer State During Replay

During replay, RenderDoc recreates and records command buffers from serialized capture data, optionally invoking callbacks for each command:

- Reads submission info from capture.
- Creates command buffers and begins recording.
- Processes serialized commands, injecting calls to callbacks if enabled.
- Ends command buffer recording.
- Submits command buffers to the queue.

#### Diagram: Command Buffer Replay Flow

```mermaid
flowchart TD
    "Start[Replay Phase]" --> "ReadSubmit[Read submission from capture]"
    "ReadSubmit" --> "CreateCBs[Recreate command buffers]"
    "CreateCBs" --> "BeginCB[Begin command buffers]"
    "BeginCB" --> "ProcessCmds[Process commands in order]"
    "ProcessCmds" --> "CheckCB[Is callback set?]"
    "CheckCB" -->|Yes| "CallCB[Invoke pre-command callback]"
    "CheckCB" -->|No| "SkipCB[Skip callback]"
    "CallCB" --> "ExecuteCmd[Execute command]"
    "SkipCB" --> "ExecuteCmd"
    "ExecuteCmd" --> "MoreCmds[More commands?]"
    "MoreCmds" -->|Yes| "ProcessCmds"
    "MoreCmds" -->|No| "EndCB[End command buffers]"
    "EndCB" --> "QueueSubmit[Submit to queue]"
```

Sources: [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp:30-105](), [renderdoc/driver/vulkan/vk_core.cpp:684-727]()

---

## Conclusion

RenderDoc's Vulkan command processing is a multi-layered system involving:

- Interception and serialization of command buffer recording calls.
- Shadow state tracking for accurate replay and debugging.
- Management of internal command buffers for various internal operations.
- Serialization and processing of `vkQueueSubmit`.
- Callback and replay logic to modify or inspect commands during replay.

This architecture enables RenderDoc to provide detailed frame captures with full reproducibility and rich debugging features while maintaining performant capture and replay.

Sources: [renderdoc/driver/vulkan/vk_core.h:285-326](), [renderdoc/driver/vulkan/vk_core.cpp:106-177]()

---

# Page: Vulkan Shader Feedback

# Vulkan Shader Feedback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderdoc/CMakeLists.txt](renderdoc/CMakeLists.txt)
- [renderdoc/data/embedded_files.h](renderdoc/data/embedded_files.h)
- [renderdoc/data/glsl/pixelhistory_mscopy.comp](renderdoc/data/glsl/pixelhistory_mscopy.comp)
- [renderdoc/data/glsl/pixelhistory_mscopy_depth.comp](renderdoc/data/glsl/pixelhistory_mscopy_depth.comp)
- [renderdoc/data/glsl/pixelhistory_primid.frag](renderdoc/data/glsl/pixelhistory_primid.frag)
- [renderdoc/data/renderdoc.rc](renderdoc/data/renderdoc.rc)
- [renderdoc/data/resource.h](renderdoc/data/resource.h)
- [renderdoc/driver/d3d12/d3d12_dxil_debug.cpp](renderdoc/driver/d3d12/d3d12_dxil_debug.cpp)
- [renderdoc/driver/d3d12/d3d12_dxil_debug.h](renderdoc/driver/d3d12/d3d12_dxil_debug.h)
- [renderdoc/driver/d3d12/d3d12_shader_feedback.cpp](renderdoc/driver/d3d12/d3d12_shader_feedback.cpp)
- [renderdoc/driver/d3d12/d3d12_shaderdebug.h](renderdoc/driver/d3d12/d3d12_shaderdebug.h)
- [renderdoc/driver/gl/gl_pixelhistory.cpp](renderdoc/driver/gl/gl_pixelhistory.cpp)
- [renderdoc/driver/shaders/dxil/dxil_bytecode.cpp](renderdoc/driver/shaders/dxil/dxil_bytecode.cpp)
- [renderdoc/driver/shaders/dxil/dxil_bytecode.h](renderdoc/driver/shaders/dxil/dxil_bytecode.h)
- [renderdoc/driver/shaders/dxil/dxil_bytecode_editor.cpp](renderdoc/driver/shaders/dxil/dxil_bytecode_editor.cpp)
- [renderdoc/driver/shaders/dxil/dxil_bytecode_editor.h](renderdoc/driver/shaders/dxil/dxil_bytecode_editor.h)
- [renderdoc/driver/shaders/dxil/dxil_common.h](renderdoc/driver/shaders/dxil/dxil_common.h)
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp](renderdoc/driver/shaders/dxil/dxil_debug.cpp)
- [renderdoc/driver/shaders/dxil/dxil_debug.h](renderdoc/driver/shaders/dxil/dxil_debug.h)
- [renderdoc/driver/shaders/dxil/dxil_debuginfo.cpp](renderdoc/driver/shaders/dxil/dxil_debuginfo.cpp)
- [renderdoc/driver/shaders/dxil/dxil_debuginfo.h](renderdoc/driver/shaders/dxil/dxil_debuginfo.h)
- [renderdoc/driver/shaders/dxil/dxil_disassemble.cpp](renderdoc/driver/shaders/dxil/dxil_disassemble.cpp)
- [renderdoc/driver/shaders/dxil/dxil_reflect.cpp](renderdoc/driver/shaders/dxil/dxil_reflect.cpp)
- [renderdoc/driver/shaders/dxil/dxil_stringise.cpp](renderdoc/driver/shaders/dxil/dxil_stringise.cpp)
- [renderdoc/driver/shaders/dxil/llvm_common.h](renderdoc/driver/shaders/dxil/llvm_common.h)
- [renderdoc/driver/shaders/dxil/llvm_encoder.cpp](renderdoc/driver/shaders/dxil/llvm_encoder.cpp)
- [renderdoc/driver/shaders/dxil/llvm_encoder.h](renderdoc/driver/shaders/dxil/llvm_encoder.h)
- [renderdoc/driver/vulkan/vk_shader_cache.cpp](renderdoc/driver/vulkan/vk_shader_cache.cpp)
- [renderdoc/driver/vulkan/vk_shader_cache.h](renderdoc/driver/vulkan/vk_shader_cache.h)
- [renderdoc/driver/vulkan/vk_shader_feedback.cpp](renderdoc/driver/vulkan/vk_shader_feedback.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_shader_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_shader_funcs.cpp)
- [renderdoc/renderdoc.vcxproj](renderdoc/renderdoc.vcxproj)
- [renderdoc/renderdoc.vcxproj.filters](renderdoc/renderdoc.vcxproj.filters)

</details>



The Vulkan Shader Feedback system in RenderDoc enables the capture, extraction, and inspection of intermediate shader stage outputs from the Vulkan graphics pipeline. Its primary use is to retrieve post-vertex shader (PostVS) data—such as positions, normals, and other vertex attributes—for visualization and debugging in the RenderDoc UI. For general mesh viewing, see page [5.3].

## System Overview

Vulkan does not natively expose intermediate shader outputs (such as those after the vertex, tessellation, or geometry stages). To address this, RenderDoc implements a shader instrumentation and buffer capture system that:

1. Extracts the original SPIR-V shader code.
2. Analyzes and transforms the SPIR-V to emit outputs to storage buffers.
3. Executes the transformed shader to capture the outputs.
4. Reads back the buffer data for inspection and visualization.

### Diagram: High-Level Shader Feedback Data Flow

```mermaid
flowchart TD
    subgraph "VulkanShaderFeedback"
        "SPIR-V_Original"["Original SPIR-V Shader"] --> "SPIRV_Analysis"["SPIR-V Analysis (SPIRVReflector)"]
        "SPIRV_Analysis" --> "SPIRV_Transform"["SPIR-V Transformation (SPIRVEditor)"]
        "SPIRV_Transform" --> "PatchedShader"["Patched Compute Shader"]
        "PatchedShader" --> "ShaderExecution"["Shader Execution (VulkanReplay::InitPostVSBuffers)"]
        "ShaderExecution" --> "BufferCapture"["Buffer Capture (VulkanReplay::GetPostVSData)"]
        "BufferCapture" --> "Readback"["Buffer Readback"]
        "Readback" --> "UI"["UI Visualization"]
    end
```
Sources: [renderdoc/driver/vulkan/vk_postvs.cpp](), [renderdoc/driver/shaders/spirv/spirv_reflect.cpp](), [renderdoc/driver/shaders/spirv/spirv_editor.cpp]()


## SPIR-V Transformation and Instrumentation

The core of Vulkan Shader Feedback is the transformation of original SPIR-V shaders into instrumented compute shaders that write their outputs to storage buffers. This process is performed at capture or replay time and involves several steps:

### Diagram: SPIR-V Transformation Pipeline

```mermaid
flowchart TD
    "ParseSPIRV"["Parse SPIR-V (SPIRVReflector::Parse)"] --> "IdentifyIO"["Identify IO Signatures"]
    "IdentifyIO" --> "CreateBuffers"["Create Output Buffers"]
    "IdentifyIO" --> "ModifyVars"["Modify Interface Variables"]
    "CreateBuffers" --> "RewriteExec"["Rewrite Execution Model (to GLCompute)"]
    "ModifyVars" --> "RewriteExec"
    "RewriteExec" --> "InjectWrites"["Inject Output Writes"]
    "InjectWrites" --> "GenerateShader"["Generate Patched Shader"]
```

Sources: [renderdoc/driver/vulkan/vk_postvs.cpp](), [renderdoc/driver/shaders/spirv/spirv_editor.cpp](), [renderdoc/driver/shaders/spirv/spirv_reflect.cpp]()

### Key Steps

- **SPIR-V Parsing and Analysis**: The original shader is parsed using `SPIRVReflector` to identify input/output variables, types, and decorations.
- **Interface Variable Modification**: Input/output variables are converted to use storage buffers or private storage as needed.
- **Buffer Creation**: Output buffers are created to match the structure of the shader outputs. For indexed draws, index buffers are also created.
- **Execution Model Rewriting**: The shader's execution model is changed to `GLCompute`, and the entry point is adapted for compute dispatch.
- **Output Write Injection**: Code is injected to write the outputs to the storage buffer, indexed by vertex or primitive ID.
- **Patched Shader Generation**: The final instrumented shader is generated and executed to capture the outputs.

Sources: [renderdoc/driver/vulkan/vk_postvs.cpp](), [renderdoc/driver/shaders/spirv/spirv_editor.cpp](), [renderdoc/driver/shaders/spirv/spirv_reflect.cpp]()


## Architecture and Code Entities

The Vulkan Shader Feedback system is implemented across several core classes and functions. The following diagram maps the main system responsibilities to code entities.

### Diagram: System-to-Code Entity Mapping

```mermaid
classDiagram
    class "WrappedVulkan" {
        +InitPostVSBuffers()
        +FetchVSOutput()
        +FetchTessGSOutput()
    }
    class "VulkanReplay" {
        +InitPostVSBuffers()
        +GetPostVSData()
    }
    class "SPIRVEditor" {
        +Parse()
        +Prepare()
        +AddOperation()
        +AddBufferVariable()
    }
    class "SPIRVReflector" {
        +Parse()
        +MakeReflection()
    }
    class "PostVSData" {
        +numIndices
        +vertexData
        +indices
        +hasPosOut
    }

    "WrappedVulkan" --> "VulkanReplay" : "owns"
    "VulkanReplay" --> "SPIRVEditor" : "modifies shaders"
    "VulkanReplay" --> "SPIRVReflector" : "analyzes shaders"
    "VulkanReplay" --> "PostVSData" : "populates"
```

Sources: [renderdoc/driver/vulkan/vk_postvs.cpp](), [renderdoc/driver/shaders/spirv/spirv_editor.h](), [renderdoc/driver/shaders/spirv/spirv_reflect.h]()

### Component Roles

| Component         | Code Entity / File                                      | Responsibility                                                                 |
|-------------------|--------------------------------------------------------|-------------------------------------------------------------------------------|
| SPIR-V Editor     | `SPIRVEditor` ([renderdoc/driver/shaders/spirv/spirv_editor.cpp]()) | Manipulates SPIR-V bytecode, injects buffer writes, rewrites execution model. |
| SPIR-V Reflector  | `SPIRVReflector` ([renderdoc/driver/shaders/spirv/spirv_reflect.cpp]()) | Analyzes shader structure, IO variables, and built-ins.                       |
| Buffer Management | `VulkanReplay::InitPostVSBuffers`, `VulkanReplay::GetPostVSData` ([renderdoc/driver/vulkan/vk_postvs.cpp]()) | Allocates, manages, and reads back Vulkan buffers for output capture.          |
| Patching System   | `VulkanReplay`, `SPIRVEditor` ([renderdoc/driver/vulkan/vk_postvs.cpp](), [renderdoc/driver/shaders/spirv/spirv_editor.cpp]()) | Transforms shaders for each stage and draw type.                               |

Sources: [renderdoc/driver/vulkan/vk_postvs.cpp](), [renderdoc/driver/shaders/spirv/spirv_editor.cpp](), [renderdoc/driver/shaders/spirv/spirv_reflect.cpp]()


## Data Flow and Buffer Structure

The shader feedback system uses Vulkan storage buffers to capture outputs from instrumented shaders. The buffer structure is designed to match the output signature of the original shader stage.

### Diagram: Buffer Capture and Flow

```mermaid
flowchart TD
    "VS"["Vertex Shader"] -->|"Instrumented"| "VS_Capture"["VS Output Capture (buffer write)"]
    "VS_Capture" --> "VS_Buffer"["VS Output Buffer"]
    "GS"["Geometry Shader"] -->|"Instrumented"| "GS_Capture"["GS Output Capture"]
    "GS_Capture" --> "GS_Buffer"["GS Output Buffer"]
    "TS"["Tessellation Shader"] -->|"Instrumented"| "TS_Capture"["TS Output Capture"]
    "TS_Capture" --> "TS_Buffer"["TS Output Buffer"]
    "VS_Buffer" --> "UI"["UI"]
    "GS_Buffer" --> "UI"
    "TS_Buffer" --> "UI"
```

### Buffer Types

- **Vertex Output Buffer**: Contains per-vertex attributes, structured to match the shader outputs. Indexed by vertex or invocation ID.
- **Index Buffer**: For indexed draws, maps draw indices to vertex data for primitive reconstruction.
- **Metadata Buffer**: Stores stride, format, and attribute mapping information for correct interpretation.

Sources: [renderdoc/driver/vulkan/vk_postvs.cpp]()


## Buffer Structure and Memory Management

Shader output data is captured in storage buffers (SSBOs) with a structure that matches the shader's output interface. Proper alignment and memory management are required for correct and efficient capture.

### Diagram: Output Buffer Structure

```mermaid
graph TD
    "SSBO"["Storage Buffer (SSBO)"] --> "VertexStruct"["Vertex Structure"]
    "VertexStruct" --> "RuntimeArray"["Runtime Array"]
    "RuntimeArray" -->|"per-vertex"| "AttrA"["Attribute A"]
    "RuntimeArray" -->|"per-vertex"| "AttrB"["Attribute B"]
    "RuntimeArray" -->|"per-vertex"| "AttrC"["Attribute C"]
```

- **Vertex Output Buffer**: SSBO with a struct containing all output attributes, aligned for each type.
- **Index Buffer**: For indexed draws, stores index mapping.
- **Workgroup Optimization**: Compute shader workgroup sizes and buffer layouts are chosen for efficient memory access.

Sources: [renderdoc/driver/vulkan/vk_postvs.cpp]()


## Transform Feedback (XFB) Integration

On platforms supporting Vulkan transform feedback (XFB), RenderDoc can use native XFB to capture vertex shader outputs, as an alternative to shader patching.

### Diagram: XFB Data Capture Flow

```mermaid
flowchart TD
    "OriginalShader"["Original Shader"] --> "AddXFB"["Add XFB Annotations"]
    "AddXFB" --> "PatchedShader"["XFB-Enabled Shader"]
    "PatchedShader" --> "Execute"["Execute Shader"]
    "Execute" --> "XFBBuffers"["XFB Buffers"]
    "Execute" --> "XFBQuery"["XFB Query"]
    "XFBBuffers" --> "Readback"["Read Buffer Data"]
    "XFBQuery" -->|"counts"| "Readback"
```

- XFB annotations are added to shader outputs.
- XFB buffers and queries are set up for capture.
- Data is read back after execution.

Sources: [renderdoc/driver/shaders/spirv/spirv_reflect.cpp]()


## Implementation Considerations

The shader feedback system must address several technical challenges:

- **Stage-Specific Output Handling**: Different shader stages (VS, GS, TES) have different output semantics and data layouts.
- **Multiview and Instancing**: Properly captures data for multiview rendering and instanced draws.
- **Type and Format Conversion**: Handles conversion between shader types (e.g., float, int, half) and buffer storage formats.
- **Memory Alignment and Packing**: Ensures correct struct packing and alignment for all output attributes.
- **Hardware and Driver Variability**: Adapts to differences in Vulkan driver behavior and hardware capabilities.

Sources: [renderdoc/driver/vulkan/vk_postvs.cpp]()


## Integration with RenderDoc UI

Captured shader feedback data is exposed in the RenderDoc UI for inspection and debugging:

- **Mesh Viewer**: Displays captured vertex data as a mesh, with per-vertex attributes.
- **Buffer Viewer**: Shows raw buffer contents, formatted according to the captured structure.
- **Attribute Mapping**: Maps SPIR-V built-ins and user variables to UI columns.
- **Shader Debugging**: Links captured outputs to shader debugging sessions for correlation.

Sources: [renderdoc/driver/vulkan/vk_postvs.cpp](), [renderdoc/driver/shaders/spirv/spirv_reflect.cpp]()


## Conclusion

The Vulkan Shader Feedback system provides crucial debugging capabilities for Vulkan applications, enabling developers to inspect shader outputs that would otherwise be inaccessible. Through sophisticated SPIR-V transformation and buffer management, it extracts and presents shader data in a format that helps identify rendering issues and understand the graphics pipeline behavior.

---

# Page: D3D12 Driver

# D3D12 Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderdoc/driver/d3d11/d3d11_shader_cache.cpp](renderdoc/driver/d3d11/d3d11_shader_cache.cpp)
- [renderdoc/driver/d3d11/d3d11_shader_cache.h](renderdoc/driver/d3d11/d3d11_shader_cache.h)
- [renderdoc/driver/d3d12/d3d12_command_list.h](renderdoc/driver/d3d12/d3d12_command_list.h)
- [renderdoc/driver/d3d12/d3d12_command_list1_wrap.cpp](renderdoc/driver/d3d12/d3d12_command_list1_wrap.cpp)
- [renderdoc/driver/d3d12/d3d12_command_list4_wrap.cpp](renderdoc/driver/d3d12/d3d12_command_list4_wrap.cpp)
- [renderdoc/driver/d3d12/d3d12_command_list7_wrap.cpp](renderdoc/driver/d3d12/d3d12_command_list7_wrap.cpp)
- [renderdoc/driver/d3d12/d3d12_command_list_wrap.cpp](renderdoc/driver/d3d12/d3d12_command_list_wrap.cpp)
- [renderdoc/driver/d3d12/d3d12_command_queue.h](renderdoc/driver/d3d12/d3d12_command_queue.h)
- [renderdoc/driver/d3d12/d3d12_command_queue_wrap.cpp](renderdoc/driver/d3d12/d3d12_command_queue_wrap.cpp)
- [renderdoc/driver/d3d12/d3d12_commands.cpp](renderdoc/driver/d3d12/d3d12_commands.cpp)
- [renderdoc/driver/d3d12/d3d12_commands.h](renderdoc/driver/d3d12/d3d12_commands.h)
- [renderdoc/driver/d3d12/d3d12_common.cpp](renderdoc/driver/d3d12/d3d12_common.cpp)
- [renderdoc/driver/d3d12/d3d12_common.h](renderdoc/driver/d3d12/d3d12_common.h)
- [renderdoc/driver/d3d12/d3d12_device.cpp](renderdoc/driver/d3d12/d3d12_device.cpp)
- [renderdoc/driver/d3d12/d3d12_device.h](renderdoc/driver/d3d12/d3d12_device.h)
- [renderdoc/driver/d3d12/d3d12_device_wrap.cpp](renderdoc/driver/d3d12/d3d12_device_wrap.cpp)
- [renderdoc/driver/d3d12/d3d12_device_wrap4.cpp](renderdoc/driver/d3d12/d3d12_device_wrap4.cpp)
- [renderdoc/driver/d3d12/d3d12_device_wrap8.cpp](renderdoc/driver/d3d12/d3d12_device_wrap8.cpp)
- [renderdoc/driver/d3d12/d3d12_initstate.cpp](renderdoc/driver/d3d12/d3d12_initstate.cpp)
- [renderdoc/driver/d3d12/d3d12_manager.cpp](renderdoc/driver/d3d12/d3d12_manager.cpp)
- [renderdoc/driver/d3d12/d3d12_manager.h](renderdoc/driver/d3d12/d3d12_manager.h)
- [renderdoc/driver/d3d12/d3d12_resources.cpp](renderdoc/driver/d3d12/d3d12_resources.cpp)
- [renderdoc/driver/d3d12/d3d12_resources.h](renderdoc/driver/d3d12/d3d12_resources.h)
- [renderdoc/driver/d3d12/d3d12_serialise.cpp](renderdoc/driver/d3d12/d3d12_serialise.cpp)
- [renderdoc/driver/d3d12/d3d12_shader_cache.cpp](renderdoc/driver/d3d12/d3d12_shader_cache.cpp)
- [renderdoc/driver/d3d12/d3d12_shader_cache.h](renderdoc/driver/d3d12/d3d12_shader_cache.h)
- [renderdoc/driver/d3d12/d3d12_stringise.cpp](renderdoc/driver/d3d12/d3d12_stringise.cpp)
- [renderdoc/driver/d3d12/renderdoc_d3d12.vcxproj](renderdoc/driver/d3d12/renderdoc_d3d12.vcxproj)
- [renderdoc/driver/d3d12/renderdoc_d3d12.vcxproj.filters](renderdoc/driver/d3d12/renderdoc_d3d12.vcxproj.filters)
- [renderdoc/driver/dx/official/dxgidebug.h](renderdoc/driver/dx/official/dxgidebug.h)
- [renderdoc/driver/dxgi/dxgi_wrapped.cpp](renderdoc/driver/dxgi/dxgi_wrapped.cpp)
- [renderdoc/driver/dxgi/dxgi_wrapped.h](renderdoc/driver/dxgi/dxgi_wrapped.h)
- [renderdoc/driver/dxgi/renderdoc_dxgi.vcxproj](renderdoc/driver/dxgi/renderdoc_dxgi.vcxproj)
- [renderdoc/driver/dxgi/renderdoc_dxgi.vcxproj.filters](renderdoc/driver/dxgi/renderdoc_dxgi.vcxproj.filters)
- [renderdoc/driver/gl/CMakeLists.txt](renderdoc/driver/gl/CMakeLists.txt)
- [renderdoc/driver/gl/apple_gl_hook_defs.cpp](renderdoc/driver/gl/apple_gl_hook_defs.cpp)
- [renderdoc/driver/gl/renderdoc_gl.vcxproj](renderdoc/driver/gl/renderdoc_gl.vcxproj)
- [renderdoc/driver/gl/renderdoc_gl.vcxproj.filters](renderdoc/driver/gl/renderdoc_gl.vcxproj.filters)
- [renderdoc/driver/shaders/dxbc/renderdoc_dxbc.vcxproj](renderdoc/driver/shaders/dxbc/renderdoc_dxbc.vcxproj)
- [renderdoc/driver/shaders/dxbc/renderdoc_dxbc.vcxproj.filters](renderdoc/driver/shaders/dxbc/renderdoc_dxbc.vcxproj.filters)
- [renderdoc/driver/vulkan/imagestate_tests.cpp](renderdoc/driver/vulkan/imagestate_tests.cpp)

</details>



The D3D12 Driver in RenderDoc is responsible for intercepting, capturing, and replaying Direct3D 12 API calls. It provides a wrapper-based system that enables frame capture, resource tracking, and replay for applications using the D3D12 graphics API. This driver integrates tightly with RenderDoc's core serialization and replay systems and supports advanced debugging and vendor-specific extensions.

## System Overview

The D3D12 driver is structured around wrapper classes that intercept all D3D12 API calls and reflect the application's device and resource usage. The principal class is `WrappedID3D12Device`, which wraps a real `ID3D12Device` and manages lifecycle, resource wrappers, and command queue wrappers. The driver makes extensive use of serialization mechanisms to record commands and state during capture and to replay those commands accurately.

### D3D12 Driver Core Entities and Relationships

```mermaid
classDiagram
    class "WrappedID3D12Device" {
        +ID3D12Device* m_pDevice
        +D3D12ResourceManager* m_ResourceManager
        +D3D12Replay* m_Replay
        +Create()
        +CreateCommandQueue()
        +CreateCommandList()
    }
    class "D3D12ResourceManager" {
        +AddLiveResource()
        +GetLiveResource()
        +AddWrapper()
        +RemoveWrapper()
    }
    class "D3D12Replay" {
        +ReplayLog()
        +GetDebugManager()
    }
    class "WrappedID3D12CommandQueue" {
        +ID3D12CommandQueue* m_pReal
        +ExecuteCommandLists()
    }
    class "WrappedID3D12GraphicsCommandList" {
        +ID3D12GraphicsCommandList* m_pList
        +Close()
        +Reset()
    }
    class "D3D12DebugManager" {
        +PixelHistory()
        +CreateShaderDebugData()
    }

    "WrappedID3D12Device" --> "D3D12ResourceManager" : owns
    "WrappedID3D12Device" --> "D3D12Replay" : owns
    "WrappedID3D12Device" --> "WrappedID3D12CommandQueue" : creates
    "WrappedID3D12Device" --> "WrappedID3D12GraphicsCommandList" : creates
    "D3D12Replay" --> "D3D12DebugManager" : uses
```

Sources:  
- [renderdoc/driver/d3d12/d3d12_device.h:88-139]()  
- [renderdoc/driver/d3d12/d3d12_device.cpp:519-874]()  
- [renderdoc/driver/d3d12/d3d12_manager.h:36-56]()

## Device Wrapping and Initialization

`WrappedID3D12Device` wraps the application's `ID3D12Device` and intercepts all creation and API calls. This wrapper implements all known D3D12 device interface versions for compatibility and feature support. Subordinate objects such as command queues, command lists, and resources are wrapped similarly.

### Device Wrapping and Object Flow

```mermaid
flowchart TD
    subgraph "Application"
        App["Application Code"]
    end

    subgraph "RenderDoc D3D12 Driver"
        WrappedDev["WrappedID3D12Device"]
        ResMgr["D3D12ResourceManager"]
        CmdQueue["WrappedID3D12CommandQueue"]
        CmdList["WrappedID3D12GraphicsCommandList"]
        Resources["Wrapped Resources (Buffers, Textures, etc.)"]
    end

    subgraph "D3D12 Runtime"
        D3D12Dev["ID3D12Device"]
        D3D12Queue["ID3D12CommandQueue"]
        D3D12List["ID3D12GraphicsCommandList"]
        D3D12Res["D3D12 Resources"]
    end

    App -- "API Calls" --> WrappedDev
    WrappedDev -- "Wrapped Calls" --> D3D12Dev
    WrappedDev -- "Manages" --> ResMgr
    WrappedDev -- "Creates" --> CmdQueue
    WrappedDev -- "Creates" --> CmdList
    WrappedDev -- "Creates" --> Resources
    CmdQueue -- "Wrapped Calls" --> D3D12Queue
    CmdList -- "Wrapped Calls" --> D3D12List
    Resources -- "Wrapped Access" --> D3D12Res
```

### Device Initialization

During device creation, the driver intercepts the call, wraps the device, and initializes internal structures such as resource managers, command queue pools, descriptor heap tracking, vendor extension wrappers (NVIDIA NVAPI, AMD AGS), and debug layers if enabled. This initialization ensures that all subsequent resources and commands are fully tracked, enabling capture and replay fidelity.

Sources:  
- [renderdoc/driver/d3d12/d3d12_device.cpp:520-772]()  
- [renderdoc/driver/d3d12/d3d12_device.cpp:986-1001]()  
- [renderdoc/driver/d3d12/d3d12_device.h:555-653]()

## Resource Management

RenderDoc tracks all D3D12 resources via a dedicated resource manager class `D3D12ResourceManager`. Each live resource is wrapped in classes derived from `WrappedDeviceChild12`, which manage reference counting, wrapping/unwrapping of the real interface, and serialization.

### Resource Wrapping and Tracking

The resource manager maintains mappings between the real D3D12 resource pointers and their wrapper instances. Resources such as buffers, textures, heaps, pipeline states, descriptor heaps, and acceleration structures have specialized wrappers to serialize their state and initial contents at capture time.

```mermaid
classDiagram
    class "D3D12ResourceManager" {
        +GetResourceRecord(ResourceId)
        +AddResourceRecord(ResourceId)
        +AddLiveResource(ResourceId, ID3D12DeviceChild*)
        +RemoveWrapper(ID3D12DeviceChild*)
    }
    class "TrackedResource12" {
        +ResourceId m_ID
        +D3D12ResourceRecord* m_pRecord
        +GetResourceID()
        +GetResourceRecord()
    }
    class "WrappedDeviceChild12" {
        +ID3D12DeviceChild* m_pReal
        +WrappedID3D12Device* m_pDevice
        +QueryInterface()
        +AddRef()
        +Release()
    }
    class "WrappedID3D12Resource" {
        +ID3D12Resource* m_pReal
        +CreateAccStruct()
        +GetDesc()
        +Map()
        +Unmap()
    }
    class "WrappedID3D12DescriptorHeap" {
        +ID3D12DescriptorHeap* m_pReal
        +GetCPU()
        +GetGPU()
        +GetDescriptors()
    }

    "TrackedResource12" <|-- "WrappedDeviceChild12"
    "WrappedDeviceChild12" <|-- "WrappedID3D12Resource"
    "WrappedDeviceChild12" <|-- "WrappedID3D12DescriptorHeap"
    "D3D12ResourceManager" --> "TrackedResource12" : manages
```

The resource manager is also responsible for preparing initial states of resources at capture start, including copying readback buffers for query heaps and preserving descriptor heap contents. Sparse resources and acceleration structures receive specialized handling.

Sources:  
- [renderdoc/driver/d3d12/d3d12_resources.h:55-75]()  
- [renderdoc/driver/d3d12/d3d12_resources.h:80-272]()  
- [renderdoc/driver/d3d12/d3d12_manager.cpp:61-144]()  

### Descriptor Management

Descriptors are stored in arrays inside descriptor heap wrappers, with the type and contents tracked in `D3D12Descriptor` structures. Descriptor types include SRV, UAV, CBV, RTV, DSV, and Sampler descriptors. This management allows the driver to capture descriptor heap contents accurately and replay them, preserving GPU state.

```mermaid
flowchart TD
    subgraph "Descriptor Management"
        DescHeap["WrappedID3D12DescriptorHeap"]
        DescArray["D3D12Descriptor[]"]
        Desc["D3D12Descriptor"]
    end

    subgraph "Descriptor Types"
        SRV["Shader Resource View"]
        UAV["Unordered Access View"]
        CBV["Constant Buffer View"]
        RTV["Render Target View"]
        DSV["Depth Stencil View"]
        Sampler["Sampler"]
    end

    DescHeap -- "Contains" --> DescArray
    DescArray -- "Contains" --> Desc
    Desc -- "Can be" --> SRV
    Desc -- "Can be" --> UAV
    Desc -- "Can be" --> CBV
    Desc -- "Can be" --> RTV
    Desc -- "Can be" --> DSV
    Desc -- "Can be" --> Sampler
```

Sources:  
- [renderdoc/driver/d3d12/d3d12_manager.h:182-316]()  
- [renderdoc/driver/d3d12/d3d12_manager.cpp:61-535]()  

## Command Handling

D3D12 commands are intercepted at both the command list and command queue levels. This interception allows the operations to be serialized during capture and replayed precisely.

### Command List Wrapping and Serialization

`WrappedID3D12GraphicsCommandList` intercepts all command calls including draw calls, resource transitions, descriptor bindings, and command list closes. Each intercepted method forwards the call to the real underlying D3D12 command list while also serializing the call parameters and resources referenced for later replay.

#### Command List Call Flow

```mermaid
sequenceDiagram
    participant "App" as "Application"
    participant "WrappedID3D12GraphicsCommandList" as "WrappedID3D12GraphicsCommandList"
    participant "WrappedID3D12Device" as "WrappedID3D12Device"
    participant "D3D12ResourceManager" as "D3D12ResourceManager"
    participant "ID3D12GraphicsCommandList" as "ID3D12GraphicsCommandList"

    "App"->>"WrappedID3D12GraphicsCommandList": "DrawInstanced()"
    "WrappedID3D12GraphicsCommandList"->>"WrappedID3D12GraphicsCommandList": "SERIALISE_TIME_CALL()"
    "WrappedID3D12GraphicsCommandList"->>"ID3D12GraphicsCommandList": "DrawInstanced()"
    "WrappedID3D12GraphicsCommandList"->>"WrappedID3D12GraphicsCommandList": "Serialise_DrawInstanced()"
    "WrappedID3D12GraphicsCommandList"->>"D3D12ResourceManager": "MarkResourceFrameReferenced()"

    "App"->>"WrappedID3D12GraphicsCommandList": "ResourceBarrier()"
    "WrappedID3D12GraphicsCommandList"->>"WrappedID3D12GraphicsCommandList": "SERIALISE_TIME_CALL()"
    "WrappedID3D12GraphicsCommandList"->>"ID3D12GraphicsCommandList": "ResourceBarrier()"
    "WrappedID3D12GraphicsCommandList"->>"WrappedID3D12GraphicsCommandList": "Serialise_ResourceBarrier()"

    "App"->>"WrappedID3D12GraphicsCommandList": "Close()"
    "WrappedID3D12GraphicsCommandList"->>"ID3D12GraphicsCommandList": "Close()"
    "WrappedID3D12GraphicsCommandList"->>"WrappedID3D12GraphicsCommandList": "Serialise_Close()"
    "WrappedID3D12GraphicsCommandList"->>"WrappedID3D12Device": "m_ListRecord->Bake()"
```

Sources:  
- [renderdoc/driver/d3d12/d3d12_command_list_wrap.cpp:36-137]()  
- [renderdoc/driver/d3d12/d3d12_command_list_wrap.cpp:458-565]()  
- [renderdoc/driver/d3d12/d3d12_command_list.h:184-380]()

### Command Queue Wrapping

Commands submitted through `WrappedID3D12CommandQueue` are similarly serialized. Calls like `ExecuteCommandLists`, `Signal`, and `Wait` are intercepted, serialized, and forwarded to the real command queue, allowing the replay system to track command list execution order and synchronize GPU execution.

#### Command Queue Call Flow

```mermaid
sequenceDiagram
    participant "App" as "Application"
    participant "WrappedID3D12CommandQueue" as "WrappedID3D12CommandQueue"
    participant "WrappedID3D12Device" as "WrappedID3D12Device"
    participant "ID3D12CommandQueue" as "ID3D12CommandQueue"

    "App"->>"WrappedID3D12CommandQueue": "ExecuteCommandLists()"
    "WrappedID3D12CommandQueue"->>"WrappedID3D12CommandQueue": "SERIALISE_TIME_CALL()"
    "WrappedID3D12CommandQueue"->>"ID3D12CommandQueue": "ExecuteCommandLists()"
    "WrappedID3D12CommandQueue"->>"WrappedID3D12CommandQueue": "Serialise_ExecuteCommandLists()"

    "App"->>"WrappedID3D12CommandQueue": "Signal()"
    "WrappedID3D12CommandQueue"->>"WrappedID3D12CommandQueue": "SERIALISE_TIME_CALL()"
    "WrappedID3D12CommandQueue"->>"ID3D12CommandQueue": "Signal()"
    "WrappedID3D12CommandQueue"->>"WrappedID3D12CommandQueue": "Serialise_Signal()"

    "App"->>"WrappedID3D12CommandQueue": "Wait()"
    "WrappedID3D12CommandQueue"->>"WrappedID3D12CommandQueue": "SERIALISE_TIME_CALL()"
    "WrappedID3D12CommandQueue"->>"ID3D12CommandQueue": "Wait()"
    "WrappedID3D12CommandQueue"->>"WrappedID3D12CommandQueue": "Serialise_Wait()"
```

Sources:  
- [renderdoc/driver/d3d12/d3d12_command_queue_wrap.cpp:33-69]()  
- [renderdoc/driver/d3d12/d3d12_command_queue.h:44-106]()

## Capture Process

The driver captures API calls at the wrapper level. Calls are serialized into a capture log on the CPU side, recording command list contents, resource states, and descriptor information. The resource manager ensures all relevant resources are tracked and serialized as initial contents.

### D3D12 Capture Workflow

```mermaid
flowchart TD
    "Start"["Application Launches"] --> "RenderDocHook"["RenderDoc Hooks D3D12 API"]
    "RenderDocHook" --> "CreateWrappedID3D12Device"["Create WrappedID3D12Device"]
    "CreateWrappedID3D12Device" --> "SetupResourceTracking"["Set up Resource Tracking"]
    "SetupResourceTracking" --> "WaitForCapture"["Wait for Capture Trigger"]

    "WaitForCapture" --> "StartCapture"["Start Capture"]
    "StartCapture" --> "InterceptAPICalls"["Intercept API Calls"]
    "InterceptAPICalls" --> "SerializeCalls"["Serialize Calls"]
    "SerializeCalls" --> "TrackResourceUsage"["Track Resource Usage"]

    "TrackResourceUsage" --> "EndCapture"["End Capture"]
    "EndCapture" --> "WriteCaptureFile"["Write Capture File"]
    "WriteCaptureFile" --> "WaitForCapture"
```

Sources:  
- [renderdoc/driver/d3d12/d3d12_device.cpp:520-789]()  
- [renderdoc/driver/d3d12/d3d12_device_wrap.cpp:491-562]()  
- [renderdoc/driver/d3d12/d3d12_command_list_wrap.cpp:115-137]()

## Replay System

On replay, captured API calls and resource states are deserialized and reconstructed on a replay device. The driver restores resources' initial states, re-executes commands in order, and enables advanced debugging features such as shader debugging and pixel history.

### D3D12 Replay Workflow

```mermaid
flowchart TD
    "LoadCaptureFile"["Load Capture File"] --> "CreateReplayDevice"["Create Replay Device"]
    "CreateReplayDevice" --> "ReadSerializedChunks"["Read Serialized Chunks"]
    "ReadSerializedChunks" --> "ReplayInitialStates"["Replay Initial States"]
    "ReplayInitialStates" --> "ReplayDrawCalls"["Replay Draw Calls"]

    "ReplayDrawCalls" --> "EnableDebugFeatures"["Enable Debug Features"]
    "EnableDebugFeatures" --> "ShaderDebugging"["Shader Debugging"]
    "EnableDebugFeatures" --> "PixelHistory"["Pixel History"]
    "EnableDebugFeatures" --> "ResourceInspection"["Resource Inspection"]
```

Sources:  
- [renderdoc/driver/d3d12/d3d12_replay.cpp]()  
- [renderdoc/driver/d3d12/d3d12_command_list_wrap.cpp:140-367]()  
- [renderdoc/driver/d3d12/d3d12_initstate.cpp:83-403]()

## Feature Support and Extensions

### Device Version Support

The driver supports all major D3D12 device interface versions from `ID3D12Device` through `ID3D12Device15`. Through `QueryInterface` implementations, the wrapper can supply the correct interface, ensuring compatibility with applications using newer or older D3D12 features.

```mermaid
flowchart TD
    "WrappedID3D12Device"["WrappedID3D12Device"] -- "Wraps" --> "ID3D12Device"
    "WrappedID3D12Device" -- "QueryInterface" --> "ID3D12Device1"
    "WrappedID3D12Device" -- "QueryInterface" --> "ID3D12Device2"
    "WrappedID3D12Device" -- "QueryInterface" --> "ID3D12Device3"
    "WrappedID3D12Device" -- "QueryInterface" --> "ID3D12Device4"
    "WrappedID3D12Device" -- "QueryInterface" --> "ID3D12Device5"
    "WrappedID3D12Device" -- "QueryInterface" --> "ID3D12Device6"
    "WrappedID3D12Device" -- "QueryInterface" --> "ID3D12Device7"
    "WrappedID3D12Device" -- "QueryInterface" --> "ID3D12Device8"
    "WrappedID3D12Device" -- "QueryInterface" --> "ID3D12Device9"
```

Sources:  
- [renderdoc/driver/d3d12/d3d12_device.h:555-653]()  
- [renderdoc/driver/d3d12/d3d12_device.cpp:556-598]()  
- [renderdoc/driver/d3d12/d3d12_device.cpp:1003-1272]()

### Vendor Extensions

Support for vendor extensions is provided via `WrappedNVAPI12` (for NVIDIA NVAPI) and `WrappedAGS12` (for AMD AGS). These wrappers expose vendor-specific APIs and hook extensions calls, including pipeline creation and shader extensions.

```mermaid
classDiagram
    class "WrappedID3D12Device" {
        +m_WrappedNVAPI
        +m_WrappedAGS
        +SetShaderExtUAV()
    }
    class "WrappedNVAPI12" {
        +SetShaderExtUAV()
        +ProcessCreatedGraphicsPipelineState()
        +ProcessCreatedComputePipelineState()
    }
    class "WrappedAGS12" {
        +SetShaderExtUAV()
        +CreateD3D12()
    }
    "WrappedID3D12Device" --> "WrappedNVAPI12" : contains
    "WrappedID3D12Device" --> "WrappedAGS12" : contains
```

Sources:  
- [renderdoc/driver/d3d12/d3d12_device.h:377-490]()  
- [renderdoc/driver/d3d12/d3d12_device.cpp:408-520]()

## Error Handling and Debugging

For debug and error reporting, the driver wraps debug interfaces such as `ID3D12InfoQueue`, `ID3D12DebugDevice`, and device-removed extended data (DRED) interfaces. `DummyID3D12InfoQueue` acts as a no-op fallback when the real interface is unavailable. The driver integrates D3D12 validation layers and GPU-based validation.

### Debug Interface Wrapping and Features

```mermaid
flowchart TD
    subgraph "Debug Interfaces"
        "ID3D12InfoQueue"["ID3D12InfoQueue"]
        "ID3D12DebugDevice"["ID3D12DebugDevice"]
        "ID3D12DeviceRemovedExtendedData"["ID3D12DeviceRemovedExtendedData"]
    end

    subgraph "RenderDoc Wrappers"
        "DummyID3D12InfoQueue"["DummyID3D12InfoQueue"]
        "WrappedID3D12DebugDevice"["WrappedID3D12DebugDevice"]
        "WrappedDRED"["WrappedDRED"]
    end

    subgraph "Debug Features"
        "ValidationLayer"["D3D12 Validation Layer"]
        "GPUValidation"["GPU-Based Validation"]
        "DREDReporting"["DRED Crash Reporting"]
    end

    "DummyID3D12InfoQueue" --> "ID3D12InfoQueue"
    "WrappedID3D12DebugDevice" --> "ID3D12DebugDevice"
    "WrappedDRED" --> "ID3D12DeviceRemovedExtendedData"

    "ID3D12InfoQueue" --> "ValidationLayer"
    "ID3D12DebugDevice" --> "GPUValidation"
    "ID3D12DeviceRemovedExtendedData" --> "DREDReporting"
```

Sources:  
- [renderdoc/driver/d3d12/d3d12_device.h:104-320]()  
- [renderdoc/driver/d3d12/d3d12_device.cpp:87-171]()  
- [renderdoc/driver/d3d12/d3d12_device.cpp:189-271]()

## Pipeline State and Shader Management

Pipeline state objects (PSOs), root signatures, and shaders are wrapped and tracked to allow full replay. Shader bytecode and DXBC/DXIL metadata are managed to allow shader debugging and pipeline state introspection.

### Pipeline State and Shader Entities

```mermaid
classDiagram
    class "WrappedID3D12PipelineState" {
        +ID3D12PipelineState* m_pReal
        +D3D12_EXPANDED_PIPELINE_STATE_STREAM_DESC* graphics
        +D3D12_COMPUTE_PIPELINE_STATE_DESC* compute
        +FetchRootSig()
    }
    class "WrappedID3D12RootSignature" {
        +ID3D12RootSignature* m_pReal
        +D3D12RootSignature sig
    }
    class "WrappedID3D12Shader" {
        +ID3D12DeviceChild* shader
        +UINT m_DXBCByteLen
        +byte* m_DXBCBytes
        +AddShader()
    }
    class "D3D12ShaderCache" {
        +GetBuiltinShader()
        +MakeShaderModule()
    }

    "WrappedID3D12PipelineState" --> "WrappedID3D12RootSignature" : references
    "WrappedID3D12PipelineState" --> "WrappedID3D12Shader" : contains
    "WrappedID3D12Device" --> "D3D12ShaderCache" : uses
```

Sources:  
- [renderdoc/driver/d3d12/d3d12_resources.h:780-910]()  
- [renderdoc/driver/d3d12/d3d12_resources.cpp:1530-1650]()  
- [renderdoc/driver/d3d12/d3d12_device_wrap.cpp:492-646]()

## Integration with RenderDoc Core

The driver integrates with RenderDoc’s core capture and replay infrastructure. `WrappedID3D12Device` implements interfaces to control capture, while `D3D12Replay` provides replay functionality. The resource manager ties to the core serialization system for efficient data management.

### D3D12 Driver and RenderDoc Core Integration

```mermaid
flowchart TD
    subgraph "RenderDoc Core"
        "Core"["RenderDoc Core"]
        "Serialization"["Serialization System"]
        "FrameCapturer"["Frame Capturer"]
        "ReplayController"["Replay Controller"]
    end

    subgraph "D3D12 Driver"
        "WrappedID3D12Device"["WrappedID3D12Device"]
        "D3D12ResourceManager"["D3D12ResourceManager"]
        "D3D12Replay"["D3D12Replay"]
    end

    "Core" --> "FrameCapturer"
    "Core" --> "ReplayController"
    "WrappedID3D12Device" --> "FrameCapturer" : implements
    "D3D12Replay" --> "ReplayController" : implements
    "D3D12ResourceManager" --> "Serialization" : uses
```

Sources:  
- [renderdoc/driver/d3d12/d3d12_device.cpp:789-790]()  
- [renderdoc/driver/d3d12/d3d12_device.cpp:136-137]()  
- [renderdoc/driver/d3d12/d3d12_replay.cpp]()

## Summary

The D3D12 Driver is a comprehensive and fully featured implementation of the D3D12 API interception, capture, and replay system. It uses a robust wrapper and serialization approach to enable precise frame capture, resource tracking, and replay. It supports the broad feature set across multiple device versions, vendor-specific extensions, and debugging layers. Integration with RenderDoc core serialization and replay systems provides powerful tools for GPU debugging, shader viewing, and performance analysis.

---

This detailed documentation reveals the D3D12 driver's architecture, from device wrapping and resource management to command serialization and replay integration, providing a thorough technical overview for developers and maintainers of RenderDoc.

# End of D3D12 Driver Documentation

---

# Page: OpenGL Driver

# OpenGL Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderdoc/data/glsl_shaders.cpp](renderdoc/data/glsl_shaders.cpp)
- [renderdoc/data/glsl_shaders.h](renderdoc/data/glsl_shaders.h)
- [renderdoc/driver/d3d11/d3d11_rendertexture.cpp](renderdoc/driver/d3d11/d3d11_rendertexture.cpp)
- [renderdoc/driver/d3d12/d3d12_rendertexture.cpp](renderdoc/driver/d3d12/d3d12_rendertexture.cpp)
- [renderdoc/driver/gl/apple_gl_hook_defs.h](renderdoc/driver/gl/apple_gl_hook_defs.h)
- [renderdoc/driver/gl/cgl_dispatch_table.h](renderdoc/driver/gl/cgl_dispatch_table.h)
- [renderdoc/driver/gl/cgl_hooks.cpp](renderdoc/driver/gl/cgl_hooks.cpp)
- [renderdoc/driver/gl/cgl_platform.cpp](renderdoc/driver/gl/cgl_platform.cpp)
- [renderdoc/driver/gl/egl_dispatch_table.h](renderdoc/driver/gl/egl_dispatch_table.h)
- [renderdoc/driver/gl/egl_hooks.cpp](renderdoc/driver/gl/egl_hooks.cpp)
- [renderdoc/driver/gl/egl_platform.cpp](renderdoc/driver/gl/egl_platform.cpp)
- [renderdoc/driver/gl/gen_dispatch_table.py](renderdoc/driver/gl/gen_dispatch_table.py)
- [renderdoc/driver/gl/gl_common.cpp](renderdoc/driver/gl/gl_common.cpp)
- [renderdoc/driver/gl/gl_common.h](renderdoc/driver/gl/gl_common.h)
- [renderdoc/driver/gl/gl_debug.cpp](renderdoc/driver/gl/gl_debug.cpp)
- [renderdoc/driver/gl/gl_dispatch_table.h](renderdoc/driver/gl/gl_dispatch_table.h)
- [renderdoc/driver/gl/gl_dispatch_table_defs.h](renderdoc/driver/gl/gl_dispatch_table_defs.h)
- [renderdoc/driver/gl/gl_driver.cpp](renderdoc/driver/gl/gl_driver.cpp)
- [renderdoc/driver/gl/gl_driver.h](renderdoc/driver/gl/gl_driver.h)
- [renderdoc/driver/gl/gl_hooks.cpp](renderdoc/driver/gl/gl_hooks.cpp)
- [renderdoc/driver/gl/gl_initstate.cpp](renderdoc/driver/gl/gl_initstate.cpp)
- [renderdoc/driver/gl/gl_manager.cpp](renderdoc/driver/gl/gl_manager.cpp)
- [renderdoc/driver/gl/gl_manager.h](renderdoc/driver/gl/gl_manager.h)
- [renderdoc/driver/gl/gl_renderstate.cpp](renderdoc/driver/gl/gl_renderstate.cpp)
- [renderdoc/driver/gl/gl_renderstate.h](renderdoc/driver/gl/gl_renderstate.h)
- [renderdoc/driver/gl/gl_rendertexture.cpp](renderdoc/driver/gl/gl_rendertexture.cpp)
- [renderdoc/driver/gl/gl_resources.cpp](renderdoc/driver/gl/gl_resources.cpp)
- [renderdoc/driver/gl/gl_resources.h](renderdoc/driver/gl/gl_resources.h)
- [renderdoc/driver/gl/gl_shader_refl.cpp](renderdoc/driver/gl/gl_shader_refl.cpp)
- [renderdoc/driver/gl/gl_stringise.cpp](renderdoc/driver/gl/gl_stringise.cpp)
- [renderdoc/driver/gl/glx_dispatch_table.h](renderdoc/driver/gl/glx_dispatch_table.h)
- [renderdoc/driver/gl/glx_hooks.cpp](renderdoc/driver/gl/glx_hooks.cpp)
- [renderdoc/driver/gl/glx_platform.cpp](renderdoc/driver/gl/glx_platform.cpp)
- [renderdoc/driver/gl/official/cgl.h](renderdoc/driver/gl/official/cgl.h)
- [renderdoc/driver/gl/wgl_dispatch_table.h](renderdoc/driver/gl/wgl_dispatch_table.h)
- [renderdoc/driver/gl/wgl_hooks.cpp](renderdoc/driver/gl/wgl_hooks.cpp)
- [renderdoc/driver/gl/wgl_platform.cpp](renderdoc/driver/gl/wgl_platform.cpp)
- [renderdoc/driver/gl/wrappers/gl_buffer_funcs.cpp](renderdoc/driver/gl/wrappers/gl_buffer_funcs.cpp)
- [renderdoc/driver/gl/wrappers/gl_debug_funcs.cpp](renderdoc/driver/gl/wrappers/gl_debug_funcs.cpp)
- [renderdoc/driver/gl/wrappers/gl_draw_funcs.cpp](renderdoc/driver/gl/wrappers/gl_draw_funcs.cpp)
- [renderdoc/driver/gl/wrappers/gl_emulated.cpp](renderdoc/driver/gl/wrappers/gl_emulated.cpp)
- [renderdoc/driver/gl/wrappers/gl_framebuffer_funcs.cpp](renderdoc/driver/gl/wrappers/gl_framebuffer_funcs.cpp)
- [renderdoc/driver/gl/wrappers/gl_interop_funcs.cpp](renderdoc/driver/gl/wrappers/gl_interop_funcs.cpp)
- [renderdoc/driver/gl/wrappers/gl_query_funcs.cpp](renderdoc/driver/gl/wrappers/gl_query_funcs.cpp)
- [renderdoc/driver/gl/wrappers/gl_sampler_funcs.cpp](renderdoc/driver/gl/wrappers/gl_sampler_funcs.cpp)
- [renderdoc/driver/gl/wrappers/gl_shader_funcs.cpp](renderdoc/driver/gl/wrappers/gl_shader_funcs.cpp)
- [renderdoc/driver/gl/wrappers/gl_texture_funcs.cpp](renderdoc/driver/gl/wrappers/gl_texture_funcs.cpp)
- [renderdoc/driver/vulkan/vk_memory.cpp](renderdoc/driver/vulkan/vk_memory.cpp)
- [renderdoc/driver/vulkan/vk_outputwindow.cpp](renderdoc/driver/vulkan/vk_outputwindow.cpp)
- [renderdoc/driver/vulkan/vk_rendertext.cpp](renderdoc/driver/vulkan/vk_rendertext.cpp)
- [renderdoc/driver/vulkan/vk_rendertexture.cpp](renderdoc/driver/vulkan/vk_rendertexture.cpp)

</details>



The OpenGL driver in RenderDoc is responsible for intercepting, capturing, serializing, and replaying OpenGL and OpenGL ES API calls for graphics debugging and analysis. It supports both desktop OpenGL and OpenGL ES across multiple platforms (Windows, Linux, macOS, Android, and Switch). This page documents the architecture, key components, and implementation details of the OpenGL driver, with a focus on how it enables frame capture and replay.

For an overview of all API drivers, see [2](). For details on the replay system, see [4]().

## Architecture Overview

The OpenGL driver is structured around a central wrapper class, resource management, state tracking, and platform abstraction. The driver is responsible for:

- Intercepting all OpenGL and OpenGL ES API calls.
- Tracking and serializing resources and state.
- Managing per-context and per-thread data.
- Supporting platform-specific context and windowing operations.

### System-to-Code Mapping: OpenGL Driver Core

```mermaid
flowchart TD
    "WrappedOpenGL"["WrappedOpenGL (gl_driver.h)"]
    "GLResourceManager"["GLResourceManager (gl_manager.h)"]
    "GLRenderState"["GLRenderState (gl_renderstate.h)"]
    "GLReplay"["GLReplay (gl_replay.h)"]
    "ContextData"["ContextData (gl_driver.h)"]
    "GLPlatform"["GLPlatform (gl_common.h)"]
    "FunctionWrappers"["Function Wrappers (wrappers/)"]

    "WrappedOpenGL" --> "GLResourceManager"
    "WrappedOpenGL" --> "GLRenderState"
    "WrappedOpenGL" --> "GLReplay"
    "WrappedOpenGL" --> "ContextData"
    "WrappedOpenGL" --> "FunctionWrappers"
    "WrappedOpenGL" --> "GLPlatform"
```
Sources: [renderdoc/driver/gl/gl_driver.h](), [renderdoc/driver/gl/gl_common.h](), [renderdoc/driver/gl/gl_manager.h]()

The driver is implemented primarily in the `WrappedOpenGL` class, which owns or interacts with all other major subsystems.

### Key Components

#### WrappedOpenGL

The `WrappedOpenGL` class is the main entry point for the OpenGL driver. It wraps all OpenGL API calls, manages per-context and per-thread state, and coordinates resource and state tracking. It is responsible for:

- Intercepting and serializing OpenGL API calls.
- Managing the capture and replay state machine.
- Owning the `GLResourceManager` and `GLReplay` instances.
- Handling persistent/coherent buffer tracking.
- Managing context-specific data via the `ContextData` structure.

#### Code Entity Diagram: WrappedOpenGL and Related Classes

```mermaid
classDiagram
    class "WrappedOpenGL" {
        -GLResourceManager* m_ResourceManager
        -GLReplay* m_Replay
        -CaptureState m_State
        -std::map<uint64_t, GLWindowingData> m_ActiveContexts
        -std::set<GLResourceRecord*> m_CoherentMaps
        +glDrawArrays(...)
        +Serialise_glDrawArrays(...)
        +CoherentMapImplicitBarrier()
        +ContextReplayLog(...)
    }
    class "GLResourceManager"
    class "GLReplay"
    class "GLRenderState"
    class "GLWindowingData"

    "WrappedOpenGL" --> "GLResourceManager" : manages
    "WrappedOpenGL" --> "GLReplay" : owns
    "WrappedOpenGL" --> "GLRenderState" : tracks
    "WrappedOpenGL" --> "GLWindowingData" : per-context state
```
Sources: [renderdoc/driver/gl/gl_driver.h:105-722](), [renderdoc/driver/gl/gl_driver.cpp:38-39]()

#### GLResourceManager

The `GLResourceManager` class is responsible for tracking all OpenGL resources (textures, buffers, shaders, framebuffers, etc.) and their lifecycles. It ensures that resources are consistently identified and mapped between capture and replay.

- Registers and unregisters resources.
- Maintains `GLResourceRecord` objects for each tracked resource.
- Handles initial state capture and restoration for resources.
- Manages resource reference tracking for frame analysis.

```mermaid
classDiagram
    class "GLResourceManager" {
        +RegisterResource(GLResource)
        +AddResourceRecord(ResourceId)
        +GetResourceRecord(GLResource)
        +MarkResourceFrameReferenced(ResourceId)
        +PrepareInitialContents(ResourceId)
    }
    class "GLResourceRecord" {
        +ResourceId GetResourceID()
        +GLResource GetResource()
        +void AddChunk(Chunk*)
    }
    "GLResourceManager" --> "GLResourceRecord" : manages
```
Sources: [renderdoc/driver/gl/gl_manager.h:42-59](), [renderdoc/driver/gl/gl_resources.h]()

#### GLWindowingData

OpenGL is context-based. The `GLWindowingData` structure stores platform-specific windowing and context information. `WrappedOpenGL::m_ActiveContexts` maps context handles to `GLWindowingData` instances.

- On Windows, it holds `HDC`, `HGLRC`, `HWND`, `EGLDisplay`, `EGLContext`, `EGLSurface`, and `EGLConfig`. [renderdoc/driver/gl/gl_common.h:88-113]()
- On Linux, it holds `Display*`, `GLXContext`, `GLXDrawable`, `XVisualInfo*`, `EGLDisplay`, `EGLContext`, `EGLSurface`, and `EGLConfig`. [renderdoc/driver/gl/gl_common.h:141-188]()
- On Apple, it holds `CGLContextObj`, `NSOpenGLContext`, `void*` (window), and `CGLPixelFormatObj`. [renderdoc/driver/gl/gl_common.h:195-211]()
- On Android, it holds `EGLContext`, `EGLSurface`, `void*` (window), `EGLDisplay`, and `EGLConfig`. [renderdoc/driver/gl/gl_common.h:233-252]()

```mermaid
flowchart TD
    "GLWindowingData"["GLWindowingData (gl_common.h)"]
    "PlatformSpecificHandles"["Platform Specific Handles (e.g., HDC, HGLRC, EGLDisplay, EGLContext)"]
    "WindowHandles"["Window Handles (e.g., HWND, GLXDrawable, NSView)"]
    "ConfigHandles"["Config Handles (e.g., EGLConfig, XVisualInfo*, CGLPixelFormatObj)"]

    "GLWindowingData" --> "PlatformSpecificHandles"
    "GLWindowingData" --> "WindowHandles"
    "GLWindowingData" --> "ConfigHandles"
```
Sources: [renderdoc/driver/gl/gl_common.h:88-252]()

## Capture Process

The OpenGL driver captures frames by intercepting all OpenGL API calls, tracking state and resources, and serializing the sequence of operations. The main steps are:

1.  **Function Interception**: All OpenGL calls are wrapped and intercepted.
2.  **State Tracking**: The current GL state is tracked using `GLRenderState`.
3.  **Resource Management**: All resources are tracked via `GLResourceManager`.
4.  **Serialization**: API calls and state changes are serialized to a capture file.

#### Sequence: glDrawArrays Capture

```mermaid
sequenceDiagram
    participant "App" as "Application"
    participant "Wrapper" as "Function Wrapper"
    participant "WrappedOpenGL" as "WrappedOpenGL"
    participant "GLResourceManager" as "GLResourceManager"
    participant "GLRenderState" as "GLRenderState"
    participant "Serializer" as "Serialization"

    "App"->>"Wrapper": "glDrawArrays(...)"
    "Wrapper"->>"WrappedOpenGL": "glDrawArrays(...)"
    "WrappedOpenGL"->>"GLRenderState": "Update state"
    "WrappedOpenGL"->>"GLResourceManager": "Track resource usage"
    "WrappedOpenGL"->>"WrappedOpenGL": "CoherentMapImplicitBarrier()"
    "WrappedOpenGL"->>"Serializer": "Serialise_glDrawArrays(...)"
    "Serializer"-->>"WrappedOpenGL": "Serialized chunk"
    "WrappedOpenGL"->>"GLResourceManager": "Add action chunk"
    "WrappedOpenGL"->>"App": "Return"
```
Sources: [renderdoc/driver/gl/wrappers/gl_draw_funcs.cpp:295-372]()

### State Tracking

The `GLRenderState` class tracks all relevant OpenGL state, including:

- Framebuffer, buffer, and texture bindings
- Shader program and pipeline state
- Vertex array and attribute state
- Blend, depth, stencil, viewport, and scissor settings

During capture, state changes are recorded and serialized. During replay, the state is restored before each draw call to ensure accurate reproduction.

Sources: [renderdoc/driver/gl/gl_renderstate.cpp](), [renderdoc/driver/gl/gl_renderstate.h]()

### Resource Tracking

OpenGL resources (textures, buffers, framebuffers, etc.) are tracked using:

-   `GLResource`: Uniquely identifies a resource.
-   `GLResourceRecord`: Stores resource-specific data and chunks during capture.
-   `GLResourceManager`: Manages all resource records and mappings.

```mermaid
flowchart TD
    "Resource Creation" --> "GLResourceRecord"
    "GLResourceRecord" --> "Frame References"
    "Frame References" --> "Resource Deletion"
```
Sources: [renderdoc/driver/gl/gl_resources.cpp](), [renderdoc/driver/gl/gl_resources.h]()

## Replay System

The OpenGL driver supports replay by reconstructing the captured frame:

1.  Loading serialized command streams from the capture file.
2.  Re-creating resources and restoring their initial state.
3.  Executing commands in sequence to reproduce the frame.
4.  Providing analysis and inspection interfaces for the UI and tools.

#### Sequence: Frame Replay

```mermaid
sequenceDiagram
    participant "UI" as "RenderDoc UI"
    participant "GLReplay" as "GLReplay"
    participant "WrappedOpenGL" as "WrappedOpenGL"
    participant "GLResourceManager" as "GLResourceManager"

    "UI"->>"GLReplay": "Request frame replay"
    "GLReplay"->>"WrappedOpenGL": "ReplayLog(start, end)"
    "WrappedOpenGL"->>"WrappedOpenGL": "ContextReplayLog()"
    loop "For each event"
        "WrappedOpenGL"->>"WrappedOpenGL": "Process chunk"
        "WrappedOpenGL"->>"GLResourceManager": "Create/update resources"
        "WrappedOpenGL"->>"WrappedOpenGL": "Execute command"
    end
    "WrappedOpenGL"-->>"GLReplay": "Replay result"
    "GLReplay"-->>"UI": "Update UI"
```
Sources: [renderdoc/driver/gl/gl_driver.cpp](), [renderdoc/driver/gl/gl_replay.cpp]()

### Shader Processing

OpenGL shaders are handled by:

-   Capturing GLSL source or SPIR-V bytecode (if `ARB_gl_spirv` is used).
-   Generating shader reflection data for analysis and UI display.
-   Preparing debugging information for supported shader types.

Both traditional GLSL and SPIR-V shaders are supported. The `CreateShader` and `CreateSPIRVShader` functions in `gl_debug.cpp` are used for creating shaders during replay, handling both GLSL source and SPIR-V binary compilation. [renderdoc/driver/gl/gl_debug.cpp:63-123]() The `MakeSeparableShaderProgram` function in `gl_shader_refl.cpp` handles creating separable programs, potentially injecting `gl_PerVertex` blocks for compatibility. [renderdoc/driver/gl/gl_shader_refl.cpp:184-223]()

Sources: [renderdoc/driver/gl/gl_shader_refl.cpp](), [renderdoc/driver/gl/wrappers/gl_shader_funcs.cpp](), [renderdoc/driver/gl/gl_debug.cpp:63-123](), [renderdoc/driver/gl/gl_shader_refl.cpp:184-223]()

## Extension Handling

OpenGL's extension system is managed by the driver as follows:

-   Building lists of supported extensions at initialization (`BuildGLExtensions`, `BuildGLESExtensions`).
-   Checking extension availability before using related features.
-   Emulating or falling back for missing functionality when possible.

#### Extension Initialization Flow

```mermaid
flowchart TD
    "FetchEnabledExtensions()" --> "BuildGLExtensions()/BuildGLESExtensions()"
    "BuildGLExtensions()/BuildGLESExtensions()" --> "Extension List"
    "Extension List" --> "Core Functionality Checks"
    "Core Functionality Checks" --> "Extension Usage/Emulation"
```
Sources: [renderdoc/driver/gl/gl_driver.cpp:40-613](), [renderdoc/driver/gl/gl_common.cpp:337-473]()

### Extension Management

The driver maintains:

-   Lists of ARB, EXT, and KHR extensions supported by RenderDoc.
-   Version checks for extensions promoted to core in OpenGL or GLES.
-   Compatibility mappings between similar or equivalent extensions.

This ensures correct behavior across different OpenGL drivers and hardware.

Sources: [renderdoc/driver/gl/gl_common.cpp:720-810]()

## Platform Abstraction

The OpenGL driver supports multiple platforms by abstracting context and windowing operations through the `GLPlatform` interface. Implementations exist for WGL (Windows), GLX (Linux), EGL (cross-platform), and CGL (macOS).

```mermaid
classDiagram
    class "GLPlatform" {
        <<interface>>
        +CloneTemporaryContext()
        +DeleteClonedContext()
        +MakeContextCurrent()
        +SwapBuffers()
        +GetReplayFunction()
        +PopulateForReplay()
    }
    class "WGLPlatform" {
        +wglCreateContext()
        +wglMakeCurrent()
    }
    class "GLXPlatform" {
        +glXCreateContext()
        +glXMakeCurrent()
    }
    class "EGLPlatform" {
        +eglCreateContext()
        +eglMakeCurrent()
    }
    class "CGLPlatform" {
        +CGLCreateContext()
        +CGLSetCurrentContext()
    }
    "GLPlatform" <|-- "WGLPlatform"
    "GLPlatform" <|-- "GLXPlatform"
    "GLPlatform" <|-- "EGLPlatform"
    "GLPlatform" <|-- "CGLPlatform"
```
Sources: [renderdoc/driver/gl/gl_common.h:293-359]()

## Special Considerations

### Persistent and Coherent Buffers

OpenGL supports persistent and coherent mapped buffers, which can be updated by the CPU while in use by the GPU. The driver tracks these using:

-   `m_CoherentMaps` and `m_PersistentMaps` sets in `WrappedOpenGL`.
-   `CoherentMapImplicitBarrier()` to check and propagate updates before draw calls.
-   `PersistentMapMemoryBarrier()` to synchronize changes with the GPU.

Sources: [renderdoc/driver/gl/gl_driver.h:254-270](), [renderdoc/driver/gl/gl_driver.cpp]()

### Direct State Access (DSA)

The driver supports both legacy OpenGL state change functions and the newer Direct State Access (DSA) functions (`ARB_direct_state_access`, `EXT_direct_state_access`). It automatically handles conversion and emulation between them during capture and replay, ensuring compatibility. The `glEmulate` namespace contains functions that provide emulation for certain GL functions, including DSA variants, when the native driver doesn't support them or has buggy implementations. For example, `_glCopyImageSubData` is declared in `gl_initstate.cpp` and implemented in `gl_emulated.cpp` to provide an emulated version. [renderdoc/driver/gl/gl_initstate.cpp:31-37](), [renderdoc/driver/gl/wrappers/gl_emulated.cpp:38-39]()

Sources: [renderdoc/driver/gl/wrappers/gl_emulated.cpp](), [renderdoc/driver/gl/gl_initstate.cpp:31-37](), [renderdoc/driver/gl/wrappers/gl_emulated.cpp:38-39]()

## Conclusion

The OpenGL driver in RenderDoc provides a comprehensive system for capturing, analyzing, and replaying OpenGL applications. By intercepting all OpenGL calls, tracking state and resources, and providing detailed serialization, it enables powerful debugging and analysis capabilities for graphics developers.

---

# Page: Shader Processing and Debugging

# Shader Processing and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderdoc/driver/d3d11/d3d11_shaderdebug.cpp](renderdoc/driver/d3d11/d3d11_shaderdebug.cpp)
- [renderdoc/driver/d3d12/d3d12_dxil_debug.cpp](renderdoc/driver/d3d12/d3d12_dxil_debug.cpp)
- [renderdoc/driver/d3d12/d3d12_dxil_debug.h](renderdoc/driver/d3d12/d3d12_dxil_debug.h)
- [renderdoc/driver/d3d12/d3d12_shader_feedback.cpp](renderdoc/driver/d3d12/d3d12_shader_feedback.cpp)
- [renderdoc/driver/d3d12/d3d12_shaderdebug.cpp](renderdoc/driver/d3d12/d3d12_shaderdebug.cpp)
- [renderdoc/driver/d3d12/d3d12_shaderdebug.h](renderdoc/driver/d3d12/d3d12_shaderdebug.h)
- [renderdoc/driver/shaders/dxbc/dx_debug.cpp](renderdoc/driver/shaders/dxbc/dx_debug.cpp)
- [renderdoc/driver/shaders/dxbc/dx_debug.h](renderdoc/driver/shaders/dxbc/dx_debug.h)
- [renderdoc/driver/shaders/dxbc/dxbc_bytecode.cpp](renderdoc/driver/shaders/dxbc/dxbc_bytecode.cpp)
- [renderdoc/driver/shaders/dxbc/dxbc_bytecode.h](renderdoc/driver/shaders/dxbc/dxbc_bytecode.h)
- [renderdoc/driver/shaders/dxbc/dxbc_bytecode_ops.cpp](renderdoc/driver/shaders/dxbc/dxbc_bytecode_ops.cpp)
- [renderdoc/driver/shaders/dxbc/dxbc_bytecode_ops.h](renderdoc/driver/shaders/dxbc/dxbc_bytecode_ops.h)
- [renderdoc/driver/shaders/dxbc/dxbc_bytecode_vendorext.cpp](renderdoc/driver/shaders/dxbc/dxbc_bytecode_vendorext.cpp)
- [renderdoc/driver/shaders/dxbc/dxbc_debug.cpp](renderdoc/driver/shaders/dxbc/dxbc_debug.cpp)
- [renderdoc/driver/shaders/dxbc/dxbc_debug.h](renderdoc/driver/shaders/dxbc/dxbc_debug.h)
- [renderdoc/driver/shaders/dxbc/dxbc_stringise.cpp](renderdoc/driver/shaders/dxbc/dxbc_stringise.cpp)
- [renderdoc/driver/shaders/dxil/dxil_bytecode.cpp](renderdoc/driver/shaders/dxil/dxil_bytecode.cpp)
- [renderdoc/driver/shaders/dxil/dxil_bytecode.h](renderdoc/driver/shaders/dxil/dxil_bytecode.h)
- [renderdoc/driver/shaders/dxil/dxil_bytecode_editor.cpp](renderdoc/driver/shaders/dxil/dxil_bytecode_editor.cpp)
- [renderdoc/driver/shaders/dxil/dxil_bytecode_editor.h](renderdoc/driver/shaders/dxil/dxil_bytecode_editor.h)
- [renderdoc/driver/shaders/dxil/dxil_common.h](renderdoc/driver/shaders/dxil/dxil_common.h)
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp](renderdoc/driver/shaders/dxil/dxil_debug.cpp)
- [renderdoc/driver/shaders/dxil/dxil_debug.h](renderdoc/driver/shaders/dxil/dxil_debug.h)
- [renderdoc/driver/shaders/dxil/dxil_debuginfo.cpp](renderdoc/driver/shaders/dxil/dxil_debuginfo.cpp)
- [renderdoc/driver/shaders/dxil/dxil_debuginfo.h](renderdoc/driver/shaders/dxil/dxil_debuginfo.h)
- [renderdoc/driver/shaders/dxil/dxil_disassemble.cpp](renderdoc/driver/shaders/dxil/dxil_disassemble.cpp)
- [renderdoc/driver/shaders/dxil/dxil_reflect.cpp](renderdoc/driver/shaders/dxil/dxil_reflect.cpp)
- [renderdoc/driver/shaders/dxil/dxil_stringise.cpp](renderdoc/driver/shaders/dxil/dxil_stringise.cpp)
- [renderdoc/driver/shaders/dxil/llvm_common.h](renderdoc/driver/shaders/dxil/llvm_common.h)
- [renderdoc/driver/shaders/dxil/llvm_encoder.cpp](renderdoc/driver/shaders/dxil/llvm_encoder.cpp)
- [renderdoc/driver/shaders/dxil/llvm_encoder.h](renderdoc/driver/shaders/dxil/llvm_encoder.h)
- [renderdoc/driver/shaders/spirv/spirv_common.cpp](renderdoc/driver/shaders/spirv/spirv_common.cpp)
- [renderdoc/driver/shaders/spirv/spirv_common.h](renderdoc/driver/shaders/spirv/spirv_common.h)
- [renderdoc/driver/shaders/spirv/spirv_compile.cpp](renderdoc/driver/shaders/spirv/spirv_compile.cpp)
- [renderdoc/driver/shaders/spirv/spirv_compile.h](renderdoc/driver/shaders/spirv/spirv_compile.h)
- [renderdoc/driver/shaders/spirv/spirv_disassemble.cpp](renderdoc/driver/shaders/spirv/spirv_disassemble.cpp)
- [renderdoc/driver/shaders/spirv/spirv_editor.cpp](renderdoc/driver/shaders/spirv/spirv_editor.cpp)
- [renderdoc/driver/shaders/spirv/spirv_editor.h](renderdoc/driver/shaders/spirv/spirv_editor.h)
- [renderdoc/driver/shaders/spirv/spirv_processor.cpp](renderdoc/driver/shaders/spirv/spirv_processor.cpp)
- [renderdoc/driver/shaders/spirv/spirv_processor.h](renderdoc/driver/shaders/spirv/spirv_processor.h)
- [renderdoc/driver/shaders/spirv/spirv_reflect.cpp](renderdoc/driver/shaders/spirv/spirv_reflect.cpp)
- [renderdoc/driver/shaders/spirv/spirv_reflect.h](renderdoc/driver/shaders/spirv/spirv_reflect.h)
- [renderdoc/driver/vulkan/vk_overlay.cpp](renderdoc/driver/vulkan/vk_overlay.cpp)
- [renderdoc/driver/vulkan/vk_postvs.cpp](renderdoc/driver/vulkan/vk_postvs.cpp)
- [renderdoc/driver/vulkan/vk_shader_feedback.cpp](renderdoc/driver/vulkan/vk_shader_feedback.cpp)

</details>



RenderDoc provides comprehensive capabilities for analyzing and debugging shaders across multiple graphics APIs. This page offers a high-level overview of the internal architecture for shader processing, reflection, and debugging across the primary shader formats supported: SPIR-V (Vulkan), DXIL (D3D12), and DXBC (D3D11). It outlines the common abstractions and core subsystems before linking to the dedicated child pages for each format and the shader debugging system.

For details on using the shader debugger in the UI, see [Shader Viewer](#5.2).

---

## Shader Bytecode Processing Architecture

RenderDoc supports multiple shader bytecode formats through dedicated parsing, reflection, disassembly, and editing subsystems. Each shader format subsystem parses the binary representation into an internal data structure, extracts metadata via reflection, and can disassemble the code into human-readable assembly.

```mermaid
graph TD
    subgraph "Shader Formats"
        SPIRV["SPIR-V\n(Vulkan)"]
        DXIL["DXIL\n(D3D12)"]
        DXBC["DXBC\n(D3D11)"]
    end

    subgraph "Processing Stages"
        Parse["Bytecode Parsing"]
        Reflect["Reflection"]
        Disasm["Disassembly"]
        Edit["Editing"]
    end

    SPIRV --> |"rdcspv::Processor"| Parse
    DXIL --> |"DXIL::Program"| Parse
    DXBC --> |"DXBCBytecode structures"| Parse
    
    Parse --> Reflect
    Parse --> Disasm
    Parse --> Edit

    Reflect --> Resources["Resource Metadata\n(Inputs/Outputs, Bindings)"]
    Disasm --> SourceView["Assembly Text"]
```

- **SPIR-V** uses `rdcspv` namespace classes (`Processor`, `Reflector`, `Editor`) to parse, analyze, edit, and disassemble SPIR-V binaries primarily used in Vulkan shaders.
- **DXIL** relies on the `DXIL::Program` representation to parse the DXIL bytecode (LLVM bitcode encoded), enabling reflection, editing, and disassembly.
- **DXBC** processes Direct3D Bytecode shaders through legacy DXBC bytecode classes.

The reflection stage extracts inputs, outputs, resource bindings, constant buffer layouts, and execution models, providing uniform metadata for use in the UI and debugging.

Sources:  
- [renderdoc/driver/shaders/spirv/spirv_processor.cpp:20-180]()  
- [renderdoc/driver/shaders/spirv/spirv_reflect.cpp:30-180]()  
- [renderdoc/driver/shaders/spirv/spirv_editor.cpp:50-240]()  
- [renderdoc/driver/shaders/dxil/dxil_bytecode.cpp:152-172]()  
- [renderdoc/driver/shaders/dxil/dxil_reflect.cpp:30-180]()  
- [renderdoc/driver/shaders/dxbc/dxbc_bytecode.cpp:90-180]()  
- [renderdoc/driver/shaders/dxbc/dxbc_debug.cpp:40-120]()

---

## Shader Debugging Architecture Overview

Shader debugging is a core feature of RenderDoc that allows developers to execute shaders instruction-by-instruction, inspect variable values, call stacks, and track resource accesses.

```mermaid
graph TD
    subgraph "Shader Debugging Components"
        UI["Shader Debugger UI"]

        subgraph "Core Debug Infrastructure"
            SPIRVDebug["rdcspv::Debugger\n(SPIR-V Debugger)"]
            DXILDebug["DXILDebug::Debugger\n(DXIL Debugger)"]
            DXBCDebug["DXBCDebug::Debugger\n(DXBC Debugger)"]

            ThreadState["ThreadState (Tracks per-thread execution state)"]
            GlobalState["GlobalState (Shared resources & bindings)"]
            DebugAPI["DebugAPIWrapper Interface"]
        end

        subgraph "API-Specific Debug Wrappers"
            VKWrapper["VulkanAPIWrapper"]
            D3D12Wrapper["D3D12ShaderDebug"]
            D3D11Wrapper["D3D11DebugAPIWrapper"]
        end

        subgraph "Resources"
            Buffers["Buffers"]
            Textures["Textures"]
            CBs["Constant Buffers"]
            ShaderMemory["Shader Memory"]
        end
    end

    UI --> SPIRVDebug
    UI --> DXILDebug
    UI --> DXBCDebug

    SPIRVDebug --> ThreadState
    SPIRVDebug --> GlobalState
    SPIRVDebug --> DebugAPI

    DXILDebug --> ThreadState
    DXILDebug --> GlobalState
    DXILDebug --> DebugAPI

    DXBCDebug --> ThreadState
    DXBCDebug --> GlobalState
    DXBCDebug --> DebugAPI

    DebugAPI --> VKWrapper
    DebugAPI --> D3D12Wrapper
    DebugAPI --> D3D11Wrapper

    VKWrapper --> Buffers
    VKWrapper --> Textures
    VKWrapper --> CBs
    VKWrapper --> ShaderMemory

    D3D12Wrapper --> Buffers
    D3D12Wrapper --> Textures
    D3D12Wrapper --> CBs
    D3D12Wrapper --> ShaderMemory

    D3D11Wrapper --> Buffers
    D3D11Wrapper --> Textures
    D3D11Wrapper --> CBs
    D3D11Wrapper --> ShaderMemory
```

Key components:

- **Debugger (per format)** manages shader execution simulation.
- **ThreadState** maintains state and variable values per shader invocation/thread.
- **GlobalState** keeps shared resources, inputs, outputs.
- **DebugAPIWrapper Interface** abstracts interaction with the underlying graphics API resources to read/write buffers, textures, and obtain thread-specific info.
- API-specific wrappers implement DebugAPIWrapper for Vulkan, D3D12/DXIL, and D3D11/DXBC.

Sources:  
- [renderdoc/driver/shaders/spirv/spirv_debug.h:60-120]()  
- [renderdoc/driver/shaders/dxil/dxil_debug.h:30-180]()  
- [renderdoc/driver/d3d12/d3d12_shaderdebug.cpp:25-130]()  
- [renderdoc/driver/d3d11/d3d11_shaderdebug.cpp:40-90]()

---

## Format-Specific Shader Debugging Implementations

### SPIR-V Debugging (Vulkan)

The Vulkan SPIR-V debugger is implemented by `rdcspv::Debugger`, which interprets SPIR-V instructions in the context of a single shader thread. It tracks variable states, control flow, and resource accesses, providing stepping and breakpoint support.

```mermaid
flowchart TD
    SPIRVFile["SPIR-V Bytecode"]
    SPIRVProcessor["rdcspv::Processor"]
    SPIRVReflector["rdcspv::Reflector"]
    SPIRVEditor["rdcspv::Editor"]
    SPIRVDebugger["rdcspv::Debugger"]
    ThreadState["ThreadState"]
    VulkanWrapper["VulkanAPIWrapper"]

    SPIRVFile --> SPIRVProcessor
    SPIRVProcessor --> SPIRVReflector
    SPIRVProcessor --> SPIRVEditor
    SPIRVProcessor --> SPIRVDebugger
    SPIRVDebugger --> ThreadState
    SPIRVDebugger --> VulkanWrapper
    VulkanWrapper --> "GPU resources"
```

- Uses glslang integration for GLSL compilation where needed.
- Supports editing SPIR-V bytecode for transformations during replay.
- Debugger supports wave operations and subgroup control flow.
  
Sources:  
- [renderdoc/driver/shaders/spirv/spirv_processor.cpp:45-185]()  
- [renderdoc/driver/shaders/spirv/spirv_debug.cpp:160-320]()  
- [renderdoc/driver/vulkan/vk_shaderdebug.cpp:120-180]()  

For full details, see [SPIR-V Processing](#3.1).

### DXIL Debugging (D3D12)

DXIL debugging is handled by `DXILDebug::Debugger`. It interprets DXIL shaders represented as LLVM bitcode and emulates instruction execution including resource access and control flow.

```mermaid
flowchart TD
    DXILContainer["DXIL Container"]
    DXILProgram["DXIL::Program"]
    LLVMBitcode["LLVM Bitcode"]
    DXILEditor["DXIL::ProgramEditor"]
    DXILDebugger["DXILDebug::Debugger"]
    ThreadState["ThreadState"]
    D3D12Wrapper["D3D12ShaderDebug"]

    DXILContainer --> LLVMBitcode
    LLVMBitcode --> DXILProgram
    DXILProgram --> DXILEditor
    DXILProgram --> DXILDebugger
    DXILDebugger --> ThreadState
    DXILDebugger --> D3D12Wrapper
    D3D12Wrapper --> "D3D12 Resources"
```

- Supports detailed type and debug metadata parsing.
- Implements thread state including call stacks.
- Interacts with D3D12 resources for texture fetches and buffer loads.
- Provides multi-threaded simulation and uses command lists for intrinsic computations.

Sources:  
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp:30-130]()  
- [renderdoc/driver/shaders/dxil/dxil_reflect.cpp:60-140]()  
- [renderdoc/driver/d3d12/d3d12_shaderdebug.cpp:70-140]()

For full details, see [DXIL Processing](#3.2).

### DXBC Debugging (D3D11)

The DXBC debugger supports legacy Direct3D 11 shaders. It interprets DXBC assembly instructions and maintains shader state to enable step-through debugging.

```mermaid
flowchart TD
    DXBCContainer["DXBC Container"]
    DXBCBytecode["DXBC Bytecode"]
    DXBCExecutor["DXBCDebug::Debugger"]
    ThreadState["ThreadState"]
    D3D11Wrapper["D3D11DebugAPIWrapper"]

    DXBCContainer --> DXBCBytecode
    DXBCBytecode --> DXBCExecutor
    DXBCExecutor --> ThreadState
    DXBCExecutor --> D3D11Wrapper
    D3D11Wrapper --> "D3D11 Resources"
```

- Parses legacy shader assembly.
- Supports variable inspection, control flow, and resource tracking.
- Works closely with the D3D11 runtime and resource manager.

Sources:  
- [renderdoc/driver/shaders/dxbc/dxbc_debug.cpp:40-80]()  
- [renderdoc/driver/d3d11/d3d11_shaderdebug.cpp:45-95]()

For full details, see [Shader Debugging](#3.3).

---

## Resource Access and GPU Integration

Shader debugging requires reading and writing GPU resources such as buffers, textures, and constant buffers. This is abstracted by the `DebugAPIWrapper` interface, implemented by API-specific wrappers for Vulkan, D3D12, and D3D11.

```mermaid
classDiagram
    class DebugAPIWrapper {
        <<interface>>
        +AddDebugMessage()
        +GetShaderID()
        +GetBufferLength()
        +ReadBufferValue()
        +WriteBufferValue()
        +ReadAddress()
        +WriteAddress()
        +ReadTexel()
        +WriteTexel()
        +FillInputValue()
        +GetThreadProperty()
        +CalculateSampleGather()
        +CalculateMathOp()
    }

    class VulkanAPIWrapper {
        -m_DebugData
        -m_Creation
        -m_EventID
        -m_ShaderID
        -m_Access
        -m_Descriptors
        -m_SamplerDescriptors
        +ResetReplay()
        +AddDebugMessage()
        +GetShaderID()
        +GetBufferLength()
        +ReadBufferValue()
        +WriteBufferValue()
        +ReadAddress()
        +WriteAddress()
        +ReadTexel()
        +WriteTexel()
        +FillInputValue()
        +GetThreadProperty()
        +CalculateSampleGather()
        +CalculateMathOp()
    }

    class D3D12ShaderDebug {
        +CalculateMathIntrinsic()
        +CalculateSampleGather()
        +SetupShaderDebugData()
        +CreateDebugResources()
    }

    class D3D11DebugAPIWrapper {
        -m_pDevice
        -m_dxbc
        -m_global
        -m_instruction
        +SetCurrentInstruction()
        +AddDebugMessage()
        +GetShaderID()
        +GetBufferLength()
        +ReadBufferValue()
        +WriteBufferValue()
        +ReadAddress()
        +WriteAddress()
        +ReadTexel()
        +WriteTexel()
        +FillInputValue()
        +GetThreadProperty()
        +CalculateSampleGather()
        +CalculateMathOp()
    }

    DebugAPIWrapper <|-- VulkanAPIWrapper
    DebugAPIWrapper <|-- D3D11DebugAPIWrapper
```

These wrappers manage:

- Buffer access (read/write)
- Texture access (texel fetch and store)
- Texture sampling and gather operations on-the-fly
- Complex mathematical operations via dispatched GPU intrinsics

Sources:  
- [renderdoc/driver/vulkan/vk_shaderdebug.cpp:260-510]()  
- [renderdoc/driver/d3d12/d3d12_shaderdebug.cpp:85-165]()  
- [renderdoc/driver/d3d11/d3d11_shaderdebug.cpp:40-95]()

---

## Shader Debugging Features

RenderDoc's shader debugger provides powerful features for analyzing shader execution:

### Execution Control Flow

```mermaid
flowchart LR
    Start["Initialize Debugger"] --> SelectThread["Select Thread/Invocation"]
    SelectThread --> SetBreakpoints["Set Breakpoints"]
    SetBreakpoints --> RunToBreakpoint["Run to Breakpoint or Event"]
    RunToBreakpoint --> InspectState["Inspect Variables & State"]
    InspectState --> StepOptions["Step Options"]
    StepOptions --> StepNext["Step to Next Instruction"]
    StepOptions --> StepIn["Step Into Function"]
    StepOptions --> StepOver["Step Over Function/Branch"]
    StepOptions --> StepOut["Step Out of Function"]
    StepNext --> InspectState
    StepIn --> InspectState
    StepOver --> InspectState
    StepOut --> InspectState
```

- Supports breakpoints and conditional evaluation.
- Allows stepping at fine granularity through instructions and functions.
- Enables running to cursor to quickly reach points of interest.

### Variable Inspection

- Full type system support (scalars, vectors, matrices, structures).
- Displays current values with type information.
- Tracks changes in variables across execution steps.
- Supports pointer and resource dereferencing.

### Resource Access Tracking

- Tracks and visualizes buffer and texture access (reads/writes).
- Computes texture sampling results dynamically.
- Validates resource bounds and detects out-of-range accesses.

### Error and Warning Detection

- Detects NaN or infinity in variables.
- Reports illegal memory access.
- Handles divergent and uninitialized variables with warnings.

Sources:  
- [renderdoc/driver/shaders/spirv/spirv_debug.cpp:560-580]()  
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp:90-130]()  
- [renderdoc/driver/shaders/dxbc/dxbc_debug.cpp:40-75]()

---

## Implementation Details: ThreadState and Variable Management

The core of shader debugging relies on managing per-thread state and global shader context:

```mermaid
classDiagram
    class ThreadState {
        +Debugger debugger
        +GlobalState global
        +Id nextInstruction
        +rdcarray~StackFrame~ callstack
        +rdcarray~ShaderChangeTrack~ variableChanges
        +rdcmap~Id, ShaderVariable~ ids
        +rdcarray~Id~ liveVariables
        +bool dead
        +ShaderDebugState* m_State
        +EnterFunction()
        +StepNext()
        +GetSrc()
        +SetDst()
        +SkipIgnoredInstructions()
        +ProcessScopeChange()
        +Finished()
    }

    class GlobalState {
        +rdcarray~ShaderVariable~ constants
        +rdcarray~rdcpair~Id, ShaderVariable~~ constantBlocks
        +rdcarray~ShaderVariable~ readOnlyResources
        +rdcarray~ShaderVariable~ readWriteResources
        +rdcarray~ShaderVariable~ samplers
        +rdcarray~ShaderVariable~ inputs
        +rdcarray~ShaderVariable~ outputs
    }

    class ShaderVariable {
        +rdcstr name
        +rdcstr typename
        +VarType type
        +uint8_t rows
        +uint8_t columns
        +bool rowMajor
        +rdcarray~ShaderVariable~ members
        +ShaderValue value
    }

    ThreadState --> GlobalState : references
    ThreadState --> ShaderVariable : contains
    GlobalState --> ShaderVariable : contains
```

- **ThreadState** tracks the execution position, local variables, call stack frames, and live variables.
- **GlobalState** holds all shared shader resources visible to threads.
- **ShaderVariable** represents variables with type, layout, and value information.

This abstraction is shared across the SPIR-V, DXIL, and DXBC debugging implementations.

Sources:  
- [renderdoc/driver/shaders/spirv/spirv_debug.h:120-230]()  
- [renderdoc/driver/shaders/dxil/dxil_debug.h:130-290]()

---

## Child Pages

For in-depth coverage of each shader format and the debugging system, please see:

- **[SPIR-V Processing](#3.1)** — Detailed parsing, reflection, editing, and disassembly of SPIR-V shaders, including `rdcspv::Processor`, `rdcspv::Reflector`, and `rdcspv::Editor`.

- **[DXIL Processing](#3.2)** — DXIL shader parsing and reflection using `DXIL::Program`, LLVM bitcode encoding/decoding, program editing, and debug information extraction.

- **[Shader Debugging](#3.3)** — Architecture and implementation of shader debugging for SPIR-V (`rdcspv::Debugger`), DXIL (`DXILDebug::Debugger`), and DXBC, focusing on execution simulation, variable tracking, and GPU resource interactions.

---

## Summary

This section of RenderDoc handles the complex processing and interactive debugging of shader programs foundational to graphics debugging. Through dedicated parsers and debuggers for SPIR-V, DXIL, and DXBC shader formats, RenderDoc provides:

- Accurate shader reflection and resource metadata extraction for UI and debugging usage.
- Human-readable disassembly output for deep code inspection.
- Full-featured debugging with breakpoint and stepping support.
- Integration with GPU resources to faithfully emulate texture and buffer operations during shader execution.

The modular architecture allows seamless extension and maintenance of shader support for evolving graphics APIs.

---

Sources:  
- [renderdoc/driver/shaders/spirv/spirv_debug.cpp](), [renderdoc/driver/shaders/spirv/spirv_reflect.cpp](), [renderdoc/driver/shaders/spirv/spirv_processor.cpp]()  
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp](), [renderdoc/driver/shaders/dxil/dxil_reflect.cpp](), [renderdoc/driver/shaders/dxil/dxil_bytecode.cpp]()  
- [renderdoc/driver/shaders/dxbc/dxbc_debug.cpp](), [renderdoc/driver/d3d12/d3d12_shaderdebug.cpp](), [renderdoc/driver/d3d11/d3d11_shaderdebug.cpp]()  
- [renderdoc/driver/vulkan/vk_shaderdebug.cpp](), [renderdoc/driver/vulkan/vk_shader_feedback.cpp]()

---

# Page: SPIR-V Processing

# SPIR-V Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderdoc/3rdparty/glslang/SPIRV/GlslangToSpv.cpp](renderdoc/3rdparty/glslang/SPIRV/GlslangToSpv.cpp)
- [renderdoc/3rdparty/glslang/SPIRV/SpvBuilder.cpp](renderdoc/3rdparty/glslang/SPIRV/SpvBuilder.cpp)
- [renderdoc/3rdparty/glslang/glslang/Include/Types.h](renderdoc/3rdparty/glslang/glslang/Include/Types.h)
- [renderdoc/3rdparty/glslang/glslang/Include/visibility.h](renderdoc/3rdparty/glslang/glslang/Include/visibility.h)
- [renderdoc/3rdparty/glslang/glslang/MachineIndependent/Initialize.cpp](renderdoc/3rdparty/glslang/glslang/MachineIndependent/Initialize.cpp)
- [renderdoc/3rdparty/glslang/glslang/MachineIndependent/Intermediate.cpp](renderdoc/3rdparty/glslang/glslang/MachineIndependent/Intermediate.cpp)
- [renderdoc/3rdparty/glslang/glslang/MachineIndependent/ParseContextBase.cpp](renderdoc/3rdparty/glslang/glslang/MachineIndependent/ParseContextBase.cpp)
- [renderdoc/3rdparty/glslang/glslang/MachineIndependent/ParseHelper.cpp](renderdoc/3rdparty/glslang/glslang/MachineIndependent/ParseHelper.cpp)
- [renderdoc/3rdparty/glslang/glslang/MachineIndependent/SymbolTable.h](renderdoc/3rdparty/glslang/glslang/MachineIndependent/SymbolTable.h)
- [renderdoc/3rdparty/glslang/glslang/MachineIndependent/Versions.cpp](renderdoc/3rdparty/glslang/glslang/MachineIndependent/Versions.cpp)
- [renderdoc/3rdparty/glslang/glslang/MachineIndependent/intermOut.cpp](renderdoc/3rdparty/glslang/glslang/MachineIndependent/intermOut.cpp)
- [renderdoc/3rdparty/glslang/glslang/MachineIndependent/linkValidate.cpp](renderdoc/3rdparty/glslang/glslang/MachineIndependent/linkValidate.cpp)
- [renderdoc/driver/shaders/spirv/extinst.glsl.std.450.grammar.json](renderdoc/driver/shaders/spirv/extinst.glsl.std.450.grammar.json)
- [renderdoc/driver/shaders/spirv/extinst.nonsemantic.shader.debuginfo.100.grammar.json](renderdoc/driver/shaders/spirv/extinst.nonsemantic.shader.debuginfo.100.grammar.json)
- [renderdoc/driver/shaders/spirv/gen_spirv_code.py](renderdoc/driver/shaders/spirv/gen_spirv_code.py)
- [renderdoc/driver/shaders/spirv/spir-v.xml](renderdoc/driver/shaders/spirv/spir-v.xml)
- [renderdoc/driver/shaders/spirv/spirv.core.grammar.json](renderdoc/driver/shaders/spirv/spirv.core.grammar.json)
- [renderdoc/driver/shaders/spirv/spirv_common.cpp](renderdoc/driver/shaders/spirv/spirv_common.cpp)
- [renderdoc/driver/shaders/spirv/spirv_common.h](renderdoc/driver/shaders/spirv/spirv_common.h)
- [renderdoc/driver/shaders/spirv/spirv_compile.cpp](renderdoc/driver/shaders/spirv/spirv_compile.cpp)
- [renderdoc/driver/shaders/spirv/spirv_compile.h](renderdoc/driver/shaders/spirv/spirv_compile.h)
- [renderdoc/driver/shaders/spirv/spirv_disassemble.cpp](renderdoc/driver/shaders/spirv/spirv_disassemble.cpp)
- [renderdoc/driver/shaders/spirv/spirv_editor.cpp](renderdoc/driver/shaders/spirv/spirv_editor.cpp)
- [renderdoc/driver/shaders/spirv/spirv_editor.h](renderdoc/driver/shaders/spirv/spirv_editor.h)
- [renderdoc/driver/shaders/spirv/spirv_gen.cpp](renderdoc/driver/shaders/spirv/spirv_gen.cpp)
- [renderdoc/driver/shaders/spirv/spirv_gen.h](renderdoc/driver/shaders/spirv/spirv_gen.h)
- [renderdoc/driver/shaders/spirv/spirv_op_helpers.h](renderdoc/driver/shaders/spirv/spirv_op_helpers.h)
- [renderdoc/driver/shaders/spirv/spirv_processor.cpp](renderdoc/driver/shaders/spirv/spirv_processor.cpp)
- [renderdoc/driver/shaders/spirv/spirv_processor.h](renderdoc/driver/shaders/spirv/spirv_processor.h)
- [renderdoc/driver/shaders/spirv/spirv_reflect.cpp](renderdoc/driver/shaders/spirv/spirv_reflect.cpp)
- [renderdoc/driver/shaders/spirv/spirv_reflect.h](renderdoc/driver/shaders/spirv/spirv_reflect.h)
- [renderdoc/driver/shaders/spirv/spirv_registry.md](renderdoc/driver/shaders/spirv/spirv_registry.md)
- [renderdoc/driver/vulkan/vk_overlay.cpp](renderdoc/driver/vulkan/vk_overlay.cpp)
- [renderdoc/driver/vulkan/vk_postvs.cpp](renderdoc/driver/vulkan/vk_postvs.cpp)

</details>



This page documents the SPIR-V processing subsystem in RenderDoc, responsible for parsing, reflection, editing, disassembly, and debugging of SPIR-V bytecode. SPIR-V is the standard intermediate language used by Vulkan, OpenGL (via extensions), and other modern graphics APIs for shader programs. The subsystem includes a set of core classes and tools that interact to enable detailed shader introspection, patching, and simulation.

This page covers the following key components:

- `rdcspv::Processor`: Core SPIR-V parsing and analysis
- `rdcspv::Reflector`: Reflection and metadata extraction
- `rdcspv::Editor`: Editing and manipulation of SPIR-V modules
- GLSL compilation via integration with the glslang compiler
- Generated SPIR-V opcode helpers used throughout
- Connections to shader debugging and resource inspection

---

## System Overview and Key Code Entities

The SPIR-V processing system in RenderDoc is structured around several primary classes. Their roles and responsibilities are summarized below and mapped in this diagram that bridges the natural language system concepts to code entities:

```mermaid
classDiagram
    class "rdcspv::Processor" as Processor {
        +Parse(const rdcarray<uint32_t>& spirvWords)
        +GetTypeForId(Id id)
        +GetDecorations(Id id)
        +EvaluateConstant(Id id, const rdcarray<SpecConstant>& specInfo)
    }
    class "rdcspv::Editor" as Editor {
        +AddOperation(Iter iter, const Operation &op)
        +Remove(Iter iter)
        +PreModify(Iter iter)
        +PostModify(Iter iter)
        +Prepare()
        +CreateEmpty(uint32_t major, uint32_t minor)
        +MakeId()
    }
    class "rdcspv::Reflector" as Reflector {
        +Parse(const rdcarray<uint32_t>& spirvWords)
        +Disassemble(const rdcstr &entryPoint, const rdcarray<SpecConstant> &specInfo, std::map<size_t, uint32_t> &instructionLines)
        +MakeReflection(GraphicsAPI sourceAPI, ShaderStage stage, const rdcstr &entryPoint, const rdcarray<SpecConstant> &specInfo, ShaderReflection &reflection, SPIRVPatchData &patchData)
    }
    class "rdcspv::Debugger" as Debugger {
        +BeginDebug(...)
        +ContinueDebug()
        +GetIterForInstruction(...)
        +ReadFromPointer(...)
        +WriteThroughPointer(...)
    }
    class "rdcspv::DebugAPIWrapper" as DebugAPIWrapper {
        <<interface>>
        +GetBufferLength(BindpointIndex bind)
        +ReadBufferValue(BindpointIndex bind, uint32_t offset, size_t byteSize, void* dst)
        +WriteBufferValue(BindpointIndex bind, uint32_t offset, size_t byteSize, const void* src)
        +ReadTexel(BindpointIndex imageBind, rdcarray<uint32_t> &coord, uint32_t sample, ShaderVariable &output)
        +WriteTexel(BindpointIndex imageBind, rdcarray<uint32_t> &coord, uint32_t sample, const ShaderVariable &value)
    }
    class "VulkanAPIWrapper" as VulkanAPIWrapper {
        -m_pDriver: WrappedVulkan*
        -m_DebugData: ShaderDebugData
        -m_Creation: VulkanCreationInfo
        -m_EventID: uint32_t
        -m_ShaderID: ResourceId
        +GetBufferLength(...)
        +ReadBufferValue(...)
        +WriteBufferValue(...)
        +ReadTexel(...)
        +WriteTexel(...)
    }
    Processor <|-- Editor
    Processor <|-- Reflector
    Processor <|-- Debugger
    DebugAPIWrapper <|.. VulkanAPIWrapper
    Debugger --> DebugAPIWrapper : uses
```

### Description of Key Classes

#### `rdcspv::Processor`

This is the fundamental class responsible for parsing the raw SPIR-V binary and interpreting its structure and semantics. It extracts:

- Types and their definitions
- Decorations and metadata
- Capabilities and extensions
- Entry points and execution models
- Constants and their values

It provides utility methods to query the types and decorations of specific IDs and evaluate constants including specialization constants.

#### `rdcspv::Editor`

Derived from `Processor`, the Editor class adds the ability to modify SPIR-V bytecode:

- Add new operations and types
- Remove or replace operations (marking them as NOPs)
- Modify resource bindings and decorations
- Prepare and validate the SPIR-V module after changes
- Create empty SPIR-V modules from scratch
- Generate new unique IDs for injected code

This class is used for on-the-fly shader patching and transformation within RenderDoc, for example modifying mesh output shaders or adding instrumentation.

#### `rdcspv::Reflector`

This class parses the SPIR-V bytecode for reflection purposes, extracting detailed metadata required by the rest of RenderDoc:

- Input/output signatures describing vertex attributes and fragment outputs
- Uniform buffers, storage buffers, images, samplers metadata
- Entry points, execution modes, and compiler debug info
- Composes `ShaderReflection` and `SPIRVPatchData` structures used by the UI and replay system

It is the primary client-facing interface for inspecting SPIR-V shaders.

#### GLSL Compilation (via glslang)

RenderDoc integrates the Khronos glslang compiler for compiling GLSL to SPIR-V and vice versa. This allows for the generation and rebuilding of SPIR-V modules, and supports injection of new code snippets during editing.

#### Generated Opcode Helpers

File `spirv_gen.cpp` contains autogenerated code providing utility functions and enums corresponding to the SPIR-V opcode set and decorations, easing parsing, printing, and editing tasks.

#### `rdcspv::Debugger`

Though mainly concerned with parsing and editing, the SPIR-V processing system is tightly coupled with shader debugging, implemented by the `rdcspv::Debugger` class, which executes SPIR-V instructions in a simulated environment, interacting with the GPU scene via the API wrapper.

---

## Data Flow and Integration

This flowchart shows the SPIR-V processing flow and inter-component relationships within RenderDoc:

```mermaid
flowchart TD
    subgraph RendererDoc
        A["SPIR-V Bytecode"] --> B["rdcspv::Processor"]
        B --> C["rdcspv::Editor"]
        B --> D["rdcspv::Reflector"]
        B --> E["rdcspv::Debugger"]
        C --> F["Modified SPIR-V Bytecode"]
        F --> G["Shader Compilation (via glslang)"]
        D --> H["ShaderReflection Data"]
        D --> I["SPIRVPatchData"]
        H --> J["UI Shader Inspection"]
        I --> E
        E --> K["ThreadState & Debug Trace"]
        L["DebugAPIWrapper"] --> E
        M["Graphics API (Vulkan etc.)"] --> L
        K --> J
    end
```

The raw SPIR-V bytecode is parsed initially by `Processor`. This forms the basis for reflection by `Reflector`, editing by `Editor`, and simulation/debugging by `Debugger`. Edited SPIR-V can feed back into compilation and rendering. The UI consumes reflection and debug state to provide shader inspection capabilities.

---

## Detailed Component Descriptions

### `rdcspv::Processor` Implementation Details

- Implements parsing by iterating over SPIR-V instructions.
- Maintains internal maps from IDs to opcodes, types, decorations.
- Provides `Parse()` method accepting SPIR-V binary word array.
- Uses `DataType` and related helpers to represent shader types.
- Handles specialization constant evaluation deciding final constant values.
- Abstracts storage class, execution models, built-in variables.
- Op decorations managed for stripping or reading annotations.
- Utilizes custom `Iter` iterator class over SPIR-V words for instruction traversal.

The class can be found defined and implemented from line ~25–150 in `spirv_processor.h` and `spirv_processor.cpp`.

### `rdcspv::Editor` Implementation Details

- Extends `Processor`, retaining all parsing and querying capabilities.
- Owns the SPIR-V word array that can be mutated.
- Implements `AddOperation()`, `Remove()`, and methods to insert/delete instructions.
- Supports deferred constants addition to reorder declarations.
- Manages ID generation with `MakeId` to avoid conflicts.
- Maintains mappings for scalar, vector, and composite types for reuse.
- Allows binding updates and capability changes.
- Prepares SPIR-V by inserting no-op instructions to ensure consistent layout before edits.
- Critical for live shader patching scenarios, such as mesh output conversion.

Primary implementation is in `spirv_editor.cpp` (~line 70-300) with API in `spirv_editor.h`.

### `rdcspv::Reflector` Implementation Details

- Parses and stores strings and debug info from SPIR-V annotations.
- Extracts input/output signatures for vertex and fragment shaders.
- Builds reflection info for constant blocks, samplers, images, and other resources.
- Supports remapping and stripping debug prefixes for GLSL compatibility.
- Implements a `Disassemble()` method to produce human-readable SPIR-V text with debug info.
- Handles specialization constants for reflection data.
- Integrates with RenderDoc's `ShaderReflection` and `SPIRVPatchData` structs for downstream use in the UI.

Definitions appear around line 110 in `spirv_reflect.h` and implementations spanning into the hundreds of lines in `spirv_reflect.cpp`.

### GLSL Compilation Support

- RenderDoc invokes the [glslang](https://github.com/KhronosGroup/glslang) library for higher-level shader compilation.
- This is used primarily to convert GLSL source into SPIR-V binary form usable by the processor and editor.
- While the details are handled by 3rd-party code, RenderDoc wraps this functionality for integration in editing pipelines.
- Covers compute, mesh, vertex, fragment, and other shader stages.

Relevant files are under `renderdoc/3rdparty/glslang`.

### Generated Opcode Helpers (`spirv_gen.cpp`)

- Provides facilities to stringify enums and bitfield flags used by SPIR-V instructions.
- Auto-generated from Khronos SPIR-V JSON grammar.
- Used to implement readable names for OpCodes, decorations, execution modes, etc.
- Supports debugging and disassembly.

See top comments and line 30-350 in `spirv_gen.cpp`.

---

## Shader Debugging: Interaction with SPIR-V Processing

While debugging shaders, the SPIR-V processing system works closely with:

- The `rdcspv::Debugger` class, which steps through SPIR-V instructions.
- `DebugAPIWrapper` interface that abstracts API-specific resource interaction.
- API-specific wrappers like `VulkanAPIWrapper` interpret buffer and image accesses based on RenderDoc's internal resource tracking.

The debugging workflow:

1. Compile and parse SPIR-V with `Processor` and `Editor`.
2. Reflect shader input/output and resource metadata with `Reflector`.
3. Initialize `Debugger` with debug state based on reflection and API context.
4. `Debugger` simulates shader execution threads (`ThreadState` models).
5. All memory reads/writes and texture sampling invoke calls through the `DebugAPIWrapper`.
6. Debug traces and variable states are collected and presented in the UI.

---

## Thread State Management in Debugging

The `ThreadState` class represents a single invocation's execution state in the shader being debugged. It includes:

| Field               | Description                                             |
|---------------------|---------------------------------------------------------|
| `ids`               | Current map of SPIR-V ID variables to values            |
| `live`              | List of currently live variables in the thread          |
| `callstack`         | Stack frames and local variables for function calls      |
| `inputs` / `outputs`| Input and output variable storage for the thread         |
| `privates`          | Private variables local to the thread                    |
| `pointersForId`     | Tracks pointers aliasing the same storage locations      |
| `lastWrite`         | Tracks most recent write instructions per variable       |
| `nextInstruction`   | The pointer to the next instruction to execute           |
| `diverged`          | Flags if the thread has diverged control flow            |
| `quadId` / `laneIndex` | For derivative calculation across 2x2 pixel quads      |

These data structures enable precise simulation of shader programs instruction-by-instruction.

---

## Capabilities and Limitations

RenderDoc supports a broad range of SPIR-V features but has nuanced coverage on some advanced and vendor-specific capabilities.

```mermaid
graph TD
    subgraph "Supported SPIR-V Features"
        A[SPIR-V Core 1.0 - 1.6] --> B[Scalar, Vector, Matrix Operations]
        A --> C[Control Flow: If, Loop, Switch]
        A --> D[Entry Points & Execution Models]
        A --> E[Texture Sampling and Image Load/Store]
        A --> F[Buffer Access and Uniform Management]
        A --> G[GLSL.std.450 Functions]
        A --> H[Debug Information Supporting Debugging]
    end
    subgraph "Partial Support"
        I[Subgroup/Group Operations (Partial)] 
        J[Physical Pointers (Limited)]
        K[Workgroup Memory (Limited)]
    end
    subgraph "Unsupported / Not Debuggable"
        L[Ray Tracing Extensions (KHR/VK)] 
        M[Vendor Extensions & OpenCL Kernels]
        N[Fragment Shading Rate]
        O[Cooperative Matrix Operations]
        P[Some Advanced Vulkan Features]
    end
```

The method `rdcspv::Reflector::CheckDebuggable` evaluates shader code for debug capability, checking for unsupported instructions or extensions and producing diagnostics.

---

## Summary

The SPIR-V processing subsystem in RenderDoc forms the backbone for shader inspection, modification, and debugging. It provides a layered design:

- `Processor` for parsing and internal representation
- `Editor` for mutation and patching
- `Reflector` for metadata extraction for UI and replay
- Integration with third-party GLSL compilation
- Generated helpers for SPIR-V opcodes and decorations
- Hooks enabling shader debugging through API abstraction

This architecture enables RenderDoc to inspect and debug SPIR-V shaders accurately and flexibly, supporting multiple API backends and evolving SPIR-V standards.

---

### Sources

- `renderdoc/driver/shaders/spirv/spirv_processor.h` (lines 25-162), `spirv_processor.cpp` (lines 25-250)
- `renderdoc/driver/shaders/spirv/spirv_editor.h` (lines 25-230), `spirv_editor.cpp` (lines 70-380)
- `renderdoc/driver/shaders/spirv/spirv_reflect.h` (lines 25-180), `spirv_reflect.cpp` (lines 25-1300)
- `renderdoc/driver/shaders/spirv/spirv_disassemble.cpp`
- `renderdoc/driver/shaders/spirv/spirv_gen.cpp`
- `renderdoc/driver/shaders/spirv/spirv_debug.h`, `spirv_debug.cpp`
- `renderdoc/3rdparty/glslang`

---

# Page: DXIL Processing

# DXIL Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderdoc/driver/d3d12/d3d12_dxil_debug.cpp](renderdoc/driver/d3d12/d3d12_dxil_debug.cpp)
- [renderdoc/driver/d3d12/d3d12_dxil_debug.h](renderdoc/driver/d3d12/d3d12_dxil_debug.h)
- [renderdoc/driver/d3d12/d3d12_shader_feedback.cpp](renderdoc/driver/d3d12/d3d12_shader_feedback.cpp)
- [renderdoc/driver/d3d12/d3d12_shaderdebug.h](renderdoc/driver/d3d12/d3d12_shaderdebug.h)
- [renderdoc/driver/shaders/dxil/dxil_bytecode.cpp](renderdoc/driver/shaders/dxil/dxil_bytecode.cpp)
- [renderdoc/driver/shaders/dxil/dxil_bytecode.h](renderdoc/driver/shaders/dxil/dxil_bytecode.h)
- [renderdoc/driver/shaders/dxil/dxil_bytecode_editor.cpp](renderdoc/driver/shaders/dxil/dxil_bytecode_editor.cpp)
- [renderdoc/driver/shaders/dxil/dxil_bytecode_editor.h](renderdoc/driver/shaders/dxil/dxil_bytecode_editor.h)
- [renderdoc/driver/shaders/dxil/dxil_common.h](renderdoc/driver/shaders/dxil/dxil_common.h)
- [renderdoc/driver/shaders/dxil/dxil_controlflow.cpp](renderdoc/driver/shaders/dxil/dxil_controlflow.cpp)
- [renderdoc/driver/shaders/dxil/dxil_controlflow.h](renderdoc/driver/shaders/dxil/dxil_controlflow.h)
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp](renderdoc/driver/shaders/dxil/dxil_debug.cpp)
- [renderdoc/driver/shaders/dxil/dxil_debug.h](renderdoc/driver/shaders/dxil/dxil_debug.h)
- [renderdoc/driver/shaders/dxil/dxil_debuginfo.cpp](renderdoc/driver/shaders/dxil/dxil_debuginfo.cpp)
- [renderdoc/driver/shaders/dxil/dxil_debuginfo.h](renderdoc/driver/shaders/dxil/dxil_debuginfo.h)
- [renderdoc/driver/shaders/dxil/dxil_disassemble.cpp](renderdoc/driver/shaders/dxil/dxil_disassemble.cpp)
- [renderdoc/driver/shaders/dxil/dxil_reflect.cpp](renderdoc/driver/shaders/dxil/dxil_reflect.cpp)
- [renderdoc/driver/shaders/dxil/dxil_stringise.cpp](renderdoc/driver/shaders/dxil/dxil_stringise.cpp)
- [renderdoc/driver/shaders/dxil/llvm_common.h](renderdoc/driver/shaders/dxil/llvm_common.h)
- [renderdoc/driver/shaders/dxil/llvm_encoder.cpp](renderdoc/driver/shaders/dxil/llvm_encoder.cpp)
- [renderdoc/driver/shaders/dxil/llvm_encoder.h](renderdoc/driver/shaders/dxil/llvm_encoder.h)
- [renderdoc/driver/shaders/dxil/renderdoc_dxil.vcxproj](renderdoc/driver/shaders/dxil/renderdoc_dxil.vcxproj)
- [renderdoc/driver/shaders/dxil/renderdoc_dxil.vcxproj.filters](renderdoc/driver/shaders/dxil/renderdoc_dxil.vcxproj.filters)
- [renderdoc/driver/vulkan/vk_shader_feedback.cpp](renderdoc/driver/vulkan/vk_shader_feedback.cpp)

</details>



This page documents the DXIL (DirectX Intermediate Language) processing subsystem in RenderDoc. DXIL is the shader bytecode format for DirectX 12 based on LLVM IR. RenderDoc's DXIL processing includes parsing, reflection, editing, disassembly, and debug information extraction for DXIL shaders.

For an overview of shader processing and debugging, see page [3]. For SPIR-V processing, see page [3.1]. For shader debugging, see page [3.3].

---

## System Overview

The DXIL processing system in RenderDoc is organized into modular components dedicated to various aspects of DXIL shader handling. These components are primarily employed by the D3D12 driver, replay system, and the Shader Viewer UI.

```mermaid
flowchart TD
    subgraph "DXILProcessing"
        DXIL_Program["DXIL::Program (dxil_bytecode.h/cpp)"]
        DXIL_Disassembler["dxil_disassemble.cpp"]
        DXIL_Reflector["dxil_reflect.cpp"]
        DXIL_Editor["DXIL::ProgramEditor (dxil_bytecode_editor.h/cpp)"]
        DXIL_Debugger["DXILDebug::Debugger (dxil_debug.h/cpp)"]
        DXIL_DebugInfo["dxil_debuginfo.cpp/h"]
    end

    subgraph "Integration"
        D3D12Replay["D3D12 Replay System"]
        ShaderViewer["Shader Viewer UI"]
        DebugAPIWrapper["D3D12DXILDebugAPIWrapper"]
    end

    D3D12Replay --> DXIL_Program
    DXIL_Program --> DXIL_Disassembler
    DXIL_Program --> DXIL_Reflector
    DXIL_Program --> DXIL_Editor
    DXIL_Program --> DXIL_DebugInfo
    DXIL_Program --> DXIL_Debugger

    DXIL_Disassembler --> ShaderViewer
    DXIL_Reflector --> ShaderViewer
    DXIL_Debugger --> ShaderViewer
    DXIL_DebugInfo --> DXIL_Debugger
    DebugAPIWrapper --> DXIL_Debugger
```

This architecture allows:
- Parsing raw DXIL bytecode via `DXIL::Program`.
- Extracting shader interface details through reflection modules.
- Converting the binary instructions to human-readable LLVM-style assembly.
- Editing and instrumenting DXIL bytecode with `ProgramEditor`.
- Debugging shader execution in a stepwise, state-tracked manner.
- Extracting and utilizing LLVM debug information for source-level debugging.

Sources:  
[renderdoc/driver/shaders/dxil/dxil_bytecode.cpp:25-170]()  
[renderdoc/driver/shaders/dxil/dxil_disassemble.cpp:25-175]()  
[renderdoc/driver/shaders/dxil/dxil_reflect.cpp:27-248]()  
[renderdoc/driver/shaders/dxil/dxil_bytecode_editor.cpp:30-156]()  
[renderdoc/driver/shaders/dxil/dxil_debug.cpp:25-1100]()  
[renderdoc/driver/shaders/dxil/dxil_debuginfo.cpp:25-200]()


---

## DXIL Bytecode Representation and Parsing

At the core of DXIL processing is the `DXIL::Program` class (defined in `dxil_bytecode.h/cpp`). This class encapsulates the parsed representation of DXIL bytecode, representing shader modules as LLVM-based IR.

### `DXIL::Program` Class and Associated Types

- The `Program` constructor takes DXIL shader binary data and parses it into internal data structures.
- Types are represented via `DXIL::Type` describing scalars, vectors, pointers, arrays, structs, and functions.
- `Value` is a base class for `Constant`, `Instruction`, `Function`, and other LLVM IR entities.
- Functions and global variables are represented and maintained internally.
- Metadata, including named metadata nodes, source debug info, and reflect data, are stored for further processing.

### Parsing Process

The parsing workflow includes these steps:

1. **Validation**: Check bytecode length and DXIL magic signature.
2. **Header Extraction**: Read program version, DXIL version, offset and size of LLVM bitcode.
3. **LLVM Bitcode Parsing**: Invoke LLVM bitcode reader to parse the embedded LLVM IR.
4. **Type Decoding**: Parse type records, including type kinds and structure.
5. **Value and Constant Parsing**: Decode constants (`CONST_NULL`, `INTEGER`, `FLOAT`, `STRING`, etc.), and set up values and placeholders for forward references.
6. **Instruction Parsing**: Build instruction sequences for each function from LLVM instructions.
7. **Metadata Extraction**: Extract named metadata nodes describing entry points, resources, debug information, and more.

### Code Entity Overview

```mermaid
classDiagram
    class "DXIL::Program" {
        +Program(const byte* bytes, size_t length)
        +bool Valid(...)
        +const Metadata* GetMetadataByName(const rdcstr &name) const
        +rdcarray<const Type*> m_Types
        +rdcarray<Constant*> m_Constants
        +rdcarray<GlobalVar*> m_GlobalVars
        +rdcarray<Function*> m_Functions
        +rdcarray<NamedMetadata*> m_NamedMeta
        +uint32_t m_DXILVersion
        +uint32_t m_Major
        +uint32_t m_Minor
    }
    class "DXIL::Type"
    class "DXIL::Value"
    class "DXIL::Constant"
    class "DXIL::Instruction"
    class "DXIL::Function"

    "DXIL::Constant" --|> "DXIL::Value"
    "DXIL::Instruction" --|> "DXIL::Value"
    "DXIL::Function" --|> "DXIL::Value"
    "DXIL::Program" o-- "DXIL::Type"
    "DXIL::Program" o-- "DXIL::Function"
    "DXIL::Program" o-- "DXIL::Constant"
```

Sources:  
[renderdoc/driver/shaders/dxil/dxil_bytecode.h:25-170]()  
[renderdoc/driver/shaders/dxil/dxil_bytecode.cpp:120-330]()  
[renderdoc/driver/shaders/dxil/dxil_bytecode.cpp:340-450]()


---

## DXIL Disassembly

RenderDoc includes a disassembler (`dxil_disassemble.cpp`) that converts the parsed DXIL IR into a textual, human-readable assembly, closely resembling LLVM IR but adapted for DXIL specifics.

### Disassembly Pipeline

```mermaid
flowchart TD
    DXILProgram["DXIL::Program"]
    TypeString["Type::toString()"]
    ValueString["Value::toString()"]
    InstString["Instruction::toString()"]
    BlockString["Block Formatting"]
    FuncString["Function Formatting"]
    GlobalString["Global Variable Formatting"]
    MetaString["Metadata Formatting"]
    Output["Disassembled Assembly Text"]

    DXILProgram --> TypeString
    DXILProgram --> ValueString
    DXILProgram --> GlobalString
    DXILProgram --> MetaString
    ValueString --> InstString
    TypeString --> InstString
    InstString --> BlockString
    BlockString --> FuncString
    FuncString --> Output
    GlobalString --> Output
    MetaString --> Output
```

### Disassembly Features

- Escaping and formatting of identifiers and strings.
- Detection and proper formatting of DXIL intrinsic functions (`dx.op.*`).
- Recognition and special handling of null, undef, and debug intrinsics.
- Formatting global variables, functions, blocks, and instructions in SSA form.
- Metadata and debug info formatting embedded alongside code.

This textual output feeds UI components like the Shader Viewer for read-only display and inspection.

Sources:  
[renderdoc/driver/shaders/dxil/dxil_disassemble.cpp:40-1100]()


---

## DXIL Reflection

DXIL reflection provides structured information about shader input/output signatures, resource bindings, entry points, and constant buffers by querying the DXIL metadata.

### Key Data Structures

- `DXIL::EntryPointInterface`: Represents a single shader entry point with information on inputs, outputs, resources, and patch constants.
- `EntryPointInterface::Signature`: Represents a shader signature element with semantic, register index/rows/columns, interpolation, and system-value type.
- `EntryPointInterface::ResourceBase`: Describes resource bindings including type, name, bind points, and space.

### Reflection Process

- The reflection system parses the `"dx.entryPoints"` metadata node and related metadata to extract:
  - Input signature elements (vertex inputs, pixel shader inputs, etc.)
  - Output signature elements
  - CBVs (constant buffers), SRVs, UAVs, and samplers
  - Patch constant data for hull shaders

### Class Diagram

```mermaid
classDiagram
    class "DXIL::EntryPointInterface" {
        +name: rdcstr
        +function: DXIL::Function*
        +inputs: rdcarray<Signature>
        +outputs: rdcarray<Signature>
        +patchConstants: rdcarray<Signature>
        +srvs: rdcarray<ResourceBase>
        +uavs: rdcarray<ResourceBase>
        +cbuffers: rdcarray<ResourceBase>
        +samplers: rdcarray<ResourceBase>
        +EntryPointInterface(const Metadata*)
    }
    class "DXIL::EntryPointInterface::Signature" {
        +name: rdcstr
        +type: DXIL::Type*
        +interpMode: InterpolationMode
        +rows: uint32_t
        +cols: uint32_t
        +startRow: uint32_t
        +startCol: uint32_t
    }
    class "DXIL::EntryPointInterface::ResourceBase" {
        +id
        +name: rdcstr
        +type
        +space
        +regBase
        +regCount
        +resClass: ResourceClass
    }
    "DXIL::EntryPointInterface" o-- "DXIL::EntryPointInterface::Signature"
    "DXIL::EntryPointInterface" o-- "DXIL::EntryPointInterface::ResourceBase"
```

Sources:  
[renderdoc/driver/shaders/dxil/dxil_reflect.cpp:65-248]()  
[renderdoc/driver/shaders/dxil/dxil_reflect.cpp:287-493]()


---

## DXIL Debug Information Extraction

DXIL shaders can contain LLVM-based debug metadata allowing source-level debugging, variable name/type tracking, and mapping instructions back to source locations.

### Relevant Concepts and Classes

- `DIVariable`: Debug variable info with name, type, scope, and argument number.
- `DIType`: Hierarchical representation of variable and type debug info.
- `DILocation`: Source code line/column and nested inlining locations.
- `DIScope` and `DIFile`: Source scopes containing file, directory data.
- `Metadata`: Represents parsed LLVM metadata nodes in DXIL.

### Debug Metadata Parsing

- The `Program::ParseDebugMetaRecord` method handles metadata records such as `FILE`, `COMPILE_UNIT`, `BASIC_TYPE`, `DERIVED_TYPE`, `COMPOSITE_TYPE`, `ENUMERATOR`, `SUBPROGRAM`, and others.
- It reconstructs debug information trees, linking variables to types and source locations.
- This information is later used by the DXIL debugger to enrich source-level stepping.

### Class Diagram

```mermaid
classDiagram
    class "DIVariable" {
        +name: rdcstr
        +type: DIType*
        +scope: DIScope*
        +argNo: int
    }
    class "DIType" {
        +name: rdcstr
        +byteSize: uint32_t
        +encoding: DW_Encoding
        +baseType: DIType*
        +elements: rdcarray<DIType*>
    }
    class "DILocation" {
        +line: uint32_t
        +col: uint32_t
        +scope: DIScope*
        +inlinedAt: DILocation*
    }
    class "DIScope" {
        +name: rdcstr
        +file: DIFile*
    }
    class "DIFile" {
        +filename: rdcstr
        +directory: rdcstr
    }
    "DIVariable" --> "DIType"
    "DILocation" --> "DIScope"
    "DIScope" --> "DIFile"
```

Sources:  
[renderdoc/driver/shaders/dxil/dxil_debuginfo.cpp:25-200]()  
[renderdoc/driver/shaders/dxil/dxil_debuginfo.h:26-131]()


---

## DXIL Bytecode Editing via `ProgramEditor`

RenderDoc provides `DXIL::ProgramEditor` for programmatic modification of DXIL shader bytecode.

### Features

- Inherits from `DXIL::Program`, initializing the parser state with a non-debug DXIL container slice.
- Supports creating and modifying instructions, types, constants, functions, and global variables.
- Facilitates insertion of new instructions for instrumentation, debugging additions, or shader feedback mechanisms.
- Upon destruction, re-encodes the modified bytecode back into the shader container, replacing the relevant DXIL chunk.
- Strips debug chunks that might become stale after editing (e.g., `ILDB` and `STAT` chunks).

### Key Methods

- Construction from a `DXBCContainer` and a modifiable byte buffer for output.
- `AddTemp()`: Reserve temporary registers for inserted instructions.
- `DeclareUAV()`, `InsertOperation()`, `CloneInstruction()` for bytecode manipulation.
- Validation through integration with the DXC validator if available (debug builds).

### Class Diagram

```mermaid
classDiagram
    class "DXIL::ProgramEditor" {
        +ProgramEditor(const DXBC::DXBCContainer *, bytebuf &)
        +~ProgramEditor()
        +AddTemp() uint32_t
        +DeclareUAV(const ResourceDecl &, uint32_t, uint32_t, uint32_t) ResourceIdentifier
        +InsertOperation(size_t idx, const Operation &op)
        +CloneInstruction(Instruction *)
        -m_OutBlob : bytebuf &
        -m_PSV, m_RDAT : auxiliary containers
    }
    class "DXIL::Program"
    "DXIL::ProgramEditor" --|> "DXIL::Program"
```

Sources:  
[renderdoc/driver/shaders/dxil/dxil_bytecode_editor.cpp:30-156]()  
[renderdoc/driver/d3d12/d3d12_shader_feedback.cpp:90-396]()


---

## DXIL Shader Debugging

RenderDoc implements a DXIL shader debugger (`DXILDebug::Debugger`), allowing simulation and inspection of shader execution at the instruction level.

### Main Components

- `DXILDebug::Debugger`: Manages debug sessions, stepping, variable inspection, thread and global state.
- `DXILDebug::GlobalState` & `ThreadState`: Hold current state of shader globals and threads respectively.
- `DebugAPIWrapper`: Abstract interface implemented by D3D12-specific class (`D3D12DXILDebugAPIWrapper`) to provide shader-accessible API functionality during debugging (e.g., resource loads, sampling).
- Integration with control flow analysis to manage divergent and convergent blocks of shader execution.

### Debugging Workflow

```mermaid
sequenceDiagram
    participant ShaderViewer
    participant D3D12Replay
    participant DXILProgram as DXIL::Program
    participant DXILDebugger as DXILDebug::Debugger
    participant APIWrapper as D3D12DXILDebugAPIWrapper
    participant GPU as "D3D12 GPU"

    ShaderViewer->>D3D12Replay: RequestShaderDebug()
    D3D12Replay->>DXILProgram: Parse DXIL Bytecode
    D3D12Replay->>DXILDebugger: Instantiate Debugger(program)
    DXILDebugger->>DXILProgram: RetrieveProgramInfo()
    DXILDebugger->>APIWrapper: CreateWrapper()
    APIWrapper->>GPU: FetchResourceData()
    GPU-->>APIWrapper: ProvideData()
    APIWrapper-->>DXILDebugger: ForwardData()
    DXILDebugger-->>ShaderViewer: ProvideDebugState()

    loop DebuggingSession
        ShaderViewer->>DXILDebugger: Step/Continue()
        DXILDebugger->>APIWrapper: RequestResourceData()
        APIWrapper->>GPU: FetchResourceData()
        GPU-->>APIWrapper: ProvideData()
        APIWrapper-->>DXILDebugger: ResourceData
        DXILDebugger-->>ShaderViewer: UpdatedDebugState()
    end
```

- The debugger maintains emulated GPU thread contexts tracking variables and memory.
- It supports multi-threading simulation, logging, and validation.
- Debug info extracted from DXIL enables source-level stepping and variable inspection.

Sources:  
[renderdoc/driver/shaders/dxil/dxil_debug.cpp:25-1100]()  
[renderdoc/driver/shaders/dxil/dxil_debug.h:37-233]()  
[renderdoc/driver/d3d12/d3d12_dxil_debug.cpp:36-200]()


---

## Summary

RenderDoc's DXIL processing subsystem provides a comprehensive framework for working with DirectX 12 shader bytecode. It accomplishes:

- **Parsing**: Reading and validating DXIL encapsulated LLVM bitcode.
- **Reflection**: Extracting detailed shader interface data for resource and signature inspection.
- **Disassembly**: Generating human-readable DXIL assembly for presentation and analysis.
- **Editing**: Modifying and instrumenting DXIL bytecode using a powerful programmatic editor.
- **Debug Information**: Parsing LLVM debug metadata for precise source-level mappings.
- **Shader Debugging**: Simulating DXIL shader execution with full thread and global state tracking, integrated with API wrappers.

These components tightly integrate with the D3D12 replay system and the RenderDoc UI (especially the Shader Viewer), enabling developers to inspect, debug, and modify DXIL shaders effectively.

---

# Appendix: Terminology and Key Classes Mapping

```mermaid
graph TD
    DL["“DXIL Processing” (Natural Language)"] -->|Implemented by| P["DXIL::Program"]
    P --> Dis["dxil_disassemble.cpp"]
    P --> Ref["dxil_reflect.cpp"]
    P --> Ed["DXIL::ProgramEditor"]
    P --> DbgInfo["dxil_debuginfo.cpp"]
    P --> Dbg["DXILDebug::Debugger"]

    Dbg --> API["D3D12DXILDebugAPIWrapper"]
    API --> D3D12Replay["D3D12 Replay System"]
    Dbg --> ShaderViewer["Shader Viewer UI"]

    ShaderViewer & D3D12Replay --> DXILProcessing["RenderDoc DXIL Processing Subsystem"]

    style DL fill:#f9f,stroke:#000,stroke-width:1px
    style P fill:#bbf,stroke:#000
    style Dis fill:#ccf,stroke:#000
    style Ref fill:#ccf,stroke:#000
    style Ed fill:#ccf,stroke:#000
    style DbgInfo fill:#ccf,stroke:#000
    style Dbg fill:#fbf,stroke:#000
    style API fill:#eee,stroke:#000
```

Sources: Aggregated from entire DXIL processing files in RenderDoc repo.

---

# References

- `renderdoc/driver/shaders/dxil/dxil_bytecode.h` [25-170]()
- `renderdoc/driver/shaders/dxil/dxil_bytecode.cpp` [25-170](), [180-330](), [340-450]()
- `renderdoc/driver/shaders/dxil/dxil_disassemble.cpp` [25-175]()
- `renderdoc/driver/shaders/dxil/dxil_reflect.cpp` [27-248](), [287-493]()
- `renderdoc/driver/shaders/dxil/dxil_bytecode_editor.cpp` [30-156]()
- `renderdoc/driver/shaders/dxil/dxil_debug.cpp` [25-1100]()
- `renderdoc/driver/shaders/dxil/dxil_debug.h` [37-233]()
- `renderdoc/driver/shaders/dxil/dxil_debuginfo.cpp` [25-200]()
- `renderdoc/driver/shaders/dxil/dxil_debuginfo.h` [26-131]()
- `renderdoc/driver/d3d12/d3d12_dxil_debug.cpp` [36-200]()
- `renderdoc/driver/d3d12/d3d12_shader_feedback.cpp` [90-396]()

---

# Page: Shader Debugging

# Shader Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderdoc/driver/d3d11/d3d11_shaderdebug.cpp](renderdoc/driver/d3d11/d3d11_shaderdebug.cpp)
- [renderdoc/driver/d3d12/d3d12_dxil_debug.cpp](renderdoc/driver/d3d12/d3d12_dxil_debug.cpp)
- [renderdoc/driver/d3d12/d3d12_dxil_debug.h](renderdoc/driver/d3d12/d3d12_dxil_debug.h)
- [renderdoc/driver/d3d12/d3d12_shader_feedback.cpp](renderdoc/driver/d3d12/d3d12_shader_feedback.cpp)
- [renderdoc/driver/d3d12/d3d12_shaderdebug.cpp](renderdoc/driver/d3d12/d3d12_shaderdebug.cpp)
- [renderdoc/driver/d3d12/d3d12_shaderdebug.h](renderdoc/driver/d3d12/d3d12_shaderdebug.h)
- [renderdoc/driver/gl/gl_shaderdebug.cpp](renderdoc/driver/gl/gl_shaderdebug.cpp)
- [renderdoc/driver/shaders/dxbc/dx_debug.cpp](renderdoc/driver/shaders/dxbc/dx_debug.cpp)
- [renderdoc/driver/shaders/dxbc/dx_debug.h](renderdoc/driver/shaders/dxbc/dx_debug.h)
- [renderdoc/driver/shaders/dxbc/dxbc_bytecode.cpp](renderdoc/driver/shaders/dxbc/dxbc_bytecode.cpp)
- [renderdoc/driver/shaders/dxbc/dxbc_bytecode.h](renderdoc/driver/shaders/dxbc/dxbc_bytecode.h)
- [renderdoc/driver/shaders/dxbc/dxbc_bytecode_ops.cpp](renderdoc/driver/shaders/dxbc/dxbc_bytecode_ops.cpp)
- [renderdoc/driver/shaders/dxbc/dxbc_bytecode_ops.h](renderdoc/driver/shaders/dxbc/dxbc_bytecode_ops.h)
- [renderdoc/driver/shaders/dxbc/dxbc_bytecode_vendorext.cpp](renderdoc/driver/shaders/dxbc/dxbc_bytecode_vendorext.cpp)
- [renderdoc/driver/shaders/dxbc/dxbc_common.h](renderdoc/driver/shaders/dxbc/dxbc_common.h)
- [renderdoc/driver/shaders/dxbc/dxbc_container.cpp](renderdoc/driver/shaders/dxbc/dxbc_container.cpp)
- [renderdoc/driver/shaders/dxbc/dxbc_container.h](renderdoc/driver/shaders/dxbc/dxbc_container.h)
- [renderdoc/driver/shaders/dxbc/dxbc_debug.cpp](renderdoc/driver/shaders/dxbc/dxbc_debug.cpp)
- [renderdoc/driver/shaders/dxbc/dxbc_debug.h](renderdoc/driver/shaders/dxbc/dxbc_debug.h)
- [renderdoc/driver/shaders/dxbc/dxbc_reflect.cpp](renderdoc/driver/shaders/dxbc/dxbc_reflect.cpp)
- [renderdoc/driver/shaders/dxbc/dxbc_sdbg.cpp](renderdoc/driver/shaders/dxbc/dxbc_sdbg.cpp)
- [renderdoc/driver/shaders/dxbc/dxbc_sdbg.h](renderdoc/driver/shaders/dxbc/dxbc_sdbg.h)
- [renderdoc/driver/shaders/dxbc/dxbc_spdb.cpp](renderdoc/driver/shaders/dxbc/dxbc_spdb.cpp)
- [renderdoc/driver/shaders/dxbc/dxbc_spdb.h](renderdoc/driver/shaders/dxbc/dxbc_spdb.h)
- [renderdoc/driver/shaders/dxbc/dxbc_stringise.cpp](renderdoc/driver/shaders/dxbc/dxbc_stringise.cpp)
- [renderdoc/driver/shaders/dxil/dxil_bytecode.cpp](renderdoc/driver/shaders/dxil/dxil_bytecode.cpp)
- [renderdoc/driver/shaders/dxil/dxil_bytecode.h](renderdoc/driver/shaders/dxil/dxil_bytecode.h)
- [renderdoc/driver/shaders/dxil/dxil_bytecode_editor.cpp](renderdoc/driver/shaders/dxil/dxil_bytecode_editor.cpp)
- [renderdoc/driver/shaders/dxil/dxil_bytecode_editor.h](renderdoc/driver/shaders/dxil/dxil_bytecode_editor.h)
- [renderdoc/driver/shaders/dxil/dxil_common.h](renderdoc/driver/shaders/dxil/dxil_common.h)
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp](renderdoc/driver/shaders/dxil/dxil_debug.cpp)
- [renderdoc/driver/shaders/dxil/dxil_debug.h](renderdoc/driver/shaders/dxil/dxil_debug.h)
- [renderdoc/driver/shaders/dxil/dxil_debuginfo.cpp](renderdoc/driver/shaders/dxil/dxil_debuginfo.cpp)
- [renderdoc/driver/shaders/dxil/dxil_debuginfo.h](renderdoc/driver/shaders/dxil/dxil_debuginfo.h)
- [renderdoc/driver/shaders/dxil/dxil_disassemble.cpp](renderdoc/driver/shaders/dxil/dxil_disassemble.cpp)
- [renderdoc/driver/shaders/dxil/dxil_reflect.cpp](renderdoc/driver/shaders/dxil/dxil_reflect.cpp)
- [renderdoc/driver/shaders/dxil/dxil_stringise.cpp](renderdoc/driver/shaders/dxil/dxil_stringise.cpp)
- [renderdoc/driver/shaders/dxil/llvm_common.h](renderdoc/driver/shaders/dxil/llvm_common.h)
- [renderdoc/driver/shaders/dxil/llvm_encoder.cpp](renderdoc/driver/shaders/dxil/llvm_encoder.cpp)
- [renderdoc/driver/shaders/dxil/llvm_encoder.h](renderdoc/driver/shaders/dxil/llvm_encoder.h)
- [renderdoc/driver/shaders/spirv/spirv_debug.cpp](renderdoc/driver/shaders/spirv/spirv_debug.cpp)
- [renderdoc/driver/shaders/spirv/spirv_debug.h](renderdoc/driver/shaders/spirv/spirv_debug.h)
- [renderdoc/driver/shaders/spirv/spirv_debug_glsl450.cpp](renderdoc/driver/shaders/spirv/spirv_debug_glsl450.cpp)
- [renderdoc/driver/shaders/spirv/spirv_debug_setup.cpp](renderdoc/driver/shaders/spirv/spirv_debug_setup.cpp)
- [renderdoc/driver/vulkan/vk_shader_feedback.cpp](renderdoc/driver/vulkan/vk_shader_feedback.cpp)
- [renderdoc/driver/vulkan/vk_shaderdebug.cpp](renderdoc/driver/vulkan/vk_shaderdebug.cpp)
- [util/test/demos/vk/vk_shader_debug_zoo.cpp](util/test/demos/vk/vk_shader_debug_zoo.cpp)
- [util/test/tests/Vulkan/VK_Shader_Debug_Zoo.py](util/test/tests/Vulkan/VK_Shader_Debug_Zoo.py)

</details>



This page documents the architecture and implementation of RenderDoc's shader debugging system, which enables step-by-step execution, variable inspection, and resource interaction for shaders compiled to different intermediate representations: SPIR-V (for Vulkan), DXIL (for D3D12), and DXBC (for D3D11). It covers the shared abstract interfaces, API-specific debugger implementations, and the API wrapper interface used to interact with GPU resources during debugging.

---

## System Architecture

RenderDoc's shader debugging framework is designed to abstract the underlying shader bytecode format and the API resource model, enabling a consistent debugging experience across Vulkan, D3D12, and D3D11. The system centers around:

- A debugger interface that parses and steps through shader instructions in the target language.
- A thread state object maintaining per-thread shader execution state, including call stack and variable values.
- An API wrapper interface abstracting resource accesses like buffer reads/writes and texture sampling.
- API-specific implementations of the debugger and the API wrapper.

### System-to-Code Mapping: High-Level Overview

```mermaid
%% Diagram: System-to-Code Mapping for Shader Debugging
graph TD
    IShaderDebugger["IShaderDebugger (interface)"]
    SPIRVDebugger["rdcspv::Debugger (SPIR-V)"]
    DXILDebugger["DXILDebug::Debugger (DXIL)"]
    DXBCDebugger["DXBCDebug::Debugger (DXBC)"]

    DebugAPIWrapper["DebugAPIWrapper (interface)"]
    VulkanAPIWrapper["VulkanAPIWrapper"]
    D3D12ShaderDebug["D3D12ShaderDebug"]
    D3D11DebugAPIWrapper["D3D11DebugAPIWrapper"]

    IShaderDebugger --> SPIRVDebugger
    IShaderDebugger --> DXILDebugger
    IShaderDebugger --> DXBCDebugger

    DebugAPIWrapper --> VulkanAPIWrapper
    DebugAPIWrapper --> D3D12ShaderDebug
    DebugAPIWrapper --> D3D11DebugAPIWrapper

    SPIRVDebugger --> VulkanAPIWrapper
    DXILDebugger --> D3D12ShaderDebug
    DXBCDebugger --> D3D11DebugAPIWrapper
```

This design allows each debugger implementation to focus on instruction-level interpretation of its respective shader bytecode, delegating resource access to the API wrapper that understands the particular API's resource layout and GPU interaction.

Sources:
- [renderdoc/driver/shaders/spirv/spirv_debug.h:33-168]()
- [renderdoc/driver/shaders/dxil/dxil_debug.h:60-165]()
- [renderdoc/driver/shaders/dxbc/dxbc_debug.h]()
- [renderdoc/driver/vulkan/vk_shaderdebug.cpp:130-283]()
- [renderdoc/driver/d3d12/d3d12_shaderdebug.cpp:40-185]()
- [renderdoc/driver/d3d11/d3d11_shaderdebug.cpp:44-125]()

---

### Component Roles

- **IShaderDebugger**: Defines the abstract interface for a generic shader debugger.
- **rdcspv::Debugger (SPIR-V)**: Implements the debugger for SPIR-V shaders targeting Vulkan.
- **DXILDebug::Debugger (DXIL)**: Implements the debugger for DXIL shaders targeting D3D12.
- **DXBCDebug::Debugger (DXBC)**: Implements the debugger for legacy DXBC bytecode used by D3D11.
- **DebugAPIWrapper (interface)**: Abstracts API-specific resource and input access needed by the debugger.
- **VulkanAPIWrapper, D3D12ShaderDebug, D3D11DebugAPIWrapper**: Concrete implementations of the API wrapper for Vulkan, D3D12, and D3D11 respectively.

---

## Shader Debugging Workflow

Shader debugging proceeds by initializing the debugger on a shader invocation, setting up the execution state, then stepping through the shader bytecode one instruction at a time. At each step, the debugger updates the thread state, handling variables, control flow, and accessing resources via the API wrapper as necessary.

The key stages are:

1. **Initialization**: The debugger parses the shader bytecode, builds internal representations (e.g., control flow, variables).
2. **Setup**: Thread state for the shader invocation is created and initialized with inputs, uniforms, and global state.
3. **Stepping Instructions**: The debugger emulates each instruction, updating variables and control flow accordingly.
4. **Resource Interaction**: When instructions access buffers, textures, or inputs, calls are made to the API wrapper implementation for that API.
5. **State Inspection**: Variable values, call stack, and program counter can be inspected after each step.
6. **Termination**: The debugger exits when execution completes or encounters a stop condition.

### Workflow-to-Code Mapping

```mermaid
%% Diagram: Shader Debugging Workflow and Code Entities
flowchart TD
    Start([Start]) --> InitDebugger["Debugger::Parse()/Init()"]
    InitDebugger --> SetupState["ThreadState::EnterFunction()/Setup"]
    SetupState --> StepLoop{Step Execution}
    StepLoop -->|Next Instruction| ExecuteOp["ExecuteInstruction/ProcessOperation"]
    ExecuteOp --> UpdateState["Update ThreadState"]
    UpdateState --> CheckEnd{End of Shader?}
    CheckEnd -->|No| InspectState["Inspect State (variables, callstack)"]
    InspectState --> StepLoop
    CheckEnd -->|Yes| End([End])

    subgraph "API Wrapper Interactions"
        ExecuteOp -.-> ReadBuffer["DebugAPIWrapper::ReadBufferValue()"]
        ExecuteOp -.-> WriteBuffer["DebugAPIWrapper::WriteBufferValue()"]
        ExecuteOp -.-> SampleTexture["DebugAPIWrapper::ReadTexel()"]
        ExecuteOp -.-> AccessInputs["DebugAPIWrapper::FillInputValue()"]
    end
```

Sources:
- [renderdoc/driver/shaders/spirv/spirv_debug.cpp:150-445]()
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp:1060-1360]()
- [renderdoc/driver/shaders/dxbc/dxbc_debug.cpp:40-90]()

---

## Core Components

### DebugAPIWrapper Interface

`DebugAPIWrapper` is the core abstraction that isolates the shader debugger from the underlying API details while allowing the debugger to interact with the runtime GPU resources.

#### Responsibilities
- Reading and writing to buffers.
- Reading and writing arbitrary memory addresses.
- Reading and writing texels for images and textures.
- Populating system values and inputs for shader variables.
- Reporting debug messages.
- Querying thread-specific properties, such as lane indices or helper invocations.

#### Important Methods

| Method                                   | Description                                                  |
|------------------------------------------|--------------------------------------------------------------|
| `AddDebugMessage(MessageCategory, MessageSeverity, MessageSource, rdcstr)` | Logging debug messages.                                       |
| `GraphicsAPI GetGraphicsAPI()`            | Returns the API type (e.g., Vulkan, D3D12).                  |
| `bool SimulateThreaded()`                 | Indicates if simulation uses multiple threads.               |
| `ResourceId GetShaderID()`                 | Retrieve the identifier of the shader being debugged.        |
| `uint64_t GetBufferLength(ShaderBindIndex)` | Returns the size of a bound buffer resource.                  |
| `void ReadLocationValue(int32_t location, ShaderVariable &var)` | Read shader input location data.                              |
| `void ReadBufferValue(ShaderBindIndex, offset, size, void*)` | Reads data from a bound buffer at an offset.                 |
| `void WriteBufferValue(ShaderBindIndex, offset, size, const void*)` | Writes data to a bound buffer at an offset.                  |
| `void ReadAddress(uint64_t address, size_t, void*)`          | Read from arbitrary memory address (used commonly for pointers). |
| `void WriteAddress(uint64_t address, size_t, const void*)`   | Write to arbitrary memory address.                            |
| `DeviceOpResult ReadTexel(ShaderBindIndex imageBind, ShaderVariable coord, uint32_t sample, ShaderVariable &output)` | Sample texel from image.                                    |
| `DeviceOpResult WriteTexel(ShaderBindIndex imageBind, ShaderVariable coord, uint32_t sample, ShaderVariable value)` | Write texel to image.                                      |
| `void FillInputValue(ShaderVariable &var, ShaderBuiltin, uint32_t threadIndex, uint32_t location, uint32_t component)` | Fill shader builtin input values.                         |
| `uint32_t GetThreadProperty(uint32_t threadIndex, ThreadProperty prop)` | Get thread-specific properties such as lane id.           |
| `bool QueueSampleGather(...)`             | Queue texture sampling or gather operations (for async execution). |
| `bool QueueCalculateMathOp(...)`          | Queue a math operation for GPU-assisted calculation.          |
| `bool GetQueuedResults(...)`               | Retrieve results from queued operations.                       |
| `bool QueuedOpsHasSpace()`                 | Check if there is space for more queued operations.           |

#### API-Specific Implementations

| API          | API Wrapper Class        | Source Range                     |
|--------------|-------------------------|---------------------------------|
| Vulkan       | `VulkanAPIWrapper`      | [vk_shaderdebug.cpp:131-274]()  |
| D3D12 (DXIL) | `D3D12ShaderDebug`      | [d3d12_shaderdebug.cpp:44-152]()|
| D3D11 (DXBC) | `D3D11DebugAPIWrapper`  | [d3d11_shaderdebug.cpp:44-125]()|

---

### Thread State and Variables

The shader debugger maintains execution state in per-thread objects that track:

- Call stack of function calls.
- Live variable snapshots.
- The program counter (instruction pointer).
- Changes and events for variables.

#### SPIR-V Example: `rdcspv::ThreadState`

```mermaid
classDiagram
class rdcspv::ThreadState {
  +rdcarray<StackFrame*> callstack
  +rdcflatmap<Id, ShaderVariable> ids
  +rdcflatmap<Id, bool> live
  +rdcarray<ShaderVariableChange> changes
  +uint32_t nextInstruction
  +bool Finished()
  +void EnterFunction(rdcarray<Id> arguments)
  +void SetDst(...)
  +ShaderVariable GetSrc(...)
}

class ShaderVariable {
  +rdcstr name
  +VarType type
  +uint8_t rows
  +uint8_t columns
  +ShaderValue value
  +rdcarray<ShaderVariable> members
}

class StackFrame {
  +Id function
  +Id lastBlock
  +Id curBlock
  +rdcarray<ShaderVariable> locals
}

rdcspv::ThreadState o-- ShaderVariable
rdcspv::ThreadState o-- StackFrame
```

- `ShaderVariable` encapsulates all variable data including scalars, vectors, arrays, structures, and GPU pointers.
- ThreadState calls `EnterFunction()` to simulate function call frames, and tracks live variables and changes during execution.

Sources:
- [renderdoc/driver/shaders/spirv/spirv_debug.cpp:176-201]()
- [renderdoc/driver/shaders/dxil/dxil_debug.h:135-165]()

---

## API-Specific Debugger Implementations

### SPIR-V Debugger (Vulkan)

The SPIR-V debugger interprets Vulkan SPIR-V code, leveraging `rdcspv::Debugger`, a comprehensive software simulator of SPIR-V instructions. It leverages `VulkanAPIWrapper` for resource access.

- Parses and processes SPIR-V instruction stream.
- Maintains `ThreadState` and `GlobalState` reflecting execution and global variables.
- Supports complex SPIR-V features including derivatives, images, and subgroups.
- Uses `VulkanAPIWrapper` to read descriptors, buffers, and textures during debug.

```mermaid
graph TD
    rdcspv_Processor["rdcspv::Processor"]
    rdcspv_Debugger["rdcspv::Debugger"]
    rdcspv_ThreadState["rdcspv::ThreadState"]
    rdcspv_GlobalState["rdcspv::GlobalState"]
    VulkanAPIWrapper["VulkanAPIWrapper"]

    rdcspv_Processor --> rdcspv_Debugger
    rdcspv_Debugger --> rdcspv_ThreadState
    rdcspv_Debugger --> rdcspv_GlobalState
    rdcspv_Debugger --> VulkanAPIWrapper
```

Sources:
- [renderdoc/driver/shaders/spirv/spirv_debug.cpp:164-3234]()
- [renderdoc/driver/vulkan/vk_shaderdebug.cpp:130-274]()

---

### DXIL Debugger (D3D12)

The DXIL debugger uses `DXILDebug::Debugger` to interpret LLVM-based DXIL bytecode, handling D3D12 shader debugging.

Features include:

- LLVM IR decoding for DXIL instructions.
- Detailed type handling and debug info parsing.
- Thread and global state tracking similar to SPIR-V.
- Resource access via the `D3D12ShaderDebug` API wrapper.

```mermaid
graph TD
    DXILDebug_Debugger["DXILDebug::Debugger"]
    DXILDebug_ThreadState["DXILDebug::ThreadState"]
    DXILDebug_GlobalState["DXILDebug::GlobalState"]
    D3D12ShaderDebug["D3D12ShaderDebug"]

    DXILDebug_Debugger --> DXILDebug_ThreadState
    DXILDebug_Debugger --> DXILDebug_GlobalState
    DXILDebug_Debugger --> D3D12ShaderDebug
```

This system supports sophisticated features such as direct computation of math intrinsics on the GPU, sample/gather operations, and detailed resource binding.

Sources:
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp:97-8900]()
- [renderdoc/driver/d3d12/d3d12_shaderdebug.cpp:44-152]()
- [renderdoc/driver/d3d12/d3d12_dxil_debug.cpp:1-150]()

---

### DXBC Debugger (D3D11)

The DXBC debugger (`DXBCDebug::Debugger`) interprets the legacy DirectX Bytecode assembly format.

- Handles typical shader operations, variables, and control flow.
- Resource and input access via the `D3D11DebugAPIWrapper`.
- Supports the specific data structures and resource models from D3D11.

```mermaid
graph TD
    DXBCDebug_Debugger["DXBCDebug::Debugger"]
    DXBCDebug_State["DXBCDebug::State"]
    DXBCDebug_GlobalState["DXBCDebug::GlobalState"]
    D3D11DebugAPIWrapper["D3D11DebugAPIWrapper"]

    DXBCDebug_Debugger --> DXBCDebug_State
    DXBCDebug_Debugger --> DXBCDebug_GlobalState
    DXBCDebug_Debugger --> D3D11DebugAPIWrapper
```

Sources:
- [renderdoc/driver/shaders/dxbc/dxbc_debug.cpp:42-9782]()
- [renderdoc/driver/d3d11/d3d11_shaderdebug.cpp:44-320]()

---

## Key Debugging Features

### Variable Inspection and Tracking

All debuggers use a common `ShaderVariable` structure allowing:

- Inspection of scalar, vector, and matrix types.
- Support for nested structs and arrays.
- GPU pointer encoding and decoding mechanisms for dereferencing.
- Tracking of per-step changes for variable values.
- Handling of special types such as samplers and images.

| Feature          | Description                                                      |
|------------------|------------------------------------------------------------------|
| Supported Types  | floats, integers (signed/unsigned), booleans, vectors, matrices, structs, arrays, GPU pointers |
| Value Tracking   | Step-wise tracking of variable state changes                     |
| Pointers        | Encoded pointers for GPU memory referencing and dereferencing   |
| Compound Types  | Recursive structure for nested types                            |

Sources:
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp:56-190]()
- [renderdoc/driver/shaders/spirv/spirv_debug_setup.cpp:40-124]()

---

### Buffer and Texture Access

Resource reads and writes during debugging are mediated by the API wrapper. This includes:

- Buffer reads and writes for appropriate ranges.
- Texture sampling and gathers for image instructions.
- Handling of dynamic offsets and descriptors.
- CPU-side simulation for some operations, GPU-assisted for others where queued.

```mermaid
sequenceDiagram
    participant UI as "UI"
    participant Debugger as "Shader Debugger"
    participant APIWrapper as "DebugAPIWrapper"
    participant GPU as "GPU Resources"

    UI->>Debugger: User commands step execution
    Debugger->>Debugger: Execute current instruction

    alt Buffer Access Needed
        Debugger->>APIWrapper: ReadBufferValue()
        APIWrapper->>GPU: Map buffer, read data
        GPU-->>APIWrapper: Buffer data
        APIWrapper-->>Debugger: Return data
    else Texture Access Needed
        Debugger->>APIWrapper: ReadTexel()
        APIWrapper->>GPU: Sample texture
        GPU-->>APIWrapper: Texel data
        APIWrapper-->>Debugger: Return data
    end

    Debugger-->>UI: Update UI state with new variable values
```

Sources:
- [renderdoc/driver/vulkan/vk_shaderdebug.cpp:290-324]()
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp:1136-1178]()
- [renderdoc/driver/d3d12/d3d12_shaderdebug.cpp:154-219]()

---

### Shader Operations Implementation

- Arithmetic and logic operations are performed directly in the debugger.
- Complex math operations can be queued for GPU-assisted calculation (e.g., using dedicated math intrinsics shaders in D3D12).
- Texture sample and gather operations are implemented via wrapper calls to actual runtime resources.
- Derivative calculations are either numerically simulated or GPU-assisted where available.
- Atomic operations are simulated with careful tracking of variable states.

Sources:
- [renderdoc/driver/d3d12/d3d12_shaderdebug.cpp:87-152]()
- [renderdoc/driver/vulkan/vk_shaderdebug.cpp:574-722]()

---

### Control Flow Handling

The debuggers emulate control flow instructions such as branches, loops, calls, and returns by updating the program counter and managing the call stack structure accordingly. This allows stepping and breakpoints to work correctly through complex shader logic.

```mermaid
graph TD
    Start([Start]) --> Fetch["Fetch Instruction"]
    Fetch --> CheckType{"Instruction Type"}

    CheckType -->|Branch| Branch["Evaluate Branch Condition"]
    Branch --> UpdatePC["Update Program Counter"]

    CheckType -->|Function Call| Call["Push Callstack, Set Next Instruction"]
    Call --> UpdatePC

    CheckType -->|Return| Return["Pop Callstack, Restore Context"]
    Return --> UpdatePC

    CheckType -->|Loop| Loop["Process Loop Control"]
    Loop --> UpdatePC

    CheckType -->|Other| Execute["Execute Instruction"]
    Execute --> UpdatePC

    UpdatePC --> End([End])
```

Sources:
- [renderdoc/driver/shaders/spirv/spirv_debug.cpp:2100-2300]()
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp:3200-3500]()
- [renderdoc/driver/shaders/dxbc/dxbc_debug.cpp:3800-4000]()

---

## API-Specific Considerations

### Vulkan (SPIR-V)

- Descriptor sets are read through the `VulkanAPIWrapper`, which collates and caches descriptor data.
- Push constants and specialization constants are modeled in the debugger state.
- Subgroup operations and derivatives are simulated in software.
- Images and buffers are accessed through Vulkan replay's resource access APIs.
- Multithreading is supported to parallelize instruction execution where possible.

Sources:
- [renderdoc/driver/vulkan/vk_shaderdebug.cpp:135-265]()
- [renderdoc/driver/shaders/spirv/spirv_debug.cpp:2000-2800]()

---

### D3D12 (DXIL)

- Uses root signatures and descriptor heaps to access shader resources.
- The `D3D12ShaderDebug` API wrapper manages descriptor sets and constant buffer data.
- Math intrinsics and sampling ops can be dispatched on the GPU via compute shaders to accelerate complex operations during debug.
- Supports wave operations emulated in the debugger core.

Sources:
- [renderdoc/driver/d3d12/d3d12_shaderdebug.cpp:87-152]()
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp:1000-2000]()

---

### D3D11 (DXBC)

- Accesses buffers and textures using D3D11 resources and immediate context.
- Handles constant buffers and resource views as per D3D11 conventions.
- Provides shader input values through wrapper interface.
- Supports legacy features aligned to D3D11 shader model constraints.

Sources:
- [renderdoc/driver/d3d11/d3d11_shaderdebug.cpp:44-125]()
- [renderdoc/driver/shaders/dxbc/dxbc_debug.cpp:42-95]()

---

## Debugging Limitations

| Limitation               | Description                                            |
|--------------------------|--------------------------------------------------------|
| Performance              | Debugging is software-simulated and slower than GPU execution. |
| Wave/Subgroup Operations | Partial or limited simulation of cross-lane operations. |
| Derivative Accuracy      | Numerical derivatives may differ from hardware results. |
| Complex Math             | Some math intrinsics may not fully match shader hardware precision. |
| API-Specific Features    | Certain API-specific operations or extensions may not be supported. |

Sources:
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp:32-43]()
- [renderdoc/driver/shaders/spirv/spirv_debug_setup.cpp:380-510]()

---

## Integration with UI

Shader debugging is integrated into RenderDoc's Qt-based Shader Viewer (see page [5.2]). This integration enables:

- Line-by-line stepping through shader code.
- Display and inspection of variable values by scope.
- Viewing and navigating the call stack during debug.
- Setting breakpoints on instructions or variable changes.
- Real-time updates of shader inputs, outputs, and resource bindings.

Sources:
- [renderdoc/driver/vulkan/vk_shaderdebug.cpp:280-290]()*
- [renderdoc/driver/d3d12/d3d12_shaderdebug.cpp:75-85]()*

---

This design allows RenderDoc to support advanced shader debugging features across multiple graphics APIs with a coherent, extensible architecture. Each shader bytecode format's peculiarities are encapsulated in their debugger implementations, while the `DebugAPIWrapper` interface ensures a uniform resource access layer abstracted per-API.

Sources Summary:
- [renderdoc/driver/shaders/spirv/spirv_debug.h:25-164]()
- [renderdoc/driver/shaders/spirv/spirv_debug.cpp:150-450]()
- [renderdoc/driver/vulkan/vk_shaderdebug.cpp:130-280]()
- [renderdoc/driver/shaders/dxil/dxil_debug.h:53-165]()
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp:95-9000]()
- [renderdoc/driver/d3d12/d3d12_shaderdebug.cpp:40-185]()
- [renderdoc/driver/shaders/dxbc/dxbc_debug.cpp:40-9800]()
- [renderdoc/driver/d3d11/d3d11_shaderdebug.cpp:40-125]()

---

# Page: Replay System

# Replay System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderdoc/core/image_viewer.cpp](renderdoc/core/image_viewer.cpp)
- [renderdoc/core/replay_proxy.cpp](renderdoc/core/replay_proxy.cpp)
- [renderdoc/core/replay_proxy.h](renderdoc/core/replay_proxy.h)
- [renderdoc/driver/d3d11/d3d11_replay.cpp](renderdoc/driver/d3d11/d3d11_replay.cpp)
- [renderdoc/driver/d3d11/d3d11_replay.h](renderdoc/driver/d3d11/d3d11_replay.h)
- [renderdoc/driver/d3d12/d3d12_replay.cpp](renderdoc/driver/d3d12/d3d12_replay.cpp)
- [renderdoc/driver/d3d12/d3d12_replay.h](renderdoc/driver/d3d12/d3d12_replay.h)
- [renderdoc/driver/gl/gl_replay.cpp](renderdoc/driver/gl/gl_replay.cpp)
- [renderdoc/driver/gl/gl_replay.h](renderdoc/driver/gl/gl_replay.h)
- [renderdoc/driver/vulkan/vk_debug.cpp](renderdoc/driver/vulkan/vk_debug.cpp)
- [renderdoc/driver/vulkan/vk_info.cpp](renderdoc/driver/vulkan/vk_info.cpp)
- [renderdoc/driver/vulkan/vk_info.h](renderdoc/driver/vulkan/vk_info.h)
- [renderdoc/driver/vulkan/vk_replay.cpp](renderdoc/driver/vulkan/vk_replay.cpp)
- [renderdoc/driver/vulkan/vk_replay.h](renderdoc/driver/vulkan/vk_replay.h)
- [renderdoc/replay/replay_driver.h](renderdoc/replay/replay_driver.h)

</details>



The Replay System is the core RenderDoc subsystem responsible for loading, replaying, and analyzing captured graphics API frames. It provides a unified interface for the UI and analysis tools to interact with captured data, regardless of the underlying graphics API.

This page documents the architecture, key interfaces, and main operations of the Replay System. For shader debugging details, see page [3].

---

## System Architecture

The Replay System is structured around the `IReplayDriver` interface, which is implemented by API-specific replay drivers such as Vulkan, D3D12, D3D11, and OpenGL. These drivers handle API-specific replay logic and resource management. An additional proxy layer (`ReplayProxy`) enables remote replay by serializing and forwarding replay commands to a remote server, allowing RenderDoc to analyze captures on different machines or platforms.

### Diagram: High-Level Replay System and Code Entities

```mermaid
flowchart TD
    subgraph "UI"
        QRenderDoc["QRenderDoc"]
        PipelineStateViewer["PipelineStateViewer"]
        BufferViewer["BufferViewer"]
        TextureViewer["TextureViewer"]
        ShaderViewer["ShaderViewer"]
        PixelHistoryView["PixelHistoryView"]
    end

    subgraph "Replay System"
        ReplayController["ReplayController"]
        ReplayProxy["ReplayProxy (core/replay_proxy.cpp)"]
        IReplayDriver["IReplayDriver (replay/replay_driver.h)"]
        VulkanReplay["VulkanReplay (driver/vulkan/vk_replay.cpp)"]
        D3D12Replay["D3D12Replay (driver/d3d12/d3d12_replay.cpp)"]
        D3D11Replay["D3D11Replay (driver/d3d11/d3d11_replay.cpp)"]
        GLReplay["GLReplay (driver/gl/gl_replay.cpp)"]
    end

    subgraph "Capture Data"
        RDCFile["RDCFile"]
        SDFile["SDFile"]
    end

    QRenderDoc --> ReplayController
    PipelineStateViewer --> ReplayController
    BufferViewer --> ReplayController
    TextureViewer --> ReplayController
    ShaderViewer --> ReplayController
    PixelHistoryView --> ReplayController

    ReplayController --> ReplayProxy
    ReplayProxy --> IReplayDriver

    IReplayDriver --> VulkanReplay
    IReplayDriver --> D3D12Replay
    IReplayDriver --> D3D11Replay
    IReplayDriver --> GLReplay

    VulkanReplay --> RDCFile
    D3D12Replay --> RDCFile
    D3D11Replay --> RDCFile
    GLReplay --> RDCFile

    RDCFile --> SDFile
```

**Sources:**  
- [renderdoc/driver/vulkan/vk_replay.h:307-377]()  
- [renderdoc/core/replay_proxy.cpp:36-117]()  
- [renderdoc/replay/replay_driver.h:124-252]()  
- [renderdoc/driver/d3d12/d3d12_replay.h:101-162]()  
- [renderdoc/driver/d3d11/d3d11_replay.h:133-181]()  
- [renderdoc/driver/gl/gl_replay.h:120-184]()  

---

## IReplayDriver Interface and API-Specific Replay Drivers

At the heart of the Replay System is the `IReplayDriver` interface, which abstracts replay operations across all supported graphics APIs. Each API driver implements this interface to provide replay functionality tailored to that API's specifics.

Supported implementations include:

| API Driver      | Class Name                        | File Location                     | Description                         |
|-----------------|----------------------------------|---------------------------------|-----------------------------------|
| Vulkan          | `VulkanReplay`                   | `driver/vulkan/vk_replay.cpp/h` | Implements Vulkan replay and analysis logic |
| Direct3D 12     | `D3D12Replay`                   | `driver/d3d12/d3d12_replay.cpp/h` | Implements Direct3D 12 replay and analysis |
| Direct3D 11     | `D3D11Replay`                   | `driver/d3d11/d3d11_replay.cpp/h` | Implements Direct3D 11 replay and analysis |
| OpenGL          | `GLReplay`                     | `driver/gl/gl_replay.cpp/h`      | Implements OpenGL/GLES replay and analysis |

### Diagram: Replay Drivers and Their Interface

```mermaid
classDiagram
    class "IReplayDriver (replay/replay_driver.h)" as IReplayDriver
    class "VulkanReplay (vk_replay.h)" as VulkanReplay
    class "D3D12Replay (d3d12_replay.h)" as D3D12Replay
    class "D3D11Replay (d3d11_replay.h)" as D3D11Replay
    class "GLReplay (gl_replay.h)" as GLReplay

    IReplayDriver <|-- VulkanReplay
    IReplayDriver <|-- D3D12Replay
    IReplayDriver <|-- D3D11Replay
    IReplayDriver <|-- GLReplay

    IReplayDriver : +ReplayLog()
    IReplayDriver : +GetResources()
    IReplayDriver : +GetTextures()
    IReplayDriver : +GetBuffers()
    IReplayDriver : +GetShader()
    IReplayDriver : +DisassembleShader()
    IReplayDriver : +RenderOverlay()
    IReplayDriver : +PickPixel()
    IReplayDriver : +GetShaderEntryPoints()
    IReplayDriver : +GetFrameRecord()
    IReplayDriver : +GetPostVS()
    IReplayDriver : +GetDescriptors()
```

**Sources:**  
- [renderdoc/replay/replay_driver.h:125-252]()  
- [renderdoc/driver/vulkan/vk_replay.h:307-377]()  
- [renderdoc/driver/d3d12/d3d12_replay.h:101-162]()  
- [renderdoc/driver/d3d11/d3d11_replay.h:133-181]()  
- [renderdoc/driver/gl/gl_replay.h:120-184]()  

---

## Core Replay Operations

The Replay System exposes core operations via the `IReplayDriver` interface. These are the key capabilities used by the UI and analysis workflows.

### Frame Replay

The central task is to replay the captured frame or portions of it:

- The method `ReplayLog(uint32_t endEventID, ReplayLogType replayType)` re-executes all captured API events up to `endEventID`.
- It supports replay types such as full replay, only draw calls, or replay without draws but preserving state.
- Frame replay updates internal pipeline and resource state to reflect the frame at that event.

```mermaid
flowchart TD
    "ReplayLog()"["ReplayLog()"] --> "API-specific ReplayLog"
    "API-specific ReplayLog" --> "Re-execute captured events"
    "Re-execute captured events" --> "Update pipeline/resource state"
    "Update pipeline/resource state" --> "UI/Analysis"
```

**Sources:**  
- [renderdoc/driver/vulkan/vk_replay.cpp:204-213]()  
- [renderdoc/driver/d3d12/d3d12_replay.cpp:340-352]()  
- [renderdoc/driver/d3d11/d3d11_replay.cpp:297-311]()  
- [renderdoc/driver/gl/gl_replay.cpp:121-132]()  

---

### Resource Enumeration and Inspection

The system allows enumeration and detailed inspection of resources used within the capture:

| Resource Type | Major Methods in `IReplayDriver`           | Typical API Calls                           |
|---------------|--------------------------------------------|--------------------------------------------|
| Textures      | `GetTextures()`, `GetTexture(ResourceId)` | `VulkanReplay::GetTextures()`, etc.        |
| Buffers       | `GetBuffers()`, `GetBuffer(ResourceId)`   | `D3D12Replay::GetBuffers()`, etc.          |
| Shaders       | `GetShaderEntryPoints()`, `GetShader()`, `DisassembleShader()` | `GLReplay::GetShaderEntryPoints()`, etc.   |
| Pipeline State| `SavePipelineState()`                       | API-specific implementations call to refresh and store pipeline state |

Extracted resource metadata includes formats, dimensions, usages, and states at the current event.

**Sources:**  
- [renderdoc/driver/vulkan/vk_replay.cpp:317-429]()  
- [renderdoc/driver/d3d12/d3d12_replay.cpp:389-518]()  
- [renderdoc/driver/gl/gl_replay.cpp:244-682]()  

---

### Shader Debugging and Disassembly

Replay drivers support shader inspection and debugging through:

- Retrieval of shader entry points.
- Viewing shader reflection data.
- Disassembling shader binaries to readable text.
- Interfacing with debug systems to trace shader execution.

Key interface methods:

- `GetShaderEntryPoints(ResourceId shader)`
- `GetShader(ResourceId pipeline, ResourceId shader, ShaderEntryPoint entry)`
- `DisassembleShader(ResourceId pipeline, const ShaderReflection*, const rdcstr& target)`

**Sources:**  
- [renderdoc/driver/vulkan/vk_replay.h:278-305]()  
- [renderdoc/driver/d3d11/d3d11_replay.h:109-131]()  

---

### Overlay Rendering

Replay drivers also handle rendering overlays on top of the replay output to assist analysis, including:

- Checkerboard patterns for cleared regions.
- Highlight boxes for selected pixels or mesh data.
- Debug grid overlays.

These are implemented in API drivers and invoked via calls like `RenderCheckerboard`, `RenderHighlightBox`, and `RenderOverlay`.

**Sources:**  
- [renderdoc/driver/vulkan/vk_replay.cpp:741-975]()  
- [renderdoc/driver/gl/gl_debug.cpp:732-833]()  

---

## Remote Replay with ReplayProxy

RenderDoc supports remote replay through the `ReplayProxy` system (`core/replay_proxy.cpp/h`), which acts as a serialization bridge between the UI and a replay server on another machine or platform.

- The `ReplayProxy` class implements the `IReplayDriver` interface.
- Replay commands from the UI are encoded, sent over the network to the remote server, executed there by an API-specific replay driver, and results sent back.
- This enables capturing on one device and debugging on another, including mobile or embedded platforms.

### Diagram: Remote Replay Communication Flow

```mermaid
sequenceDiagram
    participant "QRenderDoc (UI Client)"
    participant "ReplayProxy (core/replay_proxy.cpp)"
    participant "RemoteServer"
    participant "IReplayDriver (API Implementation)"

    QRenderDoc->>ReplayProxy: Invoke IReplayDriver method (e.g., GetTextures)
    ReplayProxy->>RemoteServer: Serialize request and send
    RemoteServer->>IReplayDriver: Execute replay method
    IReplayDriver-->>RemoteServer: Return results
    RemoteServer-->>ReplayProxy: Serialize results and send
    ReplayProxy-->>QRenderDoc: Return results to UI
```

**Sources:**  
- [renderdoc/core/replay_proxy.cpp:1-108]()  
- [renderdoc/core/replay_proxy.h:36-117]()  

---

## Post-Vertex Shader (Post-VS) Data Capture

The Replay System supports capturing the post-vertex processing data from vertex, geometry, task, and mesh shader stages, which is critical for mesh debugging and inspection.

- Initialization and capture via `InitPostVSBuffers()` and related methods.
- Stores captured vertex data per stage and per instance for detailed analysis.
- API-specific capturing mechanisms use the native capabilities: e.g., transform feedback in OpenGL and Vulkan, stream-output in D3D11/12, or compute shader-based capture.

### Diagram: Post-VS Data Capture Flow

```mermaid
flowchart TD
    "User selects draw event" --> "InitPostVS(passEvents)"
    "InitPostVS(passEvents)" --> "Check available shader stages"
    "Check shader stages" -->|"VS Stage Present"| "Capture VS stage output"
    "Check shader stages" -->|"GS Stage Present"| "Capture GS stage output"
    "Check shader stages" -->|"Task Shader Present"| "Capture Task stage output"
    "Check shader stages" -->|"Mesh Shader Present"| "Capture Mesh stage output"
    "Capture stage output" --> "Store post-VS mesh data"
    "Store post-VS mesh data" --> "Enable detailed mesh inspection"
```

**Sources:**  
- [renderdoc/driver/vulkan/vk_replay.h:160-218]()  
- [renderdoc/driver/d3d12/d3d12_replay.h:45-97]()  
- [renderdoc/driver/d3d11/d3d11_replay.h:45-98]()  
- [renderdoc/driver/gl/gl_replay.h:40-95]()  

---

## Texture Display and Pixel Picking

To aid in visual debugging, the Replay System supports displaying textures and selecting pixels at specific coordinates.

- The UI requests textures via `GetTextures()`.
- Textures can be viewed using various display configurations such as channel masking, mip levels, and component remapping.
- The `RenderTexture()` method draws the texture to an output window.
- Pixel values can be queried at arbitrary locations with `PickPixel()`.
- API drivers implement these using native rendering or readback techniques.

### Diagram: Texture Display and Pixel Picking Process

```mermaid
flowchart TD
    "UI requests textures with GetTextures()" --> "User selects texture"
    "User selects texture" --> "Configure TextureDisplay parameters"
    "Configure TextureDisplay" --> "Call RenderTexture(cfg)"
    "RenderTexture(cfg)" --> "Display texture in output window"
    "User selects pixel via UI" --> "Call PickPixel(texture, x, y, subresource)"
    "PickPixel()" --> "Return pixel color value"
    "Return pixel color value" --> "UI displays pixel information"
```

**Sources:**  
- [renderdoc/driver/vulkan/vk_debug.cpp:25-1117]()  
- [renderdoc/driver/gl/gl_debug.cpp:286-455]()  

---

## Integration with UI and Analysis Tools

The Replay System exposes functionality through a controller layer (`ReplayController`) that manages replay sessions.

- The UI components (pipeline state viewer, texture viewer, mesh viewer, etc.) interact with the controller.
- The controller coordinates resource and state caching, replay calls, and forwards requests to the appropriate API replay driver or remote proxy.
- This decouples UI from backend API details, enabling a smooth user experience regardless of the active replay driver.

### Diagram: UI Integration with Replay System

```mermaid
flowchart TD
    "UI Components" --> "ReplayController"
    "ReplayController" --> "ResourceCache"
    "ReplayController" --> "StateCache"
    "ReplayController" --> "IReplayDriver (Replay Proxy or API Driver)"
    "IReplayDriver" --> "API Driver Implementation (VulkanReplay, D3D12Replay, etc.)"
```

**Sources:**  
- [renderdoc/core/image_viewer.cpp:36-168]()  

---

## Summary

The Replay System provides a unified framework for replaying captured GPU API commands, inspecting graphics resources, debugging shaders, and rendering overlays to assist graphics debugging. Its design abstracts away API differences via the `IReplayDriver` interface, enabling cross-API support. Additionally, the remote replay proxy system allows captures to be analyzed on remote machines or platforms, greatly enhancing flexibility.

This system is essential for RenderDoc's ability to offer deep frame inspection and shader debugging across multiple modern graphics APIs with seamless UI integration.

For detailed information on specific implementations, please see the child pages:
- [Vulkan Replay](#4.1)
- [Remote Replay](#4.2)

---

# Links to Child Pages

- [Vulkan Replay](#4.1) – Detailed documentation of the Vulkan replay driver, including resource reconstruction, pipeline state, post-VS data capture, overlay rendering, pixel history, performance counters, and the VulkanDebugManager.

- [Remote Replay](#4.2) – Architecture and implementation of remote replay and the replay proxy system, including the ReplayProxy serialization bridge, Android capture support, and the remote server.

---

**This concludes the overview of RenderDoc’s Replay System.**

---

# Page: Vulkan Replay

# Vulkan Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qrenderdoc/Windows/PixelHistoryView.cpp](qrenderdoc/Windows/PixelHistoryView.cpp)
- [qrenderdoc/Windows/PixelHistoryView.h](qrenderdoc/Windows/PixelHistoryView.h)
- [renderdoc.sln](renderdoc.sln)
- [renderdoc/data/glsl/depth_copy.frag](renderdoc/data/glsl/depth_copy.frag)
- [renderdoc/data/glsl/depth_copyms.frag](renderdoc/data/glsl/depth_copyms.frag)
- [renderdoc/data/hlsl/d3d12_pixelhistory.hlsl](renderdoc/data/hlsl/d3d12_pixelhistory.hlsl)
- [renderdoc/data/hlsl/depth_copy.hlsl](renderdoc/data/hlsl/depth_copy.hlsl)
- [renderdoc/data/hlsl/pixelhistory.hlsl](renderdoc/data/hlsl/pixelhistory.hlsl)
- [renderdoc/driver/d3d11/d3d11_counters.cpp](renderdoc/driver/d3d11/d3d11_counters.cpp)
- [renderdoc/driver/d3d11/d3d11_debug.cpp](renderdoc/driver/d3d11/d3d11_debug.cpp)
- [renderdoc/driver/d3d11/d3d11_debug.h](renderdoc/driver/d3d11/d3d11_debug.h)
- [renderdoc/driver/d3d11/d3d11_overlay.cpp](renderdoc/driver/d3d11/d3d11_overlay.cpp)
- [renderdoc/driver/d3d11/d3d11_pixelhistory.cpp](renderdoc/driver/d3d11/d3d11_pixelhistory.cpp)
- [renderdoc/driver/d3d11/d3d11_postvs.cpp](renderdoc/driver/d3d11/d3d11_postvs.cpp)
- [renderdoc/driver/d3d11/d3d11_rendermesh.cpp](renderdoc/driver/d3d11/d3d11_rendermesh.cpp)
- [renderdoc/driver/d3d11/d3d11_rendertexture.cpp](renderdoc/driver/d3d11/d3d11_rendertexture.cpp)
- [renderdoc/driver/d3d11/renderdoc_d3d11.vcxproj](renderdoc/driver/d3d11/renderdoc_d3d11.vcxproj)
- [renderdoc/driver/d3d12/d3d12_debug.cpp](renderdoc/driver/d3d12/d3d12_debug.cpp)
- [renderdoc/driver/d3d12/d3d12_debug.h](renderdoc/driver/d3d12/d3d12_debug.h)
- [renderdoc/driver/d3d12/d3d12_overlay.cpp](renderdoc/driver/d3d12/d3d12_overlay.cpp)
- [renderdoc/driver/d3d12/d3d12_pixelhistory.cpp](renderdoc/driver/d3d12/d3d12_pixelhistory.cpp)
- [renderdoc/driver/d3d12/d3d12_postvs.cpp](renderdoc/driver/d3d12/d3d12_postvs.cpp)
- [renderdoc/driver/d3d12/d3d12_rendermesh.cpp](renderdoc/driver/d3d12/d3d12_rendermesh.cpp)
- [renderdoc/driver/d3d12/d3d12_rendertexture.cpp](renderdoc/driver/d3d12/d3d12_rendertexture.cpp)
- [renderdoc/driver/d3d12/d3d12_state.cpp](renderdoc/driver/d3d12/d3d12_state.cpp)
- [renderdoc/driver/d3d12/d3d12_state.h](renderdoc/driver/d3d12/d3d12_state.h)
- [renderdoc/driver/gl/gl_counters.cpp](renderdoc/driver/gl/gl_counters.cpp)
- [renderdoc/driver/gl/gl_debug.cpp](renderdoc/driver/gl/gl_debug.cpp)
- [renderdoc/driver/gl/gl_outputwindow.cpp](renderdoc/driver/gl/gl_outputwindow.cpp)
- [renderdoc/driver/gl/gl_overlay.cpp](renderdoc/driver/gl/gl_overlay.cpp)
- [renderdoc/driver/gl/gl_postvs.cpp](renderdoc/driver/gl/gl_postvs.cpp)
- [renderdoc/driver/gl/gl_rendermesh.cpp](renderdoc/driver/gl/gl_rendermesh.cpp)
- [renderdoc/driver/gl/gl_rendertexture.cpp](renderdoc/driver/gl/gl_rendertexture.cpp)
- [renderdoc/driver/ihv/intel/Intel.vcxproj](renderdoc/driver/ihv/intel/Intel.vcxproj)
- [renderdoc/driver/ihv/intel/intel_counters.cpp](renderdoc/driver/ihv/intel/intel_counters.cpp)
- [renderdoc/driver/ihv/intel/intel_counters.h](renderdoc/driver/ihv/intel/intel_counters.h)
- [renderdoc/driver/ihv/intel/official/DriverStorePath.h](renderdoc/driver/ihv/intel/official/DriverStorePath.h)
- [renderdoc/driver/ihv/intel/official/metrics_discovery_api.h](renderdoc/driver/ihv/intel/official/metrics_discovery_api.h)
- [renderdoc/driver/shaders/spirv/spirv_common.cpp](renderdoc/driver/shaders/spirv/spirv_common.cpp)
- [renderdoc/driver/shaders/spirv/spirv_common.h](renderdoc/driver/shaders/spirv/spirv_common.h)
- [renderdoc/driver/shaders/spirv/spirv_compile.cpp](renderdoc/driver/shaders/spirv/spirv_compile.cpp)
- [renderdoc/driver/shaders/spirv/spirv_compile.h](renderdoc/driver/shaders/spirv/spirv_compile.h)
- [renderdoc/driver/shaders/spirv/spirv_disassemble.cpp](renderdoc/driver/shaders/spirv/spirv_disassemble.cpp)
- [renderdoc/driver/shaders/spirv/spirv_editor.cpp](renderdoc/driver/shaders/spirv/spirv_editor.cpp)
- [renderdoc/driver/shaders/spirv/spirv_editor.h](renderdoc/driver/shaders/spirv/spirv_editor.h)
- [renderdoc/driver/shaders/spirv/spirv_processor.cpp](renderdoc/driver/shaders/spirv/spirv_processor.cpp)
- [renderdoc/driver/shaders/spirv/spirv_processor.h](renderdoc/driver/shaders/spirv/spirv_processor.h)
- [renderdoc/driver/shaders/spirv/spirv_reflect.cpp](renderdoc/driver/shaders/spirv/spirv_reflect.cpp)
- [renderdoc/driver/shaders/spirv/spirv_reflect.h](renderdoc/driver/shaders/spirv/spirv_reflect.h)
- [renderdoc/driver/vulkan/vk_counters.cpp](renderdoc/driver/vulkan/vk_counters.cpp)
- [renderdoc/driver/vulkan/vk_debug.h](renderdoc/driver/vulkan/vk_debug.h)
- [renderdoc/driver/vulkan/vk_info.cpp](renderdoc/driver/vulkan/vk_info.cpp)
- [renderdoc/driver/vulkan/vk_info.h](renderdoc/driver/vulkan/vk_info.h)
- [renderdoc/driver/vulkan/vk_memory.cpp](renderdoc/driver/vulkan/vk_memory.cpp)
- [renderdoc/driver/vulkan/vk_outputwindow.cpp](renderdoc/driver/vulkan/vk_outputwindow.cpp)
- [renderdoc/driver/vulkan/vk_overlay.cpp](renderdoc/driver/vulkan/vk_overlay.cpp)
- [renderdoc/driver/vulkan/vk_pixelhistory.cpp](renderdoc/driver/vulkan/vk_pixelhistory.cpp)
- [renderdoc/driver/vulkan/vk_postvs.cpp](renderdoc/driver/vulkan/vk_postvs.cpp)
- [renderdoc/driver/vulkan/vk_rendermesh.cpp](renderdoc/driver/vulkan/vk_rendermesh.cpp)
- [renderdoc/driver/vulkan/vk_rendertext.cpp](renderdoc/driver/vulkan/vk_rendertext.cpp)
- [renderdoc/driver/vulkan/vk_rendertexture.cpp](renderdoc/driver/vulkan/vk_rendertexture.cpp)
- [renderdoc/driver/vulkan/vk_replay.cpp](renderdoc/driver/vulkan/vk_replay.cpp)

</details>



This page documents the Vulkan Replay subsystem in RenderDoc. The Vulkan Replay driver is responsible for reconstructing, replaying, and analyzing captured Vulkan API calls, providing data extraction, visualization, and debugging for Vulkan-based graphics applications. For an overview of the replay system as a whole, see page [4](). For other API-specific drivers, see [2.2]() (D3D12) and [2.3]() (OpenGL).

---

## System Architecture

The Vulkan Replay system is implemented primarily in the `VulkanReplay` class, which conforms to the `IReplayDriver` interface. It acts as a bridge between RenderDoc's core replay logic and Vulkan-specific resource/state management, providing a uniform API for the UI and analysis tools.

### Diagram: High-Level System and Code Entities

```mermaid
flowchart TD
    "IReplayDriver"["IReplayDriver (interface)"]
    "VulkanReplay"["VulkanReplay (class)"]
    "WrappedVulkan"["WrappedVulkan (class)"]
    "VulkanResourceManager"["VulkanResourceManager (class)"]
    "VulkanDebugManager"["VulkanDebugManager (class)"]
    "VulkanShaderCache"["VulkanShaderCache (class)"]
    "VulkanStateTracker"["VulkanStateTracker (class)"]

    "IReplayDriver" <|-- "VulkanReplay"
    "VulkanReplay" -- "owns" --> "WrappedVulkan"
    "VulkanReplay" -- "uses" --> "VulkanResourceManager"
    "VulkanReplay" -- "uses" --> "VulkanDebugManager"
    "VulkanReplay" -- "uses" --> "VulkanShaderCache"
    "VulkanReplay" -- "uses" --> "VulkanStateTracker"
    "WrappedVulkan" -- "manages" --> "VulkanResourceManager"
    "WrappedVulkan" -- "tracks" --> "VulkanStateTracker"
```
Sources: [renderdoc/driver/vulkan/vk_replay.cpp:53-69](), [renderdoc/driver/vulkan/vk_replay.h:312-355](), [renderdoc/driver/vulkan/vk_debug.h:58-90]()

---

## Main Components

### `VulkanReplay`

`VulkanReplay` is the core Vulkan replay driver implementing the `IReplayDriver` interface, mediating between RenderDoc's replay framework and Vulkan API state. It manages resource reconstruction, pipeline states, command replay, and analysis features.

#### Responsibilities:

- Replaying Vulkan API calls via `ReplayLog`.
- Providing resources and resource descriptions (buffers, textures, pipelines).
- Shader reflection, disassembly, and shader entry point enumeration.
- Managing output windows for rendering replay results.
- Integration with debugging/manipulation utilities through `VulkanDebugManager`.
- Supporting advanced features like pixel history and performance counters.

#### Key Data Members and Methods:

| Member                 | Purpose                                                         |
|------------------------|-----------------------------------------------------------------|
| `WrappedVulkan *m_pDriver` | Underlying Vulkan driver instance responsible for replay      |
| `VulkanResourceManager *GetResourceManager()` | Exposes resource manager interface                    |
| `VulkanDebugManager *GetDebugManager()`       | Provides debugging and analysis utilities           |
| `void ReplayLog(uint32_t endEventID, ReplayLogType replayType)` | Replays the Vulkan command stream up to event       |
| Resource access methods (e.g. `GetBufferData`, `GetTexture`) | Extract raw and described GPU resource data        |
| Shader analysis methods (`GetShaderEntryPoints`, `DisassembleShader`) | Provide reflection and disassembly                   |
| Overlay and output window management (`CreateOutputWindow`, `BindOutputWindow`, etc.) | Support visualization of replay results             |

Sources: [renderdoc/driver/vulkan/vk_replay.cpp:53-69, 204-213, 288-429, 431-741](), [renderdoc/driver/vulkan/vk_replay.h:312-355]()

---

### `VulkanDebugManager`

Handles low-level debugging facilities including:

- GPU buffer readbacks and manipulation.
- Creation and management of specialized pipelines and shaders for debugging overlays.
- Support for capturing shader outputs and auxiliary data used by tools like pixel history.
- Assists in shader recompilation and pipeline state manipulation during replay.

It is tightly integrated with `VulkanReplay` and the underlying Vulkan device context (`WrappedVulkan`).

Sources: [renderdoc/driver/vulkan/vk_debug.h:58-90](), [renderdoc/driver/vulkan/vk_debug.cpp:425-550]()

---

### `VulkanResourceManager`

The resource manager reconstructs and tracks Vulkan resources throughout capture and replay. Key functions include:

- Mapping captured resource IDs to live Vulkan handles.
- Tracking resource state transitions and memory usage.
- Managing descriptor sets and layouts.
- Supporting resource lifetime and aliasing.

`VulkanReplay` accesses this manager to provide resource information to the UI and replay logic.

Sources: [renderdoc/driver/vulkan/vk_info.h:37-143](), [renderdoc/driver/vulkan/vk_replay.cpp:276-283]()

---

### Diagram: Core Code Entity Relationships

```mermaid
classDiagram
    class IReplayDriver {
        <<interface>>
        +ReplayLog()
        +GetBufferData()
        +GetTexture()
        +GetShaderEntryPoints()
        +DisassembleShader()
    }
    class VulkanReplay {
        -WrappedVulkan* m_pDriver
        -VulkanResourceManager* m_ResourceManager
        -VulkanDebugManager* m_DebugManager
        +ReplayLog()
        +GetBufferData()
        +GetTexture()
        +GetShaderEntryPoints()
        +DisassembleShader()
    }
    class VulkanResourceManager
    class VulkanDebugManager

    IReplayDriver <|-- VulkanReplay
    VulkanReplay --> VulkanResourceManager
    VulkanReplay --> VulkanDebugManager
```
Sources: [renderdoc/driver/vulkan/vk_replay.cpp:53-69](), [renderdoc/driver/vulkan/vk_replay.h:312-355]()

---

## Core Features

### Replay Execution

`VulkanReplay::ReplayLog` drives the replay of Vulkan commands. It supports multiple replay types including full replay, draw-only replay, and shader feedback extraction.

- On `eReplay_OnlyDraw`, it attempts to fetch shader feedback data before full replay.
- Calls `WrappedVulkan::ReplayLog` to execute commands up to the specified event.

#### Sequence Diagram: ReplayLog Call Flow

```mermaid
sequenceDiagram
    participant UI
    participant ReplayController
    participant VulkanReplay
    participant WrappedVulkan

    UI->>ReplayController: Request replay up to event ID
    ReplayController->>VulkanReplay: ReplayLog(endEventID, replayType)
    alt replayType == eReplay_OnlyDraw
        VulkanReplay->>VulkanReplay: FetchShaderFeedback(endEventID)
        alt Feedback available
            VulkanReplay-->>ReplayController: Return feedback
        else No feedback
            VulkanReplay->>WrappedVulkan: ReplayLog(0, endEventID, replayType)
        end
    else Other replay types
        VulkanReplay->>WrappedVulkan: ReplayLog(0, endEventID, replayType)
    end
    WrappedVulkan-->>VulkanReplay: Replay complete
    VulkanReplay-->>ReplayController: Replay results
    ReplayController-->>UI: Update UI display
```
Sources: [renderdoc/driver/vulkan/vk_replay.cpp:204-213]()

---

### Resource Data Extraction

`VulkanReplay` provides APIs for buffer and texture data retrieval:

- `GetBufferData(ResourceId buff, uint64_t offset, uint64_t len, bytebuf &ret)` extracts the raw bytes from a buffer, handling various VkBuffer types, including special handling for push constants and descriptors.
- `GetTexture(ResourceId id)` returns a detailed `TextureDescription` for the resource, including format, dimensions, mip levels, and sample count.

These are used by UI panels to provide detailed inspection of GPU memories.

Sources: [renderdoc/driver/vulkan/vk_replay.cpp:977-1113](), [renderdoc/driver/vulkan/vk_replay.cpp:355-407]()

---

### Overlay and Visualization Rendering

RenderDoc overlays for Vulkan replay combine several components:

- `RenderOverlay()` facilitates rendering of overlays such as checkerboard patterns, highlight boxes, and debug visualizations.
- Output window management is handled via `CreateOutputWindow`, `BindOutputWindow`, and `DestroyOutputWindow`.
- Overlays can be layered on top of replayed frames for enhanced visibility of selected resources or events.

#### Diagram: Overlay Rendering and Output Window Management

```mermaid
flowchart TD
    VulkanReplay_RenderOverlay["VulkanReplay::RenderOverlay()"]
    VulkanReplay_RenderCheckerboard["VulkanReplay::RenderCheckerboard()"]
    VulkanReplay_RenderHighlightBox["VulkanReplay::RenderHighlightBox()"]
    VulkanReplay_BindOutputWindow["VulkanReplay::BindOutputWindow()"]
    VulkanReplay_CreateOutputWindow["VulkanReplay::CreateOutputWindow()"]
    VulkanReplay_DestroyOutputWindow["VulkanReplay::DestroyOutputWindow()"]

    VulkanReplay_RenderOverlay --> VulkanReplay_RenderCheckerboard
    VulkanReplay_RenderOverlay --> VulkanReplay_RenderHighlightBox
    VulkanReplay_RenderOverlay --> VulkanReplay_BindOutputWindow
    VulkanReplay_BindOutputWindow --> VulkanReplay_CreateOutputWindow
    VulkanReplay_BindOutputWindow --> VulkanReplay_DestroyOutputWindow
```
Sources: [renderdoc/driver/vulkan/vk_replay.cpp:741-977]()

---

### Post-Vertex Shader (Post-VS) Data Extraction

RenderDoc can capture and analyze post-vertex shader data including outputs from vertex, geometry, mesh, and task shaders by:

- Patching SPIR-V of shaders to export required data.
- Running special compute or graphics pipelines to gather output.
- Providing this data to the mesh viewer for detailed inspection.

This feature is important for viewing transformed vertex data after programmable pipeline stages.

#### Diagram: Post-VS Data Extraction Flow

```mermaid
flowchart TD
    InitPostVSBuffers["VulkanReplay::InitPostVSBuffers()"]
    FetchVSOutputs["VulkanReplay::FetchVSOutputs()"]
    FetchGSOutputs["VulkanReplay::FetchGSOutputs()"]
    FetchMeshOutputs["VulkanReplay::FetchMeshOutputs()"]
    PatchShader["SPIRVEditor::PatchShader()"]

    InitPostVSBuffers --> FetchVSOutputs
    InitPostVSBuffers --> FetchGSOutputs
    InitPostVSBuffers --> FetchMeshOutputs
    FetchVSOutputs --> PatchShader
    FetchGSOutputs --> PatchShader
    FetchMeshOutputs --> PatchShader
```
Sources: [renderdoc/driver/vulkan/vk_postvs.cpp:72-285](), [renderdoc/driver/vulkan/vk_replay.cpp:355-407]()

---

## Implementation Details

### Initialization and Hardware Support

During initialization:

- `VulkanReplay` collects Vulkan driver and device information.
- It initializes vendor-specific performance counter interfaces (e.g., AMD's RGP).
- Sets up internal data structures and output window resources.

This initialization enables hardware-specific features and ensures the replay driver accurately reflects the captured device environment.

Sources: [renderdoc/driver/vulkan/vk_replay.cpp:1119-1158]()

---

### Resource Description and Management

`VulkanReplay` provides detailed resource descriptions by querying the resource manager and Vulkan metadata:

- `GetResources()` enumerates all resources for the capture.
- `GetTextures()` and `GetBuffers()` produce detailed listings of textures and buffers, respectively.
- `GetTexture()` and `GetBuffer()` extract individual resource descriptions containing dimension, format, layout, and usage data.

These descriptions feed into UI viewers and analysis tools.

#### Diagram: Resource Description Methods

```mermaid
flowchart TD
    GetResources["VulkanReplay::GetResources()"]
    GetTextures["VulkanReplay::GetTextures()"]
    GetBuffers["VulkanReplay::GetBuffers()"]
    GetTexture["VulkanReplay::GetTexture()"]
    GetBuffer["VulkanReplay::GetBuffer()"]

    GetResources --> GetTextures
    GetResources --> GetBuffers
    GetTextures --> GetTexture
    GetBuffers --> GetBuffer
```
Sources: [renderdoc/driver/vulkan/vk_replay.cpp:288-429]()

---

### Shader Reflection and Disassembly

The driver supports shader introspection and disassembly:

- `GetShaderEntryPoints()` lists all entry points in a shader module.
- `GetShader()` retrieves shader reflection data.
- `GetDisassemblyTargets()` enumerates supported disassembly formats (SPIR-V, AMD_shader_info, KHR_pipeline_executable_properties).
- `DisassembleShader()` disassembles shaders for the supported targets, integrating with SPIR-V tools and vendor-specific extensions.

This enriches the debugging experience with human-readable shader code and metadata.

#### Diagram: Shader Analysis Methods

```mermaid
flowchart TD
    ShaderEntryPoints["VulkanReplay::GetShaderEntryPoints()"]
    GetShader["VulkanReplay::GetShader()"]
    GetDisassemblyTargets["VulkanReplay::GetDisassemblyTargets()"]
    DisassembleShader["VulkanReplay::DisassembleShader()"]
    SPIRVDisassembly["SPIR-V Disassembly"]
    AMDShaderInfo["AMD Shader Info"]
    KHRPipelineExecutable["KHR Pipeline Executable Properties"]

    ShaderEntryPoints --> GetShader
    GetDisassemblyTargets --> DisassembleShader
    DisassembleShader --> SPIRVDisassembly
    DisassembleShader --> AMDShaderInfo
    DisassembleShader --> KHRPipelineExecutable
```
Sources: [renderdoc/driver/vulkan/vk_replay.cpp:431-741]()

---

### Specialized Debugging Tools

Additional facilities provided by the Vulkan replay driver include:

- **Pixel History**: Replays and analyzes rendering events affecting a particular pixel, exposing occlusion results, fragment usage, and shader discard.
- **Shader Debugging**: Integration for interactive stepping through shader instruction execution.
- **Mesh Viewing**: Offers extraction and visualization of mesh data post-shader stages.
- **Custom Shader Rendering**: Allows visualization overlays using custom shaders for diagnostic purposes.

These subsystems depend on the VulkanReplay’s detailed resource and pipeline state information, plus specialized VulkanDebugManager support.

Sources: [renderdoc/driver/vulkan/vk_debug.cpp:425-550]()

---

## Integration with RenderDoc Core

The Vulkan Replay driver interfaces with core RenderDoc systems through the `IReplayDriver` interface, ensuring consistent support across all graphics APIs.

### Key Integration Points

- `GetAPIProperties()` exposes hardware and API capabilities.
- `GetResources()`, `GetTexture()`, and `GetBuffer()` provide access to capture resource lists and details.
- `ReplayLog()` allows controlled replay of Vulkan commands synchronized with UI and analysis.
- Supports remote replay architecture using proxy objects leveraging this interface.

#### Diagram: Integration Points

```mermaid
flowchart TD
    UI["User Interface"]
    ReplayController["ReplayController"]
    VulkanReplay["VulkanReplay"]
    GetAPIProperties["GetAPIProperties()"]
    GetResources["GetResources()"]
    GetTextureData["GetTextureData()"]
    GetBufferData["GetBufferData()"]
    ReplayLog["ReplayLog()"]

    UI --> ReplayController
    ReplayController --> VulkanReplay
    VulkanReplay --> GetAPIProperties
    VulkanReplay --> GetResources
    VulkanReplay --> GetTextureData
    VulkanReplay --> GetBufferData
    VulkanReplay --> ReplayLog
```
Sources: [renderdoc/driver/vulkan/vk_replay.cpp:183-202](), [renderdoc/core/replay_proxy.cpp:36-58]()

---

## Summary

The Vulkan Replay system in RenderDoc enables comprehensive analysis, debugging, and visualization of Vulkan captures. It replays API calls faithfully, reconstructs GPU state, extracts detailed resource data, and integrates closely with powerful debugging and visualization facilities. Through the `VulkanReplay` driver and its associated managers, RenderDoc provides a complete infrastructure for understanding and inspecting Vulkan graphics applications.

Sources: [renderdoc/driver/vulkan/vk_replay.cpp:24-69](), [renderdoc/driver/vulkan/vk_replay.cpp:204-741](), [renderdoc/driver/vulkan/vk_debug.cpp:425-550]()

---

# Page: Remote Replay

# Remote Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qrenderdoc/Code/Interface/RemoteHost.cpp](qrenderdoc/Code/Interface/RemoteHost.cpp)
- [qrenderdoc/Code/Interface/RemoteHost.h](qrenderdoc/Code/Interface/RemoteHost.h)
- [qrenderdoc/Code/ReplayManager.cpp](qrenderdoc/Code/ReplayManager.cpp)
- [qrenderdoc/Code/ReplayManager.h](qrenderdoc/Code/ReplayManager.h)
- [qrenderdoc/Code/pyrenderdoc/qrenderdoc_stub.cpp](qrenderdoc/Code/pyrenderdoc/qrenderdoc_stub.cpp)
- [qrenderdoc/Windows/Dialogs/RemoteManager.cpp](qrenderdoc/Windows/Dialogs/RemoteManager.cpp)
- [renderdoc/android/android.cpp](renderdoc/android/android.cpp)
- [renderdoc/android/android.h](renderdoc/android/android.h)
- [renderdoc/android/android_tools.cpp](renderdoc/android/android_tools.cpp)
- [renderdoc/android/android_utils.cpp](renderdoc/android/android_utils.cpp)
- [renderdoc/android/android_utils.h](renderdoc/android/android_utils.h)
- [renderdoc/android/jdwp.cpp](renderdoc/android/jdwp.cpp)
- [renderdoc/android/jdwp.h](renderdoc/android/jdwp.h)
- [renderdoc/android/jdwp_connection.cpp](renderdoc/android/jdwp_connection.cpp)
- [renderdoc/android/jdwp_util.cpp](renderdoc/android/jdwp_util.cpp)
- [renderdoc/core/image_viewer.cpp](renderdoc/core/image_viewer.cpp)
- [renderdoc/core/remote_server.cpp](renderdoc/core/remote_server.cpp)
- [renderdoc/core/remote_server.h](renderdoc/core/remote_server.h)
- [renderdoc/core/replay_proxy.cpp](renderdoc/core/replay_proxy.cpp)
- [renderdoc/core/replay_proxy.h](renderdoc/core/replay_proxy.h)
- [renderdoc/driver/d3d11/d3d11_replay.cpp](renderdoc/driver/d3d11/d3d11_replay.cpp)
- [renderdoc/driver/d3d11/d3d11_replay.h](renderdoc/driver/d3d11/d3d11_replay.h)
- [renderdoc/driver/d3d12/d3d12_replay.cpp](renderdoc/driver/d3d12/d3d12_replay.cpp)
- [renderdoc/driver/d3d12/d3d12_replay.h](renderdoc/driver/d3d12/d3d12_replay.h)
- [renderdoc/driver/gl/gl_replay.cpp](renderdoc/driver/gl/gl_replay.cpp)
- [renderdoc/driver/gl/gl_replay.h](renderdoc/driver/gl/gl_replay.h)
- [renderdoc/driver/metal/metal_common.cpp](renderdoc/driver/metal/metal_common.cpp)
- [renderdoc/driver/vulkan/vk_debug.cpp](renderdoc/driver/vulkan/vk_debug.cpp)
- [renderdoc/driver/vulkan/vk_replay.h](renderdoc/driver/vulkan/vk_replay.h)
- [renderdoc/os/posix/android/android_callstack.cpp](renderdoc/os/posix/android/android_callstack.cpp)
- [renderdoc/os/posix/apple/apple_callstack.cpp](renderdoc/os/posix/apple/apple_callstack.cpp)
- [renderdoc/replay/capture_file.cpp](renderdoc/replay/capture_file.cpp)
- [renderdoc/replay/replay_driver.h](renderdoc/replay/replay_driver.h)
- [renderdoccmd/android/AndroidManifest.xml](renderdoccmd/android/AndroidManifest.xml)
- [renderdoccmd/android/Loader.java](renderdoccmd/android/Loader.java)

</details>



Remote Replay in RenderDoc provides a robust client-server architecture that separates graphics API capture and analysis across different machines. This capability is vital for scenarios such as debugging resource-constrained devices (e.g., mobile phones) or analyzing captures on hardware/OS combinations that differ from the capture environment.

It includes support for replaying on remote Android devices and integrates tightly with RenderDoc's proxy serialization system to forward replay commands efficiently and transparently.

---

## System Overview

The Remote Replay architecture is primarily composed of:

- A **Remote Server** running on the target machine (device under test), managing replay and capture operations.
- A **ReplayProxy** instance on the host machine that implements `IReplayDriver` and forwards replay API calls over the network.
- Actual local replay drivers on the remote server such as `VulkanReplay`, `D3D12Replay`, or `GLReplay` that perform the heavy lifting.

This design enables the RenderDoc UI to interact with a `ReplayProxy` as if it were working locally, while all execution is performed remotely.

### High-Level Data Flow

```mermaid
flowchart TD
    subgraph TargetMachine[Target Machine]
        App["Application"]
        RenderDocLayer["RenderDoc Capture Layer"]
        CaptureFiles[".rdc Capture Files"]
        RemoteServer["Remote Server"]
        ReplayDriver["IReplayDriver (VulkanReplay, D3D12Replay, etc)"]
        App --> RenderDocLayer
        RenderDocLayer --> CaptureFiles
        RemoteServer --> ReplayDriver
    end

    subgraph HostMachine[Host Machine]
        UI["RenderDoc UI"]
        ReplayProxy["ReplayProxy (implements IReplayDriver)"]
        UI --> ReplayProxy
    end

    ReplayProxy <-->|"Network Protocol"| RemoteServer
    ReplayProxy -->|Results| UI
```

---

## Core Architecture and Code Entities

The remote replay system revolves around `IReplayDriver` implementations on both ends:

- **Local replay drivers** (`VulkanReplay`, `D3D12Replay`, `GLReplay`) perform replay operations.
- The **ReplayProxy** acts as a network bridge, forwarding API calls from the host to the remote server.

Each replay driver internally maintains a `m_Proxy` boolean flag to indicate proxy mode. When `m_Proxy` is true, certain behaviors (like resource creation or output window management) differ to optimize remote forwarding.

### Class Relationship Diagram: Remote Replay Drivers and Proxy

```mermaid
classDiagram
    class IReplayDriver {
        <<interface>>
        +ReplayLog()
        +GetTexture()
        +GetBuffer()
        +RenderOverlay()
        +BuildTargetShader()
        +IsRemoteProxy()
    }

    class ReplayProxy {
        -SocketConnection m_Socket
        -WriteSerialiser m_Writer
        -ReadSerialiser m_Reader
        +ReplayLog()
        +GetTexture()
        +GetBuffer()
        +RenderOverlay()
        +IsRemoteProxy()
    }

    class VulkanReplay {
        -bool m_Proxy
        +SetProxy(bool)
        +IsRemoteProxy()
        +ReplayLog()
        +GetTexture()
        +GetBuffer()
    }

    class D3D12Replay {
        -bool m_Proxy
        +SetProxy(bool)
        +IsRemoteProxy()
        +ReplayLog()
        +GetTexture()
        +GetBuffer()
    }

    class GLReplay {
        -bool m_Proxy
        +SetProxy(bool)
        +IsRemoteProxy()
        +ReplayLog()
        +GetTexture()
        +GetBuffer()
    }

    IReplayDriver <|.. ReplayProxy
    IReplayDriver <|.. VulkanReplay
    IReplayDriver <|.. D3D12Replay
    IReplayDriver <|.. GLReplay
```

This diagram shows the polymorphic relationship with `IReplayDriver` being implemented by both local replay drivers and `ReplayProxy` on the host.

Sources:  
- [renderdoc/core/replay_proxy.cpp:1-108]()  
- [renderdoc/core/replay_proxy.h:1-19]()  
- [renderdoc/driver/vulkan/vk_replay.h:312-320]()  
- [renderdoc/driver/d3d12/d3d12_replay.h:101-114]()  
- [renderdoc/driver/gl/gl_replay.h:121-126]()

---

## ReplayProxy Serialization Bridge

`ReplayProxy` is central to remote replay, acting as a serialization bridge to marshal calls across the network link.

Key characteristics:

- Implements all methods from `IReplayDriver`.
- For each method invoked by the RenderDoc UI, `ReplayProxy` serializes parameters using a `WriteSerialiser`.
- Sends the serialized data as a packet to the remote server.
- Waits for the remote response packet and deserializes it using a `ReadSerialiser`.
- Returns the deserialized result back to the caller.
- Maintains internal caching to avoid redundant data transfers of large resources (textures, buffers).

### Packet Enumeration and Dispatch

Communication uses the `ReplayProxyPacket` enum, defining discrete packet types for replay commands, resource queries, and debugging operations.

Example packets include:

- `eReplayProxy_ReplayLog`: Execute the replay log until a given event.
- `eReplayProxy_GetResources`, `eReplayProxy_GetTextures`, `eReplayProxy_GetBuffers`: Retrieve resource metadata lists.
- `eReplayProxy_GetTextureData`, `eReplayProxy_GetBufferData`: Retrieve resource contents.
- `eReplayProxy_DebugVertex`, `eReplayProxy_DebugPixel`: Debugging commands.

These packets are serialized and dispatched transparently by the proxy layer.

### Call Forwarding Sequence Diagram

```mermaid
sequenceDiagram
    participant UI as "RenderDoc UI"
    participant Proxy as "ReplayProxy (IReplayDriver)"
    participant Network as "Network Layer"
    participant Server as "Remote Server"
    participant RemoteDriver as "ReplayDriver (Vulkan, D3D12, etc)"

    UI->>Proxy: ReplayLog(eventId)
    Proxy->>Network: Serialize ReplayLog Request
    Network->>Server: Send Request
    Server->>RemoteDriver: ReplayLog(eventId)
    RemoteDriver->>Server: Return Results
    Server->>Network: Serialize Results
    Network->>Proxy: Receive Response
    Proxy->>UI: Return Results
```

This illustrates how replay commands issued by the UI get executed remotely with proper serialization.

Sources:  
- [renderdoc/core/replay_proxy.cpp:110-200]()  
- [renderdoc/core/replay_proxy.cpp:320-400]()  
- [renderdoc/core/replay_proxy.h:121-126]()

---

## Android Capture Support

Remote Replay includes specialized support for replaying captures from Android devices.

### Android Utilities and Connection

The `Android` namespace manages:

- Forwarding TCP ports for communication over ADB.
- Resolving package default activities for targeted injection and replay.
- Resolving process IDs of running Android apps.
- Managing JDWP (Java Debug Wire Protocol) allocations and forwarding.

This enables RenderDoc on the host to connect to the Android device’s RenderDoc server via forwarded ports.

### Android Replay Integration

The replay drivers (e.g., `VulkanReplay`) have provisions for submitting replay commands to remote Android devices via the server and proxy framework.

The layered design ensures that Android device captures can be replayed with the same API calls routed over the network, abstracting platform differences.

Sources:  
- [renderdoc/android/android.cpp:20-200]()  
- [renderdoc/android/android.h:20-150]()  
- [renderdoc/core/remote_server.cpp:25-500]()

---

## Remote Server

The **Remote Server** runs on the target machine and manages incoming connections from `ReplayProxy` instances.

It performs:

- Handshake and version negotiation with the client.
- Receiving replay commands, deserializing requests.
- Dispatching requests to the appropriate local `IReplayDriver` instance.
- Returning serialized results back to the client.
- Managing GPU enumeration and querying for replay environment info.
- Execution control (e.g., ping, shutdown, busy status).

### Remote Server Packet Types

RemoteServerPacket defines the base server communication protocol with fixed and variable packet types such as:

- `Handshake`, `VersionMismatch`, `Busy` for connection setup.
- `Ping` for liveness tests.
- `OpenLog` to open a capture file.
- `GetDriverName`, `GetAvailableGPUs` for querying remote environment.
- `ShutdownServer` to terminate.

The server also supports file operations and dependency embedding/removal for captures.

### Client-Server Interaction Diagram

```mermaid
flowchart TD
    Host["Host Machine (ReplayProxy)"]
    Net["Network Layer"]
    Target["Target Machine (Remote Server)"]
    Driver["Local ReplayDriver"]

    Host --> Net --> Target
    Target --> Driver
    Driver --> Target --> Net --> Host
```

Sources:  
- [renderdoc/core/remote_server.cpp:10-500]()  
- [renderdoc/core/replay_proxy.cpp:1-200]()

---

## GPU Enumeration and Selection

The remote replay system allows the user to query remote available GPUs and select which GPU to use for replay. This is useful when the remote machine has multiple GPUs or the replay environment differs from capture.

### GPU Enumeration Flow

```mermaid
flowchart TD
    Start[User connects to remote host]
    QueryGPU["Call IReplayDriver::GetAvailableGPUs()"]
    UserChoice["User selects desired GPU"]
    CreateReplay["Replay context created on selected GPU"]
    PerformReplay["Replay capture & analysis"]

    Start --> QueryGPU --> UserChoice --> CreateReplay --> PerformReplay
```

Each replay driver implements `GetAvailableGPUs()` returning `rdcarray<GPUDevice>`:

- `VulkanReplay` queries Vulkan physical devices.
- `D3D12Replay` enumerates DXGI adapters.
- `GLReplay` returns an empty list as multi-GPU is unsupported.

Sources:  
- [renderdoc/driver/vulkan/vk_replay.cpp:114-181]()  
- [renderdoc/driver/d3d12/d3d12_replay.cpp:277-321]()  
- [renderdoc/driver/d3d11/d3d11_replay.cpp:390-432]()  
- [renderdoc/driver/gl/gl_replay.cpp:211-215]()

---

## User Interface Integration

The RenderDoc UI integrates Remote Replay transparently through:

- Connecting to a remote host and enumerating captures and applications.
- Displaying remote GPU information for selection.
- Creating an `IReplayDriver` proxy via `ReplayProxy` to forward replay commands.
- Displaying replay results as if running locally.

The **Live Capture** dialog allows:

- Connecting to remote hosts.
- Browsing running applications.
- Triggering captures.
- Opening and analyzing remote captures.

This enables seamless cross-machine debugging workflows.

Sources:  
- [qrenderdoc/Windows/Dialogs/LiveCapture.cpp:1-150]()  
- [qrenderdoc/Windows/Dialogs/LiveCapture.ui:1-20]()

---

## Implementation Details

### Proxy Driver Instantiation and Initialization

When a remote connection establishes:

- The host creates a `ReplayProxy` instance, initializing network communication.
- The proxy performs version handshake with the remote server.
- Retrieves driver information and available GPUs.
- Calls `SetProxy(true)` on the underlying replay driver instances to switch to proxy mode.
- Becomes ready to forward replay method calls.

```mermaid
flowchart TD
    Connect[Client connects to remote host]
    CreateProxy[Create ReplayProxy instance]
    Handshake[Perform handshake & version check]
    InitProxy[Initialize proxy (GetDriverInfo, Enumerate GPUs)]
    Ready[Ready for Remote Replay]

    Connect --> CreateProxy --> Handshake --> InitProxy --> Ready
```

Sources:  
- [renderdoc/core/replay_proxy.cpp:200-300]()  
- [renderdoc/core/replay_proxy.h:100-200]()

### Performance Optimizations

To optimize remote replay performance:

- Resource data (textures, buffers) are cached in the proxy to avoid repeated transfers.
- Large data blocks are compressed using LZ4 during network transmission.
- Only required parts of resources (subresources, mips, slices) are fetched.
- Operations that don't need resource contents avoid fetching them.
- Multiple responses may be batched into single network packets.

This minimizes network bandwidth and reduces latency in interactive replay.

Sources:  
- [renderdoc/core/replay_proxy.cpp:400-500]()  
- [renderdoc/core/replay_proxy.cpp:700-800]()

---

## Summary

Remote Replay in RenderDoc is a comprehensive system enabling cross-machine graphics debugging:

- **Architecture:** Client-server with `ReplayProxy` forwarding commands to remote `IReplayDriver` instances.
- **Platform support:** Includes Android device integration and supports multiple graphics APIs.
- **Serialization:** Packet-based serialization pipeline abstracts network communication.
- **GPU selection:** Remote enumeration and selection of GPUs for replay.
- **UI integration:** Seamless UI experience managing remote hosts and captures.
- **Optimization:** Resource caching and compression optimize network replay performance.

Together, these features extend RenderDoc’s debugging capabilities into flexible and complex real-world workflows involving diverse hardware and software environments.

---

# Appendix: Key Classes and Files

| Component             | Key Classes / Files                               | Description                               |
|-----------------------|--------------------------------------------------|-------------------------------------------|
| Proxy Serialization   | `ReplayProxy` ([core/replay_proxy.cpp/h])         | Implements IReplayDriver, handles serialization over network |
| Remote Server         | Remote server ([core/remote_server.cpp/h])         | Listens and processes replay commands from clients |
| Local Replay Drivers  | `VulkanReplay`, `D3D12Replay`, `GLReplay` ([driver/*/ *.cpp/h]) | Perform actual replay operations for each API |
| Android Support       | ([android/android.cpp/h])                          | Android device integration for remote captures |
| UI Dialogs            | [qrenderdoc/Windows/Dialogs/LiveCapture.cpp]      | UI support for remote host connection and management |

Sources: All referenced above

---

# References

- `renderdoc/core/replay_proxy.cpp`  
- `renderdoc/core/replay_proxy.h`  
- `renderdoc/core/remote_server.cpp`  
- `renderdoc/driver/vulkan/vk_replay.h`  
- `renderdoc/driver/d3d12/d3d12_replay.h`  
- `renderdoc/driver/gl/gl_replay.h`  
- `renderdoc/android/android.cpp`  
- `qrenderdoc/Windows/Dialogs/LiveCapture.cpp`

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.cpp](qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.cpp)
- [qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.h](qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.h)
- [qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManagerArea.cpp](qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManagerArea.cpp)
- [qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManagerArea.h](qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManagerArea.h)
- [qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManagerWrapper.cpp](qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManagerWrapper.cpp)
- [qrenderdoc/Code/CaptureContext.cpp](qrenderdoc/Code/CaptureContext.cpp)
- [qrenderdoc/Code/CaptureContext.h](qrenderdoc/Code/CaptureContext.h)
- [qrenderdoc/Code/Interface/Extensions.h](qrenderdoc/Code/Interface/Extensions.h)
- [qrenderdoc/Code/Interface/PersistantConfig.cpp](qrenderdoc/Code/Interface/PersistantConfig.cpp)
- [qrenderdoc/Code/Interface/PersistantConfig.h](qrenderdoc/Code/Interface/PersistantConfig.h)
- [qrenderdoc/Code/Interface/QRDInterface.h](qrenderdoc/Code/Interface/QRDInterface.h)
- [qrenderdoc/Code/Interface/ShaderProcessingTool.cpp](qrenderdoc/Code/Interface/ShaderProcessingTool.cpp)
- [qrenderdoc/Code/MiniQtHelper.cpp](qrenderdoc/Code/MiniQtHelper.cpp)
- [qrenderdoc/Code/MiniQtHelper.h](qrenderdoc/Code/MiniQtHelper.h)
- [qrenderdoc/Code/pyrenderdoc/interface_check.h](qrenderdoc/Code/pyrenderdoc/interface_check.h)
- [qrenderdoc/Styles/RDStyle/RDStyle.cpp](qrenderdoc/Styles/RDStyle/RDStyle.cpp)
- [qrenderdoc/Styles/RDStyle/RDStyle.h](qrenderdoc/Styles/RDStyle/RDStyle.h)
- [qrenderdoc/Styles/RDTweakedNativeStyle/RDTweakedNativeStyle.cpp](qrenderdoc/Styles/RDTweakedNativeStyle/RDTweakedNativeStyle.cpp)
- [qrenderdoc/Styles/RDTweakedNativeStyle/RDTweakedNativeStyle.h](qrenderdoc/Styles/RDTweakedNativeStyle/RDTweakedNativeStyle.h)
- [qrenderdoc/Widgets/CustomPaintWidget.cpp](qrenderdoc/Widgets/CustomPaintWidget.cpp)
- [qrenderdoc/Widgets/CustomPaintWidget.h](qrenderdoc/Widgets/CustomPaintWidget.h)
- [qrenderdoc/Widgets/Extended/RDLabel.cpp](qrenderdoc/Widgets/Extended/RDLabel.cpp)
- [qrenderdoc/Widgets/Extended/RDLabel.h](qrenderdoc/Widgets/Extended/RDLabel.h)
- [qrenderdoc/Widgets/RangeHistogram.cpp](qrenderdoc/Widgets/RangeHistogram.cpp)
- [qrenderdoc/Widgets/ResourcePreview.cpp](qrenderdoc/Widgets/ResourcePreview.cpp)
- [qrenderdoc/Widgets/ResourcePreview.h](qrenderdoc/Widgets/ResourcePreview.h)
- [qrenderdoc/Widgets/ThumbnailStrip.cpp](qrenderdoc/Widgets/ThumbnailStrip.cpp)
- [qrenderdoc/Windows/Dialogs/SettingsDialog.cpp](qrenderdoc/Windows/Dialogs/SettingsDialog.cpp)
- [qrenderdoc/Windows/Dialogs/SettingsDialog.h](qrenderdoc/Windows/Dialogs/SettingsDialog.h)
- [qrenderdoc/Windows/Dialogs/SettingsDialog.ui](qrenderdoc/Windows/Dialogs/SettingsDialog.ui)
- [qrenderdoc/Windows/MainWindow.cpp](qrenderdoc/Windows/MainWindow.cpp)
- [qrenderdoc/Windows/MainWindow.h](qrenderdoc/Windows/MainWindow.h)
- [qrenderdoc/Windows/MainWindow.ui](qrenderdoc/Windows/MainWindow.ui)
- [qrenderdoc/Windows/PythonShell.cpp](qrenderdoc/Windows/PythonShell.cpp)

</details>



The RenderDoc User Interface (UI) is a Qt-based system that provides tools for visualizing, analyzing, and debugging graphics captures. The UI is organized around a modular, dockable window system, with each tool window specialized for a particular aspect of graphics inspection.

For details on the remote replay system, see page [4.2]. For the overall architecture, see [1.1].

## UI System Architecture

The UI is implemented in C++ using Qt, with the `CaptureContext` class acting as the central coordinator between UI components and the core replay system. The main window (`MainWindow`) manages the application lifecycle, global actions, and the docking system for tool windows via the `ToolWindowManager`.

### UI System and Code Entity Mapping

**Diagram: High-Level UI System and Code Entities**

```mermaid
graph TD
    "User" --> "MainWindow[qrenderdoc/Windows/MainWindow.cpp]"
    "MainWindow[qrenderdoc/Windows/MainWindow.cpp]" --> "CaptureContext[qrenderdoc/Code/CaptureContext.cpp]"
    "CaptureContext[qrenderdoc/Code/CaptureContext.cpp]" --> "ReplayManager[qrenderdoc/Code/ReplayManager.h]"
    "ReplayManager[qrenderdoc/Code/ReplayManager.h]" --> "IReplayController"
    "MainWindow[qrenderdoc/Windows/MainWindow.cpp]" --> "TextureViewer[qrenderdoc/Windows/TextureViewer.cpp]"
    "MainWindow[qrenderdoc/Windows/MainWindow.cpp]" --> "BufferViewer[qrenderdoc/Windows/BufferViewer.cpp]"
    "MainWindow[qrenderdoc/Windows/MainWindow.cpp]" --> "ShaderViewer[qrenderdoc/Windows/ShaderViewer.cpp]"
    "MainWindow[qrenderdoc/Windows/MainWindow.cpp]" --> "PipelineStateViewer[qrenderdoc/Windows/PipelineState/PipelineStateViewer.cpp]"
    "MainWindow[qrenderdoc/Windows/MainWindow.cpp]" --> "PythonShell[qrenderdoc/Windows/PythonShell.cpp]"
    "ToolWindowManager[qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.cpp]" -.-> "DockableWindows"
```

Sources:
- [qrenderdoc/Code/CaptureContext.cpp:71-102]()
- [qrenderdoc/Windows/MainWindow.cpp:112-173]()
- [qrenderdoc/Code/CaptureContext.h:61-163]()
- [qrenderdoc/Windows/PythonShell.cpp:25-35]()

## Main UI Components

### MainWindow and Capture Context

The `MainWindow` class ([qrenderdoc/Windows/MainWindow.cpp:112-113]()) is the entry point and main container for the application. It manages the menu bar, status bar, and the docking area for tool windows. The `CaptureContext` class ([qrenderdoc/Code/CaptureContext.cpp:71]()) acts as the central model, implementing `ICaptureContext` to provide access to capture data, configuration ([qrenderdoc/Code/Interface/PersistantConfig.h:232-239]()), and mediating between UI and replay systems.

For details, see [Main Window and Capture Context](#5.1).

**Diagram: MainWindow and Docking Structure**

```mermaid
graph TD
    "MainWindow[qrenderdoc/Windows/MainWindow.cpp]" --> "MenuBar"
    "MainWindow[qrenderdoc/Windows/MainWindow.cpp]" --> "StatusBar"
    "MainWindow[qrenderdoc/Windows/MainWindow.cpp]" --> "ToolWindowManager[qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.cpp]"
    "ToolWindowManager[qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.cpp]" --> "TextureViewer"
    "ToolWindowManager[qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.cpp]" --> "BufferViewer"
    "ToolWindowManager[qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.cpp]" --> "ShaderViewer"
    "ToolWindowManager[qrenderdoc/3rdparty/toolwindowmanager/ToolWindowManager.cpp]" --> "PipelineStateViewer"
    "StatusBar" --> "contextChooser[qrenderdoc/Windows/MainWindow.cpp:178]()"
    "StatusBar" --> "ProgressBar"
```

Sources:
- [qrenderdoc/Windows/MainWindow.cpp:112-180]()
- [qrenderdoc/Code/CaptureContext.cpp:71-101]()
- [qrenderdoc/Windows/MainWindow.h:72-108]()

### Shader Viewer

The `ShaderViewer` provides facilities for viewing, editing, and debugging shaders. It supports multiple shader languages, source/disassembly views, and step-through debugging. It utilizes the `ScintillaEdit` widget for code display ([qrenderdoc/Windows/PythonShell.cpp:34]()) and integrates with `ShaderProcessingTool` ([qrenderdoc/Code/Interface/PersistantConfig.h:57]()) for compilation and disassembly.

For details, see [Shader Viewer](#5.2).

Sources:
- [qrenderdoc/Windows/ShaderViewer.cpp:1-50]()
- [qrenderdoc/Code/Interface/PersistantConfig.h:121-150]()

### Buffer and Texture Viewers

The `TextureViewer` is responsible for displaying and analyzing textures and render targets. It provides tools for pixel inspection and channel selection. The `BufferViewer` displays buffer contents in raw and structured formats and can visualize vertex buffers as 3D meshes using `BufferFormatter` ([qrenderdoc/Windows/Dialogs/SettingsDialog.cpp:149-152]()).

For details, see [Buffer and Texture Viewers](#5.3).

Sources:
- [qrenderdoc/Code/CaptureContext.h:45-46]()
- [qrenderdoc/Windows/Dialogs/SettingsDialog.cpp:192-198]()

### Pipeline State Viewer

The `PipelineStateViewer` ([qrenderdoc/Windows/PipelineState/PipelineStateViewer.cpp]()) displays the full graphics pipeline state at a selected event. It provides API-specific views for Vulkan, D3D12, D3D11, and OpenGL, mapping core state structures (e.g., `m_CurVulkanPipelineState`) to the UI ([qrenderdoc/Code/CaptureContext.cpp:82-86]()).

For details, see [Pipeline State Viewer](#5.4).

Sources:
- [qrenderdoc/Code/CaptureContext.cpp:82-86]()
- [qrenderdoc/Windows/PipelineState/PipelineStateViewer.cpp:1-50]()

### Pixel History View

The `PixelHistoryView` provides a detailed breakdown of all modifications to a specific pixel throughout a frame. It integrates with the core pixel history system to show which draws passed or failed various tests (depth, stencil, etc.).

For details, see [Pixel History View](#5.5).

Sources:
- [qrenderdoc/Code/CaptureContext.h:56-56]()
- [qrenderdoc/Code/CaptureContext.cpp:56-56]()

## UI Data Flow

UI interactions use Qt's signal-slot mechanism, with `CaptureContext` mediating between UI components and the replay system via the `GUIInvoke` utility to ensure thread safety when interacting with the UI thread from Python or background tasks ([qrenderdoc/Windows/PythonShell.cpp:51-60]()).

**Diagram: UI Data Flow and Code Entities**

```mermaid
sequenceDiagram
    participant "User"
    participant "UIComponent"
    participant "CaptureContext[qrenderdoc/Code/CaptureContext.cpp]"
    participant "ReplayManager[qrenderdoc/Code/ReplayManager.h]"
    participant "IReplayController"
    "User"->>"UIComponent": User interaction
    "UIComponent"->>"CaptureContext[qrenderdoc/Code/CaptureContext.cpp]": Request data/SetEventID
    "CaptureContext[qrenderdoc/Code/CaptureContext.cpp] Barb"->>"ReplayManager[qrenderdoc/Code/ReplayManager.h]": Async Invoke
    "ReplayManager[qrenderdoc/Code/ReplayManager.h] Barb"->>"IReplayController": Query API state
    "IReplayController"-->>"ReplayManager[qrenderdoc/Code/ReplayManager.h]": Results
    "ReplayManager[qrenderdoc/Code/ReplayManager.h]"-->>"CaptureContext[qrenderdoc/Code/CaptureContext.cpp]": Callback
    "CaptureContext[qrenderdoc/Code/CaptureContext.cpp]"->>"UIComponent": RefreshUIStatus
    "UIComponent"-->>"User": Updated display
```

Sources:
- [qrenderdoc/Code/CaptureContext.cpp:103-112]()
- [qrenderdoc/Code/CaptureContext.h:121-130]()
- [qrenderdoc/Windows/PythonShell.cpp:37-83]()

## Extension and Python System

RenderDoc features a Python-based extension system defined in `IExtensionManager` ([qrenderdoc/Code/CaptureContext.h:61]()). Extensions can register menu items ([qrenderdoc/Code/CaptureContext.h:82-87]()) and interact with the UI via `IMiniQtHelper` ([qrenderdoc/Code/CaptureContext.h:94]()). The `PythonShell` provides an interactive environment for executing scripts that control the UI and replay core ([qrenderdoc/Windows/PythonShell.cpp:85-100]()).

Sources:
- [qrenderdoc/Code/Interface/Extensions.h:34-170]()
- [qrenderdoc/Code/CaptureContext.h:76-109]()
- [qrenderdoc/Windows/PythonShell.cpp:85-150]()

## Styling and Theming

RenderDoc uses a custom styling system, `RDStyle` ([qrenderdoc/Styles/RDStyle/RDStyle.cpp]()), which provides "Light" and "Dark" color schemes ([qrenderdoc/Styles/RDStyle/RDStyle.cpp:177-192]()). It tweaks native Qt styles via `RDTweakedNativeStyle` to provide a consistent cross-platform look, especially for complex widgets like sliders and scrollbars ([qrenderdoc/Styles/RDStyle/RDStyle.cpp:38-60]()).

Sources:
- [qrenderdoc/Styles/RDStyle/RDStyle.cpp:148-200]()
- [qrenderdoc/Windows/Dialogs/SettingsDialog.cpp:52-61]()
- [qrenderdoc/Code/Interface/PersistantConfig.cpp:31-32]()

---

# Page: Main Window and Capture Context

# Main Window and Capture Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/in_application_api.rst](docs/in_application_api.rst)
- [qrenderdoc/3rdparty/pythoncapi_compat.h](qrenderdoc/3rdparty/pythoncapi_compat.h)
- [qrenderdoc/Code/CaptureContext.cpp](qrenderdoc/Code/CaptureContext.cpp)
- [qrenderdoc/Code/CaptureContext.h](qrenderdoc/Code/CaptureContext.h)
- [qrenderdoc/Code/Interface/Extensions.h](qrenderdoc/Code/Interface/Extensions.h)
- [qrenderdoc/Code/Interface/QRDInterface.cpp](qrenderdoc/Code/Interface/QRDInterface.cpp)
- [qrenderdoc/Code/Interface/QRDInterface.h](qrenderdoc/Code/Interface/QRDInterface.h)
- [qrenderdoc/Code/MiniQtHelper.cpp](qrenderdoc/Code/MiniQtHelper.cpp)
- [qrenderdoc/Code/MiniQtHelper.h](qrenderdoc/Code/MiniQtHelper.h)
- [qrenderdoc/Code/pyrenderdoc/PythonContext.cpp](qrenderdoc/Code/pyrenderdoc/PythonContext.cpp)
- [qrenderdoc/Code/pyrenderdoc/PythonContext.h](qrenderdoc/Code/pyrenderdoc/PythonContext.h)
- [qrenderdoc/Code/pyrenderdoc/container_handling.i](qrenderdoc/Code/pyrenderdoc/container_handling.i)
- [qrenderdoc/Code/pyrenderdoc/cosmetics.i](qrenderdoc/Code/pyrenderdoc/cosmetics.i)
- [qrenderdoc/Code/pyrenderdoc/ext_refcounts.i](qrenderdoc/Code/pyrenderdoc/ext_refcounts.i)
- [qrenderdoc/Code/pyrenderdoc/function_conversion.h](qrenderdoc/Code/pyrenderdoc/function_conversion.h)
- [qrenderdoc/Code/pyrenderdoc/interface_check.h](qrenderdoc/Code/pyrenderdoc/interface_check.h)
- [qrenderdoc/Code/pyrenderdoc/pyconversion.h](qrenderdoc/Code/pyrenderdoc/pyconversion.h)
- [qrenderdoc/Code/pyrenderdoc/pyconversion.i](qrenderdoc/Code/pyrenderdoc/pyconversion.i)
- [qrenderdoc/Code/pyrenderdoc/pyrenderdoc_stub.cpp](qrenderdoc/Code/pyrenderdoc/pyrenderdoc_stub.cpp)
- [qrenderdoc/Code/pyrenderdoc/qrenderdoc.i](qrenderdoc/Code/pyrenderdoc/qrenderdoc.i)
- [qrenderdoc/Code/pyrenderdoc/structured_conversion.h](qrenderdoc/Code/pyrenderdoc/structured_conversion.h)
- [qrenderdoc/Widgets/Extended/RDTextEdit.cpp](qrenderdoc/Widgets/Extended/RDTextEdit.cpp)
- [qrenderdoc/Widgets/Extended/RDTextEdit.h](qrenderdoc/Widgets/Extended/RDTextEdit.h)
- [qrenderdoc/Widgets/MarkerBreadcrumbs.cpp](qrenderdoc/Widgets/MarkerBreadcrumbs.cpp)
- [qrenderdoc/Widgets/MarkerBreadcrumbs.h](qrenderdoc/Widgets/MarkerBreadcrumbs.h)
- [qrenderdoc/Windows/Dialogs/CaptureDialog.cpp](qrenderdoc/Windows/Dialogs/CaptureDialog.cpp)
- [qrenderdoc/Windows/Dialogs/CaptureDialog.h](qrenderdoc/Windows/Dialogs/CaptureDialog.h)
- [qrenderdoc/Windows/Dialogs/CaptureDialog.ui](qrenderdoc/Windows/Dialogs/CaptureDialog.ui)
- [qrenderdoc/Windows/EventBrowser.cpp](qrenderdoc/Windows/EventBrowser.cpp)
- [qrenderdoc/Windows/EventBrowser.h](qrenderdoc/Windows/EventBrowser.h)
- [qrenderdoc/Windows/EventBrowser.ui](qrenderdoc/Windows/EventBrowser.ui)
- [qrenderdoc/Windows/MainWindow.cpp](qrenderdoc/Windows/MainWindow.cpp)
- [qrenderdoc/Windows/MainWindow.h](qrenderdoc/Windows/MainWindow.h)
- [qrenderdoc/Windows/MainWindow.ui](qrenderdoc/Windows/MainWindow.ui)
- [qrenderdoc/Windows/PythonShell.cpp](qrenderdoc/Windows/PythonShell.cpp)
- [qrenderdoc/Windows/PythonShell.h](qrenderdoc/Windows/PythonShell.h)
- [renderdoc/api/app/renderdoc_app.h](renderdoc/api/app/renderdoc_app.h)
- [renderdoc/api/replay/capture_options.h](renderdoc/api/replay/capture_options.h)
- [renderdoc/api/replay/rdcdatetime.h](renderdoc/api/replay/rdcdatetime.h)
- [renderdoc/replay/app_api.cpp](renderdoc/replay/app_api.cpp)
- [renderdoc/replay/capture_options.cpp](renderdoc/replay/capture_options.cpp)
- [renderdoccmd/renderdoccmd.vcxproj](renderdoccmd/renderdoccmd.vcxproj)

</details>



This page documents the architecture and implementation of RenderDoc's main application window (`MainWindow`) and the capture context (`CaptureContext`). These two components form the backbone of the Qt-based user interface and the application's global state management. All other UI tools and windows are orchestrated through these core systems.

For documentation on individual tool windows (such as the Texture Viewer, Pipeline State Viewer, or Event Browser), see the relevant subpages under section [5].

---

## System Overview

The `MainWindow` and `CaptureContext` together provide the primary UI and state management infrastructure. The following diagram shows their relationship to each other and to other major systems, using code entity names as they appear in the codebase.

**Diagram: High-Level System Relationships**

```mermaid
graph TD
    "MainWindow.cpp/MainWindow"["MainWindow (qrenderdoc/Windows/MainWindow.cpp)"]
    "CaptureContext.cpp/CaptureContext"["CaptureContext (qrenderdoc/Code/CaptureContext.cpp)"]
    "ToolWindows"["Tool Windows (e.g. BufferViewer, TextureViewer, PipelineStateViewer)"]
    "ReplayManager"["ReplayManager (m_Replay)"]
    "ExtensionManager"["Extension System (IExtensionManager)"]
    "PythonContext"["PythonContext (qrenderdoc/Code/pyrenderdoc/PythonContext.cpp)"]

    "MainWindow.cpp/MainWindow" <--> "CaptureContext.cpp/CaptureContext"
    "CaptureContext.cpp/CaptureContext" --> "ToolWindows"
    "CaptureContext.cpp/CaptureContext" --> "ReplayManager"
    "CaptureContext.cpp/CaptureContext" --> "ExtensionManager"
    "MainWindow.cpp/MainWindow" --> "ToolWindows"
    "CaptureContext.cpp/CaptureContext" --> "PythonContext"
```

Sources: [qrenderdoc/Windows/MainWindow.h:72-89](), [qrenderdoc/Code/CaptureContext.h:60-63](), [qrenderdoc/Code/CaptureContext.cpp:70-101](), [qrenderdoc/Code/pyrenderdoc/PythonContext.cpp:73-75]()

---

## Class and Interface Structure

The following diagram maps the key classes and interfaces involved in the main window and capture context system, using their actual code names and relationships.

**Diagram: MainWindow and CaptureContext Class Relationships**

```mermaid
classDiagram
    class "QMainWindow" {
        <<Qt class>>
    }
    class "IMainWindow" {
        <<interface>>
        +Widget()
        +RegisterShortcut()
        +UnregisterShortcut()
        +BringToFront()
    }
    class "ICaptureViewer" {
        <<interface>>
        +OnCaptureLoaded()
        +OnCaptureClosed()
        +OnEventChanged()
    }
    class "MainWindow" {
        -ICaptureContext& m_Ctx
        -QList<LiveCapture*> m_LiveCaptures
        -ToolWindowManager* ui->toolWindowManager
        +LoadFromFilename()
        +LoadCapture()
        +CloseCapture()
        +SaveCurrentCapture()
    }
    class "ICaptureContext" {
        <<interface>>
        +IReplayManager& Replay()
        +bool IsCaptureLoaded()
        +rdcstr GetCaptureFilename()
        +void LoadCapture()
        +bool SaveCaptureTo()
        +void CloseCapture()
    }
    class "IExtensionManager" {
        <<interface>>
        +RegisterWindowMenu()
        +RegisterPanelMenu()
        +RegisterContextMenu()
        +LoadExtension()
    }
    class "CaptureContext" {
        -PersistantConfig& m_Config
        -bool m_CaptureLoaded
        -rdcstr m_CaptureFile
        -ReplayManager m_Replay
        -MainWindow* m_MainWindow
        +LoadCapture()
        +SaveCaptureTo()
        +CloseCapture()
        +SetEventID()
        +GetMainWindow()
    }

    "QMainWindow" <|-- "MainWindow"
    "IMainWindow" <|.. "MainWindow"
    "ICaptureViewer" <|.. "MainWindow"

    "ICaptureContext" <|.. "CaptureContext"
    "IExtensionManager" <|.. "CaptureContext"
```

Sources: [qrenderdoc/Code/Interface/QRDInterface.h:135-202](), [qrenderdoc/Windows/MainWindow.h:72-89](), [qrenderdoc/Code/CaptureContext.h:60-63]()

## MainWindow

The `MainWindow` class is the entry point for the RenderDoc Qt user interface. It is responsible for:

- Creating and displaying the main application window.
- Managing the menu bar, toolbars, and status bar.
- Handling file and capture operations (open, save, import/export).
- Managing layouts and tool window arrangements via `ToolWindowManager` [qrenderdoc/Windows/MainWindow.cpp:387-390]().
- Coordinating with `CaptureContext` for capture and replay operations.

### UI Structure

**Diagram: MainWindow UI Layout and Components**

```mermaid
graph TD
    "MainWindow"["MainWindow"]
    "MenuBar"["Menu Bar"]
    "CentralWidget"["Central Widget (ToolWindowManager)"]
    "StatusBar"["Status Bar"]

    "MainWindow" --> "MenuBar"
    "MainWindow" --> "CentralWidget"
    "MainWindow" --> "StatusBar"

    "MenuBar" --> "FileMenu"["File Menu"]
    "MenuBar" --> "WindowMenu"["Window Menu"]
    "MenuBar" --> "ToolsMenu"["Tools Menu"]
    "MenuBar" --> "HelpMenu"["Help Menu"]

    "StatusBar" --> "ContextChooser"["Context Chooser Button"]
    "StatusBar" --> "StatusIcon"["Status Icon"]
    "StatusBar" --> "StatusText"["Status Text"]
    "StatusBar" --> "StatusProgress"["Progress Bar"]

    "CentralWidget" --> "ToolWindows"["Tool Windows Area"]
```

Sources: [qrenderdoc/Windows/MainWindow.ui:39-200](), [qrenderdoc/Windows/MainWindow.cpp:172-221]()

### Shortcut Management

`MainWindow` implements a shortcut system for both global and widget-specific keyboard shortcuts. Shortcuts are registered and unregistered using the `RegisterShortcut()` and `UnregisterShortcut()` methods, and are tracked in internal callback lists. The search for a shortcut goes from the widget with focus up the parent chain [qrenderdoc/Code/Interface/QRDInterface.h:184-187]().

Sources: [qrenderdoc/Windows/MainWindow.h:239-241](), [qrenderdoc/Code/Interface/QRDInterface.h:177-191]()

---

## CaptureContext

The `CaptureContext` class is the central state manager for the RenderDoc application. It is responsible for holding the current capture state, managing lifecycle events, and implementing the extension system.

### Core Responsibilities

#### Capture Management

`CaptureContext` provides methods for:

- Loading captures: `LoadCapture()` [qrenderdoc/Code/CaptureContext.cpp:822-906]().
- Saving captures: `SaveCaptureTo()` [qrenderdoc/Code/CaptureContext.cpp:928-958]().
- Closing captures: `CloseCapture()` [qrenderdoc/Code/CaptureContext.cpp:973-1021]().
- Managing `ReplayManager` instances for analysis [qrenderdoc/Code/CaptureContext.h:147]().

Sources: [qrenderdoc/Code/CaptureContext.cpp:822-1021](), [qrenderdoc/Code/CaptureContext.h:112-119]()

#### Extension System and Python Integration

`CaptureContext` implements `IExtensionManager` [qrenderdoc/Code/CaptureContext.h:61](). It manages the loading of Python-based extensions and provides the `MiniQtHelper` to allow scripts to interact with the Qt UI without a direct dependency on Qt headers in the scripting interface [qrenderdoc/Code/Interface/QRDInterface.h:27-30]().

- **PythonContext**: Handles the global initialization of the Python interpreter, including the `renderdoc` and `qrenderdoc` modules [qrenderdoc/Code/pyrenderdoc/PythonContext.cpp:223-270]().
- **PythonShell**: Provides an interactive console within the UI for executing Python commands [qrenderdoc/Windows/PythonShell.cpp:25-35]().

Sources: [qrenderdoc/Code/CaptureContext.cpp:297-566](), [qrenderdoc/Code/pyrenderdoc/PythonContext.cpp:223-270](), [qrenderdoc/Code/MiniQtHelper.h:32-139]()

---

## Capture Dialog

The `CaptureDialog` is the primary interface for launching or injecting into applications to create new captures.

- **Launch Application**: Allows specifying executable path, working directory, and command line arguments [qrenderdoc/Code/Interface/QRDInterface.h:120-134]().
- **Inject into Process**: Provides a list of running processes to hook into [qrenderdoc/Windows/Dialogs/CaptureDialog.cpp:176-192]().
- **Capture Options**: Exposes `CaptureOptions` (e.g., `AllowVSync`, `SaveAllInitials`, `HookIntoChildren`) to the user [renderdoc/api/replay/capture_options.h:36-120]().

Sources: [qrenderdoc/Windows/Dialogs/CaptureDialog.cpp:144-206](), [qrenderdoc/Code/Interface/QRDInterface.h:99-150]()

---

## Interaction Flow

### Loading a Capture

The process of loading a capture involves both `MainWindow` and `CaptureContext`. 

**Diagram: Capture Loading Sequence**

```mermaid
sequenceDiagram
    participant "User"
    participant "MainWindow"
    participant "CaptureContext"
    participant "ReplayManager"
    participant "ToolWindows"

    "User"->>"MainWindow": Click "Open Capture"
    "MainWindow"->>"MainWindow": on_action_Open_Capture_triggered()
    "MainWindow"->>+"CaptureContext": LoadCapture(filename, options, ...)
    "CaptureContext"->>"CaptureContext": m_LoadInProgress = true
    "CaptureContext"->>+"ReplayManager": OpenCapture(captureFile, opts)
    "ReplayManager"-->>-"CaptureContext": Return capture data
    "CaptureContext"->>"ToolWindows": Notify via OnCaptureLoaded()
    "CaptureContext"-->>-"MainWindow": Return
```

Sources: [qrenderdoc/Windows/MainWindow.cpp:540-552](), [qrenderdoc/Code/CaptureContext.cpp:822-928]()

---

### Event Navigation

When a user selects an event in the `EventBrowser`, `CaptureContext::SetEventID` is called [qrenderdoc/Code/CaptureContext.cpp:1114-1163](). This updates the global state and triggers `OnEventChanged` for all registered `ICaptureViewer` instances, ensuring tools like the `TextureViewer` and `PipelineStateViewer` stay synchronized [qrenderdoc/Code/CaptureContext.h:121-130]().

Sources: [qrenderdoc/Code/CaptureContext.cpp:1114-1163](), [qrenderdoc/Windows/EventBrowser.cpp:198-200]()

## UI Components and Orchestration

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Main Window** | `MainWindow` | Top-level Qt window and layout manager. |
| **Capture Context** | `CaptureContext` | Central hub for replay state and tool access. |
| **Capture Dialog** | `CaptureDialog` | UI for launching and configuring new captures. |
| **Python Shell** | `PythonShell` | Integrated Scintilla-based Python interpreter. |
| **Event Browser** | `EventBrowser` | View of all actions and API calls in the capture. |

Sources: [qrenderdoc/Windows/MainWindow.h:72](), [qrenderdoc/Code/CaptureContext.h:61](), [qrenderdoc/Windows/Dialogs/CaptureDialog.h:39](), [qrenderdoc/Windows/PythonShell.h:35](), [qrenderdoc/Windows/EventBrowser.h:114]()

---

# Page: Shader Viewer

# Shader Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qrenderdoc/Code/pyrenderdoc/renderdoc.i](qrenderdoc/Code/pyrenderdoc/renderdoc.i)
- [qrenderdoc/Windows/ShaderViewer.cpp](qrenderdoc/Windows/ShaderViewer.cpp)
- [qrenderdoc/Windows/ShaderViewer.h](qrenderdoc/Windows/ShaderViewer.h)
- [qrenderdoc/Windows/ShaderViewer.ui](qrenderdoc/Windows/ShaderViewer.ui)
- [renderdoc/api/replay/common_pipestate.h](renderdoc/api/replay/common_pipestate.h)
- [renderdoc/api/replay/pipestate.h](renderdoc/api/replay/pipestate.h)
- [renderdoc/api/replay/pipestate.inl](renderdoc/api/replay/pipestate.inl)
- [renderdoc/api/replay/shader_types.h](renderdoc/api/replay/shader_types.h)
- [renderdoc/api/replay/vk_pipestate.h](renderdoc/api/replay/vk_pipestate.h)
- [renderdoc/replay/renderdoc_serialise.inl](renderdoc/replay/renderdoc_serialise.inl)

</details>



The Shader Viewer is a core UI component in RenderDoc for inspecting, editing, and debugging shaders. It provides a unified environment for:

- Viewing shader source code and disassembly.
- Editing and recompiling shaders to see immediate results in the capture.
- Debugging shader execution with step-by-step variable and resource inspection.

The Shader Viewer adapts its interface and available controls based on the current operation mode (view, edit, or debug).

For details on the overall UI and how the Shader Viewer fits into the main window and capture context, see page [5.1](). For pipeline state and shader binding context, see [5.4]().

Sources: [qrenderdoc/Windows/ShaderViewer.cpp:224-330](), [qrenderdoc/Windows/ShaderViewer.h:118-160]().

## UI Components and Layout

The Shader Viewer UI is organized using a docking system (`ToolWindowManager`), allowing flexible arrangement of panels. The interface is defined in `ShaderViewer.ui` and managed by the `ShaderViewer` class.

### Diagram: ShaderViewer UI Structure

```mermaid
graph TD
    subgraph "ShaderViewer (QFrame)"
        Toolbar["toolbar (QFrame)"]
        Docking["docking (ToolWindowManager)"]
        
        subgraph "Dockable Panels"
            SourceVars["sourceVars (RDTreeWidget)"]
            DebugVars["debugVars (RDTreeWidget)"]
            Constants["constants (RDTreeWidget)"]
            Watch["watch (RDTreeWidget)"]
            AccessedResources["accessedResources (RDTreeWidget)"]
            Callstack["callstack (QListWidget)"]
            InputSig["inputSig (RDTreeWidget)"]
            OutputSig["outputSig (RDTreeWidget)"]
            Errors["errors (ScintillaEdit)"]
            DisassemblyView["disassemblyView (ScintillaEdit)"]
        end
    end

    Toolbar --> Docking
    Docking --> SourceVars
    Docking --> DebugVars
    Docking --> Constants
    Docking --> Watch
    Docking --> AccessedResources
    Docking --> Callstack
    Docking --> InputSig
    Docking --> OutputSig
    Docking --> Errors
    Docking --> DisassemblyView
```

Sources: [qrenderdoc/Windows/ShaderViewer.ui:4-255](), [qrenderdoc/Windows/ShaderViewer.cpp:224-330]().

## Modes of Operation

The Shader Viewer supports three main modes, each with a distinct UI configuration and feature set.

### 1. Viewing Mode
- Displays shader source (if available), disassembly, input/output signatures, and resource bindings.
- All editors are read-only.
- Minimal controls are shown, focusing on reflection and static analysis.

Sources: [qrenderdoc/Windows/ShaderViewer.cpp:437-517](), [qrenderdoc/Windows/ShaderViewer.h:155-159]().

### 2. Editing Mode
- Enables syntax-highlighted editing of shader code using Scintilla.
- Compilation settings (entry point, tool selection) and error output panels are visible.
- Controls for compiling (`on_refresh_clicked`), saving, and reverting changes are enabled.

#### Diagram: Shader Editing Workflow

```mermaid
graph TD
    "EditShader()"["ShaderViewer::EditShader()"] --> "UserEdits"["ScintillaEdit User Input"]
    "UserEdits" --> "Refresh"["ShaderViewer::on_refresh_clicked()"]
    "Refresh" --> "Compile"["IShaderViewer::SaveCallback"]
    "Compile" --> "ShowErrors"["ShaderViewer::ShowErrors()"]
    "ShowErrors" -->|"No Errors"| "Success"["Apply to Capture Replay"]
    "ShowErrors" -->|"Has Errors"| "UserEdits"
```

Sources: [qrenderdoc/Windows/ShaderViewer.cpp:131-144](), [qrenderdoc/Windows/ShaderViewer.cpp:187-187](), [qrenderdoc/Windows/ShaderViewer.cpp:202-202]().

### 3. Debugging Mode
- Provides step/run controls for shader execution (`RunForward`, `SetCurrentStep`).
- Displays live variable values, constants, resources, and callstack.
- UI adapts to show/hide panels relevant to debugging, such as the `watch` and `debugVars` widgets.

Sources: [qrenderdoc/Windows/ShaderViewer.cpp:529-887](), [qrenderdoc/Windows/ShaderViewer.h:146-153]().

## Class and Code Architecture

The main implementation is the `ShaderViewer` class, which inherits from `QFrame` and implements the `IShaderViewer` and `ICaptureViewer` interfaces.

### Diagram: Code Entities and Relationships

```mermaid
classDiagram
    class QFrame {
        <<Qt Widget>>
    }
    class IShaderViewer {
        <<Interface>>
        +Widget()*
        +CurrentStep()*
        +SetCurrentStep(step)*
        +ToggleBreakpointOnInstruction(instruction)*
        +RunForward()*
        +ShowErrors(errors)*
        +AddWatch(variable)*
    }
    class ICaptureViewer {
        <<Interface>>
        +OnCaptureLoaded()*
        +OnCaptureClosed()*
        +OnEventChanged(eventId)*
    }
    class ShaderViewer {
        -ICaptureContext& m_Ctx
        -const ShaderReflection* m_ShaderDetails
        -ShaderDebugTrace* m_Trace
        -rdcarray~ShaderDebugState~ m_States
        +EditShader()$
        +DebugShader()$
        +ViewShader()$
        -updateDebugState()
        -runTo()
        -step()
    }
    QFrame <|-- ShaderViewer
    IShaderViewer <|.. ShaderViewer
    ICaptureViewer <|.. ShaderViewer
```

Key members:
- `m_Ctx`: Reference to `ICaptureContext` for API-specific replay interactions [qrenderdoc/Windows/ShaderViewer.h:273-273]().
- `m_ShaderDetails`: Pointer to `ShaderReflection` containing metadata about bindings and signatures [qrenderdoc/Windows/ShaderViewer.h:277-277]().
- `m_Trace`: The `ShaderDebugTrace` containing the recorded execution path and register changes [qrenderdoc/Windows/ShaderViewer.h:291-291]().

Sources: [qrenderdoc/Windows/ShaderViewer.h:118-295](), [qrenderdoc/Windows/ShaderViewer.cpp:224-330]().

## Shader Viewing and Disassembly

The Shader Viewer displays shader code in two main forms:
- **Source Code**: Syntax-highlighted editor using `ScintillaEdit`.
- **Disassembly**: The assembly view, with formats selectable via a `QComboBox`.

The disassembly view supports multiple targets (e.g., SPIR-V, DXIL, DXBC) provided by the `IReplayController::GetDisassemblyTargets` method.

Sources: [qrenderdoc/Windows/ShaderViewer.cpp:529-607](), [qrenderdoc/Windows/ShaderViewer.cpp:262-303]().

## Shader Debugging Capabilities

### Variable and Resource Inspection
- `debugVars`: Shows registers and local variables defined in the shader.
- `constants`: Displays the contents of Constant Buffers/Uniform Blocks.
- `accessedResources`: Tracks resources (textures, buffers) accessed during the trace.
- `watch`: Allows users to add specific variables to monitor.

### Technical Implementation of State
Execution state is tracked using `ShaderDebugState` objects. Variable values are stored as `ShaderVariable` objects, which contain type information (`VarType`) and data values (`ShaderValue`).

| Class/Struct | Purpose | Source |
|--------------|---------|--------|
| `ShaderVariable` | Stores name, type, and value of a shader variable | [renderdoc/api/replay/shader_types.h:476-563]() |
| `ShaderValue` | Union of possible data types (float, int, uint, etc.) | [renderdoc/api/replay/shader_types.h:425-467]() |
| `VariableTag` | UI metadata for variables (matrix status, modified, etc.) | [qrenderdoc/Windows/ShaderViewer.h:82-103]() |

### Resource Reference Tracking
Resources accessed during execution are tracked using `AccessedResourceTag` and `ResourceReference`. Both bound resources (`ShaderBindIndex`) and direct GPU address accesses (`ShaderDirectAccess`) are supported.

Sources: [qrenderdoc/Windows/ShaderViewer.cpp:141-219](), [qrenderdoc/Windows/ShaderViewer.h:105-116](), [renderdoc/api/replay/shader_types.h:75-136]().

## Shader Viewer Factory Methods

The `ShaderViewer` class provides static factory methods to instantiate the viewer in different modes:

- `EditShader`: Opens the viewer for editing a specific resource [qrenderdoc/Windows/ShaderViewer.h:131-144]().
- `DebugShader`: Starts a debugging session with a provided `ShaderDebugTrace` [qrenderdoc/Windows/ShaderViewer.h:146-153]().
- `ViewShader`: A convenience wrapper around `DebugShader` with a NULL trace for read-only inspection [qrenderdoc/Windows/ShaderViewer.h:155-159]().
- `LoadEditor`: Restores an editor state from a `QVariantMap` [qrenderdoc/Windows/ShaderViewer.h:125-128]().

Sources: [qrenderdoc/Windows/ShaderViewer.h:125-160]().

---

# Page: Buffer and Texture Viewers

# Buffer and Texture Viewers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qrenderdoc/Code/BufferFormatter.cpp](qrenderdoc/Code/BufferFormatter.cpp)
- [qrenderdoc/Code/QRDUtils.cpp](qrenderdoc/Code/QRDUtils.cpp)
- [qrenderdoc/Code/QRDUtils.h](qrenderdoc/Code/QRDUtils.h)
- [qrenderdoc/Code/ScintillaSyntax.cpp](qrenderdoc/Code/ScintillaSyntax.cpp)
- [qrenderdoc/Widgets/BufferFormatSpecifier.cpp](qrenderdoc/Widgets/BufferFormatSpecifier.cpp)
- [qrenderdoc/Widgets/BufferFormatSpecifier.h](qrenderdoc/Widgets/BufferFormatSpecifier.h)
- [qrenderdoc/Widgets/BufferFormatSpecifier.ui](qrenderdoc/Widgets/BufferFormatSpecifier.ui)
- [qrenderdoc/Windows/BufferViewer.cpp](qrenderdoc/Windows/BufferViewer.cpp)
- [qrenderdoc/Windows/BufferViewer.h](qrenderdoc/Windows/BufferViewer.h)
- [qrenderdoc/Windows/BufferViewer.ui](qrenderdoc/Windows/BufferViewer.ui)
- [qrenderdoc/Windows/CommentView.cpp](qrenderdoc/Windows/CommentView.cpp)
- [qrenderdoc/Windows/CommentView.h](qrenderdoc/Windows/CommentView.h)
- [qrenderdoc/Windows/TextureViewer.cpp](qrenderdoc/Windows/TextureViewer.cpp)
- [qrenderdoc/Windows/TextureViewer.h](qrenderdoc/Windows/TextureViewer.h)
- [renderdoc/api/replay/renderdoc_replay.h](renderdoc/api/replay/renderdoc_replay.h)
- [renderdoc/api/replay/renderdoc_tostr.inl](renderdoc/api/replay/renderdoc_tostr.inl)
- [renderdoc/api/replay/replay_enums.h](renderdoc/api/replay/replay_enums.h)
- [renderdoc/common/dds_readwrite.cpp](renderdoc/common/dds_readwrite.cpp)
- [renderdoc/common/dds_readwrite.h](renderdoc/common/dds_readwrite.h)
- [renderdoc/common/tex_data.h](renderdoc/common/tex_data.h)
- [renderdoc/driver/dxgi/dxgi_common.cpp](renderdoc/driver/dxgi/dxgi_common.cpp)
- [renderdoc/driver/dxgi/dxgi_common.h](renderdoc/driver/dxgi/dxgi_common.h)
- [renderdoc/maths/formatpacking.cpp](renderdoc/maths/formatpacking.cpp)
- [renderdoc/maths/formatpacking.h](renderdoc/maths/formatpacking.h)
- [renderdoc/os/win32/win32_shellext.cpp](renderdoc/os/win32/win32_shellext.cpp)
- [renderdoc/replay/replay_controller.cpp](renderdoc/replay/replay_controller.cpp)
- [renderdoc/replay/replay_controller.h](renderdoc/replay/replay_controller.h)
- [renderdoc/replay/replay_driver.cpp](renderdoc/replay/replay_driver.cpp)
- [renderdoc/replay/replay_output.cpp](renderdoc/replay/replay_output.cpp)

</details>



The Buffer Viewer and Texture Viewer are core components of RenderDoc's Qt-based user interface, providing inspection and visualization of GPU buffer and texture resources. These viewers are tightly integrated with the replay system and are essential for analyzing captured graphics data.

For details on the Pipeline State Viewer, see page [5.4].

---

## System Overview

Both viewers are implemented as Qt widgets and interact with the replay system through the `ICaptureContext` and `IReplayOutput` interfaces. They are responsible for:

- Fetching resource data from the replay system.
- Presenting data in tabular, structured, or visual (3D/2D) forms.
- Allowing user interaction for navigation, selection, and analysis.

### High-Level System Integration

```mermaid
flowchart TD
    "MainWindow"["MainWindow (qrenderdoc/Windows/MainWindow.cpp)"]
    "CaptureContext"["CaptureContext (qrenderdoc/Code/CaptureContext.cpp)"]
    "BufferViewer"["BufferViewer (qrenderdoc/Windows/BufferViewer.cpp)"]
    "TextureViewer"["TextureViewer (qrenderdoc/Windows/TextureViewer.cpp)"]
    "IReplayOutput"["IReplayOutput (renderdoc/replay/replay_output.cpp)"]
    "ReplayController"["ReplayController (renderdoc/replay/replay_controller.cpp)"]

    "MainWindow" --> "CaptureContext"
    "CaptureContext" --> "BufferViewer"
    "CaptureContext" --> "TextureViewer"
    "BufferViewer" --> "IReplayOutput"
    "TextureViewer" --> "IReplayOutput"
    "IReplayOutput" --> "ReplayController"
```
Sources: [qrenderdoc/Windows/MainWindow.cpp:112-441](), [qrenderdoc/Code/CaptureContext.cpp:70-232](), [qrenderdoc/Windows/BufferViewer.cpp:93-186](), [qrenderdoc/Windows/TextureViewer.cpp:472-567](), [renderdoc/replay/replay_output.cpp:88-131]()

---

### Key Code Entities

| System         | Main Class/File                                 | Key Responsibilities                |
|----------------|-------------------------------------------------|-------------------------------------|
| Buffer Viewer  | `BufferViewer` (`qrenderdoc/Windows/BufferViewer.h/cpp`) | Buffer/mesh data display, 3D mesh view, tabular data. |
| Texture Viewer | `TextureViewer` (`qrenderdoc/Windows/TextureViewer.h/cpp`) | Texture display, overlays, pixel inspection. |
| Buffer Formatting | `BufferFormatter` (`qrenderdoc/Code/BufferFormatter.cpp`) | Parsing custom format strings into `ShaderConstant` structures. |
| Replay Output  | `ReplayOutput` (`renderdoc/replay/replay_output.cpp`) | Rendering and data extraction for a specific window/output. |

---

### Data Flow: UI to Replay

```mermaid
sequenceDiagram
    participant "User"
    participant "BufferViewer/TextureViewer"
    participant "ICaptureContext"
    participant "ReplayOutput"
    participant "ReplayController"

    "User"->>"BufferViewer/TextureViewer": UI interaction (select, zoom, etc.)
    "BufferViewer/TextureViewer"->>"ICaptureContext": Request resource data
    "ICaptureContext"->>"ReplayOutput": Configure display (SetTextureDisplay/SetMeshDisplay)
    "ReplayOutput"->>"ReplayController": Execute replay/render commands
    "ReplayController"-->>"ReplayOutput": Rendered data
    "ReplayOutput"-->>"BufferViewer/TextureViewer": Display result
    "BufferViewer/TextureViewer"-->>"User": Update UI
```
Sources: [qrenderdoc/Windows/BufferViewer.cpp:137-188](), [qrenderdoc/Windows/TextureViewer.cpp:749-829](), [renderdoc/replay/replay_output.cpp:169-204]()

---

## Buffer Viewer

The Buffer Viewer (`BufferViewer`) is responsible for displaying buffer resources, including vertex buffers, index buffers, constant buffers, and raw GPU memory.

### Buffer Formatter and Custom Structs

A critical component of the Buffer Viewer is the `BufferFormatter` [qrenderdoc/Code/BufferFormatter.cpp:30-51](), which parses HLSL-like or GLSL-like format strings to interpret raw buffer data. It maps these strings to `ShaderConstant` objects.

- **Base Types**: Supports `bool`, `byte`, `int`, `uint`, `float`, `half`, `double`, and normalized types like `unormh` (16-bit) or `unormb` (8-bit) [qrenderdoc/Code/BufferFormatter.cpp:55-165]().
- **Packing Rules**: Implements specific alignment rules for `std140`, `std430`, `D3DCB`, and `C` structures [qrenderdoc/Code/QRDUtils.h:84-192]().

### 3D Mesh Visualization

The mesh viewer provides a 3D view of vertex data using a camera system.
- **Camera Controls**: Managed by `CameraWrapper` [qrenderdoc/Windows/BufferViewer.cpp:73-80](), which handles mouse movement [qrenderdoc/Windows/BufferViewer.cpp:81-91]() and keyboard input [qrenderdoc/Windows/BufferViewer.cpp:165-209]().
- **Mesh Configuration**: Controlled via `MeshDisplay` passed to `ReplayOutput::SetMeshDisplay` [renderdoc/replay/replay_output.cpp:207-215]().

Sources: [qrenderdoc/Code/BufferFormatter.cpp:55-165](), [qrenderdoc/Windows/BufferViewer.cpp:73-209](), [renderdoc/replay/replay_output.cpp:207-215]()

---

## Texture Viewer

The Texture Viewer (`TextureViewer`) visualizes texture resources and applies debug overlays.

### Subresource Selection and Coordinate Mapping

The viewer handles complex coordinate mapping between different mip levels:
- `MipCoordFromBase`: Calculates the coordinate in a specific mip level given a base level coordinate [qrenderdoc/Windows/TextureViewer.cpp:61-77]().
- `BaseCoordFromMip`: Reverses the calculation to find the base coordinate [qrenderdoc/Windows/TextureViewer.cpp:79-88]().

### Resource Following System

The `Following` struct [qrenderdoc/Windows/TextureViewer.cpp:123-127]() allows the viewer to track resources across pipeline changes:
- **Output Tracking**: Can follow `OutputColor` [qrenderdoc/Windows/TextureViewer.cpp:205-211]() or `OutputDepth` [qrenderdoc/Windows/TextureViewer.cpp:212-215]().
- **Descriptor Access**: Resolves `ResourceId` via descriptors for `ReadOnly` or `ReadWrite` resources [qrenderdoc/Windows/TextureViewer.cpp:220-230]().

### Texture Display Configuration

The `TextureDisplay` struct configures the visual output.
- **Overlays**: Supports `DebugOverlay` such as `ClearBeforeDraw`, `Wireframe`, or `Depth` [renderdoc/replay/replay_output.cpp:173-189]().
- **Color Mapping**: Adjusts `rangeMin`, `rangeMax`, and `hdrMultiplier` [renderdoc/replay/replay_output.cpp:193-204]().

Sources: [qrenderdoc/Windows/TextureViewer.cpp:61-88](), [qrenderdoc/Windows/TextureViewer.cpp:123-230](), [renderdoc/replay/replay_output.cpp:169-204]()

---

## Replay Controller and Output Integration

The UI viewers communicate with the core through `ReplayController` and `ReplayOutput`.

### ReplayController

`ReplayController` acts as the primary coordinator for the replay thread.
- **Event Management**: `SetFrameEvent` triggers the driver to replay the log up to a specific `eventId` [renderdoc/replay/replay_controller.cpp:66-91]().
- **Resource Access**: Provides methods to fetch `Descriptor` data [renderdoc/replay/replay_controller.cpp:128-134]() and `PipelineState` [renderdoc/replay/replay_controller.cpp:121-126]().

### ReplayOutput

`ReplayOutput` manages the specific rendering for a UI window.
- **Output Windows**: Created via `m_pDevice->MakeOutputWindow` [renderdoc/replay/replay_output.cpp:117-120]().
- **Data Readback**: `ReadbackOutputTexture` allows the UI to grab the final rendered pixels from the output window [renderdoc/replay/replay_output.cpp:152-160]().

Sources: [renderdoc/replay/replay_controller.cpp:66-91](), [renderdoc/replay/replay_controller.cpp:128-134](), [renderdoc/replay/replay_output.cpp:117-160]()

---

# Page: Pipeline State Viewer

# Pipeline State Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qrenderdoc/Windows/PipelineState/D3D11PipelineStateViewer.cpp](qrenderdoc/Windows/PipelineState/D3D11PipelineStateViewer.cpp)
- [qrenderdoc/Windows/PipelineState/D3D11PipelineStateViewer.h](qrenderdoc/Windows/PipelineState/D3D11PipelineStateViewer.h)
- [qrenderdoc/Windows/PipelineState/D3D11PipelineStateViewer.ui](qrenderdoc/Windows/PipelineState/D3D11PipelineStateViewer.ui)
- [qrenderdoc/Windows/PipelineState/D3D12PipelineStateViewer.cpp](qrenderdoc/Windows/PipelineState/D3D12PipelineStateViewer.cpp)
- [qrenderdoc/Windows/PipelineState/D3D12PipelineStateViewer.h](qrenderdoc/Windows/PipelineState/D3D12PipelineStateViewer.h)
- [qrenderdoc/Windows/PipelineState/D3D12PipelineStateViewer.ui](qrenderdoc/Windows/PipelineState/D3D12PipelineStateViewer.ui)
- [qrenderdoc/Windows/PipelineState/GLPipelineStateViewer.cpp](qrenderdoc/Windows/PipelineState/GLPipelineStateViewer.cpp)
- [qrenderdoc/Windows/PipelineState/GLPipelineStateViewer.h](qrenderdoc/Windows/PipelineState/GLPipelineStateViewer.h)
- [qrenderdoc/Windows/PipelineState/GLPipelineStateViewer.ui](qrenderdoc/Windows/PipelineState/GLPipelineStateViewer.ui)
- [qrenderdoc/Windows/PipelineState/PipelineStateViewer.cpp](qrenderdoc/Windows/PipelineState/PipelineStateViewer.cpp)
- [qrenderdoc/Windows/PipelineState/PipelineStateViewer.h](qrenderdoc/Windows/PipelineState/PipelineStateViewer.h)
- [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.cpp](qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.cpp)
- [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.h](qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.h)
- [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.ui](qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.ui)
- [renderdoc/api/replay/common_pipestate.h](renderdoc/api/replay/common_pipestate.h)
- [renderdoc/api/replay/d3d11_pipestate.h](renderdoc/api/replay/d3d11_pipestate.h)
- [renderdoc/api/replay/d3d12_pipestate.h](renderdoc/api/replay/d3d12_pipestate.h)
- [renderdoc/api/replay/gl_pipestate.h](renderdoc/api/replay/gl_pipestate.h)
- [renderdoc/api/replay/pipestate.h](renderdoc/api/replay/pipestate.h)
- [renderdoc/api/replay/pipestate.inl](renderdoc/api/replay/pipestate.inl)

</details>



The Pipeline State Viewer is a central UI component in RenderDoc for inspecting the full state of the graphics or compute pipeline at a specific captured event. It provides a detailed, API-specific breakdown of all pipeline stages, resource bindings, shader programs, and fixed-function state. This enables users to debug and analyze how resources are bound, which shaders are active, and how the pipeline is configured at any draw or dispatch call.

## System and Code Architecture

The Pipeline State Viewer is implemented as a modular Qt widget system, with a base class (`PipelineStateViewer`) that delegates to API-specific viewers. Each API-specific viewer (e.g., `VulkanPipelineStateViewer`, `D3D12PipelineStateViewer`, `D3D11PipelineStateViewer`, `GLPipelineStateViewer`) is responsible for rendering the pipeline state for its respective graphics API.

### Code Entity Relationship Diagram

```mermaid
classDiagram
    class "PipelineStateViewer" {
        +OnEventChanged(uint32_t)
        +SelectPipelineStage(PipelineStage)
        +setToD3D11()
        +setToD3D12()
        +setToGL()
        +setToVulkan()
        -ICaptureContext m_Ctx
        -D3D11PipelineStateViewer* m_D3D11
        -D3D12PipelineStateViewer* m_D3D12
        -GLPipelineStateViewer* m_GL
        -VulkanPipelineStateViewer* m_Vulkan
        -ICaptureViewer* m_Current
    }
    class "VulkanPipelineStateViewer" {
        +OnEventChanged(uint32_t)
        +setState()
        +SelectPipelineStage(PipelineStage)
        -showNode(bool, bool)
        -setViewDetails(...)
    }
    class "D3D12PipelineStateViewer" {
        +OnEventChanged(uint32_t)
        +setState()
        +SelectPipelineStage(PipelineStage)
        -showNode(bool, bool)
        -setViewDetails(...)
    }
    class "D3D11PipelineStateViewer" {
        +OnEventChanged(uint32_t)
        +setState()
        +SelectPipelineStage(PipelineStage)
        -showNode(bool, bool)
        -setViewDetails(...)
    }
    class "GLPipelineStateViewer" {
        +OnEventChanged(uint32_t)
        +setState()
        +SelectPipelineStage(PipelineStage)
        -showNode(bool, bool)
        -setViewDetails(...)
    }
    "PipelineStateViewer" --> "VulkanPipelineStateViewer" : creates/manages
    "PipelineStateViewer" --> "D3D11PipelineStateViewer" : creates/manages
    "PipelineStateViewer" --> "D3D12PipelineStateViewer" : creates/manages
    "PipelineStateViewer" --> "GLPipelineStateViewer" : creates/manages
```

Sources: [qrenderdoc/Windows/PipelineState/PipelineStateViewer.h:86-182](), [qrenderdoc/Windows/PipelineState/PipelineStateViewer.cpp:183-267]()

## Data Structures and API Abstraction

The viewer relies on the `PipeState` structure to provide an API-agnostic view of the pipeline, while also allowing access to detailed API-specific structures defined in the `renderdoc/api/replay/` headers.

### Common Pipeline State Access

The `PipeState` class provides helper methods to determine the current API and extract common information like resource layouts or stage abbreviations.

| Function | Description | Source |
| :--- | :--- | :--- |
| `IsCaptureLoaded()` | Returns true if any API state is populated. | [renderdoc/api/replay/pipestate.h:95-98]() |
| `Abbrev(ShaderStage)` | Returns the short name for a stage (e.g., "VS", "FS"). | [renderdoc/api/replay/pipestate.inl:53-87]() |
| `GetResourceLayout(id)` | Retrieves the current layout (Vulkan) or state (D3D12) of a resource. | [renderdoc/api/replay/pipestate.inl:27-51]() |

### API-Specific State Definitions

Each API defines a `State` structure containing the full serialized state of the pipeline at a given point in the capture.

*   **Vulkan**: `VKPipe::State` includes `Pipeline`, `RenderPass`, and `DescriptorSet` information. [renderdoc/api/replay/vk_pipestate.h:1-10]() (referenced via [renderdoc/api/replay/pipestate.h:30]())
*   **D3D12**: `D3D12Pipe::State` includes `RootSignature`, `InputAssembly`, and `ResourceStates`. [renderdoc/api/replay/d3d12_pipestate.h:207-250]()
*   **D3D11**: `D3D11Pipe::State` includes `InputAssembly`, `Rasterizer`, and `OutputMerger`. [renderdoc/api/replay/d3d11_pipestate.h:1-10]() (referenced via [renderdoc/api/replay/pipestate.h:27]())
*   **OpenGL**: `GLPipe::State` includes `VertexInput`, `FixedFunction`, and `Textures`. [renderdoc/api/replay/gl_pipestate.h:1-10]() (referenced via [renderdoc/api/replay/pipestate.h:29]())

Sources: [renderdoc/api/replay/pipestate.h:48-80](), [renderdoc/api/replay/d3d12_pipestate.h:207-250](), [renderdoc/api/replay/pipestate.inl:27-87]()

## Pipeline Flow Visualization

The Pipeline State Viewer provides an interactive diagram of the graphics and compute pipeline stages. This visualization allows users to select a stage and view its detailed state.

### Pipeline Flow Diagrams

#### Standard Graphics and Compute Pipeline

```mermaid
flowchart LR
    subgraph "StandardGraphicsPipeline"
        direction LR
        "VTX[Vertex Input]" --> "VS[Vertex Shader]"
        "VS" --> "TCS[Tess Control Shader]"
        "TCS" --> "TES[Tess Eval Shader]"
        "TES" --> "GS[Geometry Shader]"
        "GS" --> "RS[Rasterizer]"
        "RS" --> "FS[Fragment Shader]"
        "FS" --> "FB[Framebuffer Output]"
    end
    subgraph "ComputePipeline"
        direction LR
        "CS[Compute Shader]"
    end
```

#### Mesh Shading Pipeline

```mermaid
flowchart LR
    subgraph "MeshShadingPipeline"
        direction LR
        "TS[Task Shader]" --> "MS[Mesh Shader]"
        "MS" --> "RS[Rasterizer]"
        "RS" --> "FS[Fragment Shader]"
        "FS" --> "FB[Framebuffer Output]"
    end
    subgraph "ComputePipeline"
        direction LR
        "CS[Compute Shader]"
    end
```

Sources: [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.cpp:893-947](), [qrenderdoc/Windows/PipelineState/D3D12PipelineStateViewer.cpp:434-435](), [qrenderdoc/Windows/PipelineState/D3D11PipelineStateViewer.cpp:383-419](), [qrenderdoc/Windows/PipelineState/GLPipelineStateViewer.cpp:383-409]()

## User Interface Structure

The Pipeline State Viewer UI is divided into logical sections, each corresponding to a major aspect of the pipeline state. The structure is consistent across APIs, with adaptations for API-specific features.

### UI Component Mapping to Code

```mermaid
flowchart TD
    "PipelineStateViewer"["PipelineStateViewer (qrenderdoc/Windows/PipelineState/PipelineStateViewer.cpp)"]
    "PipelineStateViewer" --> "pipeFlow[Pipeline Flow Visualization (pipeFlow)]"
    "PipelineStateViewer" --> "stagesTabs[QTabWidget stagesTabs]"
    "PipelineStateViewer" --> "shaderSections[Shader Sections]"
    "PipelineStateViewer" --> "resourceBindings[Resource Bindings]"
    "PipelineStateViewer" --> "stateDisplays[State Configuration]"

    "shaderSections" --> "VS[Vertex Shader]"
    "shaderSections" --> "PS[Pixel/Fragment Shader]"
    "shaderSections" --> "CS[Compute Shader]"
    "shaderSections" --> "OtherShaders[Other Shader Stages]"

    "resourceBindings" --> "VertexBuffers[Vertex Buffers/Attributes]"
    "resourceBindings" --> "Textures[Textures/Images]"
    "resourceBindings" --> "CBuffers[Constant/Uniform Buffers]"
    "resourceBindings" --> "Samplers[Samplers]"
    "resourceBindings" --> "RWResources[Read/Write Resources]"

    "stateDisplays" --> "InputAssembly[Input Assembly]"
    "stateDisplays" --> "Rasterizer[Rasterizer Settings]"
    "stateDisplays" --> "BlendState[Blend State]"
    "stateDisplays" --> "DepthStencil[Depth/Stencil State]"
    "stateDisplays" --> "Framebuffer[Framebuffer Configuration]"
```

Sources: [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.cpp:139-491](), [qrenderdoc/Windows/PipelineState/D3D12PipelineStateViewer.cpp:107-399](), [qrenderdoc/Windows/PipelineState/D3D11PipelineStateViewer.cpp:107-471](), [qrenderdoc/Windows/PipelineState/GLPipelineStateViewer.cpp:97-452]()

### Common UI Elements

All API-specific viewers implement the following UI elements:

- **Pipeline flow visualization**: Interactive diagram of pipeline stages (`pipeFlow` widget) [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.ui:176-182]()
- **Shader displays**: Per-stage shader code, metadata, and control buttons (view, edit, save) [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.cpp:150-188]()
- **Resource binding tables**: Per-stage tables for textures, buffers, samplers, etc. using `RDTreeWidget` [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.cpp:195-207]()
- **State configuration panels**: Fixed-function state (input assembly, rasterizer, blend, depth/stencil, framebuffer)

Sources: [qrenderdoc/Windows/PipelineState/PipelineStateViewer.cpp:183-267](), [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.cpp:139-491](), [qrenderdoc/Windows/PipelineState/D3D12PipelineStateViewer.cpp:107-399](), [qrenderdoc/Windows/PipelineState/D3D11PipelineStateViewer.cpp:107-471](), [qrenderdoc/Windows/PipelineState/GLPipelineStateViewer.cpp:97-452]()

## Shader State Display

For each pipeline stage, the viewer displays:

- Shader metadata (entry point, resource usage, reflection info)
- Shader source code and controls (view, edit, save, debug)
- Bound resources (textures, buffers, samplers)
- Constant/uniform buffer bindings
- API-specific descriptor sets or root signatures

#### Shader Stage UI Mapping

```mermaid
flowchart TD
    subgraph "ShaderStageDisplay"
        "ShaderLabel[Shader Name/Info (RDLabel)]"
        "Buttons[View/Edit/Save/Debug (QToolButton)]"
        "Resources[Resources Table (RDTreeWidget)]"
        "CBuffers[Constant Buffers Table (RDTreeWidget)]"
        "DescriptorSets[Descriptor Sets/Root Signatures (RDTreeWidget)]"
        "ShaderLabel" --- "Buttons"
        "ShaderLabel" --> "Resources"
        "ShaderLabel" --> "CBuffers"
        "ShaderLabel" --> "DescriptorSets"
    end
```

Sources: [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.cpp:116-177](), [qrenderdoc/Windows/PipelineState/D3D12PipelineStateViewer.cpp:108-159](), [qrenderdoc/Windows/PipelineState/D3D11PipelineStateViewer.cpp:87-125](), [qrenderdoc/Windows/PipelineState/GLPipelineStateViewer.cpp:91-134]()

## Event Handling and State Updates

The Pipeline State Viewer updates in response to:

- **Capture loaded**: Instantiates the correct API-specific viewer [qrenderdoc/Windows/PipelineState/PipelineStateViewer.cpp:228-235]()
- **Event changed**: Updates all pipeline state for the current event [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.cpp:63-64]()
- **Pipeline stage selected**: Shows details for the selected stage [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.cpp:65-66]()
- **User interaction**: Handles resource clicks, shader view/edit, etc.

### Event Handling Sequence

```mermaid
sequenceDiagram
    participant "UI"
    participant "PipelineStateViewer"
    participant "APIViewer"
    participant "ReplaySystem"
    "UI"->>"PipelineStateViewer": OnEventChanged(eventId)
    "PipelineStateViewer"->>"APIViewer": OnEventChanged(eventId)
    "APIViewer"->>"ReplaySystem": GetPipelineState()
    "ReplaySystem"-->>"APIViewer": Pipeline State Data
    "APIViewer"->>"APIViewer": setState()
    "APIViewer"-->>"UI": Update UI Components
```

Sources: [qrenderdoc/Windows/PipelineState/PipelineStateViewer.cpp:274-289](), [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.cpp:570-573](), [qrenderdoc/Windows/PipelineState/D3D12PipelineStateViewer.cpp:508-557](), [qrenderdoc/Windows/PipelineState/D3D11PipelineStateViewer.cpp:492-519]()

## Resource Inspection and Detail Views

The viewer highlights and provides tooltips for resource views that differ from the underlying resource. This is implemented via the `setViewDetails` overloads.

*   **Vulkan**: Handles combined samplers and multi-sampled render-to-single-sampled attachments. [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.cpp:44-61]()
*   **D3D12**: Inspects Root Signatures and Descriptor Heaps. [qrenderdoc/Windows/PipelineState/D3D12PipelineStateViewer.cpp:191-193]()
*   **Common Tooltip**: `RDPreviewTooltip` provides thumbnails for resources when hovering over bindings in the tables. [qrenderdoc/Windows/PipelineState/PipelineStateViewer.cpp:85-123]()

### Export and Debugging Features

*   **HTML Export**: All API viewers can export the current pipeline state to a self-contained HTML file. [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.cpp:96-97]()
*   **Compute Shader Debugging**: Viewers provide a `ComputeDebugSelector` for choosing thread groups/threads to debug. [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.cpp:145]()
*   **Vulkan Fossilize Export**: The Vulkan viewer supports export to Fossilize database for pipeline/shader analysis. [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.cpp:97]()

Sources: [qrenderdoc/Windows/PipelineState/PipelineStateViewer.cpp:85-123](), [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.cpp:44-61](), [qrenderdoc/Windows/PipelineState/VulkanPipelineStateViewer.cpp:145]()

## Summary

The Pipeline State Viewer is a comprehensive tool for inspecting and debugging graphics pipeline state. It leverages a common `PipeState` abstraction to provide high-level consistency while maintaining dedicated API-specific viewers for detailed low-level inspection of Vulkan, D3D12, D3D11, and OpenGL captures.

---

# Page: Pixel History View

# Pixel History View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qrenderdoc/Widgets/PipelineFlowChart.cpp](qrenderdoc/Widgets/PipelineFlowChart.cpp)
- [qrenderdoc/Windows/Dialogs/VirtualFileDialog.cpp](qrenderdoc/Windows/Dialogs/VirtualFileDialog.cpp)
- [qrenderdoc/Windows/Dialogs/VirtualFileDialog.h](qrenderdoc/Windows/Dialogs/VirtualFileDialog.h)
- [qrenderdoc/Windows/LogView.cpp](qrenderdoc/Windows/LogView.cpp)
- [qrenderdoc/Windows/LogView.h](qrenderdoc/Windows/LogView.h)
- [qrenderdoc/Windows/PixelHistoryView.cpp](qrenderdoc/Windows/PixelHistoryView.cpp)
- [qrenderdoc/Windows/PixelHistoryView.h](qrenderdoc/Windows/PixelHistoryView.h)
- [qrenderdoc/Windows/StatisticsViewer.cpp](qrenderdoc/Windows/StatisticsViewer.cpp)
- [qrenderdoc/Windows/TimelineBar.cpp](qrenderdoc/Windows/TimelineBar.cpp)
- [qrenderdoc/Windows/TimelineBar.h](qrenderdoc/Windows/TimelineBar.h)
- [renderdoc/data/glsl/depth_copy.frag](renderdoc/data/glsl/depth_copy.frag)
- [renderdoc/data/glsl/depth_copyms.frag](renderdoc/data/glsl/depth_copyms.frag)
- [renderdoc/data/hlsl/d3d12_pixelhistory.hlsl](renderdoc/data/hlsl/d3d12_pixelhistory.hlsl)
- [renderdoc/data/hlsl/depth_copy.hlsl](renderdoc/data/hlsl/depth_copy.hlsl)
- [renderdoc/data/hlsl/pixelhistory.hlsl](renderdoc/data/hlsl/pixelhistory.hlsl)
- [renderdoc/driver/d3d11/d3d11_debug.cpp](renderdoc/driver/d3d11/d3d11_debug.cpp)
- [renderdoc/driver/d3d11/d3d11_debug.h](renderdoc/driver/d3d11/d3d11_debug.h)
- [renderdoc/driver/d3d11/d3d11_overlay.cpp](renderdoc/driver/d3d11/d3d11_overlay.cpp)
- [renderdoc/driver/d3d11/d3d11_pixelhistory.cpp](renderdoc/driver/d3d11/d3d11_pixelhistory.cpp)
- [renderdoc/driver/d3d12/d3d12_debug.cpp](renderdoc/driver/d3d12/d3d12_debug.cpp)
- [renderdoc/driver/d3d12/d3d12_debug.h](renderdoc/driver/d3d12/d3d12_debug.h)
- [renderdoc/driver/d3d12/d3d12_overlay.cpp](renderdoc/driver/d3d12/d3d12_overlay.cpp)
- [renderdoc/driver/d3d12/d3d12_pixelhistory.cpp](renderdoc/driver/d3d12/d3d12_pixelhistory.cpp)
- [renderdoc/driver/d3d12/d3d12_state.cpp](renderdoc/driver/d3d12/d3d12_state.cpp)
- [renderdoc/driver/d3d12/d3d12_state.h](renderdoc/driver/d3d12/d3d12_state.h)
- [renderdoc/driver/gl/gl_outputwindow.cpp](renderdoc/driver/gl/gl_outputwindow.cpp)
- [renderdoc/driver/gl/gl_overlay.cpp](renderdoc/driver/gl/gl_overlay.cpp)
- [renderdoc/driver/vulkan/vk_debug.h](renderdoc/driver/vulkan/vk_debug.h)
- [renderdoc/driver/vulkan/vk_pixelhistory.cpp](renderdoc/driver/vulkan/vk_pixelhistory.cpp)

</details>



## Purpose and Scope

This document describes the **Pixel History View** in RenderDoc: its purpose, architecture, and integration with the core replay system across Vulkan, D3D12, D3D11, and OpenGL. The Pixel History View is a technical diagnostic tool that allows users to inspect every rendering event that touched a specific pixel, including detailed per-fragment test results and shader outputs.

This page focuses on the **UI layer** and the **high-level implementation** of the pixel history algorithms within the drivers.

---

## Overview

The Pixel History View is implemented as a Qt-based widget (`PixelHistoryView`) that displays a hierarchical list of `PixelModification` structures. Each entry represents a draw call, copy, or clear operation that affected the target pixel. For draw calls, it can expand to show individual fragments.

### Implementation Files
- **UI:** `qrenderdoc/Windows/PixelHistoryView.cpp` [qrenderdoc/Windows/PixelHistoryView.cpp:25-33](), `qrenderdoc/Windows/PixelHistoryView.h` [qrenderdoc/Windows/PixelHistoryView.h:25-30]()
- **Vulkan Driver:** `renderdoc/driver/vulkan/vk_pixelhistory.cpp` [renderdoc/driver/vulkan/vk_pixelhistory.cpp:25-100]()
- **D3D12 Driver:** `renderdoc/driver/d3d12/d3d12_pixelhistory.cpp` [renderdoc/driver/d3d12/d3d12_pixelhistory.cpp:28-82]()
- **D3D11 Driver:** `renderdoc/driver/d3d11/d3d11_pixelhistory.cpp` [renderdoc/driver/d3d11/d3d11_pixelhistory.cpp:38-132]()

---

## Driver Implementation Logic

The pixel history system across all drivers follows a multi-pass replay algorithm to extract fragment-level data without requiring a full software rasterizer.

### Algorithm Phases

1.  **Occlusion Pass:** Replays all events with a modified pipeline (tests disabled, fixed color shader) using an occlusion query to identify events that rasterized to the target pixel [renderdoc/driver/vulkan/vk_pixelhistory.cpp:32-41]() [renderdoc/driver/d3d12/d3d12_pixelhistory.cpp:35-45]().
2.  **Color and Stencil Pass:** Retrieves color/depth values before and after each event. Uses stencil increments to count the number of fragments generated by each event, both with and without shader discards [renderdoc/driver/vulkan/vk_pixelhistory.cpp:43-53]() [renderdoc/driver/d3d11/d3d11_pixelhistory.cpp:65-68]().
3.  **Tests Failed Pass:** Replays draw events multiple times with occlusion queries, selectively enabling pipeline tests (culling, depth, stencil) to determine exactly which test caused a fragment rejection [renderdoc/driver/vulkan/vk_pixelhistory.cpp:55-60]() [renderdoc/driver/d3d12/d3d12_pixelhistory.cpp:55-59]().
4.  **Per-Fragment Pass:** For events with multiple fragments, the draw is replayed while using the stencil reference to isolate a single fragment. It extracts Primitive ID, shader output (blending off), and post-modification values (blending on) [renderdoc/driver/vulkan/vk_pixelhistory.cpp:64-73]() [renderdoc/driver/d3d12/d3d12_pixelhistory.cpp:64-72]().
5.  **Discarded Fragments Pass:** Specifically identifies which fragments were discarded via `discard` or `clip()` instructions in the shader [renderdoc/driver/vulkan/vk_pixelhistory.cpp:74-81]().

### Diagram: Driver-Level Data Flow (Vulkan/D3D12)

```mermaid
flowchart TD
    subgraph "Driver Implementation Space"
        Occlusion["VulkanOcclusionCallback / D3D12OcclusionCallback"]
        ColorStencil["VulkanColorAndStencilCallback / D3D12ColorAndStencilCallback"]
        TestsFailed["TestsFailedCallback / D3D12TestsFailedCallback"]
        PerFrag["VulkanPixelHistoryPerFragmentCallback / D3D12PixelHistoryPerFragmentCallback"]
    end

    Events["Input: List of Events"] --> Occlusion
    Occlusion -->|"Filter non-occluded"| ColorStencil
    ColorStencil -->|"Count Fragments"| TestsFailed
    TestsFailed -->|"Identify Test Failures"| PerFrag
    PerFrag --> Output["Output: rdcarray<PixelModification>"]
```
**Sources:**
- [renderdoc/driver/vulkan/vk_pixelhistory.cpp:26-83]()
- [renderdoc/driver/d3d12/d3d12_pixelhistory.cpp:29-82]()

---

## UI Architecture

The UI uses a Model-View-Controller pattern via `PixelHistoryItemModel` to bridge the raw replay data to the Qt tree view.

### Key UI Components
- **PixelHistoryView:** The main window widget [qrenderdoc/Windows/PixelHistoryView.h:38-40]().
- **PixelHistoryItemModel:** An implementation of `QAbstractItemModel` that parses `PixelModification` arrays [qrenderdoc/Windows/PixelHistoryView.cpp:42-47]().
- **EventTag:** A internal structure used to map UI rows back to specific `eventId` and `primitive` indices [qrenderdoc/Windows/PixelHistoryView.cpp:34-38]().

### Diagram: UI Entity Association

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        PHV["PixelHistoryView (Widget)"]
        PHIM["PixelHistoryItemModel (Model)"]
        PM["PixelModification (Data Struct)"]
        CC["CaptureContext (Controller)"]
    end

    subgraph "Natural Language Concepts"
        History["'Pixel History List'"]
        Event["'Rendering Event'"]
        Frag["'Fragment Detail'"]
    end

    PHV -- "displays" --> History
    PHIM -- "manages" --> PM
    PM -- "represents" --> Event
    PM -- "contains" --> Frag
    CC -- "fetches data for" --> PHV
```
**Sources:**
- [qrenderdoc/Windows/PixelHistoryView.cpp:42-83]()
- [qrenderdoc/Windows/PixelHistoryView.h:38-83]()

---

## Data Structures and Resources

### Resource Management
Drivers maintain dedicated resources for pixel history operations to avoid corrupting the original capture state:
- **Vulkan:** `PixelHistoryResources` handles the offscreen color/depth images used during replay [renderdoc/driver/vulkan/vk_debug.h:113-118]().
- **D3D12:** `D3D12PixelHistoryResources` manages `colorImage`, `dsImage`, and `dstBuffer` for readbacks [renderdoc/driver/d3d12/d3d12_pixelhistory.cpp:121-131]().
- **Descriptor Slots:** D3D12 uses fixed slots in the debug manager's heaps (e.g., `FIRST_PIXELHISTORY_SRV`, `PIXEL_HISTORY_TYPED_RTV`) [renderdoc/driver/d3d12/d3d12_debug.h:94-116]().

### PixelModification Structure
The core data structure returned by the replay driver includes:
- `preMod` / `postMod`: The state of the pixel before and after the event [qrenderdoc/Windows/PixelHistoryView.cpp:52-62]().
- `shaderOut`: The raw output of the fragment shader [qrenderdoc/Windows/PixelHistoryView.cpp:191]().
- `directShaderWrite`: Indicates if the write was via a UAV/Storage image rather than the ROP [qrenderdoc/Windows/PixelHistoryView.cpp:231]().

---

## Integration with Replay Drivers

The Pixel History functionality is exposed through the `IReplayDriver` interface. When a user selects a pixel in the Texture Viewer, the `CaptureContext` triggers the history collection.

| API | Entry Point Function | Debug Manager Role |
| :--- | :--- | :--- |
| **Vulkan** | `VulkanReplay::GetPixelHistory` | `VulkanDebugManager` manages temporary pipelines and `PatchFixedColShader` [renderdoc/driver/vulkan/vk_debug.h:108-115](). |
| **D3D12** | `D3D12Replay::GetPixelHistory` | `D3D12DebugManager` provides CPU/GPU handles for the history RTVs/DSVs [renderdoc/driver/d3d12/d3d12_debug.h:201-209](). |
| **D3D11** | `D3D11Replay::GetPixelHistory` | `D3D11DebugManager` provides common shaders like `CopyMSToArrayPS` [renderdoc/driver/d3d11/d3d11_debug.cpp:159-176](). |

**Sources:**
- [renderdoc/driver/vulkan/vk_debug.h:108-118]()
- [renderdoc/driver/d3d12/d3d12_debug.h:94-116]()
- [renderdoc/driver/d3d11/d3d11_debug.cpp:159-176]()
- [qrenderdoc/Windows/PixelHistoryView.cpp:42-83]()

---

# Page: Build System and Development

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/install-vs-components.py](.github/workflows/install-vs-components.py)
- [CMakeLists.txt](CMakeLists.txt)
- [docs/CONTRIBUTING/Preparing-Commits.md](docs/CONTRIBUTING/Preparing-Commits.md)
- [qrenderdoc/CMakeLists.txt](qrenderdoc/CMakeLists.txt)
- [qrenderdoc/Code/pyrenderdoc/CMakeLists.txt](qrenderdoc/Code/pyrenderdoc/CMakeLists.txt)
- [renderdoc/CMakeLists.txt](renderdoc/CMakeLists.txt)
- [renderdoc/api/replay/apidefs.h](renderdoc/api/replay/apidefs.h)
- [renderdoc/common/globalconfig.h](renderdoc/common/globalconfig.h)
- [renderdoc/data/embedded_files.h](renderdoc/data/embedded_files.h)
- [renderdoc/data/glsl/pixelhistory_mscopy.comp](renderdoc/data/glsl/pixelhistory_mscopy.comp)
- [renderdoc/data/glsl/pixelhistory_mscopy_depth.comp](renderdoc/data/glsl/pixelhistory_mscopy_depth.comp)
- [renderdoc/data/glsl/pixelhistory_primid.frag](renderdoc/data/glsl/pixelhistory_primid.frag)
- [renderdoc/data/renderdoc.rc](renderdoc/data/renderdoc.rc)
- [renderdoc/data/resource.h](renderdoc/data/resource.h)
- [renderdoc/driver/gl/gl_pixelhistory.cpp](renderdoc/driver/gl/gl_pixelhistory.cpp)
- [renderdoc/driver/ihv/nv/official/PerfSDK/redist/include/linux-desktop-x64/nvperf_host_impl.h](renderdoc/driver/ihv/nv/official/PerfSDK/redist/include/linux-desktop-x64/nvperf_host_impl.h)
- [renderdoc/driver/shaders/spirv/CMakeLists.txt](renderdoc/driver/shaders/spirv/CMakeLists.txt)
- [renderdoc/driver/shaders/spirv/renderdoc_spirv.vcxproj](renderdoc/driver/shaders/spirv/renderdoc_spirv.vcxproj)
- [renderdoc/driver/shaders/spirv/renderdoc_spirv.vcxproj.filters](renderdoc/driver/shaders/spirv/renderdoc_spirv.vcxproj.filters)
- [renderdoc/driver/vulkan/vk_shader_cache.cpp](renderdoc/driver/vulkan/vk_shader_cache.cpp)
- [renderdoc/driver/vulkan/vk_shader_cache.h](renderdoc/driver/vulkan/vk_shader_cache.h)
- [renderdoc/renderdoc.vcxproj](renderdoc/renderdoc.vcxproj)
- [renderdoc/renderdoc.vcxproj.filters](renderdoc/renderdoc.vcxproj.filters)
- [renderdoccmd/CMakeLists.txt](renderdoccmd/CMakeLists.txt)
- [util/LINUX_DIST_README](util/LINUX_DIST_README)
- [util/buildscripts/build.sh](util/buildscripts/build.sh)
- [util/buildscripts/scripts/compile.sh](util/buildscripts/scripts/compile.sh)
- [util/buildscripts/scripts/compile_docker.sh](util/buildscripts/scripts/compile_docker.sh)
- [util/buildscripts/scripts/compile_linux.sh](util/buildscripts/scripts/compile_linux.sh)
- [util/buildscripts/scripts/compile_win32.sh](util/buildscripts/scripts/compile_win32.sh)
- [util/buildscripts/scripts/docker/prepare.sh](util/buildscripts/scripts/docker/prepare.sh)
- [util/buildscripts/scripts/make_package.sh](util/buildscripts/scripts/make_package.sh)
- [util/buildscripts/scripts/make_package_linux.sh](util/buildscripts/scripts/make_package_linux.sh)
- [util/buildscripts/scripts/make_package_win32.sh](util/buildscripts/scripts/make_package_win32.sh)
- [util/buildscripts/scripts/prepare_symbols.sh](util/buildscripts/scripts/prepare_symbols.sh)
- [util/buildscripts/scripts/sign.sh](util/buildscripts/scripts/sign.sh)
- [util/buildscripts/scripts/sign_files.sh](util/buildscripts/scripts/sign_files.sh)
- [util/clang_format_all.sh](util/clang_format_all.sh)
- [util/clangformat/README.md](util/clangformat/README.md)
- [util/clangformat/build.sh](util/clangformat/build.sh)
- [util/clangformat/clang-format-15.0](util/clangformat/clang-format-15.0)
- [util/clangformat/clang-format-15.0.exe](util/clangformat/clang-format-15.0.exe)

</details>



This page documents RenderDoc's build system, project organization, and development/testing infrastructure. It covers how the build system is structured, how different components map to code entities, and how to build and test RenderDoc across supported platforms.

## Build System Overview

RenderDoc uses a cross-platform build system with the following features:

- CMake-based build system for all major platforms (Windows, Linux, macOS, Android).
- Visual Studio project files for native Windows development [renderdoc/renderdoc.vcxproj:1-27]().
- Platform-specific configuration and source selection.
- Modular build targets for core, UI, CLI, and test/demo applications.

### Diagram: Build System to Code Entities Mapping

```mermaid
flowchart TD
    subgraph "BuildSystems"
        CMAKE["CMakeLists.txt"]
        VS["renderdoc.sln / .vcxproj"]
    end

    subgraph "CodeEntities"
        RENDERDOC_LIB["renderdoc.dll / .so (Core library)"]
        QRENDERDOC_EXE["qrenderdoc (Qt UI executable)"]
        RENDERDOCCMD_EXE["renderdoccmd (CLI tool)"]
    end

    CMAKE -- "add_library(renderdoc ...)" --> RENDERDOC_LIB
    CMAKE -- "add_executable(renderdoccmd ...)" --> RENDERDOCCMD_EXE
    
    VS -- "Project: renderdoc" --> RENDERDOC_LIB
    VS -- "Project: qrenderdoc" --> QRENDERDOC_EXE
    VS -- "Project: renderdoccmd" --> RENDERDOCCMD_EXE
```

Sources: [CMakeLists.txt:1-112](), [renderdoc/CMakeLists.txt:1-100](), [renderdoc/renderdoc.vcxproj:21-34](), [renderdoccmd/CMakeLists.txt:73-87]()

## Main Components and Code Structure

RenderDoc is organized into several main components, each with a corresponding build target and code location.

| Component         | Build Target      | Code Location(s)                | Description                                 |
|-------------------|------------------|---------------------------------|---------------------------------------------|
| Core Library      | `renderdoc`      | `renderdoc/`                    | Capture and replay core functionality [renderdoc/CMakeLists.txt:101-248]() |
| Qt GUI            | `qrenderdoc`     | `qrenderdoc/`                   | Qt-based graphical user interface [qrenderdoc/CMakeLists.txt:17-35]() |
| Command-line Tool | `renderdoccmd`   | `renderdoccmd/`                 | CLI tool for capture, replay, and server [renderdoccmd/CMakeLists.txt:1-5]() |
| SPIR-V Processor  | `rdoc_spirv`     | `renderdoc/driver/shaders/spirv/` | SPIR-V parsing and editing library [renderdoc/driver/shaders/spirv/CMakeLists.txt:155-157]() |

Sources: [renderdoc/CMakeLists.txt:101-248](), [qrenderdoc/CMakeLists.txt:1-35](), [renderdoccmd/CMakeLists.txt:1-5](), [renderdoc/driver/shaders/spirv/CMakeLists.txt:155-157]()

## CMake Build System

CMake is the primary build system, supporting Windows, Linux, macOS, and Android. It handles versioning via git hashes [CMakeLists.txt:159-164]() and manages complex platform-specific dependencies.

### Build Configuration Options

CMake options control which APIs, components, and features are enabled.

#### Diagram: CMake Options and Code Entities

```mermaid
graph TD
    "ENABLE_VULKAN"["ENABLE_VULKAN"] --> "renderdoc/driver/vulkan/"
    "ENABLE_GL"["ENABLE_GL"] --> "renderdoc/driver/gl/"
    "ENABLE_METAL"["ENABLE_METAL"] --> "renderdoc/driver/metal/"
    "ENABLE_QRENDERDOC"["ENABLE_QRENDERDOC"] --> "qrenderdoc/"
    "BUILD_ANDROID"["BUILD_ANDROID"] --> "renderdoc/android/"
    "INTERNAL_SELF_CAPTURE"["INTERNAL_SELF_CAPTURE"] --> "RDOC_SELFCAPTURE_LIMITEDAPI"
```

Sources: [CMakeLists.txt:21-89](), [CMakeLists.txt:110-116](), [renderdoc/CMakeLists.txt:36-44](), [qrenderdoc/CMakeLists.txt:76-90]()

For details, see [CMake Build Configuration](#6.1).

## Windows Development with Visual Studio

On Windows, RenderDoc provides a `renderdoc.sln` solution [renderdoccmd/CMakeLists.txt:207](). The core library is defined in `renderdoc.vcxproj` [renderdoc/renderdoc.vcxproj:23](), which includes configurations for `Development` and `Release` [renderdoc/renderdoc.vcxproj:4-20]().

### Visual Studio Configuration
- **Configurations**: `Development` (Debug) and `Release` [renderdoc/renderdoc.vcxproj:4-20]().
- **Platforms**: `Win32` (x86) and `x64` [renderdoc/renderdoc.vcxproj:50-54]().
- **Resources**: Windows `.rc` files handle versioning and embedded shader resources [renderdoc/data/renderdoc.rc:69-94]().

Sources: [renderdoc/renderdoc.vcxproj:1-105](), [renderdoc/data/renderdoc.rc:1-122]()

## CI/CD and Automation

RenderDoc uses GitHub Actions for continuous integration, covering multiple operating systems and compilers.

| Job Name | Platforms / Compilers | Purpose |
|----------|-----------------------|---------|
| `commit-msg` | Ubuntu | Validates commit message length and format [.github/workflows/ci.yml:17-44]() |
| `clang-format` | Ubuntu | Ensures code style compliance via `clang_format_all.sh` [.github/workflows/ci.yml:64-85]() |
| `windows` | VS2015, VS2022 | Builds x86/x64 and runs core unit tests [.github/workflows/ci.yml:131-215]() |
| `linux` | GCC, Clang | Builds with Qt5/Qt6 and runs unit tests [.github/workflows/ci.yml:230-245]() |

Sources: [.github/workflows/ci.yml:1-245](), [util/clang_format_all.sh:1-20]()

## Testing and Python API

RenderDoc includes several layers of testing:
1.  **Unit Tests**: Integrated into the core library and executed via `renderdoccmd test unit` [.github/workflows/ci.yml:212-214]().
2.  **Graphics API Tests**: A dedicated framework for verifying driver behavior across Vulkan, D3D, and GL.
3.  **Python API**: RenderDoc exposes a comprehensive Python API for automation and scripting, which is used by the `rdtest` harness.

For details, see [Testing Framework](#6.2).

## Build Dependencies

- **Embedded Resources**: Shaders (GLSL/HLSL) and other data files are embedded into the binary using a custom system [renderdoc/data/renderdoc.rc:105-122]().
- **3rd Party**: Libraries like `lz4`, `zstd`, `pugixml`, and `glslang` are bundled in the `3rdparty/` directory [renderdoc/CMakeLists.txt:224-248]().
- **Qt**: The UI requires Qt (>= 5.6) [qrenderdoc/CMakeLists.txt:29-33]().

Sources: [renderdoc/data/renderdoc.rc:105-181](), [renderdoc/CMakeLists.txt:224-248](), [qrenderdoc/CMakeLists.txt:29-33]()

---

# Page: CMake Build Configuration

# CMake Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [qrenderdoc/CMakeLists.txt](qrenderdoc/CMakeLists.txt)
- [qrenderdoc/Code/Resources.h](qrenderdoc/Code/Resources.h)
- [qrenderdoc/Code/pyrenderdoc/CMakeLists.txt](qrenderdoc/Code/pyrenderdoc/CMakeLists.txt)
- [qrenderdoc/Code/pyrenderdoc/pyrenderdoc_module.vcxproj](qrenderdoc/Code/pyrenderdoc/pyrenderdoc_module.vcxproj)
- [qrenderdoc/Code/pyrenderdoc/qrenderdoc_module.vcxproj](qrenderdoc/Code/pyrenderdoc/qrenderdoc_module.vcxproj)
- [qrenderdoc/Resources/resources.qrc](qrenderdoc/Resources/resources.qrc)
- [qrenderdoc/Windows/Dialogs/CrashDialog.cpp](qrenderdoc/Windows/Dialogs/CrashDialog.cpp)
- [qrenderdoc/Windows/Dialogs/CrashDialog.h](qrenderdoc/Windows/Dialogs/CrashDialog.h)
- [qrenderdoc/Windows/Dialogs/PerformanceCounterSelection.cpp](qrenderdoc/Windows/Dialogs/PerformanceCounterSelection.cpp)
- [qrenderdoc/Windows/Dialogs/PerformanceCounterSelection.h](qrenderdoc/Windows/Dialogs/PerformanceCounterSelection.h)
- [qrenderdoc/qrenderdoc.pro](qrenderdoc/qrenderdoc.pro)
- [qrenderdoc/qrenderdoc_local.vcxproj](qrenderdoc/qrenderdoc_local.vcxproj)
- [qrenderdoc/qrenderdoc_local.vcxproj.filters](qrenderdoc/qrenderdoc_local.vcxproj.filters)
- [renderdoc/CMakeLists.txt](renderdoc/CMakeLists.txt)
- [renderdoc/api/replay/apidefs.h](renderdoc/api/replay/apidefs.h)
- [renderdoc/common/globalconfig.h](renderdoc/common/globalconfig.h)
- [renderdoc/data/embedded_files.h](renderdoc/data/embedded_files.h)
- [renderdoc/data/glsl/pixelhistory_mscopy.comp](renderdoc/data/glsl/pixelhistory_mscopy.comp)
- [renderdoc/data/glsl/pixelhistory_mscopy_depth.comp](renderdoc/data/glsl/pixelhistory_mscopy_depth.comp)
- [renderdoc/data/glsl/pixelhistory_primid.frag](renderdoc/data/glsl/pixelhistory_primid.frag)
- [renderdoc/data/renderdoc.rc](renderdoc/data/renderdoc.rc)
- [renderdoc/data/resource.h](renderdoc/data/resource.h)
- [renderdoc/driver/gl/gl_pixelhistory.cpp](renderdoc/driver/gl/gl_pixelhistory.cpp)
- [renderdoc/driver/ihv/nv/official/PerfSDK/redist/include/linux-desktop-x64/nvperf_host_impl.h](renderdoc/driver/ihv/nv/official/PerfSDK/redist/include/linux-desktop-x64/nvperf_host_impl.h)
- [renderdoc/driver/shaders/spirv/CMakeLists.txt](renderdoc/driver/shaders/spirv/CMakeLists.txt)
- [renderdoc/driver/shaders/spirv/renderdoc_spirv.vcxproj](renderdoc/driver/shaders/spirv/renderdoc_spirv.vcxproj)
- [renderdoc/driver/shaders/spirv/renderdoc_spirv.vcxproj.filters](renderdoc/driver/shaders/spirv/renderdoc_spirv.vcxproj.filters)
- [renderdoc/driver/vulkan/vk_shader_cache.cpp](renderdoc/driver/vulkan/vk_shader_cache.cpp)
- [renderdoc/driver/vulkan/vk_shader_cache.h](renderdoc/driver/vulkan/vk_shader_cache.h)
- [renderdoc/renderdoc.vcxproj](renderdoc/renderdoc.vcxproj)
- [renderdoc/renderdoc.vcxproj.filters](renderdoc/renderdoc.vcxproj.filters)
- [renderdoccmd/CMakeLists.txt](renderdoccmd/CMakeLists.txt)
- [util/LINUX_DIST_README](util/LINUX_DIST_README)
- [util/buildscripts/build.sh](util/buildscripts/build.sh)
- [util/buildscripts/scripts/compile.sh](util/buildscripts/scripts/compile.sh)
- [util/buildscripts/scripts/compile_docker.sh](util/buildscripts/scripts/compile_docker.sh)
- [util/buildscripts/scripts/compile_linux.sh](util/buildscripts/scripts/compile_linux.sh)
- [util/buildscripts/scripts/compile_win32.sh](util/buildscripts/scripts/compile_win32.sh)
- [util/buildscripts/scripts/docker/prepare.sh](util/buildscripts/scripts/docker/prepare.sh)
- [util/buildscripts/scripts/make_package.sh](util/buildscripts/scripts/make_package.sh)
- [util/buildscripts/scripts/make_package_linux.sh](util/buildscripts/scripts/make_package_linux.sh)
- [util/buildscripts/scripts/make_package_win32.sh](util/buildscripts/scripts/make_package_win32.sh)
- [util/buildscripts/scripts/prepare_symbols.sh](util/buildscripts/scripts/prepare_symbols.sh)
- [util/buildscripts/scripts/sign.sh](util/buildscripts/scripts/sign.sh)
- [util/buildscripts/scripts/sign_files.sh](util/buildscripts/scripts/sign_files.sh)
- [util/installer/Installer32.wxs](util/installer/Installer32.wxs)
- [util/installer/Installer64.wxs](util/installer/Installer64.wxs)

</details>



This page documents the CMake and Visual Studio build configuration for RenderDoc. It details the project structure, how platform-specific logic is handled, the management of embedded resources, and the scripts used for packaging and installers.

## Overview

RenderDoc utilizes a dual-build system approach. For Windows development, native Visual Studio solution and project files are maintained. For Linux, macOS, and Android, a CMake-based build system is the primary configuration method. Both systems are designed to manage RenderDoc's modular architecture, where the core library integrates multiple graphics API drivers and platform-specific hooks.

### Diagram: Build System and Code Entities

The following diagram maps the build configuration files to the logical code entities they define.

```mermaid
graph TD
    subgraph "Visual Studio (Windows)"
        "renderdoc.sln"["renderdoc.sln"]
        "renderdoc.vcxproj"["renderdoc/renderdoc.vcxproj"]
        "qrenderdoc_local.vcxproj"["qrenderdoc/qrenderdoc_local.vcxproj"]
        "renderdoc_spirv.vcxproj"["renderdoc/driver/shaders/spirv/renderdoc_spirv.vcxproj"]
    end

    subgraph "CMake (Linux/macOS/Android)"
        "RootCMake"["CMakeLists.txt (Root)"]
        "CoreCMake"["renderdoc/CMakeLists.txt"]
        "UICMake"["qrenderdoc/CMakeLists.txt"]
        "SpirvCMake"["renderdoc/driver/shaders/spirv/CMakeLists.txt"]
    end

    subgraph "Code Entities"
        "librenderdoc"["renderdoc.dll / librenderdoc.so"]
        "qrenderdoc_bin"["qrenderdoc.exe / qrenderdoc"]
        "rdoc_spirv"["rdoc_spirv (Object Library)"]
    end

    "renderdoc.vcxproj" --> "librenderdoc"
    "CoreCMake" --> "librenderdoc"
    "qrenderdoc_local.vcxproj" --> "qrenderdoc_bin"
    "UICMake" --> "qrenderdoc_bin"
    "renderdoc_spirv.vcxproj" --> "rdoc_spirv"
    "SpirvCMake" --> "rdoc_spirv"
    "rdoc_spirv" --> "librenderdoc"
```
Sources: [renderdoc/renderdoc.vcxproj:23-27](), [renderdoc/CMakeLists.txt:1-101](), [qrenderdoc/qrenderdoc_local.vcxproj:30-34](), [renderdoc/driver/shaders/spirv/CMakeLists.txt:155-157]()

## CMake Configuration

The root `CMakeLists.txt` handles initial environment checks, especially for Android and macOS, and defines global versioning variables.

### Android Build Environment
For Android, CMake requires `JAVA_HOME` and either `ANDROID_HOME` or `ANDROID_SDK_ROOT` to be defined [CMakeLists.txt:21-48](). It automatically locates the Android NDK and sets the `CMAKE_TOOLCHAIN_FILE` [CMakeLists.txt:52-69]().

### Versioning and Distribution
The build system allows injecting distribution-specific information via CMake variables:
- `BUILD_VERSION_HASH`: Git commit hash [CMakeLists.txt:98]().
- `BUILD_VERSION_STABLE`: Flag for stable builds [CMakeLists.txt:99]().
- `BUILD_VERSION_DIST_NAME`: Distribution name (e.g., "Debian") [CMakeLists.txt:100]().
- `BUILD_VERSION_DIST_VER`: Distribution version [CMakeLists.txt:101]().

### Feature Toggles
The core library configuration in `renderdoc/CMakeLists.txt` manages dependencies based on enabled features:
- **Windowing**: `ENABLE_XLIB` and `ENABLE_XCB` control X11 and XCB support on Linux [renderdoc/CMakeLists.txt:63-84]().
- **Graphics APIs**: `ENABLE_GL`, `ENABLE_METAL`, and `ENABLE_VULKAN` toggle driver-specific inclusions [renderdoc/CMakeLists.txt:36-44]().
- **Hooking**: `ENABLE_DLSYM_HOOKING` enables `glibc` internal `dlsym` interception [renderdoc/CMakeLists.txt:10-15]().

Sources: [CMakeLists.txt:21-157](), [renderdoc/CMakeLists.txt:1-95]()

## Visual Studio Project Structure

On Windows, the build is managed via `.vcxproj` files. The main `renderdoc` project is configured as a `DynamicLibrary` [renderdoc/renderdoc.vcxproj:31]().

### Project Configurations
RenderDoc supports `Development` and `Release` configurations for both `Win32` and `x64` [renderdoc/renderdoc.vcxproj:3-20]().
- **Development**: Optimization is disabled [renderdoc/renderdoc.vcxproj:91]().
- **Release**: Enables `MaxSpeed` optimization, `FunctionLevelLinking`, and `IntrinsicFunctions` [renderdoc/renderdoc.vcxproj:96-99](). It also links against Google Breakpad for crash reporting [renderdoc/renderdoc.vcxproj:101]().

### Dependencies and Filters
The Visual Studio solution uses filters to organize the large number of source files. Key filters include:
- `Common`: Shared utilities and serialization [renderdoc/renderdoc.vcxproj.filters:4-9]().
- `Core`: Core logic like `resource_manager.cpp` and `remote_server.cpp` [renderdoc/renderdoc.vcxproj.filters:19-21]().
- `OS`: Platform-specific code for Win32, Linux, and Android [renderdoc/renderdoc.vcxproj.filters:22-78]().

Sources: [renderdoc/renderdoc.vcxproj:3-105](), [renderdoc/renderdoc.vcxproj.filters:1-148]()

## Embedded Resources and Shaders

RenderDoc embeds many resources directly into its binary to avoid external file dependencies during capture.

### Built-in Shaders
API drivers like Vulkan and OpenGL maintain a shader cache of built-in programs used for UI rendering, blitting, and debugging.
- **Vulkan**: `vk_shader_cache.cpp` defines a list of `BuiltinShaderConfig` objects [renderdoc/driver/vulkan/vk_shader_cache.cpp:69-137](). These link to embedded resources like `glsl_blit_vert` and `glsl_texdisplay_frag`.
- **OpenGL**: `gl_pixelhistory.cpp` uses embedded shaders for pixel history queries, such as `fixedColFragmentShader` and `primitiveIdFragmentShader` [renderdoc/driver/gl/gl_pixelhistory.cpp:99-114]().

### Resource Embedding Mechanism
Resources are typically declared in `renderdoc/data/resource.h` and included in the Windows build via `renderdoc/data/renderdoc.rc`. In CMake builds, a custom tool is often used to generate C++ arrays from binary files.

Sources: [renderdoc/driver/vulkan/vk_shader_cache.cpp:69-137](), [renderdoc/driver/gl/gl_pixelhistory.cpp:99-114](), [renderdoc/data/resource.h:1-20]()

## Installer and Packaging

RenderDoc provides WiX-based installer scripts for Windows and shell scripts for Linux/Android packaging.

### Windows Installer (WiX)
The `Installer64.wxs` and `Installer32.wxs` scripts define the installation logic:
- **Components**: Defines files to be installed, including `qrenderdoc.exe`, `renderdoc.dll`, and required Qt/Python DLLs [util/installer/Installer32.wxs:48-135]().
- **Registry Keys**: Sets up file associations for `.rdc` (Capture Log) and `.cap` (Capture Settings) [util/installer/Installer32.wxs:53-81]().
- **Vulkan Layer**: Registers RenderDoc as a Vulkan implicit layer by writing to `Software\Khronos\Vulkan\ImplicitLayers` [util/installer/Installer32.wxs:105-109]().

### Build Scripts
The `util/buildscripts` directory contains orchestration scripts:
- `compile_win32.sh`: Invokes MSBuild to perform Windows builds [util/buildscripts/scripts/compile_win32.sh:1-20]().
- `make_package_win32.sh`: Packages the build artifacts and invokes the WiX toolset to create the `.msi` installer [util/buildscripts/scripts/make_package_win32.sh:1-30]().
- `compile_android.sh`: Handles the multi-step process of building the native `renderdoccmd` and packaging the Android APK [renderdoccmd/CMakeLists.txt:103-180]().

### Diagram: Installer Packaging Flow

```mermaid
graph LR
    "BuildArtifacts"["Build Artifacts (exe, dll, so)"]
    "WiXScripts"["Installer64.wxs / Installer32.wxs"]
    "ShellScripts"["make_package_win32.sh / make_package_linux.sh"]
    "MSI"["RenderDoc_Installer.msi"]
    "TGZ"["renderdoc.tar.gz"]
    "APK"["RenderDocCmd.apk"]

    "BuildArtifacts" --> "ShellScripts"
    "WiXScripts" --> "ShellScripts"
    "ShellScripts" --> "MSI"
    "ShellScripts" --> "TGZ"
    "ShellScripts" --> "APK"
```
Sources: [util/installer/Installer32.wxs:48-135](), [renderdoccmd/CMakeLists.txt:103-180](), [util/buildscripts/scripts/make_package_win32.sh:1-30]()

Sources: [util/installer/Installer32.wxs:1-135](), [renderdoccmd/CMakeLists.txt:103-187](), [util/buildscripts/build.sh:1-50]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/pycharm_helpers/module_redeclarator.patch](docs/pycharm_helpers/module_redeclarator.patch)
- [docs/python_api/descriptors_bindings.rst](docs/python_api/descriptors_bindings.rst)
- [docs/python_api/dev_environment.rst](docs/python_api/dev_environment.rst)
- [docs/python_api/examples/renderdoc/decode_mesh.py](docs/python_api/examples/renderdoc/decode_mesh.py)
- [docs/python_api/examples/renderdoc/decode_mesh.rst](docs/python_api/examples/renderdoc/decode_mesh.rst)
- [docs/python_api/examples/renderdoc/display_window.py](docs/python_api/examples/renderdoc/display_window.py)
- [docs/python_api/examples/renderdoc/fetch_counters.py](docs/python_api/examples/renderdoc/fetch_counters.py)
- [docs/python_api/examples/renderdoc/fetch_counters.rst](docs/python_api/examples/renderdoc/fetch_counters.rst)
- [docs/python_api/examples/renderdoc/fetch_shader.py](docs/python_api/examples/renderdoc/fetch_shader.py)
- [docs/python_api/examples/renderdoc/fetch_shader.rst](docs/python_api/examples/renderdoc/fetch_shader.rst)
- [docs/python_api/examples/renderdoc/iter_actions.py](docs/python_api/examples/renderdoc/iter_actions.py)
- [docs/python_api/examples/renderdoc/iter_actions.rst](docs/python_api/examples/renderdoc/iter_actions.rst)
- [docs/python_api/examples/renderdoc/remote_capture.py](docs/python_api/examples/renderdoc/remote_capture.py)
- [docs/python_api/examples/renderdoc/save_texture.py](docs/python_api/examples/renderdoc/save_texture.py)
- [docs/python_api/examples/renderdoc_intro.py](docs/python_api/examples/renderdoc_intro.py)
- [docs/python_api/examples/renderdoc_intro.rst](docs/python_api/examples/renderdoc_intro.rst)
- [docs/python_api/index.rst](docs/python_api/index.rst)
- [qrenderdoc/3rdparty/pythoncapi_compat.h](qrenderdoc/3rdparty/pythoncapi_compat.h)
- [qrenderdoc/Code/pyrenderdoc/PythonContext.cpp](qrenderdoc/Code/pyrenderdoc/PythonContext.cpp)
- [qrenderdoc/Code/pyrenderdoc/PythonContext.h](qrenderdoc/Code/pyrenderdoc/PythonContext.h)
- [qrenderdoc/Code/pyrenderdoc/container_handling.i](qrenderdoc/Code/pyrenderdoc/container_handling.i)
- [qrenderdoc/Code/pyrenderdoc/cosmetics.i](qrenderdoc/Code/pyrenderdoc/cosmetics.i)
- [qrenderdoc/Code/pyrenderdoc/ext_refcounts.i](qrenderdoc/Code/pyrenderdoc/ext_refcounts.i)
- [qrenderdoc/Code/pyrenderdoc/function_conversion.h](qrenderdoc/Code/pyrenderdoc/function_conversion.h)
- [qrenderdoc/Code/pyrenderdoc/pyconversion.h](qrenderdoc/Code/pyrenderdoc/pyconversion.h)
- [qrenderdoc/Code/pyrenderdoc/pyconversion.i](qrenderdoc/Code/pyrenderdoc/pyconversion.i)
- [qrenderdoc/Code/pyrenderdoc/pyrenderdoc_stub.cpp](qrenderdoc/Code/pyrenderdoc/pyrenderdoc_stub.cpp)
- [qrenderdoc/Code/pyrenderdoc/python.props](qrenderdoc/Code/pyrenderdoc/python.props)
- [qrenderdoc/Code/pyrenderdoc/python_sheet.xml](qrenderdoc/Code/pyrenderdoc/python_sheet.xml)
- [qrenderdoc/Code/pyrenderdoc/qrenderdoc.i](qrenderdoc/Code/pyrenderdoc/qrenderdoc.i)
- [qrenderdoc/Code/pyrenderdoc/structured_conversion.h](qrenderdoc/Code/pyrenderdoc/structured_conversion.h)
- [qrenderdoc/Windows/PythonShell.h](qrenderdoc/Windows/PythonShell.h)
- [renderdoc/api/replay/rdcdatetime.h](renderdoc/api/replay/rdcdatetime.h)
- [renderdoccmd/renderdoccmd.vcxproj](renderdoccmd/renderdoccmd.vcxproj)
- [util/test/demos/CMakeLists.txt](util/test/demos/CMakeLists.txt)
- [util/test/demos/d3d11/d3d11_helpers.cpp](util/test/demos/d3d11/d3d11_helpers.cpp)
- [util/test/demos/d3d11/d3d11_helpers.h](util/test/demos/d3d11/d3d11_helpers.h)
- [util/test/demos/d3d11/d3d11_primitiveid.cpp](util/test/demos/d3d11/d3d11_primitiveid.cpp)
- [util/test/demos/d3d11/d3d11_shader_debug_zoo.cpp](util/test/demos/d3d11/d3d11_shader_debug_zoo.cpp)
- [util/test/demos/d3d11/d3d11_swapchain_zoo.cpp](util/test/demos/d3d11/d3d11_swapchain_zoo.cpp)
- [util/test/demos/d3d11/d3d11_test.cpp](util/test/demos/d3d11/d3d11_test.cpp)
- [util/test/demos/d3d11/d3d11_test.h](util/test/demos/d3d11/d3d11_test.h)
- [util/test/demos/d3d12/d3d12_helpers.cpp](util/test/demos/d3d12/d3d12_helpers.cpp)
- [util/test/demos/d3d12/d3d12_helpers.h](util/test/demos/d3d12/d3d12_helpers.h)
- [util/test/demos/d3d12/d3d12_primitiveid.cpp](util/test/demos/d3d12/d3d12_primitiveid.cpp)
- [util/test/demos/d3d12/d3d12_reflection_zoo.cpp](util/test/demos/d3d12/d3d12_reflection_zoo.cpp)
- [util/test/demos/d3d12/d3d12_shader_debug_zoo.cpp](util/test/demos/d3d12/d3d12_shader_debug_zoo.cpp)
- [util/test/demos/d3d12/d3d12_sharing.cpp](util/test/demos/d3d12/d3d12_sharing.cpp)
- [util/test/demos/d3d12/d3d12_swapchain_zoo.cpp](util/test/demos/d3d12/d3d12_swapchain_zoo.cpp)
- [util/test/demos/d3d12/d3d12_test.cpp](util/test/demos/d3d12/d3d12_test.cpp)
- [util/test/demos/d3d12/d3d12_test.h](util/test/demos/d3d12/d3d12_test.h)
- [util/test/demos/demos.vcxproj](util/test/demos/demos.vcxproj)
- [util/test/demos/demos.vcxproj.filters](util/test/demos/demos.vcxproj.filters)
- [util/test/demos/dx/d3d_helpers.h](util/test/demos/dx/d3d_helpers.h)
- [util/test/demos/gl/gl_test.cpp](util/test/demos/gl/gl_test.cpp)
- [util/test/demos/gl/gl_test.h](util/test/demos/gl/gl_test.h)
- [util/test/demos/main.cpp](util/test/demos/main.cpp)
- [util/test/demos/renderdoc_app.h](util/test/demos/renderdoc_app.h)
- [util/test/demos/test_common.cpp](util/test/demos/test_common.cpp)
- [util/test/demos/test_common.h](util/test/demos/test_common.h)
- [util/test/demos/vk/vk_descriptor_variable_count.cpp](util/test/demos/vk/vk_descriptor_variable_count.cpp)
- [util/test/demos/vk/vk_helpers.cpp](util/test/demos/vk/vk_helpers.cpp)
- [util/test/demos/vk/vk_helpers.h](util/test/demos/vk/vk_helpers.h)
- [util/test/demos/vk/vk_separate_depth_stencil_layouts.cpp](util/test/demos/vk/vk_separate_depth_stencil_layouts.cpp)
- [util/test/demos/vk/vk_test.cpp](util/test/demos/vk/vk_test.cpp)
- [util/test/demos/vk/vk_test.h](util/test/demos/vk/vk_test.h)
- [util/test/rdtest/analyse.py](util/test/rdtest/analyse.py)
- [util/test/rdtest/capture.py](util/test/rdtest/capture.py)
- [util/test/rdtest/logging.py](util/test/rdtest/logging.py)
- [util/test/rdtest/remoteserver.py](util/test/rdtest/remoteserver.py)
- [util/test/rdtest/runner.py](util/test/rdtest/runner.py)
- [util/test/rdtest/testcase.py](util/test/rdtest/testcase.py)
- [util/test/rdtest/testresults.css](util/test/rdtest/testresults.css)
- [util/test/rdtest/testresults.js](util/test/rdtest/testresults.js)
- [util/test/rdtest/util.py](util/test/rdtest/util.py)
- [util/test/run_tests.py](util/test/run_tests.py)
- [util/test/tests/D3D11/D3D11_PrimitiveID.py](util/test/tests/D3D11/D3D11_PrimitiveID.py)
- [util/test/tests/D3D11/D3D11_Shader_Debug_Zoo.py](util/test/tests/D3D11/D3D11_Shader_Debug_Zoo.py)
- [util/test/tests/D3D11/D3D11_Swapchain_Zoo.py](util/test/tests/D3D11/D3D11_Swapchain_Zoo.py)
- [util/test/tests/D3D12/D3D12_Mesh_Shader.py](util/test/tests/D3D12/D3D12_Mesh_Shader.py)
- [util/test/tests/D3D12/D3D12_PrimitiveID.py](util/test/tests/D3D12/D3D12_PrimitiveID.py)
- [util/test/tests/D3D12/D3D12_Reflection_Zoo.py](util/test/tests/D3D12/D3D12_Reflection_Zoo.py)
- [util/test/tests/D3D12/D3D12_Shader_Debug_Zoo.py](util/test/tests/D3D12/D3D12_Shader_Debug_Zoo.py)
- [util/test/tests/D3D12/D3D12_Sharing.py](util/test/tests/D3D12/D3D12_Sharing.py)
- [util/test/tests/D3D12/D3D12_Swapchain_Zoo.py](util/test/tests/D3D12/D3D12_Swapchain_Zoo.py)
- [util/test/tests/Iter_Test.py](util/test/tests/Iter_Test.py)
- [util/test/tests/Repeat_Load.py](util/test/tests/Repeat_Load.py)

</details>



The RenderDoc Testing Framework is a cross-API system for validating RenderDoc's capture and replay functionality. It consists of a suite of demo applications and a supporting infrastructure that enables automated and manual testing of graphics features across Vulkan, D3D12, D3D11, and OpenGL.

## System Overview

The framework is organized around a set of core abstractions and helpers, with API-specific test harnesses and a large collection of demo tests. The system is designed for reproducibility, extensibility, and ease of integration with RenderDoc's capture and analysis workflows.

### System-to-Code Mapping Diagram

```mermaid
%% System-to-Code Mapping: High-level Testing Framework Structure
graph TD
    subgraph "TestFrameworkCore"
        TestCommon["test_common.h/.cpp"]
        MainEntry["main.cpp"]
        RegisterTest["RegisterTest()"]
    end

    subgraph "API_TestHarnesses"
        VulkanTest["VulkanGraphicsTest (vk/vk_test.h)"]
        D3D12Test["D3D12GraphicsTest (d3d12/d3d12_test.h)"]
        D3D11Test["D3D11GraphicsTest (d3d11/d3d11_test.h)"]
        OpenGLTest["OpenGLGraphicsTest (gl/gl_test.h)"]
    end

    subgraph "DemoImplementations"
        VKDemos["vk/*.cpp"]
        D3D12Demos["d3d12/*.cpp"]
        D3D11Demos["d3d11/*.cpp"]
        GLDemos["gl/*.cpp"]
    end

    TestCommon --> VulkanTest
    TestCommon --> D3D12Test
    TestCommon --> D3D11Test
    TestCommon --> OpenGLTest

    VulkanTest --> VKDemos
    D3D12Test --> D3D12Demos
    D3D11Test --> D3D11Demos
    OpenGLTest --> GLDemos

    MainEntry --> RegisterTest
    RegisterTest --> VKDemos
    RegisterTest --> D3D12Demos
    RegisterTest --> D3D11Demos
    RegisterTest --> GLDemos
```
Sources: [util/test/demos/test_common.h:192-307](), [util/test/demos/vk/vk_test.h:131-345](), [util/test/demos/main.cpp:308-325]()

## rdtest Python Harness

The `rdtest` Python package provides the infrastructure for automated capture and analysis. It allows scripts to launch the demo applications, trigger captures, and then use the RenderDoc Python API to inspect the resulting capture files.

### Key Python Classes and Logic
- **`TestCase`**: The base class for all Python-based tests. It handles the lifecycle of launching a demo, waiting for captures, and running analysis [util/test/rdtest/testcase.py:156-180]().
- **`ShaderVariableCheck`**: A utility class used to validate the values of shader variables (constants, inputs, outputs) during debugging [util/test/rdtest/testcase.py:13-138]().
- **`ConstantBufferChecker`**: Helper to iterate through and validate members of a constant buffer [util/test/rdtest/testcase.py:139-155]().

### Automated Analysis Sequence
```mermaid
sequenceDiagram
    participant Runner as runner.py
    participant Test as Python TestCase
    participant Capture as capture.py
    participant RD as RenderDoc API
    
    Runner->>Test: run()
    Test->>Capture: run_and_capture()
    Capture->>RD: Execute Demo & Trigger Capture
    Capture-->>Test: Capture File Path
    Test->>RD: OpenCapture(path)
    Test->>Test: check_capture() / analyze()
    Test->>RD: GetPipelineState() / DebugVertex()
    RD-->>Test: Analysis Results
    Test->>Runner: Success/Failure
```
Sources: [util/test/rdtest/testcase.py:156-180](), [util/test/rdtest/capture.py:1-50]()

## Shader Debug Zoo

The "Shader Debug Zoo" is a specialized set of tests designed to stress-test the shader debugging engines across different APIs. These tests include complex edge cases like:
- Infinity/NaN handling in math operations [util/test/demos/d3d12/d3d12_shader_debug_zoo.cpp:267-270]().
- Resource access (StructuredBuffers, ByteAddressBuffers, Typed UAVs) [util/test/demos/d3d11/d3d11_shader_debug_zoo.cpp:110-125]().
- Complex control flow and rounding modes [util/test/demos/d3d11/d3d11_shader_debug_zoo.cpp:177-205]().
- Derivative and LOD calculations.

Each API (Vulkan, D3D12, D3D11) has its own "Zoo" implementation (e.g., `D3D12_Shader_Debug_Zoo`) which renders specific values to targets that are then validated by a corresponding Python script [util/test/demos/d3d12/d3d12_shader_debug_zoo.cpp:28-29]().

## Overlay and Scripting Tests

The framework includes specific tests for RenderDoc's UI overlays and the extensive Python API.
- **Overlay Tests**: Validate that the RenderDoc overlay (EID, Format, etc.) renders correctly over different backbuffer formats [util/test/demos/vk/vk_overlay_test.cpp:1-50]().
- **Iterative Tests**: Scripts like `Iter_Test.py` perform randomized stress tests, such as debugging random threads in a compute dispatch or random vertices in a draw call, and validating the results against the captured pipeline state [util/test/tests/Iter_Test.py:53-155]().

## Python API Integration

RenderDoc exposes a comprehensive Python API via SWIG. This is integrated into the UI via `PythonContext` and available for standalone scripting.

### Python Context Structure
```mermaid
graph LR
    subgraph "C++ Layer"
        PC["PythonContext.cpp"]
        CoreAPI["renderdoc.i (SWIG)"]
        QtAPI["qrenderdoc.i (SWIG)"]
    end
    
    subgraph "Python Layer"
        RDMod["import renderdoc"]
        QRDMod["import qrenderdoc"]
    end
    
    PC --> RDMod
    PC --> QRDMod
    RDMod --> CoreAPI
    QRDMod --> QtAPI
```
Sources: [qrenderdoc/Code/pyrenderdoc/PythonContext.cpp:235-236](), [qrenderdoc/Code/pyrenderdoc/PythonContext.cpp:76-88]()

The `PythonContext` handles the initialization of the Python interpreter, redirection of stdout/stderr to the RenderDoc console, and the loading of extensions [qrenderdoc/Code/pyrenderdoc/PythonContext.cpp:223-270]().

## Test Registration and Discovery

Test cases are registered using macros that automate the creation of test metadata and their inclusion in a global registry. The `RD_TEST` macro defines a new test class, and the `REGISTER_TEST` macro adds it to the registry.

### Registration and Discovery Flow

```mermaid
%% Code Entity Mapping: Test Registration and Selection
graph TD
    "RD_TEST"["RD_TEST macro (test_common.h)"]
    "REGISTER_TEST"["REGISTER_TEST macro (test_common.h)"]
    "TestMetadata"["TestMetadata struct (test_common.h)"]
    "RegisterTest()"["RegisterTest() (test_common.h)"]
    "TestList"["Global Test List"]
    "main.cpp"["main.cpp"]

    "RD_TEST" --> "REGISTER_TEST"
    "REGISTER_TEST" --> "TestMetadata"
    "TestMetadata" --> "RegisterTest()"
    "RegisterTest()" --> "TestList"
    "TestList" --> "main.cpp"
```
Sources: [util/test/demos/test_common.h:279-307](), [util/test/demos/main.cpp:308-325]()

## Command-Line Interface

The test runner supports a set of command-line options for test selection and configuration.

| Option | Description |
|--------|-------------|
| `--list` | List all available tests with descriptions |
| `--validate` | Enable API validation layers [util/test/demos/vk/vk_test.cpp:204-230]() |
| `--gpu [id]` | Select a specific GPU (e.g., "nv", "amd") |
| `--frames <n>` | Limit execution to n frames |

Sources: [util/test/demos/main.cpp:389-472](), [util/test/demos/test_common.cpp:526-579]()

## Demo Repository Organization

The demos are organized by API in subdirectories under `util/test/demos/`.

| Directory | Content |
|-----------|---------|
| `vk/` | Vulkan tests, including `vk_test.cpp` harness [util/test/demos/vk/vk_test.cpp:1]() |
| `d3d12/` | D3D12 tests, including `d3d12_test.cpp` harness [util/test/demos/d3d12/d3d12_test.cpp:1]() |
| `d3d11/` | D3D11 tests [util/test/demos/d3d11/d3d11_test.cpp:1]() |
| `gl/` | OpenGL tests [util/test/demos/gl/gl_test.cpp:1]() |
| `rdtest/` | Python test harness logic [util/test/rdtest/testcase.py:1]() |

Sources: [util/test/demos/demos.vcxproj:131-236](), [util/test/demos/CMakeLists.txt:96-236]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderdoc/api/replay/common_pipestate.h](renderdoc/api/replay/common_pipestate.h)
- [renderdoc/api/replay/data_types.h](renderdoc/api/replay/data_types.h)
- [renderdoc/api/replay/pipestate.h](renderdoc/api/replay/pipestate.h)
- [renderdoc/api/replay/pipestate.inl](renderdoc/api/replay/pipestate.inl)
- [renderdoc/api/replay/structured_data.h](renderdoc/api/replay/structured_data.h)
- [renderdoc/core/image_viewer.cpp](renderdoc/core/image_viewer.cpp)
- [renderdoc/core/replay_proxy.cpp](renderdoc/core/replay_proxy.cpp)
- [renderdoc/core/replay_proxy.h](renderdoc/core/replay_proxy.h)
- [renderdoc/core/resource_manager.cpp](renderdoc/core/resource_manager.cpp)
- [renderdoc/core/resource_manager.h](renderdoc/core/resource_manager.h)
- [renderdoc/driver/d3d11/d3d11_replay.cpp](renderdoc/driver/d3d11/d3d11_replay.cpp)
- [renderdoc/driver/d3d11/d3d11_replay.h](renderdoc/driver/d3d11/d3d11_replay.h)
- [renderdoc/driver/d3d12/d3d12_command_list.h](renderdoc/driver/d3d12/d3d12_command_list.h)
- [renderdoc/driver/d3d12/d3d12_command_list1_wrap.cpp](renderdoc/driver/d3d12/d3d12_command_list1_wrap.cpp)
- [renderdoc/driver/d3d12/d3d12_command_list4_wrap.cpp](renderdoc/driver/d3d12/d3d12_command_list4_wrap.cpp)
- [renderdoc/driver/d3d12/d3d12_command_list7_wrap.cpp](renderdoc/driver/d3d12/d3d12_command_list7_wrap.cpp)
- [renderdoc/driver/d3d12/d3d12_command_list_wrap.cpp](renderdoc/driver/d3d12/d3d12_command_list_wrap.cpp)
- [renderdoc/driver/d3d12/d3d12_command_queue.h](renderdoc/driver/d3d12/d3d12_command_queue.h)
- [renderdoc/driver/d3d12/d3d12_command_queue_wrap.cpp](renderdoc/driver/d3d12/d3d12_command_queue_wrap.cpp)
- [renderdoc/driver/d3d12/d3d12_commands.cpp](renderdoc/driver/d3d12/d3d12_commands.cpp)
- [renderdoc/driver/d3d12/d3d12_commands.h](renderdoc/driver/d3d12/d3d12_commands.h)
- [renderdoc/driver/d3d12/d3d12_common.cpp](renderdoc/driver/d3d12/d3d12_common.cpp)
- [renderdoc/driver/d3d12/d3d12_common.h](renderdoc/driver/d3d12/d3d12_common.h)
- [renderdoc/driver/d3d12/d3d12_device.cpp](renderdoc/driver/d3d12/d3d12_device.cpp)
- [renderdoc/driver/d3d12/d3d12_device.h](renderdoc/driver/d3d12/d3d12_device.h)
- [renderdoc/driver/d3d12/d3d12_device_wrap.cpp](renderdoc/driver/d3d12/d3d12_device_wrap.cpp)
- [renderdoc/driver/d3d12/d3d12_dxil_debug.cpp](renderdoc/driver/d3d12/d3d12_dxil_debug.cpp)
- [renderdoc/driver/d3d12/d3d12_dxil_debug.h](renderdoc/driver/d3d12/d3d12_dxil_debug.h)
- [renderdoc/driver/d3d12/d3d12_initstate.cpp](renderdoc/driver/d3d12/d3d12_initstate.cpp)
- [renderdoc/driver/d3d12/d3d12_manager.cpp](renderdoc/driver/d3d12/d3d12_manager.cpp)
- [renderdoc/driver/d3d12/d3d12_manager.h](renderdoc/driver/d3d12/d3d12_manager.h)
- [renderdoc/driver/d3d12/d3d12_replay.cpp](renderdoc/driver/d3d12/d3d12_replay.cpp)
- [renderdoc/driver/d3d12/d3d12_replay.h](renderdoc/driver/d3d12/d3d12_replay.h)
- [renderdoc/driver/d3d12/d3d12_resources.cpp](renderdoc/driver/d3d12/d3d12_resources.cpp)
- [renderdoc/driver/d3d12/d3d12_resources.h](renderdoc/driver/d3d12/d3d12_resources.h)
- [renderdoc/driver/d3d12/d3d12_serialise.cpp](renderdoc/driver/d3d12/d3d12_serialise.cpp)
- [renderdoc/driver/d3d12/d3d12_shader_feedback.cpp](renderdoc/driver/d3d12/d3d12_shader_feedback.cpp)
- [renderdoc/driver/d3d12/d3d12_shaderdebug.h](renderdoc/driver/d3d12/d3d12_shaderdebug.h)
- [renderdoc/driver/d3d12/d3d12_stringise.cpp](renderdoc/driver/d3d12/d3d12_stringise.cpp)
- [renderdoc/driver/gl/gl_replay.cpp](renderdoc/driver/gl/gl_replay.cpp)
- [renderdoc/driver/gl/gl_replay.h](renderdoc/driver/gl/gl_replay.h)
- [renderdoc/driver/shaders/dxil/dxil_bytecode.cpp](renderdoc/driver/shaders/dxil/dxil_bytecode.cpp)
- [renderdoc/driver/shaders/dxil/dxil_bytecode.h](renderdoc/driver/shaders/dxil/dxil_bytecode.h)
- [renderdoc/driver/shaders/dxil/dxil_bytecode_editor.cpp](renderdoc/driver/shaders/dxil/dxil_bytecode_editor.cpp)
- [renderdoc/driver/shaders/dxil/dxil_bytecode_editor.h](renderdoc/driver/shaders/dxil/dxil_bytecode_editor.h)
- [renderdoc/driver/shaders/dxil/dxil_common.h](renderdoc/driver/shaders/dxil/dxil_common.h)
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp](renderdoc/driver/shaders/dxil/dxil_debug.cpp)
- [renderdoc/driver/shaders/dxil/dxil_debug.h](renderdoc/driver/shaders/dxil/dxil_debug.h)
- [renderdoc/driver/shaders/dxil/dxil_debuginfo.cpp](renderdoc/driver/shaders/dxil/dxil_debuginfo.cpp)
- [renderdoc/driver/shaders/dxil/dxil_debuginfo.h](renderdoc/driver/shaders/dxil/dxil_debuginfo.h)
- [renderdoc/driver/shaders/dxil/dxil_disassemble.cpp](renderdoc/driver/shaders/dxil/dxil_disassemble.cpp)
- [renderdoc/driver/shaders/dxil/dxil_reflect.cpp](renderdoc/driver/shaders/dxil/dxil_reflect.cpp)
- [renderdoc/driver/shaders/dxil/dxil_stringise.cpp](renderdoc/driver/shaders/dxil/dxil_stringise.cpp)
- [renderdoc/driver/shaders/dxil/llvm_common.h](renderdoc/driver/shaders/dxil/llvm_common.h)
- [renderdoc/driver/shaders/dxil/llvm_encoder.cpp](renderdoc/driver/shaders/dxil/llvm_encoder.cpp)
- [renderdoc/driver/shaders/dxil/llvm_encoder.h](renderdoc/driver/shaders/dxil/llvm_encoder.h)
- [renderdoc/driver/shaders/spirv/spirv_common.cpp](renderdoc/driver/shaders/spirv/spirv_common.cpp)
- [renderdoc/driver/shaders/spirv/spirv_common.h](renderdoc/driver/shaders/spirv/spirv_common.h)
- [renderdoc/driver/shaders/spirv/spirv_compile.cpp](renderdoc/driver/shaders/spirv/spirv_compile.cpp)
- [renderdoc/driver/shaders/spirv/spirv_compile.h](renderdoc/driver/shaders/spirv/spirv_compile.h)
- [renderdoc/driver/shaders/spirv/spirv_disassemble.cpp](renderdoc/driver/shaders/spirv/spirv_disassemble.cpp)
- [renderdoc/driver/shaders/spirv/spirv_editor.cpp](renderdoc/driver/shaders/spirv/spirv_editor.cpp)
- [renderdoc/driver/shaders/spirv/spirv_editor.h](renderdoc/driver/shaders/spirv/spirv_editor.h)
- [renderdoc/driver/shaders/spirv/spirv_processor.cpp](renderdoc/driver/shaders/spirv/spirv_processor.cpp)
- [renderdoc/driver/shaders/spirv/spirv_processor.h](renderdoc/driver/shaders/spirv/spirv_processor.h)
- [renderdoc/driver/shaders/spirv/spirv_reflect.cpp](renderdoc/driver/shaders/spirv/spirv_reflect.cpp)
- [renderdoc/driver/shaders/spirv/spirv_reflect.h](renderdoc/driver/shaders/spirv/spirv_reflect.h)
- [renderdoc/driver/vulkan/extension_support.md](renderdoc/driver/vulkan/extension_support.md)
- [renderdoc/driver/vulkan/vk_common.cpp](renderdoc/driver/vulkan/vk_common.cpp)
- [renderdoc/driver/vulkan/vk_common.h](renderdoc/driver/vulkan/vk_common.h)
- [renderdoc/driver/vulkan/vk_core.cpp](renderdoc/driver/vulkan/vk_core.cpp)
- [renderdoc/driver/vulkan/vk_core.h](renderdoc/driver/vulkan/vk_core.h)
- [renderdoc/driver/vulkan/vk_debug.cpp](renderdoc/driver/vulkan/vk_debug.cpp)
- [renderdoc/driver/vulkan/vk_hookset_defs.h](renderdoc/driver/vulkan/vk_hookset_defs.h)
- [renderdoc/driver/vulkan/vk_initstate.cpp](renderdoc/driver/vulkan/vk_initstate.cpp)
- [renderdoc/driver/vulkan/vk_manager.cpp](renderdoc/driver/vulkan/vk_manager.cpp)
- [renderdoc/driver/vulkan/vk_manager.h](renderdoc/driver/vulkan/vk_manager.h)
- [renderdoc/driver/vulkan/vk_next_chains.cpp](renderdoc/driver/vulkan/vk_next_chains.cpp)
- [renderdoc/driver/vulkan/vk_overlay.cpp](renderdoc/driver/vulkan/vk_overlay.cpp)
- [renderdoc/driver/vulkan/vk_postvs.cpp](renderdoc/driver/vulkan/vk_postvs.cpp)
- [renderdoc/driver/vulkan/vk_replay.h](renderdoc/driver/vulkan/vk_replay.h)
- [renderdoc/driver/vulkan/vk_resources.cpp](renderdoc/driver/vulkan/vk_resources.cpp)
- [renderdoc/driver/vulkan/vk_resources.h](renderdoc/driver/vulkan/vk_resources.h)
- [renderdoc/driver/vulkan/vk_serialise.cpp](renderdoc/driver/vulkan/vk_serialise.cpp)
- [renderdoc/driver/vulkan/vk_shader_feedback.cpp](renderdoc/driver/vulkan/vk_shader_feedback.cpp)
- [renderdoc/driver/vulkan/vk_state.cpp](renderdoc/driver/vulkan/vk_state.cpp)
- [renderdoc/driver/vulkan/vk_state.h](renderdoc/driver/vulkan/vk_state.h)
- [renderdoc/driver/vulkan/vk_stringise.cpp](renderdoc/driver/vulkan/vk_stringise.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_draw_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_draw_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_get_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_get_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_misc_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_misc_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_resource_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_resource_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_sync_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_sync_funcs.cpp)
- [renderdoc/replay/replay_driver.h](renderdoc/replay/replay_driver.h)
- [renderdoc/serialise/codecs/xml_codec.cpp](renderdoc/serialise/codecs/xml_codec.cpp)
- [renderdoc/serialise/rdcfile.cpp](renderdoc/serialise/rdcfile.cpp)
- [renderdoc/serialise/rdcfile.h](renderdoc/serialise/rdcfile.h)
- [renderdoc/serialise/serialiser.cpp](renderdoc/serialise/serialiser.cpp)
- [renderdoc/serialise/serialiser.h](renderdoc/serialise/serialiser.h)
- [renderdoc/serialise/serialiser_tests.cpp](renderdoc/serialise/serialiser_tests.cpp)
- [renderdoc/serialise/streamio.cpp](renderdoc/serialise/streamio.cpp)
- [renderdoc/serialise/streamio.h](renderdoc/serialise/streamio.h)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the RenderDoc implementation. It serves as a technical reference for engineers to map high-level concepts to their respective code entities.

## Core Domain Concepts

### ResourceId
A globally unique 64-bit identifier assigned to every graphics API object (textures, buffers, pipelines, etc.) captured by RenderDoc. Unlike API-native handles (like `VkBuffer` or `ID3D12Resource`), a `ResourceId` is stable across capture and replay sessions.
*   **Implementation:** Defined as a wrapper around a 64-bit integer.
*   **Key Files:** [renderdoc/core/resource_manager.h:1-50]()

### Wrapping
The process of intercepting API calls by returning a RenderDoc-owned object to the application instead of the native driver object. For example, `WrappedVulkan` intercepts Vulkan entry points, and `WrappedID3D12Device` intercepts D3D12 calls.
*   **Implementation:** Most drivers use a "Wrapped" class prefix.
*   **Key Classes:** `WrappedVulkan` [renderdoc/driver/vulkan/vk_core.h:174-200](), `WrappedID3D12Device` [renderdoc/driver/d3d12/d3d12_device.h:57-80]()

### Serialisation / Chunk
RenderDoc records API calls as a sequence of "Chunks". Each chunk contains the parameters of a specific function call, serialized into a structured format.
*   **Implementation:** Uses `WriteSerialiser` for capture and `ReadSerialiser` for replay.
*   **Key Functions:** `SERIALISE_TIME_CALL` macro [renderdoc/driver/vulkan/vk_core.h:168-174](), `GetChunkName` [renderdoc/driver/d3d12/d3d12_device.cpp:67-73]()

---

## Graphics API Jargon

### Post-VS (Post-Vertex Shader) Data
The state of vertex data after it has been processed by the Vertex Shader but before rasterization. RenderDoc fetches this by transforming the original shader into a Compute Shader or using Transform Feedback.
*   **Implementation:** Handled by `vk_postvs.cpp` for Vulkan.
*   **Key Functions:** `ConvertToMeshOutputCompute` [renderdoc/driver/vulkan/vk_postvs.cpp:78-85]()

### Initial Contents
The state of a resource (e.g., texture data, buffer contents) at the very beginning of a captured frame. RenderDoc must store these to ensure the replay matches the original execution.
*   **Key Files:** `vk_initstate.cpp` [renderdoc/driver/vulkan/vk_initstate.cpp:1-100](), `d3d12_initstate.cpp` [renderdoc/driver/d3d12/d3d12_initstate.cpp:1-100]()

### Descriptor Trie
A data structure used in the Vulkan driver to efficiently track and compare descriptor set states.
*   **Key Classes:** `DescriptorTrieNode` [renderdoc/driver/vulkan/vk_core.cpp:117-170]()

---

## Shader & Debugging Terms

### DXIL (DirectX Intermediate Language)
The modern intermediate representation for DirectX shaders (SM 6.0+), based on LLVM bitcode.
*   **Implementation:** RenderDoc contains a custom DXIL parser and debugger.
*   **Key Classes:** `DXIL::Program` [renderdoc/driver/shaders/dxil/dxil_bytecode.h:52-60](), `DXILDebug::Debugger` [renderdoc/driver/shaders/dxil/dxil_debug.cpp:25-50]()

### SPIR-V
The standard intermediate representation for Vulkan shaders.
*   **Key Classes:** `rdcspv::Editor` [renderdoc/driver/vulkan/vk_postvs.cpp:86-95]()

### SSA (Static Single Assignment)
A property of intermediate representations where every variable is assigned exactly once. RenderDoc's DXIL and SPIR-V debuggers operate on SSA IDs.
*   **Key Functions:** `IsSSA` [renderdoc/driver/shaders/dxil/dxil_disassemble.cpp:159-178](), `GetSSAId` [renderdoc/driver/shaders/dxil/dxil_disassemble.cpp:180-190]()

---

## System Diagrams

### Capture and Replay Data Flow
The following diagram shows how API calls are transformed from the application into a captured file and then replayed.

| Concept | Code Entity |
| :--- | :--- |
| **Interception** | `WrappedVulkan`, `WrappedID3D12Device` |
| **Recording** | `WriteSerialiser`, `ResourceRecord` |
| **Storage** | `SDFile`, `Chunk` |
| **Replay** | `VulkanReplay`, `D3D12Replay` |

**Capture to Replay Pipeline**
```mermaid
graph TD
    App["Application API Call"] -- "Intercept" --> Wrapper["WrappedVulkan / WrappedID3D12Device"]
    Wrapper -- "Serialise" --> Ser["WriteSerialiser"]
    Ser -- "Store Chunk" --> RDC["Capture File (.rdc)"]
    
    RDC -- "Read Chunk" --> RSer["ReadSerialiser"]
    RSer -- "Dispatch" --> Replay["VulkanReplay / D3D12Replay"]
    Replay -- "Execute" --> Driver["Native Graphics Driver"]
```
**Sources:** [renderdoc/driver/vulkan/vk_core.cpp:174-200](), [renderdoc/driver/vulkan/vk_core.h:168-174](), [renderdoc/driver/d3d12/d3d12_replay.cpp:66-70]()

### Shader Debugging Architecture
This diagram bridges the natural language concept of "Shader Debugging" to the specific classes that handle bytecode and execution.

**Shader Debugger Entity Map**
```mermaid
graph LR
    subgraph "Bytecode Layer"
        DXIL_P["DXIL::Program"]
        SPV_E["rdcspv::Editor"]
    end
    
    subgraph "Execution Layer"
        DXIL_D["DXILDebug::Debugger"]
        DXIL_S["DXILDebug::ThreadState"]
    end
    
    subgraph "UI Layer"
        ShView["ShaderViewer (Qt)"]
    end

    DXIL_P --> DXIL_D
    DXIL_D --> DXIL_S
    DXIL_S -- "Updates" --> ShView
    SPV_E -- "Patches for Feedback" --> DXIL_D
```
**Sources:** [renderdoc/driver/shaders/dxil/dxil_bytecode.h:52-60](), [renderdoc/driver/shaders/dxil/dxil_debug.cpp:25-50](), [renderdoc/driver/vulkan/vk_postvs.cpp:86-95]()

---

## Table of Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **EID** | Event ID | A 1-based index for every action (draw, dispatch, etc.) in a capture. | [renderdoc/driver/vulkan/vk_core.h:203]() |
| **RP** | Render Pass | A Vulkan-specific concept for a set of attachments and subpasses. | [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp:33]() |
| **AS** | Acceleration Structure | Used in Ray Tracing (Vulkan/D3D12) to store geometry. | [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp:132-150]() |
| **WSI** | Window System Interface | Extensions like `VK_KHR_surface` that handle windowing. | [renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp:160-170]() |
| **UAV** | Unordered Access View | D3D term for a read/write buffer or texture (Storage Image/Buffer in Vulkan). | [renderdoc/driver/shaders/dxil/dxil_debug.cpp:67]() |

**Sources:** [renderdoc/driver/vulkan/vk_core.h:203](), [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp:33-150](), [renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp:160-170](), [renderdoc/driver/shaders/dxil/dxil_debug.cpp:67]()