<!-- source: DeepWiki mcp.deepwiki.com · repo EmbarkStudios/rust-gpu · page 1 Overview · fetched 2026-11-17 -->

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

