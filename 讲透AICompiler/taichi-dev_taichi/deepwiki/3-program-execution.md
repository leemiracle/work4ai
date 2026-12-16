<!-- source: DeepWiki mcp.deepwiki.com · repo taichi-dev/taichi · page 3 Program Execution · fetched 2026-11-17 -->

# Program Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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

</details>



This document covers how Taichi programs are initialized, executed, and managed at runtime. It explains the core execution context provided by the `Program` class, backend selection, and the coordination between compilation and runtime execution systems.

For details about the lifecycle of specific program components, see [Program and Kernel Lifecycle](#3.1). For information about memory allocation and data management during execution, see [Memory Management](#3.2).

## Overview

Taichi program execution is orchestrated by the `Program` class, which serves as the central execution context. The `Program` manages backend selection, kernel compilation, SNode tree materialization, and runtime coordination across different compute targets.

```mermaid
graph TB
    subgraph "User Interface"
        Python["Python Frontend<br/>ti.init(), @ti.kernel"]
    end
    
    subgraph "Program Context"
        Program["Program<br/>Central execution context"]
        CompileConfig["CompileConfig<br/>Backend selection & options"]
    end
    
    subgraph "Backend Abstraction"
        ProgramImpl["ProgramImpl<br/>Backend interface"]
        LlvmProgram["LlvmProgramImpl<br/>LLVM backends"]
        GfxProgram["GfxProgramImpl<br/>Graphics API backends"]
    end
    
    subgraph "Execution Services"
        KernelCompMgr["KernelCompilationManager<br/>Compilation coordination"]
        KernelLauncher["KernelLauncher<br/>Execution coordination"]
        Runtime["Backend Runtime<br/>Device management"]
    end
    
    Python --> Program
    Program --> CompileConfig
    Program --> ProgramImpl
    
    ProgramImpl --> LlvmProgram
    ProgramImpl --> GfxProgram
    
    LlvmProgram --> KernelCompMgr
    LlvmProgram --> KernelLauncher
    GfxProgram --> KernelCompMgr
    GfxProgram --> KernelLauncher
    
    KernelCompMgr --> Runtime
    KernelLauncher --> Runtime
```

Sources: [taichi/program/program.h:49-350](), [taichi/program/program_impl.h:28-184]()

## Program Initialization

The `Program` class initializes based on the desired architecture, automatically selecting and configuring the appropriate backend implementation.

```mermaid
graph LR
    subgraph "Program Constructor"
        ArchSelect["Architecture Selection<br/>desired_arch parameter"]
        ConfigSetup["CompileConfig Setup<br/>config.fit()"]
        BackendInit["Backend Initialization<br/>program_impl_ creation"]
    end
    
    subgraph "Backend Selection Logic"
        LLVM_Check{"arch_uses_llvm()?"}
        Metal_Check{"arch == Arch::metal?"}
        Vulkan_Check{"arch == Arch::vulkan?"}
        Other_Check{"Other graphics APIs"}
    end
    
    subgraph "Backend Implementations"
        LlvmProgramImpl["LlvmProgramImpl<br/>CPU, CUDA, AMDGPU, DX12"]
        MetalProgramImpl["MetalProgramImpl<br/>Metal backend"]
        VulkanProgramImpl["VulkanProgramImpl<br/>Vulkan backend"]
        OpenGLProgramImpl["OpenglProgramImpl<br/>OpenGL/GLES backend"]
    end
    
    ArchSelect --> ConfigSetup
    ConfigSetup --> BackendInit
    BackendInit --> LLVM_Check
    
    LLVM_Check -->|Yes| LlvmProgramImpl
    LLVM_Check -->|No| Metal_Check
    Metal_Check -->|Yes| MetalProgramImpl
    Metal_Check -->|No| Vulkan_Check
    Vulkan_Check -->|Yes| VulkanProgramImpl
    Vulkan_Check -->|No| Other_Check
    Other_Check --> OpenGLProgramImpl
```

Sources: [taichi/program/program.cpp:53-161](), [taichi/program/program.cpp:80-133]()

## Backend Architecture

The program execution system uses a polymorphic backend architecture where `ProgramImpl` defines the interface and backend-specific implementations handle execution details.

| Backend Type | Implementation Class | Supported Architectures | Key Features |
|--------------|---------------------|------------------------|--------------|
| LLVM-based | `LlvmProgramImpl` | CPU, CUDA, AMDGPU, DX12 | Native code generation, LLVM optimization |
| Graphics API | `GfxProgramImpl` | Vulkan, OpenGL, Metal, DX11 | SPIR-V compilation, graphics pipeline |

```mermaid
graph TB
    subgraph "ProgramImpl Interface"
        MaterializeRuntime["materialize_runtime()<br/>Initialize backend runtime"]
        CompileSNodeTree["compile_snode_tree_types()<br/>Compile data structures"]
        MaterializeSNodeTree["materialize_snode_tree()<br/>Allocate runtime memory"]
        MakeKernelCompiler["make_kernel_compiler()<br/>Create compilation pipeline"]
        MakeKernelLauncher["make_kernel_launcher()<br/>Create execution pipeline"]
    end
    
    subgraph "LlvmProgramImpl"
        LlvmRuntime["LlvmRuntimeExecutor<br/>LLVM execution engine"]
        LlvmContext["TaichiLLVMContext<br/>LLVM compilation context"]
        LlvmCompiler["llvm::KernelCompiler<br/>LLVM code generation"]
    end
    
    subgraph "GfxProgramImpl"
        GfxRuntime["gfx::GfxRuntime<br/>Graphics API runtime"]
        SNodeTreeMgr["gfx::SNodeTreeManager<br/>Data structure management"]
        SpirvCompiler["spirv::KernelCompiler<br/>SPIR-V code generation"]
    end
    
    MaterializeRuntime --> LlvmRuntime
    MaterializeRuntime --> GfxRuntime
    
    CompileSNodeTree --> LlvmContext
    CompileSNodeTree --> SNodeTreeMgr
    
    MakeKernelCompiler --> LlvmCompiler
    MakeKernelCompiler --> SpirvCompiler
```

Sources: [taichi/program/program_impl.h:28-184](), [taichi/runtime/program_impls/llvm/llvm_program.h:37-281](), [taichi/runtime/program_impls/gfx/gfx_program.h:9-96]()

## Kernel Compilation and Execution Flow

Program execution involves a multi-stage process from kernel definition to execution on the target device.

```mermaid
graph TD
    subgraph "Kernel Definition"
        UserKernel["@ti.kernel<br/>User-defined function"]
        KernelClass["Kernel class<br/>Callable representation"]
    end
    
    subgraph "Compilation Pipeline"
        CompileKernel["Program::compile_kernel()<br/>Trigger compilation"]
        KernelCompMgr["KernelCompilationManager<br/>load_or_compile()"]
        CompiledData["CompiledKernelData<br/>Backend-specific artifact"]
    end
    
    subgraph "Execution Pipeline"
        LaunchContext["LaunchContextBuilder<br/>Argument preparation"]
        LaunchKernel["Program::launch_kernel()<br/>Trigger execution"]
        KernelLauncher["KernelLauncher<br/>Device execution"]
    end
    
    subgraph "Backend Runtime"
        Device["Device<br/>Compute/Graphics device"]
        CommandList["CommandList<br/>GPU commands"]
    end
    
    UserKernel --> KernelClass
    KernelClass --> CompileKernel
    CompileKernel --> KernelCompMgr
    KernelCompMgr --> CompiledData
    
    CompiledData --> LaunchContext
    LaunchContext --> LaunchKernel
    LaunchKernel --> KernelLauncher
    KernelLauncher --> Device
    Device --> CommandList
```

Sources: [taichi/program/program.cpp:178-196](), [taichi/program/kernel.h:17-66](), [taichi/program/program_impl.h:166-183]()

## Runtime Materialization

Before kernels can execute, the program must materialize its runtime environment, which includes allocating result buffers and initializing backend-specific resources.

```mermaid
graph LR
    subgraph "Runtime Initialization"
        MaterializeCall["Program::materialize_runtime()"]
        ProgramImplCall["program_impl_->materialize_runtime()"]
    end
    
    subgraph "Backend-Specific Setup"
        ResultBuffer["result_buffer allocation<br/>For runtime queries"]
        Profiler["KernelProfilerBase setup<br/>Performance monitoring"]
        DeviceInit["Device initialization<br/>Compute/Graphics context"]
    end
    
    subgraph "Data Structure Setup"
        SNodeTrees["SNode tree materialization<br/>Field memory allocation"]
        TypeCompilation["Type compilation<br/>Backend-specific layouts"]
    end
    
    MaterializeCall --> ProgramImplCall
    ProgramImplCall --> ResultBuffer
    ProgramImplCall --> Profiler
    ProgramImplCall --> DeviceInit
    
    DeviceInit --> SNodeTrees
    DeviceInit --> TypeCompilation
```

Sources: [taichi/program/program.cpp:198-200](), [taichi/program/program_impl.h:41-42]()

## Program Lifecycle Management

The `Program` class manages its entire lifecycle from initialization to finalization, ensuring proper resource cleanup.

| Phase | Operations | Key Methods |
|-------|------------|-------------|
| Initialization | Backend selection, device setup | `Program::Program()` |
| Runtime Setup | Memory allocation, type compilation | `materialize_runtime()` |
| Execution | Kernel compilation and launching | `compile_kernel()`, `launch_kernel()` |
| Synchronization | Device synchronization, result fetching | `synchronize()`, `fetch_result()` |
| Finalization | Resource cleanup, cache dumping | `finalize()` |

```mermaid
graph TD
    subgraph "Program Lifecycle"
        Init["Program Construction<br/>Backend initialization"]
        Runtime["Runtime Materialization<br/>Device and memory setup"]
        Execute["Execution Phase<br/>Kernel compilation & launch"]
        Sync["Synchronization<br/>Device sync & result fetch"]
        Finalize["Finalization<br/>Resource cleanup"]
    end
    
    subgraph "State Management"
        InstanceCounter["num_instances_<br/>Global instance tracking"]
        FinalizedFlag["finalized_<br/>Cleanup state"]
        CompilationTime["total_compilation_time_<br/>Performance tracking"]
    end
    
    Init --> Runtime
    Runtime --> Execute
    Execute --> Sync
    Sync --> Execute
    Execute --> Finalize
    
    Init --> InstanceCounter
    Finalize --> FinalizedFlag
    Execute --> CompilationTime
```

Sources: [taichi/program/program.cpp:334-357](), [taichi/program/program.h:342-344]()

---

