<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/Vulkan-Samples · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.adoc
- antora/CMakeLists.txt
- antora/antora.yml
- antora/modules/ROOT/nav.adoc
- app/main.cpp
- framework/README.adoc
- framework/platform/unix/unix_platform.cpp
- samples/CMakeLists.txt
- samples/README.adoc
- samples/extensions/README.adoc
- samples/extensions/tensor_and_data_graph/README.adoc
- third_party/README.adoc

</details>



The Vulkan Samples repository is a comprehensive collection of resources designed to help developers create optimized Vulkan applications. It serves as both a learning tool for those new to the API and a high-performance reference for experienced engineers. All samples are built upon a common framework that abstracts platform-specific code and repetitive Vulkan boilerplate, allowing the sample code to focus on specific features or optimization techniques.

The project requires a compiler supporting at least C++20 and a device compatible with Vulkan 1.1 or newer [README.adoc:55-58]().

## Repository Structure

The repository is organized into several key functional areas:

1.  **Framework**: Contains the base classes, Vulkan object wrappers, and common utilities for asset loading (glTF, KTX) and resource caching [framework/README.adoc:23-26]().
2.  **Samples**: The core content, categorized by intent (API usage, Extensions, Performance, etc.) [samples/README.adoc:30-47]().
3.  **Platform Layer**: Abstractions for Windows, Linux, macOS, iOS, and Android [app/main.cpp:29-41]().
4.  **Third-party**: External dependencies such as `volk`, `VMA`, `glfw`, and `glm` [third_party/README.adoc:23-43]().

### Sample Categories

Samples are discovered and registered via CMake and grouped into the following categories:

| Category | Purpose | Examples |
| :--- | :--- | :--- |
| **API** | Fundamental Vulkan usage and patterns | `hello_triangle`, `texture_loading` |
| **Extensions** | Implementation of specific Vulkan extensions | `ray_tracing_basic`, `dynamic_rendering` |
| **Performance** | Best practices with real-time profiling (HWCPipe) | `subpasses`, `pipeline_cache`, `afbc` |
| **Tooling** | Integration with ecosystem tools | `profiles` |
| **HPP** | Samples using the `Vulkan-Hpp` C++ bindings | `hpp_hello_triangle`, `hpp_compute_nbody` |

Sources: [samples/CMakeLists.txt:50-148](). [samples/README.adoc:30-47]().

For a detailed breakdown of the file system, see [Repository Structure](#1.2).

## High-Level Architecture

The framework utilizes a platform abstraction layer to initialize the application and manage the main loop across different operating systems.

### System Entry Point
The `CUSTOM_MAIN` macro initializes the `vkb::filesystem` and selects the appropriate `Platform` implementation based on the target environment [app/main.cpp:43-61]().

```mermaid
flowchart TD
    subgraph "Entry Point [app/main.cpp]"
        Main["CUSTOM_MAIN(context)"]
        FS["vkb::filesystem::init_with_context"]
    end

    subgraph "Platform Abstraction"
        Platform["vkb::Platform"]
        WinP["vkb::WindowsPlatform"]
        UnixP["vkb::UnixPlatform"]
        AndP["vkb::AndroidPlatform"]
    end

    subgraph "Windowing [framework/platform/]"
        GLFW["vkb::GlfwWindow"]
        Headless["vkb::HeadlessWindow"]
    end

    Main --> FS
    Main --> Platform
    Platform -- inherits --> WinP
    Platform -- inherits --> UnixP
    Platform -- inherits --> AndP
    
    UnixP -- creates --> GLFW
    UnixP -- creates --> Headless
```
Sources: [app/main.cpp:43-72](). [framework/platform/unix/unix_platform.cpp:51-61]().

## Sample Class Hierarchy

The framework provides two primary paths for sample development: a high-level abstraction and a low-level API-centric approach. Both support standard C and `Vulkan-Hpp` bindings [framework/README.adoc:32-55]().

```mermaid
classDiagram
    class VulkanSample {
        <<Abstract>>
        #prepare(options)
        #update(delta_time)
        #draw_gui()
    }
    
    class ApiVulkanSample {
        #VkDevice device
        #VkQueue queue
        #VkRenderPass render_pass
        +render(delta_time)*
    }

    class HPPApiVulkanSample {
        #vk::Device device
        #vk::Queue queue
        +render(delta_time)*
    }

    class ConcreteSample {
        +prepare(options)
        +render(delta_time)
    }

    VulkanSample <|-- ApiVulkanSample
    VulkanSample <|-- HPPApiVulkanSample
    ApiVulkanSample <|-- ConcreteSample
    HPPApiVulkanSample <|-- "HPP Concrete Sample"
```
Sources: [framework/README.adoc:32-55](). [samples/CMakeLists.txt:125-146]().

## Common Framework Concepts

*   **Extensions**: Enabled in the sample constructor using `add_instance_extension` or `add_device_extension`. The `volk` loader automatically manages function pointers [framework/README.adoc:58-74]().
*   **Asset Loading**: Built-in support for glTF models via `load_scene` and KTX textures via `load_texture` [framework/README.adoc:140-194]().
*   **Shaders**: Textual GLSL shaders are loaded and compiled to SPIR-V at runtime [framework/README.adoc:203-207]().
*   **GUI**: Integrated `Dear ImGui` for real-time controls and debug information [framework/README.adoc:107-111]().

## Building and Usage

The samples are built using CMake. On desktop platforms, they can be run from the command line to trigger specific samples or batch modes [README.adoc:142-173]().

*   **Run a sample**: `vulkan_samples sample <sample_id>`
*   **Benchmark mode**: `vulkan_samples sample <sample_id> --benchmark`
*   **Headless**: Supports `VK_EXT_headless_surface` for environments without a GPU [README.adoc:161-166]().

For platform-specific prerequisites and build commands, see [Getting Started](#1.1).

## Next Steps

*   [Getting Started](#1.1) — Detailed build instructions for Windows, Linux, Android, and iOS.
*   [Repository Structure](#1.2) — In-depth look at the directory organization and framework components.
*   [Core Framework Architecture](#2) — Deep dive into the rendering pipeline and Vulkan abstractions.

---

