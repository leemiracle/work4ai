<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/Vulkan-Samples · page 2 Core Framework Architecture · fetched 2026-11-12 -->

# Core Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- framework/CMakeLists.txt
- framework/core/instance.h
- framework/vulkan_sample.h
- samples/api/hello_triangle/hello_triangle.cpp
- samples/api/hello_triangle/hello_triangle.h
- samples/api/hello_triangle_1_3/hello_triangle_1_3.cpp
- samples/api/hello_triangle_1_3/hello_triangle_1_3.h
- samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp
- samples/api/hpp_hello_triangle_1_3/hpp_hello_triangle_1_3.cpp
- samples/extensions/full_screen_exclusive/full_screen_exclusive.cpp
- samples/extensions/full_screen_exclusive/full_screen_exclusive.h
- samples/extensions/shader_debugprintf/shader_debugprintf.cpp
- samples/extensions/shader_debugprintf/shader_debugprintf.h
- samples/performance/afbc/afbc.cpp
- samples/performance/afbc/afbc.h
- samples/performance/async_compute/async_compute.cpp
- samples/performance/async_compute/async_compute.h
- samples/performance/command_buffer_usage/command_buffer_usage.cpp
- samples/performance/command_buffer_usage/command_buffer_usage.h
- samples/performance/constant_data/constant_data.h
- samples/performance/multithreading_render_passes/multithreading_render_passes.cpp
- samples/performance/multithreading_render_passes/multithreading_render_passes.h
- samples/performance/render_passes/render_passes.cpp
- samples/tooling/profiles/profiles.cpp

</details>



This document provides an overview of the Vulkan Samples framework's core architecture, describing its main components and how they relate to each other. It covers the foundational layers of the framework that enable sample applications to interact with Vulkan. For specific subsystems, see [Platform Abstraction](#2.1), [Vulkan Abstractions](#2.2), [Resource Management](#2.3), [Rendering Pipeline](#2.4), and [GUI System](#2.5).

## Architectural Overview

The Vulkan Samples framework employs a layered architecture to make Vulkan development more accessible while still allowing for fine-grained control when needed. The architecture follows a hierarchical pattern where higher-level components depend on lower-level ones.

The framework supports two distinct binding types: a C-style API (standard Vulkan) and a C++-style API (using `vulkan.hpp`). This is managed via the `vkb::BindingType` enumeration [framework/common/helpers.h:24-28]().

Title: Framework Component Hierarchy
```mermaid
flowchart TD
    subgraph "Application Layer"
        Platform["vkb::Platform"] --> Application["vkb::Application"]
        Platform --> Window["vkb::Window"]
    end
    
    subgraph "Sample Framework"
        VulkanSample["vkb::VulkanSample&lt;bindingType&gt;"] 
        VulkanSample --> ApiVulkanSample["vkb::ApiVulkanSample"]
        VulkanSample --> HPPApiVulkanSample["vkb::HPPApiVulkanSample"]
    end
    
    subgraph "Core Vulkan Abstractions"
        Instance["vkb::core::Instance"]
        PhysicalDevice["vkb::core::PhysicalDevice"]
        Device["vkb::core::Device"]
        CommandPool["vkb::core::CommandPool"]
        CommandBuffer["vkb::core::CommandBuffer"]
        Buffer["vkb::core::Buffer"]
        Image["vkb::core::Image"]
    end
    
    subgraph "Rendering System"
        RenderContext["vkb::rendering::RenderContext"] 
        RenderFrame["vkb::rendering::RenderFrame"]
        RenderTarget["vkb::rendering::RenderTarget"]
        RenderPipeline["vkb::rendering::RenderPipeline"]
    end
    
    Application --> VulkanSample
    VulkanSample --> RenderContext
    VulkanSample --> Device
    RenderContext --> RenderFrame
    RenderContext --> RenderTarget
    RenderContext --> Device
    RenderFrame --> CommandBuffer
    Device --> Instance
    Device --> PhysicalDevice
    Device --> CommandPool
    CommandPool --> CommandBuffer
    Device --> Buffer
    Device --> Image
```
Sources: [framework/vulkan_sample.h:125-146](), [framework/CMakeLists.txt:206-250](), [framework/vulkan_sample.h:35-103]()

## Framework Initialization and Execution Flow

The lifecycle of a Vulkan sample starts with the instantiation of a platform-specific `Platform` (e.g., `WindowsPlatform`), which initializes the windowing system and logging [framework/vulkan_sample.h:42-46](). The platform then triggers the `VulkanSample::prepare()` sequence.

Title: Initialization and Main Loop Logic
```mermaid
sequenceDiagram
    participant Platform as vkb::Platform
    participant Sample as vkb::VulkanSample
    participant Device as vkb::core::Device
    participant Context as vkb::rendering::RenderContext
    
    Platform->>Platform: initialize()
    Platform->>Sample: prepare()
    Sample->>Sample: create_instance()
    Sample->>Sample: create_device()
    Device->>Device: initialize extensions and queues
    Sample->>Sample: create_render_context()
    Context->>Context: prepare() / swapchain init
    Platform->>Platform: main_loop()
    loop For each frame
        Platform->>Sample: update(delta_time)
        Sample->>Context: begin()
        Sample->>Sample: draw()
        Sample->>Context: submit()
    end
```
Sources: [framework/vulkan_sample.h:42-64](), [framework/vulkan_sample.h:67-86](), [samples/performance/command_buffer_usage/command_buffer_usage.cpp:105-143]()

## Core Components

### VulkanSample

The `VulkanSample` class template (`vkb::VulkanSample<bindingType>`) serves as the foundation for all sample applications [framework/vulkan_sample.h:125-126](). It provides the basic structure for interacting with Vulkan, including template aliases that switch between C and C++ types based on the `bindingType` [framework/vulkan_sample.h:136-147]().

Key methods:
- `prepare()`: Orchestrates the creation of Instance, Surface, and Device [framework/vulkan_sample.h:52-64]().
- `update(float delta_time)`: Handles frame updates, script execution, and frame synchronization [framework/vulkan_sample.h:68-86]().
- `draw_renderpass()`: Manages the beginning and ending of a standard RenderPass [framework/vulkan_sample.h:88-92]().

### Instance and Device Management

The framework provides specialized wrappers for core Vulkan objects to handle indexing, hashing, and resource tracking:

- **Instance**: Responsible for API version checking, extension/layer validation, and `VkInstance` creation [framework/core/instance.h:55-79]().
- **PhysicalDevice**: Encapsulates properties, features, and memory properties of the selected GPU [framework/core/physical_device.h:32-50]().
- **Device**: Manages the logical `VkDevice`, queue allocation, and serves as a factory for buffers and images [framework/core/device.h:41-80]().

Title: Core Resource Relationship
```mermaid
classDiagram
    class InstanceC {
        -VkInstance handle
        +get_handle()
        +is_extension_enabled()
    }
    
    class PhysicalDeviceC {
        -VkPhysicalDevice handle
        +get_features()
        +get_properties()
    }
    
    class DeviceC {
        -VkDevice handle
        -PhysicalDeviceC gpu
        +get_queue_by_flags()
        +create_internal_command_pool()
    }
    
    InstanceC --> PhysicalDeviceC : enumerates
    DeviceC --> PhysicalDeviceC : wraps
```
Sources: [framework/core/instance.h:55-105](), [framework/core/device.h:41-100](), [samples/tooling/profiles/profiles.cpp:129-135]()

### Command Execution Model

The framework uses a `CommandPool` and `CommandBuffer` abstraction to simplify command recording. `RenderFrame` objects own these pools to ensure thread-safety and efficient reuse across multiple frames in flight [framework/vulkan_sample.h:96-102]().

## Parallel Implementations (C and C++ API)

The framework is uniquely designed to support both the Vulkan C API and the `vulkan.hpp` C++ bindings through a unified template structure.

| Feature | C API Entity | C++ API Entity |
| :--- | :--- | :--- |
| **Base Sample** | `vkb::ApiVulkanSample` | `vkb::HPPApiVulkanSample` |
| **Instance** | `vkb::core::InstanceC` | `vkb::core::InstanceCpp` |
| **Device** | `vkb::core::DeviceC` | `vkb::core::DeviceCpp` |
| **Render Context** | `vkb::rendering::RenderContextC` | `vkb::rendering::RenderContextCpp` |

Sources: [framework/vulkan_sample.h:136-152](), [framework/core/instance.h:107-108](), [framework/CMakeLists.txt:44-51]()

## Rendering Architecture

The rendering system is built around the `RenderContext`, which manages a set of `RenderFrame` objects corresponding to the swapchain images [framework/vulkan_sample.h:95-97]().

- **RenderContext**: Orchestrates frame acquisition and submission [framework/vulkan_sample.h:77-86]().
- **RenderFrame**: Acts as a container for per-frame resources like command buffers, fences, and semaphores [framework/vulkan_sample.h:96]().
- **RenderTarget**: Defines the set of images (color, depth) that a render pass outputs to [framework/vulkan_sample.h:97]().
- **RenderPipeline**: Holds a collection of `Subpass` objects that define the actual drawing commands [framework/vulkan_sample.h:98]().

## Support Systems

### GUI and Statistics
The framework integrates **Dear ImGui** for real-time control and **HWCPipe** for hardware performance counter collection.
- **Gui**: Managed via `vkb::Gui`, providing an overlay for sample options [framework/vulkan_sample.h:24]().
- **Stats**: Collected via `vkb::Stats` (or `vkb::stats::HPPStats`), tracking frame times and CPU/GPU cycles [framework/vulkan_sample.h:105-137]().

Sources: [framework/vulkan_sample.h:105-137](), [samples/performance/command_buffer_usage/command_buffer_usage.cpp:76-78]()

For detailed deep-dives into these components, refer to the child pages:
- [Platform Abstraction](#2.1)
- [Vulkan Abstractions](#2.2)
- [Resource Management](#2.3)
- [Rendering Pipeline](#2.4)
- [GUI System](#2.5)

---

