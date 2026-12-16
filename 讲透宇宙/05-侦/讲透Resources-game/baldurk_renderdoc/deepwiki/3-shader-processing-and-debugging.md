<!-- source: DeepWiki mcp.deepwiki.com · repo baldurk/renderdoc · page 3 Shader Processing and Debugging · fetched 2026-11-16 -->

# Shader Processing and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderdoc/driver/d3d11/d3d11_shaderdebug.cpp](renderdoc/driver/d3d11/d3d11_shaderdebug.cpp)
- [renderdoc/driver/d3d12/d3d12_dxil_debug.cpp](renderdoc/driver/d3d12/d3d12_dxil_debug.cpp)
- [renderdoc/driver/d3d12/d3d12_dxil_debug.h](renderdoc/driver/d3d12/d3d12_dxil_debug.h)
- [renderdoc/driver/d3d12/d3d12_shader_feedback.cpp](renderdoc/driver/d3d12/d3d12_shader_feedback.cpp)
- [renderdoc/driver/d3d12/d3d12_shaderdebug.cpp](renderdoc/driver/d3d12/d3d12_shaderdebug.cpp)
- [renderdoc/driver/d3d12/d3d12_shaderdebug.h](renderdoc/driver/d3d12/d3d12_shaderdebug.h)
- [renderdoc/driver/shaders/dxbc/dx_debug.cpp](renderdoc/driver/shaders/dxbc/dx_debug.cpp)
- [renderdoc/driver/shaders/dxbc/dx_debug.h](renderdoc/driver/shaders/dxbc/dx_debug.h)
- [renderdoc/driver/shaders/dxbc/dxbc_bytecode.cpp](renderdoc/driver/shaders/dxbc/dxbc_bytecode.cpp)
- [renderdoc/driver/shaders/dxbc/dxbc_bytecode.h](renderdoc/driver/shaders/dxbc/dxbc_bytecode.h)
- [renderdoc/driver/shaders/dxbc/dxbc_bytecode_ops.cpp](renderdoc/driver/shaders/dxbc/dxbc_bytecode_ops.cpp)
- [renderdoc/driver/shaders/dxbc/dxbc_bytecode_ops.h](renderdoc/driver/shaders/dxbc/dxbc_bytecode_ops.h)
- [renderdoc/driver/shaders/dxbc/dxbc_bytecode_vendorext.cpp](renderdoc/driver/shaders/dxbc/dxbc_bytecode_vendorext.cpp)
- [renderdoc/driver/shaders/dxbc/dxbc_debug.cpp](renderdoc/driver/shaders/dxbc/dxbc_debug.cpp)
- [renderdoc/driver/shaders/dxbc/dxbc_debug.h](renderdoc/driver/shaders/dxbc/dxbc_debug.h)
- [renderdoc/driver/shaders/dxbc/dxbc_stringise.cpp](renderdoc/driver/shaders/dxbc/dxbc_stringise.cpp)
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
- [renderdoc/driver/vulkan/vk_overlay.cpp](renderdoc/driver/vulkan/vk_overlay.cpp)
- [renderdoc/driver/vulkan/vk_postvs.cpp](renderdoc/driver/vulkan/vk_postvs.cpp)
- [renderdoc/driver/vulkan/vk_shader_feedback.cpp](renderdoc/driver/vulkan/vk_shader_feedback.cpp)

</details>



RenderDoc provides comprehensive capabilities for analyzing and debugging shaders across multiple graphics APIs. This page offers a high-level overview of the internal architecture for shader processing, reflection, and debugging across the primary shader formats supported: SPIR-V (Vulkan), DXIL (D3D12), and DXBC (D3D11). It outlines the common abstractions and core subsystems before linking to the dedicated child pages for each format and the shader debugging system.

For details on using the shader debugger in the UI, see [Shader Viewer](#5.2).

---

## Shader Bytecode Processing Architecture

RenderDoc supports multiple shader bytecode formats through dedicated parsing, reflection, disassembly, and editing subsystems. Each shader format subsystem parses the binary representation into an internal data structure, extracts metadata via reflection, and can disassemble the code into human-readable assembly.

```mermaid
graph TD
    subgraph "Shader Formats"
        SPIRV["SPIR-V\n(Vulkan)"]
        DXIL["DXIL\n(D3D12)"]
        DXBC["DXBC\n(D3D11)"]
    end

    subgraph "Processing Stages"
        Parse["Bytecode Parsing"]
        Reflect["Reflection"]
        Disasm["Disassembly"]
        Edit["Editing"]
    end

    SPIRV --> |"rdcspv::Processor"| Parse
    DXIL --> |"DXIL::Program"| Parse
    DXBC --> |"DXBCBytecode structures"| Parse
    
    Parse --> Reflect
    Parse --> Disasm
    Parse --> Edit

    Reflect --> Resources["Resource Metadata\n(Inputs/Outputs, Bindings)"]
    Disasm --> SourceView["Assembly Text"]
```

- **SPIR-V** uses `rdcspv` namespace classes (`Processor`, `Reflector`, `Editor`) to parse, analyze, edit, and disassemble SPIR-V binaries primarily used in Vulkan shaders.
- **DXIL** relies on the `DXIL::Program` representation to parse the DXIL bytecode (LLVM bitcode encoded), enabling reflection, editing, and disassembly.
- **DXBC** processes Direct3D Bytecode shaders through legacy DXBC bytecode classes.

The reflection stage extracts inputs, outputs, resource bindings, constant buffer layouts, and execution models, providing uniform metadata for use in the UI and debugging.

Sources:  
- [renderdoc/driver/shaders/spirv/spirv_processor.cpp:20-180]()  
- [renderdoc/driver/shaders/spirv/spirv_reflect.cpp:30-180]()  
- [renderdoc/driver/shaders/spirv/spirv_editor.cpp:50-240]()  
- [renderdoc/driver/shaders/dxil/dxil_bytecode.cpp:152-172]()  
- [renderdoc/driver/shaders/dxil/dxil_reflect.cpp:30-180]()  
- [renderdoc/driver/shaders/dxbc/dxbc_bytecode.cpp:90-180]()  
- [renderdoc/driver/shaders/dxbc/dxbc_debug.cpp:40-120]()

---

## Shader Debugging Architecture Overview

Shader debugging is a core feature of RenderDoc that allows developers to execute shaders instruction-by-instruction, inspect variable values, call stacks, and track resource accesses.

```mermaid
graph TD
    subgraph "Shader Debugging Components"
        UI["Shader Debugger UI"]

        subgraph "Core Debug Infrastructure"
            SPIRVDebug["rdcspv::Debugger\n(SPIR-V Debugger)"]
            DXILDebug["DXILDebug::Debugger\n(DXIL Debugger)"]
            DXBCDebug["DXBCDebug::Debugger\n(DXBC Debugger)"]

            ThreadState["ThreadState (Tracks per-thread execution state)"]
            GlobalState["GlobalState (Shared resources & bindings)"]
            DebugAPI["DebugAPIWrapper Interface"]
        end

        subgraph "API-Specific Debug Wrappers"
            VKWrapper["VulkanAPIWrapper"]
            D3D12Wrapper["D3D12ShaderDebug"]
            D3D11Wrapper["D3D11DebugAPIWrapper"]
        end

        subgraph "Resources"
            Buffers["Buffers"]
            Textures["Textures"]
            CBs["Constant Buffers"]
            ShaderMemory["Shader Memory"]
        end
    end

    UI --> SPIRVDebug
    UI --> DXILDebug
    UI --> DXBCDebug

    SPIRVDebug --> ThreadState
    SPIRVDebug --> GlobalState
    SPIRVDebug --> DebugAPI

    DXILDebug --> ThreadState
    DXILDebug --> GlobalState
    DXILDebug --> DebugAPI

    DXBCDebug --> ThreadState
    DXBCDebug --> GlobalState
    DXBCDebug --> DebugAPI

    DebugAPI --> VKWrapper
    DebugAPI --> D3D12Wrapper
    DebugAPI --> D3D11Wrapper

    VKWrapper --> Buffers
    VKWrapper --> Textures
    VKWrapper --> CBs
    VKWrapper --> ShaderMemory

    D3D12Wrapper --> Buffers
    D3D12Wrapper --> Textures
    D3D12Wrapper --> CBs
    D3D12Wrapper --> ShaderMemory

    D3D11Wrapper --> Buffers
    D3D11Wrapper --> Textures
    D3D11Wrapper --> CBs
    D3D11Wrapper --> ShaderMemory
```

Key components:

- **Debugger (per format)** manages shader execution simulation.
- **ThreadState** maintains state and variable values per shader invocation/thread.
- **GlobalState** keeps shared resources, inputs, outputs.
- **DebugAPIWrapper Interface** abstracts interaction with the underlying graphics API resources to read/write buffers, textures, and obtain thread-specific info.
- API-specific wrappers implement DebugAPIWrapper for Vulkan, D3D12/DXIL, and D3D11/DXBC.

Sources:  
- [renderdoc/driver/shaders/spirv/spirv_debug.h:60-120]()  
- [renderdoc/driver/shaders/dxil/dxil_debug.h:30-180]()  
- [renderdoc/driver/d3d12/d3d12_shaderdebug.cpp:25-130]()  
- [renderdoc/driver/d3d11/d3d11_shaderdebug.cpp:40-90]()

---

## Format-Specific Shader Debugging Implementations

### SPIR-V Debugging (Vulkan)

The Vulkan SPIR-V debugger is implemented by `rdcspv::Debugger`, which interprets SPIR-V instructions in the context of a single shader thread. It tracks variable states, control flow, and resource accesses, providing stepping and breakpoint support.

```mermaid
flowchart TD
    SPIRVFile["SPIR-V Bytecode"]
    SPIRVProcessor["rdcspv::Processor"]
    SPIRVReflector["rdcspv::Reflector"]
    SPIRVEditor["rdcspv::Editor"]
    SPIRVDebugger["rdcspv::Debugger"]
    ThreadState["ThreadState"]
    VulkanWrapper["VulkanAPIWrapper"]

    SPIRVFile --> SPIRVProcessor
    SPIRVProcessor --> SPIRVReflector
    SPIRVProcessor --> SPIRVEditor
    SPIRVProcessor --> SPIRVDebugger
    SPIRVDebugger --> ThreadState
    SPIRVDebugger --> VulkanWrapper
    VulkanWrapper --> "GPU resources"
```

- Uses glslang integration for GLSL compilation where needed.
- Supports editing SPIR-V bytecode for transformations during replay.
- Debugger supports wave operations and subgroup control flow.
  
Sources:  
- [renderdoc/driver/shaders/spirv/spirv_processor.cpp:45-185]()  
- [renderdoc/driver/shaders/spirv/spirv_debug.cpp:160-320]()  
- [renderdoc/driver/vulkan/vk_shaderdebug.cpp:120-180]()  

For full details, see [SPIR-V Processing](#3.1).

### DXIL Debugging (D3D12)

DXIL debugging is handled by `DXILDebug::Debugger`. It interprets DXIL shaders represented as LLVM bitcode and emulates instruction execution including resource access and control flow.

```mermaid
flowchart TD
    DXILContainer["DXIL Container"]
    DXILProgram["DXIL::Program"]
    LLVMBitcode["LLVM Bitcode"]
    DXILEditor["DXIL::ProgramEditor"]
    DXILDebugger["DXILDebug::Debugger"]
    ThreadState["ThreadState"]
    D3D12Wrapper["D3D12ShaderDebug"]

    DXILContainer --> LLVMBitcode
    LLVMBitcode --> DXILProgram
    DXILProgram --> DXILEditor
    DXILProgram --> DXILDebugger
    DXILDebugger --> ThreadState
    DXILDebugger --> D3D12Wrapper
    D3D12Wrapper --> "D3D12 Resources"
```

- Supports detailed type and debug metadata parsing.
- Implements thread state including call stacks.
- Interacts with D3D12 resources for texture fetches and buffer loads.
- Provides multi-threaded simulation and uses command lists for intrinsic computations.

Sources:  
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp:30-130]()  
- [renderdoc/driver/shaders/dxil/dxil_reflect.cpp:60-140]()  
- [renderdoc/driver/d3d12/d3d12_shaderdebug.cpp:70-140]()

For full details, see [DXIL Processing](#3.2).

### DXBC Debugging (D3D11)

The DXBC debugger supports legacy Direct3D 11 shaders. It interprets DXBC assembly instructions and maintains shader state to enable step-through debugging.

```mermaid
flowchart TD
    DXBCContainer["DXBC Container"]
    DXBCBytecode["DXBC Bytecode"]
    DXBCExecutor["DXBCDebug::Debugger"]
    ThreadState["ThreadState"]
    D3D11Wrapper["D3D11DebugAPIWrapper"]

    DXBCContainer --> DXBCBytecode
    DXBCBytecode --> DXBCExecutor
    DXBCExecutor --> ThreadState
    DXBCExecutor --> D3D11Wrapper
    D3D11Wrapper --> "D3D11 Resources"
```

- Parses legacy shader assembly.
- Supports variable inspection, control flow, and resource tracking.
- Works closely with the D3D11 runtime and resource manager.

Sources:  
- [renderdoc/driver/shaders/dxbc/dxbc_debug.cpp:40-80]()  
- [renderdoc/driver/d3d11/d3d11_shaderdebug.cpp:45-95]()

For full details, see [Shader Debugging](#3.3).

---

## Resource Access and GPU Integration

Shader debugging requires reading and writing GPU resources such as buffers, textures, and constant buffers. This is abstracted by the `DebugAPIWrapper` interface, implemented by API-specific wrappers for Vulkan, D3D12, and D3D11.

```mermaid
classDiagram
    class DebugAPIWrapper {
        <<interface>>
        +AddDebugMessage()
        +GetShaderID()
        +GetBufferLength()
        +ReadBufferValue()
        +WriteBufferValue()
        +ReadAddress()
        +WriteAddress()
        +ReadTexel()
        +WriteTexel()
        +FillInputValue()
        +GetThreadProperty()
        +CalculateSampleGather()
        +CalculateMathOp()
    }

    class VulkanAPIWrapper {
        -m_DebugData
        -m_Creation
        -m_EventID
        -m_ShaderID
        -m_Access
        -m_Descriptors
        -m_SamplerDescriptors
        +ResetReplay()
        +AddDebugMessage()
        +GetShaderID()
        +GetBufferLength()
        +ReadBufferValue()
        +WriteBufferValue()
        +ReadAddress()
        +WriteAddress()
        +ReadTexel()
        +WriteTexel()
        +FillInputValue()
        +GetThreadProperty()
        +CalculateSampleGather()
        +CalculateMathOp()
    }

    class D3D12ShaderDebug {
        +CalculateMathIntrinsic()
        +CalculateSampleGather()
        +SetupShaderDebugData()
        +CreateDebugResources()
    }

    class D3D11DebugAPIWrapper {
        -m_pDevice
        -m_dxbc
        -m_global
        -m_instruction
        +SetCurrentInstruction()
        +AddDebugMessage()
        +GetShaderID()
        +GetBufferLength()
        +ReadBufferValue()
        +WriteBufferValue()
        +ReadAddress()
        +WriteAddress()
        +ReadTexel()
        +WriteTexel()
        +FillInputValue()
        +GetThreadProperty()
        +CalculateSampleGather()
        +CalculateMathOp()
    }

    DebugAPIWrapper <|-- VulkanAPIWrapper
    DebugAPIWrapper <|-- D3D11DebugAPIWrapper
```

These wrappers manage:

- Buffer access (read/write)
- Texture access (texel fetch and store)
- Texture sampling and gather operations on-the-fly
- Complex mathematical operations via dispatched GPU intrinsics

Sources:  
- [renderdoc/driver/vulkan/vk_shaderdebug.cpp:260-510]()  
- [renderdoc/driver/d3d12/d3d12_shaderdebug.cpp:85-165]()  
- [renderdoc/driver/d3d11/d3d11_shaderdebug.cpp:40-95]()

---

## Shader Debugging Features

RenderDoc's shader debugger provides powerful features for analyzing shader execution:

### Execution Control Flow

```mermaid
flowchart LR
    Start["Initialize Debugger"] --> SelectThread["Select Thread/Invocation"]
    SelectThread --> SetBreakpoints["Set Breakpoints"]
    SetBreakpoints --> RunToBreakpoint["Run to Breakpoint or Event"]
    RunToBreakpoint --> InspectState["Inspect Variables & State"]
    InspectState --> StepOptions["Step Options"]
    StepOptions --> StepNext["Step to Next Instruction"]
    StepOptions --> StepIn["Step Into Function"]
    StepOptions --> StepOver["Step Over Function/Branch"]
    StepOptions --> StepOut["Step Out of Function"]
    StepNext --> InspectState
    StepIn --> InspectState
    StepOver --> InspectState
    StepOut --> InspectState
```

- Supports breakpoints and conditional evaluation.
- Allows stepping at fine granularity through instructions and functions.
- Enables running to cursor to quickly reach points of interest.

### Variable Inspection

- Full type system support (scalars, vectors, matrices, structures).
- Displays current values with type information.
- Tracks changes in variables across execution steps.
- Supports pointer and resource dereferencing.

### Resource Access Tracking

- Tracks and visualizes buffer and texture access (reads/writes).
- Computes texture sampling results dynamically.
- Validates resource bounds and detects out-of-range accesses.

### Error and Warning Detection

- Detects NaN or infinity in variables.
- Reports illegal memory access.
- Handles divergent and uninitialized variables with warnings.

Sources:  
- [renderdoc/driver/shaders/spirv/spirv_debug.cpp:560-580]()  
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp:90-130]()  
- [renderdoc/driver/shaders/dxbc/dxbc_debug.cpp:40-75]()

---

## Implementation Details: ThreadState and Variable Management

The core of shader debugging relies on managing per-thread state and global shader context:

```mermaid
classDiagram
    class ThreadState {
        +Debugger debugger
        +GlobalState global
        +Id nextInstruction
        +rdcarray~StackFrame~ callstack
        +rdcarray~ShaderChangeTrack~ variableChanges
        +rdcmap~Id, ShaderVariable~ ids
        +rdcarray~Id~ liveVariables
        +bool dead
        +ShaderDebugState* m_State
        +EnterFunction()
        +StepNext()
        +GetSrc()
        +SetDst()
        +SkipIgnoredInstructions()
        +ProcessScopeChange()
        +Finished()
    }

    class GlobalState {
        +rdcarray~ShaderVariable~ constants
        +rdcarray~rdcpair~Id, ShaderVariable~~ constantBlocks
        +rdcarray~ShaderVariable~ readOnlyResources
        +rdcarray~ShaderVariable~ readWriteResources
        +rdcarray~ShaderVariable~ samplers
        +rdcarray~ShaderVariable~ inputs
        +rdcarray~ShaderVariable~ outputs
    }

    class ShaderVariable {
        +rdcstr name
        +rdcstr typename
        +VarType type
        +uint8_t rows
        +uint8_t columns
        +bool rowMajor
        +rdcarray~ShaderVariable~ members
        +ShaderValue value
    }

    ThreadState --> GlobalState : references
    ThreadState --> ShaderVariable : contains
    GlobalState --> ShaderVariable : contains
```

- **ThreadState** tracks the execution position, local variables, call stack frames, and live variables.
- **GlobalState** holds all shared shader resources visible to threads.
- **ShaderVariable** represents variables with type, layout, and value information.

This abstraction is shared across the SPIR-V, DXIL, and DXBC debugging implementations.

Sources:  
- [renderdoc/driver/shaders/spirv/spirv_debug.h:120-230]()  
- [renderdoc/driver/shaders/dxil/dxil_debug.h:130-290]()

---

## Child Pages

For in-depth coverage of each shader format and the debugging system, please see:

- **[SPIR-V Processing](#3.1)** — Detailed parsing, reflection, editing, and disassembly of SPIR-V shaders, including `rdcspv::Processor`, `rdcspv::Reflector`, and `rdcspv::Editor`.

- **[DXIL Processing](#3.2)** — DXIL shader parsing and reflection using `DXIL::Program`, LLVM bitcode encoding/decoding, program editing, and debug information extraction.

- **[Shader Debugging](#3.3)** — Architecture and implementation of shader debugging for SPIR-V (`rdcspv::Debugger`), DXIL (`DXILDebug::Debugger`), and DXBC, focusing on execution simulation, variable tracking, and GPU resource interactions.

---

## Summary

This section of RenderDoc handles the complex processing and interactive debugging of shader programs foundational to graphics debugging. Through dedicated parsers and debuggers for SPIR-V, DXIL, and DXBC shader formats, RenderDoc provides:

- Accurate shader reflection and resource metadata extraction for UI and debugging usage.
- Human-readable disassembly output for deep code inspection.
- Full-featured debugging with breakpoint and stepping support.
- Integration with GPU resources to faithfully emulate texture and buffer operations during shader execution.

The modular architecture allows seamless extension and maintenance of shader support for evolving graphics APIs.

---

Sources:  
- [renderdoc/driver/shaders/spirv/spirv_debug.cpp](), [renderdoc/driver/shaders/spirv/spirv_reflect.cpp](), [renderdoc/driver/shaders/spirv/spirv_processor.cpp]()  
- [renderdoc/driver/shaders/dxil/dxil_debug.cpp](), [renderdoc/driver/shaders/dxil/dxil_reflect.cpp](), [renderdoc/driver/shaders/dxil/dxil_bytecode.cpp]()  
- [renderdoc/driver/shaders/dxbc/dxbc_debug.cpp](), [renderdoc/driver/d3d12/d3d12_shaderdebug.cpp](), [renderdoc/driver/d3d11/d3d11_shaderdebug.cpp]()  
- [renderdoc/driver/vulkan/vk_shaderdebug.cpp](), [renderdoc/driver/vulkan/vk_shader_feedback.cpp]()

---

