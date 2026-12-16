<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/Vulkan-Samples · page 5 Additional Systems · fetched 2026-11-12 -->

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

