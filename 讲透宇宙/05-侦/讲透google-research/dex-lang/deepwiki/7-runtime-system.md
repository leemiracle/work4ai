<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dex-lang · page 7 Runtime System · fetched 2026-11-24 -->

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/dex/__init__.py](python/dex/__init__.py)
- [python/dex/api.py](python/dex/api.py)
- [src/Dex/Foreign/API.hs](src/Dex/Foreign/API.hs)
- [src/Dex/Foreign/Context.hs](src/Dex/Foreign/Context.hs)
- [src/Dex/Foreign/JIT.hs](src/Dex/Foreign/JIT.hs)
- [src/Dex/Foreign/Serialize.hs](src/Dex/Foreign/Serialize.hs)
- [src/lib/ImpToLLVM.hs](src/lib/ImpToLLVM.hs)
- [src/lib/LLVM/Compile.hs](src/lib/LLVM/Compile.hs)
- [src/lib/Runtime.hs](src/lib/Runtime.hs)
- [src/lib/Serialize.hs](src/lib/Serialize.hs)

</details>



The Runtime System in Dex is responsible for executing compiled code, managing memory, and providing interfaces to external environments. This page documents the core components that enable Dex programs to run after they've been compiled through the [Compiler Pipeline](#2) and lowered to executable code.

For information about memory management specifically, including Dex's pointer handling system, see [Memory Management](#7.1).

## Architecture Overview

The Dex Runtime System bridges the gap between compiled Dex code and the underlying execution environment, facilitating native code execution, memory management, and foreign function interfacing.

```mermaid
flowchart TB
    subgraph "Dex Runtime System"
        direction TB
        MemoryMgmt["Memory Management"]
        FunctionExec["Function Execution"]
        FFI["Foreign Function Interface"]
        LLVMInteg["LLVM Integration"]
    end
    
    subgraph "Memory Components" 
        Allocation["Memory Allocation"]
        PtrHandling["Pointer Handling"]
        Serialization["Value Serialization"]
    end
    
    subgraph "Execution Components"
        CallConv["Calling Conventions"]
        NativeExec["Native Execution"]
        GPUExec["GPU Execution"]
    end
    
    subgraph "External Interfaces"
        PythonAPI["Python API"]
        Context["Context System"]
    end
    
    MemoryMgmt --> Allocation
    MemoryMgmt --> PtrHandling
    MemoryMgmt --> Serialization
    
    FunctionExec --> CallConv
    FunctionExec --> NativeExec
    FunctionExec --> GPUExec
    
    FFI --> PythonAPI
    FFI --> Context
    
    LLVMInteg --> CompileSystem["LLVM Compilation"]
    LLVMInteg --> RuntimeLib["Runtime Library"]
```

Sources: [src/lib/Runtime.hs](), [src/Dex/Foreign/Context.hs](), [src/lib/ImpToLLVM.hs]()

## Memory Management

The runtime system manages memory allocation, deallocation, and tracking of resources across both CPU and GPU devices.

### Memory Allocation

Dex provides functions for allocation and deallocation on different memory devices:

```mermaid
flowchart LR
    subgraph "Memory Operations"
        direction TB
        Alloc["dexMalloc (CPU)"]
        GPUAlloc["cuMemAlloc (GPU)"]
        Free["free_cpu"]
        GPUFree["free_gpu"]
    end
    
    Alloc --> Free
    GPUAlloc --> GPUFree
```

Memory operations implemented in the runtime are exposed to the Dex language through ImpIR instructions that get compiled to appropriate LLVM code:

| Operation | CPU Implementation | GPU Implementation |
|-----------|-------------------|-------------------|
| Allocation | `dexMalloc` | `cuMemAlloc` |
| Deallocation | `free_cpu` | `free_gpu` |
| Copy | `memcpy` | `cuMemcpyDToH`/`cuMemcpyHToD` |
| Zero | `memset` | (via CPU copy) |

Sources: [src/lib/Runtime.hs:125-133](), [src/lib/ImpToLLVM.hs:362-396]()

### Value Serialization

The runtime provides functions for serializing and deserializing Dex values between memory representations:

```mermaid
flowchart LR
    subgraph "Value Serialization"
        direction TB
        Load["loadLitVal"]
        Store["storeLitVal"]
        Snapshot["takePtrSnapshot"]
        Restore["restorePtrSnapshot"]
    end
    
    LitVal["Dex LitVal"] --> Store
    Store --> Memory["Native Memory"]
    Memory --> Load
    Load --> LitVal
    
    Memory --> Snapshot
    Snapshot --> PtrSnapshot["PtrSnapshot"]
    PtrSnapshot --> Restore
    Restore --> Memory
```

The `loadLitVal` and `storeLitVal` functions convert between Dex literals and their native memory representations, supporting all scalar types and pointers.

Sources: [src/lib/Runtime.hs:88-124](), [src/lib/Serialize.hs:7-87]()

## Function Execution

Dex compiles functions to native code via LLVM and provides mechanisms to execute these functions with different calling conventions.

### Entry Function Calling

The `callEntryFun` function is the primary interface for executing compiled Dex functions:

```mermaid
flowchart TB
    subgraph "Function Execution Flow"
        direction TB
        Args["Dex Arguments"]
        Allocate["allocaCells"]
        Store["storeLitVals"]
        Call["callFunPtr"]
        Load["loadLitVals"]
        Result["Dex Results"]
        
        Args --> Allocate
        Allocate --> Store
        Store --> Call
        Call --> Load
        Load --> Result
    end
```

When executing a compiled function:
1. Memory is allocated for arguments and results
2. Arguments are serialized into the allocated memory
3. The native function pointer is called
4. Results are deserialized from memory
5. Error status is checked and propagated

Sources: [src/lib/Runtime.hs:59-76]()

### Calling Conventions

Dex supports multiple calling conventions to interface with different execution environments:

| Calling Convention | Purpose | Description |
|--------------------|---------|-------------|
| `StandardCC` | Default | Standard function call |
| `XLACC` | XLA integration | Used with TensorFlow's accelerated linear algebra |
| `EntryFunCC` | External entry points | Used for functions called from FFI |
| `CUDAKernelLaunch` | GPU execution | Used for launching CUDA kernels |
| `MCThreadLaunch` | Multi-threading | Used for CPU parallel execution |
| `FFICC` | External function calls | Used to call functions in other languages |

These calling conventions determine how arguments are passed, how results are returned, and what execution environment is targeted.

Sources: [src/lib/ImpToLLVM.hs:189-297]()

### GPU Execution

For GPU execution, the runtime system:

```mermaid
flowchart TB
    subgraph "GPU Execution Pipeline"
        direction TB
        Compile["impKernelToLLVMGPU"]
        PTX["PTX Code"]
        Load["Load CUDA Module"]
        Launch["Launch Kernel"]
        
        Compile --> PTX
        PTX --> Load
        Load --> Launch
    end
    
    subgraph "Memory Transfers"
        direction LR
        CPUtoGPU["cuMemcpyHToD"]
        GPUtoCPU["cuMemcpyDToH"]
    end
    
    Launch --> Results["Execution Results"]
    CPUtoGPU --> Launch
    Launch --> GPUtoCPU
```

The runtime handles compilation of Dex functions to CUDA PTX code, loading of kernels, GPU memory management, and synchronization between CPU and GPU memory.

Sources: [src/lib/ImpToLLVM.hs:212-270](), [src/lib/ImpToLLVM.hs:386-390]()

## Foreign Function Interface

The Foreign Function Interface (FFI) allows Dex to interact with code written in other languages, particularly C and Python.

### Context System

The Dex FFI uses a `Context` abstraction to encapsulate all state needed for external code execution:

```mermaid
flowchart TB
    subgraph "Context Structure"
        direction TB
        Context["Context"]
        EvalConfig["EvalConfig"]
        TopStateEx["TopStateEx (MVar)"]
        NativeFunctionTable["NativeFunctionTable (MVar)"]
        
        Context --> EvalConfig
        Context --> TopStateEx
        Context --> NativeFunctionTable
    end
    
    subgraph "Context Operations"
        Create["dexCreateContext"]
        Destroy["dexDestroyContext"]
        Fork["dexForkContext"]
        Eval["dexEval"]
        
        Create --> Context
        Context --> Destroy
        Context --> Fork
        Context --> Eval
    end
```

The `Context` manages:
- Evaluation configuration (backend, optimization level)
- Environment state (via TopStateEx MVar)
- Native function table for tracking compiled functions

This system allows foreign code to create Dex environments, evaluate expressions, and manage compiled functions.

Sources: [src/Dex/Foreign/Context.hs:48-66](), [src/Dex/Foreign/Context.hs:58-87]()

### Python Integration

Dex provides Python bindings through a combination of a C API and Python wrapper code:

```mermaid
flowchart TB
    subgraph "Python Classes"
        PyModule["dex.Module"]
        PyAtom["dex.Atom"]
        PyNativeFunction["dex.NativeFunction"]
    end
    
    subgraph "C API Functions"
        CreateContext["dexCreateContext"]
        Eval["dexEval"]
        Compile["dexCompile"]
        Lookup["dexLookup"]
    end
    
    PyModule --> CreateContext
    PyModule --> Eval
    PyAtom --> Lookup
    PyNativeFunction --> Compile
```

The Python integration allows Python code to:
- Create and manage Dex modules
- Evaluate Dex expressions
- Compile and call Dex functions
- Convert between Python and Dex types

Sources: [python/dex/__init__.py:20-146](), [python/dex/api.py:13-117]()

## LLVM Integration

Dex uses LLVM for native code generation, optimization, and execution.

### Compilation Pipeline

The LLVM compilation pipeline transforms LLVM IR to optimized native code:

```mermaid
flowchart TB
    subgraph "LLVM Compilation Pipeline"
        direction TB
        LLVMIR["LLVM IR"]
        LinkDexrt["linkDexrt"]
        Internalize["internalize"]
        Verify["verify"]
        Optimize["runDefaultPasses"]
        GenCode["moduleObject"]
        
        LLVMIR --> LinkDexrt
        LinkDexrt --> Internalize
        Internalize --> Verify
        Verify --> Optimize
        Optimize --> GenCode
    end
    
    subgraph "Optimization Levels"
        OptALittle["OptALittle (-O1)"]
        OptAggressively["OptAggressively (-O3)"]
    end
    
    Optimize --> OptALittle
    Optimize --> OptAggressively
```

The pipeline includes:
1. Linking with runtime library (dexrt.bc)
2. Internalizing functions (except exports)
3. Verifying the correctness of the IR
4. Running optimization passes
5. Generating native machine code

The optimization level can be configured as either `OptALittle` (O1) or `OptAggressively` (O3 with vectorization).

Sources: [src/lib/LLVM/Compile.hs:43-52](), [src/lib/LLVM/Compile.hs:93-113]()

### Runtime Library

Dex links compiled functions with a runtime library (`dexrt.bc`) that provides essential functions:

- Memory allocation and management
- Error handling and reporting
- Thread-local storage
- Foreign function interface utilities

The runtime library is linked with each compiled function to provide necessary runtime services.

Sources: [src/lib/LLVM/Compile.hs:120-148]()

## Thread-Local Storage

The runtime system uses thread-local storage (TLS) for implementing dynamically scoped variables:

```mermaid
flowchart LR
    subgraph "Thread-Local Storage"
        CreateKey["createTLSKey"]
        PThreadKey["PThreadKey"]
        SetSpecific["pthread_setspecific"]
        GetSpecific["pthread_getspecific"]
        
        CreateKey --> PThreadKey
        PThreadKey --> SetSpecific
        PThreadKey --> GetSpecific
    end
```

TLS is used to implement features like output stream redirection, where the file descriptor for the current output stream is stored in thread-local storage and accessed by output functions.

Sources: [src/lib/Runtime.hs:189-195]()

## Error Handling

The runtime propagates errors through exit codes and specialized error reporting functions:

- Function execution returns a `DexExitCode`
- Non-zero exit codes trigger error propagation
- FFI functions set error messages retrievable via `dexGetError`
- Python integration converts errors to Python exceptions

This mechanism ensures that errors are properly reported and propagated across language boundaries.

Sources: [src/lib/Runtime.hs:71-76](), [python/dex/api.py:116-117]()

---

