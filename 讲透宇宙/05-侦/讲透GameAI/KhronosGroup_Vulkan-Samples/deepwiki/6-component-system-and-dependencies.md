<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/Vulkan-Samples · page 6 Component System and Dependencies · fetched 2026-11-12 -->

# Component System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- CMakeLists.txt
- antora/modules/ROOT/nav.adoc
- bldsys/cmake/component_helper.cmake
- bldsys/cmake/sample_helper.cmake
- components/CMakeLists.txt
- components/android/CMakeLists.txt
- components/android/include/android/context.hpp
- components/android/src/entrypoint.cpp
- components/core/CMakeLists.txt
- components/core/include/core/platform/context.hpp
- components/core/include/core/util/hash.hpp
- components/core/include/core/util/strings.hpp
- components/core/src/strings.cpp
- samples/CMakeLists.txt
- samples/README.adoc
- samples/extensions/README.adoc
- samples/extensions/open_gl_interop/CMakeLists.txt
- samples/extensions/open_gl_interop/open_gl_interop.cpp
- samples/extensions/open_gl_interop/open_gl_interop.h
- samples/extensions/tensor_and_data_graph/README.adoc
- third_party/CMakeLists.txt

</details>



This page documents the modular architecture of the Vulkan Samples repository, its management of external libraries, and how it handles Vulkan extensions. The framework is designed to be highly modular, using a custom component registration system and a structured approach to third-party integration.

## Component System Overview

The Vulkan Samples framework utilizes a component-based architecture to organize functionality into discrete, reusable units. This modularity is managed through CMake helpers that define how libraries are linked and how headers are exposed.

For details, see [Component System](#6.1).

### The vkb__register_component System
The core of the modularity is the `vkb__register_component` CMake function. It automatically handles the creation of `STATIC` or `INTERFACE` libraries based on the presence of source files and manages the `vkb__` prefixing convention for targets.

```mermaid
graph TD
    subgraph "Build Entity Space"
        Register["vkb__register_component()"]
        MasterTarget["vkb__components"]
    end

    subgraph "Code Entity Space"
        Core["vkb__core"]
        Filesystem["vkb__filesystem"]
        AndroidComp["vkb__android"]
    end

    Register -- "defines" --> Core
    Register -- "defines" --> Filesystem
    Register -- "adds to" --> MasterTarget
    Core -- "target_link_libraries" --> spdlog["spdlog::spdlog"]
    Filesystem -- "target_link_libraries" --> Core
```

- **vkb__core**: The foundation component providing logging, profiling, and platform context [components/core/CMakeLists.txt:17-34]().
- **vkb__components**: A master custom target that serves as a bucket for all registered components [bldsys/cmake/component_helper.cmake:18-19]().

Sources: [bldsys/cmake/component_helper.cmake:25-83](), [components/core/CMakeLists.txt:17-34]()

## Third-Party Libraries

The repository manages a significant number of external dependencies via git submodules located in the `third_party/` directory. These are integrated into the CMake build tree as either static libraries or interface targets.

For details, see [Third-Party Libraries](#6.2).

### Key Dependencies and Integration
The framework abstracts Vulkan loading and memory management through specific industry-standard libraries.

| Library | Code Identifier | Role | Integration Type |
| :--- | :--- | :--- | :--- |
| **volk** | `volk` | Vulkan meta-loader | STATIC [third_party/CMakeLists.txt:196]() |
| **VMA** | `vma` | Memory allocation | INTERFACE [third_party/CMakeLists.txt:94]() |
| **GLM** | `glm` | Mathematics | INTERFACE [third_party/CMakeLists.txt:24]() |
| **GLFW** | `glfw` | Windowing/Input | Submodule [third_party/CMakeLists.txt:391]() |
| **KTX** | `ktx` | Texture loading | STATIC [third_party/CMakeLists.txt:174]() |

```mermaid
flowchart LR
    subgraph "External Sources (.gitmodules)"
        VolkURL["https://github.com/zeux/volk"]
        VmaURL["https://github.com/GPUOpen-LibrariesAndSDKs/VulkanMemoryAllocator"]
    end

    subgraph "CMake Targets (third_party/CMakeLists.txt)"
        VolkTarget["add_library(volk STATIC)"]
        VmaTarget["add_library(vma INTERFACE)"]
    end

    VolkURL -.-> VolkTarget
    VmaURL -.-> VmaTarget
```

Sources: [.gitmodules:1-53](), [third_party/CMakeLists.txt:23-201]()

## Vulkan Extensions

The framework provides a robust system for demonstrating and testing Vulkan extensions. These samples are categorized separately from the basic API samples to highlight specific hardware or vendor-specific capabilities.

For details, see [Vulkan Extensions](#6.3).

### Extension Categories
Samples are organized by the specific extension they demonstrate, often requiring specific device extensions to be enabled during initialization.

- **Ray Tracing**: Demonstrates `VK_KHR_ray_tracing_pipeline` and `VK_KHR_acceleration_structure` [samples/extensions/README.adoc:91-108]().
- **Dynamic Rendering**: Showcases `VK_KHR_dynamic_rendering` to simplify render pass management [samples/extensions/README.adoc:33-46]().
- **Interoperability**: Examples like `open_gl_interop` demonstrate sharing resources between Vulkan and OpenGL using external memory/semaphore extensions [samples/extensions/open_gl_interop/open_gl_interop.cpp:121-126]().
- **Machine Learning**: Demonstrates `VK_ARM_tensors` and `VK_ARM_data_graph` for dataflow graph execution [samples/extensions/tensor_and_data_graph/README.adoc:22-28]().

### Sample Registration
Extensions are registered using the `add_sample` or `add_sample_with_tags` macros, which handle the inclusion of shader files and linking against the framework [bldsys/cmake/sample_helper.cmake:24-116]().

Sources: [samples/CMakeLists.txt:63-99](), [samples/extensions/README.adoc:22-115](), [samples/extensions/open_gl_interop/open_gl_interop.cpp:116-126]()

---

