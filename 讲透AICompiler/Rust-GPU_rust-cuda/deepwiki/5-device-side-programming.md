<!-- source: DeepWiki mcp.deepwiki.com · repo Rust-GPU/rust-cuda · page 5 Device-Side Programming · fetched 2026-11-17 -->

# Device-Side Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_std/CHANGELOG.md](crates/cuda_std/CHANGELOG.md)
- [crates/cuda_std/src/atomic.rs](crates/cuda_std/src/atomic.rs)
- [crates/cuda_std/src/atomic/intrinsics.rs](crates/cuda_std/src/atomic/intrinsics.rs)
- [crates/cuda_std/src/atomic/mid.rs](crates/cuda_std/src/atomic/mid.rs)
- [crates/cuda_std/src/lib.rs](crates/cuda_std/src/lib.rs)
- [crates/cuda_std/src/shared.rs](crates/cuda_std/src/shared.rs)
- [crates/cuda_std/src/thread.rs](crates/cuda_std/src/thread.rs)
- [crates/cuda_std_macros/src/lib.rs](crates/cuda_std_macros/src/lib.rs)
- [crates/gpu_rand/src/lib.rs](crates/gpu_rand/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/attributes.rs](crates/rustc_codegen_nvvm/src/attributes.rs)
- [tests/compiletests/ui/shared/shared_memory.rs](tests/compiletests/ui/shared/shared_memory.rs)

</details>



This page provides an overview of writing GPU kernel code using the `cuda_std` library, which serves as the standard library for CUDA device code in Rust. It covers the structure of `cuda_std`, its module organization, the device execution model, and the distinctions between device-side and host-side code.

For detailed information on specific aspects of device programming, see:
- [cuda_std Library Overview](#5.1) - Detailed structure and API reference
- [Kernel Development](#5.2) - Using the `#[kernel]` macro and kernel function requirements
- [Shared Memory](#5.3) - Static and dynamic shared memory allocation
- [Warp-Level Operations](#5.4) - Warp shuffles, votes, and reductions
- [Atomic Operations](#5.5) - GPU atomic operations and memory ordering
- [Device-Side Macros](#5.6) - `#[gpu_only]`, `#[address_space]`, and other procedural macros

For host-side programming (launching kernels, managing memory, etc.), see [Host-Side Programming](#6).

## Purpose and Scope

The `cuda_std` crate provides device-side abstractions for writing GPU kernels that execute on NVIDIA GPUs. It is analogous to Rust's `std` library but designed specifically for the GPU execution environment. The library:

- Requires the `rustc_codegen_nvvm` backend for compilation to PTX [crates/cuda_std/src/lib.rs:4-7]()
- Only functions on `nvptx64` targets [crates/cuda_std/src/lib.rs:8-9]()
- Provides thread/block intrinsics, synchronization primitives, warp operations, and memory management
- Builds on non-NVPTX targets but functions will panic or produce linker errors if called [crates/cuda_std/src/lib.rs:6-7]()

The library will produce errors if used with the LLVM PTX backend, as it relies on external functions and attributes specific to the NVVM backend [crates/cuda_std/src/lib.rs:11-12]().

**Sources:** [crates/cuda_std/src/lib.rs:1-23]()

## Library Architecture

The `cuda_std` crate is organized into modules that mirror common GPU programming patterns. The overall structure follows Rust's standard library organization where different concepts are separated into their own modules [crates/cuda_std/src/lib.rs:14-17]().

### Module Organization

```mermaid
graph TB
    subgraph "cuda_std Crate Structure"
        Root["cuda_std::lib"]
        Prelude["prelude"]
        
        Thread["thread"]
        Warp["warp"]
        Shared["shared"]
        Atomic["atomic"]
        
        Mem["mem"]
        Ptr["ptr"]
        Float["float"]
        
        Intrinsics["intrinsics"]
        IO["io"]
        Misc["misc"]
        
        Macros["cuda_std_macros"]
        KernelMacro["#[kernel]"]
        GpuOnly["#[gpu_only]"]
        AddrSpace["#[address_space]"]
        ExternVisible["#[externally_visible]"]
    end
    
    Root --> Prelude
    Root --> Thread
    Root --> Warp
    Root --> Shared
    Root --> Atomic
    Root --> Mem
    Root --> Ptr
    Root --> Float
    Root --> Intrinsics
    Root --> IO
    Root --> Misc
    
    Root --> Macros
    Macros --> KernelMacro
    Macros --> GpuOnly
    Macros --> AddrSpace
    Macros --> ExternVisible
    
    Prelude -.-> Thread
    Prelude -.-> KernelMacro
```

**Module Descriptions:**

| Module | Purpose | Key Types/Functions |
|--------|---------|---------------------|
| `thread` | Thread and block indexing, synchronization | `thread_idx()`, `block_idx()`, `sync_threads()` |
| `warp` | Warp-level primitives | `shuffle()`, `vote()`, `reduce()`, `match_any()` |
| `shared` | Shared memory allocation | `dynamic_shared_mem()` |
| `atomic` | Atomic operations | Address-space aware atomics (e.g., `AtomicF32`) |
| `mem` | Memory utilities | Device memory operations |
| `ptr` | Pointer utilities | Address space predicates and conversions |
| `float` | Floating-point operations | `GpuFloat` trait, math intrinsics |
| `intrinsics` | Low-level GPU intrinsics | Direct hardware access |
| `io` | Formatted output | `print!`, `println!` macros |

**Sources:** [crates/cuda_std/src/lib.rs:37-76](), [crates/cuda_std/CHANGELOG.md:1-33]()

### Prelude Module

The `cuda_std::prelude` module provides commonly-used imports to simplify kernel code. It includes:

- The `kernel` macro for marking GPU kernel functions
- The `thread` module for thread/block operations
- Assertion macros (`assert_eq!`, `assert_ne!`)
- Formatted output macros (`print!`, `println!`)
- Common allocation types from `alloc` (`Box`, `Vec`, `String`, etc.)

This allows typical kernel code to import the prelude with `use cuda_std::prelude::*;` rather than importing individual items [crates/cuda_std/src/lib.rs:63-76]().

**Sources:** [crates/cuda_std/src/lib.rs:63-76]()

## Device vs Host Code Separation

Device-side code compiled with `cuda_std` must be clearly distinguished from host-side code. The library uses target-specific compilation to ensure device code only compiles for NVPTX targets.

### Target Architecture Gating

```mermaid
graph LR
    subgraph "Compilation Targets"
        NVPTX["nvptx64 target"]
        HostTarget["x86_64/aarch64/etc"]
    end
    
    subgraph "Code Paths"
        DeviceImpl["Device Implementation"]
        HostPanic["Host Panic Stub"]
    end
    
    subgraph "Attributes"
        CfgNvptx["#[cfg(target_arch=\"nvptx64\")]"]
        CfgNotNvptx["#[cfg(not(target_arch=\"nvptx64\"))]"]
        GpuOnlyMacro["#[gpu_only]"]
        KernelMacro2["#[kernel]"]
    end
    
    NVPTX --> CfgNvptx
    HostTarget --> CfgNotNvptx
    
    CfgNvptx --> DeviceImpl
    CfgNotNvptx --> HostPanic
    
    GpuOnlyMacro --> CfgNvptx
    GpuOnlyMacro --> CfgNotNvptx
    
    KernelMacro2 -.-> CfgNvptx
```

The `#[gpu_only]` macro creates two versions of a function:
- **NVPTX version**: Compiles the actual implementation for GPU execution [crates/cuda_std_macros/src/lib.rs:102-105]()
- **Host version**: Generates a stub that panics with a descriptive error message [crates/cuda_std_macros/src/lib.rs:96-100]()

This pattern allows device functions to be analyzed by IDEs and type-checked on host platforms while preventing accidental execution on the CPU [crates/cuda_std_macros/src/lib.rs:77-109]().

**Sources:** [crates/cuda_std_macros/src/lib.rs:77-109](), [crates/cuda_std/src/lib.rs:8-9]()

## Kernel Functions

GPU kernels are functions marked with the `#[kernel]` attribute macro. These functions serve as entry points for GPU execution and have specific requirements enforced by the macro.

### Kernel Requirements

The `#[kernel]` macro enforces the following constraints:

1. **Must be `unsafe`**: All kernels must be marked `unsafe` [crates/cuda_std_macros/src/lib.rs:61-67]()
2. **No return value**: Kernels cannot return values (must return `()`) [crates/cuda_std_macros/src/lib.rs:52-59]()
3. **Copy parameters**: All parameters must implement `Copy` [crates/cuda_std_macros/src/lib.rs:34-50]()
4. **No methods**: Kernels cannot be struct methods [crates/cuda_std_macros/src/lib.rs:41-43]()
5. **`extern "C"` ABI**: The macro enforces C calling convention [crates/cuda_std_macros/src/lib.rs:32]()
6. **`#[no_mangle]`**: Kernel names are not mangled [crates/cuda_std_macros/src/lib.rs:26-27]()

### Kernel Attribute Processing

```mermaid
graph TB
    UserKernel["User writes<br/>#[kernel]<br/>unsafe fn my_kernel(...)"]
    
    MacroProcessing["kernel macro processing"]
    
    AddNoMangle["Add #[no_mangle]"]
    AddInternalAttr["Add #[nvvm_internal::kernel]"]
    SetExternC["Set extern \"C\" ABI"]
    InsertChecks["Insert compile-time checks"]
    
    ValidationChecks["Validation Checks"]
    CheckUnsafe["Verify unsafe keyword"]
    CheckReturn["Verify no return value"]
    CheckCopy["Verify params are Copy"]
    CheckMethod["Verify not a method"]
    
    FinalKernel["Final kernel function<br/>visible to NVVM backend"]
    
    UserKernel --> MacroProcessing
    MacroProcessing --> AddNoMangle
    MacroProcessing --> AddInternalAttr
    MacroProcessing --> SetExternC
    MacroProcessing --> InsertChecks
    
    InsertChecks --> ValidationChecks
    ValidationChecks --> CheckUnsafe
    ValidationChecks --> CheckReturn
    ValidationChecks --> CheckCopy
    ValidationChecks --> CheckMethod
    
    AddNoMangle --> FinalKernel
    AddInternalAttr --> FinalKernel
    SetExternC --> FinalKernel
    ValidationChecks --> FinalKernel
```

The macro also passes metadata to the NVVM backend via the `#[nvvm_internal::kernel]` attribute, which is applied specifically when targeting `nvptx64` [crates/cuda_std_macros/src/lib.rs:28-29]().

**Sources:** [crates/cuda_std_macros/src/lib.rs:7-70]()

## GPU Execution Model

Understanding the GPU execution model is essential for effective device-side programming. CUDA organizes work hierarchically into grids, blocks, and threads [crates/cuda_std/src/thread.rs:5-8]().

### Thread Hierarchy

```mermaid
graph TB
    subgraph "Grid"
        direction TB
        Block0["Block (0,0)"]
        Block1["Block (1,0)"]
        Block2["Block (0,1)"]
        BlockN["Block (N,M)"]
    end
    
    subgraph "Block Detail"
        direction TB
        Thread0["Thread (0,0)"]
        Thread1["Thread (1,0)"]
        Thread2["Thread (0,1)"]
        ThreadN["Thread (X,Y)"]
    end
    
    subgraph "Thread Access"
        ThreadIdx["thread::thread_idx()<br/>Returns thread position<br/>within block"]
        BlockIdx["thread::block_idx()<br/>Returns block position<br/>within grid"]
        BlockDim["thread::block_dim()<br/>Returns block size"]
        GridDim["thread::grid_dim()<br/>Returns grid size"]
    end
    
    Block0 --> Thread0
    Block0 --> Thread1
    Block0 --> Thread2
    Block0 --> ThreadN
    
    Thread0 -.-> ThreadIdx
    Block0 -.-> BlockIdx
    Block0 -.-> BlockDim
    Grid -.-> GridDim
```

Each thread can query its position using intrinsics from the `thread` module, such as `thread_idx_x`, `block_idx_x`, and `block_dim_x` [crates/cuda_std/src/thread.rs:102-182](). These functions often use `core::hint::unreachable_unchecked()` to hint at valid hardware ranges to LLVM for better optimization [crates/cuda_std/src/thread.rs:84-98]().

**Sources:** [crates/cuda_std/src/thread.rs:1-182]()

## Memory Hierarchy

GPU memory is organized into multiple address spaces, each with different characteristics and performance implications.

### Address Spaces

| Address Space | Scope | Lifetime | Access Speed | Declaration |
|---------------|-------|----------|--------------|-------------|
| **Register** | Per-thread | Thread execution | Fastest | Local variables |
| **Shared** | Per-block | Block execution | Fast (on-chip) | `#[address_space(shared)]` |
| **Global** | All threads | Program/explicit | Slow | Device pointers |
| **Constant** | All threads | Program | Fast (cached) | `#[address_space(constant)]` |

The `#[address_space]` macro allows explicit placement of static variables into specific address spaces, such as `shared` (address space 3) or `constant` (address space 4) [crates/cuda_std_macros/src/lib.rs:140-191]().

### Shared Memory

Shared memory is shared across a single thread block [crates/cuda_std_macros/src/lib.rs:163-164]().
- **Static**: Declared via `#[address_space(shared)] static mut ...` [crates/cuda_std/src/shared.rs:3]().
- **Dynamic**: Accessed via `dynamic_shared_mem<T>()`, which retrieves a pointer to memory allocated at kernel launch [crates/cuda_std/src/shared.rs:12-29]().

**Sources:** [crates/cuda_std_macros/src/lib.rs:135-191](), [crates/cuda_std/src/shared.rs:1-29]()

## Synchronization and Communication

Device code requires explicit synchronization when threads need to coordinate.

### Synchronization Primitives

- **Block-level**: `thread::sync_threads()` (via `__nvvm_block_barrier`) creates a barrier where all threads in a block must reach before any proceed [crates/cuda_std/src/thread.rs:76]().
- **Memory Fences**: `membar_device`, `membar_block`, and `membar_system` ensure memory visibility across different scopes [crates/cuda_std/src/atomic/intrinsics.rs:8-21]().
- **Warp-level**: `warp` module provides shuffles and votes for high-speed communication within a warp (32 threads) [crates/cuda_std/CHANGELOG.md:7-9]().

**Sources:** [crates/cuda_std/src/thread.rs:72-81](), [crates/cuda_std/src/atomic/intrinsics.rs:1-51](), [crates/cuda_std/CHANGELOG.md:7-9]()

## Atomic Operations

`cuda_std::atomic` provides types like `AtomicF32` and `AtomicU32` that support GPU-specific scopes (block, device, system) [crates/cuda_std/src/atomic.rs:9-13](). Standard `core::sync::atomic` types are currently not supported on GPU due to scope and ordering differences [crates/cuda_std/src/atomic.rs:5-7]().

**Sources:** [crates/cuda_std/src/atomic.rs:1-20]()

## Error Handling on Device

### Panic Handler

The device panic handler for `nvptx64` traps execution using `__nvvm_trap()`. Detailed panic strings are currently disabled to avoid `InvalidAddress` errors [crates/cuda_std/src/lib.rs:87-133]().

### Allocation Error Handler

When a memory allocation fails on the device, the `alloc_error_handler` triggers a core panic [crates/cuda_std/src/lib.rs:78-82]().

**Sources:** [crates/cuda_std/src/lib.rs:78-133]()

## Related Topics

- [cuda_std Library Overview](#5.1) — Detailed structure and API reference
- [Kernel Development](#5.2) — Using the `#[kernel]` macro and execution model
- [Shared Memory](#5.3) — Static and dynamic shared memory patterns
- [Warp-Level Operations](#5.4) — Warp shuffles and votes
- [Atomic Operations](#5.5) — GPU atomic operations and scopes
- [Device-Side Macros](#5.6) — Macro reference for `#[gpu_only]`, etc.

**Sources:** [crates/cuda_std/src/lib.rs:1-76](), [crates/cuda_std_macros/src/lib.rs:1-191]()

---

