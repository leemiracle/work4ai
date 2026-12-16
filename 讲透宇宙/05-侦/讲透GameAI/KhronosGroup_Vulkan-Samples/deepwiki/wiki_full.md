# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-Antora-doc.yml
- .github/workflows/build.yml
- .github/workflows/check.yml
- README.adoc
- antora/CMakeLists.txt
- antora/antora.yml
- app/CMakeLists.txt
- app/main.cpp
- bldsys/cmake/create_gradle_project.cmake
- bldsys/cmake/global_options.cmake
- bldsys/cmake/template/gradle/app.build.gradle.in
- bldsys/cmake/template/gradle/build.gradle.in
- bldsys/cmake/template/gradle/download_vvl.gradle
- bldsys/cmake/template/gradle/gradle-wrapper.jar
- bldsys/cmake/template/gradle/gradle-wrapper.properties.in
- bldsys/cmake/template/gradle/gradle.properties.in
- bldsys/cmake/template/gradle/gradlew
- bldsys/cmake/template/gradle/gradlew.bat
- docs/build.adoc
- framework/README.adoc
- framework/geometry/frustum.cpp
- framework/platform/unix/unix_platform.cpp
- third_party/README.adoc

</details>



This guide provides instructions for building and running the Vulkan Samples on various platforms including Windows, Linux, macOS, iOS, and Android. It covers prerequisites, CMake configuration options, and platform-specific build workflows.

## Prerequisites

Before building the Vulkan Samples, ensure your environment meets the following requirements:

| Requirement | Version | Notes |
|-------------|---------|-------|
| C++ Compiler | C++20 compatible | MSVC 2017+, GCC, or Clang [README.adoc:55-57]() |
| Vulkan SDK | 1.1+ | Some samples require higher versions or specific extensions [README.adoc:55-57]() |
| CMake | ≥ 3.12 | Minimum 3.16 for App project [app/CMakeLists.txt:18-18](); 3.24 for Apple [bldsys/cmake/global_options.cmake:35-35]() |
| Python | 3.x | Required for Android project generation and scripts [docs/build.adoc:164-164]() |
| Git LFS | Latest | Required to pull 3D assets and textures [README.adoc:81-83]() |

## Clone the Repository

The repository uses git submodules for dependencies and large assets. Use the `--recurse-submodules` flag to ensure all components are fetched.

```bash
git clone --recurse-submodules https://github.com/KhronosGroup/Vulkan-Samples.git
cd Vulkan-Samples
```

Sources: [README.adoc:85-90]()

## CMake Build Options

The build system provides several options to toggle features and validation layers. These can be set via `-D<OPTION>=<VALUE>` during the configuration step.

| Option | Default | Description |
|--------|---------|-------------|
| `VKB_BUILD_SAMPLES` | ON | Enable generation and building of Vulkan samples [bldsys/cmake/global_options.cmake:122-122]() |
| `VKB_BUILD_TESTS` | OFF | Build the test suite [bldsys/cmake/global_options.cmake:123-123]() |
| `VKB_VALIDATION_LAYERS` | OFF | Enable standard Vulkan validation layers [bldsys/cmake/global_options.cmake:117-117]() |
| `VKB_VALIDATION_LAYERS_GPU_ASSISTED` | OFF | Enable GPU-assisted validation [bldsys/cmake/global_options.cmake:118-118]() |
| `VKB_VALIDATION_LAYERS_BEST_PRACTICES` | OFF | Enable Best Practices validation [bldsys/cmake/global_options.cmake:119-119]() |
| `VKB_VALIDATION_LAYERS_SYNCHRONIZATION` | OFF | Enable Synchronization validation [bldsys/cmake/global_options.cmake:120-120]() |
| `VKB_VULKAN_DEBUG` | ON | Enable `VK_EXT_debug_utils` markers and labels [bldsys/cmake/global_options.cmake:121-121]() |
| `VKB_PROFILING` | OFF | Enable Tracy profiler integration [bldsys/cmake/global_options.cmake:127-127]() |
| `VKB_WSI_SELECTION` | XCB | Select WSI target for Linux (XCB, XLIB, WAYLAND, D2D) [bldsys/cmake/global_options.cmake:124-124]() |

Sources: [docs/build.adoc:26-106](), [bldsys/cmake/global_options.cmake:113-128]()

## Build System Architecture

The following diagram illustrates the relationship between the CMake build system, platform-specific generators, and the resulting application binaries.

### Build Workflow and Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User Configuration"]
        PlatformEnv["Platform Environment"]
    end

    subgraph "Code Entity Space (CMake/Scripts)"
        RootCMake["Root CMakeLists.txt"]
        GlobalOpts["bldsys/cmake/global_options.cmake"]
        AppCMake["app/CMakeLists.txt"]
        GenScript["scripts/generate.py"]
        GradleProj["bldsys/cmake/create_gradle_project.cmake"]
    end

    subgraph "Generated Artifacts"
        WinBin["vulkan_samples.exe (Windows)"]
        LinBin["vulkan_samples (Linux)"]
        AndroidAPK["vulkan_samples.apk (Android)"]
        iOSBundle["vulkan_samples.app (iOS)"]
    end

    UserConfig -- "defines" --> RootCMake
    RootCMake -- "includes" --> GlobalOpts
    GlobalOpts -- "configures" --> AppCMake
    
    AppCMake -- "MSVC/Ninja" --> WinBin
    AppCMake -- "Unix Makefiles" --> LinBin
    
    GenScript -- "calls" --> GradleProj
    GradleProj -- "generates" --> AndroidAPK
    
    AppCMake -- "Xcode" --> iOSBundle
```
Sources: [app/CMakeLists.txt:40-58](), [bldsys/cmake/create_gradle_project.cmake:47-48](), [.github/workflows/build.yml:13-198]()

## Platform Specific Instructions

### Windows
1. **Generate**: `cmake -G "Visual Studio 17 2022" -A x64 -S . -B build/windows` [docs/build.adoc:189-189]()
2. **Build**: `cmake --build build/windows --config Release --target vulkan_samples` [docs/build.adoc:199-199]()
3. **Run**: Use Visual Studio's "Local Windows Debugger" or run from the `build/windows/app/bin/release/` directory [docs/build.adoc:192-192]().

### Linux (Ubuntu)
1. **Dependencies**: `sudo apt install xorg-dev libglu1-mesa-dev` [.github/workflows/build.yml:31-31]()
2. **Generate**: `cmake -B build/ubuntu -DVKB_BUILD_SAMPLES=ON` [.github/workflows/build.yml:55-55]()
3. **Build**: `cmake --build build/ubuntu --target vulkan_samples --config Release` [.github/workflows/build.yml:56-56]()

### Android
The Android build uses a custom generation script to create a Gradle project that integrates with the CMake framework.

1. **Generate Project**: Run `./scripts/generate.py android` [.github/workflows/build.yml:155-155](). This executes `create_gradle_project.cmake` [bldsys/cmake/create_gradle_project.cmake:1-20]().
2. **Build APK**: Navigate to `build/android_gradle` and run `./gradlew app:assembleDebug` [.github/workflows/build.yml:158-159]().
3. **Validation Layers**: The build system automatically downloads the Vulkan Validation Layers (VVL) for Android via `download_vvl.gradle` [bldsys/cmake/template/gradle/download_vvl.gradle:51-57]().

### macOS / iOS
1. **MoltenVK**: On Apple platforms, the build system defaults to using MoltenVK for Vulkan-on-Metal support [bldsys/cmake/global_options.cmake:38-41]().
2. **iOS Build**:
   ```bash
   cmake -H"." -B"build/ios" -G Xcode -DCMAKE_SYSTEM_NAME=iOS -DCMAKE_OSX_SYSROOT=iphoneos -DCMAKE_OSX_DEPLOYMENT_TARGET=16.3
   cmake --build "build/ios" --target vulkan_samples --config Release
   ```
   Sources: [.github/workflows/build.yml:197-198]()

## First-Run Instructions

After building, the primary executable is `vulkan_samples`. 

### Command Line Usage
Run from the repository root to ensure assets are located correctly [README.adoc:144-146]().

* **Help**: `vulkan_samples --help` [README.adoc:150-150]()
* **Run Sample**: `vulkan_samples sample hello_triangle` [README.adoc:156-156]()
* **Benchmark**: `vulkan_samples sample afbc --benchmark --stop-after-frame 5000` [README.adoc:159-159]()
* **Headless**: `vulkan_samples sample compute_nbody --headless-surface --screenshot 5` [README.adoc:166-166]()

### Android Execution
To launch a specific sample via ADB:
```bash
adb shell am start-activity -n com.khronos.vulkan_samples/com.khronos.vulkan_samples.SampleLauncherActivity -e sample swapchain_images
```
Sources: [README.adoc:172-172]()

### Performance Data
On Android, you must disable security hardening to allow the hardware counter pipe (`HWCPipe`) to collect GPU data:
```bash
adb shell setprop security.perf_harden 0
```
Sources: [docs/build.adoc:151-151]()

## Third-Party Dependencies
The project integrates several key libraries as submodules or via CMake:
* **volk**: Meta-loader for Vulkan [third_party/README.adoc:42-42]()
* **VMA**: Vulkan Memory Allocator [third_party/README.adoc:41-41]()
* **GLFW**: Window and input management [third_party/README.adoc:28-28]()
* **ImGui**: Debug UI and controls [third_party/README.adoc:32-32]()
* **HWCPipe**: Hardware counter interface for performance samples [third_party/README.adoc:31-31]()

Sources: [third_party/README.adoc:23-44]()

---

# Page: Repository Structure

# Repository Structure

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



This page explains the organization of the Vulkan Samples repository, detailing the roles of top-level directories, the framework components, the sample categorization system, and how external dependencies are integrated.

## Top-Level Directory Structure

The repository is organized to separate the core Vulkan abstraction layer (the framework) from the individual educational samples and the third-party libraries they depend on.

| Directory | Role | Key Responsibility |
| :--- | :--- | :--- |
| `app/` | **Application Entry** | Contains the main executable logic that launches the sample browser or specific samples [app/CMakeLists.txt:154-154](). |
| `framework/` | **Core Engine** | The Vulkan abstraction layer providing resource management, swapchain handling, and scene graphs [CMakeLists.txt:146-146](). |
| `samples/` | **Educational Code** | Categorized Vulkan implementations demonstrating specific features or optimizations [samples/CMakeLists.txt:150-150](). |
| `components/` | **Modular Utilities** | New modular system for platform-agnostic utilities like logging and filesystem access [components/CMakeLists.txt:17-143](). |
| `shaders/` | **Shader Source** | Centralized repository for GLSL, HLSL, and Slang shader code [bldsys/cmake/sample_helper.cmake:74-91](). |
| `third_party/` | **Dependencies** | External libraries managed via git submodules [third_party/CMakeLists.txt:140-140](). |
| `assets/` | **Media Resources** | 3D models (glTF), textures (KTX/PNG), and environment maps [.gitmodules:40-43](). |
| `bldsys/` | **Build System** | CMake modules and helper scripts for cross-platform compilation [CMakeLists.txt:20-20](). |

### Repository Organization Diagram
The following diagram maps the physical directory structure to the logical code entities defined in the build system.

```mermaid
graph TD
    Root["Repository Root"]
    
    subgraph "Logic & Abstraction"
        Root --> Framework["framework/"]
        Framework --> RenderContext["RenderContext"]
        Framework --> ApiSample["ApiVulkanSample"]
    end

    subgraph "Modular Components"
        Root --> Components["components/"]
        Components --> VkbCore["vkb__core"]
        Components --> VkbFS["vkb__filesystem"]
    end

    subgraph "Sample Implementations"
        Root --> Samples["samples/"]
        Samples --> ApiCat["api/"]
        Samples --> PerfCat["performance/"]
        Samples --> ExtCat["extensions/"]
    end

    subgraph "External Integration"
        Root --> ThirdParty["third_party/"]
        ThirdParty --> Volk["volk (Meta-loader)"]
        ThirdParty --> VMA["vma (Allocator)"]
        ThirdParty --> KTX["ktx (Textures)"]
    end

    VkbCore -.-> |"Linked by"| Framework
    Framework -.-> |"Base for"| Samples
    ThirdParty -.-> |"Used by"| Framework
```
Sources: [CMakeLists.txt:139-155](), [components/CMakeLists.txt:17-18](), [samples/CMakeLists.txt:20-47]()

## The Component System

The repository uses a modular component architecture defined in `bldsys/cmake/component_helper.cmake`. This system allows the framework to remain lean while pulling in specific functionality (like Android-specific entry points or global logging) only when needed.

*   **Registration**: Components are defined using `vkb__register_component` [bldsys/cmake/component_helper.cmake:25-25]().
*   **Linkage**: The system automatically determines if a component should be a `STATIC` library (if it has source files) or an `INTERFACE` library (header-only) [bldsys/cmake/component_helper.cmake:41-60]().
*   **Standardization**: Every component is automatically assigned to the `components` IDE folder and includes a standard `include/` directory path [bldsys/cmake/component_helper.cmake:76-80]().

| Component | Description | Implementation |
| :--- | :--- | :--- |
| `vkb__core` | Fundamental utilities: strings, error handling, logging (spdlog), and profiling (Tracy) [components/core/CMakeLists.txt:17-34](). | `components/core/` |
| `vkb__android` | Android-specific platform context and JNI entry points [components/android/CMakeLists.txt:17-30](). | `components/android/` |

Sources: [bldsys/cmake/component_helper.cmake:1-84](), [components/core/CMakeLists.txt:1-34]()

## Sample Categorization

Samples are organized into subdirectories under `samples/` and are discovered dynamically by the build system [samples/CMakeLists.txt:29-43](). Each sample is registered using the `add_sample` or `add_sample_with_tags` CMake functions [bldsys/cmake/sample_helper.cmake:24-54]().

### Categories and Sorting
The samples are presented in a specific order in the application UI, defined by the `ORDER_LIST` in the samples configuration [samples/CMakeLists.txt:50-148]().

1.  **API Samples**: Focus on core Vulkan concepts like `hello_triangle`, `texture_loading`, and `compute_nbody` [samples/CMakeLists.txt:52-62]().
2.  **Extension Samples**: Demonstrate specific Vulkan extensions such as `VK_KHR_ray_tracing_pipeline` or `VK_KHR_dynamic_rendering` [samples/extensions/README.adoc:22-115]().
3.  **Performance Samples**: Focus on hardware-specific optimizations like `subpasses`, `pipeline_barriers`, and `multi_draw_indirect` [samples/CMakeLists.txt:100-121]().
4.  **HPP Samples**: C++ variants of the above samples using the `vulkan.hpp` bindings [samples/CMakeLists.txt:125-146]().

### Sample Metadata Flow
```mermaid
graph LR
    subgraph "Sample Definition"
        CMake["add_sample(ID 'hello_triangle' ...)"]
    end

    subgraph "Metadata Storage"
        Props["set_target_properties"]
        Props --> Cat["SAMPLE_CATEGORY"]
        Props --> Author["SAMPLE_AUTHOR"]
        Props --> Tags["SAMPLE_TAGS"]
    end

    subgraph "Binary Integration"
        Obj["Object Library"]
        App["vulkan_samples (Executable)"]
    end

    CMake --> Props
    Props --> Obj
    Obj --> App
```
Sources: [bldsys/cmake/sample_helper.cmake:178-189](), [samples/CMakeLists.txt:29-47]()

## Third-Party Dependencies

Dependencies are managed as git submodules and integrated via `third_party/CMakeLists.txt`. The repository avoids "hidden" dependencies by explicitly defining CMake targets for each.

*   **Vulkan Headers & Loader**: The project uses `volk` as a meta-loader to dynamically load Vulkan entry points [third_party/CMakeLists.txt:190-201]().
*   **Memory Management**: `VMA` (Vulkan Memory Allocator) is the standard for buffer and image allocations [third_party/CMakeLists.txt:94-98]().
*   **Windowing**: `GLFW` handles cross-platform window creation and input [third_party/CMakeLists.txt:16-18]().
*   **Graphics Utilities**: 
    *   `glm` for mathematics [third_party/CMakeLists.txt:24-34]().
    *   `tinygltf` for scene loading [third_party/CMakeLists.txt:40-43]().
    *   `ktx` for high-performance texture loading [third_party/CMakeLists.txt:100-188]().
    *   `imgui` for the on-screen debug GUI [.gitmodules:10-12]().

Sources: [third_party/CMakeLists.txt:1-201](), [.gitmodules:1-53]()

## Shader Management

Shaders are stored centrally in the `shaders/` directory. The build system supports multiple shading languages and compilers:
*   **GLSL**: Compiled via `glslc` [CMakeLists.txt:75-87]().
*   **HLSL**: Compiled via `dxc` [CMakeLists.txt:47-59]().
*   **Slang**: Compiled via `slangc` [CMakeLists.txt:61-73]().

The `add_sample` function maps specific shader files to their respective samples and handles the inclusion of these files in the project's IDE structure [bldsys/cmake/sample_helper.cmake:141-155]().

Sources: [CMakeLists.txt:47-101](), [bldsys/cmake/sample_helper.cmake:73-91]()

---

# Page: Core Framework Architecture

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

# Page: Platform Abstraction

# Platform Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/ios/ViewController.mm
- app/plugins/batch_mode/batch_mode.cpp
- app/plugins/batch_mode/batch_mode.h
- app/plugins/benchmark_mode/benchmark_mode.cpp
- app/plugins/benchmark_mode/benchmark_mode.h
- app/plugins/data_path/data_path.cpp
- app/plugins/data_path/data_path.h
- app/plugins/file_logger/file_logger.cpp
- app/plugins/file_logger/file_logger.h
- app/plugins/force_close/force_close.cpp
- app/plugins/force_close/force_close.h
- app/plugins/screenshot/screenshot.cpp
- app/plugins/screenshot/screenshot.h
- framework/platform/android/android_platform.cpp
- framework/platform/android/android_platform.h
- framework/platform/android/android_window.cpp
- framework/platform/android/android_window.h
- framework/platform/glfw_window.cpp
- framework/platform/glfw_window.h
- framework/platform/headless_window.cpp
- framework/platform/headless_window.h
- framework/platform/ios/ios_window.h
- framework/platform/ios/ios_window.mm
- framework/platform/platform.cpp
- framework/platform/platform.h
- framework/platform/plugins/plugin.h
- framework/platform/plugins/plugin_base.h
- framework/platform/unix/direct_window.h
- framework/platform/window.h
- samples/api/hpp_instancing/hpp_instancing.h
- samples/api/hpp_oit_linked_lists/hpp_oit_linked_lists.h
- samples/api/hpp_separate_image_sampler/hpp_separate_image_sampler.h
- samples/api/hpp_timestamp_queries/hpp_timestamp_queries.h

</details>



The Platform Abstraction layer in the Vulkan Samples framework provides a cross-platform interface for creating and managing application windows, handling input events, and running the application lifecycle across different operating systems. This layer abstracts away platform-specific details, allowing the rest of the framework and samples to operate consistently regardless of the underlying platform.

## Overview

The platform abstraction layer serves as the foundation of the Vulkan Samples framework, sitting at the top of the architecture and providing services to all other components. It manages the entire application lifecycle from initialization to termination, creates and manages windows, processes input events, and coordinates with other systems like the GUI and rendering pipeline.

### Natural Language to Code Entity Mapping: Core Systems

| System Name | Primary Code Entity | Role |
|:---|:---|:---|
| **Platform Base** | `vkb::Platform` | Orchestrates lifecycle, plugins, and app state. |
| **Window Interface** | `vkb::Window` | Abstract interface for surface creation and event polling. |
| **App Wrapper** | `vkb::Application` | Base class for samples, receiving updates and input. |
| **Plugin Manager** | `vkb::Plugin` | Hook-based system for cross-cutting concerns (logging, batching). |

Title: Platform System Architecture
```mermaid
graph TD
    subgraph "Platform Abstraction Layer"
        Platform["vkb::Platform"] --> WindowSystem["vkb::Window"]
        Platform --> InputSystem["vkb::InputEvent"]
        Platform --> AppLifecycle["vkb::Application"]
        Platform --> PluginSystem["vkb::Plugin"]
    end
    
    subgraph "Platform Implementations"
        Platform --> WindowsImpl["vkb::WindowsPlatform"]
        Platform --> UnixImpl["vkb::UnixPlatform"]
        Platform --> AndroidImpl["vkb::AndroidPlatform"]
        Platform --> iOSImpl["vkb::IosPlatform"]
    end
    
    Platform --> Application["vkb::Application"]
    Application --> VulkanSample["vkb::VulkanSampleC"]
    
    WindowSystem --> RenderContext["vkb::rendering::RenderContext"]
```

Sources: [framework/platform/platform.cpp:1-46](), [framework/platform/platform.h:41-187]()

## Platform Class Hierarchy

The platform abstraction is implemented using an inheritance hierarchy, with the base `vkb::Platform` class providing common functionality and platform-specific implementations handling details for each operating system.

Title: Platform and Window Entity Relationships
```mermaid
classDiagram
    class Platform {
        <<Abstract>>
        #active_plugins: vector~Plugin*~
        #window: unique_ptr~Window~
        #active_app: unique_ptr~Application~
        +initialize(plugins) ExitCode
        +main_loop() ExitCode
        +main_loop_frame() ExitCode
        +update() void
        +input_event(input_event) void
        #create_window(properties)* void
    }

    class Window {
        <<Abstract>>
        #properties: Properties
        +process_events()* void
        +should_close()* bool
        +create_surface(instance)* VkSurfaceKHR
    }

    Platform <|-- AndroidPlatform
    Platform <|-- UnixPlatform
    AndroidPlatform --> AndroidWindow
    UnixPlatform --> GlfwWindow
    UnixPlatform --> HeadlessWindow
    
    Window <|-- AndroidWindow
    Window <|-- GlfwWindow
    Window <|-- HeadlessWindow

    AndroidPlatform: +process_android_input_events()
    AndroidWindow: -handle: ANativeWindow*
    GlfwWindow: -handle: GLFWwindow*
```

Sources: [framework/platform/platform.h:52-187](), [framework/platform/android/android_platform.h:26-68](), [framework/platform/android/android_window.h:33-75]()

## Platform Initialization and Entry Point

The application initialization sequence sets up the logger, processes command-line arguments via the plugin system, and creates the OS-native window.

```mermaid
sequenceDiagram
    participant Main as Platform::initialize()
    participant Plugins as vkb::Plugin
    participant Window as vkb::Window
    participant App as vkb::Application

    Main->>Main: get_platform_sinks()
    Main->>Plugins: set_platform(this)
    Main->>Plugins: handle_command(args)
    Main->>Plugins: handle_option(args)
    Main->>Main: register_hooks(plugin)
    Main->>Plugins: trigger_command()
    Main->>Main: create_window(window_properties)
    Note over Main, Window: Window is now active
```

Sources: [framework/platform/platform.cpp:48-163](), [framework/platform/platform.h:154-156]()

## Window Management

The framework supports multiple windowing backends. While desktop platforms typically use `GlfwWindow`, mobile platforms like Android use `AndroidWindow` which wraps `ANativeWindow`.

| Window Type | Implementation | Usage |
|:---|:---|:---|
| `GlfwWindow` | `glfw_window.cpp` | Windows, Linux, macOS desktop rendering. |
| `AndroidWindow` | `android_window.cpp` | Android mobile devices. |
| `HeadlessWindow` | `headless_window.cpp` | CI/CD and automated testing without a display. |

The `vkb::Window::Properties` struct contains configuration such as `vkb::Window::Mode` (Headless, Fullscreen, or Normal) and initial extents [framework/platform/window.h:54-72]().

Sources: [framework/platform/glfw_window.cpp:18-210](), [framework/platform/android/android_window.cpp:24-79](), [framework/platform/platform.h:143-143]()

## Application Lifecycle

The platform manages the application lifecycle through `main_loop_frame()`, which is responsible for ticking the timer, updating the active sample, and polling OS events.

Title: Frame Execution Flow
```mermaid
flowchart TD
    Start["Platform::main_loop_frame()"] --> AppReq{"app_requested()?"}
    AppReq -- Yes --> StartApp["start_app()"]
    StartApp --> Tick["timer.tick()"]
    AppReq -- No --> Tick
    Tick --> Update["Platform::update()"]
    Update --> OnUpdate["on_update(delta_time)"]
    OnUpdate --> Overlay["active_app->update_overlay()"]
    Overlay --> Poll["window->process_events()"]
    Poll --> CloseCheck{"should_close()?"}
    CloseCheck -- Yes --> Exit["Return ExitCode::Close"]
    CloseCheck -- No --> Start
```

Sources: [framework/platform/platform.cpp:191-248](), [framework/platform/platform.cpp:261-294]()

## Input Event Handling

Input is normalized into `vkb::InputEvent` subclasses. Platform-specific callbacks (e.g., `key_callback` in `glfw_window.cpp` or `process_android_input_events` in `android_platform.cpp`) translate native codes into the framework's `vkb::KeyCode` and `vkb::KeyAction` enums.

*   **Keyboard**: Handled via `vkb::KeyInputEvent` [framework/platform/platform.cpp:495-512]().
*   **Android Specifics**: `AndroidPlatform` uses `process_android_events` to poll the Android Looper and translate `AKEYCODE` values [framework/platform/android/android_platform.cpp:87-186]().
*   **Routing**: Events are sent to `active_app->input_event()` if `process_input_events` is enabled [framework/platform/platform.h:169-169]().

Sources: [framework/platform/glfw_window.cpp:199-208](), [framework/platform/android/android_platform.cpp:77-102]()

## Plugin Hook System

The plugin system allows modular features like `BatchMode` or `BenchmarkMode` to intercept the platform lifecycle without modifying the core `Platform` class.

### Available Hooks (`vkb::Hook`)
*   `OnUpdate`: Called every frame in `Platform::update()`.
*   `OnAppStart` / `OnAppClose`: Lifecycle triggers.
*   `OnAppError`: Triggered when a sample throws an exception in `main_loop_frame()`.
*   `PostDraw`: Executed after the frame is submitted.

### Implementation Example: Batch Mode
The `plugins::BatchMode` plugin uses `OnUpdate` to track `elapsed_time` and `load_next_app()` when the `duration` expires [app/plugins/batch_mode/batch_mode.cpp:171-195](). It overrides `handle_command` to listen for the `batch` keyword [app/plugins/batch_mode/batch_mode.cpp:40-49]().

Sources: [framework/platform/plugins/plugin.h:80-89](), [framework/platform/platform.cpp:165-189](), [app/plugins/batch_mode/batch_mode.h:42-69]()

## Integration with GUI System

The platform facilitates UI rendering by providing the `vkb::Drawer` to the active application during the update phase.

```cpp
active_app->update_overlay(delta_time, [=, this]() {
    on_update_ui_overlay(*active_app->get_drawer());
});
```
This triggers the `OnUpdateUi` hook, allowing plugins and the sample itself to draw ImGui widgets [framework/platform/platform.cpp:274-276]().

Sources: [framework/platform/platform.cpp:261-294](), [framework/platform/platform.h:163-163]()

## Conclusion

The Platform Abstraction layer provides the necessary glue between the Vulkan Samples framework and the host operating system. By abstracting windowing, input, and lifecycle management into `vkb::Platform` and `vkb::Window`, the framework ensures that samples remain portable while providing a powerful plugin system for extensible behavior.

For more information about how the platform abstraction integrates with the Vulkan rendering system, see [Vulkan Abstractions](#2.2).

---

# Page: Vulkan Abstractions

# Vulkan Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- framework/common/resource_caching.h
- framework/core/command_buffer.h
- framework/core/device.h
- framework/core/image_view.cpp
- framework/core/physical_device.h
- framework/core/render_pass.cpp
- framework/core/render_pass.h
- framework/core/swapchain.cpp
- framework/platform/unix/direct_window.cpp
- framework/rendering/render_target.h
- framework/spirv_reflection.h
- framework/vulkan_type_mapping.h
- samples/api/hpp_texture_mipmap_generation/hpp_texture_mipmap_generation.cpp

</details>



The Vulkan Samples framework provides a set of abstractions that simplify working with the Vulkan API while maintaining precise control over GPU operations. These abstractions encapsulate common Vulkan patterns and boilerplate code, allowing samples to focus on demonstrating specific Vulkan features rather than repetitive setup code.

## Core Abstraction Architecture

The framework uses a tiered abstraction approach, supporting both C-style API wrappers (using raw Vulkan handles) and C++-style API wrappers (using the `vulkan.hpp` library). This is achieved through a `BindingType` system and template specialization.

### Code Entity Mapping: Binding System
The following diagram illustrates how the framework maps abstract Vulkan concepts to specific C or C++ implementations based on the `BindingType`.

```mermaid
classDiagram
    class BindingType {
        <<enumeration>>
        C
        Cpp
    }

    class VulkanResource_template_bindingType_Handle_ {
        <<Template>>
        -Handle handle
        -Device* device
        +get_handle() Handle
    }

    class Device_template_bindingType_ {
        <<Template>>
        +create_command_buffer()
        +get_resource_cache()
    }

    class CommandBuffer_template_bindingType_ {
        <<Template>>
        +begin()
        +bind_pipeline()
        +draw()
    }

    VulkanResource_template_bindingType_Handle_ <|-- Device_template_bindingType_
    VulkanResource_template_bindingType_Handle_ <|-- CommandBuffer_template_bindingType_
    Device_template_bindingType_ ..> BindingType : specialized by
```

Sources:
- [framework/common/vk_common.h:27-32]()
- [framework/vulkan_type_mapping.h:24-43]()
- [framework/core/vulkan_resource.h:26-60]()
- [framework/core/device.h:47-49]()
- [framework/core/command_buffer.h:46-51]()

## Type Mapping and Binding System

To support both `vulkan.h` and `vulkan.hpp` seamlessly, the framework employs a `VulkanTypeMapping` trait system. This allows classes like `CommandBuffer` or `Device` to alias their internal types (like `ResultType` or `ImageType`) to the correct Vulkan header type at compile time.

| Abstract Type | C Binding (`BindingType::C`) | C++ Binding (`BindingType::Cpp`) |
| :--- | :--- | :--- |
| `DeviceType` | `VkDevice` | `vk::Device` |
| `CommandBufferType` | `VkCommandBuffer` | `vk::CommandBuffer` |
| `ImageType` | `VkImage` | `vk::Image` |
| `RenderPassType` | `vkb::RenderPass` | `vkb::core::HPPRenderPass` |

Sources:
- [framework/vulkan_type_mapping.h:26-41]()
- [framework/core/device.h:50-71]()
- [framework/core/command_buffer.h:54-74]()

## Physical Device Abstraction

The `PhysicalDevice` class wraps `VkPhysicalDevice` and manages GPU capabilities. It is responsible for handling feature chains, which is critical for Vulkan 1.1+ and extension-specific features.

### Key Functions
- `add_extension_features<T>()`: Adds a feature struct to the `pNext` chain used during logical device creation [framework/core/physical_device.h:86-87]().
- `get_memory_type()`: Helper to find suitable memory types based on properties [framework/core/physical_device.h:116-116]().
- `request_optional_feature()`: Checks for support and enables a feature if available [framework/core/physical_device.h:140-141]().

Sources:
- [framework/core/physical_device.h:41-145]()

## Logical Device and Queue Management

The `Device` abstraction manages the logical `VkDevice` and associated `Queue` objects. It provides high-level helpers for common operations that usually require manual command buffer recording.

```mermaid
flowchart TD
    subgraph Device_Entity [vkb::core::Device]
        Handle["VkDevice / vk::Device"]
        QPool["Internal CommandPool"]
        FPool["Internal FencePool"]
        Cache["ResourceCache"]
    end

    subgraph Helpers [Device Helper Methods]
        CB["create_command_buffer()"]
        Copy["copy_buffer()"]
        Flush["flush_command_buffer()"]
    end

    Handle --> CB
    QPool --> CB
    CB --> Flush
    Flush --> Handle
```

### Resource Creation
The `Device` class includes simplified methods for resource allocation:
- `create_image()`: Creates both the `VkImage` and allocates `VkDeviceMemory` [framework/core/device.h:113-114]().
- `copy_buffer()`: Performs a GPU-side buffer copy using an internal command pool [framework/core/device.h:109-110]().

Sources:
- [framework/core/device.h:79-120]()

## Command Buffer and State Tracking

The `CommandBuffer` abstraction is a heavy-duty helper that manages recording and tracks state to reduce redundant API calls.

- **Level Management**: Supports primary and secondary buffers [framework/core/command_buffer.h:103-103]().
- **State Tracking**: It maintains a `PipelineState` and `ResourceBindingState` to automatically handle descriptor set updates and pipeline binds [framework/core/command_buffer.h:43-45]().
- **Automatic Layout Transitions**: While not shown in full, the command buffer provides helpers for `ImageMemoryBarrier` and `BufferMemoryBarrier` [framework/core/command_buffer.h:76-84]().

Sources:
- [framework/core/command_buffer.h:43-115]()

## Render Pass and Render Target

The framework decouples the definition of a render pass from the actual images used during execution.

### RenderTarget
A `RenderTarget` holds the actual `ImageView` objects and `Attachment` descriptions. It represents the "canvas" for a frame [framework/rendering/render_target.h:122-130]().

### RenderPass
The `RenderPass` class abstracts the creation of `VkRenderPass`. It uses `SubpassInfo` and `LoadStoreInfo` structures to define the execution flow [framework/core/render_pass.h:38-61]().
- It supports both standard `VkRenderPass` and `VkRenderPass2KHR` (via `VkRenderPassCreateInfo2KHR`) [framework/core/render_pass.cpp:100-108]().
- It automatically calculates initial and final layouts based on subpass usage [framework/core/render_pass.cpp:142-198]().

Sources:
- [framework/rendering/render_target.h:38-184]()
- [framework/core/render_pass.h:38-84]()
- [framework/core/render_pass.cpp:100-198]()

## Swapchain Management

The `Swapchain` class abstracts the complexity of WSI (Window System Integration). It handles:
- **Image Selection**: Choosing the optimal image count, format, and extent [framework/core/swapchain.cpp:28-77]().
- **Present Modes**: Prioritizing modes like `VK_PRESENT_MODE_MAILBOX_KHR` or `VK_PRESENT_MODE_FIFO_KHR` [framework/core/swapchain.cpp:79-108]().
- **Surface Transforms**: Handling pre-rotation for mobile devices [framework/core/swapchain.cpp:163-176]().

Sources:
- [framework/core/swapchain.cpp:28-212]()

## Resource Caching

To prevent redundant object creation, the framework utilizes a `ResourceCache`. This system hashes various Vulkan state objects:
- `ShaderModule`
- `DescriptorSetLayout`
- `RenderPass`
- `PipelineLayout`

This ensures that if two parts of a sample request an identical RenderPass, the same `VkRenderPass` handle is returned.

Sources:
- [framework/common/resource_caching.h:35-265]()
- [framework/core/device.h:76-76]()

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- framework/builder_base.h
- framework/common/hpp_resource_caching.h
- framework/common/strings.cpp
- framework/common/strings.h
- framework/core/allocated.cpp
- framework/core/allocated.h
- framework/core/buffer.h
- framework/core/descriptor_set.cpp
- framework/core/descriptor_set.h
- framework/core/descriptor_set_layout.cpp
- framework/core/descriptor_set_layout.h
- framework/core/hpp_debug.cpp
- framework/core/hpp_descriptor_pool.h
- framework/core/hpp_descriptor_set.h
- framework/core/hpp_descriptor_set_layout.h
- framework/core/hpp_framebuffer.h
- framework/core/hpp_image.h
- framework/core/hpp_image_core.cpp
- framework/core/hpp_image_view.cpp
- framework/core/hpp_image_view.h
- framework/core/hpp_pipeline.h
- framework/core/hpp_pipeline_layout.h
- framework/core/hpp_render_pass.h
- framework/core/hpp_shader_module.h
- framework/core/image.h
- framework/core/image_core.cpp
- framework/core/pipeline_layout.cpp
- framework/core/pipeline_layout.h
- framework/core/shader_module.cpp
- framework/core/vulkan_resource.h
- framework/hpp_resource_cache.cpp
- framework/hpp_resource_cache.h
- framework/hpp_resource_record.h
- framework/hpp_semaphore_pool.h
- framework/rendering/hpp_pipeline_state.h

</details>



This document describes the resource management system in the Vulkan Samples framework. It focuses on how memory-backed Vulkan resources like buffers and images are created, managed, and optimized through the framework's abstraction layers and the resource caching system.

## Overview

Managing GPU resources efficiently is crucial for Vulkan applications. The Vulkan Samples framework provides a streamlined resource management system built on top of the [AMD Vulkan Memory Allocator (VMA)](https://github.com/GPUOpen-LibrariesAndSDKs/VulkanMemoryAllocator) library. This system handles:

1.  **Memory Allocation**: Automated selection of memory types and heap management via VMA.
2.  **Resource Lifecycle**: RAII-based management of buffers, images, and descriptor sets.
3.  **Resource Caching**: A layer to deduplicate and reuse pipelines, descriptor set layouts, and render passes.
4.  **Builder Pattern**: Simplified resource creation with sensible defaults for both C and C++ bindings.
5.  **Reflection-based Descriptors**: Automatic generation of descriptor set layouts from SPIR-V.

Sources: [framework/core/allocated.h:107-122](), [framework/builder_base.h:31-74](), [framework/core/shader_module.cpp:39-46]()

## Core Architecture

The resource management system is built around three key components:

1.  **VMA Integration**: Centralizes Vulkan memory allocation decisions via a singleton allocator.
2.  **Allocated Template**: Base class for memory-backed resources (`VkImage` and `VkBuffer`).
3.  **VulkanResource**: Base class for all Vulkan handles, providing device access and debug naming.

### Resource Class Hierarchy

```mermaid
classDiagram
    class VulkanResource~bindingType, Handle~ {
        +get_handle() Handle
        +get_device() Device&
        +set_debug_name(string)
    }
    
    class Allocated~bindingType, Handle~ {
        +map() uint8_t*
        +unmap()
        +flush()
        -VmaAllocation allocation
        -VmaAllocationInfo allocation_info
    }
    
    class Buffer~bindingType~ {
        +get_size() DeviceSize
        +get_device_address() uint64_t
        +create_staging_buffer() Buffer
    }
    
    class Image~bindingType~ {
        +get_format() Format
        +get_extent() Extent3D
        +get_views() unordered_set~ImageView*~
    }
    
    VulkanResource <|-- Allocated
    Allocated <|-- Buffer
    Allocated <|-- Image
    
    note for Allocated "Manages VMA memory allocation\nand host mapping"
    note for Buffer "Generic buffer abstraction\n(C and C++ variants)"
    note for Image "Image resource with memory\nand view tracking"
```

Sources: [framework/core/vulkan_resource.h:40-42](), [framework/core/allocated.h:123-155](), [framework/core/buffer.h:118-121](), [framework/core/image.h:126-127](), [framework/core/hpp_image.h:106-107]()

### Memory Allocation (VMA)

The framework initializes VMA using `vkb::allocated::init`. It automatically enables features like `VK_KHR_dedicated_allocation` and `VK_KHR_buffer_device_address` if the physical device supports them.

```mermaid
flowchart LR
    subgraph VMA_Init ["VmaAllocator Initialization"]
        D["Device"] --> VCF["VmaVulkanFunctions"]
        VCF --> AC["VmaAllocatorCreateInfo"]
        AC --> INIT["vkb::allocated::init()"]
    end
    
    subgraph Allocation ["Resource Allocation"]
        BC["Buffer/Image Create"] --> VMA["vmaCreateBuffer / vmaCreateImage"]
        VMA --> MEM["Device Memory"]
    end
```

Sources: [framework/core/allocated.h:35-105](), [framework/core/allocated.cpp:44-98]()

## Resource Creation with Builder Pattern

The framework uses a `BuilderBase` to provide a fluent interface for resource creation. This allows setting VMA-specific flags (like `VMA_MEMORY_USAGE_GPU_ONLY`) alongside standard Vulkan create info.

### Builder Hierarchy

| Builder Class | Target Resource | Key Methods |
| :--- | :--- | :--- |
| `BufferBuilder` | `Buffer` | `with_usage()`, `with_vma_usage()`, `with_alignment()` |
| `ImageBuilder` | `Image` | `with_format()`, `with_mip_levels()`, `with_sample_count()` |
| `HPPImageBuilder` | `HPPImage` | `with_tiling()`, `with_array_layers()` |

Sources: [framework/builder_base.h:75-112](), [framework/core/buffer.h:36-67](), [framework/core/image.h:39-122](), [framework/core/hpp_image.h:33-104]()

## Resource Caching Layer

The `ResourceCache` (and its C++ counterpart `HPPResourceCache`) is a critical performance layer that deduplicates expensive Vulkan objects. It uses hashing of create info structures to return existing handles.

### Cacheable Resources
The system caches the following entities:
*   **Shader Modules**: Created once per SPIR-V binary/variant combination.
*   **Pipeline Layouts**: Derived from the combined resource requirements of all shader stages.
*   **Descriptor Set Layouts**: Generated via SPIR-V reflection.
*   **Render Passes**: Based on attachment descriptions and subpass dependencies.
*   **Graphics/Compute Pipelines**: Using `vk::PipelineCache` for faster state object creation.

### Resource Request Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Cache as "HPPResourceCache"
    participant State as "HPPResourceCacheState"
    participant Device as "Device"

    App->>Cache: request_shader_module(stage, source, variant)
    Cache->>Cache: Hash(source, variant)
    Cache->>State: Check shader_modules map
    alt Cache Miss
        Cache->>Device: Create ShaderModule
        Device-->>Cache: handle
        Cache->>State: Store in map
    end
    State-->>App: Return ShaderModule&
```

Sources: [framework/hpp_resource_cache.h:53-64](), [framework/hpp_resource_cache.cpp:73-122](), [framework/common/hpp_resource_caching.h:31-230]()

## Descriptor and Shader Management

### SPIR-V Reflection
The framework uses `SPIRVReflection` to inspect shader binaries. This automatically populates `ShaderResource` structures containing binding points, sets, and resource types.

Sources: [framework/core/shader_module.cpp:41-46](), [framework/core/shader_module.h:100-130]()

### Descriptor Set Layouts
`DescriptorSetLayout` objects are created by aggregating `ShaderResource` definitions from multiple shader modules.
*   **Dynamic Buffers**: Resources can be set to `ShaderResourceMode::Dynamic` to use dynamic offsets.
*   **Update-After-Bind**: Supports `VK_DESCRIPTOR_BINDING_UPDATE_AFTER_BIND_BIT_EXT` for bindless-style workflows.

Sources: [framework/core/descriptor_set_layout.cpp:99-191](), [framework/core/descriptor_set_layout.h:44-100]()

### Descriptor Sets
The `request_descriptor_set` function in the cache manages both the `DescriptorPool` and the `DescriptorSet` allocation. If a pool is full, a new one is transparently requested.

```mermaid
flowchart TD
    A["request_descriptor_set"] --> B["Hash(Layout, Bindings)"]
    B --> C{"In Cache?"}
    C -- "Yes" --> D["Return Set"]
    C -- "No" --> E["request_descriptor_pool"]
    E --> F["Allocate DescriptorSet"]
    F --> G["Update DescriptorSet (Write)"]
    G --> H["Store in Cache"]
    H --> D
```

Sources: [framework/hpp_resource_cache.cpp:78-84](), [framework/core/descriptor_set.cpp:32-120]()

## Image and View Management

The framework tracks the relationship between `Image` and `ImageView`. When an image is destroyed or transitioned, the framework can identify all associated views.

*   **HPPImage**: Contains a `std::unordered_set<HPPImageView *>` to track active views.
*   **HPPImageView**: Represents a specific subresource range (mips/layers) and format for an image.

Sources: [framework/core/hpp_image.h:157-162](), [framework/core/hpp_image_view.h:28-57]()

## Summary of Key Classes

| Class | Responsibility | Source |
| :--- | :--- | :--- |
| `vkb::core::Buffer` | RAII wrapper for `VkBuffer` and VMA allocation. | [framework/core/buffer.h:119]() |
| `vkb::core::Image` | RAII wrapper for `VkImage` and VMA allocation. | [framework/core/image.h:126]() |
| `vkb::HPPResourceCache` | Singleton-like cache for pipelines and layouts. | [framework/hpp_resource_cache.h:71]() |
| `vkb::ShaderModule` | Holds SPIR-V code and reflection data. | [framework/core/shader_module.h:135]() |
| `vkb::DescriptorSet` | Manages `VkDescriptorSet` and its updates. | [framework/core/descriptor_set.h:38]() |

Sources: [framework/core/buffer.h:119-121](), [framework/core/image.h:126-127](), [framework/hpp_resource_cache.h:71-124](), [framework/core/shader_module.cpp:27-52](), [framework/core/descriptor_set.h:38-60]()

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- framework/buffer_pool.h
- framework/core/hpp_swapchain.cpp
- framework/core/hpp_swapchain.h
- framework/core/sampled_image.cpp
- framework/core/sampled_image.h
- framework/core/swapchain.h
- framework/rendering/postprocessing_computepass.cpp
- framework/rendering/postprocessing_computepass.h
- framework/rendering/postprocessing_pass.h
- framework/rendering/postprocessing_pipeline.cpp
- framework/rendering/postprocessing_pipeline.h
- framework/rendering/postprocessing_renderpass.cpp
- framework/rendering/postprocessing_renderpass.h
- framework/rendering/render_context.h
- framework/rendering/render_frame.h
- framework/rendering/subpass.h
- framework/rendering/subpasses/forward_subpass.h
- framework/rendering/subpasses/geometry_subpass.h

</details>



The Rendering Pipeline in the Vulkan Samples framework provides a structured approach to frame management, command recording, and synchronization. It abstracts the complexities of swapchain image acquisition, per-frame resource tracking, and multi-pass rendering through high-level entities like `RenderContext`, `RenderFrame`, and `RenderPipeline`.

## Overview

The rendering pipeline is built around several key components that manage the lifecycle of a frame and the flow of data from CPU recording to GPU execution.

```mermaid
flowchart TD
    subgraph "Frame Management [Code Entity Space]"
        RC["RenderContext<br/>(render_context.h)"]
        SC["Swapchain / HPPSwapchain<br/>(swapchain.h / hpp_swapchain.h)"]
        RF["RenderFrame<br/>(render_frame.h)"]
        
        RC -- "manages" --> SC
        RC -- "contains" --> RF
    end
    
    subgraph "Execution Flow"
        CB["CommandBuffer<br/>(command_buffer.h)"]
        RP["RenderPipeline<br/>(render_pipeline.h)"]
        SP["Subpass<br/>(subpass.h)"]
        
        CB -- "records" --> SP
        RP -- "contains" --> SP
    end
    
    subgraph "Resources"
        RT["RenderTarget<br/>(render_target.h)"]
        BP["BufferPool<br/>(buffer_pool.h)"]
    end
    
    RC --> CB
    RF --> RT
    RF --> BP
```

Sources:
[framework/rendering/render_context.h:42-60]()
[framework/rendering/render_frame.h:44-55]()
[framework/rendering/render_pipeline.h:35-45]()

## Core Components

### RenderContext
The `RenderContext` acts as the top-level frame manager. It persists for the lifetime of the application and coordinates between the `Swapchain` and multiple `RenderFrame` objects [framework/rendering/render_context.h:47-53](). It handles:
* **Swapchain Management**: Recreating the swapchain on window resize or surface changes [framework/rendering/render_context.h:180-185]().
* **Frame Orchestration**: Implementing `begin_frame()` and `end_frame()` to handle image acquisition and presentation [framework/rendering/render_context.h:128-136]().
* **Offscreen Rendering**: Supporting configurations without a surface by creating a single internal `RenderFrame` [framework/rendering/render_context.h:58-59]().

### RenderFrame
A `RenderFrame` is a container for per-frame data. To allow the GPU to process previous frames while the CPU records the next, the framework rotates through multiple `RenderFrame` objects (typically equal to the swapchain image count) [framework/rendering/render_frame.h:44-55]().
Each `RenderFrame` owns:
* **Command Pools**: Managed per thread to allow parallel command recording [framework/rendering/render_frame.h:99-100]().
* **Buffer Pools**: For dynamic uniform and storage buffer allocations [framework/rendering/render_frame.h:87-88]().
* **Synchronization**: Dedicated `FencePool` and `SemaphorePool` [framework/rendering/render_frame.h:103-108]().
* **Descriptor Management**: Strategies for caching or direct creation of descriptor sets [framework/rendering/render_frame.h:109-113]().

### RenderTarget
The `RenderTarget` encapsulates the collection of `ImageView` objects used as attachments in a `RenderPass` [framework/rendering/render_target.h:45-50]().

Sources:
[framework/rendering/render_context.h:62-115]()
[framework/rendering/render_frame.h:57-138]()
[framework/buffer_pool.h:148-191]()

## Rendering Infrastructure

### Subpasses and Pipelines
The framework uses a `RenderPipeline` consisting of multiple `Subpass` objects to organize draw calls.
* **Subpass**: An interface where samples implement `draw(CommandBuffer &)` [framework/rendering/subpass.h:77-104]().
* **GeometrySubpass**: A standard implementation for rendering 3D scenes, handling opaque and transparent object sorting [framework/rendering/subpasses/geometry_subpass.h:86-128]().
* **PostProcessingSubpass**: Specifically designed for full-screen effects, supporting input attachments and sampled images [framework/rendering/postprocessing_renderpass.h:71-115]().

### Post-Processing Lifecycle
Post-processing is handled via `PostProcessingPipeline`, which manages a sequence of `PostProcessingPass` objects.
1. **Passes**: Can be `PostProcessingRenderPass` (graphics) or `PostProcessingComputePass` (compute) [framework/rendering/postprocessing_pass.h:29-35]().
2. **Resource Binding**: `PostProcessingSubpass` uses `AttachmentMap` and `SampledMap` to automatically bind shader resources by name [framework/rendering/postprocessing_renderpass.h:42-55]().
3. **Execution**: The pipeline manages the transition of images between passes, including swapchain-to-image and image-to-swapchain transitions [framework/rendering/postprocessing_pipeline.cpp:150-200]().

Sources:
[framework/rendering/subpass.h:77-138]()
[framework/rendering/postprocessing_renderpass.h:71-115]()
[framework/rendering/postprocessing_pipeline.h:40-100]()

## Data Flow and Lifecycle

The following diagram bridges the high-level rendering concepts to the specific code entities and their interaction during a single frame.

```mermaid
sequenceDiagram
    participant App as Application/Sample
    participant RC as RenderContext::begin()
    participant RF as RenderFrame::get_command_pool()
    participant CB as CommandBuffer::begin()
    participant SP as Subpass::draw()
    participant Q as Queue::submit()

    App->>RC: Request Frame
    RC->>RC: acquire_next_image()
    RC->>RF: Reset Per-Frame Pools
    RC->>CB: Request Command Buffer
    CB->>CB: vkBeginCommandBuffer()
    App->>SP: draw(command_buffer)
    SP->>CB: Record Draw/Bind Commands
    App->>RC: submit(command_buffer)
    RC->>Q: vkQueueSubmit(render_semaphore)
    RC->>RC: end_frame(present_semaphore)
```

Sources:
[framework/rendering/render_context.h:123-136]()
[framework/rendering/render_frame.h:99-100]()
[framework/rendering/subpass.h:95-98]()

## Swapchain and Surface Management

The framework provides robust swapchain management in `Swapchain` (C API) and `HPPSwapchain` (C++ API).
* **Selection Logic**: It includes helper functions like `choose_surface_format`, `choose_present_mode`, and `choose_extent` to find the best match based on a priority list [framework/core/hpp_swapchain.cpp:32-117]().
* **Recreation**: When `RenderContext::handle_surface_changes()` is called, the swapchain is recreated if the window extent or surface capabilities change [framework/rendering/render_context.h:180-185]().
* **Synchronization**: Manages the `image_acquired_semaphore` used to synchronize between the WSI acquisition and the first command submission [framework/core/hpp_swapchain.h:130-130]().

Sources:
[framework/core/swapchain.h:51-117]()
[framework/core/hpp_swapchain.h:45-112]()
[framework/core/hpp_swapchain.cpp:32-135]()

## Resource Lifecycle in the Pipeline

| Resource Type | Lifecycle Management | Class / Entity |
| :--- | :--- | :--- |
| **Command Buffers** | Recycled via `CommandPool` per `RenderFrame`. | `CommandPool` [framework/core/command_pool.h:44-50]() |
| **Uniform Buffers** | Sub-allocated from `BufferBlock` within a `BufferPool`. | `BufferAllocation` [framework/buffer_pool.h:32-58]() |
| **Descriptors** | Cached in `ResourceCache` or created per-frame. | `RenderFrame::request_descriptor_set` [framework/rendering/render_frame.h:109-113]() |
| **Attachments** | Managed by `RenderTarget` and associated `RenderPass`. | `RenderTarget` [framework/rendering/render_target.h:52-65]() |

Sources:
[framework/buffer_pool.h:148-191]()
[framework/rendering/render_frame.h:81-115]()
[framework/rendering/render_target.h:52-110]()

---

# Page: GUI System

# GUI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/plugins/user_interface_options/user_interface_options.cpp
- framework/api_vulkan_sample.cpp
- framework/api_vulkan_sample.h
- framework/gui.h
- framework/hpp_api_vulkan_sample.cpp
- framework/hpp_api_vulkan_sample.h

</details>



The GUI System in Vulkan Samples provides a framework-integrated wrapper around **Dear ImGui**, enabling debug overlays, statistics visualization, and interactive controls. This component is designed to streamline the creation of debug interfaces and sample controls with minimal code, while handling all the necessary Vulkan resource management, input capture, and mobile-specific considerations like surface pre-rotation.

## Overview

The GUI system is primarily managed through the `vkb::Gui` template class, which is specialized for both C-style (`GuiC`) and C++-style (`GuiCpp`) Vulkan bindings.

```mermaid
graph TD
    subgraph "GUI System Components [framework/gui.h]"
        GUI["Gui&lt;bindingType&gt;"]
        Font["Font Struct"]
        StatsView["StatsView Class"]
        DebugView["DebugView Struct"]
        Drawer["Drawer Class"]
    end

    subgraph "External Integration"
        ImGuiContext["ImGui Context"]
        ImGuiDrawData["ImGui Draw Data"]
    end

    subgraph "Vulkan Resources [framework/gui.cpp]"
        VkPipeline["VkPipeline / vk::Pipeline"]
        VkBuffers["Vertex/Index Buffers"]
        FontImage["Font Texture (VkImage)"]
        DescriptorSets["Descriptor Sets"]
    end

    GUI --> ImGuiContext
    GUI --> Font
    GUI --> StatsView
    GUI --> DebugView
    GUI --> Drawer
    GUI --> VkPipeline
    GUI --> VkBuffers
    GUI --> FontImage
    GUI --> DescriptorSets
    ImGuiContext --> ImGuiDrawData
    ImGuiDrawData --> VkBuffers
```

Sources: [framework/gui.h:94-110](), [framework/gui.h:126-155](), [framework/gui.h:27-27]()

The GUI System offers two API variants via template specialization:
1. `GuiC` (Alias for `Gui<BindingType::C>`) - C-style Vulkan API interface.
2. `GuiCpp` (Alias for `Gui<BindingType::Cpp>`) - C++-style Vulkan API interface using `vulkan.hpp`.

## Architecture and Key Classes

The system is built around a central `Gui` class that aggregates specialized views and utility structures.

```mermaid
classDiagram
    class Gui {
        +bool visible$
        +vector~Font~ fonts
        +StatsView stats_view
        +DebugView debug_view
        +Drawer drawer
        +prepare()
        +update(float delta_time)
        +draw(CommandBufferType cb)
        +input_event(InputEvent event)
        +resize(uint32_t width, uint32_t height)
    }
    
    class Font {
        +string name
        +vector~uint8_t~ data
        +ImFont* handle
    }
    
    class StatsView {
        -map~StatIndex, StatGraphData~ graph_map
        +reset_max_values()
        +get_graph_height()
    }
    
    class DebugView {
        +bool active
        +uint32_t max_fields
    }
    
    class Drawer {
        +push(VisualComponent)
        +set_dirty(bool)
    }
    
    Gui *-- Font
    Gui *-- StatsView
    Gui *-- DebugView
    Gui *-- Drawer
```

Sources: [framework/gui.h:95-121](), [framework/gui.h:126-155](), [framework/gui.h:62-89]()

### StatsView
The `StatsView` class handles the mapping of performance metrics (from the `Stats` system) into visual graphs within the ImGui interface. It tracks `StatGraphData` for various indices and manages the scaling and reset of graph maximums [framework/gui.h:126-155]().

### DebugView
A lightweight structure used to toggle and configure the display of real-time debug fields, such as camera position or frame timings [framework/gui.h:115-121]().

### Drawer
The `Drawer` acts as a container for custom UI elements added by specific samples. It allows samples to "push" UI components that are then rendered during the GUI update phase [framework/gui.h:27-27]().

## Initialization and Resource Management

The GUI system is initialized during the sample's `prepare` phase. Both `ApiVulkanSample` and `HPPApiVulkanSample` call `prepare_gui()` which handles shader loading and pipeline setup.

### Preparation Flow
1. **Font Texture**: The system reads TTF data from the filesystem and uploads it to a Vulkan image [framework/gui.h:69-83]().
2. **Shaders**: Default shaders are loaded from `uioverlay/uioverlay.vert.spv` and `uioverlay/uioverlay.frag.spv` [framework/api_vulkan_sample.cpp:85-87]().
3. **Pipeline**: A specialized graphics pipeline is created with alpha blending enabled and depth testing disabled to ensure the UI renders correctly over the 3D scene [framework/hpp_api_vulkan_sample.cpp:71-89]().

### Dynamic Rendering Support
The GUI system detects if the sample uses Vulkan 1.3 Dynamic Rendering. If enabled, it bypasses traditional `VkRenderPass` objects and prepares the GUI using the swapchain format directly [framework/api_vulkan_sample.cpp:89-94]().

## Input Capture and Handling

The GUI system implements an input capture mechanism to prevent UI interactions (like clicking a button) from also triggering scene interactions (like moving the camera).

```mermaid
sequenceDiagram
    participant P as Platform
    participant S as ApiVulkanSample
    participant G as Gui
    participant C as Camera

    P->>S: input_event(InputEvent)
    S->>G: input_event(InputEvent)
    G-->>S: returns gui_captures_event (bool)
    alt gui_captures_event == false
        S->>C: update_camera_logic()
    else gui_captures_event == true
        Note right of S: Event consumed by UI
    end
```

Sources: [framework/api_vulkan_sample.cpp:189-200](), [framework/hpp_api_vulkan_sample.cpp:180-191]()

The `input_event` function in the GUI class maps framework-specific `InputEvent` types to ImGui's internal state (e.g., `ImGuiIO.MouseDown`, `ImGuiIO.MousePos`) [framework/api_vulkan_sample.cpp:202-233]().

## Mobile and Surface Handling

### Surface Pre-Rotation
On mobile devices (Android/iOS), the surface might be rotated relative to the native orientation. The GUI system handles this by applying a transformation matrix via push constants during the draw call to ensure the UI remains upright regardless of the device orientation [framework/hpp_api_vulkan_sample.cpp:144-147]().

### Resizing
When the window or surface is resized, the GUI must update its internal projection matrix and scaling factors. This is triggered via the `resize` function in the sample base classes, which calls `get_gui().resize(width, height)` [framework/api_vulkan_sample.cpp:155-161]().

## Global Controls
The GUI can be toggled globally using the `visible` static member. This is often controlled via command-line arguments like `--hideui`, which sets `vkb::GuiC::visible = false` [app/plugins/user_interface_options/user_interface_options.cpp:40-47]().

## Implementation Details

### Buffer Updates
Every frame, ImGui draw data is converted into Vulkan-compatible vertex and index buffers. The framework provides a helper `upload_draw_data` to copy `ImDrawVert` and `ImDrawIdx` arrays into mapped Vulkan memory.

| Resource | Description |
| :--- | :--- |
| **Vertex Buffer** | Stores `ImDrawVert` (pos, uv, col). |
| **Index Buffer** | Stores `ImDrawIdx` (typically 16-bit or 32-bit indices). |
| **Push Constants** | Used to pass the 2D orthographic projection matrix (scale and translate). |

Sources: [framework/api_vulkan_sample.h:142-145](), [framework/hpp_api_vulkan_sample.h:103-106]()

### Summary of Key Functions

| Class | Function | Purpose |
| :--- | :--- | :--- |
| `Gui` | `new_frame()` | Starts a new ImGui frame. |
| `Gui` | `draw()` | Records draw commands into the provided command buffer. |
| `Gui` | `show_stats()` | Renders the performance statistics overlay. |
| `Gui` | `show_options_window()` | Provides a standard container for sample-specific settings. |

Sources: [framework/gui.h:179-202](), [framework/gui.h:215-230]()

---

# Page: Sample Framework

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

# Page: ApiVulkanSample and HPPApiVulkanSample

# ApiVulkanSample and HPPApiVulkanSample

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/plugins/user_interface_options/user_interface_options.cpp
- framework/api_vulkan_sample.cpp
- framework/api_vulkan_sample.h
- framework/core/instance.h
- framework/gui.h
- framework/hpp_api_vulkan_sample.cpp
- framework/hpp_api_vulkan_sample.h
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
- samples/performance/16bit_arithmetic/16bit_arithmetic.cpp
- samples/performance/16bit_arithmetic/16bit_arithmetic.h
- samples/performance/16bit_arithmetic/CMakeLists.txt
- samples/tooling/profiles/profiles.cpp
- shaders/16bit_arithmetic/compute_buffer.comp
- shaders/16bit_arithmetic/compute_buffer_fp16.comp
- shaders/16bit_arithmetic/compute_buffer_fp16_fallback.comp
- shaders/16bit_arithmetic/visualize.frag
- shaders/16bit_arithmetic/visualize.vert

</details>



This document describes the two primary base classes used to create samples in the Vulkan Samples framework. These classes provide abstractions for creating Vulkan applications using either the C API (`ApiVulkanSample`) or the C++ API (`HPPApiVulkanSample`). They handle common Vulkan setup and lifecycle operations, allowing sample developers to focus on demonstrating specific Vulkan features.

## Purpose and Context

Within the Vulkan Samples framework architecture, `ApiVulkanSample` and `HPPApiVulkanSample` serve as intermediaries between the application layer and core Vulkan abstractions. They:

1. Provide common functionality needed by most samples (swapchain management, depth stencil setup, render passes).
2. Handle the Vulkan frame lifecycle (acquire image, submit, present).
3. Manage resources, input handling, and GUI elements.
4. Offer uniform access to Vulkan resources through different API styles (C vs C++).

Samples built in this framework typically inherit from one of these two classes depending on whether they use the C-style Vulkan API or the C++ bindings (`vulkan.hpp`).

## Class Hierarchy

The hierarchy bridges the generic `vkb::Application` to specialized Vulkan samples. The `VulkanSample` template class uses a `BindingType` to determine whether to use C or C++ types for its internal members.

```mermaid
classDiagram
    direction TB
    class Application["vkb::Application"] {
        <<Base class>>
        +prepare(options)
        +update(delta_time)
        +finish()
        +resize(width, height)
    }
    
    class VulkanSample["vkb::VulkanSample<bindingType>"] {
        <<Template class>>
        #create_device()
        #create_render_context()
        #draw_renderpass()
    }
    
    class VulkanSampleC["vkb::VulkanSampleC"] {
        <<Typedef>>
    }
    
    class VulkanSampleCpp["vkb::VulkanSampleCpp"] {
        <<Typedef>>
    }
    
    class ApiVulkanSample {
        +VkQueue queue
        +VkRenderPass render_pass
        +vector<VkFramebuffer> framebuffers
        +render(delta_time)*
    }
    
    class HPPApiVulkanSample {
        +vk::Queue queue
        +vk::RenderPass render_pass
        +vector<vk::Framebuffer> framebuffers
        +render(delta_time)*
    }
    
    VulkanSample --|> Application
    VulkanSampleC --|> VulkanSample
    VulkanSampleCpp --|> VulkanSample
    ApiVulkanSample --|> VulkanSampleC
    HPPApiVulkanSample --|> VulkanSampleCpp
```

Sources: 
- [framework/vulkan_sample.h:124-126]()
- [framework/api_vulkan_sample.h:104-105]()
- [framework/hpp_api_vulkan_sample.h:64-65]()

## Sample Framework Architecture

The framework abstracts the complexity of Vulkan into manageable components. `ApiVulkanSample` and `HPPApiVulkanSample` act as the "Glue" between the low-level `vkb::core` objects and the high-level `vkb::sg` (Scene Graph) and `vkb::Gui` systems.

```mermaid
flowchart TB
    subgraph "Sample Base Classes"
        AVS["ApiVulkanSample (C)"]
        HAVS["HPPApiVulkanSample (C++)"]
    end
    
    subgraph "Code Entities (C-Style)"
        DeviceC["vkb::core::DeviceC"]
        SwapchainC["vkb::core::SwapchainC"]
        BufferC["vkb::core::BufferC"]
    end
    
    subgraph "Code Entities (C++ Style)"
        DeviceCpp["vkb::core::DeviceCpp"]
        SwapchainCpp["vkb::core::SwapchainCpp"]
        BufferCpp["vkb::core::BufferCpp"]
    end

    AVS --> DeviceC
    AVS --> SwapchainC
    HAVS --> DeviceCpp
    HAVS --> SwapchainCpp
    
    AVS -.-> |"Implements"| RenderCall["render(delta_time)"]
    HAVS -.-> |"Implements"| RenderCall
```

Sources:
- [framework/api_vulkan_sample.h:104-120]()
- [framework/hpp_api_vulkan_sample.h:64-80]()
- [framework/api_vulkan_sample.cpp:32-79]()
- [framework/hpp_api_vulkan_sample.cpp:26-69]()

## Common Features

Both `ApiVulkanSample` and `HPPApiVulkanSample` provide these essential features:

| Feature | Description |
|---------|-------------|
| **Synchronization** | Manages `acquired_image_ready` and `render_complete` semaphores. [framework/api_vulkan_sample.cpp:46-52](), [framework/hpp_api_vulkan_sample.cpp:38-44]() |
| **Depth Stencil** | Automatic selection of suitable depth formats via `get_suitable_depth_format`. [framework/api_vulkan_sample.cpp:39-40](), [framework/hpp_api_vulkan_sample.cpp:33-34]() |
| **GUI Integration** | Initializes `vkb::Gui` with default shaders (`uioverlay.vert.spv`). [framework/api_vulkan_sample.cpp:81-98](), [framework/hpp_api_vulkan_sample.cpp:71-89]() |
| **Input Handling** | Forwards mouse/keyboard events to the camera and GUI. [framework/api_vulkan_sample.cpp:189-234](), [framework/hpp_api_vulkan_sample.cpp:180-234]() |
| **Resource Loading** | Helpers for loading KTX textures and GLTF models. [framework/api_vulkan_sample.h:223-247](), [framework/hpp_api_vulkan_sample.h:181-216]() |

## Sample Lifecycle

The `prepare` function is the entry point for sample setup. It follows a strict order to ensure Vulkan objects are created with correct dependencies.

```mermaid
sequenceDiagram
    participant P as Platform
    participant S as ApiVulkanSample
    participant V as VulkanSample Base
    
    P->>V: prepare(options)
    V->>V: create_instance()
    V->>V: create_surface()
    V->>S: prepare(options)
    Note over S: Depth Format Selection
    S->>S: create_swapchain_buffers()
    S->>S: create_command_pool()
    S->>S: setup_depth_stencil()
    S->>S: setup_render_pass()
    S->>S: setup_framebuffer()
    S->>S: prepare_gui()
```

Sources:
- [framework/vulkan_sample.h:42-64]()
- [framework/api_vulkan_sample.cpp:32-79]()
- [framework/hpp_api_vulkan_sample.cpp:26-69]()

## ApiVulkanSample (C API)

`ApiVulkanSample` is the base for samples using the classic Vulkan C API. It stores raw Vulkan handles and uses the `vkb::initializers` namespace for concise struct initialization.

### Important Data Members
- `VkQueue queue`: The graphics queue handle. [framework/api_vulkan_sample.h:133]()
- `VkRenderPass render_pass`: The main render pass used for drawing. [framework/api_vulkan_sample.h:151]()
- `VkSubmitInfo submit_info`: Pre-configured submission structure. [framework/api_vulkan_sample.h:145]()
- `std::vector<VkFramebuffer> framebuffers`: Framebuffers for each swapchain image. [framework/api_vulkan_sample.h:160]()

### Key Methods
- `prepare()`: Orchestrates the initialization of all C-style Vulkan resources. [framework/api_vulkan_sample.cpp:32-79]()
- `resize()`: Handles swapchain recreation and framebuffer updates when the window size changes. [framework/api_vulkan_sample.cpp:118-177]()
- `load_texture()`: Uses the framework's scene graph components to load images. [framework/api_vulkan_sample.h:223]()

Sources:
- [framework/api_vulkan_sample.h:104-186]()
- [framework/api_vulkan_sample.cpp:32-79]()

## HPPApiVulkanSample (C++ API)

`HPPApiVulkanSample` mirrors the functionality of the C-style base but utilizes `vulkan.hpp` types. It is used primarily by samples in the `HPP` category.

### Important Data Members
- `vk::Queue queue`: The C++ graphics queue handle. [framework/hpp_api_vulkan_sample.h:94]()
- `vk::RenderPass render_pass`: The C++ render pass handle. [framework/hpp_api_vulkan_sample.h:112]()
- `vk::SubmitInfo submit_info`: C++ style submission info. [framework/hpp_api_vulkan_sample.h:106]()

### Differences in Implementation
While the logic is identical to the C version, the syntax uses C++ features. For example, the `submit_info` setup uses setter methods:
```cpp
submit_info.setWaitSemaphores(semaphores.acquired_image_ready);
submit_info.setSignalSemaphores(semaphores.render_complete);
```
Sources:
- [framework/hpp_api_vulkan_sample.cpp:52-53]()
- [framework/hpp_api_vulkan_sample.h:64-146]()

## Comparison of API Styles

The framework allows developers to choose the style that fits their needs, while keeping the underlying logic consistent.

| Feature | ApiVulkanSample (C) | HPPApiVulkanSample (C++) |
|---------|---------------------|-------------------------|
| **Handles** | `VkDevice`, `VkImage` | `vk::Device`, `vk::Image` |
| **Enums** | `VK_FORMAT_B8G8R8A8_SRGB` | `vk::Format::eB8G8R8A8Srgb` |
| **Initialization** | `vkb::initializers::...` | `vk::SubmitInfo()` constructors |
| **Synchronization** | `vkCreateSemaphore` | `device.createSemaphore()` |
| **Resource Loading** | `vkb::sg::Image` | `vkb::scene_graph::components::HPPImage` |

Sources:
- [framework/api_vulkan_sample.cpp:49-52]()
- [framework/hpp_api_vulkan_sample.cpp:41-44]()
- [framework/api_vulkan_sample.h:50-76]()
- [framework/hpp_api_vulkan_sample.h:31-57]()

## Example Usage in Samples

A typical sample (like `HelloTriangle`) overrides the `render` function. In the framework, `render` is called by the `update` loop.

- **C-Style Sample**: Inherits from `ApiVulkanSample` and uses `draw_cmd_buffers`. [samples/api/hello_triangle/hello_triangle.cpp:18-20]()
- **C++ Style Sample**: Inherits from `HPPApiVulkanSample` and uses `vk::CommandBuffer`. [samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp:19-21]()

Sources:
- [framework/api_vulkan_sample.cpp:101-116]()
- [framework/hpp_api_vulkan_sample.cpp:91-106]()

---

# Page: Sample Categories

# Sample Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- antora/modules/ROOT/nav.adoc
- samples/CMakeLists.txt
- samples/README.adoc
- samples/api/README.adoc
- samples/api/hpp_compute_nbody/CMakeLists.txt
- samples/api/hpp_dynamic_uniform_buffers/CMakeLists.txt
- samples/api/hpp_hdr/CMakeLists.txt
- samples/api/hpp_hello_triangle/CMakeLists.txt
- samples/api/hpp_hello_triangle/hpp_hello_triangle.h
- samples/api/hpp_hello_triangle_1_3/CMakeLists.txt
- samples/api/hpp_hello_triangle_1_3/README.adoc
- samples/api/hpp_hello_triangle_1_3/hpp_hello_triangle_1_3.h
- samples/api/hpp_instancing/CMakeLists.txt
- samples/api/hpp_terrain_tessellation/CMakeLists.txt
- samples/api/hpp_texture_loading/CMakeLists.txt
- samples/extensions/README.adoc
- samples/extensions/tensor_and_data_graph/README.adoc
- samples/performance/README.adoc
- samples/performance/image_compression_control/README.adoc

</details>



## Purpose and Scope

This document provides an overview of the different sample categories in the Vulkan Samples repository. It explains how samples are organized, what each category focuses on, and the relationships between different sample types. For information about specific samples within these categories, see [Basic Samples](#3.3) and [Advanced Samples](#3.4). For details on the sample framework base classes, see [ApiVulkanSample and HPPApiVulkanSample](#3.1).

## Sample Category Overview

The Vulkan Samples repository organizes samples into distinct categories, each with a specific focus and educational purpose. These categories help developers find relevant examples based on what they want to learn or implement.

The following diagram maps the logical categories to the physical organization in the build system and documentation.

**Sample Category Mapping**
```mermaid
flowchart TD
    subgraph "Logic Space"
        root["Vulkan Samples"]
        root --> api["API Usage"]
        root --> ext["Extensions"]
        root --> perf["Performance"]
        root --> tool["Tooling"]
        root --> gen["General"]
    end

    subgraph "Code Entity Space (samples/CMakeLists.txt)"
        ORDER_LIST["ORDER_LIST"]
        ORDER_LIST --> api_c["API Samples (51-62)"]
        ORDER_LIST --> ext_c["Extension Samples (63-99)"]
        ORDER_LIST --> perf_c["Performance Samples (100-121)"]
        ORDER_LIST --> tool_c["Tooling Samples (122-124)"]
        ORDER_LIST --> hpp_c["HPP Samples (125-146)"]
        ORDER_LIST --> gen_c["General Samples (147-148)"]
    end

    api -.-> api_c
    ext -.-> ext_c
    perf -.-> perf_c
    tool -.-> tool_c
    gen -.-> gen_c
```

Sources: [samples/CMakeLists.txt:49-148](), [samples/README.adoc:19-47]()

### API Usage Samples

API usage samples demonstrate fundamental Vulkan concepts and basic rendering techniques. These samples focus on teaching the core Vulkan API functionality through practical examples with minimal abstraction.

**Key characteristics:**
- Focus on basic Vulkan API usage [samples/api/README.adoc:23-24]().
- Demonstrate typical graphics programming tasks like texture loading and uniform buffers.
- Serve as starting points for learning Vulkan.

**Examples include:**
- **Hello Triangle**: Minimal setup for rendering a triangle [samples/api/README.adoc:37-44]().
- **Compute N-Body**: Shared memory usage in compute shaders [samples/api/README.adoc:25-28]().
- **OIT Linked Lists**: Order-independent transparency [samples/api/README.adoc:126-129]().

Sources: [samples/CMakeLists.txt:51-62](), [antora/modules/ROOT/nav.adoc:26-52](), [samples/api/README.adoc:21-132]()

### Extension Samples

Extension samples demonstrate how to use specific Vulkan extensions to access additional hardware features. Each sample focuses on one or a small set of extensions.

**Key characteristics:**
- Demonstrate extensions like `VK_KHR_ray_tracing_pipeline` or `VK_EXT_mesh_shader` [samples/extensions/README.adoc:79-101]().
- Show how to set up data structures required for specific features (e.g., Acceleration Structures for Ray Tracing) [samples/extensions/README.adoc:85-88]().
- Cover advanced vendor-specific features like `VK_ARM_tensors` [samples/extensions/tensor_and_data_graph/README.adoc:22-24]().

Sources: [samples/CMakeLists.txt:64-99](), [samples/extensions/README.adoc:22-115](), [antora/modules/ROOT/nav.adoc:53-102]()

### Performance Samples

Performance samples focus on optimization techniques and best practices for achieving optimal GPU and CPU utilization. They include real-time profiling information [samples/performance/README.adoc:23-24]().

**Key characteristics:**
- Compare different approaches (e.g., constant data methods) to show performance implications [samples/performance/README.adoc:37-45]().
- Demonstrate hardware-specific optimizations like AFBC (Arm Frame Buffer Compression) [samples/performance/README.adoc:26-30]().
- Highlight the impact of image compression control on bandwidth and memory footprint [samples/performance/image_compression_control/README.adoc:31-52]().

Sources: [samples/CMakeLists.txt:101-121](), [antora/modules/ROOT/nav.adoc:103-121](), [samples/performance/README.adoc:21-106]()

### Tooling Samples

Tooling samples demonstrate integration with development tools that assist in debugging and profiling.

**Examples include:**
- **Profiles**: Implementation of Vulkan profiles to ensure application compatibility across different device capabilities [samples/CMakeLists.txt:123]().

Sources: [samples/CMakeLists.txt:122-124](), [antora/modules/ROOT/nav.adoc:122-123]()

### HPP Samples (C++ API Variants)

HPP samples are transcoded versions of C API samples that illustrate the usage of `vulkan.hpp` C++ bindings [samples/api/README.adoc:45-47]().

**Key characteristics:**
- Use the `vk::` namespace and C++ types [samples/api/hpp_hello_triangle/hpp_hello_triangle.h:20-52]().
- Often use dynamic dispatching via `VULKAN_HPP_DISPATCH_LOADER_DYNAMIC` [samples/api/hpp_hello_triangle/CMakeLists.txt:39]().
- Maintain functional parity with their C counterparts.

Sources: [samples/CMakeLists.txt:126-146](), [samples/api/hpp_hello_triangle/hpp_hello_triangle.h:28-109](), [samples/api/hpp_hello_triangle_1_3/hpp_hello_triangle_1_3.h:29-130]()

## Build System Registration

Samples are discovered and registered in the build system through a combination of directory scanning and a predefined ordering list in `samples/CMakeLists.txt`.

**Sample Registration Flow**
```mermaid
flowchart TD
    subgraph "Build System Logic"
        scan["scan_dirs()"]
        add_sub["add_sub_dirs()"]
        order["ORDER_LIST"]
        final["TOTAL_SAMPLE_ID_LIST"]
    end

    subgraph "File System"
        api_dir["samples/api/"]
        ext_dir["samples/extensions/"]
        perf_dir["samples/performance/"]
    end

    scan --> api_dir
    add_sub --> api_dir
    add_sub --> ext_dir
    
    order -- "Predefined Sort" --> final
    add_sub -- "Discovery" --> final
    
    final -- "PARENT_SCOPE" --> root_cmake["Root CMakeLists.txt"]
```

### Key Registration Functions
- `scan_dirs`: Recursively identifies subdirectories containing samples [samples/CMakeLists.txt:21-23]().
- `add_sub_dirs`: Adds subdirectories to the build if a `CMakeLists.txt` is present, otherwise continues scanning [samples/CMakeLists.txt:29-43]().
- `add_sample`: A CMake function (called within individual sample directories) that registers the sample ID, category, and shader files [samples/api/hpp_hello_triangle/CMakeLists.txt:22-36]().

Sources: [samples/CMakeLists.txt:18-47](), [samples/api/hpp_hello_triangle/CMakeLists.txt:18-36]()

## Summary of Categories

The following table summarizes the distribution of samples as defined in the master `ORDER_LIST`:

| Category | Range in `ORDER_LIST` | Primary Focus |
| :--- | :--- | :--- |
| **API Samples** | [51-62]() | Core Vulkan features and basic rendering. |
| **Extension Samples** | [63-99]() | Modern/Optional features (Ray Tracing, Mesh Shaders). |
| **Performance Samples** | [100-121]() | Optimization, profiling, and hardware efficiency. |
| **Tooling Samples** | [122-124]() | Integration with SDK tools and profiles. |
| **HPP Samples** | [125-146]() | C++ `vulkan.hpp` implementations of the above. |
| **General Samples** | [147-148]() | Specialized techniques (e.g., Mobile NeRF). |

Sources: [samples/CMakeLists.txt:50-148]()

---

# Page: Basic Samples

# Basic Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- framework/core/instance.h
- framework/vulkan_sample.h
- samples/api/hello_triangle/CMakeLists.txt
- samples/api/hello_triangle/hello_triangle.cpp
- samples/api/hello_triangle/hello_triangle.h
- samples/api/hello_triangle_1_3/hello_triangle_1_3.cpp
- samples/api/hello_triangle_1_3/hello_triangle_1_3.h
- samples/api/hpp_compute_nbody/README.adoc
- samples/api/hpp_dynamic_uniform_buffers/README.adoc
- samples/api/hpp_hdr/README.adoc
- samples/api/hpp_hello_triangle/README.adoc
- samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp
- samples/api/hpp_hello_triangle_1_3/hpp_hello_triangle_1_3.cpp
- samples/api/hpp_instancing/README.adoc
- samples/api/hpp_separate_image_sampler/README.adoc
- samples/api/hpp_terrain_tessellation/README.adoc
- samples/api/hpp_texture_loading/README.adoc
- samples/extensions/full_screen_exclusive/full_screen_exclusive.cpp
- samples/extensions/full_screen_exclusive/full_screen_exclusive.h
- samples/extensions/shader_debugprintf/shader_debugprintf.cpp
- samples/extensions/shader_debugprintf/shader_debugprintf.h
- samples/tooling/profiles/profiles.cpp
- shaders/hello_triangle/glsl/triangle.frag
- shaders/hello_triangle/glsl/triangle.frag.spv
- shaders/hello_triangle/glsl/triangle.vert
- shaders/hello_triangle/glsl/triangle.vert.spv
- shaders/hello_triangle/hlsl/triangle.frag.hlsl
- shaders/hello_triangle/hlsl/triangle.frag.spv
- shaders/hello_triangle/hlsl/triangle.vert.hlsl

</details>



This page documents the basic samples in the Vulkan Samples repository, which are designed to demonstrate fundamental Vulkan concepts with minimal complexity. These samples serve as learning tools for understanding the essential components required for Vulkan rendering. For more complex samples demonstrating specific Vulkan features, see [Advanced Samples](#3.4).

## Overview

The basic samples demonstrate the minimum code required to initialize Vulkan and render a simple triangle. They showcase different API approaches while maintaining the same core rendering functionality:

- **HelloTriangle** - Uses the C-style Vulkan API [samples/api/hello_triangle/hello_triangle.cpp:19-25]().
- **HPPHelloTriangle** - Uses the C++ style Vulkan API (`vulkan.hpp`) [samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp:19-22]().
- **HelloTriangleV13** - Demonstrates Vulkan 1.3 features including dynamic rendering and synchronization2 [samples/api/hello_triangle_1_3/hello_triangle_1_3.cpp:1-16]().

These samples are deliberately self-contained with minimal dependencies on the framework, making them excellent starting points for learning Vulkan.

## Sample Architecture

The basic samples follow a common architecture pattern while demonstrating different API styles:

Title: Basic Sample Architecture
```mermaid
graph TD
    subgraph "Sample Application"
        Main["Sample Class\n(HelloTriangle/HPPHelloTriangle)"]
        Main --> Init["Instance & Device\nInitialization"]
        Main --> Resources["Resource Creation\n- Swapchain\n- Render Pass\n- Pipeline"]
        Main --> RenderLoop["Render Loop\n- Acquire Image\n- Record Commands\n- Submit & Present"]
        Main --> Cleanup["Resource Cleanup"]
    end

    subgraph "Vulkan Resources"
        Resources --> Swapchain["VkSwapchainKHR"]
        Resources --> RP["VkRenderPass"]
        Resources --> Framebuffers["VkFramebuffer"]
        Resources --> Pipeline["VkPipeline"]
        Resources --> Shaders["Shader Modules"]
    end

    subgraph "Frame Resources"
        PerFrame["Per-Frame Data Structures"]
        PerFrame --> CmdPool["VkCommandPool"]
        PerFrame --> CmdBuffer["VkCommandBuffer"]
        PerFrame --> Semaphores["VkSemaphore (Acquire/Release)"]
        PerFrame --> Fence["VkFence"]
    end
    
    RenderLoop --> PerFrame
```
Sources: [samples/api/hello_triangle/hello_triangle.h:29-175](), [samples/api/hello_triangle/hello_triangle.cpp:935-947](), [samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp:72-152]()

## Initialization Sequence

Each basic sample follows a similar initialization sequence to set up the Vulkan environment:

Title: Vulkan Initialization Sequence
```mermaid
sequenceDiagram
    participant App as Application
    participant VkInst as VkInstance
    participant Surface as VkSurfaceKHR
    participant GPU as VkPhysicalDevice
    participant Device as VkDevice
    participant Swapchain as VkSwapchainKHR
    participant RenderPass as VkRenderPass
    participant Pipeline as VkPipeline
    
    App->>VkInst: create_instance()
    Note over VkInst: Enable extensions and validation layers
    
    App->>Surface: Create surface from window
    
    App->>GPU: Select physical device
    Note over GPU: Find device with graphics & present support
    
    App->>Device: Create logical device
    Note over Device: Create device with graphics queue
    
    App->>Swapchain: Create swapchain
    Note over Swapchain: Set up presentation surface
    
    App->>RenderPass: Create render pass
    Note over RenderPass: Define attachments and subpasses
    
    App->>Pipeline: Create graphics pipeline
    Note over Pipeline: Configure vertex/fragment shaders and states
    
    App->>App: Create per-frame resources
    Note over App: Command buffers, semaphores, fences
```
Sources: [samples/api/hello_triangle/hello_triangle.cpp:125-263](), [samples/api/hello_triangle/hello_triangle.cpp:267-356](), [samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp:154-197]()

## Key Components of Basic Samples

### 1. Instance and Device Initialization

The first step in any Vulkan application is setting up the instance and selecting a physical device.

#### Instance Creation
The instance connects the application to the Vulkan library and specifies which extensions and validation layers to use. In `HelloTriangle`, `init_instance` handles the loading of `volk` and the enumeration of extensions [samples/api/hello_triangle/hello_triangle.cpp:89-262]().

Title: Instance Creation Flow
```mermaid
graph TD
    subgraph "Instance Creation"
        AppInfo["1. Application Info"] --> Extensions["2. Required Extensions\n- VK_KHR_SURFACE\n- Platform Surface Extension\n- Debug Extensions"]
        Extensions --> Layers["3. Validation Layers\n(in debug builds)"]
        Layers --> CreateInstance["4. vkCreateInstance()"]
        CreateInstance --> EnumDevices["5. Enumerate Physical Devices"]
    end
```
Sources: [samples/api/hello_triangle/hello_triangle.cpp:89-262](), [samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp:380-487](), [framework/core/instance.h:73-79]()

#### Device Creation
After creating an instance, the sample selects a suitable physical device and creates a logical device. The `select_physical_device_and_surface` function in `HPPHelloTriangle` iterates through available GPUs to find one supporting the required extensions and queue families [samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp:300-330]().

Title: Logical Device Creation Flow
```mermaid
graph TD
    subgraph "Logical Device Creation"
        EnumDevices["1. Enumerate Physical Devices"] --> SelectGPU["2. Select GPU with\nGraphics & Present Support"]
        SelectGPU --> QueueFamily["3. Find Graphics Queue Family"]
        QueueFamily --> DeviceExtensions["4. Enable Device Extensions\n- VK_KHR_SWAPCHAIN"]
        DeviceExtensions --> Features["5. Enable Required Features"]
        Features --> CreateDevice["6. vkCreateDevice()"]
        CreateDevice --> GetQueue["7. Get Device Queue Handle"]
    end
```
Sources: [samples/api/hello_triangle/hello_triangle.cpp:267-356](), [samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp:300-330]()

### 2. Swapchain Setup

The swapchain is responsible for managing the images that will be presented to the screen.

| Component | Description |
|-----------|-------------|
| Surface Capabilities | Query capabilities of the presentation surface [samples/api/hello_triangle/hello_triangle.cpp:425-450]() |
| Format Selection | Choose the color format for swapchain images [samples/api/hello_triangle/hello_triangle.cpp:452-470]() |
| Present Mode | Select the presentation mode (FIFO, Mailbox, etc.) [samples/api/hello_triangle/hello_triangle.cpp:472-490]() |
| Image Count | Determine how many images to use in the swapchain [samples/api/hello_triangle/hello_triangle.cpp:492-510]() |
| Image Views | Create image views to access the swapchain images [samples/api/hello_triangle/hello_triangle.cpp:545-563]() |

Sources: [samples/api/hello_triangle/hello_triangle.cpp:425-563](), [samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp:648-705]()

### 3. Render Pass and Pipeline Creation

Basic samples set up a simple render pass with one color attachment and create a graphics pipeline.

Title: Render Pass and Pipeline Data Flow
```mermaid
graph LR
    subgraph "Render Pass"
        Attachment["Color Attachment\n- Format\n- Load/Store Ops\n- Initial/Final Layout"] --> Subpass["Subpass\n- Color Attachment Reference"]
        Subpass --> Dependencies["Subpass Dependencies\n- Wait for VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT"]
    end
    
    subgraph "Pipeline Creation"
        ShaderStages["Shader Stages\n- Vertex\n- Fragment"] --> VertexInput["Vertex Input State"]
        VertexInput --> InputAssembly["Input Assembly\n- Triangle List"]
        InputAssembly --> Rasterization["Rasterization State"]
        Rasterization --> ColorBlend["Color Blend State"]
        ColorBlend --> ViewportScissor["Viewport & Scissor\n(Dynamic State)"]
        ViewportScissor --> Layout["Pipeline Layout"]
    end
```
Sources: [samples/api/hello_triangle/hello_triangle.cpp:568-627](), [samples/api/hello_triangle/hello_triangle.cpp:669-750](), [samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp:489-528](), [samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp:332-367]()

### 4. Per-Frame Resources

The samples create resources needed for each frame in flight to allow the CPU and GPU to work in parallel.

| Resource | Purpose |
|----------|---------|
| `VkCommandPool` | Memory pool for command buffers [samples/api/hello_triangle/hello_triangle.h:52]() |
| `VkCommandBuffer` | Records drawing commands [samples/api/hello_triangle/hello_triangle.h:53]() |
| `VkFence` | Signals when a frame is complete (CPU wait) [samples/api/hello_triangle/hello_triangle.h:51]() |
| `VkSemaphore` (Acquire) | Signals when an image is available from swapchain [samples/api/hello_triangle/hello_triangle.h:54]() |
| `VkSemaphore` (Release) | Signals when rendering is complete for presentation [samples/api/hello_triangle/hello_triangle.h:55]() |

Sources: [samples/api/hello_triangle/hello_triangle.cpp:362-405](), [samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp:687-698]()

### 5. Rendering Loop

The main rendering loop in basic samples follows this pattern:

Title: Rendering Loop Pattern
```mermaid
graph TD
    Start["Start Frame"] --> AcquireImage["1. Acquire Next Swapchain Image\nvkAcquireNextImageKHR()"]
    AcquireImage --> RecordCmd["2. Record Command Buffer\n- Begin Render Pass\n- Bind Pipeline\n- Set Viewport/Scissor\n- Draw Triangle\n- End Render Pass"]
    RecordCmd --> Submit["3. Submit Command Buffer\nvkQueueSubmit()"]
    Submit --> Present["4. Present Image\nvkQueuePresentKHR()"]
    Present --> WaitIdle["5. Wait for Idle (if needed)"]
    WaitIdle --> Start
```
Sources: [samples/api/hello_triangle/hello_triangle.cpp:757-907](), [samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp:245-298](), [samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp:710-766]()

## C vs C++ API Style Comparison

The `HelloTriangle` and `HPPHelloTriangle` samples implement the same functionality using different API styles. `HPPHelloTriangle` uses `vulkan.hpp` for type safety and simplified calls [samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp:1-16]().

| Feature | C-style API (`HelloTriangle`) | C++ API (`HPPHelloTriangle`) |
|---------|----------------------------|----------------------------|
| Function Calls | `vkCreateInstance()` | `vk::createInstance()` |
| Handles | `VkInstance`, `VkDevice` | `vk::Instance`, `vk::Device` |
| Structures | `VkXxxCreateInfo` manual init | `vk::XxxCreateInfo` constructor init |
| Error Handling | Return codes / `VK_CHECK` | C++ exceptions / `vk::ResultValue` |
| Resource Management | Manual cleanup | RAII patterns available |

Sources: [samples/api/hello_triangle/hello_triangle.cpp:125-262](), [samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp:380-487]()

## HelloTriangleV13 - Vulkan 1.3 Features

The `HelloTriangleV13` sample demonstrates modern Vulkan 1.3 features, specifically removing the need for `VkRenderPass` and `VkFramebuffer` objects via dynamic rendering [samples/api/hello_triangle_1_3/hello_triangle_1_3.cpp:1-16]().

| Feature | Description |
|---------|-------------|
| Dynamic Rendering | Rendering via `vkCmdBeginRendering` instead of RenderPass objects [samples/api/hello_triangle_1_3/hello_triangle_1_3.cpp:321-382]() |
| Synchronization2 | Uses `VkPipelineStageFlags2` and `VkAccessFlags2` for barriers [samples/api/hello_triangle_1_3/hello_triangle_1_3.cpp:384-410]() |
| Extended Dynamic State | Pipeline state like Viewport and Scissor set dynamically [samples/api/hello_triangle_1_3/hello_triangle_1_3.cpp:345-355]() |
| API Version Requirement | Checks for `VK_API_VERSION_1_3` on the physical device [samples/api/hello_triangle_1_3/hello_triangle_1_3.cpp:184-187]() |

Sources: [samples/api/hello_triangle_1_3/hello_triangle_1_3.cpp:96-233](), [samples/api/hello_triangle_1_3/hello_triangle_1_3.cpp:321-382]()

## Debug and Validation

The basic samples include debug and validation layer integration to help identify API usage errors. `ShaderDebugPrintf` further demonstrates how to use the validation layers to capture `printf` output from shaders [samples/extensions/shader_debugprintf/shader_debugprintf.cpp:27-43]().

Title: Debug and Validation Flow
```mermaid
graph TD
    subgraph "Debug and Validation Setup"
        DebugExtensions["1. Enable Debug Extensions\nVK_EXT_DEBUG_UTILS"] --> ValidationLayers["2. Enable Validation Layers\nVK_LAYER_KHRONOS_validation"]
        ValidationLayers --> Callback["3. Set Debug Callback Function"]
        Callback --> CreateMessenger["4. Create Debug Messenger"]
    end
    
    subgraph "Validation Flow"
        Application["Application Code"] --> |"API Call"| ValidationCheck["Validation Layer Check"]
        ValidationCheck --> |"Error/Warning"| DebugCallback["Debug Callback"]
        DebugCallback --> |"Log Message"| Application
    end
```
Sources: [samples/api/hello_triangle/hello_triangle.cpp:26-51](), [samples/api/hello_triangle/hello_triangle.cpp:142-159](), [samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp:32-48](), [samples/extensions/shader_debugprintf/shader_debugprintf.cpp:27-43]()

## Integration with Framework

While the basic samples are intentionally self-contained, they still interact with the framework for windowing and asset loading. The `VulkanSample` base class provides a template for both C and C++ bindings [framework/vulkan_sample.h:125-148]().

Title: Framework and Sample Relationship
```mermaid
graph TD
    subgraph "Framework Components"
        Window["Platform::Window"] --> |"Creates"| Surface["VkSurfaceKHR"]
        GLSLCompiler["GLSLCompiler"] --> |"Compiles"| ShaderModules["Shader Modules"]
        FileSystem["FileSystem"] --> |"Loads"| ShaderFiles["Shader Files"]
    end
    
    subgraph "Sample Components"
        Sample["Basic Sample"] --> |"Uses"| Window
        Sample --> |"Uses"| GLSLCompiler
        Sample --> |"Uses"| FileSystem
        Sample --> |"Creates"| VulkanResources["Vulkan Resources"]
    end
```
Sources: [samples/api/hello_triangle/hello_triangle.cpp:634-663](), [samples/api/hpp_hello_triangle/hpp_hello_triangle.cpp:535-568](), [framework/vulkan_sample.h:125-148]()

## Summary

The basic samples provide a foundation for understanding Vulkan by implementing the minimal requirements for rendering a triangle. They demonstrate initialization, swapchain management, pipeline creation, and the core rendering loop across different API versions and styles.

---

# Page: Advanced Samples

# Advanced Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- framework/common/hpp_vk_common.h
- framework/common/vk_common.cpp
- framework/common/vk_common.h
- samples/api/compute_nbody/compute_nbody.cpp
- samples/api/compute_nbody/compute_nbody.h
- samples/api/dynamic_uniform_buffers/dynamic_uniform_buffers.cpp
- samples/api/dynamic_uniform_buffers/dynamic_uniform_buffers.h
- samples/api/hdr/hdr.cpp
- samples/api/hpp_compute_nbody/hpp_compute_nbody.cpp
- samples/api/hpp_compute_nbody/hpp_compute_nbody.h
- samples/api/hpp_dynamic_uniform_buffers/hpp_dynamic_uniform_buffers.cpp
- samples/api/hpp_dynamic_uniform_buffers/hpp_dynamic_uniform_buffers.h
- samples/api/hpp_hdr/hpp_hdr.cpp
- samples/api/hpp_hdr/hpp_hdr.h
- samples/api/hpp_instancing/hpp_instancing.cpp
- samples/api/hpp_oit_linked_lists/README.adoc
- samples/api/hpp_oit_linked_lists/hpp_oit_linked_lists.cpp
- samples/api/hpp_separate_image_sampler/hpp_separate_image_sampler.cpp
- samples/api/hpp_terrain_tessellation/hpp_terrain_tessellation.cpp
- samples/api/hpp_texture_loading/hpp_texture_loading.cpp
- samples/api/hpp_texture_mipmap_generation/hpp_texture_mipmap_generation.h
- samples/api/hpp_timestamp_queries/hpp_timestamp_queries.cpp
- samples/api/instancing/instancing.cpp
- samples/api/oit_linked_lists/oit_linked_lists.cpp
- samples/api/terrain_tessellation/terrain_tessellation.cpp
- samples/api/texture_loading/texture_loading.cpp
- samples/api/texture_mipmap_generation/texture_mipmap_generation.cpp
- samples/api/timestamp_queries/timestamp_queries.cpp
- samples/extensions/synchronization_2/CMakeLists.txt
- samples/extensions/synchronization_2/synchronization_2.cpp
- samples/extensions/synchronization_2/synchronization_2.h
- shaders/oit_linked_lists/combine.frag

</details>



This page documents the more complex sample applications in the Vulkan-Samples repository that demonstrate advanced Vulkan techniques and features. These samples build upon the basic concepts and showcase real-world implementation patterns of sophisticated graphics and compute techniques.

## Overview of Advanced Samples

The advanced samples demonstrate complex Vulkan features and techniques that typically involve:

- Multiple render passes with complex dependencies.
- Advanced rendering techniques (HDR, bloom, tessellation).
- Compute shader integration and GPGPU simulations.
- Performance optimization and measurement using query pools.
- Memory management techniques like dynamic uniform buffers.

The samples can be divided into several categories based on the techniques they demonstrate:

```mermaid
flowchart TD
    subgraph "Advanced Samples Categories"
        direction TB
        AdvSamples["Advanced Samples"]
        
        AdvRender["Advanced Rendering Techniques"]
        CompSamples["Compute Samples"]
        MemOptSamples["Memory Optimization"]
        QuerySamples["Performance & Queries"]
        
        AdvSamples --> AdvRender
        AdvSamples --> CompSamples
        AdvSamples --> MemOptSamples
        AdvSamples --> QuerySamples
        
        AdvRender --> HDR["High Dynamic Range (HDR)"]
        AdvRender --> Textures["Advanced Textures"]
        AdvRender --> Tessellation["Terrain Tessellation"]
        
        CompSamples --> NBody["N-Body Simulation"]
        
        MemOptSamples --> DUB["Dynamic Uniform Buffers"]
        
        QuerySamples --> TimestampQ["Timestamp Queries"]
    end
```

Sources: [samples/api/hpp_hdr/hpp_hdr.cpp:18-42](), [samples/api/hpp_compute_nbody/hpp_compute_nbody.cpp:18-43](), [samples/api/hpp_dynamic_uniform_buffers/hpp_dynamic_uniform_buffers.cpp:18-56](), [samples/api/hpp_terrain_tessellation/hpp_terrain_tessellation.cpp:18-44](), [samples/api/hpp_timestamp_queries/hpp_timestamp_queries.cpp:18-44](), [samples/api/hpp_texture_loading/hpp_texture_loading.cpp:18-51]()

## Advanced Rendering Techniques

### High Dynamic Range (HDR) Rendering

The HDR sample demonstrates high dynamic range rendering with bloom effects using the C++ `vulkan.hpp` bindings. This technique preserves details in both bright and dark areas of a scene.

```mermaid
flowchart TD
    subgraph "HPPHDR Pipeline Flow"
        direction LR
        ScenePass["1. Offscreen Pass<br>(Scene Rendering)"]
        BloomPass["2. Bloom Filter Pass<br>(Extract Brightness)"]
        CompPass["3. Composition Pass<br>(Tone Mapping + Bloom)"]
        
        ScenePass -->|"Offscreen Color"| BloomPass
        BloomPass -->|"Filtered Texture"| CompPass
        ScenePass -->|"Scene Texture"| CompPass
    end
```

The implementation involves three distinct render passes:
1.  **Offscreen Pass**: Renders the 3D scene (Skybox and objects) into a high-precision offscreen framebuffer [samples/api/hpp_hdr/hpp_hdr.cpp:91-124]().
2.  **Bloom Pass**: If enabled, it filters the offscreen color attachment to extract bright areas into a separate texture [samples/api/hpp_hdr/hpp_hdr.cpp:127-151]().
3.  **Composition Pass**: Combines the original scene with the bloom texture and applies tone mapping [samples/api/hpp_hdr/hpp_hdr.cpp:160-193]().

Sources: [samples/api/hpp_hdr/hpp_hdr.cpp:81-200](), [samples/api/hpp_hdr/hpp_hdr.h:24-40]()

### Terrain Tessellation

The terrain tessellation sample demonstrates hardware tessellation to dynamically generate terrain detail. It uses `vk::PipelineStageFlagBits::eTessellationControl` and `vk::PipelineStageFlagBits::eTessellationEvaluation` to create varying levels of detail based on camera distance.

The sample requires specific GPU features:
- `tessellationShader`: Mandatory for the sample to run [samples/api/hpp_terrain_tessellation/hpp_terrain_tessellation.cpp:73-80]().
- `fillModeNonSolid`: Used for the wireframe visualization mode [samples/api/hpp_terrain_tessellation/hpp_terrain_tessellation.cpp:82-84]().
- `pipelineStatisticsQuery`: Used to count vertex and tessellation evaluation invocations [samples/api/hpp_terrain_tessellation/hpp_terrain_tessellation.cpp:86-88]().

Sources: [samples/api/hpp_terrain_tessellation/hpp_terrain_tessellation.cpp:69-93](), [samples/api/hpp_terrain_tessellation/hpp_terrain_tessellation.cpp:131-150]()

## Compute Samples

### N-Body Simulation

The N-Body simulation sample demonstrates using compute shaders for physics simulation of thousands of particles. It uses two passes and shared compute shader memory for efficiency.

```mermaid
classDiagram
    class HPPComputeNBody {
        +Compute compute
        +Graphics graphics
        +build_compute_command_buffer()
        +render(float delta_time)
    }
    class Compute {
        +vk::Pipeline pipeline_calculate
        +vk::Pipeline pipeline_integrate
        +vk::Buffer storage_buffer
        +vk::Semaphore semaphore
        +vk::Fence fence
    }
    class Graphics {
        +vk::Pipeline pipeline
        +vk::Semaphore semaphore
    }
    HPPComputeNBody *-- Compute
    HPPComputeNBody *-- Graphics
```

**Implementation Details:**
- **Calculate Pass**: Computes gravitational forces between all particles [samples/api/hpp_compute_nbody/hpp_compute_nbody.cpp:175-180]().
- **Integrate Pass**: Updates particle positions and velocities based on calculated forces [samples/api/hpp_compute_nbody/hpp_compute_nbody.cpp:189-192]().
- **Synchronization**: Uses `vk::BufferMemoryBarrier` to ensure compute writes are finished before the graphics pass reads the particle data as a vertex buffer [samples/api/hpp_compute_nbody/hpp_compute_nbody.cpp:100-108]().
- **Queue Ownership**: If graphics and compute use different queue families, the sample performs explicit ownership transfers [samples/api/hpp_compute_nbody/hpp_compute_nbody.cpp:98-109]().

Sources: [samples/api/hpp_compute_nbody/hpp_compute_nbody.cpp:79-136](), [samples/api/hpp_compute_nbody/hpp_compute_nbody.cpp:158-202](), [samples/api/hpp_compute_nbody/hpp_compute_nbody.h:47-80]()

## Memory Optimization Samples

### Dynamic Uniform Buffers

This sample demonstrates the use of `vk::DescriptorType::eUniformBufferDynamic`. Instead of one uniform buffer per object, it allocates one large buffer containing all matrices for the scene [samples/api/hpp_dynamic_uniform_buffers/hpp_dynamic_uniform_buffers.cpp:21-27]().

**Key Logic:**
- **Alignment**: Offsets must respect `minUniformBufferOffsetAlignment` reported by the device [samples/api/hpp_dynamic_uniform_buffers/hpp_dynamic_uniform_buffers.cpp:22-23]().
- **Dynamic Offsets**: During command buffer recording, a dynamic offset is passed to `bindDescriptorSets` to select the specific object's data [samples/api/hpp_dynamic_uniform_buffers/hpp_dynamic_uniform_buffers.cpp:142-145]().

Sources: [samples/api/hpp_dynamic_uniform_buffers/hpp_dynamic_uniform_buffers.cpp:114-153](), [samples/api/hpp_dynamic_uniform_buffers/hpp_dynamic_uniform_buffers.cpp:181-187]()

## Performance and Query Samples

### Timestamp Queries

The timestamp queries sample measures GPU execution time using `vk::QueryPool`. It tracks the duration of different rendering stages (Offscreen, Bloom, Composition) [samples/api/hpp_timestamp_queries/hpp_timestamp_queries.cpp:18-20]().

```mermaid
flowchart TB
    subgraph "Query Lifecycle"
        Reset["vkCmdResetQueryPool"]
        WriteStart["vkCmdWriteTimestamp (Top of Pipe)"]
        Work["Execute GPU Work"]
        WriteEnd["vkCmdWriteTimestamp (Bottom of Pipe)"]
        Results["vkGetQueryPoolResults"]
        
        Reset --> WriteStart --> Work --> WriteEnd --> Results
    end
```

**Implementation Steps:**
1.  **Validation**: Checks if the device and queue family support timestamps [samples/api/hpp_timestamp_queries/hpp_timestamp_queries.cpp:52-67]().
2.  **Recording**: Timestamps are written at the start and end of passes using `command_buffer.writeTimestamp` [samples/api/hpp_timestamp_queries/hpp_timestamp_queries.cpp:118-151]().
3.  **Retrieval**: Results are fetched on the host using `device.getQueryPoolResults` and converted to time using `device_limits.timestampPeriod` [samples/api/hpp_timestamp_queries/hpp_timestamp_queries.cpp:535-555]().

Sources: [samples/api/hpp_timestamp_queries/hpp_timestamp_queries.cpp:102-152](), [samples/api/hpp_timestamp_queries/hpp_timestamp_queries.cpp:526-555]()

## Framework Utility Support

The framework provides several helper functions in `hpp_vk_common.h` to simplify advanced operations:
- `image_layout_transition`: Wraps `VkImageMemoryBarrier` for C++ [framework/common/hpp_vk_common.h:110-153]().
- `get_suitable_depth_format`: Automatically finds the best depth format supported by the hardware [framework/common/hpp_vk_common.h:65-72]().
- `make_filters_valid`: Adjusts sampler filters if linear filtering is not supported for a specific format [framework/common/hpp_vk_common.h:155-161]().

Sources: [framework/common/hpp_vk_common.h:26-161](), [framework/common/vk_common.cpp:86-115]()

---

# Page: Building and CI/CD

# Building and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-Antora-doc.yml
- .github/workflows/build.yml
- .github/workflows/check.yml
- .gitmodules
- CMakeLists.txt
- app/CMakeLists.txt
- bldsys/cmake/component_helper.cmake
- bldsys/cmake/global_options.cmake
- bldsys/cmake/sample_helper.cmake
- components/core/CMakeLists.txt
- docs/build.adoc
- framework/geometry/frustum.cpp
- samples/extensions/open_gl_interop/CMakeLists.txt
- samples/extensions/open_gl_interop/open_gl_interop.cpp
- samples/extensions/open_gl_interop/open_gl_interop.h
- third_party/CMakeLists.txt

</details>



This page documents the build system and continuous integration/continuous deployment (CI/CD) pipeline used in the Vulkan Samples project. It covers how to build the project across multiple platforms, available CMake configuration options, and the automated testing and deployment processes.

For more detailed information about specific build systems, see [CMake Configuration](#4.1), [Android Build System](#4.2), and [CI/CD Pipeline](#4.3).

## Build System Overview

The Vulkan Samples project uses CMake as its primary build system, supporting Windows, Linux, macOS, iOS, and Android platforms. The build system is designed to handle platform-specific configurations while maintaining a unified approach to building samples through a modular component architecture.

```mermaid
graph TD
    subgraph "Build System Entry Points"
        Root["CMakeLists.txt (Root)"] --> TP["third_party/CMakeLists.txt"]
        Root --> COMP["components/CMakeLists.txt"]
        Root --> FRM["framework/CMakeLists.txt"]
        Root --> SMP["samples/CMakeLists.txt"]
        Root --> APP["app/CMakeLists.txt"]
    end

    subgraph "Core Logic & Helpers"
        Root --> GOPT["global_options.cmake"]
        Root --> SHELP["sample_helper.cmake"]
        Root --> CHELP["component_helper.cmake"]
    end

    subgraph "Code Entity Space"
        CHELP -- "registers" --> VKB_REG["vkb__register_component"]
        SHELP -- "defines" --> ADD_SMP["add_sample"]
        GOPT -- "sets" --> VKB_OPTS["VKB_VALIDATION_LAYERS, VKB_BUILD_SAMPLES, etc."]
    end

    subgraph "Platform Targets"
        APP --> WIN["Windows (MSVC/Ninja)"]
        APP --> LNX["Linux (Unix Makefiles)"]
        APP --> MAC["macOS/iOS (Xcode)"]
        APP --> AND["Android (Gradle/NDK)"]
    end
```

Sources: [CMakeLists.txt:20-155](), [bldsys/cmake/global_options.cmake:116-128](), [bldsys/cmake/component_helper.cmake:25-83](), [bldsys/cmake/sample_helper.cmake:24-52]()

### Key CMake Options

The build system provides numerous configuration options to customize the build, defined primarily in `global_options.cmake`:

| Option | Description | Default |
|--------|-------------|---------|
| `VKB_BUILD_SAMPLES` | Enable building all samples | `ON` |
| `VKB_BUILD_TESTS` | Enable building tests | `OFF` |
| `VKB_VALIDATION_LAYERS` | Enable Vulkan validation layers | `OFF` |
| `VKB_VULKAN_DEBUG` | Enable Vulkan debugging (markers/labels) | `ON` |
| `VKB_WARNINGS_AS_ERRORS` | Treat compiler warnings as errors | `ON` |
| `VKB_PROFILING` | Enable Tracy profiler integration | `OFF` |
| `VKB_WSI_SELECTION` | Select window system (XCB, XLIB, WAYLAND, D2D) | `"XCB"` |
| `VKB_SKIP_SLANG_SHADER_COMPILATION` | Disable Slang shader compilation | `OFF` |

For a deep dive into all available options and shader pipeline configuration, see [CMake Configuration](#4.1).

Sources: [docs/build.adoc:39-115](), [bldsys/cmake/global_options.cmake:116-128]()

## Build Acceleration

The build system automatically detects and integrates with `ccache` or `sccache` to accelerate compilation by caching artifacts. On Windows, it specifically modifies MSVC flags to `/Z7` to ensure compatibility with these caching tools.

```mermaid
graph LR
    subgraph "Acceleration Logic"
        Detect["CMake Tool Detection"] --> SccacheCheck{"SCCACHE_FOUND?"}
        SccacheCheck -- "Yes" --> SetSccache["Set CMAKE_CXX_COMPILER_LAUNCHER"]
        SccacheCheck -- "No" --> CcacheCheck{"CCACHE_FOUND?"}
        CcacheCheck -- "Yes" --> SetCcache["Set CMAKE_CXX_COMPILER_LAUNCHER"]
    end

    subgraph "Compiler Flags"
        MSVC{"Is MSVC?"} -- "Yes" --> Z7["Replace /Zi with /Z7"]
    end

    SetSccache --> MSVC
    SetCcache --> MSVC
```

Sources: [CMakeLists.txt:22-34](), [CMakeLists.txt:116-123](), [.github/workflows/build.yml:35-46]()

## CI/CD Pipeline

The project utilizes GitHub Actions for robust continuous integration. The pipeline is split into build verification and quality assurance checks.

### Build Matrix and Workflows
The `build.yml` workflow executes a comprehensive matrix across Windows, Ubuntu, macOS, iOS, and Android. It includes specialized builds like "Direct To Display" (D2D) for Linux environments without a window manager.

*   **Standard Builds**: Windows (MSVC/Ninja), Ubuntu (GCC/Clang), macOS (Clang).
*   **Mobile Builds**: Android (Gradle/NDK), iOS (Xcode/MoltenVK).
*   **Documentation**: Antora-based documentation generation.

Sources: [.github/workflows/build.yml:14-130](), [.github/workflows/build.yml:131-199](), [.github/workflows/build-Antora-doc.yml:1-117]()

### Quality Assurance
The `check.yml` workflow enforces project standards before code is merged:

*   **Clang Format/Tidy**: Enforces consistent style and performs static analysis.
*   **Snake Case Check**: Verifies that naming conventions adhere to the project's `snake_case` requirement.
*   **Copyright Headers**: Ensures the Apache-2.0 license header is present.
*   **Doxygen**: Validates that documentation syntax is correct.

For details on the CI configuration and quality tools, see [CI/CD Pipeline](#4.3).

Sources: [.github/workflows/check.yml:34-105](), [docs/build.adoc:116-128]()

## Platform-Specific Build Systems

### Desktop (Windows, Linux, macOS)
Desktop builds rely on standard CMake workflows. Windows users typically generate Visual Studio solutions, while Linux and macOS users use Ninja or Unix Makefiles. The build system handles finding the Vulkan SDK and shader compilers (`glslc`, `dxc`, `slangc`) automatically.

Sources: [CMakeLists.txt:44-103](), [docs/build.adoc:159-296]()

### Android Build System
Android integration is complex, involving a Python generation script (`scripts/generate.py`) that triggers CMake to create a Gradle-compatible project structure. It handles asset syncing via `adb` and integrates the Vulkan Validation Layers (VVL) into the APK.

For detailed Android instructions, see [Android Build System](#4.2).

Sources: [docs/build.adoc:348-459](), [.github/workflows/build.yml:154-159](), [app/CMakeLists.txt:63-84]()

### iOS and MoltenVK
On Apple platforms, the build system can be configured to use MoltenVK standalone or through the Vulkan SDK. It manages Xcode schemes and environment variables like `DYLD_LIBRARY_PATH` to ensure proper library loading.

Sources: [bldsys/cmake/global_options.cmake:34-111](), [app/CMakeLists.txt:104-165]()

## Adding New Samples

The framework provides a `sample_helper.cmake` module that simplifies adding new samples. The `add_sample` and `add_sample_with_tags` functions automate target creation, shader compilation, and registration with the main application.

```mermaid
graph TD
    User["Developer"] -- "calls" --> AS["add_sample()"]
    AS -- "calls" --> ASWT["add_sample_with_tags()"]
    ASWT -- "calls" --> AP["add_project()"]
    AP -- "creates" --> LIB["add_library(... OBJECT ...)"]
    AP -- "links" --> FR["target_link_libraries(... framework ...)"]
```

Sources: [bldsys/cmake/sample_helper.cmake:24-52](), [bldsys/cmake/sample_helper.cmake:54-116](), [bldsys/cmake/sample_helper.cmake:118-161]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build-Antora-doc.yml
- .github/workflows/build.yml
- .github/workflows/check.yml
- .gitmodules
- CMakeLists.txt
- app/CMakeLists.txt
- bldsys/cmake/component_helper.cmake
- bldsys/cmake/create_sample_project.cmake
- bldsys/cmake/global_options.cmake
- bldsys/cmake/sample_helper.cmake
- bldsys/cmake/template/sample/sample.cpp.in
- bldsys/cmake/template/sample/sample.h.in
- bldsys/cmake/template/sample_api/CMakeLists.txt.in
- bldsys/cmake/template/sample_api/sample.cpp.in
- bldsys/cmake/template/sample_api/sample.h.in
- components/core/CMakeLists.txt
- docs/build.adoc
- framework/common/error.cpp
- framework/geometry/frustum.cpp
- samples/extensions/open_gl_interop/CMakeLists.txt
- samples/extensions/open_gl_interop/open_gl_interop.cpp
- samples/extensions/open_gl_interop/open_gl_interop.h
- shaders/triangle.vert
- third_party/CMakeLists.txt

</details>



This document explains the CMake build system configuration for the Vulkan Samples repository. It covers the structure of the build system, available configuration options, and platform-specific customizations. For information about Android-specific build system details, see Android Build System.

## Overview

The Vulkan Samples repository uses CMake as its build system. The build system is designed to be:

- **Cross-platform**: Support for Windows, Linux, macOS, iOS, and Android [CMakeLists.txt:38-154]().
- **Configurable**: Extensive options for validation layers, profiling, and sample selection [bldsys/cmake/global_options.cmake:116-128]().
- **Component-based**: A modular architecture using a custom registration system for framework parts [bldsys/cmake/component_helper.cmake:25-83]().
- **Extensible**: Automated discovery of shader compilers and third-party dependencies [CMakeLists.txt:43-103]().

Sources: [CMakeLists.txt:38-154](), [bldsys/cmake/global_options.cmake:116-128](), [bldsys/cmake/component_helper.cmake:25-83]()

## CMake Structure

The CMake build system is organized hierarchically. The root `CMakeLists.txt` initializes the project and includes helper modules before descending into subdirectories.

### Build System Logic Flow
The following diagram illustrates how the main configuration scripts interact to define the build environment.

```mermaid
graph TD
    subgraph "Initialization"
        Root["CMakeLists.txt"]
        GlobalOpts["global_options.cmake"]
        CompHelper["component_helper.cmake"]
        SampHelper["sample_helper.cmake"]
    end
    
    subgraph "Target Definition"
        ThirdParty["third_party/CMakeLists.txt"]
        Components["components/CMakeLists.txt"]
        Framework["framework/CMakeLists.txt"]
        Samples["samples/CMakeLists.txt"]
        App["app/CMakeLists.txt"]
    end
    
    Root --> GlobalOpts
    Root --> CompHelper
    Root --> SampHelper
    Root --> ThirdParty
    Root --> Components
    Root --> Framework
    Root --> Samples
    Root --> App
    
    subgraph "Key Custom Functions"
        vkb_reg["vkb__register_component()"]
        add_samp["add_sample()"]
    end
    
    CompHelper -.-> vkb_reg
    SampHelper -.-> add_samp
```

Sources: [CMakeLists.txt:129-154](), [bldsys/cmake/global_options.cmake:1-19](), [bldsys/cmake/sample_helper.cmake:1-22](), [bldsys/cmake/component_helper.cmake:18-25]()

## CMake Options

The repository provides many CMake options to customize the build. These can be set via command line (`-DOPTION=VALUE`) or CMake GUI.

### Core Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `VKB_BUILD_SAMPLES` | `ON` | Enable generation and building of Vulkan samples [bldsys/cmake/global_options.cmake:122](). |
| `VKB_BUILD_TESTS` | `OFF` | Enable building of Vulkan practice tests [bldsys/cmake/global_options.cmake:123](). |
| `VKB_VALIDATION_LAYERS` | `OFF` | Enable standard validation layers [bldsys/cmake/global_options.cmake:117](). |
| `VKB_PROFILING` | `OFF` | Enable Tracy profiler integration [bldsys/cmake/global_options.cmake:127](). |
| `VKB_WSI_SELECTION` | `"XCB"` | Select WSI target for Linux (XCB, XLIB, WAYLAND, D2D) [bldsys/cmake/global_options.cmake:124](). |

### Validation Layer Specializations
These options implicitly enable `VKB_VALIDATION_LAYERS` when set to `ON`:
- `VKB_VALIDATION_LAYERS_GPU_ASSISTED`: For descriptor indexing and bounds checks [bldsys/cmake/global_options.cmake:118]().
- `VKB_VALIDATION_LAYERS_BEST_PRACTICES`: Performance and API usage warnings [bldsys/cmake/global_options.cmake:119]().
- `VKB_VALIDATION_LAYERS_SYNCHRONIZATION`: Detects race conditions [bldsys/cmake/global_options.cmake:120]().

Sources: [bldsys/cmake/global_options.cmake:116-128](), [docs/build.adoc:26-108]()

## Component System

The framework uses a custom component registration system defined in `component_helper.cmake`. This allows for modularity and parallel compilation of discrete framework units.

### Component Registration Pipeline
The `vkb__register_component` function automatically determines if a library should be `STATIC` (if source files are provided) or `INTERFACE` (header-only) [bldsys/cmake/component_helper.cmake:41-60]().

```mermaid
flowchart LR
    A["vkb__register_component(NAME core ...)"] --> B{"Has SRC?"}
    B -- "Yes" --> C["add_library(vkb__core STATIC)"]
    B -- "No" --> D["add_library(vkb__core INTERFACE)"]
    C --> E["target_compile_features(... cxx_std_17)"]
    D --> E
    E --> F["add_dependencies(vkb__components vkb__core)"]
```

Sources: [bldsys/cmake/component_helper.cmake:25-83](), [components/core/CMakeLists.txt:17-34]()

## Sample Registration

Samples are registered using `add_sample()` or `add_sample_with_tags()`. This creates an `OBJECT` library for each sample, which is then linked into the main `vulkan_samples` application [bldsys/cmake/sample_helper.cmake:157-161]().

### Data Flow for Sample Creation
The `add_project` function handles the heavy lifting of setting up source groups and target properties.

```mermaid
sequenceDiagram
    participant S as Sample CMakeLists
    participant H as sample_helper.cmake
    participant T as CMake Target
    
    S->>H: add_sample(ID hello_triangle ...)
    H->>H: add_sample_with_tags()
    H->>H: add_project()
    H->>T: add_library(hello_triangle OBJECT)
    H->>T: set_target_properties(SAMPLE_CATEGORY, SAMPLE_AUTHOR)
    H->>T: target_link_libraries(PRIVATE framework)
```

Sources: [bldsys/cmake/sample_helper.cmake:24-116](), [bldsys/cmake/sample_helper.cmake:158-186]()

## Shader Compilation Pipeline

The build system automatically detects and configures compilers for GLSL, HLSL, and Slang.

- **Discovery**: The root script searches the `VULKAN_SDK` path for `glslc`, `dxc`, and `slangc` [CMakeLists.txt:43-87]().
- **Integration**: Shaders are added to source groups in IDEs (like Visual Studio) for better visibility [bldsys/cmake/sample_helper.cmake:142-155]().
- **Customization**: Additional flags can be passed via `DXC_ADDITIONAL_ARGUMENTS` or `GLSLC_ADDITIONAL_ARGUMENTS` [bldsys/cmake/sample_helper.cmake:26-51]().

Sources: [CMakeLists.txt:43-87](), [bldsys/cmake/sample_helper.cmake:142-155]()

## Third-Party Dependencies

Dependencies are managed in `third_party/CMakeLists.txt`. Most are integrated as `INTERFACE` libraries to simplify include management across the framework.

| Library | Type | Purpose |
|---------|------|---------|
| `volk` | `STATIC` | Vulkan meta-loader [third_party/CMakeLists.txt:196](). |
| `vma` | `INTERFACE` | Vulkan Memory Allocator [third_party/CMakeLists.txt:94](). |
| `ktx` | `STATIC` | Texture loading (KTX/BasisU) [third_party/CMakeLists.txt:174](). |
| `glm` | `INTERFACE` | Mathematics library [third_party/CMakeLists.txt:24](). |
| `tinygltf` | `INTERFACE` | GLTF scene loading [third_party/CMakeLists.txt:40](). |

Sources: [third_party/CMakeLists.txt:24-201](), [.gitmodules:1-53]()

## Platform Customizations

### Windows (MSVC)
- Configures `/Z7` for `ccache`/`sccache` compatibility [CMakeLists.txt:116-123]().
- Sets `VS_STARTUP_PROJECT` and `VS_DEBUGGER_WORKING_DIRECTORY` for a "ready-to-run" experience in Visual Studio [app/CMakeLists.txt:87-91]().

### Linux (WSI)
- WSI selection affects preprocessor definitions like `VK_USE_PLATFORM_XCB_KHR` or `VK_USE_PLATFORM_WAYLAND_KHR` [third_party/CMakeLists.txt:66-90]().
- `D2D` (Direct to Display) mode sets `VK_USE_PLATFORM_DISPLAY_KHR` [third_party/CMakeLists.txt:84-87]().

### Apple (macOS/iOS)
- **Portability**: `VKB_ENABLE_PORTABILITY` is default `ON` to handle `VK_KHR_portability_subset` [bldsys/cmake/global_options.cmake:36]().
- **MoltenVK**: Automated search for MoltenVK in the SDK or custom paths [bldsys/cmake/global_options.cmake:40-51]().
- **Code Signing**: Logic to handle iOS device vs. simulator signing requirements [app/CMakeLists.txt:113-137]().

Sources: [CMakeLists.txt:116-123](), [app/CMakeLists.txt:87-91](), [third_party/CMakeLists.txt:66-90](), [bldsys/cmake/global_options.cmake:34-87](), [app/CMakeLists.txt:113-137]()

---

# Page: Android Build System

# Android Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/android/AndroidManifest.xml
- app/android/java/com/khronos/vulkan_samples/FilterDialog.java
- app/android/java/com/khronos/vulkan_samples/NativeSampleActivity.java
- app/android/java/com/khronos/vulkan_samples/SampleArrayAdapter.java
- app/android/java/com/khronos/vulkan_samples/SampleLauncherActivity.java
- app/android/java/com/khronos/vulkan_samples/TabFragment.java
- app/android/java/com/khronos/vulkan_samples/ViewPagerAdapter.java
- app/android/java/com/khronos/vulkan_samples/common/Notifications.java
- app/android/java/com/khronos/vulkan_samples/common/Utils.java
- app/android/java/com/khronos/vulkan_samples/model/Permission.java
- app/android/java/com/khronos/vulkan_samples/model/Sample.java
- app/android/java/com/khronos/vulkan_samples/model/SampleStore.java
- app/android/res/layout/fragment_tab.xml
- app/android/res/layout/listview_item.xml
- app/android/res/values/strings.xml
- bldsys/cmake/android_package.cmake
- bldsys/cmake/android_sync_folder.cmake
- bldsys/cmake/create_gradle_project.cmake
- bldsys/cmake/template/gradle/app.build.gradle.in
- bldsys/cmake/template/gradle/build.gradle.in
- bldsys/cmake/template/gradle/download_vvl.gradle
- bldsys/cmake/template/gradle/gradle-wrapper.jar
- bldsys/cmake/template/gradle/gradle-wrapper.properties.in
- bldsys/cmake/template/gradle/gradle.properties.in
- bldsys/cmake/template/gradle/gradlew
- bldsys/cmake/template/gradle/gradlew.bat

</details>



## Overview

The Android build system in the Vulkan-Samples repository provides a specialized workflow for packaging Vulkan C++ samples into Android applications. It bridges the gap between the cross-platform CMake framework and the Android-specific Gradle build system. The system automates the generation of a complete Android Studio-compatible project, manages native dependencies like the Vulkan Validation Layers (VVL), and provides a Java-based launcher UI for navigating samples on-device.

Sources: [bldsys/cmake/create_gradle_project.cmake:1-33](), [app/android/java/com/khronos/vulkan_samples/SampleLauncherActivity.java:47-72]()

## Architecture & Data Flow

The build process is initiated via `scripts/generate.py android`, which invokes CMake to execute `create_gradle_project.cmake`. This script acts as a project factory, consuming templates to produce a standalone Gradle project.

### Build System Entity Mapping

This diagram maps high-level build stages to the specific files and logic responsible for them.

```mermaid
flowchart TD
    subgraph "Project Generation (CMake Space)"
        GenScript["create_gradle_project.cmake"]
        Templates["bldsys/cmake/template/gradle/*.in"]
        Utils["bldsys/cmake/utils.cmake"]
    end

    subgraph "Native Configuration (NDK/Gradle Bridge)"
        AppGradle["app.build.gradle.in"]
        VVL_Script["download_vvl.gradle"]
    end

    subgraph "Android Runtime (Java Space)"
        Launcher["SampleLauncherActivity.java"]
        NativeAct["NativeSampleActivity.java"]
        GameAct["com.google.androidgamesdk.GameActivity"]
    end

    GenScript -- "configures" --> Templates
    Templates -- "produces" --> AppGradle
    AppGradle -- "applies" --> VVL_Script
    AppGradle -- "links" --> NativeAct
    Launcher -- "intents to" --> NativeAct
    NativeAct -- "inherits" --> GameAct
```

Sources: [bldsys/cmake/create_gradle_project.cmake:22-32](), [bldsys/cmake/template/gradle/app.build.gradle.in:6-9](), [app/android/java/com/khronos/vulkan_samples/NativeSampleActivity.java:43-43]()

## Project Generation Logic

The script `create_gradle_project.cmake` is responsible for translating CMake variables into Gradle configurations. It uses `configure_file` to inject paths and settings into `.in` template files.

### Key Configuration Mappings
The script processes several lists to populate the `sourceSets` in the generated `build.gradle`:

| CMake Variable | Gradle Property | Implementation Detail |
| :--- | :--- | :--- |
| `ASSET_DIRS` | `assets.srcDirs` | Resolves relative paths to absolute before joining [bldsys/cmake/create_gradle_project.cmake:84-103]() |
| `RES_DIRS` | `res.srcDirs` | Handles Android resource folders [bldsys/cmake/create_gradle_project.cmake:106-125]() |
| `JAVA_DIRS` | `java.srcDirs` | Includes framework and sample Java code [bldsys/cmake/create_gradle_project.cmake:128-147]() |
| `NATIVE_SCRIPT` | `externalNativeBuild.cmake.path` | Points Gradle to the root `CMakeLists.txt` [bldsys/cmake/create_gradle_project.cmake:172-180]() |
| `ARCH_ABI` | `ndk.abiFilters` | Validates against `armeabi-v7a`, `arm64-v8a`, etc. [bldsys/cmake/create_gradle_project.cmake:65-81]() |

Sources: [bldsys/cmake/create_gradle_project.cmake:37-47](), [bldsys/cmake/template/gradle/app.build.gradle.in:50-58]()

## Native Dependency Management

### Vulkan Validation Layers (VVL)
Unlike desktop platforms where layers are often system-installed, Android requires layers to be bundled within the APK. The build system automates this via `download_vvl.gradle`.

1.  **Version Control**: Defined by `ext.vvl_version` (e.g., `1.4.341.0`) in `app.build.gradle.in` [bldsys/cmake/template/gradle/app.build.gradle.in:5-5]().
2.  **Automated Download**: The `download` task fetches the Android binary zip from the Khronos GitHub repository [bldsys/cmake/template/gradle/download_vvl.gradle:51-57]().
3.  **Unzipping & Integration**: The `unzip` task extracts `.so` files into a local `layerLib/jniLibs` directory, which is then added to the `sourceSets.main.jniLibs` [bldsys/cmake/template/gradle/download_vvl.gradle:60-66]().
4.  **Task Hooking**: The download/unzip process is injected into the standard Android build lifecycle by hooking into `mergeDebugJniLibFolders` and `mergeReleaseJniLibFolders` [bldsys/cmake/template/gradle/download_vvl.gradle:78-81]().

Sources: [bldsys/cmake/template/gradle/download_vvl.gradle:39-81]()

## Android Runtime Environment

The application entry point and sample management are handled by two primary Java activities.

### Launcher and Native Integration

```mermaid
sequenceDiagram
    participant User
    participant Launcher as SampleLauncherActivity
    participant Store as SampleStore
    participant Native as NativeSampleActivity
    participant CPP as Native C++ Code

    User->>Launcher: Opens App
    Launcher->>Launcher: loadNativeLibrary()
    Launcher->>CPP: getSamples() (JNI Call)
    CPP-->>Launcher: Array of Sample Metadata
    Launcher->>Store: Initialize with Metadata
    User->>Launcher: Selects Sample
    Launcher->>Native: StartActivity(Intent with Args)
    Native->>Native: onCreate()
    Native->>Native: setSystemUiVisibility(Immersive)
    Native->>CPP: GameActivity_onCreate
```

Sources: [app/android/java/com/khronos/vulkan_samples/SampleLauncherActivity.java:68-71](), [app/android/java/com/khronos/vulkan_samples/NativeSampleActivity.java:50-71]()

### Key Classes

*   **`SampleLauncherActivity`**: The main entry point defined in `AndroidManifest.xml` [app/android/AndroidManifest.xml:32-38](). It uses JNI to query available samples from the C++ framework and displays them in a filtered list [app/android/java/com/khronos/vulkan_samples/SampleLauncherActivity.java:68-83]().
*   **`NativeSampleActivity`**: Extends `com.google.androidgamesdk.GameActivity` [app/android/java/com/khronos/vulkan_samples/NativeSampleActivity.java:43-43](). It manages the immersive sticky UI mode and handles fatal errors by displaying an `AlertDialog` on the UI thread [app/android/java/com/khronos/vulkan_samples/NativeSampleActivity.java:59-101]().
*   **`SampleStore`**: A Java-side model that holds the collection of available samples discovered via JNI [app/android/java/com/khronos/vulkan_samples/SampleLauncherActivity.java:55-55]().

Sources: [app/android/java/com/khronos/vulkan_samples/SampleLauncherActivity.java:47-84](), [app/android/java/com/khronos/vulkan_samples/NativeSampleActivity.java:43-102]()

## Deployment & Asset Syncing

For rapid iteration without full APK reinstalls, the system provides `android_sync_folder.cmake`. This script uses `adb` to push assets directly to the device.

1.  **Temp Storage**: Files are first pushed to `/data/local/tmp/` using `adb push --sync` [bldsys/cmake/android_sync_folder.cmake:31-41]().
2.  **Internal Move**: Files are then moved to the final application-accessible directory and permissions are set to `777` [bldsys/cmake/android_sync_folder.cmake:70-93]().

Sources: [bldsys/cmake/android_sync_folder.cmake:26-98]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .copyrightignore
- .github/docker/Dockerfile
- .github/docker/files/package-list.txt
- .github/docker/readme.md
- .github/workflows/build-Antora-doc.yml
- .github/workflows/build.yml
- .github/workflows/check.yml
- .github/workflows/image.yml
- .gitlab-ci.yml
- .pre-commit-config.yaml
- CONTRIBUTING.adoc
- app/CMakeLists.txt
- bldsys/cmake/global_options.cmake
- components/unix/include/unix/context.hpp
- docs/README.adoc
- docs/build.adoc
- framework/geometry/frustum.cpp

</details>



This document describes the Continuous Integration and Deployment (CI/CD) processes for the Vulkan Samples repository. The pipeline automates code quality enforcement, cross-platform build verification, and documentation generation using GitHub Actions and GitLab CI.

## Pipeline Architecture

The repository utilizes a multi-layered CI approach to ensure that contributions do not break the build on any supported platform (Windows, Linux, macOS, Android, iOS) and adhere to strict coding standards.

```mermaid
graph TD
    subgraph "Triggers [GitHub/GitLab]"
        Push["push to main"]
        PR["pull_request"]
    end

    subgraph "Quality Checks [.github/workflows/check.yml]"
        CF["clang_format"]
        CT["clang_tidy"]
        SC["snake_case_check.py"]
        CP["check_copyright_headers.py"]
        DX["doxygen"]
    end

    subgraph "Build Matrix [.github/workflows/build.yml]"
        Win["Windows (MSVC)"]
        Lin["Ubuntu (GCC/Clang)"]
        Mac["macOS (Clang)"]
        And["Android (NDK/Gradle)"]
        iOS["iOS (Xcode)"]
    end

    subgraph "Artifacts & Docs"
        Antora["Antora Documentation"]
        Docker["Docker Image (ghcr.io)"]
    end

    Push --> QualityChecks
    PR --> QualityChecks
    QualityChecks --> BuildMatrix
    BuildMatrix --> Antora
```
Sources: [.github/workflows/build.yml:1-7](), [.github/workflows/check.yml:1-6](), [.gitlab-ci.yml:1-5]()

## GitHub Actions Workflows

GitHub Actions serves as the primary automation engine for the repository.

### 1. Build Workflow (`build.yml`)
This workflow handles the compilation of the core framework and samples across all target operating systems.

*   **Caching Strategy**: Uses `ccache` for Unix-like systems and `sccache` for Windows to reduce build times [ .github/workflows/build.yml:35-46 ]().
*   **Android Build**: Utilizes a custom Python script `scripts/generate.py` to prepare the environment before invoking `gradlew` [ .github/workflows/build.yml:154-159 ]().
*   **Direct to Display (D2D)**: A specific job validates Linux builds using the `VKB_WSI_SELECTION=D2D` configuration [ .github/workflows/build.yml:127-129 ]().
*   **V2 Components**: Validates the modular component system by building the `vkb__components` target [ .github/workflows/build.yml:82 ]().

Sources: [.github/workflows/build.yml:15-22](), [.github/workflows/build.yml:50-51](), [.github/workflows/build.yml:106-107]()

### 2. Quality Checks Workflow (`check.yml`)
Enforces project standards before code is merged.

| Job Name | Tool / Script | Description |
| :--- | :--- | :--- |
| `clang_format` | `clang-format-15` | Validates code style against `.clang-format` [ .github/workflows/check.yml:64-89 ](). |
| `clang_tidy` | `run-clang-tidy` | Performs static analysis with `google-*` checks [ .github/workflows/check.yml:90-105 ](). |
| `snake_case_check`| `snake_case_check.py`| Ensures file and variable naming follows `snake_case` [ .github/workflows/check.yml:54-63 ](). |
| `copyright_headers`| `check_copyright_headers.py`| Validates Apache-2.0 license headers [ .github/workflows/check.yml:44-53 ](). |
| `doxygen` | `doxygen` | Checks for documentation syntax errors [ .github/workflows/check.yml:34-43 ](). |

Sources: [.github/workflows/check.yml:17](), [.github/workflows/check.yml:104](), [.gitlab-ci.yml:27-36]()

## Docker Tooling

The CI environment is standardized using a Docker image hosted at `ghcr.io/khronosgroup/vulkan-samples`.

### Dockerfile Composition
The container provides a "ready-to-build" environment containing:
*   **Compilers & Build Systems**: CMake 3.22.1, Ninja, GCC, Clang [ .github/docker/Dockerfile:101-115 ]().
*   **Android Stack**: NDK r28c, SDK Tools, and Gradle 7.0.2 [ .github/docker/Dockerfile:60-88 ]().
*   **Quality Tools**: LLVM 10 (Clang-Tidy/Format), Doxygen, and ImageMagick [ .github/docker/Dockerfile:48-57 ](), [ .github/docker/Dockerfile:118-124 ]().

Sources: [.github/docker/Dockerfile:17-42](), [.github/workflows/image.yml:9-39]()

## GitLab CI Integration

A parallel pipeline exists in GitLab to provide redundant verification and specialized testing.

```mermaid
flowchart LR
    subgraph "GitLab Stages [.gitlab-ci.yml]"
        S1["Check"] --> S2["Build"]
        S2 --> S3["Test"]
        S3 --> S4["Package"]
    end

    subgraph "Specific Tasks"
        ST["SystemTest (Windows GPU)"]
        GS["GenerateSample (Python)"]
        EP["ExternalProject (Integration)"]
    end

    S3 --- ST
    S3 --- GS
    S4 --- EP
```
*   **System Testing**: Runs `tests/system_test/system_test.py` on Windows runners with GPU access [ .gitlab-ci.yml:121-138 ]().
*   **Sample Generation**: Validates the `scripts/generate.py` functionality to ensure new samples can be scaffolded correctly [ .gitlab-ci.yml:107-119 ]().
*   **External Project**: Verifies that the framework can be consumed as a sub-project [ .gitlab-ci.yml:139-170 ]().

Sources: [.gitlab-ci.yml:1-5](), [.gitlab-ci.yml:57-58]()

## Documentation Generation

The pipeline supports two forms of documentation:
1.  **Doxygen**: Automated syntax checking of source code comments during the `Check` phase [ .github/workflows/check.yml:34-43 ]().
2.  **Antora**: A sophisticated documentation site built from AsciiDoc files (e.g., `CONTRIBUTING.adoc`, `docs/build.adoc`).

### Data Flow for Documentation
```mermaid
graph LR
    AD["AsciiDoc Files"] --> Antora["Antora Engine"]
    Antora --> Site["Static HTML Site"]
    Check["check.yml"] -- "Validates" --> Doxy["Doxygen Warnings"]
```
Sources: [.github/workflows/build-Antora-doc.yml:1-20](), [docs/build.adoc:19-26](), [CONTRIBUTING.adoc:19-22]()

## Local Development Verification

Contributors are encouraged to run checks locally using `pre-commit` or provided scripts before pushing [ CONTRIBUTING.adoc:35-55 ]().

*   **Pre-commit**: `pip install pre-commit && pre-commit install` [ CONTRIBUTING.adoc:42-43 ]().
*   **Manual Format**: `./scripts/clang_format.py main` [ CONTRIBUTING.adoc:50 ]().
*   **Manual Copyright**: `./scripts/copyright.py main --fix` [ CONTRIBUTING.adoc:52 ]().

Sources: [.pre-commit-config.yaml:1-10](), [CONTRIBUTING.adoc:142-149]()

---

# Page: Additional Systems

# Additional Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- components/core/include/core/util/error.hpp
- framework/common/error.h
- framework/common/utils.cpp
- framework/common/utils.h
- framework/core/shader_module.h
- framework/gltf_loader.cpp
- framework/scene_graph/components/hpp_image.cpp
- framework/scene_graph/components/hpp_image.h
- framework/scene_graph/components/image.cpp
- framework/scene_graph/components/image.h
- framework/scene_graph/components/image/astc.cpp
- framework/scene_graph/components/image/ktx.cpp
- framework/spirv_reflection.h
- framework/stats/hwcpipe_stats_provider.cpp
- framework/stats/hwcpipe_stats_provider.h
- framework/stats/stats.cpp
- framework/stats/stats.h
- framework/stats/stats_common.h
- framework/stats/stats_provider.cpp

</details>



This document outlines the auxiliary systems in the Vulkan Samples framework that provide essential supporting functionality. These systems enable performance monitoring, shader compilation, and 3D model loading, which are critical for developing and testing Vulkan applications.

The systems covered in this document include:
- **Statistics System**: For performance monitoring and profiling.
- **GLSL Compiler and Shader Management**: For compiling GLSL/HLSL/Slang shaders to SPIR-V and managing shader variants.
- **3D Model Loading**: For importing and processing 3D models via the glTF format, including texture decoding (ASTC, KTX, etc.).

For information about the core framework architecture, see [Core Framework Architecture](#2) and for information about the sample framework, see [Sample Framework](#3).

## Statistics System

The Statistics System provides comprehensive performance monitoring capabilities, allowing samples to track and display various metrics related to CPU and GPU performance. This system is essential for performance analysis and optimization of Vulkan applications.

### Statistics System Architecture

```mermaid
classDiagram
    class Stats {
        -RenderContext& render_context
        -std::set<StatIndex> requested_stats
        -std::vector<StatsProvider*> providers
        -CounterSamplingConfig sampling_config
        -std::map<StatIndex, std::vector<float>> counters
        +request_stats(stats, config)
        +update(delta_time)
        +begin_sampling(command_buffer)
        +end_sampling(command_buffer)
    }
    
    class StatsProvider {
        <<abstract>>
        +is_available(StatIndex): bool
        +get_graph_data(StatIndex): StatGraphData
        +sample(delta_time): Counters
        +continuous_sample(delta_time): Counters
        +begin_sampling(command_buffer)
        +end_sampling(command_buffer)
    }
    
    class FrameTimeStatsProvider {
        -Timer timer
        +FrameTimeStatsProvider(stats)
        +sample(delta_time): Counters
    }
    
    class HWCPipeStatsProvider {
        -std::unique_ptr<hwcpipe::sampler<>> sampler
        -StatDataMap stat_data
        +HWCPipeStatsProvider(stats)
        +sample(delta_time): Counters
    }
    
    class VulkanStatsProvider {
        -RenderContext& render_context
        -StatDataMap stat_data
        +VulkanStatsProvider(stats, config, context)
        +sample(delta_time): Counters
    }
    
    Stats "1" *-- "n" StatsProvider: contains
    StatsProvider <|-- FrameTimeStatsProvider: implements
    StatsProvider <|-- HWCPipeStatsProvider: implements
    StatsProvider <|-- VulkanStatsProvider: implements
```
Sources: [framework/stats/stats.h:47-203](), [framework/stats/stats.cpp:36-108](), [framework/stats/hwcpipe_stats_provider.h:39-103]()

### Statistics Types and Sampling
The system supports both **Polling Mode** (sampled during `update()`) and **Continuous Mode** (background thread sampling). It integrates with **HWCPipe** for ARM Mali GPU counters and uses Vulkan query pools for vendor-agnostic metrics.

For details, see [Statistics System](#5.1).

## GLSL Compiler and Shader Management

The framework includes a robust shader management system that handles compilation from high-level languages (GLSL, HLSL, Slang) to SPIR-V, performs reflection to automate descriptor set layouts, and manages shader variants.

### GLSL Compiler Architecture

```mermaid
classDiagram
    class GLSLCompiler {
        -static glslang::EShTargetLanguage env_target_language
        -static glslang::EShTargetLanguageVersion env_target_language_version
        +static set_target_environment(target_language, target_language_version)
        +compile_to_spirv(stage, glsl_source, entry_point, shader_variant, spirv, info_log): bool
    }
    
    class ShaderVariant {
        -std::string preamble
        -std::vector<std::string> processes
        +add_define(def)
        +add_undefine(undef)
        +get_preamble(): std::string
    }
    
    class ShaderModule {
        -Device& device
        -VkShaderStageFlagBits stage
        -std::vector<uint32_t> spirv
        -std::vector<ShaderResource> resources
        +get_resources(): std::vector<ShaderResource>
    }
    
    ShaderModule --> GLSLCompiler: uses
    ShaderModule --> ShaderVariant: uses
```
Sources: [framework/core/shader_module.h:195-262](), [framework/spirv_reflection.h:23-45]()

The `ShaderVariant` class allows for compile-time customization (e.g., `#define USE_SHADOWS`) which triggers the `GLSLCompiler` to regenerate SPIR-V binaries. Reflection data is used to populate `ShaderResource` structures, which the framework uses to bind descriptors automatically.

For details, see [GLSL Compiler and Shader Management](#5.2).

## 3D Model Loading

The framework uses a comprehensive glTF 2.0 loader to populate a scene graph (`vkb::sg::Scene`). This system handles complex geometry, PBR materials, and various texture formats.

### glTF Loader and Scene Graph

```mermaid
classDiagram
    class GLTFLoader {
        -Device& device
        +read_scene_from_file(file_name, scene_index): std::unique_ptr<sg::Scene>
    }
    
    class Scene {
        -Node* root_node
        -std::vector<std::unique_ptr<Component>> components
    }
    
    class Node {
        -Node* parent
        -std::vector<Node*> children
        -std::unordered_map<TypeId, Component*> components
    }
    
    class Image {
        <<abstract>>
        -std::vector<uint8_t> data
        -VkFormat format
        +create_vk_image(device)
    }

    class Astc {
        +decode(blockdim, extent, compressed_data)
    }

    GLTFLoader --> Scene : creates
    Scene "1" *-- "n" Node : contains
    Node "1" *-- "n" Component : contains
    Component <|-- Image : extends
    Image <|-- Astc : extends
    Image <|-- Ktx : extends
```
Sources: [framework/gltf_loader.h:71-140](), [framework/gltf_loader.cpp:498-619](), [framework/scene_graph/components/image.h:120-250]()

### Key Features:
- **Compressed Textures**: Supports **KTX** and **ASTC** formats. The `Astc` class provides software decoding via `astcenc` if hardware support is missing [framework/scene_graph/components/image/astc.cpp:153-209]().
- **Component System**: Models are loaded into an `sg::Node` hierarchy where `Mesh`, `Camera`, and `Light` are attached as components [framework/gltf_loader.cpp:1022-1091]().
- **Material Handling**: Automatically parses glTF PBR materials into `sg::PBRMaterial` components.

For details, see [3D Model Loading](#5.3).

## Integration and Usage

These systems are designed to work together within the `VulkanSample` lifecycle. For example, a sample might load a model using the `GLTFLoader`, compile specialized shaders for it using `ShaderVariant`, and monitor the rendering cost using the `Stats` system.

```mermaid
flowchart LR
    Sample["Sample Class"] --> Loader["GLTFLoader"]
    Sample --> Stats["Stats System"]
    Loader --> Scene["Scene Graph"]
    Scene --> Shaders["Shader Management"]
    Shaders --> Device["Vulkan Device"]
```
Sources: [framework/common/utils.cpp:218-230](), [framework/stats/stats.cpp:73-82]()

---

# Page: Statistics System

# Statistics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/plugins/user_interface_options/user_interface_options.cpp
- components/core/include/core/util/error.hpp
- framework/api_vulkan_sample.cpp
- framework/api_vulkan_sample.h
- framework/common/error.h
- framework/core/shader_module.h
- framework/gui.h
- framework/hpp_api_vulkan_sample.cpp
- framework/hpp_api_vulkan_sample.h
- framework/stats/hwcpipe_stats_provider.cpp
- framework/stats/hwcpipe_stats_provider.h
- framework/stats/stats.cpp
- framework/stats/stats.h
- framework/stats/stats_common.h
- framework/stats/stats_provider.cpp

</details>



The Statistics System in the Vulkan Samples framework provides comprehensive performance monitoring capabilities by collecting, processing, and displaying metrics about both CPU and GPU operations. This system helps developers profile their applications, identify bottlenecks, and understand the performance characteristics of Vulkan operations.

## Overview

The Statistics System is designed as a modular and extensible collection of components that work together to gather performance metrics from various sources. It supports both on-demand polling and continuous background monitoring, with minimal impact on the application's performance.

### Data Flow Architecture

The following diagram illustrates how the `vkb::Stats` class coordinates between the application and various specialized providers.

```mermaid
flowchart TD
    subgraph "Application Space"
        App["VulkanSample"]
    end

    subgraph "Logic Space"
        S["vkb::Stats"]
        SP["vkb::StatsProvider"]
    end

    subgraph "Provider Implementation Space"
        FTSP["vkb::FrameTimeStatsProvider"]
        HWP["vkb::HWCPipeStatsProvider"]
        VSP["vkb::VulkanStatsProvider"]
    end

    App --> |"request_stats()"| S
    App --> |"update(delta_time)"| S
    S --> |"sample()"| SP
    SP -.-> FTSP
    SP -.-> HWP
    SP -.-> VSP
    
    HWP --> |"uses"| HWCP["hwcpipe::sampler"]
    VSP --> |"queries"| VQP["VkQueryPool"]
    
    S --> |"populates"| CB["Circular Buffers\n(std::map<StatIndex, std::vector<float>> counters)"]
```

Sources: [framework/stats/stats.h:47-60](), [framework/stats/stats.cpp:36-77](), [framework/stats/hwcpipe_stats_provider.cpp:143-153]()

## Core Components

### Stats Class
The `vkb::Stats` class is the central manager. It maintains a list of active `vkb::StatsProvider` objects and stores history in circular buffers for UI graphing.

- **Buffer Management**: It resizes internal counters based on window width to ensure 1 value per 16 pixels [framework/stats/stats.cpp:110-121]().
- **Smoothing**: It uses exponential moving average (EMA) via an `alpha_smoothing` factor to reduce noise in displayed graphs [framework/stats/stats.cpp:135-147]().

### StatsProvider Hierarchy
The system uses an interface-based approach where each provider handles a subset of the `vkb::StatIndex` enum.

| Provider | Responsibility | Source |
| :--- | :--- | :--- |
| `FrameTimeStatsProvider` | Basic CPU frame delta timing. | [framework/stats/stats.cpp:73]() |
| `HWCPipeStatsProvider` | Mobile GPU counters (Mali/Adreno) via the HWCPipe library. | [framework/stats/hwcpipe_stats_provider.h:39-40]() |
| `VulkanStatsProvider` | Standard Vulkan Query Pools (Timestamp/Pipeline Stats). | [framework/stats/stats.cpp:77]() |

### Code Entity Relationship

```mermaid
classDiagram
    class Stats {
        -render_context : RenderContextC&
        -providers : vector~unique_ptr~StatsProvider~~
        -counters : map~StatIndex, vector~float~~
        +request_stats(wanted_stats, config)
        +update(delta_time)
        +push_sample(Counters)
    }
    
    class StatsProvider {
        <<interface>>
        +is_available(StatIndex) bool*
        +sample(delta_time) Counters*
        +continuous_sample(delta_time) Counters*
    }
    
    class HWCPipeStatsProvider {
        -sampler : unique_ptr~hwcpipe::sampler~
        -stat_data : StatDataMap
        +sample(delta_time) Counters
    }

    Stats "1" *-- "many" StatsProvider : manages
    HWCPipeStatsProvider --|> StatsProvider : implements
```

Sources: [framework/stats/stats.h:47-110](), [framework/stats/hwcpipe_stats_provider.h:39-103]()

## Sampling Modes

The system supports two distinct methods for gathering data, configured via `vkb::CounterSamplingConfig` [framework/stats/stats_common.h:97-108]().

### 1. Polling Mode
Statistics are collected synchronously during the `vkb::Stats::update` call, which usually happens once per frame [framework/stats/stats.cpp:153-164]().

### 2. Continuous Mode
A dedicated worker thread (`worker_thread`) samples at a high frequency (default 1ms interval) [framework/stats/stats.cpp:88-100]().
- **Worker**: `vkb::Stats::continuous_sampling_worker` runs in the background [framework/stats/stats.cpp:93-95]().
- **Synchronization**: Uses `continuous_sampling_mutex` to protect the `pending_samples` vector while the main thread consumes them [framework/stats/stats.cpp:170-185]().

Sources: [framework/stats/stats.cpp:88-100](), [framework/stats/stats_common.h:89-108]()

## HWCPipe Integration (Android/Mobile)

On Android, the `vkb::HWCPipeStatsProvider` bridges the framework to ARM Mali hardware counters.

- **Counter Mapping**: It maps internal `StatIndex` (like `gpu_fragment_cycles`) to `hwcpipe_counter` (like `MaliFragQueueActiveCy`) [framework/stats/hwcpipe_stats_provider.cpp:47-61]().
- **Fallback Logic**: If a specific counter is unavailable on the hardware, it attempts to use a `fallback_list` [framework/stats/hwcpipe_stats_provider.cpp:103-119]().
- **Scaling**: Metrics can be scaled `ByDeltaTime` (for per-second rates) or `ByCounter` (for ratios) [framework/stats/hwcpipe_stats_provider.cpp:238-243]().

Sources: [framework/stats/hwcpipe_stats_provider.cpp:43-132](), [framework/stats/stats_common.h:77-87]()

## GUI Visualization

The statistics are rendered using the `vkb::Gui` system, specifically through the `StatsView` helper class.

- **StatsView**: Acts as a bridge between the raw data in `vkb::Stats` and the ImGui-based drawer [framework/gui.h:126-155]().
- **StatGraphData**: Stores metadata for rendering, including the display name, string format (e.g., `"{:4.1f} M/s"`), and scaling factors [framework/stats/stats_common.h:111-135]().
- **Visibility**: The GUI can be toggled globally via `vkb::Gui::visible`, which can also be controlled via the `--hideui` command line argument [app/plugins/user_interface_options/user_interface_options.cpp:40-47]().

Sources: [framework/gui.h:109-155](), [framework/stats/stats_common.h:111-135](), [app/plugins/user_interface_options/user_interface_options.cpp:19-49]()

## Integration with Samples

Both C-style (`vkb::ApiVulkanSample`) and C++-style (`vkb::HPPApiVulkanSample`) base classes integrate the GUI and statistics system during their `prepare` phase.

- **Preparation**: `prepare_gui()` is called during sample setup, which initializes the `vkb::Gui` instance [framework/api_vulkan_sample.cpp:81-99](), [framework/hpp_api_vulkan_sample.cpp:71-89]().
- **Update Loop**: Every frame, `update(delta_time)` is called, ensuring that the camera, GUI, and statistics are refreshed [framework/api_vulkan_sample.cpp:101-116](), [framework/hpp_api_vulkan_sample.cpp:91-106]().

Sources: [framework/api_vulkan_sample.cpp:81-116](), [framework/hpp_api_vulkan_sample.cpp:71-106]()

---

# Page: GLSL Compiler and Shader Management

# GLSL Compiler and Shader Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- framework/common/strings.cpp
- framework/common/strings.h
- framework/core/descriptor_set.cpp
- framework/core/descriptor_set.h
- framework/core/descriptor_set_layout.cpp
- framework/core/descriptor_set_layout.h
- framework/core/pipeline_layout.cpp
- framework/core/pipeline_layout.h
- framework/core/shader_module.cpp
- framework/spirv_reflection.h
- samples/extensions/rasterization_order_attachment_access/CMakeLists.txt
- samples/extensions/rasterization_order_attachment_access/README.adoc
- samples/extensions/rasterization_order_attachment_access/images/ROAA_On.png
- samples/extensions/rasterization_order_attachment_access/rasterization_order_attachment_access.cpp
- samples/extensions/rasterization_order_attachment_access/rasterization_order_attachment_access.h
- shaders/rasterization_order_attachment_access/glsl/background.frag
- shaders/rasterization_order_attachment_access/glsl/background.frag.spv
- shaders/rasterization_order_attachment_access/glsl/blend.frag

</details>



This page documents the GLSL/HLSL/Slang compiler integration, SPIR-V reflection, and shader module management within the Vulkan Samples framework. The system automates the transformation of high-level shading languages into SPIR-V and uses reflection to dynamically drive descriptor set and pipeline layout creation.

## Shader Management Architecture

The framework manages shaders through a hierarchy of classes that abstract the raw Vulkan handles. The primary entity is the `ShaderModule`, which represents a single shader stage (vertex, fragment, etc.) and its associated SPIR-V bytecode.

### Core Entities

| Class | Responsibility |
| :--- | :--- |
| `ShaderSource` | Holds the raw text or binary data of a shader file and its unique hash ID. |
| `ShaderVariant` | Defines a set of macros or runtime array sizes used to specialize a shader. |
| `ShaderModule` | The high-level wrapper for a `VkShaderModule`. It performs SPIR-V reflection upon construction. |
| `SPIRVReflection` | Uses `spirv-cross` to extract descriptor bindings, push constants, and specialization constants. |

```mermaid
flowchart TD
    subgraph "Resource Loading"
        FS["vkb::fs::read_shader_binary_u32"]
        TXT["vkb::fs::read_text_file"]
    end

    subgraph "Code Entity Space"
        SS["ShaderSource"]
        SV["ShaderVariant"]
        SM["ShaderModule"]
        SR["SPIRVReflection"]
        DSL["DescriptorSetLayout"]
    end

    TXT --> SS
    SS --> SM
    SV --> SM
    FS --> SM
    SM --> SR
    SR -- "Reflected Resources" --> SM
    SM -- "get_resources()" --> DSL
```
Sources: [framework/core/shader_module.h](), [framework/core/shader_module.cpp:27-52](), [framework/spirv_reflection.h:37-48]()

## SPIR-V Reflection and Resource Mapping

Upon creating a `ShaderModule`, the framework immediately performs reflection using the `SPIRVReflection` class. This process populates a list of `ShaderResource` structures, which are later used by the `PipelineLayout` and `DescriptorSetLayout` to automate Vulkan object creation.

### Data Flow: From Shader to Layout
1. **Reflection**: `SPIRVReflection::reflect_shader_resources` parses the SPIR-V binary using `spirv_cross::Compiler` [framework/core/shader_module.cpp:41-46]().
2. **Resource Collection**: The `PipelineLayout` collects `ShaderResource` entries from all attached `ShaderModule` objects (e.g., vertex and fragment) [framework/core/pipeline_layout.cpp:32-59]().
3. **Layout Generation**: `DescriptorSetLayout` iterates through these resources, filtering out non-descriptor types (like `PushConstant` or `Input/Output`) and maps `ShaderResourceType` to `VkDescriptorType` [framework/core/descriptor_set_layout.cpp:111-153]().

### Resource Type Mapping
The framework maps reflected types to Vulkan descriptor types automatically:
* `ShaderResourceType::BufferUniform` $\rightarrow$ `VK_DESCRIPTOR_TYPE_UNIFORM_BUFFER` (or `_DYNAMIC`)
* `ShaderResourceType::ImageSampler` $\rightarrow$ `VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER`
* `ShaderResourceType::InputAttachment` $\rightarrow$ `VK_DESCRIPTOR_TYPE_INPUT_ATTACHMENT`

Sources: [framework/core/descriptor_set_layout.cpp:28-71](), [framework/core/pipeline_layout.cpp:82-86]()

## Shader Variants and Runtime Specialization

The `ShaderVariant` class allows samples to modify shader behavior without manual string manipulation. It supports:
* **ID Generation**: A unique ID based on the variant settings, used for caching compiled SPIR-V [framework/core/shader_module.cpp:119-122]().
* **Runtime Array Sizes**: Used specifically for Storage Buffers where the array size is determined at runtime [framework/core/shader_module.cpp:124-134]().

```mermaid
classDiagram
    class ShaderModule {
        -Device device
        -VkShaderStageFlagBits stage
        -vector~uint32_t~ spirv
        -vector~ShaderResource~ resources
        +get_resources() vector~ShaderResource~
        +set_resource_mode(name, mode)
    }
    class ShaderVariant {
        -size_t id
        -unordered_map~string, size_t~ runtime_array_sizes
        +add_runtime_array_size(name, size)
    }
    class ShaderSource {
        -string filename
        -string source
        +get_id() size_t
    }
    ShaderModule --> ShaderSource : uses
    ShaderModule --> ShaderVariant : specialized by
```
Sources: [framework/core/shader_module.cpp:119-181]()

## Shaders Directory Organization

The `shaders/` directory is organized by sample name and shading language. For example, the `rasterization_order_attachment_access` sample contains:
* `glsl/background.frag`: The human-readable GLSL source [shaders/rasterization_order_attachment_access/glsl/background.frag:1-36]().
* `glsl/background.frag.spv`: The pre-compiled SPIR-V binary [shaders/rasterization_order_attachment_access/glsl/background.frag.spv:1-4]().

### Runtime Language Selection
Samples can register their shader files in CMake using `SHADER_FILES_GLSL` or `SHADER_FILES_HLSL` [samples/extensions/rasterization_order_attachment_access/CMakeLists.txt:28-32](). At runtime, the framework selects the appropriate source based on the shading language plugin settings.

## Practical Example: Framebuffer Fetch
In the `RasterizationOrderAttachmentAccess` sample, the shader uses an input attachment:
```glsl
layout (input_attachment_index = 0, binding = 3) uniform subpassInput colorAttachment;
```
[shaders/rasterization_order_attachment_access/glsl/blend.frag:20]()

The framework's management system handles this by:
1. Reflecting the `subpassInput` as a `ShaderResourceType::InputAttachment`.
2. Automatically creating a `DescriptorSetLayout` with `VK_DESCRIPTOR_TYPE_INPUT_ATTACHMENT` at binding 3 [framework/core/descriptor_set_layout.cpp:32-34]().
3. Allowing the sample to bind the swapchain image to this descriptor via `vkUpdateDescriptorSets` [samples/extensions/rasterization_order_attachment_access/rasterization_order_attachment_access.cpp:138-179]().

Sources: [samples/extensions/rasterization_order_attachment_access/rasterization_order_attachment_access.cpp:138-179](), [framework/core/descriptor_set_layout.cpp:111-153]()

---

# Page: 3D Model Loading

# 3D Model Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- framework/common/utils.cpp
- framework/common/utils.h
- framework/gltf_loader.cpp
- framework/gltf_loader.h
- framework/heightmap.cpp
- framework/heightmap.h
- framework/scene_graph/components/camera.cpp
- framework/scene_graph/components/camera.h
- framework/scene_graph/components/hpp_image.cpp
- framework/scene_graph/components/hpp_image.h
- framework/scene_graph/components/image.cpp
- framework/scene_graph/components/image.h
- framework/scene_graph/components/image/astc.cpp
- framework/scene_graph/components/image/ktx.cpp
- framework/scene_graph/components/orthographic_camera.cpp
- framework/scene_graph/components/orthographic_camera.h
- framework/scene_graph/components/perspective_camera.cpp
- framework/scene_graph/components/perspective_camera.h
- framework/scene_graph/components/sampler.h
- framework/scene_graph/components/texture.cpp
- framework/scene_graph/components/texture.h
- framework/scene_graph/script.cpp
- framework/scene_graph/script.h
- framework/scene_graph/scripts/animation.cpp
- framework/scene_graph/scripts/animation.h
- framework/scene_graph/scripts/free_camera.cpp
- framework/scene_graph/scripts/free_camera.h
- framework/scene_graph/scripts/node_animation.cpp
- framework/scene_graph/scripts/node_animation.h
- samples/extensions/dynamic_multisample_rasterization/dynamic_multisample_rasterization.cpp
- samples/extensions/fragment_density_map/fragment_density_map.cpp
- samples/performance/surface_rotation/images/android_compositor.jpg
- samples/performance/surface_rotation/images/android_prerotation.jpg

</details>



This page documents the 3D model loading system in the Vulkan Samples framework, focusing on how assets like 3D models, textures, and animations are loaded, processed, and integrated into the scene graph. For information about the scene graph itself and its component system, see [Component System and Dependencies](#6).

## Overview

The 3D model loading system enables loading and processing of GLTF models, providing functionality to convert external 3D assets into the internal scene graph representation ready for rendering with Vulkan. The system includes support for meshes, materials, textures, animations, and other scene elements.

```mermaid
flowchart TD
    subgraph "Asset Loading"
        GLTF["GLTF Files (.gltf)"]
        Images["Image Files (.png/.jpg/.ktx/.astc)"]
        
        GLTFLoader["GLTFLoader"]
        GLTF --> GLTFLoader
        Images --> ImageLoaders
        
        subgraph "ImageLoaders"
            Stb["Stb (STB Image)"]
            Ktx["Ktx (libktx)"]
            Astc["Astc (astc-encoder)"]
        end
    end
    
    subgraph "Scene Graph (sg:: namespace)"
        Scene["Scene"]
        Node["Node"]
        Mesh["Mesh"]
        SubMesh["SubMesh"]
        Material["PBRMaterial"]
        
        Scene --> Node
        Node --> Mesh
        Mesh --> SubMesh
        SubMesh --> Material
        
        subgraph "Textures"
            Image["Image"]
            Texture["Texture"]
            Sampler["Sampler"]
            
            Texture --> Image
            Texture --> Sampler
        end
        
        Material --> Texture
    end
    
    GLTFLoader --> Scene
    ImageLoaders --> Image
```

Sources:
- [framework/gltf_loader.h:80-149]()
- [framework/scene_graph/components/image.cpp:30-32]()
- [framework/scene_graph/components/image/astc.h:41-44]()

## GLTF Loader Architecture

The `GLTFLoader` class is the core component responsible for importing 3D models. It uses the `tinygltf` library to parse GLTF files and then converts the parsed data into scene graph components (`vkb::sg`).

```mermaid
classDiagram
    class GLTFLoader {
        +DeviceC& device
        +tinygltf::Model model
        +read_scene_from_file(string, int, VkBufferUsageFlags) Scene
        +read_model_from_file(string, uint32, bool, VkBufferUsageFlags) SubMesh
        -parse_node(tinygltf::Node, size_t) Node
        -parse_camera(tinygltf::Camera) Camera
        -parse_mesh(tinygltf::Mesh) Mesh
        -parse_material(tinygltf::Material) PBRMaterial
        -parse_image(tinygltf::Image) Image
        -parse_sampler(tinygltf::Sampler) Sampler
        -parse_texture(tinygltf::Texture) Texture
    }

    class Scene {
        +Node root_node
        +add_component(Component)
        +get_components(type_index)
    }

    class Node {
        +string name
        +Transform transform
        +vector~Node~ children
    }

    class Mesh {
        +vector~SubMesh~ submeshes
    }

    class SubMesh {
        +uint32_t vertex_count
        +map~string, Buffer~ vertex_buffers
        +Buffer* index_buffer
        +PBRMaterial* material
    }

    GLTFLoader ..> Scene : populates
    Scene "1" *-- "many" Node
    Node "1" o-- "0..1" Mesh
    Mesh "1" *-- "many" SubMesh
```

Sources:
- [framework/gltf_loader.h:80-149]()
- [framework/scene_graph/components/mesh.h:28-40]()
- [framework/scene_graph/components/sub_mesh.h:35-50]()

## GLTF Loading Process

The `GLTFLoader` follows a structured sequence to construct a `vkb::sg::Scene`. It handles extensions like `KHR_lights_punctual` and performs parallelized image loading.

```mermaid
sequenceDiagram
    participant App as Application
    participant Loader as GLTFLoader
    participant Tiny as tinygltf::TinyGLTF
    participant Scene as sg::Scene
    
    App->>Loader: read_scene_from_file("model.gltf")
    Loader->>Tiny: LoadASCIIFromFile()
    Tiny-->>Loader: tinygltf::Model
    
    Loader->>Scene: create instance
    
    Loader->>Loader: parse_khr_lights_punctual()
    Loader->>Loader: parse_sampler() (converts filter/wrap modes)
    
    Note over Loader: Parallel Image Loading
    Loader->>Loader: parse_image() (uses Stb/Ktx/Astc loaders)
    
    Loader->>Loader: parse_material() (maps PBR factors/textures)
    Loader->>Loader: parse_mesh() (creates SubMesh & GPU Buffers)
    
    Loader->>Loader: parse_node() (recursive hierarchy build)
    Loader->>Loader: parse_animations() (Animation/Channel/Sampler)
    
    Loader-->>App: return unique_ptr<Scene>
```

Sources:
- [framework/gltf_loader.cpp:498-555]() (load_scene implementation)
- [framework/gltf_loader.cpp:557-625]() (parse_image implementation)
- [framework/gltf_loader.cpp:119-152]() (attribute helpers)

## Image Loading and Texture Management

The framework supports multiple image formats through specialized component classes derived from `sg::Image`.

### Image Format Support

| Format | Description | Loader Class | Implementation |
|--------|-------------|--------------|----------------|
| **PNG/JPG** | Standard formats | `vkb::sg::Stb` | Uses `stb_image.h` |
| **ASTC** | Compressed textures | `vkb::sg::Astc` | Uses `astcenc.h` |
| **KTX/KTX2** | Khronos textures | `vkb::sg::Ktx` | Uses `libktx` |

### ASTC Decoding and Caching
For platforms without native ASTC support, the `Astc` class can decode compressed data to RGBA8 on the CPU. It utilizes a caching mechanism located at `cache/astc_to_bin` to avoid redundant decompressions.

```mermaid
flowchart TD
    Start["Astc::Astc(Image)"] --> CheckCache{"Cache Hit?"}
    CheckCache -- "Yes" --> LoadBin["Load .bin from cache"]
    CheckCache -- "No" --> Decode["astcenc_decompress_image"]
    Decode --> SaveCache["Write to cache/astc_to_bin"]
    LoadBin --> SetFormat["set_format(VK_FORMAT_R8G8B8A8_SRGB)"]
    SaveCache --> SetFormat
```

Sources:
- [framework/scene_graph/components/image/astc.cpp:36-40]() (Cache constants)
- [framework/scene_graph/components/image/astc.cpp:153-209]() (decode function)
- [framework/scene_graph/components/image.cpp:38-68]() (is_astc check)

## Mesh and Geometry Processing

The `GLTFLoader` maps GLTF accessors to Vulkan vertex buffers. It handles various attribute types and converts them to appropriate `VkFormat` values.

### Vertex Attribute Mapping

| GLTF Attribute | Internal Key | Default Format |
|----------------|--------------|----------------|
| `POSITION` | `"position"` | `VK_FORMAT_R32G32B32_SFLOAT` |
| `NORMAL` | `"normal"` | `VK_FORMAT_R32G32B32_SFLOAT` |
| `TEXCOORD_0` | `"texcoord_0"` | `VK_FORMAT_R32G32_SFLOAT` |
| `COLOR_0` | `"color_0"` | `VK_FORMAT_R32G32B32A32_SFLOAT` |

### Buffer Preparation
The loader creates GPU-resident buffers for each attribute. If `additional_buffer_usage_flags` are provided (e.g., `VK_BUFFER_USAGE_STORAGE_BUFFER_BIT`), they are applied during creation.

Sources:
- [framework/gltf_loader.cpp:151-286]() (get_attribute_format mapping)
- [framework/gltf_loader.cpp:732-834]() (parse_mesh implementation)

## Material and Texture Handling

Materials are parsed into `vkb::sg::PBRMaterial`. The loader distinguishes between color data (sRGB) and non-color data (Linear) to ensure correct `VkFormat` selection.

### Color Space Coercion
If an image is loaded from a format that doesn't specify color space (like KTX1), the framework uses `maybe_coerce_to_srgb` to force sRGB formats for textures intended for color display.

```mermaid
flowchart LR
    Format["VK_FORMAT_R8G8B8A8_UNORM"] --> Coerce{"coerce_format_to_srgb()"}
    Coerce --> Result["VK_FORMAT_R8G8B8A8_SRGB"]
```

Sources:
- [framework/scene_graph/components/image.cpp:75-148]() (maybe_coerce_to_srgb)
- [framework/gltf_loader.cpp:685-728]() (parse_material)

## Animation System

The animation system handles node-level transformations using interpolators.

```mermaid
classDiagram
    class Animation {
        +string name
        +vector~AnimationChannel~ channels
        +update(float delta_time)
    }
    class AnimationChannel {
        +Node& target_node
        +AnimationTarget target (Translation/Rotation/Scale)
        +AnimationSampler sampler
    }
    class AnimationSampler {
        +vector~float~ inputs (timestamps)
        +vector~vec4~ outputs (values)
        +InterpolationType (Linear/Step/Cubic)
    }
    Animation "1" *-- "many" AnimationChannel
    AnimationChannel "1" *-- "1" AnimationSampler
```

Sources:
- [framework/gltf_loader.cpp:895-1019]() (parse_animations)
- [framework/scene_graph/scripts/animation.h:31-45]()

## Component Hierarchy (sg::)

The scene graph is built using a component-based architecture. Every entity in the scene is a `vkb::sg::Node`, which can hold multiple `vkb::sg::Component` instances.

| Component Type | Role |
|----------------|------|
| `Camera` | Defines view/projection (Perspective/Orthographic) |
| `Light` | Punctual lights (Point, Directional, Spot) |
| `Mesh` | Container for renderable geometry |
| `PBRMaterial` | Defines surface appearance and textures |
| `Transform` | Handles local/world matrix calculations |

Sources:
- [framework/scene_graph/node.h:35-50]()
- [framework/scene_graph/components/camera.h:35-45]()
- [framework/scene_graph/components/light.h:40-55]()
- [framework/scene_graph/components/pbr_material.h:28-40]()

---

# Page: Component System and Dependencies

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

# Page: Component System

# Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- components/CMakeLists.txt
- components/README.adoc
- components/android/CMakeLists.txt
- components/android/include/android/context.hpp
- components/android/src/entrypoint.cpp
- components/core/include/core/platform/context.hpp
- components/core/include/core/util/hash.hpp
- components/core/include/core/util/strings.hpp
- components/core/src/strings.cpp
- components/filesystem/CMakeLists.txt
- components/filesystem/include/filesystem/filesystem.hpp
- components/filesystem/src/legacy.cpp
- components/filesystem/src/std_filesystem.cpp
- components/filesystem/src/std_filesystem.hpp
- framework/common/hpp_utils.h
- framework/hpp_gltf_loader.h
- framework/scene_graph/components/hpp_material.h
- framework/scene_graph/components/hpp_mesh.h
- framework/scene_graph/components/hpp_sub_mesh.h
- framework/scene_graph/components/hpp_texture.h
- framework/scene_graph/hpp_scene.h
- framework/stats/hpp_stats.h

</details>



The Vulkan Samples framework utilizes a component-based architecture to organize code into modular, reusable units with well-defined dependencies. This page explains the component system's structure, how it works, and how to create new components within the framework.

## Purpose and Benefits

The component system provides several key benefits:

- **Modular code organization** - Each component encapsulates code relating to a specific goal [components/README.adoc:22-22]().
- **Efficient parallel compilation** - Components act as individual compile targets, allowing CMake to parallelize compilation and link stages [components/README.adoc:23-24]().
- **Dependency management** - Components include the minimum amount of dependencies and avoid circular references [components/README.adoc:25-26]().
- **Reusability** - Common interfaces and utilities are shared across the project via a structured hierarchy.

## Component System Architecture

The framework organizes components hierarchically. The `core` component provides fundamental functionality that other components build upon, while specialized components like `filesystem` handle platform-agnostic resource access.

### Code-to-Entity Mapping: Core and Filesystem

The following diagram bridges the natural language concepts of "Filesystem" and "Core" to their specific implementations in the codebase.

```mermaid
graph TD
    subgraph "vkb__core Component"
        CoreUtil["core/util/"]
        Strings["strings.hpp / .cpp"]
        Logging["logging.hpp"]
        Error["error.hpp"]
        
        CoreUtil --> Strings
        CoreUtil --> Logging
        CoreUtil --> Error
    end

    subgraph "vkb__filesystem Component"
        FS_Interface["filesystem.hpp"]
        FS_Std["std_filesystem.cpp"]
        FS_Legacy["legacy.cpp"]
        
        FS_Interface --> FS_Std
        FS_Interface --> FS_Legacy
    end

    vkb__core --> vkb__filesystem
```

Sources: [components/core/include/core/util/strings.hpp:22-38](), [components/filesystem/src/std_filesystem.cpp:25-28](), [components/filesystem/CMakeLists.txt:17-31]()

## Component Structure and Registration

Each component follows a standardized directory structure and is registered as a separate CMake target.

### Component Directory Structure

Components follow a consistent directory structure to separate public API from private implementation:

| Directory | Purpose |
|-----------|---------|
| `include/` | Public headers accessible to other components (e.g., `include/filesystem/filesystem.hpp`) [components/filesystem/CMakeLists.txt:20-20]() |
| `src/` | Private implementation files and internal headers (e.g., `src/std_filesystem.hpp`) [components/filesystem/CMakeLists.txt:23-23]() |
| `tests/` | Component-specific tests [components/README.adoc:48-49]() |
| `CMakeLists.txt` | Component build configuration using `vkb__register_component` [components/filesystem/CMakeLists.txt:17-17]() |

Sources: [components/README.adoc:40-51](), [components/filesystem/CMakeLists.txt:17-31]()

### Component Registration

Components are registered using the `vkb__register_component` CMake function. This creates a target named `vkb__<name>` and links it to the global `vkb__components` target [components/README.adoc:54-55]().

**Example: Filesystem Registration**
```cmake
vkb__register_component(
    NAME filesystem
    HEADERS
        include/filesystem/filesystem.hpp
        include/filesystem/legacy.h
    SRC
        src/legacy.cpp
        src/filesystem.cpp
        src/std_filesystem.cpp
    LINK_LIBS
        vkb__core
        stb
)
```
Sources: [components/filesystem/CMakeLists.txt:17-31]()

## Core Component and Utilities

The `core` component is the foundation of the framework. Unlike other components, its headers are prefixed with `core/` rather than `components/core/` for brevity [components/README.adoc:32-33]().

Key utilities provided by `core` include:
- **String Manipulation**: `replace_all`, `trim_left`, and `trim_right` [components/core/include/core/util/strings.hpp:27-37]().
- **Platform Abstraction**: Handling different entry points and contexts (e.g., Android vs Windows) [components/CMakeLists.txt:19-31]().

Sources: [components/README.adoc:28-36](), [components/core/include/core/util/strings.hpp:1-38]()

## Filesystem Component Implementation

The `filesystem` component abstracts OS-specific file operations using `std::filesystem` while providing a legacy API for existing samples.

### Implementation Details: StdFileSystem
The `StdFileSystem` class implements the core logic for file manipulation:
- **Stat**: `stat_file` uses `std::filesystem::status` to retrieve file type and size [components/filesystem/src/std_filesystem.cpp:29-54]().
- **IO**: `read_chunk` handles binary reads with offsets [components/filesystem/src/std_filesystem.cpp:88-110](), and `write_file` ensures parent directories exist before writing [components/filesystem/src/std_filesystem.cpp:112-129]().

### Legacy Path Mapping
The `vkb::fs::path` namespace provides a mapping for common sample directories:
- **Assets**: `assets/`
- **Shaders**: `shaders/`
- **Storage**: `output/`
- **Screenshots**: `output/images/`

The `get` function resolves these relative paths against the `external_storage_directory` provided by the platform [components/filesystem/src/legacy.cpp:35-79]().

Sources: [components/filesystem/src/std_filesystem.cpp:18-156](), [components/filesystem/src/legacy.cpp:35-79]()

## Scene Graph Components (sg::)

The framework uses a component-based scene graph where nodes contain various components like meshes, cameras, and lights.

### C++ Facade Pattern
To support both C and C++ (vulkan.hpp) styles, the framework uses "facade" classes. These classes (prefixed with `HPP`) inherit privately from the C-style implementations and cast pointers to provide a `vulkan.hpp` interface.

```mermaid
classDiagram
    class Scene {
        +get_components()
        +has_component()
    }
    class HPPScene {
        +get_components<T>()
        +has_component<T>()
    }
    class SubMesh {
        +get_index_buffer()
        +get_material()
    }
    class HPPSubMesh {
        +get_index_buffer() : BufferCpp
        +get_material() : HPPMaterial
    }

    HPPScene --|> Scene : private inheritance
    HPPSubMesh --|> SubMesh : private inheritance
```

**Key Facade Entities:**
- `HPPScene`: Wraps `vkb::sg::Scene` [framework/scene_graph/hpp_scene.h:35-36]().
- `HPPSubMesh`: Wraps `vkb::sg::SubMesh`, returning `BufferCpp` and `HPPShaderVariant` [framework/scene_graph/components/hpp_sub_mesh.h:42-90]().
- `HPPGLTFLoader`: Wraps `vkb::GLTFLoader` to return `HPPScene` objects [framework/hpp_gltf_loader.h:32-50]().

Sources: [framework/scene_graph/hpp_scene.h:35-84](), [framework/scene_graph/components/hpp_sub_mesh.h:42-90](), [framework/hpp_gltf_loader.h:32-50]()

## Building and Testing

Components can be targeted individually during the build process:

| Target | Command |
|--------|---------|
| All Components | `cmake --target vkb__components` [components/README.adoc:72-72]() |
| Specific Component | `cmake --target vkb__<name>` [components/README.adoc:73-73]() |
| All Tests | `cmake --target vkb__tests` [components/README.adoc:74-74]() |
| Specific Test | `cmake --target tests__<test_name>` [components/README.adoc:75-75]() |

Sources: [components/README.adoc:70-75]()

---

# Page: Third-Party Libraries

# Third-Party Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- CMakeLists.txt
- bldsys/cmake/component_helper.cmake
- bldsys/cmake/sample_helper.cmake
- components/core/CMakeLists.txt
- framework/heightmap.cpp
- framework/heightmap.h
- framework/spirv_reflection.h
- samples/extensions/open_gl_interop/CMakeLists.txt
- samples/extensions/open_gl_interop/open_gl_interop.cpp
- samples/extensions/open_gl_interop/open_gl_interop.h
- third_party/CMakeLists.txt

</details>



This page documents the external dependencies used by the Vulkan Samples framework and explains how they're integrated into the project. For information about the component system architecture, see [6.1 Component System]().

## Overview

The Vulkan Samples project relies on several third-party libraries to provide functionality ranging from core Vulkan support to window management, shader compilation, and utility functions. These dependencies are primarily managed as Git submodules and integrated through CMake.

```mermaid
graph TD
    subgraph "Third-Party Libraries (third_party/)"
        direction TB
        
        subgraph "Vulkan Core"
            VHeaders["Vulkan-Headers\n(vulkan.h)"]
            Volk["volk\n(Meta Loader)"]
            VMA["VMA\n(Memory Allocator)"]
        end
        
        subgraph "Graphics & Math"
            GLM["glm\n(Math)"]
            TinyGLTF["tinygltf\n(glTF Loader)"]
            STB["stb\n(Image/Tools)"]
        end
        
        subgraph "Shaders & Reflection"
            SPIRVCross["spirv-cross\n(Reflection)"]
            Glslang["glslang\n(Compiler)"]
        end
        
        subgraph "Window & UI"
            GLFW["glfw\n(WSI/Input)"]
            ImGui["imgui\n(Debug UI)"]
        end
        
        subgraph "Texture & Compression"
            KTX["ktx\n(KTX1/2/Basis)"]
            ASTC["astc\n(Encoder)"]
        end
        
        subgraph "Utilities & Profiling"
            SPDLog["spdlog\n(Logging)"]
            FMT["fmt\n(Formatting)"]
            Tracy["tracy\n(Profiler)"]
            HWCPipe["hwcpipe\n(Mobile Counters)"]
        end
    end
    
    Framework["framework/"] --> Volk
    Framework --> VMA
    Framework --> GLM
    Framework --> KTX
    Framework --> SPIRVCross
    
    Components["components/"] --> SPDLog
    Components --> STB
    
    Samples["samples/"] --> TinyGLTF
    Samples --> ImGui
```

Sources: [third_party/CMakeLists.txt:19-21](), [.gitmodules:1-53](), [components/core/CMakeLists.txt:17-34]()

## Library Integration System

Libraries are integrated using CMake with a unified approach. Most libraries are added as submodules in the `third_party/` directory and defined as CMake targets (INTERFACE, STATIC, or SHARED) within `third_party/CMakeLists.txt`.

```mermaid
flowchart LR
    subgraph "Git Submodule Layer"
        SM[".gitmodules"] --> |"path"| Dir["third_party/lib_name/"]
    end

    subgraph "CMake Configuration Layer"
        CML["third_party/CMakeLists.txt"] --> |"add_library"| Target["CMake Target (e.g., vma)"]
        Target --> |"target_include_directories"| Inc["Include Paths"]
        Target --> |"target_compile_definitions"| Defs["Definitions (e.g., VK_NO_PROTOTYPES)"]
    end

    subgraph "Consumption Layer"
        Comp["vkb__register_component"] --> |"LINK_LIBS"| Target
        Sample["add_sample"] --> |"LIBS"| Target
    end

    Dir -.-> CML
```

Sources: [third_party/CMakeLists.txt:19-52](), [.gitmodules:1-53](), [bldsys/cmake/component_helper.cmake:25-83]()

## Core Vulkan Libraries

### Vulkan Headers & Volk
The project uses `vulkan` as an interface library providing headers. To avoid static linking against the Vulkan loader, `VK_NO_PROTOTYPES` is defined [third_party/CMakeLists.txt:51-51](). `volk` is used as a meta-loader to fetch function pointers at runtime [third_party/CMakeLists.txt:190-201]().

### Vulkan Memory Allocator (VMA)
Integrated as an interface library `vma` [third_party/CMakeLists.txt:94-94](). It links against the `vulkan` interface to ensure header availability [third_party/CMakeLists.txt:98-98]().

## Graphics and Math Libraries

### GLM (OpenGL Mathematics)
GLM is a header-only dependency. The framework enforces specific configurations such as radian-based angles and swizzle support [third_party/CMakeLists.txt:29-34]().
- **Key Definitions**: `GLM_FORCE_RADIANS`, `GLM_FORCE_SWIZZLE`.

### TinyGLTF
Used for loading glTF 2.0 assets. It is defined as an interface library linking `tiny_gltf.h` and `json.hpp` [third_party/CMakeLists.txt:40-43]().

## Texture and Shader Processing

### KTX Software
The `ktx` target is a complex static library including support for KTX1, KTX2, Zstandard, and Basis Universal transcoding [third_party/CMakeLists.txt:100-187]().
- **Implementation**: The `vkb::HeightMap` class utilizes `ktxTexture_CreateFromNamedFile` to load elevation data [framework/heightmap.cpp:30-43]().

### SPIRV-Cross
Used primarily for shader reflection to automate descriptor set and pipeline layout creation.
- **Implementation**: `vkb::SPIRVReflection` uses `spirv_cross::Compiler` to parse shader resources, push constants, and specialization constants [framework/spirv_reflection.h:37-65]().

## Utility and Profiling

### Logging (SPDLog & FMT)
The core logging system is built on `spdlog`. The `vkb__core` component links against `spdlog::spdlog` [components/core/CMakeLists.txt:32-34]().

### Profiling (Tracy & HWCPipe)
- **Tracy**: Enabled via the `VKB_PROFILING` CMake option, linking `TracyClient` to `vkb__core` [components/core/CMakeLists.txt:36-39]().
- **HWCPipe**: Integrated for mobile performance counter access [third_party/CMakeLists.txt:293-298]().

## Platform-Specific Configurations

The `third_party/CMakeLists.txt` file handles platform-specific Vulkan extensions and Window System Integration (WSI) definitions:

| Platform | Definition | WSI / Surface |
| :--- | :--- | :--- |
| Android | `VK_USE_PLATFORM_ANDROID_KHR` | Android Native [third_party/CMakeLists.txt:59-59]() |
| Windows | `VK_USE_PLATFORM_WIN32_KHR` | Win32 [third_party/CMakeLists.txt:61-61]() |
| macOS/iOS | `VK_USE_PLATFORM_METAL_EXT` | Metal [third_party/CMakeLists.txt:63-63]() |
| Linux (XCB) | `VK_USE_PLATFORM_XCB_KHR` | XCB [third_party/CMakeLists.txt:72-72]() |
| Linux (Wayland) | `VK_USE_PLATFORM_WAYLAND_KHR` | Wayland [third_party/CMakeLists.txt:82-82]() |

## Special Case: OpenGL Interop
The `open_gl_interop` sample introduces `glad` as a third-party dependency specifically for managing OpenGL function pointers when demonstrating Vulkan-OpenGL resource sharing [samples/extensions/open_gl_interop/CMakeLists.txt:31-40]().

- **Resource Sharing**: Uses `VK_KHR_EXTERNAL_MEMORY` and `VK_KHR_EXTERNAL_SEMAPHORE` to share textures and synchronization primitives between APIs [samples/extensions/open_gl_interop/open_gl_interop.cpp:121-125]().

Sources: [third_party/CMakeLists.txt:1-201](), [components/core/CMakeLists.txt:42-77](), [samples/extensions/open_gl_interop/open_gl_interop.cpp:121-126](), [framework/spirv_reflection.h:51-65]()

---

# Page: Vulkan Extensions

# Vulkan Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- framework/common/vk_initializers.h
- framework/core/acceleration_structure.cpp
- framework/core/acceleration_structure.h
- samples/extensions/buffer_device_address/buffer_device_address.cpp
- samples/extensions/buffer_device_address/buffer_device_address.h
- samples/extensions/color_write_enable/color_write_enable.cpp
- samples/extensions/color_write_enable/color_write_enable.h
- samples/extensions/conservative_rasterization/conservative_rasterization.cpp
- samples/extensions/descriptor_buffer_basic/CMakeLists.txt
- samples/extensions/descriptor_buffer_basic/README.adoc
- samples/extensions/descriptor_buffer_basic/descriptor_buffer_basic.cpp
- samples/extensions/descriptor_buffer_basic/descriptor_buffer_basic.h
- samples/extensions/dynamic_blending/README.adoc
- samples/extensions/dynamic_blending/dynamic_blending.cpp
- samples/extensions/dynamic_blending/dynamic_blending.h
- samples/extensions/dynamic_line_rasterization/dynamic_line_rasterization.cpp
- samples/extensions/dynamic_rendering/dynamic_rendering.cpp
- samples/extensions/dynamic_rendering/dynamic_rendering.h
- samples/extensions/dynamic_rendering_local_read/dynamic_rendering_local_read.cpp
- samples/extensions/dynamic_rendering_local_read/dynamic_rendering_local_read.h
- samples/extensions/fragment_shading_rate/fragment_shading_rate.cpp
- samples/extensions/mesh_shader_culling/mesh_shader_culling.cpp
- samples/extensions/mesh_shading/mesh_shading.cpp
- samples/extensions/open_cl_interop/CMakeLists.txt
- samples/extensions/open_cl_interop/README.adoc
- samples/extensions/open_cl_interop/open_cl_interop.cpp
- samples/extensions/open_cl_interop/open_cl_interop.h
- samples/extensions/open_cl_interop_arm/README.adoc
- samples/extensions/open_cl_interop_arm/open_cl_interop_arm.h
- samples/extensions/push_descriptors/push_descriptors.cpp
- samples/extensions/ray_queries/ray_queries.cpp
- samples/extensions/ray_queries/ray_queries.h
- samples/extensions/ray_tracing_basic/ray_tracing_basic.cpp
- samples/extensions/ray_tracing_extended/ray_tracing_extended.cpp
- samples/extensions/ray_tracing_extended/ray_tracing_extended.h
- samples/extensions/ray_tracing_position_fetch/ray_tracing_position_fetch.cpp
- samples/extensions/ray_tracing_position_fetch/ray_tracing_position_fetch.h
- samples/extensions/ray_tracing_reflection/ray_tracing_reflection.cpp
- samples/extensions/ray_tracing_reflection/ray_tracing_reflection.h
- samples/extensions/shader_object/shader_object.cpp
- samples/extensions/shader_object/shader_object.h
- samples/extensions/tensor_and_data_graph/compute_shaders_with_tensors/CMakeLists.txt
- samples/extensions/tensor_and_data_graph/compute_shaders_with_tensors/README.adoc
- samples/extensions/tensor_and_data_graph/compute_shaders_with_tensors/compute_shaders_with_tensors.cpp
- samples/extensions/tensor_and_data_graph/compute_shaders_with_tensors/compute_shaders_with_tensors.h
- samples/extensions/tensor_and_data_graph/compute_shaders_with_tensors/images/flow.dot
- samples/extensions/tensor_and_data_graph/compute_shaders_with_tensors/images/flow.svg
- samples/extensions/tensor_and_data_graph/graph_constants/graph_constants.cpp
- samples/extensions/tensor_and_data_graph/simple_tensor_and_data_graph/simple_tensor_and_data_graph.cpp
- samples/extensions/timeline_semaphore/CMakeLists.txt
- samples/extensions/timeline_semaphore/README.adoc
- samples/extensions/timeline_semaphore/timeline_semaphore.cpp
- samples/extensions/timeline_semaphore/timeline_semaphore.h
- samples/general/mobile_nerf_rayquery/mobile_nerf_rayquery.cpp
- samples/general/mobile_nerf_rayquery/mobile_nerf_rayquery.h
- samples/performance/image_compression_control/image_compression_control.cpp
- shaders/open_cl_interop/procedural_texture.cl
- shaders/ray_tracing_basic/glsl/raygen.rgen
- shaders/ray_tracing_basic/glsl/raygen.rgen.spv
- shaders/ray_tracing_basic/hlsl/raygen.rgen.hlsl
- shaders/ray_tracing_extended/glsl/raygen.rgen
- shaders/ray_tracing_extended/glsl/raygen.rgen.spv
- shaders/ray_tracing_extended/hlsl/raygen.rgen.hlsl
- shaders/ray_tracing_reflection/raygen.rgen

</details>



This document explains how Vulkan extensions are managed and used within the Vulkan Samples framework. It covers the extension enablement process, ray tracing, dynamic rendering, mesh shading, synchronization, interoperability, and advanced data graph extensions.

## Extension Management Overview

Vulkan extensions provide additional functionality beyond the core API specification. The framework abstracts extension management to simplify enabling extensions and their associated features at both the instance and device level.

```mermaid
flowchart TB
    subgraph "Extension Definition"
        ext["Extension Requirements"]
    end
    
    subgraph "Sample Class"
        addInstance["add_instance_extension()"]
        addDevice["add_device_extension()"] 
        addLayer["add_instance_layer()"]
        reqGPU["request_gpu_features()"]
    end
    
    subgraph "Framework Internals"
        createInstance["create_instance()"]
        createDevice["create_device()"]
        validate["validate_extensions()"]
        enable["enable_extension()"]
    end
    
    subgraph "Vulkan API"
        vkInstance["vkCreateInstance"]
        vkDevice["vkCreateDevice"]
        vkEnumExt["vkEnumerateXxxExtensionProperties"]
    end
    
    ext --> addInstance
    ext --> addDevice
    ext --> addLayer
    ext --> reqGPU
    
    addInstance --> createInstance
    addDevice --> createDevice
    
    createInstance --> validate
    createDevice --> validate
    
    validate --> enable
    enable --> vkInstance
    enable --> vkDevice
    
    vkEnumExt --> validate
```

Sources: 
[samples/api/hello_triangle/hello_triangle.cpp:321-327](), [samples/extensions/dynamic_rendering_local_read/dynamic_rendering_local_read.cpp:35-39]()

## Core Extension Categories

### Ray Tracing Extensions
The framework provides extensive support for hardware-accelerated ray tracing using `VK_KHR_ray_tracing_pipeline` and `VK_KHR_acceleration_structure`. These samples typically require `VK_KHR_buffer_device_address` and `VK_KHR_deferred_host_operations`.

*   **Basic Ray Tracing**: Demonstrates pipeline setup and bottom/top-level acceleration structure (BLAS/TLAS) creation [samples/extensions/ray_tracing_basic/ray_tracing_basic.cpp:24-42]().
*   **Ray Queries**: Uses `VK_KHR_ray_query` to perform ray traversal directly from within graphics or compute shaders without a dedicated ray tracing pipeline [samples/extensions/ray_queries/ray_queries.cpp:62-81]().
*   **Extended Features**: Demonstrates `VK_KHR_ray_tracing_position_fetch`, allowing shaders to access vertex positions directly from the acceleration structure [samples/extensions/ray_tracing_position_fetch/ray_tracing_position_fetch.cpp:21-42]().

### Dynamic Rendering & Shader Objects
Modern Vulkan samples emphasize reducing boilerplate by avoiding explicit RenderPass and Framebuffer objects.

*   **Dynamic Rendering**: Enabled via `VK_KHR_dynamic_rendering`, it allows `vkCmdBeginRendering` to specify attachments at recording time [samples/extensions/dynamic_rendering/dynamic_rendering.cpp:22-28]().
*   **Local Read**: `VK_KHR_dynamic_rendering_local_read` enables reading from attachments within the same fragment (similar to subpass inputs) without a RenderPass [samples/extensions/dynamic_rendering_local_read/dynamic_rendering_local_read.cpp:34-39]().
*   **Shader Objects**: `VK_EXT_shader_object` allows binding individual shader stages directly, bypassing the monolithic `VkPipeline` object [samples/extensions/shader_object/shader_object.cpp:24-40]().

### Tensor and Data Graph (AI/ML)
The framework includes specialized extensions for neural network inference and data processing.

*   **VK_ARM_tensors**: Defines multidimensional data structures (tensors) for efficient hardware access [samples/extensions/tensor_and_data_graph/simple_tensor_and_data_graph/simple_tensor_and_data_graph.cpp:22-30]().
*   **VK_ARM_data_graph**: Allows defining a graph of operations (e.g., convolutions, pooling) that the hardware can execute autonomously [samples/extensions/tensor_and_data_graph/simple_tensor_and_data_graph/simple_tensor_and_data_graph.cpp:60-65]().

## Extension Enablement Implementation

Samples request extensions in their constructor and enable specific features in `request_gpu_features`.

### Code-to-System Mapping: Feature Request
The following diagram shows how a Sample class interacts with the `PhysicalDeviceC` and the Vulkan PDI (Physical Device Interface).

```mermaid
flowchart LR
    subgraph "Sample Logic"
        SampleObj["RaytracingBasic::request_gpu_features"]
        ReqMacro["REQUEST_REQUIRED_FEATURE"]
    end

    subgraph "Framework Core"
        GPU["vkb::core::PhysicalDeviceC"]
        MutableFeat["get_mutable_requested_features()"]
    end

    subgraph "Vulkan Structs"
        RTFeat["VkPhysicalDeviceRayTracingPipelineFeaturesKHR"]
        ASFeat["VkPhysicalDeviceAccelerationStructureFeaturesKHR"]
    end

    SampleObj --> ReqMacro
    ReqMacro --> MutableFeat
    MutableFeat --> RTFeat
    MutableFeat --> ASFeat
    RTFeat --> GPU
    ASFeat --> GPU
```

Sources:
[samples/extensions/ray_tracing_basic/ray_tracing_basic.cpp:62-82](), [samples/extensions/ray_queries/ray_queries.cpp:97-102]()

### Synchronization and Interoperability
*   **Timeline Semaphores**: Uses `VK_KHR_timeline_semaphore` for coarse-grained synchronization between host and device using monotonically increasing values [samples/extensions/timeline_semaphore/timeline_semaphore.cpp:24-30]().
*   **External Interop**: `VK_KHR_external_memory` and `VK_KHR_external_semaphore` are used for sharing resources with other APIs like OpenGL or OpenCL [samples/extensions/open_cl_interop/open_cl_interop.cpp:20-40]().

## Technical Data Flow: Descriptor Buffers
The `VK_EXT_descriptor_buffer` extension replaces descriptor sets with direct memory access to buffers containing descriptors.

```mermaid
graph TD
    subgraph "Resource Definition"
        UBO["Uniform Buffer"]
        Img["Image/Sampler"]
    end

    subgraph "Descriptor Buffer Setup"
        GetSize["vkGetDescriptorSetLayoutSizeEXT"]
        GetBinding["vkGetDescriptorSetLayoutBindingOffsetEXT"]
        MapBuf["vkMapMemory"]
        PutDesc["vkGetDescriptorEXT"]
    end

    subgraph "Command Recording"
        BindDB["vkCmdBindDescriptorBuffersEXT"]
        SetOff["vkCmdSetDescriptorBufferOffsetsEXT"]
    end

    UBO --> GetBinding
    Img --> GetBinding
    GetBinding --> PutDesc
    PutDesc --> MapBuf
    MapBuf --> BindDB
    BindDB --> SetOff
```

Sources:
[samples/extensions/descriptor_buffer_basic/descriptor_buffer_basic.cpp:118-148](), [samples/extensions/descriptor_buffer_basic/descriptor_buffer_basic.cpp:29-39]()

## Extension Feature Summary Table

| Category | Key Extensions | Sample Reference |
| :--- | :--- | :--- |
| **Ray Tracing** | `VK_KHR_ray_tracing_pipeline`, `VK_KHR_acceleration_structure` | [ray_tracing_basic.cpp:24]() |
| **Modern Rendering** | `VK_KHR_dynamic_rendering`, `VK_EXT_shader_object` | [shader_object.cpp:24](), [dynamic_rendering.cpp:22]() |
| **State Management** | `VK_EXT_extended_dynamic_state3`, `VK_EXT_color_write_enable` | [dynamic_blending.cpp:23-29]() |
| **Compute/AI** | `VK_ARM_tensors`, `VK_ARM_data_graph` | [simple_tensor_and_data_graph.cpp:22-30]() |
| **Resource Access** | `VK_EXT_descriptor_buffer`, `VK_KHR_buffer_device_address` | [descriptor_buffer_basic.cpp:29-39]() |

Sources:
[samples/extensions/dynamic_blending/dynamic_blending.cpp:23-29](), [samples/extensions/tensor_and_data_graph/simple_tensor_and_data_graph/simple_tensor_and_data_graph.cpp:22-30](), [samples/extensions/descriptor_buffer_basic/descriptor_buffer_basic.cpp:29-39]()

---

# Page: Performance Samples

# Performance Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- framework/CMakeLists.txt
- samples/extensions/descriptor_indexing/descriptor_indexing.cpp
- samples/extensions/portability/portability.cpp
- samples/performance/afbc/afbc.cpp
- samples/performance/afbc/afbc.h
- samples/performance/async_compute/async_compute.cpp
- samples/performance/async_compute/async_compute.h
- samples/performance/command_buffer_usage/command_buffer_usage.cpp
- samples/performance/command_buffer_usage/command_buffer_usage.h
- samples/performance/constant_data/constant_data.h
- samples/performance/layout_transitions/layout_transitions.cpp
- samples/performance/layout_transitions/layout_transitions.h
- samples/performance/multithreading_render_passes/multithreading_render_passes.cpp
- samples/performance/multithreading_render_passes/multithreading_render_passes.h
- samples/performance/pipeline_barriers/pipeline_barriers.cpp
- samples/performance/pipeline_barriers/pipeline_barriers.h
- samples/performance/render_passes/render_passes.cpp
- samples/performance/subpasses/subpasses.cpp
- samples/performance/subpasses/subpasses.h

</details>



The **Performance Samples** category provides a comprehensive suite of examples demonstrating GPU optimization techniques. These samples are designed to show the performance impact of various Vulkan features and coding patterns, often providing a "Good vs. Bad" comparison with real-time hardware statistics.

The performance samples are categorized into two main areas: rendering pipeline optimizations and compute/memory management strategies.

## Performance Architecture Overview

The performance samples leverage the framework's `Stats` system to provide real-time feedback on hardware counters such as GPU cycles, fragment jobs, and memory bandwidth. Most samples extend `vkb::VulkanSampleC` [framework/api_vulkan_sample.h:39-39]() and use the `vkb::rendering::RenderPipelineC` [framework/rendering/render_pipeline.h:109-109]() to manage subpasses and render passes.

### System Mapping: Performance Logic to Code Entities

The following diagram illustrates how performance configuration and statistics are mapped to the framework classes.

"Performance Sample Logic to Framework Mapping"
```mermaid
graph TD
    subgraph "Sample Logic Space"
        A["Sample::prepare()"]
        B["Sample::update()"]
        C["Sample::draw_gui()"]
    end

    subgraph "Code Entity Space"
        D["vkb::VulkanSampleC"]
        E["vkb::Stats"]
        F["vkb::rendering::RenderContextC"]
        G["vkb::rendering::RenderPipelineC"]
    end

    A -- "Requests Stats" --> E
    A -- "Initializes" --> G
    B -- "Begins Frame" --> F
    C -- "Displays HW Counters" --> E
    F -- "Manages" --> G
    D -- "Inherits From" --> A
```
Sources: [framework/api_vulkan_sample.cpp:64-64](), [framework/stats/stats.cpp:201-201](), [framework/rendering/render_context.h:107-107]()

## Rendering Optimization Samples

These samples focus on the graphics pipeline, specifically targeting tile-based rendering architectures (common in mobile GPUs) and desktop efficiency. Key topics include:

*   **Subpasses vs. Render Passes**: Demonstrates bandwidth savings by using subpasses to keep data in on-chip tile memory instead of writing out to external memory [samples/performance/subpasses/subpasses.cpp:55-99]().
*   **Layout Transitions**: Explores the performance impact of `VK_IMAGE_LAYOUT_UNDEFINED` versus preserving layouts during transitions [samples/performance/layout_transitions/layout_transitions.cpp:142-147]().
*   **Pipeline Barriers**: Shows how to minimize pipeline stalls by using more precise dependency types (e.g., `BOTTOM_TO_TOP` vs `FRAG_TO_VERT`) [samples/performance/pipeline_barriers/pipeline_barriers.cpp:34-41]().
*   **AFBC (Arm Frame Buffer Compression)**: Illustrates the benefits of hardware-level compression for reducing memory bandwidth [samples/performance/afbc/afbc.cpp:1-1]().

For detailed documentation, see [Rendering Optimization Samples](#7.1).

## Compute and Memory Optimization Samples

These samples address the efficiency of command submission, parallel execution, and memory access patterns.

*   **Async Compute**: Demonstrates overlapping compute workloads (like post-processing) with graphics workloads using multiple queues [samples/performance/async_compute/async_compute.cpp:162-167]().
*   **Command Buffer Usage**: Compares different strategies for command buffer recording, including multi-threaded recording and different reset modes (`ResetPool` vs `ResetIndividually`) [samples/performance/command_buffer_usage/command_buffer_usage.cpp:33-52]().
*   **Multithreading Render Passes**: Shows how to distribute the recording of multiple render passes across different CPU threads to reduce frame time [samples/performance/multithreading_render_passes/multithreading_render_passes.cpp:188-191]().
*   **Descriptor Management**: Covers bindless techniques and descriptor indexing to reduce CPU overhead during draw calls [samples/extensions/descriptor_indexing/descriptor_indexing.cpp:109-114]().

For detailed documentation, see [Compute and Memory Optimization Samples](#7.2).

### Resource and Execution Flow

This diagram shows how the `RenderContext` coordinates with `CommandBuffers` and `Stats` during a typical performance-monitored frame.

"Performance Execution and Profiling Flow"
```mermaid
sequenceDiagram
    participant S as Performance Sample
    participant RC as RenderContextC
    participant CB as CommandBufferC
    participant ST as Stats

    S->>RC: begin()
    RC->>CB: Request Buffer
    S->>CB: begin(USAGE_ONE_TIME_SUBMIT)
    S->>ST: begin_sampling(CB)
    Note over S, CB: Record Draw/Compute Commands
    S->>ST: end_sampling(CB)
    S->>CB: end()
    S->>RC: submit(CB)
    ST->>S: update_stats(delta_time)
```
Sources: [samples/performance/command_buffer_usage/command_buffer_usage.cpp:130-142](), [framework/stats/stats.cpp:201-201]()

## Related Pages
*   [Rendering Optimization Samples](#7.1)
*   [Compute and Memory Optimization Samples](#7.2)
*   [Statistics System](#5.1)

Sources: [samples/performance/subpasses/subpasses.h:31-31](), [samples/performance/async_compute/async_compute.h:29-29](), [samples/performance/command_buffer_usage/command_buffer_usage.h:114-114](), [samples/performance/pipeline_barriers/pipeline_barriers.h:35-35]()

---

# Page: Rendering Optimization Samples

# Rendering Optimization Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- framework/CMakeLists.txt
- framework/core/hpp_debug.h
- framework/fence_pool.cpp
- framework/fence_pool.h
- framework/rendering/render_pipeline.h
- framework/semaphore_pool.h
- samples/api/swapchain_recreation/README.adoc
- samples/api/swapchain_recreation/swapchain_recreation.cpp
- samples/api/swapchain_recreation/swapchain_recreation.h
- samples/extensions/debug_utils/debug_utils.cpp
- samples/extensions/descriptor_indexing/descriptor_indexing.cpp
- samples/extensions/fragment_shading_rate_dynamic/fragment_shading_rate_dynamic.cpp
- samples/extensions/portability/portability.cpp
- samples/performance/afbc/afbc.cpp
- samples/performance/afbc/afbc.h
- samples/performance/async_compute/async_compute.cpp
- samples/performance/async_compute/async_compute.h
- samples/performance/command_buffer_usage/command_buffer_usage.cpp
- samples/performance/command_buffer_usage/command_buffer_usage.h
- samples/performance/constant_data/constant_data.cpp
- samples/performance/constant_data/constant_data.h
- samples/performance/descriptor_management/descriptor_management.cpp
- samples/performance/layout_transitions/layout_transitions.cpp
- samples/performance/layout_transitions/layout_transitions.h
- samples/performance/msaa/msaa.cpp
- samples/performance/msaa/msaa.h
- samples/performance/multithreading_render_passes/multithreading_render_passes.cpp
- samples/performance/multithreading_render_passes/multithreading_render_passes.h
- samples/performance/pipeline_barriers/pipeline_barriers.cpp
- samples/performance/pipeline_barriers/pipeline_barriers.h
- samples/performance/pipeline_cache/pipeline_cache.cpp
- samples/performance/render_passes/render_passes.cpp
- samples/performance/specialization_constants/specialization_constants.cpp
- samples/performance/specialization_constants/specialization_constants.h
- samples/performance/subpasses/subpasses.cpp
- samples/performance/subpasses/subpasses.h
- samples/performance/surface_rotation/surface_rotation.cpp
- samples/performance/swapchain_images/swapchain_images.cpp
- samples/performance/wait_idle/wait_idle.cpp
- samples/performance/wait_idle/wait_idle.h

</details>



The Vulkan Samples repository provides a comprehensive suite of performance-focused samples designed to demonstrate best practices for rendering optimizations. These samples cover critical areas such as subpass merging, efficient multisampling, memory-saving techniques like AFBC, and the correct usage of synchronization primitives to maximize GPU throughput.

## Subpasses and Render Pass Optimization

The framework emphasizes the use of Vulkan subpasses to enable Tile-Based Rendering (TBR) optimizations. By keeping intermediate G-buffer data in on-chip tile memory, applications can significantly reduce external memory bandwidth.

### Subpass Merging
The `Subpasses` sample demonstrates how to structure a deferred rendering pipeline so that the driver can merge multiple subpasses into a single hardware render pass.

*   **Implementation**: The sample configures a `RenderTarget` with multiple attachments (Albedo, Normal, Depth) that fit within a 128-bit budget per pixel to ensure hardware merging on mobile GPUs [samples/performance/subpasses/subpasses.cpp:60-82]().
*   **Key Logic**: It compares a single render pass with two subpasses against using two separate render passes. The single-pass approach avoids writing G-buffer data back to main memory [samples/performance/subpasses/subpasses.cpp:30-53]().
*   **Data Flow**:
    1.  **Geometry Subpass**: Renders scene data into transient attachments [samples/performance/subpasses/subpasses.cpp:155-155]().
    2.  **Lighting Subpass**: Consumes these attachments as `INPUT_ATTACHMENTS` to calculate final shading [samples/performance/subpasses/subpasses.cpp:156-156]().

### Multithreading Render Passes
The `MultithreadingRenderPasses` sample explores different strategies for parallelizing command buffer recording across multiple CPU cores.

*   **Modes**:
    *   **None**: Single-threaded recording.
    *   **Primary Command Buffers**: Multiple threads record into separate primary command buffers [samples/performance/multithreading_render_passes/multithreading_render_passes.cpp:178-178]().
    *   **Secondary Command Buffers**: Multiple threads record into secondary buffers executed via `vkCmdExecuteCommands` [samples/performance/multithreading_render_passes/multithreading_render_passes.cpp:183-183]().

**Subpass and Command Architecture**

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `vkb::rendering::SubpassC` | Base class for individual rendering steps | [framework/rendering/subpass.h:1-1]() |
| `vkb::rendering::RenderPipelineC` | Manages a collection of subpasses | [framework/rendering/render_pipeline.h:1-1]() |
| `ForwardSubpassSecondary` | Specialized subpass for multi-threaded recording | [samples/performance/command_buffer_usage/command_buffer_usage.cpp:69-69]() |

Sources: [samples/performance/subpasses/subpasses.cpp:30-156](), [samples/performance/multithreading_render_passes/multithreading_render_passes.cpp:170-185](), [samples/performance/command_buffer_usage/command_buffer_usage.cpp:60-80]()

---

## MSAA and AFBC

### Multisample Anti-Aliasing (MSAA)
The `MSAASample` demonstrates efficient MSAA techniques, specifically focusing on avoiding unnecessary memory traffic for multisampled images.

*   **Transient Attachments**: Uses `VK_IMAGE_USAGE_TRANSIENT_ATTACHMENT_BIT` for multisampled color and depth buffers. This tells the driver that these images do not need to be backed by physical memory if they are resolved within the same render pass [samples/performance/msaa/msaa.cpp:158-173]().
*   **Depth Resolve**: Demonstrates the `VK_KHR_depth_stencil_resolve` extension to resolve depth buffers directly to a single-sample image for post-processing [samples/performance/msaa/msaa.cpp:102-106]().

### Arm Frame Buffer Compression (AFBC)
The `AFBC` sample showcases the performance benefits of using compressed image formats. AFBC is a lossless compression scheme that reduces bandwidth for textures and framebuffers.

*   **Implementation**: The sample toggles AFBC on and off to measure the impact on `gpu_ext_read_bytes` and `gpu_ext_write_bytes` [samples/performance/afbc/afbc.cpp:1-1]().

Sources: [samples/performance/msaa/msaa.cpp:143-200](), [samples/performance/afbc/afbc.cpp:1-1]()

---

## Layout Transitions and Pipeline Barriers

Correct synchronization is vital for both correctness and performance. Over-synchronizing can stall the GPU pipeline, while under-synchronizing leads to data races.

### Layout Transitions
The `LayoutTransitions` sample illustrates the impact of `oldLayout` during image memory barriers.

*   **Optimization**: Using the actual last layout of an image (e.g., `VK_IMAGE_LAYOUT_PRESENT_SRC_KHR`) instead of `VK_IMAGE_LAYOUT_UNDEFINED` can prevent unnecessary "discard" operations or data transfers on some architectures [samples/performance/layout_transitions/layout_transitions.cpp:142-147]().
*   **Implementation**: The function `pick_old_layout` switches between the two modes based on user input to demonstrate the performance delta [samples/performance/layout_transitions/layout_transitions.cpp:153-158]().

### Pipeline Barriers
The `PipelineBarriers` sample demonstrates how different dependency types affect the GPU's ability to overlap vertex and fragment work.

*   **Dependency Types**:
    *   **Bottom-to-Top**: A full stall between render passes.
    *   **Frag-to-Vert**: Allows vertex work of the next pass to overlap with fragment work of the current pass [samples/performance/pipeline_barriers/pipeline_barriers.cpp:38-41]().

**Synchronization Data Flow**

```mermaid
graph TD
    subgraph "Command Buffer Recording"
        CB["vkb::core::CommandBufferC"]
        IMB["vkb::ImageMemoryBarrier"]
    end

    CB -->|"image_memory_barrier()"| BARRIER["vkCmdPipelineBarrier"]
    IMB -->|"src_stage_mask"| BARRIER
    IMB -->|"dst_stage_mask"| BARRIER
    
    subgraph "GPU Pipeline Execution"
        VS["Vertex Shader Stage"]
        FS["Fragment Shader Stage"]
    end

    BARRIER -.->|"Controls Overlap"| VS
    BARRIER -.->|"Controls Overlap"| FS
```

Sources: [samples/performance/layout_transitions/layout_transitions.cpp:142-173](), [samples/performance/pipeline_barriers/pipeline_barriers.cpp:34-41](), [samples/performance/pipeline_barriers/pipeline_barriers.cpp:177-185]()

---

## Dynamic Rendering and Surface Rotation

### Surface Rotation
The `SurfaceRotation` sample addresses a common mobile performance pitfall: improper handling of screen orientation.

*   **Pre-rotation**: On many mobile platforms, the hardware compositor expects images in a specific orientation. If the application renders in "portrait" but the hardware is "landscape," the compositor must perform a costly rotation.
*   **Solution**: The sample demonstrates using the `preTransform` field in the swapchain to render directly into the rotated orientation, effectively moving the rotation cost into the vertex shader [samples/performance/surface_rotation/surface_rotation.cpp:1-1]().

### Swapchain Recreation
The `SwapchainRecreation` sample provides a robust implementation for handling window resizing and surface loss.

*   **Maintenance 1**: Utilizes `VK_EXT_surface_maintenance1` to query compatible present modes, allowing the application to change modes without a full swapchain recreation [samples/api/swapchain_recreation/swapchain_recreation.cpp:62-91]().
*   **Logic**: It checks `are_present_modes_compatible()` before deciding whether to call `init_swapchain()` [samples/api/swapchain_recreation/swapchain_recreation.cpp:157-167]().

**Swapchain Lifecycle Entities**

```mermaid
classDiagram
    class SwapchainRecreation {
        +init_swapchain()
        +query_compatible_present_modes()
        +are_present_modes_compatible()
    }
    class Device {
        +get_handle()
        +get_queue_by_flags()
    }
    class RenderPass {
        +vkCreateRenderPass()
    }
    
    SwapchainRecreation --> Device : Uses
    SwapchainRecreation --> RenderPass : Creates
    SwapchainRecreation : VkSurfaceFormatKHR surface_format
    SwapchainRecreation : VkPresentModeKHR desired_present_mode
```

Sources: [samples/api/swapchain_recreation/swapchain_recreation.cpp:42-114](), [samples/api/swapchain_recreation/swapchain_recreation.cpp:157-180](), [samples/performance/surface_rotation/surface_rotation.cpp:1-1]()

---

# Page: Compute and Memory Optimization Samples

# Compute and Memory Optimization Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- framework/CMakeLists.txt
- framework/core/command_pool.h
- framework/stats/vulkan_stats_provider.cpp
- samples/extensions/buffer_device_address/CMakeLists.txt
- samples/extensions/buffer_device_address/images/sample.png
- samples/extensions/descriptor_indexing/CMakeLists.txt
- samples/extensions/descriptor_indexing/descriptor_indexing.h
- samples/extensions/descriptor_indexing/images/non-uniform-draw.png
- samples/extensions/extended_dynamic_state2/extended_dynamic_state2.cpp
- samples/extensions/logic_op_dynamic_state/logic_op_dynamic_state.cpp
- samples/extensions/memory_budget/CMakeLists.txt
- samples/extensions/memory_budget/images/memory_budget_ui_overlay.png
- samples/extensions/memory_budget/memory_budget.cpp
- samples/extensions/memory_budget/memory_budget.h
- samples/extensions/open_cl_interop_arm/open_cl_interop_arm.cpp
- samples/extensions/vertex_dynamic_state/vertex_dynamic_state.cpp
- samples/performance/afbc/afbc.cpp
- samples/performance/afbc/afbc.h
- samples/performance/async_compute/async_compute.cpp
- samples/performance/async_compute/async_compute.h
- samples/performance/command_buffer_usage/command_buffer_usage.cpp
- samples/performance/command_buffer_usage/command_buffer_usage.h
- samples/performance/constant_data/constant_data.h
- samples/performance/hpp_pipeline_cache/hpp_pipeline_cache.cpp
- samples/performance/hpp_swapchain_images/hpp_swapchain_images.cpp
- samples/performance/hpp_texture_compression_comparison/hpp_texture_compression_comparison.cpp
- samples/performance/multi_draw_indirect/multi_draw_indirect.cpp
- samples/performance/multi_draw_indirect/multi_draw_indirect.h
- samples/performance/multithreading_render_passes/multithreading_render_passes.cpp
- samples/performance/multithreading_render_passes/multithreading_render_passes.h
- samples/performance/render_passes/render_passes.cpp
- samples/performance/texture_compression_basisu/README.adoc
- samples/performance/texture_compression_basisu/texture_compression_basisu.cpp
- samples/performance/texture_compression_comparison/texture_compression_comparison.cpp

</details>



This page documents performance-focused samples in the Vulkan Samples repository that specifically target **Compute** and **Memory** optimizations. These samples demonstrate how to leverage multiple queues for asynchronous execution, manage multi-threaded command recording, optimize draw calls via indirect commands, and reduce memory bandwidth through texture compression and efficient descriptor management.

## Asynchronous Compute

The `AsyncComputeSample` demonstrates how to achieve higher GPU utilization by running compute workloads (like post-processing blurs) on a dedicated compute queue in parallel with graphics workloads (like shadow mapping or main scene rendering) [samples/performance/async_compute/async_compute.cpp:29-39]().

### Implementation Details
The sample sets up three distinct queues:
1.  **Early Graphics Queue**: Used for shadow map generation [samples/performance/async_compute/async_compute.cpp:164]().
2.  **Present Graphics Queue**: Used for the main forward pass and UI [samples/performance/async_compute/async_compute.cpp:164]().
3.  **Post Compute Queue**: A dedicated compute queue for bloom and blur effects [samples/performance/async_compute/async_compute.cpp:184-192]().

When `async_enabled` is true, the compute workload is submitted to a separate queue, allowing the hardware to overlap compute and graphics execution units.

### Data Flow and Synchronization
The following diagram illustrates the execution flow when asynchronous compute is enabled:

**Async Compute Execution Flow**
```mermaid
graph TD
    subgraph "Graphics Queue"
        A["Shadow Pass"] --> B["Forward Pass"]
        B --> C["Wait for Compute"]
        C --> D["Composite/UI"]
        D --> E["Present"]
    end
    
    subgraph "Compute Queue"
        F["Wait for Forward Pass"] --> G["Threshold Pass"]
        G --> H["Bloom Blur Chain"]
        H --> I["Signal Graphics"]
    end

    B -- "Semaphore: hdr_wait_semaphore" --> F
    I -- "Semaphore: compute_post_semaphore" --> C
```
Sources: [samples/performance/async_compute/async_compute.cpp:525-565](), [samples/performance/async_compute/async_compute.h:72-74]()

## Command Buffer Usage and Multithreading

The `CommandBufferUsage` sample explores different strategies for recording and resetting command buffers, specifically focusing on multi-threaded recording using secondary command buffers [samples/performance/command_buffer_usage/command_buffer_usage.cpp:33-52]().

### Reset Modes
The sample implements three modes for recycling command buffers, controlled by `vkb::CommandBufferResetMode` [samples/performance/command_buffer_usage/command_buffer_usage.h:132]():
*   **AlwaysAllocate**: Buffers are freed and re-allocated every frame [samples/performance/command_buffer_usage/command_buffer_usage.cpp:168]().
*   **ResetIndividually**: `vkResetCommandBuffer` is called for each buffer [samples/performance/command_buffer_usage/command_buffer_usage.cpp:174]().
*   **ResetPool**: The entire `vkCommandPool` is reset via `vkResetCommandPool` [samples/performance/command_buffer_usage/command_buffer_usage.cpp:180]().

### Multi-threaded Recording
The framework uses a `ThreadPool` to distribute recording tasks across CPU cores [samples/performance/command_buffer_usage/command_buffer_usage.h:29-107](). Each thread records into its own secondary command buffer, which is then executed by the primary command buffer via `vkCmdExecuteCommands` [samples/performance/command_buffer_usage/command_buffer_usage.cpp:190-205]().

**Command Recording Architecture**
```mermaid
graph LR
    subgraph "Main Thread"
        PC["vkb::core::CommandBufferC (Primary)"]
    end
    
    subgraph "Worker Threads"
        T1["Thread 1"] --> SC1["Secondary Buffer 1"]
        T2["Thread 2"] --> SC2["Secondary Buffer 2"]
        TN["Thread N"] --> SCN["Secondary Buffer N"]
    end
    
    SC1 --> PC
    SC2 --> PC
    SCN --> PC
    PC --> Q["vkQueueSubmit"]
```
Sources: [samples/performance/command_buffer_usage/command_buffer_usage.cpp:130-142](), [samples/performance/command_buffer_usage/command_buffer_usage.h:172-205]()

## Multi-Draw Indirect (MDI)

The `MultiDrawIndirect` sample demonstrates how to reduce CPU overhead by using `vkCmdDrawIndexedIndirect`. This allows the GPU to read draw parameters directly from a buffer rather than receiving individual draw calls from the CPU [samples/performance/multi_draw_indirect/multi_draw_indirect.cpp:167-177]().

### Key Components
*   **Indirect Buffer**: A `vkb::core::BufferC` containing `VkDrawIndexedIndirectCommand` structures [samples/performance/multi_draw_indirect/multi_draw_indirect.cpp:91]().
*   **MDI Support**: The sample checks for `multiDrawIndirect` and `drawIndirectFirstInstance` features during device creation [samples/performance/multi_draw_indirect/multi_draw_indirect.cpp:100-112]().
*   **Buffer Device Address**: If supported, the sample can use `VK_KHR_buffer_device_address` to access buffer data via GPU pointers [samples/performance/multi_draw_indirect/multi_draw_indirect.cpp:115-116]().

Sources: [samples/performance/multi_draw_indirect/multi_draw_indirect.h:36-40](), [samples/performance/multi_draw_indirect/multi_draw_indirect.cpp:167-177]()

## Texture Compression Comparison

The `TextureCompressionComparison` sample provides a performance and quality comparison between various compressed texture formats, including BC7, ASTC, and ETC2 [samples/performance/texture_compression_comparison/texture_compression_comparison.cpp:141-172]().

### Supported Formats
The sample evaluates the following formats based on hardware support:
| Format | Feature Flag | Usage |
| :--- | :--- | :--- |
| **RGBA32** | N/A | Uncompressed Baseline |
| **BC7** | `textureCompressionBC` | High-quality Desktop |
| **BC3** | `textureCompressionBC` | Standard Desktop |
| **ASTC 4x4** | `textureCompressionASTC_LDR` | Modern Mobile |
| **ETC2** | `textureCompressionETC2` | Standard Mobile |

Sources: [samples/performance/texture_compression_comparison/texture_compression_comparison.cpp:141-174](), [samples/performance/texture_compression_comparison/texture_compression_comparison.cpp:176-185]()

### Implementation
The sample uses the KTX library to handle transcoding and loading. It monitors `gpu_ext_read_bytes` via the statistics system to demonstrate the bandwidth reduction achieved by compression [samples/performance/texture_compression_comparison/texture_compression_comparison.cpp:81]().

## Arm Frame Buffer Compression (AFBC)

The `AFBCSample` focuses on Arm-specific framebuffer compression. AFBC is a lossless compression scheme that reduces memory bandwidth for textures and render targets [samples/performance/afbc/afbc.cpp:36-45]().

### Logic
AFBC is typically managed by the driver, but it can be influenced by image usage flags. The sample demonstrates that adding "invalid" or conflicting usage flags (like `VK_IMAGE_USAGE_STORAGE_BIT` on certain hardware) can force the driver to disable AFBC, allowing for a direct comparison of bandwidth usage [samples/performance/afbc/afbc.cpp:103-109]().

Sources: [samples/performance/afbc/afbc.cpp:101-114](), [samples/performance/afbc/afbc.h:32-35]()

## Memory Budget and Management

The `MemoryBudget` sample (found in extensions) demonstrates the use of `VK_EXT_memory_budget` to monitor heap usage and stay within the operating system's allocated limits [samples/extensions/memory_budget/memory_budget.cpp:28-35]().

### Statistics Integration
The framework's `VulkanStatsProvider` collects memory metrics:
*   **Budget**: Total memory available for the application.
*   **Usage**: Current memory footprint.

Sources: [framework/stats/vulkan_stats_provider.cpp:24-30](), [samples/extensions/memory_budget/memory_budget.h:32-35]()

## Pipeline Cache

The `HPPPipelineCache` sample demonstrates how to use `VkPipelineCache` to accelerate pipeline creation across multiple runs of an application [samples/performance/hpp_pipeline_cache/hpp_pipeline_cache.cpp:22-28]().

### Lifecycle
1.  **Load**: On startup, the sample attempts to read `pipeline_cache.data` from disk [samples/performance/hpp_pipeline_cache/hpp_pipeline_cache.cpp:55-63]().
2.  **Create**: A `vk::PipelineCache` is created using the initial data [samples/performance/hpp_pipeline_cache/hpp_pipeline_cache.cpp:66-70]().
3.  **Use**: The cache is passed to the `HPPResourceCache` to be used during pipeline creation [samples/performance/hpp_pipeline_cache/hpp_pipeline_cache.cpp:72-75]().
4.  **Save**: On shutdown, `getPipelineCacheData` is called, and the result is written back to disk [samples/performance/hpp_pipeline_cache/hpp_pipeline_cache.cpp:32-41]().

Sources: [samples/performance/hpp_pipeline_cache/hpp_pipeline_cache.cpp:30-45](), [samples/performance/hpp_pipeline_cache/hpp_pipeline_cache.h:35-40]()

---

# Page: Glossary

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