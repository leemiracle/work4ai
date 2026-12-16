<!-- source: DeepWiki mcp.deepwiki.com · repo halide/Halide · page 6 Code Generation · fetched 2026-11-17 -->

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AlignLoads.cpp](src/AlignLoads.cpp)
- [src/AlignLoads.h](src/AlignLoads.h)
- [src/CodeGen_ARM.cpp](src/CodeGen_ARM.cpp)
- [src/CodeGen_C.cpp](src/CodeGen_C.cpp)
- [src/CodeGen_C.h](src/CodeGen_C.h)
- [src/CodeGen_D3D12Compute_Dev.cpp](src/CodeGen_D3D12Compute_Dev.cpp)
- [src/CodeGen_D3D12Compute_Dev.h](src/CodeGen_D3D12Compute_Dev.h)
- [src/CodeGen_GPU_Dev.cpp](src/CodeGen_GPU_Dev.cpp)
- [src/CodeGen_GPU_Dev.h](src/CodeGen_GPU_Dev.h)
- [src/CodeGen_Hexagon.cpp](src/CodeGen_Hexagon.cpp)
- [src/CodeGen_Internal.cpp](src/CodeGen_Internal.cpp)
- [src/CodeGen_Internal.h](src/CodeGen_Internal.h)
- [src/CodeGen_LLVM.cpp](src/CodeGen_LLVM.cpp)
- [src/CodeGen_LLVM.h](src/CodeGen_LLVM.h)
- [src/CodeGen_Metal_Dev.cpp](src/CodeGen_Metal_Dev.cpp)
- [src/CodeGen_Metal_Dev.h](src/CodeGen_Metal_Dev.h)
- [src/CodeGen_OpenCL_Dev.cpp](src/CodeGen_OpenCL_Dev.cpp)
- [src/CodeGen_OpenCL_Dev.h](src/CodeGen_OpenCL_Dev.h)
- [src/CodeGen_PTX_Dev.cpp](src/CodeGen_PTX_Dev.cpp)
- [src/CodeGen_PTX_Dev.h](src/CodeGen_PTX_Dev.h)
- [src/CodeGen_Vulkan_Dev.cpp](src/CodeGen_Vulkan_Dev.cpp)
- [src/CodeGen_WebGPU_Dev.cpp](src/CodeGen_WebGPU_Dev.cpp)
- [src/CodeGen_X86.cpp](src/CodeGen_X86.cpp)
- [src/FuseGPUThreadLoops.cpp](src/FuseGPUThreadLoops.cpp)
- [src/HexagonAlignment.h](src/HexagonAlignment.h)
- [src/HexagonOptimize.cpp](src/HexagonOptimize.cpp)
- [src/HexagonOptimize.h](src/HexagonOptimize.h)
- [src/IR.cpp](src/IR.cpp)
- [src/IR.h](src/IR.h)
- [src/IROperator.cpp](src/IROperator.cpp)
- [src/IROperator.h](src/IROperator.h)
- [src/IRPrinter.cpp](src/IRPrinter.cpp)
- [src/IRPrinter.h](src/IRPrinter.h)
- [src/runtime/hvx_128.ll](src/runtime/hvx_128.ll)
- [src/runtime/ptx_dev.ll](src/runtime/ptx_dev.ll)
- [test/correctness/metal_precompiled_shaders.cpp](test/correctness/metal_precompiled_shaders.cpp)
- [test/correctness/vector_shuffle.cpp](test/correctness/vector_shuffle.cpp)

</details>



This page documents Halide's code generation system, which transforms optimized Halide IR into executable code for various target platforms. Code generation is the final phase of the Halide compilation pipeline, after scheduling and optimization passes have been applied to the IR.

For information about IR generation and optimization, see [IR and Optimization](#4).

## Architecture Overview

Halide employs a multi-layered approach to code generation, allowing it to target a diverse range of platforms while sharing common infrastructure.

```mermaid
flowchart TD
    subgraph "Input"
        HalideIR["Halide IR"]
    end

    subgraph "Code Generation Layer"
        CodeGen_LLVM["CodeGen_LLVM"]
        CodeGen_C["CodeGen_C"]
        
        subgraph "LLVM Target-Specific"
            CodeGen_X86["CodeGen_X86"]
            CodeGen_ARM["CodeGen_ARM"]
            CodeGen_Hexagon["CodeGen_Hexagon"]
            CodeGen_RISCV["CodeGen_RISCV"]
            CodeGen_WebAssembly["CodeGen_WebAssembly"]
        end
        
        subgraph "GPU-Specific"
            CodeGen_PTX_Dev["CodeGen_PTX_Dev (CUDA)"]
            CodeGen_OpenCL_Dev["CodeGen_OpenCL_Dev"]
            CodeGen_Metal_Dev["CodeGen_Metal_Dev"]
            CodeGen_D3D12Compute_Dev["CodeGen_D3D12Compute_Dev"]
        end
    end

    subgraph "Output Formats"
        LLVM_IR["LLVM IR"]
        C_Code["C/C++ Code"]
        GPU_Code["GPU Code (CUDA, OpenCL, etc.)"]
    end

    subgraph "Final Output"
        JIT["JIT-Compiled Code"]
        ObjectFiles["Object Files"]
        StaticLib["Static Library"]
        Assembly["Assembly"]
    end

    HalideIR --> CodeGen_LLVM
    HalideIR --> CodeGen_C
    HalideIR --> GPU-Specific

    CodeGen_LLVM --> CodeGen_X86
    CodeGen_LLVM --> CodeGen_ARM
    CodeGen_LLVM --> CodeGen_Hexagon
    CodeGen_LLVM --> CodeGen_RISCV
    CodeGen_LLVM --> CodeGen_WebAssembly

    CodeGen_X86 --> LLVM_IR
    CodeGen_ARM --> LLVM_IR
    CodeGen_Hexagon --> LLVM_IR
    CodeGen_RISCV --> LLVM_IR
    CodeGen_WebAssembly --> LLVM_IR

    CodeGen_C --> C_Code
    GPU-Specific --> GPU_Code

    LLVM_IR --> JIT
    LLVM_IR --> ObjectFiles
    LLVM_IR --> StaticLib
    LLVM_IR --> Assembly
    
    classDef primary fill:#f9f,stroke:#333,stroke-width:1px;
    class CodeGen_LLVM,CodeGen_C,LLVM_IR,ObjectFiles,JIT primary;
```

Sources: [src/CodeGen_LLVM.cpp:38-44](), [src/CodeGen_C.cpp:18-25](), [src/CodeGen_X86.cpp:13-28](), [src/CodeGen_ARM.cpp:21-37](), [src/CodeGen_Hexagon.cpp:21-33](), [src/CodeGen_PTX_Dev.cpp:25-32](), [src/CodeGen_OpenCL_Dev.cpp:21-32](), [src/CodeGen_Metal_Dev.cpp:11-24](), [src/CodeGen_D3D12Compute_Dev.cpp:20-30]()

## LLVM-Based Code Generation

The majority of Halide's code generation flows through the LLVM infrastructure. LLVM provides optimization passes, target-specific code generation, and JIT compilation capabilities.

### The CodeGen_LLVM Base Class

`CodeGen_LLVM` is the abstract base class for all LLVM-based code generators. It implements the `IRVisitor` interface to traverse Halide IR and convert it to LLVM IR.

```mermaid
classDiagram
    IRVisitor <|-- CodeGen_LLVM
    CodeGen_LLVM <|-- CodeGen_Posix
    CodeGen_Posix <|-- CodeGen_X86
    CodeGen_Posix <|-- CodeGen_ARM
    CodeGen_Posix <|-- CodeGen_Hexagon
    CodeGen_Posix <|-- CodeGen_WebAssembly
    CodeGen_Posix <|-- CodeGen_RISCV

    class IRVisitor {
        +visit(Expr)
        +visit(Stmt)
    }
    
    class CodeGen_LLVM {
        -context: llvm::LLVMContext*
        -module: std::unique_ptr<llvm::Module>
        -builder: std::unique_ptr<llvm::IRBuilder>
        -function: llvm::Function*
        +compile(Module): std::unique_ptr<llvm::Module>
        +optimize_module()
        #visit(Add)
        #visit(Sub)
        #visit(Mul)
        #visit(Div)
        #visit(For)
        #visit(If)
        #visit(Store)
        #visit(Load)
    }
    
    class CodeGen_Posix {
        +compile_to_object_file()
        +compile_to_assembly()
        +compile_to_bitcode()
    }
    
    class CodeGen_X86 {
        -mcpu_target(): string
        -mattrs(): string
        +visit(Call)
    }
    
    class CodeGen_ARM {
        -mcpu_target(): string
        -mattrs(): string
        +visit(Call)
    }
```

Sources: [src/CodeGen_LLVM.h:59-90](), [src/CodeGen_X86.cpp:71-107](), [src/CodeGen_ARM.cpp:138-189](), [src/CodeGen_Hexagon.cpp:34-72]()

### Core Compilation Process

The main compilation flow is implemented in the `compile` method of `CodeGen_LLVM`:

```mermaid
flowchart TD
    Module["Halide Module"] --> Init["Initialize Module"]
    Init --> CompileBuf["Compile Buffers"]
    CompileBuf --> DeclFuncs["Declare Functions"]
    DeclFuncs --> CompileFuncs["Compile Functions"]
    CompileFuncs --> VerifyMod["Verify Module"]
    VerifyMod --> OptimizeMod["Optimize Module"]
    OptimizeMod --> ReturnMod["Return LLVM Module"]

    CompileFuncs --> BeginFunc["Begin Function"]
    BeginFunc --> IRvisitor["Visit IR Nodes"]
    IRvisitor --> EndFunc["End Function"]
    EndFunc --> CompileFuncs

    IRvisitor --> Visit_Add["Visit Add"]
    IRvisitor --> Visit_Load["Visit Load"]
    IRvisitor --> Visit_Store["Visit Store"]
    IRvisitor --> Visit_For["Visit For"]
    IRvisitor --> Visit_Call["Visit Call"]
```

Sources: [src/CodeGen_LLVM.cpp:456-602]()

Key methods in the compilation process include:

1. `compile()`: The main entry point that processes a Halide module and returns an LLVM module.
2. `compile_buffer()`: Compiles buffer definitions into global variables.
3. `compile_func()`: Compiles Halide functions into LLVM functions.
4. `visit()` methods: Implement the `IRVisitor` interface to convert each Halide IR node type.
5. `optimize_module()`: Applies LLVM optimization passes to the generated code.

### Target-Specific Code Generation

Halide supports multiple CPU architectures through target-specific code generators that extend the base `CodeGen_LLVM` class:

| Code Generator | Target Architecture | Features |
|----------------|---------------------|----------|
| CodeGen_X86    | x86, x86-64        | SSE, AVX, AVX2, AVX512 |
| CodeGen_ARM    | ARM, AArch64       | NEON, SVE |
| CodeGen_Hexagon| Qualcomm Hexagon DSP | HVX |
| CodeGen_RISCV  | RISC-V             | Vector extensions |
| CodeGen_WebAssembly | WebAssembly   | SIMD |

Each target-specific code generator:
- Overrides methods to utilize architecture-specific instructions
- Implements pattern-matching for intrinsics
- Handles vector operations efficiently

Sources: [src/CodeGen_X86.cpp:113-116](), [src/CodeGen_ARM.cpp:239-241](), [src/CodeGen_Hexagon.cpp:129-142](), [src/CodeGen_RISCV.cpp]()

## GPU Code Generation

GPU code generation follows a different path from CPU code generation, as most GPU platforms require code in specific languages rather than direct machine code.

```mermaid
flowchart TD
    HalideIR["Halide IR"] --> FuseGPULoops["FuseGPUThreadLoops"]
    FuseGPULoops --> CanonicalizeGPU["CanonicalizeGPUVars"]
    
    CanonicalizeGPU --> PTX["CodeGen_PTX_Dev\n(CUDA)"]
    CanonicalizeGPU --> OpenCL["CodeGen_OpenCL_Dev"]
    CanonicalizeGPU --> Metal["CodeGen_Metal_Dev"]
    CanonicalizeGPU --> D3D12["CodeGen_D3D12Compute_Dev"]
    
    PTX --> PTX_Code["PTX Assembly"]
    OpenCL --> OpenCL_Code["OpenCL C Code"]
    Metal --> Metal_Code["Metal Shader Code"]
    D3D12 --> HLSL_Code["HLSL Compute Shader"]
    
    PTX_Code --> NVPTX["NVPTX Backend"]
    OpenCL_Code --> OpenCL_Runtime["OpenCL Runtime Compilation"]
    Metal_Code --> Metal_Runtime["Metal Runtime Compilation"]
    HLSL_Code --> D3D12_Runtime["D3D12 Runtime Compilation"]
    
    NVPTX --> GPU_Execution["GPU Execution"]
    OpenCL_Runtime --> GPU_Execution
    Metal_Runtime --> GPU_Execution
    D3D12_Runtime --> GPU_Execution
```

Sources: [src/FuseGPUThreadLoops.cpp:1-18](), [src/CodeGen_PTX_Dev.cpp:37-106](), [src/CodeGen_OpenCL_Dev.cpp:30-56](), [src/CodeGen_Metal_Dev.cpp:24-26](), [src/CodeGen_D3D12Compute_Dev.cpp:30-56]()

### GPU Compilation Process

The GPU code generation process includes:

1. Pre-processing the IR with `FuseGPUThreadLoops` and `CanonicalizeGPUVars`
2. Translating GPU-specific constructs to the target GPU language
3. Generating host-side code to compile and launch the GPU kernels
4. Implementing memory transfers between host and device

Each GPU backend has its own class that handles the specifics of the target platform:

| Backend | Target | Output | 
|---------|--------|--------|
| CodeGen_PTX_Dev | NVIDIA CUDA | PTX assembly |
| CodeGen_OpenCL_Dev | OpenCL | OpenCL C |
| CodeGen_Metal_Dev | Apple Metal | Metal Shading Language |
| CodeGen_D3D12Compute_Dev | D3D12 Compute | HLSL Compute Shader |

Sources: [src/CodeGen_PTX_Dev.cpp:133-222](), [src/CodeGen_OpenCL_Dev.cpp:112-175]()

## C/C++ Code Generation

In addition to LLVM and GPU backends, Halide can generate C/C++ code through the `CodeGen_C` class. This is useful for:

1. Targets without LLVM support
2. Integration with existing C/C++ codebases
3. Debugging or educational purposes

The `CodeGen_C` class extends `IRPrinter` and converts Halide IR directly to C/C++ code:

```mermaid
classDiagram
    IRPrinter <|-- CodeGen_C
    CodeGen_C <|-- CodeGen_GPU_C
    CodeGen_GPU_C <|-- CodeGen_OpenCL_C
    CodeGen_GPU_C <|-- CodeGen_Metal_C
    CodeGen_GPU_C <|-- CodeGen_D3D12Compute_C
    
    class IRPrinter {
        +print(Expr)
        +print(Stmt)
    }
    
    class CodeGen_C {
        -target: Target
        -out: std::ostream
        +compile(Module)
        +print_type(Type)
        +print_name(string)
        #visit(Add)
        #visit(Mul)
        #visit(For)
        #visit(Load)
        #visit(Store)
    }
    
    class CodeGen_GPU_C {
        #print_gpu_name(string)
        #visit(For)
    }
```

Sources: [src/CodeGen_C.h:27-51](), [src/CodeGen_C.cpp:189-262](), [src/CodeGen_OpenCL_Dev.cpp:59-105]()

### C/C++ Output Types

`CodeGen_C` can generate different types of C/C++ output:

| Output Type | Purpose |
|-------------|---------|
| Header (.h) | Declarations for external code to use |
| Implementation (.c/.cpp) | Function definitions |
| ExternDecl | Minimal declarations for foreign function interfaces |

The C/C++ backend also handles:
- Type conversion between Halide and C/C++ types
- Vector code generation with platform-specific intrinsics
- Memory layout and addressing
- Function argument passing and return values

Sources: [src/CodeGen_C.cpp:264-318](), [src/CodeGen_C.cpp:374-404]()

## JIT Compilation

The JIT (Just-In-Time) compilation system allows Halide to compile and execute code at runtime. This is essential for AOT (Ahead-Of-Time) use cases, autotuning, and interactive development.

```mermaid
flowchart TD
    HalideFunc["Halide Func"] --> LowerPipeline["Lower Pipeline"]
    LowerPipeline --> GenerateLLVM["Generate LLVM IR"]
    GenerateLLVM --> JITCompile["JIT Compile\n(JITModule)"]
    JITCompile --> GetFuncPtr["Get Function Pointers"]
    GetFuncPtr --> Execute["Execute"]
    
    JITCompile --> AllocateBuffer["Allocate Runtime Buffers"]
    AllocateBuffer --> Execute
    
    subgraph JITModule
        CompileModule["Compile Module"]
        AddSymbol["Add Symbol"]
        GetSymbol["Get Symbol"]
        GetCost["Get Symbol Cost"]
    end
    
    JITCompile --> CompileModule
    GetFuncPtr --> GetSymbol
```

Sources: [src/JITModule.cpp:28-48](), [src/JITModule.h](), [src/JITModule.cpp:127-222]()

The `JITModule` class:
1. Manages compiled code and its dependencies
2. Provides symbol lookup for function pointers
3. Handles runtime memory allocation and deallocation
4. Supports multiple architectures including x86, ARM, and WASM

Sources: [src/JITModule.cpp:631-730]()

## Code Generation Output

The final output of code generation depends on the target and usage requirements:

### LLVM Output

LLVM-based code generation can produce:

| Output Type | Description | Use Case |
|-------------|-------------|----------|
| Object Files (.o) | Machine code with relocations | Static linking |
| Static Libraries (.a/.lib) | Collection of object files | Distribution |
| Dynamic Libraries (.so/.dll) | Shared libraries | Runtime loading |
| Assembly (.s) | Human-readable assembly | Debugging, analysis |
| LLVM Bitcode (.bc) | LLVM's intermediate format | Cross-compilation |
| JIT Compiled Code | In-memory executable code | Immediate execution |

Sources: [src/LLVM_Output.cpp:657-734](), [src/CodeGen_LLVM.cpp:584-602]()

### Non-LLVM Output

Non-LLVM code generators produce:

| Backend | Output | Format |
|---------|--------|--------|
| CodeGen_C | C/C++ code | Text files |
| CodeGen_PTX_Dev | PTX assembly | Text files |
| CodeGen_OpenCL_Dev | OpenCL C | Text files |
| CodeGen_Metal_Dev | Metal Shading Language | Text files |
| CodeGen_D3D12Compute_Dev | HLSL | Text files |

## Target-Specific Optimizations

Each code generator implements target-specific optimizations and instruction mappings:

### X86-Specific

- AVX/AVX2/AVX512 vectorization
- SSE intrinsics mapping
- x86 shuffle optimization

Sources: [src/CodeGen_X86.cpp:131-298]()

### ARM-Specific

- NEON and SVE vector instructions
- Advanced SIMD operations
- Fused multiply-add operations

Sources: [src/CodeGen_ARM.cpp:246-284]()

### Hexagon-Specific

- HVX vector operations
- Hexagon intrinsics
- Alignment optimization for vector loads

Sources: [src/CodeGen_Hexagon.cpp:538-582](), [src/HexagonOptimize.cpp:138-206](), [src/AlignLoads.cpp]()

### GPU-Specific

- Thread and block mapping
- Shared memory optimization
- Vectorization for GPU architectures

Sources: [src/FuseGPUThreadLoops.cpp:318-473](), [src/CodeGen_PTX_Dev.cpp:254-290]()

## Summary

Halide's code generation system provides a flexible and extensible framework for targeting a wide range of hardware platforms, from CPUs to GPUs and specialized accelerators. The multi-layered approach allows for sharing common code generation logic while enabling target-specific optimizations.

For more details on specific components:
- For LLVM IR optimization, see [Simplification Pipeline](#4.2)
- For GPU programming model, see [GPU Backends](#7.1)
- For runtime functionality, see [Runtime Architecture](#2.1)

Sources: [src/CodeGen_LLVM.cpp](), [src/JITModule.cpp](), [src/LLVM_Output.cpp]()

---

