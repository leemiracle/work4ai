<!-- source: DeepWiki mcp.deepwiki.com · repo EmbarkStudios/rust-gpu · page 2 Getting Started · fetched 2026-11-17 -->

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

