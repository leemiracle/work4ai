<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/triton-shared · page 5 CPU Backend · fetched 2026-11-17 -->

# CPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/compiler.py](backend/compiler.py)
- [backend/driver.py](backend/driver.py)
- [scripts/SANITIZER.md](scripts/SANITIZER.md)
- [scripts/build_llvm_for_sanitizers.sh](scripts/build_llvm_for_sanitizers.sh)
- [scripts/build_triton_shared_for_sanitizers.sh](scripts/build_triton_shared_for_sanitizers.sh)
- [scripts/run_triton_with_sanitizers.sh](scripts/run_triton_with_sanitizers.sh)

</details>



The CPU Backend is a reference implementation that demonstrates how triton-shared can be used as a complete middle layer for Triton compilation. It provides an end-to-end compilation pipeline and runtime execution system for running Triton kernels on CPU hardware. This backend serves as both a proof-of-concept for the triton-shared architecture and a practical tool for development and testing.

For information about the conversion systems that the CPU backend utilizes, see [Conversion Systems](#3). For details about the analysis infrastructure, see [Analysis Systems](#4).

## Architecture Overview

The CPU Backend consists of two main components: the `CPUBackend` compiler and the `CPUDriver` runtime system. The compiler transforms Triton IR through multiple intermediate stages to generate executable object files, while the driver provides the runtime infrastructure for kernel execution.

### CPU Backend System Architecture

```mermaid
graph TB
    subgraph "Triton Frontend"
        A["Python @triton.jit"] --> B["Triton IR (tt.*)"]
    end
    
    subgraph "CPUBackend Compilation Pipeline"
        C["CPUBackend.make_ttir()"] --> D["CPUBackend.add_stages()"]
        D --> E["ttir stage"]
        D --> F["ttsharedir stage"] 
        D --> G["llir stage"]
        D --> H["obj stage"]
    end
    
    subgraph "External Tools"
        I["triton-shared-opt"]
        J["mlir-opt"]
        K["mlir-translate"] 
        L["llc / clang++"]
    end
    
    subgraph "CPUDriver Runtime"
        M["CPUDriver.set_active()"]
        N["CPULauncher"]
        O["compile_module()"]
        P["C++ Code Generation"]
    end
    
    B --> C
    F --> I
    G --> J
    G --> K
    H --> L
    
    H --> M
    M --> N
    N --> O
    O --> P
    
    subgraph "Execution"
        Q["Grid-based Parallelization"]
        R["OpenMP Support"]
        S["Sanitizer Integration"]
    end
    
    P --> Q
    Q --> R
    Q --> S
```

Sources: [backend/compiler.py:206-267](), [backend/driver.py:418-464]()

## CPUBackend Compiler

The `CPUBackend` class implements the `BaseBackend` interface and defines a four-stage compilation pipeline that transforms Triton IR into executable object code.

### Compilation Stages

| Stage | Input | Output | Primary Tool | Purpose |
|-------|-------|--------|--------------|---------|
| `ttir` | Triton IR | Optimized Triton IR | Built-in passes | Standard Triton optimizations |
| `ttsharedir` | Triton IR | Linalg/MemRef IR | `triton-shared-opt` | triton-shared conversion |
| `llir` | Linalg IR | LLVM IR | `mlir-opt`, `mlir-translate` | Standard MLIR lowering |
| `obj` | LLVM IR | Object file | `llc`/`clang++` | Binary generation |

### CPUBackend Compilation Flow

```mermaid
graph TD
    subgraph "Stage 1: TTIR Processing"
        A["make_ttir()"] --> B["passes.common.add_inliner()"]
        B --> C["passes.ttir.add_rewrite_tensor_pointer()"]
        C --> D["passes.ttir.add_combine()"]
        D --> E["passes.common.add_cse()"]
    end
    
    subgraph "Stage 2: TTSharedIR Generation"
        F["_ttir_to_ttsharedir()"] --> G["triton-shared-opt"]
        G --> H["--triton-to-linalg-experimental"]
        H --> I["--mlir-print-debuginfo"]
    end
    
    subgraph "Stage 3: LLIR Generation"
        J["_ttsharedir_to_llir()"] --> K["mlir-opt"]
        K --> L["--convert-linalg-to-affine-loops"]
        L --> M["--one-shot-bufferize"]
        M --> N["--convert-func-to-llvm"]
        N --> O["mlir-translate --mlir-to-llvmir"]
    end
    
    subgraph "Stage 4: Object Generation"
        P["_llir_to_bin()"] --> Q{"Sanitizer?"}
        Q -->|Yes| R["opt -passes=sanitizer-attributes"]
        Q -->|No| S["llc -filetype=obj"]
        R --> T["clang++ with sanitizer flags"]
        T --> U["Object File"]
        S --> U
    end
    
    E --> F
    I --> J
    O --> P
```

Sources: [backend/compiler.py:245-260](), [backend/compiler.py:48-67](), [backend/compiler.py:75-124](), [backend/compiler.py:132-175]()

### CPUOptions Configuration

The `CPUOptions` dataclass defines compilation parameters specific to the CPU backend:

```python
@dataclass(frozen=True)
class CPUOptions:
    debug: bool = False
    arch: str = None
    num_warps: int = 0
    num_ctas: int = 0
    num_stages: int = 1
    supported_fp8_dtypes: Tuple[str] = ()
    sanitize_overflow: bool = True
```

Sources: [backend/compiler.py:179-196]()

## CPUDriver Runtime System

The `CPUDriver` provides the runtime infrastructure for executing compiled kernels. It implements dynamic code generation and JIT compilation to create executable kernel launchers.

### CPUDriver Components

```mermaid
graph TB
    subgraph "CPUDriver Class"
        A["CPUDriver"] --> B["utils: CPUUtils"]
        A --> C["launcher_cls: CPULauncher"]
        A --> D["binary_ext: 'obj'"]
    end
    
    subgraph "CPUUtils Static Methods"
        E["get_device_properties()"] --> F["max_shared_mem: 2^20"]
        G["load_binary()"] --> H["Returns kernel_obj"]
    end
    
    subgraph "CPULauncher Workflow"
        I["__init__(src, metadata)"] --> J["_generate_launcher()"]
        J --> K["compile_module()"]
        K --> L["__call__(*args, **kwargs)"]
    end
    
    subgraph "Target Integration"
        M["get_current_target()"] --> N["GPUTarget('cpu', 0, 0)"]
        O["get_active_torch_device()"] --> P["torch.device('cpu')"]
    end
    
    B --> E
    B --> G
    C --> I
    A --> M
    A --> O
```

Sources: [backend/driver.py:418-464](), [backend/driver.py:378-416](), [backend/driver.py:359-376]()

## Dynamic Launcher Generation

The CPU backend generates C++ launcher code dynamically for each kernel, enabling flexible parameter handling and grid-based execution.

### Launcher Code Generation Process

```mermaid
graph TD
    subgraph "Input Processing"
        A["Kernel Signature"] --> B["_ty_to_cpp()"]
        A --> C["Constants Dictionary"]
        A --> D["Kernel Metadata"]
    end
    
    subgraph "Code Generation"
        E["_generate_launcher()"] --> F["Argument Declarations"]
        E --> G["Parameter Conversion"] 
        E --> H["Grid Loop Generation"]
        E --> I["Python Extension Module"]
    end
    
    subgraph "Compilation"
        J["compile_module()"] --> K["Write C++ Source"]
        K --> L["Link with Kernel Object"]
        L --> M["Generate .so Library"]
    end
    
    subgraph "Execution"
        N["Launch Grid"] --> O["OpenMP Parallel Loops"]
        O --> P["Kernel Invocation"]
        P --> Q["MemRef Handling"]
    end
    
    B --> E
    C --> E  
    D --> E
    F --> J
    G --> J
    H --> J
    I --> J
    M --> N
```

Sources: [backend/driver.py:88-244](), [backend/driver.py:247-356]()

### Type System and Memory Handling

The launcher generation includes comprehensive type conversion and memory management:

| Triton Type | C++ Type | Python Format | Purpose |
|-------------|----------|---------------|---------|
| `*T` | `void*` | `O` | Pointer types |
| `i32` | `int32_t` | `i` | 32-bit integers |
| `f32` | `float` | `f` | 32-bit floats |
| `constexpr` | `PyObject*` | `O` | Compile-time constants |

The launcher uses `StridedMemRefType<char, 0>` structures to interface with MLIR's memref calling convention and `getPointer()` function to extract data pointers from Python objects.

Sources: [backend/driver.py:41-87](), [backend/driver.py:123-125](), [backend/driver.py:138-169]()

## Sanitizer Integration

The CPU backend provides comprehensive sanitizer support for debugging memory safety and concurrency issues in Triton programs.

### Sanitizer Support Architecture

```mermaid
graph TB
    subgraph "Build-time Configuration"
        A["TRITON_SHARED_SANITIZER_TYPE"] --> B{"Sanitizer Type"}
        B -->|asan| C["AddressSanitizer"]
        B -->|tsan| D["ThreadSanitizer"]
        B -->|""| E["No Sanitizer"]
    end
    
    subgraph "Compilation Modifications"
        F["--add-llvm-debug-info"] --> G["triton-shared-opt"]
        H["opt -passes=sanitizer-attributes"] --> I["LLVM IR Instrumentation"]
        J["clang++ -fsanitize=address"] --> K["ASan Object"]
        L["clang++ -fsanitize=thread"] --> M["TSan Object"]
    end
    
    subgraph "Runtime Requirements"
        N["LD_PRELOAD=libclang_rt.asan.so"] --> O["ASan Runtime"]
        P["LD_PRELOAD=libclang_rt.tsan.so"] --> Q["TSan Runtime"]
        R["#pragma omp parallel for"] --> S["Grid Parallelization"]
    end
    
    C --> F
    C --> J
    D --> F
    D --> L
    D --> R
    
    G --> H
    I --> K
    I --> M
    O --> K
    Q --> M
    Q --> S
```

Sources: [backend/compiler.py:37-46](), [backend/compiler.py:60-64](), [backend/compiler.py:142-170](), [backend/driver.py:21-38](), [backend/driver.py:117-119]()

### Sanitizer Build Process

The sanitizer feature requires a custom LLVM build with additional projects:

1. **Custom LLVM Build**: Includes `clang`, `compiler-rt`, and `openmp` projects
2. **Sanitizer Attributes Pass**: LLVM pass that instruments functions with sanitizer attributes  
3. **Runtime Libraries**: `libclang_rt.asan.so` or `libclang_rt.tsan.so` for runtime detection
4. **OpenMP Integration**: For TSan grid parallelization using `#pragma omp parallel for`

Sources: [scripts/build_llvm_for_sanitizers.sh:42-44](), [scripts/SANITIZER.md:22-23]()

## Environment Variables and Configuration

The CPU backend relies on several environment variables for proper operation:

| Variable | Purpose | Required | Example |
|----------|---------|----------|---------|
| `TRITON_PLUGIN_DIRS` | Plugin discovery | Yes | `/path/to/triton_shared` |
| `LLVM_BINARY_DIR` | LLVM tools location | Yes | `/usr/local/bin` |
| `TRITON_SHARED_OPT_PATH` | triton-shared-opt tool | Yes | `/path/to/triton-shared-opt` |
| `TRITON_SHARED_DUMP_PATH` | IR dump directory | No | `/tmp/ir_dumps` |
| `TRITON_SHARED_SANITIZER_TYPE` | Sanitizer selection | No | `asan` or `tsan` |

Sources: [backend/compiler.py:16-20](), [backend/compiler.py:23-27](), [backend/compiler.py:30-35](), [README.md:23](), [README.md:181-192]()

## Usage and Integration

### Basic Usage

To use the CPU backend in a Triton program:

```python
import triton
from triton.backends.triton_shared.driver import CPUDriver

triton.runtime.driver.set_active(CPUDriver())

@triton.jit
def my_kernel(x_ptr, y_ptr, n, BLOCK_SIZE: tl.constexpr):
    # Kernel implementation
    pass
```

### IR Dumping

Enable IR dumping to inspect compilation stages:

```bash
export TRITON_SHARED_DUMP_PATH=/tmp/ir_dumps
python my_program.py
ls /tmp/ir_dumps  # Shows tt.mlir, ttshared.mlir, ll.mlir, ll.ir
```

### Sanitizer Usage

Run with AddressSanitizer for memory error detection:

```bash
export TRITON_SHARED_SANITIZER_TYPE=asan
LD_PRELOAD=/path/to/libclang_rt.asan.so python my_program.py
```

Sources: [README.md:66-75](), [README.md:188-207](), [scripts/run_triton_with_sanitizers.sh:21-41]()

---

