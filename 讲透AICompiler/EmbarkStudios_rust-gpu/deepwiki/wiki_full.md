# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE-APACHE](LICENSE-APACHE)
- [LICENSE-MIT](LICENSE-MIT)
- [README.md](README.md)
- [crates/rustc_codegen_spirv-types/Cargo.toml](crates/rustc_codegen_spirv-types/Cargo.toml)
- [crates/rustc_codegen_spirv-types/README.md](crates/rustc_codegen_spirv-types/README.md)
- [crates/rustc_codegen_spirv-types/src/lib.rs](crates/rustc_codegen_spirv-types/src/lib.rs)
- [crates/rustc_codegen_spirv/Cargo.toml](crates/rustc_codegen_spirv/Cargo.toml)
- [crates/rustc_codegen_spirv/README.md](crates/rustc_codegen_spirv/README.md)
- [crates/spirv-builder/README.md](crates/spirv-builder/README.md)
- [crates/spirv-std/README.md](crates/spirv-std/README.md)
- [crates/spirv-std/macros/README.md](crates/spirv-std/macros/README.md)
- [crates/spirv-std/shared/README.md](crates/spirv-std/shared/README.md)
- [crates/spirv-std/shared/src/lib.rs](crates/spirv-std/shared/src/lib.rs)

</details>



Rust-GPU is a project that enables writing GPU graphics and compute shaders in Rust. It provides a Rust compiler backend that targets SPIR-V (Standard Portable Intermediate Representation for Vulkan), along with a standard library and build system integration. This allows developers to leverage Rust's safety features, powerful type system, and module ecosystem when developing shaders for modern graphics APIs.

This page provides a technical overview of the core components of Rust-GPU and how they interact with each other. For more specific information about individual components, see the related wiki pages: [Getting Started](#2), [Core Architecture](#3), [Example Shaders](#4), or [Runner Applications](#5).

## System Components

Rust-GPU consists of four main components that work together to enable shader development in Rust:

```mermaid
graph TD
    subgraph "Rust-GPU Core"
        rustc_spirv["rustc_codegen_spirv"]
        spirv_builder["spirv-builder"]
        spirv_std["spirv-std"]
        spirv_std_macros["spirv-std-macros"]
    end
    
    subgraph "User Code"
        shader_crate["Shader Crate"]
        runner_app["Runner Application"]
    end
    
    subgraph "Graphics APIs"
        wgpu["wgpu"]
        vulkan["Vulkan/ash"]
        cpu_impl["CPU Implementation"]
    end
    
    rustc["rustc Compiler"] --> rustc_spirv
    
    shader_crate --> spirv_std
    spirv_std --> spirv_std_macros
    
    runner_app --> spirv_builder
    spirv_builder --> rustc_spirv
    
    spirv_builder --> spv_module["SPIR-V Module"]
    spv_module --> wgpu
    spv_module --> vulkan
    spv_module --> cpu_impl
```

Sources: 
- [crates/rustc_codegen_spirv/Cargo.toml]()
- [crates/spirv-builder/README.md]()
- [crates/spirv-std/README.md]()
- [Cargo.toml]()

The four main components are:

1. **rustc_codegen_spirv**: A Rust compiler backend that translates Rust code to SPIR-V. It's implemented as a `rustc` dynlib plugin that gets loaded during shader compilation.

2. **spirv-builder**: A build system integration that uses Cargo to compile Rust shader crates. It invokes `rustc` with the SPIR-V codegen backend and manages the compilation process.

3. **spirv-std**: A standard library for GPU shader development that provides access to GPU-specific functionality like textures, buffers, and specialized operations.

4. **spirv-std-macros**: Provides procedural macros for shader development, most importantly the `#[spirv(...)]` attribute for marking entry points and shader inputs/outputs.

## Compilation Pipeline

The following diagram illustrates how Rust shader code flows through the system to become executable SPIR-V:

```mermaid
flowchart LR
    subgraph "Build Process"
        shader["Shader Source"] --> build_rs["build.rs"]
        build_rs --> spirv_builder["SpirvBuilder"]
        spirv_builder --> |"invokes"| rustc["rustc"]
        rustc --> |"loads"| backend["rustc_codegen_spirv"]
        backend --> |"generates"| spirv["SPIR-V Module"]
    end
    
    subgraph "Linker Passes"
        spirv --> inline["Inliner"]
        inline --> specializer["Specializer"]
        specializer --> remove_dupes["Remove Duplicates"]
        remove_dupes --> import_export["Import/Export Link"]
        import_export --> zombies["Report/Remove Zombies"]
        zombies --> dce["Dead Code Elimination"]
        dce --> spirt["SPIR-T Passes"]
        spirt --> final_spirv["Final SPIR-V"]
    end
    
    final_spirv --> |"loaded by"| app["Application"]
```

Sources:
- [crates/rustc_codegen_spirv/Cargo.toml]()
- [crates/spirv-builder/README.md]()
- [CHANGELOG.md:30-121]()

The compilation process follows these steps:

1. The shader crate's `build.rs` script uses `SpirvBuilder` to compile the shader
2. `SpirvBuilder` invokes `rustc` with the SPIR-V codegen backend
3. The backend generates raw SPIR-V modules
4. A series of linker passes transform and optimize the SPIR-V:
   - **Inliner**: Functions with illegal pointer types are inlined
   - **Specializer**: Generic globals and functions are specialized
   - **Remove Duplicates**: Duplicate declarations are eliminated
   - **Import/Export Link**: Imports and exports are linked
   - **Zombies**: Invalid operations ("zombies") are reported and removed
   - **Dead Code Elimination**: Unused code is removed
   - **SPIR-T Passes**: Additional transformations through the SPIR-T framework

The final optimized SPIR-V module is then ready for use in graphics applications.

## Code Generation System

The internal code generation system translates Rust types and operations to SPIR-V:

```mermaid
classDiagram
    class CodegenCx {
        +tcx: TyCtxt
        +builder: BuilderSpirv
        +type_cache: TypeCache
        +instances: Map~Instance, SpirvValue~
        +zombie_decorations: Map~Word, Decoration~
        +emit_global() RefMut~Builder~
        +lookup_type(ty) SpirvType
        +zombie_with_span(word, span, reason)
        +finalize_module() Module
    }
    
    class Builder {
        +cx: CodegenCx
        +cursor: BuilderCursor
        +current_fn: Function
        +basic_block: BasicBlock
        +emit() RefMut~rspirv::Builder~
        +zombie(word, reason)
    }
    
    class ConvSpirvType {
        <<trait>>
        +spirv_type() Word
    }
    
    class SpirvValue {
        +kind: SpirvValueKind
        +ty: Word
        +def(bx) Word
    }
    
    class SpirvType {
        <<enum>>
        +Void
        +Bool
        +Integer
        +Float
        +Vector
        +Array
        +Struct
        +Pointer
        +Function
        +def() Word
    }
    
    Builder --> CodegenCx : references
    CodegenCx --> SpirvType : caches
    CodegenCx ..> SpirvValue : creates
    ConvSpirvType ..> SpirvType : produces
```

Sources:
- [crates/rustc_codegen_spirv/Cargo.toml]()
- [CHANGELOG.md:212-230]()

The central components are:

- **CodegenCx**: The context that manages the compilation process, including type caching and module building
- **Builder**: Provides methods for constructing SPIR-V instructions
- **ConvSpirvType**: A trait for converting Rust types to SPIR-V types
- **SpirvType**: Represents SPIR-V type categories
- **SpirvValue**: Represents values in the generated code

These components work together to translate Rust code into equivalent SPIR-V representations.

## Standard Library Architecture

The `spirv-std` library provides GPU programming abstractions:

```mermaid
graph TD
    subgraph "spirv-std"
        core["Core Library"]
        vector["Vector Types"]
        arch["Architecture Intrinsics"]
        image["Image Types"]
        ray_tracing["Ray Tracing"]
        memory["Memory Operations"]
    end
    
    subgraph "GPU Abstractions"
        vector --> glam["glam Integration"]
        arch --> atomics["Atomic Operations"]
        arch --> barriers["Memory Barriers"]
        image --> sampling["Texture Sampling"]
        ray_tracing --> accel["Acceleration Structures"]
        memory --> buffer["Buffer Access"]
    end
    
    core --> vector
    core --> arch
    core --> image
    core --> ray_tracing
    core --> memory
```

Sources:
- [crates/spirv-std/README.md]()
- [crates/spirv-std/shared/src/lib.rs]()
- [CHANGELOG.md:212-214]()

Key components of the standard library include:

- **Core Library**: Fundamental types and functions for GPU programming
- **Vector Types**: Vector math operations with optional `glam` integration
- **Architecture Intrinsics**: SPIR-V specific operations (atomics, barriers, etc.)
- **Image Types**: Texture sampling and manipulation
- **Ray Tracing**: Acceleration structures and ray queries
- **Memory Operations**: Buffer access and memory management

## Shader Example

Below is a simplified example of a fragment shader written using Rust-GPU:

```rust
use spirv_std::spirv;
use glam::{Vec3, Vec4, vec2, vec3};

#[spirv(fragment)]
pub fn main(
    #[spirv(frag_coord)] in_frag_coord: &Vec4,
    #[spirv(push_constant)] constants: &ShaderConstants,
    output: &mut Vec4,
) {
    let frag_coord = vec2(in_frag_coord.x, in_frag_coord.y);
    let uv = (frag_coord - 0.5 * vec2(constants.width as f32, constants.height as f32))
        / constants.height as f32;
    
    // Shader computation here...
    
    *output = computed_color.extend(1.0);
}
```

Sources:
- [crates/spirv-std/README.md:13-37]()

The shader uses:
- The `#[spirv(fragment)]` attribute to mark the function as a fragment shader entry point
- Special attributes like `#[spirv(frag_coord)]` to identify shader inputs
- The `glam` crate for vector math
- References to pass data in and out of the shader

## Runner Applications

The Rust-GPU repository includes example runners that demonstrate how to use compiled shaders:

```mermaid
graph LR
    subgraph "Shader Types"
        vertex["Vertex Shader"]
        fragment["Fragment Shader"]
        compute["Compute Shader"]
    end
    
    subgraph "Runner Applications"
        wgpu_runner["wgpu Runner"]
        ash_runner["ash/Vulkan Runner"]
        cpu_runner["CPU Runner"]
    end
    
    subgraph "Features"
        hot_reload["Hot Reloading"]
        push_constants["Push Constants"]
        spec_const["Specialization Constants"]
    end
    
    vertex --> wgpu_runner
    fragment --> wgpu_runner
    compute --> wgpu_runner
    
    vertex --> ash_runner
    fragment --> ash_runner
    
    fragment --> cpu_runner
    
    wgpu_runner --> hot_reload
    ash_runner --> hot_reload
    
    wgpu_runner --> push_constants
    ash_runner --> push_constants
    cpu_runner --> push_constants
    
    wgpu_runner --> spec_const
    ash_runner --> spec_const
```

Sources:
- [Cargo.toml:3-7]()
- [examples/runners/wgpu]()
- [examples/runners/ash]()
- [examples/runners/cpu]()

The three example runners are:

1. **wgpu Runner**: Uses the cross-platform wgpu API to run shaders on multiple backends (Vulkan, Metal, DX12, WebGPU)
2. **ash/Vulkan Runner**: Uses ash (a Vulkan binding for Rust) for direct Vulkan integration
3. **CPU Runner**: Provides a software implementation for testing shaders without GPU access

Key features supported by the runners include hot reloading for rapid development, push constants for passing small amounts of data to shaders, and specialization constants for creating shader variants.

## Version Information

Rust-GPU requires specific nightly Rust toolchain versions to work correctly. The current version (0.9.0) requires `nightly-2023-05-27`. Detailed toolchain version requirements can be found in the spirv-builder documentation.

Sources:
- [crates/spirv-builder/README.md:34-51]()
- [Cargo.toml:26-32]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy_docs.yml](.github/workflows/deploy_docs.yml)
- [crates/rustc_codegen_spirv/build.rs](crates/rustc_codegen_spirv/build.rs)
- [crates/rustc_codegen_spirv/src/builder/byte_addressable_buffer.rs](crates/rustc_codegen_spirv/src/builder/byte_addressable_buffer.rs)
- [docs/.gitignore](docs/.gitignore)
- [docs/book.toml](docs/book.toml)
- [docs/src/SUMMARY.md](docs/src/SUMMARY.md)
- [docs/src/building-rust-gpu.md](docs/src/building-rust-gpu.md)
- [docs/src/image.md](docs/src/image.md)
- [docs/src/introduction.md](docs/src/introduction.md)
- [docs/src/publishing-rust-gpu.md](docs/src/publishing-rust-gpu.md)
- [docs/src/spirv-minimization.md](docs/src/spirv-minimization.md)
- [docs/src/writing-shader-crates.md](docs/src/writing-shader-crates.md)
- [examples/shaders/compute-shader/Cargo.toml](examples/shaders/compute-shader/Cargo.toml)
- [examples/shaders/mouse-shader/Cargo.toml](examples/shaders/mouse-shader/Cargo.toml)
- [examples/shaders/shared/Cargo.toml](examples/shaders/shared/Cargo.toml)
- [examples/shaders/simplest-shader/Cargo.toml](examples/shaders/simplest-shader/Cargo.toml)
- [examples/shaders/sky-shader/Cargo.toml](examples/shaders/sky-shader/Cargo.toml)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/deps-helper/Cargo.toml](tests/deps-helper/Cargo.toml)
- [tests/ui/dis/ptr_copy.normal.stderr](tests/ui/dis/ptr_copy.normal.stderr)
- [tests/ui/dis/ptr_read.stderr](tests/ui/dis/ptr_read.stderr)
- [tests/ui/dis/ptr_read_method.stderr](tests/ui/dis/ptr_read_method.stderr)
- [tests/ui/dis/ptr_write.stderr](tests/ui/dis/ptr_write.stderr)
- [tests/ui/dis/ptr_write_method.stderr](tests/ui/dis/ptr_write_method.stderr)

</details>



This page provides a comprehensive guide for setting up the rust-gpu toolchain and creating your first GPU shader in Rust. This document will walk you through the necessary toolchain requirements, project setup methods, and basic shader creation process. For more in-depth information about writing shader crates, refer to [Creating a Shader Crate](#2.2).

## Toolchain Requirements

Rust-GPU requires a specific version of the Rust nightly compiler along with several components. This specificity is necessary because the compiler backend (`rustc_codegen_spirv`) depends on internal Rust compiler APIs that can change between nightly versions.

```mermaid
flowchart LR
    subgraph "Required Toolchain"
        direction TB
        nightly["Nightly Channel\nnightly-2023-09-30"] --- components
        subgraph "components"
            direction LR
            rustSrc["rust-src"]
            rustcDev["rustc-dev"]
            llvmTools["llvm-tools"]
        end
    end
    nightly --> rustcSpirvBackend["rustc_codegen_spirv\nCompiler Backend"]
    components --> rustcSpirvBackend
```

To set up the required toolchain:

1. Create a `rust-toolchain.toml` file in your project root with the following content:

```toml
[toolchain]
channel = "nightly-2023-09-30"
components = ["rust-src", "rustc-dev", "llvm-tools"]
```

The build script in `rustc_codegen_spirv` will verify that you're using the correct toolchain version and will produce an error message if the versions don't match.

Sources: [rust-toolchain.toml:1-8](), [crates/rustc_codegen_spirv/build.rs:11-15](), [crates/rustc_codegen_spirv/build.rs:52-74]()

## Project Setup Methods

There are two primary ways to set up a rust-gpu project:

### Using spirv-builder (Recommended)

The recommended approach is to use `spirv-builder` in a build script to automate the process of building your shader crates and integrating them into your main application.

```mermaid
flowchart LR
    subgraph "Application Project"
        buildRS["build.rs"]
        mainRS["main.rs"]
        cargoTOML["Cargo.toml"]
    end
    
    subgraph "Shader Crate"
        shaderLib["lib.rs"]
        shaderCargo["Cargo.toml"]
    end
    
    buildRS -- "SpirvBuilder::new()" --> shaderCrate["Shader Crate Path"]
    buildRS -- "creates" --> spirvModule["my_shader.spv"]
    mainRS -- "include_bytes!(env!(...))" --> spirvModule
    shaderLib -- "compiled via" --> rustcSpirvBackend["rustc_codegen_spirv"]
    rustcSpirvBackend -- "generates" --> spirvModule
    
    cargoTOML -- "references" --> spirvBuilder["spirv-builder = \"0.9\""]
    shaderCargo -- "references" --> spirvStd["spirv-std = \"0.9\""]
```

Setup steps:

1. Add `spirv-builder` to your application's build dependencies:

```toml
[build-dependencies]
spirv-builder = "0.9"
```

2. Create a `build.rs` file in your application's root:

```rust
use spirv_builder::{MetadataPrintout, SpirvBuilder};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    SpirvBuilder::new("path/to/shader/crate", "spirv-unknown-vulkan1.1")
        .print_metadata(MetadataPrintout::Full)
        .build()?;
    Ok(())
}
```

3. Include the compiled shader in your application code:

```rust
const SHADER: &[u8] = include_bytes!(env!("shader_crate_name.spv"));
```

Sources: [docs/src/writing-shader-crates.md:34-96]()

### Using .cargo/config (Alternative)

An alternative approach is to directly configure Cargo to use the SPIR-V backend:

1. First, you need to build the `rustc_codegen_spirv` backend library
2. Create a `.cargo/config` file in your shader crate with:

```toml
[build]
target = "spirv-unknown-spv1.3"
rustflags = [
    "-Zcodegen-backend=<path_to_librustc_codegen_spirv>",
    "-Zbinary-dep-depinfo",
    "-Csymbol-mangling-version=v0",
    "-Zcrate-attr=feature(register_tool)",
    "-Zcrate-attr=register_tool(rust_gpu)"
]

[unstable]
build-std=["core"]
build-std-features=["compiler-builtins-mem"]
```

3. Use `cargo build` to compile your shader crate directly to SPIR-V

Sources: [docs/src/writing-shader-crates.md:98-144]()

## Writing Your First Shader

Creating a shader in rust-gpu involves setting up a special crate with specific configurations.

### Shader Crate Setup

1. Configure your shader crate's `Cargo.toml`:

```toml
[lib]
crate-type = ["dylib"]

[dependencies]
spirv-std = "0.9"
```

The `"dylib"` crate type is essential for the rust-gpu compiler to produce a SPIR-V binary.

Sources: [examples/shaders/simplest-shader/Cargo.toml:10-15](), [examples/shaders/sky-shader/Cargo.toml:10-15](), [docs/src/writing-shader-crates.md:151-157]()

### Basic Shader Example

Here's a simple fragment shader that outputs the color red:

```rust
#![no_std]

use spirv_std::spirv;
use spirv_std::glam::{vec4, Vec4};

#[spirv(fragment)]
pub fn main_fs(output: &mut Vec4) {
    *output = vec4(1.0, 0.0, 0.0, 1.0);  // Red color
}
```

Key components:
- `#![no_std]`: Shaders don't use the standard Rust library
- `spirv_std::spirv`: Required for SPIR-V attribute macros
- `#[spirv(fragment)]`: Marks the function as a fragment shader entry point
- The function takes a mutable reference to `Vec4` for the output color

Sources: [docs/src/writing-shader-crates.md:158-171]()

### Compute Shader Example

For compute workloads, you can create a compute shader:

```rust
#![no_std]

use spirv_std::spirv;
use spirv_std::glam::Vec4;

#[spirv(compute(threads(8, 8, 1)))]
pub fn main_cs(
    #[spirv(global_invocation_id)] id: glam::UVec3,
    #[spirv(storage_buffer, descriptor_set = 0, binding = 0)] buffer: &mut [Vec4],
) {
    let idx = (id.x + id.y * 8) as usize;
    if idx < buffer.len() {
        buffer[idx] = Vec4::new(1.0, 0.0, 0.0, 1.0);
    }
}
```

This compute shader:
- Specifies an 8×8×1 thread configuration
- Uses the global invocation ID to determine which element to process
- Writes to a storage buffer

Sources: [examples/shaders/compute-shader/Cargo.toml:10-17]()

## Performance Optimization

When building rust-gpu projects, you may notice that the compiler (`rustc_codegen_spirv`) is quite slow in debug mode. To improve build times, add the following to your workspace `Cargo.toml`:

```toml
[profile.release.build-override]
opt-level = 3
codegen-units = 16
[profile.dev.build-override]
opt-level = 3
```

This configuration optimizes build dependencies, significantly speeding up the compilation of the rust-gpu backend.

Sources: [docs/src/writing-shader-crates.md:78-96]()

## Next Steps

After setting up your first shader:

1. **Run your shader**: Use one of the example runners:
   - The wgpu runner for cross-platform graphics
   - The ash/Vulkan runner for direct Vulkan integration
   - The CPU runner for testing without GPU access

2. **Explore the examples**: The repository contains various example shaders:
   - Sky shader
   - Compute shader
   - Mouse shader
   - Simplest shader

3. **Learn more**: Check [Core Architecture](#3) for deeper understanding of how rust-gpu works.

Sources: [docs/src/SUMMARY.md:1-16](), [docs/src/building-rust-gpu.md:12-26]()

## Online Options

If you want to experiment with rust-gpu without local setup:

- [SHADERed](https://shadered.org/template): A shader IDE with a web version
- [Shader Playground](http://shader-playground.timjones.io): A playground for building and checking shader code output

Sources: [docs/src/writing-shader-crates.md:10-20]()

---

# Page: Toolchain Setup

# Toolchain Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_spirv/build.rs](crates/rustc_codegen_spirv/build.rs)
- [crates/rustc_codegen_spirv/src/builder/byte_addressable_buffer.rs](crates/rustc_codegen_spirv/src/builder/byte_addressable_buffer.rs)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/ui/dis/ptr_copy.normal.stderr](tests/ui/dis/ptr_copy.normal.stderr)
- [tests/ui/dis/ptr_read.stderr](tests/ui/dis/ptr_read.stderr)
- [tests/ui/dis/ptr_read_method.stderr](tests/ui/dis/ptr_read_method.stderr)
- [tests/ui/dis/ptr_write.stderr](tests/ui/dis/ptr_write.stderr)
- [tests/ui/dis/ptr_write_method.stderr](tests/ui/dis/ptr_write_method.stderr)

</details>



This page explains how to configure the Rust toolchain required for rust-gpu development. Due to rust-gpu's deep integration with the Rust compiler internals, it requires a specific nightly version of Rust and several components to function correctly.

For information about creating your first shader after setting up the toolchain, see [Creating a Shader Crate](#2.2).

## Required Toolchain Version

rust-gpu requires a specific Rust toolchain version because it implements a custom compiler backend that interacts directly with rustc internals. These compiler internals are not stable and can change between nightly versions, so rust-gpu pins to a specific nightly release.

| Requirement | Value | Purpose |
|-------------|-------|---------|
| Rust Version | nightly-2023-09-30 | Specific nightly version with compatible compiler internals |
| rust-src | Component | Source code for the Rust standard library |
| rustc-dev | Component | Compiler development tools needed for the SPIR-V backend |
| llvm-tools | Component | LLVM tooling required by the compiler |

### Toolchain Components Diagram

```mermaid
graph TD
    subgraph "Required_Toolchain"
        nightly["Nightly Rust: nightly-2023-09-30"]
        commit["Specific Commit Hash: 8ce4540bd6fe7d58d4bc05f1b137d61937d3cf72"]
        components["Required Components"]
        rust_src["rust-src"]
        rustc_dev["rustc-dev"]
        llvm_tools["llvm-tools"]
    end
    
    nightly --- commit
    nightly --- components
    components --- rust_src
    components --- rustc_dev
    components --- llvm_tools
    
    subgraph "rust_gpu_System"
        codegen["rustc_codegen_spirv"]
        builder["spirv-builder"]
        std["spirv-std"]
    end
    
    rustc_dev -.- codegen
    rust_src -.- std
    codegen -.- builder
```

Sources: [rust-toolchain.toml](), [crates/rustc_codegen_spirv/build.rs:11-15]()

## Setting Up the Toolchain

The rust-gpu repository includes a `rust-toolchain.toml` file that specifies the required toolchain version and components. When you clone the repository or create a project with this file, rustup will automatically use the correct toolchain when working in that directory.

### Automatic Setup Process

```mermaid
flowchart TB
    start["Start"] --> rustup["Install rustup"]
    rustup --> choice{"Using rust-gpu repository?"}
    
    choice -->|"Yes"| repo["rust-toolchain.toml automatically applied"]
    choice -->|"No"| manual["Copy rust-toolchain.toml to your project"]
    
    repo --> build["Run cargo command in directory"]
    manual --> build
    
    build --> check{"Toolchain check passes?"}
    check -->|"Yes"| success["Build continues"]
    check -->|"No"| error["Error: Wrong toolchain detected"]
    
    error --> fix["Install correct toolchain or set RUSTGPU_SKIP_TOOLCHAIN_CHECK=1"]
    fix --> build
```

Sources: [crates/rustc_codegen_spirv/build.rs:34-77]()

### Step-by-Step Instructions

#### Using rustup (Recommended)

1. Install [rustup](https://rustup.rs/) if you haven't already
2. Clone the rust-gpu repository or copy the `rust-toolchain.toml` file to your project
3. Run any cargo command in the directory (e.g., `cargo check`)
4. rustup will automatically download and install the required toolchain

#### Manual Toolchain Installation

If you prefer to manually install the toolchain:

```bash
rustup toolchain install nightly-2023-09-30 --component rust-src rustc-dev llvm-tools
rustup override set nightly-2023-09-30
```

### Verifying Your Toolchain

To verify your toolchain is correctly set up:

```bash
rustc +nightly-2023-09-30 -vV
```

This should display information about the Rust compiler, including the commit hash. The build system will check this hash against the expected value during compilation.

Sources: [crates/rustc_codegen_spirv/build.rs:17-24]()

## Toolchain Verification System

rust-gpu implements a verification system in its build process that checks whether the correct toolchain is being used:

```mermaid
flowchart LR
    build["build.rs execution"] --> 
    extract["Extract current rustc commit hash"] -->
    compare{"Compare with expected hash"}
    compare -->|"Match"| success["Build proceeds"]
    compare -->|"No match"| error["Error: wrong toolchain detected"]
    
    env["RUSTGPU_SKIP_TOOLCHAIN_CHECK"] -.-> skip["Skip verification"]
    skip -.-> success
```

Sources: [crates/rustc_codegen_spirv/build.rs:34-77]()

## Troubleshooting

### Common Errors

#### Wrong Toolchain Version

If you see an error like:

```
error: wrong toolchain detected (found commit hash `...`, expected `...`).
```

This means you're using a different nightly version than required. Follow the setup instructions above to install the correct version.

#### Missing Components

If you encounter errors about missing components, ensure you've installed all required components:

```bash
rustup component add rust-src rustc-dev llvm-tools --toolchain nightly-2023-09-30
```

### Skipping Toolchain Verification

For development or testing purposes, you can skip the toolchain verification by setting the `RUSTGPU_SKIP_TOOLCHAIN_CHECK` environment variable:

```bash
RUSTGPU_SKIP_TOOLCHAIN_CHECK=1 cargo build
```

Alternatively, you can build with the `skip-toolchain-check` feature:

```bash
cargo build --features skip-toolchain-check
```

Note that this is not recommended for general use, as it may lead to compatibility issues.

Sources: [crates/rustc_codegen_spirv/build.rs:52-54]()

---

# Page: Creating a Shader Crate

# Creating a Shader Crate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy_docs.yml](.github/workflows/deploy_docs.yml)
- [docs/.gitignore](docs/.gitignore)
- [docs/book.toml](docs/book.toml)
- [docs/src/SUMMARY.md](docs/src/SUMMARY.md)
- [docs/src/building-rust-gpu.md](docs/src/building-rust-gpu.md)
- [docs/src/image.md](docs/src/image.md)
- [docs/src/introduction.md](docs/src/introduction.md)
- [docs/src/publishing-rust-gpu.md](docs/src/publishing-rust-gpu.md)
- [docs/src/spirv-minimization.md](docs/src/spirv-minimization.md)
- [docs/src/writing-shader-crates.md](docs/src/writing-shader-crates.md)
- [examples/runners/cpu/src/main.rs](examples/runners/cpu/src/main.rs)
- [examples/runners/wgpu/builder/src/main.rs](examples/runners/wgpu/builder/src/main.rs)
- [examples/shaders/compute-shader/Cargo.toml](examples/shaders/compute-shader/Cargo.toml)
- [examples/shaders/compute-shader/src/lib.rs](examples/shaders/compute-shader/src/lib.rs)
- [examples/shaders/mouse-shader/Cargo.toml](examples/shaders/mouse-shader/Cargo.toml)
- [examples/shaders/shared/Cargo.toml](examples/shaders/shared/Cargo.toml)
- [examples/shaders/shared/src/lib.rs](examples/shaders/shared/src/lib.rs)
- [examples/shaders/simplest-shader/Cargo.toml](examples/shaders/simplest-shader/Cargo.toml)
- [examples/shaders/simplest-shader/src/lib.rs](examples/shaders/simplest-shader/src/lib.rs)
- [examples/shaders/sky-shader/Cargo.toml](examples/shaders/sky-shader/Cargo.toml)
- [examples/shaders/sky-shader/src/lib.rs](examples/shaders/sky-shader/src/lib.rs)
- [tests/deps-helper/Cargo.toml](tests/deps-helper/Cargo.toml)

</details>



This guide walks through the process of creating a shader crate in rust-gpu from scratch. A shader crate is a Rust library that compiles to SPIR-V (Standard Portable Intermediate Representation - Vulkan) for execution on GPUs. For information about setting up the toolchain environment, see [Toolchain Setup](#2.1).

## What is a Shader Crate?

A shader crate is a special Rust crate that:
- Compiles to SPIR-V instead of native code
- Uses the `spirv-std` library for GPU programming primitives
- Runs in a `no_std` environment (no operating system)
- Exposes entry points decorated with special SPIR-V attributes

```mermaid
flowchart LR
    subgraph "Shader Crate"
        direction TB
        lib["lib.rs with entry points"]
        deps["#![no_std] + spirv-std"]
        attrs["#[spirv(...)] attributes"]
    end
    
    subgraph "Build Process"
        builder["spirv-builder"]
        backend["rustc_codegen_spirv"]
    end
    
    subgraph "Output"
        spv["SPIR-V Module (.spv)"]
    end
    
    lib --> builder
    deps --> lib
    attrs --> lib
    builder --> backend
    backend --> spv
    
    shader_crate["Shader Crate"] -.-> lib
```

Sources: [docs/src/writing-shader-crates.md:147-171](), [examples/shaders/sky-shader/Cargo.toml:1-16](), [examples/shaders/simplest-shader/Cargo.toml:1-16]()

## Setting Up a Shader Crate

### 1. Create a New Crate

Start by creating a new library crate:

```bash
cargo new --lib my-shader
cd my-shader
```

### 2. Configure Cargo.toml

Your `Cargo.toml` file needs specific configuration to work as a shader crate:

```toml
[lib]
crate-type = ["dylib"]

[dependencies]
spirv-std = "0.9"
```

The `"dylib"` crate type is essential for the rust-gpu compiler to generate SPIR-V output.

Sources: [docs/src/writing-shader-crates.md:149-157](), [examples/shaders/simplest-shader/Cargo.toml:10-14](), [examples/shaders/sky-shader/Cargo.toml:10-15]()

## Writing Shader Code

### Basic Structure

All shader crates require a similar basic structure:

1. The `no_std` attribute (since shaders don't run on an OS)
2. The `spirv` attribute imported and made visible
3. One or more entry point functions with SPIR-V attributes

Here's a minimal structure for a fragment shader:

```rust
#![no_std]

use spirv_std::spirv;
use spirv_std::glam::{vec4, Vec4};

#[spirv(fragment)]
pub fn main_fs(output: &mut Vec4) {
    *output = vec4(1.0, 0.0, 0.0, 1.0);  // Output red color
}
```

Sources: [docs/src/writing-shader-crates.md:147-171](), [examples/shaders/simplest-shader/src/lib.rs:1-11]()

### Shader Entry Points

Rust-gpu supports different types of shader entry points through attributes:

```mermaid
graph TD
    subgraph "Shader Entry Points"
        fragment["#[spirv(fragment)]"]
        vertex["#[spirv(vertex)]"]
        compute["#[spirv(compute(threads(x,y,z)))]"]
    end
    
    subgraph "Common Parameters"
        frag_params["
          - output: &mut Vec4
          - #[spirv(frag_coord)] in_frag_coord: Vec4
          - #[spirv(push_constant)] constants: &ShaderConstants
        "]
        
        vertex_params["
          - #[spirv(vertex_index)] vert_idx: i32
          - #[spirv(position)] position: &mut Vec4
        "]
        
        compute_params["
          - #[spirv(global_invocation_id)] id: UVec3
          - #[spirv(storage_buffer, descriptor_set = 0, binding = 0)] buffer: &mut [T]
        "]
    end
    
    fragment --> frag_params
    vertex --> vertex_params
    compute --> compute_params
```

Sources: [examples/shaders/sky-shader/src/lib.rs:161-182](), [examples/shaders/compute-shader/src/lib.rs:31-39](), [examples/shaders/simplest-shader/src/lib.rs:8-24]()

### Shader Types

#### Fragment Shader

Fragment shaders process each pixel and output a color:

```rust
#[spirv(fragment)]
pub fn main_fs(output: &mut Vec4) {
    *output = vec4(1.0, 0.0, 0.0, 1.0);  // Red color
}
```

Sources: [examples/shaders/simplest-shader/src/lib.rs:8-11]()

#### Vertex Shader

Vertex shaders process each vertex in a mesh:

```rust
#[spirv(vertex)]
pub fn main_vs(
    #[spirv(vertex_index)] vert_id: i32,
    #[spirv(position)] out_pos: &mut Vec4,
) {
    // Position vertices in a triangle
    *out_pos = vec4(
        (vert_id - 1) as f32,
        ((vert_id & 1) * 2 - 1) as f32,
        0.0,
        1.0,
    );
}
```

Sources: [examples/shaders/simplest-shader/src/lib.rs:13-24]()

#### Compute Shader

Compute shaders run parallel computations:

```rust
#[spirv(compute(threads(64)))]
pub fn main_cs(
    #[spirv(global_invocation_id)] id: UVec3,
    #[spirv(storage_buffer, descriptor_set = 0, binding = 0)] buffer: &mut [u32],
) {
    let index = id.x as usize;
    buffer[index] = process(buffer[index]);
}
```

Sources: [examples/shaders/compute-shader/src/lib.rs:32-39]()

## Building and Using Shader Crates

There are two main ways to build shader crates in rust-gpu:

### 1. Using spirv-builder (Recommended)

The `spirv-builder` approach is recommended for integrating shaders into larger applications:

```mermaid
flowchart TB
    subgraph "Host Application"
        build_rs["build.rs"]
        main_rs["main.rs"]
        include["include_bytes!(env!('shader_crate.spv'))"]
    end
    
    subgraph "Shader Crate"
        shader_code["Shader Code (Rust)"]
    end
    
    subgraph "Build Process"
        spirv_builder["SpirvBuilder::new(path, target)"]
        rustc_spirv["rustc_codegen_spirv"]
    end
    
    build_rs --> spirv_builder
    spirv_builder --> rustc_spirv
    shader_code --> rustc_spirv
    rustc_spirv --> spv_module["SPIR-V Module (.spv)"]
    spv_module --> include
    include --> main_rs
```

To use this approach:

1. Add `spirv-builder` as a build dependency:

```toml
[build-dependencies]
spirv-builder = "0.9"
```

2. Create a `build.rs` file in your project root:

```rust
use spirv_builder::{MetadataPrintout, SpirvBuilder};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    SpirvBuilder::new("path/to/shader/crate", "spirv-unknown-vulkan1.1")
        .print_metadata(MetadataPrintout::Full)
        .build()?;
    Ok(())
}
```

3. Include the compiled shader in your main code:

```rust
const SHADER: &[u8] = include_bytes!(env!("shader_crate.spv"));
```

Sources: [docs/src/writing-shader-crates.md:33-96](), [examples/runners/wgpu/builder/src/main.rs:1-26]()

### 2. Using .cargo/config

For standalone shader development, you can use a custom `.cargo/config`:

1. Build the rust-gpu compiler
2. Create a `.cargo/config` file in your shader crate:

```toml
[build]
target = "spirv-unknown-spv1.3"
rustflags = [
    "-Zcodegen-backend=<path_to_librustc_codegen_spirv>",
    "-Zbinary-dep-depinfo",
    "-Csymbol-mangling-version=v0",
    "-Zcrate-attr=feature(register_tool)",
    "-Zcrate-attr=register_tool(rust_gpu)"
]

[unstable]
build-std=["core"]
build-std-features=["compiler-builtins-mem"]
```

3. Build with normal cargo commands:

```bash
cargo build
```

Sources: [docs/src/writing-shader-crates.md:98-143]()

## Example Shader Crates

### Simplest Shader

A minimal shader that outputs red color:

```rust
#![no_std]
use spirv_std::spirv;
use spirv_std::glam::{vec4, Vec4};

#[spirv(fragment)]
pub fn main_fs(output: &mut Vec4) {
    *output = vec4(1.0, 0.0, 0.0, 1.0);
}
```

Sources: [examples/shaders/simplest-shader/src/lib.rs:1-11]()

### Sky Shader

A more complex shader that renders a sky with atmospheric scattering:

```rust
#[spirv(fragment)]
pub fn main_fs(
    #[spirv(frag_coord)] in_frag_coord: Vec4,
    #[spirv(push_constant)] constants: &ShaderConstants,
    output: &mut Vec4,
    #[spirv(spec_constant(id = 0x5007, default = 100))] sun_intensity_extra_spec_const_factor: u32,
) {
    let frag_coord = vec2(in_frag_coord.x, in_frag_coord.y);
    *output = fs(constants, frag_coord, sun_intensity_extra_spec_const_factor);
}
```

Sources: [examples/shaders/sky-shader/src/lib.rs:161-172]()

### Compute Shader

A compute shader that calculates the Collatz sequence:

```rust
#[spirv(compute(threads(64)))]
pub fn main_cs(
    #[spirv(global_invocation_id)] id: UVec3,
    #[spirv(storage_buffer, descriptor_set = 0, binding = 0)] prime_indices: &mut [u32],
) {
    let index = id.x as usize;
    prime_indices[index] = collatz(prime_indices[index]).unwrap_or(u32::MAX);
}
```

Sources: [examples/shaders/compute-shader/src/lib.rs:32-39]()

## Common Shader Patterns

### Push Constants

Push constants allow passing small amounts of data to shaders efficiently:

```rust
#[derive(Copy, Clone, Pod, Zeroable)]
#[repr(C)]
pub struct ShaderConstants {
    pub width: u32,
    pub height: u32,
    pub time: f32,
    // More fields...
}

#[spirv(fragment)]
pub fn main_fs(
    #[spirv(push_constant)] constants: &ShaderConstants,
    // Other parameters...
) {
    // Use constants...
}
```

Sources: [examples/shaders/shared/src/lib.rs:17-40](), [examples/shaders/sky-shader/src/lib.rs:161-172]()

### Specialization Constants

Specialization constants allow compile-time customization of shaders:

```rust
#[spirv(fragment)]
pub fn main_fs(
    // Other parameters...
    #[spirv(spec_constant(id = 0x5007, default = 100))] spec_value: u32,
) {
    // Use spec_value...
}
```

Sources: [examples/shaders/sky-shader/src/lib.rs:167-168]()

## Summary

Creating a shader crate in rust-gpu involves:

1. Setting up a crate with the correct configuration (`dylib` crate-type)
2. Adding `spirv-std` as a dependency
3. Using `#![no_std]` and the `spirv` attribute
4. Writing shader functions with appropriate SPIR-V attributes
5. Building the crate using either `spirv-builder` or a custom `.cargo/config`

This allows you to write GPU shaders in Rust, leveraging the language's safety and abstraction features while targeting GPU hardware through SPIR-V.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/rustc_codegen_spirv/Cargo.toml](crates/rustc_codegen_spirv/Cargo.toml)
- [crates/rustc_codegen_spirv/src/lib.rs](crates/rustc_codegen_spirv/src/lib.rs)
- [crates/rustc_codegen_spirv/src/link.rs](crates/rustc_codegen_spirv/src/link.rs)
- [crates/rustc_codegen_spirv/src/linker/mod.rs](crates/rustc_codegen_spirv/src/linker/mod.rs)
- [crates/rustc_codegen_spirv/src/linker/test.rs](crates/rustc_codegen_spirv/src/linker/test.rs)
- [crates/spirv-builder/Cargo.toml](crates/spirv-builder/Cargo.toml)
- [crates/spirv-builder/README.md](crates/spirv-builder/README.md)
- [crates/spirv-builder/src/lib.rs](crates/spirv-builder/src/lib.rs)
- [crates/spirv-std/Cargo.toml](crates/spirv-std/Cargo.toml)
- [crates/spirv-std/macros/Cargo.toml](crates/spirv-std/macros/Cargo.toml)
- [crates/spirv-std/shared/Cargo.toml](crates/spirv-std/shared/Cargo.toml)
- [examples/multibuilder/Cargo.toml](examples/multibuilder/Cargo.toml)
- [tests/Cargo.toml](tests/Cargo.toml)
- [tests/src/main.rs](tests/src/main.rs)

</details>



This document explains the high-level architecture of rust-gpu, detailing how the core components work together to compile Rust code into SPIR-V shaders. For information about specific components like the SPIR-V code generator, see [rustc_codegen_spirv](#3.1) or for details about the standard library, see [spirv-std](#3.3).

## System Overview

Rust-GPU consists of three primary components that work together to enable writing GPU shaders in Rust:

1. **rustc_codegen_spirv**: A Rust compiler backend that translates Rust code to SPIR-V
2. **spirv-builder**: A build system tool that integrates with Cargo to compile shaders
3. **spirv-std**: A standard library for writing SPIR-V shaders in Rust, with associated macros

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "Rust-GPU Core Components"
        rustc_spirv["rustc_codegen_spirv"]
        spirv_builder["spirv-builder"]
        spirv_std["spirv-std"]
        spirv_std_macros["spirv-std-macros"]
    end
    
    subgraph "User Components"
        shader_crate["Shader Crate"]
        runner_app["Runner Application"]
    end
    
    rustc["rustc"] --> rustc_spirv
    
    shader_crate --> spirv_std
    spirv_std --> spirv_std_macros
    
    runner_app --> spirv_builder
    spirv_builder --> |"invokes"| rustc_spirv
    
    rustc_spirv --> |"generates"| spv_module["SPIR-V Module"]
    
    spv_module --> |"used by"| runner_app
```

Sources: [Cargo.toml:15-24](crates/rustc_codegen_spirv/Cargo.toml:15-24), [crates/rustc_codegen_spirv/src/lib.rs:1-17](crates/rustc_codegen_spirv/src/lib.rs:1-17)

## Compilation Flow

The rust-gpu compilation process transforms Rust code into SPIR-V modules through several stages:

```mermaid
flowchart LR
    subgraph "Build Process"
        shader["Shader Source"] --> build_rs["build.rs"]
        build_rs --> spirv_builder["SpirvBuilder"]
        spirv_builder --> |"invokes"| rustc["rustc"]
        rustc --> |"loads"| backend["rustc_codegen_spirv"]
    end
    
    backend --> |"generates"| spirv_raw["Raw SPIR-V"]
    
    subgraph "Linker Pipeline"
        spirv_raw --> linker["Linker"]
        
        linker --> inline["Inliner"]
        inline --> specializer["Specializer"]
        specializer --> remove_dupes["Remove Duplicates"]
        remove_dupes --> import_export["Import/Export Link"]
        import_export --> dead_code["Dead Code Elimination"]
        dead_code --> spirt["SPIR-T Optimization"]
    end
    
    spirt --> |"produces"| final_spirv["Final SPIR-V Module"]
```

Sources: [crates/rustc_codegen_spirv/src/link.rs:32-107](crates/rustc_codegen_spirv/src/link.rs:32-107), [crates/rustc_codegen_spirv/src/linker/mod.rs:152-220](crates/rustc_codegen_spirv/src/linker/mod.rs:152-220)

## Core Components

### rustc_codegen_spirv

The `rustc_codegen_spirv` crate is a Rust compiler backend plugin that translates Rust code into SPIR-V binary format. It integrates with the Rust compiler (`rustc`) and implements the `CodegenBackend` trait.

```mermaid
classDiagram
    class SpirvCodegenBackend {
        +codegen_crate() Box~Any~
        +link() Result
        +compile_codegen_unit() ModuleCodegen
    }
    
    class CodegenCx {
        +tcx: TyCtxt
        +builder: BuilderSpirv
        +type_cache: TypeCache
        +zombie_decorations: Map
        +emit_global()
        +lookup_type()
        +finalize_module()
    }
    
    class Builder {
        +cx: CodegenCx
        +basic_block: BasicBlock
        +emit()
        +build_instructions()
    }
    
    CodegenBackend <|-- SpirvCodegenBackend
    SpirvCodegenBackend -- CodegenCx : uses
    CodegenCx -- Builder : contains
```

The backend handles:
- Translating Rust HIR/MIR into SPIR-V instructions
- Managing type translation between Rust and SPIR-V
- Optimizing and linking the resulting SPIR-V modules

Sources: [crates/rustc_codegen_spirv/src/lib.rs:195-249](crates/rustc_codegen_spirv/src/lib.rs:195-249), [crates/rustc_codegen_spirv/src/lib.rs:391-412](crates/rustc_codegen_spirv/src/lib.rs:391-412)

### spirv-builder

`spirv-builder` provides the build system integration for compiling Rust shader crates into SPIR-V modules. It offers a simple API for configuring the compilation process.

```mermaid
classDiagram
    class SpirvBuilder {
        +path_to_crate: PathBuf
        +print_metadata: MetadataPrintout
        +release: bool
        +target: String
        +multimodule: bool
        +spirv_metadata: SpirvMetadata
        +shader_panic_strategy: ShaderPanicStrategy
        +build() Result
    }
    
    class MetadataPrintout {
        <<enum>>
        None
        DependencyOnly
        Full
    }
    
    class SpirvMetadata {
        <<enum>>
        None
        NameVariables
        Full
    }
    
    class ShaderPanicStrategy {
        <<enum>>
        SilentExit
        DebugPrintfThenExit
        UNSOUND_DO_NOT_USE_UndefinedBehaviorViaUnreachable
    }
    
    SpirvBuilder -- MetadataPrintout : uses
    SpirvBuilder -- SpirvMetadata : uses
    SpirvBuilder -- ShaderPanicStrategy : uses
```

`SpirvBuilder` handles:
- Setting up the compilation environment for shader crates
- Invoking `rustc` with the SPIR-V codegen backend
- Configuring optimization levels and debug information
- Supporting multi-module compilation for different shader entry points

Sources: [crates/spirv-builder/src/lib.rs:118-316](crates/spirv-builder/src/lib.rs:118-316), [crates/spirv-builder/src/lib.rs:258-309](crates/spirv-builder/src/lib.rs:258-309)

### spirv-std and spirv-std-macros

`spirv-std` provides a standard library for writing SPIR-V shaders in Rust, with types and functions that map to SPIR-V capabilities.

`spirv-std-macros` contains procedural macros used by `spirv-std`, including the `spirv` attribute macro that marks functions as shader entry points and provides SPIR-V-specific attributes.

Key components of the standard library include:
- Vector and matrix types that map to SPIR-V vector/matrix operations
- Image and texture handling primitives
- SPIR-V intrinsics and built-in variables
- Memory and synchronization primitives

Sources: [crates/spirv-std/Cargo.toml:1-28](crates/spirv-std/Cargo.toml:1-28), [crates/spirv-std/macros/Cargo.toml:1-21](crates/spirv-std/macros/Cargo.toml:1-21)

## Linking Process

The linker is a critical component that processes the raw SPIR-V modules produced by the codegen backend:

```mermaid
flowchart TD
    subgraph "Linker Phases"
        input["Input Modules"] --> merge["Merge Modules"]
        merge --> remove_dups["Remove Duplicates"]
        remove_dups --> link_pairs["Link Import/Export Pairs"]
        link_pairs --> check["Check Fragment Instructions"]
        check --> process_params["Process Parameters"]
        process_params --> zombies["Report/Remove Zombies"]
        zombies --> storage_classes["Infer Storage Classes"]
        storage_classes --> mem2reg["Memory to Register Conversion"]
        mem2reg --> inline["Inline Functions"]
        inline --> dce["Dead Code Elimination"]
        inline --> spirt["SPIR-T Optimizations"]
    end
    
    spirt --> validation["SPIR-V Validation"]
    validation --> final_output["Final SPIR-V Module(s)"]
```

The linking process includes several key phases:

1. **Module Merging**: Multiple SPIR-V modules are combined into a single module
2. **Duplicate Removal**: Redundant declarations are eliminated
3. **Import/Export Resolution**: Linking import declarations with their corresponding exports
4. **Storage Class Inference**: Generic storage classes are specialized to concrete ones
5. **Function Inlining**: Critical for handling pointers correctly
6. **Optimization**: Dead code elimination and various peephole optimizations
7. **SPIR-T Transformation**: Advanced optimization using the SPIR-T framework

Sources: [crates/rustc_codegen_spirv/src/linker/mod.rs:152-466](crates/rustc_codegen_spirv/src/linker/mod.rs:152-466), [crates/rustc_codegen_spirv/src/link.rs:141-217](crates/rustc_codegen_spirv/src/link.rs:141-217)

## Code Generation Details

The code generation process translates Rust MIR into SPIR-V:

```mermaid
flowchart LR
    subgraph "Code Generation"
        mir["Rust MIR"] --> codegen_cx["CodegenCx"]
        codegen_cx --> builder["Builder"]
        builder --> instructions["SPIR-V Instructions"]
    end
    
    subgraph "Type Translation"
        rust_types["Rust Types"] --> type_cache["Type Cache"]
        type_cache --> spirv_types["SPIR-V Types"]
    end
    
    instructions --> module["SPIR-V Module"]
    spirv_types --> module
```

Key components in code generation:

1. **CodegenCx**: The main context for code generation, containing:
   - Type cache for mapping Rust types to SPIR-V types
   - References to compiler type context and codegen unit
   - Tracking of special decorations and custom instructions

2. **Builder**: Generates SPIR-V instructions based on Rust MIR:
   - Creates basic blocks and control flow structures
   - Implements arithmetic and logical operations
   - Handles function calls and return values

3. **Type Translation**: Maps Rust types to SPIR-V equivalents:
   - Primitive types (integers, floats, booleans)
   - Composite types (structs, arrays)
   - Pointer types with storage classes

Sources: [crates/rustc_codegen_spirv/src/lib.rs:402-466](crates/rustc_codegen_spirv/src/lib.rs:402-466), [crates/rustc_codegen_spirv/src/codegen_cx.rs](crates/rustc_codegen_spirv/src/codegen_cx.rs)

## Configuration and Customization

The Rust-GPU system provides various options to customize the compilation process:

| Configuration Area | Available Options | Description |
|-------------------|-------------------|-------------|
| **Optimization** | Release/Debug mode | Controls optimization level of generated SPIR-V |
| **Metadata** | None/NameVariables/Full | Controls debug information in output |
| **Panic Handling** | SilentExit/DebugPrintfThenExit | Determines how shader panics are handled |
| **Validation** | Various relaxation flags | Controls SPIR-V validation strictness |
| **Binding Preservation** | preserve_bindings | Retains resource binding indices |
| **Multi-module** | multimodule flag | Creates separate modules per entry point |

Users can configure these options via the `SpirvBuilder` API or through environment variables like `RUSTGPU_RUSTFLAGS` and `RUSTGPU_CODEGEN_ARGS`.

Sources: [crates/spirv-builder/src/lib.rs:154-256](crates/spirv-builder/src/lib.rs:154-256), [crates/rustc_codegen_spirv/src/linker/mod.rs:38-69](crates/rustc_codegen_spirv/src/linker/mod.rs:38-69)

## Testing Architecture

The project includes a comprehensive testing system to verify the correctness of the compiler backend and generated SPIR-V:

```mermaid
flowchart TD
    subgraph "Test Types"
        ui_tests["UI Tests"]
        compiletests["Compile Tests"]
        example_shaders["Example Shaders"]
        runners["Runner Applications"]
    end
    
    ui_tests --> test_runner["Test Runner"]
    compiletests --> test_runner
    
    test_runner --> backend["rustc_codegen_spirv"]
    
    example_shaders --> examples["Example Applications"]
    runners --> examples
    examples --> |"validate functionality"| backend
```

Testing components include:
- UI tests that verify error messages and compiler behavior
- Compiletests that ensure correct SPIR-V generation
- Example shaders demonstrating various features
- Runner applications that execute shaders on different backends (wgpu, ash, CPU)

Sources: [tests/src/main.rs:54-116](tests/src/main.rs:54-116), [tests/Cargo.toml:1-20](tests/Cargo.toml:1-20)

## Conclusion

The Rust-GPU architecture provides a complete pipeline for compiling Rust code to SPIR-V shaders:
- The `rustc_codegen_spirv` backend handles the core compilation tasks
- `spirv-builder` provides a convenient build system integration
- `spirv-std` offers a shader-oriented standard library
- The linking process performs crucial transformations and optimizations

This architecture enables writing GPU shaders in Rust with the benefits of strong typing, safety features, and modern language capabilities, while generating efficient SPIR-V code that can run on various graphics APIs.

---

# Page: rustc_codegen_spirv

# rustc_codegen_spirv

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_spirv/src/builder/builder_methods.rs](crates/rustc_codegen_spirv/src/builder/builder_methods.rs)
- [crates/rustc_codegen_spirv/src/builder/mod.rs](crates/rustc_codegen_spirv/src/builder/mod.rs)
- [crates/rustc_codegen_spirv/src/builder_spirv.rs](crates/rustc_codegen_spirv/src/builder_spirv.rs)
- [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs](crates/rustc_codegen_spirv/src/codegen_cx/mod.rs)
- [crates/rustc_codegen_spirv/src/lib.rs](crates/rustc_codegen_spirv/src/lib.rs)
- [crates/rustc_codegen_spirv/src/link.rs](crates/rustc_codegen_spirv/src/link.rs)
- [crates/rustc_codegen_spirv/src/linker/mod.rs](crates/rustc_codegen_spirv/src/linker/mod.rs)
- [crates/rustc_codegen_spirv/src/linker/test.rs](crates/rustc_codegen_spirv/src/linker/test.rs)
- [crates/spirv-builder/src/lib.rs](crates/spirv-builder/src/lib.rs)
- [tests/src/main.rs](tests/src/main.rs)

</details>



This page provides detailed documentation for the `rustc_codegen_spirv` crate, which is the core compiler backend in the Rust-GPU project that translates Rust code to SPIR-V (Standard Portable Intermediate Representation - Vulkan). For information about the high-level architecture of Rust-GPU, see [Core Architecture](#3). For details about how to build shaders, see [spirv-builder](#3.2).

## Overview

The `rustc_codegen_spirv` crate implements a custom backend for the Rust compiler that emits SPIR-V bytecode instead of machine code. It integrates with `rustc` as a plugin using the Rust compiler's backend API, transforming Rust's Mid-level Intermediate Representation (MIR) into valid SPIR-V modules that can be executed on GPUs.

```mermaid
flowchart TB
    subgraph "Compilation Flow"
        rustc["rustc"]
        rustc_codegen_spirv["rustc_codegen_spirv"]
        mir["MIR"]
        spirv["SPIR-V Module"]
        
        rustc -->|"produces"| mir
        mir -->|"translated by"| rustc_codegen_spirv
        rustc_codegen_spirv -->|"generates"| spirv
    end
```

Sources: [crates/rustc_codegen_spirv/src/lib.rs:1-17](), [crates/rustc_codegen_spirv/src/lib.rs:194-285]()

## Architecture

`rustc_codegen_spirv` is structured around several key components that work together to transform Rust code into SPIR-V:

```mermaid
classDiagram
    class SpirvCodegenBackend {
        +codegen_crate()
        +compile_codegen_unit()
    }
    
    class CodegenCx {
        +tcx: TyCtxt
        +builder: BuilderSpirv
        +type_cache: TypeCache
        +instances: Map~Instance, SpirvValue~
        +zombie_decorations: Map~Word, Decoration~
    }
    
    class Builder {
        +cx: CodegenCx
        +cursor: BuilderCursor
        +current_fn: Function
        +basic_block: BasicBlock
        +emit()
    }
    
    class BuilderSpirv {
        +builder: RefCell~Builder~
        +const_to_id: RefCell~Map~
        +id_to_const: RefCell~Map~
    }
    
    class Linker {
        +link()
        +optimize()
        +specialize()
    }
    
    SpirvCodegenBackend --> CodegenCx: creates
    CodegenCx --> BuilderSpirv: contains
    CodegenCx ..> Builder: creates
    SpirvCodegenBackend --> Linker: uses
```

Sources: [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs:38-212](), [crates/rustc_codegen_spirv/src/builder/mod.rs:38-44](), [crates/rustc_codegen_spirv/src/builder_spirv.rs:38-417](), [crates/rustc_codegen_spirv/src/lib.rs:193-466]()

### SpirvCodegenBackend

The `SpirvCodegenBackend` is the entry point for the Rust compiler. It implements the `CodegenBackend` trait, allowing the Rust compiler to use it as a plugin. This component coordinates the overall compilation process.

Key responsibilities:
- Plugging into the Rust compiler infrastructure
- Processing MIR (Mid-level IR) into SPIR-V modules
- Coordinating the various compilation phases

Sources: [crates/rustc_codegen_spirv/src/lib.rs:193-284](), [crates/rustc_codegen_spirv/src/lib.rs:402-466]()

### CodegenCx

The `CodegenCx` (Code Generation Context) is the central data structure that manages the compilation of a single code generation unit. It maintains the state necessary for code generation and serves as a bridge between the Rust compiler's representation and SPIR-V.

Key members:
- `tcx`: The type context from rustc
- `builder`: The SPIR-V builder for generating instructions
- `instances`: A map of Rust instances to their SPIR-V values
- `type_cache`: A cache of translated types
- `zombie_decorations`: Invalid SPIR-V constructs that will be removed later

Key operations:
- Managing SPIR-V types and values
- Handling "zombie" values (invalid SPIR-V that will be stripped later)
- Providing utilities for emitting SPIR-V instructions

Sources: [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs:38-212](), [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs:733-763]()

### Builder

The `Builder` is responsible for emitting SPIR-V instructions within a specific function and basic block context. It implements various code generation traits from `rustc_codegen_ssa`.

Key responsibilities:
- Generating SPIR-V instructions for various Rust operations
- Managing function and basic block contexts
- Implementing the `BuilderMethods` trait for code generation

Sources: [crates/rustc_codegen_spirv/src/builder/mod.rs:38-95](), [crates/rustc_codegen_spirv/src/builder/builder_methods.rs:153-367]()

### BuilderSpirv

`BuilderSpirv` is the low-level SPIR-V builder that directly interacts with the `rspirv` crate to create SPIR-V instructions. It manages the actual SPIR-V module being constructed.

Key responsibilities:
- Managing the `rspirv` builder
- Handling constants and types
- Building the SPIR-V module structure

Sources: [crates/rustc_codegen_spirv/src/builder_spirv.rs:416-585]()

### Linker

The linker processes the generated SPIR-V modules, applying various optimizations and transformations to create the final output. It handles linking multiple modules, resolving imports/exports, and running optimization passes.

Key responsibilities:
- Merging multiple SPIR-V modules
- Eliminating duplicate declarations
- Applying optimization passes
- Ensuring valid SPIR-V output

Sources: [crates/rustc_codegen_spirv/src/linker/mod.rs:152-596]()

## Compilation Pipeline

The compilation process in `rustc_codegen_spirv` follows several stages to transform Rust code into valid SPIR-V:

```mermaid
flowchart TB
    rustc["rustc"]
    backend["SpirvCodegenBackend"]
    mir["MIR"]
    codegenCx["CodegenCx"]
    builder["Builder"]
    spirvModule["SPIR-V Module"]
    linker["Linker"]
    optimized["Optimized SPIR-V"]
    
    rustc -->|"invokes"| backend
    rustc -->|"generates"| mir
    backend -->|"creates"| codegenCx
    codegenCx -->|"uses"| builder
    mir -->|"translated by"| builder
    builder -->|"builds"| spirvModule
    spirvModule -->|"processed by"| linker
    linker -->|"produces"| optimized
```

Sources: [crates/rustc_codegen_spirv/src/lib.rs:402-466](), [crates/rustc_codegen_spirv/src/linker/mod.rs:152-596]()

### 1. Backend Initialization

The process begins when the Rust compiler invokes the SPIR-V backend through the `compile_codegen_unit` function of `SpirvCodegenBackend`. This creates a `CodegenCx` for the current compilation unit.

Sources: [crates/rustc_codegen_spirv/src/lib.rs:402-414]()

### 2. Pre-Definition Phase

During the pre-definition phase, the backend iterates through all mono items (functions, statics, etc.) and creates skeleton definitions for them. This allows for forward references in the generated code.

```
For each mono_item:
  - Create a pre-definition in the SPIR-V module
  - Register in the CodegenCx's instances map
```

Sources: [crates/rustc_codegen_spirv/src/lib.rs:428-433]()

### 3. Definition Phase

The definition phase fills out the actual implementations for all the pre-defined items, generating the SPIR-V instructions that implement their behavior.

```
For each mono_item:
  - Generate the SPIR-V instructions that implement its behavior
  - Use the Builder to emit instructions in the correct context
```

Sources: [crates/rustc_codegen_spirv/src/lib.rs:435-443]()

### 4. Module Finalization

Once all items are defined, the `CodegenCx` finalizes the SPIR-V module, ensuring that all instructions are properly ordered and all references are valid.

Sources: [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs:200-214]()

### 5. Linking

The linker receives the generated SPIR-V modules and applies a series of transformations and optimizations:

1. **Merging** - Combining multiple input modules
2. **Duplicate Removal** - Eliminating redundant declarations
3. **Import/Export Resolution** - Connecting imports to their corresponding exports
4. **Optimization Passes** - Applying various optimizations:
   - Inlining
   - Dead code elimination
   - Memory-to-register promotion
   - Type specialization
   - Many others

Sources: [crates/rustc_codegen_spirv/src/linker/mod.rs:152-596](), [crates/rustc_codegen_spirv/src/link.rs:32-109]()

## SPIR-V Type System

One of the key responsibilities of `rustc_codegen_spirv` is mapping Rust's type system to SPIR-V's type system. This is handled primarily through the `SpirvType` enum and associated methods.

### Type Mapping

| Rust Type | SPIR-V Type |
|-----------|-------------|
| `bool` | `OpTypeBool` |
| Integers | `OpTypeInt` with width and signedness |
| Floats | `OpTypeFloat` with width |
| Arrays | `OpTypeArray` with element type and size |
| Slices | `OpTypeRuntimeArray` with element type |
| Structs | `OpTypeStruct` with field types |
| Pointers | `OpTypePointer` with pointee type |
| Functions | `OpTypeFunction` with return and parameter types |

Sources: [crates/rustc_codegen_spirv/src/spirv_type.rs](), [crates/rustc_codegen_spirv/src/abi.rs]()

### Zombie System

A unique feature of `rustc_codegen_spirv` is its "zombie" system, which handles invalid SPIR-V constructs that can't be directly represented. Rather than failing compilation, the backend marks these constructs as "zombies" and continues compiling. At the end of compilation, anything that transitively references a zombie value is stripped from the binary.

This approach allows for more graceful handling of unsupported features and better error messages for users.

```mermaid
flowchart TD
    rustValue["Rust Value"]
    validTest{"Can be represented\nin SPIR-V?"}
    normalCode["Normal SPIR-V code"]
    zombieCode["Zombie SPIR-V code"]
    finalModule["Final SPIR-V Module"]
    
    rustValue --> validTest
    validTest -->|"Yes"| normalCode
    validTest -->|"No"| zombieCode
    normalCode --> finalModule
    zombieCode -->|"stripped if reachable"| finalModule
```

Sources: [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs:172-198](), [crates/rustc_codegen_spirv/src/linker/zombies.rs]()

## Extending and Debugging

`rustc_codegen_spirv` includes several features for extending its capabilities and debugging generated code:

### Command-Line Arguments

The backend supports various command-line arguments (passed through `RUSTGPU_CODEGEN_ARGS` or `-C llvm-args`) to control its behavior:

- Controlling SPIR-V validation (`--no-spirv-val`)
- Enabling/disabling optimization (`--no-spirv-opt`)
- Controlling metadata inclusion (`--spirv-metadata`)
- Debugging options (`--disassemble`, `--dump-mir`, etc.)

Sources: [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs:269-602]()

### Compilation Hooks

The backend provides hooks for modifying the compilation process, such as:

- Custom ABI translation
- Target feature handling
- Attribute processing

Sources: [crates/rustc_codegen_spirv/src/lib.rs:221-229]()

## Conclusion

`rustc_codegen_spirv` is the core component of Rust-GPU that enables writing shaders in Rust. By translating Rust code to SPIR-V, it allows developers to use Rust's safety, abstractions, and tooling when developing GPU code. The backend handles the complexities of mapping Rust's semantics to SPIR-V's requirements, providing a powerful foundation for GPU programming in Rust.

---

# Page: ABI Translation

# ABI Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_spirv/src/abi.rs](crates/rustc_codegen_spirv/src/abi.rs)
- [crates/rustc_codegen_spirv/src/attr.rs](crates/rustc_codegen_spirv/src/attr.rs)
- [crates/rustc_codegen_spirv/src/builder/spirv_asm.rs](crates/rustc_codegen_spirv/src/builder/spirv_asm.rs)
- [crates/rustc_codegen_spirv/src/codegen_cx/constant.rs](crates/rustc_codegen_spirv/src/codegen_cx/constant.rs)
- [crates/rustc_codegen_spirv/src/codegen_cx/declare.rs](crates/rustc_codegen_spirv/src/codegen_cx/declare.rs)
- [crates/rustc_codegen_spirv/src/codegen_cx/entry.rs](crates/rustc_codegen_spirv/src/codegen_cx/entry.rs)
- [crates/rustc_codegen_spirv/src/codegen_cx/type_.rs](crates/rustc_codegen_spirv/src/codegen_cx/type_.rs)
- [crates/rustc_codegen_spirv/src/linker/duplicates.rs](crates/rustc_codegen_spirv/src/linker/duplicates.rs)
- [crates/rustc_codegen_spirv/src/linker/import_export_link.rs](crates/rustc_codegen_spirv/src/linker/import_export_link.rs)
- [crates/rustc_codegen_spirv/src/linker/zombies.rs](crates/rustc_codegen_spirv/src/linker/zombies.rs)
- [crates/rustc_codegen_spirv/src/spirv_type.rs](crates/rustc_codegen_spirv/src/spirv_type.rs)
- [crates/rustc_codegen_spirv/src/symbols.rs](crates/rustc_codegen_spirv/src/symbols.rs)
- [docs/src/codegen-args.md](docs/src/codegen-args.md)
- [tests/ui/lang/consts/nested-ref-in-composite.stderr](tests/ui/lang/consts/nested-ref-in-composite.stderr)
- [tests/ui/lang/core/ptr/allocate_const_scalar.stderr](tests/ui/lang/core/ptr/allocate_const_scalar.stderr)
- [tests/ui/lang/core/ref/zst_member_ref_arg-broken.stderr](tests/ui/lang/core/ref/zst_member_ref_arg-broken.stderr)

</details>



## Purpose and Scope

This document details how Rust types and function calling conventions (Application Binary Interface, or ABI) are translated to SPIR-V equivalents in the rust-gpu compiler backend. This translation layer is a fundamental component that enables Rust code to be executed on GPUs via SPIR-V. For information about the subsequent code generation process that uses these translated types, see [Code Generation](#3.1.2).

## Type Translation System

At the core of the ABI translation system is the `ConvSpirvType` trait, which provides a unified interface for converting Rust types to SPIR-V types.

```mermaid
classDiagram
    class ConvSpirvType {
        <<trait>>
        spirv_type(span: Span, cx: &CodegenCx) -> Word
    }
    
    class TyAndLayout {
        ty: Ty
        abi: Abi
        fields: FieldsShape
        size: Size
        align: Align
    }
    
    class FnAbi {
        args: Vec~ArgAbi~
        ret: ArgAbi
    }
    
    class PointeeTy {
        Ty(TyAndLayout)
        Fn(PolyFnSig)
    }
    
    ConvSpirvType <|.. TyAndLayout : "implements"
    ConvSpirvType <|.. FnAbi : "implements"
    ConvSpirvType <|.. PointeeTy : "implements"
```

The trait is implemented for:

1. `TyAndLayout`: Handles translation of normal Rust types with their layout information
2. `FnAbi`: Handles translation of function signatures
3. `PointeeTy`: Handles types that can be pointed to (used for pointer type translation)

Sources: [crates/rustc_codegen_spirv/src/abi.rs:284-299](). 

## Rust ABI Adjustments

The rust-gpu compiler makes several adjustments to the standard Rust ABI to accommodate SPIR-V's requirements:

```mermaid
flowchart TD
    RustcABI["Rustc ABI"] --> |"ABI Adjustments"| SpirvABI["SPIR-V Compatible ABI"]
    
    RustcABI --> ExternC["extern 'C' functions"]
    ExternC --> Unadjusted["Change to Unadjusted ABI"]
    
    RustcABI --> FnAbiQueries["Function ABI Queries"]
    FnAbiQueries --> Readjust["Readjust Function ABI"]
    
    Readjust --> PreferDirect["Prefer PassMode::Direct"]
    Readjust --> AvoidCast["Avoid PassMode::Cast"]
    Readjust --> HandleZST["Skip zero-sized types"]
    
    Unadjusted --> SpirvABI
    PreferDirect --> SpirvABI
    AvoidCast --> SpirvABI
    HandleZST --> SpirvABI
```

Key adjustments include:

1. Converting `extern "C"` functions to `extern "unadjusted"` to avoid C ABI limitations
2. Readjusting function ABIs to prefer `PassMode::Direct` instead of more complex modes
3. Skipping zero-sized types in parameter lists
4. Avoiding `PassMode::Cast` which isn't supported in SPIR-V

Sources: [crates/rustc_codegen_spirv/src/abi.rs:33-95]().

## Primitive Type Mapping

The translation of primitive Rust types to SPIR-V types follows straightforward mapping rules:

| Rust Type | SPIR-V Type | Notes |
|-----------|-------------|-------|
| `bool` | `OpTypeBool` | Direct mapping |
| `i8`, `u8` | `OpTypeInt 8 [1/0]` | Requires `Int8` capability |
| `i16`, `u16` | `OpTypeInt 16 [1/0]` | Requires `Int16` capability |
| `i32`, `u32` | `OpTypeInt 32 [1/0]` | Core type, always available |
| `i64`, `u64` | `OpTypeInt 64 [1/0]` | Requires `Int64` capability |
| `f32` | `OpTypeFloat 32` | Core type, always available |
| `f64` | `OpTypeFloat 64` | Requires `Float64` capability |

Sources: [crates/rustc_codegen_spirv/src/spirv_type.rs:96-147]().

## Aggregate Type Translation

More complex types like structs, tuples, and arrays follow a structured translation process:

### Struct Translation Process

```mermaid
flowchart TD
    Start["Rust Struct/Tuple"] --> TypeCheck["Check ABI Type"]
    TypeCheck --> |"Aggregate"| ExtractFields["Extract Fields"]
    ExtractFields --> TranslateFields["Translate Field Types"]
    ExtractFields --> CalculateOffsets["Calculate Field Offsets"]
    TranslateFields --> CreateStruct["Create OpTypeStruct"]
    CalculateOffsets --> AddOffsetDecorations["Add Offset Decorations"]
    CreateStruct --> AddFieldNames["Add Field Names"]
    AddFieldNames --> FinalType["Final SPIR-V Type"]
```

The translation process for structs:
1. Extracts all fields and their offsets
2. Translates each field type to its SPIR-V equivalent
3. Creates an `OpTypeStruct` with the translated field types
4. Adds member decorations for field offsets
5. Adds member names if available

Sources: [crates/rustc_codegen_spirv/src/abi.rs:598-739]().

### Array Translation

```mermaid
flowchart TD
    ArrayType["Rust Array Type"] --> ElementType["Translate Element Type"]
    ElementType --> CheckSized["Check if Sized"]
    CheckSized --> |"Sized"| GetCount["Get Array Count"]
    CheckSized --> |"Unsized"| RuntimeArray["Create OpTypeRuntimeArray"]
    GetCount --> |"Count > 0"| FixedArray["Create OpTypeArray"]
    GetCount --> |"Count = 0"| ZST["Create Zero-Sized Type"]
    FixedArray --> AddStride["Add ArrayStride Decoration"]
    RuntimeArray --> AddStride
    AddStride --> FinalType["Final SPIR-V Type"]
```

For arrays, the translation handles three cases:
1. Fixed-size arrays become `OpTypeArray`
2. Unsized arrays (like slices) become `OpTypeRuntimeArray`
3. Zero-sized arrays get special handling to create empty types

Sources: [crates/rustc_codegen_spirv/src/abi.rs:636-668]().

## Function ABI Translation

Function types in SPIR-V consist of a return type and zero or more parameter types:

```mermaid
flowchart LR
    FnAbi["Rust Function ABI"] --> ReturnType["Process Return Type"]
    FnAbi --> ArgumentTypes["Process Argument Types"]
    
    ReturnType --> |"PassMode::Ignore"| VoidReturn["OpTypeVoid"]
    ReturnType --> |"PassMode::Direct"| DirectReturn["Normal Type"]
    
    ArgumentTypes --> FilterIgnored["Skip Ignored Args"]
    ArgumentTypes --> ProcessModes["Process Pass Modes"]
    
    ProcessModes --> |"PassMode::Direct"| DirectArgs["Single Argument"]
    ProcessModes --> |"PassMode::Pair"| PairArgs["Two Arguments"]
    
    VoidReturn --> CreateFunction["Create OpTypeFunction"]
    DirectReturn --> CreateFunction
    DirectArgs --> CreateFunction
    PairArgs --> CreateFunction
    
    CreateFunction --> FinalFnType["Final SPIR-V Function Type"]
```

Key aspects of function ABI translation:
1. Return types with `PassMode::Ignore` (void) become `OpTypeVoid`
2. Arguments with `PassMode::Ignore` (zero-sized types) are skipped
3. Arguments with `PassMode::Pair` (e.g., tuples with two scalars) are split into two separate arguments

Sources: [crates/rustc_codegen_spirv/src/abi.rs:301-340]().

## Recursive Type Handling

Rust allows recursive types (types that contain pointers to themselves), but SPIR-V has limitations. A specialized mechanism is implemented to handle this:

```mermaid
flowchart TD
    PointerType["Pointer Type"] --> CheckCache["Check RecursivePointeeCache"]
    
    CheckCache --> |"Not in cache"| BeginTranslation["Begin Translation"]
    CheckCache --> |"Already defining"| EmitForward["Emit Forward Pointer"]
    CheckCache --> |"Already defined"| UseExisting["Use Existing ID"]
    
    BeginTranslation --> MarkDefining["Mark as Defining"]
    MarkDefining --> TranslatePointee["Translate Pointee Type"]
    TranslatePointee --> DefinePointer["Define OpTypePointer"]
    DefinePointer --> UpdateCache["Mark as Defined"]
    
    EmitForward --> ForwardPointer["Create OpTypeForwardPointer"]
    ForwardPointer --> MarkForward["Mark with Forward Pointer"]
    
    UseExisting --> ReturnID["Return Existing ID"]
```

This approach uses a `RecursivePointeeCache` with three possible states:
1. `Defining`: Currently in the process of translating
2. `DefiningWithForward`: Detected recursion, emitted a forward pointer
3. `Defined`: Translation is complete

Sources: [crates/rustc_codegen_spirv/src/abi.rs:177-261]().

## ScalarPair Handling

ScalarPair is a special ABI mechanism for handling types that contain exactly two scalar values:

```mermaid
flowchart TD
    ScalarPair["ScalarPair Type"] --> CheckNewtypeUnwrap["Check for Newtype"]
    
    CheckNewtypeUnwrap --> |"Single non-ZST field with same layout"| Unwrap["Unwrap to Field Type"]
    CheckNewtypeUnwrap --> |"Otherwise"| CreateStruct["Create Struct Type"]
    
    CreateStruct --> CalculateOffsets["Calculate Field Offsets"]
    CalculateOffsets --> TranslateScalarA["Translate First Scalar"]
    CalculateOffsets --> TranslateScalarB["Translate Second Scalar"]
    
    TranslateScalarA --> CombineFields["Combine into ADT Type"]
    TranslateScalarB --> CombineFields
    
    Unwrap --> FinalType["Final SPIR-V Type"]
    CombineFields --> FinalType
```

ScalarPair handling includes special optimizations:
1. Newtypes that wrap a pair are unwrapped to avoid unnecessary nesting
2. Offset calculations respect alignment requirements
3. Special handling for accessing elements in function ABI

Sources: [crates/rustc_codegen_spirv/src/abi.rs:374-443](), [crates/rustc_codegen_spirv/src/abi.rs:459-479]().

## Entry Point Interface Translation

Entry points in SPIR-V shaders have special requirements for their parameters:

```mermaid
flowchart TD
    EntryParam["Entry Point Parameter"] --> RefOrValue["Check Reference or Value"]
    
    RefOrValue --> |"Value"| InputSC["Input Storage Class"]
    RefOrValue --> |"&T"| ReadOnly["Read-only Reference"]
    RefOrValue --> |"&mut T"| ReadWrite["Read-write Reference"]
    
    ReadOnly --> StorageClassSource["Determine Storage Class Source"]
    ReadWrite --> StorageClassSource
    
    StorageClassSource --> |"From #[spirv] attribute"| AttrStorage["Use Attribute SC"]
    StorageClassSource --> |"From type"| TypeStorage["Use Type-deduced SC"]
    StorageClassSource --> |"Default"| DefaultSC["Use Default SC"]
    
    AttrStorage --> InterfaceVariableType["Determine Interface Type"]
    TypeStorage --> InterfaceVariableType
    DefaultSC --> InterfaceVariableType
    InputSC --> InterfaceVariableType
    
    InterfaceVariableType --> |"Needs Interface Block"| CreateBlock["Create Interface Block"]
    InterfaceVariableType --> |"Direct interface"| CreateVar["Create OpVariable"]
    
    CreateBlock --> AddBlockDecoration["Add Block Decoration"]
    AddBlockDecoration --> CreateBlockVar["Create Block Variable"]
    
    CreateVar --> AddDecorations["Add Interface Decorations"]
    CreateBlockVar --> AddDecorations
    
    AddDecorations --> EntryInterface["Add to OpEntryPoint Interface"]
```

The entry point interface translation process:
1. Determines whether parameters are passed by value or reference
2. Figures out the appropriate storage class (Input, Output, UniformConstant, etc.)
3. Creates interface blocks for certain storage classes (PushConstant, Uniform, StorageBuffer)
4. Adds the appropriate decorations (Location, BuiltIn, DescriptorSet, etc.)
5. Connects the parameters to the entry point interface

Sources: [crates/rustc_codegen_spirv/src/codegen_cx/entry.rs:56-213](), [crates/rustc_codegen_spirv/src/codegen_cx/entry.rs:214-418](), [crates/rustc_codegen_spirv/src/codegen_cx/entry.rs:419-629]().

## Intrinsic Type Translation

Certain Rust types can be marked with attributes like `#[spirv(generic_image_type)]` to indicate special SPIR-V types:

```mermaid
flowchart TD
    CheckAttributes["Check for #[spirv(...)] Attributes"] --> |"Has Attribute"| IntrinsicType["Process Intrinsic Type"]
    CheckAttributes --> |"No Attribute"| NormalTranslation["Normal Type Translation"]
    
    IntrinsicType --> |"generic_image_type"| ImageType["OpTypeImage"]
    IntrinsicType --> |"sampler"| SamplerType["OpTypeSampler"]
    IntrinsicType --> |"acceleration_structure"| AccelType["OpTypeAccelerationStructureKHR"]
    IntrinsicType --> |"ray_query"| RayQueryType["OpTypeRayQueryKHR"]
    
    ImageType --> TypeParams["Process Type Parameters"]
    TypeParams --> FinalIntrinsicType["Final SPIR-V Type"]
    
    SamplerType --> FinalIntrinsicType
    AccelType --> FinalIntrinsicType
    RayQueryType --> FinalIntrinsicType
    NormalTranslation --> FinalType["Final SPIR-V Type"]
```

Intrinsic types allow Rust code to interact with SPIR-V specific features:
1. Images and textures with specific formats and dimensions
2. Samplers for texture sampling operations
3. Acceleration structures for ray tracing
4. Ray queries for ray intersection testing

Sources: [crates/rustc_codegen_spirv/src/abi.rs:789-896](), [crates/rustc_codegen_spirv/src/attr.rs:58-69]().

## Linking and Import/Export

After the initial type translation, rust-gpu performs linking to connect imported and exported symbols:

```mermaid
flowchart LR
    TranslatedModules["Translated Modules"] --> TypeMap["Build Type Map"]
    TypeMap --> MatchImportExport["Match Import/Export Pairs"]
    
    MatchImportExport --> CheckTypes["Check Type Compatibility"]
    CheckTypes --> |"Types Match"| BuildRewriteRules["Build Rewrite Rules"]
    CheckTypes --> |"Types Don't Match"| Error["Error: Type Mismatch"]
    
    BuildRewriteRules --> KillLinkage["Remove Linkage Instructions"]
    BuildRewriteRules --> RewriteUses["Rewrite ID Uses"]
    
    KillLinkage --> LinkedModule["Linked SPIR-V Module"]
    RewriteUses --> LinkedModule
```

The import/export linking process:
1. Identifies all exported symbols and their types
2. Matches imported symbols with their exported counterparts
3. Verifies type compatibility between imports and exports
4. Builds rewrite rules to replace imported IDs with exported ones
5. Removes linkage instructions and updates all uses

Sources: [crates/rustc_codegen_spirv/src/linker/import_export_link.rs:8-285]().

## Type Deduplication

To optimize the SPIR-V module, rust-gpu performs type deduplication:

```mermaid
flowchart TD
    Module["SPIR-V Module"] --> DuplicateSearch["Search for Duplicate Types"]
    DuplicateSearch --> BuildTypeMap["Build Type Equivalence Map"]
    BuildTypeMap --> RewriteRules["Create Rewrite Rules"]
    RewriteRules --> UpdateReferences["Update All References"]
    UpdateReferences --> RemoveDuplicates["Remove Duplicate Definitions"]
    RemoveDuplicates --> OptimizedModule["Optimized Module"]
```

Deduplication applies to:
1. Type definitions with the same structure
2. Constants with the same value and type
3. Extensions and capabilities
4. External instruction imports

Sources: [crates/rustc_codegen_spirv/src/linker/duplicates.rs:14-340]().

## Type-Related Zombie Handling

Rust-GPU uses a "zombie" system to mark and track invalid operations or types:

```mermaid
flowchart TD
    InvalidOperation["Invalid Operation/Type"] --> MarkZombie["Mark as Zombie"]
    MarkZombie --> SpreadInfection["Spread Zombie Infection"]
    
    SpreadInfection --> UsesMarked["Mark Values Using Zombies"]
    UsesMarked --> FunctionsUsing["Mark Functions Using Zombies"]
    
    FunctionsUsing --> EntryPointCheck["Check Entry Points"]
    EntryPointCheck --> |"Entry Point Uses Zombie"| ReportError["Report Error with Chain"]
    EntryPointCheck --> |"No Entry Points Affected"| RemoveZombies["Remove Zombie Code"]
    
    ReportError --> FinalModule["Final Module"]
    RemoveZombies --> FinalModule
```

The zombie system helps with:
1. Marking invalid operations (e.g., unsupported pointer casts)
2. Tracking infection through the dependency graph
3. Providing detailed error messages when entry points are affected
4. Cleaning up zombified code that doesn't affect entry points

Sources: [crates/rustc_codegen_spirv/src/linker/zombies.rs:15-201](), [crates/rustc_codegen_spirv/src/linker/zombies.rs:202-284]().

In conclusion, ABI translation in rust-gpu involves a complex set of transformations to bridge the gap between Rust's type system and SPIR-V's requirements, enabling shader code written in Rust to execute efficiently on GPUs.

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_spirv/src/builder/builder_methods.rs](crates/rustc_codegen_spirv/src/builder/builder_methods.rs)
- [crates/rustc_codegen_spirv/src/builder/mod.rs](crates/rustc_codegen_spirv/src/builder/mod.rs)
- [crates/rustc_codegen_spirv/src/builder_spirv.rs](crates/rustc_codegen_spirv/src/builder_spirv.rs)
- [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs](crates/rustc_codegen_spirv/src/codegen_cx/mod.rs)

</details>



This document explains how the Rust-GPU code generation system translates Rust code into SPIR-V (Standard Portable Intermediate Representation - Vulkan) instructions. It focuses on the core components responsible for creating SPIR-V code from Rust's MIR (Mid-level Intermediate Representation).

For information about ABI translation between Rust and SPIR-V, refer to [ABI Translation](#3.1.1). For details on the linking process and optimization passes, see [Linker and Optimization](#3.1.3).

## Core Architecture

The code generation system follows a similar architecture to rustc's LLVM backend but adapted for SPIR-V target:

```mermaid
graph TD
    subgraph "Code Generation System"
        CodegenCx["CodegenCx<'tcx>"]
        Builder["Builder<'a, 'tcx>"]
        BuilderSpirv["BuilderSpirv<'tcx>"]
        TypeCache["TypeCache<'tcx>"]
        RspirvBuilder["rspirv::Builder"]
    end
    
    MIR["Rust MIR"] --> CodegenCx
    CodegenCx -- "creates" --> Builder
    CodegenCx -- "contains" --> BuilderSpirv
    CodegenCx -- "contains" --> TypeCache
    Builder -- "emits via" --> BuilderSpirv
    BuilderSpirv -- "wraps" --> RspirvBuilder
    CodegenCx -- "produces" --> SPIRVModule["SPIR-V Module"]
```

Sources: [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs:38-86], [crates/rustc_codegen_spirv/src/builder/mod.rs:38-45]

## Key Components

### CodegenCx

The `CodegenCx` is the central context for code generation that maintains the state needed to translate Rust to SPIR-V:

```mermaid
classDiagram
    class CodegenCx {
        +tcx: TyCtxt<'tcx>
        +builder: BuilderSpirv<'tcx>
        +type_cache: TypeCache<'tcx>
        +instances: RefCell~FxHashMap~
        +function_parameter_values: RefCell~FxHashMap~
        +zombie_decorations: RefCell~FxHashMap~
        +emit_global() RefMut
        +lookup_type(ty) SpirvType
        +zombie_with_span(word, span, reason)
        +finalize_module() Module
    }
```

Sources: [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs:38-86]

`CodegenCx` encapsulates:
- A reference to rustc's type context (`tcx`)
- The SPIR-V builder (`BuilderSpirv`)
- Type cache for SPIR-V type definitions
- Maps of instances, function parameters, and other state
- Error handling through the "zombie" system

It provides methods like:
- `emit_global()` - Emit global SPIR-V instructions
- `lookup_type()` - Access cached SPIR-V types
- `finalize_module()` - Produce the final SPIR-V module

### Builder

The `Builder` provides methods for constructing SPIR-V instructions:

```mermaid
classDiagram
    class Builder {
        +cx: &'a CodegenCx<'tcx>
        +cursor: BuilderCursor
        +current_fn: Function
        +basic_block: BasicBlock
        +current_span: Option~Span~
        +emit() RefMut~rspirv::Builder~
        +zombie(word, reason)
        +gep_help(ty, ptr, indices, is_inbounds)
        +span() Span
    }
```

Sources: [crates/rustc_codegen_spirv/src/builder/mod.rs:38-45], [crates/rustc_codegen_spirv/src/builder/builder_methods.rs:153-166]

`Builder` acts as:
- The primary interface for emitting SPIR-V instructions
- A cursor/pointer to the current function and basic block
- A context for tracking source spans and error reporting

It implements:
- The rustc `BuilderMethods` trait to integrate with the compiler
- Methods for all SPIR-V operations (arithmetic, control flow, memory access)

### BuilderSpirv

`BuilderSpirv` manages the rspirv `Builder` and maintains SPIR-V state:

```mermaid
classDiagram
    class BuilderSpirv {
        +builder: RefCell~Builder~
        +const_to_id: RefCell~FxHashMap~
        +id_to_const: RefCell~FxHashMap~
        +debug_file_cache: RefCell~FxHashMap~
        +enabled_capabilities: FxHashSet
        +enabled_extensions: FxHashSet
        +builder(cursor) RefMut~Builder~
        +def_constant_cx(ty, val, cx) SpirvValue
        +lookup_const(def) Option~SpirvConst~
        +finalize() Module
    }
```

Sources: [crates/rustc_codegen_spirv/src/builder_spirv.rs:416-515]

`BuilderSpirv`:
- Wraps rspirv's `Builder` which generates the actual SPIR-V module
- Manages constants and caches their IDs
- Handles debug information and source location
- Tracks enabled SPIR-V capabilities and extensions

## Value and Type Representation

SPIR-V values are represented by `SpirvValue`:

```mermaid
classDiagram
    class SpirvValue {
        +kind: SpirvValueKind
        +ty: Word
        +strip_ptrcasts() SpirvValue
        +const_fold_load(cx) Option~SpirvValue~
        +def(bx) Word
        +def_cx(cx) Word
    }
    
    class SpirvValueKind {
        <<enum>>
        +Def(Word)
        +IllegalConst(Word)
        +IllegalTypeUsed(Word)
        +FnAddr{function: Word}
        +LogicalPtrCast{...}
    }
    
    SpirvValue *-- SpirvValueKind
```

Sources: [crates/rustc_codegen_spirv/src/builder_spirv.rs:29-72], [crates/rustc_codegen_spirv/src/builder_spirv.rs:73-207]

Each `SpirvValue` contains:
- A kind (via `SpirvValueKind`) identifying what type of definition it is
- A type ID (`ty`) representing its SPIR-V type

`SpirvValueKind` variants:
- `Def` - A normal SPIR-V definition
- `IllegalConst` - A constant that can't be legally represented in SPIR-V
- `FnAddr` - A function pointer (address)
- `LogicalPtrCast` - A deferred pointer cast in the logical addressing model

## The Cursor System

The code generation system uses a cursor mechanism to manage where SPIR-V instructions are inserted:

```mermaid
flowchart TD
    subgraph "Cursor System"
        BuilderCursor["BuilderCursor {
          function: Option<usize>,
          block: Option<usize>
        }"]
        
        Builder["Builder instance"] -- "stores" --> BuilderCursor
        
        Builder -- "emit()" --> BorrowBuilder["Borrow rspirv::Builder"]
        BorrowBuilder -- "apply cursor" --> SetPosition["Set position in module"]
        SetPosition --> EmitInstructions["Emit instructions at position"]
    end
```

Sources: [crates/rustc_codegen_spirv/src/builder_spirv.rs:388-414], [crates/rustc_codegen_spirv/src/builder/mod.rs:46-52]

The cursor system enables:
- Multiple builders to work with the same module concurrently
- Different parts of the code to emit instructions at specific locations
- Switching between function definitions, basic blocks, and global scope

From the comments in the code:
> The LLVM module builder model assumes that there is a central module object, then, builder objects are created pointing at that central module object. Several of these builder objects can be live at the same time, mutating the central module object all at once.

Since rspirv works differently (with a single builder owning a module and cursor), this cursor system is used to emulate the LLVM model.

## Code Generation Process

The code generation process follows these steps:

```mermaid
flowchart TD
    A["Initialize CodegenCx"] --> B["Process Functions"]
    B --> C["Translate MIR to SPIR-V"]
    C --> D["Emit Global Declarations/Constants"]
    D --> E["Finalize SPIR-V Module"]
    
    subgraph "Function Translation"
        F["Create Function Declaration"] --> G["Create Basic Blocks"]
        G --> H["Translate MIR Statements"]
        H --> I["Generate Control Flow"]
    end
    
    C --> F
```

Sources: [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs:88-138], [crates/rustc_codegen_spirv/src/builder/builder_methods.rs:720-747]

### Building Instructions

The `Builder` provides methods for emitting SPIR-V instructions, which are mostly defined in `builder_methods.rs`:

1. **Arithmetic operations**:
   ```rust
   fn add(&mut self, lhs: Self::Value, rhs: Self::Value) -> Self::Value
   fn sub(&mut self, lhs: Self::Value, rhs: Self::Value) -> Self::Value
   // and many more...
   ```

2. **Control flow**:
   ```rust
   fn br(&mut self, dest: Self::BasicBlock)
   fn cond_br(&mut self, cond: Self::Value, then_llbb: Self::BasicBlock, else_llbb: Self::BasicBlock)
   fn switch(&mut self, v: Self::Value, else_llbb: Self::BasicBlock, cases: impl Iterator<Item = (u128, Self::BasicBlock)>)
   ```

3. **Memory operations**:
   ```rust
   fn load(&mut self, ty: Self::Type, ptr: Self::Value, _align: Align) -> Self::Value
   fn store(&mut self, val: Self::Value, ptr: Self::Value, _align: Align)
   fn gep_help(&mut self, ty: Word, ptr: SpirvValue, indices: &[SpirvValue], is_inbounds: bool) -> SpirvValue
   ```

Sources: [crates/rustc_codegen_spirv/src/builder/builder_methods.rs:720-1304]

## Error Handling with "Zombies"

The "zombie" system is a unique error handling approach in rust-gpu:

```mermaid
flowchart TD
    A["Encounter Unrepresentable Construct"] --> B["Emit Instruction Anyway"]
    B --> C["Mark Instruction as Zombie"]
    C --> D["Continue Compilation"]
    D --> E["Linker Detects Zombies"]
    E --> F["Report Errors Only for Reachable Zombies"]
    E --> G["Strip Unreachable Zombies Silently"]
```

Sources: [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs:172-199]

When invalid SPIR-V is encountered:
1. An approximation of the code is still emitted
2. The resulting SPIR-V ID is marked as a "zombie" with an error message
3. Compilation continues normally
4. Later, during linking, zombies in reachable code generate errors
5. Unreachable zombies are silently stripped from the binary

From the code comments:
> If something unrepresentable is encountered, we don't want to fail the compilation. Instead, we emit something bogus, and then mark the resulting ID as a "zombie". We continue compiling the rest of the crate, then, at the very end, anything that transitively references a zombie value is stripped from the binary.

This approach allows compilation to continue and only reports errors for code that would actually be executed.

## Module Finalization

When code generation is complete, the SPIR-V module is finalized:

```mermaid
flowchart LR
    A["CodegenCx.finalize_module()"] --> B["Get rspirv Builder's Module"]
    B --> C["Add Zombie Decorations"]
    C --> D["Return Final SPIR-V Module"]
    D --> E["Pass to Linker"]
```

Sources: [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs:200-212]

Finalization:
1. Obtains the built module from the rspirv Builder
2. Adds decorations for zombie instructions to enable error reporting
3. Returns the complete SPIR-V module
4. The module is then passed to the linker for further processing and optimization

## Debugging & Diagnostics

The code generation system provides several debugging capabilities:

```mermaid
flowchart TD
    A["Debug Information"] --> B["Source Location Tracking"]
    A --> C["Module Dumping"]
    A --> D["Disassembly Options"]
    
    B --> B1["file_line_col_range_for_debuginfo()"]
    B --> B2["SetDebugSrcLoc Instructions"]
    
    C --> C1["dump_module()"]
    C --> C2["dump_module_str()"]
    
    D --> D1["Disassemble Functions"]
    D --> D2["Disassemble Entry Points"]
    D --> D3["Disassemble Globals"]
```

Sources: [crates/rustc_codegen_spirv/src/builder_spirv.rs:520-529], [crates/rustc_codegen_spirv/src/codegen_cx/mod.rs:605-712]

The system supports:
- Mapping Rust source spans to SPIR-V debug information
- Dumping the entire module to file or string for inspection
- Disassembling specific functions, entry points, or globals
- Command-line flags to control the level of debug information

These capabilities are essential for debugging and understanding the generated SPIR-V code.

---

# Page: Linker and Optimization

# Linker and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_spirv/src/builder/intrinsics.rs](crates/rustc_codegen_spirv/src/builder/intrinsics.rs)
- [crates/rustc_codegen_spirv/src/custom_decorations.rs](crates/rustc_codegen_spirv/src/custom_decorations.rs)
- [crates/rustc_codegen_spirv/src/custom_insts.rs](crates/rustc_codegen_spirv/src/custom_insts.rs)
- [crates/rustc_codegen_spirv/src/linker/dce.rs](crates/rustc_codegen_spirv/src/linker/dce.rs)
- [crates/rustc_codegen_spirv/src/linker/duplicates.rs](crates/rustc_codegen_spirv/src/linker/duplicates.rs)
- [crates/rustc_codegen_spirv/src/linker/import_export_link.rs](crates/rustc_codegen_spirv/src/linker/import_export_link.rs)
- [crates/rustc_codegen_spirv/src/linker/inline.rs](crates/rustc_codegen_spirv/src/linker/inline.rs)
- [crates/rustc_codegen_spirv/src/linker/mem2reg.rs](crates/rustc_codegen_spirv/src/linker/mem2reg.rs)
- [crates/rustc_codegen_spirv/src/linker/peephole_opts.rs](crates/rustc_codegen_spirv/src/linker/peephole_opts.rs)
- [crates/rustc_codegen_spirv/src/linker/simple_passes.rs](crates/rustc_codegen_spirv/src/linker/simple_passes.rs)
- [crates/rustc_codegen_spirv/src/linker/specializer.rs](crates/rustc_codegen_spirv/src/linker/specializer.rs)
- [crates/rustc_codegen_spirv/src/linker/spirt_passes/controlflow.rs](crates/rustc_codegen_spirv/src/linker/spirt_passes/controlflow.rs)
- [crates/rustc_codegen_spirv/src/linker/spirt_passes/debuginfo.rs](crates/rustc_codegen_spirv/src/linker/spirt_passes/debuginfo.rs)
- [crates/rustc_codegen_spirv/src/linker/spirt_passes/diagnostics.rs](crates/rustc_codegen_spirv/src/linker/spirt_passes/diagnostics.rs)
- [crates/rustc_codegen_spirv/src/linker/spirt_passes/mod.rs](crates/rustc_codegen_spirv/src/linker/spirt_passes/mod.rs)
- [crates/rustc_codegen_spirv/src/linker/spirt_passes/reduce.rs](crates/rustc_codegen_spirv/src/linker/spirt_passes/reduce.rs)
- [crates/rustc_codegen_spirv/src/linker/zombies.rs](crates/rustc_codegen_spirv/src/linker/zombies.rs)
- [crates/rustc_codegen_spirv/src/spirv_type_constraints.rs](crates/rustc_codegen_spirv/src/spirv_type_constraints.rs)
- [docs/src/codegen-args.md](docs/src/codegen-args.md)
- [examples/shaders/mouse-shader/src/lib.rs](examples/shaders/mouse-shader/src/lib.rs)
- [tests/ui/dis/entry-pass-mode-cast-array.stderr](tests/ui/dis/entry-pass-mode-cast-array.stderr)
- [tests/ui/dis/index_user_dst.stderr](tests/ui/dis/index_user_dst.stderr)
- [tests/ui/dis/issue-731.stderr](tests/ui/dis/issue-731.stderr)
- [tests/ui/image/gather.rs](tests/ui/image/gather.rs)
- [tests/ui/lang/consts/nested-ref-in-composite.stderr](tests/ui/lang/consts/nested-ref-in-composite.stderr)
- [tests/ui/lang/core/ptr/allocate_const_scalar.stderr](tests/ui/lang/core/ptr/allocate_const_scalar.stderr)
- [tests/ui/lang/core/ref/zst_member_ref_arg-broken.stderr](tests/ui/lang/core/ref/zst_member_ref_arg-broken.stderr)
- [tests/ui/lang/core/unwrap_or.rs](tests/ui/lang/core/unwrap_or.rs)

</details>



The linker and optimization phase in rust-gpu is responsible for taking SPIR-V modules generated by the code generation backend and transforming them into legal, optimized SPIR-V for consumption by graphics drivers. This document explains the linker pipeline, key transformation passes, and optimization strategies employed to produce efficient GPU shader code.

For information about the overall code generation process and other components, see [Core Architecture](#3).

## Linker Pipeline Overview

The rust-gpu linker follows a specific sequence of passes to transform and optimize SPIR-V code:

```mermaid
flowchart TD
    subgraph "Inputs"
        inputs["SPIR-V Modules"]
    end
    
    subgraph "Linking Process"
        merge["Merge Modules"]
        inline["Inline Functions"]
        specialize["Specialize Generic Code"]
        mem2reg["Memory to Register"]
        zombies["Report/Remove Zombies"]
        dce["Dead Code Elimination"]
        duplicates["Remove Duplicates"]
        opt["Peephole Optimizations"]
        spirt["SPIR-T Passes"]
        compact["Compact IDs"]
        validate["Validate SPIR-V"]
    end
    
    subgraph "Output"
        final["Final SPIR-V Module"]
    end
    
    inputs --> merge
    merge --> inline
    inline --> specialize
    specialize --> mem2reg
    mem2reg --> zombies
    zombies --> dce
    dce --> duplicates
    duplicates --> opt
    opt --> spirt
    spirt --> compact
    compact --> validate
    validate --> final
    
    classDef phase fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class merge,inline,specialize,mem2reg,zombies,dce,duplicates,opt,spirt,compact,validate phase;
```

Each stage in the pipeline serves a specific purpose, either for legalization (making the code conform to SPIR-V rules) or optimization (making the code more efficient).

Sources: [crates/rustc_codegen_spirv/src/linker/mod.rs]

## Inlining

The inlining pass is primarily a legalization step rather than an optimization. SPIR-V has strict rules about pointer types that differ from Rust's more flexible memory model.

### Purpose

SPIR-V disallows certain pointer configurations, such as a `StorageClass::Function` pointer to a `StorageClass::Input` pointer. However, Rust code often creates these patterns (e.g., taking `&Input<T>` in a function). The inliner identifies functions with these problematic pointer types and forcibly inlines them.

```mermaid
flowchart TD
    subgraph "Inlining Process"
        detect["Detect illegal pointer usage"]
        mark["Mark function for inlining"]
        collect["Collect function body"]
        rewrite["Rewrite call site"]
        fuse["Fuse blocks"]
    end
    
    detect --> mark
    mark --> collect
    collect --> rewrite
    rewrite --> fuse
    
    subgraph "Function Example"
        direction TB
        original["Original:
        fn foo(&Input&lt;T&gt;) { ... }
        let x = foo(&input);"]
        
        inlined["Inlined:
        // No function call
        // foo's body inserted here
        // with parameters replaced"]
    end
    
    fuse --> inlined
    
    classDef step fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class detect,mark,collect,rewrite,fuse step;
```

### Implementation Details

1. **Must-inline detection**: Functions are marked for inlining if they have illegal parameter/return types
2. **Recursion detection**: The inliner checks for and prohibits recursion, which is not allowed in SPIR-V
3. **Inlining process**:
   - Replace function parameters with arguments from the call
   - Move variable declarations to the function entry block
   - Rewrite return instructions to store to a temporary and jump to a continuation block
   - Handle debug information appropriately

Sources: [crates/rustc_codegen_spirv/src/linker/inline.rs:1-10, 30-196]

## Specialization

The specialization pass handles generic code, particularly around pointer storage classes. Since SPIR-V requires concrete storage classes for all pointers, this pass infers the appropriate storage classes and creates specialized versions as needed.

### Specialization Process

```mermaid
flowchart TD
    subgraph "Specialization"
        collect["Collect generics"]
        infer["Infer parameters"]
        prop["Propagate instances"]
        expand["Expand module"]
    end
    
    collect --> infer
    infer --> prop
    prop --> expand
    
    subgraph "Example"
        generic["Generic:
        %type = OpTypePointer ? %element_type
        %var = OpVariable %type ?"]
        
        specialized["Specialized:
        %type_private = OpTypePointer Private %element_type
        %var = OpVariable %type_private Private"]
    end
    
    expand --> specialized
    
    classDef step fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class collect,infer,prop,expand step;
```

### Implementation Details

1. **Generic parameters**: The specializer identifies "generic" parameters in code, such as undetermined storage classes
2. **Type inference**: It infers concrete types based on usage patterns in the code
3. **Instance creation**: Creates specialized versions of functions and types with concrete parameters
4. **Reference rewriting**: Rewrites all references to use the specialized versions

Sources: [crates/rustc_codegen_spirv/src/linker/specializer.rs:1-20, 80-107, 109-160]

## Memory-to-Register Transformation (mem2reg)

After inlining, some code may still use `Function` storage class pointers to reference other storage classes. The mem2reg pass transforms these memory operations into register operations.

### Purpose

This pass eliminates unnecessary loads and stores through function-local variables, replacing them with direct value usage. This is particularly important for legalizing code after inlining.

```mermaid
flowchart TD
    subgraph "mem2reg Process"
        direction TB
        identify["Identify promotable variables"]
        analyze["Analyze variable uses"]
        insert["Insert phi nodes"]
        replace["Replace loads/stores with direct uses"]
        cleanup["Remove variables"]
    end
    
    identify --> analyze
    analyze --> insert
    insert --> replace
    replace --> cleanup
    
    subgraph "Example Transformation"
        direction TB
        before["Before:
        %ptr = OpVariable %ptr_type Function
        OpStore %ptr %value
        ...
        %result = OpLoad %type %ptr"]
        
        after["After:
        // No variable
        // No store
        ...
        // Direct use of %value"]
    end
    
    cleanup --> after
    
    classDef step fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class identify,analyze,insert,replace,cleanup step;
```

### Implementation Details

1. **Promotable variable identification**: Finds variables that can be transformed to registers
2. **Dominator tree computation**: Builds a dominator tree for placing phi nodes
3. **Phi insertion**: Adds phi nodes at control flow joins
4. **Load/store elimination**: Replaces memory operations with direct value uses
5. **Variable cleanup**: Removes the now-unnecessary variable declarations and operations

Sources: [crates/rustc_codegen_spirv/src/linker/mem2reg.rs:1-11, 20-35]

## Zombie Detection and Reporting

Rust-GPU uses a "zombie" system to handle illegal SPIR-V constructs that need to be diagnosed with user-friendly error messages.

### Purpose

The zombie system marks invalid operations and tracks how they "infect" other code. This allows for comprehensive error messages that explain not just what went wrong but also how it affects other parts of the program.

```mermaid
flowchart TD
    subgraph "Zombie System"
        mark["Mark invalid operation as zombie"]
        spread["Spread infection to dependent code"]
        collect["Collect all zombie paths"]
        report["Generate error messages"]
        remove["Remove zombie code"]
    end
    
    mark --> spread
    spread --> collect
    collect --> report
    report --> remove
    
    subgraph "Error Reporting"
        direction TB
        error["Error: illegal pointer operation"]
        callstack["Callstack:
        1. used by function 'main'
        2. called from entry point"]
    end
    
    report --> error
    error --> callstack
    
    classDef step fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class mark,spread,collect,report,remove step;
```

### Implementation Details

1. **Zombie marking**: When an illegal operation is detected, it's marked as a "zombie" with a specific reason
2. **Infection spreading**: Any code that depends on a zombie also becomes a zombie
3. **Root collection**: Entry points that reference zombies are identified
4. **Path building**: Complete paths from entry points to zombie roots are built
5. **Error reporting**: Detailed error messages with source locations and context are generated
6. **Code removal**: Zombie code is removed from the final output

Sources: [crates/rustc_codegen_spirv/src/linker/zombies.rs:1-100, 200-300, 320-428]

## Dead Code Elimination (DCE)

The DCE pass removes instructions that don't affect the final output, reducing code size and potentially improving performance.

### Process

```mermaid
flowchart TD
    subgraph "DCE Process"
        roots["Identify roots (entry points)"]
        mark["Mark instructions used by roots"]
        prop["Propagate marking transitively"]
        prune["Remove unmarked instructions"]
    end
    
    roots --> mark
    mark --> prop
    prop --> prune
    
    subgraph "Example"
        direction TB
        before["Before DCE:
        Entry + used functions
        + unused functions"]
        
        after["After DCE:
        Entry + used functions only"]
    end
    
    prune --> after
    
    classDef step fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class roots,mark,prop,prune step;
```

### Implementation Details

1. **Root identification**: All `OpEntryPoint` instructions are marked as "rooted"
2. **Propagation**: The "rooted" property spreads to any instruction that affects a rooted instruction
3. **Reversed references**: Special handling for instructions (like `OpDecorate`) that reference other instructions
4. **Pruning**: Unrooted instructions are removed from the module

Sources: [crates/rustc_codegen_spirv/src/linker/dce.rs:1-22, 40-100, 110-130]

## Duplicate Removal

The duplicate removal pass eliminates redundant type and constant declarations, reducing module size.

### Process

```mermaid
flowchart LR
    subgraph "Duplicate Removal"
        identify["Identify duplicates"]
        rewrite["Create rewrite rules"]
        apply["Apply rules to all uses"]
        remove["Remove duplicates"]
    end
    
    identify --> rewrite
    rewrite --> apply
    apply --> remove
    
    classDef step fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class identify,rewrite,apply,remove step;
```

### Implementation Details

1. **Key calculation**: For each type or constant, a unique key is calculated based on its structure
2. **Duplicate detection**: Instructions with identical keys are identified
3. **Rewrite rules**: Rules for replacing duplicates with the first occurrence are created
4. **Global application**: All references to duplicates are rewritten to use the canonical version
5. **Removal**: Duplicate declarations are removed

Sources: [crates/rustc_codegen_spirv/src/linker/duplicates.rs:14-46, 187-220]

## SPIR-T Passes

Newer versions of rust-gpu incorporate SPIR-T (SPIR-V Transformations), a more structured IR for shader code transformations.

### Architecture

```mermaid
flowchart TD
    subgraph "SPIR-T Integration"
        lift["Lift SPIR-V to SPIR-T"]
        transform["Apply SPIR-T passes"]
        lower["Lower back to SPIR-V"]
    end
    
    spv_in["SPIR-V Input"] --> lift
    lift --> transform
    transform --> lower
    lower --> spv_out["SPIR-V Output"]
    
    subgraph "Available Passes"
        direction LR
        controlflow["Control Flow Structuring"]
        diagnostics["Enhanced Diagnostics"]
        qptr["Pointer Analysis (qptr)"]
        reduce["Expression Reduction"]
    end
    
    transform --> controlflow & diagnostics & qptr & reduce
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class lift,transform,lower,controlflow,diagnostics,qptr,reduce component;
```

### Key SPIR-T Passes

1. **Control Flow**: Better structuring of control flow to match GPU requirements
2. **Diagnostics**: Enhanced error reporting with source location tracking
3. **Debuginfo**: Converting custom debug instructions to standard SPIR-V ones
4. **Pointer Analysis**: Advanced pointer type and storage class analysis
5. **Expression Reduction**: Simplifying expressions and eliminating redundant code

Sources: [crates/rustc_codegen_spirv/src/linker/spirt_passes/mod.rs:92-190, crates/rustc_codegen_spirv/src/linker/spirt_passes/controlflow.rs:14-60, crates/rustc_codegen_spirv/src/linker/spirt_passes/diagnostics.rs:31-88]

## Debugging Capabilities

Rust-GPU includes several debugging options to help diagnose issues during linking:

### Dump Options

| Option | Description |
|--------|-------------|
| `--dump-pre-link` | Dumps input modules before linking |
| `--dump-post-merge` | Dumps the merged module before transformation |
| `--dump-post-link` | Dumps the final module after all passes |
| `--dump-spirt-passes` | Dumps intermediate SPIR-T states between passes |

### Diagnostic Controls

| Option | Description |
|--------|-------------|
| `--print-zombie` | Prints which functions were removed as zombies |
| `--print-all-zombie` | Verbose zombie reporting with infection chains |
| `--specializer-debug` | Enables debug logging for the specializer |
| `--no-early-report-zombies` | Delays zombie reporting for more complete errors |

These debugging options can be set via the `RUSTGPU_CODEGEN_ARGS` environment variable or through compiler flags.

Sources: [docs/src/codegen-args.md:56-143]

## Custom Instructions

Rust-GPU uses custom SPIR-V extended instructions for special features like debuginfo and panic handling.

### Custom Instruction Types

```mermaid
classDiagram
    class CustomOp {
        <<enum>>
        +SetDebugSrcLoc
        +ClearDebugSrcLoc
        +PushInlinedCallFrame
        +PopInlinedCallFrame
        +Abort
        +decode(i: u32) CustomOp
        +is_debuginfo() bool
        +is_terminator() bool
    }
    
    class CustomInst~T~ {
        <<enum>>
        +SetDebugSrcLoc
        +ClearDebugSrcLoc
        +PushInlinedCallFrame
        +PopInlinedCallFrame
        +Abort
        +op() CustomOp
        +into_operands() SmallVec~T~
    }
    
    CustomOp --> CustomInst : "with_operands()"
```

### Implementation Details

1. **Debuginfo Instructions**: Custom instructions for source location tracking and inlined call frames
2. **Abort Handling**: Special terminator for panic and abort functionality
3. **Transformation**: The linker converts these custom instructions into standard SPIR-V where possible

Sources: [crates/rustc_codegen_spirv/src/custom_insts.rs:1-20, 94-120, 160-220]

## Custom Decorations

For global entities outside of functions, Rust-GPU uses custom SPIR-V decorations.

### Key Decorations

1. **ZombieDecoration**: Marks invalid globals with specific error messages
2. **SrcLocDecoration**: Tracks source locations for globals (similar to debuginfo instructions)

Sources: [crates/rustc_codegen_spirv/src/custom_decorations.rs:20-75, 111-125]

---

# Page: spirv-builder

# spirv-builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/rustc_codegen_spirv/Cargo.toml](crates/rustc_codegen_spirv/Cargo.toml)
- [crates/spirv-builder/Cargo.toml](crates/spirv-builder/Cargo.toml)
- [crates/spirv-builder/README.md](crates/spirv-builder/README.md)
- [crates/spirv-std/Cargo.toml](crates/spirv-std/Cargo.toml)
- [crates/spirv-std/macros/Cargo.toml](crates/spirv-std/macros/Cargo.toml)
- [crates/spirv-std/shared/Cargo.toml](crates/spirv-std/shared/Cargo.toml)
- [examples/multibuilder/Cargo.toml](examples/multibuilder/Cargo.toml)
- [tests/Cargo.toml](tests/Cargo.toml)

</details>



`spirv-builder` is a build system integration tool for Rust-GPU that simplifies compiling Rust code to SPIR-V shaders. It serves as a bridge between your application code and the `rustc_codegen_spirv` compiler backend, handling the complex process of invoking the correct compiler with appropriate settings and making the resulting SPIR-V binary available to your application.

For details about the compiler backend itself, see [rustc_codegen_spirv](#3.1).

## Architecture Overview

The `spirv-builder` crate provides a key component in the Rust-GPU compilation pipeline, connecting user code with the specialized SPIR-V compiler backend.

### Position in Rust-GPU Architecture

```mermaid
graph TD
    subgraph "User Code"
        shader_crate["Shader Crate"]
        app_crate["Application Crate"]
        build_rs["build.rs"]
    end
    
    subgraph "Rust-GPU Core"
        spirv_builder["spirv-builder"]
        rustc_codegen_spirv["rustc_codegen_spirv"]
        spirv_std["spirv-std"]
    end
    
    build_rs -->|"uses"| spirv_builder
    spirv_builder -->|"invokes"| rustc_codegen_spirv
    rustc_codegen_spirv -->|"compiles"| shader_crate
    shader_crate -->|"uses"| spirv_std
    rustc_codegen_spirv -->|"produces"| spv_file["SPIR-V binary (.spv)"]
    app_crate -->|"includes"| spv_file
```

Sources: [crates/spirv-builder/README.md:4-10](), [crates/spirv-builder/Cargo.toml:1-43]()

## Usage

### Basic Usage

The primary way to use `spirv-builder` is in a `build.rs` file within your application crate. Here's a minimal example:

```rust
use spirv_builder::{SpirvBuilder};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    SpirvBuilder::new("path/to/shader/crate", "spirv-unknown-vulkan1.1")
        .build()?;
    Ok(())
}
```

After building, the SPIR-V binary path is provided as an environment variable, allowing you to include it in your application:

```rust
const SHADER: &[u8] = include_bytes!(env!("shader_crate_name.spv"));
```

Sources: [crates/spirv-builder/README.md:11-28]()

### Build Process

```mermaid
sequenceDiagram
    participant BuildRS as "build.rs"
    participant Builder as "SpirvBuilder"
    participant Rustc as "rustc_codegen_spirv"
    participant Shader as "Shader Crate"
    participant SpvTools as "spirv-tools"
    
    BuildRS->>Builder: SpirvBuilder::new()
    BuildRS->>Builder: set configuration options
    BuildRS->>Builder: build()
    Builder->>Rustc: invoke rustc with appropriate flags
    Rustc->>Shader: compile shader crate
    Rustc->>Rustc: generate raw SPIR-V
    Rustc->>Rustc: run linker passes
    Rustc->>SpvTools: validate/optimize SPIR-V
    SpvTools->>Builder: return compiled module
    Builder->>Builder: write .spv file
    Builder->>Builder: write metadata if requested
    Builder->>BuildRS: set environment variables
    Builder->>BuildRS: return result
```

Sources: [CHANGELOG.md:30-140](), [crates/spirv-builder/README.md:11-28]()

## Configuration Options

The `SpirvBuilder` class offers several methods to configure how shaders are built:

```mermaid
classDiagram
    class SpirvBuilder {
        +String crate_path
        +String target
        +bool release
        +bool warn_as_error
        +MetadataPrintout metadata_printout
        +ShaderPanicStrategy panic_strategy
        +new(crate_path, target) SpirvBuilder
        +build() Result
        +print_metadata(printout) SpirvBuilder
        +shader_panic_strategy(strategy) SpirvBuilder
        +extra_arg(arg) SpirvBuilder
        +watch() Result
    }
    
    class MetadataPrintout {
        <<enumeration>>
        None
        Minimal
        Full
    }
    
    class ShaderPanicStrategy {
        <<enumeration>>
        AbortDoNothing
        DebugPrintfThenExit
        DebugPrintfThenHang
    }
    
    SpirvBuilder -- MetadataPrintout
    SpirvBuilder -- ShaderPanicStrategy
```

Sources: [CHANGELOG.md:30-140](), [crates/spirv-builder/README.md:11-28]()

### Core Configuration Options

- **Target Triple**: Specifies the SPIR-V target, usually `"spirv-unknown-vulkan1.1"` 
- **Release Mode**: Builds optimized shader binaries
- **Metadata Printing**: Controls how much metadata about the build is printed
- **Panic Strategy**: Determines how shader panics are handled
- **Toolchain Selection**: Various features for controlling which toolchain is used

Sources: [CHANGELOG.md:30-140](), [crates/spirv-builder/Cargo.toml:20-27]()

### Panic Handling

Added in 0.9.0, the panic handling strategy controls what happens when a panic occurs in a shader:

```rust
// Example of setting a panic strategy
SpirvBuilder::new("my_shader", "spirv-unknown-vulkan1.1")
    .shader_panic_strategy(ShaderPanicStrategy::DebugPrintfThenExit)
    .build()?;
```

Available strategies include:
- `AbortDoNothing`: Silent abort
- `DebugPrintfThenExit`: Print error message via `debugPrintf` then exit
- `DebugPrintfThenHang`: Print error message via `debugPrintf` then hang

Sources: [CHANGELOG.md:44-60]()

## Advanced Features

### Hot Reloading with Watch Mode

The `watch()` feature (enabled with the `watch` feature flag) provides hot reloading of shaders during development:

```rust
// Example of using watch mode
SpirvBuilder::new("my_shader", "spirv-unknown-vulkan1.1")
    .watch()?;
```

This will continuously monitor the shader crate for changes and rebuild it automatically.

Sources: [CHANGELOG.md:245-252](), [crates/spirv-builder/Cargo.toml:27-27]()

### Extra Compiler Arguments

The `extra_arg()` method allows passing additional arguments to the SPIR-V compiler:

```rust
SpirvBuilder::new("my_shader", "spirv-unknown-vulkan1.1")
    .extra_arg("--spirv-passes=qptr")
    .build()?;
```

Sources: [CHANGELOG.md:129-130]()

### Environment Variables

Two environment variables can be used to customize shader compilation:

- `RUSTGPU_RUSTFLAGS`: Sets Rust flags for shader compilation
- `RUSTGPU_CODEGEN_ARGS`: Sets codegen arguments for the SPIR-V backend

For example:
```
RUSTGPU_CODEGEN_ARGS="--spirt-passes=qptr" cargo build
```

Sources: [CHANGELOG.md:152-156]()

## Toolchain Requirements

`spirv-builder` requires a specific nightly Rust toolchain version due to its dependency on `rustc_codegen_spirv`, which interfaces deeply with Rust compiler internals.

The required toolchain version changes with each release:

| `spirv-builder` version | Rust toolchain version |
|:----------------------:|:----------------------:|
| `0.9` | `nightly-2023-05-27` |
| `0.8` | `nightly-2023-04-15` |
| `0.7` | `nightly-2023-03-04` |
| `0.6` | `nightly-2023-01-21` |
| `0.5` | `nightly-2022-12-18` |
| `0.4` | `nightly-2022-10-29` |

Using an incorrect toolchain will result in a build error. This check can be bypassed with the `RUSTGPU_SKIP_TOOLCHAIN_CHECK` environment variable or by enabling the `skip-toolchain-check` feature.

Sources: [crates/spirv-builder/README.md:30-54](), [crates/spirv-builder/Cargo.toml:20-27]()

---

# Page: spirv-std

# spirv-std

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/spirv-builder/Cargo.toml](crates/spirv-builder/Cargo.toml)
- [crates/spirv-std/Cargo.toml](crates/spirv-std/Cargo.toml)
- [crates/spirv-std/macros/Cargo.toml](crates/spirv-std/macros/Cargo.toml)
- [crates/spirv-std/shared/Cargo.toml](crates/spirv-std/shared/Cargo.toml)
- [examples/multibuilder/Cargo.toml](examples/multibuilder/Cargo.toml)
- [tests/Cargo.toml](tests/Cargo.toml)

</details>



The spirv-std crate provides standard functions and types for writing SPIR-V shaders in Rust. It serves as the core library that shader developers use when creating GPU code with rust-gpu. This document details the structure, components, and usage patterns of spirv-std.

For information about the compiler backend that translates Rust code to SPIR-V, see [rustc_codegen_spirv](#3.1). For details about the build system integration, see [spirv-builder](#3.2).

## Library Structure

spirv-std is organized as a modular library that provides various GPU programming abstractions and interfaces with external mathematics libraries.

```mermaid
graph TD
    subgraph "spirv-std Package Structure"
        main["spirv-std\nMain library"]
        macros["spirv-std-macros\nProcedural macros"]
        types["spirv-std-types\nShared type definitions"]
    end
    
    subgraph "External Dependencies"
        glam["glam\nVector math library"]
        num_traits["num-traits\nNumeric traits"]
        bitflags["bitflags\nFlag constants"]
    end
    
    main --> macros
    main --> types
    main --> glam
    main --> num_traits
    main --> bitflags
    
    macros --> types
```

Sources: [crates/spirv-std/Cargo.toml:1-28](), [crates/spirv-std/macros/Cargo.toml:1-20](), [crates/spirv-std/shared/Cargo.toml:1-13]()

## Core Modules

spirv-std provides several core modules, each targeting specific aspects of GPU shader programming:

| Module | Purpose | Primary Types |
|--------|---------|---------------|
| Vector | Vector mathematics | Vec2, Vec3, Vec4 |
| Matrix | Matrix operations | Mat2, Mat3, Mat4 |
| Image | Texture operations | Image1D, Image2D, Image3D |
| Sampler | Texture sampling | Sampler, SamplerFilterMode |
| Ray Tracing | Ray acceleration structures | AccelerationStructure, Ray |
| Memory | Memory access patterns | WorkgroupMemory, StorageBuffer |
| Intrinsics | Low-level GPU operations | Derivatives, atomics, barriers |

## Target-Specific Configurations

spirv-std employs conditional compilation to adapt its behavior based on the target architecture:

```mermaid
graph TD
    spirv_std["spirv-std"]
    
    subgraph "Conditional Compilation"
        spirv["target_arch = 'spirv'\nGPU shader environment"]
        non_spirv["target_arch != 'spirv'\nCPU testing environment"]
    end
    
    spirv_std --> spirv
    spirv_std --> non_spirv
    
    spirv --> spirv_deps["Dependencies:\n- num-traits (with libm)\n- glam (with libm)"]
    non_spirv --> non_spirv_deps["Dependencies:\n- num-traits (default features)\n- glam (default features)"]
```

Sources: [crates/spirv-std/Cargo.toml:18-24]()

This dual-mode configuration ensures that:
1. When targeting SPIR-V, the library uses libm-based implementations suitable for the GPU environment
2. When used in a non-SPIR-V environment (e.g., for testing), it uses standard platform implementations

## Mathematical Foundation

spirv-std integrates with the GLAM vector math library to provide efficient vector and matrix operations:

```mermaid
classDiagram
    class Vec2 {
        +x: f32
        +y: f32
        +new(x, y)
        +dot(other)
        +normalize()
    }
    
    class Vec3 {
        +x: f32
        +y: f32
        +z: f32
        +new(x, y, z)
        +dot(other)
        +cross(other)
        +normalize()
    }
    
    class Vec4 {
        +x: f32
        +y: f32
        +z: f32
        +w: f32
        +new(x, y, z, w)
        +dot(other)
        +normalize()
    }
    
    class Mat4 {
        +columns: [Vec4; 4]
        +new_identity()
        +mul_vec4(vec)
        +inverse()
    }
    
    GLAM --> Vec2 : provides
    GLAM --> Vec3 : provides
    GLAM --> Vec4 : provides
    GLAM --> Mat4 : provides
    
    spirv_std --> GLAM : integrates
```

Sources: [crates/spirv-std/Cargo.toml:20-24]()

## Shader Entry Points and Attributes

A key component of spirv-std is the attribute system provided by spirv-std-macros, which enables shader entry point annotations and resource binding:

```mermaid
graph TD
    subgraph "User Shader Code"
        shader_code["Shader Function"]
    end
    
    subgraph "spirv-std-macros"
        spirv_attr["#[spirv(...)] Attribute"]
        shader_type["Shader Type\nvertex, fragment, compute"]
        binding_attr["Resource Binding\ndescriptor_set, binding"]
        io_attr["I/O Attributes\nlocation, built-in variables"]
    end
    
    shader_code --> spirv_attr
    spirv_attr --> shader_type
    spirv_attr --> binding_attr
    spirv_attr --> io_attr
```

Sources: [crates/spirv-std/macros/Cargo.toml:13-20]()

## Cross-Language Binary Interface

spirv-std provides the crucial interface between Rust code and the SPIR-V execution environment:

```mermaid
graph LR
    subgraph "Rust Code"
        rust_types["Rust Types"]
        rust_functions["Rust Functions"]
    end
    
    subgraph "spirv-std"
        type_mapping["Type Mapping"]
        binding_model["Resource Binding Model"]
        memory_model["Memory Model"]
        intrinsics["SPIR-V Intrinsics"]
    end
    
    subgraph "SPIR-V"
        spirv_types["SPIR-V Types"]
        spirv_functions["SPIR-V Functions"]
        spirv_variables["SPIR-V Variables"]
    end
    
    rust_types --> type_mapping
    rust_functions --> binding_model
    rust_functions --> memory_model
    
    type_mapping --> spirv_types
    binding_model --> spirv_variables
    memory_model --> spirv_variables
    intrinsics --> spirv_functions
```

Sources: [crates/spirv-std/Cargo.toml:1-28](), [crates/spirv-std/shared/Cargo.toml:1-13]()

## Usage Pattern

When using spirv-std to write shaders, the typical workflow is:

```mermaid
graph TD
    subgraph "Shader Development Flow"
        imports["Import spirv-std types and functions"]
        entry["Define entry point with #[spirv(...)] attribute"]
        inputs["Process inputs with appropriate attributes"]
        resources["Access shader resources via binding attributes"]
        compute["Perform shader computations"]
        output["Write to outputs with location attributes"]
    end
    
    imports --> entry
    entry --> inputs
    inputs --> resources
    resources --> compute
    compute --> output
```

Sources: [crates/spirv-std/Cargo.toml:1-28](), [crates/spirv-std/macros/Cargo.toml:1-20]()

## Module Relationships

The components of spirv-std work together to provide a comprehensive environment for GPU programming:

```mermaid
graph TD
    spirv_std["spirv-std"]
    
    subgraph "Core Modules"
        vector["Vector Types"]
        matrix["Matrix Types"]
        image["Image Types"]
        sampler["Sampler Types"]
        ray["Ray Tracing"]
        memory["Memory Operations"]
        intrinsics["Architecture Intrinsics"]
    end
    
    subgraph "GPU Programming Patterns"
        vertex["Vertex Processing"]
        fragment["Fragment Processing"]
        compute["Compute Operations"]
        raytracing["Ray Tracing Pipeline"]
    end
    
    spirv_std --> vector
    spirv_std --> matrix
    spirv_std --> image
    spirv_std --> sampler
    spirv_std --> ray
    spirv_std --> memory
    spirv_std --> intrinsics
    
    vector --> vertex
    vector --> fragment
    vector --> compute
    
    matrix --> vertex
    matrix --> compute
    
    image --> fragment
    sampler --> fragment
    
    ray --> raytracing
    
    memory --> compute
    intrinsics --> compute
```

Sources: [crates/spirv-std/Cargo.toml:1-28]()

## Summary

The spirv-std library serves as the foundation for GPU shader development in Rust by:

1. Providing GPU-compatible types and functions
2. Offering attribute macros for shader entry points and resource binding
3. Integrating with mathematics libraries like GLAM
4. Supporting conditional compilation for different target environments
5. Creating a bridge between the Rust type system and SPIR-V

This standard library is a critical component of the rust-gpu ecosystem, enabling developers to write type-safe, idiomatic Rust code that can be compiled to efficient SPIR-V shaders.

---

# Page: Ray Tracing

# Ray Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_spirv-types/src/compile_result.rs](crates/rustc_codegen_spirv-types/src/compile_result.rs)
- [crates/spirv-builder/src/watch.rs](crates/spirv-builder/src/watch.rs)
- [crates/spirv-std/src/arch/barrier.rs](crates/spirv-std/src/arch/barrier.rs)
- [crates/spirv-std/src/arch/derivative.rs](crates/spirv-std/src/arch/derivative.rs)
- [crates/spirv-std/src/memory.rs](crates/spirv-std/src/memory.rs)
- [crates/spirv-std/src/ray_tracing.rs](crates/spirv-std/src/ray_tracing.rs)
- [crates/spirv-std/src/runtime_array.rs](crates/spirv-std/src/runtime_array.rs)
- [tests/ui/arch/control_barrier.rs](tests/ui/arch/control_barrier.rs)
- [tests/ui/arch/memory_barrier.rs](tests/ui/arch/memory_barrier.rs)

</details>



This page documents the ray tracing capabilities provided by the `spirv-std` crate in rust-gpu. It details the types, operations, and usage patterns for implementing GPU-based ray tracing in Rust shaders using the SPIR-V ray tracing extensions.

## Overview

Ray tracing in rust-gpu is implemented through low-level bindings to SPIR-V ray tracing operations, providing a safe Rust interface around the underlying GPU functionality. The implementation supports both ray queries for shader-based ray tracing and ray tracing pipeline features.

```mermaid
flowchart TD
    subgraph "Ray Tracing Components"
        accStruct["AccelerationStructure"]
        rayFlags["RayFlags"]
        rayQuery["RayQuery"]
        intersectionTypes["Intersection Types"]
    end

    subgraph "Operations"
        traceRay["trace_ray()"]
        queryInit["initialize()"]
        queryProc["proceed()"]
        queryInfo["get_intersection_*()"]
    end

    accStruct --> traceRay
    rayFlags --> traceRay
    rayFlags --> queryInit
    rayQuery --> queryInit
    rayQuery --> queryProc
    rayQuery --> queryInfo
    queryInfo --> intersectionTypes
```

Sources: [crates/spirv-std/src/ray_tracing.rs:1-169]()

## Core Types

### Acceleration Structure

An acceleration structure is a special data structure that optimizes ray-scene intersection tests. It is represented by the `AccelerationStructure` type in rust-gpu.

```rust
#[spirv(acceleration_structure)]
#[derive(Copy, Clone)]
#[repr(C)]
pub struct AccelerationStructure {
    _anti_zst_padding: core::mem::MaybeUninit<u32>,
}
```

The `AccelerationStructure` type is an opaque reference to an acceleration structure handle defined in the client API (e.g., Vulkan). It provides methods for conversion from raw handles and for tracing rays.

Key methods:
- `from_u64(id: u64)` - Converts a 64-bit handle to an acceleration structure
- `from_vec(id: impl Vector<u32, 2>)` - Converts a vector of two 32-bit integers to an acceleration structure
- `trace_ray<T>()` - Traces a ray through the acceleration structure

Sources: [crates/spirv-std/src/ray_tracing.rs:10-135]()

### Ray Flags

The `RayFlags` bitflags control the behavior of ray traversal during ray tracing operations:

```rust
bitflags::bitflags! {
    pub struct RayFlags: u32 {
        const NONE = 0;
        const OPAQUE = 1;
        const NO_OPAQUE = 2;
        const TERMINATE_ON_FIRST_HIT = 4;
        const SKIP_CLOSEST_HIT_SHADER = 8;
        const CULL_BACK_FACING_TRIANGLES = 16;
        const CULL_FRONT_FACING_TRIANGLES = 32;
        const CULL_OPAQUE = 64;
        const CULL_NO_OPAQUE = 128;
        const SKIP_TRIANGLES = 256;
        const SKIP_AABBS = 512;
    }
}
```

These flags control various aspects of ray behavior, such as whether to treat geometry as opaque, when to terminate traversal, and which types of geometry to cull.

Sources: [crates/spirv-std/src/ray_tracing.rs:137-168]()

### Ray Query

The `RayQuery` type represents an ongoing ray traversal operation:

```rust
#[spirv(ray_query)]
#[repr(C)]
pub struct RayQuery {
    _anti_zst_padding: core::mem::MaybeUninit<u32>,
}
```

Ray queries provide a way to perform ray tracing operations in any shader stage, not just dedicated ray tracing shaders. The type is created using the `ray_query!` macro:

```rust
ray_query!(let query);  // Immutable ray query
ray_query!(let mut query);  // Mutable ray query
```

Sources: [crates/spirv-std/src/ray_tracing.rs:196-228]()

### Intersection Types

There are two types of intersections in ray queries:

1. `CandidateIntersection` - Represents the current intersection candidate being considered:
   - `Triangle` - A potential intersection with a triangle
   - `AABB` - A potential intersection with an axis-aligned bounding box

2. `CommittedIntersection` - Represents an intersection that has been committed:
   - `None` - No intersection is committed
   - `Triangle` - An intersection with a triangle has been committed
   - `Generated` - A user-generated intersection has been committed

Sources: [crates/spirv-std/src/ray_tracing.rs:170-193]()

## Ray Tracing Workflow

```mermaid
sequenceDiagram
    participant Shader as "Shader Code"
    participant RayQuery as "RayQuery"
    participant AccelStruct as "AccelerationStructure"
    participant Memory as "GPU Memory"
    
    Note over Shader: Create ray query
    Shader->>RayQuery: ray_query!(let mut query)
    
    Note over Shader: Initialize ray
    Shader->>RayQuery: initialize(accel_struct, ...)
    RayQuery->>AccelStruct: Access acceleration structure
    AccelStruct->>Memory: Prepare traversal data
    
    loop Ray traversal
        Shader->>RayQuery: proceed()
        RayQuery->>AccelStruct: Trace next intersection
        AccelStruct-->>RayQuery: Return intersection status
        RayQuery-->>Shader: Return traversal status
        
        alt Candidate found
            Shader->>RayQuery: get_candidate_intersection_*()
            RayQuery-->>Shader: Return intersection data
            
            alt Accept intersection
                Shader->>RayQuery: confirm_intersection()
            else Reject intersection
                Note over Shader: Continue traversal
            end
        else Traversal complete
            Shader->>RayQuery: get_committed_intersection_*()
            RayQuery-->>Shader: Return final intersection data
            Note over Shader: Process hit or miss
        end
    end
```

Sources: [crates/spirv-std/src/ray_tracing.rs:229-892]()

## Ray Tracing Operations

### Tracing Rays

The `trace_ray` method of `AccelerationStructure` launches a ray traversal:

```rust
unsafe fn trace_ray<T>(
    &self,
    ray_flags: RayFlags,
    cull_mask: i32,
    sbt_offset: i32,
    sbt_stride: i32,
    miss_index: i32,
    ray_origin: impl Vector<f32, 3>,
    ray_tmin: f32,
    ray_direction: impl Vector<f32, 3>,
    ray_tmax: f32,
    payload: &mut T,
)
```

This operation is used in ray generation, closest hit, and miss shaders to trace a ray and potentially invoke other shaders in the ray tracing pipeline.

Sources: [crates/spirv-std/src/ray_tracing.rs:62-134]()

### Ray Query Operations

Ray queries follow a specific workflow:

1. **Initialization**: Set up the ray query parameters
   ```rust
   unsafe fn initialize(
       &mut self,
       acceleration_structure: &AccelerationStructure,
       ray_flags: RayFlags,
       cull_mask: u32,
       ray_origin: impl Vector<f32, 3>,
       ray_tmin: f32,
       ray_direction: impl Vector<f32, 3>,
       ray_tmax: f32,
   )
   ```

2. **Traversal**: Process intersections until complete
   ```rust
   unsafe fn proceed(&self) -> bool
   ```

3. **Candidate Processing**: Examine and potentially confirm intersections
   ```rust
   unsafe fn get_candidate_intersection_type(&self) -> CandidateIntersection
   unsafe fn confirm_intersection(&self)
   ```

4. **Result Retrieval**: Get information about committed intersections
   ```rust
   unsafe fn get_committed_intersection_type(&self) -> CommittedIntersection
   unsafe fn get_committed_intersection_t(&self) -> f32
   ```

Sources: [crates/spirv-std/src/ray_tracing.rs:230-928]()

## Integration with `spirv-std`

Ray tracing functionality is integrated with other components of the `spirv-std` library:

```mermaid
graph TD
    subgraph "spirv-std Components"
        rayTracing["ray_tracing"]
        vector["vector"]
        memory["memory"]
        arch["arch"]
    end
    
    subgraph "Ray Tracing Types"
        accStruct["AccelerationStructure"]
        rayQuery["RayQuery"]
        rayFlags["RayFlags"]
    end
    
    subgraph "Vector Types"
        vec2["Vector<f32, 2>"]
        vec3["Vector<f32, 3>"]
    end
    
    rayTracing --> accStruct
    rayTracing --> rayQuery
    rayTracing --> rayFlags
    
    vector --> vec2
    vector --> vec3
    
    accStruct --> vec2
    rayQuery --> vec3
    rayQuery --> vec2
    
    arch --> memory
```

Sources: [crates/spirv-std/src/ray_tracing.rs:6-8](), [crates/spirv-std/src/memory.rs:1-100]()

## Usage Example

Below is a conceptual example of using ray tracing in a shader:

```rust
#[spirv(ray_generation)]
pub fn main() {
    // Create acceleration structure from handle
    let accel_struct = unsafe { AccelerationStructure::from_u64(handle) };
    
    // Set up ray parameters
    let ray_flags = RayFlags::TERMINATE_ON_FIRST_HIT;
    let ray_origin = vec3(0.0, 0.0, 0.0);
    let ray_direction = vec3(0.0, 0.0, 1.0);
    
    // Option 1: Using trace_ray
    let mut payload = HitPayload { hit: false, distance: 0.0 };
    unsafe {
        accel_struct.trace_ray(
            ray_flags, 0xFF, 0, 0, 0,
            ray_origin, 0.001, ray_direction, 100.0,
            &mut payload
        );
    }
    
    // Option 2: Using ray query
    ray_query!(let mut query);
    unsafe {
        query.initialize(
            &accel_struct, ray_flags, 0xFF,
            ray_origin, 0.001, ray_direction, 100.0
        );
        
        while query.proceed() {
            if query.get_candidate_intersection_type() == CandidateIntersection::Triangle {
                query.confirm_intersection();
            }
        }
        
        if query.get_committed_intersection_type() != CommittedIntersection::None {
            // Process hit
            let t = query.get_committed_intersection_t();
        }
    }
}
```

## Performance Considerations

Ray tracing operations can be expensive, and several optimizations are available:

| Optimization | Description | Usage |
|--------------|-------------|-------|
| Early Termination | Stop traversal as soon as a hit is found | Use `RayFlags::TERMINATE_ON_FIRST_HIT` |
| Culling | Skip certain types of geometry | Use appropriate culling flags |
| Skip Shaders | Avoid invoking certain shaders | Use `RayFlags::SKIP_CLOSEST_HIT_SHADER` |
| Acceleration Structure Quality | Trade build time vs. traversal performance | Configure when building the acceleration structure |

Sources: [crates/spirv-std/src/ray_tracing.rs:137-167]()

## Implementation Details

The ray tracing functionality in rust-gpu is implemented using inline SPIR-V assembly through the `asm!` macro, which directly emits SPIR-V instructions for ray tracing operations. This approach provides direct access to the hardware ray tracing capabilities exposed through SPIR-V.

For example, the `trace_ray` method is implemented as:

```rust
asm! {
    "%acceleration_structure = OpLoad _ {acceleration_structure}",
    "%ray_origin = OpLoad _ {ray_origin}",
    "%ray_direction = OpLoad _ {ray_direction}",
    "OpTraceRayKHR \
    %acceleration_structure \
    {ray_flags} \
    {cull_mask} \
    {sbt_offset} \
    {sbt_stride} \
    {miss_index} \
    %ray_origin \
    {ray_tmin} \
    %ray_direction \
    {ray_tmax} \
    {payload}",
    // Various arguments
}
```

Similarly, ray query operations are implemented using the appropriate SPIR-V instructions such as `OpRayQueryInitializeKHR`, `OpRayQueryProceedKHR`, and various query instructions.

Sources: [crates/spirv-std/src/ray_tracing.rs:106-133](), [crates/spirv-std/src/ray_tracing.rs:258-279]()

## Limitations

1. Ray tracing operations are unsafe by default, requiring the `unsafe` keyword when used.
2. The GPU must support the appropriate ray tracing extensions.
3. Ray tracing in compute shaders may require additional synchronization using memory barriers (see [Memory Operations](3.3.1)).

Sources: [crates/spirv-std/src/ray_tracing.rs:24-26](), [crates/spirv-std/src/arch/barrier.rs:1-194]()

---

# Page: Example Shaders

# Example Shaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/runners/cpu/src/main.rs](examples/runners/cpu/src/main.rs)
- [examples/runners/wgpu/builder/src/main.rs](examples/runners/wgpu/builder/src/main.rs)
- [examples/shaders/compute-shader/Cargo.toml](examples/shaders/compute-shader/Cargo.toml)
- [examples/shaders/compute-shader/src/lib.rs](examples/shaders/compute-shader/src/lib.rs)
- [examples/shaders/mouse-shader/Cargo.toml](examples/shaders/mouse-shader/Cargo.toml)
- [examples/shaders/shared/Cargo.toml](examples/shaders/shared/Cargo.toml)
- [examples/shaders/shared/src/lib.rs](examples/shaders/shared/src/lib.rs)
- [examples/shaders/simplest-shader/Cargo.toml](examples/shaders/simplest-shader/Cargo.toml)
- [examples/shaders/simplest-shader/src/lib.rs](examples/shaders/simplest-shader/src/lib.rs)
- [examples/shaders/sky-shader/Cargo.toml](examples/shaders/sky-shader/Cargo.toml)
- [examples/shaders/sky-shader/src/lib.rs](examples/shaders/sky-shader/src/lib.rs)
- [tests/deps-helper/Cargo.toml](tests/deps-helper/Cargo.toml)

</details>



This page documents the example shaders included in the Rust-GPU repository. These examples demonstrate how to write various types of GPU shaders in Rust using the `spirv-std` library and how they are compiled to SPIR-V using the Rust-GPU toolchain. They serve as practical references for developers learning how to use Rust-GPU for shader development.

For information about running these shaders, see [Runner Applications](#5).

## Overview of Example Shaders

The Rust-GPU repository includes several example shaders that demonstrate different shader types and techniques:

```mermaid
graph TD
    subgraph "Example Shaders"
        sky["Sky Shader<br>(Atmospheric Scattering)"]
        compute["Compute Shader<br>(Collatz Conjecture)"]
        simplest["Simplest Shader<br>(Basic Color Output)"]
        mouse["Mouse Shader<br>(Input Handling)"]
    end
    
    subgraph "Shared Components"
        shared["shared Library<br>(Common Utilities)"]
    end
    
    subgraph "Standard Library"
        spirv_std["spirv-std<br>(SPIR-V Standard Library)"]
    end
    
    subgraph "Runtime"
        cpu["CPU Runner"]
        wgpu["wgpu Runner"]
        vulkan["Vulkan/ash Runner"]
    end
    
    sky --> shared
    mouse --> shared
    simplest --> shared
    
    sky --> spirv_std
    compute --> spirv_std
    simplest --> spirv_std
    mouse --> spirv_std
    shared --> spirv_std
    
    cpu --> sky
    wgpu --> sky
    wgpu --> compute
    wgpu --> simplest
    wgpu --> mouse
    vulkan --> sky
```

Sources: [examples/shaders/sky-shader/Cargo.toml](), [examples/shaders/compute-shader/Cargo.toml](), [examples/shaders/simplest-shader/Cargo.toml](), [examples/shaders/mouse-shader/Cargo.toml](), [examples/shaders/shared/Cargo.toml](), [examples/runners/wgpu/builder/src/main.rs:20-26]()

## Shared Functionality

The example shaders use a common `shared` library that provides utility functions and data structures:

```mermaid
classDiagram
    class ShaderConstants {
        +width: u32
        +height: u32
        +time: f32
        +cursor_x: f32
        +cursor_y: f32
        +drag_start_x: f32
        +drag_start_y: f32
        +drag_end_x: f32
        +drag_end_y: f32
        +mouse_button_pressed: u32
        +mouse_button_press_time: [f32; 3]
    }
    
    class UtilityFunctions {
        +saturate(x: f32): f32
        +pow(v: Vec3, power: f32): Vec3
        +exp(v: Vec3): Vec3
        +acos_approx(v: f32): f32
        +smoothstep(edge0: f32, edge1: f32, x: f32): f32
    }
    
    ShaderConstants <-- UtilityFunctions : "used by"
```

Sources: [examples/shaders/shared/src/lib.rs:16-40](), [examples/shaders/shared/src/lib.rs:42-68]()

The `ShaderConstants` struct provides a standardized way to pass runtime data to shaders, including:
- Window dimensions
- Time information
- Cursor position
- Mouse drag state
- Mouse button press information

These constants are passed to shaders using push constants, a lightweight mechanism for passing small amounts of data to shaders.

## Sky Shader

The sky shader is the most complex example and demonstrates atmospheric scattering simulation in real-time:

```mermaid
flowchart TD
    subgraph "Sky Shader Pipeline"
        vs["main_vs<br>Vertex Shader"]
        fs["main_fs<br>Fragment Shader"]
    end
    
    subgraph "Core Rendering Logic"
        sky_func["sky()<br>Atmospheric Model"]
        tonemap["tonemap()<br>HDR to LDR"]
        get_ray_dir["get_ray_dir()<br>Ray Direction"]
    end
    
    subgraph "Atmospheric Scattering"
        total_rayleigh["total_rayleigh()<br>Rayleigh Scattering"]
        total_mie["total_mie()<br>Mie Scattering"]
        rayleigh_phase["rayleigh_phase()<br>Phase Function"]
        hg_phase["henyey_greenstein_phase()<br>Phase Function"]
        sun_intensity["sun_intensity()<br>Sun Light Model"]
    end
    
    vs --> fs
    fs --> sky_func
    sky_func --> total_rayleigh
    sky_func --> total_mie
    sky_func --> rayleigh_phase
    sky_func --> hg_phase
    sky_func --> sun_intensity
    fs --> get_ray_dir
    fs --> tonemap
```

Sources: [examples/shaders/sky-shader/src/lib.rs:3-172]()

The sky shader simulates realistic atmospheric scattering with the following components:

1. **Vertex Shader**: Creates a full-screen triangle using vertex indices [examples/shaders/sky-shader/src/lib.rs:174-182]()

2. **Fragment Shader**: Renders the sky color for each pixel [examples/shaders/sky-shader/src/lib.rs:138-159]()

3. **Atmospheric Model**: Simulates:
   - Rayleigh scattering (blue sky)
   - Mie scattering (haze around the sun)
   - Solar disk
   - Tone mapping to convert HDR to LDR

The shader uses several physical constants to parameterize the atmospheric simulation:

| Constant | Value | Purpose |
|----------|-------|---------|
| `DEPOLARIZATION_FACTOR` | 0.035 | Models light polarization in atmosphere |
| `MIE_COEFFICIENT` | 0.005 | Controls haze density |
| `MIE_DIRECTIONAL_G` | 0.8 | Controls size of sun halo |
| `RAYLEIGH` | 1.0 | Scales Rayleigh scattering |
| `TURBIDITY` | 2.0 | Controls atmospheric clarity |

Sources: [examples/shaders/sky-shader/src/lib.rs:17-31]()

The shader also demonstrates the use of specialization constants (`sun_intensity_extra_spec_const_factor`) to test the Rust-GPU specialization constant mechanism [examples/shaders/sky-shader/src/lib.rs:167-168]().

## Compute Shader

The compute shader demonstrates how to implement general-purpose computation on the GPU:

```mermaid
flowchart TD
    subgraph "Compute Shader Structure"
        main["main_cs<br>(Compute Shader Entry Point)"]
        collatz["collatz()<br>Length Calculation"]
    end
    
    subgraph "Input/Output"
        buffer["Storage Buffer<br>prime_indices"]
    end
    
    subgraph "Thread Organization"
        dispatch["Dispatch<br>(64 threads per workgroup)"]
    end
    
    dispatch --> main
    main --> collatz
    main --> buffer
    collatz --> buffer
```

Sources: [examples/shaders/compute-shader/src/lib.rs:1-39]()

The compute shader implements the Collatz conjecture calculation:
1. Takes a number and repeatedly applies the rule:
   - If even, divide by 2
   - If odd, multiply by 3 and add 1
2. Counts how many steps until reaching 1
3. Returns `u32::MAX` if overflow detected

Key features demonstrated:
- Compute shader entry point with thread configuration (`#[spirv(compute(threads(64)))]`)
- Storage buffer usage (`#[spirv(storage_buffer, descriptor_set = 0, binding = 0)]`)
- Pure computational algorithm without graphics-specific operations

## Simplest Shader

As the name suggests, this is the most basic shader example:

```mermaid
flowchart LR
    subgraph "Simplest Shader"
        vs["main_vs<br>Vertex Shader"]
        fs["main_fs<br>Fragment Shader"]
    end
    
    vs -->|"Generate Triangle<br>Vertices"| fs
    fs -->|"Output Red Color<br>vec4(1.0, 0.0, 0.0, 1.0)"| output["Framebuffer"]
```

Sources: [examples/shaders/simplest-shader/src/lib.rs:1-24]()

The simplest shader demonstrates the minimal code needed to create a complete shader in Rust-GPU:

1. **Vertex Shader**: Generates a triangle using vertex indices [examples/shaders/simplest-shader/src/lib.rs:13-24]()
2. **Fragment Shader**: Outputs a solid red color [examples/shaders/simplest-shader/src/lib.rs:8-11]()

This example is useful for understanding the basic structure of Rust-GPU shaders and as a minimal template to start from.

## Running Example Shaders

The example shaders can be executed using different runners:

```mermaid
flowchart TD
    subgraph "Examples"
        sky["Sky Shader"]
        compute["Compute Shader"]
        simplest["Simplest Shader"]
        mouse["Mouse Shader"]
    end
    
    subgraph "Build Process"
        spirv_builder["spirv-builder"]
        spirv_module["SPIR-V Modules"]
    end
    
    subgraph "Runners"
        cpu["CPU Runner<br>(Software Emulation)"]
        wgpu["wgpu Runner<br>(Cross-platform API)"]
        vulkan["Vulkan/ash Runner<br>(Direct Vulkan)"]
    end
    
    sky --> spirv_builder
    compute --> spirv_builder
    simplest --> spirv_builder
    mouse --> spirv_builder
    
    spirv_builder --> spirv_module
    
    spirv_module --> cpu
    spirv_module --> wgpu
    spirv_module --> vulkan
```

Sources: [examples/runners/wgpu/builder/src/main.rs:1-26](), [examples/runners/cpu/src/main.rs:99-160]()

The CPU runner provides a software execution environment for testing shaders without a GPU. It's particularly useful for:
- Testing on systems without GPU support
- Debugging shader logic
- Ensuring portability across different platforms

The CPU runner for the sky shader demonstrates how to:
1. Set up push constants (`ShaderConstants`)
2. Evaluate the shader for each pixel
3. Apply color space conversion (linear to sRGB) for display

Sources: [examples/runners/cpu/src/main.rs:82-97](), [examples/runners/cpu/src/main.rs:132-147]()

## Conclusion

The example shaders in Rust-GPU demonstrate how to write different types of shaders in Rust that are compiled to SPIR-V. They provide practical reference implementations that developers can study and extend for their own shader development. 

These examples showcase:
- Graphics shaders (sky, simplest)
- Compute shaders (Collatz)
- Input handling (mouse)
- Common patterns and best practices for GPU programming in Rust

For more information on running these shaders in different environments, refer to the [Runner Applications](#5) page.

---

# Page: Sky Shader

# Sky Shader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/runners/cpu/src/main.rs](examples/runners/cpu/src/main.rs)
- [examples/runners/wgpu/builder/src/main.rs](examples/runners/wgpu/builder/src/main.rs)
- [examples/shaders/compute-shader/src/lib.rs](examples/shaders/compute-shader/src/lib.rs)
- [examples/shaders/shared/src/lib.rs](examples/shaders/shared/src/lib.rs)
- [examples/shaders/simplest-shader/src/lib.rs](examples/shaders/simplest-shader/src/lib.rs)
- [examples/shaders/sky-shader/src/lib.rs](examples/shaders/sky-shader/src/lib.rs)

</details>



## Purpose and Scope

This document details the Sky Shader example in the rust-gpu repository. The Sky Shader is a physically-based atmospheric rendering shader that demonstrates how Rust can be used to write complex graphics shader code that compiles to SPIR-V. This implementation is a port from GLSL code to Rust, showcasing both the capability of rust-gpu for shader development and the implementation of atmospheric light scattering algorithms.

For information about other example shaders, see [Example Shaders](#4).

Sources: [examples/shaders/sky-shader/src/lib.rs:1-1]()

## Overview

The Sky Shader implements the Preetham atmospheric scattering model, which simulates how sunlight interacts with air molecules and other particles in the atmosphere. It calculates both Rayleigh scattering (from air molecules, causing the blue sky) and Mie scattering (from larger particles like dust and water droplets, causing the whitish haze around the sun).

```mermaid
flowchart TD
    subgraph "Sky Shader Components"
        direction TB
        entry["Entry Points (main_fs, main_vs)"]
        fs["Fragment Shader (fs)"]
        sky["Sky Color Calculator (sky)"]
        
        subgraph "Atmospheric Scattering"
            direction TB
            ray["Rayleigh Scattering (total_rayleigh)"]
            mie["Mie Scattering (total_mie)"]
            phase["Phase Functions
            - rayleigh_phase
            - henyey_greenstein_phase"]
            sun["Sun Intensity (sun_intensity)"]
        end
        
        utils["Utility Functions
        - tonemap
        - get_ray_dir"]
        
        constants["Physical Constants
        - RAYLEIGH_ZENITH_LENGTH
        - MIE_ZENITH_LENGTH
        - DEPOLARIZATION_FACTOR
        - etc."]
    end
    
    entry --> fs
    fs --> sky
    fs --> utils
    sky --> ray
    sky --> mie
    sky --> phase
    sky --> sun
    ray -.-> constants
    mie -.-> constants
```

Sources: [examples/shaders/sky-shader/src/lib.rs:1-159]()

## Physical Model and Implementation

The Sky Shader uses a comprehensive set of physical constants and mathematical functions to accurately model atmospheric light scattering.

### Physical Constants

The shader defines numerous physical constants that control the appearance of the sky:

| Constant | Purpose |
|----------|---------|
| `DEPOLARIZATION_FACTOR` | Controls light depolarization in the atmosphere |
| `MIE_COEFFICIENT` | Main coefficient for Mie scattering intensity |
| `MIE_DIRECTIONAL_G` | Controls directional scattering for Mie (higher = stronger forward scattering) |
| `MIE_ZENITH_LENGTH` | Atmospheric thickness parameter for Mie scattering |
| `RAYLEIGH` | Main coefficient for Rayleigh scattering intensity |
| `RAYLEIGH_ZENITH_LENGTH` | Atmospheric thickness parameter for Rayleigh scattering |
| `TURBIDITY` | Controls atmospheric haziness |
| `PRIMARIES` | RGB wavelengths (used for wavelength-dependent scattering) |

Sources: [examples/shaders/sky-shader/src/lib.rs:17-31]()

### Atmospheric Scattering Process

```mermaid
flowchart TB
    subgraph "Light Path and Scattering"
        direction TB
        sun["Sun Light Source"]
        atmosphere["Atmosphere"]
        viewDir["View Direction"]
        pixel["Pixel Color"]
        
        subgraph "Scattering Calculations"
            direction TB
            optical["Optical Length (s_r, s_m)"]
            extinction["Extinction Factor (fex)"]
            inScattering["In-Scattering (lin)"]
            sunDisc["Sun Disc Rendering"]
        end
    end
    
    sun --> atmosphere
    viewDir --> atmosphere
    atmosphere --> scattering
    
    optical --> extinction
    extinction --> inScattering
    inScattering --> pixel
    sunDisc --> pixel
```

Sources: [examples/shaders/sky-shader/src/lib.rs:74-129]()

### Key Functions

The implementation includes several key functions:

1. **Scattering Calculations**:
   - `total_rayleigh` - Calculates Rayleigh scattering coefficients based on wavelength
   - `total_mie` - Calculates Mie scattering coefficients based on wavelength and turbidity
   - `rayleigh_phase` - Implements the Rayleigh phase function for directional scattering
   - `henyey_greenstein_phase` - Implements Henyey-Greenstein phase function for Mie scattering

2. **Sky Color Generation**:
   - `sky` - The primary function that calculates sky color for a given direction
   - `get_ray_dir` - Calculates ray direction from screen coordinates
   - `sun_intensity` - Calculates sun intensity based on its angular position

3. **Color Processing**:
   - `tonemap` - Applies tone mapping to convert high dynamic range values to display range
   - `fs` - Main fragment shader function that orchestrates the sky rendering process

Sources: [examples/shaders/sky-shader/src/lib.rs:33-159]()

## Integration with SPIR-V

The shader implements two SPIR-V entry points:

1. **Fragment Shader** (`main_fs`): Processes each pixel to calculate its color based on view direction, sun position, and atmospheric model.

2. **Vertex Shader** (`main_vs`): Creates a full-screen triangle without requiring vertex buffers, enabling the fragment shader to cover the entire screen.

```mermaid
classDiagram
    class ShaderConstants {
        +width: u32
        +height: u32
        +time: f32
        +cursor_x: f32
        +cursor_y: f32
        +drag_start_x: f32
        +drag_start_y: f32
        +drag_end_x: f32
        +drag_end_y: f32
        +mouse_button_pressed: u32
        +mouse_button_press_time: [f32; 3]
    }
    
    class sky_shader {
        +main_fs(frag_coord, constants, output, spec_constant) void
        +main_vs(vert_idx, builtin_pos) void
        +fs(constants, frag_coord, spec_constant) Vec4
        +sky(dir, sun_position, spec_constant) Vec3
        +tonemap(col) Vec3
    }
    
    class shared {
        +saturate(x) f32
        +pow(v, power) Vec3
        +exp(v) Vec3
        +acos_approx(v) f32
        +smoothstep(edge0, edge1, x) f32
    }
    
    sky_shader --> shared : uses
    sky_shader --> ShaderConstants : reads
```

Sources: [examples/shaders/sky-shader/src/lib.rs:161-182](), [examples/shaders/shared/src/lib.rs:17-40]()

## Example Usage in Runners

The Sky Shader can be used with different runner applications:

### CPU Runner

The CPU Runner demonstrates how the same shader code can be executed directly on the CPU:

```mermaid
flowchart LR
    subgraph "CPU Execution"
        minifb["minifb Window"]
        constants["ShaderConstants"]
        parallelExec["Parallel Pixel Evaluation (rayon)"]
        shader["shader_module::fs()"]
        srgb["sRGB Conversion"]
        display["Display Buffer"]
    end
    
    constants --> shader
    parallelExec --> shader
    shader --> srgb
    srgb --> display
    display --> minifb
```

The CPU Runner:
1. Creates a window using the minifb library
2. Populates `ShaderConstants` with window dimensions and other parameters
3. Evaluates the shader for each pixel in parallel using Rayon
4. Converts the linear RGB output to sRGB for display
5. Displays the resulting image buffer

Sources: [examples/runners/cpu/src/main.rs:99-160]()

### Build System Integration

The Sky Shader is integrated into the build system using `spirv-builder`, which enables the Rust shader code to be compiled to SPIR-V for GPU execution:

```mermaid
flowchart LR
    subgraph "Build Process"
        builder["SpirvBuilder"]
        shader["Sky Shader Crate"]
        spirv["SPIR-V Module"]
        entryPoints["Entry Point Metadata"]
    end
    
    builder --> shader : "builds"
    shader --> spirv : "compiles to"
    spirv --> entryPoints : "extracts"
```

Sources: [examples/runners/wgpu/builder/src/main.rs:21-21]()

## Key Implementation Details

### Tone Mapping

The sky shader implements tone mapping to convert high dynamic range values from atmospheric scattering to display range:

```
tonemap(col: Vec3) -> Vec3 {
    // see https://www.desmos.com/calculator/0eo9pzo1at
    const A: f32 = 2.35;
    const B: f32 = 2.8826666;
    const C: f32 = 789.7459;
    const D: f32 = 0.935;

    let z = pow(col, A);
    z / (pow(z, D) * B + Vec3::splat(C))
}
```

Sources: [examples/shaders/sky-shader/src/lib.rs:33-42]()

### Sky Color Calculation

The `sky` function is the core of the shader, handling:

1. Calculation of Rayleigh and Mie scattering coefficients
2. Determination of optical path length through the atmosphere
3. Computation of extinction factors (light lost to scattering)
4. In-scattering computation (light gained from scattering)
5. Sun disc rendering
6. Final color composition

The shader also includes a specialization constant (`sun_intensity_extra_spec_const_factor`) that serves as an integration test for SPIR-V specialization constants.

Sources: [examples/shaders/sky-shader/src/lib.rs:74-129]()

## Utility Functions

The shader uses several utility functions from the shared library:

| Function | Purpose |
|----------|---------|
| `saturate(x)` | Clamps a value to the [0,1] range |
| `pow(v, power)` | Element-wise power function for Vec3 |
| `exp(v)` | Element-wise exponential function for Vec3 |
| `acos_approx(v)` | Fast approximation of arccosine |
| `smoothstep(edge0, edge1, x)` | Smooth interpolation between edges |

Sources: [examples/shaders/shared/src/lib.rs:42-68]()

## Summary

The Sky Shader demonstrates how rust-gpu enables writing complex, physically-based shaders in Rust that can be compiled to SPIR-V for GPU execution or run directly on the CPU. It showcases:

1. Implementation of atmospheric light scattering (Rayleigh and Mie)
2. Use of mathematical models in shader code
3. Tone mapping techniques for HDR rendering
4. Integration with the rust-gpu build system
5. Flexibility to run on both GPU and CPU

This example serves as both a technical demonstration of rust-gpu's capabilities and as a reference implementation for atmospheric rendering techniques.

---

# Page: Compute Shader

# Compute Shader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/runners/cpu/src/main.rs](examples/runners/cpu/src/main.rs)
- [examples/runners/wgpu/builder/src/main.rs](examples/runners/wgpu/builder/src/main.rs)
- [examples/shaders/compute-shader/Cargo.toml](examples/shaders/compute-shader/Cargo.toml)
- [examples/shaders/compute-shader/src/lib.rs](examples/shaders/compute-shader/src/lib.rs)
- [examples/shaders/mouse-shader/Cargo.toml](examples/shaders/mouse-shader/Cargo.toml)
- [examples/shaders/shared/Cargo.toml](examples/shaders/shared/Cargo.toml)
- [examples/shaders/shared/src/lib.rs](examples/shaders/shared/src/lib.rs)
- [examples/shaders/simplest-shader/Cargo.toml](examples/shaders/simplest-shader/Cargo.toml)
- [examples/shaders/simplest-shader/src/lib.rs](examples/shaders/simplest-shader/src/lib.rs)
- [examples/shaders/sky-shader/Cargo.toml](examples/shaders/sky-shader/Cargo.toml)
- [examples/shaders/sky-shader/src/lib.rs](examples/shaders/sky-shader/src/lib.rs)
- [tests/deps-helper/Cargo.toml](tests/deps-helper/Cargo.toml)

</details>



This page documents the compute shader example in the rust-gpu project, explaining its implementation, execution model, and how it fits into the larger rust-gpu architecture. Compute shaders are used for general-purpose computation on the GPU rather than rendering graphics.

For information about other shader types, see [Example Shaders](#4) and [Sky Shader](#4.1).

## Overview

Compute shaders in rust-gpu allow developers to leverage GPU parallel processing for computational tasks. Unlike graphics shaders (vertex, fragment), compute shaders don't operate within a graphics pipeline but instead work directly on data buffers through workgroups of parallel executions.

The example compute shader in rust-gpu implements the Collatz conjecture algorithm, also known as the "3n+1" problem.

```mermaid
flowchart TD
    subgraph "Compute Shader Execution"
        dispatch["Dispatch Command"]
        workgroups["Workgroups Grid"]
        threads["Thread Execution (64 threads)"]
        storage["Storage Buffer"]
        
        dispatch --> workgroups
        workgroups --> threads
        threads <-->|"Read/Write"| storage
    end
```

Sources: [examples/shaders/compute-shader/src/lib.rs:32-39]()

## Implementation Details

The compute shader is implemented in the `examples/shaders/compute-shader` directory. The core functionality is contained in the `lib.rs` file.

### Collatz Conjecture Function

The compute shader implements the Collatz conjecture calculation, which follows these rules for any positive integer:
- If the number is even, divide it by 2
- If the number is odd, multiply it by 3 and add 1
- Repeat until reaching 1

The implementation tracks the number of steps required to reach 1 and handles potential overflows:

```mermaid
flowchart TD
    start["Start: Input n"]
    check_zero["Check if n == 0"]
    check_one["Check if n == 1"]
    even_odd["Is n even?"]
    divide["n = n / 2"]
    multiply["n = 3 * n + 1"]
    check_overflow["Check for overflow"]
    increment["Increment counter"]
    return_counter["Return counter"]
    return_none["Return None"]
    
    start --> check_zero
    check_zero -->|"Yes"| return_none
    check_zero -->|"No"| check_one
    check_one -->|"Yes"| return_counter
    check_one -->|"No"| even_odd
    even_odd -->|"Yes"| divide
    even_odd -->|"No"| check_overflow
    check_overflow -->|"Will overflow"| return_none
    check_overflow -->|"Safe"| multiply
    divide --> increment
    multiply --> increment
    increment --> check_one
```

Sources: [examples/shaders/compute-shader/src/lib.rs:10-29]()

### Main Compute Shader Function

The main compute shader entry point is defined with the `#[spirv(compute(threads(64)))]` attribute, specifying a local workgroup size of 64 threads:

```
#[spirv(compute(threads(64)))]
pub fn main_cs(
    #[spirv(global_invocation_id)] id: UVec3,
    #[spirv(storage_buffer, descriptor_set = 0, binding = 0)] prime_indices: &mut [u32],
) {
    let index = id.x as usize;
    prime_indices[index] = collatz(prime_indices[index]).unwrap_or(u32::MAX);
}
```

Key aspects:
- Uses the `global_invocation_id` to identify which element to process
- Accesses a storage buffer containing the input numbers
- Calls the `collatz` function on each element
- Stores either the step count or `u32::MAX` (for overflows) back in the buffer

Sources: [examples/shaders/compute-shader/src/lib.rs:32-39]()

## Project Structure and Build System

The compute shader is structured as a standalone Rust crate that targets SPIR-V:

```mermaid
graph TD
    subgraph "Compute Shader Project"
        lib["lib.rs<br>- Collatz function<br>- main_cs entry point"]
        cargo["Cargo.toml<br>- spirv-std dependency<br>- crate type configuration"]
    end
    
    subgraph "Build System"
        builder["spirv-builder<br>SpirvBuilder"]
        rustc["rustc + rustc_codegen_spirv"]
        spirv["SPIR-V Module"]
    end
    
    subgraph "Runner Application"
        wgpu["wgpu Runner"]
        gpu["GPU Execution"]
        buffer["Input/Output Buffer"]
    end
    
    lib --> builder
    cargo --> builder
    builder --> rustc
    rustc --> spirv
    spirv --> wgpu
    wgpu --> gpu
    gpu <--> buffer
```

Sources: [examples/shaders/compute-shader/Cargo.toml](), [examples/runners/wgpu/builder/src/main.rs:23]()

### Cargo Configuration

The compute shader is configured as both a dylib and a lib:

```toml
[lib]
crate-type = ["dylib", "lib"]

[dependencies]
spirv-std = { workspace = true }

[target.'cfg(not(target_arch = "spirv"))'.dependencies]
rayon = "1.5"
```

This configuration allows:
- Compilation to SPIR-V for GPU execution
- Usage as a regular Rust library for CPU-based execution via Rayon

Sources: [examples/shaders/compute-shader/Cargo.toml]()

## Execution Model

The compute shader follows SPIR-V's compute execution model:

| Concept | Description |
|---------|-------------|
| Workgroup | A group of shader invocations that execute together |
| Local Size | Number of invocations per workgroup (64 in this example) |
| Global Invocation ID | Unique ID across all workgroups |
| Storage Buffer | Memory accessible by both CPU and GPU |

When dispatched, the compute shader:
1. Receives a buffer of numbers to process
2. Each thread (identified by its global invocation ID) processes one element
3. Results are written back to the same buffer

```mermaid
sequenceDiagram
    participant App as Application
    participant CPU as CPU Memory
    participant GPU as GPU (Compute Shader)
    
    App->>CPU: Allocate and initialize buffer with numbers
    App->>GPU: Dispatch compute shader with buffer reference
    Note over GPU: Parallel execution of multiple workgroups
    
    par Parallel execution
        GPU->>GPU: Thread 0: Calculate Collatz for element 0
        GPU->>GPU: Thread 1: Calculate Collatz for element 1
        GPU->>GPU: Thread 2: Calculate Collatz for element 2
        GPU->>GPU: Thread n: Calculate Collatz for element n
    end
    
    GPU->>CPU: Write results back to buffer
    App->>CPU: Read computation results
```

Sources: [examples/shaders/compute-shader/src/lib.rs:32-39]()

## Integration with Runners

The compute shader is built along with other example shaders in the wgpu runner system:

```rust
build_shader("../../../shaders/compute-shader", false)?;
```

This indicates that the compute shader is intended to be used with the wgpu runner application, which can:
1. Create GPU buffers
2. Dispatch compute shaders
3. Read back results to the CPU

Sources: [examples/runners/wgpu/builder/src/main.rs:23]()

## Usage Considerations

When using compute shaders in rust-gpu, consider:

1. **Workgroup Size**: The 64-thread configuration is common but should be adjusted based on hardware and algorithm characteristics.

2. **Memory Access Patterns**: Compute shaders have various memory types (storage buffers, workgroup shared memory, etc.). This example uses a storage buffer.

3. **Synchronization**: When multiple workgroups need to coordinate, proper synchronization primitives should be used.

4. **CPU Fallback**: The example includes a CPU fallback using Rayon, which is useful for testing or environments without GPU support.

5. **Overflow Protection**: The Collatz implementation includes checks for arithmetic overflow, an important consideration for numerical algorithms.

Sources: [examples/shaders/compute-shader/src/lib.rs:10-39](), [examples/shaders/compute-shader/Cargo.toml:16-17]()

## Summary

The compute shader example demonstrates:
- How to structure a compute shader in rust-gpu
- Proper SPIR-V attribute usage for GPU execution
- Integration with the rust-gpu build system
- Buffer-based GPU computation
- Safety considerations for numerical algorithms

This provides a foundation for developing more complex compute shaders for general-purpose GPU computing within the rust-gpu framework.

---

# Page: Runner Applications

# Runner Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [deny.toml](deny.toml)
- [examples/runners/ash/Cargo.toml](examples/runners/ash/Cargo.toml)
- [examples/runners/ash/src/main.rs](examples/runners/ash/src/main.rs)
- [examples/runners/cpu/Cargo.toml](examples/runners/cpu/Cargo.toml)
- [examples/runners/cpu/src/main.rs](examples/runners/cpu/src/main.rs)
- [examples/runners/wgpu/Cargo.toml](examples/runners/wgpu/Cargo.toml)
- [examples/runners/wgpu/builder/src/main.rs](examples/runners/wgpu/builder/src/main.rs)
- [examples/runners/wgpu/src/compute.rs](examples/runners/wgpu/src/compute.rs)
- [examples/runners/wgpu/src/graphics.rs](examples/runners/wgpu/src/graphics.rs)
- [examples/runners/wgpu/src/lib.rs](examples/runners/wgpu/src/lib.rs)
- [examples/shaders/compute-shader/src/lib.rs](examples/shaders/compute-shader/src/lib.rs)
- [examples/shaders/shared/src/lib.rs](examples/shaders/shared/src/lib.rs)
- [examples/shaders/simplest-shader/src/lib.rs](examples/shaders/simplest-shader/src/lib.rs)
- [examples/shaders/sky-shader/src/lib.rs](examples/shaders/sky-shader/src/lib.rs)

</details>



This page documents the runner applications included in the rust-gpu repository. Runner applications are example programs that demonstrate how to load and execute compiled SPIR-V shaders produced by rust-gpu in different runtime environments. These runners showcase various integration approaches with graphics APIs and serve as practical references for implementing your own shader execution environments.

For information about creating shader crates to be used with these runners, see [Creating a Shader Crate](#2.2).

## Runner Applications Overview

Runner applications bridge the gap between compiled SPIR-V shader modules and actual rendering or computation. They handle loading the shader bytecode, setting up rendering/compute pipelines, managing device resources, and executing the shaders.

```mermaid
flowchart TD
    subgraph "Shader Development"
        shader_crate["Shader Crate"]
        spirv["SPIR-V Module"]
    end
    
    subgraph "Runner Applications"
        wgpu_runner["wgpu Runner"]
        ash_runner["ash/Vulkan Runner"]
        cpu_runner["CPU Runner"]
    end
    
    subgraph "Features"
        hot_reload["Hot Reloading"]
        push_constants["Push Constants"]
        specialization["Specialization Constants"]
    end
    
    shader_crate -->|"spirv-builder"| spirv
    spirv --> wgpu_runner
    spirv --> ash_runner
    spirv --> cpu_runner
    
    wgpu_runner --> hot_reload
    ash_runner --> hot_reload
    
    wgpu_runner --> push_constants
    ash_runner --> push_constants
    cpu_runner --> push_constants
    
    ash_runner --> specialization
```

Sources: [examples/runners/wgpu/src/lib.rs:119-212](), [examples/runners/ash/src/main.rs:237-265](), [examples/runners/cpu/src/main.rs:99-146]()

## Types of Runner Applications

The repository includes three distinct runner applications, each demonstrating a different approach to shader execution:

| Runner | Graphics API | Cross-Platform | Hot Reload | Specialization Constants | Primary Use Case |
|--------|--------------|----------------|------------|--------------------------|------------------|
| wgpu   | wgpu (Vulkan/Metal/D3D/WebGPU) | ✓ (inc. Web/Android) | ✓ | ✓ | General purpose, portable graphics |
| ash    | Vulkan (via ash) | Limited | ✓ | ✓ | Direct Vulkan integration |
| CPU    | Software Rendering | ✓ | ✗ | ✗ | Testing without GPU access |

### Runner Applications Architecture

```mermaid
classDiagram
    class "ShaderConstants" {
        +width: u32
        +height: u32
        +time: f32
        +cursor_x/y: f32
        +drag_start/end_x/y: f32
        +mouse_button_pressed: u32
        +mouse_button_press_time: [f32; 3]
    }
    
    class "CompiledShaderModules" {
        +named_spv_modules: Vec<(Option<String>, ShaderModuleDescriptorSpirV)>
        +spv_module_for_entry_point(entry_point) ShaderModuleDescriptorSpirV
    }
    
    class "WgpuRunner" {
        -create_pipeline()
        -run()
        -maybe_watch()
    }
    
    class "AshRunner" {
        -RenderBase
        -RenderCtx
        -RenderSync
        -compile_shaders()
    }
    
    class "CpuRunner" {
        -color_u32_from_vec4()
        -srgb_oetf()
    }
    
    "ShaderConstants" <-- "WgpuRunner" : uses
    "ShaderConstants" <-- "AshRunner" : uses
    "ShaderConstants" <-- "CpuRunner" : uses
    "CompiledShaderModules" <-- "WgpuRunner" : uses
```

Sources: [examples/shaders/shared/src/lib.rs:17-40](), [examples/runners/wgpu/src/lib.rs:91-118](), [examples/runners/wgpu/src/graphics.rs:36-342](), [examples/runners/ash/src/main.rs:676-945](), [examples/runners/cpu/src/main.rs:90-146]()

## wgpu Runner

The wgpu runner is the most versatile of the three implementations, providing cross-platform support including desktop, mobile, and web environments.

### Key Components

```mermaid
flowchart TB
    subgraph "wgpu Runner Structure"
        options["Options"]
        graphics["graphics module"]
        compute["compute module"]
        lib["lib module"]
        
        lib -->|"shader selection"| options
        lib -->|"platform setup"| graphics
        lib -->|"compute shader"| compute
        
        graphics -->|"runs"| renderer["Renderer Loop"]
        compute -->|"runs"| compute_execution["Compute Execution"]
        
        renderer -->|"uses"| hot_reload["Hot Reloading"]
        renderer -->|"passes"| push_constants["Push Constants"]
    end
```

Sources: [examples/runners/wgpu/src/lib.rs:214-240](), [examples/runners/wgpu/src/graphics.rs:36-492](), [examples/runners/wgpu/src/compute.rs:6-213]()

### Implementation Details

The wgpu runner uses the `wgpu` crate to provide a cross-platform rendering solution that works across multiple graphics backends (Vulkan, Metal, DirectX, etc.). It supports both graphical and compute shaders:

1. **Graphics Pipeline**: 
   - Creates a rendering pipeline using the compiled SPIR-V modules
   - Supports vertex and fragment shaders
   - Renders to a window using a full-screen triangle

2. **Compute Pipeline**:
   - Dedicated implementation for compute shaders
   - Demonstrates buffer operations and timestamp queries

3. **Hot Reloading**:
   - Uses `spirv-builder` with watch capability to detect shader changes
   - Automatically rebuilds the pipeline when shaders are modified

4. **Push Constants**:
   - Shares the `ShaderConstants` structure with all shaders
   - Passes time, window dimensions, and mouse state to shaders

Sources: [examples/runners/wgpu/src/lib.rs:121-197](), [examples/runners/wgpu/src/graphics.rs:344-418](), [examples/runners/wgpu/Cargo.toml:19-32]()

## ash/Vulkan Runner

The ash runner provides direct integration with Vulkan using the `ash` crate, offering more control over the graphics pipeline and rendering process.

### Key Components

```mermaid
flowchart TB
    subgraph "ash Runner Structure"
        main["main()"]
        compile_shaders["compile_shaders()"]
        
        main -->|"initializes"| render_base["RenderBase"]
        render_base -->|"creates"| render_ctx["RenderCtx"]
        
        render_ctx -->|"manages"| pipelines["Pipelines"]
        render_ctx -->|"manages"| shader_modules["Shader Modules"]
        render_ctx -->|"manages"| framebuffers["Framebuffers"]
        
        main -->|"calls"| compile_shaders
        compile_shaders -->|"produces"| spv_files["SPIR-V Files"]
        
        spv_files -->|"loaded by"| render_ctx
        
        main -->|"handles"| event_loop["Event Loop"]
        event_loop -->|"triggers"| hot_reload["Hot Reload (F5)"]
        hot_reload -->|"recompiles"| compile_shaders
    end
```

Sources: [examples/runners/ash/src/main.rs:110-234](), [examples/runners/ash/src/main.rs:237-265](), [examples/runners/ash/src/main.rs:676-945]()

### Implementation Details

The ash runner provides a more direct approach to Vulkan integration:

1. **Vulkan Setup**:
   - Handles Vulkan initialization, device setup, and surface creation
   - Creates command buffers, render passes, and pipelines manually

2. **Shader Loading**:
   - Compiles shaders using `spirv-builder`
   - Loads and creates Vulkan shader modules from SPIR-V bytecode

3. **Specialization Constants Example**:
   - Demonstrates shader specialization constants (sun intensity)
   - Shows how to modify constants at runtime (with numpad +/-)

4. **Hot Reloading**:
   - Triggered manually via F5 key
   - Recompiles shaders and rebuilds pipelines

Sources: [examples/runners/ash/src/main.rs:294-659](), [examples/runners/ash/src/main.rs:765-813](), [examples/runners/ash/Cargo.toml:16-27]()

## CPU Runner

The CPU runner demonstrates software-based shader execution without requiring a GPU, useful for testing and debugging in environments without graphics hardware.

### Key Components

```mermaid
flowchart TB
    subgraph "CPU Runner Structure"
        main["main()"]
        
        main -->|"imports"| shader_module["shader_module"]
        main -->|"creates"| window["minifb Window"]
        main -->|"prepares"| push_constants["ShaderConstants"]
        
        shader_module -->|"evaluated by"| shader_fs["shader_module::fs()"]
        
        main -->|"creates"| buffer["Pixel Buffer"]
        buffer -->|"calculated using"| shader_fs
        buffer -->|"displayed in"| window
        
        main -->|"uses"| rayon["Rayon Parallelism"]
        rayon -->|"processes"| buffer
    end
```

Sources: [examples/runners/cpu/src/main.rs:73-160](), [examples/runners/cpu/Cargo.toml:10-17]()

### Implementation Details

The CPU runner takes a different approach by directly executing the shader code on the CPU:

1. **Direct Shader Evaluation**:
   - Imports the shader crate as native Rust code
   - Directly calls the shader functions (e.g., `shader_module::fs`)

2. **Parallelism**:
   - Uses Rayon to parallelize pixel evaluation
   - Demonstrates reasonable performance for simple shaders

3. **Window Display**:
   - Uses minifb for window creation and buffer display
   - Simple event loop for user interaction

The CPU runner is significantly simpler than the GPU-based runners, making it a good starting point for understanding shader execution flow.

Sources: [examples/runners/cpu/src/main.rs:132-148](), [examples/runners/cpu/src/main.rs:90-97](), [examples/runners/cpu/Cargo.toml:10-17]()

## Common Implementation Patterns

Despite their differences, all runners share some common patterns:

1. **Shader Constants**:
   - All use the shared `ShaderConstants` structure for passing data to shaders
   - Push constants are used to avoid descriptor set/buffer binding complexity

2. **Window Management**:
   - All use winit (except CPU runner which uses minifb)
   - Handle window events, resizing, and user input

3. **Shader Compilation**:
   - Use `spirv-builder` to build shader crates into SPIR-V
   - The wgpu and ash runners support hot reloading

Sources: [examples/shaders/shared/src/lib.rs:17-40](), [examples/runners/wgpu/src/graphics.rs:157-341](), [examples/runners/ash/src/main.rs:147-234](), [examples/runners/cpu/src/main.rs:103-160]()

## Using the Runner Applications

To run the example applications:

```
# Run wgpu runner with sky shader
cargo run --package example-runner-wgpu

# Run wgpu runner with compute shader
cargo run --package example-runner-wgpu -- --shader Compute

# Run ash runner
cargo run --package example-runner-ash

# Run CPU runner
cargo run --package example-runner-cpu
```

### Hot Reloading

The wgpu and ash runners support hot reloading of shaders, making them valuable for shader development:

- **wgpu**: Automatically detects changes to shader files and recompiles
- **ash**: Press F5 to trigger shader recompilation and reloading

Sources: [examples/runners/wgpu/src/lib.rs:165-169](), [examples/runners/ash/src/main.rs:186-198]()

### Creating Custom Runners

When implementing your own runner application, consider:

1. Choose an appropriate graphics API based on your platform requirements
2. Use `spirv-builder` to compile shader crates to SPIR-V
3. Implement proper shader module loading and pipeline creation
4. Set up push constants for passing dynamic values to shaders
5. Consider implementing hot reloading for faster development

The runner applications provided serve as valuable reference implementations for these patterns.

---

# Page: wgpu Runner

# wgpu Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [deny.toml](deny.toml)
- [examples/runners/ash/Cargo.toml](examples/runners/ash/Cargo.toml)
- [examples/runners/ash/src/main.rs](examples/runners/ash/src/main.rs)
- [examples/runners/cpu/Cargo.toml](examples/runners/cpu/Cargo.toml)
- [examples/runners/wgpu/Cargo.toml](examples/runners/wgpu/Cargo.toml)
- [examples/runners/wgpu/src/compute.rs](examples/runners/wgpu/src/compute.rs)
- [examples/runners/wgpu/src/graphics.rs](examples/runners/wgpu/src/graphics.rs)
- [examples/runners/wgpu/src/lib.rs](examples/runners/wgpu/src/lib.rs)

</details>



The wgpu Runner is a cross-platform graphics application that demonstrates how to load and execute SPIR-V shaders generated by rust-gpu. It provides a simple framework for testing and visualizing shaders with hot-reloading capabilities and support for multiple platforms including desktop, Android, and WebAssembly.

For Vulkan-specific shader execution, see the [ash/Vulkan Runner](#5.2), and for CPU-based shader emulation, see the [CPU Runner](#5.3).

## Architecture Overview

The wgpu Runner is designed around the wgpu graphics API, which provides a cross-platform abstraction over native graphics APIs like Vulkan, Metal, and DirectX. This enables the runner to work consistently across different operating systems and devices.

```mermaid
graph TD
    subgraph "wgpu Runner"
        options["Options"] --> graphics["graphics::start()"]
        options --> compute["compute::start()"]
        
        graphics --> window["Create Window"]
        graphics --> shader["Compile/Load Shader"]
        graphics --> instance["Create wgpu Instance"]
        
        instance --> adapter["Request Adapter"]
        adapter --> device["Create Device/Queue"]
        
        device --> pipeline["Create Render Pipeline"]
        pipeline --> loop["Event Loop"]
        
        shader --> maybe_watch["maybe_watch()"]
        maybe_watch --> |"Hot Reload"| pipeline
        
        loop --> render["Render Frame"]
        render --> push_constants["Set Push Constants"]
        render --> draw["Draw Call"]
    end
    
    subgraph "External Components"
        spirv_builder["spirv-builder"] --> shader
        window_system["winit"] --> window
        window_system --> loop
    end
```

Sources: [examples/runners/wgpu/src/lib.rs:220-240](). [examples/runners/wgpu/src/graphics.rs:36-342]()

The runner architecture consists of several key components:

1. **Entry Point** - The main application entry point that handles platform-specific initialization
2. **Shader Compilation** - Either compiles shaders at runtime or loads pre-compiled shaders
3. **Graphics Setup** - Creates the window, graphics device, and rendering pipeline
4. **Event Loop** - Handles window events and triggers rendering
5. **Hot Reload** - Optionally watches for shader changes and rebuilds the pipeline

## Shader Compilation and Loading

The wgpu Runner can either compile shaders at runtime (on desktop platforms) or load pre-compiled shaders (on Android and WebAssembly).

```mermaid
flowchart TD
    subgraph "Shader Compilation Process"
        options["Options"] -->|"shader selection"| maybe_watch["maybe_watch()"]
        
        maybe_watch -->|"Desktop"| builder["SpirvBuilder"]
        maybe_watch -->|"Android/Web"| prebuilt["Prebuilt SPIR-V"]
        
        builder -->|"build()"| compile["Compile Shader"]
        compile -->|"unwrap_multi()"| modules["CompiledShaderModules"]
        
        prebuilt -->|"include_spirv_raw!"| modules
        
        modules -->|"spv_module_for_entry_point()"| vs_module["Vertex Shader Module"]
        modules -->|"spv_module_for_entry_point()"| fs_module["Fragment Shader Module"]
        
        vs_module --> create_module["create_module()"]
        fs_module --> create_module
        
        create_module -->|"force_spirv_passthru"| spirv["create_shader_module_spirv()"]
        create_module -->|"default"| wgsl["create_shader_module()"]
        
        spirv --> pipeline["create_render_pipeline()"]
        wgsl --> pipeline
    end
```

Sources: [examples/runners/wgpu/src/lib.rs:121-212](). [examples/runners/wgpu/src/graphics.rs:344-419]()

Key aspects of shader compilation:

1. The `maybe_watch` function handles different compilation strategies:
   - For desktop platforms, it uses `SpirvBuilder` to compile shaders at runtime
   - For Android/WebAssembly, it loads pre-compiled SPIR-V modules

2. Hot reloading on desktop platforms:
   - Watches for changes to shader source files
   - Recompiles shaders when changes are detected
   - Updates the pipeline without restarting the application

3. Shader module creation:
   - Can use either SPIR-V passthrough (when the `force_spirv_passthru` option is enabled)
   - Or let wgpu convert SPIR-V to the appropriate shader format for the target platform

## Rendering Pipeline

The wgpu Runner creates a rendering pipeline based on the compiled shader modules. This pipeline is used to render frames to the window.

```mermaid
flowchart LR
    subgraph "Rendering Pipeline Setup"
        device["device"] --> layout["create_pipeline_layout()"]
        
        shader_modules["CompiledShaderModules"] --> vs_module["Vertex Shader Module"]
        shader_modules --> fs_module["Fragment Shader Module"]
        
        layout --> pipeline_desc["RenderPipelineDescriptor"]
        vs_module --> pipeline_desc
        fs_module --> pipeline_desc
        
        pipeline_desc --> pipeline["create_render_pipeline()"]
    end
    
    subgraph "Rendering Process"
        window["window"] -->|"request_redraw()"| event["WindowEvent::RedrawRequested"]
        event --> surface["get_current_texture()"]
        surface --> output_view["create_view()"]
        output_view --> encoder["create_command_encoder()"]
        
        encoder --> render_pass["begin_render_pass()"]
        render_pass --> set_pipeline["set_pipeline()"]
        
        constants["ShaderConstants"] -->|"time, cursor_x/y, etc."| push_constants["set_push_constants()"]
        set_pipeline --> push_constants
        push_constants --> draw["draw()"]
        
        draw --> finish["encoder.finish()"]
        finish --> submit["queue.submit()"]
        submit --> present["output.present()"]
    end
```

Sources: [examples/runners/wgpu/src/graphics.rs:344-419](). [examples/runners/wgpu/src/graphics.rs:196-278]()

Key components of the rendering pipeline:

1. **Pipeline Layout** - Defines the push constant range used to pass dynamic data to shaders
2. **Shader Modules** - Vertex and fragment shaders loaded from SPIR-V modules
3. **Render Pass** - Configures color attachments and rendering operations
4. **Push Constants** - Used to pass dynamic data like time, cursor position, and window dimensions
5. **Draw Call** - Renders a triangle covering the entire screen

## Platform Support

The wgpu Runner is designed to work across multiple platforms with minimal platform-specific code.

| Platform | Shader Compilation | Event Loop | Graphics Backend |
|----------|-------------------|------------|------------------|
| Desktop (Windows/macOS/Linux) | Runtime compilation with hot reload | `winit` event loop | Vulkan, Metal, DirectX, or WebGPU |
| Android | Pre-compiled shaders | Android-specific event loop | Vulkan |
| WebAssembly | Pre-compiled shaders | Web-specific event loop | WebGPU |

Sources: [examples/runners/wgpu/src/lib.rs:220-240](). [examples/runners/wgpu/src/graphics.rs:420-492]()

Platform-specific code is minimized through conditional compilation:

- `#[cfg(target_os = "android")]` for Android-specific code
- `#[cfg(target_arch = "wasm32")]` for WebAssembly-specific code
- `#[cfg(not(any(target_os = "android", target_arch = "wasm32")))]` for desktop-specific code

## Mouse Input Handling

The wgpu Runner supports mouse input tracking, which is particularly useful for interactive shaders. It tracks cursor position, mouse button states, and drag operations.

```mermaid
flowchart TD
    subgraph "Mouse Input Handling"
        event_loop["Event Loop"]
        
        event_loop -->|"WindowEvent::MouseInput"| mouse_input["Handle Mouse Input"]
        mouse_input -->|"MouseButton::Left"| drag_start["Update drag_start_x/y"]
        mouse_input -->|"Press"| update_pressed["Update mouse_button_pressed"]
        
        event_loop -->|"WindowEvent::CursorMoved"| cursor_moved["Update cursor_x/y"]
        cursor_moved -->|"if left button pressed"| drag_end["Update drag_end_x/y"]
        
        event_loop -->|"WindowEvent::RedrawRequested"| render["Render Frame"]
        
        update_pressed --> shader_constants["ShaderConstants"]
        drag_start --> shader_constants
        drag_end --> shader_constants
        cursor_moved --> shader_constants
        
        shader_constants --> push_constants["set_push_constants()"]
    end
```

Sources: [examples/runners/wgpu/src/graphics.rs:294-324](). [examples/runners/wgpu/src/graphics.rs:252-264]()

The mouse input data is passed to shaders through push constants:
- `cursor_x`, `cursor_y`: Current cursor position
- `drag_start_x`, `drag_start_y`: Position where left mouse button was pressed
- `drag_end_x`, `drag_end_y`: Current position while dragging
- `mouse_button_pressed`: Bitfield of currently pressed mouse buttons
- `mouse_button_press_time`: Array of timestamps when buttons were pressed

## Shader Hot-Reloading

One of the key features of the wgpu Runner (on desktop platforms) is the ability to hot-reload shaders during development.

```mermaid
sequenceDiagram
    participant App as "wgpu Runner Application"
    participant Builder as "SpirvBuilder"
    participant Compiler as "rustc_codegen_spirv"
    participant EventLoop as "Event Loop"
    participant Pipeline as "Render Pipeline"
    
    App->>Builder: maybe_watch(options)
    Builder->>Compiler: build()
    Compiler-->>Builder: initial_result
    Builder-->>App: CompiledShaderModules
    
    App->>Pipeline: create_pipeline()
    
    Note over Builder,Compiler: File watcher running in background
    
    Builder->>Compiler: rebuild on file change
    Compiler-->>Builder: new_module
    Builder->>EventLoop: send_event(new_module)
    
    EventLoop->>Pipeline: create_pipeline(new_module)
    EventLoop->>App: request_redraw()
```

Sources: [examples/runners/wgpu/src/lib.rs:121-212](). [examples/runners/wgpu/src/graphics.rs:324-338]()

The hot-reloading process:

1. `SpirvBuilder` is configured with `watch` mode enabled
2. A callback is provided to handle recompiled shader modules
3. When shader files change, the callback is invoked with the new modules
4. The event loop receives the new modules via `event_loop.create_proxy()`
5. The pipeline is recreated with the new shader modules
6. A redraw is requested to display the updated shader

## Compute Shader Support

The wgpu Runner also supports compute shaders through a separate module and entry point.

```mermaid
flowchart TD
    subgraph "Compute Shader Execution"
        options["Options"] -->|"RustGPUShader::Compute"| compute_start["compute::start()"]
        
        compute_start --> maybe_watch["maybe_watch()"]
        maybe_watch --> modules["CompiledShaderModules"]
        
        modules --> spv_module["spv_module_for_entry_point()"]
        spv_module --> create_module["create_module"]
        
        create_module --> compute_pipeline["create_compute_pipeline()"]
        
        compute_pipeline --> storage_buffer["Create Storage Buffer"]
        compute_pipeline --> bind_group["Create Bind Group"]
        
        bind_group --> dispatch["dispatch_workgroups()"]
        dispatch --> readback["Map Buffer for Readback"]
    end
```

Sources: [examples/runners/wgpu/src/compute.rs:1-213]()

Key aspects of compute shader support:

1. Separate entry point (`main_cs`) for compute shaders
2. Creates a storage buffer for input/output data
3. Sets up a bind group to pass the buffer to the shader
4. Dispatches the compute workgroups
5. Maps the buffer for readback to retrieve results
6. Includes timing support to measure shader performance

## Usage Example

To use the wgpu Runner with a custom shader:

1. Create a shader crate using the rust-gpu framework
2. Compile the shader to SPIR-V using `spirv-builder`
3. Run the wgpu Runner with the compiled shader

```
# Run with the sky shader (default)
cargo run -p example-runner-wgpu

# Run with a specific shader
cargo run -p example-runner-wgpu -- --shader Sky

# Enable SPIR-V passthrough (bypasses WGSL conversion)
cargo run -p example-runner-wgpu -- --force-spirv-passthru
```

Sources: [examples/runners/wgpu/src/lib.rs:214-225](). [examples/runners/wgpu/Cargo.toml:19-28]()

## Integration with the Wider Rust-GPU Ecosystem

The wgpu Runner is one component in the larger rust-gpu ecosystem, designed to provide a cross-platform way to test and demonstrate shaders compiled with the rust-gpu compiler.

```mermaid
flowchart TB
    subgraph "Rust-GPU Ecosystem"
        rustc_spirv["rustc_codegen_spirv"] --> spirv_builder["spirv-builder"]
        spirv_std["spirv-std"] --> shader_crate["Shader Crate"]
        
        shader_crate --> spirv_builder
        spirv_builder --> spv_module["SPIR-V Module"]
        
        subgraph "Runner Applications"
            wgpu_runner["wgpu Runner"]
            ash_runner["ash/Vulkan Runner"]
            cpu_runner["CPU Runner"]
        end
        
        spv_module --> wgpu_runner
        spv_module --> ash_runner
        spv_module --> cpu_runner
    end
    
    subgraph "Shaders"
        sky_shader["Sky Shader"]
        compute_shader["Compute Shader"]
        mouse_shader["Mouse Shader"]
        simplest_shader["Simplest Shader"]
    end
    
    sky_shader --> shader_crate
    compute_shader --> shader_crate
    mouse_shader --> shader_crate
    simplest_shader --> shader_crate
```

Sources: [examples/runners/wgpu/Cargo.toml:19-28](). [examples/runners/wgpu/src/lib.rs:83-89]()

The wgpu Runner is especially valuable because:

1. It provides cross-platform support, unlike the ash runner (Vulkan-only) or CPU runner
2. It supports hot-reloading for rapid shader development
3. It handles all shader types (vertex, fragment, compute)
4. It includes input handling for interactive shaders
5. It abstracts away platform-specific graphics API details through wgpu

---

# Page: ash/Vulkan Runner

# ash/Vulkan Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [deny.toml](deny.toml)
- [examples/runners/ash/Cargo.toml](examples/runners/ash/Cargo.toml)
- [examples/runners/ash/src/main.rs](examples/runners/ash/src/main.rs)
- [examples/runners/cpu/Cargo.toml](examples/runners/cpu/Cargo.toml)
- [examples/runners/wgpu/Cargo.toml](examples/runners/wgpu/Cargo.toml)
- [examples/runners/wgpu/src/compute.rs](examples/runners/wgpu/src/compute.rs)
- [examples/runners/wgpu/src/graphics.rs](examples/runners/wgpu/src/graphics.rs)
- [examples/runners/wgpu/src/lib.rs](examples/runners/wgpu/src/lib.rs)

</details>



The ash/Vulkan Runner is a reference implementation for executing Rust-GPU compiled shaders using Vulkan directly via the ash crate. It demonstrates how to load, configure, and execute SPIR-V shader modules in a Vulkan rendering pipeline with minimal abstraction. For information about other runners, see the [wgpu Runner](#5.1) or [CPU Runner](#5.3).

## Purpose

The ash runner serves several key purposes in the rust-gpu ecosystem:

1. Provides a direct Vulkan integration example with minimal abstraction layers
2. Demonstrates hot-reloading of shaders during development
3. Shows how to work with specialization constants in Vulkan
4. Provides a reference for proper Vulkan resource management

Sources: [examples/runners/ash/src/main.rs:73-82](), [examples/runners/ash/src/main.rs:110-145]()

## Architecture Overview

The ash runner follows a structured architecture for managing Vulkan resources and rendering operations.

```mermaid
flowchart TB
    subgraph "Shader Compilation"
        rustSource["Rust Shader Source"]
        spirvBuilder["SpirvBuilder"]
        spirvModule["SPIR-V Module"]
        
        rustSource --> spirvBuilder
        spirvBuilder --> spirvModule
    end
    
    subgraph "Vulkan Setup"
        vulkanInit["RenderBase\nVulkan Initialization"]
        vulkanCmdBuf["Command Buffers"]
        vulkanPipeline["Pipeline Creation"]
        vulkanSync["RenderSync\nSynchronization"]
        
        vulkanInit --> vulkanCmdBuf
        vulkanInit --> vulkanPipeline
        vulkanInit --> vulkanSync
    end
    
    subgraph "Rendering Loop"
        eventLoop["Winit Event Loop"]
        shaderRecompile["Shader Hot-Reload"]
        renderPass["Render Pass Execution"]
        present["Swapchain Presentation"]
        
        eventLoop --> shaderRecompile
        eventLoop --> renderPass
        renderPass --> present
    end
    
    spirvModule --> vulkanPipeline
    vulkanPipeline --> renderPass
    shaderRecompile --> spirvBuilder
```

Sources: [examples/runners/ash/src/main.rs:110-145](), [examples/runners/ash/src/main.rs:148-234]()

## Key Components

The ash/Vulkan runner is organized around several core components that manage different aspects of the Vulkan rendering process.

### RenderBase

`RenderBase` handles the initialization of fundamental Vulkan resources, including:

- Vulkan instance and device creation
- Physical device selection
- Surface creation and configuration
- Swapchain setup
- Debug utilities (when enabled)

```mermaid
classDiagram
    class RenderBase {
        +window: Window
        +entry: ash::Entry
        +instance: ash::Instance
        +device: ash::Device
        +swapchain_loader: khr::Swapchain
        +pdevice: vk::PhysicalDevice
        +present_queue: vk::Queue
        +surface: vk::SurfaceKHR
        +surface_format: vk::SurfaceFormatKHR
        +new(window, options) RenderBase
        +create_swapchain() (vk::SwapchainKHR, vk::Extent2D)
        +create_image_views() Vec~vk::ImageView~
        +create_framebuffers() Vec~vk::Framebuffer~
        +create_render_pass() vk::RenderPass
        +surface_resolution() vk::Extent2D
        +into_ctx() RenderCtx
    }
```

Sources: [examples/runners/ash/src/main.rs:274-293](), [examples/runners/ash/src/main.rs:296-556]()

### RenderCtx

`RenderCtx` builds upon `RenderBase` to provide a complete rendering context with:

- Shader module management
- Pipeline creation and rebuilding
- Swapchain recreation
- Rendering command execution
- Specialization constant handling

```mermaid
classDiagram
    class RenderCtx {
        +base: RenderBase
        +sync: RenderSync
        +swapchain: vk::SwapchainKHR
        +extent: vk::Extent2D
        +image_views: Vec~vk::ImageView~
        +render_pass: vk::RenderPass
        +framebuffers: Vec~vk::Framebuffer~
        +shader_modules: HashMap~String, vk::ShaderModule~
        +pipelines: Vec~Pipeline~
        +from_base(base) RenderCtx
        +create_pipeline_layout() vk::PipelineLayout
        +rebuild_pipelines(pipeline_cache)
        +build_pipelines(pipeline_cache, shader_set)
        +insert_shader_module(name, spirv)
        +recreate_swapchain()
        +render()
    }
```

Sources: [examples/runners/ash/src/main.rs:676-697](), [examples/runners/ash/src/main.rs:700-942]()

### Shader Loading and Compilation

The runner compiles Rust shader code into SPIR-V modules which are then loaded into Vulkan shader modules:

```mermaid
flowchart LR
    subgraph "Shader Compilation"
        direction TB
        spirvBuilder["SpirvBuilder\n(compile_shaders)"]
        spirvModule["SPIR-V Module"]
        shaderModule["vk::ShaderModule"]
        
        spirvBuilder -- "Build + Read" --> spirvModule
        spirvModule -- "insert_shader_module" --> shaderModule
    end
    
    subgraph "Pipeline Creation"
        direction TB
        pipelineLayout["Pipeline Layout"]
        pipeline["Graphics Pipeline"]
        
        pipelineLayout --> pipeline
    end
    
    shaderModule --> pipeline
```

Sources: [examples/runners/ash/src/main.rs:237-266](), [examples/runners/ash/src/main.rs:874-887]()

## Rendering Process

The ash runner implements a complete Vulkan rendering process with proper resource management.

### Initialization

1. Create a window and Vulkan instance
2. Select a suitable physical device and create a logical device
3. Create swapchain, image views, framebuffers, and render pass
4. Compile shaders and create pipelines

Sources: [examples/runners/ash/src/main.rs:110-125](), [examples/runners/ash/src/main.rs:296-488]()

### Rendering Loop

The main rendering loop processes window events and performs rendering operations:

```mermaid
sequenceDiagram
    participant Event Loop
    participant RenderCtx
    participant Vulkan API
    
    Event Loop->>RenderCtx: AboutToWait event
    alt Not recompiling shaders
        RenderCtx->>Vulkan API: Acquire next image
        Vulkan API-->>RenderCtx: Image index
        RenderCtx->>Vulkan API: Begin render pass
        RenderCtx->>Vulkan API: Set viewport/scissors
        RenderCtx->>Vulkan API: Bind pipeline
        RenderCtx->>Vulkan API: Set push constants
        RenderCtx->>Vulkan API: Draw
        RenderCtx->>Vulkan API: End render pass
        RenderCtx->>Vulkan API: Present queue
    else New shaders available
        RenderCtx->>RenderCtx: Insert shader modules
        RenderCtx->>RenderCtx: Rebuild pipelines
    end
    
    Event Loop->>RenderCtx: KeyboardInput event
    alt F5 key
        RenderCtx->>RenderCtx: Flag shader recompilation
        RenderCtx->>Event Loop: Spawn shader compilation thread
    end
```

Sources: [examples/runners/ash/src/main.rs:148-233](), [examples/runners/ash/src/main.rs:942-989]()

### Hot-Reloading

The ash runner supports hot-reloading of shaders by:

1. Watching for F5 key press
2. Spawning a thread to recompile shaders
3. Replacing shader modules and rebuilding pipelines when compilation completes

This enables quick shader development without restarting the application.

Sources: [examples/runners/ash/src/main.rs:175-199](), [examples/runners/ash/src/main.rs:237-266]()

## Specialization Constants

The ash runner demonstrates the use of Vulkan specialization constants, which allow runtime configuration of shaders:

```mermaid
flowchart LR
    subgraph "Specialization Constants"
        keyControl["Keyboard Controls\n(+ / -)"]
        specConstFactor["sky_fs_spec_id_0x5007_sun_intensity_extra_spec_const_factor"]
        specInfo["vk::SpecializationInfo"]
        fragmentShader["Fragment Shader"]
        
        keyControl --> specConstFactor
        specConstFactor --> specInfo
        specInfo --> fragmentShader
    end
```

The implementation allows adjusting the sun intensity in the sky shader using numpad + and - keys, demonstrating how specialization constants can be used for runtime configuration.

Sources: [examples/runners/ash/src/main.rs:210-225](), [examples/runners/ash/src/main.rs:765-776]()

## Resource Management

The ash runner demonstrates proper Vulkan resource management through:

| Resource Type | Creation | Cleanup | Notes |
|---------------|----------|---------|-------|
| Vulkan Instance | `RenderBase::new` | `Drop for RenderBase` | Base Vulkan object |
| Shader Modules | `insert_shader_module` | Cleaned up when replaced | Hot-reloadable |
| Pipelines | `build_pipelines` | `cleanup_pipelines` | Rebuilt on shader changes |
| Swapchain | `create_swapchain` | `cleanup_swapchain` | Recreated on window resize |
| Framebuffers | `create_framebuffers` | Cleaned in `cleanup_swapchain` | Per swapchain image |

Sources: [examples/runners/ash/src/main.rs:661-673](), [examples/runners/ash/src/main.rs:850-859](), [examples/runners/ash/src/main.rs:890-906]()

## Usage

The ash runner can be started with:

```
cargo run -p example-runner-ash [-- --debug-layer]
```

Command-line options:
- `--debug-layer`: Enable Vulkan validation layers for debugging

Key controls:
- `ESC`: Exit the application
- `F5`: Hot-reload shaders
- `Numpad +/-`: Adjust sun intensity specialization constant

Sources: [examples/runners/ash/src/main.rs:102-108](), [examples/runners/ash/src/main.rs:175-225]()

## Comparison with Other Runners

The ash/Vulkan runner differs from other runners in the following ways:

| Feature | ash/Vulkan Runner | wgpu Runner | CPU Runner |
|---------|------------------|------------|------------|
| API | Direct Vulkan via ash | Abstracted via wgpu | No graphics API |
| Platform | Desktop with Vulkan | Cross-platform | Any platform |
| Shaders | Vertex/Fragment | Vertex/Fragment/Compute | Fragment only |
| Hot-Reload | Yes (F5) | Yes (auto-watch) | No |
| Setup Complexity | High (explicit Vulkan) | Medium | Low |

Sources: [examples/runners/ash/Cargo.toml:1-28](), [examples/runners/wgpu/Cargo.toml:1-44](), [examples/runners/cpu/Cargo.toml:1-18]()

## Implementation Considerations

When using the ash/Vulkan runner or creating your own Vulkan-based implementation for rust-gpu shaders, consider:

1. **Shader Module Compilation**: Must handle multi-module output when using debug features
2. **Pipeline Rebuilding**: Needed when shaders or specialization constants change
3. **Memory Management**: Careful cleanup of all Vulkan resources is required
4. **macOS Compatibility**: Special handling via the ash-molten crate

Sources: [examples/runners/ash/src/main.rs:237-266](), [examples/runners/ash/src/main.rs:297-304]()

---

# Page: CPU Runner

# CPU Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [deny.toml](deny.toml)
- [examples/runners/ash/Cargo.toml](examples/runners/ash/Cargo.toml)
- [examples/runners/ash/src/main.rs](examples/runners/ash/src/main.rs)
- [examples/runners/cpu/Cargo.toml](examples/runners/cpu/Cargo.toml)
- [examples/runners/cpu/src/main.rs](examples/runners/cpu/src/main.rs)
- [examples/runners/wgpu/Cargo.toml](examples/runners/wgpu/Cargo.toml)
- [examples/runners/wgpu/builder/src/main.rs](examples/runners/wgpu/builder/src/main.rs)
- [examples/runners/wgpu/src/compute.rs](examples/runners/wgpu/src/compute.rs)
- [examples/runners/wgpu/src/graphics.rs](examples/runners/wgpu/src/graphics.rs)
- [examples/runners/wgpu/src/lib.rs](examples/runners/wgpu/src/lib.rs)
- [examples/shaders/compute-shader/src/lib.rs](examples/shaders/compute-shader/src/lib.rs)
- [examples/shaders/shared/src/lib.rs](examples/shaders/shared/src/lib.rs)
- [examples/shaders/simplest-shader/src/lib.rs](examples/shaders/simplest-shader/src/lib.rs)
- [examples/shaders/sky-shader/src/lib.rs](examples/shaders/sky-shader/src/lib.rs)

</details>



The CPU Runner is a special component of the rust-gpu ecosystem that allows shader execution on the CPU rather than the GPU. This enables testing and debugging of shaders without requiring specialized graphics hardware. Unlike the [wgpu Runner](#5.1) and [ash/Vulkan Runner](#5.2) which execute shaders on the GPU, the CPU Runner provides a software-based reference implementation that can be useful for validation, debugging, and environments where GPU access is limited.

## Overview

The CPU Runner implements a basic rendering pipeline that executes shader code natively on the CPU. It supports fragment shaders by evaluating them pixel-by-pixel in a parallel fashion.

```mermaid
graph TD
    subgraph "CPU Runner Pipeline"
        A["Window Creation"] --> B["Shader Setup"]
        B --> C["Parallel Pixel Processing"]
        C --> D["Buffer Rendering"]
        D --> E["Display Output"]
    end

    subgraph "Rendering Components"
        F["minifb Window"] --> A
        G["ShaderConstants"] --> B
        H["Rayon Parallel Iterator"] --> C
        I["Shader Module (sky-shader)"] --> C
    end
```

Sources: [examples/runners/cpu/src/main.rs:99-160](), [examples/runners/cpu/Cargo.toml:10-18]()

## Architecture Integration

The CPU Runner is one of several runner applications in the rust-gpu ecosystem. While other runners interact with graphics APIs to execute SPIR-V on actual GPUs, the CPU Runner directly calls the shader functions compiled for the CPU target.

```mermaid
flowchart LR
    subgraph "Shader Source"
        shader_crate["Shader Crate"]
    end

    subgraph "Compilation Paths"
        spirv_path["SPIRV Compilation Path"]
        native_path["Native Compilation Path"]
    end

    subgraph "Runners"
        wgpu["wgpu Runner"]
        vulkan["ash/Vulkan Runner"]
        cpu["CPU Runner"]
    end

    shader_crate --> spirv_path
    shader_crate --> native_path
    
    spirv_path --> wgpu
    spirv_path --> vulkan
    native_path --> cpu
    
    class cpu primary
```

Sources: [examples/runners/cpu/Cargo.toml:10-18](), [examples/runners/wgpu/Cargo.toml:19-44](), [examples/runners/ash/Cargo.toml:16-27]()

## Implementation Details

The CPU Runner consists of several key components:

### Window Management

The CPU Runner uses the [minifb](https://crates.io/crates/minifb) crate to create and manage a window for displaying the rendered output. This library provides a simple interface for creating windows and displaying pixel buffers.

```mermaid
classDiagram
    class Window {
        +new(title, width, height, options)
        +update_with_buffer(buffer, width, height)
        +is_open()
        +is_key_down(key)
        +limit_update_rate(duration)
    }
    
    class ShaderConstants {
        +width: u32
        +height: u32
        +time: f32
        +cursor_x: f32
        +cursor_y: f32
        +mouse_button_pressed: u32
        +mouse_button_press_time: [f32; 3]
    }
    
    Window -- ShaderConstants : provides context for
```

Sources: [examples/runners/cpu/src/main.rs:73-74](), [examples/runners/cpu/src/main.rs:103-109]()

### Shader Execution

Instead of compiling shaders to SPIR-V and executing them on a GPU, the CPU Runner directly invokes shader functions compiled for the CPU. The shader code is imported as a regular Rust module.

```mermaid
flowchart TB
    subgraph "CPU Runner"
        A["main()"] --> B["Create Window"]
        B --> C["Setup ShaderConstants"]
        C --> D["Process Each Pixel"]
        D --> |"For Each Pixel"| E["Evaluate Fragment Shader"]
        E --> F["Convert Color to u32"]
        F --> G["Render Buffer to Window"]
    end
    
    subgraph "Shader Module"
        fs["fs(constants, frag_coord, factor)"]
        tonemap["tonemap(color)"]
        sky["sky(dir, sun_position, factor)"]
    end
    
    E --> fs
    fs --> sky
    sky --> tonemap
```

Sources: [examples/runners/cpu/src/main.rs:132-148](), [examples/shaders/sky-shader/src/lib.rs:138-159]()

### Parallel Processing

To improve performance, the CPU Runner uses the [rayon](https://crates.io/crates/rayon) crate to process pixels in parallel across multiple CPU cores.

```mermaid
flowchart LR
    subgraph "Pixel Processing"
        A["Buffer Generation"] --> B["Parallel Iterator\n.into_par_iter()"]
        B --> C1["Process Pixel 1"]
        B --> C2["Process Pixel 2"]
        B --> C3["Process Pixel ..."]
        B --> C4["Process Pixel N"]
        C1 --> D["Collect Results"]
        C2 --> D
        C3 --> D
        C4 --> D
    end
```

Sources: [examples/runners/cpu/src/main.rs:132-148](), [examples/runners/cpu/Cargo.toml:17]()

### Color Handling

The CPU Runner handles the conversion of shader output from floating-point RGBA values to 32-bit integer format suitable for display. It also applies sRGB correction to ensure proper color representation.

```mermaid
flowchart TB
    A["Vec4 From Shader"] --> B["Apply sRGB OETF"]
    B --> C["Clamp 0.0-1.0"]
    C --> D["Scale to 0-255"]
    D --> E["Pack into u32"]
    E --> F["Final Pixel"]
```

Sources: [examples/runners/cpu/src/main.rs:82-97]()

## Usage Example

The current implementation of the CPU Runner demonstrates rendering the sky shader. It creates a window, evaluates the shader for each pixel in parallel, and displays the result.

| Component | Purpose |
|-----------|---------|
| Window Creation | Creates a display window with minifb |
| ShaderConstants | Sets up parameters like resolution and time |
| Pixel Processing | Maps screen coordinates to fragment coordinates and evaluates shader |
| Buffer Rendering | Displays the processed buffer in the window |
| Performance Tracking | Measures and reports the time taken to evaluate the shader |

Sources: [examples/runners/cpu/src/main.rs:99-160]()

## Limitations

The CPU Runner has some limitations compared to GPU-based runners:

1. Performance: CPU evaluation is much slower than GPU execution, especially for complex shaders
2. Feature Support: Only fragment shaders are currently supported
3. API Compatibility: Does not provide the same interface as graphics APIs like Vulkan or WebGPU
4. Limited Interactivity: Mouse input support is not implemented in the current version

The CPU Runner is primarily designed for testing and reference purposes rather than production use.

Sources: [examples/runners/cpu/src/main.rs:116-124]()

## Relationship to Other Runners

The CPU Runner is one of three runner applications in the rust-gpu project:

```mermaid
graph TD
    subgraph "Runner Applications"
        wgpu["wgpu Runner"]
        ash["ash/Vulkan Runner"]
        cpu["CPU Runner"]
    end

    subgraph "Shader Types"
        vertex["Vertex Shaders"]
        fragment["Fragment Shaders"]
        compute["Compute Shaders"]
    end

    wgpu -->|"Supports"| vertex
    wgpu -->|"Supports"| fragment
    wgpu -->|"Supports"| compute
    
    ash -->|"Supports"| vertex
    ash -->|"Supports"| fragment
    
    cpu -->|"Supports"| fragment
    
    subgraph "Features"
        debug["Debugging Capabilities"]
        reference["Reference Implementation"]
        platform["Cross-Platform"]
    end
    
    cpu -->|"Provides"| debug
    cpu -->|"Provides"| reference
    cpu -->|"Provides"| platform
```

Sources: [examples/runners/cpu/Cargo.toml:10-18](), [examples/runners/wgpu/Cargo.toml:19-44](), [examples/runners/ash/Cargo.toml:16-27]()

## Technical Implementation

The CPU Runner's main function can be broken down into several key steps:

1. **Initialization**: Create a window and set up shader constants
2. **Buffer Generation**: Process each pixel in parallel using rayon
3. **Shader Invocation**: Call the fragment shader for each pixel
4. **Color Conversion**: Convert the shader output to a format suitable for display
5. **Rendering Loop**: Continuously update the window with the buffer content

The main advantage of the CPU Runner is its simplicity and ability to run without specialized graphics hardware, making it useful for debugging and validation.

Sources: [examples/runners/cpu/src/main.rs:99-160]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_spirv/src/builder/intrinsics.rs](crates/rustc_codegen_spirv/src/builder/intrinsics.rs)
- [crates/rustc_codegen_spirv/src/custom_decorations.rs](crates/rustc_codegen_spirv/src/custom_decorations.rs)
- [crates/rustc_codegen_spirv/src/custom_insts.rs](crates/rustc_codegen_spirv/src/custom_insts.rs)
- [crates/rustc_codegen_spirv/src/linker/inline.rs](crates/rustc_codegen_spirv/src/linker/inline.rs)
- [crates/rustc_codegen_spirv/src/linker/specializer.rs](crates/rustc_codegen_spirv/src/linker/specializer.rs)
- [crates/rustc_codegen_spirv/src/linker/spirt_passes/controlflow.rs](crates/rustc_codegen_spirv/src/linker/spirt_passes/controlflow.rs)
- [crates/rustc_codegen_spirv/src/linker/spirt_passes/debuginfo.rs](crates/rustc_codegen_spirv/src/linker/spirt_passes/debuginfo.rs)
- [crates/rustc_codegen_spirv/src/linker/spirt_passes/diagnostics.rs](crates/rustc_codegen_spirv/src/linker/spirt_passes/diagnostics.rs)
- [crates/rustc_codegen_spirv/src/linker/spirt_passes/mod.rs](crates/rustc_codegen_spirv/src/linker/spirt_passes/mod.rs)
- [crates/rustc_codegen_spirv/src/linker/spirt_passes/reduce.rs](crates/rustc_codegen_spirv/src/linker/spirt_passes/reduce.rs)

</details>



This page covers advanced and specialized aspects of rust-gpu that go beyond basic usage. It explores internal implementation details, optimization mechanisms, and debugging techniques for users who need to understand how rust-gpu works at a deeper level. For getting started with rust-gpu, see [Getting Started](#2), and for an overview of the core architecture, see [Core Architecture](#3).

## Function Inlining for Legalization

Rust-GPU employs function inlining not primarily as an optimization but as a necessary legalization step. SPIR-V disallows certain pointer types, such as a `StorageClass::Function` pointer to a `StorageClass::Input` pointer, which can arise naturally in Rust code (e.g., taking a `&Input<T>` in a function).

```mermaid
flowchart TD
    subgraph "Inlining Process"
        start["Identify illegal pointers"]
        identify["Find functions with illegal signatures"]
        inline["Inline function calls"]
        rewrite["Rewrite parameters to arguments"]
        memreg["Run mem2reg to eliminate illegal pointers"]
    end

    start --> identify
    identify --> inline
    inline --> rewrite
    rewrite --> memreg

    subgraph "Affected Functions"
        funcs["Functions with:
        - StorageClass::Function pointer to 
          StorageClass::Input pointer
        - Functions that may Abort
        - #[inline] attribute"]
    end

    identify --> funcs
```

The inliner works by:
1. Identifying functions with illegal pointer types in their signature
2. Finding all calls to these functions
3. Inlining the function body at each call site
4. Rewriting parameters to their corresponding arguments
5. Running memory-to-register optimization to eliminate the illegal pointers

Even functions marked with `#[inline(never)]` may be inlined if they have illegal argument or return types, though a warning will be issued.

Sources: [crates/rustc_codegen_spirv/src/linker/inline.rs:1-195]() [crates/rustc_codegen_spirv/src/linker/inline.rs:372-458]()

## SPIR-V Type Specialization

Rust-GPU includes a specialization system to handle generic types and functions, particularly important for pointer storage classes. This system takes a SPIR-V module representing a "family" of types with a single type and "monomorphizes" them by expanding them into specialized copies for each distinct parameterization.

```mermaid
flowchart LR
    subgraph "Specialization Process"
        direction LR
        generic["Generic Type/Function"] --> infer["Infer Parameter Values"]
        infer --> expand["Expand to Specialized Instances"]
        expand --> rewrite["Rewrite Uses"]
    end

    subgraph "Parameter Values"
        inf_val["Value::Unknown
        Value::Known(Operand)
        Value::SameAs(Param)"]
    end

    infer --> inf_val

    subgraph "Instance Cache"
        instance["Instance&lt;generic_id, generic_args&gt;"]
        instance_id["Instance ID Allocation"]
    end

    expand --> instance
    instance --> instance_id
    instance_id --> rewrite
```

The specializer handles:
- Recursive types using strongly connected components (SCCs)
- Storage class propagation for pointer types
- Function specialization based on call sites
- Interface variables for entry points

Currently, the focus is on specializing pointer type storage classes, but the mechanism is designed to be extensible for other use cases.

Sources: [crates/rustc_codegen_spirv/src/linker/specializer.rs:1-50]() [crates/rustc_codegen_spirv/src/linker/specializer.rs:80-107]() [crates/rustc_codegen_spirv/src/linker/specializer.rs:297-365]()

## Custom SPIR-V Instructions

Rust-GPU defines several custom SPIR-V instructions for its specific needs, particularly for debugging and handling control flow that doesn't map directly to standard SPIR-V operations.

### Custom Instruction Types

```mermaid
classDiagram
    class CustomOp {
        <<enum>>
        +SetDebugSrcLoc
        +ClearDebugSrcLoc
        +PushInlinedCallFrame
        +PopInlinedCallFrame
        +Abort
        +decode(u32) CustomOp
        +is_debuginfo() bool
        +is_terminator() bool
    }

    class CustomInst~T~ {
        +SetDebugSrcLoc { file, line_start, line_end, col_start, col_end }
        +ClearDebugSrcLoc
        +PushInlinedCallFrame { callee_name }
        +PopInlinedCallFrame
        +Abort { kind, message_debug_printf }
        +op() CustomOp
        +into_operands() SmallVec[T]
    }

    CustomOp <-- CustomInst : implements
```

| Instruction | Purpose | Semantic |
|-------------|---------|----------|
| `SetDebugSrcLoc` | Similar to `OpLine`, tracks source location | No |
| `ClearDebugSrcLoc` | Clears source location tracking | No |
| `PushInlinedCallFrame` | Begins an inlined function call scope | No |
| `PopInlinedCallFrame` | Ends an inlined function call scope | No |
| `Abort` | Abnormal termination (used for panics) | Yes |

The custom instructions are created using a macro system that generates both the instruction definitions and the necessary utilities to encode/decode them in SPIR-V.

These custom instructions ultimately get translated to standard SPIR-V during the final compilation stages:
- Debug instructions are converted to standard SPIR-V debug annotations
- `Abort` is converted to a standard `OpReturn` in entry points

Sources: [crates/rustc_codegen_spirv/src/custom_insts.rs:1-40]() [crates/rustc_codegen_spirv/src/custom_insts.rs:160-231]()

## Diagnostics and Error Reporting

Rust-GPU implements sophisticated diagnostics to help identify issues in shader code. The diagnostics system integrates with rustc's error reporting to provide source-accurate error messages.

```mermaid
flowchart TD
    subgraph "Diagnostics Process"
        collect["Collect diagnostics from attributes"] --> span["Determine source location"]
        span --> report["Generate and emit error messages"]
        report --> trace["Provide call stack trace"]
    end

    subgraph "Error Sources"
        zombie["Zombie codes (invalid operations)"]
        spirt["SPIR-T diagnostics"]
        validation["SPIR-V validation errors"]
    end

    zombie --> collect
    spirt --> collect
    validation --> collect

    subgraph "Source Location"
        src_loc["SrcLocDecoration
        CustomInst::SetDebugSrcLoc
        OpLine"]
    end

    span --> src_loc
```

Key features of the diagnostics system:
1. **Zombie tracking**: Invalid operations are marked as "zombies" with explanatory messages
2. **Source location mapping**: Maps SPIR-V instructions back to original Rust source locations
3. **Call stack traces**: For errors in inlined functions, shows the call chain
4. **Integration with SPIR-T**: Propagates diagnostics from the SPIR-T intermediate representation

The diagnostics system is crucial for providing meaningful error messages that help developers fix issues in their shader code.

Sources: [crates/rustc_codegen_spirv/src/linker/spirt_passes/diagnostics.rs:1-50]() [crates/rustc_codegen_spirv/src/linker/spirt_passes/diagnostics.rs:90-175]() [crates/rustc_codegen_spirv/src/custom_decorations.rs:1-40]()

## Control Flow Handling

Rust-GPU provides special handling for control flow that doesn't map directly to SPIR-V, particularly around error handling and early returns.

```mermaid
flowchart TD
    subgraph "Control Flow Conversion"
        abort["Abort instructions (e.g., panics)"] --> convert["Convert to standard OpReturn in entry points"]
        convert --> debug["Optionally add debug messages"]
    end

    subgraph "Abort Strategies"
        unreachable["Unreachable: Convert to OpUnreachable"]
        debug_printf["Debug Printf: Add error message"]
        ret["Return: Convert to OpReturn"]
    end

    convert --> unreachable
    convert --> debug_printf
    convert --> ret

    subgraph "Debug Printf Options"
        inputs["Show input variables"]
        backtrace["Show backtrace"]
    end

    debug_printf --> inputs
    debug_printf --> backtrace
```

Rust-GPU handles Rust's `panic!` mechanism by:
1. Representing panics as custom `Abort` instructions during compilation
2. Forcing inlining of functions with `Abort` all the way up to entry points
3. Converting `Abort` to standard SPIR-V instructions before final output

Different abort strategies can be configured:
- **Unreachable**: Convert to `OpUnreachable`
- **Debug Printf**: Generate debug messages with optional input variable values and backtraces
- **Return**: Simply convert to `OpReturn` (default)

This approach allows Rust's familiar error handling mechanisms to work in the shader environment despite SPIR-V's limitations.

Sources: [crates/rustc_codegen_spirv/src/linker/spirt_passes/controlflow.rs:1-50]() [crates/rustc_codegen_spirv/src/linker/spirt_passes/controlflow.rs:90-150]() [crates/rustc_codegen_spirv/src/builder/intrinsics.rs:347-417]()

## Debugging Shaders

Debugging shaders is challenging due to the GPU execution environment, but Rust-GPU provides several tools to help identify and fix issues.

```mermaid
flowchart TD
    subgraph "Debugging Techniques"
        src_loc["Source Location Tracking"] --> error["Error Messages"]
        custom["Custom Debug Instructions"] --> debug_info["Debug Information"]
        abort["Abort Diagnostics"] --> printf["Debug Printf"]
    end

    subgraph "Source Mapping"
        op_line["OpLine Instructions"]
        custom_debug["Custom Debug Instructions"]
        src_decoration["SrcLocDecoration"]
    end

    src_loc --> op_line
    src_loc --> custom_debug
    src_loc --> src_decoration

    debug_info --> spv_debug["Standard SPIR-V Debug Info"]
    debug_info --> call_frame["Inlined Call Frames"]
```

### Debugging Tools and Techniques

| Tool | Purpose | Usage |
|------|---------|-------|
| Source Location Mapping | Maps SPIR-V back to Rust | Automatic for errors |
| Debug Printf | Prints values during execution | Use abort_strategy="debug-printf" |
| Inlined Call Frames | Shows call stack for errors | Automatic |
| Zombie Detection | Identifies invalid operations | Automatic during compilation |
| CPU Runner | Tests shaders on CPU | Enable feature in runner |

When debugging shaders:
1. Check compiler errors which have source mappings back to your code
2. Use the CPU runner for initial testing when possible
3. Configure an appropriate abort strategy to get meaningful error messages
4. Examine generated SPIR-V using tools like Khronos' SPIR-V Validator

Sources: [crates/rustc_codegen_spirv/src/linker/spirt_passes/debuginfo.rs:1-70]() [crates/rustc_codegen_spirv/src/custom_decorations.rs:127-178]() [crates/rustc_codegen_spirv/src/linker/spirt_passes/controlflow.rs:254-301]()

## SPIR-V Validation

SPIR-V validation is a crucial step in the shader compilation process that ensures the generated code complies with SPIR-V specifications and target environment capabilities.

```mermaid
flowchart TD
    subgraph "Validation Process"
        gen["Generate SPIR-V"] --> validate["Validate against spec"]
        validate --> report["Report errors"]
        report --> fix["Fix through transformation passes"]
    end

    subgraph "Common Validation Errors"
        pointers["Illegal pointer types"]
        storage["Invalid storage classes"]
        capabilities["Missing capabilities"]
        layout["Invalid memory layouts"]
    end

    validate --> pointers
    validate --> storage
    validate --> capabilities
    validate --> layout

    subgraph "Transformation Passes"
        inline["Inlining"]
        specialize["Specialization"]
        mem2reg["Memory to register"]
        spirt["SPIR-T passes"]
    end

    fix --> inline
    fix --> specialize
    fix --> mem2reg
    fix --> spirt
```

### Common Validation Errors and Solutions

| Error Type | Description | Solution |
|------------|-------------|----------|
| Illegal pointer types | Pointers to pointers, illegal storage classes | Inlining and mem2reg transformation |
| Storage class issues | Mismatched storage classes | Type specialization |
| Missing capabilities | Required capability not enabled | Enable needed capabilities or avoid features |
| Interface mismatch | Inputs/outputs don't match stage requirements | Adjust entry point signature |
| Control flow problems | Non-structured control flow | Use SPIR-T for structurization |

Rust-GPU includes numerous passes to automatically fix validation issues:
- Inlining to eliminate illegal pointer types
- Specialization to handle storage class constraints
- Memory-to-register optimization
- Control flow structurization through SPIR-T
- Custom diagnostics to explain validation failures

Sources: [crates/rustc_codegen_spirv/src/linker/specializer.rs:80-105]() [crates/rustc_codegen_spirv/src/linker/inline.rs:280-357]() [crates/rustc_codegen_spirv/src/linker/spirt_passes/mod.rs:111-170]()

## Contributing to rust-gpu

Contributing to rust-gpu requires understanding both the Rust compiler architecture and SPIR-V/GPU programming concepts.

```mermaid
flowchart TD
    subgraph "Contribution Areas"
        compiler["Compiler Backend"]
        stdlib["Standard Library"]
        linker["Linker and Optimizer"]
        runners["Runner Applications"]
        docs["Documentation"]
    end

    subgraph "Development Workflow"
        fork["Fork repository"] --> branch["Create branch"]
        branch --> implement["Implement changes"]
        implement --> test["Run tests"]
        test --> pr["Submit PR"]
    end

    compiler --> rustc["rustc_codegen_spirv"]
    stdlib --> spirv_std["spirv-std"]
    linker --> passes["Transformation Passes"]
    runners --> wgpu["wgpu Runner"]
    runners --> vulkan["Vulkan Runner"]
```

### Key Components for Contributors

| Component | Description | Key Files |
|-----------|-------------|-----------|
| rustc_codegen_spirv | Rust compiler backend for SPIR-V | src/builder/, src/codegen_cx/ |
| spirv-std | GPU shader standard library | crates/spirv-std/ |
| Linker | SPIR-V module linking and optimization | src/linker/ |
| SPIR-T passes | Transformations on SPIR-T IR | src/linker/spirt_passes/ |
| Runners | Example applications | examples/ |

When contributing:
1. Familiarize yourself with the codebase structure
2. Run the test suite to ensure your changes don't break existing functionality
3. Add tests for new features or bug fixes
4. Document your changes, especially for public APIs
5. Follow the Rust contribution guidelines for code style and quality

Advanced contributions might touch the compiler backend, which requires understanding of both rustc internals and SPIR-V.

Sources: [crates/rustc_codegen_spirv/src/linker/spirt_passes/mod.rs:1-50]() [crates/rustc_codegen_spirv/src/linker/inline.rs:30-116]() [crates/rustc_codegen_spirv/src/custom_insts.rs:58-93]()

---

# Page: Debugging Shaders

# Debugging Shaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/ui/spirv-attr/invalid-target.rs](tests/ui/spirv-attr/invalid-target.rs)
- [tests/ui/spirv-attr/invalid-target.stderr](tests/ui/spirv-attr/invalid-target.stderr)
- [tests/ui/spirv-attr/multiple.rs](tests/ui/spirv-attr/multiple.rs)
- [tests/ui/spirv-attr/multiple.stderr](tests/ui/spirv-attr/multiple.stderr)

</details>



Debugging GPU shaders presents unique challenges compared to conventional CPU code debugging due to the parallel execution model, limited debugging facilities, and the translation process from Rust to SPIR-V. This document outlines techniques for identifying, understanding, and resolving issues in rust-gpu shaders.

For information about validating the generated SPIR-V code specifically, see [SPIR-V Validation](#6.2).

## Shader Compilation Pipeline

Understanding where errors can occur in the compilation pipeline is essential for effective debugging.

```mermaid
flowchart TD
    rustSource["Rust Shader Source"] --> rustc["rustc"]
    rustc --> codegen["rustc_codegen_spirv"]
    codegen --> rawSPIRV["Raw SPIR-V"]
    rawSPIRV --> linker["SPIR-V Linker"]
    linker --> validation["SPIR-V Validation"]
    validation --> finalSPIRV["Final SPIR-V Module"]
    
    rustErrors["Rust Semantic Errors"] -.-> rustc
    translationErrors["SPIR-V Translation Errors"] -.-> codegen
    linkerErrors["Linker Errors"] -.-> linker
    validationErrors["Validation Errors"] -.-> validation
```

Errors can occur at multiple stages:
1. **Rust Semantic Errors**: Standard Rust language errors
2. **SPIR-V Translation Errors**: Issues during translation from Rust to SPIR-V
3. **Linker Errors**: Problems combining or transforming SPIR-V modules
4. **Validation Errors**: Invalid SPIR-V constructs that violate the specification

Sources: [tests/ui/spirv-attr/invalid-target.rs:1-303]()

## Understanding Compiler Errors

The rust-gpu compiler produces error messages that indicate where and why compilation failed.

### Error Message Structure

Rust-gpu error messages follow a similar format to standard Rust errors:

```
error: attribute is only valid on a struct, not on a macro def
--> $DIR/invalid-target.rs:35:5
  |
35 |     sampler, block, sampled_image, generic_image_type, // struct-only
  |     ^^^^^^^
```

This error indicates:
- The error type: attribute placement issue
- The location: line 35, column 5 of invalid-target.rs
- The problematic code: `sampler` attribute
- The reason: trying to apply a struct-only attribute to a macro definition

Sources: [tests/ui/spirv-attr/invalid-target.stderr:1-20]()

### Attribute Placement Errors

One of the most common errors is placing SPIR-V attributes on incorrect language elements.

```mermaid
classDiagram
    class "AttributeErrorTypes" {
        Struct-Only
        Function-Only
        Parameter-Only
    }
    
    class "StructOnlyAttributes" {
        sampler
        block
        sampled_image
        generic_image_type
        matrix
    }
    
    class "FunctionOnlyAttributes" {
        vertex
        fragment
        compute
        geometry
        tessellation_control
        tessellation_evaluation
    }
    
    class "ParameterOnlyAttributes" {
        uniform
        storage_buffer
        position
        vertex_index
        descriptor_set
        binding
        flat
        invariant
    }
    
    "AttributeErrorTypes" --> "StructOnlyAttributes"
    "AttributeErrorTypes" --> "FunctionOnlyAttributes"
    "AttributeErrorTypes" --> "ParameterOnlyAttributes"
```

Each attribute category must be applied to its correct target:

1. **Struct-Only Attributes**: Attributes like `sampler`, `block`, `sampled_image`, and `generic_image_type` are only valid on structs.
   ```
   error: attribute is only valid on a struct, not on a function
   --> $DIR/invalid-target.rs:261:5
     |
   261 |     sampler, block, sampled_image, generic_image_type, // struct-only
     |     ^^^^^^^
   ```

2. **Function-Only Attributes**: Entry-point attributes like `vertex`, `fragment`, and `compute` are only valid on functions.
   ```
   error: attribute is only valid on a function, not on a struct
   --> $DIR/invalid-target.rs:160:5
     |
   160 |     vertex, // fn-only
     |     ^^^^^^
   ```

3. **Parameter-Only Attributes**: Attributes like `uniform`, `position`, `descriptor_set`, `binding`, `flat`, and `invariant` are only valid on function parameters.
   ```
   error: attribute is only valid on a function parameter, not on a function
   --> $DIR/invalid-target.rs:262:5
     |
   262 |     uniform, position, descriptor_set = 0, binding = 0, flat, invariant, // param-only
     |     ^^^^^^^
   ```

Sources: 
- [tests/ui/spirv-attr/invalid-target.rs:32-41]()
- [tests/ui/spirv-attr/invalid-target.stderr:25-65]()
- [tests/ui/spirv-attr/invalid-target.rs:160-167]()
- [tests/ui/spirv-attr/invalid-target.stderr:925-965]()

### Multiple Attribute Errors

Another common issue is using multiple attributes when only one is allowed:

#### Entry-Point Conflicts

A function can only have one entry-point attribute:

```
error: only one entry-point attribute is allowed on a function
--> $DIR/multiple.rs:32:17
  |
32 | #[spirv(vertex, fragment)]
  |                 ^^^^^^^^
  |
note: previous entry-point attribute
--> $DIR/multiple.rs:32:9
  |
32 | #[spirv(vertex, fragment)]
  |         ^^^^^^
```

#### Storage Class Conflicts

A parameter can only have one storage class:

```
error: only one storage class attribute is allowed on a function param
--> $DIR/multiple.rs:38:22
  |
38 |     #[spirv(uniform, push_constant)] _diff_storage_class: (),
  |                      ^^^^^^^^^^^^^
  |
note: previous storage class attribute
--> $DIR/multiple.rs:38:13
  |
38 |     #[spirv(uniform, push_constant)] _diff_storage_class: (),
  |             ^^^^^^^
```

#### Builtin Conflicts

A parameter can only have one builtin attribute:

```
error: only one builtin attribute is allowed on a function param
--> $DIR/multiple.rs:41:23
  |
41 |     #[spirv(position, vertex_index)] _diff_builtin: (),
  |                       ^^^^^^^^^^^^
  |
note: previous builtin attribute
--> $DIR/multiple.rs:41:13
  |
41 |     #[spirv(position, vertex_index)] _diff_builtin: (),
  |             ^^^^^^^^
```

Sources:
- [tests/ui/spirv-attr/multiple.rs:29-33]()
- [tests/ui/spirv-attr/multiple.stderr:67-89]()
- [tests/ui/spirv-attr/multiple.rs:36-38]()
- [tests/ui/spirv-attr/multiple.stderr:91-113]()
- [tests/ui/spirv-attr/multiple.rs:40-41]()
- [tests/ui/spirv-attr/multiple.stderr:115-137]()

## Debugging Techniques

Since traditional debugging tools like `println!` and breakpoints are not available in GPU shaders, alternative approaches must be used.

### Debugging Approaches Overview

```mermaid
flowchart TD
    subgraph "StaticAnalysis"
        type_anno["Type Annotations"]
        code_isolation["Code Isolation"]
        shader_validation["SPIR-V Validation"]
    end
    
    subgraph "VisualDebugging"
        color_output["Color Output Debugging"]
        uv_vis["UV Coordinate Visualization"]
        gradient_vis["Gradient Visualization"]
    end
    
    subgraph "DataOutput"
        storage_buffer["Storage Buffer Logging"]
        render_targets["Multiple Render Targets"]
    end
    
    subgraph "ExternalTools"
        renderdoc["RenderDoc"]
        gpu_debuggers["GPU Vendor Debuggers"]
    end
    
    shader["Shader Code"] --> StaticAnalysis
    shader --> VisualDebugging
    shader --> DataOutput
    shader --> ExternalTools
```

### Static Analysis

#### Type Annotations

Explicit type annotations can help catch type-related issues that might be obscured by Rust's type inference:

```rust
// Explicit annotation helps catch type mismatches
let position: spirv_std::glam::Vec4 = input.position;
```

#### Code Isolation

Isolating problematic code by commenting out sections or creating simplified test cases can help narrow down issues.

### Visual Debugging

#### Color Output

One of the most effective shader debugging techniques is to visualize internal values using colors:

```rust
// Visualize a normalized value as red intensity
fn debug_value(value: f32) -> spirv_std::glam::Vec4 {
    spirv_std::glam::Vec4::new(value, 0.0, 0.0, 1.0)
}
```

#### UV Coordinate Visualization

Displaying texture coordinates as colors can help debug sampling issues:

```rust
// Output UV coordinates as RG channels
fn debug_uv(uv: spirv_std::glam::Vec2) -> spirv_std::glam::Vec4 {
    spirv_std::glam::Vec4::new(uv.x, uv.y, 0.0, 1.0)
}
```

### Debug Output Buffers

Storage buffers can be used to write debug values that can be read back by the CPU:

```rust
#[spirv(storage_buffer)]
struct DebugBuffer {
    values: [f32; 1024],
}

fn write_debug_value(buffer: &mut DebugBuffer, index: usize, value: f32) {
    if index < 1024 {
        buffer.values[index] = value;
    }
}
```

## Common Issues and Solutions

### Attribute Placement

As seen in the error examples, incorrectly placed attributes are a common source of errors. The following table summarizes correct attribute placement:

| Attribute Type | Valid Targets | Examples |
|----------------|---------------|----------|
| Intrinsic Types | Structs | `sampler`, `block`, `sampled_image`, `generic_image_type` |
| Entry Points | Functions | `vertex`, `fragment`, `compute` |
| Storage Classes | Parameters | `uniform`, `storage_buffer`, `push_constant` |
| Builtins | Parameters | `position`, `vertex_index`, `instance_index` |
| Resource Binding | Parameters | `descriptor_set`, `binding` |
| Interpolation | Parameters | `flat`, `invariant` |

Sources:
- [tests/ui/spirv-attr/invalid-target.rs:32-41]()
- [tests/ui/spirv-attr/multiple.rs:8-27]()

### Type Conversions

Implicit type conversions that work in regular Rust code might not work in shader code. Explicitly convert types when needed:

```rust
// Explicit conversion between vector types
let vec3: spirv_std::glam::Vec3 = spirv_std::glam::Vec3::new(vec4.x, vec4.y, vec4.z);
```

### Memory and Synchronization

When using compute shaders with shared memory or atomic operations, ensure proper synchronization:

```rust
// Ensure all invocations reach this point before proceeding
spirv_std::memory::control_barrier(
    spirv_std::memory::Scope::Workgroup,
    spirv_std::memory::Scope::Workgroup,
    spirv_std::memory::Semantics::ACQUIRE_RELEASE | 
    spirv_std::memory::Semantics::WORKGROUP_MEMORY
);
```

## External Debugging Tools

### RenderDoc Integration Workflow

```mermaid
flowchart TD
    app["Application with rust-gpu Shaders"] --> capture["RenderDoc Capture"]
    capture --> inspect["Inspect Draw Calls"]
    inspect --> shader_debug["Debug Shader Execution"]
    shader_debug --> inputs["Inspect Shader Inputs"]
    shader_debug --> outputs["Verify Shader Outputs"]
    shader_debug --> pixel_history["Analyze Pixel History"]
    
    subgraph "RenderDocAnalysis"
        inspect
        shader_debug
        inputs
        outputs
        pixel_history
    end
```

RenderDoc is an invaluable tool for shader debugging that allows you to:
- Capture and examine draw calls
- Inspect shader inputs and outputs
- Analyze the shader execution on specific pixels
- Step through shader execution
- Examine the values of variables during execution

### Graphics API Debuggers

Vendor-specific tools can provide additional debugging capabilities:

| Tool | Vendor | Features |
|------|--------|----------|
| Nsight Graphics | NVIDIA | Shader debugging, profiling, API tracing |
| Radeon GPU Profiler | AMD | Performance analysis, shader profiling |
| Graphics Performance Analyzers | Intel | API debugging, frame analysis |

### Debugging with spirv-val

The SPIR-V Validator (`spirv-val`) from the Khronos SPIRV-Tools can identify many issues in the generated SPIR-V code:

```
spirv-val shader.spv
```

For more information on validation tools, see [SPIR-V Validation](#6.2).

## Conclusion

Debugging shaders requires a combination of understanding compiler errors, using appropriate debugging techniques, and familiarity with common issues. While GPU debugging presents unique challenges, the techniques outlined in this document provide systematic approaches to identify and resolve issues in rust-gpu shaders.

Key takeaways:
1. Understand the compiler error messages and where they occur in the compilation pipeline
2. Use appropriate attributes for each language element (structs, functions, parameters)
3. Apply visual debugging techniques to analyze shader behavior
4. Leverage external tools like RenderDoc for in-depth debugging
5. Use storage buffers for capturing debug values when needed

With these approaches, you can diagnose and resolve most issues encountered when developing shaders with rust-gpu.

---

# Page: SPIR-V Validation

# SPIR-V Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/rustc_codegen_spirv/src/linker/duplicates.rs](crates/rustc_codegen_spirv/src/linker/duplicates.rs)
- [crates/rustc_codegen_spirv/src/linker/import_export_link.rs](crates/rustc_codegen_spirv/src/linker/import_export_link.rs)
- [crates/rustc_codegen_spirv/src/linker/zombies.rs](crates/rustc_codegen_spirv/src/linker/zombies.rs)
- [docs/src/codegen-args.md](docs/src/codegen-args.md)
- [tests/ui/lang/consts/nested-ref-in-composite.stderr](tests/ui/lang/consts/nested-ref-in-composite.stderr)
- [tests/ui/lang/core/ptr/allocate_const_scalar.stderr](tests/ui/lang/core/ptr/allocate_const_scalar.stderr)
- [tests/ui/lang/core/ref/zst_member_ref_arg-broken.stderr](tests/ui/lang/core/ref/zst_member_ref_arg-broken.stderr)

</details>



This document describes the SPIR-V validation process in rust-gpu, which ensures that generated SPIR-V code conforms to the SPIR-V specification before it can be used by graphics APIs. For information about debugging shader problems in general, see [Debugging Shaders](#6.1).

## Validation Process

Validation occurs at different stages during the compilation and linking pipeline to ensure correctness of the generated SPIR-V modules.

```mermaid
flowchart TD
    subgraph "Compilation Process"
        rustCode["Rust Shader Code"]
        codegen["rustc_codegen_spirv"]
        rawSpirv["Raw SPIR-V"]
        linker["Linker Passes"]
        zombieReport["Zombie Reporting"]
        finalModule["Final SPIR-V Module"]
        validation["SPIR-V Validation"]
    end

    rustCode --> codegen
    codegen --> rawSpirv
    rawSpirv --> linker
    linker --> zombieReport
    zombieReport --> finalModule
    finalModule --> validation
    
    validation -->|"Success"| validOutput["Valid SPIR-V Ready for Use"]
    validation -->|"Failure"| validationError["Validation Error"]
```

Sources: [crates/rustc_codegen_spirv/src/linker/zombies.rs:327-428]()

The validation process involves:

1. **Internal Validation**: During code generation and linking, rust-gpu performs various checks to catch errors early.
2. **Zombie Reporting**: The "zombie system" identifies, reports, and removes invalid constructs.
3. **External Validation**: The final SPIR-V module is validated using the `spirv-val` tool.

### External Validation Tool

By default, rust-gpu uses the `spirv-val` tool from the Khronos SPIRV-Tools suite to validate the final SPIR-V module. This can be disabled (though not recommended) using the `--no-spirv-val` flag.

```
RUSTGPU_CODEGEN_ARGS="--no-spirv-val" cargo build
```

**Warning**: Disabling validation can result in invalid SPIR-V modules that may cause undefined behavior when used with graphics APIs.

Sources: [docs/src/codegen-args.md:119-122]()

## The Zombie System

The "zombie system" is a key part of rust-gpu's validation strategy. It tracks and handles invalid or problematic operations that would otherwise result in invalid SPIR-V.

```mermaid
flowchart LR
    subgraph "Zombie System Components"
        ZombieDecoration["ZombieDecoration\nMarks initial problematic operations"]
        ZombieSpread["Zombie Spreading\nPropagates through dependent operations"]
        ZombieReporting["ZombieReporter\nGenerates user-friendly errors"]
        ZombieRemoval["Zombie Removal\nRemoves invalid operations"]
    end

    ZombieDecoration --> ZombieSpread
    ZombieSpread --> ZombieReporting
    ZombieReporting --> ZombieRemoval
```

Sources: [crates/rustc_codegen_spirv/src/linker/zombies.rs:14-428]()

### How Zombies Work

1. **Initial Marking**: Operations that cannot be legally represented in SPIR-V are marked with a `ZombieDecoration`.
2. **Infection**: The zombie "infection" spreads to any operations that depend on zombied values.
3. **Reporting**: Before final output, zombies are reported as errors with detailed stacks showing how the invalid operation propagated.
4. **Removal**: All zombied operations are removed from the module.

The reporting mechanism generates detailed error messages that help track down the source of validation issues:

```
error: cannot offset a pointer to an arbitrary element
  --> src/shader.rs:23:7
   |
23 |     f(&s.y);
   |       ^^^^
   |
note: used from within `zst_member_ref_arg_broken::main_scalar`
  --> src/shader.rs:23:7
   |
23 |     f(&s.y);
   |       ^^^^
```

Sources: [crates/rustc_codegen_spirv/src/linker/zombies.rs:211-325](), [tests/ui/lang/core/ref/zst_member_ref_arg-broken.stderr:1-18]()

## Common Validation Errors

Here are some common SPIR-V validation errors you might encounter:

| Error Category | Description | Example |
|----------------|-------------|---------|
| Pointer Operations | Illegal pointer manipulations | `cannot offset a pointer to an arbitrary element` |
| Type Casting | Invalid casting between incompatible pointer types | `cannot cast between pointer types from *u32 to *u8` |
| Constants | Invalid constant structures | `constant arrays/structs cannot contain pointers to other constants` |
| Memory | Non-null addresses in pointer constants | `pointer has non-null integer address` |

Sources: [tests/ui/lang/core/ref/zst_member_ref_arg-broken.stderr:1-36](), [tests/ui/lang/consts/nested-ref-in-composite.stderr:1-37](), [tests/ui/lang/core/ptr/allocate_const_scalar.stderr:1-16]()

## Debugging Validation Issues

Several command-line flags can help when debugging validation issues:

```mermaid
flowchart TD
    subgraph "Debugging Options"
        direction LR
        noSpirvVal["--no-spirv-val\nDisables validation (use cautiously)"]
        printZombie["--print-zombie\nShows removed zombified functions"]
        printAllZombie["--print-all-zombie\nShows all zombified elements"]
        dumpModule["--dump-module-on-panic FILE\nSaves module state on panic"]
        dumpPostLink["--dump-post-link DIR\nSaves final modules"]
    end
```

Sources: [docs/src/codegen-args.md:96-136]()

To use these options, set the `RUSTGPU_CODEGEN_ARGS` environment variable:

```
RUSTGPU_CODEGEN_ARGS="--print-zombie --dump-post-link=./debug_output" cargo build
```

### Interpreting Zombie Errors

When debugging zombie errors:

1. Start from the reported error message at the leaf node (the original zombie).
2. Follow the infection chain through the notes to understand how the problem propagated.
3. Fix the original issue (usually an operation that isn't allowed in SPIR-V).

Sources: [crates/rustc_codegen_spirv/src/linker/zombies.rs:278-324]()

## Validation in the Linker Pipeline

Validation is closely integrated with the linking process, which involves several phases that prepare and clean up the SPIR-V module.

```mermaid
flowchart LR
    subgraph "Linker Passes Affecting Validation"
        direction TB
        
        removeDuplicates["Remove Duplicates\nDeduplicates types and values"]
        importExport["Import/Export Linking\nLinks module components"]
        zombiePass["Zombie Reporting/Removal\nHandles invalid operations"]
        dce["Dead Code Elimination\nRemoves unused code"]
        validation["SPIR-V Validation\nFinal verification"]
    end
    
    removeDuplicates --> importExport
    importExport --> zombiePass
    zombiePass --> dce
    dce --> validation
```

Sources: [crates/rustc_codegen_spirv/src/linker/duplicates.rs:14-543](), [crates/rustc_codegen_spirv/src/linker/import_export_link.rs:8-285](), [crates/rustc_codegen_spirv/src/linker/zombies.rs:327-428]()

The linking process performs several operations that affect validation:

1. **Duplicate Removal**: Eliminates redundant types, capabilities, and extensions.
2. **Import/Export Linking**: Connects imported symbols with their exported counterparts.
3. **Zombie Handling**: Reports and removes invalid operations.
4. **Dead Code Elimination**: Removes unused code that might contain validation issues.

## Relationship with SPIR-T

Recent versions of rust-gpu use the SPIR-T framework for shader IR manipulation, which improves many aspects of validation:

- More robust structurization that handles complex control flow
- Better handling of phi nodes
- Advanced optimization passes that can fix some validation issues automatically

You can enable additional SPIR-T passes with the `--spirt-passes` flag, which may help resolve certain validation issues.

Sources: [docs/src/codegen-args.md:157-202]()

By understanding the validation process and using the available debugging tools, you can more effectively diagnose and fix SPIR-V validation errors in your rust-gpu shaders.

---

# Page: Contributing to rust-gpu

# Contributing to rust-gpu

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE-APACHE](LICENSE-APACHE)
- [LICENSE-MIT](LICENSE-MIT)
- [README.md](README.md)
- [crates/rustc_codegen_spirv/build.rs](crates/rustc_codegen_spirv/build.rs)
- [crates/rustc_codegen_spirv/src/builder/byte_addressable_buffer.rs](crates/rustc_codegen_spirv/src/builder/byte_addressable_buffer.rs)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tests/ui/dis/ptr_copy.normal.stderr](tests/ui/dis/ptr_copy.normal.stderr)
- [tests/ui/dis/ptr_read.stderr](tests/ui/dis/ptr_read.stderr)
- [tests/ui/dis/ptr_read_method.stderr](tests/ui/dis/ptr_read_method.stderr)
- [tests/ui/dis/ptr_write.stderr](tests/ui/dis/ptr_write.stderr)
- [tests/ui/dis/ptr_write_method.stderr](tests/ui/dis/ptr_write_method.stderr)

</details>



## Purpose and Scope

This document provides guidance for developers interested in contributing to the rust-gpu project. It explains how to set up your development environment, understand the project structure, submit contributions, test your changes, and interact with the community. For information about using rust-gpu in your own projects, see [Getting Started](#2).

## Project Status and Organization

The rust-gpu project was initially developed at Embark Studios and has now moved to community ownership under the Rust-GPU GitHub organization. While the Embark repository is still maintained for Embark-specific work, active development now continues in the Rust-GPU organization repository.

### Project Components

```mermaid
graph TD
    subgraph "rust-gpu Components"
        rustc_codegen["rustc_codegen_spirv<br>SPIR-V Compiler Backend"]
        spirv_builder["spirv-builder<br>Build System Integration"]
        spirv_std["spirv-std<br>Standard Library"]
        spirv_std_macros["spirv-std-macros<br>Procedural Macros"]
        examples["Example Shaders"]
        runners["Runner Applications"]
    end
    
    rustc_codegen --> |"produces"| spv["SPIR-V Binary Output"]
    spirv_builder --> |"invokes"| rustc_codegen
    spirv_std --> |"uses"| spirv_std_macros
    examples --> |"imports"| spirv_std
    examples --> |"built with"| spirv_builder
    runners --> |"loads and executes"| spv
```

Sources: [README.md:1-51]()

## Development Environment Setup

### Toolchain Requirements

Rust-gpu requires a specific Rust toolchain version with particular components. The build script validates that you're using the correct toolchain.

```mermaid
flowchart LR
    subgraph "Required Toolchain"
        channel["nightly-2023-09-30"]
        components["Required Components"]
        
        components --> rust_src["rust-src"]
        components --> rustc_dev["rustc-dev"]
        components --> llvm_tools["llvm-tools"]
    end
    
    build_rs["build.rs"] --> |"validates"| channel
    build_rs --> |"checks for"| components
```

Sources: [rust-toolchain.toml:1-8](), [crates/rustc_codegen_spirv/build.rs:1-87]()

### Setting Up Your Environment

1. **Clone the Repository**:
   ```
   git clone https://github.com/EmbarkStudios/rust-gpu.git
   cd rust-gpu
   ```

2. **Verify Toolchain**:
   The required toolchain will be automatically installed due to the `rust-toolchain.toml` file. You can verify it with:
   ```
   rustc --version
   ```
   You should see something like `rustc 1.74.0-nightly (8ce4540bd 2023-09-30)`.

3. **Build the Project**:
   ```
   cargo build
   ```

## Contribution Workflow

### Steps for Contributing

```mermaid
flowchart LR
    issue["Find/Create Issue"] --> fork["Fork Repository"]
    fork --> branch["Create Branch"]
    branch --> code["Make Changes"]
    code --> test["Run Tests"]
    test --> PR["Create Pull Request"]
    PR --> review["Address Feedback"]
    review --> merge["Merged!"]
```

1. **Find or Create an Issue**: Before starting work, check if there's an existing issue or create a new one to discuss your proposed changes.

2. **Fork and Clone**: Fork the repository and clone your fork to your local machine.

3. **Create a Branch**: Create a branch for your changes with a descriptive name.

4. **Make Changes**: Implement your changes, following the project's code style.

5. **Test Your Changes**: Run the test suite to ensure everything works.

6. **Submit a Pull Request**: Push your changes to your fork and create a pull request to the main repository.

## Testing Your Changes

Rust-gpu uses several types of tests:

| Test Type | Location | Purpose |
|-----------|----------|---------|
| Unit Tests | Throughout codebase | Test individual functions and components |
| UI Tests | `tests/ui/` | Test compiler output and error messages |
| Integration Tests | Example shaders | End-to-end testing of shader compilation |

### Running Tests

```
# Run all tests
cargo test

# Run tests for a specific crate
cargo test -p rustc_codegen_spirv
cargo test -p spirv-std
```

### UI Tests

UI tests validate compiler output and error messages. They consist of Rust source files and expected output files.

Example error output:

```
error: cannot memcpy dynamically sized data
    --> $CORE_SRC/intrinsics.rs:2778:9
     |
2778 |         copy(src, dst, count)
     |         ^^^^^^^^^^^^^^^^^^^^^
```

Sources: [tests/ui/dis/ptr_copy.normal.stderr:1-30](), [tests/ui/dis/ptr_write.stderr:1-12](), [tests/ui/dis/ptr_read.stderr:1-12]()

## Project Architecture for Contributors

Understanding the architecture helps you find where to make changes. Here's a diagram of the compiler pipeline:

```mermaid
flowchart LR
    subgraph "Compilation Pipeline"
        source["Shader Source"] --> spirv_builder["SpirvBuilder"]
        spirv_builder --> rustc["rustc Compiler"]
        rustc --> codegen["rustc_codegen_spirv"]
        codegen --> linker["Linker Passes"]
        linker --> spirv["Final SPIR-V"]
    end
    
    subgraph "Key Linker Passes"
        inliner["Inliner"] --> specializer["Specializer"]
        specializer --> zombie["Zombie Code Removal"]
        zombie --> dce["Dead Code Elimination"]
    end
    
    linker --> inliner
```

Sources: [crates/rustc_codegen_spirv/src/builder/byte_addressable_buffer.rs:1-389]()

### Key Components for Contributors

1. **rustc_codegen_spirv**: The core compiler backend that translates Rust to SPIR-V. Key areas:
   - Type translation from Rust to SPIR-V
   - Function and expression code generation
   - Memory model implementation
   - Linker and optimization passes

2. **spirv-builder**: Build system integration that simplifies compiling Rust shaders. Key areas:
   - Cargo integration
   - Shader module management
   - Compilation pipeline configuration

3. **spirv-std**: Standard library for shader development. Key areas:
   - GPU-specific types and functions
   - Image and texture operations
   - Vector math
   - Custom attributes and procedural macros

## Common Contribution Areas

1. **Bug Fixes**: Fixing issues in the compiler backend or standard library
2. **Feature Additions**: Adding support for new SPIR-V features or shader capabilities
3. **Performance Improvements**: Optimizing the compiler or generated code
4. **Documentation**: Improving docs, adding examples, or writing tutorials
5. **Testing**: Adding test cases for existing or new functionality

## Community and Guidelines

### Code of Conduct

The rust-gpu project adheres to the Contributor Covenant Code of Conduct. By participating, you are expected to uphold this code.

Sources: [CODE_OF_CONDUCT.md:1-133]()

### Licensing

Rust-gpu is dual-licensed under the MIT License and Apache License 2.0. By contributing, you agree to license your contributions under these licenses.

Sources: [LICENSE-MIT:1-26](), [LICENSE-APACHE:1-202]()

## Common Issues and Solutions

When contributing to rust-gpu, you might encounter specific challenges:

1. **Toolchain Mismatches**: The project requires a specific nightly toolchain. Errors related to missing components or incorrect versions are common.

2. **SPIR-V Validation Errors**: Generated SPIR-V must conform to the SPIR-V specification, which has different rules than Rust.

3. **Type System Differences**: Rust's type system doesn't always map cleanly to SPIR-V, especially with pointers and generics.

4. **Memory Model Limitations**: The SPIR-V memory model has different constraints than Rust's, particularly for pointer operations.

## Conclusion

Contributing to rust-gpu gives you the opportunity to work on cutting-edge Rust and GPU programming technology. The project welcomes contributions of all kinds, from code to documentation. By following the guidelines in this document, you can effectively contribute to advancing Rust as a first-class language for GPU programming.