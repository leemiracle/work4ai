<!-- source: DeepWiki mcp.deepwiki.com · repo RPCS3/rpcs3 · extra page Rendering Backends · fetched 2026-11-12 -->

# Rendering Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- rpcs3/Emu/Cell/Modules/cellMusicExport.cpp
- rpcs3/Emu/Cell/Modules/cellPamf.cpp
- rpcs3/Emu/Cell/Modules/cellPamf.h
- rpcs3/Emu/Cell/Modules/cellPhotoExport.cpp
- rpcs3/Emu/Cell/Modules/cellSsl.cpp
- rpcs3/Emu/Cell/Modules/cellSync.h
- rpcs3/Emu/Cell/Modules/cellVideoExport.cpp
- rpcs3/Emu/RSX/Common/bitfield.hpp
- rpcs3/Emu/RSX/Common/ring_buffer_helper.h
- rpcs3/Emu/RSX/GL/GLDraw.cpp
- rpcs3/Emu/RSX/GL/GLFragmentProgram.cpp
- rpcs3/Emu/RSX/GL/GLFragmentProgram.h
- rpcs3/Emu/RSX/GL/GLGSRender.cpp
- rpcs3/Emu/RSX/GL/GLGSRender.h
- rpcs3/Emu/RSX/GL/GLPresent.cpp
- rpcs3/Emu/RSX/GL/GLProcTable.h
- rpcs3/Emu/RSX/GL/GLProgramBuffer.h
- rpcs3/Emu/RSX/GL/GLShaderInterpreter.cpp
- rpcs3/Emu/RSX/GL/GLShaderInterpreter.h
- rpcs3/Emu/RSX/GL/GLVertexProgram.cpp
- rpcs3/Emu/RSX/GL/GLVertexProgram.h
- rpcs3/Emu/RSX/GL/glutils/blitter.cpp
- rpcs3/Emu/RSX/GL/glutils/blitter.h
- rpcs3/Emu/RSX/GL/glutils/common.h
- rpcs3/Emu/RSX/GL/glutils/image.cpp
- rpcs3/Emu/RSX/GL/glutils/image.h
- rpcs3/Emu/RSX/Program/Assembler/CFG.h
- rpcs3/Emu/RSX/Program/Assembler/FPASM.cpp
- rpcs3/Emu/RSX/Program/Assembler/FPASM.h
- rpcs3/Emu/RSX/Program/Assembler/FPOpcodes.cpp
- rpcs3/Emu/RSX/Program/Assembler/FPOpcodes.h
- rpcs3/Emu/RSX/Program/Assembler/FPToCFG.cpp
- rpcs3/Emu/RSX/Program/Assembler/IR.h
- rpcs3/Emu/RSX/Program/Assembler/Passes/FP/RegisterAnnotationPass.cpp
- rpcs3/Emu/RSX/Program/Assembler/Passes/FP/RegisterAnnotationPass.h
- rpcs3/Emu/RSX/Program/Assembler/Passes/FP/RegisterDependencyPass.cpp
- rpcs3/Emu/RSX/Program/Assembler/Passes/FP/RegisterDependencyPass.h
- rpcs3/Emu/RSX/Program/CgBinaryFragmentProgram.cpp
- rpcs3/Emu/RSX/Program/CgBinaryProgram.cpp
- rpcs3/Emu/RSX/Program/CgBinaryProgram.h
- rpcs3/Emu/RSX/Program/CgBinaryVertexProgram.cpp
- rpcs3/Emu/RSX/Program/FragmentProgramDecompiler.cpp
- rpcs3/Emu/RSX/Program/FragmentProgramDecompiler.h
- rpcs3/Emu/RSX/Program/GLSLCommon.cpp
- rpcs3/Emu/RSX/Program/GLSLCommon.h
- rpcs3/Emu/RSX/Program/GLSLInterpreter/FragmentInterpreter.glsl
- rpcs3/Emu/RSX/Program/GLSLInterpreter/VertexInterpreter.glsl
- rpcs3/Emu/RSX/Program/GLSLSnippets/RSXProg/RSXFragmentTextureOps.glsl
- rpcs3/Emu/RSX/Program/GLSLSnippets/RSXProg/RSXProgramCommon.glsl
- rpcs3/Emu/RSX/Program/GLSLSnippets/RSXProg/RSXProgrammableBlendPrologue.glsl
- rpcs3/Emu/RSX/Program/GLSLSnippets/RSXProg/RSXROPPrologue.glsl
- rpcs3/Emu/RSX/Program/GLSLSnippets/RSXProg/RSXVertexPrologue.glsl
- rpcs3/Emu/RSX/Program/GLSLTypes.h
- rpcs3/Emu/RSX/Program/ProgramStateCache.cpp
- rpcs3/Emu/RSX/Program/ProgramStateCache.h
- rpcs3/Emu/RSX/Program/RSXFragmentProgram.h
- rpcs3/Emu/RSX/Program/RSXVertexProgram.h
- rpcs3/Emu/RSX/Program/ShaderInterpreter.cpp
- rpcs3/Emu/RSX/Program/ShaderInterpreter.h
- rpcs3/Emu/RSX/Program/ShaderParam.h
- rpcs3/Emu/RSX/Program/VertexProgramDecompiler.cpp
- rpcs3/Emu/RSX/Program/VertexProgramDecompiler.h
- rpcs3/Emu/RSX/Program/program_util.cpp
- rpcs3/Emu/RSX/Program/program_util.h
- rpcs3/Emu/RSX/RSXThread.cpp
- rpcs3/Emu/RSX/RSXThread.h
- rpcs3/Emu/RSX/VK/VKAsyncScheduler.cpp
- rpcs3/Emu/RSX/VK/VKAsyncScheduler.h
- rpcs3/Emu/RSX/VK/VKDataHeapManager.cpp
- rpcs3/Emu/RSX/VK/VKDataHeapManager.h
- rpcs3/Emu/RSX/VK/VKDraw.cpp
- rpcs3/Emu/RSX/VK/VKFragmentProgram.cpp
- rpcs3/Emu/RSX/VK/VKFragmentProgram.h
- rpcs3/Emu/RSX/VK/VKGSRender.cpp
- rpcs3/Emu/RSX/VK/VKGSRender.h
- rpcs3/Emu/RSX/VK/VKGSRenderTypes.hpp
- rpcs3/Emu/RSX/VK/VKMemAlloc.cpp
- rpcs3/Emu/RSX/VK/VKPresent.cpp
- rpcs3/Emu/RSX/VK/VKProgramBuffer.h
- rpcs3/Emu/RSX/VK/VKProgramPipeline.cpp
- rpcs3/Emu/RSX/VK/VKProgramPipeline.h
- rpcs3/Emu/RSX/VK/VKResourceManager.cpp
- rpcs3/Emu/RSX/VK/VKResourceManager.h
- rpcs3/Emu/RSX/VK/VKShaderInterpreter.cpp
- rpcs3/Emu/RSX/VK/VKShaderInterpreter.h
- rpcs3/Emu/RSX/VK/VKVertexProgram.cpp
- rpcs3/Emu/RSX/VK/VKVertexProgram.h
- rpcs3/Emu/RSX/VK/VulkanAPI.h
- rpcs3/Emu/RSX/VK/vkutils/buffer_object.cpp
- rpcs3/Emu/RSX/VK/vkutils/buffer_object.h
- rpcs3/Emu/RSX/VK/vkutils/data_heap.cpp
- rpcs3/Emu/RSX/VK/vkutils/data_heap.h
- rpcs3/Emu/RSX/VK/vkutils/descriptors.cpp
- rpcs3/Emu/RSX/VK/vkutils/descriptors.h
- rpcs3/Emu/RSX/VK/vkutils/device.cpp
- rpcs3/Emu/RSX/VK/vkutils/device.h
- rpcs3/Emu/RSX/VK/vkutils/ex.cpp
- rpcs3/Emu/RSX/VK/vkutils/ex.h
- rpcs3/Emu/RSX/VK/vkutils/image.cpp
- rpcs3/Emu/RSX/VK/vkutils/image.h
- rpcs3/Emu/RSX/VK/vkutils/instance.cpp
- rpcs3/Emu/RSX/VK/vkutils/memory.cpp
- rpcs3/Emu/RSX/VK/vkutils/memory.h
- rpcs3/Emu/RSX/VK/vkutils/sampler.cpp
- rpcs3/Emu/RSX/VK/vkutils/sampler.h
- rpcs3/Emu/RSX/VK/vkutils/scratch.cpp
- rpcs3/Emu/RSX/VK/vkutils/scratch.h
- rpcs3/Emu/RSX/VK/vkutils/shared.cpp
- rpcs3/Emu/RSX/VK/vkutils/shared.h
- rpcs3/Emu/RSX/VK/vkutils/swapchain.h
- rpcs3/Emu/RSX/VK/vkutils/swapchain_android.hpp
- rpcs3/Emu/RSX/VK/vkutils/swapchain_core.h
- rpcs3/Emu/RSX/VK/vkutils/swapchain_macos.hpp
- rpcs3/Emu/RSX/VK/vkutils/swapchain_unix.hpp
- rpcs3/Emu/RSX/VK/vkutils/swapchain_win32.hpp
- rpcs3/Emu/RSX/VK/vkutils/sync.cpp
- rpcs3/Emu/RSX/VK/vkutils/sync.h
- rpcs3/Emu/RSX/display.h
- rpcs3/Emu/RSX/rsx_cache.h
- rpcs3/Emu/RSX/rsx_methods.cpp
- rpcs3/Emu/RSX/rsx_utils.cpp
- rpcs3/Emu/RSX/rsx_utils.h
- rpcs3/GLGSRender.vcxproj
- rpcs3/GLGSRender.vcxproj.filters
- rpcs3/VKGSRender.vcxproj
- rpcs3/VKGSRender.vcxproj.filters
- rpcs3/XAudio.vcxproj
- rpcs3/tests/test_rsx_cfg.cpp
- rpcs3/tests/test_rsx_fp_asm.cpp
- rpcs3/tests/test_types_util.cpp

</details>



RPCS3 provides two primary rendering backends for emulating the PlayStation 3's Reality Synthesizer (RSX) GPU: Vulkan and OpenGL. Both backends inherit from the abstract `GSRender` class and translate RSX commands into their respective graphics API calls. This document details the implementation of both backends, their shader compilation pipelines, and pipeline state management.

## Backend Selection and Common Architecture

Both rendering backends share a common architecture pattern and are selected at runtime based on user configuration.

**Backend Class Hierarchy**

```mermaid
graph TD
    GSRender["GSRender<br/>(Abstract Base)"]
    VKGSRender["VKGSRender<br/>(Vulkan Backend)"]
    GLGSRender["GLGSRender<br/>(OpenGL Backend)"]
    
    GSRender --> VKGSRender
    GSRender --> GLGSRender
    
    VKGSRender --> vk_texture_cache["vk::texture_cache"]
    VKGSRender --> vk_surface_cache["vk::surface_cache"]
    VKGSRender --> vk_program_cache["vk::program_cache"]
    
    GLGSRender --> gl_texture_cache["gl::texture_cache"]
    GLGSRender --> gl_rtts["gl_render_targets"]
    GLGSRender --> gl_prog_buffer["GLProgramBuffer"]
```

Sources: `[rpcs3/Emu/RSX/VK/VKGSRender.h:38-196]()`, `[rpcs3/Emu/RSX/GL/GLGSRender.h:1-20]()`

## Vulkan Backend

The Vulkan backend (`VKGSRender`) provides a modern, explicit API implementation for RSX emulation. It is implemented by the `VKGSRender` class which manages Vulkan resources, command buffers, and memory allocation.

**Vulkan Backend Architecture**

```mermaid
graph TD
    RSXThread["rsx::thread"]
    
    VKGSRender["VKGSRender"]
    m_device["vk::render_device*<br/>m_device"]
    m_swapchain["vk::swapchain_base*<br/>m_swapchain"]
    
    m_texture_cache["vk::texture_cache<br/>m_texture_cache"]
    m_rtts["vk::surface_cache<br/>m_rtts"]
    m_prog_buffer["vk::program_cache*<br/>m_prog_buffer"]
    m_shaders_cache["vk::shader_cache*<br/>m_shaders_cache"]
    
    m_command_buffer_pool["vk::command_pool<br/>m_command_buffer_pool"]
    m_current_command_buffer["vk::command_buffer_chunk*<br/>m_current_command_buffer"]
    
    memory_heaps["Ring Buffers:<br/>m_attrib_ring_info<br/>m_index_buffer_ring_info<br/>m_transform_constants_ring_info<br/>m_fragment_constants_ring_info"]
    
    RSXThread --> VKGSRender
    VKGSRender --> m_device
    VKGSRender --> m_swapchain
    VKGSRender --> m_texture_cache
    VKGSRender --> m_rtts
    VKGSRender --> m_prog_buffer
    VKGSRender --> m_shaders_cache
    VKGSRender --> m_command_buffer_pool
    m_command_buffer_pool --> m_current_command_buffer
    VKGSRender --> memory_heaps
```

Sources: `[rpcs3/Emu/RSX/VK/VKGSRender.h:38-196]()`, `[rpcs3/Emu/RSX/VK/VKGSRender.cpp:1-29]()`

### Vulkan Initialization

The Vulkan backend initialization process sets up the Vulkan environment and prepares resources for rendering.

The initialization creates:
- **Vulkan instance** via `m_instance` at `[rpcs3/Emu/RSX/VK/VKGSRender.h:98]()`.
- **Physical device selection** via `m_device` at `[rpcs3/Emu/RSX/VK/VKGSRender.h:99]()`.
- **Swapchain** for presentation at `[rpcs3/Emu/RSX/VK/VKGSRender.h:97]()`.
- **Command buffers** with primary and secondary pools at `[rpcs3/Emu/RSX/VK/VKGSRender.h:108-112]()`.
- **Ring buffers** for vertex, index, uniform, and texture data at `[rpcs3/Emu/RSX/VK/VKGSRender.h:125-135]()`.
- **Texture cache** at `[rpcs3/Emu/RSX/VK/VKGSRender.h:63]()`.
- **Shader cache** at `[rpcs3/Emu/RSX/VK/VKGSRender.h:92]()`.

Sources: `[rpcs3/Emu/RSX/VK/VKGSRender.h:38-196]()`

### Vulkan Command Buffer Management

The Vulkan backend uses command buffers to record and submit operations to the GPU. It maintains separate command buffer pools for primary and secondary operations.

**Command Buffer Architecture**

```mermaid
graph TD
    m_command_buffer_pool["vk::command_pool<br/>m_command_buffer_pool"]
    m_secondary_command_buffer_pool["vk::command_pool<br/>m_secondary_command_buffer_pool"]
    
    m_primary_cb_list["vk::command_buffer_chain<br/>m_primary_cb_list"]
    m_secondary_cb_list["vk::command_buffer_chain<br/>m_secondary_cb_list"]
    
    m_current_command_buffer["vk::command_buffer_chunk*<br/>m_current_command_buffer"]
    
    m_frame_context_storage["std::vector<vk::frame_context_t><br/>m_frame_context_storage"]
    m_current_frame["vk::frame_context_t*<br/>m_current_frame"]
    
    m_command_buffer_pool --> m_primary_cb_list
    m_secondary_command_buffer_pool --> m_secondary_cb_list
    
    m_primary_cb_list --> m_current_command_buffer
    
    m_current_command_buffer --> RecordCommands["Record Draw Commands"]
    RecordCommands --> SubmitQueue["Submit to Graphics Queue"]
    SubmitQueue --> m_current_frame
```

Sources: `[rpcs3/Emu/RSX/VK/VKGSRender.h:108-113]()`, `[rpcs3/Emu/RSX/VK/VKGSRender.h:168-175]()`

The command buffer system:
- Uses `m_command_buffer_pool` for primary graphics commands at `[rpcs3/Emu/RSX/VK/VKGSRender.h:111]()`.
- Uses `m_secondary_command_buffer_pool` for parallel operations at `[rpcs3/Emu/RSX/VK/VKGSRender.h:108]()`.
- Maintains a chain of command buffers via `m_primary_cb_list` at `[rpcs3/Emu/RSX/VK/VKGSRender.h:112]()`.
- Tracks frame contexts in `m_frame_context_storage` for multi-buffering at `[rpcs3/Emu/RSX/VK/VKGSRender.h:168]()`.

Sources: `[rpcs3/Emu/RSX/VK/VKGSRender.h:108-175]()`

### Vulkan Memory Management

The Vulkan backend manages video memory through a system of ring buffers (`vk::data_heap`) for different data types.

**Ring Buffer System**

| Ring Buffer Member | Purpose | Location |
|-------------------|---------|----------|
| `m_attrib_ring_info` | Vertex attribute data | `[rpcs3/Emu/RSX/VK/VKGSRender.h:125]()` |
| `m_index_buffer_ring_info` | Index buffer data | `[rpcs3/Emu/RSX/VK/VKGSRender.h:132]()` |
| `m_transform_constants_ring_info` | Vertex shader constants | `[rpcs3/Emu/RSX/VK/VKGSRender.h:127]()` |
| `m_fragment_constants_ring_info` | Fragment shader constants | `[rpcs3/Emu/RSX/VK/VKGSRender.h:126]()` |
| `m_vertex_env_ring_info` | Vertex environment params | `[rpcs3/Emu/RSX/VK/VKGSRender.h:129]()` |
| `m_fragment_env_ring_info` | Fragment environment params | `[rpcs3/Emu/RSX/VK/VKGSRender.h:128]()` |
| `m_texture_upload_buffer_ring_info` | Texture staging data | `[rpcs3/Emu/RSX/VK/VKGSRender.h:133]()` |

Sources: `[rpcs3/Emu/RSX/VK/VKGSRender.h:125-135]()`

### Vulkan Texture Management

The Vulkan texture cache (`vk::texture_cache`) manages texture uploads, format conversions, and cache invalidation.

**Texture Layout Validation**
The function `validate_image_layout_for_read_access` ensures that textures are in `VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL` before they are sampled by shaders. If a texture was previously used as a transfer destination or a framebuffer attachment, it inserts the necessary memory barriers using `vk::insert_image_memory_barrier`.

Sources: `[rpcs3/Emu/RSX/VK/VKDraw.cpp:47-120]()`

Key operations:
- **Format conversion**: Handles RSX formats like `surface_color_format::a8r8g8b8` to Vulkan formats like `VK_FORMAT_B8G8R8A8_UNORM` at `[rpcs3/Emu/RSX/VK/VKGSRender.cpp:60-61]()`.
- **Layout transitions**: `validate_image_layout_for_read_access()` ensures correct image layouts at `[rpcs3/Emu/RSX/VK/VKDraw.cpp:47-120]()`.
- **Sampler state**: Translates RSX comparison functions (e.g., `comparison_function::greater`) to Vulkan `VkCompareOp` at `[rpcs3/Emu/RSX/VK/VKDraw.cpp:30-45]()`.

Sources: `[rpcs3/Emu/RSX/VK/VKDraw.cpp:30-120]()`, `[rpcs3/Emu/RSX/VK/VKGSRender.cpp:33-106]()`

### Vulkan Pipeline State Management

The Vulkan backend manages pipeline state through the `vk::pipeline_props` structure at `[rpcs3/Emu/RSX/VK/VKGSRender.h:58]()`.

**Pipeline State Update**
During `update_draw_state`, dynamic states such as line width, blend constants, and stencil masks are updated using `vkCmdSetLineWidth`, `vkCmdSetBlendConstants`, and `vkCmdSetStencilWriteMask`.

Sources: `[rpcs3/Emu/RSX/VK/VKDraw.cpp:158-204]()`

**Render Pass Management**
The Vulkan backend uses render passes to define framebuffer operations:

```mermaid
graph TD
    get_render_pass["get_render_pass()"]
    m_cached_renderpass["m_cached_renderpass<br/>(VkRenderPass)"]
    m_current_renderpass_key["m_current_renderpass_key"]
    
    get_render_pass --> check_cache["Check m_cached_renderpass"]
    check_cache -->|Invalid| create_new["vk::get_renderpass()"]
    check_cache -->|Valid| return_cached["Return cached pass"]
    
    begin_render_pass["begin_render_pass()"] --> m_cached_renderpass
    m_cached_renderpass --> vkCmdBeginRenderPass["vkCmdBeginRenderPass()"]
```

Sources: `[rpcs3/Emu/RSX/VK/VKDraw.cpp:123-156]()`

Functions:
- `get_render_pass()` retrieves or creates render pass at `[rpcs3/Emu/RSX/VK/VKDraw.cpp:137-145]()`.
- `begin_render_pass()` starts a render pass at `[rpcs3/Emu/RSX/VK/VKDraw.cpp:123-130]()`.
- `close_render_pass()` ends a render pass at `[rpcs3/Emu/RSX/VK/VKDraw.cpp:132-135]()`.

Sources: `[rpcs3/Emu/RSX/VK/VKDraw.cpp:123-204]()`

## Shader Compilation Pipeline

Both Vulkan and OpenGL backends share a common shader compilation pipeline that translates RSX shader programs to their respective intermediate representations.

### GLSL Common Utilities
The `glsl` namespace provides utilities for generating GLSL code, including type name helpers (`getFloatTypeNameImpl`) at `[rpcs3/Emu/RSX/Program/GLSLCommon.cpp:42-57]()` and comparison function generators (`compareFunctionImpl`) at `[rpcs3/Emu/RSX/Program/GLSLCommon.cpp:76-116]()`.

Sources: `[rpcs3/Emu/RSX/Program/GLSLCommon.cpp:40-116]()`

### Vulkan Shader Interpreter
The Vulkan backend uses a shader interpreter for fast startup. It initializes binding layouts for vertex and fragment programs:
- `shader_interpreter::init` for vertex programs sets up vertex buffer and context locations at `[rpcs3/Emu/RSX/VK/VKShaderInterpreter.cpp:126-153]()`.
- `shader_interpreter::init` for fragment programs sets up texture and stipple parameters at `[rpcs3/Emu/RSX/VK/VKShaderInterpreter.cpp:155-165]()`.

Sources: `[rpcs3/Emu/RSX/VK/VKShaderInterpreter.cpp:126-165]()`

## OpenGL Backend

The OpenGL backend (`GLGSRender`) provides a more traditional graphics API implementation.

### OpenGL Initialization
During `on_init_thread`, the OpenGL backend:
1. Creates and binds a `draw_context_t` via `m_frame->make_context()` at `[rpcs3/Emu/RSX/GL/GLGSRender.cpp:99-101]()`.
2. Checks for required extensions like `GL_ARB_texture_buffer_object` at `[rpcs3/Emu/RSX/GL/GLGSRender.cpp:158-161]()`.
3. Sets up a host DMA writer if `GL_AMD_pinned_memory` is supported at `[rpcs3/Emu/RSX/GL/GLGSRender.cpp:211-216]()`.

Sources: `[rpcs3/Emu/RSX/GL/GLGSRender.cpp:95-216]()`

### OpenGL State Management
The OpenGL backend manages render state through direct GL calls:

**OpenGL State Update Flow**
The `update_draw_state()` function translates RSX state into GL state calls:
- **Depth/Stencil**: Sets `gl_state.depth_func` and `gl_state.stencil_op` at `[rpcs3/Emu/RSX/GL/GLDraw.cpp:93-113]()`.
- **Blending**: Translates RSX blend factors (e.g., `blend_factor::one` to `GL_ONE`) at `[rpcs3/Emu/RSX/GL/GLDraw.cpp:46-49]()` and applies them via `glBlendFuncSeparate` at `[rpcs3/Emu/RSX/GL/GLDraw.cpp:182-185]()`.
- **Logic Operations**: Applies logic ops via `gl_state.logic_op` at `[rpcs3/Emu/RSX/GL/GLDraw.cpp:161-163]()`.

Sources: `[rpcs3/Emu/RSX/GL/GLDraw.cpp:76-196]()`

### Presentation and Display

**Vulkan Presentation**
`VKGSRender::present` uses `m_swapchain->present` to display the frame. It handles `VK_SUBOPTIMAL_KHR` by flagging the swapchain for reinitialization at `[rpcs3/Emu/RSX/VK/VKPresent.cpp:156-160]()`.

Sources: `[rpcs3/Emu/RSX/VK/VKPresent.cpp:143-175]()`

**Vulkan Swapchain Reinitialization**
`reinitialize_swapchain` handles window resizing and minimization. It drains GPU queues via `vkDeviceWaitIdle` before rebuilding the swapchain at `[rpcs3/Emu/RSX/VK/VKPresent.cpp:84-102]()`.

Sources: `[rpcs3/Emu/RSX/VK/VKPresent.cpp:37-141]()`

## Vulkan Device and Memory Utilities

The `vk::physical_device` class provides a centralized way to query Vulkan features and extensions.

**Feature Detection**
`get_physical_device_features` queries core and optional features, including:
- **Descriptor Indexing**: `descriptor_indexing_info` at `[rpcs3/Emu/RSX/VK/vkutils/device.cpp:43-47]()`.
- **Barycentric Coordinates**: `VK_KHR_FRAGMENT_SHADER_BARYCENTRIC_EXTENSION_NAME` at `[rpcs3/Emu/RSX/VK/vkutils/device.cpp:56-61]()`.
- **Multi-Draw**: `VK_EXT_MULTI_DRAW_EXTENSION_NAME` at `[rpcs3/Emu/RSX/VK/vkutils/device.cpp:84-89]()`.

Sources: `[rpcs3/Emu/RSX/VK/vkutils/device.cpp:15-145]()`

---

