<!-- source: DeepWiki mcp.deepwiki.com · repo halide/Halide · page 4 Compilation Pipeline · fetched 2026-11-17 -->

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [python_bindings/src/halide/halide_/PyEnums.cpp](python_bindings/src/halide/halide_/PyEnums.cpp)
- [src/AllocationBoundsInference.cpp](src/AllocationBoundsInference.cpp)
- [src/Bounds.cpp](src/Bounds.cpp)
- [src/Bounds.h](src/Bounds.h)
- [src/BoundsInference.cpp](src/BoundsInference.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Func.cpp](src/Func.cpp)
- [src/Func.h](src/Func.h)
- [src/Function.cpp](src/Function.cpp)
- [src/Function.h](src/Function.h)
- [src/LLVM_Runtime_Linker.cpp](src/LLVM_Runtime_Linker.cpp)
- [src/Lower.cpp](src/Lower.cpp)
- [src/Pipeline.cpp](src/Pipeline.cpp)
- [src/Pipeline.h](src/Pipeline.h)
- [src/Schedule.cpp](src/Schedule.cpp)
- [src/Schedule.h](src/Schedule.h)
- [src/ScheduleFunctions.cpp](src/ScheduleFunctions.cpp)
- [src/StorageFlattening.cpp](src/StorageFlattening.cpp)
- [src/Target.cpp](src/Target.cpp)
- [src/Target.h](src/Target.h)
- [src/WrapCalls.cpp](src/WrapCalls.cpp)
- [src/WrapCalls.h](src/WrapCalls.h)
- [src/runtime/HalideRuntime.h](src/runtime/HalideRuntime.h)
- [test/correctness/bounds_query_respects_specialize_fail.cpp](test/correctness/bounds_query_respects_specialize_fail.cpp)

</details>



## Purpose and Scope

The Compilation Pipeline describes the sequence of transformations that convert user-defined `Func` objects into executable machine code or other output formats. This page covers the overall compilation flow from high-level API calls through intermediate representations to final code generation.

For details on specific subsystems:
- For the lowering passes and IR transformations, see [Lowering Pipeline Overview](#4.1)
- For bounds inference specifics, see [Bounds and Allocation Inference](#4.2)
- For loop nest construction, see [Loop Nest Construction](#4.3)
- For JIT execution mechanics, see [JIT Compilation System](#8.1)
- For code generation backends, see [Code Generation](#6)

## Compilation Flow Overview

The Halide compilation pipeline transforms a high-level functional description into optimized machine code through several distinct phases:

```mermaid
graph TD
    User["User Code: Func definitions"] --> Entry{Entry Point}
    Entry -->|JIT| JIT["Pipeline::compile_jit"]
    Entry -->|AOT| AOT["Pipeline::compile_to_*"]
    
    JIT --> Lower["lower() function"]
    AOT --> Lower
    
    Lower --> DeepCopy["deep_copy: clone Func graph"]
    DeepCopy --> Schedule["schedule_functions:<br/>build loop nests"]
    Schedule --> Bounds["bounds_inference:<br/>compute regions"]
    Bounds --> Allocate["allocation_bounds_inference:<br/>size allocations"]
    Allocate --> Flatten["storage_flattening:<br/>linearize indexing"]
    Flatten --> Optimize["IR optimization passes"]
    Optimize --> Module["Module with LoweredFunc"]
    
    Module --> CodeGen{Code Generation}
    CodeGen -->|LLVM| LLVMIR["LLVM IR"]
    CodeGen -->|C++| CppSource["C++ Source"]
    CodeGen -->|GPU| ShaderCode["GPU Kernel Code"]
    
    LLVMIR --> JITComp["JIT: LLVM ORC"]
    LLVMIR --> AOTComp["AOT: LLVM Backend"]
    CppSource --> Files["Source Files"]
    ShaderCode --> Runtime["GPU Runtime"]
    
    JITComp --> Execute["Execute"]
    AOTComp --> Library["Static Library"]
    Files --> Compile["Compile Separately"]
    Runtime --> Execute
    
    Library --> Link["Link with Application"]
    Compile --> Link
```

**Sources:** [src/Lower.cpp:1-500](), [src/Pipeline.cpp:1-200](), [src/Func.cpp:1-100]()

## Entry Points and API

### Func to Pipeline

Users define computations using `Func` objects, which are combined into a `Pipeline` for compilation:

```mermaid
graph LR
    subgraph "User API Layer"
        F1["Func f1"]
        F2["Func f2"]
        F3["Func output"]
    end
    
    subgraph "Internal Representation"
        Func1["Function (f1.func)"]
        Func2["Function (f2.func)"]
        Func3["Function (output.func)"]
    end
    
    subgraph "Pipeline"
        PC["PipelineContents"]
        Outputs["vector&lt;Function&gt; outputs"]
        JIT["JITCache jit_cache"]
        Mod["Module module"]
    end
    
    F1 --> Func1
    F2 --> Func2
    F3 --> Func3
    
    Func3 --> PC
    PC --> Outputs
    PC --> JIT
    PC --> Mod
    
    Outputs --> Compile["compile_jit() or<br/>compile_to_*()"]
```

**Entry Point Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `Pipeline::compile_jit` | [src/Pipeline.cpp:500-600]() | JIT compilation with LLVM ORC |
| `Pipeline::compile_to_module` | [src/Pipeline.cpp:800-900]() | Generate Module for AOT |
| `Pipeline::compile_to_static_library` | [src/Pipeline.cpp:900-1000]() | Generate static library |
| `Pipeline::compile_to_file` | [src/Pipeline.cpp:700-800]() | Generate files (object, header, etc.) |
| `Func::realize` | [src/Func.cpp:2000-2100]() | Convenience: JIT compile and execute |

**Sources:** [src/Pipeline.cpp:100-200](), [src/Pipeline.h:1-100](), [src/Func.cpp:65-90]()

### Compilation Modes

```mermaid
graph TB
    subgraph "JIT Mode"
        JIT1["Target with JIT feature"]
        JIT2["compile_jit()"]
        JIT3["LLVM ORC JIT"]
        JIT4["JITModule in memory"]
        JIT5["Direct function call"]
        
        JIT1 --> JIT2 --> JIT3 --> JIT4 --> JIT5
    end
    
    subgraph "AOT Mode"
        AOT1["Target without JIT"]
        AOT2["compile_to_module()"]
        AOT3["Module::compile()"]
        AOT4["OutputFileType selection"]
        AOT5["Files on disk"]
        
        AOT1 --> AOT2 --> AOT3 --> AOT4 --> AOT5
    end
    
    subgraph "Output Types"
        OBJ["object: .o/.obj"]
        LIB["static_library: .a/.lib"]
        HDR["c_header: .h"]
        SRC["c_source: .cpp"]
        ASM["assembly: .s"]
        BC["bitcode: .bc"]
        
        AOT4 --> OBJ
        AOT4 --> LIB
        AOT4 --> HDR
        AOT4 --> SRC
        AOT4 --> ASM
        AOT4 --> BC
    end
```

**Sources:** [src/Pipeline.cpp:400-800](), [src/Module.cpp:1-200]()

## The Lower Function

The `lower()` function is the central dispatcher that coordinates all compilation phases. It is called by both JIT and AOT paths.

### Lower Implementation Structure

```mermaid
graph TD
    Entry["lower(outputs, name, target)"] --> Validate["Validate arguments"]
    Validate --> DeepCopy["deep_copy(output_funcs)"]
    
    DeepCopy --> TQ["lower_target_query_ops"]
    TQ --> Strict["strictify_float"]
    Strict --> Root["Set outputs to compute_root"]
    Root --> Lock["Lock loop levels"]
    
    Lock --> Wrap["wrap_func_calls"]
    Wrap --> Order["realization_order"]
    Order --> Simp["simplify_specializations"]
    
    Simp --> LowerImpl["lower_impl(...)"]
    
    subgraph "lower_impl phases"
        LI1["schedule_functions"]
        LI2["inject_memoization"]
        LI3["bounds_inference"]
        LI4["sliding_window"]
        LI5["uniquify_variable_names"]
        LI6["allocation_bounds_inference"]
        LI7["storage_folding"]
        LI8["storage_flattening"]
        LI9["50+ more passes..."]
    end
    
    LowerImpl --> LI1 --> LI2 --> LI3 --> LI4 --> LI5 --> LI6 --> LI7 --> LI8 --> LI9
    
    LI9 --> Module["Module with LoweredFunc"]
```

**Key Lower Phases:**

| Phase | Function | Purpose |
|-------|----------|---------|
| Deep Copy | `deep_copy` | Clone Function graph to avoid mutations |
| Realization Order | `realization_order` | Topological sort of dependencies |
| Schedule Functions | `schedule_functions` | Build initial loop nests from schedules |
| Bounds Inference | `bounds_inference` | Compute required/provided regions |
| Storage Flattening | `storage_flattening` | Convert multi-dim to linear indexing |
| Simplification | `simplify` | Constant folding and algebraic simplification |
| Vectorization | `VectorizeLoops` | SIMD code generation |

**Sources:** [src/Lower.cpp:137-500](), [src/Lower.h:1-50]()

## Data Flow Through Compilation

### Key Data Structures

```mermaid
graph LR
    subgraph "Frontend"
        Func["Func"]
        Function["Function<br/>(Internal)"]
        Definition["Definition<br/>(pure + updates)"]
        Schedule["StageSchedule"]
    end
    
    subgraph "IR"
        Stmt["Stmt tree"]
        Expr["Expr nodes"]
        For["For loops"]
        Provide["Provide nodes"]
    end
    
    subgraph "Module"
        Module["Module"]
        LoweredFunc["LoweredFunc"]
        Buffer["Buffer<>"]
        Argument["Argument"]
    end
    
    subgraph "Backend"
        LLVM["llvm::Module"]
        AST["C++ AST"]
        PTX["PTX text"]
    end
    
    Func --> Function
    Function --> Definition
    Definition --> Schedule
    
    Schedule --> Stmt
    Stmt --> For
    Stmt --> Provide
    For --> Expr
    Provide --> Expr
    
    Stmt --> Module
    Module --> LoweredFunc
    LoweredFunc --> Buffer
    LoweredFunc --> Argument
    
    Module --> LLVM
    Module --> AST
    Module --> PTX
```

**Sources:** [src/Function.h:30-100](), [src/IR.h:1-200](), [src/Module.h:1-100]()

### Intermediate Representations

**Function → Stmt Transformation:**

The compilation process transforms high-level `Function` objects into low-level `Stmt` (statement) trees:

1. **Function**: Contains pure definition and update definitions, each with scheduling directives
2. **Definition**: Specifies the RHS expressions and LHS arguments 
3. **Stmt**: Tree of IR nodes representing imperative code (For loops, LetStmt, Provide, etc.)

```mermaid
graph TB
    subgraph "Function Representation"
        F["Function 'f'"]
        Init["init_def (pure)"]
        U1["updates[0]"]
        U2["updates[1]"]
        Sched["FuncSchedule"]
        
        F --> Init
        F --> U1
        F --> U2
        F --> Sched
    end
    
    subgraph "Stmt Representation"
        Realize["Realize 'f'"]
        ProducerConsumer["ProducerConsumer"]
        ForX["For x"]
        ForY["For y"]
        Prov["Provide f(x,y)"]
        
        Realize --> ProducerConsumer
        ProducerConsumer --> ForX
        ForX --> ForY
        ForY --> Prov
    end
    
    Init -.schedule_functions.-> Realize
    Sched -.build_loop_nest.-> ForX
```

**Sources:** [src/ScheduleFunctions.cpp:1-200](), [src/IR.h:100-500](), [src/Function.h:1-100]()

## Lowering Pass Categories

The `lower_impl` function in [src/Lower.cpp:137-430]() applies over 50 transformation passes, organized into logical phases:

### Pass Organization

```mermaid
graph TD
    Start["Initial Stmt"] --> P1["Phase 1:<br/>Loop Nest Construction"]
    
    P1 --> schedule_functions
    schedule_functions --> inject_memoization
    inject_memoization --> inject_tracing
    inject_tracing --> add_parameter_checks
    
    add_parameter_checks --> P2["Phase 2:<br/>Bounds Analysis"]
    
    P2 --> bounds_inference
    bounds_inference --> add_split_factor_checks
    add_split_factor_checks --> remove_extern_loops
    remove_extern_loops --> sliding_window
    sliding_window --> uniquify_variable_names
    
    uniquify_variable_names --> P3["Phase 3:<br/>Memory Planning"]
    
    P3 --> allocation_bounds_inference
    allocation_bounds_inference --> add_image_checks
    add_image_checks --> storage_folding
    storage_folding --> inject_prefetch
    inject_prefetch --> skip_stages
    skip_stages --> fork_async_producers
    fork_async_producers --> split_tuples
    
    split_tuples --> P4["Phase 4:<br/>Storage & Indexing"]
    
    P4 --> bound_small_allocations
    bound_small_allocations --> storage_flattening
    storage_flattening --> add_atomic_mutex
    add_atomic_mutex --> unpack_buffers
    
    unpack_buffers --> P5["Phase 5:<br/>Device Code"]
    
    P5 --> select_gpu_api
    select_gpu_api --> inject_host_dev_buffer_copies
    inject_host_dev_buffer_copies --> inject_hexagon_rpc
    inject_hexagon_rpc --> fuse_gpu_thread_loops
    
    fuse_gpu_thread_loops --> P6["Phase 6:<br/>Optimization"]
    
    P6 --> simplify
    simplify --> unroll_loops
    unroll_loops --> vectorize_loops
    vectorize_loops --> find_intrinsics
    find_intrinsics --> optimize_shuffles
    
    optimize_shuffles --> End["Final Stmt"]
```

**Sources:** [src/Lower.cpp:137-430]()

### Critical Passes Summary

| Pass | File | Purpose |
|------|------|---------|
| `schedule_functions` | [src/ScheduleFunctions.cpp:1-100]() | Build loop nests from scheduling directives |
| `bounds_inference` | [src/BoundsInference.cpp:1-100]() | Compute boxes_required and boxes_provided |
| `allocation_bounds_inference` | [src/AllocationBoundsInference.cpp:1-50]() | Determine allocation sizes |
| `storage_flattening` | [src/StorageFlattening.cpp:1-100]() | Linearize multi-dimensional buffers |
| `storage_folding` | [src/StorageFolding.cpp:1-50]() | Reuse allocations via sliding windows |
| `vectorize_loops` | [src/VectorizeLoops.cpp:1-100]() | Generate SIMD code |
| `inject_host_dev_buffer_copies` | [src/InjectHostDevBufferCopies.cpp:1-50]() | Insert GPU memory transfers |
| `simplify` | [src/Simplify.cpp:1-100]() | Algebraic simplification and constant folding |

**Sources:** [src/Lower.cpp:180-400]()

## Module Generation and Output

After lowering produces a `Stmt`, it is packaged into a `Module` object containing one or more `LoweredFunc` objects.

### Module Structure

```mermaid
graph TB
    Module["Module"]
    
    Module --> Name["name: string"]
    Module --> Target["target: Target"]
    Module --> Funcs["functions:<br/>vector&lt;LoweredFunc&gt;"]
    Module --> Buffers["buffers:<br/>vector&lt;Buffer&lt;&gt;&gt;"]
    Module --> SubModules["submodules:<br/>vector&lt;Module&gt;"]
    
    Funcs --> LF1["LoweredFunc 'main'"]
    Funcs --> LF2["LoweredFunc 'extern1'"]
    
    LF1 --> Args["args:<br/>vector&lt;Argument&gt;"]
    LF1 --> Body["body: Stmt"]
    LF1 --> LType["linkage: LinkageType"]
    LF1 --> NM["name_mangling:<br/>NameMangling"]
    
    SubModules --> GPU["GPU device code"]
    SubModules --> HEX["Hexagon DSP code"]
```

**Sources:** [src/Module.h:1-200](), [src/Module.cpp:1-100]()

### Output Compilation

The `Module::compile()` method dispatches to appropriate backends:

```mermaid
graph TD
    MC["Module::compile(outputs)"] --> Check["Check OutputFileType"]
    
    Check -->|LLVM-based| LLVM["compile_llvm()"]
    Check -->|C++ source| Cpp["compile_cpp()"]
    Check -->|standalone| Runtime["compile_standalone_runtime()"]
    
    subgraph "LLVM Path"
        LLVM --> CGLlvm["CodeGen_LLVM::compile"]
        CGLlvm --> Target{Target}
        Target -->|x86/ARM/etc| Native["Native code"]
        Target -->|PTX| PTX["CodeGen_PTX_Dev"]
        Target -->|Wasm| Wasm["CodeGen_WebAssembly"]
        
        Native --> LLVMOut["LLVM output"]
        PTX --> LLVMOut
        Wasm --> LLVMOut
        
        LLVMOut --> Format{Format}
        Format -->|object| OBJ[".o/.obj file"]
        Format -->|static_library| AR["Archive .a/.lib"]
        Format -->|assembly| ASM[".s/.asm file"]
        Format -->|bitcode| BC[".bc file"]
        Format -->|llvm_assembly| LL[".ll file"]
    end
    
    subgraph "C++ Path"
        Cpp --> CodeGenC["CodeGen_C::compile"]
        CodeGenC --> CppFile[".cpp source file"]
        CodeGenC --> HFile[".h header file"]
    end
    
    subgraph "Runtime Path"
        Runtime --> ExtractRT["Extract runtime from Module"]
        ExtractRT --> RTLib["halide_runtime.a"]
    end
```

**OutputFileType enum values:**

| Type | Extension | Backend |
|------|-----------|---------|
| `object` | `.o` / `.obj` | LLVM → object file |
| `static_library` | `.a` / `.lib` | LLVM → archive |
| `c_header` | `.h` | C++ source generator |
| `c_source` | `.cpp` | C++ source generator |
| `assembly` | `.s` / `.asm` | LLVM → text assembly |
| `bitcode` | `.bc` | LLVM → bitcode |
| `llvm_assembly` | `.ll` | LLVM → text IR |
| `stmt` | `.stmt` | Pretty-print IR |
| `schedule` | `.schedule.h` | Schedule description |

**Sources:** [src/Module.cpp:200-800](), [src/LLVM_Output.cpp:1-200](), [src/CodeGen_C.cpp:1-100]()

## Compilation Arguments and Inference

The compilation pipeline automatically infers arguments (inputs and outputs) from the Function definitions if not explicitly specified.

### Argument Inference Flow

```mermaid
graph LR
    Funcs["Function definitions"] --> InferArgs["infer_arguments()"]
    
    InferArgs --> FindCalls["find_transitive_calls()"]
    FindCalls --> ExtImgs["External ImageParams"]
    FindCalls --> ExtParams["External Params"]
    FindCalls --> ExtBuffers["External Buffers"]
    
    ExtImgs --> Args["vector&lt;Argument&gt;"]
    ExtParams --> Args
    ExtBuffers --> Args
    
    Outputs["Output Functions"] --> OutArgs["Output buffer args"]
    OutArgs --> Args
    
    Args --> Sort["Sort by name"]
    Sort --> Final["Final argument list"]
```

**Argument Types:**

| Argument::Kind | Description | Example |
|----------------|-------------|---------|
| `InputScalar` | Scalar parameter | `Param<int> size` |
| `InputBuffer` | Input image/buffer | `ImageParam input(Float(32), 2)` |
| `OutputBuffer` | Output buffer | Output Func |

**Sources:** [src/InferArguments.cpp:1-200](), [src/Argument.h:1-100](), [src/Pipeline.cpp:200-400]()

## JIT vs AOT Compilation

### Comparison Table

| Aspect | JIT | AOT |
|--------|-----|-----|
| **Trigger** | `realize()`, `compile_jit()` | `compile_to_*()` |
| **Target** | Must include `JIT` feature | Must NOT include `JIT` feature |
| **Output** | `JITModule` in memory | Files on disk |
| **LLVM** | LLVM ORC JIT (LLJIT) | LLVM static compiler |
| **Linking** | Dynamic at runtime | Static at link time |
| **Runtime** | `JITSharedRuntime` | Linked halide_runtime.a |
| **Execution** | Immediate via function pointer | Via linked executable |
| **Caching** | `JITCache` in PipelineContents | No caching |

**JIT Execution Path:**

```mermaid
graph TD
    Realize["buffer.realize()"] --> CheckCache["Check JITCache"]
    CheckCache -->|Miss| Lower["lower()"]
    CheckCache -->|Hit| Execute
    
    Lower --> Module["Module"]
    Module --> CompJIT["compile_jit()"]
    CompJIT --> JITMod["JITModule::compile_module()"]
    JITMod --> LLJIT["LLVM LLJIT::addIRModule()"]
    LLJIT --> Symbol["Lookup main symbol"]
    Symbol --> Cache["Store in JITCache"]
    Cache --> Execute["Call function pointer"]
```

**AOT Execution Path:**

```mermaid
graph TD
    CompTo["compile_to_static_library()"] --> Lower["lower()"]
    Lower --> Module["Module"]
    Module --> Compile["Module::compile()"]
    Compile --> LLVM["LLVM static compilation"]
    LLVM --> Archive["Create .a/.lib archive"]
    Archive --> Disk["Write to disk"]
    
    Disk -.Later.-> AppLink["Application links library"]
    AppLink --> AppCode["Application calls generated function"]
    AppCode --> RuntimeLink["Calls halide_runtime.a"]
    RuntimeLink --> Exec["Execute"]
```

**Sources:** [src/Pipeline.cpp:400-800](), [src/JITModule.cpp:1-300](), [src/Module.cpp:500-800]()

## Target Configuration

The `Target` object specifies the compilation target and features:

### Target Components

```mermaid
graph TB
    Target["Target"]
    
    Target --> OS["OS: Linux/Windows/OSX/<br/>Android/IOS/WebAssembly"]
    Target --> Arch["Arch: X86/ARM/Hexagon/<br/>WebAssembly/RISCV"]
    Target --> Bits["Bits: 32 or 64"]
    Target --> Features["Features:<br/>bitset of capabilities"]
    
    Features --> CPU["CPU: SSE41/AVX/AVX2/<br/>NEON/SVE/HVX"]
    Features --> GPU["GPU: CUDA/OpenCL/<br/>Metal/Vulkan"]
    Features --> Mode["Mode: JIT/Debug/<br/>NoAsserts"]
```

**Common Target Strings:**

| Target String | Meaning |
|---------------|---------|
| `host` | Auto-detect host capabilities |
| `x86-64-linux` | 64-bit x86 Linux, auto features |
| `x86-64-linux-sse41` | 64-bit x86 Linux with SSE4.1 |
| `arm-64-android` | 64-bit ARM Android |
| `host-cuda` | Host with CUDA GPU support |
| `wasm-32-wasmrt` | 32-bit WebAssembly |

**Sources:** [src/Target.h:1-200](), [src/Target.cpp:1-500]()

## Summary

The Halide compilation pipeline transforms functional definitions into efficient machine code through a multi-stage process:

1. **Frontend Processing**: `Func` → `Function` → dependency graph
2. **Lowering**: 50+ IR transformation passes via `lower_impl()`
3. **Module Creation**: Package as `Module` with `LoweredFunc` objects
4. **Backend Code Generation**: LLVM, C++, or GPU shader code
5. **Output**: JIT executable or AOT files (object, library, source)

The pipeline is designed to be flexible, supporting multiple targets, compilation modes, and output formats while maintaining a consistent internal representation based on statement and expression trees.

**Sources:** [src/Lower.cpp:1-500](), [src/Pipeline.cpp:1-1000](), [src/Module.cpp:1-800]()

---

