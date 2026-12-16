<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/Vulkan-Samples · page 8 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .gitmodules
- CMakeLists.txt
- antora/modules/ROOT/nav.adoc
- app/plugins/screenshot/screenshot.cpp
- app/plugins/screenshot/screenshot.h
- app/plugins/user_interface_options/user_interface_options.cpp
- bldsys/cmake/component_helper.cmake
- bldsys/cmake/sample_helper.cmake
- components/core/CMakeLists.txt
- components/core/include/core/util/error.hpp
- framework/CMakeLists.txt
- framework/api_vulkan_sample.cpp
- framework/api_vulkan_sample.h
- framework/common/error.h
- framework/common/utils.cpp
- framework/common/utils.h
- framework/core/instance.h
- framework/core/shader_module.h
- framework/gltf_loader.cpp
- framework/gui.h
- framework/hpp_api_vulkan_sample.cpp
- framework/hpp_api_vulkan_sample.h
- framework/platform/android/android_platform.cpp
- framework/platform/platform.cpp
- framework/platform/platform.h
- framework/platform/plugins/plugin.h
- framework/platform/plugins/plugin_base.h
- framework/scene_graph/components/hpp_image.cpp
- framework/scene_graph/components/hpp_image.h
- framework/scene_graph/components/image.cpp
- framework/scene_graph/components/image.h
- framework/scene_graph/components/image/astc.cpp
- framework/scene_graph/components/image/ktx.cpp
- framework/stats/hwcpipe_stats_provider.cpp
- framework/stats/hwcpipe_stats_provider.h
- framework/stats/stats.cpp
- framework/stats/stats.h
- framework/stats/stats_common.h
- framework/stats/stats_provider.cpp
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
- samples/extensions/open_gl_interop/CMakeLists.txt
- samples/extensions/open_gl_interop/open_gl_interop.cpp
- samples/extensions/open_gl_interop/open_gl_interop.h
- samples/extensions/ray_tracing_basic/ray_tracing_basic.cpp
- samples/extensions/ray_tracing_extended/ray_tracing_extended.cpp
- samples/extensions/ray_tracing_position_fetch/ray_tracing_position_fetch.cpp
- samples/extensions/ray_tracing_reflection/ray_tracing_reflection.cpp
- samples/extensions/ray_tracing_reflection/ray_tracing_reflection.h
- samples/extensions/shader_debugprintf/shader_debugprintf.cpp
- samples/extensions/shader_debugprintf/shader_debugprintf.h
- samples/extensions/tensor_and_data_graph/README.adoc
- samples/extensions/tensor_and_data_graph/compute_shaders_with_tensors/CMakeLists.txt
- samples/extensions/tensor_and_data_graph/compute_shaders_with_tensors/README.adoc
- samples/extensions/tensor_and_data_graph/compute_shaders_with_tensors/compute_shaders_with_tensors.cpp
- samples/extensions/tensor_and_data_graph/compute_shaders_with_tensors/compute_shaders_with_tensors.h
- samples/extensions/tensor_and_data_graph/compute_shaders_with_tensors/images/flow.dot
- samples/extensions/tensor_and_data_graph/compute_shaders_with_tensors/images/flow.svg
- samples/extensions/tensor_and_data_graph/graph_constants/graph_constants.cpp
- samples/extensions/tensor_and_data_graph/simple_tensor_and_data_graph/simple_tensor_and_data_graph.cpp
- samples/general/mobile_nerf_rayquery/mobile_nerf_rayquery.cpp
- samples/general/mobile_nerf_rayquery/mobile_nerf_rayquery.h
- samples/performance/afbc/afbc.cpp
- samples/performance/afbc/afbc.h
- samples/performance/async_compute/async_compute.cpp
- samples/performance/async_compute/async_compute.h
- samples/performance/command_buffer_usage/command_buffer_usage.cpp
- samples/performance/command_buffer_usage/command_buffer_usage.h
- samples/performance/constant_data/constant_data.h
- samples/performance/image_compression_control/image_compression_control.cpp
- samples/performance/multithreading_render_passes/multithreading_render_passes.cpp
- samples/performance/multithreading_render_passes/multithreading_render_passes.h
- samples/performance/render_passes/render_passes.cpp
- samples/tooling/profiles/profiles.cpp
- shaders/ray_tracing_basic/glsl/raygen.rgen
- shaders/ray_tracing_basic/glsl/raygen.rgen.spv
- shaders/ray_tracing_basic/hlsl/raygen.rgen.hlsl
- shaders/ray_tracing_extended/glsl/raygen.rgen
- shaders/ray_tracing_extended/glsl/raygen.rgen.spv
- shaders/ray_tracing_extended/hlsl/raygen.rgen.hlsl
- shaders/ray_tracing_reflection/raygen.rgen
- third_party/CMakeLists.txt

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the Vulkan Samples repository. It serves as a technical reference for onboarding engineers to understand how Vulkan concepts are mapped to specific framework implementations.

## Core Framework Terms

### BindingType
A template parameter used throughout the framework to switch between the standard Vulkan C API (`BindingType::C`) and the Vulkan-Hpp C++ bindings (`BindingType::Cpp`). This allows the framework to support both styles of development while sharing core logic.
*   **Implementation:** Defined as an enum used in template specialization for samples and render contexts [framework/vulkan_sample.h:115-124]().

### Platform
The abstraction layer responsible for window creation, input handling, and the main loop across different operating systems (Windows, Android, Linux, macOS, iOS).
*   **Key Class:** `vkb::Platform` [framework/platform/platform.h:43-46]().
*   **Key Function:** `Platform::initialize` sets up logging, plugins, and windowing [framework/platform/platform.cpp:48-163]().

### VulkanSample / VulkanSampleCpp
The base classes for all samples. They manage the high-level lifecycle including `prepare()`, `update()`, and `finish()`.
*   **Implementation:** `VulkanSample` is the base template [framework/vulkan_sample.h:125-152]().
*   **Lifecycle:** `prepare()` handles instance and surface creation, while specific samples override it to create devices and pipelines [framework/vulkan_sample.h:49-64]().

### RenderContext
A high-level object that manages the swapchain and the lifecycle of a frame. It acts as a factory for `RenderFrame` objects and handles surface resizing.
*   **Key Class:** `vkb::rendering::RenderContext` [framework/vulkan_sample.h:115-117]().
*   **Data Flow:** It orchestrates the transition between frames and manages the `RenderTarget` for the current swapchain image [framework/vulkan_sample.h:77-85]().

### RenderFrame
Represents the resources required for a single frame in flight. This includes command pools, descriptor pools, and fences to ensure the CPU does not overwrite resources currently in use by the GPU.
*   **Implementation:** [framework/CMakeLists.txt:108-108]().

## Code Entity Space Mapping

The following diagram bridges the gap between high-level Vulkan concepts and the specific classes used in the framework to manage them.

**Diagram: Mapping Vulkan Concepts to Framework Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Vulkan Instance"]
        B["GPU / Physical Device"]
        C["Logical Device"]
        D["Memory Allocation"]
        E["Drawing Commands"]
    end

    subgraph "Code Entity Space"
        A1["vkb::core::Instance"]
        B1["vkb::core::PhysicalDevice"]
        C1["vkb::core::Device"]
        D1["VMA (vk_mem_alloc.h)"]
        E1["vkb::core::CommandBuffer"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1

    A1 --> B1
    B1 --> C1
    C1 --> E1
    C1 -.-> D1
```
*Sources: [framework/core/instance.h:208-208](), [framework/core/physical_device.h:209-209](), [framework/core/device.h:210-210](), [framework/core/command_buffer.h:222-222](), [framework/api_vulkan_sample.cpp:29-30]().*

## Scene Graph & Resource Management

### sg::Scene (Scene Graph)
The framework uses a component-based scene graph to manage 3D assets. Nodes in the graph can have components like Meshes, Cameras, and Lights.
*   **Implementation:** Found in the `vkb::sg` namespace [framework/scene_graph/scene.h:132-132]().
*   **Components:** Common components include `Transform`, `Mesh`, and `PBRMaterial` [framework/CMakeLists.txt:140-179]().

### GLTF Loader
A utility that uses `tinygltf` to load 3D models and convert them into the framework's `sg::Scene` format.
*   **Key Class:** `vkb::GLTFLoader` [framework/gltf_loader.h:28-28]().
*   **Implementation:** Handles mapping GLTF attributes to Vulkan formats [framework/gltf_loader.cpp:151-205]().

### ResourceCache
A system that prevents redundant creation of Vulkan objects (like Descriptor Set Layouts, Pipeline Layouts, and Render Passes) by hashing their creation info and returning existing handles if available.
*   **Implementation:** `vkb::ResourceCache` [framework/resource_cache.h:35-35]().

## Sample Categories

The repository organizes samples into distinct categories based on their purpose:

| Category | Description | Examples |
| :--- | :--- | :--- |
| **API** | Basic usage of the Vulkan API. | `hello_triangle`, `texture_loading` |
| **Extensions** | Demonstrates specific Vulkan extensions. | `ray_tracing_basic`, `dynamic_rendering` |
| **Performance** | Best practices for GPU optimization. | `subpasses`, `pipeline_barriers`, `afbc` |
| **HPP** | Samples using the `vulkan.hpp` C++ bindings. | `hpp_hello_triangle`, `hpp_compute_nbody` |

*Sources: [samples/CMakeLists.txt:51-148](), [antora/modules/ROOT/nav.adoc:21-110]().*

## Execution Flow Diagram

The following diagram illustrates the interaction between the `Platform`, the `VulkanSample`, and the `RenderContext` during a standard frame update.

**Diagram: Frame Execution Lifecycle**
```mermaid
sequenceDiagram
    participant P as Platform
    participant S as VulkanSample
    participant RC as RenderContext
    participant G as GUI/Stats

    P->>S: update(delta_time)
    S->>S: update_scene()
    S->>RC: begin_frame()
    RC->>RC: acquire_next_image()
    S->>S: request_command_buffer()
    S->>G: update_stats_and_gui()
    S->>S: draw_render_pass()
    S->>RC: submit_and_present()
    RC->>P: frame_complete
```
*Sources: [framework/vulkan_sample.h:67-85](), [framework/platform/platform.cpp:191-248](), [framework/api_vulkan_sample.cpp:101-116]().*

## Jargon & Abbreviations

*   **VMA:** Vulkan Memory Allocator. A library used by the framework to simplify GPU memory management [framework/api_vulkan_sample.cpp:29-30]().
*   **HPP:** Refers to the Vulkan-Hpp C++ bindings [framework/vulkan_sample.h:44-44]().
*   **WSI:** Window System Integration. Refers to the surface extensions (e.g., `VK_KHR_win32_surface`) [samples/api/hello_triangle/hello_triangle.cpp:137-153]().
*   **AFBC:** Arm Frame Buffer Compression. A lossless compression format demonstrated in performance samples [samples/CMakeLists.txt:115-115]().
*   **SPIRV-Reflection:** The process of extracting shader input/output information from SPIR-V binaries at runtime [framework/spirv_reflection.h:27-27]().

## Build System Components

*   **scan_dirs:** A CMake function used to automatically discover samples in the `samples/` directory tree [samples/CMakeLists.txt:21-23]().
*   **VKB_BUILD_SAMPLES:** A CMake option to toggle whether individual samples are compiled [CMakeLists.txt:148-151]().
*   **VKB_DEBUG:** A compile definition enabled for debug builds to activate validation layers and internal logging [CMakeLists.txt:105-106]().

*Sources: [samples/CMakeLists.txt:21-47](), [CMakeLists.txt:105-151]().*