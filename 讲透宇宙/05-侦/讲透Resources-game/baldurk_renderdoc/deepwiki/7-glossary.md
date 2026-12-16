<!-- source: DeepWiki mcp.deepwiki.com · repo baldurk/renderdoc · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderdoc/api/replay/common_pipestate.h](renderdoc/api/replay/common_pipestate.h)
- [renderdoc/api/replay/data_types.h](renderdoc/api/replay/data_types.h)
- [renderdoc/api/replay/pipestate.h](renderdoc/api/replay/pipestate.h)
- [renderdoc/api/replay/pipestate.inl](renderdoc/api/replay/pipestate.inl)
- [renderdoc/api/replay/structured_data.h](renderdoc/api/replay/structured_data.h)
- [renderdoc/core/image_viewer.cpp](renderdoc/core/image_viewer.cpp)
- [renderdoc/core/replay_proxy.cpp](renderdoc/core/replay_proxy.cpp)
- [renderdoc/core/replay_proxy.h](renderdoc/core/replay_proxy.h)
- [renderdoc/core/resource_manager.cpp](renderdoc/core/resource_manager.cpp)
- [renderdoc/core/resource_manager.h](renderdoc/core/resource_manager.h)
- [renderdoc/driver/d3d11/d3d11_replay.cpp](renderdoc/driver/d3d11/d3d11_replay.cpp)
- [renderdoc/driver/d3d11/d3d11_replay.h](renderdoc/driver/d3d11/d3d11_replay.h)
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
- [renderdoc/driver/d3d12/d3d12_dxil_debug.cpp](renderdoc/driver/d3d12/d3d12_dxil_debug.cpp)
- [renderdoc/driver/d3d12/d3d12_dxil_debug.h](renderdoc/driver/d3d12/d3d12_dxil_debug.h)
- [renderdoc/driver/d3d12/d3d12_initstate.cpp](renderdoc/driver/d3d12/d3d12_initstate.cpp)
- [renderdoc/driver/d3d12/d3d12_manager.cpp](renderdoc/driver/d3d12/d3d12_manager.cpp)
- [renderdoc/driver/d3d12/d3d12_manager.h](renderdoc/driver/d3d12/d3d12_manager.h)
- [renderdoc/driver/d3d12/d3d12_replay.cpp](renderdoc/driver/d3d12/d3d12_replay.cpp)
- [renderdoc/driver/d3d12/d3d12_replay.h](renderdoc/driver/d3d12/d3d12_replay.h)
- [renderdoc/driver/d3d12/d3d12_resources.cpp](renderdoc/driver/d3d12/d3d12_resources.cpp)
- [renderdoc/driver/d3d12/d3d12_resources.h](renderdoc/driver/d3d12/d3d12_resources.h)
- [renderdoc/driver/d3d12/d3d12_serialise.cpp](renderdoc/driver/d3d12/d3d12_serialise.cpp)
- [renderdoc/driver/d3d12/d3d12_shader_feedback.cpp](renderdoc/driver/d3d12/d3d12_shader_feedback.cpp)
- [renderdoc/driver/d3d12/d3d12_shaderdebug.h](renderdoc/driver/d3d12/d3d12_shaderdebug.h)
- [renderdoc/driver/d3d12/d3d12_stringise.cpp](renderdoc/driver/d3d12/d3d12_stringise.cpp)
- [renderdoc/driver/gl/gl_replay.cpp](renderdoc/driver/gl/gl_replay.cpp)
- [renderdoc/driver/gl/gl_replay.h](renderdoc/driver/gl/gl_replay.h)
- [renderdoc/driver/shaders/dxil/dxil_bytecode.cpp](renderdoc/driver/shaders/dxil/dxil_bytecode.cpp)
- [renderdoc/driver/shaders/dxil/dxil_bytecode.h](renderdoc/driver/shaders/dxil/dxil_bytecode.h)
- [renderdoc/driver/shaders/dxil/dxil_bytecode_editor.cpp](renderdoc/driver/shaders/dxil/dxil_bytecode_editor.cpp)
- [renderdoc/driver/shaders/dxil/dxil_bytecode_editor.h](renderdoc/driver/shaders/dxil/dxil_bytecode_editor.h)
- [renderdoc/driver/shaders/dxil/dxil_common.h](renderdoc/driver/shaders/dxil/dxil_common.h)
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp](renderdoc/driver/shaders/dxil/dxil_debug.cpp)
- [renderdoc/driver/shaders/dxil/dxil_debug.h](renderdoc/driver/shaders/dxil/dxil_debug.h)
- [renderdoc/driver/shaders/dxil/dxil_debuginfo.cpp](renderdoc/driver/shaders/dxil/dxil_debuginfo.cpp)
- [renderdoc/driver/shaders/dxil/dxil_debuginfo.h](renderdoc/driver/shaders/dxil/dxil_debuginfo.h)
- [renderdoc/driver/shaders/dxil/dxil_disassemble.cpp](renderdoc/driver/shaders/dxil/dxil_disassemble.cpp)
- [renderdoc/driver/shaders/dxil/dxil_reflect.cpp](renderdoc/driver/shaders/dxil/dxil_reflect.cpp)
- [renderdoc/driver/shaders/dxil/dxil_stringise.cpp](renderdoc/driver/shaders/dxil/dxil_stringise.cpp)
- [renderdoc/driver/shaders/dxil/llvm_common.h](renderdoc/driver/shaders/dxil/llvm_common.h)
- [renderdoc/driver/shaders/dxil/llvm_encoder.cpp](renderdoc/driver/shaders/dxil/llvm_encoder.cpp)
- [renderdoc/driver/shaders/dxil/llvm_encoder.h](renderdoc/driver/shaders/dxil/llvm_encoder.h)
- [renderdoc/driver/shaders/spirv/spirv_common.cpp](renderdoc/driver/shaders/spirv/spirv_common.cpp)
- [renderdoc/driver/shaders/spirv/spirv_common.h](renderdoc/driver/shaders/spirv/spirv_common.h)
- [renderdoc/driver/shaders/spirv/spirv_compile.cpp](renderdoc/driver/shaders/spirv/spirv_compile.cpp)
- [renderdoc/driver/shaders/spirv/spirv_compile.h](renderdoc/driver/shaders/spirv/spirv_compile.h)
- [renderdoc/driver/shaders/spirv/spirv_disassemble.cpp](renderdoc/driver/shaders/spirv/spirv_disassemble.cpp)
- [renderdoc/driver/shaders/spirv/spirv_editor.cpp](renderdoc/driver/shaders/spirv/spirv_editor.cpp)
- [renderdoc/driver/shaders/spirv/spirv_editor.h](renderdoc/driver/shaders/spirv/spirv_editor.h)
- [renderdoc/driver/shaders/spirv/spirv_processor.cpp](renderdoc/driver/shaders/spirv/spirv_processor.cpp)
- [renderdoc/driver/shaders/spirv/spirv_processor.h](renderdoc/driver/shaders/spirv/spirv_processor.h)
- [renderdoc/driver/shaders/spirv/spirv_reflect.cpp](renderdoc/driver/shaders/spirv/spirv_reflect.cpp)
- [renderdoc/driver/shaders/spirv/spirv_reflect.h](renderdoc/driver/shaders/spirv/spirv_reflect.h)
- [renderdoc/driver/vulkan/extension_support.md](renderdoc/driver/vulkan/extension_support.md)
- [renderdoc/driver/vulkan/vk_common.cpp](renderdoc/driver/vulkan/vk_common.cpp)
- [renderdoc/driver/vulkan/vk_common.h](renderdoc/driver/vulkan/vk_common.h)
- [renderdoc/driver/vulkan/vk_core.cpp](renderdoc/driver/vulkan/vk_core.cpp)
- [renderdoc/driver/vulkan/vk_core.h](renderdoc/driver/vulkan/vk_core.h)
- [renderdoc/driver/vulkan/vk_debug.cpp](renderdoc/driver/vulkan/vk_debug.cpp)
- [renderdoc/driver/vulkan/vk_hookset_defs.h](renderdoc/driver/vulkan/vk_hookset_defs.h)
- [renderdoc/driver/vulkan/vk_initstate.cpp](renderdoc/driver/vulkan/vk_initstate.cpp)
- [renderdoc/driver/vulkan/vk_manager.cpp](renderdoc/driver/vulkan/vk_manager.cpp)
- [renderdoc/driver/vulkan/vk_manager.h](renderdoc/driver/vulkan/vk_manager.h)
- [renderdoc/driver/vulkan/vk_next_chains.cpp](renderdoc/driver/vulkan/vk_next_chains.cpp)
- [renderdoc/driver/vulkan/vk_overlay.cpp](renderdoc/driver/vulkan/vk_overlay.cpp)
- [renderdoc/driver/vulkan/vk_postvs.cpp](renderdoc/driver/vulkan/vk_postvs.cpp)
- [renderdoc/driver/vulkan/vk_replay.h](renderdoc/driver/vulkan/vk_replay.h)
- [renderdoc/driver/vulkan/vk_resources.cpp](renderdoc/driver/vulkan/vk_resources.cpp)
- [renderdoc/driver/vulkan/vk_resources.h](renderdoc/driver/vulkan/vk_resources.h)
- [renderdoc/driver/vulkan/vk_serialise.cpp](renderdoc/driver/vulkan/vk_serialise.cpp)
- [renderdoc/driver/vulkan/vk_shader_feedback.cpp](renderdoc/driver/vulkan/vk_shader_feedback.cpp)
- [renderdoc/driver/vulkan/vk_state.cpp](renderdoc/driver/vulkan/vk_state.cpp)
- [renderdoc/driver/vulkan/vk_state.h](renderdoc/driver/vulkan/vk_state.h)
- [renderdoc/driver/vulkan/vk_stringise.cpp](renderdoc/driver/vulkan/vk_stringise.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_draw_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_draw_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_get_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_get_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_misc_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_misc_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_resource_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_resource_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_sync_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_sync_funcs.cpp)
- [renderdoc/replay/replay_driver.h](renderdoc/replay/replay_driver.h)
- [renderdoc/serialise/codecs/xml_codec.cpp](renderdoc/serialise/codecs/xml_codec.cpp)
- [renderdoc/serialise/rdcfile.cpp](renderdoc/serialise/rdcfile.cpp)
- [renderdoc/serialise/rdcfile.h](renderdoc/serialise/rdcfile.h)
- [renderdoc/serialise/serialiser.cpp](renderdoc/serialise/serialiser.cpp)
- [renderdoc/serialise/serialiser.h](renderdoc/serialise/serialiser.h)
- [renderdoc/serialise/serialiser_tests.cpp](renderdoc/serialise/serialiser_tests.cpp)
- [renderdoc/serialise/streamio.cpp](renderdoc/serialise/streamio.cpp)
- [renderdoc/serialise/streamio.h](renderdoc/serialise/streamio.h)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the RenderDoc implementation. It serves as a technical reference for engineers to map high-level concepts to their respective code entities.

## Core Domain Concepts

### ResourceId
A globally unique 64-bit identifier assigned to every graphics API object (textures, buffers, pipelines, etc.) captured by RenderDoc. Unlike API-native handles (like `VkBuffer` or `ID3D12Resource`), a `ResourceId` is stable across capture and replay sessions.
*   **Implementation:** Defined as a wrapper around a 64-bit integer.
*   **Key Files:** [renderdoc/core/resource_manager.h:1-50]()

### Wrapping
The process of intercepting API calls by returning a RenderDoc-owned object to the application instead of the native driver object. For example, `WrappedVulkan` intercepts Vulkan entry points, and `WrappedID3D12Device` intercepts D3D12 calls.
*   **Implementation:** Most drivers use a "Wrapped" class prefix.
*   **Key Classes:** `WrappedVulkan` [renderdoc/driver/vulkan/vk_core.h:174-200](), `WrappedID3D12Device` [renderdoc/driver/d3d12/d3d12_device.h:57-80]()

### Serialisation / Chunk
RenderDoc records API calls as a sequence of "Chunks". Each chunk contains the parameters of a specific function call, serialized into a structured format.
*   **Implementation:** Uses `WriteSerialiser` for capture and `ReadSerialiser` for replay.
*   **Key Functions:** `SERIALISE_TIME_CALL` macro [renderdoc/driver/vulkan/vk_core.h:168-174](), `GetChunkName` [renderdoc/driver/d3d12/d3d12_device.cpp:67-73]()

---

## Graphics API Jargon

### Post-VS (Post-Vertex Shader) Data
The state of vertex data after it has been processed by the Vertex Shader but before rasterization. RenderDoc fetches this by transforming the original shader into a Compute Shader or using Transform Feedback.
*   **Implementation:** Handled by `vk_postvs.cpp` for Vulkan.
*   **Key Functions:** `ConvertToMeshOutputCompute` [renderdoc/driver/vulkan/vk_postvs.cpp:78-85]()

### Initial Contents
The state of a resource (e.g., texture data, buffer contents) at the very beginning of a captured frame. RenderDoc must store these to ensure the replay matches the original execution.
*   **Key Files:** `vk_initstate.cpp` [renderdoc/driver/vulkan/vk_initstate.cpp:1-100](), `d3d12_initstate.cpp` [renderdoc/driver/d3d12/d3d12_initstate.cpp:1-100]()

### Descriptor Trie
A data structure used in the Vulkan driver to efficiently track and compare descriptor set states.
*   **Key Classes:** `DescriptorTrieNode` [renderdoc/driver/vulkan/vk_core.cpp:117-170]()

---

## Shader & Debugging Terms

### DXIL (DirectX Intermediate Language)
The modern intermediate representation for DirectX shaders (SM 6.0+), based on LLVM bitcode.
*   **Implementation:** RenderDoc contains a custom DXIL parser and debugger.
*   **Key Classes:** `DXIL::Program` [renderdoc/driver/shaders/dxil/dxil_bytecode.h:52-60](), `DXILDebug::Debugger` [renderdoc/driver/shaders/dxil/dxil_debug.cpp:25-50]()

### SPIR-V
The standard intermediate representation for Vulkan shaders.
*   **Key Classes:** `rdcspv::Editor` [renderdoc/driver/vulkan/vk_postvs.cpp:86-95]()

### SSA (Static Single Assignment)
A property of intermediate representations where every variable is assigned exactly once. RenderDoc's DXIL and SPIR-V debuggers operate on SSA IDs.
*   **Key Functions:** `IsSSA` [renderdoc/driver/shaders/dxil/dxil_disassemble.cpp:159-178](), `GetSSAId` [renderdoc/driver/shaders/dxil/dxil_disassemble.cpp:180-190]()

---

## System Diagrams

### Capture and Replay Data Flow
The following diagram shows how API calls are transformed from the application into a captured file and then replayed.

| Concept | Code Entity |
| :--- | :--- |
| **Interception** | `WrappedVulkan`, `WrappedID3D12Device` |
| **Recording** | `WriteSerialiser`, `ResourceRecord` |
| **Storage** | `SDFile`, `Chunk` |
| **Replay** | `VulkanReplay`, `D3D12Replay` |

**Capture to Replay Pipeline**
```mermaid
graph TD
    App["Application API Call"] -- "Intercept" --> Wrapper["WrappedVulkan / WrappedID3D12Device"]
    Wrapper -- "Serialise" --> Ser["WriteSerialiser"]
    Ser -- "Store Chunk" --> RDC["Capture File (.rdc)"]
    
    RDC -- "Read Chunk" --> RSer["ReadSerialiser"]
    RSer -- "Dispatch" --> Replay["VulkanReplay / D3D12Replay"]
    Replay -- "Execute" --> Driver["Native Graphics Driver"]
```
**Sources:** [renderdoc/driver/vulkan/vk_core.cpp:174-200](), [renderdoc/driver/vulkan/vk_core.h:168-174](), [renderdoc/driver/d3d12/d3d12_replay.cpp:66-70]()

### Shader Debugging Architecture
This diagram bridges the natural language concept of "Shader Debugging" to the specific classes that handle bytecode and execution.

**Shader Debugger Entity Map**
```mermaid
graph LR
    subgraph "Bytecode Layer"
        DXIL_P["DXIL::Program"]
        SPV_E["rdcspv::Editor"]
    end
    
    subgraph "Execution Layer"
        DXIL_D["DXILDebug::Debugger"]
        DXIL_S["DXILDebug::ThreadState"]
    end
    
    subgraph "UI Layer"
        ShView["ShaderViewer (Qt)"]
    end

    DXIL_P --> DXIL_D
    DXIL_D --> DXIL_S
    DXIL_S -- "Updates" --> ShView
    SPV_E -- "Patches for Feedback" --> DXIL_D
```
**Sources:** [renderdoc/driver/shaders/dxil/dxil_bytecode.h:52-60](), [renderdoc/driver/shaders/dxil/dxil_debug.cpp:25-50](), [renderdoc/driver/vulkan/vk_postvs.cpp:86-95]()

---

## Table of Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **EID** | Event ID | A 1-based index for every action (draw, dispatch, etc.) in a capture. | [renderdoc/driver/vulkan/vk_core.h:203]() |
| **RP** | Render Pass | A Vulkan-specific concept for a set of attachments and subpasses. | [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp:33]() |
| **AS** | Acceleration Structure | Used in Ray Tracing (Vulkan/D3D12) to store geometry. | [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp:132-150]() |
| **WSI** | Window System Interface | Extensions like `VK_KHR_surface` that handle windowing. | [renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp:160-170]() |
| **UAV** | Unordered Access View | D3D term for a read/write buffer or texture (Storage Image/Buffer in Vulkan). | [renderdoc/driver/shaders/dxil/dxil_debug.cpp:67]() |

**Sources:** [renderdoc/driver/vulkan/vk_core.h:203](), [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp:33-150](), [renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp:160-170](), [renderdoc/driver/shaders/dxil/dxil_debug.cpp:67]()