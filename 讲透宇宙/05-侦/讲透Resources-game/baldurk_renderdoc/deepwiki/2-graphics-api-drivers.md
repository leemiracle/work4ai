<!-- source: DeepWiki mcp.deepwiki.com · repo baldurk/renderdoc · page 2 Graphics API Drivers · fetched 2026-11-16 -->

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

