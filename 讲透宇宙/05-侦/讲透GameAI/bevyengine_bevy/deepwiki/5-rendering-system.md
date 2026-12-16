<!-- source: DeepWiki mcp.deepwiki.com · repo bevyengine/bevy · page 5 Rendering System · fetched 2026-11-12 -->

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/bevy_pbr/src/extended_material.rs
- crates/bevy_render/Cargo.toml
- crates/bevy_render/macros/src/as_bind_group.rs
- crates/bevy_render/macros/src/lib.rs
- crates/bevy_render/src/diagnostic/internal.rs
- crates/bevy_render/src/lib.rs
- crates/bevy_render/src/render_phase/draw_state.rs
- crates/bevy_render/src/render_resource/bind_group.rs
- crates/bevy_render/src/render_resource/bind_group_layout.rs
- crates/bevy_render/src/render_resource/bindless.rs
- crates/bevy_render/src/render_resource/buffer.rs
- crates/bevy_render/src/render_resource/mod.rs
- crates/bevy_render/src/render_resource/pipeline.rs
- crates/bevy_render/src/render_resource/pipeline_cache.rs
- crates/bevy_render/src/render_resource/texture.rs
- crates/bevy_render/src/renderer/mod.rs
- crates/bevy_render/src/renderer/render_device.rs
- crates/bevy_render/src/settings.rs

</details>



## Purpose and Scope

The Rendering System is Bevy's core rendering infrastructure that manages GPU resources, coordinates rendering operations, and executes draw commands through `wgpu`. This page introduces the high-level architecture, focusing on the dual-world `RenderApp` setup, the extraction-preparation-rendering pipeline, core rendering schedules, and high-level resources.

For detailed information on specific subsystems, refer to the child pages:
- [Render Pipeline Architecture](#5.1) — Document RenderPlugin init, render world, extract/prepare/queue/render phases, RenderSet ordering, render assets.
- [RenderGraph and Execution](#5.2) — Explain RenderGraph schedule, render nodes, command recording, GPU diagnostics, custom render phases.
- [Camera and View Management](#5.3) — Document Camera, view extraction, ViewTarget/ViewUniform, bevy_camera, visibility, camera controllers.
- [Mesh Rendering Pipeline](#5.4) — Explain mesh extraction, bevy_mesh/bevy_shape, MeshUniform prep, GPU preprocessing, batching, meshlets, skinning.
- [PBR Materials and Shaders](#5.5) — Document StandardMaterial, Material trait, bevy_material, AsBindGroup, PBR shaders, bevy_shader and WESL migration.
- [Lighting and Shadows](#5.6) — Explain light extraction, shadow maps, clustered forward lighting, bevy_light, light probes, atmosphere, decals, skybox.
- [Pipeline Specialization and Caching](#5.7) — Document PipelineCache, pipeline keys, shader variants, async compilation, compute shaders.
- [Prepasses and Deferred Rendering](#5.8) — Explain depth/normal/motion prepasses, deferred, G-buffer, OIT, SSAO/SSR.
- [2D Rendering and Sprites](#5.9) — Document 2D render phases, sprite extraction, Text2d, batching, bevy_sprite_render, texture atlases.
- [View Targets and Post-Processing](#5.10) — Explain ViewTarget double-buffering, tonemapping, upscaling, bevy_post_process, bevy_anti_alias.
- [Raytraced Lighting (bevy_solari)](#5.11) — Document bevy_solari raytraced direct/indirect lighting, ReSTIR, BLAS building, pathtracer.

Sources: [crates/bevy_render/src/lib.rs:151-167](), [crates/bevy_render/src/renderer/mod.rs:33-49]()

---

## Dual-World Architecture

Bevy's rendering relies on a **SubApp** pattern where rendering executes in a separate `RenderApp` with its own ECS world, distinct from the main game world [crates/bevy_render/src/lib.rs:151-154](). This separation enables **pipelined rendering**: while the GPU executes rendering commands for frame `N`, the CPU can process game logic for frame `N+1` [crates/bevy_render/src/lib.rs:157-158]().

### RenderApp Structure

Title: Dual-World Architecture and Data Flow
```mermaid
graph TB
    MainApp["Main App MainWorld"]
    RenderApp["RenderApp SubApp"]
    
    MainApp -->|"ExtractSchedule"| RenderApp
    RenderApp -->|"Render Schedule"| RenderGraph["RenderGraph Schedule"]
    RenderGraph -->|"GPU Commands"| GPU["GPU Execution"]
    
    subgraph "Main World Systems"
        GameLogic["Game Logic Update"]
        Visibility["Visibility System"]
    end
    
    subgraph "Render World Systems"
        Extract["Extract Phase"]
        Prepare["Prepare Phase"]
        Queue["Queue Phase"]
        Render["Render Phase"]
    end
    
    MainApp --- GameLogic
    MainApp --- Visibility
    
    RenderApp --- Extract
    RenderApp --- Prepare
    RenderApp --- Queue
    RenderApp --- Render
```
*Figure 1: Dual-World Architecture and Data Flow across MainApp and RenderApp.*

Sources: [crates/bevy_render/src/lib.rs:151-167]()

---

## RenderPlugin and Core Resources

The `RenderPlugin` configures the renderer parameters, initializes the underlying `wgpu` instance, adapter, device, and queue, and sets up the `RenderApp` [crates/bevy_render/src/lib.rs:160-167](). Key global resources managed within this architecture include `RenderDevice`, `RenderQueue`, and `PipelineCache` [crates/bevy_render/src/renderer/mod.rs:143-156](), [crates/bevy_render/src/render_resource/pipeline_cache.rs:31-39]().

For deeper architectural details on initialization, scheduling phases, and pipeline caching, see [Render Pipeline Architecture](#5.1) and [Pipeline Specialization and Caching](#5.7).

Sources: [crates/bevy_render/src/lib.rs:160-167](), [crates/bevy_render/src/renderer/mod.rs:143-156](), [crates/bevy_render/src/render_resource/pipeline_cache.rs:31-39]()

---

