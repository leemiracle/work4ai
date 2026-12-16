<!-- source: DeepWiki mcp.deepwiki.com · repo baldurk/renderdoc · extra page Vulkan Resource Management · fetched 2026-11-16 -->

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

