<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/Vulkan-Samples · page 3 Sample Framework · fetched 2026-11-12 -->

# Sample Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- antora/modules/ROOT/nav.adoc
- app/plugins/user_interface_options/user_interface_options.cpp
- framework/api_vulkan_sample.cpp
- framework/api_vulkan_sample.h
- framework/core/instance.h
- framework/gui.h
- framework/hpp_api_vulkan_sample.cpp
- framework/hpp_api_vulkan_sample.h
- framework/vulkan_sample.h
- samples/CMakeLists.txt
- samples/README.adoc
- samples/api/hello_triangle/hello_triangle.cpp
- samples/api/hello_triangle/hello_triangle.h
- samples/api/hello_triangle_1_3/hello_triangle_1_3.cpp
- samples/api/hello_triangle_1_3/hello_triangle_1_3.h
- samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp
- samples/api/hpp_hello_triangle_1_3/hpp_hello_triangle_1_3.cpp
- samples/extensions/README.adoc
- samples/extensions/full_screen_exclusive/full_screen_exclusive.cpp
- samples/extensions/full_screen_exclusive/full_screen_exclusive.h
- samples/extensions/shader_debugprintf/shader_debugprintf.cpp
- samples/extensions/shader_debugprintf/shader_debugprintf.h
- samples/extensions/tensor_and_data_graph/README.adoc
- samples/tooling/profiles/profiles.cpp

</details>



The Sample Framework provides a foundation for building Vulkan samples, abstracting away the boilerplate code needed for Vulkan applications. This allows sample developers to focus on demonstrating specific Vulkan features rather than dealing with basic initialization and setup.

The framework supports both C-style and C++-style Vulkan API usage through two primary base classes:
- `ApiVulkanSample` for C-style Vulkan API.
- `HPPApiVulkanSample` for C++-style Vulkan API (using `Vulkan-Hpp` bindings).

## Architecture Overview

The framework follows a hierarchical design that promotes code reuse while offering flexibility for different programming styles and sample requirements.

### Class Hierarchy

```mermaid
graph TD
    subgraph "Platform Layer"
        Application["vkb::Application"]
    end

    subgraph "Framework Base"
        VulkanSample["vkb::VulkanSample&lt;BindingType&gt;"]
    end

    subgraph "Specialized Base Classes"
        VulkanSampleC["vkb::VulkanSampleC"]
        VulkanSampleCpp["vkb::VulkanSampleCpp"]
        ApiVulkanSample["ApiVulkanSample"]
        HPPApiVulkanSample["HPPApiVulkanSample"]
    end

    Application --> |"inherits"| VulkanSample
    VulkanSample --> |"BindingType::C"| VulkanSampleC
    VulkanSample --> |"BindingType::Cpp"| VulkanSampleCpp
    
    VulkanSampleC --> |"inherits"| ApiVulkanSample
    VulkanSampleCpp --> |"inherits"| HPPApiVulkanSample
    
    ApiVulkanSample --> HelloTriangle["HelloTriangle (C)"]
    HPPApiVulkanSample --> HPPHelloTriangle["HPPHelloTriangle (C++)"]
```

Sources: [framework/vulkan_sample.h:125-148](), [framework/api_vulkan_sample.h:104-105](), [framework/hpp_api_vulkan_sample.h:64-65]()

The `VulkanSample` class is a template specialized via the `vkb::BindingType` enum to work with both C-style and C++-style Vulkan APIs. `ApiVulkanSample` and `HPPApiVulkanSample` extend this base functionality to provide a complete framework for creating samples with their respective API styles.

### Key Components

The framework bridges high-level application logic to low-level Vulkan entities using specialized managers and wrappers.

```mermaid
graph LR
    subgraph "Framework Logic"
        VS["VulkanSample"]
        RC["RenderContext"]
        SC["vkb::sg::Scene"]
    end

    subgraph "Vulkan Entities"
        VI["VkInstance / vk::Instance"]
        VD["VkDevice / vk::Device"]
        VSC["VkSwapchainKHR"]
        VRP["VkRenderPass"]
    end

    VS -- "manages" --> VI
    VS -- "owns" --> RC
    RC -- "controls" --> VSC
    VS -- "uses" --> VD
    
    subgraph "ApiVulkanSample / HPPApiVulkanSample"
        AVS["ApiVulkanSample"]
        AVS -- "defines" --> VRP
        AVS -- "utility" --> LS["load_shader()"]
        AVS -- "utility" --> LM["load_model()"]
    end
```

Sources: [framework/vulkan_sample.h:38-103](), [framework/api_vulkan_sample.h:130-186](), [framework/hpp_api_vulkan_sample.h:87-146]()

## Base Classes

### VulkanSample

`VulkanSample` is the core template class that serves as the foundation for all samples. It handles:
- Vulkan instance and device creation via `create_instance` and `create_device` [framework/vulkan_sample.h:167-176]().
- Physical device selection and surface management.
- Render context setup via `create_render_context` [framework/vulkan_sample.h:178-183]().
- GUI management and statistics gathering via `StatsType` [framework/vulkan_sample.h:137-137]().

For details, see [ApiVulkanSample and HPPApiVulkanSample](#3.1).

### ApiVulkanSample

The `ApiVulkanSample` class extends `VulkanSampleC` to provide C-style API functionality. It manages the standard rendering lifecycle including:
- **Synchronization**: Handles `semaphores.acquired_image_ready` and `semaphores.render_complete` [framework/api_vulkan_sample.cpp:45-52]().
- **Resource Loading**: Provides helpers like `load_texture` [framework/api_vulkan_sample.h:223-223]() and `load_model` [framework/api_vulkan_sample.h:239-245]().
- **Pipeline State**: Manages `pipeline_cache` and `render_pass` [framework/api_vulkan_sample.h:151-172]().

Sources: [framework/api_vulkan_sample.h:104-186](), [framework/api_vulkan_sample.cpp:32-79]()

### HPPApiVulkanSample

The `HPPApiVulkanSample` class mirrors `ApiVulkanSample` but uses the `vulkan.hpp` C++ bindings. It provides equivalent functionality (swapchain management, command pools, synchronization) using modern C++ types like `vk::Semaphore` and `vk::CommandBuffer` [framework/hpp_api_vulkan_sample.h:87-146]().

Sources: [framework/hpp_api_vulkan_sample.h:64-85](), [framework/hpp_api_vulkan_sample.cpp:26-69]()

## Sample Lifecycle

The framework automates the transition from platform initialization to the render loop.

1.  **Initialization**: `VulkanSample::prepare()` performs common setup (Instance, Surface, Physical Device) [framework/vulkan_sample.h:52-53](). Specific samples then initialize their `Device`, `Swapchain`, and `RenderPipeline` [framework/vulkan_sample.h:54-64]().
2.  **Update Loop**: Rendering happens in `update()`. Samples override this to handle input (e.g., camera movement) and then call `render()` [framework/api_vulkan_sample.cpp:101-116]().
3.  **Frame Rendering**: Includes acquiring an image from the `RenderContext`, requesting a `CommandBuffer`, updating `GUI`, and submitting to the `queue` [framework/vulkan_sample.h:72-85]().

Sources: [framework/vulkan_sample.h:40-92](), [framework/api_vulkan_sample.cpp:101-116]()

## Sample Categories

Samples are organized by their primary purpose and registered in the build system via `samples/CMakeLists.txt`.

| Category | Directory | Description |
| :--- | :--- | :--- |
| **API** | `samples/api/` | Basic usage like `hello_triangle` and `texture_loading` [samples/CMakeLists.txt:51-62](). |
| **Extensions** | `samples/extensions/` | Features like `ray_tracing`, `mesh_shader`, and `dynamic_rendering` [samples/CMakeLists.txt:63-99](). |
| **Performance** | `samples/performance/` | Optimization techniques such as `pipeline_cache` and `msaa` [samples/CMakeLists.txt:100-121](). |
| **HPP** | Various | C++ variants of API and Performance samples [samples/CMakeLists.txt:125-146](). |

For details, see [Sample Categories](#3.2).

## Basic and Advanced Samples

The repository contains a wide range of samples from minimal setups to complex feature demonstrations.

-   **Basic Samples**: `HelloTriangle` serves as the entry point for both C [samples/api/hello_triangle/hello_triangle.cpp:89-180]() and C++ [samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp:154-197]().
-   **Advanced Samples**: Demonstrate complex features like `ray_tracing_basic` [samples/extensions/README.adoc:91-98](), `mesh_shader_culling` [samples/extensions/README.adoc:77-82](), and `profiles` for device setup [samples/tooling/profiles/profiles.cpp:65-136]().

For details, see [Basic Samples](#3.3) and [Advanced Samples](#3.4).

Sources: [samples/CMakeLists.txt:50-148](), [antora/modules/ROOT/nav.adoc:21-106]()

---

