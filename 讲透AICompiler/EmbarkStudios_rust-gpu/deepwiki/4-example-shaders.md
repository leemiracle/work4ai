<!-- source: DeepWiki mcp.deepwiki.com · repo EmbarkStudios/rust-gpu · page 4 Example Shaders · fetched 2026-11-17 -->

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

