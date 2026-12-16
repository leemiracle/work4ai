<!-- source: DeepWiki mcp.deepwiki.com · repo tensor-compiler/taco · page 6 Code Generation · fetched 2026-11-17 -->

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/codegen/codegen.cpp](src/codegen/codegen.cpp)
- [src/codegen/codegen.h](src/codegen/codegen.h)
- [src/codegen/codegen_c.cpp](src/codegen/codegen_c.cpp)
- [src/codegen/codegen_c.h](src/codegen/codegen_c.h)
- [src/codegen/codegen_cuda.cpp](src/codegen/codegen_cuda.cpp)
- [src/codegen/codegen_cuda.h](src/codegen/codegen_cuda.h)
- [src/codegen/module.cpp](src/codegen/module.cpp)
- [src/target.cpp](src/target.cpp)

</details>



This page documents the code generation system in TACO (Tensor Algebra Compiler), which translates the compiler's intermediate representation (IR) into executable code. The code generation is the final stage of the compilation pipeline, following [Lowering Process](#4) and using the [Intermediate Representation](#5) as input.

## Overview

The code generation subsystem takes IR produced by the lowering process and transforms it into executable code for different target architectures. TACO currently supports generating C code for CPU execution and CUDA code for GPU execution.

```mermaid
graph TD
    IR["Intermediate Representation"] --> CodeGen["Code Generation"]
    CodeGen --> COutput["C Code"]
    CodeGen --> CUDAOutput["CUDA Code"]
    COutput --> Compiler["System Compiler"]
    CUDAOutput --> NVCompiler["NVCC Compiler"]
    Compiler --> SharedLib["Shared Library"]
    NVCompiler --> SharedLib
    SharedLib --> Execution["Runtime Execution"]
```

Sources: [src/codegen/module.cpp:111-167](), [src/codegen/codegen.h:12-70]()

## Code Generation Architecture

The code generation system uses a class hierarchy to support multiple target platforms:

```mermaid
classDiagram
    class CodeGen {
        <<abstract>>
        +compile(Stmt stmt, bool isFirst)
        #printType(Datatype type, bool is_ptr)
        #printDecls(...)
        #printPack(...)
        #restrictKeyword()
    }
    
    class CodeGen_C {
        +compile(Stmt stmt, bool isFirst)
        +generateShim(Stmt func, stringstream stream)
        #visit(IR nodes...)
        -restrictKeyword(): "restrict"
    }
    
    class CodeGen_CUDA {
        +compile(Stmt stmt, bool isFirst)
        +generateShim(Stmt func, stringstream stream)
        #visit(IR nodes...)
        -restrictKeyword(): "__restrict__"
        -printDeviceFunctions(Function func)
    }
    
    CodeGen <|-- CodeGen_C
    CodeGen <|-- CodeGen_CUDA
    
    class Module {
        +addFunction(Stmt func)
        +compile(): string
        +compileToSource(string path, string prefix)
        +getFuncPtr(string name): void*
        +callFuncPackedRaw(string name, void** args): int
    }
    
    Module --> CodeGen: uses
```

Sources: [src/codegen/codegen.h:12-70](), [src/codegen/codegen_c.h:14-59](), [src/codegen/codegen_cuda.h:15-91]()

## Main Components

### CodeGen Base Class

The `CodeGen` base class defines the interface for all code generators and provides common utilities:

- Variable name generation and management
- Tensor property access (for unpacking and packing tensor data)
- Memory allocation and deallocation utilities
- Variable declaration printing

This abstract class implements many helper methods shared across backends, and defines an abstract `compile` method that derived classes must implement.

Sources: [src/codegen/codegen.h:12-70](), [src/codegen/codegen.cpp:24-657]()

### CodeGen_C Class

The `CodeGen_C` class generates C code for CPU execution:

- Implements visitor pattern for various IR node types
- Generates appropriate C syntax for loops, conditionals, etc.
- Handles variable declaration and memory management
- Supports OpenMP pragmas for parallelization

The generated C code uses standard C memory management (malloc/free) and can leverage OpenMP for parallelization.

Sources: [src/codegen/codegen_c.h:14-59](), [src/codegen/codegen_c.cpp:265-628]()

### CodeGen_CUDA Class

The `CodeGen_CUDA` class generates CUDA code for GPU execution:

- Builds on the C code generator but adds CUDA-specific features
- Identifies and extracts device functions for kernel launches
- Manages device memory allocation and synchronization
- Handles thread/block/grid coordination

Important components specific to CUDA code generation include:

- `DeviceFunctionCollector`: Finds kernels that should be run on the GPU
- `FindVars`: Identifies variables needed in device functions
- `printDeviceFunc*` methods: Generate kernel launch code and function declarations

Sources: [src/codegen/codegen_cuda.h:15-91](), [src/codegen/codegen_cuda.cpp:167-1021]()

## Code Generation Process

The code generation process follows these steps:

```mermaid
flowchart TD
    IR["IR Input"] --> CompileFn["compile() function"]
    CompileFn --> HeaderGen{"OutputKind?"}
    HeaderGen -->|"HeaderGen"| GenHeader["Generate Header File"]
    HeaderGen -->|"ImplementationGen"| GenImpl["Generate Implementation"]
    GenImpl --> VisitIR["Visit IR Nodes"]
    VisitIR --> |"For GPU code"| FindDevice["Find Device Functions"]
    FindDevice --> GenDeviceFn["Generate Device Functions"]
    GenDeviceFn --> GenHostFn["Generate Host Code"]
    VisitIR --> |"For CPU code"| GenCPUCode["Generate CPU Code"]
    GenHostFn --> OutStr["Output String"]
    GenCPUCode --> OutStr
    GenHeader --> OutStr
```

Sources: [src/codegen/codegen_c.cpp:270-283](), [src/codegen/codegen_cuda.cpp:619-643]()

### Module Compilation

The `Module` class manages the overall compilation process:

1. Collects functions to be compiled
2. Generates source code (C or CUDA)
3. Compiles the source code into a shared library
4. Provides function pointers to call the compiled code

```mermaid
sequenceDiagram
    participant Client
    participant Module
    participant CodeGen
    participant Compiler as "System Compiler/NVCC"
    participant SharedLib as "Shared Library"

    Client->>Module: addFunction(Stmt func)
    Client->>Module: compile()
    Module->>CodeGen: compile(func, isFirst)
    CodeGen-->>Module: sourcecode
    Module->>Module: writeShims()
    Module->>Compiler: System call to compile
    Compiler-->>Module: Compiled shared library
    Module->>SharedLib: dlopen()
    Module-->>Client: Path to shared library
    Client->>Module: getFuncPtr(name)
    Module->>SharedLib: dlsym()
    SharedLib-->>Module: Function pointer
    Module-->>Client: Function pointer
    Client->>Module: callFuncPackedRaw(name, args)
    Module->>SharedLib: Call function
    SharedLib-->>Module: Result
    Module-->>Client: Result
```

Sources: [src/codegen/module.cpp:39-218]()

## Target Architecture Specification

TACO can target different architectures through the `Target` class:

- C99: Default CPU target using standard C99
- CUDA: GPU target using NVIDIA CUDA
  
The target architecture affects which code generator is used and which compiler flags are applied.

Sources: [src/target.cpp:11-81](), [src/codegen/module.cpp:111-167]()

## Variable Management

A crucial part of code generation is managing variables and their declarations. The code generator tracks:

- Input and output tensor variables
- Temporary variables created during computation
- Tensor properties (indices, dimensions, values)

The `FindVars` class is used to collect variables in the IR and assign unique names to them:

```mermaid
classDiagram
    class FindVars {
        +map~Expr, string~ varMap
        +map~Expr, string~ varDecls
        +vector~Expr~ localVars
        +map~tuple~Expr,TensorProperty,int,int~, string~ canonicalPropertyVar
        +map~tuple~Expr,TensorProperty,int,int~, string~ outputProperties
        +vector~Expr~ outputTensors
        +FindVars(vector~Expr~ inputs, vector~Expr~ outputs, CodeGen* codeGen)
    }
```

Sources: [src/codegen/codegen_c.cpp:169-263](), [src/codegen/codegen_cuda.cpp:167-275]()

## CUDA Specific Features

When generating CUDA code, several additional steps are performed:

### Device Function Collection

The `DeviceFunctionCollector` class identifies loops tagged for GPU execution and extracts them as device functions:

```mermaid
classDiagram
    class DeviceFunctionCollector {
        +vector~Stmt~ blockFors
        +vector~Stmt~ threadFors
        +vector~Stmt~ warpFors
        +map~Expr, string~ scopeMap
        +vector~vector~pair~string, Expr~~~ functionParameters
        +vector~pair~string, Expr~~ threadIDVars
        +vector~pair~string, Expr~~ blockIDVars
        +vector~pair~string, Expr~~ warpIDVars
        +vector~Expr~ numThreads
        +vector~Expr~ numWarps
    }
```

The collector identifies:
- Loops marked with `GPUBlock` parallel unit (for CUDA blocks)
- Loops marked with `GPUThread` parallel unit (for CUDA threads)
- Loops marked with `GPUWarp` parallel unit (for CUDA warps)
- Variables needed within each kernel

Sources: [src/codegen/codegen_cuda.cpp:280-420]()

### Kernel Generation

For each identified device function, the code generator produces:

1. A CUDA kernel with appropriate thread/block indexing
2. Host code that launches the kernel
3. Memory management code for device memory

```mermaid
flowchart TD
    DevFn["Device Function Collection"] --> ExtractFn["Extract Parallel Loops"]
    ExtractFn --> GenKernel["Generate Kernel Function"]
    GenKernel --> ThreadIdx["Generate Thread/Block ID Variables"]
    ThreadIdx --> BoundCheck["Generate Bound Checks"]
    BoundCheck --> GenBody["Generate Kernel Body"]
    ExtractFn --> GenLaunch["Generate Kernel Launch"]
    GenLaunch --> MemMgmt["Generate Memory Management"]
    MemMgmt --> SyncCode["Generate Synchronization"]
```

Sources: [src/codegen/codegen_cuda.cpp:647-737](), [src/codegen/codegen_cuda.cpp:561-611]()

## Function Generation

For generating complete functions, the code generator:

1. Creates function declarations (headers)
2. Generates variable declarations
3. Emits the function body by visiting IR nodes
4. Adds cleanup code (e.g., tensor packing)

Sources: [src/codegen/codegen_c.cpp:283-348](), [src/codegen/codegen_cuda.cpp:740-812]()

## Memory Management

The code generator handles allocation and deallocation of memory:

- For CPU targets: `malloc`/`free`
- For GPU targets: `cudaMallocManaged`/`cudaFree`

The `Allocate` node in the IR triggers memory allocation code:

```mermaid
flowchart TD
    Allocate["Allocate IR Node"] --> CheckTarget{"Target?"}
    CheckTarget -->|"CPU"| Malloc["Generate malloc()"]
    CheckTarget -->|"GPU"| CudaMalloc["Generate cudaMallocManaged()"]
    Malloc --> CheckClear{"clear flag?"}
    CudaMalloc --> CheckClear
    CheckClear -->|"true"| InitZero["Initialize with zeros"]
    CheckClear -->|"false"| Skip["Skip initialization"]
```

Sources: [src/codegen/codegen_c.cpp:536-564](), [src/codegen/codegen_cuda.cpp:1023-1146](), [src/codegen/codegen.cpp:116-154]()

## JIT Compilation

The `Module` class provides just-in-time compilation functionality:

1. Generates source files (.c/.cu and .h)
2. Invokes the appropriate compiler (gcc/clang or nvcc)
3. Loads the compiled shared library
4. Provides function pointers to the compiled functions

The compiled functions can then be called directly from C++ or accessed through the TACO API.

Sources: [src/codegen/module.cpp:111-218]()

## Generated Code Structure

The generated code typically includes:

1. Headers with type definitions and utility functions
2. Function declarations
3. Device function declarations (for CUDA)
4. Function implementations that:
   - Unpack tensor properties
   - Execute the computation logic
   - Pack results back into output tensors

Sources: [src/codegen/codegen_c.cpp:27-164](), [src/codegen/codegen_cuda.cpp:30-163]()

## Conclusion

The code generation system in TACO is modular and extensible, supporting different target architectures. It bridges the gap between TACO's IR and executable code, allowing tensor algebra expressions to be efficiently executed on CPUs and GPUs.

For the next steps in the compilation process, including how to use the compiled code, see [Python Bindings](#7).

---

