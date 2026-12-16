<!-- source: DeepWiki mcp.deepwiki.com · repo baldurk/renderdoc · page 4 Replay System · fetched 2026-11-16 -->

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

