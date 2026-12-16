<!-- source: DeepWiki mcp.deepwiki.com · repo Rust-GPU/rust-cuda · page 4 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cuda_builder/src/lib.rs](crates/cuda_builder/src/lib.rs)
- [crates/nvvm/src/lib.rs](crates/nvvm/src/lib.rs)
- [crates/rustc_codegen_nvvm/src/back.rs](crates/rustc_codegen_nvvm/src/back.rs)
- [crates/rustc_codegen_nvvm/src/init.rs](crates/rustc_codegen_nvvm/src/init.rs)
- [crates/rustc_codegen_nvvm/src/link.rs](crates/rustc_codegen_nvvm/src/link.rs)
- [crates/rustc_codegen_nvvm/src/nvvm.rs](crates/rustc_codegen_nvvm/src/nvvm.rs)
- [guide/src/guide/compute_capabilities.md](guide/src/guide/compute_capabilities.md)
- [tests/compiletests/Cargo.toml](tests/compiletests/Cargo.toml)
- [tests/compiletests/README.md](tests/compiletests/README.md)
- [tests/compiletests/src/main.rs](tests/compiletests/src/main.rs)
- [tests/compiletests/ui/lang/compile_fail.stderr](tests/compiletests/ui/lang/compile_fail.stderr)
- [xtask/Cargo.toml](xtask/Cargo.toml)

</details>



The Build System orchestrates the compilation of Rust code into PTX (Parallel Thread Execution) assembly that can run on NVIDIA GPUs. This page covers the `cuda_builder` crate, which provides `CudaBuilder` for use in `build.rs` scripts, and the underlying compilation pipeline that transforms Rust source into GPU-executable PTX.

For information about the compiler backend itself, see [NVVM Compiler Backend](#3). For device-side programming with `cuda_std`, see [Device-Side Programming](#5). For host-side runtime kernel loading, see [Module Loading and Kernel Launching](#6.6).

## Overview

The build system operates at compile-time through Cargo's build script mechanism. A typical workflow:

1. Developer creates a `build.rs` script using `CudaBuilder`.
2. `CudaBuilder` locates or builds the `rustc_codegen_nvvm` backend [crates/cuda_builder/src/lib.rs:414-617]().
3. Invokes `rustc` with the NVVM backend to compile the kernel crate [crates/cuda_builder/src/lib.rs:715-850]().
4. Backend generates LLVM IR, feeds it to `libnvvm` [crates/rustc_codegen_nvvm/src/nvvm.rs:69-92]().
5. `libnvvm` produces PTX assembly [crates/rustc_codegen_nvvm/src/nvvm.rs:170-178]().
6. PTX file is copied to `OUT_DIR` for runtime loading [crates/cuda_builder/src/lib.rs:858-882]().

Sources: [crates/cuda_builder/src/lib.rs:1-883](), [crates/rustc_codegen_nvvm/src/nvvm.rs:69-179]()

## CudaBuilder API

### Core Structure

The `CudaBuilder` struct provides a fluent API for configuring GPU code compilation:

```mermaid
graph TB
    CudaBuilder["CudaBuilder"]
    
    CudaBuilder --> path_to_crate["path_to_crate: PathBuf"]
    CudaBuilder --> release["release: bool<br/>(default: true)"]
    CudaBuilder --> arch["arch: NvvmArch<br/>(default: Compute61)"]
    CudaBuilder --> nvvm_opts["nvvm_opts: bool<br/>(default: true)"]
    CudaBuilder --> debug["debug: DebugInfo<br/>(default: None)"]
    CudaBuilder --> ftz["ftz: bool<br/>(default: false)"]
    CudaBuilder --> fast_sqrt["fast_sqrt: bool<br/>(default: false)"]
    CudaBuilder --> fast_div["fast_div: bool<br/>(default: false)"]
    CudaBuilder --> fma_contraction["fma_contraction: bool<br/>(default: true)"]
    CudaBuilder --> override_libm["override_libm: bool<br/>(default: true)"]
    CudaBuilder --> use_constant_memory_space["use_constant_memory_space: bool<br/>(default: false)"]
    CudaBuilder --> emit["emit: Option&lt;EmitOption&gt;<br/>(default: None)"]
    CudaBuilder --> optix["optix: bool<br/>(default: false)"]
    CudaBuilder --> build_args["build_args: Vec&lt;String&gt;<br/>(default: empty)"]
```

Sources: [crates/cuda_builder/src/lib.rs:60-200]()

### Configuration Methods

Each field has a corresponding builder method defined in `crates/cuda_builder/src/lib.rs`:

| Method | Description | Default |
|--------|-------------|---------|
| `new(path)` | Create builder for crate at path | - |
| `release(bool)` | Enable release mode compilation | `true` |
| `arch(NvvmArch)` | Set target compute capability | `Compute61` |
| `nvvm_opts(bool)` | Enable libnvvm optimizations | `true` |
| `debug(DebugInfo)` | Generate debug information | `None` |
| `ftz(bool)` | Flush denormals to zero | `false` |
| `fast_sqrt(bool)` | Fast square root approximation | `false` |
| `fast_div(bool)` | Fast division approximation | `false` |
| `fma_contraction(bool)` | Enable FMA contraction | `true` |
| `override_libm(bool)` | Replace libm with libdevice | `true` |
| `use_constant_memory_space(bool)` | Place statics in constant memory | `false` |
| `emit_llvm_ir(bool)` | Emit LLVM IR files | `false` |
| `emit_llvm_bitcode(bool)` | Emit LLVM bitcode files | `false` |
| `copy_to(path)` | Copy final PTX to location | `None` |
| `optix(bool)` | Enable OptiX-specific settings | `false` |
| `build_args(&[str])` | Additional cargo arguments | `[]` |
| `final_module_path(path)` | Dump final LLVM IR module | `None` |
| `build()` | Execute compilation | - |

Sources: [crates/cuda_builder/src/lib.rs:202-386]()

## Compilation Pipeline

### High-Level Flow

The following diagram maps the high-level build steps to specific functions and entities in the codebase.

```mermaid
graph TB
    BuildScript["build.rs<br/>CudaBuilder::build()"]
    FindBackend["find_rustc_codegen_nvvm()"]
    InvokeRustc["invoke_rustc()"]
    Cargo["cargo build --target nvptx64-nvidia-cuda"]
    RustcCodegenNvvm["rustc_codegen_nvvm.so"]
    LlvmIrGen["LLVM IR Generation"]
    MergeModules["merge_llvm_modules()"]
    InternalizePass["internalize_pass()"]
    DcePass["dce_pass()"]
    NvvmProg["NvvmProgram::new()"]
    LibnvvmCompile["prog.compile()"]
    PtxOutput["PTX Assembly"]
    CopyToOutDir["Copy to OUT_DIR"]
    
    BuildScript --> FindBackend
    FindBackend --> InvokeRustc
    InvokeRustc --> Cargo
    Cargo --> RustcCodegenNvvm
    RustcCodegenNvvm --> LlvmIrGen
    LlvmIrGen --> MergeModules
    MergeModules --> InternalizePass
    InternalizePass --> DcePass
    DcePass --> NvvmProg
    NvvmProg --> LibnvvmCompile
    LibnvvmCompile --> PtxOutput
    PtxOutput --> CopyToOutDir
```

Sources: [crates/cuda_builder/src/lib.rs:715-850](), [crates/rustc_codegen_nvvm/src/nvvm.rs:52-137]()

### Backend Discovery

The `find_rustc_codegen_nvvm()` function searches for the backend library in multiple locations, including workspace `target/` directories and dynamic library paths [crates/cuda_builder/src/lib.rs:414-617]().

### Rustc Invocation

The `invoke_rustc()` function constructs the complete compilation command, passing NVVM options via `-Cllvm-args` and setting target features for the `nvptx64-nvidia-cuda` target [crates/cuda_builder/src/lib.rs:715-850]().

## Compute Capabilities and Target Features

### Architecture Selection

The `arch` field accepts `NvvmArch` enum values. Starting with CUDA 12.9, architectures can have suffixes ('f' for family, 'a' for architecture-specific) that dictate forward and backward compatibility [crates/cuda_builder/src/lib.rs:96-108]().

For details, see [Compute Capabilities and Target Features](#4.4).

### Target Feature Synthesis

The backend automatically synthesizes `target_feature` flags based on the selected architecture [crates/nvvm/src/lib.rs:433-500](). These enable conditional compilation via `#[cfg(target_feature = "compute_XX")]`.

Sources: [guide/src/guide/compute_capabilities.md:31-53]()

## NvvmProgram and PTX Compilation

### NvvmProgram Wrapper

The `NvvmProgram` struct in `crates/nvvm/src/lib.rs` provides safe Rust bindings to `libnvvm`.

```mermaid
graph TB
    NvvmProgram["NvvmProgram"]
    Create["new() -> Result&lt;Self, NvvmError&gt;"]
    AddModule["add_module(bitcode: &[u8], name: String)"]
    AddLazy["add_lazy_module(bitcode: &[u8], name: String)"]
    Verify["verify() -> Result&lt;(), NvvmError&gt;"]
    Compile["compile(options: &[NvvmOption]) -> Result&lt;Vec&lt;u8&gt;, NvvmError&gt;"]
    Log["compiler_log() -> Result&lt;Option&lt;String&gt;, NvvmError&gt;"]
    
    NvvmProgram --> Create
    NvvmProgram --> AddModule
    NvvmProgram --> AddLazy
    NvvmProgram --> Verify
    NvvmProgram --> Compile
    NvvmProgram --> Log
```

Sources: [crates/nvvm/src/lib.rs:591-699]()

### Internalization and DCE

The `internalize_pass` prepares code for dead code elimination by marking non-kernel and non-external functions as internal linkage [crates/rustc_codegen_nvvm/src/nvvm.rs:235-321](). This is followed by a `dce_pass` (Global Dead Code Elimination) to minimize PTX size [crates/rustc_codegen_nvvm/src/nvvm.rs:97-97]().

For details on PTX generation, see [NvvmProgram and PTX Compilation](#4.2).

## Build Script Integration

### Standard Pattern

Developers use `CudaBuilder` in a `build.rs` file to automate kernel compilation.

```rust
// In build.rs
use cuda_builder::CudaBuilder;

fn main() {
    CudaBuilder::new("path/to/kernel")
        .copy_to("output/path.ptx")
        .build()
        .unwrap();
}
```

For details, see [Build Scripts](#4.3).

## Error Handling

### CudaBuilderError

The `CudaBuilder::build()` method returns a `Result<PathBuf, CudaBuilderError>` [crates/cuda_builder/src/lib.rs:15-19]().

| Error Variant | Description |
|---------------|-------------|
| `CratePathDoesntExist` | The provided crate path is invalid [crates/cuda_builder/src/lib.rs:16-16](). |
| `FailedToCopyPtxFile` | I/O error when moving the resulting PTX [crates/cuda_builder/src/lib.rs:17-17](). |
| `BuildFailed` | The `rustc` invocation returned a non-zero exit code [crates/cuda_builder/src/lib.rs:18-18](). |

### NVVM Errors

The `NvvmError` enum maps `nvvmResult` codes to Rust variants like `InvalidIr` or `CompilationError` [crates/nvvm/src/lib.rs:69-86](). If compilation fails, the build system panics and dumps the `compiler_log()` [crates/rustc_codegen_nvvm/src/nvvm.rs:172-175]().

Sources: [crates/nvvm/src/lib.rs:64-126](), [crates/rustc_codegen_nvvm/src/nvvm.rs:170-176]()

---

