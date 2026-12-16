<!-- source: DeepWiki mcp.deepwiki.com · repo baldurk/renderdoc · extra page Vulkan Shader Feedback · fetched 2026-11-16 -->

# Vulkan Shader Feedback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderdoc/CMakeLists.txt](renderdoc/CMakeLists.txt)
- [renderdoc/data/embedded_files.h](renderdoc/data/embedded_files.h)
- [renderdoc/data/glsl/pixelhistory_mscopy.comp](renderdoc/data/glsl/pixelhistory_mscopy.comp)
- [renderdoc/data/glsl/pixelhistory_mscopy_depth.comp](renderdoc/data/glsl/pixelhistory_mscopy_depth.comp)
- [renderdoc/data/glsl/pixelhistory_primid.frag](renderdoc/data/glsl/pixelhistory_primid.frag)
- [renderdoc/data/renderdoc.rc](renderdoc/data/renderdoc.rc)
- [renderdoc/data/resource.h](renderdoc/data/resource.h)
- [renderdoc/driver/d3d12/d3d12_dxil_debug.cpp](renderdoc/driver/d3d12/d3d12_dxil_debug.cpp)
- [renderdoc/driver/d3d12/d3d12_dxil_debug.h](renderdoc/driver/d3d12/d3d12_dxil_debug.h)
- [renderdoc/driver/d3d12/d3d12_shader_feedback.cpp](renderdoc/driver/d3d12/d3d12_shader_feedback.cpp)
- [renderdoc/driver/d3d12/d3d12_shaderdebug.h](renderdoc/driver/d3d12/d3d12_shaderdebug.h)
- [renderdoc/driver/gl/gl_pixelhistory.cpp](renderdoc/driver/gl/gl_pixelhistory.cpp)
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
- [renderdoc/driver/vulkan/vk_shader_cache.cpp](renderdoc/driver/vulkan/vk_shader_cache.cpp)
- [renderdoc/driver/vulkan/vk_shader_cache.h](renderdoc/driver/vulkan/vk_shader_cache.h)
- [renderdoc/driver/vulkan/vk_shader_feedback.cpp](renderdoc/driver/vulkan/vk_shader_feedback.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_shader_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_shader_funcs.cpp)
- [renderdoc/renderdoc.vcxproj](renderdoc/renderdoc.vcxproj)
- [renderdoc/renderdoc.vcxproj.filters](renderdoc/renderdoc.vcxproj.filters)

</details>



The Vulkan Shader Feedback system in RenderDoc enables the capture, extraction, and inspection of intermediate shader stage outputs from the Vulkan graphics pipeline. Its primary use is to retrieve post-vertex shader (PostVS) data—such as positions, normals, and other vertex attributes—for visualization and debugging in the RenderDoc UI. For general mesh viewing, see page [5.3].

## System Overview

Vulkan does not natively expose intermediate shader outputs (such as those after the vertex, tessellation, or geometry stages). To address this, RenderDoc implements a shader instrumentation and buffer capture system that:

1. Extracts the original SPIR-V shader code.
2. Analyzes and transforms the SPIR-V to emit outputs to storage buffers.
3. Executes the transformed shader to capture the outputs.
4. Reads back the buffer data for inspection and visualization.

### Diagram: High-Level Shader Feedback Data Flow

```mermaid
flowchart TD
    subgraph "VulkanShaderFeedback"
        "SPIR-V_Original"["Original SPIR-V Shader"] --> "SPIRV_Analysis"["SPIR-V Analysis (SPIRVReflector)"]
        "SPIRV_Analysis" --> "SPIRV_Transform"["SPIR-V Transformation (SPIRVEditor)"]
        "SPIRV_Transform" --> "PatchedShader"["Patched Compute Shader"]
        "PatchedShader" --> "ShaderExecution"["Shader Execution (VulkanReplay::InitPostVSBuffers)"]
        "ShaderExecution" --> "BufferCapture"["Buffer Capture (VulkanReplay::GetPostVSData)"]
        "BufferCapture" --> "Readback"["Buffer Readback"]
        "Readback" --> "UI"["UI Visualization"]
    end
```
Sources: [renderdoc/driver/vulkan/vk_postvs.cpp](), [renderdoc/driver/shaders/spirv/spirv_reflect.cpp](), [renderdoc/driver/shaders/spirv/spirv_editor.cpp]()


## SPIR-V Transformation and Instrumentation

The core of Vulkan Shader Feedback is the transformation of original SPIR-V shaders into instrumented compute shaders that write their outputs to storage buffers. This process is performed at capture or replay time and involves several steps:

### Diagram: SPIR-V Transformation Pipeline

```mermaid
flowchart TD
    "ParseSPIRV"["Parse SPIR-V (SPIRVReflector::Parse)"] --> "IdentifyIO"["Identify IO Signatures"]
    "IdentifyIO" --> "CreateBuffers"["Create Output Buffers"]
    "IdentifyIO" --> "ModifyVars"["Modify Interface Variables"]
    "CreateBuffers" --> "RewriteExec"["Rewrite Execution Model (to GLCompute)"]
    "ModifyVars" --> "RewriteExec"
    "RewriteExec" --> "InjectWrites"["Inject Output Writes"]
    "InjectWrites" --> "GenerateShader"["Generate Patched Shader"]
```

Sources: [renderdoc/driver/vulkan/vk_postvs.cpp](), [renderdoc/driver/shaders/spirv/spirv_editor.cpp](), [renderdoc/driver/shaders/spirv/spirv_reflect.cpp]()

### Key Steps

- **SPIR-V Parsing and Analysis**: The original shader is parsed using `SPIRVReflector` to identify input/output variables, types, and decorations.
- **Interface Variable Modification**: Input/output variables are converted to use storage buffers or private storage as needed.
- **Buffer Creation**: Output buffers are created to match the structure of the shader outputs. For indexed draws, index buffers are also created.
- **Execution Model Rewriting**: The shader's execution model is changed to `GLCompute`, and the entry point is adapted for compute dispatch.
- **Output Write Injection**: Code is injected to write the outputs to the storage buffer, indexed by vertex or primitive ID.
- **Patched Shader Generation**: The final instrumented shader is generated and executed to capture the outputs.

Sources: [renderdoc/driver/vulkan/vk_postvs.cpp](), [renderdoc/driver/shaders/spirv/spirv_editor.cpp](), [renderdoc/driver/shaders/spirv/spirv_reflect.cpp]()


## Architecture and Code Entities

The Vulkan Shader Feedback system is implemented across several core classes and functions. The following diagram maps the main system responsibilities to code entities.

### Diagram: System-to-Code Entity Mapping

```mermaid
classDiagram
    class "WrappedVulkan" {
        +InitPostVSBuffers()
        +FetchVSOutput()
        +FetchTessGSOutput()
    }
    class "VulkanReplay" {
        +InitPostVSBuffers()
        +GetPostVSData()
    }
    class "SPIRVEditor" {
        +Parse()
        +Prepare()
        +AddOperation()
        +AddBufferVariable()
    }
    class "SPIRVReflector" {
        +Parse()
        +MakeReflection()
    }
    class "PostVSData" {
        +numIndices
        +vertexData
        +indices
        +hasPosOut
    }

    "WrappedVulkan" --> "VulkanReplay" : "owns"
    "VulkanReplay" --> "SPIRVEditor" : "modifies shaders"
    "VulkanReplay" --> "SPIRVReflector" : "analyzes shaders"
    "VulkanReplay" --> "PostVSData" : "populates"
```

Sources: [renderdoc/driver/vulkan/vk_postvs.cpp](), [renderdoc/driver/shaders/spirv/spirv_editor.h](), [renderdoc/driver/shaders/spirv/spirv_reflect.h]()

### Component Roles

| Component         | Code Entity / File                                      | Responsibility                                                                 |
|-------------------|--------------------------------------------------------|-------------------------------------------------------------------------------|
| SPIR-V Editor     | `SPIRVEditor` ([renderdoc/driver/shaders/spirv/spirv_editor.cpp]()) | Manipulates SPIR-V bytecode, injects buffer writes, rewrites execution model. |
| SPIR-V Reflector  | `SPIRVReflector` ([renderdoc/driver/shaders/spirv/spirv_reflect.cpp]()) | Analyzes shader structure, IO variables, and built-ins.                       |
| Buffer Management | `VulkanReplay::InitPostVSBuffers`, `VulkanReplay::GetPostVSData` ([renderdoc/driver/vulkan/vk_postvs.cpp]()) | Allocates, manages, and reads back Vulkan buffers for output capture.          |
| Patching System   | `VulkanReplay`, `SPIRVEditor` ([renderdoc/driver/vulkan/vk_postvs.cpp](), [renderdoc/driver/shaders/spirv/spirv_editor.cpp]()) | Transforms shaders for each stage and draw type.                               |

Sources: [renderdoc/driver/vulkan/vk_postvs.cpp](), [renderdoc/driver/shaders/spirv/spirv_editor.cpp](), [renderdoc/driver/shaders/spirv/spirv_reflect.cpp]()


## Data Flow and Buffer Structure

The shader feedback system uses Vulkan storage buffers to capture outputs from instrumented shaders. The buffer structure is designed to match the output signature of the original shader stage.

### Diagram: Buffer Capture and Flow

```mermaid
flowchart TD
    "VS"["Vertex Shader"] -->|"Instrumented"| "VS_Capture"["VS Output Capture (buffer write)"]
    "VS_Capture" --> "VS_Buffer"["VS Output Buffer"]
    "GS"["Geometry Shader"] -->|"Instrumented"| "GS_Capture"["GS Output Capture"]
    "GS_Capture" --> "GS_Buffer"["GS Output Buffer"]
    "TS"["Tessellation Shader"] -->|"Instrumented"| "TS_Capture"["TS Output Capture"]
    "TS_Capture" --> "TS_Buffer"["TS Output Buffer"]
    "VS_Buffer" --> "UI"["UI"]
    "GS_Buffer" --> "UI"
    "TS_Buffer" --> "UI"
```

### Buffer Types

- **Vertex Output Buffer**: Contains per-vertex attributes, structured to match the shader outputs. Indexed by vertex or invocation ID.
- **Index Buffer**: For indexed draws, maps draw indices to vertex data for primitive reconstruction.
- **Metadata Buffer**: Stores stride, format, and attribute mapping information for correct interpretation.

Sources: [renderdoc/driver/vulkan/vk_postvs.cpp]()


## Buffer Structure and Memory Management

Shader output data is captured in storage buffers (SSBOs) with a structure that matches the shader's output interface. Proper alignment and memory management are required for correct and efficient capture.

### Diagram: Output Buffer Structure

```mermaid
graph TD
    "SSBO"["Storage Buffer (SSBO)"] --> "VertexStruct"["Vertex Structure"]
    "VertexStruct" --> "RuntimeArray"["Runtime Array"]
    "RuntimeArray" -->|"per-vertex"| "AttrA"["Attribute A"]
    "RuntimeArray" -->|"per-vertex"| "AttrB"["Attribute B"]
    "RuntimeArray" -->|"per-vertex"| "AttrC"["Attribute C"]
```

- **Vertex Output Buffer**: SSBO with a struct containing all output attributes, aligned for each type.
- **Index Buffer**: For indexed draws, stores index mapping.
- **Workgroup Optimization**: Compute shader workgroup sizes and buffer layouts are chosen for efficient memory access.

Sources: [renderdoc/driver/vulkan/vk_postvs.cpp]()


## Transform Feedback (XFB) Integration

On platforms supporting Vulkan transform feedback (XFB), RenderDoc can use native XFB to capture vertex shader outputs, as an alternative to shader patching.

### Diagram: XFB Data Capture Flow

```mermaid
flowchart TD
    "OriginalShader"["Original Shader"] --> "AddXFB"["Add XFB Annotations"]
    "AddXFB" --> "PatchedShader"["XFB-Enabled Shader"]
    "PatchedShader" --> "Execute"["Execute Shader"]
    "Execute" --> "XFBBuffers"["XFB Buffers"]
    "Execute" --> "XFBQuery"["XFB Query"]
    "XFBBuffers" --> "Readback"["Read Buffer Data"]
    "XFBQuery" -->|"counts"| "Readback"
```

- XFB annotations are added to shader outputs.
- XFB buffers and queries are set up for capture.
- Data is read back after execution.

Sources: [renderdoc/driver/shaders/spirv/spirv_reflect.cpp]()


## Implementation Considerations

The shader feedback system must address several technical challenges:

- **Stage-Specific Output Handling**: Different shader stages (VS, GS, TES) have different output semantics and data layouts.
- **Multiview and Instancing**: Properly captures data for multiview rendering and instanced draws.
- **Type and Format Conversion**: Handles conversion between shader types (e.g., float, int, half) and buffer storage formats.
- **Memory Alignment and Packing**: Ensures correct struct packing and alignment for all output attributes.
- **Hardware and Driver Variability**: Adapts to differences in Vulkan driver behavior and hardware capabilities.

Sources: [renderdoc/driver/vulkan/vk_postvs.cpp]()


## Integration with RenderDoc UI

Captured shader feedback data is exposed in the RenderDoc UI for inspection and debugging:

- **Mesh Viewer**: Displays captured vertex data as a mesh, with per-vertex attributes.
- **Buffer Viewer**: Shows raw buffer contents, formatted according to the captured structure.
- **Attribute Mapping**: Maps SPIR-V built-ins and user variables to UI columns.
- **Shader Debugging**: Links captured outputs to shader debugging sessions for correlation.

Sources: [renderdoc/driver/vulkan/vk_postvs.cpp](), [renderdoc/driver/shaders/spirv/spirv_reflect.cpp]()


## Conclusion

The Vulkan Shader Feedback system provides crucial debugging capabilities for Vulkan applications, enabling developers to inspect shader outputs that would otherwise be inaccessible. Through sophisticated SPIR-V transformation and buffer management, it extracts and presents shader data in a format that helps identify rendering issues and understand the graphics pipeline behavior.

---

