<!-- source: DeepWiki mcp.deepwiki.com · repo FyroxEngine/Fyrox · page 5 Rendering System · fetched 2026-11-12 -->

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/src/highlight.rs
- editor/src/overlay.rs
- fyrox-impl/src/renderer/bundle.rs
- fyrox-impl/src/renderer/mod.rs
- fyrox-impl/src/renderer/shadow/csm.rs
- fyrox-impl/src/renderer/shadow/point.rs
- fyrox-impl/src/renderer/shadow/spot.rs

</details>



This page describes the `Renderer` struct, the frame buffer layout, built-in rendering passes, resource caches, and the `SceneRenderPass` extension point available to engine users and plugins. For the detailed step-by-step rendering pipeline sequence (GBuffer → lighting → post-processing), see [Rendering Pipeline](#5.1). For shader compilation and the material shader system, see [Shader System](#5.2). For shadow mapping techniques, see [Shadow Mapping](#5.3).

---

## Overview

The rendering system lives entirely in `fyrox-impl/src/renderer/`. Its entry point is the `Renderer` struct, which owns all GPU state and drives the per-frame render loop. It renders:

- 3D and 2D scenes through a deferred + forward hybrid pipeline.
- The engine UI via a dedicated `UiRenderer`.
- Optional user-defined passes registered through the `SceneRenderPass` trait.
- Debug geometry via `DebugRenderer`.

The renderer is backend-agnostic: it issues all GPU commands through the `GraphicsServer` trait abstraction, so the underlying API (OpenGL, WebGL, etc.) is swappable.

Sources: [fyrox-impl/src/renderer/mod.rs:21-37]()

---

## The `Renderer` Struct

`Renderer` is the top-level owner of all GPU-side rendering resources.

**Key fields:**

| Field | Type | Purpose |
|---|---|---|
| `backbuffer` | `GpuFrameBuffer` | OS window's back buffer |
| `scene_data_map` | `FxHashMap<Handle<Scene>, SceneRenderData>` | Per-scene GPU data |
| `deferred_light_renderer` | `DeferredLightRenderer` | Deferred lighting pass |
| `ui_renderer` | `UiRenderer` | Renders `UserInterface` instances |
| `debug_renderer` | `DebugRenderer` | World-space debug geometry |
| `screen_space_debug_renderer` | `DebugRenderer` | Screen-space debug geometry |
| `texture_cache` | `TextureCache` | CPU→GPU texture upload cache |
| `geometry_cache` | `GeometryCache` | CPU→GPU geometry upload cache |
| `shader_cache` | `ShaderCache` | Compiled GPU shader programs |
| `uniform_buffer_cache` | `UniformBufferCache` | Reusable uniform buffers |
| `uniform_memory_allocator` | `UniformMemoryAllocator` | Dense uniform packing |
| `dynamic_surface_cache` | `DynamicSurfaceCache` | Dynamically generated geometry |
| `visibility_cache` | `VisibilityCache` | Occlusion query results |
| `fxaa_renderer` | `FxaaRenderer` | FXAA post-process pass |
| `scene_render_passes` | `Vec<Rc<RefCell<dyn SceneRenderPass>>>` | User-defined passes |
| `server` | `SharedGraphicsServer` | Graphics API wrapper |

Sources: [fyrox-impl/src/renderer/mod.rs:378-417]()

---

## Module Structure

**Renderer module layout** (`fyrox-impl/src/renderer/`)

```mermaid
graph TD
    mod["mod.rs\n(Renderer)"]
    
    mod --> bundle["bundle.rs\nRenderDataBundleStorage"]
    mod --> cache["cache/\nTextureCache, GeometryCache,\nShaderCache, UniformBufferCache"]
    mod --> gbuffer["gbuffer.rs\nGBuffer"]
    mod --> light["light.rs\nDeferredLightRenderer"]
    mod --> shadow["shadow/\nCsmRenderer, SpotShadowMapRenderer,\nPointShadowMapRenderer"]
    mod --> hdr["hdr.rs\nHighDynamicRangeRenderer"]
    mod --> ssao["ssao.rs\nScreenSpaceAmbientOcclusionRenderer"]
    mod --> fxaa["fxaa.rs\nFxaaRenderer"]
    mod --> bloom["bloom.rs\nBloom"]
    mod --> ui["ui_renderer.rs\nUiRenderer"]
    mod --> debug["debug_renderer.rs\nDebugRenderer"]
    mod --> observer["observer.rs\nObserver, ObserverPosition"]
    mod --> resources["resources.rs\nRendererResources"]
    mod --> stats["stats.rs\nStatistics, SceneStatistics"]
    mod --> settings["settings.rs\nQualitySettings"]
    mod --> visibility["visibility.rs\nVisibilityCache"]
    mod --> convolution["convolution.rs\nEnvironmentMapSpecularConvolution,\nEnvironmentMapIrradianceConvolution"]
    mod --> occlusion["occlusion.rs"]
```

Sources: [fyrox-impl/src/renderer/mod.rs:27-50]()

---

## Scene Render Data Hierarchy

Each active scene gets a `SceneRenderData` entry in `Renderer::scene_data_map`. Each camera inside a scene (if it has a render target) gets its own `RenderDataContainer`. The main scene output also gets a `RenderDataContainer`.

**Scene render data structure**

```mermaid
graph TD
    Renderer["Renderer"]
    smap["scene_data_map\nFxHashMap&lt;Handle&lt;Scene&gt;, SceneRenderData&gt;"]
    Renderer --> smap

    smap --> srd["SceneRenderData"]
    srd --> scene_data["scene_data: RenderDataContainer\n(default output)"]
    srd --> camera_data["camera_data:\nFxHashMap&lt;Handle&lt;Node&gt;, RenderDataContainer&gt;\n(per-camera with render target)"]

    scene_data --> gbuf["GBuffer\n(position, albedo, normal, material)"]
    scene_data --> ssao["ScreenSpaceAmbientOcclusionRenderer"]
    scene_data --> hdr_fb["hdr_scene_framebuffer\nPixelKind::RGBA16F"]
    scene_data --> ldr_fb["ldr_scene_framebuffer\nPixelKind::RGBA8"]
    scene_data --> ldr_temp["ldr_temp_framebuffer x2\n(post-process ping-pong)"]
    scene_data --> hdr_rend["HighDynamicRangeRenderer\n(tone mapping + auto-exposure)"]
    scene_data --> env_spec["environment_map_specular_convolution"]
    scene_data --> env_irr["environment_map_irradiance_convolution"]
```

Sources: [fyrox-impl/src/renderer/mod.rs:135-358]()

---

## Resource Caches

The renderer maintains several GPU-side caches to avoid redundant uploads. All caches have a time-to-live (TTL) eviction mechanism and are updated each frame via `Renderer::update_caches`.

| Cache | Struct | Eviction |
|---|---|---|
| Textures | `TextureCache` | TTL; max 5 uploads per frame to throttle bandwidth |
| Geometry (VAOs) | `GeometryCache` | TTL |
| Compiled shaders | `ShaderCache` | TTL; hot-reload on `ResourceEvent::Reloaded` |
| Uniform buffers | `UniformBufferCache` | Manual / frame-scoped |
| Dense uniform memory | `UniformMemoryAllocator` | Per-frame allocation |
| Dynamic surfaces | `DynamicSurfaceCache` | TTL |

The texture and shader caches subscribe to the `ResourceManager` event broadcaster. When a `Texture` or `Shader` resource fires a `ResourceEvent::Loaded` or `ResourceEvent::Reloaded` event, it is immediately (re-)uploaded to GPU.

Sources: [fyrox-impl/src/renderer/mod.rs:871-927]()

---

## Built-in Render Passes

Named render passes are identified by `ImmutableString` constants. Shaders declare which named passes they participate in through their definition, and can explicitly opt out by listing a pass name in `disabled_passes`.

| Pass Name Constant | Purpose |
|---|---|
| `GBUFFER_PASS_NAME` → `"GBuffer"` | Geometry buffer fill (deferred geometry) |
| `DIRECTIONAL_SHADOW_PASS_NAME` → `"DirectionalShadow"` | CSM shadow map rendering |
| `SPOT_SHADOW_PASS_NAME` → `"SpotShadow"` | Spot light shadow map rendering |
| `POINT_SHADOW_PASS_NAME` → `"PointShadow"` | Point light cube-map shadow rendering |
| `"Forward"` | Forward-rendered geometry (transparent, alpha-blended) |

The helper function `is_shadow_pass(render_pass_name: &str) -> bool` returns `true` for any of the three shadow passes.

Sources: [fyrox-impl/src/renderer/mod.rs:115-132]()

---

## The `SceneRenderPass` Extension Point

`SceneRenderPass` is the primary mechanism for adding custom rendering logic. Passes are registered on the `Renderer` and called once per scene per frame.

### Trait Definition

```
pub trait SceneRenderPass {
    fn on_hdr_render(&mut self, ctx: SceneRenderPassContext) -> Result<RenderPassStatistics, FrameworkError>;
    fn on_ldr_render(&mut self, ctx: SceneRenderPassContext) -> Result<RenderPassStatistics, FrameworkError>;
    fn source_type_id(&self) -> TypeId;
}
```

- `on_hdr_render` — called while the scene is being rendered into the HDR (`RGBA16F`) frame buffer, before tone mapping.
- `on_ldr_render` — called after tone mapping, into the LDR (`RGBA8`) frame buffer.
- `source_type_id` — must return `TypeId::of::<YourPlugin>()`. An incorrect value causes a hard crash.

Sources: [fyrox-impl/src/renderer/mod.rs:534-558]()

### `SceneRenderPassContext` Fields

The `SceneRenderPassContext` struct passed to both hooks provides:

| Field | Type | Description |
|---|---|---|
| `server` | `&dyn GraphicsServer` | GPU command issuer |
| `texture_cache` | `&mut TextureCache` | Upload/fetch GPU textures |
| `geometry_cache` | `&mut GeometryCache` | Upload/fetch GPU geometry |
| `shader_cache` | `&mut ShaderCache` | Fetch compiled shaders |
| `bundle_storage` | `&RenderDataBundleStorage` | Pre-built render bundles |
| `quality_settings` | `&QualitySettings` | Current quality settings |
| `framebuffer` | `&GpuFrameBuffer` | Current render target |
| `scene` | `&Scene` | Scene being rendered |
| `observer` | `&Observer` | Active camera/observer |
| `scene_handle` | `Handle<Scene>` | Use to filter: only act on your scene |
| `depth_texture` | `&GpuTexture` | GBuffer depth (read-only) |
| `normal_texture` | `&GpuTexture` | GBuffer normals (read-only) |
| `ambient_texture` | `&GpuTexture` | GBuffer ambient (read-only) |
| `ui_renderer` | `&mut UiRenderer` | Render UI into custom buffers |
| `uniform_buffer_cache` | `&mut UniformBufferCache` | Uniform buffer management |
| `uniform_memory_allocator` | `&mut UniformMemoryAllocator` | Dense uniform allocation |
| `dynamic_surface_cache` | `&mut DynamicSurfaceCache` | Dynamic geometry |
| `resource_manager` | `&ResourceManager` | Access engine assets |
| `renderer_resources` | `&RendererResources` | Stub textures, built-in samplers, quad |
| `elapsed_time` | `f32` | Total engine elapsed time |

Sources: [fyrox-impl/src/renderer/mod.rs:448-532]()

### Managing Passes

```
renderer.add_render_pass(pass);      // Rc<RefCell<dyn SceneRenderPass>>
renderer.remove_render_pass(pass);
renderer.clear_render_passes();
renderer.render_passes();            // &[Rc<RefCell<dyn SceneRenderPass>>]
```

Sources: [fyrox-impl/src/renderer/mod.rs:680-703]()

### Custom Pass Data Flow

**Custom SceneRenderPass execution flow**

```mermaid
sequenceDiagram
    participant Renderer
    participant SceneRenderPass
    participant RenderDataBundleStorage
    participant GpuFrameBuffer

    Renderer->>Renderer: "render scene (GBuffer, lighting, HDR)"
    loop "for each registered SceneRenderPass"
        Renderer->>SceneRenderPass: "on_hdr_render(SceneRenderPassContext)"
        SceneRenderPass->>RenderDataBundleStorage: "collect_render_data / render_to_frame_buffer"
        SceneRenderPass->>GpuFrameBuffer: "draw calls"
        SceneRenderPass-->>Renderer: "RenderPassStatistics"
    end
    Renderer->>Renderer: "tone mapping (HDR -> LDR)"
    loop "for each registered SceneRenderPass"
        Renderer->>SceneRenderPass: "on_ldr_render(SceneRenderPassContext)"
        SceneRenderPass->>GpuFrameBuffer: "draw calls"
        SceneRenderPass-->>Renderer: "RenderPassStatistics"
    end
    Renderer->>Renderer: "blit to backbuffer"
```

---

## Editor Custom Passes

Two concrete `SceneRenderPass` implementations are used by the editor.

### `HighlightRenderPass`

Located at [editor/src/highlight.rs:45-204](). Implements `on_ldr_render`. Renders selected nodes into a temporary frame buffer, then runs an edge-detect shader over the result to draw an orange outline on the LDR target. It filters by `scene_handle` to only act on the active editor scene.

### `OverlayRenderPass`

Located at [editor/src/overlay.rs:46-162](). Implements `on_hdr_render`. Draws billboarded icon sprites at the position of `SoundSource` and light nodes in the scene (sound_source.png and light_source.png). Uses its own quad geometry and a custom overlay shader.

**Editor custom render passes**

```mermaid
graph LR
    editor["Editor Plugin"]
    editor --> hrp["HighlightRenderPass\n(editor/src/highlight.rs)"]
    editor --> orp["OverlayRenderPass\n(editor/src/overlay.rs)"]

    hrp -->|"on_ldr_render"| ldr["LDR GpuFrameBuffer\n(ctx.framebuffer)"]
    hrp --> tmp["Temporary GpuFrameBuffer\n(framebuffer field)"]
    hrp --> edge["edge_detect_shader\nRenderPassContainer"]

    orp -->|"on_hdr_render"| hdr["HDR GpuFrameBuffer\n(ctx.framebuffer)"]
    orp --> quad["GpuGeometryBuffer (quad)"]
    orp --> shader["overlay.shader\nRenderPassContainer"]
```

Sources: [editor/src/highlight.rs:99-204](), [editor/src/overlay.rs:94-162]()

---

## Quality Settings

`QualitySettings` (re-exported from `settings` module via `pub use settings::*`) controls the major quality/performance tradeoffs. It is applied via `Renderer::set_quality_settings`, which propagates changes to all per-scene data and the deferred light renderer.

Key settings categories:

| Category | Examples |
|---|---|
| Shadow maps | Size, precision (`ShadowMapPrecision::Full/Half`), enabled flags per light type |
| SSAO | `ssao_radius`, enabled flag |
| Fog | Enabled flag |
| Light scatter | Point/spot/directional enabled flags |
| FXAA | Enabled flag |
| Use parallax occlusion mapping (POM) | `use_pom` flag |
| Point light shadows | `point_shadows_enabled`, `point_shadow_map_size` |

> **Note:** Avoid calling `set_quality_settings` every frame. It forces recreation of GPU resources and causes significant lag.

Sources: [fyrox-impl/src/renderer/mod.rs:752-778]()

---

## Rendering Statistics

`Renderer::get_statistics()` returns a `Statistics` value that aggregates rendering work for the previous frame. The `SceneStatistics` struct (one per scene) and `RenderPassStatistics` (one per pass invocation) accumulate draw call counts, triangle counts, and other metrics.

- `Statistics` — top-level, includes UI and all scenes combined.
- `SceneStatistics` — per-scene breakdown stored in `RenderDataContainer::statistics`.
- `RenderPassStatistics` — returned by each `SceneRenderPass` callback and by bundle rendering methods.

Sources: [fyrox-impl/src/renderer/mod.rs:705-708](), [fyrox-impl/src/renderer/mod.rs:220-223]()

---

## UI Rendering

`Renderer::render_ui` renders a `UserInterface` into an optional `TextureResource` render target, or directly to the backbuffer if no target is specified. The rendered result is registered in `texture_cache` so it becomes available as a regular texture in 3D scenes (useful for in-world UI surfaces).

UI frame buffers are cached in `ui_frame_buffers: FxHashMap<u64, GpuFrameBuffer>`, keyed by the `TextureResource`'s key.

Sources: [fyrox-impl/src/renderer/mod.rs:781-868]()

---

## Frame Buffer Texture Formats

| Buffer | Format | Purpose |
|---|---|---|
| GBuffer targets | Various (`RGBA8`, `RGBA16F`, `D24S8`) | Position, albedo, normals, material |
| `hdr_scene_framebuffer` | `RGBA16F` | HDR intermediate scene color |
| `ldr_scene_framebuffer` | `RGBA8` | Tone-mapped final color |
| `ldr_temp_framebuffer[2]` | `RGBA8` | Post-processing ping-pong |
| Depth/stencil (shared) | `D24S8` | Shared between HDR/LDR buffers |
| CSM shadow cascades | `D32F` or `D16` | Directional light shadow depth |
| Spot shadow cascades | `D32F` or `D16` | Spot light shadow depth |
| Point shadow cube maps | `R16F` color + `D32F`/`D16` depth | Point light shadow |

Sources: [fyrox-impl/src/renderer/mod.rs:248-317](), [fyrox-impl/src/renderer/shadow/csm.rs:62-88](), [fyrox-impl/src/renderer/shadow/spot.rs:64-91](), [fyrox-impl/src/renderer/shadow/point.rs:80-118]()

---

