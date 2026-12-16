<!-- source: DeepWiki mcp.deepwiki.com · repo EmbarkStudios/rust-gpu · page 5 Runner Applications · fetched 2026-11-17 -->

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

