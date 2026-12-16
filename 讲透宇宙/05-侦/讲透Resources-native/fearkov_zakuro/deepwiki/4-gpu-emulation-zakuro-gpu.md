<!-- source: DeepWiki mcp.deepwiki.com · repo fearkov/zakuro · page 4 GPU Emulation (zakuro-gpu) · fetched 2026-11-16 -->

# GPU Emulation (zakuro-gpu)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-gpu/src/lib.rs](crates/zakuro-gpu/src/lib.rs)

</details>



The `zakuro-gpu` crate provides a complete implementation of the Nintendo 3DS PICA200 GPU pipeline. It handles guest command lists, memory-mapped registers, software and Vulkan-accelerated hardware rasterization, PICA shader interpretation and JIT compilation via Cranelift, fixed-function stages (TEV, lighting, fog, procedural textures), frame presentation backends, and custom frame interpolation or texture packs.

As a parent page, this section outlines the high-level architecture of `zakuro-gpu`. For deep technical details, refer to the child pages linked throughout.

```mermaid
graph TD
    subcode["GPU Emulation Codebase"]
        Gpu["Gpu (crates/zakuro-gpu/src/lib.rs)"] --> GpuMemory["GpuMemory Trait"]
        Gpu --> ShaderUnit["ShaderUnit (shader.rs)"]
        Gpu --> SwRenderer["SoftwareRenderer (renderer.rs)"]
        Gpu --> VulkanHw["Hardware Rasterizer (raster/hardware.rs)"]
        Gpu --> Backends["Backends (backend/vulkan.rs, backend/gl.rs)"]
    end

    style Gpu fill:#fff,stroke:#000,stroke-width:1px
    style GpuMemory fill:#fff,stroke:#000,stroke-width:1px
    style ShaderUnit fill:#fff,stroke:#000,stroke-width:1px
    style SwRenderer fill:#fff,stroke:#000,stroke-width:1px
    style VulkanHw fill:#fff,stroke:#000,stroke-width:1px
    style Backends fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [crates/zakuro-gpu/src/lib.rs:31-177]()

---

## 4.1. Command List Processing & Registers

The PICA200 GPU is driven by command lists submitted via GX shared memory. The `Gpu` struct manages both external registers (`0x1EF00000..0x1EF04000`) and internal PICA register files [crates/zakuro-gpu/src/lib.rs:140-144](). The `GpuMemory` trait abstracts host-guest memory interactions, enabling read/write operations, direct slicing, address translation, and memory guarding for CPU-GPU synchronization [crates/zakuro-gpu/src/lib.rs:31-64]().

Command list interpretation handles register writes, memory fills, display transfers, and texture copies, orchestrating state changes before draw calls are dispatched.

For details, see [Command List Processing & Registers](#4.1).

Sources: [crates/zakuro-gpu/src/lib.rs:31-183]()

---

## 4.2. Software Rasterizer

The software rasterization pipeline (`raster.rs`) implements vertex layout processing, clipping, triangle setup, fixed-point triangle fill, and depth/stencil/alpha fragment tests, accompanied by an integrated texture cache.

### 4.2.1. Fixed-Function Units: TEV, Lighting, Fog, Proctex
The pipeline incorporates fixed-function hardware units characteristic of the PICA200:
- **TEV (Texture Environment Combiners):** Multi-stage color and alpha combiners.
- **Lighting:** Per-fragment lighting calculated using lookup tables (LUTs).
- **Fog:** Distance-based fog blending tables.
- **Procedural Textures (`proctex`):** Algorithmic texture generation units.

For details, see [Software Rasterizer](#4.2).

Sources: [crates/zakuro-gpu/src/lib.rs:14-20]()

---

## 4.3. Hardware (Vulkan) Rasterizer

For accelerated rendering, `raster/hardware.rs` implements a Vulkan-based backend using ring buffers, in-flight frame synchronization, surface/twin management, pipeline caching, asynchronous shader compilation, and GPU-to-CPU write-back mechanisms for readbacks and display copies.

For details, see [Hardware (Vulkan) Rasterizer](#4.3).

Sources: [crates/zakuro-gpu/src/lib.rs:5-6]()

---

## 4.4. Shader Translation & JIT

PICA vertex shaders are decoded from the PICA shader ISA, interpreted, or compiled at runtime. `zakuro-gpu` integrates a Cranelift-backed JIT compiler alongside GLSL and SPIR-V translation passes to batch and execute shaders efficiently on modern host hardware.

For details, see [Shader Translation & JIT](#4.4).

Sources: [crates/zakuro-gpu/src/shader.rs]()

---

## 4.5. GLSL/SPIR-V Shader Assets

The `shaders/` directory houses pre-compiled and source shader assets for rasterization, presentation, depth visualization, display transfers, upright screen blits, and UI overlays, along with build scripts for SPIR-V generation.

For details, see [GLSL/SPIR-V Shader Assets](#4.5).

Sources: [crates/zakuro-gpu/src/lib.rs:17]()

---

## 4.6. Presentation Backends & Overlay

Host presentation is handled by abstract `Presenter` and `Renderer` traits [crates/zakuro-gpu/src/renderer.rs](), with concrete implementations for Vulkan (`backend/vulkan.rs`) and OpenGL (`backend/gl.rs`). This layer manages host swapchains, stereo layouts, screen filtering, and ImGui/debug overlay rendering.

```mermaid
graph TD
    Renderer["Renderer Trait (renderer.rs)"] --> SwRen["SoftwareRenderer"]
    Renderer --> VulkanRen["Hardware Vulkan Renderer"]
    Presenter["Presenter Trait"] --> VkBack["backend/vulkan.rs"]
    Presenter --> GlBack["backend/gl.rs"]
    VkBack --> Overlay["Overlay Rendering"]
    GlBack --> Overlay

    style Renderer fill:#fff,stroke:#000,stroke-width:1px
    style SwRen fill:#fff,stroke:#000,stroke-width:1px
    style VulkanRen fill:#fff,stroke:#000,stroke-width:1px
    style Presenter fill:#fff,stroke:#000,stroke-width:1px
    style VkBack fill:#fff,stroke:#000,stroke-width:1px
    style GlBack fill:#fff,stroke:#000,stroke-width:1px
    style Overlay fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [crates/zakuro-gpu/src/backend.rs](), [crates/zakuro-gpu/src/renderer.rs]()

For details, see [Presentation Backends & Overlay](#4.6).

Sources: [crates/zakuro-gpu/src/lib.rs:25-26]()

---

## 4.7. Frame Interpolation & Texture Packs

To enhance visual quality and smoothness, `zakuro-gpu` includes uniform-based frame interpolation with jump detection and smoothness metrics (`interpolation.rs`), alongside support for loading custom high-resolution texture packs (`pack.rs`).

For details, see [Frame Interpolation & Texture Packs](#4.7).

Sources: [crates/zakuro-gpu/src/interpolation.rs](), [crates/zakuro-gpu/src/pack.rs]()

---

