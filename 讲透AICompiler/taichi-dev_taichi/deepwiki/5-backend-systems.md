<!-- source: DeepWiki mcp.deepwiki.com · repo taichi-dev/taichi · page 5 Backend Systems · fetched 2026-11-17 -->

# Backend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [taichi/codegen/amdgpu/codegen_amdgpu.cpp](taichi/codegen/amdgpu/codegen_amdgpu.cpp)
- [taichi/codegen/amdgpu/codegen_amdgpu.h](taichi/codegen/amdgpu/codegen_amdgpu.h)
- [taichi/codegen/codegen.cpp](taichi/codegen/codegen.cpp)
- [taichi/codegen/codegen.h](taichi/codegen/codegen.h)
- [taichi/codegen/cpu/codegen_cpu.cpp](taichi/codegen/cpu/codegen_cpu.cpp)
- [taichi/codegen/cpu/codegen_cpu.h](taichi/codegen/cpu/codegen_cpu.h)
- [taichi/codegen/cuda/codegen_cuda.cpp](taichi/codegen/cuda/codegen_cuda.cpp)
- [taichi/codegen/cuda/codegen_cuda.h](taichi/codegen/cuda/codegen_cuda.h)
- [taichi/codegen/dx12/codegen_dx12.cpp](taichi/codegen/dx12/codegen_dx12.cpp)
- [taichi/codegen/dx12/codegen_dx12.h](taichi/codegen/dx12/codegen_dx12.h)
- [taichi/codegen/llvm/codegen_llvm.cpp](taichi/codegen/llvm/codegen_llvm.cpp)
- [taichi/codegen/llvm/codegen_llvm.h](taichi/codegen/llvm/codegen_llvm.h)
- [taichi/codegen/llvm/codegen_llvm_quant.cpp](taichi/codegen/llvm/codegen_llvm_quant.cpp)
- [taichi/codegen/llvm/llvm_codegen_utils.cpp](taichi/codegen/llvm/llvm_codegen_utils.cpp)
- [taichi/codegen/llvm/llvm_codegen_utils.h](taichi/codegen/llvm/llvm_codegen_utils.h)
- [taichi/program/kernel.cpp](taichi/program/kernel.cpp)
- [taichi/program/kernel.h](taichi/program/kernel.h)
- [taichi/program/program.cpp](taichi/program/program.cpp)
- [taichi/program/program.h](taichi/program/program.h)
- [taichi/program/program_impl.h](taichi/program/program_impl.h)
- [taichi/runtime/llvm/llvm_context.cpp](taichi/runtime/llvm/llvm_context.cpp)
- [taichi/runtime/llvm/llvm_context.h](taichi/runtime/llvm/llvm_context.h)
- [taichi/runtime/program_impls/gfx/gfx_program.cpp](taichi/runtime/program_impls/gfx/gfx_program.cpp)
- [taichi/runtime/program_impls/gfx/gfx_program.h](taichi/runtime/program_impls/gfx/gfx_program.h)
- [taichi/runtime/program_impls/llvm/llvm_program.h](taichi/runtime/program_impls/llvm/llvm_program.h)
- [tests/cpp/llvm/is_same_type_test.cpp](tests/cpp/llvm/is_same_type_test.cpp)

</details>



This page provides an overview of Taichi's backend systems, which are responsible for code generation, optimization, and execution on various hardware targets. Taichi supports multiple backends including CPU, CUDA, Metal, OpenGL, Vulkan, DirectX 11/12, and AMDGPU, enabling cross-platform portability of Taichi programs.

For information about the overall compilation pipeline, see [Compilation Pipeline](#4).

## Backend Architecture Overview

Taichi's backend architecture is designed around a common LLVM-based infrastructure with specialized implementations for different hardware targets. Most backends leverage LLVM for code generation and optimization.

```mermaid
flowchart TD
    User["User Taichi Program"] --> PythonFrontend["Python Frontend"]
    PythonFrontend --> IRGen["Taichi IR Generation"]
    IRGen --> Transformer["IR Transformation"]
    Transformer --> CodeGen["Code Generation"]
    
    CodeGen --> LLVM["LLVM Infrastructure"]
    
    LLVM --> CPU["CPU Backend"]
    LLVM --> CUDA["CUDA Backend"]
    LLVM --> AMDGPU["AMDGPU Backend"]
    LLVM --> DX12["DirectX 12 Backend"]
    
    CodeGen --> SPIRV["SPIRV Codegen"]
    
    SPIRV --> Metal["Metal Backend"]
    SPIRV --> OpenGL["OpenGL Backend"]
    SPIRV --> Vulkan["Vulkan Backend"]
    SPIRV --> DX11["DirectX 11 Backend"]
    
    CPU --> NativeExecution["Native CPU Execution"]
    CUDA --> NvidiaGPU["NVIDIA GPU Execution"]
    AMDGPU --> AMDGPU_Exec["AMD GPU Execution"]
    DX12 --> DX12_Exec["DirectX 12 Execution"]
    
    Metal --> Apple["Apple GPU Execution"]
    OpenGL --> GL_Exec["OpenGL Execution"]
    Vulkan --> VK_Exec["Vulkan Execution"]
    DX11 --> DX11_Exec["DirectX 11 Execution"]
```

Sources: [taichi/codegen/codegen.cpp:37-74](), [taichi/program/program.cpp:53-133]()

## Backend Configuration

Backends in Taichi are configured during the build process using CMake options. Each backend can be enabled or disabled independently.

```mermaid
graph TD
    subgraph "Backend Configuration"
        TI_WITH_LLVM["TI_WITH_LLVM (Base LLVM system)"]
        TI_WITH_CUDA["TI_WITH_CUDA (NVIDIA GPUs)"]
        TI_WITH_METAL["TI_WITH_METAL (Apple GPUs)"]
        TI_WITH_OPENGL["TI_WITH_OPENGL (OpenGL)"]
        TI_WITH_VULKAN["TI_WITH_VULKAN (Vulkan)"]
        TI_WITH_DX11["TI_WITH_DX11 (DirectX 11)"]
        TI_WITH_DX12["TI_WITH_DX12 (DirectX 12)"]
        TI_WITH_AMDGPU["TI_WITH_AMDGPU (AMD GPUs)"]
    end
    
    TI_WITH_LLVM --> LLVM_ENABLED
    
    LLVM_ENABLED --> |"Enabled"| LLVM_BACKENDS
    LLVM_ENABLED --> |"Disabled"| NO_LLVM["No LLVM-based backends"]
    
    LLVM_BACKENDS --> TI_WITH_CUDA
    LLVM_BACKENDS --> TI_WITH_DX12
    LLVM_BACKENDS --> TI_WITH_AMDGPU
    
    TI_WITH_METAL --> |"Only on macOS"| METAL_BACKEND
    TI_WITH_OPENGL --> OPENGL_BACKEND
    TI_WITH_VULKAN --> VULKAN_BACKEND
    TI_WITH_DX11 --> DX11_BACKEND
```

The following table shows backend compatibility across platforms:

| Backend | Windows | macOS | Linux | Android | iOS |
|---------|---------|-------|-------|---------|-----|
| CPU     | ✅      | ✅    | ✅    | ✅      | ✅  |
| CUDA    | ✅      | ❌    | ✅    | ✅      | ❌  |
| Metal   | ❌      | ✅    | ❌    | ❌      | ✅  |
| OpenGL  | ✅      | ❌    | ✅    | ✅      | ❌  |
| Vulkan  | ✅      | ✅*   | ✅    | ✅      | ✅* |
| DX11    | ✅      | ❌    | ❌    | ❌      | ❌  |
| DX12    | ✅      | ❌    | ❌    | ❌      | ❌  |
| AMDGPU  | ✅      | ❌    | ✅    | ❌      | ❌  |

*: Through MoltenVK

Sources: [cmake/TaichiCore.cmake:1-76](), [README.md:45-64]()

## LLVM Backend Infrastructure

The LLVM backend infrastructure serves as the foundation for most Taichi backends. It provides a common set of utilities for converting Taichi IR to LLVM IR, which can then be further transformed into target-specific code.

```mermaid
classDiagram
    class KernelCodeGen {
        +compile_task()
        +compile_kernel_to_module()
        +optimize_module()
    }
    
    class TaskCodeGenLLVM {
        +run_compilation()
        +emit_to_module()
        +visit(IRNode*)
        #create_offload_range_for()*
        #create_offload_mesh_for()*
    }
    
    class TaskCodeGenCPU {
        +create_offload_range_for()
        +create_offload_mesh_for()
    }
    
    class TaskCodeGenCUDA {
        +create_offload_range_for()
        +create_print()
        +emit_extra_unary()
    }
    
    class TaskCodeGenAMDGPU {
        +create_offload_range_for()
        +emit_extra_unary()
    }
    
    class TaskCodeGenDX12 {
        +create_offload_range_for()
        +create_offload_mesh_for()
    }
    
    KernelCodeGen <|-- KernelCodeGenCPU
    KernelCodeGen <|-- KernelCodeGenCUDA
    KernelCodeGen <|-- KernelCodeGenDX12
    KernelCodeGen <|-- KernelCodeGenAMDGPU
    
    TaskCodeGenLLVM <|-- TaskCodeGenCPU
    TaskCodeGenLLVM <|-- TaskCodeGenCUDA
    TaskCodeGenLLVM <|-- TaskCodeGenAMDGPU
    TaskCodeGenLLVM <|-- TaskCodeGenDX12
```

The `TaskCodeGenLLVM` class is the base class for LLVM-based backend implementations. It handles:

1. Translation of Taichi IR nodes to LLVM IR
2. Generation of kernels and functions
3. Common optimization passes
4. Memory management and allocation
5. Runtime function binding

Backend-specific subclasses override methods to provide specialized functionality for different hardware targets.

Sources: [taichi/codegen/llvm/codegen_llvm.h:32-437](), [taichi/codegen/codegen.h:15-37]()

## Program and Backend Implementation

Taichi's backend system is built around the `Program` class and its backend-specific implementations. The `Program` class serves as the main interface for kernel compilation and execution, while the actual implementation details are delegated to backend-specific `ProgramImpl` classes.

```mermaid
classDiagram
    class Program {
        +compile_kernel()
        +launch_kernel()
        +materialize_runtime()
        +synchronize()
        +flush()
        -ProgramImpl* program_impl_
    }
    
    class ProgramImpl {
        +materialize_runtime()*
        +compile_snode_tree_types()*
        +materialize_snode_tree()*
        +destroy_snode_tree()*
        +synchronize()*
        +flush()
        +make_aot_module_builder()*
        #make_kernel_compiler()*
        #make_kernel_launcher()*
    }
    
    class LlvmProgramImpl {
        +materialize_runtime()
        +compile_snode_tree_types()
        +materialize_snode_tree()
        +destroy_snode_tree()
        +synchronize()
        +make_aot_module_builder()
        -LlvmRuntimeExecutor* runtime_exec_
    }
    
    class GfxProgramImpl {
        +compile_snode_tree_types()
        +materialize_snode_tree()
        +destroy_snode_tree()
        +synchronize()
        +make_aot_module_builder()
        -GfxRuntime* runtime_
    }
    
    Program o-- ProgramImpl
    ProgramImpl <|-- LlvmProgramImpl
    ProgramImpl <|-- GfxProgramImpl
```

The `Program` class delegates most operations to its `program_impl_` member, which is an instance of a backend-specific implementation of `ProgramImpl`. This design allows for a clean separation between the common interface and backend-specific details.

Sources: [taichi/program/program.h:49-350](), [taichi/program/program_impl.h:28-184](), [taichi/runtime/program_impls/llvm/llvm_program.h:37-284](), [taichi/runtime/program_impls/gfx/gfx_program.h:9-96]()

## Compilation Flow

The compilation flow in Taichi follows a multi-stage process that transforms Python code into executable code for various backends. The process involves several key components:

```mermaid
flowchart TD
    Kernel["Kernel Definition"] --> KernelCompilation["Kernel Compilation"]
    KernelCompilation --> CompiledKernelData["CompiledKernelData"]
    CompiledKernelData --> KernelLauncher["Kernel Launcher"]
    KernelLauncher --> Execution["Execution on Target Device"]
    
    subgraph "Compilation Process"
        KernelCompilation --> IRTransform["IR Transformation"]
        IRTransform --> CodeGen["Code Generation"]
        CodeGen --> BackendSpecific["Backend-Specific Compilation"]
    end
    
    subgraph "Backend-Specific"
        BackendSpecific --> LLVM["LLVM-based Backends"]
        BackendSpecific --> SPIRV["SPIRV-based Backends"]
        
        LLVM --> CPU["CPU"]
        LLVM --> CUDA["CUDA"]
        LLVM --> AMDGPU["AMDGPU"]
        LLVM --> DX12["DirectX 12"]
        
        SPIRV --> Metal["Metal"]
        SPIRV --> Vulkan["Vulkan"]
        SPIRV --> OpenGL["OpenGL"]
        SPIRV --> DX11["DirectX 11"]
    end
```

The compilation process is managed by the `KernelCompilationManager` which is responsible for compiling kernels and caching the results. The `KernelLauncher` then takes the compiled kernel data and launches it on the target device.

Sources: [taichi/program/program.cpp:178-193](), [taichi/codegen/codegen.cpp:37-102](), [taichi/program/program_impl.h:166-169]()

## LLVM-based Backends

Taichi's LLVM-based backends are implemented through the `LlvmProgramImpl` class, which extends the base `ProgramImpl` class. These backends leverage LLVM for code generation and optimization, targeting different hardware platforms.

```mermaid
flowchart TD
    Program["Program"] --> LlvmProgramImpl["LlvmProgramImpl"]
    LlvmProgramImpl --> LlvmRuntimeExecutor["LlvmRuntimeExecutor"]
    LlvmRuntimeExecutor --> TaichiLLVMContext["TaichiLLVMContext"]
    LlvmRuntimeExecutor --> JITSession["JITSession"]
    
    LlvmProgramImpl --> KernelCompilationManager["KernelCompilationManager"]
    KernelCompilationManager --> KernelCompiler["KernelCompiler"]
    
    LlvmProgramImpl --> KernelLauncher["KernelLauncher"]
    
    subgraph "Backend-Specific Components"
        LlvmRuntimeExecutor --> CPURuntime["CPU Runtime"]
        LlvmRuntimeExecutor --> CUDARuntime["CUDA Runtime"]
        LlvmRuntimeExecutor --> AMDGPURuntime["AMDGPU Runtime"]
        LlvmRuntimeExecutor --> DX12Runtime["DX12 Runtime"]
    end
    
    subgraph "Code Generation"
        KernelCompiler --> TaskCodeGenLLVM["TaskCodeGenLLVM"]
        TaskCodeGenLLVM --> TaskCodeGenCPU["TaskCodeGenCPU"]
        TaskCodeGenLLVM --> TaskCodeGenCUDA["TaskCodeGenCUDA"]
        TaskCodeGenLLVM --> TaskCodeGenAMDGPU["TaskCodeGenAMDGPU"]
        TaskCodeGenLLVM --> TaskCodeGenDX12["TaskCodeGenDX12"]
    end
```

The `LlvmProgramImpl` class manages the lifecycle of LLVM-based backends, including:

1. Compilation of SNode tree types
2. Materialization of SNode trees in runtime
3. Kernel compilation and execution
4. Memory management
5. Device synchronization

Each backend-specific implementation (CPU, CUDA, AMDGPU, DX12) extends the base LLVM infrastructure with target-specific optimizations and runtime components.

Sources: [taichi/runtime/program_impls/llvm/llvm_program.h:37-284](), [taichi/runtime/llvm/llvm_context.h:26-164](), [taichi/codegen/llvm/codegen_llvm.h:32-437]()

## Graphics API-based Backends

In addition to LLVM-based backends, Taichi also supports graphics API-based backends through the `GfxProgramImpl` class. These backends use SPIRV as an intermediate representation and target various graphics APIs.

```mermaid
flowchart TD
    Program["Program"] --> GfxProgramImpl["GfxProgramImpl"]
    GfxProgramImpl --> GfxRuntime["GfxRuntime"]
    GfxProgramImpl --> SNodeTreeManager["SNodeTreeManager"]
    
    GfxProgramImpl --> KernelCompilationManager["KernelCompilationManager"]
    KernelCompilationManager --> SPIRVCompiler["SPIRV Kernel Compiler"]
    
    GfxProgramImpl --> KernelLauncher["GfxKernelLauncher"]
    
    subgraph "Graphics API Backends"
        GfxRuntime --> MetalRuntime["Metal Runtime"]
        GfxRuntime --> VulkanRuntime["Vulkan Runtime"]
        GfxRuntime --> OpenGLRuntime["OpenGL Runtime"]
        GfxRuntime --> DX11Runtime["DirectX 11 Runtime"]
    end
    
    subgraph "Device Abstraction"
        GfxRuntime --> Device["Device"]
        Device --> Stream["Stream"]
        Stream --> CommandList["CommandList"]
    end
```

The graphics API-based backends share a common infrastructure through the `GfxProgramImpl` class, which provides:

1. SPIRV code generation
2. SNode tree management
3. Kernel compilation and execution
4. Device abstraction through the RHI (Rendering Hardware Interface)

Each graphics API backend (Metal, Vulkan, OpenGL, DirectX 11) implements the necessary components to interface with the respective graphics API.

Sources: [taichi/runtime/program_impls/gfx/gfx_program.h:9-96](), [taichi/runtime/program_impls/gfx/gfx_program.cpp:12-83]()

## Kernel Compilation and Execution

Taichi's kernel compilation and execution process is managed by the `KernelCompilationManager` and `KernelLauncher` components, which are part of each backend implementation.

```mermaid
sequenceDiagram
    participant Program
    participant KernelCompilationManager
    participant KernelCompiler
    participant KernelLauncher
    participant Device
    
    Program->>KernelCompilationManager: compile_kernel()
    KernelCompilationManager->>KernelCompilationManager: load_or_compile()
    KernelCompilationManager->>KernelCompiler: compile()
    KernelCompiler-->>KernelCompilationManager: CompiledKernelData
    KernelCompilationManager-->>Program: CompiledKernelData
    
    Program->>KernelLauncher: launch_kernel(CompiledKernelData)
    KernelLauncher->>Device: create_command_list()
    KernelLauncher->>Device: bind_resources()
    KernelLauncher->>Device: dispatch_compute()
    KernelLauncher->>Device: submit_command_list()
    Device-->>KernelLauncher: execution_complete
    KernelLauncher-->>Program: execution_complete
```

The kernel compilation process involves:

1. The `Program` requests kernel compilation from the `KernelCompilationManager`
2. The `KernelCompilationManager` checks if the kernel is already compiled and cached
3. If not, it uses the `KernelCompiler` to compile the kernel
4. The compiled kernel data is returned to the `Program`

The kernel execution process involves:

1. The `Program` requests kernel execution from the `KernelLauncher`
2. The `KernelLauncher` creates a command list on the target device
3. It binds the necessary resources (memory, arguments, etc.)
4. It dispatches the compute operation
5. It submits the command list for execution
6. The execution completes and control returns to the `Program`

Sources: [taichi/program/program.cpp:178-193](), [taichi/program/program_impl.h:166-169](), [taichi/codegen/codegen.cpp:77-102]()

## Conclusion

Taichi's backend systems provide a flexible and powerful foundation for targeting multiple hardware platforms. By abstracting the details of code generation and optimization behind a common interface, Taichi enables portable high-performance computing across CPUs and various GPU architectures.

For more detailed information about specific backends, refer to:
- [CPU/LLVM Backend](#5.1)
- [GPU Backends](#5.2)

---

